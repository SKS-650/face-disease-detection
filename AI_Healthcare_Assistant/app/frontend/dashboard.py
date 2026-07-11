"""
🏠 Home Dashboard — renders when user clicks "Home" in the sidebar.
"""
import os
import sys

import streamlit as st

_frontend_dir = os.path.dirname(os.path.abspath(__file__))
if _frontend_dir not in sys.path:
    sys.path.insert(0, _frontend_dir)

from styles import inject_global_css

inject_global_css()

# ── Hero banner ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero" style="padding:52px 44px 44px;">
  <div class="hs-hero-badge">🏥 &nbsp;AI Healthcare · Nepal</div>
  <h1>🌿 Hamro Swasthya AI</h1>
  <p>
    Empowering <strong>Rural Nepal</strong> with intelligent, localised healthcare —<br>
    available <em>offline</em>, in Nepali, on any device. No hospital needed nearby. 🇳🇵
  </p>
  <div style="margin-top:20px;display:flex;gap:12px;flex-wrap:wrap;">
    <span style="background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.3);
                 border-radius:8px;padding:6px 16px;font-size:.88rem;font-weight:600;">
      🤖 GPT-Powered Chat
    </span>
    <span style="background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.3);
                 border-radius:8px;padding:6px 16px;font-size:.88rem;font-weight:600;">
      ✅ Fully Offline-Ready
    </span>
    <span style="background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.3);
                 border-radius:8px;padding:6px 16px;font-size:.88rem;font-weight:600;">
      🎙️ Nepali Voice Support
    </span>
    <span style="background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.3);
                 border-radius:8px;padding:6px 16px;font-size:.88rem;font-weight:600;">
      🔒 Private · No Cloud
    </span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Quick stats row ───────────────────────────────────────────────────────────
stats = [
    ("🩺", "45+",  "Disease Classes",   "#0EA5E9"),
    ("🔬", "19",   "Skin Categories",   "#7C3AED"),
    ("🌐", "2",    "Voice Languages",   "#059669"),
    ("🔒", "100%", "Private & Offline", "#D97706"),
    ("🤖", "GPT",  "AI Chat Engine",    "#E11D48"),
]

stat_cols = st.columns(5)
for col, (icon, val, lbl, color) in zip(stat_cols, stats):
    with col:
        st.markdown(f"""
        <div class="hs-stat" style="--accent-color:{color}">
          <div class="icon">{icon}</div>
          <div class="val" style="color:{color};">{val}</div>
          <div class="lbl">{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Feature cards ─────────────────────────────────────────────────────────────
st.markdown('<div class="hs-section">✨ Features</div>', unsafe_allow_html=True)

features = [
    {
        "icon": "🩺", "title": "AI Symptom Checker",
        "desc": "Describe your symptoms in Nepali or English. Our Random Forest model instantly predicts possible conditions and gives localised, actionable guidance.",
        "tag": "🤖 ML Model",   "tag_bg": "#DBEAFE", "tag_fg": "#1D4ED8",
        "accent": "#0EA5E9",    "card_bg": "linear-gradient(135deg,#F0F9FF 0%,#fff 100%)",
    },
    {
        "icon": "🔬", "title": "Skin Disease Analyzer",
        "desc": "Upload or capture a photo. MobileNetV3 deep-learning model classifies 19 skin conditions including Melanoma, Eczema, and Fungal infections.",
        "tag": "🧠 Deep Learning", "tag_bg": "#EDE9FE", "tag_fg": "#6D28D9",
        "accent": "#7C3AED",       "card_bg": "linear-gradient(135deg,#F5F3FF 0%,#fff 100%)",
    },
    {
        "icon": "💬", "title": "AI Health Chat",
        "desc": "Ask anything health-related — powered by GPT with a Nepali-aware medical system prompt. Evidence-based answers in seconds, even offline.",
        "tag": "💡 GPT Powered", "tag_bg": "#D1FAE5", "tag_fg": "#065F46",
        "accent": "#059669",     "card_bg": "linear-gradient(135deg,#ECFDF5 0%,#fff 100%)",
    },
    {
        "icon": "🎙️", "title": "Voice Assistant",
        "desc": "Speak in Nepali. The system transcribes, translates, analyses symptoms, and replies with a warm Nepali voice response — no literacy required.",
        "tag": "🎤 STT + TTS", "tag_bg": "#FEF3C7", "tag_fg": "#92400E",
        "accent": "#D97706",   "card_bg": "linear-gradient(135deg,#FFFBEB 0%,#fff 100%)",
    },
    {
        "icon": "⏰", "title": "Medicine Reminders",
        "desc": "Schedule daily medication reminders with dosage and frequency. Stored locally in SQLite — no cloud, no subscription, no privacy concerns.",
        "tag": "📱 Offline DB", "tag_bg": "#FCE7F3", "tag_fg": "#9D174D",
        "accent": "#DB2777",    "card_bg": "linear-gradient(135deg,#FDF2F8 0%,#fff 100%)",
    },
    {
        "icon": "🚨", "title": "Emergency SOS",
        "desc": "One-tap broadcast to nearby health posts and district hospitals. AI triage engine assesses critical/urgent/routine severity before dispatching.",
        "tag": "🔴 Emergency", "tag_bg": "#FEE2E2", "tag_fg": "#991B1B",
        "accent": "#E11D48",   "card_bg": "linear-gradient(135deg,#FFF1F2 0%,#fff 100%)",
    },
]

row1 = st.columns(3)
row2 = st.columns(3)
all_cols = list(row1) + list(row2)

for col, f in zip(all_cols, features):
    with col:
        st.markdown(f"""
        <div class="feature-card"
             style="background:{f['card_bg']};border-left:4px solid {f['accent']};">
          <span class="fc-tag"
                style="background:{f['tag_bg']};color:{f['tag_fg']};">{f['tag']}</span>
          <span class="fc-icon">{f['icon']}</span>
          <div class="fc-title">{f['title']}</div>
          <div class="fc-desc">{f['desc']}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Mission & Approach ────────────────────────────────────────────────────────
st.markdown('<div class="hs-section">🎯 Mission & Approach</div>', unsafe_allow_html=True)

m1, m2, m3 = st.columns(3)
with m1:
    st.markdown("""
    <div class="hs-card hs-card-grad-rose" style="padding:24px;">
      <div style="font-size:2rem;margin-bottom:10px;">🌏</div>
      <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#E11D48;
                  margin-bottom:10px;">The Problem</div>
      <p style="color:#475569;font-size:.9rem;line-height:1.7;margin:0;">
        Over <strong>80% of Nepal's population</strong> lives in rural areas with limited
        access to doctors, diagnostic labs, or timely medical advice. Language barriers make
        the situation worse for those who only speak Nepali or local dialects.
      </p>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown("""
    <div class="hs-card hs-card-grad-sky" style="padding:24px;">
      <div style="font-size:2rem;margin-bottom:10px;">🤖</div>
      <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#0EA5E9;
                  margin-bottom:10px;">Our Solution</div>
      <p style="color:#475569;font-size:.9rem;line-height:1.7;margin:0;">
        An <strong>offline-first AI assistant</strong> combining classical ML (Random Forest),
        computer vision (MobileNetV3), GPT conversational AI, Nepali TTS/STT, and a local
        SQLite health record — all on one low-cost device.
      </p>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown("""
    <div class="hs-card hs-card-grad-emerald" style="padding:24px;">
      <div style="font-size:2rem;margin-bottom:10px;">🚀</div>
      <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#059669;
                  margin-bottom:10px;">The Impact</div>
      <p style="color:#475569;font-size:.9rem;line-height:1.7;margin:0;">
        Instant triage, symptom analysis, and emergency dispatch — reducing
        <strong>response time from hours to seconds</strong>. Built specifically for
        Nepal's rural healthcare workers and community health volunteers.
      </p>
    </div>
    """, unsafe_allow_html=True)

# ── How It Works ──────────────────────────────────────────────────────────────
st.markdown('<div class="hs-section">⚡ How It Works</div>', unsafe_allow_html=True)

steps = [
    ("1️⃣", "Describe Symptoms",  "Type, speak, or tap your symptoms in Nepali or English.",          "#0EA5E9"),
    ("2️⃣", "AI Analysis",         "Our ML and NLP engines analyse patterns and identify conditions.", "#7C3AED"),
    ("3️⃣", "Get Guidance",        "Receive clear, actionable first-aid advice and recommendations.", "#059669"),
    ("4️⃣", "Emergency Dispatch",  "If critical, one-tap SOS broadcasts to the nearest health post.", "#E11D48"),
]

step_cols = st.columns(4)
for col, (num, title, desc, color) in zip(step_cols, steps):
    with col:
        st.markdown(f"""
        <div style="background:#fff;border-radius:14px;padding:20px 16px;text-align:center;
                    border:1px solid #E2E8F0;box-shadow:0 4px 20px rgba(0,0,0,.06);
                    border-top:4px solid {color};">
          <div style="font-size:1.8rem;margin-bottom:10px;">{num}</div>
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:{color};
                      margin-bottom:8px;font-size:.95rem;">{title}</div>
          <div style="color:#64748B;font-size:.85rem;line-height:1.6;">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Quick Navigation ──────────────────────────────────────────────────────────
st.markdown('<div class="hs-section">🔗 Quick Navigation</div>', unsafe_allow_html=True)

nav_items = [
    ("🩺", "Symptom Checker",   "Analyze your symptoms now",   "#0EA5E9", "#F0F9FF"),
    ("💬", "AI Health Chat",    "Ask a health question",       "#7C3AED", "#F5F3FF"),
    ("⏰", "Medicine Reminder", "Add a medication schedule",   "#D97706", "#FFFBEB"),
    ("🚨", "Emergency SOS",     "Broadcast an emergency alert","#E11D48", "#FFF1F2"),
]

nav_cols = st.columns(4)
for col, (icon, title, desc, color, bg) in zip(nav_cols, nav_items):
    with col:
        st.markdown(f"""
        <div style="background:{bg};border:1.5px solid {color}33;border-radius:14px;
                    padding:18px 16px;text-align:center;
                    box-shadow:0 2px 12px rgba(0,0,0,.05);">
          <div style="font-size:1.9rem;margin-bottom:8px;">{icon}</div>
          <div style="font-weight:700;color:{color};font-size:.95rem;margin-bottom:4px;">
            {title}
          </div>
          <div style="color:#64748B;font-size:.8rem;">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-footer">
  🏥 Hamro Swasthya AI &nbsp;·&nbsp; National AI Hackathon 2026 &nbsp;·&nbsp;
  SPN Empire Team &nbsp;·&nbsp; Built with ❤️ for Rural Healthcare in Nepal 🇳🇵
</div>
""", unsafe_allow_html=True)
