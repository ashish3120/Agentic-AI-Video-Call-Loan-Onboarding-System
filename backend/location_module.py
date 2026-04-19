"""
Location Module - GPS vs IP location comparison.
"""

import os
import math
import httpx
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

IPINFO_API_KEY = os.getenv("IPINFO_API_KEY")

# Maximum distance (km) for locations to be considered matching
LOCATION_MATCH_THRESHOLD_KM = 100.0


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great-circle distance between two points
    on Earth using the Haversine formula.

    Returns:
        Distance in kilometers.
    """
    R = 6371.0  # Earth's radius in km

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


async def get_ip_location(ip_address: str) -> dict:
    """
    Look up geographic location from an IP address using ipinfo.io.

    Args:
        ip_address: The client's IP address.

    Returns:
        Dictionary with latitude, longitude, city, region, country.
    """
    try:
        # For local/private IPs, call ipinfo.io without an IP to get the
        # requester's real public IP location (works for local development).
        is_local = (
            ip_address in ("127.0.0.1", "::1", "localhost")
            or ip_address.startswith("192.168.")
            or ip_address.startswith("10.")
        )

        async with httpx.AsyncClient(timeout=10.0) as client:
            if is_local:
                url = f"https://ipinfo.io?token={IPINFO_API_KEY}"
            else:
                url = f"https://ipinfo.io/{ip_address}?token={IPINFO_API_KEY}"
            response = await client.get(url)
            data = response.json()

            if "loc" in data:
                lat, lon = data["loc"].split(",")
                return {
                    "latitude": float(lat),
                    "longitude": float(lon),
                    "city": data.get("city", "Unknown"),
                    "region": data.get("region", "Unknown"),
                    "country": data.get("country", "Unknown"),
                }
            else:
                return {
                    "latitude": None,
                    "longitude": None,
                    "city": data.get("city", "Unknown"),
                    "region": data.get("region", "Unknown"),
                    "country": data.get("country", "Unknown"),
                    "error": "No coordinates in IP lookup response",
                }

    except Exception as e:
        return {
            "latitude": None,
            "longitude": None,
            "error": str(e),
        }


def compare_locations(
    gps_lat: float,
    gps_lon: float,
    ip_lat: float,
    ip_lon: float,
) -> dict:
    """
    Compare GPS coordinates with IP-derived coordinates.

    Args:
        gps_lat: GPS latitude from browser.
        gps_lon: GPS longitude from browser.
        ip_lat: Latitude from IP lookup.
        ip_lon: Longitude from IP lookup.

    Returns:
        Dictionary with location_match boolean and distance.
    """
    if any(v is None for v in [gps_lat, gps_lon, ip_lat, ip_lon]):
        return {
            "location_match": False,
            "distance_km": None,
            "reason": "Missing coordinates for comparison",
        }

    distance = haversine_distance(gps_lat, gps_lon, ip_lat, ip_lon)

    return {
        "location_match": distance <= LOCATION_MATCH_THRESHOLD_KM,
        "distance_km": round(distance, 2),
        "gps": {"latitude": gps_lat, "longitude": gps_lon},
        "ip": {"latitude": ip_lat, "longitude": ip_lon},
    }
