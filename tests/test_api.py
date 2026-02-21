#!/usr/bin/env python3
"""
Test script for QA Test Case Generator API
"""

import requests
import json
import time
from pathlib import Path

API_BASE = "http://localhost:8000/api/v1"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_health():
    """Test health endpoint"""
    print_section("Testing Health Endpoint")
    
    response = requests.get(f"{API_BASE}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200, "Health check failed"
    print("✅ Health check passed")

def test_generate_from_text():
    """Test generating test cases from text"""
    print_section("Testing Text Input")
    
    sample_text = """
    User Login Feature:
    - Users can login with email and password
    - Password must be at least 8 characters with uppercase, lowercase, and numbers
    - Account locks after 3 failed login attempts
    - Users can reset password via email
    - "Remember me" checkbox keeps users logged in for 30 days
    """
    
    payload = {
        "input_type": "text",
        "content": sample_text
    }
    
    print("Sending request...")
    start_time = time.time()
    
    response = requests.post(f"{API_BASE}/generate", json=payload)
    
    elapsed_time = time.time() - start_time
    
    print(f"Status Code: {response.status_code}")
    print(f"Processing Time: {elapsed_time:.2f}s")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nGenerated {data['total_count']} test cases")
        print(f"Session ID: {data['session_id']}")
        
        # Show first test case
        if data['test_cases']:
            print("\nFirst Test Case:")
            tc = data['test_cases'][0]
            print(f"  ID: {tc['test_case_id']}")
            print(f"  Description: {tc['description']}")
            print(f"  Type: {tc['type']}")
            print(f"  Priority: {tc['priority']}")
            print(f"  Steps: {len(tc['steps'])}")
        
        print("✅ Text generation test passed")
        return data['session_id']
    else:
        print(f"❌ Test failed: {response.text}")
        return None

def test_generate_from_url():
    """Test generating test cases from URL"""
    print_section("Testing URL Input")
    
    payload = {
        "input_type": "url",
        "content": "https://example.com"
    }
    
    print("Sending request...")
    response = requests.post(f"{API_BASE}/generate", json=payload, timeout=60)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Generated {data['total_count']} test cases")
        print("✅ URL generation test passed")
    else:
        print(f"⚠️  URL test failed (expected): {response.json().get('detail', 'Unknown error')}")

def test_export(session_id):
    """Test exporting test cases"""
    if not session_id:
        print("⚠️  Skipping export test (no session ID)")
        return
    
    print_section("Testing Export Functionality")
    
    # Test Excel export
    payload = {
        "session_id": session_id,
        "format": "excel",
        "include_metadata": True
    }
    
    print("Exporting to Excel...")
    response = requests.post(f"{API_BASE}/export", json=payload)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Export successful!")
        print(f"  File: {data['file_name']}")
        print(f"  Size: {data['file_size']} bytes")
        print(f"  Download URL: {data['download_url']}")
        print("✅ Export test passed")
    else:
        print(f"❌ Export test failed: {response.text}")

def test_upload_file():
    """Test file upload"""
    print_section("Testing File Upload")
    
    # Create a sample file
    sample_file = Path("test_sample.txt")
    sample_file.write_text("""
    API Authentication Requirements:
    
    1. JWT-based authentication
    2. Token expiration: 1 hour
    3. Refresh token: 7 days
    4. OAuth2 support (Google, GitHub)
    5. Rate limiting: 100 requests per minute
    """)
    
    try:
        with open(sample_file, 'rb') as f:
            files = {'file': ('test_sample.txt', f, 'text/plain')}
            data = {'input_type': 'text'}
            
            print("Uploading file...")
            response = requests.post(f"{API_BASE}/upload", files=files, data=data)
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Upload successful!")
                print(f"  Session ID: {result['session_id']}")
                print("✅ File upload test passed")
                return result['session_id']
            else:
                print(f"❌ Upload test failed: {response.text}")
    finally:
        # Clean up
        if sample_file.exists():
            sample_file.unlink()

def test_sessions():
    """Test session management"""
    print_section("Testing Session Management")
    
    response = requests.get(f"{API_BASE}/sessions")
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Active sessions: {data['total']}")
        if data['sessions']:
            print("\nSessions:")
            for session in data['sessions'][:3]:  # Show first 3
                print(f"  - {session['session_id']}: {session['test_case_count']} test cases")
        print("✅ Session management test passed")
    else:
        print(f"❌ Session test failed: {response.text}")

def run_all_tests():
    """Run all tests"""
    print("\n" + "🧪"*30)
    print("QA Test Case Generator - API Tests")
    print("🧪"*30)
    
    try:
        # Basic tests
        test_health()
        
        # Generation tests
        session_id = test_generate_from_text()
        test_generate_from_url()
        
        # Export test
        test_export(session_id)
        
        # File upload test
        upload_session = test_upload_file()
        
        # Session management
        test_sessions()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED WITH ERROR:")
        print(f"   {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\nMake sure the backend server is running at http://localhost:8000")
    input("Press Enter to start tests...")
    
    run_all_tests()
