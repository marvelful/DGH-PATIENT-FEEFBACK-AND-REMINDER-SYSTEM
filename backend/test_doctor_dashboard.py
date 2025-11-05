#!/usr/bin/env python3

import requests
import json

# Backend URL
BASE_URL = "http://localhost:8000"

def test_doctor_login_and_dashboard():
    """Test doctor login and dashboard endpoints"""
    print("🏥 Testing Doctor Dashboard Endpoints\n")
    
    # Step 1: Login as doctor
    print("1. Testing doctor login...")
    login_response = requests.post(f"{BASE_URL}/auth/token", 
                                 json={"email": "testdoctor@gmail.com", "password": "12345678"})
    
    if login_response.status_code != 200:
        print(f"   ❌ Doctor login failed: {login_response.status_code}")
        return False
    
    doctor_data = login_response.json()
    doctor_token = doctor_data['access_token']
    print(f"   ✅ Doctor login successful: {doctor_data['name']} (ID: {doctor_data['user_id']})")
    
    headers = {
        "Authorization": f"Bearer {doctor_token}",
        "Accept": "application/json"
    }
    
    # Step 2: Test doctor profile
    print("\n2. Testing doctor profile endpoint...")
    profile_response = requests.get(f"{BASE_URL}/doctor/profile", headers=headers)
    
    if profile_response.status_code == 200:
        profile_data = profile_response.json()
        print(f"   ✅ Profile fetch successful: {profile_data['name']} - {profile_data['specialty']}")
    else:
        print(f"   ❌ Profile fetch failed: {profile_response.status_code} - {profile_response.text}")
        return False
    
    # Step 3: Test appointments endpoint
    print("\n3. Testing appointments endpoint...")
    appointments_response = requests.get(f"{BASE_URL}/appointments/", headers=headers)
    
    if appointments_response.status_code == 200:
        appointments_data = appointments_response.json()
        print(f"   ✅ Appointments fetch successful: {len(appointments_data)} appointments found")
    else:
        print(f"   ❌ Appointments fetch failed: {appointments_response.status_code} - {appointments_response.text}")
    
    # Step 4: Test medications endpoint
    print("\n4. Testing medications endpoint...")
    medications_response = requests.get(f"{BASE_URL}/medications/", headers=headers)
    
    if medications_response.status_code == 200:
        medications_data = medications_response.json()
        print(f"   ✅ Medications fetch successful: {len(medications_data)} medications found")
    else:
        print(f"   ❌ Medications fetch failed: {medications_response.status_code} - {medications_response.text}")
    
    # Step 5: Test feedback endpoint (should work for doctors)
    print("\n5. Testing feedback endpoint...")
    feedback_response = requests.get(f"{BASE_URL}/feedback", headers=headers)
    
    if feedback_response.status_code == 200:
        feedback_data = feedback_response.json()
        print(f"   ✅ Feedback fetch successful: {len(feedback_data)} feedback items found")
    else:
        print(f"   ❌ Feedback fetch failed: {feedback_response.status_code} - {feedback_response.text}")
    
    print("\n" + "="*60)
    print("🎉 Doctor dashboard endpoints test completed!")
    print("="*60)
    return True

if __name__ == "__main__":
    test_doctor_login_and_dashboard()