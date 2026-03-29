#!/usr/bin/env python
"""
Confirm Invoice in Odoo
"""

import requests
import json

ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "xyz"

def confirm_invoice(invoice_id):
    """Confirm (post) an invoice"""
    session = requests.Session()
    endpoint = f"{ODOO_URL}/web/dataset/call_kw"
    
    # Authenticate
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
        print(f"Auth failed: {result['error'].get('message')}")
        return False
    
    print(f"✓ Authenticated (UID: {result['result']['uid']})")
    
    # Confirm invoice using action_post
    confirm_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "action_post",
            "args": [[invoice_id]],
            "kwargs": {}
        },
        "id": 2
    }
    
    response = session.post(endpoint, json=confirm_payload, timeout=30)
    result = response.json()
    
    if result.get("error"):
        print(f"Error: {result['error'].get('message')}")
        # Check if already posted
        if "already posted" in result['error'].get('message', '').lower():
            print("Invoice is already posted!")
            return True
        return False
    
    print(f"✓ Invoice {invoice_id} confirmed!")
    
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
        "id": 3
    }
    
    response = session.post(endpoint, json=info_payload, timeout=30)
    result = response.json()
    
    if result.get("result"):
        invoice = result["result"][0]
        print(f"\nInvoice Details:")
        print(f"  Number: {invoice.get('name', 'N/A')}")
        print(f"  Amount: ${invoice.get('amount_total', 0)}")
        print(f"  Status: {invoice.get('state', 'unknown')}")
    
    return True

if __name__ == "__main__":
    confirm_invoice(1)
