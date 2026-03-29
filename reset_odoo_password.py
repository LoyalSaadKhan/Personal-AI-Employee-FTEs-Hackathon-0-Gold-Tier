#!/usr/bin/env python
"""
Reset Odoo Admin Password
Uses Odoo's password hashing mechanism
"""

import hashlib
import base64
import os
import psycopg2

# Database connection
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "odoo_db"
DB_USER = "odoo"
DB_PASSWORD = "odoo_password_secure_123"

# New password
NEW_PASSWORD = "xyz"

def hash_password(password, salt=None):
    """Hash password using PBKDF2-SHA512 like Odoo"""
    if salt is None:
        salt = os.urandom(16).hex()
    
    # Odoo uses pbkdf2_sha512 with 60000 iterations
    password_hash = hashlib.pbkdf2_hmac(
        'sha512',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        600000  # Odoo 19 uses 600000 iterations
    )
    
    encoded_hash = base64.b64encode(password_hash).decode('utf-8')
    return f"$pbkdf2-sha512$600000${salt}${encoded_hash}"

def reset_password():
    """Reset admin password in database"""
    print("Connecting to Odoo database...")
    
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        conn.autocommit = True
        cur = conn.cursor()
        
        # Generate new password hash
        new_hash = hash_password(NEW_PASSWORD)
        
        # Update admin password (user ID 2 is typically admin)
        print(f"Resetting password for admin user...")
        cur.execute("""
            UPDATE res_users 
            SET password = %s 
            WHERE login = 'admin'
        """, (new_hash,))
        
        print(f"✓ Password reset successfully!")
        print(f"New password: {NEW_PASSWORD}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Error: {e}")
        raise

if __name__ == "__main__":
    print("=" * 60)
    print("Odoo Admin Password Reset")
    print("=" * 60)
    reset_password()
    print("=" * 60)
