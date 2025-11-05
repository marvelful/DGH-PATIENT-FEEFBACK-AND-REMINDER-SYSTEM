#!/usr/bin/env python3

import requests
import json

BASE_URL = "http://localhost:8000"

def check_available_endpoints():
    """Check what endpoints are available"""
    print("🔍 Checking available endpoints...\n")
    
    # Get OpenAPI schema
    try:
        response = requests.get(f"{BASE_URL}/openapi.json")
        if response.status_code == 200:
            schema = response.json()
            paths = schema.get("paths", {})
            
            print("📋 Available endpoints:")
            for path, methods in paths.items():
                method_list = list(methods.keys())
                print(f"  {path}: {method_list}")
            
            # Check specifically for appointments and medications
            print(f"\n🔍 Appointments endpoints:")
            for path in paths:
                if "appointment" in path.lower():
                    methods = list(paths[path].keys())
                    print(f"  {path}: {methods}")
            
            print(f"\n💊 Medications endpoints:")
            for path in paths:
                if "medication" in path.lower():
                    methods = list(paths[path].keys())
                    print(f"  {path}: {methods}")
                    
        else:
            print(f"❌ Failed to get OpenAPI schema: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_available_endpoints()