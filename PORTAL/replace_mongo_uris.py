import os
import re

directory = r"D:\SAARIM\PROJECTS\reporBuilds\ReportingAndQaPortal\PORTAL"

new_uri = 'mongodb://sasadla:sasadla123*@host.docker.internal:27017/?authSource=admin&authMechanism=DEFAULT'
new_go_uri = 'mongodb://sasadla:sasadla123*@host.docker.internal:27017/?authSource=admin'

old_pattern = re.compile(r'mongodb://sasadla:sasadla123*@host.docker.internal:27017/?authSource=admin&authMechanism=DEFAULT"\']+')

count = 0
for root, dirs, files in os.walk(directory):
    for file in files:
        if file.endswith(('.py', '.go', '.php')):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if old_pattern.search(content):
                    replacement = new_go_uri if file.endswith('.go') else new_uri
                    new_content = old_pattern.sub(replacement, content)
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"Updated {filepath}")
                    count += 1
            except Exception as e:
                print(f"Error processing {filepath}: {e}")

print(f"Done. Updated {count} files.")
