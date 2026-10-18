import hashlib
import hmac

from django.conf import settings


def sign(payload: bytes) -> str:
    """Create an HMAC-SHA256 signature for a payload."""
    return hmac.new(
        settings.MOCK_WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()


def verify_signature(payload: bytes, signature: str) -> bool:
    """Check a signature in constant time, so timing can't leak the answer."""
    expected = sign(payload)
    return hmac.compare_digest(expected, signature or '')


def checkout_url_for(session) -> str:
    return f"{settings.FRONTEND_URL}/mock-checkout/{session.token}"