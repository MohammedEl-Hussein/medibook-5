import requests

from config import Config
from errors import ApiError


def call(service, method, url, json=None):
    """Call another service. Returns (status_code, json_body_or_None).

    If the service is down or slower than the timeout, raise 503
    SERVICE_UNAVAILABLE, so the caller never crashes.
    """
    try:
        reply = requests.request(method, url, json=json, timeout=Config.TIMEOUT)
    except requests.exceptions.RequestException:
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{service} service is unavailable")
    try:
        body = reply.json()
    except ValueError:
        body = None
    return reply.status_code, body


def error_message(body, default):
    """Pull error.message out of the project's standard error body."""
    if isinstance(body, dict) and isinstance(body.get("error"), dict):
        return body["error"].get("message") or default
    return default