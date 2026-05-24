import json
import os
import shutil
from pymongo import MongoClient

# Config
BACKUP_DIR = r"D:\SAARIM\PROJECTS\reporBuilds\mgDat"
processList = ["bdr", "hers", "hursPortal", "salesForce"]

# Mongo connection
client = MongoClient("mongodb://sasadla:sasadla123*@localhost:27019/?authMechanism=DEFAULT")


print("Backup run starting ...")

# Remove existing backup directory to start fresh
if os.path.exists(BACKUP_DIR):
    print(f"Removing existing backup directory: {BACKUP_DIR}")
    shutil.rmtree(BACKUP_DIR)

os.makedirs(BACKUP_DIR, exist_ok=True)

for db_name in processList:
    db = client[db_name]
    print(f"Running for {db_name} ...")
    db_backup_dir = os.path.join(BACKUP_DIR, db_name)
    os.makedirs(db_backup_dir, exist_ok=True)
    
    for coll_name in db.list_collection_names():
        coll = db[coll_name]
        # Backup documents
        docs = list(coll.find())
        for doc in docs:
            doc.pop("_id", None)  # remove _id to avoid issues when restoring if needed
        with open(os.path.join(db_backup_dir, f"{coll_name}_data.json"), "w", encoding="utf-8") as f:
            json.dump(docs, f, default=str, indent=4)
        
        # Backup indexes
        indexes = list(coll.list_indexes())
        indexes_data = []
        for idx in indexes:
            idx_dict = dict(idx)
            if "_id_" in idx_dict.get("name", ""):
                continue  # skip default _id index
            indexes_data.append(idx_dict)
        with open(os.path.join(db_backup_dir, f"{coll_name}_indexes.json"), "w", encoding="utf-8") as f:
            json.dump(indexes_data, f, default=str, indent=4)

print(f"... Backup completed at {BACKUP_DIR}")
