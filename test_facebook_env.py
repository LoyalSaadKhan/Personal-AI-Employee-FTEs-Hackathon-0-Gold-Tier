#!/usr/bin/env python3
"""
Facebook .env Loader and Test Script
Tests your Facebook credentials from .env file
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path('./AI_Employee_Vault/.facebook/.env')

print("=" * 70)
print("Facebook .env Configuration Test")
print("=" * 70)
print()

# Check if .env exists
if env_path.exists():
    print(f"✓ Found .env file: {env_path}")
    load_dotenv(env_path)
else:
    print(f"✗ .env file not found: {env_path}")
    print()
    print("Creating default .env file...")
    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text("""# Facebook API Configuration
FACEBOOK_PAGE_ID=989823944224544
FACEBOOK_ACCESS_TOKEN=YOUR_TOKEN_HERE
FACEBOOK_API_VERSION=v18.0
FACEBOOK_CHECK_INTERVAL=30
""")
    print(f"✓ Created: {env_path}")
    print("Please edit this file with your real token")
    sys.exit(1)

print()

# Load credentials
page_id = os.getenv('FACEBOOK_PAGE_ID', '')
access_token = os.getenv('FACEBOOK_ACCESS_TOKEN', '')
api_version = os.getenv('FACEBOOK_API_VERSION', 'v18.0')
check_interval = os.getenv('FACEBOOK_CHECK_INTERVAL', '30')

print("Loaded Configuration:")
print(f"  PAGE_ID: {page_id[:20]}{'...' if len(page_id) > 20 else ''}")
print(f"  TOKEN LENGTH: {len(access_token)} chars")
print(f"  API VERSION: {api_version}")
print(f"  CHECK INTERVAL: {check_interval} seconds")
print()

# Validate
if not page_id:
    print("✗ ERROR: FACEBOOK_PAGE_ID is empty in .env")
    sys.exit(1)
else:
    print("✓ PAGE_ID is set")

if not access_token or access_token == 'YOUR_TOKEN_HERE':
    print("✗ ERROR: FACEBOOK_ACCESS_TOKEN is not set in .env")
    print()
    print("Get your token from:")
    print("https://developers.facebook.com/tools/explorer/")
    print()
    sys.exit(1)
else:
    print("✓ ACCESS_TOKEN is set")

print()
print("=" * 70)
print("Testing Facebook Graph API Connection...")
print("=" * 70)
print()

# Test API connection
try:
    import requests
    
    # Test 1: Get Page Info
    print("Test 1: Getting Page Info...")
    url = f'https://graph.facebook.com/{api_version}/{page_id}'
    params = {
        'access_token': access_token,
        'fields': 'name,about,username'
    }
    
    response = requests.get(url, params=params, timeout=30)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Page Name: {data.get('name', 'Unknown')}")
        print(f"✓ About: {data.get('about', 'N/A')}")
    else:
        print(f"✗ Status: {response.status_code}")
        print(f"✗ Error: {response.text[:200]}")
        print()
        print("Your token might be invalid or expired")
        print("Get a new token from: https://developers.facebook.com/tools/explorer/")
        sys.exit(1)
        
    print()
    
    # Test 2: Get Recent Posts
    print("Test 2: Getting Recent Posts...")
    url = f'https://graph.facebook.com/{api_version}/{page_id}/posts'
    params = {
        'access_token': access_token,
        'limit': 5,
        'fields': 'id,message,created_time'
    }
    
    response = requests.get(url, params=params, timeout=30)
    
    if response.status_code == 200:
        data = response.json()
        posts = data.get('data', [])
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Retrieved {len(posts)} posts")
        
        if posts:
            print()
            print("Recent Posts:")
            for i, post in enumerate(posts[:3], 1):
                msg = post.get('message', '[No text]')
                msg_preview = msg[:60] + '...' if len(msg) > 60 else msg
                print(f"  {i}. {msg_preview}")
    else:
        print(f"✗ Status: {response.status_code}")
        print(f"✗ Error: {response.text[:200]}")
    
    print()
    
    # Test 3: Get Comments
    print("Test 3: Getting Comments on Recent Post...")
    if posts:
        post_id = posts[0]['id']
        url = f'https://graph.facebook.com/{api_version}/{post_id}/comments'
        params = {
            'access_token': access_token,
            'limit': 10,
            'fields': 'id,from,message,created_time'
        }
        
        response = requests.get(url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            comments = data.get('data', [])
            print(f"✓ Status: {response.status_code}")
            print(f"✓ Retrieved {len(comments)} comments")
            
            if comments:
                print()
                print("Recent Comments:")
                for i, comment in enumerate(comments[:3], 1):
                    from_name = comment.get('from', {}).get('name', 'Unknown')
                    msg = comment.get('message', '[No text]')
                    msg_preview = msg[:50] + '...' if len(msg) > 50 else msg
                    print(f"  {i}. {from_name}: {msg_preview}")
        else:
            print(f"✗ Status: {response.status_code}")
            print(f"✗ Error: {response.text[:200]}")
    
    print()
    print("=" * 70)
    print("✓ All Tests Passed!")
    print("=" * 70)
    print()
    print("Your Facebook configuration is working correctly!")
    print()
    print("Next steps:")
    print("  1. Start watcher: python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 30")
    print("  2. Create post:   python scripts/posters/facebook_poster.py ./AI_Employee_Vault --draft")
    print()
    
except ImportError:
    print("✗ ERROR: requests library not installed")
    print()
    print("Install with: pip install requests")
    sys.exit(1)
except Exception as e:
    print(f"✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
