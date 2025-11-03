# Background Matching - Quick Start Guide

## ✅ System Ready!

The background matching system is now active and will automatically:

1. **Calculate similarity scores** for ALL register-sighting pairs
2. **Save scores to database** in format: `id, register_id, sighting_id, similarity_score`
3. **Display top 2 matches** in the missing persons list
4. **Run in background** when reports are submitted

---

## How It Works

### When You Register a New Person:
1. Person saved to database
2. Background thread starts automatically
3. Compares against ALL existing sightings
4. Saves ALL similarity scores (not just high ones)
5. Top 2 matches appear in missing persons list

### When You Report a New Sighting:
1. Sighting saved to database
2. Background thread starts automatically
3. Compares against ALL existing registered persons
4. Saves ALL similarity scores
5. Top 2 matches appear for each person

---

## View Results

### In Missing Persons List:
- Go to: http://localhost:5000/list-missing
- Each person card shows **"Top Matches"** section
- Shows up to 2 matches with:
  - Location
  - Date
  - Similarity percentage

### In Database:
```sql
SELECT * FROM register_sighting_matches 
ORDER BY register_id, similarity_score DESC;
```

Example output:
```
id | register_id | sighting_id | similarity_score
1  | 1           | 2           | 0.62748
2  | 1           | 3           | 0.517074
3  | 2           | 3           | 0.794186
```

---

## Manual Computation

To compute scores for ALL existing data:

```bash
cd Frontend\VAPSI
python compute_all_scores.py
```

---

## Console Messages

You'll see these messages in Flask console:

```
=== AUTO-MATCHING: Register ID 5 ===
[Auto-Match] Saved 3 match scores for register 5
```

Or:

```
=== AUTO-MATCHING: Sighting ID 3 ===
[Auto-Match] Saved 5 match scores for sighting 3
```

---

## Status

✅ Background matching active  
✅ All scores saved to database  
✅ Top 2 matches displayed  
✅ Automatic execution  
✅ Non-blocking background threads  

**System is operational!**

