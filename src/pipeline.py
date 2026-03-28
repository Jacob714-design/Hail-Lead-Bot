"""Main pipeline: weather -> area -> property -> skip-trace -> Telegram."""
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

from src.config import load_config
from src.models import WeatherEvent
from src.weather.adapter import get_weather_adapter
from src.area import get_search_area
from src.property.adapter import get_property_adapter
from src.skiptrace.adapter import get_skiptrace_adapter
from src.telegram_bot.sender import send_leads
from src.state import init_db, is_processed, mark_processed


def run_pipeline(config_path: Path | None = None) -> dict:
    """
    Run one pipeline cycle: fetch hail events, dedupe, get properties, skip-trace, send to Telegram.
    Returns dict with counts: events_fetched, events_processed, leads_sent.
    """
    config = load_config(config_path)
    init_db()
    wa = config.watch_area
    pipe = config.pipeline
    lookback = datetime.now(timezone.utc) - timedelta(hours=pipe.lookback_hours)

    # Resolve API keys from environment
    weather_key = config.weather.api_key_env and os.environ.get(config.weather.api_key_env)
    weather = get_weather_adapter(config.weather.provider, weather_key)
    events = weather.fetch_events(
        since=lookback,
        center_lat=wa.center_lat,
        center_lon=wa.center_lon,
        radius_miles=wa.radius_miles,
        hail_min_size_inches=pipe.hail_min_size_inches,
    )

    events_processed = 0
    leads_sent = 0
    prop_config = config.property_config
    prop_key = os.environ.get(prop_config.api_key_env) or ""
    # Allow "mock" provider without key
    if config.property_config.provider == "mock":
        prop_key = prop_key or "mock"
    property_adapter = get_property_adapter(
        prop_config.provider,
        prop_key,
        rtu_use_codes=prop_config.rtu_use_codes,
        max_properties_per_run=prop_config.max_properties_per_run,
    )
    skiptrace_key = os.environ.get(config.skiptrace.api_key_env) or ""
    if config.skiptrace.provider == "mock":
        skiptrace_key = skiptrace_key or "mock"
    skiptrace_adapter = get_skiptrace_adapter(config.skiptrace.provider, skiptrace_key)
    telegram_token = os.environ.get(config.telegram.bot_token_env) or ""
    search_area = get_search_area(config)

    for event in events:
        if is_processed(event.id, cooldown_hours=pipe.cooldown_hours):
            continue
        properties = property_adapter.search_properties(
            search_area,
            rtu_use_codes=prop_config.rtu_use_codes,
            max_count=prop_config.max_properties_per_run,
        )
        if not properties:
            mark_processed(event.id)
            events_processed += 1
            continue
        enriched = skiptrace_adapter.enrich(properties)
        if config.telegram.chat_ids and telegram_token:
            send_leads(
                telegram_token,
                config.telegram.chat_ids,
                event,
                enriched,
            )
            leads_sent += len(enriched)
        mark_processed(event.id)
        events_processed += 1

    return {
        "events_fetched": len(events),
        "events_processed": events_processed,
        "leads_sent": leads_sent,
    }
