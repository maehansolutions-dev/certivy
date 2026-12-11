# 🚀 FabricPrep — Django Edition (`django_app`)

Modern, high-performance HTML/CSS/Vanilla JS frontend with Django + Django Channels backend for the Microsoft DP-700 certification prep app.

---

## 🛠️ Tech Stack

- **Backend**: Django 5.2 + Django Channels 4.3 (ASGI / Daphne)
- **Frontend**: Pure Semantic HTML5 + Custom Modern Glassmorphic CSS (Dark/Light mode)
- **Client Scripting**: Vanilla JavaScript + WebSockets + Fetch API (Zero external framework bloat)
- **Database**: SQLite (persisting directly to existing `dp700_prep.db`)
- **AI Core**: Google Gemini 3.8 Flash / Groq Llama 3.3 70B (via `ai/llm_engine.py`)
- **Voice Engine**: Groq Whisper STT + Edge-TTS (via `ai/voice.py`)

---

## 🚀 How to Run (Using Existing `venv`)

### Option A: Standard Runserver (HTTP)
```powershell
d:\DP700\venv\Scripts\python.exe d:\DP700\django_app\manage.py runserver 8000
```
Then open: **`http://localhost:8000/`**

### Option B: ASGI with Daphne (Full WebSockets Support)
```powershell
cd d:\DP700\django_app
d:\DP700\venv\Scripts\daphne.exe -b 127.0.0.1 -p 8000 fabricprep.asgi:application
```
Enables real-time word-by-word streaming responses in the **AI Tutor** via WebSocket (`ws://localhost:8000/ws/chat/`).

---

## 📱 Mobile Readiness Roadmap (Next Step)

The architecture is already cleanly decoupled:
- All pages have matching JSON API endpoints (`/tutor/api/chat/`, `/quiz/api/generate/`, `/voice/api/stt/`, etc.).
- When building a mobile app (React Native / Flutter / Ionic):
  1. Point directly to these Django API endpoints.
  2. The database, AI prompts, and exam content are shared 100%.

