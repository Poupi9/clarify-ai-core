"""In-memory rate limiter for the public API (single server process)."""

import threading
import time
from collections import deque


class RateLimiter:
    """Sliding-window limits: one per client and one for all clients together.

    The global limit caps the total cost even if a client changes address.
    Counters are reset when the server restarts.
    """

    def __init__(self, per_client: int, client_window: float,
                 total: int, total_window: float, clock=time.monotonic):
        self.per_client = per_client
        self.client_window = client_window
        self.total = total
        self.total_window = total_window
        self._clock = clock
        self._lock = threading.Lock()
        self._all: deque = deque()
        self._clients: dict = {}

    def retry_after(self, client: str) -> float:
        """Record a request. Return 0 if allowed, else the seconds to wait."""
        with self._lock:
            now = self._clock()
            while self._all and now - self._all[0] >= self.total_window:
                self._all.popleft()
            if len(self._all) >= self.total:
                return self.total_window - (now - self._all[0])

            hits = self._clients.setdefault(client, deque())
            while hits and now - hits[0] >= self.client_window:
                hits.popleft()
            if len(hits) >= self.per_client:
                return self.client_window - (now - hits[0])

            hits.append(now)
            self._all.append(now)
            return 0
