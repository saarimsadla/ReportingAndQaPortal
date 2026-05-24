import os
import csv
import pymysql

# === CONFIG ===

processList = ["cust_mlt", "cust_xcl", "cust_ent"]

for schema_name in processList:
    CSV_DIR_PATH = fr"D:\SAARIM\PROJECTS\reporBuilds\msql_dat\db_dumps\{schema_name}"
    
    config = {
        "host": "localhost",
        "user": "sasadla",
        "password": "sasadla123*",
        "database": schema_name,
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor
    }


    conn = pymysql.connect(**config)
    cursor = conn.cursor()

    files = [f for f in os.listdir(CSV_DIR_PATH) if f.endswith(".sql")]

    for ddl_file in files:
        table = os.path.splitext(ddl_file)[0]
        ddl_path = os.path.join(CSV_DIR_PATH, ddl_file)
        csv_path = os.path.join(CSV_DIR_PATH, f"{table}.csv")

        print(f"Restoring table: {table}")

        # === Drop if exists ===
        cursor.execute(f"DROP TABLE IF EXISTS `{table}`;")

        # === Recreate table from DDL ===
        with open(ddl_path, "r", encoding="utf-8") as f:
            ddl_sql = f.read()
        cursor.execute(ddl_sql)

        # === Load data ===
        if os.path.exists(csv_path):
            with open(csv_path, "r", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)
                if rows:
                    cols = ", ".join([f"`{c}`" for c in reader.fieldnames])
                    placeholders = ", ".join(["%s"] * len(reader.fieldnames))
                    insert_sql = f"INSERT INTO `{table}` ({cols}) VALUES ({placeholders})"

                    cursor.executemany(insert_sql, [tuple(r.values()) for r in rows])
                    conn.commit()

    cursor.close()
    conn.close()
    print(f"\n✅ Restore completed from: {CSV_DIR_PATH}")

