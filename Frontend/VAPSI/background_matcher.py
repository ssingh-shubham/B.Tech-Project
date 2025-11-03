"""
Background Matching Script
Calculates similarity scores for all possible register-sighting pairs
and saves them to the database. Runs automatically after reports are submitted.
"""

import os
import sys
import threading
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from app import (
    app, db, Register, Sighting, RegisterSightingMatch,
    compare_images_via_api, prepare_register_text, prepare_sighting_text,
    FASTAPI_BASE_URL, http_session
)

def compute_all_matches_background():
    """
    Background function that computes similarity scores for ALL possible 
    register-sighting pairs and saves them to the database.
    """
    with app.app_context():
        try:
            # Check if FastAPI backend is available
            try:
                response = http_session.get(f'{FASTAPI_BASE_URL}', timeout=2)
                if response.status_code != 200:
                    print(f"[Background Matcher] Warning: Backend returned status {response.status_code}")
                    return
            except Exception as e:
                print(f"[Background Matcher] ERROR: Backend not available: {e}")
                return
            
            # Get all registers and sightings with photos
            registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
            sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()
            
            if not registers or not sightings:
                print(f"[Background Matcher] No registers or sightings with photos found")
                return
            
            print(f"\n[Background Matcher] Computing all possible matches...")
            print(f"[Background Matcher] Registers: {len(registers)}, Sightings: {len(sightings)}")
            print(f"[Background Matcher] Total pairs to process: {len(registers) * len(sightings)}")
            
            matches_to_store = []
            updated_count = 0
            processed_count = 0
            
            for register in registers:
                register_text = prepare_register_text(register)
                register_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(register.primary_photo))
                
                if not os.path.exists(register_photo_path):
                    continue
                
                for sighting in sightings:
                    sighting_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(sighting.photo_path))
                    if not os.path.exists(sighting_photo_path):
                        continue
                    
                    sighting_text = prepare_sighting_text(sighting)
                    
                    # Compute similarity using FastAPI
                    try:
                        result = compare_images_via_api(
                            register_photo_path,
                            sighting_photo_path,
                            register_text,
                            sighting_text
                        )
                        processed_count += 1
                    except Exception as e:
                        print(f"[Background Matcher] Error comparing register {register.id} with sighting {sighting.id}: {e}")
                        continue
                    
                    if not result:
                        continue
                    
                    combined_score = result.get('combined_score', 0.0)
                    
                    # Save ALL scores (not just above threshold) to database
                    existing_match = RegisterSightingMatch.query.filter_by(
                        register_id=register.id,
                        sighting_id=sighting.id
                    ).first()
                    
                    if existing_match:
                        existing_match.similarity_score = combined_score
                        updated_count += 1
                    else:
                        match = RegisterSightingMatch(
                            register_id=register.id,
                            sighting_id=sighting.id,
                            similarity_score=combined_score
                        )
                        matches_to_store.append(match)
                    
                    # Progress update every 10 pairs
                    if processed_count % 10 == 0:
                        print(f"[Background Matcher] Processed {processed_count} pairs...")
            
            # Commit all changes
            if matches_to_store:
                db.session.bulk_save_objects(matches_to_store)
                print(f"[Background Matcher] Stored {len(matches_to_store)} new match scores")
            
            if updated_count > 0 or matches_to_store:
                db.session.commit()
                if updated_count > 0:
                    print(f"[Background Matcher] Updated {updated_count} existing match scores")
            
            total = len(matches_to_store) + updated_count
            print(f"[Background Matcher] Complete! Total scores saved/updated: {total}")
            print(f"[Background Matcher] Format: id, register_id, sighting_id, similarity_score")
            
        except Exception as e:
            print(f"[Background Matcher] Error: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

def run_background_matching():
    """
    Start background matching in a separate thread.
    This runs automatically and doesn't block the main Flask application.
    """
    thread = threading.Thread(target=compute_all_matches_background, daemon=True)
    thread.start()
    print(f"[Background Matcher] Started background matching thread")
    return thread

def compute_matches_for_new_entry(entry_type, entry_id):
    """
    Compute matches when a new register or sighting is added.
    This runs in background and saves ALL scores.
    
    Args:
        entry_type: 'register' or 'sighting'
        entry_id: ID of the new entry
    """
    def background_task():
        with app.app_context():
            try:
                # Check backend
                try:
                    http_session.get(f'{FASTAPI_BASE_URL}', timeout=2)
                except:
                    print(f"[Auto-Match] Backend not available, skipping")
                    return
                
                if entry_type == 'register':
                    register = db.session.get(Register, entry_id)
                    if not register or not register.primary_photo:
                        return
                    
                    sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()
                    register_text = prepare_register_text(register)
                    register_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(register.primary_photo))
                    
                    if not os.path.exists(register_photo_path):
                        return
                    
                    matches_to_store = []
                    
                    for sighting in sightings:
                        sighting_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(sighting.photo_path))
                        if not os.path.exists(sighting_photo_path):
                            continue
                        
                        sighting_text = prepare_sighting_text(sighting)
                        
                        try:
                            result = compare_images_via_api(
                                register_photo_path,
                                sighting_photo_path,
                                register_text,
                                sighting_text
                            )
                        except:
                            continue
                        
                        if not result:
                            continue
                        
                        combined_score = result.get('combined_score', 0.0)
                        
                        # Save ALL scores to database
                        existing_match = RegisterSightingMatch.query.filter_by(
                            register_id=entry_id,
                            sighting_id=sighting.id
                        ).first()
                        
                        if existing_match:
                            existing_match.similarity_score = combined_score
                        else:
                            match = RegisterSightingMatch(
                                register_id=entry_id,
                                sighting_id=sighting.id,
                                similarity_score=combined_score
                            )
                            matches_to_store.append(match)
                    
                    if matches_to_store:
                        db.session.bulk_save_objects(matches_to_store)
                    db.session.commit()
                    print(f"[Auto-Match] Saved {len(matches_to_store)} match scores for register {entry_id}")
                
                elif entry_type == 'sighting':
                    sighting = db.session.get(Sighting, entry_id)
                    if not sighting or not sighting.photo_path:
                        return
                    
                    registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
                    sighting_text = prepare_sighting_text(sighting)
                    sighting_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(sighting.photo_path))
                    
                    if not os.path.exists(sighting_photo_path):
                        return
                    
                    matches_to_store = []
                    
                    for register in registers:
                        register_photo_path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(register.primary_photo))
                        if not os.path.exists(register_photo_path):
                            continue
                        
                        register_text = prepare_register_text(register)
                        
                        try:
                            result = compare_images_via_api(
                                register_photo_path,
                                sighting_photo_path,
                                register_text,
                                sighting_text
                            )
                        except:
                            continue
                        
                        if not result:
                            continue
                        
                        combined_score = result.get('combined_score', 0.0)
                        
                        # Save ALL scores to database
                        existing_match = RegisterSightingMatch.query.filter_by(
                            register_id=register.id,
                            sighting_id=entry_id
                        ).first()
                        
                        if existing_match:
                            existing_match.similarity_score = combined_score
                        else:
                            match = RegisterSightingMatch(
                                register_id=register.id,
                                sighting_id=entry_id,
                                similarity_score=combined_score
                            )
                            matches_to_store.append(match)
                    
                    if matches_to_store:
                        db.session.bulk_save_objects(matches_to_store)
                    db.session.commit()
                    print(f"[Auto-Match] Saved {len(matches_to_store)} match scores for sighting {entry_id}")
                    
            except Exception as e:
                print(f"[Auto-Match] Error: {e}")
                import traceback
                traceback.print_exc()
                db.session.rollback()
    
    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    return thread

