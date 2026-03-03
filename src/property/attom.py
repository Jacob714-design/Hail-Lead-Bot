"""ATTOM Property API adapter (snapshot by radius)."""
from typing import Any

import httpx

from src.models import Property, SearchArea

ATTOM_BASE = "https://api.gateway.attomdata.com/propertyapi/v1.0.0"
SNAPSHOT_URL = f"{ATTOM_BASE}/property/snapshot"


class AttomPropertyAdapter:
    def __init__(
        self,
        api_key: str,
        rtu_use_codes: list[str] | None = None,
        max_count: int | None = None,
    ):
        self._api_key = api_key
        self._rtu_use_codes = set((rtu_use_codes or []))
        self._max_count = max_count

    def search_properties(
        self,
        area: SearchArea,
        rtu_use_codes: list[str],
        max_count: int | None = None,
    ) -> list[Property]:
        rtu = self._rtu_use_codes | set(rtu_use_codes)
        cap = max_count or self._max_count
        page = 1
        page_size = min(100, cap or 1000)
        results: list[Property] = []
        with httpx.Client(timeout=60.0) as client:
            while True:
                params = {
                    "latitude": area.center_lat,
                    "longitude": area.center_lon,
                    "radius": area.radius_miles,
                    "page": page,
                    "pagesize": page_size,
                }
                resp = client.get(
                    SNAPSHOT_URL,
                    params=params,
                    headers={"Accept": "application/json", "apikey": self._api_key},
                )
                resp.raise_for_status()
                data = resp.json()
                status = data.get("status") or {}
                if status.get("code") != 0:
                    raise RuntimeError(f"ATTOM API error: {status}")
                props = data.get("property") or []
                for p in props:
                    prop = self._map_property(p, rtu)
                    if prop:
                        results.append(prop)
                if cap and len(results) >= cap:
                    return results[:cap]
                total = status.get("total") or 0
                if not props or page * page_size >= total:
                    break
                page += 1
        return results[:cap] if cap else results

    def _map_property(self, raw: dict[str, Any], rtu_codes: set[str]) -> Property | None:
        addr = (raw.get("address") or {})
        loc = (raw.get("location") or {})
        ident = (raw.get("identifier") or {})
        summary = (raw.get("summary") or {})
        building = (raw.get("building") or {})
        size_info = (building.get("size") or {})
        line1 = addr.get("line1") or ""
        locality = addr.get("locality") or ""
        postal1 = addr.get("postal1") or ""
        country_subd = addr.get("countrySubd") or ""
        one_line = addr.get("oneLine") or f"{line1}, {locality}, {country_subd} {postal1}".strip()
        lat_s = loc.get("latitude")
        lon_s = loc.get("longitude")
        lat = float(lat_s) if lat_s is not None else None
        lon = float(lon_s) if lon_s is not None else None
        propclass = (summary.get("propclass") or "")
        proptype = (summary.get("proptype") or "")
        prop_land_use = (summary.get("propLandUse") or "")
        use_code = prop_land_use or proptype or propclass
        rtu_likely = any(
            u in propclass or u in proptype or u in prop_land_use
            for u in rtu_codes
        )
        sqft = size_info.get("universalsize")
        year_built = summary.get("yearbuilt")
        return Property(
            address=one_line,
            city=locality or None,
            state=country_subd or None,
            zip=postal1 or None,
            lat=lat,
            lon=lon,
            owner_name=None,
            mailing_address=one_line,
            parcel_id=ident.get("apn") or ident.get("apnOrig"),
            property_type=propclass or None,
            use_code=use_code or None,
            year_built=int(year_built) if year_built is not None else None,
            square_footage=float(sqft) if sqft is not None else None,
            rtu_likely=rtu_likely,
        )
