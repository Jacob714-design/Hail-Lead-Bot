"""Weather adapter dispatch and fetch interface."""
from datetime import datetime
from typing import Protocol

from src.models import WeatherEvent


class WeatherAdapter(Protocol):
    def fetch_events(
        self,
        since: datetime,
        center_lat: float,
        center_lon: float,
        radius_miles: float,
        hail_min_size_inches: float | None = None,
    ) -> list[WeatherEvent]: ...


def get_weather_adapter(provider: str, api_key: str | None = None) -> WeatherAdapter:
    if provider == "noaa":
        from src.weather.noaa_storm_reports import fetch_events
        return _Adapter(fetch_events)
    raise ValueError(f"Unknown weather provider: {provider}")


class _Adapter:
    def __init__(self, fetch_fn):
        self._fetch = fetch_fn

    def fetch_events(
        self,
        since: datetime,
        center_lat: float,
        center_lon: float,
        radius_miles: float,
        hail_min_size_inches: float | None = None,
    ) -> list[WeatherEvent]:
        return self._fetch(
            since=since,
            center_lat=center_lat,
            center_lon=center_lon,
            radius_miles=radius_miles,
            hail_min_size_inches=hail_min_size_inches,
        )
