"""NOAA ArcGIS storm reports adapter (hail, 24h layer)."""
from datetime import datetime, timezone, timedelta
from typing import Any

import httpx

from src.models import WeatherEvent
from src.geo import point_in_radius

NOAA_HAIL_URL = (
    "https://services9.arcgis.com/RHVPKKiFTONKtxq3/ArcGIS/rest/services/"
    "NOAA_storm_reports_Sampler/FeatureServer/0/query"
)


def fetch_events(
    since: datetime,
    center_lat: float,
    center_lon: float,
    radius_miles: float,
    hail_min_size_inches: float | None = None,
) -> list[WeatherEvent]:
    """
    Fetch hail events from NOAA (24h layer), filter to those in radius and optional min size.
    """
    params = {
        "where": "1=1",
        "outFields": "OBJECTID,UTC_DATETIME,HAIL_SIZE,LOCATION,COUNTY,STATE,LATITUDE,LONGITUDE",
        "returnGeometry": "false",
        "f": "json",
        "resultRecordCount": 1000,
    }
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(NOAA_HAIL_URL, params=params)
        resp.raise_for_status()
        data = resp.json()

    if "error" in data:
        raise RuntimeError(f"NOAA API error: {data['error']}")

    since_ts = since.timestamp() * 1000
    features = data.get("features") or []
    events: list[WeatherEvent] = []
    for f in features:
        attrs: dict[str, Any] = f.get("attributes") or {}
        # Filter by date in Python (ArcGIS date filter was rejected)
        ts = attrs.get("UTC_DATETIME")
        if ts is None or ts < since_ts:
            continue
        lat = attrs.get("LATITUDE")
        lon = attrs.get("LONGITUDE")
        if lat is None or lon is None:
            continue
        if not point_in_radius(lat, lon, center_lat, center_lon, radius_miles):
            continue
        hail_size = attrs.get("HAIL_SIZE")
        if hail_min_size_inches is not None and (hail_size is None or hail_size < hail_min_size_inches):
            continue
        dt = datetime.fromtimestamp(ts / 1000.0, tz=timezone.utc)
        event_id = str(attrs.get("OBJECTID", f"{lat}_{lon}_{ts}"))
        events.append(
            WeatherEvent(
                id=event_id,
                timestamp=dt,
                lat=lat,
                lon=lon,
                hail_size_inches=float(hail_size) if hail_size is not None else None,
                raw_type="hail",
            )
        )
    return events
