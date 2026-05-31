"""
MedAssist AI — Premium Dark Medical UI Theme
Fully redesigned for dark mode with glassmorphism, gradients, and animations.
"""


def get_css() -> str:
    """Return the complete CSS theme for the application."""
    return """
    <style>
    /* ═══════════════════════════════════════════════════════
       DESIGN TOKENS
       ═══════════════════════════════════════════════════════ */
    :root {
        --bg-primary: #0B1120;
        --bg-secondary: #131B2E;
        --bg-card: rgba(19, 27, 46, 0.8);
        --bg-glass: rgba(19, 27, 46, 0.6);
        --text-primary: #E2E8F0;
        --text-secondary: #94A3B8;
        --text-muted: #64748B;
        --accent-teal: #00D4AA;
        --accent-cyan: #06B6D4;
        --accent-blue: #3B82F6;
        --accent-purple: #8B5CF6;
        --accent-pink: #EC4899;
        --emergency-red: #EF4444;
        --warning-amber: #F59E0B;
        --success-green: #10B981;
        --border-subtle: rgba(148, 163, 184, 0.1);
        --border-glass: rgba(0, 212, 170, 0.15);
        --shadow-glow: 0 0 30px rgba(0, 212, 170, 0.1);
        --radius-lg: 16px;
        --radius-md: 12px;
        --radius-sm: 8px;
    }

    /* ═══════════════════════════════════════════════════════
       GLOBAL STYLES
       ═══════════════════════════════════════════════════════ */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* Hide default Streamlit branding */
    #MainMenu, footer, header {
        visibility: hidden !important;
    }

    /* ═══════════════════════════════════════════════════════
       APP HEADER
       ═══════════════════════════════════════════════════════ */
    .app-header {
        background: linear-gradient(135deg, rgba(0, 212, 170, 0.15), rgba(6, 182, 212, 0.1), rgba(139, 92, 246, 0.08));
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-lg);
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
        text-align: center;
        backdrop-filter: blur(20px);
        box-shadow: var(--shadow-glow);
        position: relative;
        overflow: hidden;
    }

    .app-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(0, 212, 170, 0.05) 0%, transparent 50%);
        animation: headerPulse 8s ease-in-out infinite;
    }

    @keyframes headerPulse {
        0%, 100% { transform: translate(0, 0) scale(1); }
        50% { transform: translate(-5%, -5%) scale(1.1); }
    }

    .app-header h1 {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D4AA, #06B6D4, #8B5CF6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        position: relative;
        z-index: 1;
        letter-spacing: -0.5px;
    }

    .app-header p {
        color: var(--text-secondary);
        font-size: 0.95rem;
        margin: 0.5rem 0 0;
        position: relative;
        z-index: 1;
        font-weight: 400;
    }

    /* ═══════════════════════════════════════════════════════
       DISCLAIMER BAR
       ═══════════════════════════════════════════════════════ */
    .disclaimer-bar {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.12), rgba(234, 179, 8, 0.08));
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-left: 4px solid var(--warning-amber);
        border-radius: var(--radius-md);
        color: #FCD34D;
        padding: 1rem 1.5rem;
        font-size: 0.82rem;
        line-height: 1.6;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(10px);
    }

    /* ═══════════════════════════════════════════════════════
       SIDEBAR STYLING
       ═══════════════════════════════════════════════════════ */
    .sidebar-title {
        font-size: 1.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00D4AA, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D1525 0%, #131B2E 100%) !important;
        border-right: 1px solid var(--border-glass) !important;
    }

    section[data-testid="stSidebar"] .stRadio > label {
        color: var(--text-secondary) !important;
        font-weight: 600 !important;
    }

    /* ═══════════════════════════════════════════════════════
       STAT CARD
       ═══════════════════════════════════════════════════════ */
    .stat-card {
        background: linear-gradient(135deg, rgba(0, 212, 170, 0.1), rgba(6, 182, 212, 0.05));
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-md);
        padding: 1.2rem;
        text-align: center;
        backdrop-filter: blur(10px);
    }

    .stat-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D4AA, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .stat-label {
        color: var(--text-secondary);
        font-size: 0.8rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 0.3rem;
    }

    /* ═══════════════════════════════════════════════════════
       AGENT BADGE (shows which agent responded)
       ═══════════════════════════════════════════════════════ */
    .agent-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
    }

    .agent-qa { background: rgba(59, 130, 246, 0.15); color: #60A5FA; border: 1px solid rgba(59, 130, 246, 0.3); }
    .agent-symptom { background: rgba(139, 92, 246, 0.15); color: #A78BFA; border: 1px solid rgba(139, 92, 246, 0.3); }
    .agent-drug { background: rgba(236, 72, 153, 0.15); color: #F472B6; border: 1px solid rgba(236, 72, 153, 0.3); }
    .agent-triage { background: rgba(239, 68, 68, 0.15); color: #FCA5A5; border: 1px solid rgba(239, 68, 68, 0.3); }
    .agent-greeting { background: rgba(16, 185, 129, 0.15); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.3); }

    /* ═══════════════════════════════════════════════════════
       SEVERITY BADGES
       ═══════════════════════════════════════════════════════ */
    .severity-badge {
        display: inline-block;
        padding: 0.35rem 1rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 0.5rem;
    }

    .severity-low { background: rgba(16, 185, 129, 0.15); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.3); }
    .severity-moderate { background: rgba(245, 158, 11, 0.15); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.3); }
    .severity-high { background: rgba(249, 115, 22, 0.15); color: #FB923C; border: 1px solid rgba(249, 115, 22, 0.3); }
    .severity-emergency { background: rgba(239, 68, 68, 0.15); color: #FCA5A5; border: 1px solid rgba(239, 68, 68, 0.3); animation: emergencyPulse 2s ease-in-out infinite; }

    @keyframes emergencyPulse {
        0%, 100% { box-shadow: 0 0 5px rgba(239, 68, 68, 0.2); }
        50% { box-shadow: 0 0 20px rgba(239, 68, 68, 0.4); }
    }

    /* ═══════════════════════════════════════════════════════
       EMERGENCY BANNER
       ═══════════════════════════════════════════════════════ */
    .emergency-banner {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(220, 38, 38, 0.12));
        border: 2px solid rgba(239, 68, 68, 0.5);
        border-radius: var(--radius-md);
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
        animation: emergencyPulse 2s ease-in-out infinite;
    }

    .emergency-banner h3 {
        color: #FCA5A5;
        margin: 0 0 0.3rem;
        font-size: 1.1rem;
    }

    .emergency-banner p {
        color: #FECACA;
        margin: 0;
        font-size: 0.9rem;
    }

    /* ═══════════════════════════════════════════════════════
       CHAT MESSAGES
       ═══════════════════════════════════════════════════════ */
    .stChatMessage {
        background: var(--bg-glass) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--radius-md) !important;
        backdrop-filter: blur(10px) !important;
        margin-bottom: 0.5rem !important;
    }

    /* Chat input glow */
    .stChatInput {
        border-color: var(--border-glass) !important;
    }

    .stChatInput > div {
        border-radius: var(--radius-md) !important;
        border: 1px solid var(--border-glass) !important;
        background: var(--bg-card) !important;
    }

    .stChatInput > div:focus-within {
        border-color: var(--accent-teal) !important;
        box-shadow: 0 0 15px rgba(0, 212, 170, 0.15) !important;
    }

    /* ═══════════════════════════════════════════════════════
       FORM STYLING
       ═══════════════════════════════════════════════════════ */
    .stForm {
        background: var(--bg-glass) !important;
        border: 1px solid var(--border-glass) !important;
        border-radius: var(--radius-lg) !important;
        padding: 1.5rem !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #00D4AA, #06B6D4) !important;
        color: #0B1120 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: var(--radius-sm) !important;
        padding: 0.6rem 1.5rem !important;
        letter-spacing: 0.3px !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 212, 170, 0.3) !important;
    }

    /* Form submit buttons */
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #00D4AA, #06B6D4) !important;
        color: #0B1120 !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        border: none !important;
        border-radius: var(--radius-sm) !important;
        padding: 0.7rem 2rem !important;
        transition: all 0.3s ease !important;
    }

    .stFormSubmitButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 212, 170, 0.3) !important;
    }

    /* ═══════════════════════════════════════════════════════
       INPUTS
       ═══════════════════════════════════════════════════════ */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background: rgba(11, 17, 32, 0.6) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--radius-sm) !important;
        color: var(--text-primary) !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--accent-teal) !important;
        box-shadow: 0 0 10px rgba(0, 212, 170, 0.1) !important;
    }

    /* ═══════════════════════════════════════════════════════
       SLIDER
       ═══════════════════════════════════════════════════════ */
    .stSlider > div > div > div > div {
        background: var(--accent-teal) !important;
    }

    /* ═══════════════════════════════════════════════════════
       EXPANDERS (Citations)
       ═══════════════════════════════════════════════════════ */
    .streamlit-expanderHeader {
        background: var(--bg-glass) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--radius-sm) !important;
        color: var(--text-secondary) !important;
        font-weight: 500 !important;
    }

    /* ═══════════════════════════════════════════════════════
       METRIC CARDS ROW
       ═══════════════════════════════════════════════════════ */
    .metrics-row {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.8rem;
        margin-bottom: 1.5rem;
    }

    .metric-card {
        background: var(--bg-glass);
        border: 1px solid var(--border-glass);
        border-radius: var(--radius-md);
        padding: 1rem;
        text-align: center;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: var(--shadow-glow);
    }

    .metric-icon { font-size: 1.5rem; margin-bottom: 0.3rem; }
    .metric-value { font-size: 1.3rem; font-weight: 700; color: var(--accent-teal); }
    .metric-label { font-size: 0.7rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }

    /* ═══════════════════════════════════════════════════════
       FILE UPLOADER
       ═══════════════════════════════════════════════════════ */
    .stFileUploader {
        border: 2px dashed var(--border-glass) !important;
        border-radius: var(--radius-md) !important;
        background: rgba(0, 212, 170, 0.03) !important;
    }

    /* ═══════════════════════════════════════════════════════
       SCROLLBAR
       ═══════════════════════════════════════════════════════ */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-primary); }
    ::-webkit-scrollbar-thumb { background: var(--border-glass); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--accent-teal); }

    /* ═══════════════════════════════════════════════════════
       DIVIDERS
       ═══════════════════════════════════════════════════════ */
    hr {
        border-color: var(--border-subtle) !important;
    }

    /* ═══════════════════════════════════════════════════════
       SPINNER
       ═══════════════════════════════════════════════════════ */
    .stSpinner > div > div {
        border-top-color: var(--accent-teal) !important;
    }

    /* ═══════════════════════════════════════════════════════
       FOOTER
       ═══════════════════════════════════════════════════════ */
    .app-footer {
        text-align: center;
        padding: 1.5rem 0;
        margin-top: 2rem;
        border-top: 1px solid var(--border-subtle);
        color: var(--text-muted);
        font-size: 0.75rem;
    }

    .app-footer a {
        color: var(--accent-teal);
        text-decoration: none;
    }

    </style>
    """
