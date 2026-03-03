"""Haversine distance and point-in-radius for geographic filtering."""
import math


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return distance in miles between two (lat, lon) points."""
    R = 3959  # Earth radius in miles
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def point_in_radius(
    point_lat: float, point_lon: float,
    center_lat: float, center_lon: float,
    radius_miles: float
) -> bool:
    """Return True if (point_lat, point_lon) is within radius_miles of (center_lat, center_lon)."""
    return haversine_miles(point_lat, point_lon, center_lat, center_lon) <= radius_miles
