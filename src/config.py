"""Configuration loading from YAML and environment."""
import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field


class WatchAreaConfig(BaseModel):
    center_lat: float
    center_lon: float
    radius_miles: float


class WeatherConfig(BaseModel):
    provider: str = "noaa"
    api_key_env: Optional[str] = None  # e.g. "WEATHER_API_KEY"


class PropertyConfig(BaseModel):
    provider: str
    api_key_env: str
    rtu_use_codes: list[str] = Field(
        default_factory=lambda: ["Commercial", "Industrial", "Multi-Family", "Retail", "Office"]
    )
    max_properties_per_run: Optional[int] = None


class SkiptraceConfig(BaseModel):
    provider: str
    api_key_env: str


class TelegramConfig(BaseModel):
    bot_token_env: str = "TELEGRAM_BOT_TOKEN"
    chat_ids: list[str] = Field(default_factory=list)


class PipelineConfig(BaseModel):
    hail_min_size_inches: Optional[float] = None
    cooldown_hours: float = 24.0
    lookback_hours: float = 24.0


class Config(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    watch_area: WatchAreaConfig
    weather: WeatherConfig = Field(default_factory=WeatherConfig)
    property_config: PropertyConfig = Field(alias="property")
    skiptrace: SkiptraceConfig
    telegram: TelegramConfig
    pipeline: PipelineConfig = Field(default_factory=PipelineConfig)


def load_config(path: Optional[Path] = None) -> Config:
    if path is None:
        path = Path(__file__).resolve().parent.parent / "config.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    raw = yaml.safe_load(path.read_text())
    return Config.model_validate(raw)
