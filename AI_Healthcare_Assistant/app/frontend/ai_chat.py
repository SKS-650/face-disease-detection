"""
💬 AI Health Chat
- Polls /api/v1/chat/status to show GPT / offline badge
- Sends messages to /api/v1/chat with full history
- Rich offline KB as local fallback when backend is completely unreachable
- Markdown rendered correctly using st.markdown inside st.chat_message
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

BACKEND_CHAT   = "http://localhost:8000/api/v1/chat"
BACKEND_STATUS = "http://localhost:8000/api/v1/chat/status"
REQUEST_TIMEOUT = 30   # seconds


# ── Rich local fallback KB (used ONLY when backend is completely unreachable) ──
_LOCAL_KB: list[tuple[list[str], str]] = [
    (["fever","ज्वरो","temperature","jwaro"],
     "🌡️ **Fever** — Rest, drink fluids, Paracetamol 500mg if >38°C. "
     "See a doctor if >39°C, lasts >3 days, or comes with rash/stiff neck.\n\n"
     "📞 Emergency: **102**"),
    (["cough","खोकी","khoki"],
     "😮‍💨 **Cough** — Warm water + honey + ginger. Steam inhalation. "
     "See a doctor if blood in cough or lasting >2 weeks."),
    (["headache","टाउको","tauko"],
     "🤕 **Headache** — Drink water (dehydration is common), rest in dark room, "
     "Paracetamol. Seek emergency care for sudden severe 'thunderclap' headache."),
    (["diarrhea","loose stool","पखाला"],
     "💧 **Diarrhea** — Drink ORS (Jeevan Jal) after every stool. "
     "Eat rice, banana. See doctor if bloody or >2 days."),
    (["vomit","nausea","बान्ता"],
     "🤢 **Vomiting** — Sip clear fluids every 5 min. Ginger tea helps. "
     "See doctor if persistent or contains blood."),
    (["snake","साप","bite","टोकेको"],
     "🐍 **Snake Bite 🚨** — Immobilise limb BELOW heart. No cuts/suction/tourniquet. "
     "Hospital IMMEDIATELY. 📞 **102** — anti-venom is the only treatment."),
    (["chest","heart","छाती"],
     "❤️ **Chest Pain 🚨** — 📞 Call **102** NOW. Sit patient upright, loosen clothing. "
     "Begin CPR if unresponsive."),
    (["breath","सास","breathing","shortness"],
     "🫁 **Breathing Difficulty 🚨** — Sit upright, loosen clothing, use inhaler if available. "
     "📞 Call **102** immediately."),
    (["malaria","मलेरिया","mosquito"],
     "🦟 **Malaria** — Cyclic fever + chills + sweating. Visit health post for RDT test. "
     "ACT treatment available there. Sleep under mosquito nets."),
    (["typhoid","टाइफाइड"],
     "🦠 **Typhoid** — Persistent fever, headache, abdominal pain. "
     "Widal test at health post. Drink boiled water only."),
    (["dengue","डेंगी"],
     "🦟 **Dengue** — Sudden fever, severe body aches, rash. "
     "Paracetamol only (❌ no ibuprofen/aspirin). Hospital immediately for warning signs."),
    (["paracetamol","dose","dosage","medicine","tablet"],
     "💊 **Paracetamol** — Adults: 500–1000mg every 4–6h, max 4000mg/day. "
     "Children: 10–15mg/kg per dose. Never exceed daily max."),
    (["dehydration","water","thirst","पानी"],
     "💧 **Dehydration** — ORS or homemade (1L water + 6tsp sugar + ½tsp salt). "
     "Seek help if no urine for 8h or patient is confused."),
    (["blood pressure","bp","hypertension"],
     "🩸 **Hypertension** — Take medication daily, reduce salt, exercise. "
     "📞 Call **102** for severe headache + vision changes (possible stroke)."),
    (["diabetes","sugar","मधुमेह"],
     "🍬 **Diabetes** — Regular medication, low-sugar diet, daily exercise. "
     "Low blood sugar emergency: give sugar/juice immediately."),
    (["pregnant","pregnancy","गर्भवती"],
     "🤱 **Pregnancy** — 4 ANC visits, Iron+Folic Acid daily, nutritious diet. "
     "📞 **102** for bleeding, severe headache, or baby not moving."),
]


def _local_offline_reply(text: str) -> str:
    """Used only when the backend server itself is unreachable."""
    t = text.lower()
    for keywords, reply in _LOCAL_KB:
        if any(kw.lower() in t or kw in text for kw in keywords):
            return reply
    return (
        "🏥 **Offline Mode** — Backend server not reachable.\n\n"
        "Start it with `python run.py --backend`, then refresh.\n\n"
        "I can answer offline questions about: Fever · Cough · Headache · Diarrhea · "
        "Snake Bite · Chest Pain · Malaria · Typhoid · Dengue · Paracetamol dosage · "
        "Dehydration · Blood Pressure · Diabetes · Pregnancy\n\n"
        "📞 **Emergency:** Call **102** (Ambulance) or **112** (National Emergency)"
    )


# ── Suggestion list ────────────────────────────────────────────────────────────
SUGGESTIONS = [
    ("🌡️", "What are the symptoms of typhoid fever?"),
    ("🇳🇵", "मलाई ज्वरो र खोकी छ, के गर्ने?"),
    ("🐍", "How to treat a snake bite before reaching hospital?"),
    ("💧", "Best foods and drinks during diarrhea?"),
    ("👶", "मेरो बच्चालाई धेरै ज्वरो आएको छ — के गर्ने?"),
    ("🦟", "How to prevent malaria in rural areas?"),
    ("💊", "What is the safe paracetamol dose for adults and children?"),
    ("💧", "Signs of dehydration in children — how to treat?"),
    ("🩸", "How to manage high blood pressure without medicine?"),
    ("🤱", "Danger signs during pregnancy I should know?"),
]

MODEL_MAP = {
    "🚀 GPT-4o (Best)":        "gpt-4o",
    "⚡ GPT-3.5 Turbo (Fast)": "gpt-3.5-turbo",
    "📴 Offline Knowledge Base": "offline",
}

# ── Session state init ─────────────────────────────────────────────────────────
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": (
                "नमस्ते! 👋 म तपाईंको **AI स्वास्थ्य सहायक** हुँ।\n\n"
                "I can help you with:\n"
                "- 🩺 **Symptom explanations** and possible causes\n"
                "- 🏥 **First-aid guidance** for emergencies\n"
                "- 💊 **Medicine information** and dosage queries\n"
                "- 🌿 **Health tips** for common rural conditions in Nepal\n"
                "- 🦟 **Disease prevention** (malaria, typhoid, dengue)\n\n"
                "Ask me in **Nepali 🇳🇵** or **English 🇬🇧** — I understand both!"
            ),
        }
    ]

if "chat_lang" not in st.session_state:
    st.session_state.chat_lang = "Auto-detect"

if "chat_mode" not in st.session_state:
    st.session_state.chat_mode = list(MODEL_MAP.keys())[0]

# ── Check backend / GPT status ────────────────────────────────────────────────
@st.cache_data(ttl=10)   # re-check every 10 seconds
def _get_chat_status() -> dict:
    try:
        r = requests.get(BACKEND_STATUS, timeout=3)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {"gpt_available": False, "model": "offline", "message": "Backend not reachable."}

status = _get_chat_status()
gpt_available  = status.get("gpt_available", False)
backend_online = status.get("model") != "offline" or "not reachable" not in status.get("message", "")

# Re-evaluate backend_online more precisely
try:
    _ping = requests.get("http://localhost:8000/", timeout=2)
    backend_online = _ping.status_code == 200
except Exception:
    backend_online = False

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hs-hero hs-hero-teal" style="padding:36px 40px;">
  <div class="hs-hero-badge">💬 &nbsp;AI Health Chat</div>
  <h1>💬 AI Health Chat</h1>
  <p>Ask anything about health, symptoms, medicines or first-aid —<br>
  powered by GPT with a Nepali-aware medical context. 🇳🇵</p>
</div>
""", unsafe_allow_html=True)

# ── Status bar ────────────────────────────────────────────────────────────────
if not backend_online:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#FFFBEB,#FEF3C7);
                border:1.5px solid #FDE68A;border-left:4px solid #D97706;
                border-radius:10px;padding:12px 18px;margin-bottom:4px;
                display:flex;align-items:center;gap:12px;">
      <span style="font-size:1.3rem;">⚠️</span>
      <span style="color:#78350F;font-size:.9rem;">
        <b>Backend server not running.</b> Start it with
        <code>python run.py --backend</code> for full GPT-powered responses.
        Answering with offline knowledge base.
      </span>
    </div>
    """, unsafe_allow_html=True)
elif gpt_available:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#ECFDF5,#D1FAE5);
                border:1.5px solid #6EE7B7;border-left:4px solid #059669;
                border-radius:10px;padding:10px 18px;margin-bottom:4px;
                display:flex;align-items:center;gap:12px;">
      <span style="font-size:1.2rem;">✅</span>
      <span style="color:#065F46;font-size:.88rem;">
        <b>GPT is connected and ready.</b> Responses powered by OpenAI.
      </span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#F0F9FF,#E0F2FE);
                border:1.5px solid #BAE6FD;border-left:4px solid #0EA5E9;
                border-radius:10px;padding:10px 18px;margin-bottom:4px;
                display:flex;align-items:center;gap:12px;">
      <span style="font-size:1.2rem;">📴</span>
      <span style="color:#0C4A6E;font-size:.88rem;">
        <b>Backend online · GPT unavailable</b> — no API key set.
        Add <code>OPENAI_API_KEY</code> to <code>config/secrets.env</code>.
        Using rich offline knowledge base.
      </span>
    </div>
    """, unsafe_allow_html=True)

# ── Main layout ───────────────────────────────────────────────────────────────
chat_col, ctrl_col = st.columns([3, 1], gap="large")

# ─── Controls ──────────────────────────────────────────────────────────────────
with ctrl_col:
    st.markdown("""
    <div style="font-family:'Poppins',sans-serif;font-weight:700;font-size:.95rem;
                color:#0EA5E9;padding:4px 0 10px;">⚙️ Chat Settings</div>
    """, unsafe_allow_html=True)

    lang = st.selectbox(
        "🌐 Response Language",
        ["Auto-detect", "English", "नेपाली (Nepali)"],
        key="chat_lang_select",
    )
    st.session_state.chat_lang = lang

    mode = st.selectbox(
        "🤖 AI Engine",
        list(MODEL_MAP.keys()),
        key="chat_model_select",
    )
    st.session_state.chat_mode = mode

    # Engine status pill
    if MODEL_MAP[mode] == "offline":
        pill = '<span class="badge badge-amber">📴 Offline KB</span>'
    elif gpt_available and backend_online:
        pill = f'<span class="badge badge-emerald">✅ {MODEL_MAP[mode]}</span>'
    else:
        pill = '<span class="badge badge-rose">❌ GPT unavailable — offline KB</span>'

    st.markdown(f"<div style='margin:4px 0 12px;'>{pill}</div>", unsafe_allow_html=True)

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_messages = [st.session_state.chat_messages[0]]
        st.cache_data.clear()
        st.rerun()

    # Session stats
    total_msgs = len(st.session_state.chat_messages) - 1
    user_msgs  = sum(1 for m in st.session_state.chat_messages if m["role"] == "user")
    st.markdown(f"""
    <div class="hs-card" style="padding:12px 14px;margin-top:4px;">
      <div style="font-weight:700;font-size:.82rem;color:#64748B;margin-bottom:8px;">
        📊 Session Stats
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <span class="badge badge-sky">💬 {total_msgs} messages</span>
        <span class="badge badge-violet">👤 {user_msgs} from you</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Quick suggestions
    st.markdown("""
    <div style="font-family:'Poppins',sans-serif;font-weight:700;font-size:.88rem;
                color:#334155;margin:12px 0 6px;">💡 Quick Questions</div>
    """, unsafe_allow_html=True)

    for emoji, suggestion in SUGGESTIONS:
        short = suggestion[:30] + ("…" if len(suggestion) > 30 else "")
        if st.button(f"{emoji} {short}", key=f"sug_{hash(suggestion)}", use_container_width=True):
            st.session_state["_pending_msg"] = suggestion
            st.rerun()

    # Disclaimer
    st.markdown("""
    <div class="hs-card hs-card-grad-amber" style="padding:10px 12px;margin-top:8px;font-size:.76rem;">
      ⚠️ <b style="color:#D97706;">Disclaimer:</b>
      <span style="color:#78350F;">AI responses are informational only.
      Always consult a qualified healthcare professional.</span>
    </div>
    """, unsafe_allow_html=True)

# ─── Chat window ───────────────────────────────────────────────────────────────
with chat_col:
    # Render all messages using st.chat_message so markdown renders properly
    chat_container = st.container(height=520)
    with chat_container:
        for msg in st.session_state.chat_messages:
            if msg["role"] == "user":
                with st.chat_message("user", avatar="👤"):
                    st.markdown(msg["content"])
            else:
                with st.chat_message("assistant", avatar="🏥"):
                    st.markdown(msg["content"])

    # Consume any pending suggestion
    pending = st.session_state.pop("_pending_msg", None)

    # Chat input — must be outside the height-constrained container
    user_input = st.chat_input("Ask a health question in English or Nepali… 🩺")

    if pending:
        user_input = pending

    # ── Handle send ───────────────────────────────────────────────────────────
    if user_input and user_input.strip():
        user_text = user_input.strip()
        st.session_state.chat_messages.append({"role": "user", "content": user_text})

        with st.spinner("🤔 Thinking…"):
            selected_model = MODEL_MAP.get(st.session_state.chat_mode, "gpt-4o")
            payload = {
                "message": user_text,
                "history": [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.chat_messages[:-1]
                    if m.get("role") in ("user", "assistant")
                ][-10:],
                "language": st.session_state.chat_lang,
                "model": selected_model,
            }

            reply = ""
            is_gpt = False

            if not backend_online:
                # Backend completely unreachable — use local KB
                reply = _local_offline_reply(user_text)
                is_gpt = False
            else:
                try:
                    resp = requests.post(BACKEND_CHAT, json=payload, timeout=REQUEST_TIMEOUT)
                    if resp.status_code == 200:
                        data   = resp.json()
                        reply  = data.get("reply", "⚠️ Empty response from server.")
                        is_gpt = data.get("is_gpt", False)
                    else:
                        reply  = f"⚠️ Backend error {resp.status_code}.\n\n" + _local_offline_reply(user_text)
                        is_gpt = False
                except requests.exceptions.Timeout:
                    reply  = "⏱️ **Request timed out.** The server took too long to respond.\n\n" + _local_offline_reply(user_text)
                    is_gpt = False
                except requests.exceptions.ConnectionError:
                    reply  = _local_offline_reply(user_text)
                    is_gpt = False
                except Exception as exc:
                    reply  = f"⚠️ Unexpected error: {exc}\n\n" + _local_offline_reply(user_text)
                    is_gpt = False

        # Tag offline replies so the user knows the source
        if not is_gpt and not reply.startswith("⚠️") and not reply.startswith("⏱️"):
            reply = reply + "\n\n---\n*📴 Answered from offline knowledge base.*"

        st.session_state.chat_messages.append({"role": "assistant", "content": reply})
        st.cache_data.clear()   # refresh status badge on next render
        st.rerun()

# ── Footer tip ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(90deg,#F0F9FF,#F5F3FF);
            border:1px solid #E0F2FE;border-radius:10px;padding:11px 18px;
            margin-top:6px;display:flex;align-items:center;gap:12px;font-size:.84rem;color:#334155;">
  <span style="font-size:1.2rem;">💡</span>
  <span>
    <b>Tip:</b> Type in <b>Nepali</b> to get Nepali responses.
    For full GPT access, add <code>OPENAI_API_KEY</code> to <code>config/secrets.env</code>.
    &nbsp;|&nbsp; Emergency: <b style="color:#E11D48;">102</b> (Ambulance)
    · <b style="color:#E11D48;">112</b> (National Emergency)
  </span>
</div>
""", unsafe_allow_html=True)
