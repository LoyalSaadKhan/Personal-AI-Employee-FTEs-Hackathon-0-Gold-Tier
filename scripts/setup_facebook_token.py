#!/usr/bin/env python3
"""
Facebook Token Helper - Gold Tier AI Employee

Helps you get a fresh Facebook access token.

Usage:
    python setup_facebook_token.py
"""

import webbrowser
import json
from pathlib import Path

def main():
    print("=" * 70)
    print("Facebook Access Token Setup")
    print("=" * 70)
    print()
    
    # Step 1: Open Facebook Graph Explorer
    print("Step 1: Opening Facebook Graph Explorer...")
    print("URL: https://developers.facebook.com/tools/explorer/")
    webbrowser.open('https://developers.facebook.com/tools/explorer/')
    
    print()
    print("Step 2: In the Graph Explorer:")
    print("  a) Click 'Get Token' button")
    print("  b) Select 'Get Page Access Token'")
    print("  c) Select your Facebook Page from the list")
    print("  d) Grant these permissions:")
    print("     - pages_manage_posts")
    print("     - pages_read_engagement")
    print("     - pages_read_user_content")
    print("  e) Click 'Continue' and approve")
    print("  f) Copy the generated access token")
    print()
    
    # Step 3: Get token from user
    token = input("Step 3: Paste your access token here: ").strip()
    
    if not token:
        print("❌ No token provided. Exiting.")
        return
    
    # Step 4: Get Page ID
    print()
    page_id = input("Step 4: Enter your Facebook Page ID (or press Enter to get it from token): ").strip()
    
    if not page_id:
        print()
        print("To find your Page ID:")
        print("  1. Go to your Facebook Page")
        print("  2. Click 'About'")
        print("  3. Find 'Page ID' (a number like 123456789012345)")
        print()
        page_id = input("Enter your Page ID: ").strip()
    
    # Step 5: Find vault
    print()
    print("Step 5: Locating vault...")
    
    vault_paths = [
        Path('./AI_Employee_Vault'),
        Path.home() / 'AI_Employee_Vault',
        Path('../AI_Employee_Vault')
    ]
    
    vault_path = None
    for path in vault_paths:
        if path.exists():
            vault_path = path
            break
    
    if not vault_path:
        vault_path = Path('./AI_Employee_Vault')
        print(f"Using default path: {vault_path}")
    else:
        print(f"✓ Found vault: {vault_path}")
    
    # Step 6: Save config
    config_folder = vault_path / '.facebook'
    config_folder.mkdir(parents=True, exist_ok=True)
    
    config = {
        "page_id": page_id,
        "access_token": token,
        "check_interval": 60,
        "priority_keywords": ["urgent", "asap", "invoice", "payment", "pricing", "buy"]
    }
    
    config_file = config_folder / 'config.json'
    config_file.write_text(json.dumps(config, indent=2))
    
    print()
    print("=" * 70)
    print("✅ Facebook configuration saved!")
    print("=" * 70)
    print()
    print(f"Config file: {config_file}")
    print()
    print("Now run the Facebook watcher:")
    print(f"  python scripts/watchers/facebook_watcher.py {vault_path} 60")
    print()
    print("Note: This token expires in ~1 hour.")
    print("For a long-lived token (60 days), visit:")
    print("https://developers.facebook.com/tools/debug/access_token/")
    print()

if __name__ == '__main__':
    main()
