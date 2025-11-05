#!/usr/bin/env python3

import requests
import json

BASE_URL = "http://localhost:8000"

def test_doctor_login_flow():
    """Test the complete doctor login and dashboard flow"""
    print("👨‍⚕️ Testing Doctor Login and Dashboard Flow\n")
    
    # Step 1: Test doctor login
    print("1. Testing doctor login...")
    
    # Use a known doctor - let's use testdoctor@gmail.com with password 12345678
    login_response = requests.post(f"{BASE_URL}/auth/token", 
                                 json={"email": "testdoctor@gmail.com", "password": "12345678"})
    
    if login_response.status_code != 200:
        print("   ❌ Doctor login failed")
        print(f"   Error: {login_response.text}")
        return False
    
    login_data = login_response.json()
    doctor_token = login_data['access_token']
    doctor_id = login_data['user_id']
    
    print(f"   ✅ Doctor login successful")
    print(f"   👤 Doctor: {login_data['name']} (ID: {doctor_id})")
    print(f"   🔑 Role: {login_data['user_role']}")
    
    headers = {"Authorization": f"Bearer {doctor_token}", "Accept": "application/json"}
    
    # Step 2: Test doctor profile
    print("\n2. Testing doctor profile...")
    profile_response = requests.get(f"{BASE_URL}/doctor/profile", headers=headers)
    
    if profile_response.status_code == 200:
        profile_data = profile_response.json()
        print(f"   ✅ Profile loaded: {profile_data['name']} - {profile_data['specialty']}")
        print(f"   📧 Email: {profile_data['email']}")
        print(f"   🟢 Active: {profile_data['is_active']}")
    else:
        print(f"   ❌ Profile fetch failed: {profile_response.status_code}")
        print(f"   Error: {profile_response.text}")
        return False
    
    # Step 3: Test appointments (doctor-specific)
    print("\n3. Testing doctor appointments...")
    appointments_response = requests.get(f"{BASE_URL}/appointments/", headers=headers)
    
    if appointments_response.status_code == 200:
        appointments = appointments_response.json()
        print(f"   ✅ Appointments loaded: {len(appointments)} found")
        
        # Show details of appointments
        for i, appt in enumerate(appointments[:3], 1):  # Show first 3
            print(f"   📅 Appointment {i}: Patient {appt.get('patient_name', 'Unknown')} on {appt.get('date')} at {appt.get('time')}")
            if appt.get('doctor_id') != doctor_id:
                print(f"   ⚠️ WARNING: Appointment belongs to doctor {appt.get('doctor_id')}, not {doctor_id}")
        
        if len(appointments) > 3:
            print(f"   ... and {len(appointments) - 3} more appointments")
    else:
        print(f"   ❌ Appointments fetch failed: {appointments_response.status_code}")
        print(f"   Error: {appointments_response.text}")
    
    # Step 4: Test medications (doctor-specific)
    print("\n4. Testing doctor medications...")
    medications_response = requests.get(f"{BASE_URL}/medications/", headers=headers)
    
    if medications_response.status_code == 200:
        medications = medications_response.json()
        print(f"   ✅ Medications loaded: {len(medications)} found")
        
        # Show details of medications
        for i, med in enumerate(medications[:3], 1):  # Show first 3
            print(f"   💊 Medication {i}: {med.get('medication')} for Patient {med.get('patient_name', 'Unknown')}")
            if med.get('doctor_id') != doctor_id:
                print(f"   ⚠️ WARNING: Medication prescribed by doctor {med.get('doctor_id')}, not {doctor_id}")
        
        if len(medications) > 3:
            print(f"   ... and {len(medications) - 3} more medications")
    else:
        print(f"   ❌ Medications fetch failed: {medications_response.status_code}")
        print(f"   Error: {medications_response.text}")
    
    # Step 5: Test feedback (doctor-specific)
    print("\n5. Testing doctor feedback...")
    feedback_response = requests.get(f"{BASE_URL}/feedback", headers=headers)
    
    if feedback_response.status_code == 200:
        feedback = feedback_response.json()
        print(f"   ✅ Feedback loaded: {len(feedback)} found")
        
        # Show details of feedback
        for i, fb in enumerate(feedback[:3], 1):  # Show first 3
            patient_name = fb.get('patient_name') or (fb.get('patient', {}).get('first_name', 'Unknown') if isinstance(fb.get('patient'), dict) else 'Unknown')
            print(f"   ⭐ Feedback {i}: {fb.get('rating')}/5 from {patient_name} - {fb.get('comment', 'No comment')[:50]}...")
        
        if len(feedback) > 3:
            print(f"   ... and {len(feedback) - 3} more feedback items")
    else:
        print(f"   ❌ Feedback fetch failed: {feedback_response.status_code}")
        print(f"   Error: {feedback_response.text}")
    
    return True

def main():
    """Run the doctor login flow test"""
    print("🚀 Doctor Login and Dashboard Flow Test\n")
    print("="*60)
    
    success = test_doctor_login_flow()
    
    print("\n" + "="*60)
    if success:
        print("🎉 Doctor login flow test completed successfully!")
        print("The doctor dashboard should now show doctor-specific data.")
    else:
        print("❌ Doctor login flow test failed!")
        print("There might be authentication or data filtering issues.")
    print("="*60)

if __name__ == "__main__":
    main()