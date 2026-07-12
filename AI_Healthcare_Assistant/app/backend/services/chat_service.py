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

    # ── WOUNDS & INJURIES ────────────────────────────────────────────────────
    (["wound", "cut", "bleeding", "घाउ", "काटिएको", "रगत"],
     "🩹 **Wound / Cut / Bleeding**\n\n"
     "**Stop bleeding first:**\n"
     "- Apply firm direct pressure with clean cloth for 10+ minutes\n"
     "- Elevate the injured limb above heart level\n"
     "- Do NOT remove the cloth — add more on top if soaking through\n\n"
     "**Clean the wound:**\n"
     "- Rinse with clean running water for 5 minutes\n"
     "- Apply antiseptic (iodine or betadine) if available\n"
     "- Cover with clean bandage\n\n"
     "**See a doctor if:** Deep/gaping wound needing stitches · animal bite · wound won't stop bleeding · signs of infection (pus, swelling, red streaks)\n\n"
     "📞 **Call 102** for severe uncontrolled bleeding."),

    (["burn", "जलेको", "fire", "scald", "hot water"],
     "🔥 **Burn Injury**\n\n"
     "**Immediate action:**\n"
     "- Cool under running cold water for 20 minutes — do NOT use ice\n"
     "- Remove jewellery/clothing near burn (before swelling)\n"
     "- Cover loosely with clean non-fluffy cloth\n\n"
     "**❌ Do NOT:**\n"
     "- Apply butter, toothpaste, or any cream\n"
     "- Break blisters\n"
     "- Use ice\n\n"
     "**See a doctor immediately if:** Burn larger than palm size · on face/hands/genitals · deep/white/charred burn · chemical or electrical burn\n\n"
     "📞 **Call 102** for severe burns."),

    (["fracture", "broken bone", "हड्डी भाँचिएको", "sprain", "bone"],
     "🦴 **Fracture / Broken Bone**\n\n"
     "**What to do:**\n"
     "- Immobilise the injured limb — do NOT try to straighten it\n"
     "- Make a splint using sticks/boards padded with cloth\n"
     "- Apply ice pack wrapped in cloth (20 min on, 20 min off)\n"
     "- Elevate the limb if possible\n\n"
     "**Go to hospital for X-ray.** Never try to 'put the bone back'.\n\n"
     "**Emergency — call 102:** Open fracture (bone through skin) · hip/pelvis/spine fracture · loss of feeling below injury"),

    (["eye", "आँखा", "eye pain", "red eye", "vision", "conjunctivitis"],
     "👁️ **Eye Problems**\n\n"
     "**Red/itchy eyes (conjunctivitis):**\n"
     "- Clean with cool boiled water + clean cloth (separate for each eye)\n"
     "- Do NOT share towels · Wash hands frequently\n"
     "- Antibiotic eye drops if bacterial (prescribed)\n\n"
     "**Something in the eye:**\n"
     "- Flush with clean water · Do NOT rub\n\n"
     "**Eye injury:**\n"
     "- Cover gently with clean pad — do NOT press\n"
     "- Go to hospital immediately\n\n"
     "**Emergency:** Sudden vision loss · severe eye pain · chemical splash → hospital immediately"),

    (["ear", "कान", "ear pain", "earache", "ear infection", "hearing"],
     "👂 **Ear Pain / Ear Infection**\n\n"
     "**Common causes:** Middle ear infection (otitis media), swimmer's ear, or foreign object.\n\n"
     "**Home care:**\n"
     "- Warm compress against the ear for pain relief\n"
     "- Keep ear dry — avoid swimming\n"
     "- Paracetamol for pain\n\n"
     "**See a doctor if:** Pain lasting >2 days · discharge from ear · hearing loss · fever · child under 2 years\n\n"
     "❌ Do NOT insert anything into the ear canal."),

    # ── CHILDREN'S HEALTH ────────────────────────────────────────────────────
    (["child fever", "baby fever", "infant fever", "बच्चालाई ज्वरो", "शिशु"],
     "👶 **Fever in Children / Infants**\n\n"
     "**For children 3 months – 5 years:**\n"
     "- Paracetamol syrup: 10–15mg/kg every 4–6h\n"
     "- Keep child cool — remove extra clothing\n"
     "- Lukewarm sponge bath (not cold)\n"
     "- Push fluids: breast milk, ORS, water\n\n"
     "**Go to hospital IMMEDIATELY if:**\n"
     "- Infant under 3 months with any fever (>38°C)\n"
     "- Child has febrile seizure (convulsion with fever)\n"
     "- Fever >39°C not responding to Paracetamol\n"
     "- Child very drowsy, won't wake, or has stiff neck\n\n"
     "📞 **Call 102** for infant convulsions."),

    (["convulsion", "seizure", "fits", "खिँचाउनु", "epilepsy"],
     "⚡ **Seizure / Convulsion — 🚨 EMERGENCY**\n\n"
     "**During the seizure:**\n"
     "1. Lay person on their side (recovery position)\n"
     "2. Clear area of hard/sharp objects\n"
     "3. Time the seizure\n"
     "4. ❌ Do NOT hold them down or put anything in mouth\n"
     "5. ❌ Do NOT give water or food during seizure\n\n"
     "**After seizure:** Place in recovery position · stay until fully conscious\n\n"
     "📞 **Call 102 immediately** if: First seizure ever · lasts >5 minutes · no recovery · pregnant"),

    (["diarrhea child", "child diarrhea", "बच्चालाई पखाला", "baby loose stool"],
     "💧 **Diarrhea in Children**\n\n"
     "**Most dangerous:** Dehydration in children — can be fatal within hours.\n\n"
     "**Immediate treatment:**\n"
     "- ORS (Jeevan Jal) — 50–100ml after every loose stool for small children\n"
     "- Continue breastfeeding (never stop during diarrhea)\n"
     "- Zinc 10mg daily for 10–14 days (children <5 years)\n"
     "- Continue normal feeding as soon as child will eat\n\n"
     "**Hospital IMMEDIATELY if:** Blood in stool · child very weak/drowsy · no tears/sunken eyes · no urine for 6h+"),

    (["malnutrition", "underweight", "कुपोषण", "stunting", "wasting", "MUAC"],
     "🌾 **Malnutrition in Children**\n\n"
     "**Warning signs:**\n"
     "- Very thin with visible ribs and hip bones\n"
     "- MUAC (mid-upper arm circumference) <11.5cm in children 6m–5y\n"
     "- Swollen legs/feet with thin body\n"
     "- Hair turning reddish/falling out\n"
     "- Child not growing or gaining weight\n\n"
     "**What to do:**\n"
     "- Visit health post for growth monitoring and Vitamin A supplementation\n"
     "- Increase calorie-dense foods: lentils, eggs, fortified flour, peanut paste\n"
     "- Treat underlying infections\n\n"
     "Severe malnutrition needs hospital care — do not delay."),

    (["newborn", "नवजात", "umbilical cord", "नाभी", "jaundice newborn", "newborn care"],
     "🍼 **Newborn Care**\n\n"
     "**Essential in first hours/days:**\n"
     "- Initiate breastfeeding within 1 hour of birth\n"
     "- Keep warm — skin-to-skin contact with mother\n"
     "- Vitamin K injection at birth (at health facility)\n"
     "- Eye ointment for infection prevention\n"
     "- Umbilical cord: keep clean and dry — do NOT apply anything\n\n"
     "**Danger signs — hospital immediately:**\n"
     "- Not feeding · Fast/difficult breathing · Severe jaundice (yellow) · Fever or cold body\n"
     "- Cord red/smelly · Baby very floppy or won't wake\n\n"
     "📞 **Call 102** for any sick newborn."),

    # ── RESPIRATORY & LUNG ───────────────────────────────────────────────────
    (["asthma", "दम", "inhaler", "wheeze", "wheezing"],
     "💨 **Asthma**\n\n"
     "**During an attack:**\n"
     "- Sit upright, stay calm\n"
     "- Use reliever inhaler (salbutamol — blue) immediately: 4 puffs with spacer\n"
     "- Breathe slowly and deeply\n"
     "- Repeat every 20 minutes up to 3 times\n\n"
     "**📞 Call 102 if:** No inhaler · not improving after 3 doses · lips turning blue · can't speak in sentences\n\n"
     "**Daily management:** Take preventer inhaler every day as prescribed · Avoid triggers (dust, smoke, cold air, strong smells)"),

    (["pneumonia", "chest infection", "निमोनिया", "lung infection"],
     "🫁 **Pneumonia**\n\n"
     "**Symptoms:** High fever · rapid/difficult breathing · productive cough · chest pain · chills\n\n"
     "**This needs medical treatment — antibiotics are required.**\n\n"
     "**What to do:**\n"
     "- Visit health post immediately for assessment\n"
     "- Take antibiotics as prescribed — complete the full course\n"
     "- Rest · plenty of fluids · Paracetamol for fever\n\n"
     "**Hospital immediately if:** Very fast breathing · ribs visible when breathing · lips blue · infant or elderly · not improving after 48h on antibiotics"),

    (["tuberculosis", "TB", "टीबी", "tbc", "t.b"],
     "🦠 **Tuberculosis (TB / टीबी)**\n\n"
     "**Symptoms:** Cough lasting >2 weeks · blood in cough · night sweats · weight loss · prolonged fever\n\n"
     "**What to do:**\n"
     "- Visit health post for free sputum test and chest X-ray\n"
     "- TB treatment is FREE in Nepal — DOTS program at all health posts\n"
     "- Treatment takes 6 months — NEVER stop early even if feeling better\n"
     "- Cough into elbow/tissue · Ventilate your home\n\n"
     "TB is curable with complete treatment. Do not miss doses."),

    (["cold", "runny nose", "sinus", "नाक बग्नु", "flu", "influenza"],
     "🤧 **Cold / Flu**\n\n"
     "**Home care:**\n"
     "- Rest and drink warm fluids (tea, soup, warm water with honey)\n"
     "- Steam inhalation for blocked nose\n"
     "- Salt-water gargle for sore throat (½ tsp salt in warm water)\n"
     "- Paracetamol for fever and body aches\n\n"
     "**Antibiotics are NOT needed** for a viral cold — they do not help.\n\n"
     "**See a doctor if:** Fever >38.5°C lasting >3 days · earache · severe sinus pain · difficulty breathing · symptoms getting worse after 7 days"),

    (["sore throat", "tonsils", "घाँटी दुख्नु", "throat pain", "tonsillitis"],
     "😮 **Sore Throat / Tonsillitis**\n\n"
     "**Home care:**\n"
     "- Salt-water gargle 3–4 times daily (½ tsp salt + warm water)\n"
     "- Warm honey-lemon tea soothes the throat\n"
     "- Paracetamol for pain and fever\n"
     "- Drink cool fluids and eat soft foods\n\n"
     "**See a doctor if:** Severe pain making swallowing impossible · high fever >38.5°C · white patches on tonsils · symptoms lasting >1 week · difficulty opening mouth\n\n"
     "Bacterial tonsillitis needs antibiotics — do not self-prescribe."),

    # ── DIGESTIVE & ABDOMINAL ────────────────────────────────────────────────
    (["stomach pain", "abdominal pain", "पेट दुख्नु", "stomachache", "cramps"],
     "🤕 **Stomach / Abdominal Pain**\n\n"
     "**Common causes:** Gas, indigestion, constipation, gastritis, or infection.\n\n"
     "**Home care:**\n"
     "- Drink warm water · Light diet (avoid spicy, fried food)\n"
     "- Walk gently to help pass gas\n"
     "- Warm compress on abdomen for cramping\n\n"
     "**See a doctor if:** Severe/worsening pain · fever with abdominal pain · pain after injury · no bowel movement for 3+ days · pain in right lower abdomen (could be appendix)\n\n"
     "**Emergency — call 102:** Rigid/board-hard abdomen · severe pain with vomiting blood"),

    (["constipation", "कब्जियत", "no stool", "hard stool"],
     "🚽 **Constipation**\n\n"
     "**Home care:**\n"
     "- Drink 8–10 glasses of water daily\n"
     "- Eat high-fibre foods: whole grains, fruits, vegetables, lentils\n"
     "- Exercise daily — walking helps bowel movement\n"
     "- Do not ignore the urge to go\n"
     "- Warm prune juice or warm water with lemon in morning helps\n\n"
     "**See a doctor if:** No bowel movement for 5+ days · blood in stool · severe pain · unintentional weight loss · constipation alternating with diarrhea"),

    (["acidity", "acid reflux", "gastritis", "heartburn", "GERD", "एसिडिटी"],
     "🔥 **Acidity / Heartburn / Gastritis**\n\n"
     "**Symptoms:** Burning sensation in chest/stomach, sour taste, bloating, nausea.\n\n"
     "**Home care:**\n"
     "- Eat smaller, more frequent meals\n"
     "- Avoid spicy, fatty, fried food · No alcohol or tobacco\n"
     "- Don't lie down immediately after eating (wait 2–3 hours)\n"
     "- Elevate head of bed slightly\n"
     "- Antacids (available at pharmacy) give quick relief\n\n"
     "**See a doctor if:** Symptoms daily for >2 weeks · difficulty swallowing · weight loss · black/tarry stools"),

    (["food poisoning", "food-borne", "contaminated food", "खाना विष"],
     "🤢 **Food Poisoning**\n\n"
     "**Symptoms:** Nausea, vomiting, diarrhea within hours of eating contaminated food.\n\n"
     "**Home care:**\n"
     "- Stop eating solids for 4–6 hours — clear fluids only\n"
     "- ORS to prevent dehydration — most important\n"
     "- Ginger tea helps nausea\n"
     "- Rest completely\n\n"
     "**See a doctor if:** Bloody diarrhea · symptoms lasting >48h · signs of dehydration · high fever · neurological symptoms (blurred vision, weakness)\n\n"
     "**Prevention:** Cook food thoroughly · Wash hands · Don't eat food left at room temperature for >2h"),

    (["worms", "intestinal worms", "कीड़ा", "roundworm", "pinworm", "deworming"],
     "🪱 **Intestinal Worms**\n\n"
     "**Signs:** Stomach pain/cramping · poor appetite · weight loss · itching around anus (pinworms) · worms visible in stool\n\n"
     "**Treatment:**\n"
     "- Albendazole 400mg single dose (adults and children >2 years)\n"
     "- Available free at many health posts\n"
     "- Treat all family members at the same time\n\n"
     "**Prevention:**\n"
     "- Wash hands before eating and after toilet\n"
     "- Wear footwear · Boil drinking water\n"
     "- Deworm children every 6 months"),

    # ── SKIN CONDITIONS ──────────────────────────────────────────────────────
    (["rash", "skin rash", "हिउँडे", "itchy skin", "urticaria", "hives", "allergy rash"],
     "🌿 **Skin Rash / Hives**\n\n"
     "**Possible causes:** Allergic reaction, heat rash, insect bite, eczema, or infection.\n\n"
     "**Home care:**\n"
     "- Cool the area with cold damp cloth\n"
     "- Calamine lotion soothes itching\n"
     "- Antihistamine (Cetirizine or Chlorphenamine) reduces allergic rash\n"
     "- Identify and remove the trigger (soap, food, plant contact)\n\n"
     "**See a doctor if:** Rash spreads rapidly · comes with fever · blisters form · face/throat swelling · difficulty breathing after rash appears\n\n"
     "📞 **Call 102:** Throat swelling + rash = anaphylaxis emergency"),

    (["scabies", "खुजली", "itching", "खाजी", "lice", "जुम्रा"],
     "🦠 **Scabies / Severe Itching**\n\n"
     "**Scabies signs:** Intense itching (worse at night) · Small bumps/burrow tracks between fingers, wrists, waist\n\n"
     "**Treatment:**\n"
     "- Permethrin 5% cream: apply to entire body from neck down · wash off after 8–12h\n"
     "- Treat ALL household members simultaneously\n"
     "- Wash all clothing/bedding in hot water\n\n"
     "**Head lice:** Fine-tooth comb after applying coconut oil · Repeat weekly\n\n"
     "Scabies is very common in Nepal and fully curable."),

    (["eczema", "dermatitis", "dry skin", "skin inflammation"],
     "🌸 **Eczema / Dermatitis**\n\n"
     "**Symptoms:** Dry, itchy, red, scaly skin patches — commonly on elbows, knees, hands.\n\n"
     "**Management:**\n"
     "- Moisturise skin daily with petroleum jelly or coconut oil\n"
     "- Use mild, fragrance-free soap\n"
     "- Avoid triggers: harsh soap, wool, synthetic fabric, sweating, stress\n"
     "- Hydrocortisone 1% cream (prescribed) reduces flares\n\n"
     "**See a doctor if:** Infection signs (warm, weeping, yellow crust) · not responding to moisturising · severe and widespread"),

    (["fungal", "ringworm", "tinea", "athlete's foot", "candida", "daad"],
     "🍄 **Fungal Skin Infection**\n\n"
     "**Signs:** Red ring-shaped patches · scaling · itching · may affect feet (athlete's foot) or groin\n\n"
     "**Treatment:**\n"
     "- Clotrimazole or Miconazole antifungal cream (pharmacy)\n"
     "- Apply to affected area + 2cm beyond edge, twice daily for 4 weeks\n"
     "- Keep area clean and DRY — fungi love moisture\n\n"
     "**Prevention:** Dry between toes after bathing · Wear loose cotton clothing · Don't share towels/clothing"),

    (["wound infection", "pus", "abscess", "infected wound", "cellulitis"],
     "⚠️ **Wound Infection / Abscess**\n\n"
     "**Signs of infection:** Redness · warmth · swelling · pus discharge · red streaks spreading from wound · fever\n\n"
     "**What to do:**\n"
     "- Clean gently with clean water and antiseptic\n"
     "- Cover with clean dressing\n"
     "- Antibiotics are needed — see a health worker\n\n"
     "**Emergency — call 102:** Red streaks spreading up arm/leg (septicaemia) · severe swelling · high fever with wound · abscess on face"),

    # ── MENTAL HEALTH ────────────────────────────────────────────────────────
    (["depression", "sad", "mental health", "मानसिक", "anxiety", "tension", "stress"],
     "💙 **Mental Health — Depression & Anxiety**\n\n"
     "Your feelings are valid and you are not alone.\n\n"
     "**Signs of depression:** Persistent sadness · loss of interest · poor sleep · fatigue · hopelessness\n\n"
     "**Signs of anxiety:** Constant worry · restlessness · racing heart · difficulty breathing · panic attacks\n\n"
     "**What helps:**\n"
     "- Talk to a trusted friend, family member, or community health worker\n"
     "- Regular sleep schedule, exercise, and time outdoors\n"
     "- Avoid alcohol — it worsens mental health\n\n"
     "**Seek professional help:** Counsellor at district health post · Nepal mental health helpline\n\n"
     "You deserve support. Asking for help is a sign of strength, not weakness."),

    (["suicide", "self harm", "self-harm", "आत्महत्या", "kill myself"],
     "💙 **Crisis Support — You Matter**\n\n"
     "If you or someone you know is having thoughts of suicide or self-harm, please reach out immediately.\n\n"
     "**Nepal helplines:**\n"
     "📞 **TPO Nepal:** 01-4460760\n"
     "📞 **Mental Health Helpline:** 1166 (Health Desk)\n"
     "📞 **Emergency:** 100 (Police) or 102 (Ambulance)\n\n"
     "**Right now:**\n"
     "- Stay with the person — do not leave them alone\n"
     "- Remove access to means (medicines, sharp objects)\n"
     "- Go to nearest hospital emergency\n\n"
     "Help is available. Recovery is possible. You are not alone."),

    (["alcohol", "drinking", "मदिरा", "addiction", "substance abuse"],
     "🍺 **Alcohol / Substance Abuse**\n\n"
     "**Health effects of heavy drinking:**\n"
     "Liver disease · high blood pressure · depression · family violence · poor nutrition\n\n"
     "**Getting help:**\n"
     "- Talk to a health worker or community leader openly\n"
     "- Gradual reduction is safer than sudden stopping for heavy drinkers\n"
     "- Withdrawal from heavy alcohol use can be dangerous — medical supervision needed\n\n"
     "**Warning:** Never stop very heavy alcohol use suddenly without medical guidance — can cause dangerous withdrawal seizures.\n\n"
     "Support is available at district hospitals and NGO centres in Nepal."),

    (["sleep", "insomnia", "निद्रा", "can't sleep", "sleeping problem"],
     "😴 **Sleep Problems / Insomnia**\n\n"
     "**Home care:**\n"
     "- Fixed sleep and wake time every day (even weekends)\n"
     "- No screens (phone/TV) 1 hour before bed\n"
     "- Dark, quiet, cool sleeping room\n"
     "- Avoid caffeine (tea/coffee) after 2pm\n"
     "- Light exercise during the day helps\n"
     "- Warm glass of milk before bed\n\n"
     "**See a doctor if:** Poor sleep affecting daily life for >1 month · sleeping only 3–4h/night · snoring loudly + stopping breathing (sleep apnoea)"),

    # ── WOMEN'S HEALTH ───────────────────────────────────────────────────────
    (["menstruation", "period", "महिनावारी", "menstrual pain", "dysmenorrhoea"],
     "🌸 **Menstruation / Period Pain**\n\n"
     "**Pain relief:**\n"
     "- Paracetamol 500–1000mg or Ibuprofen 400mg with food\n"
     "- Hot water bottle or warm compress on lower abdomen\n"
     "- Light exercise (walking) often reduces cramps\n\n"
     "**Hygiene:** Change sanitary pad/cloth every 4–6h to prevent infection\n\n"
     "**See a doctor if:** Extremely heavy bleeding (soaking pad every hour) · severe pain not relieved by medication · periods stopping for 3+ months · bleeding between periods"),

    (["breastfeeding", "breast milk", "स्तनपान", "latch", "milk supply"],
     "🤱 **Breastfeeding Support**\n\n"
     "**Breast milk is the best food for babies 0–6 months — exclusively.**\n\n"
     "**Tips for success:**\n"
     "- Feed on demand — 8–12 times per day in newborns\n"
     "- Ensure deep latch — baby's mouth covers most of areola\n"
     "- Both breasts per feed\n"
     "- Mother eats well and drinks enough fluids\n\n"
     "**Common problems:**\n"
     "- Sore nipples: correct latch position · air dry after feeding\n"
     "- Engorgement: feed more frequently · warm compress before, cold after\n"
     "- Mastitis (red painful breast + fever): continue feeding + see doctor for antibiotics"),

    (["cervical cancer", "cervix", "white discharge", "vaginal discharge", "STI", "sexual health"],
     "🩺 **Women's Reproductive Health**\n\n"
     "**Abnormal vaginal discharge:**\n"
     "- Yellow/green or foul-smelling discharge may indicate infection\n"
     "- See a health worker for examination — many infections are easily treated\n\n"
     "**Cervical cancer prevention:**\n"
     "- VIA screening (Visual Inspection with Acetic acid) — free at health posts\n"
     "- HPV vaccine available for girls 9–14 years\n"
     "- Annual check-up recommended for sexually active women\n\n"
     "**See a doctor for:** Unusual discharge · bleeding after sex · pelvic pain · irregular periods"),

    (["family planning", "contraception", "birth control", "गर्भ निरोधक"],
     "👫 **Family Planning / Contraception**\n\n"
     "**Free options available at health posts in Nepal:**\n"
     "- 💊 Oral contraceptive pills (daily)\n"
     "- 💉 Depo-Provera injection (every 3 months)\n"
     "- 🔵 IUD (Copper-T) — lasts 10 years\n"
     "- 🛡️ Condoms — also prevent STIs\n"
     "- Implant (Jadelle) — lasts 5 years\n\n"
     "**Emergency contraception:** Take within 72 hours of unprotected sex (available at pharmacies)\n\n"
     "All methods are confidential. Talk to a health worker to choose the right option."),

    # ── NUTRITION & VITAMINS ─────────────────────────────────────────────────
    (["vitamin", "nutrition", "पोषण", "iron deficiency", "anaemia", "anaemia"],
     "🥗 **Nutrition & Vitamins**\n\n"
     "**Iron deficiency anaemia** (very common in Nepal):\n"
     "Signs: Pale skin/eyelids · fatigue · shortness of breath · dizziness\n"
     "Treatment: Iron tablets daily (best absorbed with Vitamin C like orange juice)\n\n"
     "**Vitamin A deficiency:**\n"
     "Signs: Night blindness · frequent infections in children\n"
     "Prevention: Vitamin A drops for children 6m–5y (free at health posts twice yearly)\n\n"
     "**Iodine deficiency:**\n"
     "Signs: Goitre (swollen neck) · intellectual disability in children\n"
     "Prevention: Use iodised salt exclusively\n\n"
     "Eat a balanced diet: lentils, eggs, green vegetables, dairy, whole grains."),

    (["ors", "oral rehydration", "jeevan jal", "rehydration", "electrolyte"],
     "💧 **ORS — Oral Rehydration Solution**\n\n"
     "**ORS (Jeevan Jal) is life-saving** for diarrhea and dehydration.\n\n"
     "**Packet ORS:**\n"
     "- Dissolve 1 sachet in 1 litre of clean/boiled water\n"
     "- Give 200ml after every loose stool (adults: 250–500ml)\n"
     "- Use within 24 hours · Store in cool place\n\n"
     "**Homemade ORS (if packets unavailable):**\n"
     "1 litre boiled water + 6 level teaspoons sugar + ½ level teaspoon salt\n\n"
     "**How much to give:**\n"
     "- Infants <2 yrs: 50–100ml per stool\n"
     "- Children 2–10 yrs: 100–200ml per stool\n"
     "- Adults: as much as they want"),

    (["fasting", "not eating", "loss of appetite", "भोक नलाग्नु", "anorexia"],
     "🍽️ **Loss of Appetite**\n\n"
     "**Common causes:** Illness (fever, infection), stress, medication side effects, or anaemia.\n\n"
     "**What to do:**\n"
     "- Eat small, frequent meals instead of large ones\n"
     "- Soft, easy-to-digest foods: khichdi, dal-rice, banana, curd\n"
     "- Stay hydrated even if not hungry\n"
     "- Treat underlying illness causing the poor appetite\n\n"
     "**See a doctor if:** Not eating for >2 days · significant unintentional weight loss · loss of appetite with fatigue + night sweats (may indicate TB)"),

    (["obesity", "overweight", "weight loss", "diet", "तौल घटाउने"],
     "⚖️ **Healthy Weight Management**\n\n"
     "**Practical steps:**\n"
     "- Eat more: vegetables, lentils, whole grains, fruits\n"
     "- Eat less: white rice, sugar, fried food, processed snacks\n"
     "- Portion control — use smaller plate\n"
     "- Walk 30–45 minutes daily\n"
     "- Drink water before meals\n"
     "- No sugary drinks or alcohol\n\n"
     "**Realistic goal:** 0.5–1 kg weight loss per week is safe and sustainable\n\n"
     "Crash diets are dangerous. Sustainable lifestyle change is key."),

    # ── INFECTIONS & TROPICAL DISEASES ──────────────────────────────────────
    (["kala azar", "visceral leishmaniasis", "kalaazar", "काला अजार"],
     "🦟 **Kala-Azar (Visceral Leishmaniasis)**\n\n"
     "**Symptoms:** Prolonged fever (weeks to months) · enlarged spleen/liver · weight loss · weakness · dark skin patches\n\n"
     "**What to do:**\n"
     "- Visit district hospital immediately for rK39 rapid test (free)\n"
     "- Treatment is FREE in Nepal — Liposomal Amphotericin B injection\n"
     "- Early treatment is essential — untreated kala-azar is fatal\n\n"
     "**Prevention:** Insecticide-treated bed nets · indoor spraying · avoid sandfly bites (active at dusk/dawn)"),

    (["rabies", "dog bite", "animal bite", "कुकुर टोकेको", "rabies vaccine"],
     "🐕 **Animal Bite / Rabies Prevention**\n\n"
     "**Immediate action — do this NOW:**\n"
     "1. Wash the wound vigorously with soap and water for 15 minutes\n"
     "2. Apply antiseptic (iodine/betadine)\n"
     "3. Go to health facility IMMEDIATELY for rabies post-exposure prophylaxis (PEP)\n\n"
     "**Rabies PEP (vaccine) schedule:** Day 0, 3, 7, 14, 28\n"
     "This is FREE at many district health posts.\n\n"
     "❌ Do NOT wait for symptoms — once symptoms appear, rabies is 100% fatal.\n"
     "Any warm-blooded animal bite (dog, cat, monkey, bat) needs PEP evaluation."),

    (["cholera", "हैजा", "rice water stool", "severe diarrhea"],
     "💧 **Cholera**\n\n"
     "**Signs:** Sudden profuse watery 'rice-water' diarrhea · vomiting · rapid dehydration · no fever initially\n\n"
     "**This is a medical EMERGENCY — can kill within hours:**\n"
     "1. Start ORS immediately and continuously\n"
     "2. Go to hospital for IV fluids and antibiotics\n"
     "3. Report to health post — cholera is a notifiable disease\n\n"
     "**Prevention:** Boiled/treated water only · Proper sanitation · Handwashing · Cholera vaccine available"),

    (["meningitis", "stiff neck", "brain infection", "meningeal"],
     "🧠 **Meningitis — 🚨 EMERGENCY**\n\n"
     "**Warning signs:**\n"
     "- Severe headache · stiff neck · high fever\n"
     "- Sensitivity to light and sound\n"
     "- Rash that doesn't fade when pressed with a glass (glass test)\n"
     "- Confusion · drowsiness · seizures\n\n"
     "**📞 Call 102 IMMEDIATELY** — meningitis can kill within 24 hours.\n\n"
     "Do NOT wait to see if it gets better. Go to hospital NOW."),

    (["urinary tract infection", "UTI", "पिसाब जलन", "burning urination", "bladder infection"],
     "🔥 **Urinary Tract Infection (UTI)**\n\n"
     "**Symptoms:** Burning/pain when urinating · frequent urgent need to urinate · cloudy/strong-smelling urine · lower abdominal pain\n\n"
     "**What to do:**\n"
     "- Drink large amounts of water (3+ litres/day)\n"
     "- Antibiotics are needed — visit health post for prescription\n"
     "- Complete the full antibiotic course\n\n"
     "**Prevention:** Drink plenty of water daily · Urinate after sexual intercourse · Wipe front to back\n\n"
     "**Hospital immediately:** Fever + back pain + UTI symptoms (kidney infection)"),

    # ── HEART & CIRCULATION ──────────────────────────────────────────────────
    (["stroke", "brain attack", "paralysis", "facial droop", "FAST", "lato"],
     "🧠 **Stroke — 🚨 CALL 102 NOW**\n\n"
     "**Use FAST to recognise a stroke:**\n"
     "- 😶 **F**ace — drooping on one side?\n"
     "- 💪 **A**rm — one arm weak/can't raise?\n"
     "- 🗣️ **S**peech — slurred or can't speak?\n"
     "- ⏰ **T**ime — call 102 IMMEDIATELY\n\n"
     "**Do NOT:**\n"
     "- Give food or water · Leave alone · Apply traditional remedies\n\n"
     "**Every minute counts** — 'Time is brain'. The faster treatment, the less brain damage."),

    (["palpitation", "heart racing", "irregular heartbeat", "धडकन", "arrhythmia"],
     "❤️ **Heart Palpitations / Racing Heart**\n\n"
     "**Common causes:** Anxiety, caffeine, dehydration, fever, or thyroid problem.\n\n"
     "**What to do (if mild):**\n"
     "- Sit or lie down · Breathe slowly and deeply\n"
     "- Drink water · Avoid caffeine and tobacco\n"
     "- Vagal manoeuvre: bear down gently (like a bowel movement) for 10 seconds\n\n"
     "**Go to hospital if:** Palpitations + chest pain/shortness of breath · fainting · very fast pulse (>150/min) · lasting >30 minutes"),

    (["swollen legs", "oedema", "swelling", "खुट्टा सुनिनु", "fluid retention"],
     "🦵 **Swollen Legs / Oedema**\n\n"
     "**Causes:** Heart failure · kidney problem · liver disease · malnutrition · prolonged standing/sitting\n\n"
     "**Home care (mild):**\n"
     "- Elevate legs above heart level when resting\n"
     "- Reduce salt intake\n"
     "- Light walking\n\n"
     "**See a doctor if:** Swelling in both legs · comes with shortness of breath · swelling of face/abdomen · pitting oedema (thumb-print stays) · sudden onset\n\n"
     "Swelling in one leg could indicate blood clot (DVT) — seek medical care same day."),

    # ── MUSCULOSKELETAL & PAIN ───────────────────────────────────────────────
    (["back pain", "ढाड दुख्नु", "lower back", "spine", "backache"],
     "🦴 **Back Pain**\n\n"
     "**Common causes:** Muscle strain, poor posture, heavy lifting, or disc problem.\n\n"
     "**Home care:**\n"
     "- Continue light activity — bed rest makes back pain worse\n"
     "- Apply warm compress for muscle pain · Ice for first 48h after injury\n"
     "- Paracetamol or Ibuprofen for pain relief\n"
     "- Gentle stretching after pain subsides\n\n"
     "**See a doctor if:** Pain radiates down one leg · numbness/tingling in legs · loss of bladder/bowel control · follows injury · doesn't improve in 2 weeks\n\n"
     "Loss of bladder control with back pain = emergency."),

    (["joint pain", "arthritis", "गाँठो दुख्नु", "knee pain", "hip pain"],
     "🦵 **Joint Pain / Arthritis**\n\n"
     "**Common causes:** Osteoarthritis (wear), rheumatoid arthritis, gout, or injury.\n\n"
     "**Home care:**\n"
     "- Rest the joint during acute pain\n"
     "- Apply warm compress (chronic arthritis) or cold pack (acute injury)\n"
     "- Paracetamol for pain · Ibuprofen reduces inflammation\n"
     "- Gentle range-of-motion exercises daily\n"
     "- Maintain healthy weight — reduces knee/hip stress significantly\n\n"
     "**See a doctor if:** Sudden severe joint swelling with fever (septic arthritis — emergency) · joint locked/can't move · following an injury"),

    (["muscle pain", "body aches", "myalgia", "जीउ दुख्नु", "muscle cramps"],
     "💪 **Muscle Pain / Body Aches**\n\n"
     "**Common causes:** Fever/flu, overexertion, dehydration, or electrolyte imbalance.\n\n"
     "**Home care:**\n"
     "- Rest · Paracetamol or Ibuprofen\n"
     "- Warm bath or warm compress on affected area\n"
     "- Gentle massage\n"
     "- Drink water — dehydration causes muscle cramps\n"
     "- Banana, coconut water, or ORS for electrolytes\n\n"
     "**Leg cramps at night:** Stretch calf — pull toes upward · Walk briefly · Stay hydrated"),

    (["neck pain", "घाँटी दुख्नु", "stiff neck", "cervical"],
     "🦒 **Neck Pain**\n\n"
     "**Common causes:** Poor sleeping position, muscle strain, or prolonged screen use.\n\n"
     "**Home care:**\n"
     "- Apply warm compress for 20 minutes several times daily\n"
     "- Gentle neck stretches (slow, never forceful)\n"
     "- Paracetamol for pain\n"
     "- Check pillow height — too high/low causes neck pain\n\n"
     "**Emergency — call 102:** Stiff neck + high fever + severe headache (meningitis) · neck pain after accident · tingling/weakness in arms"),

    (["dizziness", "vertigo", "chakkar", "चक्कर", "faint", "lightheaded"],
     "😵 **Dizziness / Vertigo / Fainting**\n\n"
     "**Common causes:** Dehydration, standing up too quickly, low blood pressure, anaemia, or ear problem.\n\n"
     "**What to do:**\n"
     "- Sit or lie down immediately to avoid falling\n"
     "- Drink water — dehydration is the most common cause\n"
     "- Rise slowly from sitting/lying position\n"
     "- Eat something if haven't eaten recently\n\n"
     "**See a doctor if:** Recurring dizziness · spinning sensation lasting >1 hour · comes with hearing loss or ringing · associated with chest pain · patient lost consciousness"),

    # ── EYES, ORAL & DENTAL ──────────────────────────────────────────────────
    (["tooth pain", "toothache", "दाँत दुख्नु", "dental", "cavity"],
     "🦷 **Toothache / Dental Pain**\n\n"
     "**Immediate relief:**\n"
     "- Paracetamol 500–1000mg for pain\n"
     "- Clove oil on cotton ball pressed against tooth — natural numbing\n"
     "- Salt-water rinse (½ tsp salt + warm water)\n"
     "- Avoid very hot or cold food/drinks\n\n"
     "**See a dentist as soon as possible.** Dental infections can spread.\n\n"
     "**Emergency:** Swelling of face/jaw · difficulty swallowing/breathing · fever with dental pain → hospital immediately"),

    (["mouth ulcer", "canker sore", "मुखको घाउ", "oral thrush"],
     "👄 **Mouth Ulcers**\n\n"
     "**Home care:**\n"
     "- Salt-water rinse 3–4 times daily\n"
     "- Apply honey directly to ulcer — has antibacterial properties\n"
     "- Avoid spicy, acidic foods until healed\n"
     "- Ensure adequate Vitamin B12, iron, and folic acid\n\n"
     "**Most heal in 7–14 days without treatment.**\n\n"
     "**See a doctor if:** Ulcer >1cm · won't heal in 3 weeks · associated with weight loss · painless ulcer (oral cancer risk) · white patches in mouth"),

    (["jaundice", "yellow eyes", "जण्डिस", "hepatitis", "liver"],
     "💛 **Jaundice / Hepatitis**\n\n"
     "**Signs:** Yellow eyes and skin · dark tea-coloured urine · pale stools · fatigue · loss of appetite · nausea\n\n"
     "**What to do:**\n"
     "- Visit health post for liver function tests and hepatitis testing\n"
     "- Rest completely · Eat light low-fat diet\n"
     "- Drink plenty of fluids · No alcohol at all\n\n"
     "**Common causes in Nepal:** Hepatitis A/E (contaminated water — self-limiting) · Hepatitis B (chronic — needs treatment)\n\n"
     "**Hospital if:** Confusion or disorientation · unable to eat · very dark urine + severe jaundice"),

    (["kidney", "renal", "kidney pain", "kidney stone", "मिर्गौला"],
     "🫘 **Kidney Problems / Kidney Stones**\n\n"
     "**Kidney stone symptoms:** Severe cramping pain in back/side radiating to groin · blood in urine · nausea/vomiting · frequent urination\n\n"
     "**What to do:**\n"
     "- Drink large amounts of water (3–4 litres/day) to flush small stones\n"
     "- Paracetamol or Ibuprofen for pain\n"
     "- Visit health post for urine test and ultrasound\n\n"
     "**Hospital immediately:** Fever with kidney pain (infection) · complete inability to urinate · severe uncontrolled pain"),

    (["thyroid", "goitre", "थाइरोइड", "hypothyroid", "hyperthyroid"],
     "🦋 **Thyroid Problems**\n\n"
     "**Underactive thyroid (hypothyroid):**\n"
     "Signs: Fatigue · weight gain · cold intolerance · constipation · depression · slow heart rate\n\n"
     "**Overactive thyroid (hyperthyroid):**\n"
     "Signs: Weight loss · fast heart rate · sweating · anxiety · tremor · eye bulging\n\n"
     "**Goitre** (swollen neck) is common in Nepal due to iodine deficiency.\n\n"
     "**What to do:** Blood test (TSH) at health post · Daily medication if diagnosed · Use iodised salt to prevent goitre\n\n"
     "Thyroid conditions are very manageable with correct treatment."),

    # ── FIRST AID & EMERGENCIES ──────────────────────────────────────────────
    (["choking", "airway obstruction", "swallowed", "गला थुनिनु"],
     "🚨 **Choking — EMERGENCY**\n\n"
     "**Adult/child over 1 year — Heimlich manoeuvre:**\n"
     "1. Stand behind person, lean them slightly forward\n"
     "2. Give 5 firm back blows between shoulder blades\n"
     "3. If not cleared: 5 abdominal thrusts (hands above navel, pull in and up sharply)\n"
     "4. Alternate 5 back blows + 5 abdominal thrusts until cleared or unconscious\n\n"
     "**Infant under 1 year:**\n"
     "5 back blows face-down · 5 chest thrusts face-up (never abdominal thrusts)\n\n"
     "📞 **Call 102** if person loses consciousness."),

    (["drowning", "near drowning", "पानीमा डुब्नु", "water rescue"],
     "🌊 **Drowning / Near-Drowning**\n\n"
     "1. Call for help · Do NOT enter water unless trained\n"
     "2. Throw rope, branch, or floating object for victim to grab\n"
     "3. Once out of water: lay flat, tilt head back, check breathing\n"
     "4. If not breathing: begin rescue breathing + CPR immediately\n"
     "5. Keep warm · Treat for shock\n\n"
     "📞 **Call 102 immediately** — all near-drowning victims need hospital evaluation even if they seem fine."),

    (["CPR", "cardiac arrest", "resuscitation", "unconscious", "not breathing"],
     "❤️ **CPR — Cardiopulmonary Resuscitation**\n\n"
     "**When to start:** Person is unresponsive and not breathing normally.\n\n"
     "1. 📞 Call 102 FIRST (or ask someone else to call while you do CPR)\n"
     "2. Lay person on firm flat surface\n"
     "3. Heel of hand on centre of chest · Other hand on top\n"
     "4. Press down hard and fast: 30 compressions at 100–120/min (to the beat of 'Stayin' Alive')\n"
     "5. Give 2 rescue breaths (tilt head, lift chin, seal mouth, blow)\n"
     "6. Continue 30:2 until ambulance arrives or person recovers\n\n"
     "**Hands-only CPR** (no rescue breaths) is acceptable if you're untrained."),

    (["heat stroke", "heat exhaustion", "sunstroke", "गर्मीले बिरामी"],
     "🌡️ **Heat Stroke / Heat Exhaustion**\n\n"
     "**Heat exhaustion (less severe):** Heavy sweating · weakness · cold/pale/clammy skin · fast/weak pulse · nausea\n"
     "Treatment: Move to cool shade · Lie down · Cool wet cloths · ORS/water\n\n"
     "**Heat stroke (EMERGENCY):** High body temp (>40°C) · hot/red/dry skin · rapid strong pulse · confusion/unconsciousness\n\n"
     "**For heat stroke:**\n"
     "📞 Call 102 · Move to shade · Cool rapidly with water, wet cloths, fanning · Do NOT give fluids if unconscious"),

    (["hypothermia", "cold exposure", "चिसोले बिरामी", "frostbite"],
     "🥶 **Hypothermia / Cold Exposure**\n\n"
     "**Signs:** Shivering · confusion · pale cold skin · slow/slurred speech · drowsiness · loss of coordination\n\n"
     "**What to do:**\n"
     "1. Move to warm shelter immediately\n"
     "2. Remove wet clothing · Replace with dry warm clothes/blankets\n"
     "3. Give warm drinks (NOT alcohol) if conscious\n"
     "4. Warm centre of body first (chest, neck, groin) — NOT extremities\n"
     "5. Do NOT rub limbs vigorously\n\n"
     "📞 **Call 102** for moderate/severe hypothermia — body temperature below 35°C is dangerous."),

    (["electric shock", "electrocution", "बिजुली लागेको"],
     "⚡ **Electric Shock**\n\n"
     "1. Do NOT touch the victim — turn off power source FIRST\n"
     "2. If can't turn off power: use dry wooden object to push person away from source\n"
     "3. Call 102 immediately\n"
     "4. Check breathing — begin CPR if needed\n"
     "5. Cover burns with clean dry cloth\n"
     "6. Keep patient still — all electric shock victims need hospital evaluation\n\n"
     "Electric shock can cause internal injuries and heart rhythm problems not visible externally."),

    # ── PREVENTION & VACCINATION ─────────────────────────────────────────────
    (["vaccine", "vaccination", "टीका", "immunisation", "child vaccine"],
     "💉 **Vaccination / Immunisation**\n\n"
     "**Nepal's free childhood vaccine schedule (EPI):**\n"
     "- Birth: BCG (TB) + OPV + Hepatitis B\n"
     "- 6 weeks: Pentavalent + OPV + Rotavirus + PCV\n"
     "- 10 weeks: Pentavalent + OPV + Rotavirus + PCV\n"
     "- 14 weeks: Pentavalent + OPV + IPV + PCV\n"
     "- 9 months: Measles-Rubella (MR)\n"
     "- 15 months: MR booster\n\n"
     "**All vaccines are FREE** at health posts.\n\n"
     "Vaccination is the safest way to prevent deadly childhood diseases."),

    (["hand washing", "hygiene", "हात धुनु", "sanitation", "clean water"],
     "🧼 **Handwashing & Hygiene**\n\n"
     "**Handwashing prevents:** Diarrhea, typhoid, hepatitis A, cholera, worms, and colds.\n\n"
     "**When to wash hands:**\n"
     "- Before eating or preparing food\n"
     "- After using toilet\n"
     "- After touching animals\n"
     "- Before touching wounds or babies\n\n"
     "**Correct technique:** Wet → Soap → Scrub 20 seconds (all surfaces) → Rinse → Dry\n\n"
     "**Safe water:** Boil for 1 minute, or use water purification tablets, or filter + solar disinfection."),

    (["mosquito prevention", "insect repellent", "bed net", "लामखुट्टे"],
     "🦟 **Mosquito Prevention**\n\n"
     "Mosquitoes spread: Malaria · Dengue · Japanese Encephalitis · Kala-Azar\n\n"
     "**Protection:**\n"
     "- Sleep under insecticide-treated bed nets (ITNs) every night\n"
     "- Apply repellent (DEET) to exposed skin — especially at dusk and dawn\n"
     "- Wear long-sleeved shirts and long trousers in evenings\n"
     "- Eliminate standing water: empty containers, clear drains, cover water storage\n"
     "- Keep windows/doors screened or closed at night\n\n"
     "ITNs are available free or subsidised from health posts."),

    (["smoking", "tobacco", "चुरोट", "cigarette", "gutkha", "cancer prevention"],
     "🚬 **Smoking & Tobacco**\n\n"
     "**Tobacco causes:** Lung cancer · mouth cancer · heart disease · stroke · COPD · pregnancy complications\n\n"
     "**Quitting benefits:**\n"
     "- 20 min: heart rate normalises\n"
     "- 1 year: heart disease risk halved\n"
     "- 10 years: lung cancer risk falls by half\n\n"
     "**How to quit:**\n"
     "- Set a quit date · Tell family for support\n"
     "- Nicotine replacement (patches/gum) helps\n"
     "- Avoid triggers: alcohol, after meals, stress\n"
     "- Counselling available at district health posts"),

    (["exercise", "physical activity", "व्यायाम", "fitness", "walking"],
     "🏃 **Exercise & Physical Health**\n\n"
     "**WHO recommendations:**\n"
     "- Adults: 150 minutes moderate exercise per week (30 min, 5 days)\n"
     "- Children: 60 minutes active play daily\n\n"
     "**Benefits:** Reduces diabetes · blood pressure · heart disease · depression · obesity\n\n"
     "**Best exercise for rural Nepal:**\n"
     "- Brisk walking 30 min daily — free and highly effective\n"
     "- Farming work counts as exercise\n"
     "- Yoga and stretching for flexibility\n\n"
     "Start slowly and gradually increase. Even 10 minutes daily is better than nothing."),

    # ── COMMON MEDICATIONS ───────────────────────────────────────────────────
    (["ibuprofen", "brufen", "NSAIDs", "anti-inflammatory"],
     "💊 **Ibuprofen (Brufen) Dosage**\n\n"
     "**Adults:** 400mg every 6–8 hours · Maximum 1200mg/day\n"
     "**Children:** 5–10mg/kg every 6–8 hours\n\n"
     "**ALWAYS take with food or milk** — Ibuprofen can irritate the stomach.\n\n"
     "**❌ Do NOT use if:**\n"
     "- Stomach ulcer or gastritis\n"
     "- Kidney problems\n"
     "- Taking blood thinners\n"
     "- Pregnant (especially last 3 months)\n"
     "- Dengue fever (increases bleeding risk)\n\n"
     "Paracetamol is safer for most people — use Ibuprofen only when needed for inflammation."),

    (["amoxicillin", "antibiotic", "antibiotics", "एन्टीबायोटिक"],
     "💊 **Antibiotics — Important Information**\n\n"
     "**Amoxicillin (common antibiotic):**\n"
     "- Adults: 500mg 3 times daily for 5–7 days\n"
     "- Children: 25–50mg/kg/day in 3 divided doses\n\n"
     "**CRITICAL rules for antibiotics:**\n"
     "- ✅ Complete the FULL course — stopping early causes resistance\n"
     "- ❌ Do NOT take antibiotics for colds/flu — they don't work on viruses\n"
     "- ❌ Do NOT share or use leftover antibiotics\n"
     "- ❌ Do NOT self-prescribe — see a health worker first\n\n"
     "Antibiotic resistance is a major problem in Nepal. Use antibiotics wisely."),

    (["antacid", "omeprazole", "ranitidine", "stomach medicine"],
     "💊 **Antacids / Stomach Medicines**\n\n"
     "**Antacids (Aluminium/Magnesium hydroxide):**\n"
     "- Take 1–2 tablets/10ml after meals and at bedtime\n"
     "- Gives quick relief for acidity and heartburn\n\n"
     "**Omeprazole (PPI):**\n"
     "- 20mg once daily before breakfast\n"
     "- For gastritis, acid reflux, or stomach ulcer\n"
     "- Takes 2–3 days for full effect\n\n"
     "**Important:** Persistent stomach pain/heartburn needs proper diagnosis — don't just take antacids indefinitely."),

    (["ORS preparation", "how to make ors", "Jeevan jal preparation", "make rehydration"],
     "💧 **How to Prepare ORS (Jeevan Jal)**\n\n"
     "**Packet ORS (preferred):**\n"
     "1. Wash hands with soap\n"
     "2. Pour entire sachet into 1 litre of boiled (cooled) water\n"
     "3. Stir until fully dissolved\n"
     "4. Use within 24 hours — discard remainder\n\n"
     "**Homemade ORS (if no packets):**\n"
     "- 1 litre boiled water\n"
     "- 6 level teaspoons sugar\n"
     "- ½ level teaspoon salt\n"
     "- Stir well · Taste should be no saltier than tears\n\n"
     "**Do NOT:** Add extra sugar or salt · Use contaminated water · Make in unclean container"),

    # ── ENVIRONMENTAL & DISASTERS ────────────────────────────────────────────
    (["earthquake", "भूकम्प", "disaster", "collapse"],
     "🏚️ **Earthquake Response**\n\n"
     "**During shaking:** DROP · COVER · HOLD ON (under sturdy table or against inner wall)\n\n"
     "**After shaking stops:**\n"
     "- Check yourself and others for injuries\n"
     "- Move outdoors to open area away from buildings\n"
     "- Do NOT use lifts or match/flame (gas leaks)\n"
     "- Expect aftershocks — stay outside\n\n"
     "**Medical priorities after earthquake:**\n"
     "- Control bleeding first (direct pressure)\n"
     "- Do NOT move injured person unless in immediate danger\n"
     "- Crush syndrome: person trapped >1 hour — hospital urgently after rescue\n\n"
     "📞 **Emergency:** 100 (Police) · 102 (Ambulance) · 1155 (Nepal Army)"),

    (["flood", "बाढी", "landslide", "पहिरो", "disaster health"],
     "🌊 **Flood / Landslide Health Risks**\n\n"
     "**Immediate hazards:** Contaminated water · wound infections · drowning · mosquito diseases\n\n"
     "**After flood:**\n"
     "- Boil ALL water before drinking (at least 1 minute)\n"
     "- Clean wounds immediately — flood water is heavily contaminated\n"
     "- Watch for diarrhea outbreaks — cholera risk is high\n"
     "- Report any cases of fever/diarrhea to health post\n"
     "- Sleep under mosquito nets — mosquito breeding spikes after floods\n\n"
     "📞 **NDRRMA helpline:** 1149 (Disaster management)"),

    (["altitude sickness", "mountain sickness", "AMS", "high altitude", "trekking"],
     "🏔️ **Altitude Sickness (AMS)**\n\n"
     "**Symptoms at >2,500m:** Headache · nausea · dizziness · fatigue · poor sleep\n\n"
     "**What to do:**\n"
     "- Stop ascending — acclimatise for 24–48 hours\n"
     "- Drink plenty of water\n"
     "- Paracetamol for headache\n"
     "- Descend if symptoms worsen\n\n"
     "**Life-threatening — DESCEND IMMEDIATELY:**\n"
     "- Confusion · loss of coordination (HACE — brain swelling)\n"
     "- Cough with pink frothy sputum · extreme breathlessness at rest (HAPE — lung fluid)\n\n"
     "Prevention: Ascend max 500m/day above 3,000m · Rest day every 3 days"),

    # ── GENERAL HEALTH QUERIES ───────────────────────────────────────────────
    (["how to stay healthy", "health tips", "स्वस्थ रहने", "healthy lifestyle", "wellness"],
     "🌿 **Healthy Living — Key Tips**\n\n"
     "**5 pillars of good health:**\n"
     "1. 🥗 **Eat well:** Balanced diet — lentils, vegetables, fruits, whole grains, eggs\n"
     "2. 💧 **Stay hydrated:** 8 glasses of water daily\n"
     "3. 🏃 **Exercise:** 30 minutes walking daily\n"
     "4. 😴 **Sleep:** 7–8 hours every night\n"
     "5. 🧘 **Mental health:** Manage stress, connect with community, limit alcohol\n\n"
     "**Also:** Wash hands regularly · Use iodised salt · Get vaccinated · Regular health checkups"),

    (["first aid kit", "medicine box", "home medicines", "दवाइ"],
     "🧰 **Basic Home Medicine Kit for Nepal**\n\n"
     "**Essential medicines:**\n"
     "- Paracetamol (fever, pain)\n"
     "- ORS sachets (Jeevan Jal) — most important\n"
     "- Zinc tablets (children's diarrhea)\n"
     "- Antacid tablets\n"
     "- Antihistamine (Cetirizine — allergies)\n"
     "- Betadine/iodine + cotton + bandage\n"
     "- Thermometer\n"
     "- Torch (for examining patients at night)\n\n"
     "**Store:** Cool dry place · Away from children · Check expiry dates every 6 months"),

    (["health check", "checkup", "health screening", "test", "medical examination"],
     "🩺 **Recommended Health Checkups**\n\n"
     "**Free at Nepal health posts:**\n"
     "- Blood pressure check (everyone >30 years — annually)\n"
     "- Blood sugar test (everyone >40 years — annually)\n"
     "- TB sputum test (if cough >2 weeks)\n"
     "- Malaria rapid test (if fever in endemic area)\n"
     "- Antenatal care (all pregnant women — at least 4 visits)\n"
     "- Child growth monitoring (0–5 years — monthly)\n\n"
     "Early detection saves lives — don't wait until you're very sick."),

    (["ambulance", "emergency number", "hospital", "health post", "नेपाल एम्बुलेन्स"],
     "📞 **Nepal Emergency Numbers & Services**\n\n"
     "| Service | Number |\n"
     "|---------|--------|\n"
     "| 🚑 Ambulance | **102** |\n"
     "| 🚓 Police | **100** |\n"
     "| 🔥 Fire | **101** |\n"
     "| 📞 National Emergency | **112** |\n"
     "| 🏥 Health Hotline | **1166** |\n"
     "| 💙 Mental Health | **1166** |\n"
     "| 🏚️ Disaster (NDRRMA) | **1149** |\n"
     "| 🪖 Nepal Army | **1155** |\n\n"
     "**Nearest health post:** Ask your community health worker (FCHV) for directions."),

    (["hello", "hi", "namaste", "नमस्ते", "help", "what can you do"],
     "👋 **नमस्ते! Hello!**\n\n"
     "I am **Hamro Swasthya AI** — your offline health assistant for rural Nepal.\n\n"
     "**I can help you with:**\n"
     "- 🌡️ Fever, cough, headache, diarrhea, vomiting\n"
     "- 🐍 Snake bites, burns, wounds, fractures\n"
     "- 🦟 Malaria, typhoid, dengue, TB, kala-azar\n"
     "- 💊 Medicine doses (paracetamol, antibiotics, ORS)\n"
     "- 👶 Child health, newborn care, vaccines\n"
     "- 🤱 Pregnancy, breastfeeding, family planning\n"
     "- 💙 Mental health, depression, anxiety\n"
     "- ❤️ Heart disease, stroke, diabetes, blood pressure\n"
     "- 🏔️ Altitude sickness, earthquake, flood response\n\n"
     "Ask your question in **Nepali or English** — I understand both!\n\n"
     "📞 Emergency: **102** (Ambulance) · **112** (National Emergency)"),

]


def offline_response(user_text: str) -> str:
    """Returns the best matching offline KB entry, or a helpful generic reply."""
    t = user_text.lower()
    for keywords, response in OFFLINE_KB:
        if any(kw.lower() in t or kw in user_text for kw in keywords):
            return response
    return (
        "🏥 **Hamro Swasthya AI — Offline Mode**\n\n"
        "I couldn't find a specific match for your query in my offline knowledge base.\n\n"
        "**Try asking about any of these 100+ topics:**\n\n"
        "🚨 **Emergencies:** Snake Bite · Chest Pain · Breathing Difficulty · Choking · "
        "CPR · Drowning · Stroke · Seizure · Electric Shock · Meningitis\n\n"
        "🦟 **Infections:** Malaria · Typhoid · Dengue · TB · Kala-Azar · Cholera · "
        "Rabies/Animal Bite · Pneumonia · UTI · Worms\n\n"
        "🌡️ **Common Symptoms:** Fever · Cough · Headache · Diarrhea · Vomiting · "
        "Stomach Pain · Constipation · Dizziness · Body Aches · Sore Throat\n\n"
        "🩹 **Injuries & Skin:** Wounds · Burns · Fractures · Rash · Scabies · "
        "Eczema · Fungal Infection · Wound Infection\n\n"
        "❤️ **Chronic Diseases:** Hypertension · Diabetes · Asthma · Thyroid · "
        "Arthritis · Kidney Stones · Jaundice/Hepatitis\n\n"
        "👶 **Child Health:** Child Fever · Malnutrition · Newborn Care · "
        "Child Diarrhea · Vaccines · Deworming\n\n"
        "🤱 **Women's Health:** Pregnancy · Breastfeeding · Period Pain · "
        "Family Planning · Reproductive Health\n\n"
        "💊 **Medicines:** Paracetamol · Ibuprofen · Antibiotics · Antacids · ORS preparation\n\n"
        "💙 **Mental Health:** Depression · Anxiety · Sleep Problems · Alcohol Abuse · Crisis Support\n\n"
        "🏔️ **Other:** Altitude Sickness · Earthquake · Flood · Nutrition · "
        "Healthy Lifestyle · Emergency Numbers\n\n"
        "**For full GPT-powered responses:** Add `OPENAI_API_KEY` to `config/secrets.env` and restart.\n\n"
        "📞 Emergency: **102** (Ambulance) · **112** (National Emergency) · **1166** (Health Hotline)"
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
