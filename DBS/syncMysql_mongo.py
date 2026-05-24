import pymysql
from pymongo import MongoClient

# -------------------- Config --------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "sasadla",
    "password": "sasadla123*",
    "database": "cust_xcl",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}

WLID_TO_DB = {
    46: "cust_xcl",
    38: "cust_ent",
    47: "cust_mlt",
}

# MongoDB connection
mongo_client = MongoClient("mongodb://sasadla:sasadla123*@localhost:27019/?authMechanism=DEFAULT")

# -------------------- Utils --------------------
def dotted_set(doc, path, value):
    """Safely sets a dotted path in nested dict."""
    keys = path.split(".")
    val = doc
    for key in keys[:-1]:
        if key not in val or not isinstance(val[key], dict):
            val[key] = {}
        val = val[key]
    val[keys[-1]] = value


# -------------------- Processing List --------------------
'''
{"bdr": [
        {"customers": {
            "premise.accountId": "account_id",
            "premise.accountIdOwh": "account_id_owh",
            "premise.meters.{0...n}.meterId": "meter_id",
            "premise.meters.{0...n}.meterIdOwh": "meter_id_owh",
            "premise.address.address": "address",
            "premise.address.address2": "address2",
            "premise.address.zip": "zip",
            "user.email": "email",
            "user.firstName": "first_name",
            "user.lastName": "last_name",
            "user.mailingAddress": "mailing_address",
            "user.mailingAddress2": "mailing_address2",
            "user.mailingZip": "mailing_zip"
        }},
        {"data_service": {
            "data.email": "email",
            "data.firstName": "first_name",
            "data.lastName": "last_name"
        }},
        {"imaging": {
            "data.emailAddress": "email",
            "data.firstName": "first_name",
            "data.lastName": "last_name"
        }}
    ]},
    {"hers": [
        {"data_service": {
            "data.email": "email",
            "data.user.firstName": "first_name",
            "data.user.lastName": "last_name",
            "data.user.account": "account_id",
            "data.user.address": "address",
            "data.user.zip": "zip",
            "data.user.address2": "address2",
            "data.user.mailingAddress": "mailing_address",
            "data.user.mailingZip": "mailing_zip",
            "data.user.mailingAddress2": "mailing_address2"
        }},
        {"hers_verified_email_list": {"dataEmail": "email"}},
        {"imaging": {
            "printData.firstName": "first_name",
            "printData.lastName": "last_name",
            "printData.mailingAddress": "mailing_address",
            "printData.mailingZip": "mailing_zip",
            "printData.mailingAddress2": "mailing_address2",
            "emailData.emailAddress": "email",
            "emailData.accountNumber": "account_id",
            "emailData.firstName": "first_name",
            "emailData.lastName": "last_name",
            "emailData.address": "address",
            "emailData.address2": "address2"
        }}
    ]},

    {"bounce_details": {"EmailAddress": "email"}},
    {"click_details": {"EmailAddress": "email"}},
    {"unsubscribe_details": {"EmailAddress": "email"}},
'''

processList = [
    {"salesForce": [
        {"unsubscribe_details": {"EmailAddress": "email"}},
        {"open_details": {"EmailAddress": "email"}},
        {"sent_details": {"EmailAddress": "email"}}
    ]}
]


# -------------------- Helper Functions --------------------
def update_bdr_customers_meters(doc, mysql_data):
    """Update all meters under all premises for bdr.customers."""
    premises = doc.get("premise")
    if not premises:
        return

    # Some docs might have a single dict instead of a list of premises
    if isinstance(premises, dict):
        premises = [premises]

    for premise in premises:
        meters = premise.get("meters")
        if not meters or not isinstance(meters, list):
            continue

        for meter in meters:
            for md in mysql_data:
                # Match on fuelType and amiStatus
                if meter.get("fuelType") == md.get("fuel_type") and meter.get("amiStatus") == md.get("ami_status"):
                    meter["meterId"] = md.get("meter_id")
                    meter["meterIdOwh"] = md.get("meter_id_owh")


def update_hers_imaging_sections(doc, mysql_data):
    """Only update printData or emailData sections if they exist."""
    data = mysql_data[0] if mysql_data else {}

    if "printData" in doc and isinstance(doc["printData"], dict):
        for field in ["firstName", "lastName", "mailingAddress", "mailingZip", "mailingAddress2"]:
            if field in doc["printData"]:
                doc["printData"][field] = data.get(field.lower()) or data.get(f"mailing_{field.lower()}", doc["printData"][field])

    if "emailData" in doc and isinstance(doc["emailData"], dict):
        for mongo_field, mysql_field in {
            "emailAddress": "email",
            "accountNumber": "account_id",
            "firstName": "first_name",
            "lastName": "last_name",
            "address": "address",
            "address2": "address2"
        }.items():
            if mongo_field in doc["emailData"]:
                doc["emailData"][mongo_field] = data.get(mysql_field, doc["emailData"][mongo_field])


# -------------------- Main Collection Processor --------------------
def process_collection(db_name, collection_name, mappings):
    db = mongo_client[db_name]
    collection = db[collection_name]

    # open one reusable MySQL connection
    conn_mysql = pymysql.connect(**DB_CONFIG)
    cursor = conn_mysql.cursor(pymysql.cursors.DictCursor)

    try:
        for doc in collection.find():
            custid = doc.get("custId") or doc.get("custid")
            wl_id = doc.get("wlId") or doc.get("whiteLabelId")
            if not custid or not wl_id:
                continue

            db_name_mysql = WLID_TO_DB.get(int(wl_id), DB_CONFIG["database"])

            # switch schema (database) safely
            try:
                conn_mysql.select_db(db_name_mysql)
            except pymysql.err.InterfaceError:
                # reconnect if connection dropped
                conn_mysql.ping(reconnect=True)
                conn_mysql.select_db(db_name_mysql)

            sql = f"""
                SELECT 
                    y.custid, y.account_id, y.account_id_owh, y.premise_id, y.premise_id_owh,
                    v.fuel_type, v.ami_status, v.start_date, v.end_date, v.meter_id, v.meter_id_owh,
                    y.address, y.address2, y.zip,
                    REPLACE(l.email,'+PEI','') AS email, l.first_name, l.last_name,
                    y.mailing_address, y.mailing_address2, y.mailing_zip
                FROM ytb_gui_client y
                INNER JOIN login l ON l.loginid = y.loginid
                INNER JOIN vendors_plans_units v ON v.custid = y.custid
                WHERE y.custid = {custid};
            """

            cursor.execute(sql)
            mysql_data = cursor.fetchall()

            if not mysql_data:
                continue

            # custom logic
            if db_name == "bdr" and collection_name == "customers":
                update_bdr_customers_meters(doc, mysql_data)

            if db_name == "hers" and collection_name == "imaging":
                update_hers_imaging_sections(doc, mysql_data)

            if not (db_name == "hers" and collection_name == "imaging"):
                for mapping in mappings:
                    for mongo_field, mysql_field in mapping.items():
                        if "{0...n}" in mongo_field:
                            continue
                        dotted_set(doc, mongo_field, mysql_data[0].get(mysql_field))

            collection.replace_one({"_id": doc["_id"]}, doc)

    finally:
        cursor.close()
        conn_mysql.close()



# -------------------- Main --------------------
def main():
    print("🚀 Sync is now running ...")
    for db_mapping in processList:
        for db_name, collections in db_mapping.items():
            print(f"📂 Processing DB: {db_name}")
            for mapping in collections:
                for collection_name, field_map in mapping.items():
                    print(f"  ➜ Collection: {collection_name}")
                    process_collection(db_name, collection_name, [field_map])
    print("✅ Sync completed successfully!")


if __name__ == "__main__":
    main()
