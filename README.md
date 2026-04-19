# 🏦 Agentic AI Video Call Loan Onboarding System

An AI-powered loan onboarding system that conducts video interviews, verifies identity in real-time, and delivers instant loan decisions.

## 🚀 Features

- **AI Voice Interview** – Vapi AI assistant conducts natural conversation
- **Real-time Face Detection** – MediaPipe-powered face verification  
- **Location Verification** – GPS vs IP location matching
- **LLM Data Extraction** – Groq-powered structured data extraction from transcripts
- **Risk Scoring Engine** – Multi-signal weighted risk assessment
- **Instant Loan Offers** – Dynamic tier-based loan decisions
- **MongoDB Logging** – Full session persistence

## 📁 Project Structure

```
├── backend/
│   ├── main.py              # FastAPI application & routes
│   ├── db.py                # MongoDB connection & operations
│   ├── llm_extractor.py     # Groq LLM transcript extraction
│   ├── vision_module.py     # MediaPipe face detection
│   ├── location_module.py   # GPS vs IP location comparison
│   ├── risk_engine.py       # Risk scoring & loan offer logic
│   └── requirements.txt     # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main app with Vapi integration
│   │   ├── index.css         # Design system & styles
│   │   └── components/
│   │       ├── VideoCallPanel.jsx
│   │       ├── TranscriptPanel.jsx
│   │       └── RiskPanel.jsx
│   └── package.json
│
└── .env                     # Environment variables
```

## 🛠️ Setup & Run

### Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB Atlas account

### 1. Clone & Configure

```bash
git clone <repo-url>
cd Agentic-AI-Video-Call-Loan-Onboarding-System
```

Create `.env` in root with:
```
VAPI_ASSISTANT_ID=your_assistant_id
GROQ_API_KEY=your_groq_key
MONGODB_URI=your_mongodb_uri
IPINFO_API_KEY=your_ipinfo_key
```

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** and click "Start Loan Application".

## 🔄 How It Works

1. User starts the video call
2. Vapi AI assistant asks financial questions one-by-one
3. Camera captures frames for face detection (MediaPipe)
4. Browser collects GPS coordinates
5. When call ends, transcript is sent to Groq LLM for extraction
6. Backend compares GPS with IP location
7. Risk engine calculates weighted score
8. Loan offer generated based on salary tier
9. Everything saved to MongoDB

## 📊 Risk Score Formula

```
salary_score    = min(salary / 100000, 1)
identity_score  = 1 if face_detected else 0
location_score  = 1 if location_match else 0.5

risk_score = 0.5 × salary_score + 0.3 × identity_score + 0.2 × location_score
final      = risk_score × 100
```

## 🧪 Test Scenario

**Input:** salary 45000, teacher, education loan, consent yes  
**Expected:** Risk score ~65-75, Loan offer ~₹200,000
