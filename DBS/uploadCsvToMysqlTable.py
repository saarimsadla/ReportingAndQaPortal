import os
import csv
import pymysql
import re
from io import StringIO
import shutil



# === CONFIG ===
CSV_DIR_PATH = r"D:\SAARIM\PROJECTS\reporBuilds\msql_dat\e"  # directory containing your TXT files

cts = 1


# Database connection settings
config = {
    "host": "localhost",
    "user": "sasadla",
    "password": "sasadla123*",
    "database": "cust_ent",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}


# Mapping of table → file
#

TableToFileMap = {
    "ami_normalized_usage": "ANU_251015.txt",
    "bill_history_raw": "BHR_251015.txt",
    "data_processing_log": "dpl_251015.txt",
    "exclude_from_cohort": "EFC_251015.txt",
    "hurs_cohort_details": "HCD_251015.txt",
    "hurs_customer_exclusions": "HCE_251015.txt",
    "hurs_customer_exclusion_types": "HCET_251015.txt",
    "hurs_runned_controls": "HRCt_251015.txt",
    "hurs_runned_cohorts": "HRC_251015.txt",
    "hurs_runned_reports": "HRR_251015.txt",
    "logins_buildings_units": "LBU_251015.txt",
    "login": "LGN_251015.txt",
    "points_expired": "PE_251015.txt",
    "points_redeemed_or_transferred": "PROT_251015.txt",
    "points": "PT_251015.txt",
    "segment_flags": "SF_251015.txt",
    "sftp_data_log": "sftp_251015.txt",
    "sqft": "SQFT_251015.txt",
    "timeline_items": "TI_251015.txt",
    "vendors_plans_units": "VPU_251015.txt",
    "ytb_fuel_price": "YFP_251015.txt",
    "ytb_gui_client": "YTB_251015.txt",
    "ytb_gen_screen": "YTG_251015.txt",
    "opwr_waves": "OW_251015.txt",
    "data_files_received": "DFR_251015.txt"
}

'''
TableToFileMap = {
    "login": "LGN_251015.txt"
}
'''

# Reverse lookup map (file → table)
FileToTableMap = {v: k for k, v in TableToFileMap.items()}

'''
def insert_file_to_table(cursor, file_path, table_name):
    """Read a tab-separated file and insert rows into the corresponding table."""
    with open(file_path, newline='', encoding='utf-8') as txtfile:
        reader = csv.reader(txtfile, delimiter='\t')
        headers = next(reader)
        headers = [h.strip() for h in headers]

        placeholders = ", ".join(["%s"] * len(headers))
        columns = ", ".join([f"`{col}`" for col in headers])
        insert_query = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"

        row_count = 0
        for row in reader:
            if not any(row):
                continue
            row = [val.strip() if isinstance(val, str) else val for val in row]
            cursor.execute(insert_query, row)
            row_count += 1
            if row_count % 100 == 0:
                connection.commit()

        connection.commit()
        print(f"✅ Inserted {row_count} rows into `{table_name}` from `{os.path.basename(file_path)}`")
'''
'''
def insert_file_to_table(cursor, connection, file_path, table_name):
    """Read a tab-separated file and insert rows into the given table, logging any bad rows."""

    file_path = os.path.abspath(file_path)
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return

    log_file = os.path.join(
        os.path.dirname(file_path),
        f"bad_rows_{os.path.basename(file_path).replace('.txt', '')}.log"
    )

    for enc in ['utf-8-sig', 'utf-16', 'latin1']:
        try:
            with open(file_path, newline='', encoding=enc) as txtfile, open(log_file, "w", encoding="utf-8") as log:
                reader = csv.reader(txtfile, delimiter='\t')
                headers = next(reader, None)
                if not headers:
                    raise ValueError("No headers found")

                headers = [h.strip() for h in headers]
                placeholders = ", ".join(["%s"] * len(headers))
                num_cols = len(headers)
                columns = ", ".join([f"`{col}`" for col in headers])
                insert_query = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"

                print(f"🗂 Processing {os.path.basename(file_path)} → {table_name}")
                log.write(f"Bad rows log for {os.path.basename(file_path)}\n")
                log.write(f"Table: {table_name}\n\n")

                row_count = 0
                bad_rows = 0

                for line_num, row in enumerate(reader, start=2):  # header is line 1
                    if not any(row):
                        continue
                    row = [val.strip() if isinstance(val, str) else val for val in row]

                    try:
                        if len(row) != len(headers):
                            raise ValueError(f"Column mismatch ({len(row)} vs {len(headers)})")

                        cursor.execute(insert_query, row)
                        row_count += 1
                        if row_count % 100 == 0:
                            connection.commit()

                    except Exception as ex:
                        bad_rows += 1
                        error_msg = f"❌ Line {line_num}: {ex}\n   → Row: {row}\n"
                        #print(error_msg.strip())
                        log.write(error_msg + "\n")

                connection.commit()
                print(f"✅ Inserted {row_count} rows into `{table_name}` ({bad_rows} bad rows logged to {os.path.basename(log_file)})")
                return  # success

        except UnicodeDecodeError:
            continue
        except ValueError as e:
            print(f"⚠️ {file_path}: {e}")
            return
        except Exception as ex:
            print(f"❌ Error processing {file_path}: {ex}")
            return

    print(f"⚠️ Could not read file with any encoding: {file_path}")
'''


def insert_file_to_table(cursor, connection, file_path, table_name):
    global CSV_DIR_PATH, cts
    """Read a tab-separated file and insert rows into the given table, 
    logging any bad rows. Special handling for TI_251015.txt (HTML merging)."""

    file_path = os.path.abspath(file_path)
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return

    base_name = os.path.basename(file_path)

    # --- Setup logs folder ---
    log_dir = os.path.join(CSV_DIR_PATH, "logs")

    if cts <= 1:
        # Remove existing logs folder (if any)
        if os.path.exists(log_dir):
            shutil.rmtree(log_dir)
        
        cts = cts + 1

    # Recreate logs folder
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(
        log_dir,
        f"bad_rows_{base_name.replace('.txt', '')}.log"
    )


    # ✅ Special handling for TI_251015.txt only
    if base_name.lower() == "ti_251015.txt":
        for enc in ['utf-8-sig', 'utf-16', 'latin1']:
            try:
                with open(file_path, "r", encoding=enc, errors="replace") as f:
                    lines = f.readlines()

                print(f"🗂 Processing {base_name} → {table_name}")
                with open(log_file, "w", encoding="utf-8") as log:
                    log.write(f"Bad rows log for {base_name}\n")
                    log.write(f"Table: {table_name}\n\n")

                    header_line = lines[0].rstrip("\n\r")  # only remove newline, keep trailing tabs
                    headers = header_line.split("\t")

                    num_cols = len(headers)
                    placeholders = ", ".join(["%s"] * num_cols)
                    columns = ", ".join([f"`{col}`" for col in headers])
                    insert_query = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"

                    records = []
                    buffer = ""
                    for line in lines[1:]:
                        line_stripped = line.strip("\n\r")

                        # Detect new record start (starts with an integer ID)
                        if re.match(r"^\d+\t", line_stripped):
                            if buffer:
                                records.append(buffer)
                            buffer = line_stripped
                        else:
                            buffer += " " + line_stripped  # Merge HTML continuation lines

                    if buffer:
                        records.append(buffer)

                    inserted = 0
                    bad = 0

                    for idx, record in enumerate(records, start=2):
                        try:
                            row = next(csv.reader([record], delimiter="\t"))
                            if len(row) != num_cols:
                                raise ValueError(f"Column mismatch ({len(row)} vs {num_cols})")

                            cursor.execute(insert_query, row)
                            inserted += 1
                            if inserted % 100 == 0:
                                connection.commit()
                        except Exception as ex:
                            bad += 1
                            log.write(f"❌ Line {idx}: {ex}\n   → {record[:300]}...\n\n")

                    connection.commit()
                    print(f"✅ Inserted {inserted} rows into `{table_name}` ({bad} bad rows logged to {os.path.basename(log_file)})")
                    return

            except UnicodeDecodeError:
                continue
            except Exception as ex:
                print(f"❌ Error processing {file_path}: {ex}")
                return

        print(f"⚠️ Could not read file with any encoding: {file_path}")
        return

    # ✅ Default handling for all other files
    for enc in ['utf-8-sig', 'utf-16', 'latin1']:
        try:
            with open(file_path, newline='', encoding=enc) as txtfile, open(log_file, "w", encoding="utf-8") as log:
                reader = csv.reader(txtfile, delimiter='\t')
                headers = next(reader, None)
                if not headers:
                    raise ValueError("No headers found")

                headers = [h.strip() for h in headers]
                placeholders = ", ".join(["%s"] * len(headers))
                num_cols = len(headers)
                columns = ", ".join([f"`{col}`" for col in headers])
                insert_query = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"

                print(f"🗂 Processing {base_name} → {table_name}")
                log.write(f"Bad rows log for {base_name}\n")
                log.write(f"Table: {table_name}\n\n")

                row_count = 0
                bad_rows = 0

                for line_num, row in enumerate(reader, start=2):  # header is line 1
                    if not any(row):
                        continue
                    row = [val.strip() if isinstance(val, str) else val for val in row]

                    # ✅ Convert "NULL" or empty string to None
                    if os.path.basename(file_path) in ["PE_251015.txt","PROT_251015.txt","LBU_251015.txt","SQFT_251015.txt"]:
                        # ✅ Convert invalid or placeholder values to None
                        row = [
                            None if val in ("NULL", "", "null", "None", "0000-00-00 00:00:00") else val
                            for val in row
                        ]
                    
                    #YTB_251015.txt
                    if os.path.basename(file_path) == "YTB_251015.txt":
                        for i, col_name in enumerate(headers):
                            val = row[i]
                            if col_name == "last_update" and val in ("0000-00-00","0000-00-00 00:00:00", "NULL", "", "null", "None"):
                                row[i] = None
                            else:
                                row[i] = val
                    
                    #YTG_251015.txt
                    if os.path.basename(file_path) == "YTG_251015.txt":
                        for i, col_name in enumerate(headers):
                            val = row[i]
                            if col_name == "size" and val in ("0000-00-00","0000-00-00 00:00:00", "NULL", "", "null", "None"):
                                row[i] = 0
                            else:
                                row[i] = val

                    #YFP_251015.txt
                    if os.path.basename(file_path) == "YFP_251015.txt":
                        for i, col_name in enumerate(headers):
                            val = row[i]
                            if col_name in ("tier", "factor", "price") and val in ("0000-00-00 00:00:00", "NULL", "", "null", "None"):
                                row[i] = 0
                            elif col_name == "date" and val in ("0000-00-00","0000-00-00 00:00:00", "NULL", "", "null", "None"):
                                row[i] = '2013-06-25'
                            else:
                                row[i] = val

                    
                    if os.path.basename(file_path) in ["VPU_251015.txt"]:
                        # ✅ Convert invalid or placeholder values to None
                        row = [
                            0 if val in ("NULL", "", "null", "None", "0000-00-00 00:00:00", "0000-00-00") else val
                            for val in row
                        ]


                    final_row = row


                    try:
                        
                        if len(final_row) != len(headers):
                            raise ValueError(f"Column mismatch ({len(final_row)} vs {len(headers)})")

                        cursor.execute(insert_query, final_row)

                        row_count += 1
                        if row_count % 100 == 0:
                            connection.commit()

                    except Exception as ex:
                        bad_rows += 1
                        error_msg = f"❌ Line {line_num}: {ex}\n   → Row: {row}\n"
                        log.write(error_msg + "\n")

                connection.commit()
                print(f"✅ Inserted {row_count} rows into `{table_name}` ({bad_rows} bad rows logged to {os.path.basename(log_file)})")
                return  # success

        except UnicodeDecodeError:
            continue
        except ValueError as e:
            print(f"⚠️ {file_path}: {e}")
            return
        except Exception as ex:
            print(f"❌ Error processing {file_path}: {ex}")
            return

    print(f"⚠️ Could not read file with any encoding: {file_path}")


# run code here
try:
    connection = pymysql.connect(**config)
    print("✅ Connected to MySQL successfully!")

    with connection.cursor() as cursor:
        # List all files in directory
        files_in_dir = [f for f in os.listdir(CSV_DIR_PATH) if f.endswith(".txt")]

        print(f"📂 Found {len(files_in_dir)} .txt files in directory")

        for filename in files_in_dir:
            file_path = os.path.join(CSV_DIR_PATH, filename)

            if filename in FileToTableMap:
                table_name = FileToTableMap[filename]
                print(f"➡️  Processing {filename} → {table_name}")
                insert_file_to_table(cursor, connection, file_path, table_name)
            else:
                print(f"⚠️ File not found in TableToFileMap: {filename}")

except FileNotFoundError as e:
    print(f"❌ File not found: {e}")
except pymysql.MySQLError as e:
    print("❌ MySQL Error:", e)
except Exception as ex:
    print("⚠️ Unexpected Error:", ex)
finally:
    if 'connection' in locals() and connection.open:
        connection.close()
        print("🔒 Connection closed.")

