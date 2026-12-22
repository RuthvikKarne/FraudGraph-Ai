"""Pure retention decisions; persistence adapters must apply them transactionally."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone


def expiration_time(created_at: datetime, retention_days: int) -> datetime:
    if created_at.tzinfo is None or created_at.utcoffset() is None:
        raise ValueError('created_at must be timezone-aware')
    if not 1 <= retention_days <= 3650:
        raise ValueError('retention_days outside bounds')
    return created_at.astimezone(timezone.utc) + timedelta(days=retention_days)


def is_expired(created_at: datetime, retention_days: int, now: datetime) -> bool:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError('now must be timezone-aware')
    return now.astimezone(timezone.utc) >= expiration_time(created_at, retention_days)
