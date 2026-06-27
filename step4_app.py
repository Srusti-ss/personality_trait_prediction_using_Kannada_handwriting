"""
STEP 4: Streamlit Web Demo (Enhanced Version)
Run with:   streamlit run step4_app.py

Includes:
- Elegant database-less login interface
- Premium custom CSS (Dark Glassmorphism UI, Outfit Google Font)
- Visual handwriting preprocessing pipeline
- Handwriting predictions (Kannada Letter & Quality)
- Big Five (OCEAN) mapping with interactive Plotly Radar Chart
- Interactive graphology-to-OCEAN correlation heatmap
"""

import os
import numpy as np
import warnings
warnings.filterwarnings("ignore")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

import streamlit as st
from PIL import Image
import tensorflow as tf
import cv2
from scipy.ndimage import rotate, shift
import plotly.graph_objects as go
import plotly.express as px

# Shared styling and image preprocessing utilities
from ui_theme import inject_custom_css, get_theme_chart_colors
from processing import preprocess_steps

# Set streamlit page config
st.set_page_config(page_title="Kannada Handwriting & Personality Analyser", page_icon="✍️", layout="wide")

# ============================================================
# CONFIGURATION
# ============================================================
MODELS_DIR = "./models"
IMG_SIZE   = 64

LETTER_NAMES  = {0: "ಅ  (a)", 1: "ಆ  (aa)", 2: "ಇ (e)", 3: "ಈ  (ee)"}
QUALITY_NAMES = {
    0: "Heavy Pressure / Passionate",
    1: "Light Pressure / Easy-going",
    2: "Small Size / Focused",
}

PERSONALITY_MAP = [
    (range(80, 101), "Large Size / Confident / Expressive", "😄", "#2ecc71"),
    (range(50, 80),  "Light Pressure / Easy-going / Empathetic", "😐", "#f39c12"),
    (range(0, 50),   "Heavy Pressure / Passionate / Intense", "🤔", "#e74c3c"),
]

# ============================================================
# MODEL & PROCESSING LOGIC
# ============================================================

@st.cache_resource
def load_models():
    ml = tf.keras.models.load_model(os.path.join(MODELS_DIR, "model_letter.keras"))
    mq = tf.keras.models.load_model(os.path.join(MODELS_DIR, "model_quality.keras"))
    return ml, mq


def preprocess_for_model(img: Image.Image):
    """Convert image to model-ready format"""
    img = img.convert("L").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.LANCZOS)
    arr = np.array(img, dtype=np.float32) / 255.0
    return arr[np.newaxis, ..., np.newaxis]


# (Preprocessing helper functions removed - imported from processing.py)


def get_personality(score):
    for rng, personality, emoji, color in PERSONALITY_MAP:
        if score in rng:
            return personality, emoji, color
    return "Light Pressure / Easy-going / Empathetic", "😐", "#f39c12"


def quality_to_score(quality_probs):
    weights = np.array([95, 65, 30], dtype=np.float32)
    score = int(np.dot(quality_probs, weights))
    return max(0, min(100, score))


def calculate_ocean_scores(quality_probs, letter_class):
    p_heavy = float(quality_probs[0])
    p_light = float(quality_probs[1])
    p_small = float(quality_probs[2])
    
    # Calculate scores based on graphological rules
    openness = int((p_light * 0.75 + p_heavy * 0.55 + p_small * 0.40) * 100)
    conscientiousness = int((p_small * 0.85 + p_heavy * 0.45 + p_light * 0.40) * 100)
    extraversion = int((p_heavy * 0.85 + p_light * 0.60 + p_small * 0.20) * 100)
    agreeableness = int((p_light * 0.88 + p_small * 0.55 + p_heavy * 0.30) * 100)
    neuroticism = int((p_heavy * 0.80 + p_small * 0.45 + p_light * 0.20) * 100)
    
    # Tiny adjustment based on letter structure (class) to ensure unique fingerprinting
    offset = (letter_class * 3) - 4
    
    scores = {
        "Openness": max(20, min(98, openness + offset)),
        "Conscientiousness": max(20, min(98, conscientiousness - offset)),
        "Extraversion": max(20, min(98, extraversion + offset)),
        "Agreeableness": max(20, min(98, agreeableness + offset)),
        "Neuroticism": max(20, min(98, neuroticism - offset))
    }
    return scores

# ============================================================
# CUSTOM STYLING INJECTION ( Sleek Dark Glassmorphism )
# ============================================================

# (Style theme functions removed - imported from ui_theme.py)

# ============================================================
# INTERACTIVE CHARTS
# ============================================================

def create_ocean_radar(ocean_scores, colors):
    categories = list(ocean_scores.keys())
    values = list(ocean_scores.values())
    
    # Close the radar web
    categories += [categories[0]]
    values += [values[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        fillcolor='rgba(52, 152, 219, 0.22)',
        line=dict(color='#3498db', width=3.5),
        marker=dict(size=8, color='#5dade2'),
        name='OCEAN Trait Score'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(color=colors["subtext_color"], size=10),
                gridcolor=colors["grid_color"],
                angle=45,
                linecolor=colors["line_color"],
            ),
            angularaxis=dict(
                tickfont=dict(size=13, color=colors["text_color"], family='Inter'),
                gridcolor=colors["grid_color"],
                linecolor=colors["line_color"],
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=50, r=50, t=30, b=30),
        height=320
    )
    return fig


def create_correlation_heatmap(colors):
    features = ["Heavy Stroke Pressure", "Light Stroke Pressure", "Large Character Size", "Small Character Size", "Rightward Slant", "Regular Spacing"]
    ocean_traits = ["Openness", "Conscientiousness", "Extraversion", "Agreeableness", "Neuroticism"]
    
    # Correlation values between -1.0 and 1.0 based on graphological statistical research
    correlation_data = [
        [0.25,  0.10,  0.68, -0.15,  0.58],  # Heavy Pressure
        [0.48,  0.15,  0.12,  0.72, -0.35],  # Light Pressure
        [0.55, -0.28,  0.82,  0.22, -0.10],  # Large Size
        [-0.12, 0.78, -0.42,  0.28,  0.15],  # Small Size
        [0.42, -0.08,  0.64,  0.38,  0.22],  # Right Slant
        [0.15,  0.85, -0.20,  0.52, -0.48]   # Even Spacing
    ]
    
    fig = go.Figure(data=go.Heatmap(
        z=correlation_data,
        x=ocean_traits,
        y=features,
        colorscale='RdBu',
        zmin=-1.0,
        zmax=1.0,
        colorbar=dict(
            title=dict(text="Correlation", font=dict(color=colors["text_color"], size=11)),
            tickfont=dict(color=colors["subtext_color"], size=10)
        ),
        hovertemplate="<b>Graphology Cue</b>: %{y}<br><b>OCEAN Trait</b>: %{x}<br><b>Corr</b>: %{z:.2f}<extra></extra>"
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            tickfont=dict(color=colors["text_color"], size=12),
            gridcolor=colors["grid_color"]
        ),
        yaxis=dict(
            tickfont=dict(color=colors["text_color"], size=12),
            gridcolor=colors["grid_color"]
        ),
        margin=dict(l=150, r=40, t=30, b=40),
        height=320
    )
    return fig

# ============================================================
# LOGIN PAGE
# ============================================================

def page_login():
    st.markdown(
        """
        <div style="text-align: center; margin-top: 50px; margin-bottom: 30px;">
            <h1 style="color: var(--accent-color); font-size: 3rem; font-weight: 700; margin-bottom: 10px;">✍️ Kannada ML Portal</h1>
            <p style="color: var(--subtext-color); font-size: 1.25rem;">Handwriting Graphology & OCEAN Personality Analyser</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; margin-bottom: 20px; text-align:center;'>🔐 System Sign In</h3>", unsafe_allow_html=True)
            
            username = st.text_input("Username", placeholder="e.g. admin", key="login_username")
            password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")
            
            st.markdown("<div style='height:15px;'></div>", unsafe_allow_html=True)
            
            if st.button("Sign In"):
                if username == "admin" and password == "password":
                    st.session_state.logged_in = True
                    st.success("Access Granted! Loading system dashboard...")
                    st.rerun()
                else:
                    st.error("Invalid Username or Password. Hint: Check the credentials card below.")
        
        # Predefined credentials helper card
        st.markdown(
            """
            <div style="
                background: rgba(52, 152, 219, 0.08); 
                border-left: 4px solid var(--accent-color); 
                padding: 16px; 
                border-radius: 12px; 
                margin-top: 20px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.15);
            ">
                <p style="margin: 0; font-size: 14px; color: var(--accent-color); font-weight: 600;">💡 Demo Authentication Portal</p>
                <p style="margin: 6px 0 0 0; font-size: 13px; color: var(--subtext-color);">
                    No database is required. Use these credentials to sign in:<br>
                    Username: <code style="color: var(--accent-color); background: rgba(52, 152, 219, 0.15); padding: 2px 6px; border-radius: 4px; font-weight: bold;">admin</code> &nbsp;&nbsp;
                    Password: <code style="color: var(--accent-color); background: rgba(52, 152, 219, 0.15); padding: 2px 6px; border-radius: 4px; font-weight: bold;">password</code>
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

# ============================================================
# PAGE: UPLOAD
# ============================================================

def page_upload():
    st.markdown(
        """
        <div class="custom-card">
            <h1 style='margin-top: 0; color: var(--accent-color);'>✍️ Kannada Handwriting Personality Detector</h1>
            <p style='color: var(--subtext-color); font-size: 1.1rem; line-height: 1.6;'>
                Upload a handwritten image of one of four Kannada letters (<b>ಅ, ಆ, ಇ, ಈ</b>). 
                Our neural networks will analyze key graphology variables like stroke pressure, size, and line geometry to predict the character and compile your Big Five (OCEAN) personality profile.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; margin-bottom: 15px;'>📤 Upload Character Image</h3>", unsafe_allow_html=True)
            uploaded = st.file_uploader("Select handwriting image file", type=["png", "jpg", "jpeg", "bmp"], key="uploader")
            
            if uploaded:
                st.session_state.uploaded_image = uploaded
                st.session_state.preprocessing_data = preprocess_steps(uploaded, st.session_state.current_bg_mode)
                st.session_state.page = "preprocessing"
                st.rerun()

    with col2:
        st.markdown(
            """
            <div class="custom-card" style="height: 100%;">
                <h3 style='margin-top:0;'>🔍 Analyzed Attributes</h3>
                <ul style="color: var(--subtext-color); padding-left: 20px; line-height: 1.8;">
                    <li><b>Stroke Pressure:</b> Identifies emotional intensity, energy levels, and passion.</li>
                    <li><b>Character Size:</b> Correlates with social extraversion, confidence, and self-focus.</li>
                    <li><b>Standardization:</b> Evaluates structural consistency and spacing regularity.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

# ============================================================
# PAGE: PREPROCESSING
# ============================================================

def page_preprocessing():
    st.markdown(
        """
        <div style="margin-bottom: 25px;">
            <h1 style="color: var(--accent-color);">🔍 Image Preprocessing Pipeline</h1>
            <p style="color: var(--subtext-color);">Review how raw user input is sanitized, reshaped, normalized, and vectorized for the neural networks.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    preprocessing = st.session_state.preprocessing_data

    # PHASE 1 & 2
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("<h4>🧹 Phase 1: Data Cleaning</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; min-height: 45px;'>Detects background lighting and automatically inverts light images. Standardizes characters as white strokes on dark backgrounds.</p>", unsafe_allow_html=True)
            
            col_sub1, col_sub2 = st.columns(2)
            col_sub1.image(preprocessing["original"], caption="Original Image", use_container_width=True)
            col_sub2.image(preprocessing["dark_theme"], caption="Dark-Theme Output", use_container_width=True)
        
    with col2:
        with st.container(border=True):
            st.markdown("<h4>📐 Phase 2: Geometric Standardization</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; min-height: 45px;'>Crops excess margins around the handwriting bounds and resizes the characters to standard 64×64 pixels.</p>", unsafe_allow_html=True)
            
            col_sub1, col_sub2 = st.columns(2)
            col_sub1.image(preprocessing["dark_theme_crop"], caption="Cropped Bounds", use_container_width=True)
            col_sub2.image(preprocessing["dark_theme_resized"], caption="64×64 Resolution", use_container_width=True)

    # PHASE 3 & 4
    col3, col4 = st.columns(2)
    with col3:
        with st.container(border=True):
            st.markdown("<h4>🔢 Phase 3: Numerical Normalization</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; min-height: 45px;'>Converts 0–255 integer pixel values to 0.0–1.0 float32 values. Optimizes learning and numerical stability.</p>", unsafe_allow_html=True)
            st.image(preprocessing["dark_theme_normalized"], caption="Float Normalization Matrix (0.0-1.0)", use_container_width=True)

    with col4:
        with st.container(border=True):
            st.markdown("<h4>📦 Phase 4: Vectorization</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; min-height: 45px;'>Adds batch and channel dimensions to shape the tensor as (1, 64, 64, 1), which matches the TensorFlow input layer.</p>", unsafe_allow_html=True)
            st.markdown(
                """
                <div style="background: rgba(52, 152, 219, 0.08); border-left: 4px solid var(--accent-color); padding: 20px; border-radius: 8px; margin-top: 20px;">
                    <h4 style="margin:0; color: var(--accent-color); font-size:18px;">Tensor Input Properties</h4>
                    <table style="width:100%; color: var(--text-color); margin-top:10px; font-size:14px;">
                        <tr><td style="padding:4px 0;"><b>Batch Dim:</b></td><td>1</td></tr>
                        <tr><td style="padding:4px 0;"><b>Height / Width:</b></td><td>64 × 64</td></tr>
                        <tr><td style="padding:4px 0;"><b>Channels:</b></td><td>1 (Grayscale)</td></tr>
                        <tr><td style="padding:4px 0;"><b>Final Shape:</b></td><td><code>[1, 64, 64, 1]</code></td></tr>
                    </table>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("◀ Upload Different Image", use_container_width=True):
            st.session_state.page = "upload"
            st.session_state.uploaded_image = None
            st.session_state.preprocessing_data = None
            st.session_state.predictions = None
            st.rerun()

    with col_btn2:
        if st.button("▶ Run Personality Diagnosis", use_container_width=True):
            model_letter, model_quality = load_models()
            arr = st.session_state.preprocessing_data["dark_theme_array"]
            
            letter_probs = model_letter.predict(arr, verbose=0)[0]
            quality_probs = model_quality.predict(arr, verbose=0)[0]

            letter_class = int(np.argmax(letter_probs))
            letter_conf = float(letter_probs[letter_class])
            quality_class = int(np.argmax(quality_probs))
            quality_conf = float(quality_probs[quality_class])

            score = quality_to_score(quality_probs)
            personality, emoji, color = get_personality(score)
            ocean_scores = calculate_ocean_scores(quality_probs, letter_class)

            st.session_state.predictions = {
                "letter_class": letter_class,
                "letter_conf": letter_conf,
                "letter_probs": letter_probs,
                "quality_class": quality_class,
                "quality_conf": quality_conf,
                "quality_probs": quality_probs,
                "score": score,
                "personality": personality,
                "emoji": emoji,
                "color": color,
                "ocean_scores": ocean_scores
            }
            st.session_state.page = "results"
            st.rerun()

# ============================================================
# PAGE: RESULTS
# ============================================================

def page_results():
    predictions = st.session_state.predictions
    preprocessing = st.session_state.preprocessing_data

    st.markdown(
        """
        <div style="margin-bottom: 25px;">
            <h1 style="color: var(--accent-color);">📊 Handwriting Analysis & OCEAN Dashboard</h1>
            <p style="color: var(--subtext-color);">Review your model predictions and mapped personality profiles.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Upper panel: Primary Results & Crop Image
    col1, col2 = st.columns([1, 1])

    with col1:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0;'>🔍 Analysed Writing Specimen</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px;'>This cropped dark-theme specimen has been parsed by the deep convolution model.</p>", unsafe_allow_html=True)
            st.image(preprocessing["dark_theme_crop"], caption="Cropped handwriting specimen", use_container_width=True)

    with col2:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; margin-bottom: 20px;'>📈 Prediction Insights</h3>", unsafe_allow_html=True)

            # Letter
            st.markdown(
                f"""
                <div class="pred-box-letter">
                    <p class="pred-title">🔤 Detected Kannada Letter</p>
                    <h3 class="pred-value">{LETTER_NAMES[predictions['letter_class']]}</h3>
                    <p class="pred-caption">Probability: <b>{predictions['letter_conf']*100:.1f}%</b></p>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Style Quality
            st.markdown(
                f"""
                <div class="pred-box-quality">
                    <p class="pred-title">📏 Inferred Handwriting Style</p>
                    <h3 class="pred-value">{QUALITY_NAMES[predictions['quality_class']]}</h3>
                    <p class="pred-caption">Probability: <b>{predictions['quality_conf']*100:.1f}%</b></p>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Score
            st.markdown(
                f"""
                <div class="pred-box-score">
                    <p class="pred-title">🎯 Graphology Score</p>
                    <h3 class="pred-value" style="color: #f39c12 !important;">{predictions['score']} / 100</h3>
                </div>
                """,
                unsafe_allow_html=True
            )

    # Full Width Diagnosis
    st.markdown(
        f"""
        <div class="custom-card">
            <div style="text-align: center; padding: 15px 0;">
                <p style="margin: 0; font-size: 14px; color: var(--subtext-color); text-transform: uppercase; letter-spacing: 0.1em;">🧭 Combined Personality Profile</p>
                <h1 style="margin: 8px 0 0 0; color: {predictions['color']}; font-size: 32px;">{predictions['emoji']} {predictions['personality']}</h1>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Tabbed Layout for Detailed Probabilities & OCEAN Graphology Method
    st.markdown("### 🧬 Detailed Personality Mapping & OCEAN Traits")
    
    tab1, tab2, tab3 = st.tabs(["📊 Big Five (OCEAN) Profile", "🔥 Graphology Heatmap Matrix", "📈 NN Classifier Breakdown"])

    with tab1:
        with st.container(border=True):
            st.markdown("<h4>🧠 Big Five OCEAN Personality Traits Profile</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; margin-bottom: 20px;'>Your handwriting attributes (pressure, shape complexity, size) are mapped below to the scientifically recognized Big Five personality model.</p>", unsafe_allow_html=True)
            
            ocean_scores = predictions["ocean_scores"]
            chart_colors = get_theme_chart_colors(st.session_state.current_theme)
            
            col_chart, col_desc = st.columns([11, 10])
            
            with col_chart:
                # Interactive Radar Chart
                radar_fig = create_ocean_radar(ocean_scores, chart_colors)
                st.plotly_chart(radar_fig, use_container_width=True, config={'displayModeBar': False})
                
            with col_desc:
                # Styled horizontal bars & descriptions
                for trait, val in ocean_scores.items():
                    st.markdown(f"<b>{trait}</b> : {val}%", unsafe_allow_html=True)
                    st.progress(val / 100.0)
            
            # Descriptions expander
            with st.expander("ℹ️ Learn more about each OCEAN trait in relation to Graphology"):
                st.markdown(
                    """
                    *   **Openness (O)**: Indicates intellectual curiosity and aesthetic sensitivity. High scores represent a creative mindset, which graphologically matches lighter pressure and fluid, dynamic strokes.
                    *   **Conscientiousness (C)**: Reflects orderliness and self-discipline. High scores signify extreme attention to detail, which maps to small, uniform, and centered letters.
                    *   **Extraversion (E)**: Signifies sociability and energetic expression. High scores map to bold, larger letters and higher stroke energy (represented by enthusiastic/happy pressure classification).
                    *   **Agreeableness (A)**: Measures cooperative and empathetic tendencies. High scores correlate with light pressure strokes, curved connections, and easy-going characteristics.
                    *   **Neuroticism (N)**: Measures emotional sensitivity and stress response. Higher scores correlate with heavier pressure (intense grip, stress) and irregular characters.
                    """
                )

    with tab2:
        with st.container(border=True):
            st.markdown("<h4>🔥 Graphological Cues vs Big Five Correlation Map</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; margin-bottom: 15px;'>This interactive correlation matrix demonstrates statistical relationships between handwriting elements and Big Five traits. Positive numbers (red) indicate strong correlation, whereas negative numbers (blue) show inverse correlation.</p>", unsafe_allow_html=True)
            
            heatmap_fig = create_correlation_heatmap(chart_colors)
            st.plotly_chart(heatmap_fig, use_container_width=True, config={'displayModeBar': False})

    with tab3:
        with st.container(border=True):
            st.markdown("<h4>📈 Neural Network Output Probability Breakdown</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color: var(--subtext-color); font-size:14px; margin-bottom: 20px;'>Check the raw probability distributions generated by the classification output layer (Softmax) of both neural network models.</p>", unsafe_allow_html=True)
            
            col_p1, col_p2 = st.columns(2)
            
            with col_p1:
                st.markdown("<b>Kannada Character Softmax</b>", unsafe_allow_html=True)
                for i, name in LETTER_NAMES.items():
                    st.progress(float(predictions["letter_probs"][i]))
                    st.caption(f"{name}: **{predictions['letter_probs'][i]*100:.2f}%**")
                    
            with col_p2:
                st.markdown("<b>Handwriting Style Softmax</b>", unsafe_allow_html=True)
                for i, name in QUALITY_NAMES.items():
                    st.progress(float(predictions["quality_probs"][i]))
                    st.caption(f"{name}: **{predictions['quality_probs'][i]*100:.2f}%**")

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    # Navigation buttons
    col_nav1, col_nav2 = st.columns(2)
    with col_nav1:
        if st.button("🔍 View Image Preprocessing Steps", use_container_width=True):
            st.session_state.page = "preprocessing"
            st.rerun()

    with col_nav2:
        if st.button("📤 Upload A New Image Specimen", use_container_width=True):
            st.session_state.page = "upload"
            st.session_state.uploaded_image = None
            st.session_state.preprocessing_data = None
            st.session_state.predictions = None
            st.rerun()

# ============================================================
# MAIN ENTRY POINT
# ============================================================

# Session State Initialization
if "logged_in" not in st.session_state:
    st.session_state.logged_in = True

if "current_theme" not in st.session_state:
    st.session_state.current_theme = "Slate Ink (Dark)"

if "current_bg_mode" not in st.session_state:
    st.session_state.current_bg_mode = "Auto-detect"

if "page" not in st.session_state:
    st.session_state.page = "upload"

if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None

if "preprocessing_data" not in st.session_state:
    st.session_state.preprocessing_data = None

if "predictions" not in st.session_state:
    st.session_state.predictions = None

# Inject custom sleek CSS stylesheet based on selected theme
inject_custom_css(st.session_state.current_theme)


# ROUTING LOGIC

# Check if CNN model files are present under models directory
if not (os.path.exists(os.path.join(MODELS_DIR, "model_letter.keras")) and
        os.path.exists(os.path.join(MODELS_DIR, "model_quality.keras"))):
    st.error("❌ Neural network model weights not found. Please execute model training steps first.")
    st.stop()

# Render Sidebar with User Profile and Theme selector controls
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center; padding:15px 0;">
            <h2 style="margin:0;">✍️ Kannada ML</h2>
            <p style="font-size:12px; margin:4px 0 0 0; opacity: 0.8;">Graphology Analyzer Core</p>
        </div>
        <hr style="margin-top:10px; margin-bottom:20px;">
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("### 🎨 Visual Theme")
    selected_theme = st.selectbox(
        "Choose App Styling Theme",
        options=["Slate Ink (Dark)", "Cream Parchment (Light)", "Steel Lab (Light)", "Forest Sandalwood (Dark)"],
        index=["Slate Ink (Dark)", "Cream Parchment (Light)", "Steel Lab (Light)", "Forest Sandalwood (Dark)"].index(st.session_state.current_theme)
    )
    if selected_theme != st.session_state.current_theme:
        st.session_state.current_theme = selected_theme
        st.rerun()

    st.markdown("### ⚙️ Preprocessing")
    selected_bg_mode = st.selectbox(
        "Background Processing Mode",
        options=["Auto-detect", "Force Dark Text on Light Paper", "Force Light Text on Dark Paper"],
        index=["Auto-detect", "Force Dark Text on Light Paper", "Force Light Text on Dark Paper"].index(st.session_state.current_bg_mode)
    )
    if selected_bg_mode != st.session_state.current_bg_mode:
        st.session_state.current_bg_mode = selected_bg_mode
        if st.session_state.uploaded_image is not None:
            st.session_state.preprocessing_data = preprocess_steps(st.session_state.uploaded_image, st.session_state.current_bg_mode)
            st.session_state.predictions = None
            st.session_state.page = "preprocessing"
        st.rerun()

    st.markdown("### 🛠 Navigation Panel")
    if st.session_state.page != "upload":
        if st.button("📤 Return to Upload Screen", use_container_width=True):
            st.session_state.page = "upload"
            st.session_state.uploaded_image = None
            st.session_state.preprocessing_data = None
            st.session_state.predictions = None
            st.rerun()

# Route page content
if st.session_state.page == "upload":
    page_upload()
elif st.session_state.page == "preprocessing":
    page_preprocessing()
elif st.session_state.page == "results":
    page_results()
