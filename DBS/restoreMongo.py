import json
import os
from pymongo import MongoClient

# Config
BACKUP_DIR = r"D:\SAARIM\PROJECTS\reporBuilds\mgDat"
processList = ["bdr", "hers", "hursPortal", "salesForce"]

# Mongo connection
client = MongoClient("mongodb://sasadla:sasadla123*@localhost:27019/?authMechanism=DEFAULT")

print("Restore Running ...")

for db_name in processList:
    db = client[db_name]
    db_backup_dir = os.path.join(BACKUP_DIR, db_name)
    if not os.path.exists(db_backup_dir):
        print(f"No backup found for DB: {db_name}, skipping...")
        continue
    
    # Step 1: Drop all collections in this DB that have backup files
    backup_files = [f for f in os.listdir(db_backup_dir) if f.endswith("_data.json")]
    for file in backup_files:
        coll_name = file.replace("_data.json", "")
        if coll_name in db.list_collection_names():
            print(f"Dropping existing collection: {db_name}.{coll_name}")
            db[coll_name].drop()
    
    # Step 2: Restore data
    print(f"Data Restore Started {db_name}")
    for file in backup_files:
        coll_name = file.replace("_data.json", "")
        coll = db[coll_name]

        data_file_path = os.path.join(db_backup_dir, file)
        with open(data_file_path, "r", encoding="utf-8") as f:
            docs = json.load(f)
            if docs:
                print(f"Inserting {len(docs)} documents into {db_name}.{coll_name}")
                coll.insert_many(docs)
            else:
                print(f"No documents found for {db_name}.{coll_name}")

    # Step 3: Restore indexes AFTER all data is loaded
    print(f"index building started {db_name}")
    for file in backup_files:
        coll_name = file.replace("_data.json", "")
        coll = db[coll_name]
        index_file_path = os.path.join(db_backup_dir, f"{coll_name}_indexes.json")
        if os.path.exists(index_file_path):
            with open(index_file_path, "r", encoding="utf-8") as f:
                indexes = json.load(f)
                for idx in indexes:
                    # Convert index key dict to list of tuples
                    keys = list(idx.get("key", {}).items())
                    if keys:
                        name = idx.get("name")
                        unique = idx.get("unique", False)
                        coll.create_index(keys, name=name, unique=unique)
                        print(f"Created index '{name}' on {db_name}.{coll_name}")

print("... Restore completed.")
