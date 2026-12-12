import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..errors import ServiceError
from ..models import User
from ..security import create_token, hash_password, verify_password


def _admin_emails() -> set[str]:
    raw = os.getenv("ADMIN_EMAILS", "admin@example.com")
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def register(db: Session, name: str, email: str, password: str) -> tuple[User, str]:
    email = email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise ServiceError(409, "An account with this email already exists")
    role = "admin" if email in _admin_emails() else "user"
    user = User(name=name.strip(), email=email, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    return user, create_token(user.id, user.role)


def login(db: Session, email: str, password: str) -> tuple[User, str]:
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if user is None or not verify_password(password, user.password_hash):
        raise ServiceError(401, "Invalid email or password")
    return user, create_token(user.id, user.role)
