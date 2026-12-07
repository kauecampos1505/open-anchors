"""Geographic helpers: validation, haversine distance and GeoJSON output.

Open-Anchors stores anchor positions as WGS-84 latitude/longitude/height
(the same reference frame used by OGC GeoPose). Proximity search uses a
bounding-box pre-filter followed by an exact haversine distance, which
works identically on SQLite and on PostGIS.
"""

from __future__ import annotations

import math

EARTH_RADIUS_M = 6_371_008.8


def validate_latitude(latitude: float) -> float:
    if not -90.0 <= latitude <= 90.0:
        raise ValueError(f"latitude {latitude!r} out of range [-90, 90]")
    return latitude


def validate_longitude(longitude: float) -> float:
    if not -180.0 <= longitude <= 180.0:
        raise ValueError(f"longitude {longitude!r} out of range [-180, 180]")
    return longitude


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres between two WGS-84 points."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def bounding_box(latitude: float, longitude: float, radius_m: float) -> tuple:
    """(min_lat, max_lat, min_lon, max_lon) enclosing a circle of radius_m."""
    if radius_m < 0:
        raise ValueError("radius_m must be >= 0")
    lat_delta = math.degrees(radius_m / EARTH_RADIUS_M)
    lon_delta = math.degrees(
        radius_m / (EARTH_RADIUS_M * max(math.cos(math.radians(latitude)), 1e-9))
    )
    return (
        max(latitude - lat_delta, -90.0),
        min(latitude + lat_delta, 90.0),
        max(longitude - lon_delta, -180.0),
        min(longitude + lon_delta, 180.0),
    )
