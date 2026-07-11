"""
Global CSS theme injected into every Streamlit page.
Call inject_global_css() at the top of each page file.
"""
import streamlit as st

THEME_CSS = """
<style>
/* ── Google Fonts ─────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Poppins:wght@600;700;800&display=swap');

/* ── Root palette ─────────────────────────────────────────────────────────── */
:root {
  /* Core brand */
  --sky:        #0EA5E9;
  --sky-dk:     #0284C7;
  --sky-lt:     #E0F2FE;
  --teal:       #0D9488;
  --teal-lt:    #CCFBF1;
  --violet:     #7C3AED;
  --violet-lt:  #EDE9FE;
  --rose:       #E11D48;
  --rose-lt:    #FFE4E6;
  --amber:      #D97706;
  --amber-lt:   #FEF3C7;
  --emerald:    #059669;
  --emerald-lt: #D1FAE5;
  --indigo:     #4F46E5;
  --indigo-lt:  #E0E7FF;
  --pink:       #DB2777;
  --pink-lt:    #FCE7F3;
  --orange:     #EA580C;
  --orange-lt:  #FFEDD5;

  /* Surfaces */
  --bg:         #F0F4F8;
  --surface:    #FFFFFF;
  --surface2:   #F8FAFC;
  --border:     #E2E8F0;
  --text:       #0F172A;
  --text-2:     #334155;
  --text-muted: #64748B;

  /* Misc */
  --radius:     16px;
  --radius-sm:  10px;
  --shadow:     0 4px 24px rgba(0,0,0,.06);
  --shadow-lg:  0 12px 40px rgba(0,0,0,.12);
}

/* ── App shell ────────────────────────────────────────────────────────────── */
html, body, [class*="css"] {
  font-family: 'Inter', sans-serif !important;
  color: var(--text) !important;
}
.stApp { background: var(--bg) !important; }

/* ── Sidebar ──────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0F172A 0%, #1E293B 60%, #0F2744 100%) !important;
  border-right: 1px solid #1E3A5F !important;
}
[data-testid="stSidebar"] * { color: #94A3B8 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #E2E8F0 !important; }

/* Hide the default Streamlit app logo / deploy button in sidebar header */
[data-testid="stSidebarHeader"] { display: none !important; }
[data-testid="stSidebarHeader"] + div { padding-top: 0 !important; }

/* Sidebar brand block — shown once at the top via navigation label area */
[data-testid="stSidebarNav"]::before {
  content: '';
  display: block;
  height: 0;
}

/* Ensure the nav section groups have clean spacing */
[data-testid="stSidebarNav"] { padding-top: 8px !important; }
[data-testid="stSidebar"] > div:first-child { padding-top: 0 !important; }

/* sidebar nav links */
[data-testid="stSidebarNav"] a {
  border-radius: 10px !important;
  padding: 8px 12px !important;
  margin: 2px 0 !important;
  transition: all .2s !important;
}
[data-testid="stSidebarNav"] a:hover {
  background: rgba(14,165,233,.18) !important;
  color: #38BDF8 !important;
}
[data-testid="stSidebarNav"] a[aria-selected="true"],
[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: linear-gradient(90deg,rgba(14,165,233,.25),rgba(124,58,237,.15)) !important;
  color: #38BDF8 !important;
  border-left: 3px solid #38BDF8 !important;
}

/* ── Hero banners ─────────────────────────────────────────────────────────── */
.hs-hero {
  border-radius: var(--radius);
  padding: 44px 40px;
  color: #fff;
  margin-bottom: 28px;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #0EA5E9 0%, #7C3AED 60%, #0F172A 100%);
}
.hs-hero-teal {
  background: linear-gradient(135deg, #0D9488 0%, #0EA5E9 55%, #1E293B 100%);
}
.hs-hero-rose {
  background: linear-gradient(135deg, #E11D48 0%, #7C3AED 55%, #0F172A 100%);
}
.hs-hero-violet {
  background: linear-gradient(135deg, #7C3AED 0%, #4F46E5 55%, #0F172A 100%);
}
.hs-hero-amber {
  background: linear-gradient(135deg, #D97706 0%, #EA580C 55%, #0F172A 100%);
}
.hs-hero-emerald {
  background: linear-gradient(135deg, #059669 0%, #0D9488 55%, #1E293B 100%);
}

/* Hero pattern overlay */
.hs-hero::before {
  content: '';
  position: absolute; inset: 0;
  background:
    radial-gradient(circle at 20% 50%, rgba(255,255,255,.08) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(255,255,255,.06) 0%, transparent 40%);
  pointer-events: none;
}
.hs-hero h1 {
  font-family: 'Poppins', sans-serif;
  font-size: 2.2rem;
  font-weight: 800;
  margin: 0 0 10px;
  line-height: 1.2;
  text-shadow: 0 2px 12px rgba(0,0,0,.3);
}
.hs-hero p { font-size: 1.05rem; opacity: .9; margin: 0; line-height: 1.6; }
.hs-hero-badge {
  display: inline-flex; align-items: center; gap: 6px;
  background: rgba(255,255,255,.15);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255,255,255,.25);
  border-radius: 999px;
  padding: 4px 14px;
  font-size: .8rem;
  font-weight: 600;
  letter-spacing: .04em;
  margin-bottom: 14px;
}

/* ── Glass cards ──────────────────────────────────────────────────────────── */
.hs-card {
  background: var(--surface);
  border-radius: var(--radius);
  padding: 22px 26px;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  margin-bottom: 16px;
  transition: transform .2s ease, box-shadow .2s ease;
}
.hs-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-lg);
}

/* Accent-left variants */
.hs-card-sky     { border-left: 4px solid var(--sky); }
.hs-card-teal    { border-left: 4px solid var(--teal); }
.hs-card-violet  { border-left: 4px solid var(--violet); }
.hs-card-rose    { border-left: 4px solid var(--rose); }
.hs-card-amber   { border-left: 4px solid var(--amber); }
.hs-card-emerald { border-left: 4px solid var(--emerald); }
.hs-card-indigo  { border-left: 4px solid var(--indigo); }
.hs-card-pink    { border-left: 4px solid var(--pink); }
.hs-card-orange  { border-left: 4px solid var(--orange); }

/* Gradient-tinted cards */
.hs-card-grad-sky     { background: linear-gradient(135deg,#F0F9FF,#fff); border-left: 4px solid var(--sky); }
.hs-card-grad-teal    { background: linear-gradient(135deg,#F0FDFA,#fff); border-left: 4px solid var(--teal); }
.hs-card-grad-violet  { background: linear-gradient(135deg,#F5F3FF,#fff); border-left: 4px solid var(--violet); }
.hs-card-grad-rose    { background: linear-gradient(135deg,#FFF1F2,#fff); border-left: 4px solid var(--rose); }
.hs-card-grad-amber   { background: linear-gradient(135deg,#FFFBEB,#fff); border-left: 4px solid var(--amber); }
.hs-card-grad-emerald { background: linear-gradient(135deg,#ECFDF5,#fff); border-left: 4px solid var(--emerald); }

/* ── Stat pills ───────────────────────────────────────────────────────────── */
.hs-stat {
  background: var(--surface);
  border-radius: var(--radius);
  padding: 20px 18px;
  text-align: center;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  transition: transform .2s ease, box-shadow .2s ease;
  position: relative;
  overflow: hidden;
}
.hs-stat::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: var(--accent-color, var(--sky));
  border-radius: 3px 3px 0 0;
}
.hs-stat:hover { transform: translateY(-4px); box-shadow: var(--shadow-lg); }
.hs-stat .icon  { font-size: 1.8rem; margin-bottom: 6px; }
.hs-stat .val   { font-size: 1.9rem; font-weight: 800; line-height: 1; margin-bottom: 4px; }
.hs-stat .lbl   { font-size: .78rem; color: var(--text-muted); font-weight: 500; text-transform: uppercase; letter-spacing: .05em; }

/* ── Feature cards ────────────────────────────────────────────────────────── */
.feature-card {
  background: var(--surface);
  border-radius: var(--radius);
  padding: 24px;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  height: 100%;
  transition: all .25s ease;
  position: relative;
  overflow: hidden;
}
.feature-card:hover { transform: translateY(-5px); box-shadow: var(--shadow-lg); }
.feature-card .fc-icon {
  font-size: 2.4rem;
  margin-bottom: 12px;
  display: block;
}
.feature-card .fc-title {
  font-family: 'Poppins', sans-serif;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 8px;
}
.feature-card .fc-desc {
  font-size: .87rem;
  color: var(--text-muted);
  line-height: 1.6;
}
.feature-card .fc-tag {
  position: absolute;
  top: 12px; right: 12px;
  font-size: .7rem;
  font-weight: 700;
  padding: 2px 10px;
  border-radius: 999px;
  letter-spacing: .04em;
}

/* ── Section titles ───────────────────────────────────────────────────────── */
.hs-section {
  font-family: 'Poppins', sans-serif;
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--text);
  margin: 28px 0 14px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.hs-section::after {
  content: '';
  flex: 1;
  height: 2px;
  background: linear-gradient(90deg, var(--border), transparent);
  border-radius: 2px;
}

/* ── Badges ───────────────────────────────────────────────────────────────── */
.badge {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 3px 12px;
  border-radius: 999px;
  font-size: .76rem;
  font-weight: 700;
  letter-spacing: .02em;
}
.badge-sky     { background: var(--sky-lt);     color: var(--sky-dk); }
.badge-teal    { background: var(--teal-lt);    color: var(--teal); }
.badge-violet  { background: var(--violet-lt);  color: var(--violet); }
.badge-rose    { background: var(--rose-lt);    color: var(--rose); }
.badge-amber   { background: var(--amber-lt);   color: var(--amber); }
.badge-emerald { background: var(--emerald-lt); color: var(--emerald); }
.badge-indigo  { background: var(--indigo-lt);  color: var(--indigo); }
.badge-pink    { background: var(--pink-lt);    color: var(--pink); }
.badge-orange  { background: var(--orange-lt);  color: var(--orange); }

/* legacy aliases used by existing pages */
.badge-blue   { background: var(--sky-lt);     color: var(--sky-dk); }
.badge-red    { background: var(--rose-lt);    color: var(--rose); }
.badge-green  { background: var(--emerald-lt); color: var(--emerald); }
.badge-yellow { background: var(--amber-lt);   color: var(--amber); }
.badge-purple { background: var(--violet-lt);  color: var(--violet); }

/* ── Chat bubbles ─────────────────────────────────────────────────────────── */
.chat-user {
  background: linear-gradient(135deg, var(--sky) 0%, var(--violet) 100%);
  color: #fff;
  border-radius: 20px 20px 4px 20px;
  padding: 12px 18px;
  max-width: 75%;
  margin: 6px 0 6px auto;
  font-size: .93rem;
  box-shadow: 0 3px 12px rgba(14,165,233,.3);
  line-height: 1.55;
}
.chat-bot {
  background: var(--surface);
  color: var(--text);
  border-radius: 20px 20px 20px 4px;
  padding: 12px 18px;
  max-width: 80%;
  margin: 6px 0 6px auto;
  font-size: .93rem;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  line-height: 1.55;
}

/* ── Progress bars ────────────────────────────────────────────────────────── */
.bar-wrap { background: #E2E8F0; border-radius: 999px; height: 10px; overflow: hidden; }
.bar-sky     { height: 10px; border-radius: 999px; background: linear-gradient(90deg, var(--sky), var(--violet)); }
.bar-teal    { height: 10px; border-radius: 999px; background: linear-gradient(90deg, var(--teal), var(--sky)); }
.bar-rose    { height: 10px; border-radius: 999px; background: linear-gradient(90deg, var(--rose), var(--orange)); }
.bar-amber   { height: 10px; border-radius: 999px; background: linear-gradient(90deg, var(--amber), var(--orange)); }
.bar-emerald { height: 10px; border-radius: 999px; background: linear-gradient(90deg, var(--emerald), var(--teal)); }

/* legacy */
.conf-bar-wrap { background: #E2E8F0; border-radius: 999px; height: 10px; }
.conf-bar-fill { height: 10px; border-radius: 999px;
  background: linear-gradient(90deg, var(--sky), var(--emerald)); }

/* ── Alert boxes ──────────────────────────────────────────────────────────── */
.alert-critical {
  background: linear-gradient(135deg, #FFF1F2, #FFE4E6);
  border: 2px solid #FECDD3;
  border-left: 5px solid var(--rose);
  border-radius: var(--radius-sm);
  padding: 16px 20px;
}
.alert-urgent {
  background: linear-gradient(135deg, #FFFBEB, #FEF3C7);
  border: 2px solid #FDE68A;
  border-left: 5px solid var(--amber);
  border-radius: var(--radius-sm);
  padding: 16px 20px;
}
.alert-success {
  background: linear-gradient(135deg, #ECFDF5, #D1FAE5);
  border: 2px solid #A7F3D0;
  border-left: 5px solid var(--emerald);
  border-radius: var(--radius-sm);
  padding: 16px 20px;
}
.alert-info {
  background: linear-gradient(135deg, #F0F9FF, #E0F2FE);
  border: 2px solid #BAE6FD;
  border-left: 5px solid var(--sky);
  border-radius: var(--radius-sm);
  padding: 16px 20px;
}

/* ── Step / pipeline indicator ────────────────────────────────────────────── */
.pipeline-step {
  background: var(--surface);
  border-radius: var(--radius-sm);
  padding: 16px;
  text-align: center;
  border: 1px solid var(--border);
  box-shadow: var(--shadow);
  transition: all .2s;
}
.pipeline-step:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); }
.pipeline-step .ps-icon  { font-size: 1.8rem; margin-bottom: 6px; }
.pipeline-step .ps-label { font-size: .78rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
.pipeline-step .ps-num   { font-size: .7rem; color: var(--text-muted); margin-top: 2px; }

/* ── Streamlit component overrides ───────────────────────────────────────── */
/* Buttons */
.stButton > button {
  border-radius: 10px !important;
  font-weight: 600 !important;
  font-size: .92rem !important;
  transition: all .2s ease !important;
  letter-spacing: .01em !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--sky) 0%, var(--violet) 100%) !important;
  border: none !important;
  color: #fff !important;
  box-shadow: 0 4px 16px rgba(14,165,233,.4) !important;
}
.stButton > button[kind="primary"]:hover {
  transform: translateY(-2px) scale(1.01) !important;
  box-shadow: 0 8px 24px rgba(14,165,233,.5) !important;
}
.stButton > button[kind="secondary"] {
  background: var(--surface) !important;
  border: 1.5px solid var(--border) !important;
  color: var(--text-2) !important;
}
.stButton > button[kind="secondary"]:hover {
  border-color: var(--sky) !important;
  color: var(--sky) !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
  border-radius: 10px !important;
  border: 1.5px solid var(--border) !important;
  background: #fff !important;
  font-size: .93rem !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
  border-color: var(--sky) !important;
  box-shadow: 0 0 0 3px rgba(14,165,233,.15) !important;
  outline: none !important;
}

/* Metrics */
.stMetric {
  background: var(--surface) !important;
  border-radius: var(--radius-sm) !important;
  padding: 16px 20px !important;
  box-shadow: var(--shadow) !important;
  border: 1px solid var(--border) !important;
}
.stMetric label { color: var(--text-muted) !important; font-size: .8rem !important; font-weight: 600 !important; }
[data-testid="metric-container"] > div:first-child { color: var(--sky) !important; font-size: 1.7rem !important; font-weight: 800 !important; }

/* Expanders */
div[data-testid="stExpander"] {
  border-radius: var(--radius-sm) !important;
  border: 1px solid var(--border) !important;
  background: var(--surface) !important;
  box-shadow: var(--shadow) !important;
  overflow: hidden !important;
}
div[data-testid="stExpander"] > details > summary {
  font-weight: 600 !important;
  color: var(--text) !important;
}

/* Alerts */
.stAlert { border-radius: 10px !important; }

/* Tabs */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
  background: var(--surface2) !important;
  border-radius: 10px !important;
  padding: 4px !important;
  gap: 2px !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
  border-radius: 8px !important;
  font-weight: 600 !important;
  color: var(--text-muted) !important;
  padding: 8px 20px !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
  background: var(--surface) !important;
  color: var(--sky) !important;
  box-shadow: var(--shadow) !important;
}

/* ── Page fade-in ─────────────────────────────────────────────────────────── */
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}
.main .block-container {
  animation: fadeUp .4s ease;
  padding-top: 1.5rem !important;
}

/* ── Custom scrollbar ─────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #94A3B8; }

/* ── Divider ──────────────────────────────────────────────────────────────── */
.gradient-divider {
  height: 3px;
  border-radius: 3px;
  background: linear-gradient(90deg, var(--sky), var(--violet), var(--teal));
  margin: 20px 0;
  border: none;
}

/* ── Footer ───────────────────────────────────────────────────────────────── */
.hs-footer {
  text-align: center;
  color: var(--text-muted);
  font-size: .8rem;
  padding: 16px 0 8px;
  border-top: 1px solid var(--border);
  margin-top: 32px;
}
</style>
"""


def inject_global_css() -> None:
    """Injects the global CSS theme into the current Streamlit page."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)
