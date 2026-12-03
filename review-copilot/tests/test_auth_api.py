from sqlalchemy import select

from app.models import User

EMAIL = "seller@example.com"
PASSWORD = "strongpass1"


def token(client) -> str:
    return client.get("/api/auth/csrf").json()["csrf_token"]


def post(client, path, json, csrf=True):
    headers = {"X-CSRF-Token": token(client)} if csrf else {}
    return client.post(path, json=json, headers=headers)


def register(client, email=EMAIL, password=PASSWORD, name="Rahim", **kw):
    return post(client, "/api/auth/register", {"email": email, "password": password, "name": name}, **kw)


def login(client, email=EMAIL, password=PASSWORD, **kw):
    return post(client, "/api/auth/login", {"email": email, "password": password}, **kw)


def test_register_creates_user_and_logs_in(client, db):
    res = register(client)
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == EMAIL and body["name"] == "Rahim" and body["plan"] == "free"
    assert "password" not in body and "password_hash" not in body

    me = client.get("/api/me")
    assert me.status_code == 200 and me.json()["email"] == EMAIL

    stored = db.scalar(select(User))
    assert stored.password_hash.startswith("$argon2")
    assert PASSWORD not in stored.password_hash


def test_email_is_normalized_and_unique_case_insensitive(client, db):
    assert register(client, email="  Seller@Example.COM ").status_code == 201
    assert db.scalar(select(User)).email == EMAIL
    dup = register(client, email="SELLER@example.com")
    assert dup.status_code == 409


def test_register_validation(client):
    assert register(client, password="short").status_code == 422
    assert register(client, password="x" * 129).status_code == 422
    assert register(client, email="not-an-email").status_code == 422
    assert register(client, name="n" * 121).status_code == 422


def test_login_success_and_failures(client):
    register(client)
    post(client, "/api/auth/logout", {})

    ok = login(client)
    assert ok.status_code == 200 and ok.json()["email"] == EMAIL

    post(client, "/api/auth/logout", {})
    wrong_pw = login(client, password="wrongpassword")
    unknown = login(client, email="nobody@example.com")
    assert wrong_pw.status_code == 401 and unknown.status_code == 401
    # email exist kore kina leak kora jabe na: duto-r message ek
    assert wrong_pw.json() == unknown.json()
    assert client.get("/api/me").status_code == 401


def test_logout_clears_session(client):
    register(client)
    assert client.get("/api/me").status_code == 200
    assert post(client, "/api/auth/logout", {}).json() == {"ok": True}
    assert client.get("/api/me").status_code == 401


def test_me_requires_login(client):
    assert client.get("/api/me").status_code == 401


def test_csrf_required_on_all_state_changing_routes(client):
    assert register(client, csrf=False).status_code == 403
    assert login(client, csrf=False).status_code == 403
    assert post(client, "/api/auth/logout", {}, csrf=False).status_code == 403
    bad = client.post(
        "/api/auth/login",
        json={"email": EMAIL, "password": PASSWORD},
        headers={"X-CSRF-Token": "forged"},
    )
    assert bad.status_code == 403


def test_csrf_token_rotates_on_login(client):
    before = token(client)
    register(client)
    assert token(client) != before


def test_csrf_failure_does_not_create_user(client, db):
    register(client, csrf=False)
    assert db.scalar(select(User)) is None


def test_session_cookie_is_httponly_lax(client):
    res = register(client)
    cookie = res.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie
