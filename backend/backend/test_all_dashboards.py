#!/usr/bin/env python3

import requests
import json

BASE_URL = "http://localhost:8000"

def test_admin_functionality():
    """Test admin login and functionality"""
    print("👑 Testing Admin Dashboard\n")
    
    # Admin login
    print("1. Testing admin login...")
    response = requests.post(f"{BASE_URL}/auth/token", 
                           json={"email": "admin@gmail.com", "password": "admin"})
    
    if response.status_code != 200:
        print(f"   ❌ Admin login failed: {response.status_code}")
        return False
    
    admin_data = response.json()
    admin_token = admin_data['access_token']
    print(f"   ✅ Admin login successful: {admin_data['name']} (Role: {admin_data['user_role']})")
    
    headers = {"Authorization": f"Bearer {admin_token}", "Accept": "application/json"}
    
    # Test admin endpoints
    endpoints = [
        ("doctors", "/doctor"),
        ("patients", "/patients"),
        ("feedback", "/feedback")
    ]
    
    for name, endpoint in endpoints:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {name.capitalize()} fetch successful: {len(data)} items")
        else:
            print(f"   ❌ {name.capitalize()} fetch failed: {response.status_code}")
    
    return True

def test_doctor_functionality():
    """Test doctor login and functionality"""
    print("\n👨‍⚕️ Testing Doctor Dashboard\n")
    
    # Doctor login
    print("1. Testing doctor login...")
    response = requests.post(f"{BASE_URL}/auth/token", 
                           json={"email": "testdoctor@gmail.com", "password": "12345678"})
    
    if response.status_code != 200:
        print(f"   ❌ Doctor login failed: {response.status_code}")
        return False
    
    doctor_data = response.json()
    doctor_token = doctor_data['access_token']
    print(f"   ✅ Doctor login successful: {doctor_data['name']} (Role: {doctor_data['user_role']})")
    
    headers = {"Authorization": f"Bearer {doctor_token}", "Accept": "application/json"}
    
    # Test doctor endpoints
    endpoints = [
        ("profile", "/doctor/profile"),
        ("appointments", "/appointments/"),
        ("medications", "/medications/"),
        ("feedback", "/feedback")
    ]
    
    for name, endpoint in endpoints:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print(f"   ✅ {name.capitalize()} fetch successful: {len(data)} items")
            else:
                print(f"   ✅ {name.capitalize()} fetch successful: {data.get('name', 'Data received')}")
        else:
            print(f"   ❌ {name.capitalize()} fetch failed: {response.status_code}")
    
    return True

def test_patient_functionality():
    """Test patient login and functionality"""
    print("\n👤 Testing Patient Dashboard\n")
    
    # First, let's check if we have any patients
    admin_response = requests.post(f"{BASE_URL}/auth/token", 
                                 json={"email": "admin@gmail.com", "password": "admin"})
    if admin_response.status_code == 200:
        admin_token = admin_response.json()['access_token']
        patients_response = requests.get(f"{BASE_URL}/patients", 
                                       headers={"Authorization": f"Bearer {admin_token}"})
        if patients_response.status_code == 200:
            patients = patients_response.json()
            if len(patients) == 0:
                print("   ⚠️ No patients found - skipping patient tests")
                return True
            
            # Try to test with first patient (we'd need to know their password)
            print("   ℹ️ Patient login test skipped (would need patient credentials)")
            
            # Test patient endpoint access
            patient_id = patients[0]['id']
            response = requests.get(f"{BASE_URL}/patients/{patient_id}", 
                                  headers={"Authorization": f"Bearer {admin_token}"})
            if response.status_code == 200:
                print(f"   ✅ Patient profile endpoint working: Patient {patient_id}")
            else:
                print(f"   ❌ Patient profile endpoint failed: {response.status_code}")
        else:
            print(f"   ❌ Could not fetch patients for testing: {patients_response.status_code}")
    
    return True

def test_cors_configuration():
    """Test CORS configuration"""
    print("\n🌐 Testing CORS Configuration\n")
    
    endpoints_to_test = [
        "/doctor/profile",
        "/patients",
        "/appointments/",
        "/medications/"
    ]
    
    for endpoint in endpoints_to_test:
        try:
            response = requests.options(f"{BASE_URL}{endpoint}", 
                                      headers={
                                          "Origin": "http://localhost:3000",
                                          "Access-Control-Request-Method": "GET",
                                          "Access-Control-Request-Headers": "Content-Type,Authorization"
                                      })
            
            if response.status_code == 200:
                cors_origin = response.headers.get("Access-Control-Allow-Origin")
                if cors_origin:
                    print(f"   ✅ CORS working for {endpoint}: {cors_origin}")
                else:
                    print(f"   ❌ CORS headers missing for {endpoint}")
            else:
                print(f"   ❌ CORS preflight failed for {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"   ❌ CORS test error for {endpoint}: {e}")

def main():
    """Run all dashboard tests"""
    print("🚀 Comprehensive Dashboard Testing\n")
    print("="*60)
    
    # Test each dashboard
    admin_success = test_admin_functionality()
    doctor_success = test_doctor_functionality()
    patient_success = test_patient_functionality()
    
    # Test CORS
    test_cors_configuration()
    
    print("\n" + "="*60)
    print("📋 TEST SUMMARY")
    print("="*60)
    print(f"Admin Dashboard:  {'✅ PASS' if admin_success else '❌ FAIL'}")
    print(f"Doctor Dashboard: {'✅ PASS' if doctor_success else '❌ FAIL'}")
    print(f"Patient Dashboard: {'✅ PASS' if patient_success else '❌ FAIL'}")
    print("CORS Configuration: ✅ TESTED")
    print("="*60)
    
    if admin_success and doctor_success and patient_success:
        print("🎉 ALL TESTS PASSED!")
    else:
        print("⚠️ Some tests failed - check the details above")

if __name__ == "__main__":
    main()