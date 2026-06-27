import streamlit as st

def inject_custom_css(theme_name):
    if theme_name == "Slate Ink (Dark)":
        bg = "linear-gradient(180deg, #090d16 0%, #0f172a 100%)"
        text = "#cbd5e1"
        text_header = "#f8fafc"
        subtext = "#64748b"
        card_bg = "rgba(30, 41, 59, 0.4)"
        card_border = "rgba(255, 255, 255, 0.08)"
        card_hover_border = "rgba(99, 102, 241, 0.4)"
        card_shadow = "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
        card_hover_shadow = "0 10px 15px -3px rgba(0, 0, 0, 0.2)"
        btn_gradient = "linear-gradient(135deg, #4f46e5 0%, #3b82f6 100%)"
        btn_hover_gradient = "linear-gradient(135deg, #6366f1 0%, #60a5fa 100%)"
        sidebar_bg = "#0b0f19"
        sidebar_text = "#cbd5e1"
        input_bg = "rgba(15, 23, 42, 0.6)"
        input_border = "rgba(255, 255, 255, 0.1)"
        metric_val = "#6366f1"
    elif theme_name == "Cream Parchment (Light)":
        bg = "linear-gradient(135deg, #faf6f0 0%, #f4eade 100%)"
        text = "#475569"
        text_header = "#0f172a"
        subtext = "#64748b"
        card_bg = "rgba(255, 255, 255, 0.85)"
        card_border = "rgba(226, 215, 200, 0.8)"
        card_hover_border = "rgba(180, 83, 9, 0.6)"
        card_shadow = "0 8px 32px 0 rgba(180, 83, 9, 0.05)"
        card_hover_shadow = "0 8px 32px 0 rgba(180, 83, 9, 0.15)"
        btn_gradient = "linear-gradient(135deg, #b45309 0%, #d97706 100%)"
        btn_hover_gradient = "linear-gradient(135deg, #d97706 0%, #f59e0b 100%)"
        sidebar_bg = "#f0e4d3"
        sidebar_text = "#475569"
        input_bg = "rgba(255, 255, 255, 0.9)"
        input_border = "rgba(226, 215, 200, 1)"
        metric_val = "#b45309"
    elif theme_name == "Steel Lab (Light)":
        bg = "#f8fafc"
        text = "#334155"
        text_header = "#0f172a"
        subtext = "#64748b"
        card_bg = "#ffffff"
        card_border = "#e2e8f0"
        card_hover_border = "#0284c7"
        card_shadow = "0 1px 3px 0 rgba(0, 0, 0, 0.1)"
        card_hover_shadow = "0 10px 15px -3px rgba(0, 0, 0, 0.05)"
        btn_gradient = "linear-gradient(135deg, #0284c7 0%, #0369a1 100%)"
        btn_hover_gradient = "linear-gradient(135deg, #38bdf8 0%, #0284c7 100%)"
        sidebar_bg = "#f1f5f9"
        sidebar_text = "#334155"
        input_bg = "#ffffff"
        input_border = "#cbd5e1"
        metric_val = "#0284c7"
    else:  # Forest Sandalwood (Dark)
        bg = "linear-gradient(180deg, #051611 0%, #0a251c 100%)"
        text = "#cbd5e1"
        text_header = "#f5ebd5"
        subtext = "#8e9f96"
        card_bg = "rgba(10, 37, 28, 0.6)"
        card_border = "rgba(212, 175, 55, 0.15)"
        card_hover_border = "rgba(212, 175, 55, 0.4)"
        card_shadow = "0 4px 6px -1px rgba(0, 0, 0, 0.2)"
        card_hover_shadow = "0 10px 15px -3px rgba(0, 0, 0, 0.3)"
        btn_gradient = "linear-gradient(135deg, #a78bfa 0%, #7c3aed 100%)"
        btn_hover_gradient = "linear-gradient(135deg, #c084fc 0%, #8b5cf6 100%)"
        sidebar_bg = "#030f0c"
        sidebar_text = "#e2e8f0"
        input_bg = "rgba(5, 22, 17, 0.6)"
        input_border = "rgba(212, 175, 55, 0.25)"
        metric_val = "#e5c158"

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        /* CSS Custom Variable Definition */
        :root {{
            --accent-color: {metric_val};
            --text-color: {text};
            --text-header: {text_header};
            --subtext-color: {subtext};
            --card-bg: {card_bg};
            --card-border: {card_border};
        }}

        /* Global Font & Background overrides */
        html, body, [class*="css"], .stApp {{
            font-family: 'Inter', sans-serif !important;
            background: {bg} !important;
            color: {text} !important;
        }}
        
        /* Headers styling */
        h1, h2, h3, h4, h5, h6, [data-testid="stHeader"] {{
            font-family: 'Inter', sans-serif !important;
            color: {text_header} !important;
            font-weight: 700 !important;
            letter-spacing: -0.02em !important;
        }}

        /* Glassmorphic card styling */
        .custom-card, div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {card_bg} !important;
            -webkit-backdrop-filter: blur(12px) !important;
            backdrop-filter: blur(12px) !important;
            border: 1px solid {card_border} !important;
            border-radius: 16px !important;
            padding: 24px !important;
            margin-bottom: 24px !important;
            box-shadow: {card_shadow} !important;
            transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
            color: {text} !important;
        }}
        .custom-card:hover, div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
            transform: translateY(-4px) !important;
            border-color: {card_hover_border} !important;
            box-shadow: {card_hover_shadow} !important;
        }}

        /* Styled sidebar config */
        section[data-testid="stSidebar"] {{
            background-color: {sidebar_bg} !important;
            border-right: 1px solid {card_border} !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3,
        section[data-testid="stSidebar"] label {{
            color: {sidebar_text} !important;
        }}

        /* Streamlit inputs (text fields, select boxes, file uploaders) */
        input, select, textarea, [role="combobox"], [data-baseweb="select"], .stTextInput input, .stSelectbox [role="combobox"] {{
            background-color: {input_bg} !important;
            color: {text} !important;
            border: 1px solid {input_border} !important;
            border-radius: 10px !important;
            padding: 12px !important;
            font-size: 15px !important;
        }}
        
        /* Force color of inner text inside inputs, selectboxes and popovers */
        input *, [role="combobox"] *, [data-baseweb="select"] *, [data-testid="stSelectbox"] * {{
            color: {text} !important;
        }}
        
        /* Focus styles */
        input:focus, select:focus, textarea:focus, [role="combobox"]:focus, [data-baseweb="select"]:focus {{
            border-color: {metric_val} !important;
            box-shadow: 0 0 8px {metric_val}88 !important;
        }}

        /* Premium Buttons - Removed fixed width to prevent overlap */
        div.stButton > button {{
            background: {btn_gradient} !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 10px 22px !important;
            font-size: 15px !important;
            font-weight: 600 !important;
            letter-spacing: 0.03em !important;
            box-shadow: 0 4px 15px {metric_val}44 !important;
            transition: all 0.25s ease !important;
            box-sizing: border-box !important;
        }}
        div.stButton > button:hover {{
            background: {btn_hover_gradient} !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 20px {metric_val}77 !important;
        }}
        div.stButton > button:active {{
            transform: translateY(0px) !important;
        }}

        /* Customize File Uploader drag/drop container */
        section[data-testid="stFileUploadDropzone"] {{
            background-color: {card_bg} !important;
            border: 2px dashed {input_border} !important;
            border-radius: 14px !important;
            padding: 30px !important;
        }}
        section[data-testid="stFileUploadDropzone"]:hover {{
            border-color: {metric_val} !important;
            background-color: {metric_val}11 !important;
        }}
        
        /* Metric styling */
        div[data-testid="stMetricValue"] {{
            font-size: 32px !important;
            font-weight: 700 !important;
            color: {metric_val} !important;
        }}
        div[data-testid="stMetricLabel"] {{
            color: {subtext} !important;
            font-size: 14px !important;
            text-transform: uppercase !important;
            letter-spacing: 0.1em !important;
        }}

        /* Divider color adjustment */
        hr {{
            border-color: {card_border} !important;
        }}

        /* Dynamic overrides to enforce text visibility across dark/light themes */
        .stMarkdown p, .stMarkdown span, .stMarkdown li, .stMarkdown ul, .stMarkdown ol, .stMarkdown div,
        label, [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] span,
        [data-testid="stFileUploader"] p, [data-testid="stFileUploader"] span,
        [data-testid="stFileUploaderFileName"],
        .stSelectbox label p, .stTextInput label p,
        .stExpander summary p, .stExpander summary span, .stExpander summary svg,
        div[data-testid="stExpanderDetails"] p, div[data-testid="stExpanderDetails"] span,
        .stAlert p, table, th, td {{
            color: {text} !important;
        }}
        
        /* Captions and subtexts */
        div[data-testid="stCaptionContainer"] p, div[data-testid="stCaptionContainer"] span,
        .stMarkdown caption, figcaption, .stCaptionContainer span {{
            color: {subtext} !important;
        }}

        /* Selectbox value text color */
        .stSelectbox [role="combobox"] span, 
        .stSelectbox [role="combobox"] div,
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] div,
        div[data-baseweb="select"] *,
        [data-testid="stSelectbox"] * {{
            color: {text} !important;
        }}
        
        /* Prediction box styles for adaptive dark/light contrast */
        .pred-box-letter {{
            background-color: rgba(52, 152, 219, 0.12) !important;
            border-left: 4px solid var(--accent-color) !important;
            padding: 12px 18px !important;
            border-radius: 8px !important;
            margin-bottom: 15px !important;
        }}
        .pred-box-quality {{
            background-color: rgba(155, 89, 182, 0.12) !important;
            border-left: 4px solid #9b59b6 !important;
            padding: 12px 18px !important;
            border-radius: 8px !important;
            margin-bottom: 15px !important;
        }}
        .pred-box-score {{
            background-color: rgba(243, 156, 18, 0.12) !important;
            border-left: 4px solid #f39c12 !important;
            padding: 12px 18px !important;
            border-radius: 8px !important;
        }}
        
        .pred-title {{
            margin: 0 !important;
            font-size: 13px !important;
            color: var(--subtext-color) !important;
            text-transform: uppercase !important;
            letter-spacing: 0.05em !important;
        }}
        
        .pred-value {{
            margin: 3px 0 0 0 !important;
            color: var(--text-header) !important;
            font-size: 24px !important;
            font-weight: 700 !important;
        }}
        
        .pred-caption {{
            margin: 2px 0 0 0 !important;
            font-size: 13px !important;
            color: var(--subtext-color) !important;
        }}
        
        /* Dropdown selection lists in popover overlay */
        div[data-baseweb="popover"] ul li,
        div[data-baseweb="popover"] ul li span,
        div[data-baseweb="popover"] ul li div {{
            color: #ffffff !important;
            background-color: #1a202c !important;
        }}
        div[data-baseweb="popover"] ul li:hover {{
            background-color: #3182ce !important;
        }}

        /* Tabs styling */
        button[data-baseweb="tab"] p, button[data-baseweb="tab"] span, button[data-baseweb="tab"] {{
            font-family: 'Inter', sans-serif !important;
            color: {subtext} !important;
            font-size: 16px !important;
            background-color: transparent !important;
            border: none !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] p, button[data-baseweb="tab"][aria-selected="true"] span, button[data-baseweb="tab"][aria-selected="true"] {{
            color: {metric_val} !important;
            border-bottom: 2px solid {metric_val} !important;
            font-weight: bold !important;
        }}
        div[data-baseweb="tab-panel"] {{
            background: transparent !important;
            padding-top: 15px !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

def get_theme_chart_colors(theme_name):
    if theme_name in ["Slate Ink (Dark)", "Forest Sandalwood (Dark)"]:
        return {
            "text_color": "#ffffff",
            "subtext_color": "#94a3b8",
            "grid_color": "rgba(255, 255, 255, 0.08)",
            "line_color": "rgba(255, 255, 255, 0.1)"
        }
    else:
        return {
            "text_color": "#0f172a",
            "subtext_color": "#475569",
            "grid_color": "rgba(0, 0, 0, 0.08)",
            "line_color": "rgba(0, 0, 0, 0.1)"
        }
