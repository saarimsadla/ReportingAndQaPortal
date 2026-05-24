import os
import subprocess
import glob
import multiprocessing
import threading
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

status_lock = threading.Lock()
total_files = 0
completed_files = 0

def update_status():
    status = {
        "total": total_files,
        "completed": completed_files,
        "status": "completed" if completed_files == total_files and total_files > 0 else "initializing"
    }
    try:
        with open("/portal_configs/mysql_status.json", "w") as f:
            json.dump(status, f)
    except Exception as e:
        pass


MYSQL_PASS = os.environ.get("MYSQL_ROOT_PASSWORD", "root")

def run_cmd(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        if "already exists" not in result.stderr:
            print(f"Error executing {' '.join(cmd)}: {result.stderr}")
    return result

def load_sql(dbname, sql_file):
    print(f"Executing SQL schema: {sql_file}")
    with open(sql_file, 'r') as f:
        cmd = ["mysql", "-h", "127.0.0.1", "--port=3308", "-u", "root", f"-p{MYSQL_PASS}", dbname]
        result = subprocess.run(cmd, stdin=f, capture_output=True, text=True)
        if result.returncode != 0 and "already exists" not in result.stderr:
            print(f"SQL Error in {sql_file}: {result.stderr}")

def load_csv(dbname, csv_file):
    filename = os.path.basename(csv_file)
    tablename = filename.replace('.csv', '')
    print(f"Loading CSV data into table: {tablename}")
    
    # Try with \r\n
    query1 = f"SET autocommit=0; SET unique_checks=0; SET foreign_key_checks=0; LOAD DATA LOCAL INFILE '{csv_file}' INTO TABLE `{tablename}` FIELDS TERMINATED BY ',' ENCLOSED BY '\"' LINES TERMINATED BY '\\r\\n' IGNORE 1 ROWS; COMMIT;"
    cmd1 = ["mysql", "--local-infile=1", "-h", "127.0.0.1", "--port=3308", "-u", "root", f"-p{MYSQL_PASS}", dbname, "-e", query1]
    res1 = subprocess.run(cmd1, capture_output=True, text=True)
    
    if res1.returncode != 0:
        # Fallback to \n
        query2 = f"SET autocommit=0; SET unique_checks=0; SET foreign_key_checks=0; LOAD DATA LOCAL INFILE '{csv_file}' INTO TABLE `{tablename}` FIELDS TERMINATED BY ',' ENCLOSED BY '\"' LINES TERMINATED BY '\\n' IGNORE 1 ROWS; COMMIT;"
        cmd2 = ["mysql", "--local-infile=1", "-h", "127.0.0.1", "--port=3308", "-u", "root", f"-p{MYSQL_PASS}", dbname, "-e", query2]
        res2 = subprocess.run(cmd2, capture_output=True, text=True)
        if res2.returncode != 0:
            print(f"CSV Error in {csv_file}: {res2.stderr}")

def process_db(db_dir):
    dbname = os.path.basename(db_dir)
    print(f"Processing MySQL database: {dbname}")
    
    run_cmd(["mysql", "-h", "127.0.0.1", "--port=3308", "-u", "root", f"-p{MYSQL_PASS}", "-e", f"CREATE DATABASE IF NOT EXISTS `{dbname}`;"])
    
    sql_files = glob.glob(os.path.join(db_dir, "*.sql"))
    for sql_file in sql_files:
        load_sql(dbname, sql_file)
        
    return dbname, glob.glob(os.path.join(db_dir, "*.csv"))

def main():
    global total_files, completed_files
    print("Starting Multi-Threaded MySQL Data Import...")
    
    run_cmd(["mysql", "-h", "127.0.0.1", "--port=3308", "-u", "root", f"-p{MYSQL_PASS}", "-e", "SET GLOBAL local_infile=1;"])
    run_cmd(["mysql", "-h", "127.0.0.1", "--port=3308", "-u", "root", f"-p{MYSQL_PASS}", "-e", "CREATE USER IF NOT EXISTS 'sasadla'@'%' IDENTIFIED BY 'sasadla123*'; GRANT ALL PRIVILEGES ON *.* TO 'sasadla'@'%'; FLUSH PRIVILEGES;"])
    
    db_dirs = [d for d in glob.glob("/data/dumps/*") if os.path.isdir(d)]
    all_csvs = []
    
    for db_dir in db_dirs:
        dbname, csvs = process_db(db_dir)
        for c in csvs:
            all_csvs.append((dbname, c))
            
    # Calculate optimal workers
    try:
        cores = multiprocessing.cpu_count()
    except NotImplementedError:
        cores = 2
    max_workers = min(32, cores * 2)
    
    print(f"Loading {len(all_csvs)} CSV files using {max_workers} threads...")
    
    total_files = len(all_csvs)
    update_status()
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(load_csv, dbname, csv_file) for dbname, csv_file in all_csvs]
        for future in as_completed(futures):
            with status_lock:
                completed_files += 1
                update_status()
            
    print("MySQL Data Import Completed!")
    
    # Final status update just in case
    completed_files = total_files
    update_status()

if __name__ == "__main__":
    main()
