#!/usr/bin/env python3
from db.database import SessionLocal
from db.models import Doctor
from sqlalchemy.orm import Session

print("Testing doctor database access directly...")

db = SessionLocal()

try:
    # Test direct database access
    doctors = db.query(Doctor).all()
    print(f"Found {len(doctors)} doctors in database:")
    
    for doctor in doctors:
        print(f"ID: {doctor.id}, Email: {doctor.email}, Name: {doctor.name}, Specialty: {doctor.specialty}, Active: {doctor.is_active}")
    
    # Test the doctor endpoint logic manually
    print("\nTesting doctor endpoint logic...")
    
    from app.doctor import get_all_doctors
    from app.auth import get_current_user
    
    # This should work without authentication for testing
    try:
        # Create a mock current user for testing
        mock_admin = {"id": "2", "role": "admin", "user": None}
        
        # Test the get_all_doctors function
        result = list(get_all_doctors(specialty=None, db=db))
        print(f"Endpoint returned {len(result)} doctors")
        
        for doctor in result:
            print(f"Doctor: {doctor}")
            
    except Exception as e:
        print(f"Error in doctor endpoint logic: {e}")
        import traceback
        traceback.print_exc()
    
finally:
    db.close()