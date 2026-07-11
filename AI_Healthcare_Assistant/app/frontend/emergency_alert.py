"""
🚨 Emergency SOS System — AI triage + broadcast to health posts.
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

BACKEND_URL = "http://localhost:8000/api/v1/emergency"

FIRST_AID = {
    "🩸 Trauma / Severe Bleeding": {
        "steps": [
            "🩹 Apply firm direct pressure with a clean cloth or bandage",
            "🚫 Do NOT remove any embedded objects from the wound",
            "💪 Elevate the injured limb above heart level if possible",
            "🔗 Do NOT apply tourniquet unless bleeding cannot be controlled",
            "📞 Call 102 immediately and keep the patient warm and calm",
        ],
        "urgency": "CRITICAL",
        "color": "#E11D48",
    },
    "❤️ Cardiac Arrest / Chest Pain": {
        "steps": [
            "📞 Call 102 IMMEDIATELY — do not wait",
            "💪 Begin CPR at once if patient becomes unresponsive (30:2 ratio)",
            "🪑 Have conscious patient sit upright, loosen tight clothing",
            "🚫 Do NOT give food, water, or aspirin without medical advice",
            "👁️ Monitor breathing and pulse continuously until help arrives",
        ],
        "urgency": "CRITICAL",
        "color": "#E11D48",
    },
    "🐍 Snake Bite / Poisoning": {
        "steps": [
            "🦵 Immobilise the bitten limb — keep it BELOW heart level",
            "🚫 Do NOT cut, suck the wound, or apply tourniquet",
            "💍 Remove jewellery and tight clothing near the bite area",
            "😌 Keep patient calm and still — movement spreads venom faster",
            "🏥 Transport to hospital IMMEDIATELY — only anti-venom works",
        ],
        "urgency": "CRITICAL",
        "color": "#E11D48",
    },
    "🤱 Complications during Childbirth": {
        "steps": [
            "🛏️ Keep mother on her left side to improve blood flow",
            "🚫 Do NOT attempt manual delivery without trained assistance",
            "🌡️ Keep mother warm, reassured, and hydrated if conscious",
            "📞 Call 102 and request obstetric emergency team",
            "⏱️ Record the time contractions started and frequency",
        ],
        "urgency": "CRITICAL",
        "color": "#E11D48",
    },
    "🫁 Severe Breathing Difficulty": {
        "steps": [
            "🪑 Sit the patient upright — never lay flat",
            "👔 Immediately loosen any tight clothing around neck/chest",
            "💨 Use inhaler if patient has one and knows how to use it",
            "📞 Call 102 immediately — breathing emergencies are life-threatening",
            "🧹 Clear airway of any visible obstructions gently",
        ],
        "urgency": "CRITICAL",
        "color": "#E11D48",
    },
    "⚠️ Other Acute Emergency": {
        "steps": [
            "😌 Keep patient calm, still and reassured",
            "👔 Loosen all tight clothing and jewellery",
            "🚫 Do NOT give food, water or any medication without medical advice",
            "👁️ Monitor level of consciousness and breathing",
            "📞 Call 112 or 102 and describe the situation clearly",
        ],
        "urgency": "URGENT",
        "color": "#D97706",
    },
}

SEV_CFG = {
    "CRITICAL": {"bg": "#FFF1F2", "border": "#E11D48", "label": "🔴 CRITICAL"},
    "URGENT":   {"bg": "#FFFBEB", "border": "#D97706", "label": "🟡 URGENT"},
    "ROUTINE":  {"bg": "#ECFDF5", "border": "#059669", "label": "🟢 ROUTINE"},
}

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero hs-hero-rose" style="padding:36px 40px;">
  <div class="hs-hero-badge">🚨 &nbsp;Emergency SOS</div>
  <h1>🚨 Emergency SOS System</h1>
  <p>Broadcast life-threatening emergencies to community coordinators and district hospitals.<br>
  AI triage engine assesses <b>CRITICAL / URGENT / ROUTINE</b> severity before dispatching.</p>
</div>
""", unsafe_allow_html=True)

# ── Emergency hotline bar ─────────────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(135deg,#FFF1F2,#FFE4E6);
            border:2px solid #FECDD3;border-radius:14px;
            padding:16px 24px;margin-bottom:20px;">
  <div style="font-size:1rem;font-weight:800;color:#E11D48;margin-bottom:10px;
              font-family:'Poppins',sans-serif;">
    📞 Nepal Emergency Numbers — Call Now
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:10px;">
    <a href="tel:102" style="text-decoration:none;">
      <span class="badge badge-rose" style="font-size:.95rem;padding:6px 16px;cursor:pointer;">
        🚑 102 — Ambulance
      </span>
    </a>
    <a href="tel:100" style="text-decoration:none;">
      <span class="badge badge-rose" style="font-size:.95rem;padding:6px 16px;cursor:pointer;">
        🚓 100 — Police
      </span>
    </a>
    <a href="tel:101" style="text-decoration:none;">
      <span class="badge badge-rose" style="font-size:.95rem;padding:6px 16px;cursor:pointer;">
        🔥 101 — Fire Brigade
      </span>
    </a>
    <a href="tel:112" style="text-decoration:none;">
      <span class="badge badge-rose" style="font-size:.95rem;padding:6px 16px;cursor:pointer;">
        📞 112 — National Emergency
      </span>
    </a>
    <a href="tel:1166" style="text-decoration:none;">
      <span class="badge badge-rose" style="font-size:.95rem;padding:6px 16px;cursor:pointer;">
        🏥 1166 — Health Hotline
      </span>
    </a>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Main 2-column layout ──────────────────────────────────────────────────────
triage_col, broadcast_col = st.columns([1, 1], gap="large")

# ─── Triage Tool ──────────────────────────────────────────────────────────────
with triage_col:
    st.markdown('<div class="hs-section" style="margin-top:0;">⚡ Quick Triage Assessment</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="alert-info" style="margin-bottom:14px;">
      ✅ <b>Answer these questions</b> to get an instant severity assessment.
      Be honest — this helps dispatch the right level of response.
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown("""
        <div style="background:#fff;border:2px solid #FECDD3;border-radius:14px;
                    padding:18px 22px 8px;margin-bottom:12px;">
        """, unsafe_allow_html=True)

        q_chest    = st.checkbox("❤️  Chest pain, pressure, or tightness?")
        q_breath   = st.checkbox("😮‍💨  Difficulty breathing or gasping?")
        q_bleed    = st.checkbox("🩸  Severe, uncontrolled bleeding?")
        q_balance  = st.checkbox("🤕  Loss of consciousness or balance?")
        q_fever    = st.checkbox("🌡️  Very high fever above 39°C?")
        q_snake    = st.checkbox("🐍  Snake bite or suspected poisoning?")
        q_mild     = st.checkbox("😐  Mild discomfort only (no severe signs)?")

        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("⚡ Assess Severity", type="primary", use_container_width=True):
        with st.spinner("🧠 Running AI triage engine…"):
            try:
                payload = {
                    "chest_pain":      int(q_chest or q_bleed),
                    "breathlessness":  int(q_breath),
                    "high_fever":      int(q_fever),
                    "loss_of_balance": int(q_balance),
                    "mild_symptoms":   int(q_mild),
                    "description": " ".join(filter(None, [
                        "chest pain" if q_chest else "",
                        "severe bleeding" if q_bleed else "",
                        "difficulty breathing" if q_breath else "",
                        "loss of balance unconscious" if q_balance else "",
                        "snake bite poison" if q_snake else "",
                        "high fever" if q_fever else "",
                    ])),
                }
                resp = requests.post(f"{BACKEND_URL}/assess", json=payload, timeout=5)
                if resp.status_code == 200:
                    d = resp.json()
                    sev = d.get("status", "ROUTINE")
                    cfg = SEV_CFG.get(sev, SEV_CFG["ROUTINE"])
                    st.markdown(f"""
                    <div style="background:{cfg['bg']};border:2px solid {cfg['border']};
                                border-radius:12px;padding:18px 20px;margin-top:8px;">
                      <div style="font-family:'Poppins',sans-serif;font-size:1.15rem;
                                  font-weight:800;color:{cfg['border']};margin-bottom:8px;">
                        {cfg['label']}
                      </div>
                      <div style="color:#334155;font-size:.9rem;line-height:1.6;">
                        {d.get('output_message', '')}
                      </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    raise ConnectionError()
            except Exception:
                # Local fallback logic
                if q_chest or q_breath or q_bleed or q_snake:
                    sev, msg = "CRITICAL", "🔴 CRITICAL — Call 102 immediately! Life-threatening emergency detected."
                elif q_fever or q_balance:
                    sev, msg = "URGENT", "🟡 URGENT — Visit the nearest health post within the hour."
                else:
                    sev, msg = "ROUTINE", "🟢 ROUTINE — Monitor symptoms and consult a health worker soon."
                cfg = SEV_CFG[sev]
                st.markdown(f"""
                <div style="background:{cfg['bg']};border:2px solid {cfg['border']};
                            border-radius:12px;padding:18px 20px;margin-top:8px;">
                  <div style="font-family:'Poppins',sans-serif;font-size:1.1rem;
                              font-weight:800;color:{cfg['border']};margin-bottom:6px;">
                    {cfg['label']}
                  </div>
                  <div style="color:#334155;font-size:.9rem;">{msg}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")

    # ── First Aid Reference ───────────────────────────────────────────────────
    st.markdown('<div class="hs-section" style="font-size:1rem;">🏥 First Aid Reference</div>', unsafe_allow_html=True)

    for etype, info in FIRST_AID.items():
        color = info["color"]
        with st.expander(etype):
            steps_html = "".join(
                f'<li style="margin:8px 0;color:#334155;font-size:.88rem;line-height:1.5;">{s}</li>'
                for s in info["steps"]
            )
            st.markdown(f"""
            <div style="background:#fff;border-left:4px solid {color};
                        border-radius:0 10px 10px 0;padding:12px 16px;">
              <ul style="margin:0;padding-left:18px;">{steps_html}</ul>
            </div>
            """, unsafe_allow_html=True)

# ─── SOS Broadcast Form ───────────────────────────────────────────────────────
with broadcast_col:
    st.markdown('<div class="hs-section" style="margin-top:0;">📡 Broadcast Emergency SOS</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="alert-critical" style="margin-bottom:16px;">
      🚨 <b style="color:#E11D48;">Only use this for genuine emergencies.</b>
      False alerts divert resources from people who need them most.
    </div>
    """, unsafe_allow_html=True)

    with st.form("sos_form"):
        location = st.text_input(
            "📍 Your Location *",
            placeholder="e.g., Ward 4, Sunkoshi, Sindhupalchok District…",
        )
        etype_key = st.selectbox(
            "🚨 Emergency Type *",
            list(FIRST_AID.keys()),
        )
        contact = st.text_input(
            "📱 Contact Number (optional)",
            placeholder="e.g., 98XXXXXXXX",
        )
        description = st.text_area(
            "📝 Situation Description",
            placeholder="Patient condition, symptoms, what has already been done…",
            height=100,
        )

        submitted = st.form_submit_button(
            "🚨 BROADCAST EMERGENCY ALERT",
            use_container_width=True,
            type="primary",
        )

    if submitted:
        if not location or not location.strip():
            st.error("📍 Location is required so responders can find you.")
        else:
            with st.spinner("📡 Broadcasting to emergency networks…"):
                try:
                    payload = {
                        "location": location.strip(),
                        "type": etype_key,
                        "description": description or "",
                    }
                    resp = requests.post(f"{BACKEND_URL}/trigger", json=payload, timeout=8)
                    if resp.status_code == 200:
                        d = resp.json()
                        sev = d.get("severity", "CRITICAL")
                        cfg = SEV_CFG.get(sev, SEV_CFG["CRITICAL"])
                        nodes = ", ".join(d.get("target_nodes", []))
                        bid   = d.get("broadcast_id", "—")

                        st.markdown(f"""
                        <div style="background:{cfg['bg']};border:2px solid {cfg['border']};
                                    border-radius:14px;padding:22px 24px;margin:12px 0;">
                          <div style="font-family:'Poppins',sans-serif;font-size:1.2rem;
                                      font-weight:800;color:{cfg['border']};margin-bottom:14px;">
                            {cfg['label']} — ACTIVATED
                          </div>
                          <div style="display:grid;gap:6px;font-size:.9rem;color:#334155;">
                            <div>📡 <b>Broadcast ID:</b> {bid}</div>
                            <div>📍 <b>Location:</b> {location}</div>
                            <div>🏥 <b>Alerted:</b> {nodes}</div>
                            <div>⚙️ <b>Action:</b> {d.get('action_message','—')}</div>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        raise ConnectionError(f"Status {resp.status_code}")
                except Exception:
                    first_aid = FIRST_AID.get(etype_key, {})
                    fa_color  = first_aid.get("color", "#E11D48")
                    fa_steps  = first_aid.get("steps", [])
                    steps_html = "".join(f"<li style='margin:6px 0'>{s}</li>" for s in fa_steps)

                    st.markdown(f"""
                    <div style="background:#FFF1F2;border:2px solid #E11D48;
                                border-radius:14px;padding:22px 24px;margin:12px 0;">
                      <div style="font-family:'Poppins',sans-serif;font-size:1.1rem;
                                  font-weight:800;color:#E11D48;margin-bottom:14px;">
                        ⚠️ EMERGENCY PROTOCOLS (Offline Mode)
                      </div>
                      <div style="display:grid;gap:4px;font-size:.9rem;color:#334155;
                                  margin-bottom:14px;">
                        <div>📍 <b>Location logged:</b> {location}</div>
                        <div>🚑 <b>Call 102</b> immediately for ambulance</div>
                        <div>📞 <b>Call 112</b> for national emergency dispatch</div>
                      </div>
                      <div style="font-weight:700;color:{fa_color};margin-bottom:8px;">
                        🏥 Immediate First-Aid Steps:
                      </div>
                      <ul style="margin:0;padding-left:18px;color:#334155;font-size:.88rem;">
                        {steps_html}
                      </ul>
                    </div>
                    """, unsafe_allow_html=True)

            # Always show first aid after submission
            info = FIRST_AID.get(etype_key, {})
            color = info.get("color", "#E11D48")
            steps = info.get("steps", [])
            steps_html = "".join(f"<li style='margin:7px 0;color:#334155;font-size:.88rem;'>{s}</li>" for s in steps)
            st.markdown(f"""
            <div class="hs-card" style="border-left:4px solid {color};padding:16px 20px;margin-top:12px;">
              <div style="font-weight:700;color:{color};margin-bottom:10px;">
                🏥 First-Aid Protocol: {etype_key}
              </div>
              <ul style="margin:0;padding-left:18px;">{steps_html}</ul>
            </div>
            """, unsafe_allow_html=True)

    # ── Status indicators ─────────────────────────────────────────────────────
    st.markdown('<div class="hs-section" style="font-size:1rem;margin-top:20px;">📊 System Status</div>', unsafe_allow_html=True)

    try:
        ping = requests.get("http://localhost:8000/", timeout=2)
        backend_ok = ping.status_code == 200
    except Exception:
        backend_ok = False

    st.markdown(f"""
    <div class="hs-card" style="padding:16px 20px;">
      <div style="display:grid;gap:10px;font-size:.88rem;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="color:#334155;">🖥️ Backend API Server</span>
          <span class="badge {'badge-emerald' if backend_ok else 'badge-rose'}">
            {'✅ Online' if backend_ok else '❌ Offline'}
          </span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="color:#334155;">📴 Offline Emergency Mode</span>
          <span class="badge badge-emerald">✅ Always Ready</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="color:#334155;">🏥 First Aid Reference</span>
          <span class="badge badge-emerald">✅ Loaded</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="color:#334155;">🧠 AI Triage Engine</span>
          <span class="badge {'badge-emerald' if backend_ok else 'badge-amber'}">
            {'✅ Active' if backend_ok else '⚡ Local Fallback'}
          </span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-footer">
  🚨 Emergency system always works offline · 
  📞 Call 102 (Ambulance) or 112 (Emergency) for immediate help
</div>
""", unsafe_allow_html=True)
