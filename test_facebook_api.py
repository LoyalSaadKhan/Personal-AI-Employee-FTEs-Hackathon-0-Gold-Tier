#!/usr/bin/env python3
"""Test Facebook Graph API Connection"""

import requests

page_id = '989823944224544'
access_token = 'EAALGArUltjIBREbBJ2aBwj52uy8wpzrJ9iTsmF9MZC3UcRuoxYzAzcseKwVZAbWsUwzKizaZBsOCTgFpvCSz5oRJLMISRuE5oCzz6ubEZBqPwtTA4ZCRVnO3TWkoIIV28SZB4GE86vFedBHfudJUzgZCHmegZCfdl4nhHYgnjF0cP8csgogxcR0nN4tPZB3lnzWqJmjCv2uA01Ql9g02MfK1eZA98t3zbuA5ZBTR0TNqrGV'

print('=' * 60)
print('Facebook Graph API Connection Test')
print('=' * 60)
print()

# Test 1: Get Page Info
print('Test 1: Getting Page Info...')
url = f'https://graph.facebook.com/v18.0/{page_id}'
params = {
    'access_token': access_token,
    'fields': 'name,about,username'
}

try:
    response = requests.get(url, params=params, timeout=30)
    print(f'Status: {response.status_code}')
    
    if response.status_code == 200:
        data = response.json()
        print(f'✓ Page Name: {data.get("name", "Unknown")}')
        print(f'✓ Username: {data.get("username", "N/A")}')
    else:
        print(f'✗ Error: {response.text[:200]}')
except Exception as e:
    print(f'✗ Exception: {e}')

print()

# Test 2: Get Posts
print('Test 2: Getting Recent Posts...')
url = f'https://graph.facebook.com/v18.0/{page_id}/posts'
params = {
    'access_token': access_token,
    'limit': 5,
    'fields': 'id,message,created_time'
}

try:
    response = requests.get(url, params=params, timeout=30)
    print(f'Status: {response.status_code}')
    
    if response.status_code == 200:
        data = response.json()
        posts = data.get('data', [])
        print(f'✓ Retrieved {len(posts)} posts')
        for i, post in enumerate(posts[:3], 1):
            msg = post.get('message', '[No text]')[:60]
            print(f'  {i}. {msg}...')
    else:
        print(f'✗ Error: {response.text[:200]}')
except Exception as e:
    print(f'✗ Exception: {e}')

print()
print('=' * 60)
print('Test Complete')
print('=' * 60)
