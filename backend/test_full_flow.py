#!/usr/bin/env python3
import requests
import json

# Test the complete admin flow as the frontend would do
backend_url = "http://localhost:8000"

print("=== Testing Complete Admin Authentication Flow ===\n")

# Step 1: Login
print("1. Admin Login Test")
login_data = {
    "email": "admin@gmail.com",
    "password": "admin"
}

try:
    response = requests.post(f"{backend_url}/auth/token", json=login_data)
    if response.status_code == 200:
        token_data = response.json()
        print(f"✅ Login successful")
        print(f"   Token Type: {token_data['token_type']}")
        print(f"   User ID: {token_data['user_id']}")
        print(f"   User Role: {token_data['user_role']}")
        print(f"   Name: {token_data['name']}")
        
        # Prepare headers for authenticated requests
        headers = {
            "Authorization": f"Bearer {token_data['access_token']}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        print("\n2. Testing Authenticated Endpoints")
        
        # Test all the endpoints the admin dashboard uses
        endpoints = [
            ("GET", "/doctor", "Get all doctors"),
            ("GET", "/patients", "Get all patients"), 
            ("GET", "/feedback", "Get all feedback"),
        ]
        
        all_success = True
        for method, endpoint, description in endpoints:
            try:
                response = requests.get(f"{backend_url}{endpoint}", headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ {description}: {len(data)} items")
                else:
                    print(f"❌ {description}: Status {response.status_code}")
                    print(f"   Error: {response.text}")
                    all_success = False
            except Exception as e:
                print(f"❌ {description}: Exception - {e}")
                all_success = False
        
        if all_success:
            print(f"\n🎉 All tests passed! The backend is ready for the frontend.")
            print(f"\n📋 Frontend Login Credentials:")
            print(f"   Email: admin@gmail.com")
            print(f"   Password: admin")
        else:
            print(f"\n⚠️  Some tests failed. Check the errors above.")
            
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(f"   Response: {response.text}")
        
except Exception as e:
    print(f"❌ Login exception: {e}")

print(f"\n=== Test Complete ===")