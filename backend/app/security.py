"""
Security hardening for the MiroFish Flask backend.

Everything here is on by default and needs no configuration for local use:
- IDs in URLs must look like real IDs (blocks "../" style path tricks).
- Only browser pages on this machine may call the API (CORS).
- Optional shared-secret token (MIROFISH_API_TOKEN) for any non-local deployment.
- A simple per-client rate limit on requests that change data.
- Standard security headers on every response.
"""

import hmac
import os
import re
import threading
import time
from collections import defaultdict, deque

from flask import jsonify, request

# Real IDs look like proj_1a2b3c4d5e6f, sim_..., report_..., or 32 hex characters.
SAFE_ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$')


def is_safe_id(value) -> bool:
    return isinstance(value, str) and bool(SAFE_ID.match(value))


def require_safe_id(value, kind: str = 'id') -> str:
    """Raise ValueError unless value is a plain ID that cannot escape a data folder."""
    if not is_safe_id(value):
        raise ValueError(f'Invalid {kind}')
    return value


def safe_join(base: str, *parts: str) -> str:
    """Join paths and refuse anything that resolves outside base."""
    base_real = os.path.realpath(base)
    target = os.path.realpath(os.path.join(base_real, *parts))
    if target != base_real and not target.startswith(base_real + os.sep):
        raise ValueError('Path outside data folder')
    return target


def _local_origin(origin: str) -> bool:
    return bool(re.match(r'^https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$', origin or ''))


class _RateLimiter:
    def __init__(self, limit: int, window: float):
        self.limit, self.window = limit, window
        self.hits = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self.lock:
            q = self.hits[key]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.limit:
                return False
            q.append(now)
            if len(self.hits) > 10000:  # keep memory bounded
                for k in [k for k, v in self.hits.items() if not v][:5000]:
                    self.hits.pop(k, None)
            return True


def init_security(app):
    allowed = [o.strip() for o in os.environ.get('CORS_ORIGINS', '').split(',') if o.strip()]
    token = os.environ.get('MIROFISH_API_TOKEN', '').strip()
    limiter = _RateLimiter(int(os.environ.get('RATE_LIMIT_PER_MINUTE', '120')), 60.0)

    def origin_ok(origin):
        return origin in allowed if allowed else _local_origin(origin)

    @app.before_request
    def _guard():
        if not request.path.startswith('/api/'):
            return None
        # 1. Reject IDs that could be used to reach other folders.
        for name, value in (request.view_args or {}).items():
            if isinstance(value, str) and name.endswith('_id') and not is_safe_id(value):
                return jsonify({'success': False, 'error': f'Invalid {name}'}), 400
        # 2. Block cross-site browser requests from pages that are not ours.
        origin = request.headers.get('Origin')
        if origin and not origin_ok(origin):
            return jsonify({'success': False, 'error': 'Origin not allowed'}), 403
        if request.method == 'OPTIONS':
            return None
        # 3. Optional shared-secret token for non-local deployments.
        if token:
            sent = request.headers.get('X-MiroFish-Token', '')
            if not hmac.compare_digest(sent.encode(), token.encode()):
                return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        # 4. Rate-limit requests that change data or start costly work.
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            if not limiter.allow(request.remote_addr or 'unknown'):
                return jsonify({'success': False, 'error': 'Too many requests, slow down'}), 429
        return None

    @app.after_request
    def _headers(response):
        origin = request.headers.get('Origin')
        if origin and origin_ok(origin) and request.path.startswith('/api/'):
            response.headers['Access-Control-Allow-Origin'] = origin
            response.headers['Vary'] = 'Origin'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, X-MiroFish-Token'
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'DENY')
        response.headers.setdefault('Referrer-Policy', 'no-referrer')
        response.headers.setdefault('Cross-Origin-Resource-Policy', 'same-origin')
        response.headers.setdefault('Permissions-Policy', 'camera=(), geolocation=(), microphone=()')
        if response.mimetype == 'application/json':
            response.headers.setdefault('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'")
        response.headers.pop('Server', None)
        return response
