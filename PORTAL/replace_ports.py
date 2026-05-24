import os
import re

directories = [
    r"D:\SAARIM\PROJECTS\reporBuilds\ReportingAndQaPortal\PORTAL",
    r"D:\SAARIM\PROJECTS\reporBuilds\ReportingAndQaPortal\DBS"
]

mongo_pattern = re.compile(r'mongodb://([^@]+)@((?:host.docker.internal|localhost)):27017')
mysql_pattern = re.compile(r'"host":\s*"host.docker.internal",')
pymysql_connect_pattern = re.compile(r'pymysql\.connect\(\s*host\s*=\s*(?:db\["host"\]|db\.get\("host"\)),')
pymysql_connect_pattern_alt = re.compile(r'pymysql\.connect\(')

count = 0
for directory in directories:
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(('.py', '.go', '.php', '.json', '.txt')):
                if "replace_ports.py" in file or "replace_mongo_uris.py" in file:
                    continue
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    original_content = content
                    
                    # Update Mongo ports (27017 -> 27019)
                    content = mongo_pattern.sub(r'mongodb://\1@\2:27019', content)
                    
                    # Update MySQL configs and connect calls
                    # For mysql_databases arrays, we add "port": 3308
                    if file in ('mysql_query.py', 'mysql_query2.py', 'generateSamples2Less_samples.py', 'generateSamples2.py'):
                        content = re.sub(r'("host":\s*"host.docker.internal",)', r'\1\n        "port": 3308,', content)
                        # And update pymysql.connect to include port
                        content = re.sub(r'pymysql\.connect\(', r'pymysql.connect(port=db.get("port", 3306), ', content)
                    
                    if content != original_content:
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(content)
                        print(f"Updated ports in {filepath}")
                        count += 1
                except Exception as e:
                    print(f"Error processing {filepath}: {e}")

print(f"Done. Updated {count} files.")
