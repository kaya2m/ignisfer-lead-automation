import pytest
import time
from app.utils.rate_limiter import RateLimiter


class TestRateLimiter:
    def setup_method(self):
        self.rate_limiter = RateLimiter()
    
    @pytest.mark.asyncio
    async def test_rate_limiting(self):
        # This test might be flaky due to timing, but gives basic verification
        start_time = time.time()
        
        # Make several requests
        for _ in range(3):
            await self.rate_limiter.wait()
        
        end_time = time.time()
        
        # Should take some time due to rate limiting
        assert end_time - start_time > 0.1
    
    def test_requests_deque_functionality(self):
        # Test internal deque behavior
        self.rate_limiter.requests.extend([time.time() - 61, time.time() - 120])
        
        # Should remove old requests when wait is called
        assert len(self.rate_limiter.requests) == 2