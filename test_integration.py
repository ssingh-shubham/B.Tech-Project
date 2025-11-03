"""
Integration Test Script for VAPSI System
Tests the connection between Flask frontend and FastAPI backend
"""
import sys
import time
import requests
from pathlib import Path

def test_fastapi_backend():
    """Test if FastAPI backend is running"""
    print("\n" + "="*50)
    print("Testing FastAPI Backend")
    print("="*50)
    
    try:
        response = requests.get("http://localhost:8000", timeout=5)
        if response.status_code == 200:
            print("[PASS] FastAPI backend is running")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"[FAIL] FastAPI returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to FastAPI backend on port 8000")
        print("   Make sure FastAPI server is running: cd Backend && python serve_pairs.py")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_flask_frontend():
    """Test if Flask frontend is running"""
    print("\n" + "="*50)
    print("Testing Flask Frontend")
    print("="*50)
    
    try:
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code in [200, 302, 301]:
            print("[PASS] Flask frontend is running")
            print(f"   Status Code: {response.status_code}")
            return True
        else:
            print(f"[FAIL] Flask returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to Flask frontend on port 5000")
        print("   Make sure Flask server is running: cd Frontend/VAPSI && python app.py")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_fastapi_image_match():
    """Test FastAPI image matching endpoint"""
    print("\n" + "="*50)
    print("Testing FastAPI Image Match Endpoint")
    print("="*50)
    
    # Check if test images exist
    test_img_path = Path("Frontend/VAPSI/static/uploads")
    if not test_img_path.exists():
        print("[SKIP] No test images found, skipping image match test")
        return None
    
    # Look for any image file
    image_files = list(test_img_path.glob("*.jpg")) + list(test_img_path.glob("*.jpeg")) + list(test_img_path.glob("*.png"))
    
    if len(image_files) < 2:
        print("[SKIP] Need at least 2 images for testing, skipping image match test")
        return None
    
    try:
        with open(image_files[0], 'rb') as f1, open(image_files[1], 'rb') as f2:
            files = {
                'file1': (image_files[0].name, f1, 'image/jpeg'),
                'file2': (image_files[1].name, f2, 'image/jpeg')
            }
            data = {
                'text1': 'test description 1',
                'text2': 'test description 2',
                'image_threshold': '0.70',
                'text_threshold': '0.60'
            }
            response = requests.post("http://localhost:8000/image/match", files=files, data=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                print("[PASS] Image match endpoint working")
                print(f"   Image Similarity: {result.get('image_similarity', 'N/A'):.4f}")
                print(f"   Text Similarity: {result.get('text_similarity', 'N/A'):.4f}")
                print(f"   Combined Score: {result.get('combined_score', 'N/A'):.4f}")
                print(f"   Decision: {result.get('decision', 'N/A')}")
                return True
            else:
                print(f"[FAIL] Image match endpoint returned status {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return False
    except Exception as e:
        print(f"[FAIL] Error testing image match: {e}")
        return False

def test_flask_compute_matches():
    """Test Flask compute_matches endpoint"""
    print("\n" + "="*50)
    print("Testing Flask Compute Matches Endpoint")
    print("="*50)
    
    try:
        response = requests.post("http://localhost:5000/compute_matches", timeout=60)
        if response.status_code == 200:
            result = response.json()
            print("[PASS] Compute matches endpoint working")
            print(f"   Message: {result.get('message', 'N/A')}")
            return True
        elif response.status_code == 404:
            result = response.json()
            print("[SKIP] No data found for matching (this is OK if database is empty)")
            print(f"   Message: {result.get('message', 'N/A')}")
            return None
        else:
            print(f"[FAIL] Compute matches returned status {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"[FAIL] Error testing compute_matches: {e}")
        return False

def main():
    print("\n" + "="*50)
    print("VAPSI Integration Test Suite")
    print("="*50)
    
    results = {}
    
    # Test FastAPI backend
    results['fastapi'] = test_fastapi_backend()
    
    # Test Flask frontend
    results['flask'] = test_flask_frontend()
    
    # Test FastAPI image matching if backend is up
    if results['fastapi']:
        results['image_match'] = test_fastapi_image_match()
    
    # Test Flask compute_matches if both are up
    if results['fastapi'] and results['flask']:
        results['compute_matches'] = test_flask_compute_matches()
    
    # Summary
    print("\n" + "="*50)
    print("Test Summary")
    print("="*50)
    
    for test_name, result in results.items():
        if result is True:
            status = "[PASS]"
        elif result is False:
            status = "[FAIL]"
        else:
            status = "[SKIP]"
        print(f"{test_name:20s}: {status}")
    
    print("\n" + "="*50)
    
    if all(r is True or r is None for r in results.values()):
        print("[PASS] All tests passed or skipped (no failures)")
        return 0
    else:
        print("[FAIL] Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())

