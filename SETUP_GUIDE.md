# VAPSI System Setup Guide

## Quick Start

### Prerequisites
- Python 3.8 or higher
- MySQL database server
- Git (optional)

### Step 1: Database Setup

1. Start MySQL server
2. Create database:
   ```sql
   CREATE DATABASE vapsi_db;
   ```
3. (Optional) Run SQL schema files:
   - `Frontend/register.sql`
   - `Frontend/sighting.sql`
   - `Frontend/description.sql`

### Step 2: Backend Setup (FastAPI)

```bash
# Navigate to backend directory
cd Backend

# Install dependencies
pip install -r requirements.txt

# Ensure model checkpoint exists
# checkpoints/mobilefacenet_pairs.pth should be present

# Start FastAPI server
python serve_pairs.py
```

**Backend runs on:** `http://localhost:8000`

**Verify:** Visit `http://localhost:8000` - should see `{"message": "API is running..."}`

### Step 3: Frontend Setup (Flask)

```bash
# Navigate to frontend directory
cd Frontend/VAPSI

# Install dependencies
pip install -r requirements.txt

# Ensure environment file exists
# key.env should contain: FLASK_SECRET_KEY=your_secret_key

# Start Flask server
python app.py
```

**Frontend runs on:** `http://localhost:5000`

### Step 4: Verify Integration

1. Open browser: `http://localhost:5000`
2. Login with:
   - Admin: `admin@vapsi.com` / `admin`
   - Or register new user
3. Register a missing person (with photo)
4. Report a sighting (with photo)
5. Check matches in missing person details page

### Step 5: Configuration

#### Environment Variables (Optional)

Create `.env` file in `Frontend/VAPSI/`:
```
FLASK_SECRET_KEY=your_secret_key_here
FASTAPI_BASE_URL=http://localhost:8000
```

#### Database Configuration

Edit `Frontend/VAPSI/app.py` line 20 if needed:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://user:password@localhost:3306/dbname'
```

## Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify model checkpoint exists: `Backend/checkpoints/mobilefacenet_pairs.pth`
- Check dependencies: `pip install -r Backend/requirements.txt`

### Frontend won't start
- Check if port 5000 is available
- Verify database connection
- Check `key.env` file exists with `FLASK_SECRET_KEY`
- Ensure upload folder exists: `Frontend/VAPSI/static/uploads/`

### Matching not working
- Verify FastAPI backend is running on port 8000
- Check console logs for errors
- Ensure photos are uploaded successfully
- Verify FastAPI model loaded (check console output)

### Database errors
- Verify MySQL server is running
- Check database credentials in `app.py`
- Ensure database `vapsi_db` exists
- Run `db.create_all()` manually if needed

## Default Credentials

- **Admin Email:** `admin@vapsi.com`
- **Admin Password:** `admin`

## File Structure

```
Frontend/VAPSI/
├── app.py                 # Main Flask application
├── models.py              # Database models (alternative)
├── templates/             # HTML templates
├── static/
│   └── uploads/           # Uploaded photos (auto-created)
├── requirements.txt       # Python dependencies
└── key.env               # Environment variables

Backend/
├── serve_pairs.py        # FastAPI server
├── model.py             # MobileFaceNet model
├── checkpoints/         # Model weights
│   └── mobilefacenet_pairs.pth
└── requirements.txt     # Python dependencies
```

## API Endpoints

### Flask Frontend:
- `GET /` - Home page
- `GET /login` - Login page
- `POST /register` - Register missing person
- `POST /report-new-sighting` - Report sighting
- `POST /compute_matches` - Manual match computation
- `GET /missing-person/<id>` - View person details with matches

### FastAPI Backend:
- `POST /image/match` - Image + text fusion matching
- `POST /text/similarity` - Text-only similarity
- `POST /image/embedding` - Get image embedding

## Notes

- Upload folder is automatically created if it doesn't exist
- Photos are saved with timestamp prefixes to prevent conflicts
- Matching happens automatically when registering/reporting
- Matches are stored in `register_sighting_matches` table
- Similarity threshold: 0.5 (50%) minimum for storing matches

## Support

For issues, check:
1. Console logs for error messages
2. Integration report: `INTEGRATION_REPORT.md`
3. Database connection status
4. FastAPI backend connectivity

