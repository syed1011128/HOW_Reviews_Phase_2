from collections.abc import Iterator

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import User
from app.security import SESSION_USER_KEY, end_session


class LoginRequired(Exception):
    """HTML page-e login chhara dhukle raise hoy; main.py eke /login-e redirect kore."""


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_optional_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    user_id = request.session.get(SESSION_USER_KEY)
    if not user_id:
        return None
    user = db.get(User, user_id)
    if user is None:  # user delete hoye gechhe, stale session
        end_session(request)
    return user


def get_current_user(user: User | None = Depends(get_optional_user)) -> User:
    """API-r jonno: login na thakle 401."""
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Login korte hobe")
    return user


def require_page_user(user: User | None = Depends(get_optional_user)) -> User:
    """HTML page-er jonno: login na thakle /login-e redirect. Plan guards Phase 7-e ekhane add hobe."""
    if user is None:
        raise LoginRequired
    return user
