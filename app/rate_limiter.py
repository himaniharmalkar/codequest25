"""
Rate Limiter for Gemini API
Handles rate limiting to stay within free tier limits (15 requests/minute)
"""

import time
import logging
from functools import wraps
from threading import Lock
from datetime import datetime, timedelta
from collections import deque

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Rate limiter using sliding window algorithm
    Tracks API calls and enforces rate limits
    """
    
    def __init__(self, calls_per_minute=15, max_retries=3, backoff_factor=2):
        """
        Initialize rate limiter
        
        Args:
            calls_per_minute: Maximum calls allowed per minute (default: 15 for free tier)
            max_retries: Maximum number of retries on rate limit
            backoff_factor: Exponential backoff multiplier (2 = double wait time each retry)
        """
        self.calls_per_minute = calls_per_minute
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.calls = deque()  # Store timestamps of recent calls
        self.lock = Lock()
        self.retry_wait = 1  # Initial wait time in seconds
    
    def _cleanup_old_calls(self):
        """Remove calls older than 60 seconds"""
        cutoff_time = time.time() - 60
        while self.calls and self.calls[0] < cutoff_time:
            self.calls.popleft()
    
    def is_allowed(self):
        """Check if a new call is allowed"""
        with self.lock:
            self._cleanup_old_calls()
            return len(self.calls) < self.calls_per_minute
    
    def record_call(self):
        """Record a successful API call"""
        with self.lock:
            self.calls.append(time.time())
    
    def wait_for_slot(self):
        """Wait until a rate limit slot is available"""
        while not self.is_allowed():
            wait_time = self._calculate_wait_time()
            logger.warning(f"Rate limit approaching. Waiting {wait_time:.1f}s...")
            time.sleep(wait_time)
    
    def _calculate_wait_time(self):
        """Calculate wait time based on queue fullness"""
        with self.lock:
            self._cleanup_old_calls()
            queue_size = len(self.calls)
        
        # If queue is full, wait for oldest call to expire
        if queue_size >= self.calls_per_minute:
            with self.lock:
                oldest_call = self.calls[0]
            return max(1, 61 - (time.time() - oldest_call))
        return 0.1  # Small wait if just at capacity
    
    def get_stats(self):
        """Get current rate limiter statistics"""
        with self.lock:
            self._cleanup_old_calls()
            return {
                'calls_in_last_minute': len(self.calls),
                'limit': self.calls_per_minute,
                'available_slots': self.calls_per_minute - len(self.calls),
                'utilization': len(self.calls) / self.calls_per_minute * 100
            }


class APICallTracker:
    """
    Tracks API calls for monitoring and quota management
    """
    
    def __init__(self, log_file='api_usage.log'):
        self.log_file = log_file
        self.lock = Lock()
        self.daily_calls = {}
        self.hourly_calls = {}
    
    def log_call(self, endpoint, tokens_input=0, tokens_output=0, status='success'):
        """Log an API call"""
        now = datetime.now()
        
        with self.lock:
            # Track daily calls
            day_key = now.strftime('%Y-%m-%d')
            self.daily_calls[day_key] = self.daily_calls.get(day_key, 0) + 1
            
            # Track hourly calls
            hour_key = now.strftime('%Y-%m-%d %H:00')
            self.hourly_calls[hour_key] = self.hourly_calls.get(hour_key, 0) + 1
        
        # Log to file
        log_entry = {
            'timestamp': now.isoformat(),
            'endpoint': endpoint,
            'tokens_in': tokens_input,
            'tokens_out': tokens_output,
            'status': status
        }
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(str(log_entry) + '\n')
        except Exception as e:
            logger.error(f"Failed to write API usage log: {e}")
    
    def get_daily_count(self, date=None):
        """Get API calls for a specific day"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        return self.daily_calls.get(date, 0)
    
    def get_hourly_count(self, hour=None):
        """Get API calls for a specific hour"""
        if hour is None:
            hour = datetime.now().strftime('%Y-%m-%d %H:00')
        return self.hourly_calls.get(hour, 0)
    
    def get_stats(self):
        """Get usage statistics"""
        today = datetime.now().strftime('%Y-%m-%d')
        this_hour = datetime.now().strftime('%Y-%m-%d %H:00')
        
        return {
            'calls_today': self.daily_calls.get(today, 0),
            'calls_this_hour': self.hourly_calls.get(this_hour, 0),
            'total_tracked_days': len(self.daily_calls),
            'total_tracked_hours': len(self.hourly_calls)
        }


# Global instances
rate_limiter = RateLimiter(calls_per_minute=15)
api_tracker = APICallTracker()


def with_rate_limit(func):
    """
    Decorator to apply rate limiting to a function
    Automatically waits if rate limit is approaching
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        rate_limiter.wait_for_slot()
        try:
            result = func(*args, **kwargs)
            rate_limiter.record_call()
            api_tracker.log_call(
                endpoint=func.__name__,
                status='success'
            )
            return result
        except Exception as e:
            api_tracker.log_call(
                endpoint=func.__name__,
                status='error'
            )
            raise
    
    return wrapper


def get_rate_limit_status():
    """Get current rate limiter and API usage status"""
    return {
        'rate_limiter': rate_limiter.get_stats(),
        'api_tracker': api_tracker.get_stats(),
        'timestamp': datetime.now().isoformat()
    }


# Example usage:
if __name__ == '__main__':
    # Test rate limiter
    print("Testing Rate Limiter...")
    
    limiter = RateLimiter(calls_per_minute=3)  # Low limit for testing
    
    for i in range(5):
        limiter.wait_for_slot()
        limiter.record_call()
        stats = limiter.get_stats()
        print(f"Call {i+1}: {stats}")
        time.sleep(0.1)
    
    print("\nRate limiter test complete!")
