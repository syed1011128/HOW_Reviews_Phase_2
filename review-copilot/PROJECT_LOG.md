# PROJECT LOG: HOW Reviews (Banglish F-commerce Review Copilot)

Format: **What** (ki kora holo) | **Why** (keno) | **Functionality** (user ki korte pare) | **Files** | **Status**

## Decisions
- 2026-12-01: Idea select: AI review/feedback analyzer, Banglish F-commerce niche. Why: tomar skills-er sathe fit, competitor kom, niche clear.
- 2026-12-01: Stack: FastAPI + Jinja2 + vanilla HTML/CSS/JS. Why: tomar usual Python-first stack, build step nai.
- 2026-12-01: Product naam = HOW Reviews (age HOW chilo, pore change). Pro price = 39 BDT/month (confirmed).
- 2026-12-01: MVP scope = A (Banglish F-commerce focus) + B (action-first). Competitor spy = v2, multi-channel inbox = v3. Why: solo student 3-4 week-e scope controlled rakhte.

## Log

### 2026-12-01: Planning docs
- **What:** Architecture blueprint ar structured build prompt (8 phase) banano.
- **Why:** Build shuru korar age scope, schema, routes, billing ar AI pipeline lock kora, jeno coding tool-e dile ek-i direction-e kaj hoy.
- **Functionality (planned product):** Paste/CSV upload -> Banglish analysis -> complaint clusters -> weekly top-3 fix list -> Banglish reply drafts -> free/pro plans.
- **Files:** ARCHITECTURE_BLUEPRINT.md, BUILD_PROMPT.md, PROJECT_LOG.md
- **Status:** Done

## Build progress (update after each phase)
| Phase | Name | Status |
|---|---|---|
| 1 | Foundation | Done (2026-12-02) |
| 2 | Auth | Done (2026-12-03) |
| 3 | Workspaces and ingestion | Not started |
| 4 | AI pipeline | Not started |
| 5 | Reply drafts | Not started |
| 6 | Dashboard UI | Not started |
| 7 | Plans and billing | Not started |
| 8 | Hardening and deploy | Not started |

### 2026-12-01: Naam ar pricing final
- **What:** Product naam **HOW**, Pro plan **39 BDT/month** (Free = 0). Blueprint, build prompt ar log update kora holo.
- **Why:** Build shuru korar age branding ar monetization lock korte, jate UI copy ar billing phase-e kono guess na thake.
- **Functionality:** Landing/UI-te HOW naam; Pro plan unlock korle 3,000 reviews, 5 workspaces, 500 replies per month.
- **Files:** ARCHITECTURE_BLUEPRINT.md, BUILD_PROMPT.md, PROJECT_LOG.md
- **Status:** Done
- **Note:** 39 BDT-te LLM cost + bKash/Nagad fee-er por margin patla hote pare, tai per-review cost log kora ar price config-driven rakha holo.

### 2026-12-01: Naam HOW Reviews, monthly price confirm
- **What:** Naam HOW theke **HOW Reviews** kora holo. 39 BDT Pro price **monthly** confirmed.
- **Why:** "HOW" naam search-e hariye jay, "Reviews" shobdo add korle product ta ki kore ar discoverability duto-i bhalo hoy.
- **Functionality:** Kono functional change nai, shudhu UI/landing/title-e naam.
- **Files:** ARCHITECTURE_BLUEPRINT.md, BUILD_PROMPT.md, PROJECT_LOG.md
- **Status:** Done

### 2026-12-02: Phase 1 Foundation
- **What:** Project scaffold, env-based config, DB session, 9ta SQLAlchemy model, Alembic setup + initial migration (`33cc6ecdd38c`), `/health` endpoint, 7ta pytest.
- **Why:** Auth, upload ar AI pipeline-er niche ekta stable bhitti dorkar. Schema age-i lock korle porer phase-e table bodlate hobe na. Plan limit/price `.env`-e rakha holo jate billing phase-e hardcode na lage.
- **Functionality:** App boot hoy ar `/health` 200 dey. DB-te users, workspaces, batches, reviews, clusters, action_items, reply_drafts, payments, usage_counters table ache. Ekhono user-facing feature nai (auth Phase 2-e).
- **Design decisions:**
  - SQLite-e foreign key enforcement on (PRAGMA), tai cascade delete (user -> workspace -> batch -> review) dev-e-o production-er moto kaj kore.
  - `payments.txn_id` unique (same bKash txn duibar use thekano), `usage_counters(user_id, period)` unique (ek mashe ek row).
  - Status/tone/plan enum ache `models/enums.py`-te, DB-te string hishebe store hoy (migration-friendly).
  - Alembic `render_as_batch` on SQLite-er jonno, jate pore column alter kora jay.
  - Alembic DB URL `.env` theke ashe, `alembic.ini`-te hardcode na.
- **Verified:** `alembic upgrade head` clean; downgrade -> upgrade roundtrip ok; `alembic check` e schema drift nai; 7 test pass (defaults, unique constraints, cascade, FK enforcement, /health); uvicorn boot kore `/health` 200.
- **Files:** `app/{main,config,db,deps}.py`, `app/models/*` (enums + 9 model), `migrations/env.py`, `migrations/versions/33cc6ecdd38c_initial_schema.py`, `alembic.ini`, `requirements.txt`, `.env.example`, `.gitignore`, `tests/{conftest,test_health,test_models}.py`
- **Status:** Done
- **Verified on user's machine (2026-12-03):** Ubuntu, Python 3.14, virtual environment-e install, `alembic upgrade head`, `uvicorn` boot ar `/health` shob kaj kore.
- **Setup note:** Ubuntu-te system Python-e direct `pip install` block hoy (PEP 668), tai project folder-er bhitore `python3 -m venv .venv` + `source .venv/bin/activate` use korte hobe. Ekbar-er setup: venv, `pip install -r requirements.txt`, `cp .env.example .env`, `alembic upgrade head`. Daily start: `source .venv/bin/activate` then `uvicorn app.main:app --reload`. `/` (home page) 404 dey karon landing page Phase 6-e.
- **Next:** Phase 2 (Auth): register/login/logout, session cookie, CSRF, `get_current_user`.

### 2026-12-03: Phase 2 Auth
- **What:** Register, login, logout (JSON API + HTML form dutoi), argon2 password hashing, signed httponly session cookie, CSRF protection, `get_current_user` dependency, login/register/dashboard page (mobile-first), 21ta notun test.
- **Why:** Prottek workspace/batch/payment user-er sathe bandha, tai Phase 3-er age secure login dorkar. CSRF ar session rotation ekhon-i kora holo, pore bolte gele sob route-e bosano kothin.
- **Functionality:** User email+password diye account khule, login kore `/dashboard` dekhte pare (naam, email, plan badge), logout korte pare. Login chhara `/dashboard`-e dhukle `/login`-e redirect. JSON client-er jonno `/api/auth/*` ar `/api/me`. `/` ekhon login/dashboard-e redirect kore (Phase 6-e landing page hobe).
- **Routes:** API: `GET /api/auth/csrf`, `POST /api/auth/register|login|logout`, `GET /api/me`. Pages: `GET /login|/register|/dashboard`, `POST /login|/register|/logout`.
- **Design decisions:**
  - Password: argon2id, min 8 / max 128 (max-ta hashing DoS thekate). Auto rehash jodi parameter bodlay.
  - Email lowercase kore store, tai `Seller@X.com` ar `seller@x.com` ek account. Unique constraint race-o thamay.
  - Login fail-e wrong password ar unknown email-er message ek, ar unknown email-e-o dummy hash verify hoy (timing theke email exist kora bujha jay na).
  - Login/register-er por session clear kore notun session + notun CSRF token (session fixation theke bachar jonno).
  - CSRF: session-e token; form-e hidden `csrf_token`, JSON-e `X-CSRF-Token` header. Logout-o POST + CSRF.
  - Cookie: HttpOnly, SameSite=Lax; `ENV=prod` hole Secure flag. Prod-e default `SECRET_KEY` thakle app boot-i hobe na.
  - `?next=` redirect rakha hoyni (open redirect ridoy), login-er por sobsomoy `/dashboard`.
  - Free limit register page-e config theke ashe (hardcode na).
  - Bug dhorlam: `render()`-er `name` parameter form-er `name` field-er sathe clash korto (naam dile 500). Positional-only kore fix, test ache.
- **Verified:** 28 test pass (API, form flow, CSRF, cookie flags, XSS escaping, prod config); real server-e curl flow (CSRF chhara 403, CSRF shoho register 303, cookie `httponly; samesite=lax`, DB-te `$argon2id$` hash); `alembic check` e drift nai (kono schema change nai); phone-width screenshot dekhe label alignment fix korechi.
- **Known gaps (porer phase-e):** login brute-force rate limit Phase 8-e. Password reset ar email verification MVP-te nai (chaile v2-e). Admin role Phase 7-e.
- **Files:** `app/{security,templating,deps,main,config,db}.py`, `app/routers/{auth,pages}.py`, `app/services/auth.py`, `app/schemas/auth.py`, `app/templates/{base,login,register,dashboard}.html`, `app/static/css/app.css`, `tests/{conftest,test_auth_api,test_auth_pages,test_prod_config}.py`, `requirements.txt` (argon2-cffi, itsdangerous add)
- **Status:** Done
- **Next:** Phase 3 (Workspaces + ingestion): workspace CRUD, paste/CSV upload, csv_parser, normalizer.

## Open questions
- Kon LLM provider use hobe? **Phase 4 shuru korar age user-ke jiggesh korte hobe** (user bolbe tokhon).
