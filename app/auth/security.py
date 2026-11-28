import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import settings

password_hasher = PasswordHash.recommended()


class TokenValidationError(Exception):
    """
    Raised when a JWT is expired, malformed, or has an unexpected type.
    """

def hash_password(plain_password: str) -> str:
    return password_hasher.hash(plain_password)

def verify_password(plain_password: str, hash_password: str) -> bool:
    return password_hasher.verify(plain_password, hash_password)

def hash_refresh_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

def create_access_token(user_id: int, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

def create_refresh_token(user_id: int) -> tuple[str, str, datetime]:
    """
    Returns (raw_refresh_token, token_hash, expires_at).
    only token_hash should be stored in the database.
    """
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": str(user_id),
        "jti": str(uuid4()),
        "type": "refresh",
        "iat": now,
        "exp": expires_at,
    }
    raw_token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    token_hash = hash_refresh_token(raw_token)
    return raw_token, token_hash, expires_at

def decode_token(token:str, expected_type: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except ExpiredSignatureError as exc:
        raise TokenValidationError("token has expired") from exc
    except InvalidTokenError as exc:
        raise TokenValidationError("Invalid token") from exc

    if payload.get("type") != expected_type:
        raise TokenValidationError(f"Expected {expected_type} token")

    if not payload.get("sub"):
        raise TokenValidationError("Token subject is missing")

    return payload

