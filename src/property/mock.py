"""Mock property adapter for testing (no API key required)."""
from src.models import Property, SearchArea


class MockPropertyAdapter:
    def __init__(
        self,
        rtu_use_codes: list[str] | None = None,
        max_count: int | None = None,
    ):
        self._rtu_use_codes = rtu_use_codes or []
        self._max_count = max_count

    def search_properties(
        self,
        area: SearchArea,
        rtu_use_codes: list[str],
        max_count: int | None = None,
    ) -> list[Property]:
        cap = max_count or self._max_count
        rtu = set((rtu_use_codes or self._rtu_use_codes))
        # Return a few fake properties so pipeline can run
        candidates = [
            Property(
                address="123 Main St",
                city="Dallas",
                state="TX",
                zip="75201",
                lat=area.center_lat,
                lon=area.center_lon,
                owner_name="John Doe",
                mailing_address="123 Main St, Dallas, TX 75201",
                parcel_id="P001",
                property_type="Commercial",
                use_code="Commercial",
                rtu_likely="Commercial" in rtu,
            ),
            Property(
                address="456 Oak Ave",
                city="Dallas",
                state="TX",
                zip="75202",
                lat=area.center_lat + 0.01,
                lon=area.center_lon - 0.01,
                owner_name="Jane Smith LLC",
                mailing_address="456 Oak Ave, Dallas, TX 75202",
                parcel_id="P002",
                property_type="Industrial",
                use_code="Industrial",
                rtu_likely="Industrial" in rtu,
            ),
            Property(
                address="789 Elm Blvd",
                city="Dallas",
                state="TX",
                zip="75203",
                lat=area.center_lat - 0.01,
                lon=area.center_lon + 0.01,
                owner_name="Bob Johnson",
                mailing_address="789 Elm Blvd, Dallas, TX 75203",
                parcel_id="P003",
                property_type="Single Family",
                use_code="SFR",
                rtu_likely=False,
            ),
        ]
        if cap is not None:
            return candidates[:cap]
        return candidates
