"""Property adapter interface and dispatch."""
from typing import Protocol

from src.models import Property, SearchArea


class PropertyAdapter(Protocol):
    def search_properties(
        self,
        area: SearchArea,
        rtu_use_codes: list[str],
        max_count: int | None = None,
    ) -> list[Property]: ...


def get_property_adapter(
    provider: str,
    api_key: str,
    rtu_use_codes: list[str] | None = None,
    max_properties_per_run: int | None = None,
) -> PropertyAdapter:
    if provider == "mock":
        from src.property.mock import MockPropertyAdapter
        return MockPropertyAdapter(
            rtu_use_codes=rtu_use_codes or [],
            max_count=max_properties_per_run,
        )
    if provider == "attom":
        from src.property.attom import AttomPropertyAdapter
        return AttomPropertyAdapter(
            api_key=api_key,
            rtu_use_codes=rtu_use_codes or [],
            max_count=max_properties_per_run,
        )
    raise ValueError(f"Unknown property provider: {provider}")
