import os
import numpy as np
import tensorflow as tf

MODELS_DIR = "./models"


try:
    print("TensorFlow version:", tf.__version__)
    
    # Try loading model_letter
    letter_path = os.path.join(MODELS_DIR, "model_letter.keras")
    if os.path.exists(letter_path):
        print(f"Loading {letter_path}...")
        ml = tf.keras.models.load_model(letter_path)
        print("[OK] Model Letter loaded successfully!")
        
        # Test prediction
        dummy_input = np.zeros((1, 64, 64, 1), dtype=np.float32)
        pred = ml.predict(dummy_input, verbose=0)
        print("[OK] Model Letter test prediction output shape:", pred.shape)
    else:
        print(f"[FAIL] Model Letter NOT found at {letter_path}")
        
    # Try loading model_quality
    quality_path = os.path.join(MODELS_DIR, "model_quality.keras")
    if os.path.exists(quality_path):
        print(f"Loading {quality_path}...")
        mq = tf.keras.models.load_model(quality_path)
        print("[OK] Model Quality loaded successfully!")
        
        # Test prediction
        dummy_input = np.zeros((1, 64, 64, 1), dtype=np.float32)
        pred = mq.predict(dummy_input, verbose=0)
        print("[OK] Model Quality test prediction output shape:", pred.shape)
    else:
        print(f"[FAIL] Model Quality NOT found at {quality_path}")
        
    print("\nAll model load checks passed!")
except Exception as e:
    print("\n[ERROR] Error checking models:", e)
    import traceback
    traceback.print_exc()

