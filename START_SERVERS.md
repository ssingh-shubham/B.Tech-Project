# VAPSI System - Server Startup Guide

## Quick Start

### Option 1: Automatic Start (Recommended)
Use the batch files provided:

1. **Start Backend**:
   ```bash
   .\start_backend.bat
   ```
   OR double-click `start_backend.bat`

2. **Start Frontend** (wait 3 seconds after backend):
   ```bash
   .\start_frontend.bat
   ```
   OR double-click `start_frontend.bat`

3. **Or Start Both at Once**:
   ```bash
   .\restart_servers_optimized.bat
   ```

---

## Option 2: Manual Start

### Step 1: Start FastAPI Backend

Open a **new terminal/command prompt** and run:

```bash
cd Backend
python -m uvicorn serve_pairs:app --host 127.0.0.1 --port 8000 --workers 1
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Keep this terminal open!**

### Step 2: Start Flask Frontend

Open a **second terminal/command prompt** and run:

```bash
cd Frontend\VAPSI
python app.py
```

**Expected Output:**
```
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
```

**Keep this terminal open!**

---

## Verification

### Check if Servers are Running

#### Method 1: Browser
- **Backend**: Open http://localhost:8000
  - Should see: `{"message":"API is running..."}`
- **Frontend**: Open http://localhost:5000
  - Should see: VAPSI homepage

#### Method 2: Command Line
```powershell
# Check backend
Invoke-WebRequest -Uri "http://localhost:8000"

# Check frontend
Invoke-WebRequest -Uri "http://localhost:5000"
```

#### Method 3: Check Ports
```powershell
netstat -ano | Select-String ":8000|:5000"
```

---

## Important Notes

### Server Order
1. **Always start Backend FIRST** (port 8000)
2. **Then start Frontend** (port 5000)
3. Frontend needs Backend to be running for automatic matching

### Port Conflicts
If you see "Address already in use" errors:
1. Stop all Python processes:
   ```powershell
   Get-Process python | Stop-Process -Force
   ```
2. Wait 2-3 seconds
3. Start servers again

### Performance Optimizations Active
✅ Database connection pooling  
✅ HTTP connection pooling  
✅ Request retry strategy  
✅ Threaded Flask server  

---

## Troubleshooting

### Backend Won't Start
- Check if port 8000 is already in use
- Verify Python dependencies: `pip install fastapi uvicorn torch torchvision sentence-transformers`
- Check Backend directory exists and contains `serve_pairs.py`

### Frontend Won't Start
- Check if port 5000 is already in use
- Verify Python dependencies: `pip install flask flask-sqlalchemy pymysql requests`
- Check Frontend/VAPSI directory exists and contains `app.py`
- Ensure database is configured correctly

### Connection Errors
- Verify backend is running before using frontend
- Check firewall settings
- Ensure both servers are using `127.0.0.1` or `localhost`

### Automatic Matching Not Working
- Ensure backend is running (http://localhost:8000)
- Check Flask console for error messages
- Verify photos exist in `Frontend/VAPSI/static/uploads/`

---

## Using the System

### After Starting Servers:

1. **Access Frontend**: http://localhost:5000
2. **Login/Register**: Create account or login
3. **Register Missing Person**: 
   - Go to "Register Missing Person"
   - Fill form and upload photo
   - Automatic matching runs automatically!
4. **Report Sighting**:
   - Go to "Report New Sighting"
   - Fill form and upload photo
   - Automatic matching runs automatically!
5. **View Matches**: 
   - Go to "Missing Persons List"
   - Click on a person to see their matches

---

## Stopping Servers

### Method 1: Close Terminal Windows
Simply close the terminal windows where servers are running.

### Method 2: Keyboard Shortcut
Press `Ctrl+C` in each terminal window.

### Method 3: Kill All Python Processes
```powershell
Get-Process python | Stop-Process -Force
```

---

## Server URLs

- **Frontend (Flask)**: http://localhost:5000
- **Backend (FastAPI)**: http://localhost:8000
- **Backend API Docs**: http://localhost:8000/docs (Swagger UI)

---

**Last Updated**: After implementing all optimizations and fixes

