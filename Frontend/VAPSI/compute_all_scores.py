"""
Standalone script to compute and save ALL similarity scores
for all possible register-sighting pairs.

Run this script to populate the register_sighting_matches table
with scores for all combinations.

Usage: python compute_all_scores.py
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from app import app, db
from background_matcher import compute_all_matches_background

if __name__ == '__main__':
    print("="*70)
    print("COMPUTING ALL SIMILARITY SCORES")
    print("="*70)
    print("\nThis will compute similarity scores for ALL possible")
    print("register-sighting pairs and save them to the database.")
    print("\nPress Ctrl+C to cancel...")
    print("\nStarting computation...\n")
    
    with app.app_context():
        compute_all_matches_background()
    
    print("\n" + "="*70)
    print("COMPUTATION COMPLETE!")
    print("="*70)
    print("\nAll similarity scores have been saved to the database.")
    print("Format: id, register_id, sighting_id, similarity_score")
    print("\nCheck the register_sighting_matches table for results.")

