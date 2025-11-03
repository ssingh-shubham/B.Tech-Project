import os
import requests
from datetime import datetime
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import threading

from dotenv import load_dotenv
from flask import (Flask, flash, redirect, render_template, request, session,
                   url_for)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

# Background matching functions (moved here to avoid circular imports)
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
                print(f"[Auto-Match] Starting background task for {entry_type} {entry_id}")
                # Check backend
                try:
                    response = http_session.get(f'{FASTAPI_BASE_URL}', timeout=2)
                    print(f"[Auto-Match] Backend check: {response.status_code}")
                except Exception as be:
                    print(f"[Auto-Match] Backend not available, skipping: {be}")
                    return
                
                if entry_type == 'register':
                    print(f"[Auto-Match] Processing register {entry_id}")
                    register = db.session.get(Register, entry_id)
                    if not register:
                        print(f"[Auto-Match] Register {entry_id} not found in database")
                        return
                    if not register.primary_photo:
                        print(f"[Auto-Match] Register {entry_id} has no primary photo")
                        return
                    
                    sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()
                    print(f"[Auto-Match] Found {len(sightings)} sightings to compare against")
                    if len(sightings) == 0:
                        print(f"[Auto-Match] No sightings available for comparison")
                        return
                    
                    register_text = prepare_register_text(register)
                    register_photo_path = normalize_photo_path(register.primary_photo, app.config['UPLOAD_FOLDER'])
                    
                    if not register_photo_path or not os.path.exists(register_photo_path):
                        print(f"[Auto-Match] Register {entry_id} photo not found: {register_photo_path}")
                        return
                    
                    print(f"[Auto-Match] Register photo found: {register_photo_path}")
                    
                    matches_to_store = []
                    
                    for sighting in sightings:
                        sighting_photo_path = normalize_photo_path(sighting.photo_path, app.config['UPLOAD_FOLDER'])
                        if not sighting_photo_path or not os.path.exists(sighting_photo_path):
                            print(f"[Auto-Match] Sighting {sighting.id} photo not found: {sighting_photo_path}")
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
                        
                        # Save ALL scores to database (even low scores for ranking)
                        existing_match = RegisterSightingMatch.query.filter_by(
                            register_id=entry_id,
                            sighting_id=sighting.id
                        ).first()
                        
                        if existing_match:
                            existing_match.similarity_score = combined_score
                            updated_count += 1
                        else:
                            match = RegisterSightingMatch(
                                register_id=entry_id,
                                sighting_id=sighting.id,
                                similarity_score=combined_score
                            )
                            matches_to_store.append(match)
                        
                        # Debug output for first few comparisons
                        if len(matches_to_store) + updated_count <= 5:
                            print(f"  [Debug] Register {entry_id} <-> Sighting {sighting.id}: {combined_score:.4f} (img: {result.get('image_similarity', 0):.4f}, text: {result.get('text_similarity', 0):.4f})")
                    
                    if matches_to_store:
                        db.session.bulk_save_objects(matches_to_store)
                    db.session.commit()
                    print(f"[Auto-Match] COMPLETE: Saved {len(matches_to_store)} new match scores for register {entry_id}")
                    if updated_count > 0:
                        print(f"[Auto-Match] Also updated {updated_count} existing match scores")
                
                elif entry_type == 'sighting':
                    print(f"[Auto-Match] Processing sighting {entry_id}")
                    sighting = db.session.get(Sighting, entry_id)
                    if not sighting:
                        print(f"[Auto-Match] Sighting {entry_id} not found in database")
                        return
                    if not sighting.photo_path:
                        print(f"[Auto-Match] Sighting {entry_id} has no photo")
                        return
                    
                    registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
                    print(f"[Auto-Match] Found {len(registers)} registers to compare against")
                    if len(registers) == 0:
                        print(f"[Auto-Match] No registers available for comparison")
                        return
                    
                    sighting_text = prepare_sighting_text(sighting)
                    sighting_photo_path = normalize_photo_path(sighting.photo_path, app.config['UPLOAD_FOLDER'])
                    
                    if not sighting_photo_path or not os.path.exists(sighting_photo_path):
                        print(f"[Auto-Match] Sighting {entry_id} photo not found: {sighting_photo_path}")
                        return
                    
                    print(f"[Auto-Match] Sighting photo found: {sighting_photo_path}")
                    
                    matches_to_store = []
                    
                    for register in registers:
                        register_photo_path = normalize_photo_path(register.primary_photo, app.config['UPLOAD_FOLDER'])
                        if not register_photo_path or not os.path.exists(register_photo_path):
                            print(f"[Auto-Match] Register {register.id} photo not found: {register_photo_path}")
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
                        
                        # Save ALL scores to database (even low scores for ranking)
                        existing_match = RegisterSightingMatch.query.filter_by(
                            register_id=register.id,
                            sighting_id=entry_id
                        ).first()
                        
                        if existing_match:
                            existing_match.similarity_score = combined_score
                            updated_count += 1
                        else:
                            match = RegisterSightingMatch(
                                register_id=register.id,
                                sighting_id=entry_id,
                                similarity_score=combined_score
                            )
                            matches_to_store.append(match)
                        
                        # Debug output for first few comparisons
                        if len(matches_to_store) + updated_count <= 5:
                            print(f"  [Debug] Register {register.id} <-> Sighting {entry_id}: {combined_score:.4f} (img: {result.get('image_similarity', 0):.4f}, text: {result.get('text_similarity', 0):.4f})")
                    
                    if matches_to_store:
                        db.session.bulk_save_objects(matches_to_store)
                    db.session.commit()
                    print(f"[Auto-Match] COMPLETE: Saved {len(matches_to_store)} new match scores for sighting {entry_id}")
                    if updated_count > 0:
                        print(f"[Auto-Match] Also updated {updated_count} existing match scores")
                else:
                    print(f"[Auto-Match] Unknown entry_type: {entry_type}")
                    
            except Exception as e:
                print(f"[Auto-Match] ERROR: {e}")
                import traceback
                traceback.print_exc()
                try:
                    db.session.rollback()
                except:
                    pass
    
    print(f"[Auto-Match] Creating background thread for {entry_type} {entry_id}")
    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    print(f"[Auto-Match] Background thread started")
    return thread

# Load environment variables from .env file (if exists)
load_dotenv()

# Initialize Flask app and set up secret key from environment variable
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'default_fallback_key')  # Default fallback key for development

# Database Configuration with Connection Pooling
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Ssingh%402534@localhost:3306/vapsi_db?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 5,
    'pool_recycle': 3600,  # Recycle connections after 1 hour
    'pool_pre_ping': True,  # Verify connections before using
    'max_overflow': 10,
    'pool_timeout': 20
}
db = SQLAlchemy(app)

# FastAPI Backend Configuration
FASTAPI_BASE_URL = os.getenv('FASTAPI_BASE_URL', 'http://localhost:8000')

# Configure requests session with connection pooling and retries
# Using http_session to avoid conflict with Flask's session
http_session = requests.Session()
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
)
adapter = HTTPAdapter(
    max_retries=retry_strategy,
    pool_connections=10,
    pool_maxsize=20
)
http_session.mount("http://", adapter)
http_session.mount("https://", adapter)

# File upload settings - Fixed path relative to app.py location
BASE_DIR = Path(__file__).parent
UPLOAD_FOLDER = BASE_DIR / 'static' / 'uploads'
app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# ------------------- Models -------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Register(db.Model):
    __tablename__ = 'Register'  # Match SQL schema table name
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(20))
    age = db.Column(db.Integer)
    description = db.Column('Description', db.String(255))  # Match SQL schema column name and type
    primary_photo = db.Column(db.String(255))
    additional_photos = db.Column(db.String(255))
    last_seen_date = db.Column(db.String(20))
    last_seen_time = db.Column(db.String(20))
    last_seen_location = db.Column(db.String(255))
    reporter_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    relationship = db.Column(db.String(50))

class Sighting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person_name = db.Column(db.String(255))
    sighting_datetime = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    photo_path = db.Column(db.String(500))
    reporter_name = db.Column(db.String(255))
    email = db.Column(db.String(255))

class RegisterSightingMatch(db.Model):
    __tablename__ = 'register_sighting_matches'
    id = db.Column(db.Integer, primary_key=True)
    register_id = db.Column(db.Integer, db.ForeignKey('Register.id'), nullable=False)  # Match capitalized table name
    sighting_id = db.Column(db.Integer, db.ForeignKey('sighting.id'), nullable=False)
    similarity_score = db.Column(db.Float, nullable=False)

# ------------------- Utility -------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def compare_images_via_api(image1_path, image2_path, text1="", text2="", image_threshold=0.60, text_threshold=0.65):
    """
    Compare two images using FastAPI backend with optional text fusion.
    Returns similarity scores and match decision.
    """
    try:
        with open(image1_path, 'rb') as f1, open(image2_path, 'rb') as f2:
            files = {
                'file1': (os.path.basename(image1_path), f1, 'image/jpeg'),
                'file2': (os.path.basename(image2_path), f2, 'image/jpeg')
            }
            data = {
                'text1': text1,
                'text2': text2,
                'image_threshold': image_threshold,
                'text_threshold': text_threshold
            }
            response = http_session.post(f'{FASTAPI_BASE_URL}/image/match', files=files, data=data, timeout=30)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"FastAPI error: {response.status_code} - {response.text}")
                return None
    except Exception as e:
        print(f"Error calling FastAPI: {e}")
        return None

def compare_text_via_api(text1, text2):
    """
    Compare two text descriptions using FastAPI backend.
    Returns similarity score.
    """
    try:
        response = http_session.post(
            f'{FASTAPI_BASE_URL}/text/similarity',
            json={'text1': text1, 'text2': text2},
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get('similarity', 0.0)
        else:
            print(f"FastAPI text error: {response.status_code} - {response.text}")
            return 0.0
    except Exception as e:
        print(f"Error calling FastAPI text endpoint: {e}")
        return 0.0

def prepare_register_text(entry):
    """Prepare text from Register entry for matching"""
    fields = [
        entry.first_name,
        entry.last_name,
        entry.gender,
        str(entry.age) if entry.age else "",
        entry.description or "",
        entry.last_seen_date or "",
        entry.last_seen_time or "",
        entry.last_seen_location or ""
    ]
    return " ".join(str(f) for f in fields if f).strip()

def prepare_sighting_text(entry):
    """Prepare text from Sighting entry for matching"""
    fields = [
        entry.person_name or "",
        str(entry.sighting_datetime) if entry.sighting_datetime else "",
        entry.location or "",
        entry.description or ""
    ]
    return " ".join(str(f) for f in fields if f).strip()

def normalize_photo_path(photo_path, upload_folder):
    """
    Normalize photo path to handle both 'uploads/filename' and 'uploads\\filename'
    Returns absolute path to photo file
    """
    if not photo_path:
        return None
    
    # Remove any 'uploads/' or 'uploads\' prefix
    filename = photo_path.replace('uploads/', '').replace('uploads\\', '')
    filename = filename.replace('/', os.sep).replace('\\', os.sep)
    
    # Get just the basename
    filename = os.path.basename(filename)
    
    # Join with upload folder
    full_path = os.path.join(upload_folder, filename)
    
    return full_path

def compute_all_matches_background():
    """
    Background function that computes similarity scores for ALL possible 
    register-sighting pairs and saves them to the database.
    This is the same logic as compute_all_scores.py but integrated into app.
    """
    with app.app_context():
        try:
            print(f"\n[Compute All Scores] Starting computation for ALL pairs...")
            # Check if FastAPI backend is available
            try:
                response = http_session.get(f'{FASTAPI_BASE_URL}', timeout=2)
                if response.status_code != 200:
                    print(f"[Compute All Scores] Warning: Backend returned status {response.status_code}")
                    return
            except Exception as e:
                print(f"[Compute All Scores] ERROR: Backend not available: {e}")
                return
            
            # Get all registers and sightings with photos
            registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
            sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()
            
            if not registers or not sightings:
                print(f"[Compute All Scores] No registers or sightings with photos found")
                return
            
            print(f"[Compute All Scores] Registers: {len(registers)}, Sightings: {len(sightings)}")
            print(f"[Compute All Scores] Total pairs to process: {len(registers) * len(sightings)}")
            
            matches_to_store = []
            updated_count = 0
            processed_count = 0
            
            for register in registers:
                register_text = prepare_register_text(register)
                register_photo_path = normalize_photo_path(register.primary_photo, app.config['UPLOAD_FOLDER'])
                
                if not register_photo_path or not os.path.exists(register_photo_path):
                    continue
                
                for sighting in sightings:
                    sighting_photo_path = normalize_photo_path(sighting.photo_path, app.config['UPLOAD_FOLDER'])
                    if not sighting_photo_path or not os.path.exists(sighting_photo_path):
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
                        print(f"[Compute All Scores] Error comparing register {register.id} with sighting {sighting.id}: {e}")
                        continue
                    
                    if not result:
                        continue
                    
                    combined_score = result.get('combined_score', 0.0)
                    
                    # Save ALL scores to database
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
                        print(f"[Compute All Scores] Processed {processed_count} pairs...")
            
            # Commit all changes
            if matches_to_store:
                db.session.bulk_save_objects(matches_to_store)
                print(f"[Compute All Scores] Stored {len(matches_to_store)} new match scores")
            
            if updated_count > 0 or matches_to_store:
                db.session.commit()
                if updated_count > 0:
                    print(f"[Compute All Scores] Updated {updated_count} existing match scores")
            
            total = len(matches_to_store) + updated_count
            print(f"[Compute All Scores] COMPLETE! Total scores saved/updated: {total}")
            print(f"[Compute All Scores] Format: id, register_id, sighting_id, similarity_score")
            
        except Exception as e:
            print(f"[Compute All Scores] ERROR: {e}")
            import traceback
            traceback.print_exc()
            try:
                db.session.rollback()
            except:
                pass

def compute_matches_for_register(register_id):
    """Compute and store matches for a specific registered missing person"""
    try:
        # Check if FastAPI backend is available
        try:
            response = http_session.get(f'{FASTAPI_BASE_URL}', timeout=2)
            if response.status_code != 200:
                print(f"Warning: FastAPI backend returned status {response.status_code}")
        except Exception as e:
            print(f"ERROR: FastAPI backend not available at {FASTAPI_BASE_URL}")
            print(f"       Please ensure the backend server is running on port 8000")
            print(f"       Error: {e}")
            # Return False to indicate backend unavailable (flash handled in route)
            return False
        
        register = db.session.get(Register, register_id)
        if not register:
            print(f"Register {register_id} not found")
            return
        
        if not register.primary_photo:
            print(f"Register {register_id} has no primary photo")
            return
        
        sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()
        if not sightings:
            print(f"No sightings with photos found for register {register_id}")
            return
        
        print(f"Computing matches for register {register_id} against {len(sightings)} sightings...")
        
        register_text = prepare_register_text(register)
        register_photo_path = normalize_photo_path(register.primary_photo, app.config['UPLOAD_FOLDER'])
        
        if not register_photo_path or not os.path.exists(register_photo_path):
            print(f"Register photo not found: {register_photo_path}")
            return
        
        matches_to_store = []
        updated_count = 0
        processed_count = 0
        
        for sighting in sightings:
            if not sighting.photo_path:
                continue
            
            sighting_photo_path = normalize_photo_path(sighting.photo_path, app.config['UPLOAD_FOLDER'])
            if not sighting_photo_path or not os.path.exists(sighting_photo_path):
                print(f"Sighting photo not found: {sighting_photo_path}")
                continue
            
            sighting_text = prepare_sighting_text(sighting)
            
            # Use FastAPI for image + text fusion matching
            try:
                result = compare_images_via_api(
                    register_photo_path,
                    sighting_photo_path,
                    register_text,
                    sighting_text
                )
                processed_count += 1
            except Exception as e:
                print(f"Error comparing register {register_id} with sighting {sighting.id}: {e}")
                continue
            
            if not result:
                continue
            
            combined_score = result.get('combined_score', 0.0)
            
            # Save ALL scores to database (not just above threshold)
            # This allows us to show top matches regardless of threshold
            # Check if match already exists
            existing_match = RegisterSightingMatch.query.filter_by(
                register_id=register_id,
                sighting_id=sighting.id
            ).first()
            
            if existing_match:
                existing_match.similarity_score = combined_score
                updated_count += 1
            else:
                match = RegisterSightingMatch(
                    register_id=register_id,
                    sighting_id=sighting.id,
                    similarity_score=combined_score
                )
                matches_to_store.append(match)
        
        # Commit all changes (both new matches and updates)
        if matches_to_store:
            db.session.bulk_save_objects(matches_to_store)
            print(f"Stored {len(matches_to_store)} new matches for register {register_id}")
        
        if updated_count > 0:
            db.session.commit()
            print(f"Updated {updated_count} existing matches for register {register_id}")
        elif matches_to_store:
            db.session.commit()
        
        total_matches = len(matches_to_store) + updated_count
        print(f"Total matches found/updated for register {register_id}: {total_matches} (processed {processed_count} sightings)")
        return True
        
    except Exception as e:
        print(f"Error in compute_matches_for_register({register_id}): {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return False

def compute_matches_for_sighting(sighting_id):
    """Compute and store matches for a newly reported sighting"""
    try:
        # Check if FastAPI backend is available
        try:
            response = http_session.get(f'{FASTAPI_BASE_URL}', timeout=2)
            if response.status_code != 200:
                print(f"Warning: FastAPI backend returned status {response.status_code}")
        except Exception as e:
            print(f"ERROR: FastAPI backend not available at {FASTAPI_BASE_URL}")
            print(f"       Please ensure the backend server is running on port 8000")
            print(f"       Error: {e}")
            # Return False to indicate backend unavailable (flash handled in route)
            return False
        
        sighting = db.session.get(Sighting, sighting_id)
        if not sighting:
            print(f"Sighting {sighting_id} not found")
            return
        
        if not sighting.photo_path:
            print(f"Sighting {sighting_id} has no photo")
            return
        
        registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
        if not registers:
            print(f"No registered persons with photos found for sighting {sighting_id}")
            return
        
        print(f"Computing matches for sighting {sighting_id} against {len(registers)} registered persons...")
        
        sighting_text = prepare_sighting_text(sighting)
        sighting_photo_path = normalize_photo_path(sighting.photo_path, app.config['UPLOAD_FOLDER'])
        
        if not sighting_photo_path or not os.path.exists(sighting_photo_path):
            print(f"Sighting photo not found: {sighting_photo_path}")
            return
        
        matches_to_store = []
        updated_count = 0
        processed_count = 0
        
        for register in registers:
            if not register.primary_photo:
                continue
            
            register_photo_path = normalize_photo_path(register.primary_photo, app.config['UPLOAD_FOLDER'])
            if not register_photo_path or not os.path.exists(register_photo_path):
                print(f"Register photo not found: {register_photo_path}")
                continue
            
            register_text = prepare_register_text(register)
            
            # Use FastAPI for image + text fusion matching
            try:
                result = compare_images_via_api(
                    register_photo_path,
                    sighting_photo_path,
                    register_text,
                    sighting_text
                )
                processed_count += 1
            except Exception as e:
                print(f"Error comparing sighting {sighting_id} with register {register.id}: {e}")
                continue
            
            if not result:
                continue
            
            combined_score = result.get('combined_score', 0.0)
            
            # Save ALL scores to database (not just above threshold)
            # Check if match already exists
            existing_match = RegisterSightingMatch.query.filter_by(
                register_id=register.id,
                sighting_id=sighting_id
            ).first()
            
            if existing_match:
                existing_match.similarity_score = combined_score
                updated_count += 1
            else:
                match = RegisterSightingMatch(
                    register_id=register.id,
                    sighting_id=sighting_id,
                    similarity_score=combined_score
                )
                matches_to_store.append(match)
        
        # Commit all changes (both new matches and updates)
        if matches_to_store:
            db.session.bulk_save_objects(matches_to_store)
            print(f"Stored {len(matches_to_store)} new matches for sighting {sighting_id}")
        
        if updated_count > 0:
            db.session.commit()
            print(f"Updated {updated_count} existing matches for sighting {sighting_id}")
        elif matches_to_store:
            db.session.commit()
        
        total_matches = len(matches_to_store) + updated_count
        print(f"Total matches found/updated for sighting {sighting_id}: {total_matches} (processed {processed_count} registers)")
        return True
        
    except Exception as e:
        print(f"Error in compute_matches_for_sighting({sighting_id}): {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return False

# ------------------- Authentication -------------------
@app.route('/')
def home():
    # If the user is logged in, redirect them to the index page
    if 'user' in session:
        return redirect(url_for('index'))
    return render_template('index.html')
  


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        if User.query.filter_by(email=email).first():
            flash('Email already registered.')
            return redirect(url_for('signup'))

        user = User(name=name, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! Please log in.')
        return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if email == 'admin@vapsi.com' and password == 'admin':
            session['user'] = email
            session['is_admin'] = True
            flash('Admin logged out successfully.')
            return redirect(url_for('index'))

        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user'] = user.email
            session['is_admin'] = False
            flash('Logged out successfully.')
            return redirect(url_for('index'))
        else:
            flash('Invalid login credentials.')
            return redirect(url_for('login'))

    return render_template('login.html')



@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out successfully.')
    return redirect(url_for('login'))

# ------------------- Core Routes -------------------
@app.route('/index')
def index():
    if 'user' not in session:
        flash('You must be logged in to view the index page.')
        return redirect(url_for('login'))

    total_missing = Register.query.count()
    total_sightings = Sighting.query.count()
    success_rate = round((total_sightings / total_missing) * 100, 2) if total_missing else 0
    return render_template('index.html',
                           total_missing=total_missing,
                           total_sightings=total_sightings,
                           success_rate=success_rate)

@app.route('/register', methods=['GET', 'POST'])
def register_missing():
    if request.method == 'POST':
        data = request.form
        primary_photo = request.files.get('primary_photo')
        additional_photos = request.files.getlist('additional_photos')

        upload_folder = app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder, exist_ok=True)

        primary_photo_path = None
        if primary_photo and allowed_file(primary_photo.filename):
            filename = secure_filename(primary_photo.filename)
            # Generate unique filename to avoid conflicts
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            primary_photo_path = os.path.join('uploads', filename)
            primary_photo.save(os.path.join(upload_folder, filename))

        additional_photos_paths = []
        for idx, photo in enumerate(additional_photos):
            if photo and allowed_file(photo.filename):
                filename = secure_filename(photo.filename)
                # Generate unique filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + f'_{idx}_' + filename
                photo_path = os.path.join('uploads', filename)
                photo.save(os.path.join(upload_folder, filename))
                additional_photos_paths.append(photo_path)
                if len(additional_photos_paths) >= 3:  # Limit to 3 additional photos
                    break

        person = Register(
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            gender=data.get('gender'),
            age=data.get('age'),
            description=data.get('physicalDescription'),
            primary_photo=primary_photo_path,
            additional_photos=', '.join(additional_photos_paths),
            last_seen_date=data.get('last_seen_date'),
            last_seen_time=data.get('last_seen_time'),
            last_seen_location=data.get('last_seen_location'),
            reporter_name=data.get('reporter_name'),
            phone=data.get('phone'),
            email=data.get('email'),
            relationship=data.get('relationship')
        )

        db.session.add(person)
        db.session.commit()
        
        # Automatically compute matches in background (saves ALL scores)
        try:
            print(f"\n=== AUTO-MATCHING: Register ID {person.id} ===")
            # Run in background thread - saves ALL scores to database
            compute_matches_for_new_entry('register', person.id)
            flash('Missing person registered successfully! Computing similarity scores in background...', 'success')
        except Exception as e:
            print(f"Error starting background matching for register {person.id}: {e}")
            import traceback
            traceback.print_exc()
            flash('Missing person registered successfully!', 'success')
        
        return redirect(url_for('index'))

    return render_template('register.html')

@app.route('/list-missing')
def list_missing():
    persons = Register.query.all()
    
    # Get top 2 matches for each person
    for person in persons:
        if person.primary_photo:
            person.primary_photo_path = person.primary_photo.replace('\\', '/')
        else:
            person.primary_photo_path = 'uploads/placeholder_person.jpg'
        
        # Get top 2 matches for this person (only if similarity >= 0.65)
        top_matches = db.session.query(
            Sighting, RegisterSightingMatch.similarity_score
        ).join(
            RegisterSightingMatch, Sighting.id == RegisterSightingMatch.sighting_id
        ).filter(
            RegisterSightingMatch.register_id == person.id,
            RegisterSightingMatch.similarity_score >= 0.65
        ).order_by(
            RegisterSightingMatch.similarity_score.desc()
        ).limit(2).all()
        
        person.top_matches = top_matches  # Store top 2 matches
    
    return render_template('missing-persons.html', persons=persons)

@app.route('/missing-person/<int:person_id>')
def missing_person_details(person_id):
    if 'user' not in session:
        flash('You must be logged in to view this page.')
        return redirect(url_for('login'))

    person = db.session.get(Register, person_id)
    if not person:
        flash('Missing person not found.')
        return redirect(url_for('list_missing'))

    # Only allow if admin credentials match exactly, or user is owner
    if not (session.get('user') == 'admin@vapsi.com' and session.get('is_admin') is True) and person.email != session['user']:
        flash('You are not authorized to view this missing person.')
        return redirect(url_for('list_missing'))

    # Get only top 2 matches for this person (only if similarity >= 0.65)
    matches = db.session.query(
        Sighting, RegisterSightingMatch.similarity_score
    ).join(RegisterSightingMatch, Sighting.id == RegisterSightingMatch.sighting_id
    ).filter(
        RegisterSightingMatch.register_id == person_id,
        RegisterSightingMatch.similarity_score >= 0.65
    ).order_by(RegisterSightingMatch.similarity_score.desc()
    ).limit(2).all()
    
    
    return render_template('missing_person_details.html', person=person, matches=matches)


@app.route('/report-new-sighting', methods=['GET', 'POST'])
def report_sighting():
    if request.method == 'POST':
        data = request.form
        photo = request.files.get('photo')

        upload_folder = app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder, exist_ok=True)

        photo_path = None
        if photo and allowed_file(photo.filename):
            filename = secure_filename(photo.filename)
            # Generate unique filename to avoid conflicts
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            photo_path = os.path.join('uploads', filename)
            photo.save(os.path.join(upload_folder, filename))

        sighting_datetime = datetime.strptime(data.get('sighting_datetime'), '%Y-%m-%dT%H:%M')

        sighting = Sighting(
            person_name=data.get('person_name'),
            sighting_datetime=sighting_datetime,
            location=data.get('location'),
            description=data.get('description'),
            photo_path=photo_path,
            reporter_name=data.get('reporter_name'),
            email=data.get('email')
        )

        db.session.add(sighting)
        db.session.commit()
        
        # Automatically compute ALL matches for ALL pairs when new sighting is added
        # This runs the compute_all_scores.py logic in background
        try:
            print(f"\n=== AUTO-MATCHING: New Sighting ID {sighting.id} ===")
            print(f"[Auto-Match] Triggering full recomputation of ALL pairs...")
            
            def run_all_computations():
                """Run compute_all_matches_background in background thread"""
                compute_all_matches_background()
            
            # Run full recomputation in background thread
            thread = threading.Thread(target=run_all_computations, daemon=True)
            thread.start()
            print(f"[Auto-Match] Background thread started for full recomputation")
            
            flash('Sighting reported successfully! Computing similarity scores for all pairs in background...', 'success')
        except Exception as e:
            print(f"Error starting full recomputation: {e}")
            import traceback
            traceback.print_exc()
            flash('Sighting reported successfully!', 'success')
        
        return redirect(url_for('index'))

    return render_template('report_new_sightings.html')

@app.route('/about-us')
def about_us():
    return render_template('about_us.html')

@app.route('/compute_matches', methods=['POST'])
def compute_matches():
    """
    Compute matches between all registered missing persons and sightings using FastAPI backend.
    This endpoint uses image + text fusion matching.
    """
    registers = Register.query.filter(Register.primary_photo.isnot(None)).all()
    sightings = Sighting.query.filter(Sighting.photo_path.isnot(None)).all()

    if not registers or not sightings:
        return {"message": "No data found with photos."}, 404

    matches_count = 0
    update_count = 0
    
    for register in registers:
        register_photo_path = normalize_photo_path(register.primary_photo, app.config['UPLOAD_FOLDER'])
        if not register_photo_path or not os.path.exists(register_photo_path):
            continue
        
        register_text = prepare_register_text(register)
        
        for sighting in sightings:
            sighting_photo_path = normalize_photo_path(sighting.photo_path, app.config['UPLOAD_FOLDER'])
            if not sighting_photo_path or not os.path.exists(sighting_photo_path):
                continue
            
            sighting_text = prepare_sighting_text(sighting)
            
            # Use FastAPI for image + text fusion matching
            result = compare_images_via_api(
                register_photo_path,
                sighting_photo_path,
                register_text,
                sighting_text
            )
            
            if result:
                combined_score = result.get('combined_score', 0.0)
                
                # Save ALL scores to database (not just above threshold)
                existing_match = RegisterSightingMatch.query.filter_by(
                    register_id=register.id,
                    sighting_id=sighting.id
                ).first()
                
                if existing_match:
                    existing_match.similarity_score = combined_score
                    update_count += 1
                else:
                    match = RegisterSightingMatch(
                        register_id=register.id,
                        sighting_id=sighting.id,
                        similarity_score=combined_score
                    )
                    db.session.add(match)
                    matches_count += 1
    
    db.session.commit()
    
    return {
        "message": f"Computed {matches_count} new matches and updated {update_count} existing matches.",
        "new_matches": matches_count,
        "updated_matches": update_count
    }, 200

@app.route('/view-matches')
def view_matches():
    # Get all matches with similarity >= 0.65, group by register_id and show only top 2 per register
    all_matches = RegisterSightingMatch.query.filter(
        RegisterSightingMatch.similarity_score >= 0.65
    ).order_by(
        RegisterSightingMatch.register_id,
        RegisterSightingMatch.similarity_score.desc()
    ).all()
    
    # Group by register_id and keep only top 2 per register
    matches_by_register = {}
    for match in all_matches:
        if match.register_id not in matches_by_register:
            matches_by_register[match.register_id] = []
        if len(matches_by_register[match.register_id]) < 2:
            matches_by_register[match.register_id].append(match)
    
    # Flatten back to list (top 2 per register)
    matches = []
    for register_id, match_list in matches_by_register.items():
        matches.extend(match_list)
    
    # Sort by similarity score descending
    matches.sort(key=lambda m: m.similarity_score, reverse=True)
    
    output = []
    for match in matches:
        reg = db.session.get(Register, match.register_id)
        sight = db.session.get(Sighting, match.sighting_id)
        output.append({
            "missing_person": f"{reg.first_name} {reg.last_name}",
            "sighting_reported_by": sight.reporter_name,
            "similarity": round(match.similarity_score, 2),
            "location": sight.location
        })
    return {"matches": output}

# ------------------- Main -------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
        