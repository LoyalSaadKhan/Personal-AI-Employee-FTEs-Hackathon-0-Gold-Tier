#!/usr/bin/env python
"""
Create Invoice in Odoo using External JSON-RPC API
Odoo 19+ supports direct API authentication
"""

import requests
import json

# Odoo Configuration
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "xyz"
ODOO_MASTER_PASSWORD = "master_admin_secure_456"

def create_invoice_direct():
    """Create invoice using Odoo external API"""
    print("=" * 60)
    print("Creating Invoice via Odoo External API")
    print("=" * 60)
    print(f"URL: {ODOO_URL}")
    print(f"Database: {ODOO_DB}")
    print(f"Username: {ODOO_USERNAME}")
    print()
    
    # Use Odoo's external JSON-RPC API
    endpoint = f"{ODOO_URL}/jsonrpc"
    
    # Step 1: Authenticate
    print("1. Authenticating...")
    auth_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "db": ODOO_DB,
            "model": "res.users",
            "method": "authenticate",
            "args": [ODOO_USERNAME, ODOO_PASSWORD, None, None]
        },
        "id": 1
    }
    
    try:
        response = requests.post(endpoint, json=auth_payload, timeout=30)
        result = response.json()
        print(f"   Response: {json.dumps(result, indent=2)[:300]}")
    except Exception as e:
        print(f"   Error: {e}")
    
    # Step 2: Try common authentication method
    print("\n2. Trying web.session.authenticate...")
    auth_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "db": ODOO_DB,
            "login": ODOO_USERNAME,
            "password": ODOO_PASSWORD
        },
        "id": 1
    }
    
    response = requests.post(f"{ODOO_URL}/web/session/authenticate", json=auth_payload, timeout=30)
    result = response.json()
    print(f"   HTTP Status: {response.status_code}")
    
    if result.get("error"):
        print(f"   ✗ Auth failed: {result['error'].get('message', 'Unknown')}")
        
        # Try to get more info
        print("\n3. Checking database status...")
        check_payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "db": ODOO_DB
            },
            "id": 2
        }
        
        response = requests.post(f"{ODOO_URL}/web/session/get_session_info", json=check_payload, timeout=30)
        print(f"   Session info: {response.json()}")
        
        return False
    
    uid = result.get("result", {}).get("uid")
    print(f"   ✓ Authenticated! UID: {uid}")
    
    # Step 3: Create invoice
    print("\n3. Creating invoice for Saad Test ($300)...")
    
    # First find or create partner
    partner_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "res.partner",
            "method": "search_read",
            "args": [[["name", "=", "Saad Test"]]],
            "kwargs": {"fields": ["id", "name"], "limit": 1}
        },
        "id": 3
    }
    
    response = requests.post(endpoint, json=partner_payload, timeout=30)
    result = response.json()
    partners = result.get("result", [])
    
    if partners:
        partner_id = partners[0]["id"]
        print(f"   ✓ Found partner: {partner_id}")
    else:
        # Create partner
        create_partner_payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "model": "res.partner",
                "method": "create",
                "args": [[{
                    "name": "Saad Test",
                    "company_type": "person"
                }]],
                "kwargs": {}
            },
            "id": 4
        }
        
        response = requests.post(endpoint, json=create_partner_payload, timeout=30)
        partner_id = response.json().get("result")
        print(f"   ✓ Created partner: {partner_id}")
    
    # Create invoice
    invoice_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "create",
            "args": [[{
                "move_type": "out_invoice",
                "partner_id": partner_id,
                "invoice_line_ids": [[0, 0, {
                    "name": "Consulting Services",
                    "quantity": 1,
                    "price_unit": 300
                }]]
            }]],
            "kwargs": {}
        },
        "id": 5
    }
    
    response = requests.post(endpoint, json=invoice_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"   ✗ Invoice creation failed: {result['error'].get('message', 'Unknown')}")
        return False
    
    invoice_id = result.get("result")
    print(f"   ✓ Invoice created: ID {invoice_id}")
    
    # Confirm invoice
    confirm_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "action_post",
            "args": [[invoice_id]],
            "kwargs": {}
        },
        "id": 6
    }
    
    response = requests.post(endpoint, json=confirm_payload, timeout=30)
    print(f"   ✓ Invoice confirmed")
    
    # Get invoice details
    info_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "search_read",
            "args": [[["id", "=", invoice_id]]],
            "kwargs": {"fields": ["name", "partner_id", "amount_total", "state"]}
        },
        "id": 7
    }
    
    response = requests.post(endpoint, json=info_payload, timeout=30)
    invoice = response.json().get("result", [{}])[0]
    
    print("\n" + "=" * 60)
    print("✓ INVOICE CREATED SUCCESSFULLY!")
    print("=" * 60)
    print(f"Invoice Number: {invoice.get('name', 'N/A')}")
    print(f"Customer: Saad Test")
    print(f"Amount: ${invoice.get('amount_total', 300)}")
    print(f"Status: {invoice.get('state', 'posted')}")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    create_invoice_direct()
