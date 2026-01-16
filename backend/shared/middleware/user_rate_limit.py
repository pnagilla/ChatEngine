"""
User-level rate limiting to prevent Groq API quota exhaustion
Protects against individual users sending too many requests
"""

from fastapi import Request, HTTPException
from typing import Dict, Tuple
import time
from collections import defaultdict


class UserRateLimiter:
    """
    Per-user rate limiting to protect Groq API quota

    Limits:
    - Authenticated users: 10 messages per minute
    - Guest users: 5 messages per minute
    - Daily limit: 100 messages per user
    """

    def __init__(
        self,
        messages_per_minute_authenticated: int = 10,
        messages_per_minute_guest: int = 5,
        messages_per_day: int = 100
    ):
        self.messages_per_minute_authenticated = messages_per_minute_authenticated
        self.messages_per_minute_guest = messages_per_minute_guest
        self.messages_per_day = messages_per_day

        # Track requests: {user_id: {minute: count, day: count}}
        self.user_requests: Dict[str, Dict] = defaultdict(lambda: {
            "minute": 0,
            "minute_timestamp": 0,
            "day": 0,
            "day_timestamp": 0
        })

    def check_rate_limit(self, user_id: str, is_guest: bool = False) -> Tuple[bool, str]:
        """
        Check if user has exceeded rate limits

        Returns:
            (allowed: bool, message: str)
        """
        current_time = int(time.time())
        current_minute = current_time // 60
        current_day = current_time // 86400

        user_data = self.user_requests[user_id]

        # Reset minute counter if new minute
        if user_data["minute_timestamp"] != current_minute:
            user_data["minute"] = 0
            user_data["minute_timestamp"] = current_minute

        # Reset day counter if new day
        if user_data["day_timestamp"] != current_day:
            user_data["day"] = 0
            user_data["day_timestamp"] = current_day

        # Determine limit based on user type
        minute_limit = (
            self.messages_per_minute_guest if is_guest
            else self.messages_per_minute_authenticated
        )

        # Check minute limit
        if user_data["minute"] >= minute_limit:
            wait_seconds = 60 - (current_time % 60)
            return False, f"Rate limit exceeded. Please wait {wait_seconds} seconds."

        # Check day limit
        if user_data["day"] >= self.messages_per_day:
            hours_until_reset = 24 - ((current_time % 86400) // 3600)
            return False, f"Daily limit reached. Resets in {hours_until_reset} hours."

        # Increment counters
        user_data["minute"] += 1
        user_data["day"] += 1

        return True, "OK"

    def get_remaining(self, user_id: str, is_guest: bool = False) -> Dict:
        """Get remaining quota for user"""
        current_time = int(time.time())
        current_minute = current_time // 60
        current_day = current_time // 86400

        user_data = self.user_requests[user_id]

        # Reset if needed
        if user_data["minute_timestamp"] != current_minute:
            user_data["minute"] = 0
        if user_data["day_timestamp"] != current_day:
            user_data["day"] = 0

        minute_limit = (
            self.messages_per_minute_guest if is_guest
            else self.messages_per_minute_authenticated
        )

        return {
            "remaining_minute": minute_limit - user_data["minute"],
            "remaining_day": self.messages_per_day - user_data["day"],
            "resets_in_seconds": 60 - (current_time % 60)
        }


# Global rate limiter instance
user_rate_limiter = UserRateLimiter(
    messages_per_minute_authenticated=10,
    messages_per_minute_guest=5,
    messages_per_day=100
)
