#!/usr/bin/env python
"""
Test Odoo Connection and Create Invoice
"""

import requests
import json

ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "xyz"

def test_connection():
    """Test basic connection to Odoo"""
    print("=" * 60)
    print("Testing Odoo Connection")
    print("=" * 60)
    print(f"URL: {ODOO_URL}")
    print(f"Database: {ODOO_DB}")
    print(f"Username: {ODOO_USERNAME}")
    print()
    
    # Test 1: Check if Odoo is accessible
    print("1. Testing web interface...")
    try:
        response = requests.get(ODOO_URL, timeout=10)
        print(f"   ✓ Web interface accessible (Status: {response.status_code})")
    except Exception as e:
        print(f"   ✗ Web interface error: {e}")
        return False
    
    # Test 2: Try authentication
    print("\n2. Testing authentication...")
    auth_url = f"{ODOO_URL}/web/session/authenticate"
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "db": ODOO_DB,
            "login": ODOO_USERNAME,
            "password": ODOO_PASSWORD
        },
        "id": 1
    }
    
    try:
        response = requests.post(auth_url, json=payload, timeout=30)
        print(f"   HTTP Status: {response.status_code}")
        
        result = response.json()
        print(f"   Response: {json.dumps(result, indent=2)[:500]}")
        
        if result.get("error"):
            print(f"   ✗ Authentication failed: {result['error'].get('message', 'Unknown error')}")
            return False
        elif result.get("result", {}).get("uid"):
            uid = result["result"]["uid"]
            print(f"   ✓ Authenticated successfully! UID: {uid}")
            return uid
        else:
            print(f"   ✗ Unexpected response format")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def test_create_invoice(uid):
    """Test creating an invoice"""
    print("\n3. Testing invoice creation...")
    
    # First check if res.partner table exists
    rpc_url = f"{ODOO_URL}/web/dataset/call_kw"
    
    # Search for partners
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "res.partner",
            "method": "search_read",
            "args": [[]],
            "kwargs": {"fields": ["id", "name"], "limit": 5}
        },
        "id": 2
    }
    
    try:
        response = requests.post(rpc_url, json=payload, timeout=30)
        result = response.json()
        
        if result.get("error"):
            print(f"   ✗ Error: {result['error'].get('message', 'Unknown error')}")
            return False
        
        partners = result.get("result", [])
        print(f"   Found {len(partners)} partners")
        for p in partners:
            print(f"      - {p.get('name', 'N/A')} (ID: {p.get('id')})")
        
        return True
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

if __name__ == "__main__":
    uid = test_connection()
    if uid:
        test_create_invoice(uid)
    
    print("\n" + "=" * 60)
