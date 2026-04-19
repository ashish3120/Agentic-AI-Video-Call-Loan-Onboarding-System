"""
Risk Scoring Engine - Calculates risk score and generates loan offers.
"""


def calculate_risk_score(
    salary_monthly: float,
    face_detected: bool,
    multiple_faces: bool,
    location_match: bool,
) -> dict:
    """
    Calculate the composite risk score based on multiple signals.

    Formula:
        salary_score = min(salary / 100000, 1)
        identity_score = 1 if face_detected else 0
        location_score = 1 if location_match else 0.5
        risk_score = 0.5 * salary_score + 0.3 * identity_score + 0.2 * location_score
        final_score = risk_score * 100

    Args:
        salary_monthly: Monthly salary in INR.
        face_detected: Whether a face was detected in video.
        multiple_faces: Whether multiple faces were detected.
        location_match: Whether GPS and IP locations match.

    Returns:
        Dictionary with score breakdown and final score.
    """
    # Default salary to 0 if None
    salary = salary_monthly if salary_monthly and salary_monthly > 0 else 0

    # Calculate component scores
    salary_score = min(salary / 100000, 1.0)
    identity_score = 1.0 if face_detected else 0.0
    location_score = 1.0 if location_match else 0.5

    # Weighted risk score
    risk_score = (0.5 * salary_score) + (0.3 * identity_score) + (0.2 * location_score)
    final_score = round(risk_score * 100, 2)

    # Fraud signals
    fraud_signals = []
    if not face_detected:
        fraud_signals.append("No face detected during video call")
    if multiple_faces:
        fraud_signals.append("Multiple faces detected - possible third-party presence")
    if not location_match:
        fraud_signals.append("GPS and IP locations do not match")

    return {
        "final_score": final_score,
        "breakdown": {
            "salary_score": round(salary_score, 4),
            "identity_score": identity_score,
            "location_score": location_score,
        },
        "fraud_signals": fraud_signals,
    }


def generate_loan_offer(
    salary_monthly: float,
    risk_score: float,
    consent: bool,
) -> dict:
    """
    Generate a dynamic loan offer based on salary and risk score.

    Loan tiers:
        salary < 20000      → Rejected
        20000 - 40000        → Max 50,000
        40000 - 80000        → Max 200,000
        > 80000              → Max 500,000

    EMI = loan_amount / 36 months

    Args:
        salary_monthly: Monthly salary in INR.
        risk_score: Calculated risk score (0-100).
        consent: Whether user gave consent.

    Returns:
        Dictionary with loan offer details.
    """
    salary = salary_monthly if salary_monthly and salary_monthly > 0 else 0

    # Check consent
    if not consent:
        return {
            "approved": False,
            "reason": "User did not provide consent for data processing",
            "max_amount": 0,
            "emi_estimate": 0,
        }

    # Determine loan tier
    if salary < 20000:
        return {
            "approved": False,
            "reason": "Monthly income below minimum threshold of ₹20,000",
            "max_amount": 0,
            "emi_estimate": 0,
        }

    if salary < 40000:
        max_amount = 50000
    elif salary < 80000:
        max_amount = 200000
    else:
        max_amount = 500000

    # Calculate EMI (simple: loan / 36 months)
    emi = round(max_amount / 36, 2)

    return {
        "approved": True,
        "reason": "Eligible based on income and verification",
        "max_amount": max_amount,
        "emi_estimate": emi,
        "tenure_months": 36,
        "risk_score": risk_score,
    }
