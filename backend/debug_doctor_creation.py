#!/usr/bin/env python3

from db.database import SessionLocal, get_db
from db.models import Doctor, Admin
from app.auth import pwd_context
from sqlalchemy.orm import Session
import sys

print("🔍 Debugging Doctor Creation Process...")

# Test database connection
print("\n1. Testing database connection...")
try:
    db = SessionLocal()
    
    # Test basic query
    admin_count = db.query(Admin).count()
    doctor_count = db.query(Doctor).count()
    
    print(f"   ✅ Database connected successfully")
    print(f"   📊 Found {admin_count} admins, {doctor_count} doctors")
    
except Exception as e:
    print(f"   ❌ Database connection failed: {e}")
    sys.exit(1)

# Test doctor creation directly
print("\n2. Testing direct doctor creation...")
try:
    # Create a test doctor
    test_email = "debug_test@gmail.com"
    
    # Check if email exists
    existing = db.query(Doctor).filter(Doctor.email == test_email).first()
    if existing:
        print(f"   🗑️ Removing existing test doctor...")
        db.delete(existing)
        db.commit()
    
    # Hash password
    hashed_password = pwd_context.hash("debugtest123")
    print(f"   🔐 Password hashed successfully")
    
    # Create doctor
    new_doctor = Doctor(
        name="Debug Test Doctor",
        specialty="general",
        email=test_email,
        password=hashed_password,
        is_active=True
    )
    
    db.add(new_doctor)
    db.commit()
    db.refresh(new_doctor)
    
    print(f"   ✅ Doctor created successfully: ID {new_doctor.id}")
    
    # Test password verification
    is_valid = pwd_context.verify("debugtest123", new_doctor.password)
    print(f"   🔍 Password verification: {'✅ Valid' if is_valid else '❌ Invalid'}")
    
except Exception as e:
    print(f"   ❌ Direct doctor creation failed: {e}")
    import traceback
    traceback.print_exc()

# Test the doctor creation endpoint logic
print("\n3. Testing doctor creation endpoint logic...")
try:
    from app.doctor import DoctorCreate
    from pydantic import ValidationError
    
    # Test data validation
    doctor_data = {
        "name": "Test Endpoint Doctor",
        "specialty": "general", 
        "email": "endpoint_test@gmail.com",
        "password": "endpointtest123",
        "is_active": True
    }
    
    # Create Pydantic model
    doctor_create = DoctorCreate(**doctor_data)
    print(f"   ✅ Data validation successful")
    print(f"   📝 Doctor data: {doctor_create.dict()}")
    
except ValidationError as e:
    print(f"   ❌ Data validation failed: {e}")
except Exception as e:
    print(f"   ❌ Endpoint logic test failed: {e}")
    import traceback
    traceback.print_exc()

finally:
    db.close()

print("\n" + "="*50)
print("🔍 Debug completed! Check the results above.")
print("="*50)