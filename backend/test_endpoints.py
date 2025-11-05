#!/usr/bin/env python3
import requests
import json

# Test backend connectivity
backend_url = "http://localhost:8000"

# First login
login_data = {
    "email": "admin@gmail.com",
    "password": "admin"
}

response = requests.post(f"{backend_url}/auth/token", json=login_data)
token_data = response.json()

headers = {
    "Authorization": f"Bearer {token_data['access_token']}",
    "Content-Type": "application/json"
}

print("Testing individual endpoints with detailed error info...\n")

endpoints = [
    ("GET", "/doctor", "Get all doctors"),
    ("GET", "/patients", "Get all patients"),
    ("GET", "/feedback", "Get all feedback"),
    ("GET", "/statistics/hospital", "Get hospital statistics"),
]

for method, endpoint, description in endpoints:
    try:
        print(f"Testing {method} {endpoint} - {description}")
        
        if method == "GET":
            response = requests.get(f"{backend_url}{endpoint}", headers=headers)
        elif method == "POST":
            response = requests.post(f"{backend_url}{endpoint}", headers=headers, json={})
            
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                if isinstance(data, list):
                    print(f"  Result: {len(data)} items returned")
                else:
                    print(f"  Result: {type(data)} returned")
            except:
                print(f"  Result: Non-JSON response")
        else:
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"  Exception: {e}")
    
    print()