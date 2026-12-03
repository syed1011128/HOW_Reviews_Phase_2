import re

from sqlalchemy import select

from app.models import User


def page_token(client, path) -> str:
    html = client.get(path).text
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def submit(client, path, **fields):
    data = {"csrf_token": page_token(client, path), **fields}
    return client.post(path, data=data, follow_redirects=False)


def test_root_redirects(client):
    res = client.get("/", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/login"


def test_dashboard_redirects_when_logged_out(client):
    res = client.get("/dashboard", follow_redirects=False)
    assert res.status_code == 303 and res.headers["location"] == "/login"


def test_login_and_register_pages_render(client):
    assert "Login" in client.get("/login").text
    assert "Register" in client.get("/register").text


def test_register_form_flow_then_dashboard_then_logout(client, db):
    res = submit(client, "/register", email="a@example.com", password="strongpass1", name="Karim")
    assert res.status_code == 303 and res.headers["location"] == "/dashboard"
    assert db.scalar(select(User)).email == "a@example.com"

    dash = client.get("/dashboard")
    assert dash.status_code == 200 and "Karim" in dash.text and "FREE" in dash.text

    # logged in thakle /login ar /register dashboard-e pathay
    assert client.get("/login", follow_redirects=False).headers["location"] == "/dashboard"
    assert client.get("/register", follow_redirects=False).headers["location"] == "/dashboard"

    # logout form dashboard-er hidden csrf diye
    out = client.post(
        "/logout",
        data={"csrf_token": re.search(r'name="csrf_token" value="([^"]+)"', dash.text).group(1)},
        follow_redirects=False,
    )
    assert out.status_code == 303 and out.headers["location"] == "/login"
    assert client.get("/dashboard", follow_redirects=False).status_code == 303


def test_login_form_errors_keep_email_and_never_leak(client):
    submit(client, "/register", email="a@example.com", password="strongpass1", name="")
    client.post("/logout", data={"csrf_token": page_token(client, "/dashboard")})

    wrong = submit(client, "/login", email="a@example.com", password="nopenopenope")
    assert wrong.status_code == 401 and "Email ba password thik na" in wrong.text
    assert 'value="a@example.com"' in wrong.text

    unknown = submit(client, "/login", email="ghost@example.com", password="nopenopenope")
    assert unknown.status_code == 401 and "Email ba password thik na" in unknown.text


def test_register_form_validation_and_duplicate(client):
    short = submit(client, "/register", email="a@example.com", password="123", name="Karim")
    assert short.status_code == 400 and "kom pokkhe 8" in short.text
    assert 'value="Karim"' in short.text

    submit(client, "/register", email="a@example.com", password="strongpass1", name="Karim")
    client.post("/logout", data={"csrf_token": page_token(client, "/dashboard")})
    dup = submit(client, "/register", email="a@example.com", password="strongpass1", name="Karim")
    assert dup.status_code == 409 and "already account ache" in dup.text


def test_form_posts_without_csrf_are_rejected(client, db):
    client.get("/register")
    res = client.post("/register", data={"email": "a@example.com", "password": "strongpass1"})
    assert res.status_code == 403
    assert db.scalar(select(User)) is None
    assert client.post("/login", data={"email": "a@example.com", "password": "x"}).status_code == 403


def test_html_is_escaped(client):
    res = submit(client, "/register", email="a@example.com", password="123", name="<script>alert(1)</script>")
    assert "<script>alert(1)</script>" not in res.text
    assert "&lt;script&gt;" in res.text


def test_register_page_shows_configured_free_limit(client):
    assert "Free plan-e 100 review/month" in client.get("/register").text
