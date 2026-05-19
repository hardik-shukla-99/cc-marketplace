import time
from collections import defaultdict
from threading import Lock

from django.http import JsonResponse

_lock = Lock()
_auth_attempts: dict[str, list[float]] = defaultdict(list)

RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 10


def _get_client_ip(request) -> str:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


class AuthRateLimitMiddleware:
    """Limit auth mutations (register/login) to 10 requests per minute per IP."""

    AUTH_OPERATIONS = {"register", "login"}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.rstrip("/") == "/graphql" and request.method == "POST":
            if self._is_auth_operation(request):
                ip = _get_client_ip(request)
                if not self._allow(ip):
                    return JsonResponse(
                        {"errors": [{"message": "Too many requests. Try again later."}]},
                        status=429,
                    )
        return self.get_response(request)

    def _is_auth_operation(self, request) -> bool:
        import json
        try:
            body = json.loads(request.body)
            query = body.get("query", "")
            return any(op in query for op in self.AUTH_OPERATIONS)
        except (json.JSONDecodeError, AttributeError):
            return False

    def _allow(self, ip: str) -> bool:
        now = time.monotonic()
        cutoff = now - RATE_LIMIT_WINDOW_SECONDS
        with _lock:
            timestamps = [t for t in _auth_attempts[ip] if t > cutoff]
            if len(timestamps) >= RATE_LIMIT_MAX_REQUESTS:
                _auth_attempts[ip] = timestamps
                return False
            timestamps.append(now)
            _auth_attempts[ip] = timestamps
            return True
