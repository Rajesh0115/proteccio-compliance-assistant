import streamlit as st
from document_parser import extract_text
from detector import scan_document, get_summary_stats
from risk_classifier import classify_risk, get_risk_color, get_risk_emoji
from ai_engine import generate_compliance_summary, ask_question, is_configured
from utils import mask_sensitive_value, generate_report_text

st.set_page_config(
    page_title="Proteccio — Sensitive Data Shield",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');


    :root {
        --bg-primary: #0a0a0f;
        --bg-secondary: #12121a;
        --bg-card: rgba(20, 20, 35, 0.7);
        --bg-glass: rgba(255, 255, 255, 0.03);
        --border-glass: rgba(255, 255, 255, 0.06);
        --text-primary: #e8e8f0;
        --text-secondary: #8888a0;
        --text-muted: #555570;
        --accent-blue: #4f7df5;
        --accent-purple: #8b5cf6;
        --accent-cyan: #06d6a0;
        --accent-red: #ef4444;
        --accent-orange: #f59e0b;
        --accent-green: #10b981;
        --glow-blue: rgba(79, 125, 245, 0.15);
        --glow-purple: rgba(139, 92, 246, 0.15);
        --glow-red: rgba(239, 68, 68, 0.2);
        --glow-green: rgba(16, 185, 129, 0.15);
    }
    .stApp {
        background: var(--bg-primary) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }


    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }


    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-primary); }
    ::-webkit-scrollbar-thumb {
        background: rgba(139, 92, 246, 0.3);
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover { background: rgba(139, 92, 246, 0.5); }

    .hero-container {
        position: relative;
        padding: 2.5rem 2rem;
        margin: -1rem -1rem 2rem -1rem;
        background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 25%, #0a1a2e 50%, #0a0a1a 100%);
        border-bottom: 1px solid var(--border-glass);
        overflow: hidden;
    }
    .hero-container::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle at 20% 50%, rgba(79, 125, 245, 0.08) 0%, transparent 50%),
                    radial-gradient(circle at 80% 50%, rgba(139, 92, 246, 0.08) 0%, transparent 50%),
                    radial-gradient(circle at 50% 20%, rgba(6, 214, 160, 0.05) 0%, transparent 50%);
        animation: aurora 15s ease-in-out infinite;
    }
    @keyframes aurora {
        0%, 100% { transform: translate(0, 0) rotate(0deg); }
        33% { transform: translate(-5%, 5%) rotate(1deg); }
        66% { transform: translate(5%, -3%) rotate(-1deg); }
    }
    .hero-title {
        position: relative;
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #e8e8f0 0%, #8b5cf6 40%, #4f7df5 60%, #06d6a0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
        animation: titleGlow 3s ease-in-out infinite alternate;
    }
    @keyframes titleGlow {
        0% { filter: brightness(1); }
        100% { filter: brightness(1.15); }
    }
    .hero-subtitle {
        position: relative;
        font-size: 1rem;
        color: var(--text-secondary);
        font-weight: 400;
        letter-spacing: 0.01em;
    }
    .hero-badge {
        position: relative;
        display: inline-block;
        margin-top: 1rem;
        padding: 0.35rem 0.9rem;
        background: rgba(139, 92, 246, 0.1);
        border: 1px solid rgba(139, 92, 246, 0.2);
        border-radius: 20px;
        font-size: 0.75rem;
        color: var(--accent-purple);
        font-weight: 500;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    .glass-card {
        background: var(--bg-card);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 1.5rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .glass-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    }
    .glass-card:hover {
        border-color: rgba(139, 92, 246, 0.2);
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.1);
    }

    .metric-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin-bottom: 2rem;
    }
    .metric-box {
        background: var(--bg-card);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 1.5rem 1rem;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .metric-box::after {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 16px;
        opacity: 0;
        transition: opacity 0.4s;
    }
    .metric-box:hover {
        transform: translateY(-4px);
    }
    .metric-box:hover::after {
        opacity: 1;
    }
    .metric-box.blue::after { box-shadow: inset 0 0 30px var(--glow-blue); }
    .metric-box.purple::after { box-shadow: inset 0 0 30px var(--glow-purple); }
    .metric-box.red::after { box-shadow: inset 0 0 30px var(--glow-red); }
    .metric-box.green::after { box-shadow: inset 0 0 30px var(--glow-green); }

    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        margin-bottom: 0.3rem;
        position: relative;
        z-index: 1;
    }
    .metric-value.blue { color: var(--accent-blue); }
    .metric-value.purple { color: var(--accent-purple); }
    .metric-value.red { color: var(--accent-red); }
    .metric-value.orange { color: var(--accent-orange); }
    .metric-value.green { color: var(--accent-green); }
    .metric-value.cyan { color: var(--accent-cyan); }

    .metric-label {
        font-size: 0.78rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 500;
        position: relative;
        z-index: 1;
    }


    .risk-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 1.2rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.85rem;
        letter-spacing: 0.03em;
        position: relative;
        overflow: hidden;
    }
    .risk-pill.high {
        background: rgba(239, 68, 68, 0.12);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.25);
        animation: pulseRed 2s ease-in-out infinite;
    }
    .risk-pill.medium {
        background: rgba(245, 158, 11, 0.12);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.25);
        animation: pulseOrange 2.5s ease-in-out infinite;
    }
    .risk-pill.low {
        background: rgba(16, 185, 129, 0.12);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.25);
    }
    @keyframes pulseRed {
        0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.3); }
        50% { box-shadow: 0 0 20px 4px rgba(239, 68, 68, 0.15); }
    }
    @keyframes pulseOrange {
        0%, 100% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.3); }
        50% { box-shadow: 0 0 20px 4px rgba(245, 158, 11, 0.1); }
    }

    .finding-row {
        display: flex;
        align-items: center;
        gap: 0.8rem;
        padding: 0.7rem 1rem;
        margin: 0.4rem 0;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 10px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
        color: var(--text-primary);
        transition: all 0.3s ease;
        animation: slideIn 0.3s ease-out;
    }
    .finding-row:hover {
        background: rgba(255, 255, 255, 0.05);
        border-color: rgba(139, 92, 246, 0.15);
        transform: translateX(6px);
    }
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-10px); }
        to { opacity: 1; transform: translateX(0); }
    }
    .finding-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex-shrink: 0;
    }
    .finding-dot.high { background: var(--accent-red); box-shadow: 0 0 8px var(--accent-red); }
    .finding-dot.medium { background: var(--accent-orange); box-shadow: 0 0 8px var(--accent-orange); }
    .finding-dot.low { background: var(--accent-green); box-shadow: 0 0 8px var(--accent-green); }

    .finding-context {
        font-size: 0.75rem;
        color: var(--text-muted);
        font-style: italic;
        margin-left: auto;
    }


    .category-header {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.9rem 1.2rem;
        margin: 1rem 0 0.5rem 0;
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.06), rgba(79, 125, 245, 0.04));
        border: 1px solid rgba(139, 92, 246, 0.1);
        border-radius: 12px;
        cursor: default;
    }
    .category-name {
        font-size: 0.9rem;
        font-weight: 600;
        color: var(--text-primary);
    }
    .category-count {
        margin-left: auto;
        padding: 0.2rem 0.6rem;
        background: rgba(139, 92, 246, 0.15);
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        color: var(--accent-purple);
        font-family: 'JetBrains Mono', monospace;
    }

    .score-bar-container {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 10px;
        height: 10px;
        overflow: hidden;
        margin: 0.8rem 0;
    }
    .score-bar-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 1.5s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
    }
    .score-bar-fill::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        animation: shimmer 2s infinite;
    }
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }


    .features-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1.2rem;
        margin: 2rem 0;
    }
    .feature-card {
        background: var(--bg-card);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 1.8rem 1.5rem;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: default;
    }
    .feature-card:hover {
        border-color: rgba(139, 92, 246, 0.25);
        transform: translateY(-6px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
    }
    .feature-icon {
        font-size: 2rem;
        margin-bottom: 1rem;
        display: block;
    }
    .feature-title {
        font-size: 1rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    .feature-desc {
        font-size: 0.82rem;
        color: var(--text-secondary);
        line-height: 1.6;
    }


    .detect-list {
        display: flex;
        flex-wrap: wrap;
        gap: 0.6rem;
        margin: 1.5rem 0;
    }
    .detect-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.45rem 0.9rem;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 8px;
        font-size: 0.8rem;
        color: var(--text-secondary);
        transition: all 0.3s;
    }
    .detect-chip:hover {
        background: rgba(139, 92, 246, 0.08);
        border-color: rgba(139, 92, 246, 0.2);
        color: var(--text-primary);
        transform: scale(1.05);
    }

    .chat-container {
        background: var(--bg-card);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 1.5rem;
        margin-top: 1rem;
    }
    .chat-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: rgba(255,255,255,0.02);
        border-radius: 12px;
        padding: 0.3rem;
        border: 1px solid var(--border-glass);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.5rem 1.2rem;
        font-weight: 500;
        color: var(--text-secondary) !important;
        font-size: 0.85rem;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(139, 92, 246, 0.15) !important;
        color: var(--accent-purple) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background: var(--accent-purple) !important;
    }
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }

    .stFileUploader > div {
        border-radius: 16px !important;
        border: 2px dashed rgba(139, 92, 246, 0.2) !important;
        background: rgba(139, 92, 246, 0.03) !important;
        transition: all 0.3s !important;
    }
    .stFileUploader > div:hover {
        border-color: rgba(139, 92, 246, 0.4) !important;
        background: rgba(139, 92, 246, 0.06) !important;
    }


    .stChatInput {
        background: transparent !important;
    }
    .stChatInput > div {
        background: rgba(139, 92, 246, 0.08) !important;
        border: 2px solid rgba(139, 92, 246, 0.3) !important;
        border-radius: 14px !important;
        padding: 0.2rem !important;
        transition: all 0.3s ease !important;
    }
    .stChatInput > div:focus-within {
        border-color: var(--accent-purple) !important;
        box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.15), 0 4px 20px rgba(139, 92, 246, 0.1) !important;
        background: rgba(139, 92, 246, 0.12) !important;
    }
    .stChatInput textarea {
        background: transparent !important;
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.9rem !important;
        caret-color: var(--accent-purple) !important;
    }
    .stChatInput textarea::placeholder {
        color: rgba(200, 200, 230, 0.5) !important;
    }
    .stChatInput button {
        background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue)) !important;
        border: none !important;
        border-radius: 10px !important;
    }
    .stChatInput button svg {
        fill: white !important;
    }


    .stTextInput input {
        background: rgba(139, 92, 246, 0.08) !important;
        border: 2px solid rgba(139, 92, 246, 0.25) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stTextInput input::placeholder {
        color: rgba(200, 200, 230, 0.5) !important;
    }
    .stTextInput input:focus {
        border-color: var(--accent-purple) !important;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.15) !important;
    }

   
    .stDownloadButton button, .stButton button {
        background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue)) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stDownloadButton button:hover, .stButton button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(139, 92, 246, 0.3) !important;
    }


    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.02) !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
    }

  
    .stMarkdown, .stMarkdown p, .stMarkdown li {
        color: var(--text-primary) !important;
    }
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--text-primary) !important;
    }


    hr {
        border-color: var(--border-glass) !important;
    }

    .particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }
    .particle {
        position: absolute;
        width: 3px;
        height: 3px;
        background: rgba(139, 92, 246, 0.15);
        border-radius: 50%;
        animation: float linear infinite;
    }
    .particle:nth-child(1) { left: 10%; animation-duration: 20s; animation-delay: 0s; }
    .particle:nth-child(2) { left: 25%; animation-duration: 25s; animation-delay: 3s; }
    .particle:nth-child(3) { left: 45%; animation-duration: 18s; animation-delay: 1s; }
    .particle:nth-child(4) { left: 65%; animation-duration: 22s; animation-delay: 5s; }
    .particle:nth-child(5) { left: 80%; animation-duration: 28s; animation-delay: 2s; }
    .particle:nth-child(6) { left: 90%; animation-duration: 15s; animation-delay: 4s; }
    @keyframes float {
        0% { transform: translateY(100vh) scale(0); opacity: 0; }
        10% { opacity: 1; }
        90% { opacity: 1; }
        100% { transform: translateY(-10vh) scale(1); opacity: 0; }
    }


    .cursor-glow {
        position: fixed;
        width: 300px;
        height: 300px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(139, 92, 246, 0.04) 0%, transparent 70%);
        pointer-events: none;
        z-index: 9999;
        transform: translate(-50%, -50%);
        transition: opacity 0.3s;
    }


    @media (max-width: 768px) {
        .metric-grid { grid-template-columns: repeat(2, 1fr); }
        .features-grid { grid-template-columns: 1fr; }
        .hero-title { font-size: 1.6rem; }
    }
</style>

<!-- Floating particles -->
<div class="particles">
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
    <div class="particle"></div>
</div>

<!-- Cursor glow effect -->
<div class="cursor-glow" id="cursorGlow"></div>
<script>
    document.addEventListener('mousemove', (e) => {
        const glow = document.getElementById('cursorGlow');
        if (glow) {
            glow.style.left = e.clientX + 'px';
            glow.style.top = e.clientY + 'px';
        }
    });
</script>
""", unsafe_allow_html=True)



if "doc_text" not in st.session_state:
    st.session_state.doc_text = None
if "findings" not in st.session_state:
    st.session_state.findings = None
if "risk_info" not in st.session_state:
    st.session_state.risk_info = None
if "summary" not in st.session_state:
    st.session_state.summary = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []



st.markdown("""
<div class="hero-container">
    <div class="hero-title">🛡️ Sensitive Data Detection & Compliance Assistant</div>
    <div class="hero-subtitle">
        Upload documents. Detect threats. Get AI-powered compliance insights — instantly.
    </div>
    <div class="hero-badge">✦ Powered by AI &nbsp;·&nbsp; Proteccio Data</div>
</div>
""", unsafe_allow_html=True)



uploaded_file = st.file_uploader(
    "Drop your document here",
    type=["pdf", "txt", "csv"],
    help="Supported: PDF, TXT, CSV — up to 200MB",
    label_visibility="collapsed",
)


if uploaded_file is None:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0; color: var(--text-muted); font-size: 0.85rem;">
        ↑ &nbsp; Drag & drop a <strong>PDF</strong>, <strong>TXT</strong>, or <strong>CSV</strong> file to begin scanning
    </div>
    """, unsafe_allow_html=True)



if uploaded_file is not None:
   
    try:
        with st.spinner(""):
            raw_text = extract_text(uploaded_file)
            st.session_state.doc_text = raw_text
    except Exception as e:
        st.error(f"❌ Could not read file: {e}")
        st.stop()

    if not raw_text.strip():
        st.warning("⚠️ Document appears empty or unreadable.")
        st.stop()

  
    with st.spinner(""):
        findings = scan_document(raw_text)
        st.session_state.findings = findings
        stats = get_summary_stats(findings)
        risk_info = classify_risk(findings)
        st.session_state.risk_info = risk_info


    risk_level = risk_info["overall_risk"]
    risk_color_class = risk_level.lower()
    risk_val_class = {"High": "red", "Medium": "orange", "Low": "green"}.get(risk_level, "blue")

    st.markdown(f"""
    <div class="metric-grid">
        <div class="metric-box blue">
            <div class="metric-value blue">{stats.get('_total', 0)}</div>
            <div class="metric-label">Items Detected</div>
        </div>
        <div class="metric-box {'red' if risk_level == 'High' else 'purple'}">
            <div class="metric-value {risk_val_class}">{get_risk_emoji(risk_level)} {risk_level}</div>
            <div class="metric-label">Risk Level</div>
        </div>
        <div class="metric-box purple">
            <div class="metric-value purple">{risk_info['risk_score']}</div>
            <div class="metric-label">Risk Score</div>
        </div>
        <div class="metric-box green">
            <div class="metric-value cyan">{len(findings)}</div>
            <div class="metric-label">Categories</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([
        "🔍 Detection Results",
        "⚠️ Risk Report",
        "🤖 AI Summary",
        "💬 Ask Questions",
    ])

    with tab1:
        if not findings:
            st.markdown("""
            <div class="glass-card" style="text-align:center; padding: 3rem;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">✅</div>
                <div style="font-size: 1.2rem; font-weight: 600; color: var(--accent-green);">
                    Document is Clean
                </div>
                <div style="color: var(--text-secondary); margin-top: 0.5rem;">
                    No sensitive data detected. This document appears safe.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for category, items in findings.items():
                risk_level_cat = risk_info["category_risks"].get(category, "Low")
                dot_class = risk_level_cat.lower()

                st.markdown(f"""
                <div class="category-header">
                    <span class="finding-dot {dot_class}"></span>
                    <span class="category-name">{category}</span>
                    <span class="category-count">{len(items)}</span>
                </div>
                """, unsafe_allow_html=True)

                display_items = items[:20]
                for item in display_items:
                    masked = mask_sensitive_value(item["match"], category)
                    context = item.get("context", "")
                    context_html = f'<span class="finding-context">{context}</span>' if context else ""

                    st.markdown(f"""
                    <div class="finding-row">
                        <span class="finding-dot {dot_class}"></span>
                        <span>{masked}</span>
                        {context_html}
                    </div>
                    """, unsafe_allow_html=True)

                if len(items) > 20:
                    st.markdown(f"""
                    <div style="color: var(--text-muted); font-size: 0.8rem; padding: 0.5rem 1rem; font-style: italic;">
                        ... and {len(items) - 20} more items
                    </div>
                    """, unsafe_allow_html=True)

    with tab2:
        risk_level = risk_info["overall_risk"]
        pill_class = risk_level.lower()

        st.markdown(f"""
        <div class="glass-card">
            <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
                <span class="risk-pill {pill_class}">
                    {get_risk_emoji(risk_level)} &nbsp; {risk_level} Risk
                </span>
                <span style="color: var(--text-secondary); font-size: 0.85rem;">
                    Score: {risk_info['risk_score']} / 100
                </span>
            </div>
            <div style="color: var(--text-primary); font-size: 0.9rem; line-height: 1.7;">
                {risk_info['reason']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        bar_color = {"High": "var(--accent-red)", "Medium": "var(--accent-orange)", "Low": "var(--accent-green)"}.get(risk_level, "var(--accent-blue)")
        st.markdown(f"""
        <div style="margin: 1.5rem 0;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.4rem;">
                <span style="color: var(--text-secondary); font-size: 0.8rem; font-weight: 500;">RISK SCORE</span>
                <span style="color: var(--text-primary); font-size: 0.8rem; font-family: 'JetBrains Mono', monospace; font-weight: 600;">
                    {risk_info['risk_score']}%
                </span>
            </div>
            <div class="score-bar-container">
                <div class="score-bar-fill" style="width: {risk_info['risk_score']}%; background: linear-gradient(90deg, {bar_color}, {bar_color}aa);"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
 
        if risk_info["category_risks"]:
            st.markdown("""
            <div style="margin-top: 1.5rem; margin-bottom: 0.8rem; color: var(--text-secondary); font-size: 0.8rem;
                        font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em;">
                Category Breakdown
            </div>
            """, unsafe_allow_html=True)

            for category, level in risk_info["category_risks"].items():
                count = len(findings.get(category, []))
                pill_cls = level.lower()
                st.markdown(f"""
                <div style="display: flex; align-items: center; padding: 0.6rem 0; border-bottom: 1px solid var(--border-glass);">
                    <span style="color: var(--text-primary); font-size: 0.88rem; flex: 1;">{category}</span>
                    <span class="risk-pill {pill_cls}" style="padding: 0.25rem 0.7rem; font-size: 0.75rem; margin-right: 1rem;">
                        {level}
                    </span>
                    <span style="color: var(--text-muted); font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; min-width: 3rem; text-align: right;">
                        {count}
                    </span>
                </div>
                """, unsafe_allow_html=True)

    with tab3:
        if st.session_state.summary is None:
            with st.spinner("🤖 Generating AI compliance report..."):
                summary = generate_compliance_summary(raw_text, findings, risk_info)
                st.session_state.summary = summary

        st.markdown(f"""
        <div class="glass-card">
            <div style="color: var(--text-primary); line-height: 1.8; font-size: 0.9rem;">
        """, unsafe_allow_html=True)

        st.markdown(st.session_state.summary)

        st.markdown("</div></div>", unsafe_allow_html=True)

    with tab4:
        if not is_configured():
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 2rem;">
                <div style="font-size: 2rem; margin-bottom: 0.8rem;">🔑</div>
                <div style="color: var(--accent-orange); font-weight: 600; margin-bottom: 0.5rem;">
                    API Key Required
                </div>
                <div style="color: var(--text-secondary); font-size: 0.85rem;">
                    Add your Gemini API key to <code>.env</code> file to enable Q&A.<br>
                    See <code>.env.example</code> for the format.
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="chat-title">💬 Ask anything about your document</div>
        """, unsafe_allow_html=True)


        for item in st.session_state.chat_history:
            with st.chat_message("user"):
                st.write(item["question"])
            with st.chat_message("assistant"):
                st.write(item["answer"])


        user_q = st.chat_input(
            "e.g., How many email addresses are in the document?",
            key="qa_input"
        )

        if user_q:
            with st.chat_message("user"):
                st.write(user_q)

            with st.chat_message("assistant"):
                with st.spinner("Analyzing..."):
                    answer = ask_question(
                        user_q,
                        st.session_state.doc_text or "",
                        st.session_state.findings or {}
                    )
                st.write(answer)

            st.session_state.chat_history.append({
                "question": user_q,
                "answer": answer,
            })


    st.markdown("<br>", unsafe_allow_html=True)

    report_text = generate_report_text(
        findings, risk_info,
        st.session_state.summary or "Summary not yet generated."
    )

    col_dl, col_spacer = st.columns([1, 3])
    with col_dl:
        st.download_button(
            label="📥 Download Report",
            data=report_text,
            file_name="compliance_report.txt",
            mime="text/plain",
        )


else:
    st.markdown("""
    <div class="features-grid">
        <div class="feature-card">
            <span class="feature-icon">📄</span>
            <div class="feature-title">Smart Upload</div>
            <div class="feature-desc">
                Drop any PDF, TXT, or CSV file. Our parser handles 
                encoding quirks, multi-page PDFs, and large datasets.
            </div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🔍</span>
            <div class="feature-title">Deep Detection</div>
            <div class="feature-desc">
                Identifies Aadhaar, PAN, emails, phone numbers, credit cards,
                bank details, API keys, employee IDs & more.
            </div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">⚡</span>
            <div class="feature-title">Risk Scoring</div>
            <div class="feature-desc">
                Instant risk classification — Low, Medium, or High — with
                a detailed score and category-level breakdown.
            </div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <div class="feature-title">AI Summary</div>
            <div class="feature-desc">
                Gemini-powered compliance reports with observations,
                security risks, and actionable remediation steps.
            </div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">💬</span>
            <div class="feature-title">Ask Questions</div>
            <div class="feature-desc">
                Chat with your document. Ask natural language questions
                and get precise answers about your data.
            </div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📥</span>
            <div class="feature-title">Export Reports</div>
            <div class="feature-desc">
                Download detailed compliance reports with masked values,
                risk assessments, and AI recommendations.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


    st.markdown("""
    <div style="margin-top: 1rem;">
        <div style="color: var(--text-muted); font-size: 0.75rem; font-weight: 600; text-transform: uppercase;
                    letter-spacing: 0.1em; margin-bottom: 0.8rem;">
            Detection Capabilities
        </div>
        <div class="detect-list">
            <div class="detect-chip">🆔 Aadhaar</div>
            <div class="detect-chip">🆔 PAN</div>
            <div class="detect-chip">📧 Email</div>
            <div class="detect-chip">📱 Phone</div>
            <div class="detect-chip">💳 Credit Card</div>
            <div class="detect-chip">🏦 Bank / IFSC</div>
            <div class="detect-chip">🔑 API Keys</div>
            <div class="detect-chip">🔒 Passwords</div>
            <div class="detect-chip">👤 Employee IDs</div>
            <div class="detect-chip">📋 Confidential Info</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align: center; margin-top: 3rem; padding: 1.5rem; color: var(--text-muted); font-size: 0.75rem;">
        Built for <strong style="color: var(--text-secondary);">Proteccio Data</strong> — AI Research Innovation Internship
    </div>
    """, unsafe_allow_html=True)
