# ── Hamro Swasthya AI — Multi-page router ────────────────────────────────────
# IMPORTANT: This file is re-executed on EVERY page navigation.
# Do NOT put any st.sidebar or st.markdown calls here — they will
# appear multiple times (once per navigation event).
# All page content lives in the individual page files.
import streamlit as st
import os
import sys

st.set_page_config(
    page_title="🏥 Hamro Swasthya AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

_frontend_dir = os.path.dirname(os.path.abspath(__file__))
if _frontend_dir not in sys.path:
    sys.path.insert(0, _frontend_dir)

from styles import inject_global_css
inject_global_css()

# ── Sidebar brand — injected via pure CSS so it renders exactly once ──────────
# We piggy-back on the ::before pseudo-element of the sidebar nav container.
st.markdown("""
<style>
/* Brand block pinned above the nav links using CSS — no Python st.sidebar call */
[data-testid="stSidebarNav"] {
  padding-top: 0 !important;
}
[data-testid="stSidebarNav"]::before {
  content: "🏥  Hamro Swasthya AI";
  display: block;
  font-family: 'Poppins', sans-serif;
  font-weight: 800;
  font-size: 1.0rem;
  color: #38BDF8;
  text-align: center;
  padding: 22px 12px 6px;
  letter-spacing: .01em;
}
[data-testid="stSidebarNav"]::after {
  content: "Rural Healthcare · Nepal 🇳🇵";
  display: block;
  font-size: .68rem;
  color: #475569;
  text-align: center;
  letter-spacing: .06em;
  text-transform: uppercase;
  padding: 0 12px 14px;
  border-bottom: 1px solid #1E3A5F;
  margin-bottom: 6px;
}
/* Hide Streamlit's own deploy/logo header to prevent duplication */
[data-testid="stSidebarHeader"] {
  display: none !important;
}
</style>
""", unsafe_allow_html=True)

# ── Multi-page navigation ─────────────────────────────────────────────────────
pages = {
    "🏠 Dashboard": [
        st.Page("dashboard.py",      title="Home",                   icon="🏠"),
        st.Page("health_history.py", title="Health History",         icon="📜"),
    ],
    "🤖 AI Diagnostics": [
        st.Page("symptom_checker.py",  title="Symptom Checker",      icon="🩺"),
        st.Page("skin_detector.py",    title="Skin Disease Analyzer", icon="🔬"),
        st.Page("ai_chat.py",          title="AI Health Chat",        icon="💬"),
    ],
    "🩺 Care & Assistance": [
        st.Page("voice_assistant.py",   title="Voice Assistant",     icon="🎙️"),
        st.Page("medicine_reminder.py", title="Medicine Reminders",  icon="⏰"),
    ],
    "🚨 Emergency": [
        st.Page("emergency_alert.py", title="Emergency SOS",         icon="🚨"),
    ],
}

pg = st.navigation(pages)
pg.run()
# pg.run() hands off entirely to the active page — nothing below runs.
