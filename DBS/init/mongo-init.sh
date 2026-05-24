#!/bin/bash
set -e
echo "Starting MongoDB Data Import using Multi-Threaded Python Script..."

# Wait for Mongo to be ready
until mongosh --host localhost -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin --eval "print(\"waited for connection\")"; do
  sleep 2
done

python3 /docker-entrypoint-initdb.d/mongo_restore.py
