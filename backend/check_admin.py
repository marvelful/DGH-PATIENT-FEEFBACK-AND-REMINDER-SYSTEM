#!/usr/bin/env python3
from db.database import SessionLocal
from db.models import Admin
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db = SessionLocal()

print("Checking admin users in database...")

try:
    admins = db.query(Admin).all()
    print(f"Found {len(admins)} admin user(s):")
    
    for admin in admins:
        print(f"ID: {admin.id}, Email: {admin.email}, Name: {admin.name}")
        
        # Test password verification
        test_password = "admin"
        is_valid = pwd_context.verify(test_password, admin.password)
        print(f"Password 'admin' valid for {admin.email}: {is_valid}")
        
        # Also test with other common passwords
        for test_pwd in ["admin123", "password", "123"]:
            is_valid = pwd_context.verify(test_pwd, admin.password)
            if is_valid:
                print(f"Password '{test_pwd}' is valid for {admin.email}")
    
    # Try to create/update admin with correct password
    admin_email = "admin@gmail.com"
    existing_admin = db.query(Admin).filter(Admin.email == admin_email).first()
    
    if existing_admin:
        print(f"\nUpdating password for existing admin: {admin_email}")
        existing_admin.password = pwd_context.hash("admin")
        db.commit()
        print("Password updated successfully")
    else:
        print(f"\nCreating new admin: {admin_email}")
        new_admin = Admin(
            email=admin_email,
            password=pwd_context.hash("admin"),
            name="System Administrator"
        )
        db.add(new_admin)
        db.commit()
        print("Admin created successfully")
        
finally:
    db.close()