"""
🩺 AI Symptom Checker — Random Forest disease prediction with offline fallback.
"""
import os
import sys
import requests
import streamlit as st

_frontend_dir = os.path.dirname(os.path.abspath(__file__))
if _frontend_dir not in sys.path:
    sys.path.insert(0, _frontend_dir)

from styles import inject_global_css

inject_global_css()

BACKEND_URL = "http://localhost:8000/api/v1/disease"

# ── Symptom catalogue ─────────────────────────────────────────────────────────
SYMPTOMS_BY_CATEGORY = {
    "🌡️ Fever & Temperature": [
        "Fever", "High Fever (>39°C)", "Chills", "Night Sweats",
    ],
    "😮‍💨 Respiratory": [
        "Cough", "Dry Cough", "Shortness of Breath", "Chest Pain", "Wheezing",
    ],
    "🤕 Pain & Aches": [
        "Headache", "Body Ache", "Muscle Pain", "Joint Pain", "Back Pain",
    ],
    "🤢 Digestive": [
        "Nausea", "Vomiting", "Diarrhea", "Stomach Pain", "Loss of Appetite",
    ],
    "😴 General": [
        "Fatigue", "Weakness", "Dizziness", "Loss of Smell", "Loss of Taste",
    ],
    "🔴 Serious Signs": [
        "Rash or Skin Lesion", "Swollen Lymph Nodes", "Jaundice (Yellow Eyes)",
        "Blood in Stool", "Difficulty Swallowing",
    ],
}
ALL_SYMPTOMS = [s for syms in SYMPTOMS_BY_CATEGORY.values() for s in syms]

SEVERITY_CFG = {
    "High":   {"bg": "#FFF1F2", "border": "#E11D48", "icon": "🔴", "badge": "badge-rose",   "bar": "bar-rose"},
    "Medium": {"bg": "#FFFBEB", "border": "#D97706", "icon": "🟡", "badge": "badge-amber",  "bar": "bar-amber"},
    "Low":    {"bg": "#ECFDF5", "border": "#059669", "icon": "🟢", "badge": "badge-emerald","bar": "bar-emerald"},
}

# ── Offline fallback ──────────────────────────────────────────────────────────
def run_local_fallback(symptoms: list) -> dict:
    symptom_set = set(symptoms)
    if "Chest Pain" in symptom_set or ("Shortness of Breath" in symptom_set and "Fever" in symptom_set):
        return {
            "condition": "Respiratory Infection",
            "confidence": 0.72, "severity": "High",
            "recommendations": [
                "🏥 Visit the nearest health post immediately.",
                "💧 Monitor oxygen saturation and breathing rate.",
                "📵 Avoid exertion and crowded spaces.",
            ],
        }
    if "Fever" in symptom_set and ("Chills" in symptom_set or "Night Sweats" in symptom_set):
        return {
            "condition": "Malaria / Typhoid (Suspected)",
            "confidence": 0.68, "severity": "High",
            "recommendations": [
                "🏥 Visit health post for rapid diagnostic test.",
                "💧 Drink ORS and stay hydrated.",
                "🦟 Use mosquito nets and repellents.",
            ],
        }
    if any(s in symptom_set for s in ["Nausea", "Vomiting", "Diarrhea"]):
        return {
            "condition": "Gastroenteritis",
            "confidence": 0.70, "severity": "Medium",
            "recommendations": [
                "💧 Drink ORS (Jeevan Jal) every 15 minutes.",
                "🍌 Eat bland foods: rice, banana, boiled potato.",
                "🚫 Avoid dairy, fried or spicy food.",
            ],
        }
    if "Headache" in symptom_set and "Nausea" in symptom_set:
        return {
            "condition": "Migraine",
            "confidence": 0.65, "severity": "Medium",
            "recommendations": [
                "🌑 Rest in a quiet, dark room.",
                "🧊 Apply cold compress to forehead.",
                "💊 Paracetamol can help mild pain.",
            ],
        }
    return {
        "condition": "Viral Syndrome / Influenza",
        "confidence": 0.68, "severity": "Medium",
        "recommendations": [
            "🛌 Rest and drink plenty of warm fluids.",
            "🌡️ Take Paracetamol if temperature > 38°C.",
            "🏥 Consult health post if symptoms worsen after 48 hours.",
        ],
    }


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero" style="padding:36px 40px;">
  <div class="hs-hero-badge">🩺 &nbsp;AI Diagnostics</div>
  <h1>🩺 AI Symptom Checker</h1>
  <p>Select your symptoms — our AI model predicts possible conditions<br>
  and gives actionable, localised guidance in seconds. 🇳🇵</p>
</div>
""", unsafe_allow_html=True)

# ── Tabs: Simple | Advanced ───────────────────────────────────────────────────
tab_simple, tab_advanced = st.tabs(["⚡ Quick Select", "🔍 Browse by Category"])

selected_symptoms = []

with tab_simple:
    st.markdown("""
    <div class="alert-info" style="margin-bottom:16px;">
      <b>💡 Quick Tip:</b> Select all symptoms you are experiencing right now.
      The more you select, the more accurate the prediction.
    </div>
    """, unsafe_allow_html=True)
    # Show a flat multiselect of all symptoms
    selected_simple = st.multiselect(
        "Select all symptoms that apply:",
        ALL_SYMPTOMS,
        placeholder="🔍 Search or choose symptoms…",
        label_visibility="collapsed",
    )
    selected_symptoms = selected_simple

with tab_advanced:
    st.markdown("""
    <div class="alert-info" style="margin-bottom:16px;">
      <b>🔍 Browse by category</b> to find specific symptoms.
    </div>
    """, unsafe_allow_html=True)
    advanced_selected = []
    cat_cols = st.columns(2)
    for i, (category, syms) in enumerate(SYMPTOMS_BY_CATEGORY.items()):
        with cat_cols[i % 2]:
            st.markdown(f"""
            <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;
                        padding:14px 16px;margin-bottom:12px;">
              <div style="font-weight:700;font-size:.9rem;color:#334155;margin-bottom:10px;">
                {category}
              </div>
            """, unsafe_allow_html=True)
            for sym in syms:
                if st.checkbox(sym, key=f"adv_{sym}"):
                    advanced_selected.append(sym)
            st.markdown("</div>", unsafe_allow_html=True)
    if advanced_selected:
        selected_symptoms = list(set(selected_symptoms + advanced_selected))

# ── Show selected chips ───────────────────────────────────────────────────────
if selected_symptoms:
    chips = " ".join(
        f'<span class="badge badge-sky" style="margin:3px 4px 3px 0;">{s}</span>'
        for s in selected_symptoms
    )
    st.markdown(f"""
    <div class="hs-card hs-card-grad-sky" style="padding:14px 18px;">
      <div style="font-weight:700;font-size:.85rem;color:#0EA5E9;margin-bottom:8px;">
        ✅ {len(selected_symptoms)} Symptom(s) Selected
      </div>
      <div>{chips}</div>
    </div>
    """, unsafe_allow_html=True)

# ── Input row ─────────────────────────────────────────────────────────────────
left, right = st.columns([3, 2], gap="large")

with left:
    notes = st.text_area(
        "📝 Additional notes (optional):",
        placeholder="e.g., Chills started 2 days ago, pain worsens at night, rash spreading…",
        height=80,
    )
    lang_col, btn_col = st.columns([1, 1])
    with lang_col:
        lang = st.radio(
            "Response language:",
            ["🇬🇧 English", "🇳🇵 Nepali"],
            horizontal=True,
            label_visibility="collapsed",
        )
    with btn_col:
        analyze_btn = st.button(
            "🔍 Analyze Symptoms",
            type="primary",
            use_container_width=True,
            disabled=len(selected_symptoms) == 0,
        )

    if not selected_symptoms:
        st.markdown("""
        <div style="color:#94A3B8;font-size:.82rem;margin-top:4px;">
          ☝️ Select at least one symptom above to enable analysis.
        </div>
        """, unsafe_allow_html=True)

    if analyze_btn and selected_symptoms:
        with st.spinner("🧠 Running diagnostic analysis…"):
            payload = {
                "symptoms": selected_symptoms,
                "notes": notes,
                "language": "np" if "Nepali" in lang else "en",
            }
            data = None
            try:
                resp = requests.post(f"{BACKEND_URL}/predict", json=payload, timeout=8)
                if resp.status_code == 200:
                    data = resp.json()
                    st.toast("✅ Analysis complete — saved to Health History!", icon="✅")
                else:
                    st.warning(f"⚠️ Backend returned {resp.status_code}. Using offline fallback.")
            except requests.exceptions.ConnectionError:
                st.info("📴 Backend offline — using local analysis engine.")

            st.session_state["symptom_result"] = data or run_local_fallback(selected_symptoms)
            st.session_state["symptom_selected"] = selected_symptoms

with right:
    st.markdown('<div class="hs-section" style="margin-top:0;">📊 Results</div>', unsafe_allow_html=True)

    if "symptom_result" in st.session_state:
        res = st.session_state["symptom_result"]
        sev = res.get("severity", "Medium")
        cfg = SEVERITY_CFG.get(sev, SEVERITY_CFG["Medium"])
        conf_pct = int(res.get("confidence", 0.7) * 100)
        condition = res.get("condition", "Unknown")

        # Result card
        st.markdown(f"""
        <div style="background:{cfg['bg']};border:2px solid {cfg['border']};
                    border-radius:16px;padding:22px 24px;margin-bottom:14px;">
          <div style="font-size:.72rem;font-weight:700;color:{cfg['border']};
                      text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px;">
            🏥 Suspected Condition
          </div>
          <div style="font-family:'Poppins',sans-serif;font-size:1.4rem;font-weight:800;
                      color:#0F172A;margin-bottom:14px;line-height:1.2;">
            {condition}
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;">
            <span class="badge {cfg['badge']}">{cfg['icon']} {sev} Severity</span>
            <span class="badge badge-sky">🎯 {conf_pct}% Confidence</span>
          </div>
          <div style="font-size:.8rem;color:#64748B;margin-bottom:6px;font-weight:600;">
            Confidence Level
          </div>
          <div class="bar-wrap">
            <div class="{cfg['bar']}" style="width:{conf_pct}%;"></div>
          </div>
          <div style="font-size:.75rem;color:#94A3B8;margin-top:4px;text-align:right;">
            {conf_pct}%
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Recommendations
        recs = res.get("recommendations", [])
        recs_html = "".join(
            f'<li style="margin:8px 0;color:#334155;font-size:.9rem;line-height:1.5;">{r}</li>'
            for r in recs
        )
        st.markdown(f"""
        <div class="hs-card hs-card-grad-sky" style="padding:18px 20px;">
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#0EA5E9;
                      margin-bottom:12px;">📋 Recommended Actions</div>
          <ul style="margin:0;padding-left:18px;">{recs_html}</ul>
        </div>
        """, unsafe_allow_html=True)

        if sev == "High":
            st.markdown("""
            <div class="alert-critical" style="margin-top:8px;">
              <b style="color:#E11D48;font-size:.95rem;">🚨 High Severity — Act Now!</b><br>
              <span style="color:#7F1D1D;font-size:.88rem;">
                Please visit the nearest health post or call emergency services:<br>
                📞 <b>102</b> (Ambulance) &nbsp;·&nbsp; 📞 <b>112</b> (National Emergency)
              </span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="hs-card" style="text-align:center;padding:48px 24px;">
          <div style="font-size:3rem;margin-bottom:14px;">🩺</div>
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#334155;
                      margin-bottom:8px;">Ready to Analyze</div>
          <div style="color:#94A3B8;font-size:.9rem;">
            Select your symptoms above and click<br>
            <b style="color:#0EA5E9;">🔍 Analyze Symptoms</b>
          </div>
        </div>
        """, unsafe_allow_html=True)

# ── Symptom guide expander ────────────────────────────────────────────────────
with st.expander("📖 Common Disease Symptom Guide — Nepal"):
    guide = [
        ("🦟 Malaria",              "#0D9488", "Cycles of high fever + chills, sweating, body aches. See health post for rapid test."),
        ("🌡️ Typhoid",              "#0EA5E9", "Persistent fever, headache, weakness, abdominal pain. Widal test needed."),
        ("💨 Respiratory Infection","#7C3AED", "Cough, shortness of breath, fever, fatigue. Visit health post."),
        ("🤢 Gastroenteritis",      "#D97706", "Nausea, vomiting, diarrhea, stomach pain. Drink ORS immediately."),
        ("🤕 Migraine",             "#DB2777", "Throbbing headache, nausea, light/sound sensitivity. Rest in dark room."),
        ("🦠 Dengue",               "#E11D48", "High fever, severe body aches, rash, pain behind eyes. Hospital needed."),
    ]
    gcols = st.columns(3)
    for i, (disease, color, tips) in enumerate(guide):
        with gcols[i % 3]:
            st.markdown(f"""
            <div style="background:#fff;border:1px solid #E2E8F0;border-left:4px solid {color};
                        border-radius:10px;padding:14px 16px;margin-bottom:10px;">
              <div style="font-weight:700;color:{color};margin-bottom:6px;font-size:.9rem;">
                {disease}
              </div>
              <div style="color:#475569;font-size:.82rem;line-height:1.5;">{tips}</div>
            </div>
            """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hs-footer">🔒 Analysis runs locally — your data never leaves this device.</div>', unsafe_allow_html=True)
