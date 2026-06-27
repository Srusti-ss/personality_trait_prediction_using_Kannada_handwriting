"""
Rename dataset folders:
- ikara -> ekara
- iikara -> eekara
- good  -> happy
- medium -> neutral
- bad -> sad

This script merges contents if destination folders already exist.
Run with: python rename_dataset.py
"""

import os
import shutil
from pathlib import Path

ROOT = Path("./my_dataset")
LETTER_RENAMES = {"ikara": "ekara", "iikara": "eekara"}
QUALITY_RENAMES = {"good": "happy", "medium": "neutral", "bad": "sad"}

if not ROOT.exists():
    print("my_dataset folder not found. Nothing to do.")
    exit(1)

for old_letter, new_letter in LETTER_RENAMES.items():
    old_path = ROOT / old_letter
    new_path = ROOT / new_letter

    if not old_path.exists():
        print(f"Skipping missing letter folder: {old_path}")
        continue

    # Ensure new letter folder exists
    new_path.mkdir(parents=True, exist_ok=True)

    # Move/merge quality subfolders
    for quality in os.listdir(old_path):
        src_q = old_path / quality
        if not src_q.is_dir():
            continue
        dest_q_name = QUALITY_RENAMES.get(quality, quality)
        dest_q = new_path / dest_q_name
        dest_q.mkdir(parents=True, exist_ok=True)

        # Move files from src_q to dest_q
        for fname in os.listdir(src_q):
            src_file = src_q / fname
            if not src_file.is_file():
                continue
            dest_file = dest_q / fname
            if dest_file.exists():
                # avoid overwrite by renaming
                dest_file = dest_q / f"dup_{fname}"
            shutil.move(str(src_file), str(dest_file))
            print(f"Moved {src_file} -> {dest_file}")

        # remove src_q if empty
        try:
            src_q.rmdir()
        except OSError:
            pass

    # remove old letter folder if empty
    try:
        old_path.rmdir()
        print(f"Removed old letter folder: {old_path}")
    except OSError:
        print(f"Left folder (non-empty): {old_path}")

print("Rename complete. Check my_dataset/ for new folders.")
