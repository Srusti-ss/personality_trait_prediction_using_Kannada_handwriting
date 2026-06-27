"""
STEP 2: Train both ML models
- Model A: Classifies which Kannada letter (ಅ ಆ ಇ ಈ)
- Model B: Scores handwriting personality-style label (happy / neutral / sad)

Run this after step1_verify_data.py passes.
Saved models will appear in the ./models/ folder.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from PIL import Image
import warnings
warnings.filterwarnings("ignore")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

import cv2
import tensorflow as tf
import shutil
from tensorflow import keras
from tensorflow.keras import layers
from scipy.ndimage import rotate, shift
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight

# ============================================================
# CONFIGURATION
# ============================================================
DATASET_PATH = "./my_dataset"
MODELS_DIR   = "./models"
IMG_SIZE     = 64
BATCH_SIZE   = 8       # small batch for small dataset
EPOCHS       = 25
AUG_FACTOR   = 8       # each image gets 8 augmented copies
# ============================================================

LETTERS   = ["akara", "aakara", "ekara", "eekara"]
QUALITIES = ["happy", "neutral", "sad"]
LETTER_DISPLAY  = {0: "akara", 1: "aakara", 2: "ekara", 3: "eekara"}
QUALITY_DISPLAY = {0: "happy", 1: "neutral", 2: "sad"}
VALID_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


# ─────────────────────────────────────────────
# 1. LOAD IMAGES
# ─────────────────────────────────────────────

def contour_touches_border(contour, shape, margin=2):
    h, w = shape[:2]
    for pt in contour:
        x, y = pt[0]
        if x <= margin or x >= w - 1 - margin or y <= margin or y >= h - 1 - margin:
            return True
    return False


def preprocess_training_image(path):
    img = Image.open(path).convert("L")
    arr = np.array(img, dtype=np.uint8)

    # Match app inference: keep or invert to a dark-theme input.
    dark_pixels = np.count_nonzero(arr < 128)
    light_pixels = np.count_nonzero(arr >= 128)
    if dark_pixels > light_pixels:
        dark_theme = arr
    else:
        dark_theme = cv2.bitwise_not(arr)

    # Clean the background using Otsu mask
    T, thresh = cv2.threshold(dark_theme, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cleaned_dark_theme = dark_theme.copy()
    cleaned_dark_theme[thresh == 0] = 0

    # Crop the dark-theme image using robust contour extraction
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        valid_rects = []
        for c in contours:
            if cv2.contourArea(c) > 30 and not contour_touches_border(c, thresh.shape):
                valid_rects.append(cv2.boundingRect(c))
                
        if not valid_rects:
            valid_rects = [cv2.boundingRect(c) for c in contours]
            
        x0 = min(r[0] for r in valid_rects)
        y0 = min(r[1] for r in valid_rects)
        x1 = max(r[0] + r[2] for r in valid_rects)
        y1 = max(r[1] + r[3] for r in valid_rects)
        
        pad = 10
        x0_pad = max(0, x0 - pad)
        y0_pad = max(0, y0 - pad)
        x1_pad = min(cleaned_dark_theme.shape[1], x1 + pad)
        y1_pad = min(cleaned_dark_theme.shape[0], y1 + pad)
        
        cropped = cleaned_dark_theme[y0_pad:y1_pad, x0_pad:x1_pad]
        if cropped.size:
            cleaned_dark_theme = cropped

    model_ready = cv2.resize(cleaned_dark_theme, (IMG_SIZE, IMG_SIZE), interpolation=cv2.INTER_AREA)
    return model_ready.astype(np.float32) / 255.0


def load_image(path):
    return preprocess_training_image(path)


def load_dataset():
    X, y_letter, y_quality = [], [], []

    for li, letter in enumerate(LETTERS):
        for qi, quality in enumerate(QUALITIES):
            folder = os.path.join(DATASET_PATH, letter, quality)
            if not os.path.exists(folder):
                continue
            for fname in os.listdir(folder):
                if Path(fname).suffix.lower() not in VALID_EXT:
                    continue
                fpath = os.path.join(folder, fname)
                try:
                    img = load_image(fpath)
                    X.append(img)
                    y_letter.append(li)
                    y_quality.append(qi)
                except Exception as e:
                    print(f"  Skipping {fname}: {e}")

    X = np.array(X)[..., np.newaxis]   # (N, 64, 64, 1)
    return X, np.array(y_letter), np.array(y_quality)


# ─────────────────────────────────────────────
# 2. AUGMENTATION (numpy/scipy — no Keras layers)
# ─────────────────────────────────────────────

def augment_image(img2d):
    angle = np.random.uniform(-10, 10)
    out = rotate(img2d, angle, reshape=False, mode="nearest")
    sx = np.random.uniform(-4, 4)
    sy = np.random.uniform(-4, 4)
    out = shift(out, [sx, sy], mode="nearest")
    brightness = np.random.uniform(0.85, 1.15)
    out = np.clip(out * brightness, 0.0, 1.0)
    return out.astype(np.float32)


def augment_dataset(X, y, factor=AUG_FACTOR):
    print(f"  Augmenting {len(X)} images x{factor} ... ", end="", flush=True)
    aug_X, aug_y = [X], [y]
    for _ in range(factor):
        batch = np.array([
            augment_image(img[:, :, 0])[:, :, np.newaxis]
            for img in X
        ], dtype=np.float32)
        aug_X.append(batch)
        aug_y.append(y)
    X_out = np.concatenate(aug_X, axis=0)
    y_out = np.concatenate(aug_y, axis=0)
    idx = np.random.permutation(len(X_out))
    print(f"done -> {len(X_out)} total")
    return X_out[idx], y_out[idx]


# ─────────────────────────────────────────────
# 3. MODEL
# ─────────────────────────────────────────────

def build_model(num_classes, name):
    model = keras.Sequential([
        layers.Conv2D(32, (3, 3), activation="relu", padding="same",
                      input_shape=(IMG_SIZE, IMG_SIZE, 1)),
        layers.MaxPooling2D(2, 2),
        layers.Dropout(0.3),

        layers.Conv2D(64, (3, 3), activation="relu", padding="same"),
        layers.MaxPooling2D(2, 2),
        layers.Dropout(0.3),

        layers.Conv2D(64, (3, 3), activation="relu", padding="same"),
        layers.MaxPooling2D(2, 2),
        layers.Dropout(0.3),

        layers.Flatten(),
        layers.Dense(128, activation="relu"),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation="softmax"),
    ], name=name)

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=5e-4),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


# ─────────────────────────────────────────────
# 4. TRAIN
# ─────────────────────────────────────────────

def train_model(X, y, num_classes, model_name, label_display):
    print(f"\n{'='*50}")
    print(f"  Training: {model_name}")
    print(f"{'='*50}")

    # Split BEFORE augmentation — test set is always real images
    X_tv, X_test, y_tv, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42, stratify=y)
    X_train, X_val, y_train, y_val = train_test_split(
        X_tv, y_tv, test_size=0.18, random_state=42, stratify=y_tv)

    print(f"  Train: {len(X_train)} | Val: {len(X_val)} | Test: {len(X_test)}")

    # Augment only training data
    X_train_aug, y_train_aug = augment_dataset(X_train, y_train)

    # Class weights
    class_weights_arr = compute_class_weight(
        "balanced", classes=np.unique(y_train), y=y_train)
    class_weights = dict(enumerate(class_weights_arr))

    model = build_model(num_classes, model_name)

    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor="val_accuracy", patience=12,
            restore_best_weights=True, verbose=1),
        keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5,
            patience=6, min_lr=1e-6, verbose=1),
    ]

    history = model.fit(
        X_train_aug, y_train_aug,
        validation_data=(X_val, y_val),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        class_weight=class_weights,
        callbacks=callbacks,
        verbose=1,
    )

    # Evaluate on real unseen images
    test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
    print(f"\n  Test Accuracy: {test_acc*100:.1f}%")

    # Save model (name provided by caller, may include iteration)
    os.makedirs(MODELS_DIR, exist_ok=True)
    save_path = os.path.join(MODELS_DIR, f"{model_name}.keras")
    model.save(save_path)
    print(f"  Model saved -> {save_path}")

    # Training plot
    plot_training(history, model_name)

    # Per-class breakdown
    print(f"\n  Per-class accuracy on test set:")
    preds = np.argmax(model.predict(X_test, verbose=0), axis=1)
    for cls_id, cls_name in label_display.items():
        mask = y_test == cls_id
        if mask.sum() == 0:
            print(f"    {cls_name:12s} -> no test samples")
            continue
        acc = (preds[mask] == y_test[mask]).mean()
        print(f"    {cls_name:12s} -> {acc*100:.1f}%  ({mask.sum()} samples)")

    return model, test_acc


# ─────────────────────────────────────────────
# 5. PLOT
# ─────────────────────────────────────────────

def plot_training(history, name):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(history.history["accuracy"], label="train")
    axes[0].plot(history.history["val_accuracy"], label="val")
    axes[0].set_title(f"{name} - Accuracy")
    axes[0].set_xlabel("Epoch")
    axes[0].legend()
    axes[1].plot(history.history["loss"], label="train")
    axes[1].plot(history.history["val_loss"], label="val")
    axes[1].set_title(f"{name} - Loss")
    axes[1].set_xlabel("Epoch")
    axes[1].legend()
    plt.tight_layout()
    plot_path = os.path.join(MODELS_DIR, f"{name}_training_plot.png")
    plt.savefig(plot_path, dpi=100)
    plt.close()
    print(f"  Plot saved -> {plot_path}")


# ─────────────────────────────────────────────
# 6. MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("\n Loading dataset...")
    X, y_letter, y_quality = load_dataset()
    print(f"   Loaded {len(X)} images total")

    if len(X) == 0:
        print("No images loaded. Run step1_verify_data.py first.")
        exit(1)

    print("\n  Letter distribution:",
          {LETTER_DISPLAY[i]: int((y_letter == i).sum()) for i in range(4)})
    print("  Quality distribution:",
          {QUALITY_DISPLAY[i]: int((y_quality == i).sum()) for i in range(3)})

    # Repeat full training cycle up to N iterations and keep the best test-accuracy models
    N_ITER = 1
    best_letter_acc = -1.0
    best_quality_acc = -1.0
    best_letter_file = os.path.join(MODELS_DIR, "model_letter.keras")
    best_quality_file = os.path.join(MODELS_DIR, "model_quality.keras")

    for it in range(1, N_ITER + 1):
        print(f"\n\n=== Training iteration {it}/{N_ITER} ===")

        ml, letter_acc = train_model(
            X, y_letter,
            num_classes=4,
            model_name=f"model_letter_iter{it}",
            label_display=LETTER_DISPLAY,
        )

        mq, quality_acc = train_model(
            X, y_quality,
            num_classes=3,
            model_name=f"model_quality_iter{it}",
            label_display=QUALITY_DISPLAY,
        )

        # If improved, copy iter model to canonical name
        if letter_acc > best_letter_acc:
            best_letter_acc = letter_acc
            os.makedirs(MODELS_DIR, exist_ok=True)
            shutil.copy(
                os.path.join(MODELS_DIR, f"model_letter_iter{it}.keras"),
                best_letter_file,
            )
            print(f"  New best letter model saved (acc {best_letter_acc*100:.1f}%) -> {best_letter_file}")

        if quality_acc > best_quality_acc:
            best_quality_acc = quality_acc
            os.makedirs(MODELS_DIR, exist_ok=True)
            shutil.copy(
                os.path.join(MODELS_DIR, f"model_quality_iter{it}.keras"),
                best_quality_file,
            )
            print(f"  New best quality model saved (acc {best_quality_acc*100:.1f}%) -> {best_quality_file}")

    print("\n" + "="*50)
    print("  Training loop finished!")
    print(f"  Best letter test accuracy: {best_letter_acc*100:.1f}%")
    print(f"  Best quality test accuracy: {best_quality_acc*100:.1f}%")
    print("  Models saved as: ")
    print(f"    {best_letter_file}")
    print(f"    {best_quality_file}")
    print("="*50)

    print("\n" + "="*50)
    print("  Both models trained successfully!")
    print("  Next: streamlit run step4_app.py")
    print("="*50)
