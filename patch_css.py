"""Replaces the CUSTOM_CSS block in dashboard.py with a premium redesign."""
import re

with open("dashboard.py", "r", encoding="utf-8") as f:
    content = f.read()

NEW_CSS = r'''CUSTOM_CSS = """
<style>
    /* ── Google Fonts ─────────────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    /* ── Root Variables ───────────────────────────────────────── */
    :root {
        --bg-primary:   #050714;
        --bg-secondary: #0c0f24;
        --accent-blue:  #4f8ef7;
        --accent-purple:#a259ff;
        --accent-teal:  #00e5c3;
        --accent-pink:  #f472b6;
        --text-primary: #e8ecf8;
        --text-muted:   rgba(200,210,255,0.55);
    }

    /* ── Global Background ────────────────────────────────────── */
    .stApp {
        background: radial-gradient(ellipse at 20% 20%, #0d1547 0%, #050714 40%),
                    radial-gradient(ellipse at 80% 80%, #130d2e 0%, #050714 50%);
        background-color: #050714;
        font-family: 'Inter', 'Space Grotesk', sans-serif;
    }
    .block-container { padding-top: 0.5rem !important; max-width: 1400px; }

    /* ── Scrollbar ────────────────────────────────────────────── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #4f8ef7, #a259ff);
        border-radius: 3px;
    }

    /* ── Sidebar ─────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #07091a 0%, #0c1030 60%, #0f0726 100%) !important;
        border-right: 1px solid rgba(79,142,247,0.15) !important;
        box-shadow: 4px 0 24px rgba(0,0,0,0.4);
    }
    section[data-testid="stSidebar"] * { color: #c8d4f5 !important; }

    /* top shimmer bar on sidebar */
    section[data-testid="stSidebar"]::before {
        content: "";
        display: block;
        height: 3px;
        background: linear-gradient(90deg, #4f8ef7, #a259ff, #00e5c3, #f472b6);
        background-size: 300% 100%;
        animation: shimmer 3s linear infinite;
    }
    @keyframes shimmer {
        0%   { background-position: 200% 50%; }
        100% { background-position: -200% 50%; }
    }

    /* ── Animated Gradient Text ──────────────────────────────── */
    .gradient-text {
        background: linear-gradient(90deg, #4f8ef7, #a259ff, #00e5c3, #f472b6, #4f8ef7);
        background-size: 300% 100%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: shimmer 4s ease infinite;
        font-weight: 900;
        letter-spacing: -0.5px;
    }

    /* ── Glass Cards ─────────────────────────────────────────── */
    .glass-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.055) 0%, rgba(255,255,255,0.02) 100%);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 28px;
        margin-bottom: 16px;
        transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .glass-card::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(79,142,247,0.5), transparent);
    }
    .glass-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 40px rgba(79,142,247,0.15);
        border-color: rgba(79,142,247,0.2);
    }

    /* ── Metric Cards ────────────────────────────────────────── */
    .metric-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.055) 0%, rgba(255,255,255,0.02) 100%);
        border-radius: 18px;
        padding: 22px 20px;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.07);
        border-top: 2px solid #4f8ef7;
        transition: all 0.35s cubic-bezier(0.4,0,0.2,1);
        position: relative;
        overflow: hidden;
    }
    .metric-card::after {
        content: "";
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at 50% 0%, rgba(79,142,247,0.08) 0%, transparent 70%);
        pointer-events: none;
    }
    .metric-card:hover {
        transform: translateY(-4px) scale(1.01);
        box-shadow: 0 8px 32px rgba(79,142,247,0.2);
        border-top-color: #a259ff;
    }
    .metric-card .metric-value {
        font-size: 2.2rem; font-weight: 900; color: #ffffff;
        line-height: 1.05; margin-bottom: 6px;
        font-family: 'Space Grotesk', sans-serif;
        letter-spacing: -1px;
    }
    .metric-card .metric-label {
        font-size: 0.72rem; color: rgba(200,212,255,0.6);
        text-transform: uppercase; letter-spacing: 2px; font-weight: 600;
    }
    .metric-card.green  { border-top-color: #00e5c3; }
    .metric-card.green::after  { background: radial-gradient(circle at 50% 0%, rgba(0,229,195,0.08) 0%, transparent 70%); }
    .metric-card.yellow { border-top-color: #fbbf24; }
    .metric-card.yellow::after { background: radial-gradient(circle at 50% 0%, rgba(251,191,36,0.08) 0%, transparent 70%); }
    .metric-card.orange { border-top-color: #fb923c; }
    .metric-card.orange::after { background: radial-gradient(circle at 50% 0%, rgba(251,146,60,0.08) 0%, transparent 70%); }
    .metric-card.red    { border-top-color: #f472b6; }
    .metric-card.red::after    { background: radial-gradient(circle at 50% 0%, rgba(244,114,182,0.08) 0%, transparent 70%); }

    /* ── Live Pulse Dot ──────────────────────────────────────── */
    .live-dot {
        display: inline-block;
        width: 9px; height: 9px;
        background: #00e5c3;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse-dot 2s ease-in-out infinite;
        vertical-align: middle;
        box-shadow: 0 0 6px #00e5c3;
    }
    @keyframes pulse-dot {
        0%, 100% { box-shadow: 0 0 0 0 rgba(0,229,195,0.6), 0 0 6px #00e5c3; }
        50%       { box-shadow: 0 0 0 10px rgba(0,229,195,0), 0 0 6px #00e5c3; }
    }

    /* ── Buttons ─────────────────────────────────────────────── */
    .stButton > button {
        background: linear-gradient(135deg, #4f8ef7 0%, #a259ff 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 14px 32px !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        width: 100%;
        box-shadow: 0 4px 20px rgba(79,142,247,0.3);
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        box-shadow: 0 8px 35px rgba(162,89,255,0.5) !important;
        transform: translateY(-2px) !important;
        filter: brightness(1.1);
    }

    /* ── DataFrames ─────────────────────────────────────────── */
    .stDataFrame {
        border-radius: 14px !important;
        overflow: hidden !important;
        border: 1px solid rgba(255,255,255,0.07) !important;
    }
    .stDataFrame thead th {
        background: rgba(79,142,247,0.12) !important;
        color: #c8d4f5 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        letter-spacing: 0.8px !important;
        text-transform: uppercase !important;
    }
    .stDataFrame tbody tr:hover { background: rgba(79,142,247,0.06) !important; }
    .stDataFrame tbody td { color: #d8e0f5 !important; }

    /* ── Expander ────────────────────────────────────────────── */
    .streamlit-expanderHeader {
        background: rgba(79,142,247,0.06) !important;
        border: 1px solid rgba(79,142,247,0.14) !important;
        border-radius: 12px !important;
        color: #c8d4f5 !important;
        font-weight: 600 !important;
    }
    .streamlit-expanderHeader:hover { background: rgba(79,142,247,0.12) !important; }

    /* ── Tabs ────────────────────────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: rgba(255,255,255,0.03);
        padding: 6px;
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.06);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 12px !important;
        color: rgba(200,212,255,0.6) !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        padding: 10px 18px !important;
        transition: all 0.25s ease !important;
        border: none !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(79,142,247,0.1) !important;
        color: #e8ecf8 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(79,142,247,0.25), rgba(162,89,255,0.2)) !important;
        color: #ffffff !important;
        box-shadow: 0 0 15px rgba(79,142,247,0.2);
    }

    /* ── Inputs ─────────────────────────────────────────────── */
    .stTextInput input, .stNumberInput input {
        background: rgba(255,255,255,0.05) !important;
        color: #e8ecf8 !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
    }
    .stTextInput input:focus { border-color: rgba(79,142,247,0.5) !important; }
    .stSelectbox [data-baseweb="select"] > div,
    .stMultiSelect [data-baseweb="select"] > div {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
        color: #e8ecf8 !important;
    }
    div[data-baseweb="popover"], div[data-baseweb="menu"] {
        background: #0c1030 !important;
        border: 1px solid rgba(79,142,247,0.2) !important;
        border-radius: 12px !important;
        box-shadow: 0 8px 32px rgba(0,0,0,0.5) !important;
    }
    li[role="option"] { color: #c8d4f5 !important; }
    li[role="option"]:hover { background: rgba(79,142,247,0.1) !important; }
    li[aria-selected="true"] { background: rgba(79,142,247,0.2) !important; color: #fff !important; }

    /* ── Slider ─────────────────────────────────────────────── */
    .stSlider p, .stSlider div[data-testid="stTickBarMin"],
    .stSlider div[data-testid="stTickBarMax"] { color: #c8d4f5 !important; }

    /* ── Section Divider ─────────────────────────────────────── */
    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, rgba(79,142,247,0.35) 40%, rgba(162,89,255,0.35) 60%, transparent 100%);
        margin: 30px 0;
    }

    /* ── Severity Tag ────────────────────────────────────────── */
    .severity-tag {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.8px;
        text-transform: uppercase;
    }

    /* ── Resource Card ───────────────────────────────────────── */
    .resource-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 18px;
        padding: 24px 16px;
        text-align: center;
        min-height: 150px;
        transition: all 0.3s ease;
    }
    .resource-card:hover {
        border-color: rgba(79,142,247,0.25);
        box-shadow: 0 8px 30px rgba(79,142,247,0.12);
        transform: translateY(-3px);
    }
    .resource-card .resource-icon { font-size: 2rem; margin-bottom: 10px; }
    .resource-card .resource-value {
        font-size: 1.9rem; font-weight: 900; color: #ffffff;
        font-family: 'Space Grotesk', sans-serif;
    }
    .resource-card .resource-label {
        font-size: 0.72rem; color: rgba(200,212,255,0.55);
        text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600; margin-top: 4px;
    }

    /* ── Playbook Card ───────────────────────────────────────── */
    .playbook-card {
        background: linear-gradient(135deg, rgba(79,142,247,0.05), rgba(162,89,255,0.03));
        border: 1px solid rgba(79,142,247,0.12);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 12px;
        transition: all 0.3s ease;
    }
    .playbook-card:hover {
        border-color: rgba(79,142,247,0.28);
        box-shadow: 0 6px 24px rgba(79,142,247,0.1);
    }
    .playbook-badge {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        background: linear-gradient(135deg, #4f8ef7, #a259ff);
        color: #ffffff;
        margin-bottom: 10px;
        text-transform: uppercase;
    }

    /* ── Progress bar ────────────────────────────────────────── */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #4f8ef7, #a259ff) !important;
        border-radius: 4px !important;
    }
    .stProgress > div > div {
        background: rgba(255,255,255,0.07) !important;
        border-radius: 4px !important;
    }

    /* ── Labels, text ────────────────────────────────────────── */
    label, .stMarkdown p, .stMarkdown li { color: #c8d4f5 !important; }
    h1, h2, h3, h4 { color: #e8ecf8 !important; }

    /* ── Alert banners ────────────────────────────────────────── */
    .stAlert { border-radius: 14px !important; }

    /* ── Hide Streamlit chrome ───────────────────────────────── */
    #MainMenu { visibility: hidden; }
    footer    { visibility: hidden; }
    header    { visibility: hidden; }
</style>
"""'''

# Replace the CUSTOM_CSS block
content = re.sub(
    r'CUSTOM_CSS\s*=\s*""".*?"""',
    NEW_CSS,
    content,
    flags=re.DOTALL
)

with open("dashboard.py", "w", encoding="utf-8") as f:
    f.write(content)

print("CSS replaced successfully!")
print(f"New file size: {len(content):,} bytes")
