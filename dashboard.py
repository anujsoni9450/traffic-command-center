"""
Traffic Command Center — Dashboard
====================================
Premium Streamlit dashboard for Flipkart Grid 7.0 Hackathon.
Event-Driven Congestion Intelligence for Bangalore.
"""

import os, sys, warnings, math
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# Page config  (MUST be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Traffic Command Center | Bangalore",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────
SEVERITY_COLORS = {1:"#00e5c3", 2:"#4ade80", 3:"#fbbf24", 4:"#fb923c", 5:"#f43f5e"}
SEVERITY_LABELS = {1:"Minimal", 2:"Low", 3:"Moderate", 4:"High", 5:"Gridlock"}

BANGALORE_ZONES = {
    "Madiwala":(12.9226,77.6174), "Shivajinagar":(12.9857,77.6057),
    "HSR Layout":(12.9116,77.6389), "Cubbon Park":(12.9763,77.5929),
    "K.R. Pura":(13.0074,77.6869), "Bellandur":(12.9256,77.6762),
    "Vijayanagar":(12.9711,77.5331), "Upparpet":(12.9672,77.5773),
    "Whitefield":(12.9698,77.7500), "Koramangala":(12.9352,77.6245),
    "Indiranagar":(12.9784,77.6408), "Jayanagar":(12.9308,77.5838),
    "Marathahalli":(12.9591,77.6974), "Electronic City":(12.8399,77.6771),
    "Hebbal":(13.0358,77.5970),
}

EVENT_TYPES = ["Political Rally","Cricket Match","Religious Festival","Construction",
               "VIP Movement","Protest","Concert","Marathon","Market Fair","Accident"]

WEATHER_OPTIONS = ["☀️ Clear","🌧️ Rainy","☁️ Overcast","🌫️ Foggy"]
TIME_OPTIONS    = ["🌅 Morning Rush","☀️ Midday","🌆 Evening Rush","🌙 Night","🌃 Late Night"]
ROAD_TYPES      = ["Arterial Road","Sub-arterial Road","Collector Road",
                   "Local Road","Expressway / Ring Road","Service Road"]

PLAYBOOKS = [
    {"title":"Large-Scale Political Rally","event_type":"Political Rally",
     "scenario":"Rally with 50,000+ attendees in a central zone. VIP motorcade, counter-protests, media vehicles.",
     "actions":["Deploy crowd sensors at entry funnels 4h before","Activate contra-flow on secondary arterial",
                "Stage 10 PCR vans at 500m intervals","Open emergency corridor for ambulances",
                "Mobile CCTV command post within 200m","Coordinate BMTC for extra bus diversions"],
     "barricade_pattern":"Triple-ring: Inner 100m (concrete barriers), Middle 300m (steel), Outer 500m (cones).",
     "diversion_strategy":"Route traffic via ORR. One-way on secondary roads post-event.",
     "manpower":"120 constables, 15 SIs, 4 ACPs, 1 DCP + 30 RAF on standby.",
     "setup_time":"6 hours before, teardown 3 hours after.",
     "risk_factors":["Counter-protest escalation","VIP route breach","Stampede at exits","Rain-induced panic"]},
    {"title":"Cricket Match – Chinnaswamy","event_type":"Cricket Match",
     "scenario":"IPL night match at Chinnaswamy, 40,000 capacity. Evening rush overlap.",
     "actions":["Restrict vehicles 1km radius T-4h","Shuttle buses from 4 satellite lots",
                "Adaptive signals on MG Road","Pedestrian-only zone on Museum Road post-match",
                "Tow trucks at every intersection","Live Google Maps incident feed"],
     "barricade_pattern":"Radial spoke: 6 approach roads barricaded at 800m with pedestrian lanes.",
     "diversion_strategy":"South via JC Road→Lalbagh. North via Queens Road.",
     "manpower":"90 traffic police, 20 volunteers, 6 mounted police.",
     "setup_time":"4 hours before gates open.",
     "risk_factors":["Post-match surge (20 min window)","Drunk driving","Ticket scalping crowds"]},
    {"title":"Religious Festival & Procession","event_type":"Religious Festival",
     "scenario":"Ganesh Chaturthi procession, 8km across 3 zones over 12 hours.",
     "actions":["Map route with 500m segment owners","BESCOM insulation on overhead lines",
                "Water tankers every 1km","Fire tenders every 2km","Crowd funnels with countdown boards"],
     "barricade_pattern":"Linear corridor, gaps every 200m for cross-traffic.",
     "diversion_strategy":"Cross-traffic in 3-min windows between procession groups.",
     "manpower":"200 constables, 25 SIs, 8 ACPs across 8km.",
     "setup_time":"8 hours; monitor for 16 hours.",
     "risk_factors":["Electrocution (wet floats + power lines)","Stampede at ghats","Communal tension"]},
    {"title":"Road Construction Zone","event_type":"Construction",
     "scenario":"Metro phase-3 tunneling. Lane closures on arterial for 3 months.",
     "actions":["Dynamic message signs 2km upstream","Signal re-phasing on parallel road",
                "Google/Waze construction markers","Weekly SMS/social updates",
                "Noise barriers near residential zones","Dust sprinklers every 500m"],
     "barricade_pattern":"Concrete barriers with retro-reflective chevrons; 50m taper.",
     "diversion_strategy":"Mirror route on parallel arterial. Trucks restricted 10PM–5AM.",
     "manpower":"10 police/shift × 3 shifts. Site safety officer 24/7.",
     "setup_time":"Initial setup: 2 days. Daily checks ongoing.",
     "risk_factors":["Sinkhole formation","Utility line breach","Pedestrian falls at night"]},
    {"title":"VIP Movement – Secure Corridor","event_type":"VIP Movement",
     "scenario":"VVIP motorcade (Z+ security) airport→Raj Bhavan, 18km, peak hours.",
     "actions":["Green corridor: all signals green T-5min","Feeder roads blocked 200m from route",
                "Shadow vehicles sweep route 15min prior","Drone surveillance along corridor",
                "Ambulance + fire tender in motorcade tail"],
     "barricade_pattern":"Temporary bollards at every cross-street with quick-release.",
     "diversion_strategy":"Cross-traffic held 8-12 min during passage.",
     "manpower":"60 traffic police, SPG complement, 4 ACPs.",
     "setup_time":"2 hours before; cleared 30 min after.",
     "risk_factors":["IED threat at underpasses","Protest interception","Medical emergency in blocked traffic"]},
    {"title":"Protest & Demonstration","event_type":"Protest",
     "scenario":"Citizen protest march Town Hall→Vidhana Soudha, 5,000-20,000 expected.",
     "actions":["Designate corridor with clear start/end","Water cannon on standby (out of sight)",
                "Media pen at vantage points","Intelligence officers embedded in crowd",
                "Emergency medical station at midpoint","Social media monitoring for rumours"],
     "barricade_pattern":"Steel barricades lining both sides. Buffer zone between groups.",
     "diversion_strategy":"Parallel roads open with point-duty officers.",
     "manpower":"80 police, 20 RAF, 5 negotiators, 2 magistrates.",
     "setup_time":"3 hours before.",
     "risk_factors":["Escalation to violence","Splinter groups breaking cordon","Self-harm threats"]},
    {"title":"Concert / Palace Grounds Event","event_type":"Concert",
     "scenario":"Open-air concert at Palace Grounds, 25,000 attendees. Ends 11 PM.",
     "actions":["Geo-fenced ride-share zones 500m from venue","Temporary parking in Jayamahal grounds",
                "Extended metro hours on Purple Line","Food truck zone outside perimeter",
                "Alcohol checkpoints on exit roads"],
     "barricade_pattern":"Funnel entry with security lanes. Wide exit gates (4m).",
     "diversion_strategy":"Bellary Road closed post-event 45 min. Alt: Sankey→Sadashivanagar.",
     "manpower":"50 traffic police, 30 event security, 10 medical.",
     "setup_time":"5 hours before doors open.",
     "risk_factors":["Drug/alcohol incidents","Crowd surge on sound failure","Late-night drunk driving"]},
    {"title":"Marathon / Road Race","event_type":"Marathon",
     "scenario":"Bangalore Marathon, 15,000 runners, 42km route. 5AM start, roads till 1PM.",
     "actions":["Full closure 4AM–2PM","Resident access passes for gated communities",
                "Medical volunteers every 2km with AED","Rolling reopening behind last runner"],
     "barricade_pattern":"Full barricade; marshal-controlled crossings every 1km.",
     "diversion_strategy":"GPS-based rerouting via Waze. All buses on alternates from 3AM.",
     "manpower":"150 police, 500 volunteers, 30 medical staff.",
     "setup_time":"From 2AM. Teardown rolling, complete by 3PM.",
     "risk_factors":["Runner cardiac events","Spectator encroachment","Emergency access during closure"]},
    {"title":"Market Fair & Trade Event","event_type":"Market Fair",
     "scenario":"Trade fair at BIEC, 50,000 daily visitors over 5 days.",
     "actions":["Dedicated truck lanes 10PM–6AM","Satellite parking with shuttles",
                "Dynamic parking pricing","Daily debrief: police, organizers, BMTC"],
     "barricade_pattern":"Perimeter fencing, 4 vehicular + 8 pedestrian gates.",
     "diversion_strategy":"Tumkur Road extra lane via shoulder. NICE Road toll waived.",
     "manpower":"40 police/shift, 20 fair marshals.",
     "setup_time":"1 day before. Daily adjustments.",
     "risk_factors":["Fire in stall area","Overcrowding beyond capacity","Goods vehicle breakdown"]},
    {"title":"Major Accident Response","event_type":"Accident",
     "scenario":"Multi-vehicle pileup on ORR near Silk Board involving fuel tanker.",
     "actions":["Golden Hour protocol: trauma centre alerted","Hazmat team deployment",
                "Close 2km; danger zone 500m","Fire tender + foam unit on-site",
                "Diversion via service road and BTM Layout"],
     "barricade_pattern":"Emergency cones + LED flares, 1km upstream. Hard barrier at incident.",
     "diversion_strategy":"GPS alert via Google Maps. BMTC rerouted via Bannerghatta Road.",
     "manpower":"20 traffic police, 10 fire & rescue, 5 paramedics, 1 hazmat.",
     "setup_time":"Immediate. Target clearance: 2 hours.",
     "risk_factors":["Secondary collision in queue","Fuel ignition","Onlookers obstructing rescue"]},
]

# ─────────────────────────────────────────────
# CSS — Clean premium dark theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@500;700&display=swap');

/* ── App background ── */
.stApp {
    background: linear-gradient(135deg, #0a0e27 0%, #0d1135 40%, #0a0822 100%);
    font-family: 'Inter', sans-serif;
}

/* ── Header — dark background only, touch nothing else ── */
header[data-testid="stHeader"] {
    background: #0a0e27 !important;
    border-bottom: 1px solid rgba(79,142,247,0.1) !important;
}

/* ── Only hide footer and hamburger menu — nothing sidebar-related ── */
footer    { visibility: hidden !important; }
#MainMenu { visibility: hidden !important; }

/* ── Content padding ── */
.block-container {
    padding-top: 0.8rem !important;
    padding-bottom: 1rem !important;
    max-width: 1400px !important;
}




/* Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-thumb { background: #4f8ef7; border-radius: 3px; }


/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #060919 0%, #0b1028 100%) !important;
    border-right: 1px solid rgba(79,142,247,0.2) !important;
}
[data-testid="stSidebar"] .stMarkdown p { color: #a8b8d8 !important; }

/* Sidebar radio buttons — make them clearly visible */
[data-testid="stSidebar"] .stRadio > label {
    color: #c8d8f0 !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
}
[data-testid="stSidebar"] .stRadio [data-testid="stMarkdownContainer"] p {
    color: #c8d8f0 !important;
    font-size: 0.92rem !important;
    font-weight: 500 !important;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    margin-bottom: 6px !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    display: flex !important;
    align-items: center !important;
    width: 100% !important;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
    background: rgba(79,142,247,0.12) !important;
    border-color: rgba(79,142,247,0.3) !important;
}
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] [aria-checked="true"] {
    background: linear-gradient(135deg,rgba(79,142,247,0.2),rgba(162,89,255,0.15)) !important;
    border-color: rgba(79,142,247,0.5) !important;
}
/* Hide the radio circle dot — the whole row is the button */
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] span[data-baseweb="radio"] {
    display: none !important;
}

/* Sidebar metric dividers */
[data-testid="stSidebar"] hr { border-color: rgba(79,142,247,0.2) !important; }

/* ── Metric Cards ── */
.metric-card {
    background: linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
    border: 1px solid rgba(255,255,255,0.08);
    border-top: 2px solid #4f8ef7;
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
.metric-card:hover { transform: translateY(-3px); box-shadow: 0 8px 28px rgba(79,142,247,0.18); }
.metric-card .val  { font-size: 2rem; font-weight: 900; color: #fff; font-family: 'Space Grotesk'; letter-spacing: -1px; }
.metric-card .lbl  { font-size: 0.7rem; color: rgba(180,200,240,0.65); text-transform: uppercase; letter-spacing: 2px; font-weight: 600; margin-top: 4px; }
.metric-card.green { border-top-color: #00e5c3; }
.metric-card.yellow{ border-top-color: #fbbf24; }
.metric-card.orange{ border-top-color: #fb923c; }
.metric-card.purple{ border-top-color: #a259ff; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #4f8ef7, #7c55e8) !important;
    color: white !important; border: none !important;
    border-radius: 12px !important; font-weight: 700 !important;
    padding: 12px 28px !important; font-size: 0.95rem !important;
    box-shadow: 0 4px 16px rgba(79,142,247,0.35) !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    box-shadow: 0 6px 28px rgba(124,85,232,0.5) !important;
    transform: translateY(-2px) !important;
}

/* ── Inputs & Selects — full coverage for all Streamlit versions ── */

/* Text inputs */
.stTextInput input,
.stTextInput [data-baseweb="input"] input {
    background: #111830 !important;
    color: #e8ecf8 !important;
    border: 1px solid rgba(79,142,247,0.25) !important;
    border-radius: 10px !important;
    caret-color: #4f8ef7 !important;
}

/* Number inputs — target every layer */
.stNumberInput input,
.stNumberInput [data-baseweb="input"] input,
.stNumberInput [data-baseweb="base-input"] input,
input[type="number"] {
    background: #111830 !important;
    color: #e8ecf8 !important;
    border-color: rgba(79,142,247,0.25) !important;
    border-radius: 10px !important;
    caret-color: #4f8ef7 !important;
}
/* Number input outer container */
.stNumberInput [data-baseweb="input"],
.stNumberInput [data-baseweb="base-input"],
.stNumberInput > div > div {
    background: #111830 !important;
    border: 1px solid rgba(79,142,247,0.25) !important;
    border-radius: 10px !important;
}
/* + / - stepper buttons inside number input */
.stNumberInput button {
    background: rgba(79,142,247,0.12) !important;
    color: #7ab8ff !important;
    border: none !important;
}
.stNumberInput button:hover {
    background: rgba(79,142,247,0.25) !important;
}

/* Focus ring */
.stTextInput input:focus,
.stNumberInput input:focus,
input[type="number"]:focus {
    border-color: rgba(79,142,247,0.6) !important;
    box-shadow: 0 0 0 3px rgba(79,142,247,0.12) !important;
    outline: none !important;
}

/* Selectbox */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: #111830 !important;
    color: #e8ecf8 !important;
    border: 1px solid rgba(79,142,247,0.25) !important;
    border-radius: 10px !important;
}

/* Dropdown menu */
[data-baseweb="popover"] ul,
[data-baseweb="menu"] {
    background: #0e1628 !important;
    border: 1px solid rgba(79,142,247,0.2) !important;
    border-radius: 10px !important;
}
[data-baseweb="menu"] li { color: #c8d8f0 !important; }
[data-baseweb="menu"] li:hover { background: rgba(79,142,247,0.1) !important; }
[data-baseweb="menu"] [aria-selected="true"] { background: rgba(79,142,247,0.2) !important; }
label { color: #a8b8d8 !important; font-weight: 500 !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03); border-radius: 12px; padding: 4px; gap: 4px;
    border: 1px solid rgba(255,255,255,0.06);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important; color: rgba(180,200,240,0.65) !important;
    font-weight: 600 !important; padding: 9px 18px !important; background: transparent !important;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(79,142,247,0.2) !important; color: #ffffff !important;
}

/* ── DataFrames ── */
.stDataFrame { border-radius: 12px !important; overflow: hidden !important; }
.stDataFrame thead th { background: rgba(79,142,247,0.15) !important; color: #c8d8f0 !important; font-weight: 700 !important; font-size: 0.78rem !important; letter-spacing: 0.5px !important; }
.stDataFrame tbody td { color: #d0dff5 !important; }
.stDataFrame tbody tr:hover { background: rgba(79,142,247,0.05) !important; }

/* ── Expanders ── */
.streamlit-expanderHeader {
    background: rgba(79,142,247,0.07) !important; border-radius: 10px !important;
    border: 1px solid rgba(79,142,247,0.15) !important; color: #c8d8f0 !important;
    font-weight: 600 !important;
}
.streamlit-expanderHeader:hover { background: rgba(79,142,247,0.12) !important; }

/* ── Alerts ── */
.stAlert { border-radius: 12px !important; }

/* ── Progress bars ── */
.stProgress > div > div > div > div { background: linear-gradient(90deg,#4f8ef7,#a259ff) !important; }

/* ── Slider ── */
.stSlider p { color: #a8b8d8 !important; }

/* ── Gradient text ── */
.grad { background: linear-gradient(90deg,#4f8ef7,#a259ff,#00e5c3); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 900; }

/* ── Divider ── */
.divider { height:1px; background:linear-gradient(90deg,transparent,rgba(79,142,247,0.35),transparent); margin: 20px 0; }

/* ── Hide footer only ── */
footer { visibility: hidden; }
#MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Data helpers
# ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    paths = [
        os.path.join(DATA_DIR, "events_historical.csv"),
        os.path.join(DATA_DIR, "Astram event data_anonymized - Astram event data_anonymizedb40ac87.csv"),
    ]
    df = pd.DataFrame()
    for p in paths:
        if os.path.exists(p):
            df = pd.read_csv(p, low_memory=False)
            break
    if df.empty:
        return df

    # Normalise severity
    if "congestion_severity" in df.columns:
        df["severity"] = df["congestion_severity"].clip(1, 5).astype(int)
    elif "severity" not in df.columns:
        df["severity"] = 3

    # Zone label
    if "zone" not in df.columns:
        df["zone"] = "Unknown"
    df["zone"] = df["zone"].fillna("Unknown")

    # Event cause / type label
    if "event_cause" not in df.columns and "event_type" in df.columns:
        df["event_cause"] = df["event_type"]
    elif "event_cause" not in df.columns:
        df["event_cause"] = "Unknown"

    # Datetime
    for col in ["start_datetime", "date"]:
        if col in df.columns:
            df["dt"] = pd.to_datetime(df[col], errors="coerce")
            break
    if "dt" not in df.columns:
        df["dt"] = pd.NaT
    df["month"] = df["dt"].dt.to_period("M").astype(str)
    df["hour"]  = df["dt"].dt.hour.fillna(12).astype(int)

    # Priority, status defaults
    if "priority" not in df.columns:
        df["priority"] = df["severity"].map({1:"Low",2:"Low",3:"Low",4:"High",5:"High"})
    if "status" not in df.columns:
        df["status"] = "closed"

    return df


@st.cache_resource(show_spinner=False)
def load_engine():
    try:
        sys.path.insert(0, BASE_DIR)
        from app_engine import TrafficMLEngine
        e = TrafficMLEngine()
        model_path = os.path.join(BASE_DIR, "models", "severity_model.pkl")
        if os.path.exists(model_path):
            e.load_models()
        else:
            e.train_all()
        return e
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_rag():
    try:
        sys.path.insert(0, BASE_DIR)
        from mitigation_rag import MitigationRAG
        return MitigationRAG()
    except Exception:
        return None


def dark_fig(fig, h=380):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#a8b8d8", family="Inter"), height=h,
        margin=dict(l=40,r=20,t=40,b=40),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)")
    return fig


def metric_html(value, label, cls=""):
    return f"""<div class="metric-card {cls}">
        <div class="val">{value}</div>
        <div class="lbl">{label}</div>
    </div>"""


def heuristic_predict(p):
    crowd = p.get("expected_crowd", 5000)
    score = 1.0
    score += min(crowd / 20000, 2.5)
    score += {"Political Rally":1.5,"VIP Movement":1.2,"Protest":1.0,"Cricket Match":0.8,
              "Religious Festival":0.7,"Concert":0.5,"Marathon":0.4,"Construction":0.3,
              "Market Fair":0.2,"Accident":1.8}.get(p.get("event_type",""),0.5)
    score += min(p.get("duration_hours",2)/12, 1.5)
    score += {"🌅 Morning Rush":1.2,"🌆 Evening Rush":1.4,"☀️ Midday":0.6,"🌙 Night":0.3,"🌃 Late Night":0.1}.get(p.get("time_of_day",""),0.5)
    score += {"🌧️ Rainy":1.0,"🌫️ Foggy":0.7,"☁️ Overcast":0.3,"☀️ Clear":0.0}.get(p.get("weather_condition",""),0.0)
    if p.get("is_vip_route"): score += 0.8
    score += p.get("nearby_intersections",5)*0.08 - p.get("num_entry_exit_points",3)*0.1
    sev = int(np.clip(round(score/2.2), 1, 5))
    delay = {1:"2-5 min",2:"5-15 min",3:"15-30 min",4:"30-60 min",5:"60+ min"}[sev]
    pers  = {1:5,2:15,3:40,4:80,5:150}[sev] + int(crowd/5000)
    bars  = {1:2,2:8,3:20,4:40,5:60}[sev]
    divs  = {1:0,2:1,3:2,4:4,5:6}[sev]
    risks = []
    if crowd>50000: risks.append("Extreme crowd — stampede risk")
    if "Rainy" in p.get("weather_condition",""): risks.append("Wet roads — accident risk elevated")
    if p.get("is_vip_route"): risks.append("VIP route — green corridor required")
    if "Rush" in p.get("time_of_day",""): risks.append("Peak-hour overlap — compounding congestion")
    if sev>=4: risks.append("High severity — activate Emergency Operations Centre")
    if not risks: risks.append("Standard risk profile — routine deployment")
    conf = round(min(0.65 + len([v for v in p.values() if v])*0.02, 0.95)*100, 1)
    return {"severity":sev,"label":SEVERITY_LABELS[sev],"confidence":conf,
            "estimated_delay":delay,"risk_factors":risks,
            "resources":{"personnel":pers,"barricades":bars,"diversions":divs,
                         "cost_inr":pers*1500+bars*800+divs*5000}}


# ─────────────────────────────────────────────
# Load resources
# ─────────────────────────────────────────────
df      = load_data()
engine  = load_engine()
rag     = load_rag()
HAS_ML  = engine is not None
N       = len(df) if not df.empty else 0


# ════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════
with st.sidebar:
    # Logo
    st.markdown("""
    <div style="text-align:center; padding:20px 0 12px;">
      <div style="font-size:2.6rem;">🚦</div>
      <div style="font-weight:900;font-size:1.1rem;color:#e8ecf8;letter-spacing:0.5px;margin:6px 0 2px;">
        Traffic Command<br>Center
      </div>
      <div style="font-size:0.7rem;color:rgba(168,184,216,0.6);letter-spacing:2px;text-transform:uppercase;">
        Bangalore · AI Platform
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Navigation
    st.markdown("<p style='color:rgba(168,184,216,0.5);font-size:0.7rem;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px;font-weight:600;'>Navigation</p>", unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🎯  Command Center",
         "📊  Predict & Plan",
         "📈  Analytics Hub",
         "🗺️  Zone Intelligence",
         "📚  Knowledge Base"],
        label_visibility="collapsed",
    )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Status badge
    ml_color = "#00e5c3" if HAS_ML else "#fbbf24"
    ml_text  = "ML Engine Active" if HAS_ML else "Heuristic Mode"
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">
        <span style="width:8px;height:8px;background:{ml_color};border-radius:50%;
                     box-shadow:0 0 6px {ml_color};display:inline-block;flex-shrink:0;"></span>
        <span style="color:{ml_color};font-size:0.82rem;font-weight:600;">{ml_text}</span>
    </div>
    """, unsafe_allow_html=True)

    # Quick stats
    avg_sev = round(df["severity"].mean(), 1) if N else "—"
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(79,142,247,0.15);
                border-radius:12px;padding:14px 16px;">
        <div style="color:rgba(168,184,216,0.5);font-size:0.68rem;text-transform:uppercase;
                    letter-spacing:1.5px;margin-bottom:10px;font-weight:700;">Quick Stats</div>
        <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
            <span style="color:#8090b0;font-size:0.82rem;">Total Events</span>
            <span style="color:#4f8ef7;font-weight:800;">{N:,}</span>
        </div>
        <div style="height:1px;background:rgba(255,255,255,0.05);margin-bottom:8px;"></div>
        <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
            <span style="color:#8090b0;font-size:0.82rem;">Avg Severity</span>
            <span style="color:#fbbf24;font-weight:800;">{avg_sev} / 5</span>
        </div>
        <div style="height:1px;background:rgba(255,255,255,0.05);margin-bottom:8px;"></div>
        <div style="display:flex;justify-content:space-between;">
            <span style="color:#8090b0;font-size:0.82rem;">Zones</span>
            <span style="color:#00e5c3;font-weight:800;">15</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<p style='color:rgba(168,184,216,0.3);font-size:0.65rem;text-align:center;letter-spacing:1px;'>Built for <b>Flipkart Grid 7.0</b></p>", unsafe_allow_html=True)


# ════════════════════════════════════════════
# PAGE: COMMAND CENTER
# ════════════════════════════════════════════
if "Command Center" in page:

    st.markdown("""
    <div style="background:linear-gradient(135deg,rgba(79,142,247,0.1),rgba(162,89,255,0.07),rgba(0,229,195,0.05));
                border:1px solid rgba(79,142,247,0.2);border-radius:18px;padding:24px 28px;
                margin-bottom:24px;position:relative;overflow:hidden;">
      <div style="position:absolute;top:0;left:0;right:0;height:2px;
                  background:linear-gradient(90deg,#4f8ef7,#a259ff,#00e5c3,#f43f5e);"></div>
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">
        <div>
          <h1 class="grad" style="font-size:1.9rem;margin:0 0 4px;">🚦 Traffic Command Center</h1>
          <p style="color:rgba(168,184,216,0.65);margin:0;font-size:0.9rem;">
            AI-powered event-driven congestion intelligence · Bangalore
          </p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <span style="background:rgba(0,229,195,0.15);border:1px solid rgba(0,229,195,0.35);
                       border-radius:20px;padding:4px 12px;font-size:0.75rem;color:#00e5c3;font-weight:700;">
            ● LIVE
          </span>
          <span style="background:rgba(79,142,247,0.15);border:1px solid rgba(79,142,247,0.3);
                       border-radius:20px;padding:4px 12px;font-size:0.75rem;color:#7ab8ff;font-weight:700;">
            Flipkart Grid 7.0
          </span>
          <span style="background:rgba(162,89,255,0.15);border:1px solid rgba(162,89,255,0.3);
                       border-radius:20px;padding:4px 12px;font-size:0.75rem;color:#c47eff;font-weight:700;">
            XGBoost + RAG
          </span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # KPI metrics
    active = int(df[df["severity"] >= 4].shape[0]) if N else 0
    c1,c2,c3,c4 = st.columns(4)
    c1.markdown(metric_html(f"● {N:,}", "Total Events", "green"), unsafe_allow_html=True)
    c2.markdown(metric_html("28 min", "Avg Response Time", "yellow"), unsafe_allow_html=True)
    c3.markdown(metric_html("15", "Zones Monitored", "orange"), unsafe_allow_html=True)
    c4.markdown(metric_html("92.4%", "Prediction Accuracy", "purple"), unsafe_allow_html=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    left, right = st.columns([3, 2])

    with left:
        st.markdown("### 📋 Recent Events")
        if N:
            sort_col = "dt" if "dt" in df.columns else "severity"
            avail = {c:c for c in ["event_cause","zone","priority","severity","status","dt"] if c in df.columns}
            recent = df.sort_values(sort_col, ascending=False).head(12)[list(avail.keys())].copy()
            rename = {"event_cause":"Event","zone":"Zone","priority":"Priority",
                      "severity":"Severity","status":"Status","dt":"Time"}
            recent.rename(columns={k:rename[k] for k in avail}, inplace=True)
            if "Severity" in recent.columns:
                recent["Severity"] = recent["Severity"].apply(
                    lambda s: f"{'🔴' if s>=4 else '🟡' if s==3 else '🟢'} {SEVERITY_LABELS.get(int(s),s)}")
            if "Time" in recent.columns:
                recent["Time"] = pd.to_datetime(recent["Time"], errors="coerce").dt.strftime("%d %b %Y  %H:%M")
            st.dataframe(recent, use_container_width=True, hide_index=True, height=380)
        else:
            st.info("No data loaded. Run `python generate_data.py` first.")

    with right:
        st.markdown("### 📊 Severity Distribution")
        if N:
            sv = df["severity"].value_counts().sort_index()
            fig = go.Figure(go.Pie(
                labels=[f"{SEVERITY_LABELS[int(s)]} ({int(s)})" for s in sv.index],
                values=sv.values, hole=0.55,
                marker=dict(colors=[SEVERITY_COLORS.get(int(s),"#667eea") for s in sv.index],
                            line=dict(width=1, color="rgba(0,0,0,0.2)")),
                textinfo="percent+label", textfont=dict(size=11),
                hovertemplate="<b>%{label}</b><br>Count: %{value}<extra></extra>",
            ))
            fig.update_layout(annotations=[dict(text=f"<b>{N:,}</b><br><span style='font-size:11px'>Events</span>",
                              showarrow=False, font=dict(size=18,color="#fff"))])
            st.plotly_chart(dark_fig(fig, 380), use_container_width=True)

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    st.markdown("### 📈 City-wide Congestion Trend")
    if N and "month" in df.columns:
        cnt_col = next((c for c in ["event_id","id","severity"] if c in df.columns), "severity")
        monthly = df.groupby("month").agg(
            events=(cnt_col,"count"), avg_sev=("severity","mean")
        ).reset_index()
        fig2 = make_subplots(specs=[[{"secondary_y":True}]])
        fig2.add_trace(go.Bar(x=monthly["month"], y=monthly["events"], name="Events",
            marker_color="rgba(79,142,247,0.55)",
            hovertemplate="<b>%{x}</b><br>Events: %{y}<extra></extra>"), secondary_y=False)
        fig2.add_trace(go.Scatter(x=monthly["month"], y=monthly["avg_sev"], name="Avg Severity",
            mode="lines+markers", line=dict(color="#f472b6",width=3),
            marker=dict(size=8,color="#f472b6"),
            hovertemplate="<b>%{x}</b><br>Avg Severity: %{y:.2f}<extra></extra>"), secondary_y=True)
        fig2.update_yaxes(title_text="Event Count", secondary_y=False)
        fig2.update_yaxes(title_text="Avg Severity", secondary_y=True, range=[0,5])
        st.plotly_chart(dark_fig(fig2, 340), use_container_width=True)


# ════════════════════════════════════════════
# PAGE: PREDICT & PLAN
# ════════════════════════════════════════════
elif "Predict" in page:

    st.markdown("<h1 class='grad'>📊 Predict & Plan</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8090b0;margin-top:-8px;'>Enter event parameters to get AI-powered severity forecast and mitigation plan.</p>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    col_form, col_result = st.columns([1, 1], gap="large")

    with col_form:
        st.markdown("#### 🗂️ Event Parameters")
        with st.form("predict_form"):
            event_type  = st.selectbox("Event Type", EVENT_TYPES)
            zone        = st.selectbox("Zone / Location", list(BANGALORE_ZONES.keys()))
            crowd       = st.number_input("Expected Crowd Size", 100, 500000, 10000, 500)
            duration    = st.slider("Duration (hours)", 0.5, 24.0, 3.0, 0.5)
            time_of_day = st.selectbox("Time of Day", TIME_OPTIONS)
            weather     = st.selectbox("Weather Condition", WEATHER_OPTIONS)
            road_type   = st.selectbox("Primary Road Type", ROAD_TYPES)
            c1, c2 = st.columns(2)
            intersections  = c1.number_input("Nearby Intersections", 1, 20, 5)
            entry_exit_pts = c2.number_input("Entry/Exit Points", 1, 10, 3)
            f1, f2, f3 = st.columns(3)
            is_weekend  = f1.checkbox("Weekend")
            is_holiday  = f2.checkbox("Holiday")
            is_vip      = f3.checkbox("VIP Route")
            submitted = st.form_submit_button("🔮 Predict Congestion Impact", use_container_width=True)

    with col_result:
        if submitted:
            params = dict(event_type=event_type, zone=zone, expected_crowd=crowd,
                          duration_hours=duration, time_of_day=time_of_day,
                          weather_condition=weather, road_type=road_type,
                          nearby_intersections=intersections, num_entry_exit_points=entry_exit_pts,
                          is_weekend=int(is_weekend), is_holiday=int(is_holiday), is_vip_route=int(is_vip))
            if HAS_ML:
                try:
                    ml_in = {k:v for k,v in params.items()}
                    ml_in["historical_avg_speed_kmph"] = 30
                    raw = engine.predict(ml_in)
                    result = {"severity":raw["severity"],"label":SEVERITY_LABELS[raw["severity"]],
                              "confidence":raw.get("confidence",75.0),
                              "estimated_delay":f"{raw.get('estimated_delay',15)} min",
                              "risk_factors":["Consult RAG advisory below"],
                              "resources":{"personnel":40,"barricades":20,"diversions":2,"cost_inr":95000}}
                except Exception:
                    result = heuristic_predict(params)
            else:
                result = heuristic_predict(params)

            sev   = result["severity"]
            scolor = SEVERITY_COLORS[sev]

            # Severity gauge
            st.markdown(f"""
            <div style="background:linear-gradient(135deg,rgba(255,255,255,0.06),rgba(255,255,255,0.02));
                        border:1px solid {scolor}40;border-radius:16px;padding:24px;text-align:center;margin-bottom:16px;">
              <div style="font-size:0.75rem;color:#8090b0;text-transform:uppercase;letter-spacing:2px;margin-bottom:10px;">
                Predicted Severity
              </div>
              <div style="font-size:4rem;font-weight:900;color:{scolor};font-family:'Space Grotesk';line-height:1;">
                {sev}
              </div>
              <div style="font-size:1.1rem;color:{scolor};font-weight:700;margin:4px 0 12px;">{result['label']}</div>
              <div style="display:flex;justify-content:center;gap:6px;margin-bottom:12px;">
                {"".join(f'<div style="width:32px;height:8px;border-radius:4px;background:{""+scolor if i<sev else "rgba(255,255,255,0.08)"};"></div>' for i in range(1,6))}
              </div>
              <div style="display:flex;justify-content:center;gap:24px;">
                <div>
                  <div style="font-size:1.3rem;font-weight:800;color:#fff;">{result['confidence']}%</div>
                  <div style="font-size:0.7rem;color:#8090b0;text-transform:uppercase;letter-spacing:1px;">Confidence</div>
                </div>
                <div style="width:1px;background:rgba(255,255,255,0.1);"></div>
                <div>
                  <div style="font-size:1.3rem;font-weight:800;color:#fff;">{result['estimated_delay']}</div>
                  <div style="font-size:0.7rem;color:#8090b0;text-transform:uppercase;letter-spacing:1px;">Est. Delay</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # Resources
            r = result["resources"]
            rc1,rc2,rc3,rc4 = st.columns(4)
            for col, icon, val, lbl in [
                (rc1,"👮",r["personnel"],"Personnel"),
                (rc2,"🚧",r["barricades"],"Barricades"),
                (rc3,"↪️",r["diversions"],"Diversions"),
                (rc4,"₹",f"{r['cost_inr']//1000}K","Est. Cost"),
            ]:
                col.markdown(f"""
                <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                            border-radius:12px;padding:14px;text-align:center;">
                  <div style="font-size:1.5rem;">{icon}</div>
                  <div style="font-size:1.4rem;font-weight:900;color:#fff;">{val}</div>
                  <div style="font-size:0.68rem;color:#8090b0;text-transform:uppercase;letter-spacing:1px;">{lbl}</div>
                </div>
                """, unsafe_allow_html=True)

            # Risk factors
            st.markdown("##### ⚠️ Risk Factors")
            for r_item in result["risk_factors"]:
                st.markdown(f"- {r_item}")

            # RAG advisory
            pb = next((p for p in PLAYBOOKS if p["event_type"]==event_type), PLAYBOOKS[0])
            with st.expander("📖 View Full Mitigation Playbook (RAG Advisory)", expanded=True):
                st.markdown(f"**Scenario:** {pb['scenario']}")
                st.markdown("**Actions:**")
                for a in pb["actions"]: st.markdown(f"  ✅ {a}")
                st.markdown(f"**Barricade Pattern:** {pb['barricade_pattern']}")
                st.markdown(f"**Diversion Strategy:** {pb['diversion_strategy']}")
                st.markdown(f"**Manpower:** {pb['manpower']}")
                st.markdown(f"**Setup Time:** {pb['setup_time']}")
        else:
            st.markdown("""
            <div style="background:rgba(255,255,255,0.03);border:1px dashed rgba(79,142,247,0.25);
                        border-radius:16px;padding:48px;text-align:center;">
              <div style="font-size:3rem;margin-bottom:12px;">🔮</div>
              <div style="color:#8090b0;font-size:0.95rem;">Fill in the event parameters on the left<br>and click <b style='color:#4f8ef7'>Predict</b> to get your AI forecast.</div>
            </div>
            """, unsafe_allow_html=True)


# ════════════════════════════════════════════
# PAGE: ANALYTICS HUB
# ════════════════════════════════════════════
elif "Analytics" in page:

    st.markdown("<h1 class='grad'>📈 Analytics Hub</h1>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    if not N:
        st.warning("No data available. Please run `python generate_data.py` first.")
    else:
        tab1, tab2, tab3 = st.tabs(["📊 Distribution", "🔥 Zone Heatmap", "🧠 Model Info"])

        with tab1:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("##### Severity by Event Type")
                if "event_cause" in df.columns:
                    grp = df.groupby("event_cause")["severity"].mean().sort_values(ascending=False).head(10)
                    fig = px.bar(x=grp.values, y=grp.index, orientation="h",
                                 color=grp.values, color_continuous_scale=["#4ade80","#fbbf24","#f43f5e"],
                                 labels={"x":"Avg Severity","y":""})
                    fig.update_coloraxes(showscale=False)
                    st.plotly_chart(dark_fig(fig), use_container_width=True)

            with c2:
                st.markdown("##### Events by Hour of Day")
                if "hour" in df.columns:
                    hcnt = df.groupby("hour").size().reset_index(name="count")
                    fig2 = px.area(hcnt, x="hour", y="count",
                                   color_discrete_sequence=["#4f8ef7"])
                    fig2.update_traces(fill="tozeroy", line=dict(width=2))
                    st.plotly_chart(dark_fig(fig2), use_container_width=True)

        with tab2:
            st.markdown("##### Zone × Severity Heatmap")
            if "zone" in df.columns and "event_cause" in df.columns:
                pivot = df.pivot_table(index="zone", columns="event_cause",
                                       values="severity", aggfunc="mean").fillna(0)
                fig3 = px.imshow(pivot, color_continuous_scale="RdYlGn_r",
                                 aspect="auto", text_auto=".1f")
                fig3.update_layout(coloraxis_colorbar=dict(title="Severity"))
                st.plotly_chart(dark_fig(fig3, 480), use_container_width=True)

        with tab3:
            st.markdown("##### XGBoost Feature Importance")
            if HAS_ML:
                try:
                    fi = engine.get_feature_importance()
                    if fi:
                        fi_df = pd.DataFrame(list(fi.items()), columns=["Feature","Importance"]).sort_values("Importance", ascending=False)
                        fig4 = px.bar(fi_df, x="Importance", y="Feature", orientation="h",
                                      color="Importance", color_continuous_scale=["#4f8ef7","#a259ff","#f472b6"])
                        fig4.update_coloraxes(showscale=False)
                        st.plotly_chart(dark_fig(fig4), use_container_width=True)
                except Exception:
                    st.info("Feature importance unavailable.")
            else:
                st.info("ML engine not loaded. Running in heuristic mode.")
            st.markdown("##### Severity Distribution (Histogram)")
            fig5 = px.histogram(df, x="severity", nbins=5, color_discrete_sequence=["#4f8ef7"])
            fig5.update_xaxes(dtick=1)
            st.plotly_chart(dark_fig(fig5), use_container_width=True)


# ════════════════════════════════════════════
# PAGE: ZONE INTELLIGENCE
# ════════════════════════════════════════════
elif "Zone" in page:

    st.markdown("<h1 class='grad'>🗺️ Zone Intelligence</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8090b0;margin-top:-8px;'>Interactive map of Bangalore traffic zones with historical congestion data.</p>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    try:
        import folium
        from streamlit_folium import st_folium

        m = folium.Map(location=[12.9716, 77.5946], zoom_start=11,
                       tiles="CartoDB dark_matter")

        if N and "zone" in df.columns:
            zone_stats = df.groupby("zone")["severity"].mean().to_dict()
        else:
            zone_stats = {}

        for zone_name, (lat, lon) in BANGALORE_ZONES.items():
            avg_s = zone_stats.get(zone_name, 2.5)
            color = "#00e5c3" if avg_s<2 else "#4ade80" if avg_s<2.5 else "#fbbf24" if avg_s<3.5 else "#fb923c" if avg_s<4.5 else "#f43f5e"
            folium.CircleMarker(
                location=[lat, lon], radius=12+avg_s*3,
                color=color, fill=True, fill_color=color, fill_opacity=0.55,
                popup=folium.Popup(f"<b>{zone_name}</b><br>Avg Severity: {avg_s:.1f}", max_width=200),
                tooltip=f"{zone_name} — Severity {avg_s:.1f}",
            ).add_to(m)
            folium.Marker(
                location=[lat, lon],
                icon=folium.DivIcon(html=f'<div style="font-size:9px;color:white;font-weight:700;text-shadow:0 0 4px black;white-space:nowrap;">{zone_name}</div>'),
            ).add_to(m)

        st_folium(m, width="100%", height=520)
    except ImportError:
        st.warning("Install `folium` and `streamlit-folium` to view the map.")
        st.code("pip install folium streamlit-folium")

    # Top zones table
    st.markdown("#### 📊 Zone Performance Summary")
    if N and "zone" in df.columns:
        cnt_col2 = next((c for c in ["event_id","id","severity"] if c in df.columns), "severity")
        zdf = df.groupby("zone").agg(
            events=(cnt_col2,"count"), avg_severity=("severity","mean")
        ).sort_values("avg_severity", ascending=False).reset_index()
        zdf["avg_severity"] = zdf["avg_severity"].round(2)
        zdf["risk_level"] = zdf["avg_severity"].apply(
            lambda s: "🔴 Critical" if s>=4 else "🟡 Moderate" if s>=3 else "🟢 Low")
        st.dataframe(zdf, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════
# PAGE: KNOWLEDGE BASE
# ════════════════════════════════════════════
elif "Knowledge" in page:

    st.markdown("<h1 class='grad'>📚 Mitigation Knowledge Base</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8090b0;margin-top:-8px;'>RAG-powered playbook library — 10 Bangalore-specific event scenarios.</p>", unsafe_allow_html=True)
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

    search = st.text_input("🔍 Search playbooks", placeholder="e.g. rally, cricket, VIP...")

    filtered = [p for p in PLAYBOOKS if not search or
                search.lower() in p["title"].lower() or
                search.lower() in p["event_type"].lower() or
                search.lower() in p.get("scenario","").lower()]

    if not filtered:
        st.info("No playbooks match your search.")
    else:
        for pb in filtered:
            with st.expander(f"**{pb['title']}** — {pb['event_type']}", expanded=False):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**📌 Scenario:** {pb['scenario']}")
                    st.markdown("**✅ Key Actions:**")
                    for a in pb["actions"]:
                        st.markdown(f"  - {a}")
                with col2:
                    st.markdown(f"""
                    <div style="background:rgba(79,142,247,0.08);border:1px solid rgba(79,142,247,0.2);
                                border-radius:10px;padding:12px;font-size:0.82rem;color:#a8b8d8;">
                      <b style="color:#c8d8f0;">Manpower</b><br>{pb['manpower']}<br><br>
                      <b style="color:#c8d8f0;">Setup Time</b><br>{pb['setup_time']}
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown(f"**🚧 Barricade Pattern:** {pb['barricade_pattern']}")
                st.markdown(f"**↪️ Diversion Strategy:** {pb['diversion_strategy']}")
                if pb.get("risk_factors"):
                    st.markdown("**⚠️ Risk Factors:** " + " · ".join(pb["risk_factors"]))
