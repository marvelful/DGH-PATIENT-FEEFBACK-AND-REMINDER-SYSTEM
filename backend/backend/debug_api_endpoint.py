#!/usr/bin/env python3

import requests
import json
from datetime import datetime, timedelta
from jose import jwt

# Backend URL
BASE_URL = "http://localhost:8000"
SECRET_KEY = "your_secret_key"  # Same as in auth.py
ALGORITHM = "HS256"

def create_test_admin_token():
    """Create a test admin token manually"""
    print("🔑 Creating test admin token manually...")
    
    payload = {
        "sub": "2",  # Admin user ID
        "role": "admin",
        "exp": datetime.utcnow() + timedelta(minutes=30)
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    print(f"   ✅ Token created: {token[:50]}...")
    return token

def test_doctor_creation_with_debug():
    """Test doctor creation with detailed debugging"""
    print("\n🔬 Testing Doctor Creation API Endpoint with Debug Info\n")
    
    # Get admin token
    admin_token = create_test_admin_token()
    
    # Prepare doctor data
    timestamp = datetime.now().strftime("%H%M%S")
    doctor_data = {
        "name": f"API Debug Doctor {timestamp}",
        "specialty": "general",
        "email": f"apidebug{timestamp}@gmail.com",
        "is_active": True,
        "password": "apidebug123"
    }
    
    headers = {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }
    
    print(f"📤 Sending POST request to {BASE_URL}/doctor")
    print(f"📋 Headers: {headers}")
    print(f"📝 Data: {json.dumps(doctor_data, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/doctor",
            headers=headers,
            json=doctor_data,
            timeout=10
        )
        
        print(f"\n📨 Response Status: {response.status_code}")
        print(f"📨 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 201:
            result = response.json()
            print(f"✅ SUCCESS! Doctor created:")
            print(f"   🆔 ID: {result.get('id')}")
            print(f"   👤 Name: {result.get('name')}")
            print(f"   📧 Email: {result.get('email')}")
            return True
        else:
            print(f"❌ FAILED! Status: {response.status_code}")
            try:
                error_detail = response.json()
                print(f"   💬 Error: {json.dumps(error_detail, indent=2)}")
            except:
                print(f"   💬 Raw Error: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ REQUEST FAILED: {e}")
        return False

def test_simple_get_request():
    """Test a simple GET request to make sure the server is responsive"""
    print("\n🌐 Testing simple GET request to /health")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"   📨 Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Health check passed: {response.json()}")
            return True
        else:
            print(f"   ❌ Health check failed")
            return False
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return False

def main():
    print("🚀 Starting API Endpoint Debug Session\n")
    
    # Test 1: Basic connectivity
    if not test_simple_get_request():
        print("❌ Basic connectivity failed - cannot proceed")
        return
    
    # Test 2: Doctor creation
    success = test_doctor_creation_with_debug()
    
    print("\n" + "="*60)
    if success:
        print("🎉 API endpoint test completed successfully!")
    else:
        print("❌ API endpoint test failed - check the debug info above")
    print("="*60)

if __name__ == "__main__":
    main()