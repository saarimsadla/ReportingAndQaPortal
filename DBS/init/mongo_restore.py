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
        with open("/portal_configs/mongo_status.json", "w") as f:
            json.dump(status, f)
    except Exception as e:
        pass


MONGO_USER = os.environ.get("MONGO_INITDB_ROOT_USERNAME", "sasadla")
MONGO_PASS = os.environ.get("MONGO_INITDB_ROOT_PASSWORD", "sasadla123*")

def load_collection(dbname, file_path):
    filename = os.path.basename(file_path)
    collection = filename.replace('_data.json', '')
    print(f"Importing collection: {collection} into {dbname}")
    
    cmd1 = ["mongoimport", "--host", "localhost", "--port", "27017", "-u", MONGO_USER, "-p", MONGO_PASS, 
            "--authenticationDatabase", "admin", "--db", dbname, "--collection", collection, 
            "--type", "json", "--file", file_path, "--jsonArray",
            "--numInsertionWorkers", "4", "--batchSize", "24000"]
    
    res1 = subprocess.run(cmd1, capture_output=True, text=True)
    if res1.returncode != 0:
        cmd2 = ["mongoimport", "--host", "localhost", "--port", "27017", "-u", MONGO_USER, "-p", MONGO_PASS, 
                "--authenticationDatabase", "admin", "--db", dbname, "--collection", collection, 
                "--type", "json", "--file", file_path,
                "--numInsertionWorkers", "4", "--batchSize", "24000"]
        res2 = subprocess.run(cmd2, capture_output=True, text=True)
        if res2.returncode != 0:
            print(f"MongoImport Error for {file_path}: {res2.stderr}")

def main():
    global total_files, completed_files
    print("Starting Multi-Threaded MongoDB Data Import...")
    
    db_dirs = [d for d in glob.glob("/data/dumps/*") if os.path.isdir(d)]
    
    all_collections = []
    hurs_collections = []
    
    for db_dir in db_dirs:
        dbname = os.path.basename(db_dir)
        files = glob.glob(os.path.join(db_dir, "*_data.json"))
        for f in files:
            if dbname == "hursPortal":
                hurs_collections.append((dbname, f))
            else:
                all_collections.append((dbname, f))
                
    try:
        cores = multiprocessing.cpu_count()
    except NotImplementedError:
        cores = 2
    max_workers = max(1, cores)

    total_files = len(hurs_collections) + len(all_collections)
    update_status()

    if hurs_collections:
        print(f"Prioritizing {len(hurs_collections)} collections for hursPortal using {max_workers} threads...")
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(load_collection, db, f) for db, f in hurs_collections]
            for future in as_completed(futures):
                with status_lock:
                    completed_files += 1
                    update_status()
                
    if all_collections:
        print(f"Loading {len(all_collections)} other collections using {max_workers} threads...")
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(load_collection, db, f) for db, f in all_collections]
            for future in as_completed(futures):
                with status_lock:
                    completed_files += 1
                    update_status()

    print("MongoDB Data Import Completed!")
    
    # Final status update
    completed_files = total_files
    update_status()

if __name__ == "__main__":
    main()
