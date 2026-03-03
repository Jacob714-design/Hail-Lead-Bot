"""Affected area: derive search region from config (full watch circle)."""
from src.config import Config
from src.models import SearchArea


def get_search_area(config: Config) -> SearchArea:
    """Use the full watch circle as the property search area."""
    wa = config.watch_area
    return SearchArea(
        center_lat=wa.center_lat,
        center_lon=wa.center_lon,
        radius_miles=wa.radius_miles,
    )
