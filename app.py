
import streamlit as st
from src.sentiment_analysis import show_weather_fact_checker
from src.earthquake_monitoring import show_earthquake_monitoring
from src.tsunami_monitoring import show_tsunami_monitoring
from src.flood_prediction_analysis import show_flood_prediction

# ==========================================
# 0. PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="GeoShield AI • Bangladesh Multi-Hazard Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 1. COMPLETE MODERN UI CSS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    padding-top: 1.6rem;
    padding-bottom: 3.5rem;
    max-width: 1220px;
}

/* Modern Sidebar Styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #071222 0%, #0C1E36 100%);
    border-right: 1px solid rgba(125, 211, 252, 0.14);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
    padding-bottom: 1.5rem;
}

.sidebar-brand {
    background: rgba(56, 189, 248, 0.08);
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 14px;
}

.sidebar-brand-row {
    display: flex;
    align-items: center;
    gap: 10px;
}

.sidebar-logo {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, #0284C7 0%, #2563EB 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
    box-shadow: 0 6px 14px rgba(37, 99, 235, 0.4);
}

.sidebar-brand-title {
    font-size: 19px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    line-height: 1.15;
}

.sidebar-brand-sub {
    font-size: 11.5px;
    color: #94A3B8;
    margin-top: 2px;
}

.sidebar-section-label {
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #64748B;
    padding: 6px 8px 8px 8px;
}

/* Custom Radio Menu Pills in Sidebar */
[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 6px;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(148, 163, 184, 0.1);
    border-radius: 12px;
    padding: 10px 14px !important;
    margin: 0 !important;
    transition: all 0.18s ease;
    cursor: pointer;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: rgba(56, 189, 248, 0.12);
    border-color: rgba(56, 189, 248, 0.35);
    transform: translateX(2px);
}

[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
    background: linear-gradient(135deg, rgba(2, 132, 199, 0.28) 0%, rgba(37, 99, 235, 0.22) 100%);
    border-color: #38BDF8;
    box-shadow: 0 4px 14px rgba(2, 132, 199, 0.22);
}

[data-testid="stSidebar"] div[role="radiogroup"] label p {
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #E2E8F0 !important;
}

.sidebar-status-box {
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 12px;
    padding: 12px 14px;
    margin-top: 10px;
}

.sidebar-status-title {
    font-size: 12px;
    font-weight: 700;
    color: #34D399;
    display: flex;
    align-items: center;
    gap: 6px;
}

.sidebar-status-text {
    font-size: 11.5px;
    color: #94A3B8;
    margin-top: 3px;
}

/* Top Hero Banner */
.gs-hero {
    position: relative;
    background: radial-gradient(circle at 85% 15%, rgba(56, 189, 248, 0.25) 0%, transparent 45%),
                linear-gradient(135deg, #071324 0%, #0F294A 52%, #164272 100%);
    border: 1px solid rgba(125, 211, 252, 0.18);
    border-radius: 24px;
    padding: 40px 36px;
    text-align: center;
    margin-bottom: 24px;
    box-shadow: 0 22px 45px -18px rgba(7, 19, 36, 0.65);
}

.gs-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.35);
    color: #7DD3FC;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    padding: 6px 15px;
    border-radius: 999px;
    margin-bottom: 14px;
}

.gs-hero-title {
    font-size: 40px;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0 0 12px 0;
    letter-spacing: -0.025em;
    line-height: 1.15;
}

.gs-hero-title span {
    background: linear-gradient(90deg, #38BDF8, #93C5FD);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.gs-hero-desc {
    color: #CBD5E1;
    font-size: 15.5px;
    line-height: 1.65;
    max-width: 740px;
    margin: 0 auto;
}

/* KPI Strip */
.kpi-card {
    background: rgba(148, 163, 184, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 16px;
    padding: 18px 20px;
    text-align: center;
    transition: border-color 0.2s ease, transform 0.2s ease;
}

.kpi-card:hover {
    border-color: rgba(56, 189, 248, 0.5);
    transform: translateY(-2px);
}

.kpi-label {
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    margin-bottom: 6px;
}

.kpi-value {
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.01em;
}

/* Section Heading */
.gs-section-head {
    text-align: center;
    margin: 28px 0 22px 0;
}

.gs-section-head h2 {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 6px 0;
}

.gs-section-head p {
    font-size: 14.5px;
    color: #94A3B8;
    margin: 0;
}

/* Module Grid Card */
.gs-card {
    background: linear-gradient(180deg, rgba(148, 163, 184, 0.07) 0%, rgba(148, 163, 184, 0.03) 100%);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 18px;
    padding: 24px 22px;
    min-height: 178px;
    margin-bottom: 10px;
    transition: all 0.22s ease;
}

.gs-card:hover {
    border-color: #38BDF8;
    transform: translateY(-4px);
    box-shadow: 0 16px 30px -14px rgba(2, 132, 199, 0.4);
}

.gs-card-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}

.gs-icon-box {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.28);
}

.gs-tag {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #38BDF8;
    background: rgba(56, 189, 248, 0.1);
    padding: 4px 10px;
    border-radius: 999px;
}

.gs-card-title {
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 8px;
}

.gs-card-desc {
    font-size: 13.8px;
    color: #94A3B8;
    line-height: 1.55;
    margin: 0;
}

/* Action Buttons */
div.stButton > button {
    border-radius: 11px !important;
    height: 43px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    border: 1px solid rgba(56, 189, 248, 0.35) !important;
    background: rgba(2, 132, 199, 0.12) !important;
    transition: all 0.2s ease !important;
}

div.stButton > button:hover {
    background: linear-gradient(135deg, #0284C7 0%, #2563EB 100%) !important;
    color: #FFFFFF !important;
    border-color: transparent !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 18px -6px rgba(37, 99, 235, 0.55) !important;
}

/* Sub-page Top Bar */
.subpage-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(148, 163, 184, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 14px;
    padding: 12px 18px;
    margin-bottom: 18px;
}

.subpage-badge {
    font-size: 13px;
    font-weight: 700;
    color: #38BDF8;
}

/* Profile Card */
.profile-card {
    background: rgba(148, 163, 184, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 18px;
    padding: 26px;
}

/* Footer */
.gs-footer {
    text-align: center;
    color: #64748B;
    font-size: 12.5px;
    margin-top: 44px;
    padding-top: 18px;
    border-top: 1px solid rgba(148, 163, 184, 0.14);
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. NAVIGATION & ROUTING SETUP
# ==========================================
PAGES = [
    "Dashboard",
    "Rain & Flood Prediction",
    "Weather Fact Checker",
    "Tsunami Monitoring",
    "Earthquake Monitoring",
    "User Profile"
]

if "_pending_nav" in st.session_state:
    st.session_state["nav_radio"] = st.session_state.pop("_pending_nav")

if "nav_radio" not in st.session_state:
    st.session_state["nav_radio"] = "Dashboard"


def navigate_to(page_name: str):
    st.session_state["_pending_nav"] = page_name
    st.rerun()


# Modern Sidebar
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-row">
            <div class="sidebar-logo">🛡️</div>
            <div>
                <div class="sidebar-brand-title">GeoShield AI</div>
                <div class="sidebar-brand-sub">Multi-Hazard Intelligence</div>
            </div>
        </div>
    </div>
    <div class="sidebar-section-label">Workspace Menu</div>
    """, unsafe_allow_html=True)

    selected_page = st.radio(
        "Modules",
        PAGES,
        key="nav_radio",
        label_visibility="collapsed"
    )

    st.markdown("""
    <div class="sidebar-status-box">
        <div class="sidebar-status-title">● System Active</div>
        <div class="sidebar-status-text">Flood • Weather • Seismic • News AI</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 3. DASHBOARD VIEW
# ==========================================
if selected_page == "Dashboard":

    st.markdown("""
    <div class="gs-hero">
        <div class="gs-pill">🇧🇩 Bangladesh Multi-Hazard Prediction Suite</div>
        <h1 class="gs-hero-title">GeoShield AI <span>Intelligence Hub</span></h1>
        <p class="gs-hero-desc">
            Unified AI prediction and monitoring platform for flood risk, weather fact verification,
            and tsunami & earthquake monitoring across Bangladesh.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Active Modules</div><div class="kpi-value">5 Systems</div></div>',
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Prediction Engine</div><div class="kpi-value">AI + Live Web</div></div>',
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Coverage</div><div class="kpi-value">Bangladesh</div></div>',
            unsafe_allow_html=True
        )

    with c4:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Status</div><div class="kpi-value">🟢 Online</div></div>',
            unsafe_allow_html=True
        )

    st.markdown("""
    <div class="gs-section-head">
        <h2>Prediction & Monitoring Modules</h2>
        <p>Click any module below to launch its dedicated prediction or monitoring interface.</p>
    </div>
    """, unsafe_allow_html=True)

    MODULE_CARDS = [
        {
            "icon": "🌊",
            "tag": "Flood AI",
            "title": "Rain & Flood Prediction",
            "desc": "Predict regional flood risks and rainfall impacts using the FloodGuard prediction model.",
            "target": "Rain & Flood Prediction"
        },
        {
            "icon": "🌦️",
            "tag": "Weather AI",
            "title": "Weather Fact Checker",
            "desc": "Verify weather alerts, storm rumors, and forecasts against official meteorological data.",
            "target": "Weather Fact Checker"
        },
        {
            "icon": "🌊",
            "tag": "Coastal AI",
            "title": "Tsunami Monitoring",
            "desc": "Track coastal seismic indicators and explore real-time tsunami monitoring insights.",
            "target": "Tsunami Monitoring"
        },
        {
            "icon": "🌍",
            "tag": "Seismic AI",
            "title": "Earthquake Monitoring",
            "desc": "Inspect earthquake activity, locations, magnitudes, and regional tremor records.",
            "target": "Earthquake Monitoring"
        },
        {
            "icon": "👤",
            "tag": "Account",
            "title": "User Profile",
            "desc": "Manage your region preferences, alert settings, and workspace profile.",
            "target": "User Profile"
        }
    ]

    for row_start in range(0, len(MODULE_CARDS), 3):
        cols = st.columns(3)

        for idx, col in enumerate(cols):
            card_idx = row_start + idx

            if card_idx < len(MODULE_CARDS):
                item = MODULE_CARDS[card_idx]

                with col:
                    st.markdown(f"""
                    <div class="gs-card">
                        <div class="gs-card-top">
                            <div class="gs-icon-box">{item["icon"]}</div>
                            <span class="gs-tag">{item["tag"]}</span>
                        </div>
                        <div class="gs-card-title">{item["title"]}</div>
                        <p class="gs-card-desc">{item["desc"]}</p>
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button(
                        f"Launch {item['title']} →",
                        key=f"launch_btn_{card_idx}",
                        use_container_width=True
                    ):
                        navigate_to(item["target"])

        st.write("")


# ==========================================
# 4. SUB-PAGE WRAPPER & MODULE EXECUTION
# ==========================================
else:
    top_left, top_right = st.columns([6, 1.5])

    with top_left:
        st.markdown(f"""
        <div class="subpage-bar">
            <span class="subpage-badge">📍 GeoShield AI / {selected_page}</span>
        </div>
        """, unsafe_allow_html=True)

    with top_right:
        if st.button("← Dashboard", key="back_to_dash", use_container_width=True):
            navigate_to("Dashboard")

    if selected_page == "Rain & Flood Prediction":
        show_flood_prediction()

    elif selected_page == "Weather Fact Checker":
        show_weather_fact_checker()

    elif selected_page == "Tsunami Monitoring":
        show_tsunami_monitoring()

    elif selected_page == "Earthquake Monitoring":
        show_earthquake_monitoring()

    elif selected_page == "User Profile":
        from src.user_profile import show_user_profile
        show_user_profile()
