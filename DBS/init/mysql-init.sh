#!/bin/bash
set +e
echo "Starting MySQL Data Import using Multi-Threaded Python Script..."

# Wait for MySQL to be ready
until mysql -u root -p"$MYSQL_ROOT_PASSWORD" -e "SELECT 1" > /dev/null 2>&1; do
  sleep 2
done

python3 /docker-entrypoint-initdb.d/mysql_restore.py
