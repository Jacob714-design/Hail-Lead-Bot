"""Shared data models for the hail-lead pipeline."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class WeatherEvent(BaseModel):
    """A severe weather event (e.g. hail) with location and optional details."""
    id: str
    timestamp: datetime
    lat: float
    lon: float
    hail_size_inches: Optional[float] = None
    raw_type: str = "hail"


class Property(BaseModel):
    """A property record from the property search stage."""
    address: str
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    owner_name: Optional[str] = None
    mailing_address: Optional[str] = None
    parcel_id: Optional[str] = None
    property_type: Optional[str] = None
    use_code: Optional[str] = None
    year_built: Optional[int] = None
    square_footage: Optional[float] = None
    rtu_likely: bool = Field(default=False, description="Likely has rooftop package units")


class EnrichedProperty(Property):
    """Property plus skip-trace contact info."""
    phones: list[str] = Field(default_factory=list)
    emails: list[str] = Field(default_factory=list)
    skip_trace_metadata: Optional[dict] = None


class SearchArea(BaseModel):
    """Geographic search area: center + radius (miles)."""
    center_lat: float
    center_lon: float
    radius_miles: float
