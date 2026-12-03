import pytest

from app.config import Settings, get_settings
from app.main import create_app


def test_prod_refuses_default_secret_key(monkeypatch):
    monkeypatch.setenv("ENV", "prod")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    get_settings.cache_clear()
    try:
        with pytest.raises(RuntimeError):
            create_app()
    finally:
        get_settings.cache_clear()


def test_prod_with_real_secret_boots(monkeypatch):
    monkeypatch.setenv("ENV", "prod")
    monkeypatch.setenv("SECRET_KEY", "x" * 48)
    get_settings.cache_clear()
    try:
        assert create_app().title == Settings().app_name
    finally:
        get_settings.cache_clear()
