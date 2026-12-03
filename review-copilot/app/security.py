"""Session ar CSRF helper. Session = Starlette SessionMiddleware-er signed, httponly cookie."""

import secrets

from fastapi import HTTPException, Request, status

SESSION_USER_KEY = "user_id"
SESSION_CSRF_KEY = "csrf_token"
_FORM_CONTENT_TYPES = ("application/x-www-form-urlencoded", "multipart/form-data")


def get_csrf_token(request: Request) -> str:
    token = request.session.get(SESSION_CSRF_KEY)
    if not token:
        token = secrets.token_urlsafe(32)
        request.session[SESSION_CSRF_KEY] = token
    return token


def start_session(request: Request, user_id: int) -> None:
    """Login-er por session notun kore shuru (session fixation theke bachte), CSRF token-o notun."""
    request.session.clear()
    request.session[SESSION_USER_KEY] = user_id
    request.session[SESSION_CSRF_KEY] = secrets.token_urlsafe(32)


def end_session(request: Request) -> None:
    request.session.clear()


async def verify_csrf(request: Request) -> None:
    """State-changing request-e token lagbe: `X-CSRF-Token` header (JSON/fetch) ba `csrf_token` form field."""
    expected = request.session.get(SESSION_CSRF_KEY)
    supplied = request.headers.get("x-csrf-token")
    if supplied is None and request.headers.get("content-type", "").startswith(_FORM_CONTENT_TYPES):
        form = await request.form()
        value = form.get("csrf_token")
        supplied = value if isinstance(value, str) else None
    if not expected or not supplied or not secrets.compare_digest(expected.encode(), supplied.encode()):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "CSRF token missing or invalid")
