"""
🔬 Skin Disease Analyzer — MobileNetV3 deep-learning image classification.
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

BACKEND_URL = "http://localhost:8000/api/v1/skin"

URGENCY_CFG = {
    "High":   {"bg": "#FFF1F2", "border": "#E11D48", "icon": "🔴", "badge": "badge-rose",   "bar": "bar-rose"},
    "Medium": {"bg": "#FFFBEB", "border": "#D97706", "icon": "🟡", "badge": "badge-amber",  "bar": "bar-amber"},
    "Low":    {"bg": "#ECFDF5", "border": "#059669", "icon": "🟢", "badge": "badge-emerald","bar": "bar-emerald"},
}

SKIN_CATEGORIES = [
    ("🔴", "Melanoma / Moles",     "Irregular borders, color changes — requires urgent specialist review."),
    ("🟠", "Acne & Rosacea",       "Comedones, papules, pustules — mostly manageable with topical treatments."),
    ("🟡", "Eczema",               "Itchy, inflamed patches — manage with moisturisers and mild steroids."),
    ("🟢", "Tinea / Fungal",       "Ring-shaped patches — treatable with antifungal creams."),
    ("🔵", "Psoriasis",            "Thick, scaly plaques — chronic condition, needs dermatologist care."),
    ("🟣", "Warts & Molluscum",    "Viral skin growths — often resolve on own or can be treated locally."),
]

DEMO_CLASSES = [
    "Acne and Rosacea Photos",
    "Eczema Photos",
    "Tinea Ringworm Candidiasis and other Fungal Infections",
    "Melanoma Skin Cancer Nevi and Moles",
]

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero hs-hero-violet" style="padding:36px 40px;">
  <div class="hs-hero-badge">🔬 &nbsp;AI Dermatology</div>
  <h1>🔬 Skin Disease Analyzer</h1>
  <p>Upload a photo or use your camera. Our <b>MobileNetV3</b> deep-learning model<br>
  classifies <b>19 skin conditions</b> including Melanoma, Eczema, and Fungal infections.</p>
</div>
""", unsafe_allow_html=True)

# ── Stats bar ─────────────────────────────────────────────────────────────────
sc1, sc2, sc3, sc4 = st.columns(4)
for col, icon, val, lbl, color in [
    (sc1, "🧠", "MobileNetV3", "AI Architecture",   "#7C3AED"),
    (sc2, "🔬", "19",          "Skin Conditions",   "#0EA5E9"),
    (sc3, "⚡", "224×224",     "Input Resolution",  "#059669"),
    (sc4, "📴", "Offline",     "Runs Locally",      "#D97706"),
]:
    with col:
        st.markdown(f"""
        <div class="hs-stat" style="--accent-color:{color}">
          <div class="icon">{icon}</div>
          <div class="val" style="color:{color};font-size:1.1rem;">{val}</div>
          <div class="lbl">{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

# ── Main layout ───────────────────────────────────────────────────────────────
upload_col, result_col = st.columns([1, 1], gap="large")

with upload_col:
    st.markdown('<div class="hs-section" style="margin-top:0;">📸 Upload or Capture</div>', unsafe_allow_html=True)

    input_mode = st.radio(
        "Input method:",
        ["📁 Upload Image", "📷 Use Camera"],
        horizontal=True,
        label_visibility="collapsed",
    )

    uploaded_file = None
    if "Upload" in input_mode:
        st.markdown("""
        <div class="alert-info" style="margin-bottom:12px;">
          📷 <b>Best results:</b> Well-lit, close-up photo of the affected skin area.
          Avoid blurry or shadowed images.
        </div>
        """, unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Select a skin image (JPG, PNG, WEBP):",
            type=["jpg", "jpeg", "png", "webp"],
            label_visibility="collapsed",
        )
    else:
        st.markdown("""
        <div class="alert-info" style="margin-bottom:12px;">
          📷 <b>Camera tip:</b> Hold steady, 10–15 cm from skin, good lighting.
        </div>
        """, unsafe_allow_html=True)
        uploaded_file = st.camera_input("Capture the affected skin region", label_visibility="collapsed")

    if uploaded_file:
        st.image(uploaded_file, use_container_width=True, caption="📸 Preview — Ready for Analysis")

        # Analysis button
        st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
        run_btn = st.button("✨ Run AI Analysis", type="primary", use_container_width=True)

        if run_btn:
            with st.spinner("🧠 Running deep-learning inference…"):
                file_bytes = uploaded_file.getvalue()
                fname = getattr(uploaded_file, "name", "capture.jpg")
                files = {"file": (fname, file_bytes, "image/jpeg")}
                data = None
                try:
                    resp = requests.post(f"{BACKEND_URL}/analyze", files=files, timeout=30)
                    if resp.status_code == 200:
                        data = resp.json()
                        st.toast("✅ Analysis complete!", icon="🔬")
                    else:
                        st.warning(f"⚠️ Backend error {resp.status_code}. Showing demo result.")
                except requests.exceptions.ConnectionError:
                    st.info("📴 Backend offline — showing demo classification.")
                except Exception as e:
                    st.warning(f"Error: {e}")

                if not data:
                    # Demo offline result
                    demo_class = DEMO_CLASSES[len(file_bytes) % len(DEMO_CLASSES)]
                    data = {
                        "condition": demo_class,
                        "confidence": 0.74,
                        "urgency": "Medium",
                        "care_steps": [
                            "🧼 Keep the affected area clean and dry.",
                            "🏥 Consult a primary health centre for proper treatment.",
                            "🚫 Avoid scratching or applying unknown substances.",
                        ],
                        "status": "Offline Demo",
                    }
                st.session_state["skin_result"] = data
    else:
        # Upload placeholder
        st.markdown("""
        <div style="background:linear-gradient(135deg,#F5F3FF,#EDE9FE);
                    border:2px dashed #A78BFA;border-radius:16px;
                    padding:48px 24px;text-align:center;margin-top:8px;">
          <div style="font-size:3rem;margin-bottom:12px;">🖼️</div>
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#7C3AED;
                      margin-bottom:8px;">Upload a Skin Image</div>
          <div style="color:#8B5CF6;font-size:.88rem;">
            JPG · PNG · WEBP · Max 10MB
          </div>
        </div>
        """, unsafe_allow_html=True)

with result_col:
    st.markdown('<div class="hs-section" style="margin-top:0;">📊 Analysis Result</div>', unsafe_allow_html=True)

    if "skin_result" in st.session_state and st.session_state["skin_result"]:
        d = st.session_state["skin_result"]
        urg = d.get("urgency", "Medium")
        cfg = URGENCY_CFG.get(urg, URGENCY_CFG["Medium"])
        conf_pct = int(d.get("confidence", 0) * 100)
        condition = d.get("condition", "—").replace("_", " ").title()

        # Result card
        st.markdown(f"""
        <div style="background:{cfg['bg']};border:2px solid {cfg['border']};
                    border-radius:16px;padding:22px 24px;margin-bottom:14px;">
          <div style="font-size:.72rem;font-weight:700;color:{cfg['border']};
                      text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px;">
            🔬 Detected Condition
          </div>
          <div style="font-family:'Poppins',sans-serif;font-size:1.25rem;font-weight:800;
                      color:#0F172A;margin-bottom:14px;line-height:1.3;">
            {condition}
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;">
            <span class="badge {cfg['badge']}">{cfg['icon']} {urg} Urgency</span>
            <span class="badge badge-violet">🎯 {conf_pct}% Confidence</span>
          </div>
          <div style="font-size:.8rem;color:#64748B;margin-bottom:6px;font-weight:600;">
            Model Confidence
          </div>
          <div class="bar-wrap">
            <div class="{cfg['bar']}" style="width:{conf_pct}%;"></div>
          </div>
          <div style="font-size:.75rem;color:#94A3B8;margin-top:4px;text-align:right;">
            {conf_pct}%
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Care steps
        steps = d.get("care_steps", [])
        steps_html = "".join(
            f'<li style="margin:8px 0;color:#334155;font-size:.9rem;line-height:1.5;">{s}</li>'
            for s in steps
        )
        st.markdown(f"""
        <div class="hs-card hs-card-grad-violet" style="padding:18px 20px;">
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#7C3AED;
                      margin-bottom:12px;">📋 Care Recommendations</div>
          <ul style="margin:0;padding-left:18px;">{steps_html}</ul>
        </div>
        """, unsafe_allow_html=True)

        if urg == "High":
            st.markdown("""
            <div class="alert-critical" style="margin-top:8px;">
              <b style="color:#E11D48;font-size:.95rem;">🚨 High Urgency — See a Specialist!</b><br>
              <span style="color:#7F1D1D;font-size:.88rem;">
                This condition may require urgent dermatological evaluation.<br>
                Visit a district hospital or dermatologist as soon as possible.
              </span>
            </div>
            """, unsafe_allow_html=True)

        if d.get("status") == "Offline Demo":
            st.markdown("""
            <div class="alert-info" style="margin-top:8px;">
              <b>📴 Demo Mode:</b> Start the backend server for live AI inference.
              Run: <code>python run.py --backend</code>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="hs-card" style="text-align:center;padding:60px 24px;">
          <div style="font-size:3.5rem;margin-bottom:14px;">🔬</div>
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#334155;
                      margin-bottom:8px;">Ready to Analyze</div>
          <div style="color:#94A3B8;font-size:.9rem;">
            Upload or capture a skin image,<br>
            then click <b style="color:#7C3AED;">✨ Run AI Analysis</b>
          </div>
        </div>
        """, unsafe_allow_html=True)

# ── Skin condition reference ──────────────────────────────────────────────────
with st.expander("📚 Skin Condition Reference Guide"):
    ref_cols = st.columns(3)
    for i, (badge_icon, name, info) in enumerate(SKIN_CATEGORIES):
        with ref_cols[i % 3]:
            st.markdown(f"""
            <div style="background:#fff;border:1px solid #E2E8F0;border-radius:10px;
                        padding:14px 16px;margin-bottom:10px;">
              <div style="font-weight:700;font-size:.9rem;color:#334155;margin-bottom:6px;">
                {badge_icon} {name}
              </div>
              <div style="color:#64748B;font-size:.82rem;line-height:1.5;">{info}</div>
            </div>
            """, unsafe_allow_html=True)

# ── Model info ────────────────────────────────────────────────────────────────
with st.expander("ℹ️ About the Skin AI Model"):
    mi1, mi2 = st.columns(2)
    with mi1:
        st.markdown("""
        <div class="hs-card hs-card-grad-violet" style="padding:16px 18px;">
          <b style="color:#7C3AED;">🧠 Architecture</b><br>
          <ul style="margin:8px 0 0;padding-left:16px;color:#475569;font-size:.88rem;">
            <li>MobileNetV3-Large backbone</li>
            <li>Custom 256-unit classification head</li>
            <li>Dropout 0.3 for regularisation</li>
            <li>19 output classes</li>
          </ul>
        </div>
        """, unsafe_allow_html=True)
    with mi2:
        st.markdown("""
        <div class="hs-card hs-card-grad-sky" style="padding:16px 18px;">
          <b style="color:#0EA5E9;">📊 Training Details</b><br>
          <ul style="margin:8px 0 0;padding-left:16px;color:#475569;font-size:.88rem;">
            <li>Input: 224×224 px RGB</li>
            <li>ImageNet normalisation</li>
            <li>Dataset: Dermoscopy images</li>
            <li>Runs fully offline (CPU/GPU)</li>
          </ul>
        </div>
        """, unsafe_allow_html=True)
    st.caption("⚠️ Preliminary screening only — not a substitute for professional diagnosis.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hs-footer">🔒 Images are processed locally — no data leaves this device.</div>', unsafe_allow_html=True)
