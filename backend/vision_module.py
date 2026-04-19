"""
Vision Module - Face detection from video frames.
Uses OpenCV's DNN face detector for reliable cross-platform face detection.
"""

import base64
import os
import numpy as np
import cv2


# Path to OpenCV's pre-trained DNN face detection model
# We'll use a Haar cascade as fallback since it ships with OpenCV
HAAR_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(HAAR_CASCADE_PATH)


def analyze_frame(frame_base64: str) -> dict:
    """
    Analyze a base64-encoded video frame for face detection.

    Args:
        frame_base64: Base64-encoded image data (JPEG/PNG).

    Returns:
        Dictionary with face_detected and multiple_faces booleans.
    """
    if not frame_base64:
        return {
            "face_detected": False,
            "multiple_faces": False,
            "face_count": 0,
        }

    try:
        # Remove data URL prefix if present
        if "," in frame_base64:
            frame_base64 = frame_base64.split(",")[1]

        # Decode base64 to image
        image_bytes = base64.b64decode(frame_base64)
        np_array = np.frombuffer(image_bytes, dtype=np.uint8)
        frame = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

        if frame is None:
            return {
                "face_detected": False,
                "multiple_faces": False,
                "face_count": 0,
                "error": "Could not decode image",
            }

        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Detect faces using Haar Cascade
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE,
        )

        face_count = len(faces)

        return {
            "face_detected": face_count > 0,
            "multiple_faces": face_count > 1,
            "face_count": face_count,
        }

    except Exception as e:
        return {
            "face_detected": False,
            "multiple_faces": False,
            "face_count": 0,
            "error": str(e),
        }


def analyze_multiple_frames(frames_base64: list) -> dict:
    """
    Analyze multiple frames and return aggregated results.
    Uses majority voting for more robust detection.

    Args:
        frames_base64: List of base64-encoded image strings.

    Returns:
        Aggregated detection results.
    """
    if not frames_base64:
        return {
            "face_detected": False,
            "multiple_faces": False,
            "face_count": 0,
            "frames_analyzed": 0,
        }

    face_detected_votes = 0
    multiple_faces_votes = 0
    max_face_count = 0
    frames_analyzed = 0

    for frame_b64 in frames_base64:
        result = analyze_frame(frame_b64)
        if "error" not in result:
            frames_analyzed += 1
            if result["face_detected"]:
                face_detected_votes += 1
            if result["multiple_faces"]:
                multiple_faces_votes += 1
            max_face_count = max(max_face_count, result["face_count"])

    if frames_analyzed == 0:
        return {
            "face_detected": False,
            "multiple_faces": False,
            "face_count": 0,
            "frames_analyzed": 0,
        }

    return {
        "face_detected": face_detected_votes > frames_analyzed / 2,
        "multiple_faces": multiple_faces_votes > 0,
        "face_count": max_face_count,
        "frames_analyzed": frames_analyzed,
    }
