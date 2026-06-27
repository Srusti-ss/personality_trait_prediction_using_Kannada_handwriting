"""
STEP 0: Import and merge existing dataset
This script copies images from your local storage into the my_dataset structure.
Images are randomly distributed across happy/neutral/sad (personality-style) folders.

Run this BEFORE step2_train.py
"""

import os
import shutil
from pathlib import Path
import random

# ============================================================
# SOURCE & DESTINATION PATHS
# ============================================================
SOURCE_DATASET = r"C:\Users\hp\Desktop\Kannada characters\dataset"
DEST_DATASET = "./my_dataset"

# Mapping from source folder names to letter folder names
LETTER_MAP = {
    "a":    "akara",      # ಅ
    "aaa":  "aakara",     # ಆ
    "e":    "ekara",      # ಇ (renamed)
    "eee":  "eekara"      # ಈ (renamed)
}

# We now label handwriting attributes as personality-related labels
QUALITIES = ["happy", "neutral", "sad"]
VALID_EXT = {".jpg", ".jpeg", ".png", ".bmp"}

# ============================================================

def setup_folders():
    """Create all necessary folders in my_dataset if they don't exist"""
    for letter_folder in LETTER_MAP.values():
        for quality in QUALITIES:
            folder_path = os.path.join(DEST_DATASET, letter_folder, quality)
            os.makedirs(folder_path, exist_ok=True)
    print("✅ Folder structure ready")

def import_images():
    """Copy images from source to destination with random quality assignment"""
    
    total_copied = 0
    total_existing = 0
    
    # Count existing images
    for letter_folder in LETTER_MAP.values():
        for quality in QUALITIES:
            folder = os.path.join(DEST_DATASET, letter_folder, quality)
            total_existing += len([f for f in os.listdir(folder) 
                                  if Path(f).suffix.lower() in VALID_EXT])
    
    print(f"\n📊 Existing images: {total_existing}")
    print("\n🔄 Importing new images...\n")
    
    for source_letter, dest_letter in LETTER_MAP.items():
        source_folder = os.path.join(SOURCE_DATASET, source_letter)
        
        if not os.path.exists(source_folder):
            print(f"⚠️  Source folder not found: {source_folder}")
            continue
        
        images = [f for f in os.listdir(source_folder) 
                 if Path(f).suffix.lower() in VALID_EXT]
        
        print(f"  {source_letter:4s} → {dest_letter:10s}: {len(images)} images")
        
        for img_file in images:
            # Randomly assign quality
            quality = random.choice(QUALITIES)
            
            src_path = os.path.join(source_folder, img_file)
            dest_path = os.path.join(DEST_DATASET, dest_letter, quality, img_file)
            
            try:
                # Copy the file (don't move, preserve originals)
                shutil.copy2(src_path, dest_path)
                total_copied += 1
            except Exception as e:
                print(f"    ❌ Error copying {img_file}: {e}")
        
        print(f"     ✅ Copied {len(images)} images")
    
    print(f"\n{'='*50}")
    print(f"✅ Import complete!")
    print(f"   Previously had: {total_existing} images")
    print(f"   Added:          {total_copied} images")
    print(f"   Total now:      {total_existing + total_copied} images")
    print(f"{'='*50}\n")
    
    return total_existing + total_copied

if __name__ == "__main__":
    print("\n" + "="*50)
    print("  IMPORTING DATASET")
    print("="*50)
    
    if not os.path.exists(SOURCE_DATASET):
        print(f"\n❌ ERROR: Source dataset not found at:")
        print(f"   {SOURCE_DATASET}")
        print(f"\n   Please check the path and try again.")
        exit(1)
    
    setup_folders()
    import_images()
    
    print("Next step: python step1_verify_data.py")
    print("Then:      python step2_train.py\n")
