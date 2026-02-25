
import streamlit as st
import base64
import textwrap
import re

def get_svg_icon(name, color="#00F2C2", size=24):
    """Return a styled SVG icon string."""
    icons = {
        "dna": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 15c6.667-6 13.333 0 20-6"/><path d="M9 22c1.798-1.998 2.518-3.995 2.807-5.993"/><path d="M15 2c-1.798 1.998-2.518 3.995-2.807 5.993"/><path d="M17 12a5 5 0 1 1-5 5"/><path d="M12 7a5 5 0 1 1 5-5"/></svg>""",
        "graph": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>""",
        "dashboard": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/></svg>""",
        "compare": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 3h5v5"/><path d="M4 20L21 3"/><path d="M21 16v5h-5"/><path d="M15 15l5 5"/><path d="M4 4l5 5"/></svg>""",
        "database": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>""",
        "search": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>""",
        "settings": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>""",
        "activity": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>""",
        "logout": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>""",
        "labs": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2v7.31"/><path d="M14 2v7.31"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/><path d="M5.52 16h12.96"/></svg>""",
        "user": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>""",
        "filter": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>""",
        "history": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>""",
        "check": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>""",
        "alert": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>""",
        "info": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>""",
        "molecule": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>""",
        "book": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>""",
        "users": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>""",
        "star": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>""",
        "download": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>""",
        "trash": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>""",
        "rocket": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.48-.56.63-1.03.63-1.03l-1.63-2.97z"/><path d="m14 11 6 6 2-2-6-6"/><path d="m9 22 3.5-3.5a14 14 0 0 0 5-5l-.5-2.5-2.5-.5a14 14 0 0 0-5 5z"/></svg>""",
        "microscope": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2Z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg>""",
        "git-merge": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/></svg>""",
        "chemistry": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2v7.31"/><path d="M14 2v7.31"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/><path d="M5.52 16h12.96"/></svg>""",
        "cpu": f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2" ry="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>"""
    }
    return icons.get(name, "")

def load_css(file_path="app/style.css"):
    """Load global CSS from a file."""
    try:
        with open(file_path, "r") as f:
            css = f.read()
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.error(f"CSS file not found: {file_path}")

def render_metric_card(label, value, delta=None, color=None):
    """
    Render a custom metric card using HTML/CSS.
    """
    color_style = f"color: {color};" if color else ""
    delta_html = f"<div style='font-size: 0.8rem; color: {color if color else '#00F2C2'};'>{delta}</div>" if delta else ""
    
    html = textwrap.dedent(f"""
    <div class="metric-container">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="{color_style}">{value}</div>
        {delta_html}
    </div>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)

def render_section_header(icon_name, title, color="#00F2C2"):
    """Render a styled section header with an SVG icon."""
    icon = get_svg_icon(icon_name, color, 28)
    html = textwrap.dedent(f"""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 1rem;">
            {icon}
            <h3 style="margin: 0; font-size: 1.5rem; color: #fff;">{title}</h3>
        </div>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)

def render_header():
    """Render the main application header."""
    dna_icon = get_svg_icon("dna", "#00F2C2", 40)
    html = textwrap.dedent(f"""
        <div style="text-align: center; margin-bottom: 2rem;">
            <div style="display: flex; justify-content: center; align-items: center; gap: 1rem; margin-bottom: 0.5rem;">
                {dna_icon}
                <h1 style="margin: 0; background: linear-gradient(90deg, #fff, #A0A0B0); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">DrugRepur AI</h1>
            </div>
            <p style="color: #A0A0B0; font-size: 1.1rem;">
                Advanced Knowledge Graph Embedding System for Drug Discovery
            </p>
        </div>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)

def render_login_styles():
    """Render specific styles for the login page."""
    html = textwrap.dedent("""
        <style>
            /* Login Page Specific Styles */
            .stApp {
                background: radial-gradient(circle at 50% 50%, #1e1e2e 0%, #0F1116 100%);
                background-image: 
                    radial-gradient(circle at 15% 50%, rgba(0, 242, 194, 0.05) 0%, transparent 25%),
                    radial-gradient(circle at 85% 30%, rgba(123, 97, 255, 0.05) 0%, transparent 25%);
            }
            
            /* Center the login container */
            [data-testid="stForm"] {
                background: rgba(30, 30, 46, 0.8);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 20px;
                padding: 2rem;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5);
                max-width: 400px;
                margin: 0 auto;
            }
            
            /* Input fields */
            .stTextInput input {
                background: rgba(255, 255, 255, 0.05) !important;
                border: 1px solid rgba(255, 255, 255, 0.1) !important;
                color: white !important;
                border-radius: 8px !important;
            }
            
            .stTextInput input:focus {
                border-color: #00F2C2 !important;
                box-shadow: 0 0 10px rgba(0, 242, 194, 0.2) !important;
            }

            /* Force label color for inputs in login form */
            .stTextInput label p {
                color: #E0E0E0 !important;
                font-size: 0.9rem;
            }
            .stTextInput label {
                color: #E0E0E0 !important;
            }
            
            /* Tabs in login */
            .stTabs [data-baseweb="tab-list"] {
                justify-content: center;
                margin-bottom: 2rem;
            }
            
            /* Headers */
            h1 {
                text-align: center;
                font-weight: 800;
                letter-spacing: -1px;
                margin-bottom: 0.5rem;
                font-size: 2.5rem;
            }
            
            /* Hide sidebar on login if possible (or style it away) */
            /* Hide sidebar on login if possible (or style it away) */
            section[data-testid="stSidebar"], [data-testid="stSidebar"] {
                display: none !important;
                width: 0px !important;
                visibility: hidden !important;
            }
            
            /* Custom Login Animation */
            @keyframes float {
                0% { transform: translateY(0px); }
                50% { transform: translateY(-10px); }
                100% { transform: translateY(0px); }
            }
            
            .login-logo {
                animation: float 6s ease-in-out infinite;
                display: block;
                margin: 0 auto 1rem auto;
                font-size: 4rem;
                text-align: center;
            }
        </style>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)

def render_result_styles():
    """Render CSS for result cards and tabs."""
    st.markdown(textwrap.dedent("""
        <style>
            /* Result Card Container */
            .result-card {
                background: rgba(30, 30, 46, 0.6);
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 16px;
                padding: 1.5rem;
                margin-bottom: 1.5rem;
                transition: transform 0.2s, box-shadow 0.2s;
            }
            .result-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
                border-color: rgba(0, 242, 194, 0.2);
            }
            
            /* Custom Tab Styling within Results */
            .stTabs [data-baseweb="tab-list"] {
                background: transparent;
                margin-bottom: 1rem;
            }
            .stTabs [data-baseweb="tab"] {
                color: #A0A0B0;
                border-bottom: 2px solid transparent;
            }
            .stTabs [aria-selected="true"] {
                color: #00F2C2 !important;
                border-bottom-color: #00F2C2 !important;
            }
            
            /* Confidence Badge */
            .confidence-badge-high {
                background: rgba(0, 242, 194, 0.1);
                color: #00F2C2;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 0.8rem;
                font-weight: 600;
                border: 1px solid rgba(0, 242, 194, 0.2);
            }
             .confidence-badge-med {
                background: rgba(255, 165, 0, 0.1);
                color: orange;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 0.8rem;
                font-weight: 600;
                border: 1px solid rgba(255, 165, 0, 0.2);
            }
        </style>
    """), unsafe_allow_html=True)

def render_result_card_header(disease_name, confidence_score, ranking):
    """Render a premium header for a result card."""
    # Determine badge color/text
    if confidence_score >= 0.8:
        badge_class = "confidence-badge-high"
        badge_text = "HIGH CONFIDENCE"
    elif confidence_score >= 0.5:
        badge_class = "confidence-badge-med"
        badge_text = "MEDIUM CONFIDENCE"
    else:
        badge_class = "confidence-badge-med" # Reusing for low for now or add low
        badge_text = "LOW CONFIDENCE"
    
    html = textwrap.dedent(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <div>
                <div style="font-size: 0.8rem; color: #6c757d; text-transform: uppercase; letter-spacing: 1px;">Rank #{ranking}</div>
                <h3 style="margin: 0; font-size: 1.4rem; color: #fff;">{disease_name}</h3>
            </div>
            <div style="text-align: right;">
                <span class="{badge_class}">{badge_text}</span>
                <div style="font-size: 1.5rem; font-weight: 700; color: #fff; margin-top: 0.25rem;">
                    {confidence_score:.1%}
                </div>
            </div>
        </div>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)

def render_sidebar_header(user):
    """Render a premium sidebar header/profile card."""
    user_icon = get_svg_icon("user", "#00F2C2", 48)
    html = textwrap.dedent(f"""
        <div style="
            background: linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.01) 100%);
            border-radius: 12px;
            padding: 1.5rem;
            border: 1px solid rgba(255,255,255,0.05);
            margin-bottom: 2rem;
            text-align: center;
        ">
            <div style="margin-bottom: 0.5rem; display: inline-block;">{user_icon}</div>
            <div style="font-weight: 600; color: #fff; margin-bottom: 0.2rem;">{user.username}</div>
            <div style="font-size: 0.8rem; color: #00F2C2;">Research Scientist</div>
        </div>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)

def render_welcome_screen():
    """Render a premium welcome screen with Hero section."""
    icon_ai = get_svg_icon("dna", "#00F2C2", 40)
    icon_graph = get_svg_icon("graph", "#7B61FF", 40)
    icon_labs = get_svg_icon("labs", "#FF9F43", 40)
    
    html = textwrap.dedent(f"""
        <div style="padding: 2rem 0; text-align: center;">
            <h1 style="font-size: 3.5rem; margin-bottom: 1rem; background: linear-gradient(90deg, #fff, #A0A0B0); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                DrugRepur AI
            </h1>
            <p style="font-size: 1.2rem; color: #A0A0B0; max-width: 600px; margin: 0 auto 3rem auto;">
                Accelerating drug discovery through advanced Knowledge Graph Embeddings and AI-driven predictions.
            </p>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-bottom: 3rem;">
                <div style="background: rgba(255,255,255,0.03); padding: 1.5rem; border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); transition: transform 0.2s;">
                    <div style="margin-bottom: 1rem;">{icon_ai}</div>
                    <h3 style="color: #fff; margin-bottom: 0.5rem;">AI Prediction</h3>
                    <p style="color: #888; font-size: 0.9rem;">Identify novel disease candidates using RotatE embeddings.</p>
                </div>
                <div style="background: rgba(255,255,255,0.03); padding: 1.5rem; border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); transition: transform 0.2s;">
                    <div style="margin-bottom: 1rem;">{icon_graph}</div>
                    <h3 style="color: #fff; margin-bottom: 0.5rem;">Graph Analytics</h3>
                    <p style="color: #888; font-size: 0.9rem;">Visualize complex drug-disease relationships interactively.</p>
                </div>
                <div style="background: rgba(255,255,255,0.03); padding: 1.5rem; border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); transition: transform 0.2s;">
                    <div style="margin-bottom: 1rem;">{icon_labs}</div>
                    <h3 style="color: #fff; margin-bottom: 0.5rem;">Clinical Evidence</h3>
                    <p style="color: #888; font-size: 0.9rem;">Integrated with ClinicalTrials.gov and PubMed data.</p>
                </div>
            </div>
        </div>
    """)
    html = re.sub(r'\s+', ' ', html).strip()
    st.markdown(html, unsafe_allow_html=True)
