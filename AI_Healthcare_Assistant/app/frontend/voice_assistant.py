"""
🎙️ Voice Assistant — Nepali STT → NLP → TTS pipeline.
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

BACKEND_URL = "http://localhost:8000/api/v1/voice"

# Optional mic recorder
try:
    from streamlit_mic_recorder import mic_recorder
    _mic_ok = True
except ImportError:
    _mic_ok = False

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero hs-hero-amber" style="padding:36px 40px;">
  <div class="hs-hero-badge">🎙️ &nbsp;Voice Consultation</div>
  <h1>🎙️ Nepali Voice Consultation</h1>
  <p>Speak your symptoms in <b>Nepali or English</b>. The AI transcribes, analyses,<br>
  and replies with a warm Nepali voice response — no literacy required. 🇳🇵</p>
</div>
""", unsafe_allow_html=True)

# ── Pipeline steps ────────────────────────────────────────────────────────────
pc1, pc2, pc3, pc4 = st.columns(4)
steps = [
    (pc1, "🎤",  "Record",    "Speak in Nepali or English",           "#0EA5E9"),
    (pc2, "📝",  "Transcribe","Google STT converts voice to text",     "#7C3AED"),
    (pc3, "🧠",  "Analyse",   "NLP engine extracts symptoms",          "#059669"),
    (pc4, "🔊",  "Respond",   "gTTS generates Nepali audio reply",     "#D97706"),
]
for col, icon, title, desc, color in steps:
    with col:
        st.markdown(f"""
        <div class="pipeline-step" style="border-top:3px solid {color};">
          <div class="ps-icon">{icon}</div>
          <div class="ps-label" style="color:{color};">{title}</div>
          <div class="ps-num">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)

# ── Main layout ───────────────────────────────────────────────────────────────
left, right = st.columns(2, gap="large")

with left:
    st.markdown('<div class="hs-section" style="margin-top:0;">🎤 Audio Input</div>', unsafe_allow_html=True)

    if not _mic_ok:
        st.markdown("""
        <div class="alert-urgent" style="margin-bottom:14px;">
          <b style="color:#D97706;">⚠️ Microphone Package Missing</b><br>
          <span style="color:#78350F;font-size:.88rem;">
            Install for live recording support:
          </span>
          <pre style="margin:8px 0 0;font-size:.82rem;background:#FEF9C3;
                      padding:8px;border-radius:6px;">pip install streamlit-mic-recorder</pre>
        </div>
        """, unsafe_allow_html=True)

    audio_bytes = None

    if _mic_ok:
        st.markdown("""
        <div class="alert-info" style="margin-bottom:14px;">
          <b style="color:#0369A1;">📢 निर्देशन (Instructions):</b><br>
          <span style="color:#0C4A6E;font-size:.88rem;">
            रेकर्ड बटन थिच्नुहोस् र आफ्नो लक्षण बताउनुहोस्।<br>
            <i>Press Record and describe your symptoms clearly.</i>
          </span>
        </div>
        """, unsafe_allow_html=True)

        audio = mic_recorder(
            start_prompt="▶️  Start Recording",
            stop_prompt="⏹️  Stop Recording",
            key="voice_recorder",
        )
        if audio:
            st.audio(audio["bytes"], format="audio/wav")
            audio_bytes = audio["bytes"]
            st.success("✅ Recording captured! Click 'Process' below.")

    # Upload option
    st.markdown("""
    <div style="font-weight:700;font-size:.9rem;color:#334155;margin:14px 0 8px;">
      📂 Or upload an audio file:
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "WAV / MP3 / OGG / M4A",
        type=["wav", "mp3", "ogg", "m4a"],
        label_visibility="collapsed",
    )
    if uploaded:
        st.audio(uploaded.getvalue(), format="audio/wav")
        audio_bytes = uploaded.getvalue()
        st.success(f"✅ File uploaded: {uploaded.name}")

    # Common phrases helper
    st.markdown("""
    <div class="hs-card hs-card-grad-sky" style="padding:14px 18px;margin-top:14px;">
      <div style="font-weight:700;color:#0EA5E9;margin-bottom:10px;font-size:.88rem;">
        💡 Common Nepali Phrases (Click to copy)
      </div>
    """, unsafe_allow_html=True)

    phrases = [
        ("🌡️", "मलाई ज्वरो आएको छ।",      "I have a fever."),
        ("🤕", "टाउको दुखिरहेको छ।",       "I have a headache."),
        ("🤢", "पेट दुखेको छ।",             "My stomach hurts."),
        ("😮‍💨", "सास फेर्न गाह्रो छ।",    "Difficulty breathing."),
        ("😮‍💨", "खोकी लागेको छ।",          "I have a cough."),
        ("🤮", "बान्ता भइरहेको छ।",         "I am vomiting."),
    ]
    ph_cols = st.columns(2)
    for i, (emoji, nepali, english) in enumerate(phrases):
        with ph_cols[i % 2]:
            st.markdown(f"""
            <div style="background:#F0F9FF;border:1px solid #BAE6FD;border-radius:8px;
                        padding:8px 10px;margin-bottom:6px;font-size:.82rem;">
              <b>{emoji} {nepali}</b><br>
              <span style="color:#0369A1;font-style:italic;">{english}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Process button
    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
    process_btn = st.button(
        "⚙️ Process Voice Query",
        type="primary",
        use_container_width=True,
        disabled=(audio_bytes is None),
    )
    if audio_bytes is None:
        st.caption("☝️ Record or upload audio first.")

    if process_btn and audio_bytes:
        fname = getattr(uploaded, "name", "query.wav") if uploaded else "query.wav"
        with st.spinner("🎙️ Running STT → NLP → TTS pipeline…"):
            try:
                files = {"file": (fname, audio_bytes, "audio/wav")}
                resp = requests.post(f"{BACKEND_URL}/process", files=files, timeout=20)
                if resp.status_code == 200:
                    st.session_state["voice_result"] = resp.json()
                    st.toast("✅ Processing complete!", icon="🎙️")
                else:
                    st.error(f"Backend error {resp.status_code}")
                    st.session_state["voice_result"] = None
            except requests.exceptions.ConnectionError:
                st.info("📴 Backend offline — showing demo response.")
                st.session_state["voice_result"] = {
                    "transcription": "मलाई दुई दिन देखि टाउको दुखिरहेको छ र ज्वरो पनि छ।",
                    "translation": "I have had a headache and fever for two days.",
                    "ai_response": (
                        "तपाईंलाई भाइरल ज्वरो हुन सक्छ। प्रशस्त पानी पिउनुहोस्, "
                        "आराम गर्नुहोस्, र ज्वरो ३८°C भन्दा बढी भए प्यारासिटामोल लिनुहोस्।"
                    ),
                    "extracted_symptoms": ["Fever", "Headache"],
                    "audio_response_url": None,
                    "status": "Offline Demo",
                }

# ── Results panel ─────────────────────────────────────────────────────────────
with right:
    st.markdown('<div class="hs-section" style="margin-top:0;">🤖 AI Response</div>', unsafe_allow_html=True)

    if "voice_result" in st.session_state and st.session_state["voice_result"]:
        r = st.session_state["voice_result"]

        result_steps = [
            ("1️⃣", "Transcription", "Speech → Text", r.get("transcription", "—"), "#0EA5E9", "hs-card-grad-sky"),
            ("2️⃣", "Translation",   "Nepali → English", r.get("translation", "—"), "#7C3AED", "hs-card-grad-violet"),
        ]
        for num, title, subtitle, value, color, card_cls in result_steps:
            st.markdown(f"""
            <div class="hs-card {card_cls}" style="padding:16px 20px;">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
                <span style="font-size:1.1rem;">{num}</span>
                <div>
                  <div style="font-weight:700;color:{color};font-size:.88rem;">{title}</div>
                  <div style="font-size:.72rem;color:#94A3B8;text-transform:uppercase;
                              letter-spacing:.05em;">{subtitle}</div>
                </div>
              </div>
              <div style="color:#1E293B;font-size:.93rem;line-height:1.6;">{value}</div>
            </div>
            """, unsafe_allow_html=True)

        # Extracted symptoms
        symptoms = r.get("extracted_symptoms", [])
        if symptoms:
            chips = " ".join(
                f'<span class="badge badge-teal" style="margin:2px 3px;">{s}</span>'
                for s in symptoms
            )
            st.markdown(f"""
            <div class="hs-card hs-card-grad-teal" style="padding:16px 20px;">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">
                <span style="font-size:1.1rem;">3️⃣</span>
                <div style="font-weight:700;color:#0D9488;font-size:.88rem;">Detected Symptoms</div>
              </div>
              <div>{chips}</div>
            </div>
            """, unsafe_allow_html=True)

        # AI medical response
        ai_resp = r.get("ai_response", "—")
        st.markdown(f"""
        <div class="hs-card hs-card-grad-emerald" style="padding:16px 20px;">
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">
            <span style="font-size:1.1rem;">4️⃣</span>
            <div>
              <div style="font-weight:700;color:#059669;font-size:.88rem;">AI Medical Advice</div>
              <div style="font-size:.72rem;color:#94A3B8;text-transform:uppercase;
                          letter-spacing:.05em;">Nepali Voice Response</div>
            </div>
          </div>
          <div style="color:#1E293B;font-size:.95rem;line-height:1.7;">{ai_resp}</div>
        </div>
        """, unsafe_allow_html=True)

        # Audio response
        audio_url = r.get("audio_response_url")
        if audio_url:
            st.markdown("""
            <div style="font-weight:700;font-size:.9rem;color:#334155;margin:8px 0 6px;">
              🔊 Audio Response (Nepali TTS)
            </div>
            """, unsafe_allow_html=True)
            try:
                st.audio(audio_url, format="audio/mp3")
            except Exception:
                st.info("Audio file unavailable. gTTS may not be installed.")
        else:
            st.markdown("""
            <div class="alert-info" style="margin-top:8px;">
              🔇 Audio synthesis unavailable — install <code>gTTS</code>:
              <code>pip install gTTS</code>
            </div>
            """, unsafe_allow_html=True)

        status = r.get("status", "")
        if status == "Offline Demo":
            st.markdown("""
            <div class="alert-urgent" style="margin-top:8px;">
              <b style="color:#D97706;">📴 Demo Mode</b> — Start backend for live processing:
              <code>python run.py --backend</code>
            </div>
            """, unsafe_allow_html=True)
        elif status:
            st.caption(f"📡 Pipeline status: {status}")
    else:
        st.markdown("""
        <div class="hs-card" style="text-align:center;padding:60px 24px;">
          <div style="font-size:3.5rem;margin-bottom:14px;">🎙️</div>
          <div style="font-family:'Poppins',sans-serif;font-weight:700;color:#334155;
                      margin-bottom:8px;">Ready to Listen</div>
          <div style="color:#94A3B8;font-size:.9rem;">
            Record or upload audio on the left,<br>
            then click <b style="color:#D97706;">⚙️ Process Voice Query</b>
          </div>
        </div>
        """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hs-footer">🎙️ Voice processing uses Google STT with Nepali language support · 🔒 Audio never stored permanently</div>', unsafe_allow_html=True)
