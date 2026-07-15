from datetime import datetime, timedelta, timezone
import bcrypt
import os
from functools import wraps

import jwt
from sanic import Unauthorized, Forbidden

SECRET_KEY = os.getenv('SECRET_KEY', "fallback_secret_key")
ALGORITHM = "HS256"

def hash_password(password:str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode(), salt).decode()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())
    except Exception:
        return False

def generate_token(user_id: int, role:str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"exp": now + timedelta(hours=24),
               "iat": now,
               "sub": str(user_id),
               "role": role
               }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token:str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise Unauthorized("Token expired")
    except jwt.InvalidTokenError:
        raise Unauthorized("Invalid token")

def protected(allowed_roles=None):
    def decorator_wrapper(wrapped):
        @wraps(wrapped)
        async def decorator(request, *args, **kwargs):
            auth_header = request.headers.get("Authorization")
            if not auth_header:
                raise Unauthorized("Authorization header is missing")
            try:
                token_type, token = auth_header.split(" ")
                if token_type.lower() != "bearer":
                    raise Unauthorized("Invalid token type, Bearer is expected")
            except ValueError:
                raise Unauthorized("Invalid Authorization header type (cannot split into type and token)")
            payload = decode_token(token)
            request.ctx.user_id = int(payload["sub"])
            request.ctx.role = payload["role"]
            if allowed_roles is not None and request.ctx.role not in allowed_roles:
                raise Forbidden(f"Access denied. Only the following roles are allowed: {allowed_roles}")
            return await wrapped(request, *args, **kwargs)
        return decorator

    return decorator_wrapper
