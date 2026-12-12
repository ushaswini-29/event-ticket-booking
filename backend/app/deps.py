import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .errors import ServiceError
from .models import User
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if creds is None:
        raise ServiceError(401, "Authentication required")
    try:
        payload = decode_token(creds.credentials)
    except jwt.PyJWTError:
        raise ServiceError(401, "Invalid or expired token")
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise ServiceError(401, "User no longer exists")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise ServiceError(403, "Admin access required")
    return user
