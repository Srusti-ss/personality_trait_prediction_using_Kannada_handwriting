# Kannada Handwriting Personality Detector
### Complete Setup & Execution Guide

---

## What this project does

Takes a handwritten image of one of 4 Kannada letters (ಅ ಆ ಇ ಈ),
detects which letter it is, scores the handwriting quality (0–100),
and maps that score to a personality-style label using handwriting cues like pressure and size.

---

## Your folder structure (what you should have)

```
kannada_project/
│
├── my_dataset/               ← OUR DATA GOES HERE
│   ├── akara/                ← ಅ
│   │   ├── happy/
│   │   ├── neutral/
│   │   └── sad/
│   ├── aakara/               ← ಆ
│   │   ├── happy/
│   │   ├── neutral/
│   │   └── sad/
│   ├── ekara/                ← ಇ (renamed)
│   │   ├── happy/
│   │   ├── neutral/
│   │   └── sad/
│   └── eekara/               ← ಈ (renamed)
│       ├── happy/
│       ├── neutral/
│       └── sad/
│
├── step1_verify_data.py
├── step2_train.py
├── step3_predict.py
├── step4_app.py
└── requirements.txt
```

---


## Execution: Step by Step

### ▶ STEP 1 — Verify your dataset
```
python step1_verify_data.py
```
**What it does:** Checks your folder structure and counts your images.

**Expected output:**
```
 akara (ಅ)
    happy      → 8 images
    neutral    → 10 images
    sad        → 7 images
...
TOTAL IMAGES FOUND: 100
 Dataset looks good!
```

**If you see errors:** Fix folder names or image formats before continuing.
Image formats supported: .jpg  .jpeg  .png  .bmp

---

### ▶ STEP 2 — Train both models
```
python step2_train.py
```
**What it does:** Trains Model A (letter classifier) and Model B (quality scorer).
Saves both models to the `./models/` folder.

**How long it takes:**
- With ~100 images → 3–8 minutes on CPU
- With ~300 images → 10–20 minutes on CPU

**Expected output:**
```
Training: model_letter
  Train: 58 | Val: 15 | Test: 12
  Epoch 1/40 ...
  ...
   Test Accuracy: 87.5%
   Model saved → ./models/model_letter.keras

Training: model_quality
  ...
   Test Accuracy: 83.3%
   Model saved → ./models/model_quality.keras

 Both models trained successfully!
```

**If accuracy is below 70%:**
- You need more images (aim for 20+ per folder)
- Check that your quality labels are consistent

**Files created:**
```
models/
  model_letter.keras
  model_quality.keras
  model_letter_training_plot.png
  model_quality_training_plot.png
```

---

### ▶ STEP 3 — Test on a single image (command line)
```
python step3_predict.py path/to/your/image.png
```

**Example:**
```
python step3_predict.py my_dataset/akara/happy/img001.png
```

**Expected output:**
```
=============================================
   PREDICTION RESULTS
=============================================
  Image      : img001.png
  Letter     : ಅ (a)  (confidence: 94.2%)
  Quality    : Happy  (confidence: 88.7%)
  Score      : 95 / 100
  Personality : Confident / Expressive 🟢
=============================================

  Letter probabilities:
    ಅ (a)        ████████████████████  94.2%
    ಆ (aa)       █                      3.1%
    ...
```

---

### ▶ STEP 4 — Launch the web demo
```
streamlit run step4_app.py
```

**What happens:**
- A browser window opens automatically at http://localhost:8501
- Upload any handwritten Kannada image
- See the letter, score, and personality result instantly

**To stop the app:** Press Ctrl+C in the terminal.

---

## Score → Personality mapping (rule-based)

| Score | Handwriting Style | Personality |
|-------|-------------------|-------------|
| 80–100 | Large Size / Confident | 🟢 Confident / Expressive |
| 50–79  | Light Pressure / Easy-going | 🟠 Easy-going / Empathetic |
| 0–49   | Heavy Pressure / Passionate | 🔴 Passionate / Intense |

The exact score within each range is determined by how confident
the model is about the quality class.
Example: if model says "happy" with 95% confidence → score = 95.
If model says "happy" with 80% confidence → score = 83.

---

## Common problems and fixes

| Problem | Fix |
|---------|-----|
| `No module named tensorflow` | Run `pip install -r requirements.txt` |
| `No images loaded` | Run step1 to check folder names |
| Accuracy below 65% | Add more images, especially to small folders |
| App won't open | Make sure streamlit is installed, check terminal for port |
| Model not found error | Run step2 before step3 or step4 |

---

## File summary

| File | Purpose |
|------|---------|
| `step1_verify_data.py` | Check dataset before training |
| `step2_train.py` | Train both CNN models |
| `step3_predict.py` | Predict from command line |
| `step4_app.py` | Streamlit web demo |
| `requirements.txt` | Python package list |
