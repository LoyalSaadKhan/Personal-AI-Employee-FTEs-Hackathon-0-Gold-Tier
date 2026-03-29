#!/usr/bin/env python
"""
Reset Odoo Admin Password via Docker
"""

import hashlib
import base64
import os
import subprocess
import sys

# New password
NEW_PASSWORD = "xyz"

def hash_password(password, salt=None):
    """Hash password using PBKDF2-SHA512 like Odoo"""
    if salt is None:
        salt = os.urandom(16).hex()
    
    # Odoo uses pbkdf2_sha512 with 600000 iterations
    password_hash = hashlib.pbkdf2_hmac(
        'sha512',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        600000
    )
    
    encoded_hash = base64.b64encode(password_hash).decode('utf-8')
    return f"$pbkdf2-sha512$600000${salt}${encoded_hash}"

def reset_password():
    """Reset admin password in database via Docker"""
    print("Resetting Odoo admin password...")
    
    # Generate new password hash
    new_hash = hash_password(NEW_PASSWORD)
    
    # SQL command to update password
    sql = f"UPDATE res_users SET password = '{new_hash}' WHERE login = 'admin';"
    
    # Execute via Docker
    cmd = [
        "docker", "exec", "ai_employee_odoo_db",
        "psql", "-U", "odoo", "-d", "odoo_db",
        "-c", sql
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(f"✓ Password reset successfully!")
            print(f"New password: {NEW_PASSWORD}")
            return True
        else:
            print(f"✗ Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Odoo Admin Password Reset")
    print("=" * 60)
    success = reset_password()
    print("=" * 60)
    sys.exit(0 if success else 1)
