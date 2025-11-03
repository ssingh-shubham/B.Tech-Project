# Database Configuration - Issues Fixed

## ✅ Issues Identified and Resolved

### 1. Table Name Case Mismatch ✅ FIXED
**Problem:**
- SQL Schema used `Register` (capitalized)
- SQLAlchemy defaulted to lowercase `register`
- Foreign keys referenced incorrect table name

**Solution:**
- Added `__tablename__ = 'Register'` to Register model
- Updated foreign key reference: `db.ForeignKey('Register.id')`

### 2. Column Name Case Mismatch ✅ FIXED
**Problem:**
- SQL Schema: `Description VARCHAR(255)` (capitalized D)
- Model: `description` (lowercase)
- Type mismatch: VARCHAR(255) vs TEXT

**Solution:**
- Updated model to use explicit column name: `db.Column('Description', db.String(255))`
- Matches SQL schema exactly

### 3. Missing User Table Schema ✅ FIXED
**Problem:**
- User model exists but no SQL schema provided

**Solution:**
- Created `Frontend/user_table.sql` with proper schema
- Added to complete setup script

### 4. Database Setup Script ✅ CREATED
**Problem:**
- No unified database setup script

**Solution:**
- Created `DATABASE_SETUP_COMPLETE.sql` with all tables
- Includes proper indexes and foreign keys
- Includes verification queries

## Files Updated

### ✅ Python Models (app.py)
- Register model: Added `__tablename__ = 'Register'`
- Register model: Fixed description column mapping
- RegisterSightingMatch: Fixed foreign key reference

### ✅ SQL Schema Files
- `register.sql`: Added IF NOT EXISTS, standardized
- `sighting.sql`: Added IF NOT EXISTS, standardized  
- `user_table.sql`: NEW - Created user table schema
- `DATABASE_SETUP_COMPLETE.sql`: NEW - Complete setup script

## Current Database Configuration

### Connection String
```python
mysql+pymysql://root:Ssingh%402534@localhost:3306/vapsi_db
```

### Tables Structure

1. **user** (lowercase)
   - id (PK)
   - name
   - email (UNIQUE)
   - password

2. **Register** (capitalized - matches SQL)
   - id (PK)
   - first_name, last_name
   - gender, age
   - Description (capitalized - matches SQL)
   - primary_photo, additional_photos
   - last_seen_date, last_seen_time, last_seen_location
   - reporter_name, phone, email, relationship

3. **sighting** (lowercase)
   - id (PK)
   - person_name
   - sighting_datetime (DATETIME)
   - location, description (TEXT)
   - photo_path
   - reporter_name, email

4. **register_sighting_matches** (lowercase)
   - id (PK)
   - register_id (FK → Register.id)
   - sighting_id (FK → sighting.id)
   - similarity_score
   - UNIQUE (register_id, sighting_id)

## Verification Steps

### 1. Check Database Connection
```python
from app import app, db
with app.app_context():
    db.engine.connect()
    print("Database connection successful!")
```

### 2. Check Tables Exist
```sql
USE vapsi_db;
SHOW TABLES;
-- Should show: user, Register, sighting, register_sighting_matches
```

### 3. Check Table Structures
```sql
DESCRIBE Register;
DESCRIBE sighting;
DESCRIBE register_sighting_matches;
DESCRIBE user;
```

### 4. Test Model Queries
```python
from app import Register, Sighting, User, RegisterSightingMatch
# Should work without errors
Register.query.all()
Sighting.query.all()
```

## Setup Instructions

### Option 1: Use Complete Setup Script (Recommended)
```bash
mysql -u root -p < DATABASE_SETUP_COMPLETE.sql
```

### Option 2: Manual Setup
```bash
# Create database
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS vapsi_db;"

# Run individual scripts
mysql -u root -p vapsi_db < Frontend/user_table.sql
mysql -u root -p vapsi_db < Frontend/register.sql
mysql -u root -p vapsi_db < Frontend/sighting.sql
mysql -u root -p vapsi_db < Frontend/description.sql
```

### Option 3: Let SQLAlchemy Create Tables
```python
from app import app, db
with app.app_context():
    db.create_all()  # Creates tables based on models
```

## Important Notes

1. **Table Name Case Sensitivity:**
   - MySQL on Windows: Case-insensitive (usually)
   - MySQL on Linux: Case-sensitive
   - Using explicit `__tablename__` ensures consistency

2. **Column Name Mapping:**
   - SQL: `Description` (capitalized)
   - Python: `description` (lowercase)
   - Model maps correctly using explicit column name

3. **Foreign Key References:**
   - Must match exact table names
   - `Register.id` (capitalized)
   - `sighting.id` (lowercase)

4. **Database Creation:**
   - Run `DATABASE_SETUP_COMPLETE.sql` for full setup
   - Or let Flask create tables with `db.create_all()`

## Status: ✅ CONFIGURED CORRECTLY

All database configuration issues have been resolved:
- ✅ Table names match between SQL and models
- ✅ Column names mapped correctly
- ✅ Foreign keys reference correct tables
- ✅ Complete setup script available
- ✅ All schemas standardized

The database is now correctly configured and ready for use!

