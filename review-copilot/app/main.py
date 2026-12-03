from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import DEFAULT_SECRET_KEY, get_settings
from app.deps import LoginRequired
from app.routers import auth, pages

BASE_DIR = Path(__file__).resolve().parent


def create_app() -> FastAPI:
    settings = get_settings()
    is_prod = settings.env == "prod"
    if is_prod and settings.secret_key == DEFAULT_SECRET_KEY:
        raise RuntimeError("SECRET_KEY default theke bodlao (production-e)")

    app = FastAPI(title=settings.app_name, debug=settings.debug)
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key,
        session_cookie=settings.session_cookie_name,
        max_age=settings.session_max_age_seconds,
        same_site="lax",
        https_only=is_prod,  # prod-e Secure flag; cookie HttpOnly sob somoy
    )
    app.mount("/static", StaticFiles(directory=BASE_DIR / "static", check_dir=False), name="static")

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "app": settings.app_name}

    @app.exception_handler(LoginRequired)
    def login_required_handler(_request: Request, _exc: LoginRequired) -> RedirectResponse:
        return RedirectResponse("/login", status_code=303)

    app.include_router(auth.router)
    app.include_router(pages.router)
    # Phase 3+ e: workspaces, batches, insights, replies, billing
    return app


app = create_app()
