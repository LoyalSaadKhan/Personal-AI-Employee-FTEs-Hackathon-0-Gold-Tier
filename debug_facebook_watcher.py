#!/usr/bin/env python3
"""Debug Facebook Watcher Config Loading"""

import json
from pathlib import Path

print("=" * 60)
print("Facebook Watcher Config Debug")
print("=" * 60)
print()

config_paths = [
    Path('./AI_Employee_Vault/.facebook/config.json'),
    Path('./AI_Employee_Vault/.facebook_config.json'),
    Path.home() / '.facebook_config.json'
]

for config_path in config_paths:
    print(f'Checking: {config_path}')
    print(f'  Exists: {config_path.exists()}')
    if config_path.exists():
        print(f'  ✓ Found!')
        config = json.loads(config_path.read_text())
        print(f'  test_mode: {config.get("test_mode")}')
        page_id = config.get("page_id", "")
        print(f'  page_id: {page_id[:20] if page_id else ""}...')
        token = config.get("access_token", "")
        print(f'  token length: {len(token)}')
        break
    else:
        print(f'  ✗ Not found')
    print()

print()
print("=" * 60)
print("Now testing watcher initialization...")
print("=" * 60)
print()

from scripts.watchers.facebook_watcher import FacebookWatcher

watcher = FacebookWatcher('./AI_Employee_Vault', 30, test_mode=False)

print(f"watcher.test_mode = {watcher.test_mode}")
print(f"watcher.page_id = {watcher.page_id}")
print(f"watcher.access_token (length) = {len(watcher.access_token)}")
print()

if watcher.test_mode:
    print("⚠️  WATCHER IS IN TEST MODE!")
else:
    print("✓ WATCHER IS IN API MODE!")
    print("  Calling check_for_updates()...")
    items = watcher.check_for_updates()
    print(f"  Items returned: {len(items)}")
    for item in items:
        print(f"    - {item.get('type')}: {item.get('data', {}).get('id', 'N/A')[:20]}")

print()
print("=" * 60)
