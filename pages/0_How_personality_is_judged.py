import streamlit as st
import sys
import os

# Set page config first
st.set_page_config(page_title="How Personality Is Judged", layout="wide")

# Import theme support from shared ui_theme module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from ui_theme import inject_custom_css

# Ensure state variables are present
if "current_theme" not in st.session_state:
    st.session_state.current_theme = "Slate Ink (Dark)"

# Inject current theme styling
inject_custom_css(st.session_state.current_theme)

# Sidebar with theme and preprocessing selection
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
    if "current_bg_mode" not in st.session_state:
        st.session_state.current_bg_mode = "Auto-detect"
    selected_bg_mode = st.selectbox(
        "Background Processing Mode",
        options=["Auto-detect", "Force Dark Text on Light Paper", "Force Light Text on Dark Paper"],
        index=["Auto-detect", "Force Dark Text on Light Paper", "Force Light Text on Dark Paper"].index(st.session_state.current_bg_mode)
    )
    if selected_bg_mode != st.session_state.current_bg_mode:
        st.session_state.current_bg_mode = selected_bg_mode
        if st.session_state.uploaded_image is not None:
            from processing import preprocess_steps
            st.session_state.preprocessing_data = preprocess_steps(st.session_state.uploaded_image, st.session_state.current_bg_mode)
            st.session_state.predictions = None
            st.session_state.page = "preprocessing"
        st.rerun()

st.markdown(
    """
    <div class="custom-card">
        <h1 style='margin-top:0; color: var(--accent-color);'>🧭 How Personality Cues are Inferred</h1>
        <p style='font-size:1.1rem; line-height:1.6; opacity: 0.85;'>
            Graphology (handwriting analysis) identifies structural and geometric patterns in writing strokes to understand cognitive habits and emotional temperaments.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div class="custom-card" style="height: 100%;">
            <h3>✍️ Key Writing Variables Checked</h3>
            <ul style="padding-left: 20px; line-height: 1.8; opacity: 0.85;">
                <li><b>Stroke Pressure & Depth:</b> Heavy strokes show emotional depth, strong conviction, and intensity. Light strokes hint at speed, adaptability, and high empathy.</li>
                <li><b>Character Slant & Angle:</b> Slanting forward (right) indicates expressiveness and sociability, whereas vertical strokes indicate self-reliance and analytical control.</li>
                <li><b>Size & Volume:</b> Large characters suggest high social confidence and expression. Compact, tiny text indicates concentration, focus, and quiet observation.</li>
                <li><b>Form Regularity:</b> Consistent character heights and neat layouts correlate with high orderliness and conscientiousness.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div class="custom-card" style="height: 100%;">
            <h3>⚠️ Scientific Disclaimers</h3>
            <p style="line-height: 1.7; font-size: 15px; opacity: 0.85;">
                Please note the following caveats when using this machine learning prototype:
            </p>
            <ul style="padding-left: 20px; line-height: 1.7; font-size: 14px; opacity: 0.85;">
                <li>This dashboard is designed as an educational demonstration of computer vision classifications and handwriting analysis heuristics.</li>
                <li>The OCEAN mappings represent statistical tendencies and general graphology concepts rather than a rigid psychological assessment.</li>
                <li>Personalities are complex and multi-layered. No algorithm can diagnose cognitive profiles from a single character specimen.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<hr>", unsafe_allow_html=True)

col_back1, col_back2, col_back3 = st.columns([1, 1, 1])
with col_back2:
    if st.button("◀ Back to Main Workspace"):
        st.switch_page("step4_app.py")
