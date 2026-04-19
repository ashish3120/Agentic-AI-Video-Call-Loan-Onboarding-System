"""
Main FastAPI Application - Agentic AI Video Call Loan Onboarding System.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional

from db import connect_db, close_db, save_session
from llm_extractor import extract_from_transcript
from vision_module import analyze_frame, analyze_multiple_frames
from location_module import get_ip_location, compare_locations
from risk_engine import calculate_risk_score, generate_loan_offer


# ── Lifespan ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="Agentic AI Loan Onboarding",
    description="AI-powered video call loan onboarding with real-time verification",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request/Response Models ───────────────────────────────
class TranscriptRequest(BaseModel):
    transcript: str = Field(..., description="Full conversation transcript text")


class FrameRequest(BaseModel):
    frame: str = Field(..., description="Base64-encoded video frame")


class MultiFrameRequest(BaseModel):
    frames: list[str] = Field(..., description="List of base64-encoded video frames")


class LocationRequest(BaseModel):
    gps_latitude: float = Field(..., description="GPS latitude from browser")
    gps_longitude: float = Field(..., description="GPS longitude from browser")


class EvaluateRequest(BaseModel):
    transcript: str = Field(..., description="Full conversation transcript")
    frames: list[str] = Field(default=[], description="Base64-encoded video frames")
    gps_latitude: Optional[float] = Field(None, description="GPS latitude")
    gps_longitude: Optional[float] = Field(None, description="GPS longitude")


# ── Routes ────────────────────────────────────────────────
@app.get("/")
async def root():
    return {"status": "ok", "message": "Agentic AI Loan Onboarding API"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/api/extract")
async def extract_data(req: TranscriptRequest):
    """Extract structured data from transcript using Groq LLM."""
    result = extract_from_transcript(req.transcript)
    return {"success": True, "data": result}


@app.post("/api/vision/analyze")
async def analyze_video_frame(req: FrameRequest):
    """Analyze a single video frame for face detection."""
    result = analyze_frame(req.frame)
    return {"success": True, "data": result}


@app.post("/api/vision/analyze-multi")
async def analyze_video_frames(req: MultiFrameRequest):
    """Analyze multiple video frames for robust face detection."""
    result = analyze_multiple_frames(req.frames)
    return {"success": True, "data": result}


@app.post("/api/location/check")
async def check_location(req: LocationRequest, request: Request):
    """Compare GPS location with IP-derived location."""
    # Get client IP
    client_ip = request.client.host
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()

    # Get IP location
    ip_location = await get_ip_location(client_ip)

    # Compare locations
    comparison = compare_locations(
        gps_lat=req.gps_latitude,
        gps_lon=req.gps_longitude,
        ip_lat=ip_location.get("latitude"),
        ip_lon=ip_location.get("longitude"),
    )

    return {
        "success": True,
        "data": {
            "ip_address": client_ip,
            "ip_location": ip_location,
            "comparison": comparison,
        },
    }


@app.post("/api/evaluate")
async def evaluate_application(req: EvaluateRequest, request: Request):
    """
    Full evaluation pipeline:
    1. Extract structured data from transcript
    2. Analyze video frames for face detection
    3. Check location match
    4. Calculate risk score
    5. Generate loan offer
    6. Save session to MongoDB
    """
    # Step 1: Extract structured data from transcript
    extracted = extract_from_transcript(req.transcript)

    # Step 2: Analyze video frames
    if req.frames:
        vision_result = analyze_multiple_frames(req.frames)
    else:
        vision_result = {
            "face_detected": False,
            "multiple_faces": False,
            "face_count": 0,
            "frames_analyzed": 0,
        }

    # Step 3: Location check
    location_match = False
    location_data = {}

    if req.gps_latitude is not None and req.gps_longitude is not None:
        client_ip = request.client.host
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            client_ip = forwarded.split(",")[0].strip()

        ip_location = await get_ip_location(client_ip)
        location_comparison = compare_locations(
            gps_lat=req.gps_latitude,
            gps_lon=req.gps_longitude,
            ip_lat=ip_location.get("latitude"),
            ip_lon=ip_location.get("longitude"),
        )
        location_match = location_comparison.get("location_match", False)
        location_data = {
            "ip_location": ip_location,
            "comparison": location_comparison,
        }

    # Step 4: Calculate risk score
    salary = extracted.get("salary_monthly") or 0
    risk = calculate_risk_score(
        salary_monthly=salary,
        face_detected=vision_result.get("face_detected", False),
        multiple_faces=vision_result.get("multiple_faces", False),
        location_match=location_match,
    )

    # Step 5: Generate loan offer
    loan_offer = generate_loan_offer(
        salary_monthly=salary,
        risk_score=risk["final_score"],
        consent=extracted.get("consent", False),
    )

    # Build final response
    session_data = {
        "transcript": req.transcript,
        "structured_data": extracted,
        "face_detected": vision_result.get("face_detected", False),
        "multiple_faces": vision_result.get("multiple_faces", False),
        "location_match": location_match,
        "location_data": location_data,
        "risk_score": risk["final_score"],
        "risk_breakdown": risk["breakdown"],
        "fraud_signals": risk["fraud_signals"],
        "loan_offer": loan_offer,
    }

    # Step 6: Save to MongoDB
    try:
        session_id = await save_session(session_data)
        session_data["session_id"] = session_id
    except Exception as e:
        session_data["db_error"] = str(e)

    # Build the final response in expected format
    response = {
        "success": True,
        "data": {
            "session_id": session_data.get("session_id"),
            "user_profile": {
                "salary_monthly": extracted.get("salary_monthly"),
                "job_title": extracted.get("job_title"),
                "loan_reason": extracted.get("loan_reason"),
            },
            "verification": {
                "face_detected": vision_result.get("face_detected", False),
                "multiple_faces": vision_result.get("multiple_faces", False),
                "location_match": location_match,
                "city": location_data.get("ip_location", {}).get("city"),
                "region": location_data.get("ip_location", {}).get("region"),
                "country": location_data.get("ip_location", {}).get("country"),
                "consent": extracted.get("consent", False),
                "confidence_score": extracted.get("confidence_score", 0),
            },
            "risk_score": risk["final_score"],
            "risk_breakdown": risk["breakdown"],
            "fraud_signals": risk["fraud_signals"],
            "loan_offer": loan_offer,
        },
    }

    return response


@app.get("/api/config")
async def get_config():
    """Return public configuration needed by the frontend."""
    return {
        "vapi_assistant_id": os.getenv("VAPI_ASSISTANT_ID"),
        "vapi_public_key": os.getenv("VAPI_PUBLIC_KEY"),
    }
