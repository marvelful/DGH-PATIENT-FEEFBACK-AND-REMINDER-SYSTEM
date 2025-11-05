#!/usr/bin/env python3
import requests
import json

# Test backend connectivity
backend_url = "http://localhost:8000"

print("Testing backend connectivity...")

# Test health endpoint
try:
    response = requests.get(f"{backend_url}/health")
    print(f"Health check: {response.status_code} - {response.json()}")
except Exception as e:
    print(f"Health check failed: {e}")

# Test admin login
print("\nTesting admin login...")
try:
    login_data = {
        "email": "admin@gmail.com",
        "password": "admin"
    }
    response = requests.post(f"{backend_url}/auth/token", json=login_data)
    print(f"Login response: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        print(f"Login successful: {token_data}")
        
        # Test authenticated request
        headers = {
            "Authorization": f"Bearer {token_data['access_token']}",
            "Content-Type": "application/json"
        }
        
        print("\nTesting authenticated requests...")
        
        # Test doctors endpoint
        response = requests.get(f"{backend_url}/doctor", headers=headers)
        print(f"Doctors endpoint: {response.status_code}")
        
        # Test feedback endpoint
        response = requests.get(f"{backend_url}/feedback", headers=headers)
        print(f"Feedback endpoint: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Feedback error: {response.text}")
            
    else:
        print(f"Login failed: {response.text}")
        
except Exception as e:
    print(f"Login test failed: {e}")