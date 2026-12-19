import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

from data.disaster_scenarios import create_disaster_scenario, generate_random_scenario
from communication.message import MessageLog

from agents.sos_intake_agent import SOSIntakeAgent
from agents.supply_dispatch_agent import SupplyDispatchAgent
from agents.route_risk_agent import RouteRiskAgent

from orchestration.disaster_graph import build_disaster_graph
from utils.performance_metrics import calculate_performance_metrics


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DISPATCH | Disaster Operations Desk",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM VIBRANT COLORFUL DESIGN SYSTEM (SIDEBAR NAV)
# --------------------------------------------------


st.markdown("""
<style>

/* ==========================================
   GLOBAL DESIGN
========================================== */

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background: #F7F8FC;
    color: #30364B;
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background: #F7F8FC;
}

[data-testid="stHeader"] {
    background: transparent;
}

.main .block-container {
    max-width: 1500px;
    padding: 1.4rem 2rem 2rem 2rem;
}

/* Normal typography */

html, body, [class*="css"] {
    font-family: 'DM Sans', 'Segoe UI', sans-serif;
}

h1 {
    font-size: 1.65rem !important;
    font-weight: 600 !important;
    color: #30264A !important;
}

h2 {
    font-size: 1.35rem !important;
    font-weight: 600 !important;
    color: #30264A !important;
}

h3 {
    font-size: 1.08rem !important;
    font-weight: 600 !important;
    color: #44365F !important;
}

p {
    font-size: 13.5px;
}

/* ==========================================
   SIDEBAR
========================================== */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #2B193D 0%,
        #4C2A85 60%,
        #5E2B97 100%
    );
    min-width: 255px;
    border-right: 1px solid rgba(255,255,255,0.12);
}

[data-testid="stSidebar"] > div:first-child {
    background: transparent;
    padding: 1.2rem 1rem;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.18);
    margin: 13px 0;
}

/* Sidebar branding */

.sidebar-brand {
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.17);
    border-radius: 12px;
    padding: 13px;
    display: flex;
    align-items: center;
    gap: 12px;
}

.sidebar-mark {
    width: 40px;
    height: 40px;
    background: linear-gradient(135deg,#FF6B6B,#FF9F1C);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
    flex-shrink: 0;
}

.sidebar-name {
    font-size: 19px;
    font-weight: 600;
    color: #FFFFFF;
    line-height: 1.2;
}

.sidebar-sub {
    font-size: 10px;
    letter-spacing: 1px;
    color: #E9DFFF;
    text-transform: uppercase;
    margin-top: 3px;
}

.sidebar-label {
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: #DDD6FE;
    margin: 5px 4px 9px;
}

.sidebar-status {
    background: rgba(0,180,162,0.16);
    border: 1px solid rgba(94,234,212,0.65);
    border-radius: 11px;
    padding: 11px 13px;
}

.sidebar-status-title {
    color: #ECFEFF;
    font-size: 11px;
    font-weight: 600;
}

.sidebar-status-note {
    color: #CCFBF1;
    font-size: 10.5px;
    margin-top: 4px;
}

/* Navigation buttons */

[data-testid="stSidebar"] .stButton button {
    width: 100%;
    min-height: 40px;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 500 !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 8px 12px !important;
    background: rgba(255,255,255,0.07) !important;
    color: #F5F3FF !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    transition: 0.2s ease;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(255,255,255,0.18) !important;
    border-color: #C4B5FD !important;
}

[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background: linear-gradient(90deg,#6C5CE7,#FF6B6B) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255,255,255,0.35) !important;
    box-shadow: 0 4px 12px rgba(20,10,35,0.2);
}

/* ==========================================
   TOP BRAND BANNER
========================================== */

.brand-banner {
    background: linear-gradient(
        115deg,
        #2B193D 0%,
        #5E2B97 58%,
        #E85D75 100%
    );
    color: #FFFFFF;
    border-radius: 13px;
    padding: 17px 23px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 19px;
    box-shadow: 0 5px 17px rgba(94,43,151,0.15);
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 13px;
}

.brand-mark {
    width: 43px;
    height: 43px;
    background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
}

.brand-name {
    font-size: 21px;
    font-weight: 600;
    color: #FFFFFF;
    line-height: 1.2;
}

.brand-sub {
    font-size: 10px;
    letter-spacing: 1px;
    color: #FDE2E4;
    margin-top: 4px;
}

.live-pill {
    background: rgba(0,180,162,0.23);
    border: 1px solid #5EEAD4;
    color: #ECFEFF;
    padding: 6px 12px;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 600;
}

/* ==========================================
   KPI CARDS
========================================== */

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0,1fr));
    gap: 13px;
    margin: 17px 0 21px;
}

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E6E1F4;
    border-top: 4px solid #6C5CE7;
    border-radius: 11px;
    padding: 16px 17px;
    box-shadow: 0 3px 10px rgba(35,25,66,0.04);
}

.kpi-card.teal {
    background: #E8F8F5;
    border: 1px solid #B7E9DE;
    border-top: 4px solid #0D9488;
}

.kpi-card.coral {
    background: #FFF0F2;
    border: 1px solid #F9D0D7;
    border-top: 4px solid #F43F5E;
}

.kpi-card.amber {
    background: #FFF8E9;
    border: 1px solid #F5E3B5;
    border-top: 4px solid #F59E0B;
}

.kpi-card.dark {
    background: linear-gradient(135deg,#2B193D,#5E2B97);
    border: none;
    border-top: 4px solid #FF9F1C;
}

.kpi-label {
    font-size: 10.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: #62577F;
    margin-bottom: 8px;
}

.kpi-card.teal .kpi-label { color: #0F766E; }
.kpi-card.coral .kpi-label { color: #BE123C; }
.kpi-card.amber .kpi-label { color: #B45309; }
.kpi-card.dark .kpi-label { color: #DDD6FE; }

.kpi-value {
    font-size: 29px;
    font-weight: 600;
    color: #30264A;
    line-height: 1.15;
}

.kpi-card.teal .kpi-value { color: #115E59; }
.kpi-card.coral .kpi-value { color: #9F1239; }
.kpi-card.amber .kpi-value { color: #92400E; }
.kpi-card.dark .kpi-value { color: #FFFFFF; }

.kpi-note {
    font-size: 10.5px;
    color: #77708C;
    margin-top: 6px;
}

.kpi-card.teal .kpi-note { color: #0F766E; }
.kpi-card.coral .kpi-note { color: #BE123C; }
.kpi-card.amber .kpi-note { color: #B45309; }
.kpi-card.dark .kpi-note { color: #D8C8F5; }

/* ==========================================
   CONTENT PANELS
========================================== */

.editorial-panel {
    background: #FFFFFF;
    border: 1px solid #E5E2EF;
    border-radius: 12px;
    padding: 17px 19px;
    margin-bottom: 17px;
    box-shadow: 0 3px 12px rgba(35,25,66,0.035);
}

.panel-eyebrow {
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #7962C8;
    margin-bottom: 4px;
}

.panel-title {
    font-size: 18px;
    font-weight: 600;
    color: #30264A;
    margin-bottom: 11px;
}

/* ==========================================
   INCIDENT CARDS
========================================== */

.incident-card {
    background: #FFFFFF;
    border: 1px solid #E6E1F4;
    border-left: 4px solid #FF6B6B;
    border-radius: 10px;
    padding: 13px 16px;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 8px rgba(35,25,66,0.035);
}

.inc-title {
    font-size: 15px;
    font-weight: 600;
    color: #30264A;
}

.inc-meta {
    font-size: 11.5px;
    color: #77708C;
    margin-top: 4px;
}

/* ==========================================
   STATUS BADGES
========================================== */

.badge {
    display: inline-block;
    padding: 4px 9px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.3px;
}

.badge-allocated {
    background: #CCFBF1;
    color: #0F766E;
    border: 1px solid #5EEAD4;
}

.badge-partial {
    background: #FEF3C7;
    color: #B45309;
    border: 1px solid #FCD34D;
}

.badge-unallocated {
    background: #FFE4E6;
    color: #BE123C;
    border: 1px solid #FDA4AF;
}

/* ==========================================
   AGENT COMMUNICATION
========================================== */

.msg-card {
    background: #FFFFFF;
    border: 1px solid #E6E1F4;
    border-radius: 11px;
    padding: 13px 16px;
    margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(35,25,66,0.03);
}

.msg-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 7px;
}

.msg-route {
    font-size: 12px;
    font-weight: 600;
    color: #30264A;
}

.msg-time {
    font-size: 10.5px;
    color: #817A96;
}

.msg-body {
    background: #F7F5FF;
    border: 1px solid #E6E1F4;
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 12px;
    color: #493B68;
    line-height: 1.5;
}

/* ==========================================
   TABLES AND ALERTS
========================================== */

[data-testid="stDataFrame"] {
    border: 1px solid #E6E1F4;
    border-radius: 10px;
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: 9px;
    font-size: 12px;
}

/* ==========================================
   CHARTS
========================================== */

[data-testid="stPyplot"] {
    background: #FFFFFF;
    border-radius: 10px;
}

/* ==========================================
   BUTTONS
========================================== */

.stButton button {
    border-radius: 8px;
    font-size: 12px;
}

/* ==========================================
   FOOTER
========================================== */

.custom-footer {
    margin-top: 26px;
    padding: 14px 0 5px;
    border-top: 1px solid #E5E2EF;
    display: flex;
    justify-content: space-between;
    color: #817A96;
    font-size: 10.5px;
}

hr {
    border-color: #E5E2EF;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS FOR BADGES & CHARTS
# --------------------------------------------------

def status_badge_html(status: str) -> str:
    s = status.upper()
    if s == "ALLOCATED":
        return '<span class="badge badge-allocated">● Allocated</span>'
    elif "PARTIAL" in s:
        return '<span class="badge badge-partial">◐ Partial</span>'
    return '<span class="badge badge-unallocated">○ Unallocated</span>'


def perf_badge_html(perf: str) -> str:
    p = perf.upper()
    if p == "ACCEPT":
        return '<span class="badge badge-allocated">ACCEPT</span>'
    elif p == "REJECT":
        return '<span class="badge badge-unallocated">REJECT</span>'
    elif p == "PROPOSE":
        return '<span class="badge badge-partial">PROPOSE</span>'
    return '<span class="badge" style="background:#EDE9FE;color:#5B21B6;border:1px solid #C4B5FD;">INFORM</span>'


# --------------------------------------------------
# RUN SIMULATION (UNCHANGED LOGIC)
# --------------------------------------------------

def run_simulation(use_random=False):

    if use_random:
        incidents, resources = generate_random_scenario()
    else:
        incidents, resources = create_disaster_scenario()

    message_log = MessageLog()

    sos_agent = SOSIntakeAgent(message_log)
    dispatch_agent = SupplyDispatchAgent(message_log)
    route_agent = RouteRiskAgent(message_log)

    disaster_graph = build_disaster_graph(
        sos_agent,
        dispatch_agent,
        route_agent
    )

    initial_state = {
        "incidents": incidents,
        "resources": resources,
        "message_log": message_log
    }

    final_state = disaster_graph.invoke(initial_state)

    accepted_incidents = final_state["accepted_incidents"]
    prioritized = final_state["prioritized_incidents"]
    allocations = final_state["allocations"]
    route_results = final_state["route_results"]

    metrics = calculate_performance_metrics(
        accepted_incidents,
        allocations
    )

    messages = [
        {
            "sender": message.sender,
            "receiver": message.receiver,
            "performative": message.performative.value,
            "content": message.content,
            "timestamp": message.timestamp
        }
        for message in message_log.get_messages()
    ]

    return {
        "incidents": accepted_incidents,
        "resources": resources,
        "prioritized": prioritized,
        "allocations": allocations,
        "route_results": route_results,
        "metrics": metrics,
        "messages": messages
    }


# --------------------------------------------------
# LOAD SIMULATION DATA
# --------------------------------------------------

if "scenario_mode" not in st.session_state:
    st.session_state.scenario_mode = "Original Tested Scenario"

if "disaster_data" not in st.session_state:
    use_random = (
        st.session_state.scenario_mode == "Random Scenario"
    )

    st.session_state.disaster_data = run_simulation(
        use_random=use_random
    )

data = st.session_state.disaster_data

incidents = data["incidents"]
resources = data["resources"]
prioritized = data["prioritized"]
allocations = data["allocations"]
route_results = data["route_results"]
metrics = data["metrics"]
messages = data["messages"]


# --------------------------------------------------
# SIDEBAR NAVIGATION (MATCHING DESIGN SYSTEM)
# --------------------------------------------------

pages = [
    ("Overview", "🏠"),
    ("Emergency Incidents", "🚨"),
    ("Geographic Monitoring", "🗺️"),
    ("Resource Allocation", "🚑"),
    ("Route Risk Analysis", "🛣️"),
    ("Agent Communication", "🤝")
]

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Overview"

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-mark">🚨</div>
        <div>
            <div class="sidebar-name">DISPATCH</div>
            <div class="sidebar-sub">Operations Desk</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="sidebar-label">Navigation</div>', unsafe_allow_html=True)

    for page_name, icon in pages:
        is_active = st.session_state.selected_page == page_name
        if st.button(
            f"{icon}  {page_name}",
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.selected_page = page_name
            st.rerun()
    st.divider()

    st.markdown(
        '<div class="sidebar-label">Scenario Settings</div>',
        unsafe_allow_html=True
    )

    scenario_choice = st.radio(
        "Select scenario",
        ["Original Tested Scenario", "Random Scenario"],
        index=(
            0 if st.session_state.scenario_mode == "Original Tested Scenario"
            else 1
        )
    )

    if scenario_choice != st.session_state.scenario_mode:
        st.session_state.scenario_mode = scenario_choice
        st.session_state.pop("disaster_data", None)
        st.rerun()

    if st.button("🎲 Generate New Random Scenario", use_container_width=True):
        st.session_state.scenario_mode = "Random Scenario"
        st.session_state.pop("disaster_data", None)
        st.rerun()

    st.divider()
    st.markdown("""
    <div class="sidebar-status">
        <div class="sidebar-status-title">&#9679;&nbsp; SIMULATION ONLINE</div>
        <div class="sidebar-status-note">Multi-agent workflow active</div>
    </div>
    """, unsafe_allow_html=True)

selected_page = st.session_state.selected_page


# --------------------------------------------------
# TOP BRAND BANNER
# --------------------------------------------------

st.markdown(f"""
<div class="brand-banner">
    <div class="brand-left">
        <div class="brand-mark">🚨</div>
        <div>
            <div class="brand-name">{selected_page}</div>
            <div class="brand-sub">Intelligent Disaster Response &bull; Operations Desk</div>
        </div>
    </div>
    <div class="live-pill">&#9679;&nbsp; SIMULATION ONLINE</div>
</div>
""", unsafe_allow_html=True)


# ==================================================
# PAGE 1: OVERVIEW
# ==================================================

if selected_page == "Overview":

    # Color-Coded Bento KPI Strip
    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Emergency Incidents</div>
            <div class="kpi-value">{len(incidents)}</div>
            <div class="kpi-note">Accepted field reports</div>
        </div>
        <div class="kpi-card teal">
            <div class="kpi-label">Allocated Units</div>
            <div class="kpi-value">{metrics["allocated_demand"]}</div>
            <div class="kpi-note">Demand units covered</div>
        </div>
        <div class="kpi-card coral">
            <div class="kpi-label">Stranded Demand</div>
            <div class="kpi-value">{metrics["stranded_percentage"]}%</div>
            <div class="kpi-note">Awaiting rescue supply</div>
        </div>
        <div class="kpi-card dark">
            <div class="kpi-label">Avg. Travel Time</div>
            <div class="kpi-value">{metrics["average_estimated_travel_time"]}h</div>
            <div class="kpi-note">Weighted estimated travel time</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.05, 1])

    with left:
        st.markdown("""
        <div class="editorial-panel">
            <div class="panel-eyebrow">Field Status</div>
            <div class="panel-title">Incident Dispatch Breakdown</div>
        """, unsafe_allow_html=True)

        status_counts = {}
        for incident in incidents:
            status_counts[incident.status] = status_counts.get(incident.status, 0) + 1

        fig, ax = plt.subplots(figsize=(6.5, 3.2))
        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")
        labels = list(status_counts.keys())
        values = list(status_counts.values())
        bar_colors = ["#00B4A2" if "ALLOCATED" == l else "#FF9F1C" if "PARTIAL" in l else "#F43F5E" for l in labels]
        bars = ax.barh(labels, values, color=bar_colors, height=0.52, edgecolor="none")
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 0.08, bar.get_y() + bar.get_height()/2, f"{int(w)}", va="center", color="#231942", fontweight="bold", fontsize=11)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#E2DCF5")
        ax.spines["bottom"].set_color("#E2DCF5")
        ax.tick_params(colors="#5E548E", labelsize=9.5)
        ax.set_xlim(0, max(values) * 1.25 + 0.5)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="editorial-panel">
            <div class="panel-eyebrow">Triage Ranking</div>
            <div class="panel-title">Priority Score by Location</div>
        """, unsafe_allow_html=True)

        priority_data = sorted(
            [{"Location": item["incident"].location, "Priority Score": item["priority_score"]} for item in prioritized],
            key=lambda x: x["Priority Score"]
        )
        fig2, ax2 = plt.subplots(figsize=(6.5, 3.2))
        fig2.patch.set_facecolor("#FFFFFF")
        ax2.set_facecolor("#FFFFFF")
        locs = [d["Location"] for d in priority_data]
        scores = [d["Priority Score"] for d in priority_data]
        bars2 = ax2.barh(locs, scores, color="#6C5CE7", height=0.52)
        for bar in bars2:
            w = bar.get_width()
            ax2.text(w + 0.8, bar.get_y() + bar.get_height()/2, f"{w}", va="center", color="#231942", fontweight="bold", fontsize=10)
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        ax2.spines["left"].set_color("#E2DCF5")
        ax2.spines["bottom"].set_color("#E2DCF5")
        ax2.tick_params(colors="#5E548E", labelsize=9.5)
        ax2.set_xlim(0, max(scores) * 1.2 + 5)
        st.pyplot(fig2, use_container_width=True)
        plt.close(fig2)
        st.markdown("</div>", unsafe_allow_html=True)

    # Editorial Incident Feed
    st.markdown("""
    <div class="panel-eyebrow" style="margin-top:8px;">Active Queue</div>
    <div class="panel-title">Emergency Situation Summary</div>
    """, unsafe_allow_html=True)

    for item in prioritized:
        incident = item["incident"]
        st.markdown(f"""
        <div class="incident-card">
            <div>
                <div class="inc-title">{incident.incident_id} &mdash; {incident.location}</div>
                <div class="inc-meta">
                    {incident.disaster_type} &bull; Severity <b>{incident.severity}/5</b> &bull; Priority Score <b>{item["priority_score"]}</b>
                </div>
            </div>
            <div>{status_badge_html(incident.status)}</div>
        </div>
        """, unsafe_allow_html=True)


# ==================================================
# PAGE 2: EMERGENCY INCIDENTS
# ==================================================

elif selected_page == "Emergency Incidents":

    st.markdown(f"""
    <div class="editorial-panel" style="display:flex; justify-content:space-between; align-items:center; margin-top:16px; border-left: 6px solid #6C5CE7;">
        <div>
            <div class="panel-eyebrow">Validated Reports</div>
            <div class="panel-title" style="margin-bottom:2px;">Emergency Incident Dossiers</div>
            <div style="font-size:13.5px; color:#6B628A;">Verified field reports ranked by automated triage priority.</div>
        </div>
        <div style="text-align:right;">
            <div style="font-family:'Fraunces',serif; font-size:36px; font-weight:700; color:#FF6B6B; line-height:1;">{len(incidents)}</div>
            <div style="font-size:11px; text-transform:uppercase; letter-spacing:1px; color:#5E548E; font-weight:700;">Active Cases</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    incident_data = []
    for item in prioritized:
        incident = item["incident"]
        incident_data.append({
            "Incident ID": incident.incident_id,
            "Disaster Type": incident.disaster_type,
            "Location": incident.location,
            "Affected Families": incident.affected_families,
            "Injured People": incident.injured_people,
            "Severity": incident.severity,
            "Urgency": incident.urgency,
            "Accessibility": incident.accessibility,
            "Priority Score": item["priority_score"],
            "Status": incident.status
        })

    st.dataframe(pd.DataFrame(incident_data), hide_index=True, use_container_width=True)

    st.markdown('<div class="panel-eyebrow" style="margin-top:24px;">Case Breakdown</div><div class="panel-title">Priority Assessment Cards</div>', unsafe_allow_html=True)

    cols = st.columns(2)
    accent_colors = ["#6C5CE7", "#00B4A2", "#FF6B6B", "#FF9F1C"]
    for i, item in enumerate(prioritized):
        incident = item["incident"]
        accent = accent_colors[i % len(accent_colors)]
        with cols[i % 2]:
            st.markdown(f"""
            <div class="editorial-panel" style="border-top: 5px solid {accent};">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                    <div>
                        <div style="font-size:11px; font-weight:700; color:{accent}; letter-spacing:1px;">{incident.incident_id}</div>
                        <div style="font-family:'Fraunces',serif; font-size:20px; font-weight:700; color:#231942;">{incident.location}</div>
                    </div>
                    {status_badge_html(incident.status)}
                </div>
                <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:10px; background:#F7F5FF; border-radius:10px; padding:12px; margin-bottom:12px; text-align:center;">
                    <div><div style="font-size:10px;color:#5E548E;font-weight:700;">SEVERITY</div><div style="font-family:'Fraunces',serif;font-size:18px;font-weight:700;color:#231942;">{incident.severity}/5</div></div>
                    <div><div style="font-size:10px;color:#5E548E;font-weight:700;">URGENCY</div><div style="font-family:'Fraunces',serif;font-size:18px;font-weight:700;color:#231942;">{incident.urgency}/5</div></div>
                    <div><div style="font-size:10px;color:#5E548E;font-weight:700;">PRIORITY</div><div style="font-family:'Fraunces',serif;font-size:18px;font-weight:700;color:{accent};">{item["priority_score"]}</div></div>
                </div>
                <div style="font-size:13px; color:#3D2C68; line-height:1.7;">
                    <b>Disaster type:</b> {incident.disaster_type}<br>
                    <b>Resource required:</b> {incident.required_resource_type}<br>
                    <b>Remaining demand:</b> {incident.remaining_demand} units
                </div>
            </div>
            """, unsafe_allow_html=True)


# ==================================================
# PAGE 3: GEOGRAPHIC MONITORING
# ==================================================

elif selected_page == "Geographic Monitoring":

    st.markdown("""
    <div class="editorial-panel" style="margin-top:16px;">
        <div class="panel-eyebrow">Spatial View</div>
        <div class="panel-title">Geographic Emergency Monitoring</div>
        <div style="font-size:13.5px; color:#6B628A; margin-bottom:16px;">
            Simulated coordinates of reported emergency zones and rescue resource stations.
        </div>
    """, unsafe_allow_html=True)

    incident_data = [
        {"Incident": i.incident_id, "Location": i.location, "Latitude": i.latitude, "Longitude": i.longitude, "Status": i.status}
        for i in incidents
    ]
    incident_df = pd.DataFrame(incident_data)
    incident_gdf = gpd.GeoDataFrame(incident_df, geometry=gpd.points_from_xy(incident_df["Longitude"], incident_df["Latitude"]), crs="EPSG:4326")

    resource_data = [
        {"Resource": r.resource_id, "Latitude": r.latitude, "Longitude": r.longitude, "Type": r.resource_type}
        for r in resources
    ]
    resource_df = pd.DataFrame(resource_data)
    resource_gdf = gpd.GeoDataFrame(resource_df, geometry=gpd.points_from_xy(resource_df["Longitude"], resource_df["Latitude"]), crs="EPSG:4326")

    fig, ax = plt.subplots(figsize=(12, 6.2))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAF8FF")

    status_colors = {
        "ALLOCATED": "#00B4A2",
        "PARTIALLY ALLOCATED": "#FF9F1C",
        "UNALLOCATED": "#F43F5E"
    }

    for status, color in status_colors.items():
        subset = incident_gdf[incident_gdf["Status"] == status]
        if not subset.empty:
            subset.plot(ax=ax, color=color, markersize=175, label=status, edgecolor="white", linewidth=2)

    resource_gdf.plot(ax=ax, color="#6C5CE7", markersize=115, marker="^", label="RESCUE RESOURCES", edgecolor="white", linewidth=1.6)

    for _, row in incident_gdf.iterrows():
        ax.annotate(row["Incident"], (row.geometry.x, row.geometry.y), xytext=(8, 7), textcoords="offset points", fontsize=8.5, color="#231942", fontweight="bold")
    for _, row in resource_gdf.iterrows():
        ax.annotate(row["Resource"], (row.geometry.x, row.geometry.y), xytext=(7, -14), textcoords="offset points", fontsize=7.5, color="#6C5CE7")

    ax.set_xlabel("Longitude", color="#5E548E", fontsize=10)
    ax.set_ylabel("Latitude", color="#5E548E", fontsize=10)
    ax.tick_params(colors="#5E548E")
    for spine in ax.spines.values():
        spine.set_edgecolor("#E2DCF5")
    ax.grid(True, linestyle="--", color="#D8D2EE", alpha=0.7)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#E2DCF5", fontsize=9)

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    st.markdown("</div>", unsafe_allow_html=True)

    st.info("This is a simulated geographic point overview. It does not display actual road networks or live GPS positions.")

    st.markdown('<div class="panel-eyebrow" style="margin-top:16px;">Coordinates Directory</div><div class="panel-title">Incident Locations</div>', unsafe_allow_html=True)
    st.dataframe(incident_df.drop(columns=["Latitude", "Longitude"]), hide_index=True, use_container_width=True)


# ==================================================
# PAGE 4: RESOURCE ALLOCATION
# ==================================================

elif selected_page == "Resource Allocation":

    total_r = len(resources)
    assigned_r = sum(not r.available for r in resources)
    avail_r = sum(r.available for r in resources)

    st.markdown(f"""
    <div class="kpi-grid" style="grid-template-columns: repeat(3, 1fr);">
        <div class="kpi-card">
            <div class="kpi-label">Total Fleet Resources</div>
            <div class="kpi-value">{total_r}</div>
            <div class="kpi-note">Registered units in pool</div>
        </div>
        <div class="kpi-card amber">
            <div class="kpi-label">Resources Assigned</div>
            <div class="kpi-value">{assigned_r}</div>
            <div class="kpi-note">Currently dispatched</div>
        </div>
        <div class="kpi-card teal">
            <div class="kpi-label">Resources Available</div>
            <div class="kpi-value">{avail_r}</div>
            <div class="kpi-note">Ready for deployment</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="editorial-panel"><div class="panel-eyebrow">Dispatch Plan</div><div class="panel-title">Allocation Assignments</div>', unsafe_allow_html=True)
    if allocations:
        allocation_df = pd.DataFrame(allocations)
        display_columns = ["incident_id", "location", "resource_id", "resource_type", "allocated_units", "priority_score"]
        st.dataframe(allocation_df[display_columns], hide_index=True, use_container_width=True)
    else:
        st.warning("No resources were allocated.")
    st.markdown("</div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="editorial-panel"><div class="panel-eyebrow">Coverage</div><div class="panel-title">Incident Demand Status</div>', unsafe_allow_html=True)
        status_data = [
            {"Incident": i.incident_id, "Location": i.location, "Required": i.demand_units, "Allocated": i.allocated_units, "Remaining": i.remaining_demand, "Status": i.status}
            for i in incidents
        ]
        st.dataframe(pd.DataFrame(status_data), hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="editorial-panel"><div class="panel-eyebrow">Fleet Status</div><div class="panel-title">Rescue Resource Inventory</div>', unsafe_allow_html=True)
        resource_inventory = [
            {
                "Resource ID": r.resource_id,
                "Type": r.resource_type,
                "Capacity": r.capacity,
                "Availability": "Assigned" if not r.available else "Available",
                "Assigned To": ", ".join(r.assigned_incidents) if r.assigned_incidents else "-"
            }
            for r in resources
        ]
        st.dataframe(pd.DataFrame(resource_inventory), hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ==================================================
# PAGE 5: ROUTE RISK ANALYSIS
# ==================================================

elif selected_page == "Route Risk Analysis":

    if route_results:
        route_df = pd.DataFrame(route_results)
        accepted_count = sum(r["decision"] == "ACCEPT" for r in route_results)
        rejected_count = sum(r["decision"] == "REJECT" for r in route_results)

        st.markdown(f"""
        <div class="kpi-grid" style="grid-template-columns: repeat(3, 1fr);">
            <div class="kpi-card">
                <div class="kpi-label">Routes Evaluated</div>
                <div class="kpi-value">{len(route_results)}</div>
                <div class="kpi-note">Total path checks</div>
            </div>
            <div class="kpi-card teal">
                <div class="kpi-label">Accepted Routes</div>
                <div class="kpi-value">{accepted_count}</div>
                <div class="kpi-note">Risk score &le; 60</div>
            </div>
            <div class="kpi-card coral">
                <div class="kpi-label">Rejected Routes</div>
                <div class="kpi-value">{rejected_count}</div>
                <div class="kpi-note">High-risk paths blocked</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="editorial-panel"><div class="panel-eyebrow">Visual Assessment</div><div class="panel-title">Route Risk Scores (Threshold: 60)</div>', unsafe_allow_html=True)
        route_labels = [f'{r["resource_id"]} → {r["incident_id"]}' for r in route_results]
        risk_vals = [r["risk_score"] for r in route_results]
        colors = ["#00B4A2" if r["decision"] == "ACCEPT" else "#F43F5E" for r in route_results]

        fig, ax = plt.subplots(figsize=(11, 3.6))
        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")
        bars = ax.barh(route_labels, risk_vals, color=colors, height=0.52)
        ax.axvline(60, color="#231942", linestyle="--", linewidth=1.4, label="Max Safe Threshold (60)")
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, f"{w}", va="center", color="#231942", fontweight="bold", fontsize=9.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#E2DCF5")
        ax.spines["bottom"].set_color("#E2DCF5")
        ax.tick_params(colors="#5E548E", labelsize=9.5)
        ax.legend(frameon=False, fontsize=9)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="editorial-panel"><div class="panel-eyebrow">Detailed Log</div><div class="panel-title">Route Evaluation Table</div>', unsafe_allow_html=True)
        st.dataframe(route_df, hide_index=True, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.warning("No route evaluations available.")


# ==================================================
# PAGE 6: AGENT COMMUNICATION
# ==================================================

elif selected_page == "Agent Communication":

    performatives = [m["performative"] for m in messages]

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Total Messages</div>
            <div class="kpi-value">{len(messages)}</div>
            <div class="kpi-note">Exchanged records</div>
        </div>
        <div class="kpi-card amber">
            <div class="kpi-label">INFORM</div>
            <div class="kpi-value">{performatives.count("INFORM")}</div>
            <div class="kpi-note">Shared incident reports</div>
        </div>
        <div class="kpi-card teal">
            <div class="kpi-label">ACCEPT</div>
            <div class="kpi-value">{performatives.count("ACCEPT")}</div>
            <div class="kpi-note">Approved rescue routes</div>
        </div>
        <div class="kpi-card coral">
            <div class="kpi-label">REJECT</div>
            <div class="kpi-value">{performatives.count("REJECT")}</div>
            <div class="kpi-note">Declined high-risk paths</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="panel-eyebrow">Agent Transcript</div><div class="panel-title">Communication Timeline</div>', unsafe_allow_html=True)

    for index, message in enumerate(messages, start=1):
        st.markdown(f"""
        <div class="msg-card">
            <div class="msg-header">
                <div class="msg-route">
                    <span style="color:#6C5CE7; margin-right:8px;">#{index:02d}</span>
                    {message["sender"]} &nbsp;&rarr;&nbsp; {message["receiver"]}
                    &nbsp;&nbsp;{perf_badge_html(message["performative"])}
                </div>
                <div class="msg-time">{message["timestamp"]}</div>
            </div>
            <div class="msg-body">{message["content"]}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="editorial-panel" style="margin-top:20px;"><div class="panel-eyebrow">Reference</div><div class="panel-title">Communication Protocol</div>', unsafe_allow_html=True)
    protocol_data = [
        {"Message": "INFORM", "Purpose": "Share validated emergency information."},
        {"Message": "PROPOSE", "Purpose": "Propose a resource-to-incident assignment."},
        {"Message": "ACCEPT", "Purpose": "Approve a proposed rescue route."},
        {"Message": "REJECT", "Purpose": "Reject an unsuitable or high-risk route."}
    ]
    st.dataframe(pd.DataFrame(protocol_data), hide_index=True, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="custom-footer">
    <div><b style="color:#2B193D;">DISPATCH</b> &mdash; Intelligent Disaster Response System</div>
    <div>Multi-Agent Emergency Coordination &bull; OUSL &bull; Simulated Data</div>
</div>
""", unsafe_allow_html=True)