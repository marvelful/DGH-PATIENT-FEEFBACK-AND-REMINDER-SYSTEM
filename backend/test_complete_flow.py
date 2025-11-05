#!/usr/bin/env python3

import requests
import json
from datetime import datetime

# Backend URL
BASE_URL = "http://localhost:8000"

def test_admin_login():
    """Test admin login"""
    print("1. Testing admin login...")
    response = requests.post(f"{BASE_URL}/auth/token", 
                           json={"email": "admin@gmail.com", "password": "admin"})
    
    if response.status_code == 200:
        admin_data = response.json()
        print(f"   ✅ Admin login successful: {admin_data['name']}")
        return admin_data['access_token']
    else:
        print(f"   ❌ Admin login failed: {response.status_code} - {response.text}")
        return None

def test_doctor_creation(admin_token):
    """Test doctor creation"""
    timestamp = datetime.now().strftime("%H%M%S")
    doctor_email = f"testdoc{timestamp}@gmail.com"
    
    print(f"2. Testing doctor creation with email: {doctor_email}")
    
    headers = {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }
    
    doctor_data = {
        "name": f"Test Doctor {timestamp}",
        "specialty": "general",
        "email": doctor_email,
        "is_active": True,
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/doctor", 
                           headers=headers,
                           json=doctor_data)
    
    if response.status_code == 201:
        created_doctor = response.json()
        print(f"   ✅ Doctor created successfully: {created_doctor['name']} (ID: {created_doctor['id']})")
        return doctor_email, "testpass123"
    else:
        print(f"   ❌ Doctor creation failed: {response.status_code} - {response.text}")
        return None, None

def test_doctor_login(email, password):
    """Test doctor login"""
    print(f"3. Testing doctor login with email: {email}")
    
    response = requests.post(f"{BASE_URL}/auth/token",
                           json={"email": email, "password": password})
    
    if response.status_code == 200:
        doctor_data = response.json()
        print(f"   ✅ Doctor login successful: {doctor_data['name']} (Role: {doctor_data['user_role']})")
        return True
    else:
        print(f"   ❌ Doctor login failed: {response.status_code} - {response.text}")
        return False

def main():
    print("🔬 Testing Complete Doctor Creation and Login Flow\n")
    
    # Test 1: Admin login
    admin_token = test_admin_login()
    if not admin_token:
        print("❌ Cannot proceed without admin token")
        return
    
    # Test 2: Doctor creation
    doctor_email, doctor_password = test_doctor_creation(admin_token)
    if not doctor_email:
        print("❌ Cannot proceed without created doctor")
        return
    
    # Test 3: Doctor login
    login_success = test_doctor_login(doctor_email, doctor_password)
    
    print("\n" + "="*50)
    if login_success:
        print("🎉 ALL TESTS PASSED! Doctor creation and login work correctly!")
    else:
        print("❌ Test failed at doctor login step")
    print("="*50)

if __name__ == "__main__":
    main()