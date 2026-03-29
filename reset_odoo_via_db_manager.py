#!/usr/bin/env python
"""
Reset Odoo Password via Database Manager
"""

import requests
import hashlib
import base64
import os

ODOO_URL = "http://localhost:8069"
MASTER_PASSWORD = "master_admin_secure_456"
DATABASE = "odoo_db"
NEW_PASSWORD = "xyz"

def reset_via_db_manager():
    """Reset password using database manager"""
    print("=" * 60)
    print("Resetting Odoo Password via Database Manager")
    print("=" * 60)
    
    # Step 1: Get session cookie from database manager
    session = requests.Session()
    
    # Access database manager
    print("1. Accessing database manager...")
    response = session.get(f"{ODOO_URL}/web/database/manager", timeout=10)
    print(f"   Status: {response.status_code}")
    
    # Step 2: Try to change password via database manager
    print("\n2. Changing admin password...")
    
    # The database manager uses a different authentication flow
    # First, we need to authenticate with master password
    change_pwd_url = f"{ODOO_URL}/web/database/change_password"
    
    payload = {
        "master_pwd": MASTER_PASSWORD,
        "dbname": DATABASE,
        "username": "admin",
        "password": NEW_PASSWORD
    }
    
    try:
        response = session.post(change_pwd_url, data=payload, timeout=30)
        print(f"   Response status: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
        
        if "success" in response.text.lower() or response.status_code == 302:
            print("   ✓ Password changed successfully!")
            return True
        else:
            print("   ✗ Password change failed")
            return False
    except Exception as e:
        print(f"   Error: {e}")
        return False

def reset_via_sql_direct():
    """Reset password using direct SQL with proper Odoo hash"""
    import subprocess
    
    print("\n3. Trying SQL reset with proper hash...")
    
    # Generate proper Odoo password hash
    salt = os.urandom(16).hex()
    password_hash = hashlib.pbkdf2_hmac('sha512', NEW_PASSWORD.encode(), salt.encode(), 600000)
    encoded_hash = base64.b64encode(password_hash).decode()
    full_hash = f"$pbkdf2-sha512$600000${salt}${encoded_hash}"
    
    # Execute SQL via Docker
    sql = f"UPDATE res_users SET password = '{full_hash}' WHERE login = 'admin';"
    
    cmd = [
        "docker", "exec", "ai_employee_odoo_db",
        "psql", "-U", "odoo", "-d", "odoo_db", "-c", sql
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    
    if result.returncode == 0:
        print(f"   ✓ SQL update successful!")
        print(f"   New password: {NEW_PASSWORD}")
        return True
    else:
        print(f"   ✗ SQL failed: {result.stderr}")
        return False

if __name__ == "__main__":
    success = reset_via_db_manager()
    
    if not success:
        success = reset_via_sql_direct()
    
    print("\n" + "=" * 60)
    if success:
        print("Password reset complete! Try logging in with: admin / xyz")
    else:
        print("Password reset failed. Manual intervention may be required.")
    print("=" * 60)
