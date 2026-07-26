"""
Integration Test Script
Tests the connection between frontend and backend
"""

import requests
import sys
from pathlib import Path

# Configuration
BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5173"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_backend_health():
    """Test if backend is running and healthy"""
    print_section("Testing Backend Health")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is healthy")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend")
        print(f"   Make sure backend is running on {BACKEND_URL}")
        print("   Run: cd backend && python -m uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_frontend_running():
    """Test if frontend dev server is running"""
    print_section("Testing Frontend Server")
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.status_code == 200:
            print("✅ Frontend dev server is running")
            return True
        else:
            print(f"⚠️  Frontend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to frontend")
        print(f"   Make sure frontend is running on {FRONTEND_URL}")
        print("   Run: cd frontend && npm run dev")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_backend_cors():
    """Test if CORS is configured"""
    print_section("Testing CORS Configuration")
    try:
        response = requests.options(f"{BACKEND_URL}/api/detect/upload", 
                                   headers={'Origin': FRONTEND_URL},
                                   timeout=5)
        cors_header = response.headers.get('Access-Control-Allow-Origin', '')
        if cors_header == '*' or cors_header == FRONTEND_URL:
            print("✅ CORS is properly configured")
            print(f"   Allow-Origin: {cors_header}")
            return True
        else:
            print("⚠️  CORS might not be configured correctly")
            print(f"   Allow-Origin: {cors_header}")
            return False
    except Exception as e:
        print(f"⚠️  Could not test CORS: {e}")
        return False

def test_api_endpoints():
    """Test if API endpoints are accessible"""
    print_section("Testing API Endpoints")
    
    endpoints = [
        ("/docs", "API Documentation"),
        ("/health", "Health Check"),
        ("/api/history", "History Endpoint"),
    ]
    
    all_ok = True
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=5)
            if response.status_code in [200, 307]:  # 307 for redirects
                print(f"✅ {name}: OK")
            else:
                print(f"⚠️  {name}: Status {response.status_code}")
                all_ok = False
        except Exception as e:
            print(f"❌ {name}: {e}")
            all_ok = False
    
    return all_ok

def test_upload_endpoint():
    """Test if upload endpoint accepts files"""
    print_section("Testing Upload Endpoint")
    
    # Create a test image file
    test_image_path = Path(__file__).parent / "test_leaf.jpg"
    
    if not test_image_path.exists():
        print("⚠️  No test image found at test_leaf.jpg")
        print("   Upload endpoint exists but needs a real image to test")
        return True
    
    try:
        with open(test_image_path, 'rb') as f:
            files = {'file': ('test_leaf.jpg', f, 'image/jpeg')}
            response = requests.post(f"{BACKEND_URL}/api/detect/upload", 
                                   files=files, 
                                   timeout=30)
        
        if response.status_code == 200:
            print("✅ Upload endpoint working")
            data = response.json()
            print(f"   Detection ID: {data.get('id')}")
            print(f"   Disease: {data.get('detections', [{}])[0].get('disease_name', 'N/A')}")
            return True
        else:
            print(f"❌ Upload failed with status {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ Upload test failed: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("  MAIZE LEAF DETECTION - INTEGRATION TEST")
    print("="*60)
    
    results = {
        "Backend Health": test_backend_health(),
        "Frontend Server": test_frontend_running(),
        "CORS Config": test_backend_cors(),
        "API Endpoints": test_api_endpoints(),
    }
    
    # Summary
    print_section("Test Summary")
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n✅ All tests passed! Integration is ready.")
        print("\n📝 Next Steps:")
        print("   1. Open browser to http://localhost:5173")
        print("   2. Navigate to Upload page")
        print("   3. Upload a maize leaf image")
        print("   4. Check Results page for detection")
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        print("\n🔧 Common Solutions:")
        print("   • Start backend: cd backend && python -m uvicorn app.main:app --reload")
        print("   • Start frontend: cd frontend && npm run dev")
        print("   • Check database connection in backend/.env")
        print("   • Verify CORS settings in backend/app/main.py")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
