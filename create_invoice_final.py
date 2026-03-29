#!/usr/bin/env python
"""
Create Invoice in Odoo - Final Version
Uses proper session management
"""

import requests
import json

# Configuration
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "xyz"

def create_invoice():
    """Create invoice with proper session"""
    print("=" * 60)
    print("Creating Invoice in Odoo")
    print("=" * 60)
    
    session = requests.Session()
    endpoint = f"{ODOO_URL}/web/dataset/call_kw"
    
    # Step 1: Authenticate
    print("\n1. Authenticating...")
    auth_url = f"{ODOO_URL}/web/session/authenticate"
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
    
    response = session.post(auth_url, json=auth_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"   ✗ Auth failed: {result['error'].get('message')}")
        return False
    
    uid = result.get("result", {}).get("uid")
    print(f"   ✓ Authenticated! UID: {uid}")
    
    # Step 2: Find or create partner "Saad Test"
    print("\n2. Finding/Creating partner 'Saad Test'...")
    
    # Search for existing partner
    search_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "res.partner",
            "method": "search_read",
            "args": [[["name", "=", "Saad Test"]]],
            "kwargs": {"fields": ["id", "name"], "limit": 1}
        },
        "id": 2
    }
    
    response = session.post(endpoint, json=search_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"   Search error: {result['error'].get('message')}")
        partners = []
    else:
        partners = result.get("result", [])
    
    if partners:
        partner_id = partners[0]["id"]
        print(f"   ✓ Found existing partner: {partners[0]['name']} (ID: {partner_id})")
    else:
        # Create new partner
        print("   Creating new partner...")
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
            "id": 3
        }
        
        response = session.post(endpoint, json=create_partner_payload, timeout=30)
        result = response.json()
        
        if result.get("error"):
            print(f"   ✗ Failed to create partner: {result['error'].get('message')}")
            return False
        
        partner_id_result = result.get("result")
        # Handle case where result might be an array
        partner_id = partner_id_result[0] if isinstance(partner_id_result, list) else partner_id_result
        print(f"   ✓ Created partner (ID: {partner_id})")
    
    # Step 3: Create invoice
    print("\n3. Creating invoice for $300...")
    
    create_invoice_payload = {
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
        "id": 4
    }
    
    response = session.post(endpoint, json=create_invoice_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"   ✗ Invoice creation failed: {result['error'].get('message')}")
        print(f"   Full error: {json.dumps(result['error'], indent=2)}")
        return False
    
    invoice_id = result.get("result")
    print(f"   ✓ Invoice created (ID: {invoice_id})")
    
    # Step 4: Confirm invoice
    print("\n4. Confirming invoice...")
    
    confirm_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "action_post",
            "args": [[invoice_id]],
            "kwargs": {}
        },
        "id": 5
    }
    
    response = session.post(endpoint, json=confirm_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"   Warning: {result['error'].get('message')}")
    else:
        print(f"   ✓ Invoice confirmed")
    
    # Step 5: Get invoice details
    print("\n5. Getting invoice details...")
    
    info_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "search_read",
            "args": [[["id", "=", invoice_id]]],
            "kwargs": {"fields": ["name", "partner_id", "amount_total", "amount_due", "state", "invoice_date"]}
        },
        "id": 6
    }
    
    response = session.post(endpoint, json=info_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"   Warning: Could not get invoice details: {result['error'].get('message')}")
        invoice = {}
    else:
        invoice = result.get("result", [{}])[0]
    
    # Print summary
    print("\n" + "=" * 60)
    print("✓ INVOICE CREATED SUCCESSFULLY!")
    print("=" * 60)
    print(f"Invoice Number: {invoice.get('name', f'INV/{invoice_id}')}")
    print(f"Customer: Saad Test (ID: {partner_id})")
    print(f"Amount: ${invoice.get('amount_total', 300)}")
    print(f"Status: {invoice.get('state', 'posted')}")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = create_invoice()
    exit(0 if success else 1)
