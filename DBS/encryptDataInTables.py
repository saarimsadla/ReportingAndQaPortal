import pymysql
from hashlib import sha256
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64
import json
import os

# -------------------- Config --------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "sasadla",
    "password": "sasadla123*",
    "database": "cust_ent",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}

PASSWORD = "appsonoma2282"  # must match PHP decrypt_new password


# -------------------- Encryption Functions --------------------
def pad(b: bytes) -> bytes:
    pad_len = 16 - (len(b) % 16)
    return b + bytes([pad_len]) * pad_len


def encrypt_new_php(data):
    """AES-256-CBC + PKCS#7 + v2: prefix, compatible with PHP decrypt_new"""
    if isinstance(data, (dict, list)):
        s = json.dumps(data, separators=(',', ':'))
    else:
        s = str(data)
    raw = pad(s.encode('utf-8'))
    key = sha256(PASSWORD.encode()).digest()
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(raw)
    payload = iv + ciphertext
    return "v2:" + base64.b64encode(payload).decode('utf-8')


def one_way_hash(value: str, key_salt: str):
    """Generate deterministic one-way hash using key_hash as salt"""
    salted = f"{key_salt}:{value}"
    return sha256(salted.encode('utf-8')).hexdigest()


# -------------------- Table Processor --------------------
def process_table_encrypt(cursor, connection, table_name, columns_to_encrypt, columns_to_hash):
    ss = None
    if table_name == "vendors_plans_units":
        ss = " where meter_id_owh <> '' ;"
    else:
        ss = ";"
    
    cursor.execute(f"SELECT * FROM `{table_name}` {ss}")
    rows = cursor.fetchall()
    if not rows:
        print(f"⚠️  No rows in {table_name}")
        return

    for row in rows:
        update_vals = {}
        key_salt = row.get("key_hash", "")

        # Encrypt columns
        for col in columns_to_encrypt:
            val = row.get(col)
            if val is not None and val != "":
                update_vals[col] = encrypt_new_php(val)

        # One-way hash columns (with key_salt)
        for hash_mapping in columns_to_hash:  # list of dicts
            for orig_col, hash_col in hash_mapping.items():
                val = row.get(orig_col)
                if val is not None and val != "":
                    update_vals[hash_col] = one_way_hash(str(val), str(key_salt))

        if update_vals:
            pid = None
            vv = None
            ss = None
            if table_name == "login":
                vv = "loginid"
                pid = row[vv]
            elif table_name == "vendors_plans_units":
                vv = "id"
                pid = row[vv]
            else:
                vv = "custid"
                pid = row[vv]
            
            set_clause = ", ".join([f"`{k}`=%s" for k in update_vals.keys()])
            update_query = f"UPDATE `{table_name}` SET {set_clause} WHERE {vv}=%s"
            values = list(update_vals.values()) + [pid]  # assumes table has `custid` primary key
            cursor.execute(update_query, values)

    connection.commit()
    print(f"✅ Finished processing {table_name}: {len(rows)} rows updated")


# -------------------- Main --------------------
if __name__ == "__main__":
    encrypt_columns_map = [
        {"login": ["first_name", "last_name"]},
        {"vendors_plans_units": ["account_id", "pin", "sa_id", "meter_id", "display_meter_id"]},
        {"ytb_gui_client": [
            "name", "phone", "alt_phone", "address", "address2", "account_id",
            "mailing_address", "mailing_address2", "company_name", "premise_id"
        ]},
    ]

    hash_columns_map = [
        {"login":[{ "password" : "password"}]},
        {"vendors_plans_units": [
            {"sa_id": "sa_id_owh"},
            {"account_id": "account_id_owh"},
            {"premise_id": "premise_id_owh"},
            {"meter_id": "meter_id_owh"},
            {"display_meter_id": "display_meter_id_owh"}
        ]},
        {"ytb_gui_client": [
            {"account_id": "account_id_owh"},
            {"address": "address_owh"},
            {"address2": "address2_owh"},
            {"premise_id": "premise_id_owh"}
        ]},
    ]


    connection = pymysql.connect(**DB_CONFIG)

    try:
        with connection.cursor() as cursor:
            for mapping in encrypt_columns_map:
                for table, cols in mapping.items():
                    # Get hash columns for this table (if any)
                    hash_mapping = next((h[table] for h in hash_columns_map if table in h), [])
                    process_table_encrypt(cursor, connection, table, cols, hash_mapping)
    finally:
        connection.close()
        print("🔒 Connection closed")
