from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


async def get_optional_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if not settings.auth_enabled:
        return {"username": "local", "is_active": True, "is_superuser": True}
    if credentials is None:
        return None
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.secret_key,
            algorithms=["HS256"],
        )
        username = payload.get("sub")
        if username is None:
            return None
        return {"username": username, "is_active": True, "is_superuser": payload.get("superuser", False)}
    except JWTError:
        return None


async def get_current_user(user: dict | None = Depends(get_optional_user)):
    if settings.auth_enabled and user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return user or {"username": "local", "is_active": True, "is_superuser": True}
