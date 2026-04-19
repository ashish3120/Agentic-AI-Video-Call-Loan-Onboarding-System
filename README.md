# 🏦 Agentic AI Video Call–Based Loan Onboarding System

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)
[![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/atlas)
[![Groq](https://img.shields.io/badge/Groq-f59e0b?style=for-the-badge)](https://groq.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org/)

> **Video-Based Digital Loan Origination & Risk Assessment System** — A secure, compliant, and intelligent platform that onboards customers in real-time, captures consent, reduces fraud, and generates instant loan offers via a live AI-powered video call.

---

## 📖 1. Problem Statement

Traditional digital loan journeys face challenges such as **high drop-offs**, **fraud risks**, **incomplete data capture**, and **limited contextual understanding**. Manual KYC processes add operational overhead, while purely form-based applications lack real-time verification and intent validation.

This system addresses these by providing:
- **Real-time digital onboarding** via a secure link (SMS, WhatsApp, Email).
- **Accurate capture** of eligibility signals and verbal consent.
- **Fraud mitigation** through geo-location cross-checks and computer vision.
- **Instant, personalized offers** using a RAG-grounded LLM intelligence layer.

---

## ✨ 2. Key Features

| Category | Feature | Description |
|----------|---------|-------------|
| 🎙️ **Interaction** | **AI Voice Interview** | Vapi-powered assistant conducts natural conversations, capturing intent and sentiment. |
| 👁️ **Identity** | **Computer Vision** | Real-time face detection and age estimation validatated against policy thresholds. |
| 📍 **Compliance** | **Location Verification** | Cross-checks Browser GPS vs. IP-derived location (IPInfo) using Haversine distance. |
| 📝 **Voice to Data** | **STT & Extraction** | Converts speech to text and uses Groq LLM to extract salary, job, and loan purpose. |
| ✅ **Consent** | **Auditable Consent** | Captures explicit verbal consent during the call, creating a timestamped audit trail. |
| 📚 **Intelligence** | **RAG-Grounded Policy** | Retrieval-Augmented Generation retrieves specific company policy rules for the LLM to follow. |
| 📊 **Risk Engine** | **Weighted Scoring** | Composite risk score (50% Salary, 30% Identity, 20% Location) to determine eligibility. |
| ⚡ **Offering** | **Instant Generation** | Dynamic generation of Loan Amount, Tenure, Interest Rates, and EMI structures. |
| 💾 **Audit** | **Central Repository** | Stores transcripts, video recordings, geo-data, and decisions in MongoDB Atlas. |

---

## 🏗️ 3. System Architecture

### High-Level Flow
```mermaid
graph TD
    A[Customer Campaign Link] -->|Initiates Call| B[Frontend React App]
    B -->|Live Video/Audio| C[Vapi AI Assistant]
    C -->|STT Transcript| D[Groq LLM Intelligence Layer]
    B -->|GPS/IP Data| E[Location Module]
    B -->|Frames| F[Vision Module]
    G[(Vector DB - Policy RAG)] -->|Rules Retrieval| D
    D -->|Extracted Data + Persona| H[Risk Scoring Engine]
    E -->|Mismatch Flags| H
    F -->|Age/Identity Flags| H
    H -->|Decision| I[Loan Offer Generation]
    I -->|Persistence| J[(MongoDB Audit Repo)]
    I -->|Results| B
```

### Detailed Components
- **Frontend (React 19 + Vite):** Handles media streams, GPS collection, and real-time UI updates (Risk Score Ring, Live Transcript).
- **Backend (FastAPI):** Orchestrates the evaluation pipeline via asynchronous Python services.
- **RAG Layer (LangChain):** Sources company-specific policy rules from a vector database to ground the LLM's classification logic.
- **Vision Layer (OpenCV):** Performs face detection and age verification across multiple captured frames.
- **Audit Layer (MongoDB Atlas):** Ensures regulatory compliance through centralized logging of all session data.

---

## 🛠️ 4. Tech Stack

- **Core Frameworks:** FastAPI (Backend), React 19 (Frontend).
- **Inference & LLM:** Groq Cloud (LLaMA 3.3 70B), Vapi AI (Voice/STT).
- **Data & Intelligence:** RAG (Retrieval-Augmented Generation), LangChain, MongoDB Atlas.
- **Vision & Geo:** OpenCV (Face/Age), IPInfo (Geolocation), browser Geolocation API.
- **Utilities:** Motor (Async Mongo), httpx (Async HTTP), Pydantic (Data Validation).

---

## 🚀 5. Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- API Keys: Vapi, Groq, IPInfo, MongoDB Atlas.

### 1. Configuration
Create a `.env` file in the root directory:
```env
VAPI_ASSISTANT_ID=...
VAPI_PUBLIC_KEY=...
GROQ_API_KEY=...
MONGODB_URI=...
IPINFO_API_KEY=...
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate # or venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 📊 6. Risk & Policy Evaluation

### Risk Score Calculation
The system computes a **Composite Risk Score (0-100)**:
- **Salary Score (50%):** Proportional to monthly income (Cap at ₹1L/mo).
- **Identity Score (30%):** 1.0 if face is detected and age is within threshold.
- **Location Score (20%):** 1.0 if GPS matches IP (within 100km), else 0.5.

### RAG-Based Intelligence
Unlike hard-coded logic, our LLM interprets conversational context against a **Vector Database** of policy rules.
- **Example:** If the policy says "No loans for part-time teachers", the RAG retrieves this rule, and the LLM identifies the "Teacher" persona from the transcript to flag the risk.

---

## 📑 7. Data Formats

### Input
- **Live Streams:** Video (Webcam), Audio (Mic).
- **Geo-data:** Lat/Lon coordinates, IP Address.
- **Bureau/Policy:** Internal performance data, RAG policy rulebooks.

### Intermediate
- STT Transcripts (JSON), Age estimation scores (0-1), LLM risk classification (Risk Band, Persona).

### Output
- **Personalized Offer:** Amount, Tenure, Rate, EMI.
- **Audit Log:** Fully traceable session metadata and consent trail.

---

## 🏁 8. Judging Criteria Alignment

| Criteria | Implementation |
|----------|----------------|
| **End-to-End Digitisation** | Fully paperless, automated from link click to offer generation without human friction. |
| **Accuracy & Compliance** | STT-based verbal consent and GPS/IP cross-verification ensure regulatory alignment. |
| **Risk Mitigation** | Multi-signal fraud detection (location mismatch, age inconsistency, multi-face detect). |
| **Intelligence** | Use of RAG grounds LLM insights in deterministic company policy, normalizing unstructured inputs. |
| **Scalability** | Async FastAPI architecture designed for high concurrency and low-latency decisioning. |

---

## 🔮 9. Upcoming Roadmap

### Phase 1: Security & Quality (Immediate)
- JWT Authentication & OAuth 2.0 integration.
- Rate limiting and strict Pydantic input validation.
- Extensive test coverage with `pytest` and CI/CD pipelines.

### Phase 2: Advanced Verification (Short-term)
- **ID OCR:** Aadhaar/PAN upload with OCR extraction and live face matching.
- **Liveness Detection:** Anti-spoofing via blink and movement challenges.
- **Dynamic Pricing:** Real-time interest rate calculation based on RAG risk tiers.

### Phase 3: Enterprise Scale (Long-term)
- **Admin Dashboard:** Full analytics panel for loan officers to review flagged sessions.
- **Multi-tenant RAG:** Seamlessly plug-in different bank policy sets.
- **Behavioral Analysis:** Voice stress and micro-expression analysis.

---

## 📜 10. License & Author
- **Author:** Ashish (ashish3120)
- **License:** MIT

---
<p align="center">Built with ❤️ for the Digital Loan Origination Hackathon.</p>
