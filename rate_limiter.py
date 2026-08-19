"""Daily request limiting for external API calls."""

from __future__ import annotations

from datetime import date, datetime, timezone
from threading import Lock


class DailyRateLimiter:
    """Allow at most ``limit`` calls per UTC calendar day."""

    def __init__(self, limit: int = 1000) -> None:
        if limit < 1:
            raise ValueError("limit must be greater than zero")
        self.limit = limit
        self._day: date | None = None
        self._count = 0
        self._lock = Lock()

    def allow(self, now: datetime | None = None) -> bool:
        current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
        with self._lock:
            if self._day != current.date():
                self._day = current.date()
                self._count = 0
            if self._count >= self.limit:
                return False
            self._count += 1
            return True

    @property
    def count(self) -> int:
        return self._count