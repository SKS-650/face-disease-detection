"""
📜 Patient Health History — timeline with analytics.
"""
import os
import sys
import streamlit as st

_frontend_dir = os.path.dirname(os.path.abspath(__file__))
if _frontend_dir not in sys.path:
    sys.path.insert(0, _frontend_dir)

from styles import inject_global_css

inject_global_css()

# Import DB layer from project root
_project_root = os.path.dirname(os.path.dirname(_frontend_dir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

try:
    from app.database.database import get_all_consultations
    records = get_all_consultations()
except Exception as e:
    st.error(f"⚠️ Could not read database: {e}")
    records = []

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero hs-hero-violet" style="padding:36px 40px;">
  <div class="hs-hero-badge">📜 &nbsp;Health Records</div>
  <h1>📜 Patient Health History</h1>
  <p>All AI consultations from this device — stored <b>locally in SQLite</b>.<br>
  No cloud upload. Complete offline privacy. 🔒</p>
</div>
""", unsafe_allow_html=True)

# ── Computed stats ────────────────────────────────────────────────────────────
total    = len(records)
critical = sum(1 for r in records if r.get("urgency_level", "").upper() == "CRITICAL")
urgent   = sum(1 for r in records if r.get("urgency_level", "").upper() == "URGENT")
routine  = sum(1 for r in records if r.get("urgency_level", "").upper() == "ROUTINE")
avg_conf = (
    round(sum(r.get("confidence_score") or 0 for r in records) / total * 100)
    if total else 0
)

# ── Stats row ─────────────────────────────────────────────────────────────────
s1, s2, s3, s4, s5 = st.columns(5)
for col, icon, val, lbl, color in [
    (s1, "📋", str(total),       "Total Consultations", "#0EA5E9"),
    (s2, "🔴", str(critical),    "Critical Cases",      "#E11D48"),
    (s3, "🟡", str(urgent),      "Urgent Cases",        "#D97706"),
    (s4, "🟢", str(routine),     "Routine Cases",       "#059669"),
    (s5, "🎯", f"{avg_conf}%",   "Avg Confidence",      "#7C3AED"),
]:
    with col:
        st.markdown(f"""
        <div class="hs-stat" style="--accent-color:{color}">
          <div class="icon">{icon}</div>
          <div class="val" style="color:{color};">{val}</div>
          <div class="lbl">{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

if not records:
    st.markdown("""
    <div class="hs-card" style="text-align:center;padding:64px 24px;">
      <div style="font-size:3.5rem;margin-bottom:14px;">📋</div>
      <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#334155;
                  margin-bottom:10px;">No Consultations Yet</div>
      <div style="color:#94A3B8;font-size:.92rem;max-width:380px;margin:0 auto;">
        Use the <b>🩺 Symptom Checker</b> or <b>🎙️ Voice Assistant</b>
        to generate AI consultations — they will appear here automatically.
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Filter row ────────────────────────────────────────────────────────────────
st.markdown('<div class="hs-section">🔍 Filter & Search</div>', unsafe_allow_html=True)

fc1, fc2, fc3 = st.columns([2, 2, 1])
with fc1:
    urgency_filter = st.multiselect(
        "Filter by urgency level:",
        ["CRITICAL", "URGENT", "ROUTINE"],
        default=["CRITICAL", "URGENT", "ROUTINE"],
    )
with fc2:
    search_term = st.text_input(
        "Search by condition:",
        placeholder="🔍 e.g., Influenza, Fever, Typhoid…",
    )
with fc3:
    sort_order = st.selectbox(
        "Sort by:",
        ["🆕 Newest First", "🔴 Severity"],
    )

# Apply filters
filtered = [
    r for r in records
    if r.get("urgency_level", "ROUTINE").upper() in urgency_filter
    and (not search_term or search_term.lower() in r.get("ai_predicted_condition", "").lower())
]

# Sort
if "Severity" in sort_order:
    priority = {"CRITICAL": 0, "URGENT": 1, "ROUTINE": 2}
    filtered.sort(key=lambda r: priority.get(r.get("urgency_level", "ROUTINE").upper(), 2))

# ── Result count badge ────────────────────────────────────────────────────────
st.markdown(f"""
<div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
  <span class="badge badge-sky">📅 {len(filtered)} records shown</span>
  {('<span class="badge badge-amber">🔍 Filtered</span>' if len(filtered) < total else '')}
</div>
""", unsafe_allow_html=True)

# ── URGENCY config ────────────────────────────────────────────────────────────
URGENCY_CFG = {
    "CRITICAL": {"bg": "#FFF1F2", "border": "#E11D48", "icon": "🔴", "badge": "badge-rose",   "bar": "bar-rose"},
    "URGENT":   {"bg": "#FFFBEB", "border": "#D97706", "icon": "🟡", "badge": "badge-amber",  "bar": "bar-amber"},
    "ROUTINE":  {"bg": "#ECFDF5", "border": "#059669", "icon": "🟢", "badge": "badge-emerald","bar": "bar-emerald"},
}

# ── Timeline entries ──────────────────────────────────────────────────────────
for entry in filtered:
    urg = entry.get("urgency_level", "ROUTINE").upper()
    cfg = URGENCY_CFG.get(urg, URGENCY_CFG["ROUTINE"])
    condition  = entry.get("ai_predicted_condition", "Unknown")
    ts         = entry.get("timestamp", "—")
    conf       = entry.get("confidence_score") or 0.0
    conf_pct   = int(conf * 100)

    label = f"{cfg['icon']} {ts}  ·  **{condition}**  ·  {urg}"
    with st.expander(label, expanded=(urg == "CRITICAL")):
        d1, d2 = st.columns(2)

        with d1:
            st.markdown(f"""
            <div class="hs-card {
                'hs-card-grad-rose' if urg=='CRITICAL' else
                'hs-card-grad-amber' if urg=='URGENT' else
                'hs-card-grad-emerald'
            }" style="padding:16px 18px;">
              <div style="font-size:.72rem;font-weight:700;color:{cfg['border']};
                          text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px;">
                🏥 Condition
              </div>
              <div style="font-family:'Poppins',sans-serif;font-weight:800;font-size:1.1rem;
                          color:#0F172A;margin-bottom:12px;">{condition}</div>

              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
                <span class="badge {cfg['badge']}">{cfg['icon']} {urg}</span>
                <span class="badge badge-sky">🎯 {conf_pct}% Confidence</span>
              </div>

              <div style="font-size:.78rem;color:#64748B;margin-bottom:5px;font-weight:600;">
                Confidence
              </div>
              <div class="bar-wrap">
                <div class="{cfg['bar']}" style="width:{conf_pct}%;"></div>
              </div>
              <div style="font-size:.72rem;color:#94A3B8;margin-top:3px;text-align:right;">
                {conf_pct}%
              </div>
            </div>
            """, unsafe_allow_html=True)

        with d2:
            syms  = entry.get("translated_symptoms") or "—"
            notes = entry.get("input_transcript") or "—"
            st.markdown(f"""
            <div class="hs-card hs-card-grad-sky" style="padding:16px 18px;">
              <div style="font-size:.72rem;font-weight:700;color:#0EA5E9;
                          text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px;">
                🩺 Reported Symptoms
              </div>
              <div style="color:#334155;font-size:.9rem;margin-bottom:12px;">{syms}</div>

              <div style="font-size:.72rem;font-weight:700;color:#0EA5E9;
                          text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px;">
                📝 Notes / Transcript
              </div>
              <div style="color:#64748B;font-size:.88rem;font-style:italic;">{notes}</div>
            </div>
            """, unsafe_allow_html=True)

        # Advice
        advice = entry.get("medical_advice") or "—"
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#F8FAFC,#F0F9FF);
                    border:1px solid #BFDBFE;border-radius:10px;
                    padding:12px 16px;margin-top:8px;">
          <span style="font-weight:700;color:#0EA5E9;font-size:.85rem;">
            💊 Medical Advice:
          </span>
          <span style="color:#334155;font-size:.88rem;margin-left:6px;">{advice}</span>
        </div>
        <div style="font-size:.74rem;color:#94A3B8;margin-top:8px;display:flex;
                    align-items:center;gap:6px;">
          🔒 Stored locally in <code>healthcare.db</code> — no data leaves this device.
        </div>
        """, unsafe_allow_html=True)

# ── Export hint ───────────────────────────────────────────────────────────────
if records:
    st.markdown("""
    <div class="alert-info" style="margin-top:8px;">
      💡 <b>Export:</b> The SQLite database is at
      <code>app/database/healthcare.db</code> — you can open it with
      <a href="https://sqlitebrowser.org/" target="_blank">DB Browser for SQLite</a>.
    </div>
    """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hs-footer">🔒 All health records stored locally — zero cloud dependency.</div>', unsafe_allow_html=True)
