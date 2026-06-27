"""
STEP 1: Verify your dataset structure
Run this FIRST before anything else.
It checks your folder structure and tells you how many images you have.
"""

import os
from pathlib import Path

# ============================================================
# CHANGE THIS to your actual dataset folder path
# ============================================================
DATASET_PATH = "./my_dataset"
# ============================================================

LETTERS = ["akara", "aakara", "ekara", "eekara"]
QUALITIES = ["happy", "neutral", "sad"]
LETTER_DISPLAY = {"akara": "ಅ", "aakara": "ಆ", "ekara": "ಇ", "eekara": "ಈ"}
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def verify():
    print("=" * 50)
    print("   DATASET VERIFICATION")
    print("=" * 50)

    if not os.path.exists(DATASET_PATH):
        print(f"\n❌ ERROR: Folder not found: '{DATASET_PATH}'")
        print("   Please update DATASET_PATH at the top of this file.")
        return False

    total = 0
    all_ok = True

    for letter in LETTERS:
        letter_path = os.path.join(DATASET_PATH, letter)
        print(f"\n📁 {letter} ({LETTER_DISPLAY[letter]})")

        if not os.path.exists(letter_path):
            print(f"   ❌ Folder missing: {letter_path}")
            all_ok = False
            continue

        for quality in QUALITIES:
            quality_path = os.path.join(letter_path, quality)

            if not os.path.exists(quality_path):
                print(f"   ❌ Missing subfolder: {quality}/")
                all_ok = False
                continue

            images = [
                f for f in os.listdir(quality_path)
                if Path(f).suffix.lower() in VALID_EXTENSIONS
            ]
            count = len(images)
            total += count
            status = "✅" if count > 0 else "⚠️ EMPTY"
            print(f"   {status}  {quality:8s} → {count} images")

    print("\n" + "=" * 50)
    print(f"   TOTAL IMAGES FOUND: {total}")
    print("=" * 50)

    if total == 0:
        print("\n⚠️  No images found. Check your folder names and image formats.")
        return False

    if total < 60:
        print(f"\n⚠️  Only {total} images found. Model may not train well.")
        print("   Recommended: at least 15 images per letter/quality combo.")
    else:
        print(f"\n✅ Dataset looks good! You can proceed to step2_train.py")

    return all_ok


if __name__ == "__main__":
    verify()
