"""Processed events state (SQLite) for deduplication."""
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path


def get_state_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "state.db"


def init_db(path: Path | None = None) -> None:
    if path is None:
        path = get_state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS processed_events (
            event_id TEXT PRIMARY KEY,
            processed_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def is_processed(event_id: str, path: Path | None = None, cooldown_hours: float | None = None) -> bool:
    if path is None:
        path = get_state_path()
    if not path.exists():
        return False
    conn = sqlite3.connect(path)
    if cooldown_hours is not None:
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=cooldown_hours)).isoformat()
        row = conn.execute(
            "SELECT 1 FROM processed_events WHERE event_id = ? AND processed_at > ?",
            (event_id, cutoff)
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT 1 FROM processed_events WHERE event_id = ?",
            (event_id,)
        ).fetchone()
    conn.close()
    return row is not None


def mark_processed(event_id: str, path: Path | None = None) -> None:
    if path is None:
        path = get_state_path()
    init_db(path)
    conn = sqlite3.connect(path)
    conn.execute(
        "INSERT OR REPLACE INTO processed_events (event_id, processed_at) VALUES (?, ?)",
        (event_id, datetime.now(timezone.utc).isoformat())
    )
    conn.commit()
    conn.close()
