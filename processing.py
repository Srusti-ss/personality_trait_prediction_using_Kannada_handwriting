import numpy as np
import cv2
from PIL import Image

IMG_SIZE = 64

def to_cv2_gray(pil_image: Image.Image):
    return np.array(pil_image.convert("L"), dtype=np.uint8)

def to_pil(gray_image: np.ndarray):
    return Image.fromarray(np.clip(gray_image, 0, 255).astype(np.uint8))

def contour_touches_border(contour, shape, margin=2):
    h, w = shape[:2]
    for pt in contour:
        x, y = pt[0]
        if x <= margin or x >= w - 1 - margin or y <= margin or y >= h - 1 - margin:
            return True
    return False

def crop_foreground(img: np.ndarray, pad=10):
    thresh = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return img
    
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
    
    x0_pad = max(0, x0 - pad)
    y0_pad = max(0, y0 - pad)
    x1_pad = min(img.shape[1], x1 + pad)
    y1_pad = min(img.shape[0], y1 + pad)
    
    cropped = img[y0_pad:y1_pad, x0_pad:x1_pad]
    return cropped if cropped.size else img

def preprocess_steps(uploaded_image, bg_mode="Auto-detect"):
    if hasattr(uploaded_image, "seek"):
        try:
            uploaded_image.seek(0)
        except Exception:
            pass
            
    original = Image.open(uploaded_image)
    original_gray = to_cv2_gray(original)

    # ===== PHASE 1: DATA CLEANING (SANITIZATION) =====
    if bg_mode == "Force Dark Text on Light Paper":
        dark_theme = cv2.bitwise_not(original_gray)
    elif bg_mode == "Force Light Text on Dark Paper":
        dark_theme = original_gray
    else: # Auto-detect using border dynamic range ratio
        min_val = float(np.min(original_gray))
        max_val = float(np.max(original_gray))
        if max_val - min_val < 10:
            background_is_dark = False
        else:
            h, w = original_gray.shape
            border_pixels = np.concatenate([
                original_gray[0, :],        # Top border
                original_gray[-1, :],       # Bottom border
                original_gray[:, 0],        # Left border
                original_gray[:, -1]        # Right border
            ])
            mean_border = np.mean(border_pixels)
            dist_to_max = abs(mean_border - max_val)
            dist_to_min = abs(mean_border - min_val)
            
            background_is_dark = dist_to_min < dist_to_max

        if background_is_dark:
            dark_theme = original_gray
        else:
            dark_theme = cv2.bitwise_not(original_gray)

    T, thresh = cv2.threshold(dark_theme, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cleaned_dark_theme = dark_theme.copy()
    cleaned_dark_theme[thresh == 0] = 0

    # ===== PHASE 2: GEOMETRIC STANDARDIZATION =====
    dark_theme_crop = crop_foreground(cleaned_dark_theme, pad=10)
    dark_theme_resized = cv2.resize(dark_theme_crop, (IMG_SIZE, IMG_SIZE), interpolation=cv2.INTER_AREA)

    # ===== PHASE 3: NUMERICAL NORMALIZATION =====
    dark_theme_normalized = dark_theme_resized.astype(np.float32) / 255.0

    # ===== PHASE 4: VECTORIZATION =====
    dark_theme_array = dark_theme_normalized[np.newaxis, ..., np.newaxis]

    # Enhanced copy for display details
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(dark_theme)

    return {
        "original": original,
        "dark_theme": to_pil(dark_theme),
        "dark_theme_crop": to_pil(dark_theme_crop),
        "dark_theme_resized": to_pil((dark_theme_resized * 255).astype(np.uint8)),
        "dark_theme_normalized": to_pil((dark_theme_normalized * 255).astype(np.uint8)),
        "enhanced": to_pil(enhanced),
        "model_ready": to_pil(enhanced),
        "dark_theme_array": dark_theme_array,
    }
