import uuid
from datetime import datetime, timezone, timedelta

import jwt
from django.conf import settings


def _now():
    return datetime.now(timezone.utc)


def generate_access_token(user_id: int) -> str:
    now = _now()
    exp = now + timedelta(seconds=int(settings.JWT_ACCESS_LIFETIME_SECONDS))
    payload = {
        "sub": str(user_id),
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


def generate_refresh_token(user_id: int) -> tuple[str, str, int]:
    now = _now()
    exp = now + timedelta(seconds=int(settings.JWT_REFRESH_LIFETIME_SECONDS))
    jti = str(uuid.uuid4())
    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": jti,
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token, jti, int(exp.timestamp())


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise
    except jwt.InvalidTokenError:
        raise
