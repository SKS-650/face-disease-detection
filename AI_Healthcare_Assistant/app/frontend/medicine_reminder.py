"""
⏰ Medicine Reminder Scheduler — colorful card-based UI.
"""
import os
import sys
import requests
import streamlit as st
from datetime import datetime

_frontend_dir = os.path.dirname(os.path.abspath(__file__))
if _frontend_dir not in sys.path:
    sys.path.insert(0, _frontend_dir)

from styles import inject_global_css

inject_global_css()

API_BASE = "http://localhost:8000/api/v1/reminder"

FREQ_ICONS = {
    "Once daily":           "🌅",
    "Twice a day":          "🌅 🌆",
    "Three times a day":    "🌅 🌆 🌃",
    "Four times a day":     "🌅 🌞 🌆 🌃",
    "Weekly":               "📅",
    "As needed (PRN)":      "🔔",
}

FREQ_COLORS = {
    "Once daily":           "#0EA5E9",
    "Twice a day":          "#7C3AED",
    "Three times a day":    "#059669",
    "Four times a day":     "#D97706",
    "Weekly":               "#DB2777",
    "As needed (PRN)":      "#0D9488",
}

QUICK_MEDS = [
    ("💊", "Paracetamol 500mg",  "1 Tablet",  "Twice a day",       "08:00"),
    ("💧", "ORS (Jeevan Jal)",   "1 Sachet",  "Three times a day", "08:00"),
    ("🍊", "Vitamin C 500mg",    "1 Tablet",  "Once daily",        "09:00"),
    ("💉", "Iron + Folic Acid",  "1 Tablet",  "Once daily",        "07:00"),
    ("🫀", "Amoxicillin 500mg",  "1 Capsule", "Three times a day", "08:00"),
    ("🌿", "Zinc 20mg",          "1 Tablet",  "Once daily",        "08:00"),
]

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero hs-hero-emerald" style="padding:36px 40px;">
  <div class="hs-hero-badge">⏰ &nbsp;Medication Management</div>
  <h1>⏰ Medicine Reminder Scheduler</h1>
  <p>Schedule and manage medication reminders for rural patients.<br>
  Stored <b>locally in SQLite</b> — fully offline, fully private. 🔒</p>
</div>
""", unsafe_allow_html=True)

# ── Load reminders ────────────────────────────────────────────────────────────
def load_reminders() -> list:
    try:
        resp = requests.get(f"{API_BASE}/", timeout=8)
        return resp.json() if resp.status_code == 200 else []
    except requests.exceptions.ConnectionError:
        return None  # None means backend offline
    except Exception:
        return []

def post_reminder(payload: dict) -> bool:
    try:
        resp = requests.post(f"{API_BASE}/", json=payload, timeout=8)
        return resp.status_code in (200, 201)
    except Exception:
        return False

reminders = load_reminders()
backend_online = reminders is not None
if not backend_online:
    reminders = []

# ── Stats bar ─────────────────────────────────────────────────────────────────
active_count = sum(1 for r in reminders if r.get("is_active", 1))
total_count  = len(reminders)

s1, s2, s3, s4 = st.columns(4)
for col, icon, val, lbl, color in [
    (s1, "💊", str(total_count),  "Total Reminders",   "#0EA5E9"),
    (s2, "✅", str(active_count), "Active Schedules",  "#059669"),
    (s3, "📅", "Daily",          "Sync Frequency",    "#7C3AED"),
    (s4, "🔒", "Local",          "Data Storage",      "#D97706"),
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

if not backend_online:
    st.markdown("""
    <div class="alert-urgent" style="margin-bottom:16px;">
      📴 <b style="color:#D97706;">Backend Offline</b> — Reminders cannot be saved until the
      backend is running. Start it with: <code>python run.py --backend</code>
    </div>
    """, unsafe_allow_html=True)

# ── Main layout ───────────────────────────────────────────────────────────────
form_col, list_col = st.columns([1, 1.4], gap="large")

# ─── Add Reminder Form ────────────────────────────────────────────────────────
with form_col:
    st.markdown('<div class="hs-section" style="margin-top:0;">➕ New Reminder</div>', unsafe_allow_html=True)

    with st.form("reminder_form", clear_on_submit=True):
        st.markdown("""
        <div style="background:linear-gradient(135deg,#ECFDF5,#D1FAE5);
                    border:1px solid #6EE7B7;border-radius:12px;padding:16px 18px 4px;">
        """, unsafe_allow_html=True)

        med_name = st.text_input(
            "💊 Medicine Name",
            placeholder="e.g., Paracetamol, Amoxicillin, ORS…",
        )
        dosage = st.text_input(
            "📊 Dosage",
            placeholder="e.g., 1 Tablet, 5ml, 2 Drops…",
        )

        col_freq, col_time = st.columns(2)
        with col_freq:
            frequency = st.selectbox(
                "🔄 Frequency",
                list(FREQ_ICONS.keys()),
            )
        with col_time:
            target_time = st.time_input("🕒 First Dose Time", datetime.now().replace(hour=8, minute=0))

        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button(
            "💾 Save Reminder",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            med_name = med_name.strip()
            dosage    = dosage.strip()
            if not med_name:
                st.error("⚠️ Medicine name is required.")
            elif not dosage:
                st.error("⚠️ Dosage is required.")
            else:
                payload = {
                    "medicine_name":      med_name,
                    "dosage_metric":      dosage,
                    "frequency_interval": frequency,
                    "target_time":        target_time.strftime("%H:%M"),
                }
                if post_reminder(payload):
                    st.success(f"✅ Reminder set for **{med_name}** at {target_time.strftime('%H:%M')}")
                    st.rerun()
                else:
                    st.error("❌ Could not save — is the backend running?")

    # ── Quick-add ─────────────────────────────────────────────────────────────
    st.markdown('<div class="hs-section" style="font-size:1rem;margin-top:20px;">⚡ Quick Add Common Medicines</div>', unsafe_allow_html=True)

    for emoji, qname, qdose, qfreq, qtime in QUICK_MEDS:
        color = FREQ_COLORS.get(qfreq, "#0EA5E9")
        if st.button(
            f"{emoji} {qname} · {qdose} · {FREQ_ICONS.get(qfreq, '')} {qfreq}",
            key=f"q_{qname}",
            use_container_width=True,
        ):
            payload = {
                "medicine_name":      qname,
                "dosage_metric":      qdose,
                "frequency_interval": qfreq,
                "target_time":        qtime,
            }
            if post_reminder(payload):
                st.toast(f"✅ Added {qname}!", icon="💊")
                st.rerun()
            else:
                st.warning("📴 Backend offline — cannot save.")

# ─── Active Reminders ─────────────────────────────────────────────────────────
with list_col:
    st.markdown('<div class="hs-section" style="margin-top:0;">📋 Active Schedules</div>', unsafe_allow_html=True)

    if not reminders:
        st.markdown("""
        <div class="hs-card" style="text-align:center;padding:48px 24px;">
          <div style="font-size:3rem;margin-bottom:14px;">💊</div>
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#334155;
                      margin-bottom:8px;">No Reminders Yet</div>
          <div style="color:#94A3B8;font-size:.9rem;">
            Add your first reminder using the form on the left.<br>
            Or use <b>Quick Add</b> for common medicines.
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Group by frequency for visual variety
        for item in reminders:
            freq   = item.get("frequency_interval", "Once daily")
            active = item.get("is_active", 1)
            color  = FREQ_COLORS.get(freq, "#0EA5E9")
            f_icon = FREQ_ICONS.get(freq, "⏰")
            border = color if active else "#94A3B8"

            card_col, del_col = st.columns([5, 1])
            with card_col:
                st.markdown(f"""
                <div class="hs-card" style="border-left:4px solid {border};
                                            background:{'#fff' if active else '#F8FAFC'};
                                            padding:16px 20px;margin-bottom:8px;">
                  <div style="display:flex;align-items:center;justify-content:space-between;
                              margin-bottom:8px;">
                    <div style="font-family:'Poppins',sans-serif;font-weight:700;
                                font-size:1rem;color:#0F172A;">
                      💊 {item['medicine_name']}
                    </div>
                    <span class="badge" style="background:{color}22;color:{color};">
                      {'🟢 Active' if active else '⚫ Inactive'}
                    </span>
                  </div>
                  <div style="display:flex;gap:16px;flex-wrap:wrap;font-size:.87rem;color:#475569;">
                    <span>📊 <b>{item['dosage_metric']}</b></span>
                    <span>{f_icon} <b>{freq}</b></span>
                    <span>⏱️ <b>{item['target_time']}</b></span>
                  </div>
                  <div style="margin-top:8px;font-size:.76rem;color:#94A3B8;">
                    📅 Added: {item.get('created_at', '—')}
                  </div>
                </div>
                """, unsafe_allow_html=True)

            with del_col:
                st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
                if st.button("🗑️", key=f"del_{item['id']}", help=f"Delete {item['medicine_name']}"):
                    try:
                        dr = requests.delete(f"{API_BASE}/{item['id']}", timeout=8)
                        if dr.status_code == 200:
                            st.toast(f"🗑️ Removed {item['medicine_name']}", icon="✅")
                            st.rerun()
                        else:
                            st.error(f"Delete failed: {dr.status_code}")
                    except Exception as e:
                        st.error(f"Error: {e}")

# ── Dosage reference ──────────────────────────────────────────────────────────
with st.expander("📖 Common Dosage Reference — Rural Nepal"):
    dr_cols = st.columns(3)
    dosage_ref = [
        ("💊", "Paracetamol",       "#0EA5E9", "Adults: 500–1000mg · Children: 10–15mg/kg · Max 4g/day"),
        ("💊", "Amoxicillin",       "#7C3AED", "Adults: 500mg 3x/day · Children: 25–50mg/kg/day"),
        ("💧", "ORS (Jeevan Jal)",  "#059669", "200ml after each loose stool · Children: per weight"),
        ("🌿", "Zinc",              "#D97706", "Children 6m–5y: 10mg · > 5y: 20mg · 10–14 days"),
        ("🍊", "Vitamin C",         "#DB2777", "Adults: 500mg daily · Children: 100–200mg daily"),
        ("💉", "Iron + Folic Acid", "#0D9488", "Pregnant: 1 tablet daily · Children: per weight"),
    ]
    for i, (icon, name, color, dose) in enumerate(dosage_ref):
        with dr_cols[i % 3]:
            st.markdown(f"""
            <div style="background:#fff;border:1px solid #E2E8F0;border-left:4px solid {color};
                        border-radius:10px;padding:14px 16px;margin-bottom:10px;">
              <div style="font-weight:700;color:{color};margin-bottom:6px;font-size:.9rem;">
                {icon} {name}
              </div>
              <div style="color:#475569;font-size:.82rem;line-height:1.5;">{dose}</div>
            </div>
            """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hs-footer">🔒 All reminders stored locally in SQLite — no cloud, no subscription required.</div>', unsafe_allow_html=True)
