import pymysql

# Database connection settings
config = {
    "host": "localhost",       # or "127.0.0.1"
    "user": "root",            # default for XAMPP
    "password": "",            # default is blank
    "database": "cust_mt",      # change to your database name
    "charset": "utf8mb4",      # recommended
    "cursorclass": pymysql.cursors.DictCursor
}

try:
    # Connect to MySQL
    connection = pymysql.connect(**config)
    print("✅ Connected to MySQL successfully!")

    with connection.cursor() as cursor:
        # Example query (change 'users' to your table name)
        sql = "SELECT * FROM ami_normalized_usage LIMIT 5"
        cursor.execute(sql)
        results = cursor.fetchall()

        if results:
            print("\n📊 Query Results:")
            for row in results:
                print(row)
        else:
            print("No rows found.")

except pymysql.MySQLError as e:
    print("❌ MySQL Error:", e)

finally:
    if 'connection' in locals() and connection.open:
        connection.close()
        print("🔒 Connection closed.")
