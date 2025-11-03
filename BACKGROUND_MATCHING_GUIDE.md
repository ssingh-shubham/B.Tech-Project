# Background Matching System - Complete Guide

## Overview

The VAPSI system now includes a **background matching script** that automatically calculates similarity scores for ALL possible register-sighting pairs and saves them to the database.

## Key Features

✅ **Automatic Execution**: Runs in background when reports are submitted  
✅ **All Scores Saved**: Stores ALL similarity scores (not just above threshold)  
✅ **Top 2 Matches Display**: Shows top 2 matches in missing persons list  
✅ **Non-Blocking**: Runs in background thread, doesn't slow down the UI  
✅ **Format**: `id, register_id, sighting_id, similarity_score` saved to database  

---

## How It Works

### 1. **When a Report is Submitted**

#### Register New Missing Person:
- Person is saved to database
- Background thread automatically starts
- Compares new person against ALL existing sightings
- Saves ALL similarity scores to `register_sighting_matches` table

#### Report New Sighting:
- Sighting is saved to database
- Background thread automatically starts
- Compares new sighting against ALL existing registered persons
- Saves ALL similarity scores to `register_sighting_matches` table

### 2. **Database Storage**

All scores are saved in format:
```
id | register_id | sighting_id | similarity_score
1  | 1           | 2           | 0.62748
2  | 1           | 3           | 0.517074
3  | 2           | 3           | 0.794186
...
```

**Table**: `register_sighting_matches`  
**Columns**: 
- `id` (auto-increment primary key)
- `register_id` (foreign key to Register table)
- `sighting_id` (foreign key to sighting table)
- `similarity_score` (FLOAT, 0.0 to 1.0)

### 3. **Top 2 Matches Display**

In the **Missing Persons List** (`/list-missing`):
- Each person card shows their **top 2 matches**
- Matches are sorted by similarity score (highest first)
- Shows: Location, Date, Similarity Percentage

---

## Files Created

### 1. `background_matcher.py`
- Contains background matching functions
- `compute_all_matches_background()`: Computes ALL pairs
- `compute_matches_for_new_entry()`: Computes for new register/sighting
- Runs in separate thread (non-blocking)

### 2. `compute_all_scores.py`
- Standalone script to compute all scores manually
- Useful for initial population or recalculation

---

## Usage

### Automatic (Recommended)
**No action needed!** The system automatically runs matching when:
- New missing person is registered
- New sighting is reported

### Manual Computation

If you want to compute ALL scores for existing data:

```bash
cd Frontend\VAPSI
python compute_all_scores.py
```

This will:
1. Get all registers with photos
2. Get all sightings with photos
3. Compute similarity for ALL possible pairs
4. Save all scores to database

---

## Viewing Results

### In Missing Persons List:
1. Go to http://localhost:5000/list-missing
2. Each person card shows **Top 2 Matches** section
3. Shows location, date, and similarity percentage

### In Database:
```sql
SELECT * FROM register_sighting_matches 
ORDER BY register_id, similarity_score DESC;
```

### In Person Details:
1. Click "View Details" on any person
2. See all matches ordered by similarity score

---

## Example Output

### Database Format:
```
id | register_id | sighting_id | similarity_score
---+-------------+-------------+------------------
1  | 1           | 2           | 0.62748
2  | 1           | 3           | 0.517074
3  | 2           | 3           | 0.794186
4  | 4           | 1           | 0.589862
5  | 5           | 3           | 0.65434
6  | 1           | 1           | 0.583897
7  | 2           | 2           | 0.679165
```

### Missing Persons List Display:
```
┌─────────────────────────────┐
│ John Doe                    │
│ Age: 32                      │
│ Last Seen: 2025-03-01       │
│                             │
│ Top Matches:                │
│ • Location: New York        │
│   Date: 2025-03-15          │
│   [62%]                     │
│                             │
│ • Location: Chicago         │
│   Date: 2025-03-10          │
│   [51%]                     │
│                             │
│ [View Details]              │
└─────────────────────────────┘
```

---

## Configuration

### Threshold Behavior

**Old Behavior** (removed):
- Only saved scores >= 0.5

**New Behavior**:
- Saves **ALL scores** to database
- Allows ranking by actual similarity
- Top matches shown regardless of threshold

### Matching Logic

- Uses FastAPI backend for image + text fusion
- Combined score = weighted average of image and text similarity
- Scores range from 0.0 to 1.0

---

## Troubleshooting

### Scores Not Appearing

1. **Check Backend**: Ensure FastAPI backend is running
   ```bash
   curl http://localhost:8000
   ```

2. **Check Photos**: Verify photos exist in `static/uploads/`

3. **Check Database**: Query to see if scores are being saved:
   ```sql
   SELECT COUNT(*) FROM register_sighting_matches;
   ```

4. **Check Console**: Look for background matcher logs in Flask console

### Background Thread Not Running

- Check Flask console for `[Auto-Match]` or `[Background Matcher]` messages
- Verify `background_matcher.py` is imported correctly
- Check for import errors

### Top 2 Matches Not Showing

- Ensure scores exist in database
- Check that `list_missing()` route is loading matches
- Verify template has the top matches section

---

## Performance

- **Non-Blocking**: Runs in background thread
- **Efficient**: Uses bulk insert for new matches
- **Progress Logging**: Shows progress every 10 pairs
- **Error Handling**: Continues on individual errors

---

## Code Integration

### In `app.py`:
```python
from background_matcher import compute_matches_for_new_entry

# In register route:
compute_matches_for_new_entry('register', person.id)

# In sighting route:
compute_matches_for_new_entry('sighting', sighting.id)
```

### Background Execution:
```python
# Runs automatically in background thread
thread = threading.Thread(target=background_task, daemon=True)
thread.start()
```

---

## Status

✅ Background matching implemented  
✅ All scores saved to database  
✅ Top 2 matches displayed in list  
✅ Automatic execution on report submission  
✅ Non-blocking background threads  

**System is ready to use!**

