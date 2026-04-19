"""
app.py
------
InstaGuard AI — Professional Social Media Threat Detection Dashboard
Built with Streamlit | Clean, minimal, data-driven SaaS UI
"""

import time
import re
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from spam_detector import SpamDetector
from risk_engine import calculate_risk

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="InstaGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Root variables ── */
:root {
    --bg:        #0E1117;
    --primary:   #4A90E2;
    --danger:    #FF4B4B;
    --warning:   #F0A500;
    --success:   #2EA043;
    --text:      #E6EDF3;
    --muted:     #8B949E;
    --radius:    16px;
    --transition: all 0.3s ease-in-out;
}

/* ── Global resets ── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer { visibility: hidden; }
header { background-color: transparent !important; }
.stDeployButton { display: none; }

/* ── Sidebar Toggle Buttons Fix ── */
/* This ensures the 'open sidebar' button is visible when collapsed */
[data-testid="stSidebarCollapsedControl"] {
    background-color: rgba(255, 255, 255, 0.05) !important;
    backdrop-filter: blur(10px) !important;
    border-radius: 0 12px 12px 0 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-left: none !important;
    transition: var(--transition) !important;
    padding: 5px !important;
}
[data-testid="stSidebarCollapsedControl"]:hover {
    background-color: rgba(74, 144, 226, 0.15) !important;
    border-color: rgba(74, 144, 226, 0.3) !important;
}

/* ── App background with Soft Blur Mesh ── */
.stApp {
    background: 
        radial-gradient(circle at 10% 20%, rgba(74, 144, 226, 0.1) 0%, transparent 40%),
        radial-gradient(circle at 90% 80%, rgba(74, 144, 226, 0.05) 0%, transparent 40%),
        #0E1117 !important;
    background-attachment: fixed !important;
}

/* ── Sidebar (Glass) ── */
[data-testid="stSidebar"] {
    background: rgba(14, 17, 23, 0.6) !important;
    backdrop-filter: blur(15px) !important;
    -webkit-backdrop-filter: blur(15px) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
}
[data-testid="stSidebar"] * {
    color: var(--text) !important;
}
[data-testid="stSidebarNav"] { display: none; }

/* ── Sidebar Close Button ── */
[data-testid="stSidebar"] [data-testid="stBaseButton-header"] {
    background-color: rgba(255, 255, 255, 0.05) !important;
    border-radius: 10px !important;
    margin-right: 10px !important;
}

/* ── Cards (Glassmorphism) ── */
.ig-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: var(--radius);
    padding: 28px 24px;
    margin-bottom: 24px;
    transition: var(--transition);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}
.ig-card:hover {
    transform: translateY(-4px);
    background: rgba(255, 255, 255, 0.05);
    border-color: rgba(255, 255, 255, 0.15);
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
}
.ig-card-danger  { border-top: 2px solid var(--danger) !important; }
.ig-card-warning { border-top: 2px solid var(--warning) !important; }
.ig-card-success { border-top: 2px solid var(--success) !important; }
.ig-card-primary { border-top: 2px solid var(--primary) !important; }

/* ── Page header ── */
.ig-page-title {
    font-size: 2.2rem;
    font-weight: 700;
    color: var(--text);
    letter-spacing: -0.5px;
    margin-bottom: 8px;
    line-height: 1.2;
}
.ig-page-sub {
    font-size: 1rem;
    color: var(--muted);
    font-weight: 400;
    margin-bottom: 24px;
}

/* ── Stat pills ── */
.ig-pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}
.ig-pill-danger  { background: rgba(255,75,75,0.15);  color: var(--danger);  }
.ig-pill-warning { background: rgba(240,165,0,0.15);  color: var(--warning); }
.ig-pill-success { background: rgba(46,160,67,0.15);  color: var(--success); }

/* ── Risk score badge ── */
.ig-score-badge {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100px;
    height: 100px;
    border-radius: 50%;
    margin: 0 auto 16px;
    font-size: 1.8rem;
    font-weight: 700;
    backdrop-filter: blur(8px);
}
.ig-score-danger  { background: rgba(255,75,75,0.1);  border: 2px solid var(--danger);  color: var(--danger);  box-shadow: 0 0 15px rgba(255,75,75,0.2); }
.ig-score-warning { background: rgba(240,165,0,0.1);  border: 2px solid var(--warning); color: var(--warning); box-shadow: 0 0 15px rgba(240,165,0,0.2); }
.ig-score-safe    { background: rgba(46,160,67,0.1);  border: 2px solid var(--success); color: var(--success); box-shadow: 0 0 15px rgba(46,160,67,0.2); }

/* ── Feed item ── */
.ig-feed-item {
    padding: 16px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    display: flex;
    align-items: flex-start;
    gap: 12px;
    transition: var(--transition);
}
.ig-feed-item:last-child { border-bottom: none; }
.ig-feed-item:hover { background: rgba(255,255,255,0.02); border-radius: 12px; padding: 16px 12px; }
.ig-feed-meta { font-size: 0.82rem; color: var(--muted); margin-top: 4px; }
.ig-feed-main { font-size: 0.95rem; color: var(--text); font-weight: 500; }

/* ── Top risky user row ── */
.ig-user-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    transition: var(--transition);
}
.ig-user-row:last-child { border-bottom: none; }
.ig-user-name { font-weight: 600; color: var(--text); font-size: 0.95rem; }
.ig-score-chip {
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.80rem;
    font-weight: 700;
}

/* ── Section label ── */
.ig-section-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 16px;
    opacity: 0.8;
}

/* ── Reason bullets ── */
.ig-reason {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 10px 0;
    font-size: 0.9rem;
    color: var(--text);
    border-bottom: 1px solid rgba(255,255,255,0.05);
    line-height: 1.4;
}
.ig-reason:last-child { border-bottom: none; }
.ig-reason-icon { flex-shrink: 0; margin-top: 2px; }

/* ── Empty state ── */
.ig-empty {
    text-align: center;
    padding: 80px 20px;
    color: var(--muted);
}
.ig-empty-icon { font-size: 3.5rem; margin-bottom: 20px; opacity: 0.8; }
.ig-empty-title { font-size: 1.2rem; font-weight: 600; color: var(--text); margin-bottom: 8px; }
.ig-empty-sub   { font-size: 0.9rem; line-height: 1.5; }

/* ── Streamlit widget overrides (Glass Form) ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: rgba(0, 0, 0, 0.2) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: var(--text) !important;
    border-radius: 12px !important;
    transition: var(--transition) !important;
    backdrop-filter: blur(5px);
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px rgba(74,144,226,0.2) !important;
    background: rgba(0, 0, 0, 0.3) !important;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 20px !important;
    padding: 12px 24px !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    transition: var(--transition) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    background: rgba(74, 144, 226, 0.1) !important;
    backdrop-filter: blur(4px);
    color: var(--primary) !important;
}
.stButton > button:hover {
    transform: scale(1.02) !important;
    background: rgba(74, 144, 226, 0.2) !important;
    border-color: rgba(74, 144, 226, 0.4) !important;
    box-shadow: 0 8px 20px rgba(74,144,226,0.15) !important;
    color: var(--primary) !important;
}
.stButton > button:active {
    transform: scale(0.98) !important;
}
/* Primary Button Override */
.stButton > button[kind="primary"] {
    background: var(--primary) !important;
    color: #ffffff !important;
    border: none !important;
}
.stButton > button[kind="primary"]:hover {
    background: #3a7bc8 !important;
}

/* ── Progress bar ── */
.stProgress > div > div > div {
    transition: width 1s ease-in-out !important;
    border-radius: 50px !important;
}

/* ── Metrics (Glass) ── */
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.02) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: var(--radius) !important;
    padding: 20px 24px !important;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1) !important;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.82rem !important; }
[data-testid="stMetricValue"] { color: var(--text) !important; font-weight: 700 !important; font-size: 2rem !important; }

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.05) !important; margin: 2rem 0 !important; }

/* ── Sidebar radio ── */
[data-testid="stRadio"] > div { gap: 8px !important; }
[data-testid="stRadio"] label {
    padding: 10px 16px !important;
    border-radius: 12px !important;
    cursor: pointer !important;
    transition: var(--transition) !important;
    color: var(--muted) !important;
    font-weight: 500 !important;
}
[data-testid="stRadio"] label:hover { background: rgba(255,255,255,0.04) !important; color: var(--text) !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] { border-radius: var(--radius) !important; overflow: hidden; border: 1px solid rgba(255,255,255,0.08); }

/* ── Checkbox ── */
[data-testid="stCheckbox"] label { color: var(--text) !important; }

/* ── Fade-in page animation ── */
@keyframes fadeInLoad {
    from { opacity: 0; transform: translateY(20px); filter: blur(4px); }
    to   { opacity: 1; transform: translateY(0);    filter: blur(0);   }
}
.main .block-container { animation: fadeInLoad 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_detector():
    return SpamDetector()


def status_color(status: str) -> str:
    return {"High Risk": "#FF4B4B", "Suspicious": "#F0A500", "Safe": "#2EA043"}.get(status, "#8B949E")


def status_pill(status: str) -> str:
    cls = {"High Risk": "danger", "Suspicious": "warning", "Safe": "success"}.get(status, "")
    return f'<span class="ig-pill ig-pill-{cls}">{status}</span>'


def score_badge(score: int, status: str) -> str:
    cls = {"High Risk": "danger", "Suspicious": "warning", "Safe": "safe"}.get(status, "safe")
    return f'<div class="ig-score-badge ig-score-{cls}">{score}</div>'


def score_chip(score: int, status: str) -> str:
    col_map = {"High Risk": "rgba(255,75,75,0.15); color:#FF4B4B",
               "Suspicious": "rgba(240,165,0,0.15); color:#F0A500",
               "Safe":       "rgba(46,160,67,0.15);  color:#2EA043"}
    style = col_map.get(status, "rgba(139,148,158,0.15); color:#8B949E")
    return f'<span class="ig-score-chip" style="background:{style}">{score}</span>'


def progress_color(score: int) -> str:
    if score >= 60:
        return "#FF4B4B"
    elif score >= 30:
        return "#F0A500"
    return "#2EA043"


def render_divider():
    st.markdown("<hr>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
        <div style="padding:16px 0 20px">
            <div style="font-size:1.5rem;font-weight:700;color:#E6EDF3;letter-spacing:-0.5px">
                🛡️ InstaGuard AI
            </div>
            <div style="font-size:0.78rem;color:#8B949E;margin-top:4px;letter-spacing:0.3px">
                THREAT DETECTION PLATFORM
            </div>
        </div>
    """, unsafe_allow_html=True)

    render_divider()

    page = st.radio(
        "Navigation",
        ["🏠  Dashboard", "⚡  Threat Intelligence", "📊  Analytics"],
        label_visibility="collapsed",
    )

    render_divider()

    total = len(st.session_state.history)
    high_risk = sum(1 for h in st.session_state.history if h["status"] == "High Risk")
    avg_score = (
        sum(h["risk_score"] for h in st.session_state.history) / total if total else 0
    )

    st.markdown(f"""
        <div style="padding:4px 0">
            <div class="ig-section-label">Session Stats</div>
            <div style="display:flex;justify-content:space-between;margin-bottom:8px">
                <span style="color:#8B949E;font-size:0.85rem">Analyzed</span>
                <span style="color:#E6EDF3;font-weight:600">{total}</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin-bottom:8px">
                <span style="color:#8B949E;font-size:0.85rem">High Risk</span>
                <span style="color:#FF4B4B;font-weight:600">{high_risk}</span>
            </div>
            <div style="display:flex;justify-content:space-between">
                <span style="color:#8B949E;font-size:0.85rem">Avg Score</span>
                <span style="color:#E6EDF3;font-weight:600">{avg_score:.1f}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    render_divider()

    st.markdown("""
        <div style="padding:4px 0">
            <div style="display:flex;align-items:center;gap:8px;font-size:0.82rem;color:#8B949E">
                <span style="color:#2EA043">●</span> System Online
            </div>
            <div style="font-size:0.78rem;color:#8B949E;margin-top:6px">v2.0.0 · ML + Rule Engine</div>
        </div>
    """, unsafe_allow_html=True)


detector = load_detector()
page_key = page.split("  ")[-1]   # strip emoji prefix


# ─────────────────────────────────────────────────────────────────────────────
# PAGE 1: DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
if page_key == "Dashboard":

    st.markdown('<div class="ig-page-title">InstaGuard AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="ig-page-sub">AI-powered Social Media Risk Detection System</div>', unsafe_allow_html=True)
    render_divider()

    left, right = st.columns([1.15, 1], gap="large")

    # ── INPUT PANEL ──────────────────────────────────────────────────────────
    with left:
        # Profile Input Card
        st.markdown('<div class="ig-card ig-card-primary">', unsafe_allow_html=True)
        st.markdown('<div class="ig-section-label">Target Profile</div>', unsafe_allow_html=True)
        username = st.text_input(
            "Username",
            placeholder="e.g. @john_doe123",
            key="username_input",
        )
        comment = st.text_area(
            "Recent Comment / Post Caption",
            placeholder="Paste a recent comment or post to analyze for spam patterns…",
            height=120,
            key="comment_input",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        # Account Metrics Card
        st.markdown('<div class="ig-card">', unsafe_allow_html=True)
        st.markdown('<div class="ig-section-label">Account Metrics</div>', unsafe_allow_html=True)

        mc1, mc2 = st.columns(2)
        with mc1:
            followers   = st.number_input("Followers",     min_value=0, value=0, step=1, key="followers")
            posts       = st.number_input("Posts",         min_value=0, value=0, step=1, key="posts")
            has_bio     = st.checkbox("Has Bio",           value=True,  key="has_bio")
        with mc2:
            following   = st.number_input("Following",     min_value=0, value=0, step=1, key="following")
            avg_likes   = st.number_input("Avg Likes",     min_value=0, value=0, step=1, key="avg_likes")
            has_pic     = st.checkbox("Has Profile Picture", value=True, key="has_pic")

        st.markdown("</div>", unsafe_allow_html=True)

        # Analyze Button — centered
        btn_col = st.columns([1, 2, 1])[1]
        with btn_col:
            analyze = st.button("🔍  Analyze Account", use_container_width=True, type="primary")

    # ── RESULTS PANEL ────────────────────────────────────────────────────────
    with right:
        if analyze:
            if not username.strip():
                st.error("⚠️  Please enter a username before analyzing.")
            else:
                with st.spinner("Analyzing behavior patterns…"):
                    time.sleep(0.9)

                    spam_prob = detector.analyze(comment)
                    risk_score, status, reasons = calculate_risk(
                        username, followers, following, posts,
                        avg_likes, has_bio, has_pic, spam_prob,
                    )

                # Store in history
                st.session_state.history.append({
                    "timestamp":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "username":   username.strip().lstrip("@"),
                    "risk_score": risk_score,
                    "status":     status,
                    "spam_prob":  spam_prob,
                    "followers":  followers,
                    "following":  following,
                    "posts":      posts,
                })

                # ── Result Card ──────────────────────────────────────────
                border_variant = (
                    "ig-card-danger"  if status == "High Risk"  else
                    "ig-card-warning" if status == "Suspicious" else
                    "ig-card-success"
                )
                st.markdown(f'<div class="ig-card {border_variant}">', unsafe_allow_html=True)
                st.markdown('<div class="ig-section-label">Analysis Results</div>', unsafe_allow_html=True)

                # Score badge
                st.markdown(score_badge(risk_score, status), unsafe_allow_html=True)
                st.markdown(
                    f'<p style="text-align:center;color:#8B949E;font-size:0.78rem;margin-bottom:20px">RISK SCORE / 100</p>',
                    unsafe_allow_html=True,
                )

                # Metrics row
                m1, m2 = st.columns(2)
                m1.metric("Spam Probability", f"{spam_prob:.1f}%")
                m2.metric(
                    "Threat Level",
                    status,
                    delta=f"{risk_score}/100",
                    delta_color="inverse" if status != "Safe" else "normal",
                )

                # Coloured progress bar
                bar_color = progress_color(risk_score)
                st.markdown(
                    f"""
                    <div style="margin:16px 0 6px">
                        <div style="height:8px;border-radius:50px;background:#21262D">
                            <div style="width:{risk_score}%;height:100%;border-radius:50px;
                                        background:{bar_color};
                                        transition:width 1.2s cubic-bezier(0.4,0,0.2,1)">
                            </div>
                        </div>
                        <div style="display:flex;justify-content:space-between;
                                    font-size:0.72rem;color:#8B949E;margin-top:4px">
                            <span>0 — Safe</span><span>30 — Suspicious</span><span>60 — High Risk</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("</div>", unsafe_allow_html=True)

                # ── Why Risky? Card ──────────────────────────────────────
                st.markdown('<div class="ig-card">', unsafe_allow_html=True)
                label = "Why this account is risky?" if status != "Safe" else "Risk Analysis"
                st.markdown(f'<div class="ig-section-label">{label}</div>', unsafe_allow_html=True)

                icon_map = {"High Risk": "🔴", "Suspicious": "🟡", "Safe": "🟢"}
                reason_icon = icon_map[status]

                reasons_html = ""
                for r in reasons:
                    reasons_html += f"""
                        <div class="ig-reason">
                            <span class="ig-reason-icon">{reason_icon}</span>
                            <span>{r}</span>
                        </div>
                    """
                st.markdown(reasons_html, unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

        else:
            # Idle state — show last result or welcome
            if st.session_state.history:
                last = st.session_state.history[-1]
                sc = last["risk_score"]
                st.markdown(f'<div class="ig-card">', unsafe_allow_html=True)
                st.markdown('<div class="ig-section-label">Last Analysis</div>', unsafe_allow_html=True)
                st.markdown(
                    f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0">
                        <span style="color:#E6EDF3;font-weight:600">@{last['username']}</span>
                        {status_pill(last['status'])}
                    </div>
                    <div style="color:#8B949E;font-size:0.82rem">{last['timestamp']}</div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.markdown("""
                    <div class="ig-card" style="text-align:center;padding:48px 24px">
                        <div style="font-size:2.5rem;margin-bottom:16px">🛡️</div>
                        <div style="font-size:1rem;font-weight:600;color:#E6EDF3;margin-bottom:8px">
                            Ready to Analyze
                        </div>
                        <div style="font-size:0.85rem;color:#8B949E">
                            Enter a username and account details,<br>then click Analyze Account.
                        </div>
                    </div>
                """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE 2: THREAT INTELLIGENCE
# ─────────────────────────────────────────────────────────────────────────────
elif page_key == "Threat Intelligence":

    st.markdown('<div class="ig-page-title">Threat Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="ig-page-sub">Live surveillance feed and high-risk target tracking</div>', unsafe_allow_html=True)
    render_divider()

    if not st.session_state.history:
        st.markdown("""
            <div class="ig-empty">
                <div class="ig-empty-icon">📭</div>
                <div class="ig-empty-title">No Activity Yet</div>
                <div class="ig-empty-sub">Analyze accounts on the Dashboard to populate the threat feed.</div>
            </div>
        """, unsafe_allow_html=True)
    else:
        df = pd.DataFrame(st.session_state.history)
        high_risk_count = len(df[df["status"] == "High Risk"])
        suspicious_count = len(df[df["status"] == "Suspicious"])
        avg_score = df["risk_score"].mean()

        # ── Top Metrics ──────────────────────────────────────────────────
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Analyzed",   len(df))
        m2.metric("High Risk",        high_risk_count,   delta=f"{high_risk_count/len(df)*100:.0f}%",  delta_color="inverse")
        m3.metric("Suspicious",       suspicious_count,  delta=f"{suspicious_count/len(df)*100:.0f}%", delta_color="off")
        m4.metric("Avg Threat Score", f"{avg_score:.1f}")

        render_divider()

        feed_col, top_col = st.columns([1.6, 1], gap="large")

        # ── Live Feed ────────────────────────────────────────────────────
        with feed_col:
            st.markdown('<div class="ig-section-label">Live Threat Feed</div>', unsafe_allow_html=True)
            st.markdown('<div class="ig-card">', unsafe_allow_html=True)

            recent = df.tail(10).iloc[::-1]
            for _, row in recent.iterrows():
                icon  = "⚠️" if row["status"] == "High Risk" else ("👁️" if row["status"] == "Suspicious" else "✅")
                color = status_color(row["status"])
                st.markdown(
                    f"""
                    <div class="ig-feed-item">
                        <span style="font-size:1.1rem">{icon}</span>
                        <div>
                            <div class="ig-feed-main">
                                <span style="color:{color};font-weight:700">@{row['username']}</span>
                                &nbsp;flagged as&nbsp;
                                <span style="color:{color}">{row['status']}</span>
                                &nbsp;· Score: <strong>{row['risk_score']}</strong>
                            </div>
                            <div class="ig-feed-meta">{row['timestamp']} · Spam: {row['spam_prob']:.1f}%</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("</div>", unsafe_allow_html=True)

        # ── Top Risky Users ───────────────────────────────────────────────
        with top_col:
            st.markdown('<div class="ig-section-label">Highest Threat Targets</div>', unsafe_allow_html=True)
            st.markdown('<div class="ig-card ig-card-danger">', unsafe_allow_html=True)

            top5 = df.sort_values("risk_score", ascending=False).head(5).drop_duplicates("username")
            for rank, (_, row) in enumerate(top5.iterrows(), 1):
                chip = score_chip(row["risk_score"], row["status"])
                st.markdown(
                    f"""
                    <div class="ig-user-row">
                        <div>
                            <span style="color:#8B949E;font-size:0.78rem;margin-right:8px">#{rank}</span>
                            <span class="ig-user-name">@{row['username']}</span>
                        </div>
                        {chip}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("</div>", unsafe_allow_html=True)

            # Threat breakdown mini-chart
            st.markdown('<div class="ig-section-label" style="margin-top:20px">Threat Breakdown</div>', unsafe_allow_html=True)
            status_counts = df["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]

            COLOR_MAP = {"High Risk": "#FF4B4B", "Suspicious": "#F0A500", "Safe": "#2EA043"}
            fig_pie = px.pie(
                status_counts,
                names="Status",
                values="Count",
                color="Status",
                color_discrete_map=COLOR_MAP,
                hole=0.55,
            )
            fig_pie.update_traces(textinfo="percent+label", textfont_size=11)
            fig_pie.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#8B949E",
                showlegend=False,
                margin=dict(t=10, b=0, l=0, r=0),
                height=220,
            )
            st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})


# ─────────────────────────────────────────────────────────────────────────────
# PAGE 3: ANALYTICS
# ─────────────────────────────────────────────────────────────────────────────
elif page_key == "Analytics":

    st.markdown('<div class="ig-page-title">Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="ig-page-sub">Risk distributions, score trends, and session insights</div>', unsafe_allow_html=True)
    render_divider()

    if not st.session_state.history:
        st.markdown("""
            <div class="ig-empty">
                <div class="ig-empty-icon">📊</div>
                <div class="ig-empty-title">No Data Available</div>
                <div class="ig-empty-sub">
                    Analyze at least one account on the Dashboard<br>to generate analytics.
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        df = pd.DataFrame(st.session_state.history)
        total        = len(df)
        high_risk    = len(df[df["status"] == "High Risk"])
        suspicious   = len(df[df["status"] == "Suspicious"])
        safe_count   = len(df[df["status"] == "Safe"])
        avg_score    = df["risk_score"].mean()
        avg_spam     = df["spam_prob"].mean()

        # ── Summary Metrics ───────────────────────────────────────────────
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Total Analyzed",   total)
        m2.metric("High Risk",        high_risk,  delta=f"{high_risk/total*100:.0f}%",  delta_color="inverse")
        m3.metric("Suspicious",       suspicious, delta=f"{suspicious/total*100:.0f}%", delta_color="off")
        m4.metric("Safe",             safe_count, delta=f"{safe_count/total*100:.0f}%", delta_color="normal")
        m5.metric("Avg Risk Score",   f"{avg_score:.1f}")

        render_divider()

        # ── Row 1: Distribution + Trend ───────────────────────────────────
        c1, c2 = st.columns(2, gap="large")

        with c1:
            st.markdown('<div class="ig-section-label">Risk Distribution</div>', unsafe_allow_html=True)
            status_counts = df["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            COLOR_MAP = {"High Risk": "#FF4B4B", "Suspicious": "#F0A500", "Safe": "#2EA043"}

            fig_bar = px.bar(
                status_counts,
                x="Status",
                y="Count",
                color="Status",
                color_discrete_map=COLOR_MAP,
                text="Count",
            )
            fig_bar.update_traces(textposition="outside", marker_line_width=0, width=0.45)
            fig_bar.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#8B949E",
                showlegend=False,
                xaxis=dict(showgrid=False, color="#8B949E", title=""),
                yaxis=dict(showgrid=True,  gridcolor="#21262D", color="#8B949E", title="Count"),
                margin=dict(t=20, b=20, l=0, r=0),
                height=280,
            )
            st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

        with c2:
            st.markdown('<div class="ig-section-label">Risk Score Trend</div>', unsafe_allow_html=True)
            df_indexed = df.reset_index(drop=True)
            df_indexed["#"] = df_indexed.index + 1

            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=df_indexed["#"],
                y=df_indexed["risk_score"],
                mode="lines+markers",
                line=dict(color="#4A90E2", width=2),
                marker=dict(size=6, color="#4A90E2"),
                fill="tozeroy",
                fillcolor="rgba(74,144,226,0.08)",
                name="Risk Score",
                hovertemplate="<b>@%{customdata}</b><br>Score: %{y}<extra></extra>",
                customdata=df_indexed["username"],
            ))
            fig_line.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#8B949E",
                showlegend=False,
                xaxis=dict(showgrid=False, color="#8B949E", title="Analysis #"),
                yaxis=dict(showgrid=True, gridcolor="#21262D", range=[0, 105],
                           color="#8B949E", title="Score"),
                margin=dict(t=20, b=20, l=0, r=0),
                height=280,
            )
            # Threshold lines
            for y_val, label, col in [(30, "Suspicious", "#F0A500"), (60, "High Risk", "#FF4B4B")]:
                fig_line.add_hline(
                    y=y_val, line_dash="dot",
                    line_color=col, opacity=0.5,
                    annotation_text=label,
                    annotation_font_color=col,
                    annotation_font_size=10,
                )
            st.plotly_chart(fig_line, use_container_width=True, config={"displayModeBar": False})

        render_divider()

        # ── Row 2: Spam prob distribution + Score histogram ───────────────
        c3, c4 = st.columns(2, gap="large")

        with c3:
            st.markdown('<div class="ig-section-label">Spam Probability Distribution</div>', unsafe_allow_html=True)
            fig_hist = px.histogram(
                df,
                x="spam_prob",
                nbins=10,
                color_discrete_sequence=["#4A90E2"],
            )
            fig_hist.update_traces(marker_line_width=0)
            fig_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#8B949E",
                showlegend=False,
                xaxis=dict(showgrid=False, color="#8B949E", title="Spam Probability (%)"),
                yaxis=dict(showgrid=True, gridcolor="#21262D", color="#8B949E", title="Count"),
                margin=dict(t=20, b=20, l=0, r=0),
                height=250,
            )
            st.plotly_chart(fig_hist, use_container_width=True, config={"displayModeBar": False})

        with c4:
            st.markdown('<div class="ig-section-label">Risk Score Histogram</div>', unsafe_allow_html=True)
            fig_risk_hist = px.histogram(
                df,
                x="risk_score",
                nbins=10,
                color_discrete_sequence=["#FF4B4B"],
            )
            fig_risk_hist.update_traces(marker_line_width=0)
            fig_risk_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#8B949E",
                showlegend=False,
                xaxis=dict(showgrid=False, color="#8B949E", title="Risk Score"),
                yaxis=dict(showgrid=True, gridcolor="#21262D", color="#8B949E", title="Count"),
                margin=dict(t=20, b=20, l=0, r=0),
                height=250,
            )
            st.plotly_chart(fig_risk_hist, use_container_width=True, config={"displayModeBar": False})

        render_divider()

        # ── Recent Targets Table ──────────────────────────────────────────
        st.markdown('<div class="ig-section-label">Recent Analysis Log</div>', unsafe_allow_html=True)
        display_df = (
            df[["timestamp", "username", "followers", "following", "risk_score", "spam_prob", "status"]]
            .tail(10)
            .iloc[::-1]
            .rename(columns={
                "timestamp":  "Timestamp",
                "username":   "Username",
                "followers":  "Followers",
                "following":  "Following",
                "risk_score": "Risk Score",
                "spam_prob":  "Spam %",
                "status":     "Status",
            })
        )
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
        )
