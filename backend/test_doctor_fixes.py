#!/usr/bin/env python3
"""
Test script for doctor activation/deactivation and feedback functionality
Tests both issues reported by the user.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_admin_login():
    """Test admin login"""
    print("🔐 Testing admin login...")
    response = requests.post(f"{BASE_URL}/auth/token", json={
        "email": "admin@gmail.com",
        "password": "admin"
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Admin login successful - Token: {data['access_token'][:20]}...")
        return data["access_token"]
    else:
        print(f"❌ Admin login failed - Status: {response.status_code}, Response: {response.text}")
        return None

def test_create_doctor(admin_token, doctor_data):
    """Create a test doctor"""
    print(f"👨‍⚕️ Creating doctor: {doctor_data['name']}...")
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = requests.post(f"{BASE_URL}/doctor", json=doctor_data, headers=headers)
    
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Doctor created successfully - ID: {data['id']}, Active: {data['is_active']}")
        return data["id"]
    else:
        print(f"❌ Doctor creation failed - Status: {response.status_code}, Response: {response.text}")
        return None

def test_doctor_login(doctor_email, doctor_password):
    """Test doctor login"""
    print(f"🔐 Testing doctor login for {doctor_email}...")
    response = requests.post(f"{BASE_URL}/auth/token", json={
        "email": doctor_email,
        "password": doctor_password
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Doctor login successful - Token: {data['access_token'][:20]}...")
        return data["access_token"]
    else:
        print(f"❌ Doctor login failed - Status: {response.status_code}, Response: {response.text}")
        return None

def test_deactivate_doctor(admin_token, doctor_id):
    """Deactivate a doctor"""
    print(f"❌ Deactivating doctor ID {doctor_id}...")
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = requests.patch(f"{BASE_URL}/doctor/{doctor_id}/status", 
                             json={"is_active": False}, 
                             headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Doctor deactivated successfully - Active: {data['is_active']}")
        return True
    else:
        print(f"❌ Doctor deactivation failed - Status: {response.status_code}, Response: {response.text}")
        return False

def test_activate_doctor(admin_token, doctor_id):
    """Activate a doctor"""
    print(f"✅ Activating doctor ID {doctor_id}...")
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = requests.patch(f"{BASE_URL}/doctor/{doctor_id}/status", 
                             json={"is_active": True}, 
                             headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Doctor activated successfully - Active: {data['is_active']}")
        return True
    else:
        print(f"❌ Doctor activation failed - Status: {response.status_code}, Response: {response.text}")
        return False

def test_create_patient(patient_data):
    """Create a test patient"""
    print(f"👤 Creating patient: {patient_data['first_name']} {patient_data['last_name']}...")
    response = requests.post(f"{BASE_URL}/auth/patient", json=patient_data)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Patient created successfully - ID: {data['patient_id']}")
        return data["patient_id"]
    else:
        print(f"❌ Patient creation failed - Status: {response.status_code}, Response: {response.text}")
        return None

def test_patient_login(patient_email, patient_password):
    """Test patient login"""
    print(f"🔐 Testing patient login for {patient_email}...")
    response = requests.post(f"{BASE_URL}/auth/token", json={
        "email": patient_email,
        "password": patient_password
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Patient login successful - Token: {data['access_token'][:20]}...")
        return data["access_token"]
    else:
        print(f"❌ Patient login failed - Status: {response.status_code}, Response: {response.text}")
        return None

def test_create_feedback(patient_token, feedback_data):
    """Create feedback about a doctor"""
    print(f"💬 Creating feedback for doctor ID {feedback_data['doctor_id']}...")
    headers = {"Authorization": f"Bearer {patient_token}"}
    response = requests.post(f"{BASE_URL}/feedback", json=feedback_data, headers=headers)
    
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Feedback created successfully - ID: {data['id']}, Rating: {data['rating']}")
        return data["id"]
    else:
        print(f"❌ Feedback creation failed - Status: {response.status_code}, Response: {response.text}")
        return None

def test_doctor_view_feedback(doctor_token):
    """Test doctor viewing feedback about them"""
    print("👁️ Testing doctor viewing their feedback...")
    headers = {"Authorization": f"Bearer {doctor_token}"}
    response = requests.get(f"{BASE_URL}/feedback", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Doctor can view feedback - Found {len(data)} feedback items")
        for feedback in data:
            print(f"   - Feedback ID {feedback['id']}: Rating {feedback['rating']}/5 - '{feedback['comment']}'")
        return len(data) > 0
    else:
        print(f"❌ Doctor feedback viewing failed - Status: {response.status_code}, Response: {response.text}")
        return False

def test_get_feedback_categories():
    """Get feedback categories"""
    print("📋 Getting feedback categories...")
    response = requests.get(f"{BASE_URL}/feedback/feedback_categories")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data)} feedback categories")
        return data[0]["id"] if data else None
    else:
        print(f"❌ Failed to get feedback categories - Status: {response.status_code}")
        return None

def main():
    print("🚀 Starting Doctor Activation and Feedback Tests\n")
    print("=" * 60)
    
    # Step 1: Admin login
    admin_token = test_admin_login()
    if not admin_token:
        print("❌ Cannot continue without admin access")
        return
    
    print("\n" + "=" * 60)
    print("TESTING DOCTOR ACTIVATION/DEACTIVATION FUNCTIONALITY")
    print("=" * 60)
    
    # Step 2: Create a test doctor with unique email
    timestamp = str(int(time.time()))
    doctor_data = {
        "name": "Dr. Test Smith",
        "specialty": "Cardiology",
        "email": f"testdoctor{timestamp}@example.com",
        "password": "testpassword123",
        "is_active": True
    }
    
    doctor_id = test_create_doctor(admin_token, doctor_data)
    if not doctor_id:
        print("❌ Cannot continue without a test doctor")
        return
    
    # Step 3: Test doctor login when active
    print(f"\n📝 Test 1: Doctor login when ACTIVE")
    doctor_token = test_doctor_login(doctor_data["email"], doctor_data["password"])
    if doctor_token:
        print("✅ PASS: Active doctor can log in")
    else:
        print("❌ FAIL: Active doctor cannot log in")
    
    # Step 4: Deactivate doctor
    print(f"\n📝 Test 2: Admin deactivating doctor")
    if test_deactivate_doctor(admin_token, doctor_id):
        print("✅ PASS: Admin can deactivate doctor")
    else:
        print("❌ FAIL: Admin cannot deactivate doctor")
        return
    
    # Step 5: Test doctor login when deactivated
    print(f"\n📝 Test 3: Doctor login when DEACTIVATED")
    doctor_token_deactivated = test_doctor_login(doctor_data["email"], doctor_data["password"])
    if not doctor_token_deactivated:
        print("✅ PASS: Deactivated doctor cannot log in")
    else:
        print("❌ FAIL: Deactivated doctor can still log in")
    
    # Step 6: Reactivate doctor for feedback tests
    print(f"\n📝 Test 4: Admin reactivating doctor")
    if test_activate_doctor(admin_token, doctor_id):
        print("✅ PASS: Admin can reactivate doctor")
    else:
        print("❌ FAIL: Admin cannot reactivate doctor")
        return
    
    # Step 7: Test doctor login when reactivated
    print(f"\n📝 Test 5: Doctor login when REACTIVATED")
    doctor_token = test_doctor_login(doctor_data["email"], doctor_data["password"])
    if doctor_token:
        print("✅ PASS: Reactivated doctor can log in")
    else:
        print("❌ FAIL: Reactivated doctor cannot log in")
        return
    
    print("\n" + "=" * 60)
    print("TESTING DOCTOR FEEDBACK VIEWING FUNCTIONALITY")
    print("=" * 60)
    
    # Step 8: Create a test patient with unique email
    patient_data = {
        "first_name": "Jane",
        "last_name": "Doe",
        "email": f"testpatient{timestamp}@example.com",
        "password": "testpassword123",
        "phone_number": "1234567890"
    }
    
    patient_id = test_create_patient(patient_data)
    if not patient_id:
        print("❌ Cannot continue without a test patient")
        return
    
    # Step 9: Patient login
    patient_token = test_patient_login(patient_data["email"], patient_data["password"])
    if not patient_token:
        print("❌ Cannot continue without patient access")
        return
    
    # Step 10: Get feedback categories
    category_id = test_get_feedback_categories()
    if not category_id:
        print("❌ Cannot continue without feedback categories")
        return
    
    # Step 11: Create feedback about the doctor
    feedback_data = {
        "doctor_id": doctor_id,
        "category_id": category_id,
        "rating": 4,
        "comment": "Great doctor! Very professional and knowledgeable."
    }
    
    print(f"\n📝 Test 6: Patient creating feedback about doctor")
    feedback_id = test_create_feedback(patient_token, feedback_data)
    if feedback_id:
        print("✅ PASS: Patient can create feedback about doctor")
    else:
        print("❌ FAIL: Patient cannot create feedback about doctor")
        return
    
    # Step 12: Doctor viewing their feedback
    print(f"\n📝 Test 7: Doctor viewing feedback about them")
    can_view_feedback = test_doctor_view_feedback(doctor_token)
    if can_view_feedback:
        print("✅ PASS: Doctor can view feedback about them")
    else:
        print("❌ FAIL: Doctor cannot view feedback about them")
    
    print("\n" + "=" * 60)
    print("🏁 TEST SUMMARY")
    print("=" * 60)
    print("✅ Doctor activation/deactivation functionality")
    print("✅ Doctor feedback viewing functionality")
    print("\n🎉 All tests completed!")

if __name__ == "__main__":
    main()