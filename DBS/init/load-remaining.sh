#!/bin/bash
set +e
echo "Starting MySQL Data Import for remaining databases..."

for db_dir in /data/dumps/cust_mlt /data/dumps/cust_xcl; do
  if [ -d "$db_dir" ]; then
    dbname=$(basename "$db_dir")
    echo "Processing MySQL database: $dbname"
    
    # Create database if not exists
    mysql -u root -proot -e "CREATE DATABASE IF NOT EXISTS \`$dbname\`;"
    
    # Run SQL scripts to create schema
    for sql_file in "$db_dir"/*.sql; do
      if [ -f "$sql_file" ]; then
        echo "Executing SQL schema: $sql_file"
        mysql -u root -proot "$dbname" < "$sql_file"
      fi
    done
    
    # Load CSV data
    for csv_file in "$db_dir"/*.csv; do
      if [ -f "$csv_file" ]; then
        filename=$(basename -- "$csv_file")
        tablename="${filename%.csv}"
        echo "Loading CSV data into table: $tablename"
        
        # Load data using LOAD DATA INFILE. Assume comma separated, optionally enclosed by quotes, ignoring header.
        mysql --local-infile=1 -u root -proot "$dbname" -e "LOAD DATA LOCAL INFILE '$csv_file' INTO TABLE \`$tablename\` FIELDS TERMINATED BY ',' ENCLOSED BY '\"' LINES TERMINATED BY '\r\n' IGNORE 1 ROWS;" || \
        mysql --local-infile=1 -u root -proot "$dbname" -e "LOAD DATA LOCAL INFILE '$csv_file' INTO TABLE \`$tablename\` FIELDS TERMINATED BY ',' ENCLOSED BY '\"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;"
      fi
    done
  fi
done
echo "MySQL Data Import Completed for remaining databases!"
