import os
import csv
import pymysql
import shutil
from io import StringIO

# === CONFIG ===
schema_name = "cust_xcl"
CSV_DIR_PATH = fr"D:\SAARIM\PROJECTS\reporBuilds\msql_dat\db_dumps\{schema_name}"
config = {
    "host": "localhost",
    "user": "sasadla",
    "password": "sasadla123*",
    "database": schema_name,
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}

def backup_mysql_schema():
    if os.path.exists(CSV_DIR_PATH):
        shutil.rmtree(CSV_DIR_PATH)

    # === Recreate directory ===
    os.makedirs(CSV_DIR_PATH, exist_ok=True)

    conn = pymysql.connect(**config)
    cursor = conn.cursor()

    cursor.execute("SHOW TABLES;")
    tables = [list(row.values())[0] for row in cursor.fetchall()]

    for table in tables:
        print(f"Backing up table: {table}")

        # === Export DDL ===
        cursor.execute(f"SHOW CREATE TABLE `{table}`;")
        ddl_result = cursor.fetchone()
        ddl = ddl_result["Create Table"]
        ddl_path = os.path.join(CSV_DIR_PATH, f"{table}.sql")

        with open(ddl_path, "w", encoding="utf-8") as ddl_file:
            ddl_file.write(ddl + ";\n")

        # === Export Data ===
        cursor.execute(f"SELECT * FROM `{table}`;")
        rows = cursor.fetchall()
        if not rows:
            continue

        csv_path = os.path.join(CSV_DIR_PATH, f"{table}.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    cursor.close()
    conn.close()
    print(f"\n✅ Backup completed. Files saved in: {CSV_DIR_PATH}")

if __name__ == "__main__":
    backup_mysql_schema()
