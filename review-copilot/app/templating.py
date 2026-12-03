from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.security import get_csrf_token

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent / "templates"))


def render(request: Request, template: str, /, status_code: int = 200, **context: Any) -> HTMLResponse:
    """Template render, sobkhane app_name ar csrf_token auto dhukiye dey.

    request/template positional-only, jate `name=...` (form field) context-e dewa jay, clash na kore.
    """
    settings = get_settings()
    context.setdefault("app_name", settings.app_name)
    context.setdefault("free_reviews_per_month", settings.free_reviews_per_month)
    context["csrf_token"] = get_csrf_token(request)
    return templates.TemplateResponse(request, template, context, status_code=status_code)
