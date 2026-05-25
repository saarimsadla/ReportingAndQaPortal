import os

for root, dirs, files in os.walk('PORTAL'):
    for file in files:
        if file.endswith(('.py', '.go', '.php', '.html')) and file != 'revert_host_internal.py':
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            original_content = content
            
            # Revert MongoDB URIs
            content = content.replace('host.docker.internal:27019', 'mongo_db:27019')
            # Revert MySQL configs
            content = content.replace("'host': 'host.docker.internal'", "'host': 'mysql_db'")
            content = content.replace('"host": "host.docker.internal"', '"host": "mysql_db"')
            
            if content != original_content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f'Reverted {filepath}')
