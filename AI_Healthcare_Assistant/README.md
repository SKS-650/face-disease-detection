<div align="center">

# 🏥 Hamro Swasthya AI
### *Intelligent Healthcare for Rural Nepal*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.58-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.12-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org)
[![License](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge)](LICENSE)

**An offline-first, Nepali-aware AI health assistant combining machine learning,
deep learning, GPT, and voice technology — designed for communities with limited
access to doctors or reliable internet.**

[🚀 Quick Start](#-quick-start) • [✨ Features](#-features) • [🏗️ Architecture](#️-architecture) • [📁 Project Structure](#-project-structure) • [🔧 Configuration](#-configuration) • [📡 API Reference](#-api-reference)

---

</div>

## 🌏 The Problem We're Solving

Over **80% of Nepal's population** lives in rural areas where:

- 🏥 The nearest doctor may be hours away on foot
- 📶 Internet connectivity is intermittent or absent
- 🗣️ Healthcare information is rarely available in Nepali
- 💸 Diagnostic labs and specialists are unaffordable
- 🚨 Emergency response times can be life-threatening

**Hamro Swasthya AI** bridges this gap with an AI system that runs **fully offline on a single low-cost device**, understands **Nepali language**, and puts clinical-grade triage and guidance into the hands of rural health workers and patients alike.

---

## ✨ Features

| Feature | Description | Technology |
|---------|-------------|------------|
| 🩺 **AI Symptom Checker** | Predict diseases from symptoms in Nepali or English | Random Forest ML |
| 🔬 **Skin Disease Analyzer** | Classify 19 skin conditions from a photo | MobileNetV3 CNN |
| 💬 **AI Health Chat** | Conversational medical assistant with offline fallback | GPT-4o / GPT-3.5 |
| 🎙️ **Voice Assistant** | Nepali speech → diagnosis → Nepali voice reply | STT + NLP + gTTS |
| ⏰ **Medicine Reminders** | Offline medication schedule management | SQLite |
| 🚨 **Emergency SOS** | AI triage + broadcast to health posts | Rule Engine + ML |
| 📜 **Health History** | Private local health record timeline | SQLite |

### 🔑 Key Design Principles

- **📴 Offline-first** — Core features work without internet. GPT degrades gracefully to a keyword-based medical knowledge base.
- **🇳🇵 Nepali-native** — Supports Devanagari script input/output, Nepali STT, and Nepali TTS throughout.
- **🔒 Privacy by design** — All patient records stored in a local SQLite database. Zero cloud dependency for data.
- **⚡ Low-resource** — Designed to run on modest hardware (CPU inference, no GPU required for core features).
- **🛡️ Graceful degradation** — Every feature has an offline fallback so the system never silently fails.

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND  (port 8501)               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────┐ │
│  │ Symptom  │ │  Skin    │ │  AI Chat │ │  Voice   │ │  SOS  │ │
│  │ Checker  │ │Detector  │ │  (GPT)   │ │Assistant │ │ Alert │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬───┘ │
└───────┼────────────┼────────────┼────────────┼────────────┼─────┘
        │   HTTP REST (requests)  │            │            │
┌───────┼────────────┼────────────┼────────────┼────────────┼─────┐
│       │       FASTAPI BACKEND  (port 8000)    │            │     │
│  ┌────▼─────┐ ┌────▼─────┐ ┌────▼─────┐ ┌───▼──────┐ ┌───▼───┐ │
│  │ /disease │ │  /skin   │ │  /chat   │ │  /voice  │ │/emerg.│ │
│  │  routes  │ │  routes  │ │  routes  │ │  routes  │ │routes │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬───┘ │
│       │            │            │            │            │     │
│  ┌────▼─────┐ ┌────▼─────┐ ┌────▼─────┐ ┌───▼──────┐ ┌───▼───┐ │
│  │ Disease  │ │  Skin    │ │  Chat    │ │  Voice   │ │Emerg. │ │
│  │ Service  │ │ Service  │ │ Service  │ │ Service  │ │Engine │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └───┬───┘ │
│       │            │            │            │            │     │
│  ┌────▼─────┐ ┌────▼─────┐ ┌────▼─────┐ ┌───▼──────┐ ┌───▼───┐ │
│  │Random    │ │MobileNet │ │ OpenAI   │ │Google STT│ │Rules  │ │
│  │Forest    │ │V3 (PyTor)│ │ GPT-4o   │ │+ gTTS NE │ │+ ML   │ │
│  │  .pkl    │ │  .pt     │ │(+offline)│ │+ Whisper │ │ .pkl  │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └───────┘ │
└────────────────────────────┬─────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  SQLite Database│
                    │  healthcare.db  │
                    │ ┌─────────────┐ │
                    │ │patient_hist.│ │
                    │ │medicine_rem.│ │
                    │ └─────────────┘ │
                    └─────────────────┘
```

### NLP Pipeline (Voice Assistant)

```
Audio Input (WAV/MP3)
       ↓
  Google STT (ne-NP → en-US fallback)
  OR OpenAI Whisper (offline)
       ↓
  text_preprocessing.py  ← spaCy tokenisation + cleaning
       ↓
  symptom_extraction.py  ← NER + keyword matching
       ↓
  consultation_engine.py ← NLP reasoning + response generation
       ↓
  nepali_translation.py  ← deep_translator / fallback
       ↓
  gTTS (Nepali TTS)      ← MP3 audio response
       ↓
  /static/audio/response_latest.mp3
```

---

## 📁 Project Structure

```
AI_Healthcare_Assistant/
│
├── run.py                          # 🚀 Project launcher (backend + frontend)
├── requirements.txt                # 📦 All Python dependencies (pinned versions)
│
├── config/
│   ├── config.py                   # Central config — loads env vars + settings.yaml
│   ├── settings.yaml               # App settings (ports, model paths, feature flags)
│   └── secrets.env                 # API keys template (copy → .env, never commit)
│
├── app/
│   ├── backend/
│   │   ├── main.py                 # FastAPI app — registers all routers, CORS, startup
│   │   ├── routes/
│   │   │   ├── chat_routes.py      # POST /api/v1/chat
│   │   │   ├── disease_routes.py   # POST /api/v1/disease/predict
│   │   │   ├── skin_routes.py      # POST /api/v1/skin/analyze
│   │   │   ├── voice_routes.py     # POST /api/v1/voice/process
│   │   │   ├── emergency_routes.py # POST /api/v1/emergency/trigger + /assess
│   │   │   └── reminder_routes.py  # CRUD /api/v1/reminder/
│   │   ├── services/
│   │   │   ├── chat_service.py     # OpenAI GPT client + offline keyword KB
│   │   │   ├── disease_service.py  # Random Forest predict() + fallback heuristics
│   │   │   ├── skin_service.py     # MobileNetV3 inference + care step mapping
│   │   │   ├── voice_service.py    # STT → NLP → TTS pipeline
│   │   │   ├── emergency_service.py# Rule engine + ML triage (EmergencyDetectionEngine)
│   │   │   └── reminder_service.py # SQLite CRUD for medicine reminders
│   │   └── schemas/
│   │       ├── disease_schema.py   # DiseaseRequest / DiseaseResponse (Pydantic)
│   │       ├── reminder_schema.py  # ReminderCreate / ReminderResponse (Pydantic)
│   │       └── user_schema.py      # UserProfile (Pydantic)
│   │
│   ├── frontend/
│   │   ├── home.py                 # Multi-page router (st.navigation) — app shell only
│   │   ├── dashboard.py            # 🏠 Home dashboard page
│   │   ├── symptom_checker.py      # 🩺 AI Symptom Checker page
│   │   ├── skin_detector.py        # 🔬 Skin Disease Analyzer page
│   │   ├── ai_chat.py              # 💬 AI Health Chat page
│   │   ├── voice_assistant.py      # 🎙️ Voice Assistant page
│   │   ├── medicine_reminder.py    # ⏰ Medicine Reminder Scheduler page
│   │   ├── health_history.py       # 📜 Patient Health History page
│   │   ├── emergency_alert.py      # 🚨 Emergency SOS page
│   │   └── styles.py               # Global CSS theme injected into all pages
│   │
│   ├── database/
│   │   ├── database.py             # sqlite3 connection, table init, save_consultation
│   │   ├── models.py               # SQLAlchemy ORM models (PatientHistory, Reminder)
│   │   └── healthcare.db           # Local SQLite database (auto-created on first run)
│   │
│   └── static/
│       └── audio/
│           └── response_latest.mp3 # Most recent TTS voice response (served by FastAPI)
│
├── models/                         # Trained ML model artifacts (not in version control)
│   ├── disease_prediction/
│   │   ├── random_forest.pkl       # Trained Random Forest classifier
│   │   └── label_encoder.pkl       # Sklearn LabelEncoder for disease classes
│   ├── skin_detection/
│   │   ├── mobilenet_skin.pt       # Fine-tuned MobileNetV3-Large weights
│   │   └── classes.txt             # 19 skin disease class names (one per line)
│   └── emergency_detection/
│       ├── rules.json              # Critical/urgent keyword rule sets
│       └── emergency_model.pkl     # Optional ML triage classifier
│
├── nlp/
│   ├── consultation_engine.py      # Main NLP reasoning + response generation
│   ├── nepali_translation.py       # Nepali ↔ English translation wrapper
│   ├── symptom_extraction.py       # spaCy NER + pattern-based symptom detection
│   └── text_preprocessing.py       # Tokenisation, cleaning, normalisation
│
├── utils/
│   ├── voice_utils.py              # Whisper transcription helper
│   ├── image_utils.py              # PIL/OpenCV image preprocessing utilities
│   ├── model_loader.py             # Centralised model loading with caching
│   ├── database_utils.py           # DB helper functions
│   └── logger.py                   # Structured logging setup
│
├── datasets/
│   ├── disease_prediction/         # Symptom-disease training data (CSV)
│   ├── aleart_data/                # Emergency alert training/testing CSVs
│   └── skin_disease/               # Dermoscopy image dataset (test split)
│
└── tests/                          # pytest test suite
```

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.11 or higher |
| pip | 23+ |
| RAM | 4 GB minimum (8 GB recommended for skin model) |
| Storage | ~3 GB (models + dataset) |

### 1 — Clone & install

```bash
git clone https://github.com/spn-empire/hamro-swasthya-ai.git
cd hamro-swasthya-ai/AI_Healthcare_Assistant

# Create and activate a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
```

### 2 — Configure secrets

```bash
# Copy the template and fill in your values
copy config\secrets.env config\.env    # Windows
# cp config/secrets.env config/.env   # macOS/Linux
```

Edit `config/.env`:

```env
OPENAI_API_KEY=sk-...        # Required for GPT chat (optional — falls back offline)
BACKEND_PORT=8000
FRONTEND_PORT=8501
OFFLINE_MODE=false
```

> **Without an OpenAI key** the AI Chat page still works using the built-in offline medical knowledge base — no features are broken.

### 3 — Launch

```bash
# Start both backend (FastAPI) and frontend (Streamlit) together:
python run.py

# Or start them individually:
python run.py --backend     # API only  → http://localhost:8000
python run.py --frontend    # UI only   → http://localhost:8501
```

| Service | URL |
|---------|-----|
| 🌐 Frontend (Streamlit) | http://localhost:8501 |
| ⚡ Backend API (FastAPI) | http://localhost:8000 |
| 📖 Interactive API Docs | http://localhost:8000/docs |
| 📘 ReDoc API Docs | http://localhost:8000/redoc |

---

## 🤖 AI Models & Algorithms

### 1. Disease Prediction — Random Forest

| Property | Detail |
|----------|--------|
| Algorithm | `scikit-learn` Random Forest Classifier |
| Input | Binary symptom vector (10 → 30+ symptom features) |
| Output | Disease name + confidence score + severity |
| Fallback | Heuristic rule-based prediction when `.pkl` absent |
| Training data | `datasets/disease_prediction/dataset.csv` |
| Saved artifacts | `models/disease_prediction/random_forest.pkl` + `label_encoder.pkl` |

**Supported symptom categories:**
- 🌡️ Fever & Temperature — Fever, High Fever, Chills, Night Sweats
- 😮‍💨 Respiratory — Cough, Shortness of Breath, Chest Pain, Wheezing
- 🤕 Pain & Aches — Headache, Body Ache, Muscle Pain, Joint Pain
- 🤢 Digestive — Nausea, Vomiting, Diarrhea, Stomach Pain
- 😴 General — Fatigue, Weakness, Dizziness, Loss of Smell/Taste
- 🔴 Serious Signs — Rash, Jaundice, Blood in Stool, Swollen Lymph Nodes

---

### 2. Skin Disease Classification — MobileNetV3

| Property | Detail |
|----------|--------|
| Architecture | `torchvision.models.mobilenet_v3_large` |
| Custom head | `Linear(in_features → 256) → ReLU → Dropout(0.3) → Linear(256 → 19)` |
| Input | RGB image resized to 224 × 224 px, ImageNet normalised |
| Output | 19-class prediction + softmax confidence |
| Inference | Fully offline (CPU or CUDA) |
| Saved artifact | `models/skin_detection/mobilenet_skin.pt` |

**19 Classifiable Skin Conditions:**

> Acne & Rosacea · Eczema · Tinea / Ringworm / Candidiasis · Melanoma / Moles ·
> Psoriasis · Seborrheic Dermatoses · Warts & Molluscum · Vascular Tumors ·
> Light Diseases & Pigmentation · Urticaria (Hives) · Lupus & Connective Tissue ·
> Systemic Diseases · Scabies / Lyme · Nail Fungus · Hair Loss (Alopecia) ·
> Herpes · Atopic Dermatitis · Bullous Disorders · Poison Ivy & Contact Dermatitis

---

### 3. Emergency Triage Engine

| Layer | Description |
|-------|-------------|
| **Rule Engine** | Scans text for critical/urgent keywords from `rules.json` |
| **ML Model** | Optional binary vector classifier (`emergency_model.pkl`) |
| **Severity levels** | `CRITICAL` (level 3) → `URGENT` (level 2) → `ROUTINE` (level 1) |
| **Offline guarantee** | Embedded fallback rules ensure the engine always starts |

**Critical keyword examples:** chest pain · cardiac arrest · severe bleeding · unconscious · snake bite · difficulty breathing · stroke · paralysis

---

### 4. AI Health Chat — GPT with Offline Fallback

| Mode | Description |
|------|-------------|
| **GPT-4o** | Full medical reasoning, Nepali/English, 800-token responses |
| **GPT-3.5-Turbo** | Faster, lower cost, same medical system prompt |
| **Offline Knowledge Base** | **94-entry** keyword KB covering 17 medical categories — no internet required |

The system prompt (`SYSTEM_PROMPT` in `chat_service.py`) is tuned for:
- Responding in the user's language (Nepali or English auto-detected)
- Structuring answers as: Explanation → Home care → When to seek help → Emergency numbers
- Prioritising generic medicine names and locally available treatments
- Never diagnosing definitively — always qualifying with "may be" / "common causes include"

**Additional chat improvements (latest):**
- `GET /api/v1/chat/status` endpoint — frontend polls every 10s to show GPT / offline badge
- `is_gpt: bool` field in `ChatResponse` so the UI correctly labels GPT vs offline answers
- Lazy API key retry — if `OPENAI_API_KEY` is added while the server is running, it is picked up on the next request without restart
- `secrets.env` is loaded by `main.py` before any route import, fixing the key-never-loaded root cause
- Offline KB priority ordering: emergency/specific diseases match before generic symptoms

---

## 📡 API Reference

All endpoints are prefixed with `http://localhost:8000`. Interactive docs at `/docs`.

### 🩺 Disease Prediction

```http
POST /api/v1/disease/predict
Content-Type: application/json

{
  "symptoms": ["Fever", "Cough", "Headache"],
  "notes": "Started 2 days ago, worse at night",
  "language": "en"          // "en" | "np"
}
```

**Response:**
```json
{
  "condition": "Viral Syndrome",
  "confidence": 0.72,
  "severity": "Medium",
  "recommendations": ["Rest and hydrate.", "Take Paracetamol if fever > 38°C."]
}
```

---

### 🔬 Skin Analysis

```http
POST /api/v1/skin/analyze
Content-Type: multipart/form-data

file: <image file (JPG/PNG/WEBP)>
```

**Response:**
```json
{
  "condition": "Eczema Photos",
  "confidence": 0.81,
  "urgency": "Medium",
  "care_steps": ["Keep area clean and dry.", "Apply mild moisturiser."],
  "status": "Success"
}
```

---

### 💬 AI Health Chat

```http
POST /api/v1/chat
Content-Type: application/json

{
  "message": "मलाई ज्वरो आएको छ के गर्ने?",
  "history": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}],
  "language": "Auto-detect",  // "Auto-detect" | "English" | "नेपाली (Nepali)"
  "model": "gpt-4o"           // "gpt-4o" | "gpt-3.5-turbo" | "offline"
}
```

**Response:**
```json
{
  "reply": "ज्वरोको लागि: आराम गर्नुहोस्, धेरै पानी पिउनुहोस्...",
  "model_used": "gpt-4o"
}
```

---

### 🎙️ Voice Processing

```http
POST /api/v1/voice/process
Content-Type: multipart/form-data

file: <audio file (WAV/MP3/OGG)>
```

**Response:**
```json
{
  "transcription": "मलाई दुई दिन देखि टाउको दुखिरहेको छ",
  "translation": "I have had a headache for two days",
  "ai_response": "तपाईंलाई भाइरल ज्वरो हुन सक्छ...",
  "extracted_symptoms": ["Headache", "Fever"],
  "audio_response_url": "http://localhost:8000/static/audio/response_latest.mp3?v=12345",
  "status": "Success"
}
```

---

### 🚨 Emergency

```http
# Broadcast SOS
POST /api/v1/emergency/trigger
{ "location": "Ward 4, Sindhupalchok", "type": "Cardiac Arrest", "description": "..." }

# Quick triage assessment
POST /api/v1/emergency/assess
{ "chest_pain": 1, "breathlessness": 1, "high_fever": 0, "loss_of_balance": 0, "mild_symptoms": 0 }
```

---

### ⏰ Medicine Reminders

```http
POST   /api/v1/reminder/         # Create reminder
GET    /api/v1/reminder/         # List all reminders
DELETE /api/v1/reminder/{id}     # Delete a reminder
```

---

## 🗄️ Database Schema

The local `healthcare.db` SQLite database has two tables, auto-created on first run.

### `patient_history`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment row ID |
| `timestamp` | TEXT | `YYYY-MM-DD HH:MM:SS` of consultation |
| `input_transcript` | TEXT | Original user input or voice transcript |
| `translated_symptoms` | TEXT | Comma-separated symptom list |
| `ai_predicted_condition` | TEXT | Disease/condition name (English, internal) |
| `confidence_score` | REAL | Model confidence 0.0 – 1.0 |
| `urgency_level` | TEXT | `CRITICAL` / `URGENT` / `ROUTINE` |
| `medical_advice` | TEXT | Semicolon-separated recommendation list |

### `medicine_reminders`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment row ID |
| `medicine_name` | TEXT | e.g., "Paracetamol 500mg" |
| `dosage_metric` | TEXT | e.g., "1 Tablet", "5ml" |
| `frequency_interval` | TEXT | e.g., "Twice a day", "Once daily" |
| `target_time` | TEXT | `HH:MM` first-dose time |
| `is_active` | INTEGER | 1 = active, 0 = paused |
| `created_at` | TEXT | `YYYY-MM-DD HH:MM:SS` creation timestamp |

> **Privacy:** No data ever leaves the device. The database file lives at `app/database/healthcare.db`. You can inspect it with [DB Browser for SQLite](https://sqlitebrowser.org/).

---

## 🎨 UI Design System

The entire frontend uses a custom CSS design system defined in `app/frontend/styles.py` and injected into every page via `inject_global_css()`.

### Color Palette

| Token | Hex | Usage |
|-------|-----|-------|
| `--sky` | `#0EA5E9` | Primary actions, Symptom Checker |
| `--violet` | `#7C3AED` | AI/ML features, Skin Analyzer |
| `--teal` | `#0D9488` | AI Chat, success states |
| `--emerald` | `#059669` | Medicine Reminders, healthy |
| `--amber` | `#D97706` | Voice Assistant, warnings |
| `--rose` | `#E11D48` | Emergency SOS, critical |
| `--indigo` | `#4F46E5` | Secondary AI elements |
| `--pink` | `#DB2777` | Medicine, care features |

### Component Classes

| Class | Description |
|-------|-------------|
| `.hs-hero` | Full-width gradient hero banner with pattern overlay |
| `.hs-card` | White card with shadow, hover lift, optional accent border |
| `.hs-stat` | Centered stat pill with colored top-bar accent |
| `.feature-card` | Feature showcase card with icon, title, description, tag |
| `.hs-section` | Section heading with gradient rule line |
| `.badge` | Pill badge in 9 color variants |
| `.chat-user` / `.chat-bot` | Gradient/white chat message bubbles |
| `.bar-wrap` / `.bar-*` | Progress/confidence bar in themed colors |
| `.alert-critical/urgent/success/info` | Contextual alert boxes |
| `.pipeline-step` | Voice pipeline step indicator card |

---

## 🔧 Configuration

### `config/settings.yaml`

```yaml
server:
  backend_port: 8000       # FastAPI (uvicorn)
  frontend_port: 8501      # Streamlit

models:
  disease_prediction:
    path: models/disease_prediction/random_forest.pkl
  skin_detection:
    path: models/skin_detection/mobilenet_skin.pt
    architecture: mobilenet_v3_large
    input_size: 224         # pixels (224×224)

voice:
  whisper_model_size: base  # tiny | base | small | medium | large
  stt_language_primary: ne-NP
  stt_language_fallback: en-US
  tts_language: ne

features:
  offline_mode: false       # true = never call external APIs
  enable_whisper: true
  enable_google_stt: true
  enable_gtts: true
```

### `config/secrets.env` (environment variables)

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Optional | GPT-4o / GPT-3.5 access. Without it, chat uses offline KB. |
| `BACKEND_PORT` | No | Default `8000` |
| `FRONTEND_PORT` | No | Default `8501` |
| `OFFLINE_MODE` | No | `true` disables all external API calls |
| `ENABLE_WHISPER` | No | Toggle OpenAI Whisper STT |
| `ENABLE_GOOGLE_STT` | No | Toggle Google Cloud STT |
| `ENABLE_GTTS` | No | Toggle Google TTS voice synthesis |

---

## 📦 Key Dependencies

### Backend

| Package | Version | Purpose |
|---------|---------|---------|
| `fastapi` | 0.136 | REST API framework |
| `uvicorn` | 0.49 | ASGI server |
| `pydantic` | 2.13 | Request/response validation |
| `python-dotenv` | 1.2 | Environment variable loading |
| `SQLAlchemy` | 2.0 | ORM (optional layer over sqlite3) |

### Machine Learning

| Package | Version | Purpose |
|---------|---------|---------|
| `scikit-learn` | 1.9 | Random Forest disease prediction |
| `torch` | 2.12 | MobileNetV3 skin disease inference |
| `torchvision` | 0.27 | Model architecture + transforms |
| `numpy` | 2.4 | Numerical operations |
| `pandas` | 3.0 | Symptom vector construction |
| `pillow` | 12.2 | Image loading for skin model |

### NLP & Voice

| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | — | GPT-4o / GPT-3.5 API client |
| `openai-whisper` | 20250625 | Offline STT transcription |
| `spacy` | 3.8 | NER + symptom extraction |
| `gTTS` | — | Nepali text-to-speech synthesis |
| `SpeechRecognition` | — | Google Cloud STT wrapper |
| `pydub` | — | Audio format conversion |
| `sentence-transformers` | 5.5 | Semantic similarity (NLP engine) |

### Frontend

| Package | Version | Purpose |
|---------|---------|---------|
| `streamlit` | 1.58 | Multi-page web UI |
| `requests` | 2.34 | Frontend → backend HTTP calls |
| `streamlit-mic-recorder` | — | In-browser microphone recording |

---

## 🌐 Frontend Pages

### 🏠 Dashboard (`dashboard.py`)
The app entry point. Displays a gradient hero banner, 5-stat overview (disease classes, skin categories, voice languages, privacy, AI engine), 6 feature cards with tinted gradient backgrounds, Mission & Approach section, 4-step How It Works timeline, and Quick Navigation row.

### 🩺 Symptom Checker (`symptom_checker.py`)
Two-tab interface: **Quick Select** (flat multiselect) and **Browse by Category** (6 colour-coded category groups with 30+ symptoms). Submits to `/api/v1/disease/predict` with live backend, falls back to a local heuristic engine offline. Results show condition name, colour-coded severity card, confidence progress bar, and recommendation list.

### 🔬 Skin Disease Analyzer (`skin_detector.py`)
Upload (JPG/PNG/WEBP) or camera capture mode. Sends image bytes to `/api/v1/skin/analyze`. Displays MobileNetV3 result with urgency badge, confidence bar, and care steps. Shows a demo result with offline fallback. Includes a 6-condition reference guide and model architecture expander.

### 💬 AI Health Chat (`ai_chat.py`)
Three-column layout: chat window (scrollable `st.container` with `st.chat_message`), control panel (language selector, model selector, session stats, engine status badge), and 10 quick-suggestion buttons. Polls `/api/v1/chat/status` every 10 seconds to display GPT ✅ / offline 📴 / backend-down ⚠️ status bar. Falls back to a built-in **94-entry offline knowledge base** when backend is unreachable. Markdown rendered natively via `st.markdown` inside `st.chat_message` — no broken HTML. Chat history maintained in `st.session_state`.

### 🎙️ Voice Assistant (`voice_assistant.py`)
Visual 4-step pipeline indicator (Record → Transcribe → Analyse → Respond). Supports both live mic recording (via `streamlit-mic-recorder`) and file upload. Sends audio to `/api/v1/voice/process`. Displays transcription, translation, detected symptoms as badge chips, Nepali AI advice, and audio playback if gTTS is available. Includes a Nepali common-phrase reference card.

### ⏰ Medicine Reminder Scheduler (`medicine_reminder.py`)
Stats bar (total / active / storage type). Add-reminder form with medicine name, dosage, frequency (5 options), and time picker. Quick-add buttons for 6 common rural medicines (Paracetamol, ORS, Vitamin C, Iron+Folic Acid, Amoxicillin, Zinc). Active schedules displayed as colour-coded cards with delete buttons. Dosage reference expander for common medications.

### 📜 Health History (`health_history.py`)
Reads directly from the local SQLite database (no backend call needed). 5-stat row showing totals, critical/urgent/routine counts, and average confidence. Filter by urgency level (multiselect) + search by condition name + sort by newest or severity. Timeline of expandable entries with per-urgency gradient cards showing condition, confidence bar, symptoms, notes, and medical advice.

### 🚨 Emergency SOS (`emergency_alert.py`)
Clickable emergency hotline bar (102 Ambulance · 100 Police · 101 Fire · 112 National · 1166 Health). Left panel: 7-question triage assessment sending to `/api/v1/emergency/assess` (local fallback logic if backend offline). First-aid reference with 5 detailed protocols. Right panel: SOS broadcast form sending to `/api/v1/emergency/trigger`. Live backend status indicator.

---

## 🛠️ Development & Bug Fixes Applied

The following bugs were identified and resolved during development:

| # | Bug | File | Fix Applied |
|---|-----|------|-------------|
| 1 | Missing project entrypoint | — | Created `run.py` with `--backend` / `--frontend` / combined launch modes |
| 2 | Duplicate `return` statement | `chat_service.py` | Removed extra `return response` in `offline_response()` |
| 3 | Wrong `styles` import path | `home.py` | Added `sys.path.insert(0, _frontend_dir)` before import |
| 4 | `emergency_routes.py` crashes on startup without `.pkl` files | `emergency_routes.py` | Wrapped engine init in `_make_engine()` with `try/except` |
| 5 | `_offline_reply()` called before definition | `ai_chat.py` | Moved function to top of file, before first use |
| 6 | Empty dashboard — content after `pg.run()` never executes | `home.py` | Moved all dashboard content to new `dashboard.py`; `home.py` is now a pure router |
| 7 | Multiple logos stacking in sidebar on every page nav | `home.py` | Removed all `st.sidebar` calls from router; brand rendered via CSS `::before`/`::after` pseudo-elements |
| 8 | Pydantic `model_used` namespace warning | `chat_routes.py` | Added `model_config = {"protected_namespaces": ()}` to `ChatResponse` |
| 9 | Missing `models/` subdirectories | — | Created `models/disease_prediction/`, `models/skin_detection/`, `models/emergency_detection/` stubs |
| 10 | `OPENAI_API_KEY` never loaded — GPT always fell back to offline | `main.py` + `chat_service.py` | `main.py` now calls `load_dotenv("config/secrets.env")` before any route import; `chat_service.py` also loads it independently and retries lazily on first request |
| 11 | Markdown `**bold**` rendered as broken HTML in chat | `ai_chat.py` | Replaced manual HTML rendering with `st.chat_message()` + `st.markdown()` — Streamlit renders markdown natively |
| 12 | `st.chat_input` inside height-constrained container | `ai_chat.py` | Moved `st.chat_input` outside the scrollable container (required by Streamlit) |
| 13 | No GPT/offline status visible to user | `ai_chat.py` + `chat_routes.py` | Added `GET /api/v1/chat/status` endpoint + colour-coded status bar + engine badge in UI |
| 14 | Offline KB keyword priority — "typhoid fever" matched generic "fever" entry | `chat_service.py` | Reordered KB: specific diseases and emergencies now appear before generic symptom entries |
| 15 | Offline KB too small — only 16 entries for entire app | `chat_service.py` | Expanded to **94 entries** across 17 medical categories covering 100+ health topics |

---

## 📋 Running Tests

```bash
# Run full test suite
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=app --cov-report=html

# Run a specific test file
pytest tests/test_disease_service.py -v
```

---

## 🩺 Offline Mode Behaviour

When the backend is unavailable or `OFFLINE_MODE=true`, each feature degrades gracefully:

| Feature | Offline Behaviour |
|---------|------------------|
| 💬 AI Chat | **94-entry** keyword knowledge base across 17 categories (see Offline KB section below) |
| 🩺 Symptom Checker | Local heuristic rules (5 condition patterns based on symptom combinations) |
| 🔬 Skin Analyzer | Demo result using image byte-length modulo class count |
| 🎙️ Voice Assistant | Backup Nepali phrases + hardcoded consultation response |
| 🚨 Emergency SOS | Full first-aid protocols shown locally; offline triage via boolean logic |
| ⏰ Medicine Reminders | Banner shown; add functionality disabled until backend starts |
| 📜 Health History | Reads directly from SQLite — always works regardless of backend status |

---

## 🧠 Offline Knowledge Base — 94 Entries

The `OFFLINE_KB` in `chat_service.py` is the fallback engine used when GPT is unavailable.
It covers **94 topics across 17 medical categories**, all with structured, emoji-rich responses
that include home care steps, when-to-seek-help thresholds, and Nepal emergency numbers.

| Category | Count | Topics |
|----------|-------|--------|
| 🚨 Emergencies | 10 | Snake Bite, Chest Pain, Breathing Difficulty, Choking, CPR, Drowning, Heat Stroke, Hypothermia, Electric Shock, Meningitis |
| 🦟 Infections & Tropical | 9 | Malaria, Typhoid, Dengue, TB, Kala-Azar, Cholera, Rabies/Animal Bite, Pneumonia, UTI |
| 🌡️ Common Symptoms | 5 | Fever, Cough, Headache, Diarrhea, Vomiting |
| 🤧 Respiratory | 2 | Cold/Flu, Sore Throat, Asthma |
| 🫀 Digestive | 5 | Stomach Pain, Constipation, Acidity/GERD, Food Poisoning, Worms |
| 🩹 Injuries | 5 | Wounds/Cuts/Bleeding, Burns, Fractures, Eye Problems, Ear Problems |
| 🧴 Skin Conditions | 5 | Rash/Hives, Scabies/Lice, Eczema, Fungal Infection, Wound Infection |
| 👶 Children's Health | 5 | Child Fever, Seizures/Convulsions, Child Diarrhea, Malnutrition, Newborn Care |
| 💙 Mental Health | 4 | Depression/Anxiety, Suicide/Crisis Support, Alcohol Abuse, Insomnia |
| 🤱 Women's Health | 4 | Period Pain, Breastfeeding, Reproductive Health, Family Planning |
| ❤️ Chronic & Systemic | 9 | Hypertension, Diabetes, Stroke, Thyroid, Palpitations, Oedema, Kidney Stones, Jaundice, Asthma |
| 🦴 Musculoskeletal | 5 | Back Pain, Joint Pain, Muscle Pain, Neck Pain, Dizziness/Vertigo |
| 🦷 Oral & Other | 2 | Toothache, Mouth Ulcers |
| 🥗 Nutrition | 4 | Vitamins/Anaemia, ORS Preparation, Loss of Appetite, Weight Management |
| 💊 Medicines | 4 | Paracetamol, Ibuprofen, Antibiotics (safe use guide), Antacids |
| 💉 Prevention | 5 | Vaccines/EPI Schedule, Handwashing, Mosquito Prevention, Smoking Cessation, Exercise |
| 🏔️ Environment & Disasters | 3 | Earthquake, Flood/Landslide, Altitude Sickness |
| � General | 4 | Healthy Lifestyle, First Aid Kit, Health Checkups, Emergency Numbers |

**Design principles of the KB:**
- **Priority ordering** — Emergencies and specific diseases (snake bite, typhoid, dengue) are checked before generic symptoms (fever, cough) to prevent false matches
- **Bilingual keywords** — Every entry includes English, Nepali (Devanagari), and romanised Nepali keywords
- **Structured responses** — Each answer follows: condition overview → numbered home-care steps → when to seek help → emergency number
- **Nepal-specific** — References local health posts, Jeevan Jal ORS, Nepal emergency numbers (102/112/1166), and free government services

---

| Service | Number |
|---------|--------|
| 🚑 Ambulance | **102** |
| 🚓 Police | **100** |
| 🔥 Fire Brigade | **101** |
| 📞 National Emergency | **112** |
| 🏥 Health Hotline | **1166** |

---

## 🔐 Security & Privacy

- **No telemetry** — The app does not collect or transmit any usage data.
- **Local storage only** — All patient records, reminders, and health history are stored in `healthcare.db` on the local device.
- **API keys** — Stored in `config/.env` (never committed to version control — see `.gitignore`).
- **CORS** — Backend allows all origins (`*`) for local development. Restrict this in production.
- **Secrets template** — `config/secrets.env` is a template only; real values go in `config/.env`.

---

## 🗺️ Roadmap

- [ ] 🌐 Multi-language support (Maithili, Tamang, Gurung dialects)
- [ ] 📱 Mobile PWA wrapper (installable on Android devices)
- [ ] 🔔 Push notification support for medicine reminders
- [ ] 🏥 Health post directory integration (GPS-based nearest facility lookup)
- [ ] 📊 Analytics dashboard for community health workers
- [ ] 🤝 FHIR-compatible health record export
- [ ] 🔄 Model retraining pipeline with new consultation data
- [ ] 🧪 Expanded test coverage (target 80%+ coverage)

---

## 👥 Team

**SPN Empire** — Built for the **National AI Hackathon 2026**

> *"Technology should serve those who need it most — not those who can afford it most."*

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**🏥 Hamro Swasthya AI** — Built with ❤️ for Rural Healthcare in Nepal 🇳🇵

*Saving lives, one algorithm at a time.*

</div>
