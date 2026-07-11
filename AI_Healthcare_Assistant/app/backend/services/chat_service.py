"""
AI Chat Service — OpenAI GPT + rich offline medical knowledge base.
Loads secrets.env at import time and retries on first request if key was absent.
"""
import logging
import os
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

_here = os.path.dirname(os.path.abspath(__file__))
for _c in [
    os.path.join(_here, "..", "..", "..", "config", "secrets.env"),
    os.path.join(_here, "..", "..", "..", "config", ".env"),
]:
    if os.path.exists(_c):
        load_dotenv(_c, override=False)
        break

SYSTEM_PROMPT = """You are Hamro Swasthya AI, a compassionate AI health assistant for rural Nepal.
RULES:
1. Reply in the user's language (Nepali→Nepali, English→English).
2. Structure every medical answer: explanation → home care → when to seek help → emergency numbers.
3. NEVER diagnose definitively — use "this may be" or "common causes include".
4. Prefer generic medicine names. Keep answers to 3-5 paragraphs.
5. For non-medical queries, politely redirect to health topics.
6. Always end with a disclaimer that your advice supplements professional care.
7. Use emojis to make responses warm and easy to scan.
Nepal emergency: 102 (ambulance), 112 (national emergency)."""

# Specific/emergency entries come BEFORE generic fever/cough so they match first
OFFLINE_KB: list[tuple[list[str], str]] = [
    (["snake", "साप", "bite", "टोकेको", "saap"],
     "🐍 **Snake Bite — 🚨 EMERGENCY**\n\n"
     "1. Keep patient CALM and STILL\n"
     "2. Immobilise limb BELOW heart level\n"
     "3. Remove rings/watches/tight clothing near bite\n"
     "4. ❌ Do NOT cut, suck, or apply tourniquet\n"
     "5. ❌ No ice, herbs, or traditional remedies\n"
     "6. Go to hospital IMMEDIATELY — anti-venom is the ONLY treatment\n\n"
     "📞 **Call 102 NOW** — every minute matters."),

    (["chest pain", "छाती दुख", "heart attack", "cardiac"],
     "❤️ **Chest Pain — 🚨 CALL 102 NOW**\n\n"
     "1. 📞 Call 102 immediately — do not wait\n"
     "2. Sit patient upright, loosen all tight clothing\n"
     "3. Keep calm and reassured\n"
     "4. ❌ No food, water, or medication\n"
     "5. Begin CPR if unresponsive\n\n"
     "⚠️ Chest pain always needs urgent medical evaluation."),

    (["breathe", "breath", "सास", "breathing", "sas", "shortness of breath"],
     "🫁 **Breathing Difficulty — 🚨 EMERGENCY**\n\n"
     "1. Sit upright — never lay flat\n"
     "2. Loosen all tight clothing (neck, chest)\n"
     "3. Use prescribed inhaler if available\n"
     "4. Open windows for fresh air\n"
     "5. 📞 **Call 102 immediately**\n\n"
     "⚠️ Do not leave patient alone."),

    (["malaria", "मलेरिया", "mosquito", "maleria"],
     "🦟 **Malaria**\n\n"
     "**Symptoms:** Cyclic fever + chills + sweating + body aches (every 48–72h)\n\n"
     "**What to do:**\n"
     "- Visit health post for rapid diagnostic test (RDT) immediately\n"
     "- Artemisinin combination therapy (ACT) is effective — available at health posts\n"
     "- Rest and stay hydrated · Paracetamol for fever\n\n"
     "**Prevention:** Mosquito nets · Repellent · Eliminate standing water\n\n"
     "⚕️ Do not self-medicate — incorrect treatment causes drug resistance."),

    (["typhoid", "टाइफाइड", "typhoid fever"],
     "🦠 **Typhoid Fever**\n\n"
     "**Symptoms:** Persistent rising fever · severe headache · weakness · abdominal pain\n\n"
     "**What to do:**\n"
     "- Widal test / blood culture at health post\n"
     "- Full antibiotic course (Azithromycin or Ciprofloxacin — complete it)\n"
     "- Rest and good nutrition\n\n"
     "**Prevention:** Boiled water only · Handwashing · Typhoid vaccine\n\n"
     "⚕️ Typhoid is fully treatable when caught early."),

    (["dengue", "डेंगी", "dengue fever"],
     "🦟 **Dengue Fever**\n\n"
     "**Symptoms:** Sudden high fever · severe headache + eye pain · 'breakbone' body aches · rash\n\n"
     "**What to do:**\n"
     "- Hospital immediately for NS1 antigen test\n"
     "- Lots of fluids: ORS, coconut water, fruit juice\n"
     "- Paracetamol for fever — ❌ NEVER Aspirin or Ibuprofen (bleeding risk)\n\n"
     "**Emergency signs — call 102:** Bleeding from nose/gums · blood in urine · severe vomiting"),

    (["fever", "ज्वरो", "temperature", "jwaro", "jwro", "jvaro", "joro"],
     "🌡️ **Fever (ज्वरो)**\n\n"
     "**What it may be:** Viral/bacterial infection, malaria, or typhoid.\n\n"
     "**Home care:**\n"
     "- Rest and drink plenty of fluids (water, ORS, coconut water)\n"
     "- Paracetamol 500mg if temperature >38°C\n"
     "- Sponge with lukewarm (not cold) water\n"
     "- Light clothing, cool room\n\n"
     "**See a doctor if:** >39°C · lasts >3 days · comes with rash, stiff neck, or confusion\n\n"
     "📞 Emergency: **102** · ⚕️ Visit nearest health post"),

    (["cough", "खोकी", "khoki", "khansi", "खाँसी"],
     "😮‍💨 **Cough (खोकी)**\n\n"
     "**Home care:**\n"
     "- Warm water + honey + ginger (very effective)\n"
     "- Steam inhalation 10 min twice daily\n"
     "- Avoid cold drinks, smoke, dusty areas\n"
     "- Head slightly elevated while sleeping\n\n"
     "**See a doctor if:** Blood in cough · lasts >2 weeks · comes with chest pain or high fever\n\n"
     "⚕️ This advice supplements but does not replace professional care."),

    (["headache", "टाउको दुख", "tauko", "टाउको"],
     "🤕 **Headache (टाउको दुखाई)**\n\n"
     "**Common causes:** Dehydration, tension, eyestrain, fever, migraine\n\n"
     "**Home care:**\n"
     "- Drink 2–3 glasses of water immediately\n"
     "- Rest in a quiet dark room\n"
     "- Cold compress on forehead\n"
     "- Paracetamol 500–1000mg\n\n"
     "**Emergency — call 102 if:** Sudden severe 'thunderclap' headache · vision changes · stiff neck"),

    (["diarrhea", "loose stool", "पखाला", "पातलो दिसा", "diarrhoea"],
     "💧 **Diarrhea (पखाला)**\n\n"
     "**Most important — prevent dehydration:**\n"
     "- ORS (Jeevan Jal) — 200ml after every loose stool\n"
     "- Homemade: 1L boiled water + 6 tsp sugar + ½ tsp salt\n"
     "- Eat: boiled rice, banana, plain crackers\n"
     "- Avoid: dairy, fried food, raw vegetables\n\n"
     "**See a doctor if:** Bloody · lasts >2 days · high fever\n\n"
     "⚕️ Consult a professional for persistent symptoms."),

    (["vomit", "nausea", "बान्ता", "वाकवाकी", "ulti"],
     "🤢 **Vomiting (बान्ता)**\n\n"
     "**Home care:**\n"
     "- Sip 2–3 tbsp clear fluids every 5–10 minutes\n"
     "- Ginger tea helps nausea\n"
     "- No solid food for 2–4 hours after last episode\n"
     "- Gradually resume bland foods (rice, banana, toast)\n\n"
     "**See a doctor if:** Lasts >24h · contains blood · severe abdominal pain\n\n"
     "⚕️ This advice supplements but does not replace professional care."),

    (["paracetamol", "dose", "dosage", "medicine", "tablet", "pcm", "acetaminophen"],
     "💊 **Paracetamol Dosage**\n\n"
     "**Adults (≥12 yrs):** 500–1000mg every 4–6h · Max **4000mg/day**\n\n"
     "**Children:** 10–15mg/kg per dose every 4–6h\n"
     "*(Example: 20kg child → 200–300mg per dose)*\n\n"
     "**Warnings:**\n"
     "- ❌ Never exceed daily maximum\n"
     "- ❌ No alcohol\n"
     "- ❌ Check cold/flu medicines — many already contain paracetamol\n\n"
     "⚕️ Overdose causes serious liver damage."),

    (["dehydration", "water", "thirst", "dry mouth", "dark urine", "পানী"],
     "💧 **Dehydration**\n\n"
     "**Signs:** Dry mouth · dark urine · dizziness · weakness · sunken eyes\n\n"
     "**Treatment:**\n"
     "- ORS (Jeevan Jal) — best for moderate dehydration\n"
     "- Homemade: 1L boiled water + 6 tsp sugar + ½ tsp salt\n"
     "- Coconut water and fruit juice also help\n\n"
     "**Call 102 if:** Confused · cannot swallow · no urine for 8h+\n\n"
     "IV fluids may be needed for severe dehydration."),

    (["blood pressure", "bp", "hypertension", "ब्लड प्रेसर", "उच्च रक्तचाप"],
     "🩸 **Blood Pressure / Hypertension**\n\n"
     "High BP (>140/90) often has NO symptoms — 'silent killer'.\n\n"
     "**What to do:** Free BP check at health post · Take medication daily (never skip) · "
     "Reduce salt · No alcohol/tobacco · 30 min exercise daily\n\n"
     "**Emergency — call 102:** Sudden severe headache · vision changes · "
     "chest pain · one-sided weakness (stroke signs)\n\n"
     "⚕️ Hypertension is very manageable with consistent care."),

    (["diabetes", "sugar", "blood sugar", "मधुमेह"],
     "🍬 **Diabetes (मधुमेह)**\n\n"
     "**Symptoms:** Excessive thirst · frequent urination · weight loss · "
     "blurred vision · slow wound healing\n\n"
     "**What to do:** Fasting blood sugar test at health post · Regular medication · "
     "Low-sugar diet · 30 min daily exercise\n\n"
     "**Low blood sugar emergency:** Sweating + shaking + confusion → "
     "Give glucose/juice immediately\n\n"
     "⚕️ Diabetes is fully manageable with consistent care."),

    (["pregnant", "pregnancy", "गर्भवती", "गर्भावस्था", "antenatal"],
     "🤱 **Pregnancy Care**\n\n"
     "**Essential:** 4 ANC visits · Iron+Folic Acid daily · Nutritious diet · "
     "Sleep on left side from 2nd trimester\n\n"
     "**Danger signs — hospital IMMEDIATELY:**\n"
     "Heavy bleeding · Severe headache + vision changes · Severe swelling · "
     "Baby not moving · Fever >38°C\n\n"
     "📞 **Call 102** for any obstetric emergency."),
]


def offline_response(user_text: str) -> str:
    """Returns the best matching offline KB entry, or a helpful generic reply."""
    t = user_text.lower()
    for keywords, response in OFFLINE_KB:
        if any(kw.lower() in t or kw in user_text for kw in keywords):
            return response
    return (
        "🏥 **Hamro Swasthya AI — Offline Mode**\n\n"
        "I couldn't find a specific match for your query.\n\n"
        "**Topics I can answer offline:**\n"
        "Snake Bite · Chest Pain · Breathing Difficulty · Malaria · Typhoid · Dengue · "
        "Fever · Cough · Headache · Diarrhea · Vomiting · Paracetamol dosage · "
        "Dehydration · Blood Pressure · Diabetes · Pregnancy\n\n"
        "**For full GPT responses:** Add `OPENAI_API_KEY` to `config/secrets.env` and restart.\n\n"
        "📞 Emergency: **102** (Ambulance) · **112** (National Emergency)"
    )


class ChatService:
    def __init__(self):
        self._client = None
        self._api_key: str = ""
        self._reload_key_and_init()

    def _reload_key_and_init(self) -> None:
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if not key:
            logger.info("OPENAI_API_KEY not set — offline fallback active.")
            self._client = None
            self._api_key = ""
            return
        if key == self._api_key and self._client is not None:
            return  # already initialised with this key
        self._api_key = key
        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self._api_key)
            logger.info("OpenAI client initialised successfully.")
        except ImportError:
            logger.warning("openai package not installed — pip install openai")
            self._client = None
        except Exception as exc:
            logger.error(f"OpenAI init failed: {exc}")
            self._client = None

    @property
    def is_online(self) -> bool:
        if self._client is None:
            self._reload_key_and_init()   # lazy retry
        return self._client is not None

    def chat(self, message: str, history: list[dict],
             language: str = "Auto-detect", model: str = "gpt-4o") -> str:
        if model == "offline":
            return offline_response(message)
        if not self.is_online:
            return offline_response(message)

        lang_hint = ""
        if language == "नेपाली (Nepali)":
            lang_hint = "\n\nIMPORTANT: Respond entirely in Nepali (Devanagari script)."
        elif language == "English":
            lang_hint = "\n\nIMPORTANT: Respond in English only."

        messages = [{"role": "system", "content": SYSTEM_PROMPT + lang_hint}]
        for h in history[-10:]:
            if h.get("role") in ("user", "assistant") and h.get("content"):
                messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": message})

        try:
            resp = self._client.chat.completions.create(
                model=model, messages=messages, max_tokens=800, temperature=0.65,
            )
            return resp.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"OpenAI call failed: {exc}")
            err = str(exc).lower()
            if any(k in err for k in ("api_key", "authentication", "unauthorized", "invalid_api_key")):
                self._client = None
                self._api_key = ""
                return ("⚠️ **API Key Error** — update `OPENAI_API_KEY` in `config/secrets.env`.\n\n"
                        + offline_response(message))
            if "rate_limit" in err:
                return "⚠️ **Rate limit reached** — wait a moment.\n\n" + offline_response(message)
            if "insufficient_quota" in err or "quota" in err:
                return ("⚠️ **OpenAI quota exceeded** — top up at platform.openai.com/billing.\n\n"
                        + offline_response(message))
            if "model_not_found" in err or "model not found" in err:
                return (f"⚠️ **Model '{model}' unavailable** — try GPT-3.5 Turbo.\n\n"
                        + offline_response(message))
            return offline_response(message)


chat_service = ChatService()
