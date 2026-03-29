#!/usr/bin/env python
"""
Direct Odoo JSON-RPC API Client for creating invoices
Uses Odoo 19+ external API
"""

import requests
import json

# Odoo Configuration
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_db"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "xyz"

def jsonrpc_request(endpoint, params):
    """Make JSON-RPC request to Odoo"""
    url = f"{ODOO_URL}{endpoint}"
    
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": params,
        "id": 1
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if result.get("error"):
            raise Exception(result["error"].get("message", "Odoo RPC Error"))
        
        return result.get("result", {})
    except requests.exceptions.RequestException as e:
        print(f"HTTP Error: {e}")
        raise

def authenticate():
    """Authenticate with Odoo"""
    print(f"Authenticating with Odoo at {ODOO_URL}...")
    print(f"Database: {ODOO_DB}, Username: {ODOO_USERNAME}")
    
    result = jsonrpc_request("/web/session/authenticate", {
        "db": ODOO_DB,
        "login": ODOO_USERNAME,
        "password": ODOO_PASSWORD
    })
    
    if result and result.get("uid"):
        print(f"✓ Authenticated successfully! UID: {result['uid']}")
        return result["uid"]
    else:
        raise Exception("Authentication failed - check credentials")

def create_invoice(partner_name, amount, description="Services"):
    """Create an invoice for a customer"""
    print(f"\nCreating invoice for {partner_name} - Amount: ${amount}")
    
    # First, find or create the partner
    print("Finding or creating customer...")
    partner_result = jsonrpc_request("/web/dataset/call_kw", {
        "model": "res.partner",
        "method": "search_read",
        "args": [[["name", "=", partner_name]]],
        "kwargs": {"fields": ["id", "name"], "limit": 1}
    })
    
    if partner_result and len(partner_result) > 0:
        partner_id = partner_result[0]["id"]
        print(f"✓ Found existing customer: {partner_name} (ID: {partner_id})")
    else:
        # Create new partner
        print(f"Creating new customer: {partner_name}")
        partner_id = jsonrpc_request("/web/dataset/call_kw", {
            "model": "res.partner",
            "method": "create",
            "args": [[{
                "name": partner_name,
                "company_type": "person"
            }]],
            "kwargs": {}
        })
        print(f"✓ Created customer: {partner_name} (ID: {partner_id})")
    
    # Create invoice
    print("\nCreating invoice...")
    invoice_data = {
        "move_type": "out_invoice",
        "partner_id": partner_id,
        "invoice_line_ids": [[0, 0, {
            "name": description,
            "quantity": 1,
            "price_unit": amount
        }]]
    }
    
    invoice_id = jsonrpc_request("/web/dataset/call_kw", {
        "model": "account.move",
        "method": "create",
        "args": [invoice_data],
        "kwargs": {}
    })
    
    print(f"✓ Invoice created (ID: {invoice_id})")
    
    # Confirm invoice
    print("Confirming invoice...")
    jsonrpc_request("/web/dataset/call_kw", {
        "model": "account.move",
        "method": "action_post",
        "args": [[invoice_id]],
        "kwargs": {}
    })
    
    # Get invoice details
    invoice_details = jsonrpc_request("/web/dataset/call_kw", {
        "model": "account.move",
        "method": "search_read",
        "args": [[["id", "=", invoice_id]]],
        "kwargs": {"fields": ["name", "partner_id", "amount_total", "state"]}
    })
    
    return invoice_details[0] if invoice_details else None

def main():
    print("=" * 60)
    print("Odoo Invoice Creator - AI Employee Gold Tier")
    print("=" * 60)
    
    try:
        # Authenticate
        uid = authenticate()
        
        # Create invoice for Saad Test
        invoice = create_invoice(
            partner_name="Saad Test",
            amount=300,
            description="Consulting Services"
        )
        
        if invoice:
            print("\n" + "=" * 60)
            print("✓ INVOICE CREATED SUCCESSFULLY!")
            print("=" * 60)
            print(f"Invoice Number: {invoice.get('name', 'N/A')}")
            print(f"Customer: Saad Test")
            print(f"Amount: ${invoice.get('amount_total', 300)}")
            print(f"Status: {invoice.get('state', 'posted')}")
            print("=" * 60)
        else:
            print("✗ Failed to create invoice")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure Odoo is running: docker-compose ps")
        print("2. Check database exists: docker exec ai_employee_odoo_db psql -U postgres -c '\\l'")
        print("3. Verify credentials (admin/xyz)")
        print("4. Ensure Invoicing module is installed in Odoo")
        raise

if __name__ == "__main__":
    main()
