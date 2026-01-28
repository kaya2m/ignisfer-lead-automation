import time
import threading
from collections import deque
from typing import Dict, Any


class RateLimiter:
    def __init__(self):
        self.requests = deque()
        self.lock = threading.Lock()
        
    async def wait(self):
        """Wait if necessary to respect rate limits"""
        with self.lock:
            now = time.time()
            
            # Remove old requests (older than 1 minute)
            minute_ago = now - 60
            while self.requests and self.requests[0] < minute_ago:
                self.requests.popleft()
            
            # Check minute limit
            from ..config import settings
            if len(self.requests) >= settings.rate_limit_per_minute:
                sleep_time = 60 - (now - self.requests[0])
                time.sleep(max(sleep_time, 1))
            
            self.requests.append(now)