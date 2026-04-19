"""
LLM Extractor - Uses Groq API to extract structured financial data from transcripts.
"""

import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

groq_client = Groq(api_key=GROQ_API_KEY)

EXTRACTION_PROMPT = """You are a financial data extraction AI. Analyze the following loan application conversation transcript and extract structured information.

Return ONLY valid JSON with no additional text:

{
  "salary_monthly": <number or null>,
  "job_title": "<string or null>",
  "loan_reason": "<string or null>",
  "consent": <true/false>,
  "confidence_score": <0.0 to 1.0>
}

Rules:
- salary_monthly must be a numeric monthly income in INR. Convert annual to monthly if needed.
- job_title should be the profession or job role mentioned.
- loan_reason should be the stated purpose of the loan.
- consent should be true ONLY if the user explicitly agreed to data processing.
- confidence_score indicates your certainty about the extraction accuracy (0.0 to 1.0).
- If a field cannot be determined, set it to null (except consent which defaults to false and confidence_score which should reflect uncertainty).

Transcript:
"""


def extract_from_transcript(transcript: str) -> dict:
    """
    Send transcript to Groq LLM and extract structured financial data.

    Args:
        transcript: The conversation transcript text.

    Returns:
        Dictionary with extracted fields.
    """
    if not transcript or not transcript.strip():
        return {
            "salary_monthly": None,
            "job_title": None,
            "loan_reason": None,
            "consent": False,
            "confidence_score": 0.0,
        }

    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a precise data extraction assistant. Always respond with valid JSON only.",
                },
                {
                    "role": "user",
                    "content": EXTRACTION_PROMPT + transcript,
                },
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.1,
            max_tokens=500,
        )

        response_text = chat_completion.choices[0].message.content.strip()

        # Try to parse JSON from response
        # Handle cases where response might contain markdown code fences
        if response_text.startswith("```"):
            lines = response_text.split("\n")
            json_lines = []
            in_block = False
            for line in lines:
                if line.startswith("```") and not in_block:
                    in_block = True
                    continue
                elif line.startswith("```") and in_block:
                    break
                elif in_block:
                    json_lines.append(line)
            response_text = "\n".join(json_lines)

        parsed = json.loads(response_text)

        # Validate and sanitize the response
        result = {
            "salary_monthly": parsed.get("salary_monthly"),
            "job_title": parsed.get("job_title"),
            "loan_reason": parsed.get("loan_reason"),
            "consent": bool(parsed.get("consent", False)),
            "confidence_score": min(1.0, max(0.0, float(parsed.get("confidence_score", 0.5)))),
        }

        # Ensure salary is numeric
        if result["salary_monthly"] is not None:
            try:
                result["salary_monthly"] = float(result["salary_monthly"])
            except (ValueError, TypeError):
                result["salary_monthly"] = None

        return result

    except json.JSONDecodeError:
        return {
            "salary_monthly": None,
            "job_title": None,
            "loan_reason": None,
            "consent": False,
            "confidence_score": 0.0,
            "error": "Failed to parse LLM response as JSON",
        }
    except Exception as e:
        return {
            "salary_monthly": None,
            "job_title": None,
            "loan_reason": None,
            "consent": False,
            "confidence_score": 0.0,
            "error": str(e),
        }
