"""
Fix for matching issues - ensures proper path handling and better debugging
"""

import os
from pathlib import Path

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

def test_path_normalization():
    """Test the path normalization"""
    upload_folder = r"C:\Users\ssing\OneDrive\Desktop\Btech_Project\Frontend\VAPSI\static\uploads"
    
    test_cases = [
        "uploads\\6.jpeg",
        "uploads/6.jpeg",
        "6.jpeg",
        "/uploads/6.jpeg",
        "\\uploads\\6.jpeg"
    ]
    
    print("Testing path normalization:")
    for test_path in test_cases:
        normalized = normalize_photo_path(test_path, upload_folder)
        exists = os.path.exists(normalized) if normalized else False
        print(f"  '{test_path}' -> '{normalized}' (exists: {exists})")

if __name__ == '__main__':
    test_path_normalization()

