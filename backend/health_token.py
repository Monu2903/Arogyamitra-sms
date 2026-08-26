"""Health entitlement token generator.

Generates a compact JWT representing a user's entitlement summary (health-card token).
The token is signed with `HEALTH_TOKEN_SECRET` and includes non-sensitive fields:
  - iss, sub (phone), name, age, pincode, schemes, facility, lang, iat, exp

Use `/api/token/generate` to create a token from a saved profile.
"""
from datetime import datetime, timedelta
import os
import jwt
import logging

log = logging.getLogger(__name__)

HEALTH_TOKEN_SECRET = os.getenv("HEALTH_TOKEN_SECRET", "dev-health-secret")
HEALTH_TOKEN_ALG = os.getenv("HEALTH_TOKEN_ALG", "HS256")
HEALTH_TOKEN_EXP_DAYS = int(os.getenv("HEALTH_TOKEN_EXP_DAYS", "30"))


def build_payload(profile: dict) -> dict:
    now = datetime.utcnow()
    payload = {
        "iss": "ArogyaMitra",
        "sub": profile.get("phone"),
        "name": profile.get("name"),
        "age": profile.get("age"),
        "pincode": profile.get("pincode"),
        "schemes": profile.get("schemes", []),
        "facility": profile.get("facility"),
        "lang": profile.get("lang", "en"),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=HEALTH_TOKEN_EXP_DAYS)).timestamp()),
    }
    return payload


def generate_token(profile: dict) -> str:
    """Return a signed JWT string for the given profile."""
    payload = build_payload(profile)
    try:
        token = jwt.encode(payload, HEALTH_TOKEN_SECRET, algorithm=HEALTH_TOKEN_ALG)
        # PyJWT may return bytes on older versions
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        return token
    except Exception:
        log.exception("Failed to encode health token")
        raise


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, HEALTH_TOKEN_SECRET, algorithms=[HEALTH_TOKEN_ALG])
    except Exception:
        log.exception("Failed to decode health token")
        raise
