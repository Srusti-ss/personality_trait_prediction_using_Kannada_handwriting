import os
import shutil
from pathlib import Path

ROOT = Path("d:/D contents/all_year_eng_details/3rd_year_eng/6th sem/mini-sam/kannada-ml/my_dataset")
LETTERS = ["akara", "aakara"]
QUALITY_RENAMES = {"good": "happy", "medium": "neutral", "bad": "sad"}

if not ROOT.exists():
    print("Dataset folder not found.")
    exit(1)

for letter in LETTERS:
    letter_path = ROOT / letter
    if not letter_path.exists():
        print(f"Letter folder {letter} not found. Skipping.")
        continue
    
    for old_name, new_name in QUALITY_RENAMES.items():
        old_path = letter_path / old_name
        new_path = letter_path / new_name
        
        if old_path.exists() and old_path.is_dir():
            # If new path already exists, move files, then delete old path
            if new_path.exists():
                for item in os.listdir(old_path):
                    shutil.move(str(old_path / item), str(new_path / item))
                old_path.rmdir()
                print(f"Merged and removed {old_path} -> {new_path}")
            else:
                old_path.rename(new_path)
                print(f"Renamed {old_path} -> {new_path}")

print("Dataset folders successfully normalized!")
