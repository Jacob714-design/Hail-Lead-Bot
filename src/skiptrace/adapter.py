"""Skip-trace adapter interface and dispatch."""
from typing import Protocol

from src.models import EnrichedProperty, Property


class SkiptraceAdapter(Protocol):
    def enrich(self, properties: list[Property]) -> list[EnrichedProperty]: ...


def get_skiptrace_adapter(provider: str, api_key: str) -> SkiptraceAdapter:
    if provider == "mock":
        from src.skiptrace.mock import MockSkiptraceAdapter
        return MockSkiptraceAdapter()
    if provider == "tracerfy":
        from src.skiptrace.tracerfy import TracerfySkiptraceAdapter
        return TracerfySkiptraceAdapter(api_key=api_key)
    raise ValueError(f"Unknown skiptrace provider: {provider}")
