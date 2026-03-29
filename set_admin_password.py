#!/usr/bin/env python
"""
Set Odoo Admin Password using Odoo's internal ORM
Run this inside the Odoo container
"""

import sys
import os

# Add Odoo to path
sys.path.insert(0, '/usr/lib/python3/dist-packages')

from odoo import api, SUPERUSER_ID
from odoo.modules.registry import Registry

def set_admin_password():
    db_name = 'odoo_db'
    new_password = 'xyz'
    
    print(f"Setting admin password to '{new_password}' for database '{db_name}'...")
    
    registry = Registry(db_name)
    with registry.cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        # Find admin user
        admin = env['res.users'].search([('login', '=', 'admin')], limit=1)
        
        if not admin:
            print("ERROR: Admin user not found!")
            return False
        
        # Set password
        admin.write({'password': new_password})
        print(f"✓ Password set successfully for user: {admin.login}")
        
        # Verify
        cr.execute("SELECT id, login FROM res_users WHERE login = 'admin'")
        result = cr.fetchone()
        print(f"✓ Verified: User ID {result[0]}, Login: {result[1]}")
        
        cr.commit()
        return True

if __name__ == '__main__':
    try:
        success = set_admin_password()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
