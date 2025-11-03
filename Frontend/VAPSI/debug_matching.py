"""
Debug script to test matching functionality
Run this to diagnose why matching isn't working
"""

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from app import app, db, Register, Sighting, RegisterSightingMatch, compare_images_via_api, prepare_register_text, prepare_sighting_text, FASTAPI_BASE_URL, http_session

def test_backend_connection():
    """Test if backend is accessible"""
    print("\n=== Testing Backend Connection ===")
    try:
        response = http_session.get(f'{FASTAPI_BASE_URL}', timeout=5)
        print(f"[OK] Backend is accessible: {response.status_code}")
        print(f"  Response: {response.json()}")
        return True
    except Exception as e:
        print(f"[ERROR] Backend NOT accessible: {e}")
        print(f"  URL: {FASTAPI_BASE_URL}")
        return False

def test_data_availability():
    """Check if we have registers and sightings"""
    print("\n=== Testing Data Availability ===")
    with app.app_context():
        registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
        sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()
        
        print(f"Registers with photos: {len(registers)}")
        for r in registers[:3]:
            print(f"  - ID {r.id}: {r.first_name} {r.last_name}, Photo: {r.primary_photo}")
        
        print(f"Sightings with photos: {len(sightings)}")
        for s in sightings[:3]:
            print(f"  - ID {s.id}: Location {s.location}, Photo: {s.photo_path}")
        
        return len(registers) > 0 and len(sightings) > 0

def test_file_paths():
    """Check if photo files actually exist"""
    print("\n=== Testing File Paths ===")
    with app.app_context():
        upload_folder = app.config['UPLOAD_FOLDER']
        print(f"Upload folder: {upload_folder}")
        print(f"Exists: {os.path.exists(upload_folder)}")
        
        registers = Register.query.filter(Register.primary_photo.isnot(None)).limit(3).all()
        sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).limit(3).all()
        
        print("\nRegister photos:")
        for r in registers:
            photo_path = os.path.join(upload_folder, os.path.basename(r.primary_photo))
            exists = os.path.exists(photo_path)
            print(f"  - {r.primary_photo} -> {exists} ({photo_path if not exists else 'OK'})")
        
        print("\nSighting photos:")
        for s in sightings:
            photo_path = os.path.join(upload_folder, os.path.basename(s.photo_path))
            exists = os.path.exists(photo_path)
            print(f"  - {s.photo_path} -> {exists} ({photo_path if not exists else 'OK'})")

def test_single_comparison():
    """Test a single image comparison"""
    print("\n=== Testing Single Comparison ===")
    with app.app_context():
        register = Register.query.filter(Register.primary_photo.isnot(None)).first()
        sighting = Sighting.query.filter(Sighting.photo_path.isnot(None)).first()
        
        if not register or not sighting:
            print("[ERROR] No registers or sightings found")
            return False
        
        print(f"Comparing Register {register.id} with Sighting {sighting.id}")
        
        register_text = prepare_register_text(register)
        sighting_text = prepare_sighting_text(sighting)
        
        print(f"\nRegister text: {register_text[:100]}...")
        print(f"Sighting text: {sighting_text[:100]}...")
        
        register_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(register.primary_photo))
        sighting_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(sighting.photo_path))
        
        if not os.path.exists(register_photo_path):
            print(f"[ERROR] Register photo not found: {register_photo_path}")
            return False
        if not os.path.exists(sighting_photo_path):
            print(f"[ERROR] Sighting photo not found: {sighting_photo_path}")
            return False
        
        print(f"\nCalling FastAPI...")
        try:
            result = compare_images_via_api(
                register_photo_path,
                sighting_photo_path,
                register_text,
                sighting_text
            )
            
            if result:
                print("\n[SUCCESS] Comparison successful!")
                print(f"  Image similarity: {result.get('image_similarity', 'N/A')}")
                print(f"  Text similarity: {result.get('text_similarity', 'N/A')}")
                print(f"  Combined score: {result.get('combined_score', 'N/A')}")
                print(f"  Decision: {result.get('decision', 'N/A')}")
                print(f"  Category: {result.get('category', 'N/A')}")
                return True
            else:
                print("[ERROR] Comparison returned None")
                return False
        except Exception as e:
            print(f"[ERROR] Comparison failed: {e}")
            import traceback
            traceback.print_exc()
            return False

def test_database_scores():
    """Check what scores are in database"""
    print("\n=== Testing Database Scores ===")
    with app.app_context():
        matches = RegisterSightingMatch.query.limit(10).all()
        print(f"Total matches in database: {RegisterSightingMatch.query.count()}")
        
        if matches:
            print("\nSample scores:")
            for m in matches[:5]:
                print(f"  Register {m.register_id} <-> Sighting {m.sighting_id}: {m.similarity_score:.4f}")
        else:
            print("  No matches found in database")

if __name__ == '__main__':
    print("="*70)
    print("MATCHING SYSTEM DIAGNOSTIC")
    print("="*70)
    
    with app.app_context():
        # Run all tests
        backend_ok = test_backend_connection()
        data_ok = test_data_availability()
        test_file_paths()
        
        if backend_ok and data_ok:
            test_single_comparison()
        
        test_database_scores()
    
    print("\n" + "="*70)
    print("DIAGNOSTIC COMPLETE")
    print("="*70)

