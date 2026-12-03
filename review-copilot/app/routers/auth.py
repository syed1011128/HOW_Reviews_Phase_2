from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.models import User
from app.schemas.auth import LoginIn, RegisterIn, UserOut
from app.security import end_session, get_csrf_token, start_session, verify_csrf
from app.services.auth import EmailTakenError, authenticate, create_user

router = APIRouter(prefix="/api", tags=["auth"])

INVALID_LOGIN = "Email ba password thik na"


@router.get("/auth/csrf")
def csrf_token(request: Request, response: Response) -> dict[str, str]:
    """JSON/fetch client-ra state-changing request-er age token ekhan theke nibe."""
    response.headers["Cache-Control"] = "no-store"
    return {"csrf_token": get_csrf_token(request)}


@router.post(
    "/auth/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
def register(payload: RegisterIn, request: Request, db: Session = Depends(get_db)) -> User:
    try:
        user = create_user(db, payload.email, payload.password, payload.name)
    except EmailTakenError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Ei email diye already account ache") from None
    start_session(request, user.id)
    return user


@router.post("/auth/login", response_model=UserOut, dependencies=[Depends(verify_csrf)])
def login(payload: LoginIn, request: Request, db: Session = Depends(get_db)) -> User:
    user = authenticate(db, payload.email, payload.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, INVALID_LOGIN)
    start_session(request, user.id)
    return user


@router.post("/auth/logout", dependencies=[Depends(verify_csrf)])
def logout(request: Request) -> dict[str, bool]:
    end_session(request)
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> User:
    return user
