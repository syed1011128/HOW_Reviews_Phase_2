from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.deps import get_db, get_optional_user, require_page_user
from app.models import User
from app.schemas.auth import LoginIn, RegisterIn, first_error
from app.security import end_session, start_session, verify_csrf
from app.services.auth import EmailTakenError, authenticate, create_user
from app.templating import render

router = APIRouter(include_in_schema=False)

INVALID_LOGIN = "Email ba password thik na"


def _redirect(path: str) -> RedirectResponse:
    return RedirectResponse(path, status_code=303)


@router.get("/")
def home(user: User | None = Depends(get_optional_user)) -> RedirectResponse:
    # Phase 6-e eta landing page hobe
    return _redirect("/dashboard" if user else "/login")


@router.get("/login")
def login_page(request: Request, user: User | None = Depends(get_optional_user)) -> HTMLResponse:
    if user:
        return _redirect("/dashboard")
    return render(request, "login.html")


@router.post("/login", dependencies=[Depends(verify_csrf)])
def login_submit(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    try:
        data = LoginIn(email=email, password=password)
    except ValidationError as exc:
        return render(request, "login.html", 400, error=first_error(exc), email=email)
    user = authenticate(db, data.email, data.password)
    if user is None:
        return render(request, "login.html", 401, error=INVALID_LOGIN, email=email)
    start_session(request, user.id)
    return _redirect("/dashboard")


@router.get("/register")
def register_page(request: Request, user: User | None = Depends(get_optional_user)) -> HTMLResponse:
    if user:
        return _redirect("/dashboard")
    return render(request, "register.html")


@router.post("/register", dependencies=[Depends(verify_csrf)])
def register_submit(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    name: str = Form(""),
    db: Session = Depends(get_db),
) -> HTMLResponse:
    try:
        data = RegisterIn(email=email, password=password, name=name)
    except ValidationError as exc:
        return render(request, "register.html", 400, error=first_error(exc), email=email, name=name)
    try:
        user = create_user(db, data.email, data.password, data.name)
    except EmailTakenError:
        return render(
            request, "register.html", 409, error="Ei email diye already account ache", email=email, name=name
        )
    start_session(request, user.id)
    return _redirect("/dashboard")


@router.post("/logout", dependencies=[Depends(verify_csrf)])
def logout_submit(request: Request) -> RedirectResponse:
    end_session(request)
    return _redirect("/login")


@router.get("/dashboard")
def dashboard(request: Request, user: User = Depends(require_page_user)) -> HTMLResponse:
    return render(request, "dashboard.html", user=user)
