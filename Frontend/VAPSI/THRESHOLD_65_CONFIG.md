# 65% Similarity Threshold Configuration

## Overview
All match displays now require a minimum similarity score of **65% (0.65)** to be shown.

## Implementation

### Threshold Applied At:
1. **Missing Persons List** (`/list-missing`)
   - Query: `similarity_score >= 0.65`
   - Shows top 2 matches per person (if they meet threshold)

2. **Missing Person Details** (`/missing-person/<id>`)
   - Query: `similarity_score >= 0.65`
   - Shows up to 2 matches (if they meet threshold)

3. **View Matches API** (`/view-matches`)
   - Query: `similarity_score >= 0.65`
   - Shows top 2 matches per register (if they meet threshold)

## Database Behavior

- **All scores still saved**: Database continues to store ALL similarity scores (including < 0.65)
- **Display filtered**: Only scores >= 0.65 are shown to users
- **Ranking preserved**: Top matches are still ranked by highest score

## Example

If a person has matches with scores:
- Match 1: 0.72 (will show)
- Match 2: 0.68 (will show)
- Match 3: 0.61 (will NOT show - below 0.65)
- Match 4: 0.55 (will NOT show - below 0.65)

Only Match 1 and Match 2 will be displayed.

## Configuration

Threshold value: **0.65** (65%)

To change threshold, update all `.filter()` clauses that check:
```python
RegisterSightingMatch.similarity_score >= 0.65
```

