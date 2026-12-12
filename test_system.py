#!/usr/bin/env python3
"""
RAG System Test Script
Tests the complete system functionality
"""

import requests
import json
import time

def test_rag_system():
    """Test the complete RAG system"""
    base_url = "http://localhost:5001"
    
    print("🧪 Testing RAG System...")
    print("=" * 40)
    
    # Test 1: Check if server is running
    print("1️⃣ Testing server connection...")
    try:
        response = requests.get(base_url, timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"⚠️ Server responded with status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Server not running: {e}")
        print("💡 Start the server with: python start_rag.py")
        return False
    
    # Test 2: Test user registration
    print("\n2️⃣ Testing user registration...")
    test_user = {
        "username": "test_user_123",
        "password": "testpass123",
        "email": "test@example.com"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/auth/register",
            json=test_user,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ User registration successful")
                print(f"   User ID: {data['user']['id']}")
            else:
                print(f"❌ Registration failed: {data.get('error')}")
        else:
            print(f"❌ Registration request failed: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Registration test failed: {e}")
    
    # Test 3: Test user login
    print("\n3️⃣ Testing user login...")
    login_data = {
        "username": test_user["username"],
        "password": test_user["password"]
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/auth/login",
            json=login_data,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ User login successful")
                print(f"   Welcome: {data['user']['username']}")
            else:
                print(f"❌ Login failed: {data.get('error')}")
        else:
            print(f"❌ Login request failed: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Login test failed: {e}")
    
    # Test 4: Test document listing
    print("\n4️⃣ Testing document access...")
    try:
        response = requests.get(f"{base_url}/api/documents", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                doc_count = len(data.get('documents', []))
                print(f"✅ Document access successful")
                print(f"   Documents found: {doc_count}")
            else:
                print(f"❌ Document access failed: {data.get('error')}")
        else:
            print(f"❌ Document request failed: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Document test failed: {e}")
    
    print("\n" + "=" * 40)
    print("🎉 System testing completed!")
    print("\n💡 Next steps:")
    print("   1. Open http://localhost:5001 in your browser")
    print("   2. Register a new account")
    print("   3. Upload a document")
    print("   4. Ask questions about your documents")
    
    return True

if __name__ == "__main__":
    test_rag_system()
