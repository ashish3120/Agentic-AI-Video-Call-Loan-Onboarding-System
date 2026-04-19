# 🚀 Starter Guide — Agentic AI Video Call Loan Onboarding System

## Prerequisites

| Tool       | Minimum Version | Check Command      |
| ---------- | --------------- | -------------------|
| Python     | 3.10+           | `python --version` |
| Node.js    | 18+             | `node --version`   |
| npm        | 9+              | `npm --version`    |
| Git        | any             | `git --version`    |

You also need active credentials for:
- **MongoDB Atlas** — connection string
- **Groq API** — LLM key
- **IPInfo** — location API key
- **Vapi AI** — assistant ID + public key

---

## 1 — Clone the Repository

```bash
git clone https://github.com/ashish3120/Agentic-AI-Video-Call-Loan-Onboarding-System.git
cd Agentic-AI-Video-Call-Loan-Onboarding-System
```

---

## 2 — Configure Environment Variables

Create a `.env` file in the **project root** (same level as `backend/` and `frontend/`):

```env
VAPI_ASSISTANT_ID=your_vapi_assistant_id
VAPI_PUBLIC_KEY=your_vapi_public_key
VAPI_PRIVATE_KEY=your_vapi_private_key
GROQ_API_KEY=your_groq_api_key
MONGODB_URI=mongodb+srv://<user>:<pass>@<cluster>.mongodb.net/agentic
IPINFO_API_KEY=your_ipinfo_api_key
```

---

## 3 — Backend Setup

Open a terminal and run:

```bash
# Navigate to backend
cd backend

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
venv\Scripts\activate.bat
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server (with hot-reload)
uvicorn main:app --reload --port 8000
```

✅ **Backend running at:** [http://localhost:8000](http://localhost:8000)  
📄 **API Docs (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 4 — Frontend Setup

Open a **second terminal** and run:

```bash
# Navigate to frontend
cd frontend

# Install Node dependencies
npm install

# Start the Vite dev server
npm run dev
```

✅ **Frontend running at:** [http://localhost:5173](http://localhost:5173)

---

## 5 — Verify Everything Works

### Backend Health Check
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

### Frontend
Open [http://localhost:5173](http://localhost:5173) in your browser. You should see the **AI Loan Onboarding** welcome screen.

---

## Quick Reference — All Commands at a Glance

### Terminal 1 — Backend
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Terminal 2 — Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## API Endpoints

| Method | Endpoint                | Description                    |
| ------ | ----------------------- | ------------------------------ |
| GET    | `/`                     | Root status check              |
| GET    | `/health`               | Health check                   |
| GET    | `/api/config`           | Get Vapi public config         |
| POST   | `/api/extract`          | Extract data from transcript   |
| POST   | `/api/vision/analyze`   | Analyze single video frame     |
| POST   | `/api/vision/analyze-multi` | Analyze multiple frames    |
| POST   | `/api/location/check`   | GPS vs IP location check       |
| POST   | `/api/evaluate`         | Full evaluation pipeline       |

---

## Troubleshooting

| Issue | Fix |
| --- | --- |
| `uvicorn` not found | Make sure the venv is activated |
| MongoDB connection fails | Check `MONGODB_URI` in `.env` — allow your IP in Atlas Network Access |
| Frontend can't reach backend | Ensure backend runs on port `8000` (CORS is configured for `localhost:5173`) |
| Camera/mic not working | Use Chrome/Edge, allow permissions, use `localhost` (not `127.0.0.1`) |
| Vapi call fails | Verify `VAPI_ASSISTANT_ID` and `VAPI_PUBLIC_KEY` in `.env` |

---

## Tech Stack

- **Backend:** FastAPI · Uvicorn · Motor (async MongoDB) · Groq LLM · OpenCV · httpx
- **Frontend:** React 19 · Vite 8 · Vapi Web SDK · Axios
- **Database:** MongoDB Atlas
- **APIs:** Groq (LLM), IPInfo (geolocation), Vapi (voice AI)
