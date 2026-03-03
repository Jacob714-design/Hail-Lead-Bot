"""Tracerfy skip-trace adapter (batch CSV upload + poll for results)."""
import csv
import io
import time
from typing import Any

import httpx

from src.models import EnrichedProperty, Property

TRACERFY_BASE = "https://tracerfy.com/v1/api"


class TracerfySkiptraceAdapter:
    def __init__(self, api_key: str):
        self._api_key = api_key

    def enrich(self, properties: list[Property]) -> list[EnrichedProperty]:
        if not properties:
            return []
        # Build CSV: address, owner name (Tracerfy expects address/owner for trace)
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["address", "owner_name"])
        for p in properties:
            writer.writerow([p.address or p.mailing_address or "", p.owner_name or ""])
        csv_body = buf.getvalue()
        with httpx.Client(timeout=60.0) as client:
            # Start job
            resp = client.post(
                f"{TRACERFY_BASE}/trace/",
                headers={"Authorization": f"Bearer {self._api_key}"},
                files={"file": ("leads.csv", csv_body.encode("utf-8"), "text/csv")},
            )
            resp.raise_for_status()
            data = resp.json()
            job_id = data.get("id") or data.get("job_id") or data.get("queue_id")
            if not job_id:
                raise RuntimeError(f"Tracerfy trace start response missing job id: {data}")
            # Poll until complete (with backoff)
            for _ in range(60):
                status_resp = client.get(
                    f"{TRACERFY_BASE}/queue/{job_id}",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                )
                status_resp.raise_for_status()
                status_data = status_resp.json()
                status = (status_data.get("status") or "").lower()
                if status in ("complete", "completed", "done"):
                    break
                if status in ("failed", "error"):
                    raise RuntimeError(f"Tracerfy job failed: {status_data}")
                time.sleep(5)
            else:
                raise RuntimeError("Tracerfy job did not complete in time")
            # Fetch results (same endpoint or download URL)
            results_data = status_data.get("results") or status_data
            records = results_data if isinstance(results_data, list) else results_data.get("records") or []
            return self._map_results(properties, records)
        return self._map_results(properties, [])

    def _map_results(
        self,
        properties: list[Property],
        records: list[dict[str, Any]],
    ) -> list[EnrichedProperty]:
        # Map by address or index; Tracerfy may return in same order
        by_addr = {}
        for r in records:
            addr = (r.get("address") or r.get("property_address") or "").strip()
            if addr:
                by_addr[addr] = r
        out: list[EnrichedProperty] = []
        for i, p in enumerate(properties):
            key = (p.address or p.mailing_address or "").strip()
            rec = by_addr.get(key)
            if not rec and records:
                rec = records[i] if i < len(records) else None
            phones = list(self._collect_phones(rec))
            emails = list(self._collect_emails(rec))
            out.append(
                EnrichedProperty(
                    **p.model_dump(),
                    phones=phones,
                    emails=emails,
                    skip_trace_metadata={"source": "tracerfy"} if rec else None,
                )
            )
        return out

    def _collect_phones(self, rec: dict[str, Any] | None) -> list[str]:
        if not rec:
            return []
        phones = []
        for k in ("phone", "phones", "mobile", "cell", "phone_number"):
            v = rec.get(k)
            if isinstance(v, list):
                phones.extend(str(x) for x in v if x)
            elif v:
                phones.append(str(v))
        return list(dict.fromkeys(phones))[:8]

    def _collect_emails(self, rec: dict[str, Any] | None) -> list[str]:
        if not rec:
            return []
        emails = []
        for k in ("email", "emails", "email_address"):
            v = rec.get(k)
            if isinstance(v, list):
                emails.extend(str(x) for x in v if x)
            elif v:
                emails.append(str(v))
        return list(dict.fromkeys(emails))[:5]
