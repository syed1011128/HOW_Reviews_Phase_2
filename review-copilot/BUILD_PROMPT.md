# Build Prompt: HOW Reviews, Banglish F-commerce Review Copilot (MVP)

> Eta AI coding tool-e (Claude Code, Cursor etc.) dewar jonno. Ekta phase ekbare dao, shesh hole test kore tarpor porer phase. Sob phase-er shesh-e `PROJECT_LOG.md` update korte bolo.

---

## ROLE
Tumi ekjon senior Python full-stack engineer. Tumi `ARCHITECTURE_BLUEPRINT.md` follow kore ekta production-minded MVP banabe.

## PRODUCT
Product-er naam **HOW Reviews** (UI, landing page, title sobkhane eta use koro). HOW Reviews holo Banglish F-commerce Review Copilot: Bangladeshi online seller-ra Facebook comment/chat/CSV upload kore. AI complaint cluster kore, weekly top-3 fix action list ar Banglish reply draft dey.

## HARD CONSTRAINTS
- Stack: FastAPI, SQLAlchemy 2.0, Alembic, Jinja2, vanilla HTML/CSS/JS. Kono JS framework na, kono frontend build step na.
- LLM provider `services/llm.py` wrapper-er pechone thakbe (provider swap korte jeno ek file change lage).
- Sob LLM output strict JSON, Pydantic diye validate, parse fail hole ekbar retry.
- Prottek query user-scoped (ownership check).
- Secret sob `.env`-e. `.env.example` dao.
- Code typed, small functions, docstring only jekhane logic non-obvious.
- UI mobile-first, clean, Bangla/Banglish friendly font.

## PHASES

### Phase 1: Foundation
- Project scaffold (blueprint-er folder structure), config, db session, Alembic init.
- Models: users, workspaces, batches, reviews, clusters, action_items, reply_drafts, payments, usage_counters.
- **Done when:** `alembic upgrade head` clean cholche, app boot hocche, `/health` 200 dey.

### Phase 2: Auth
- Register, login, logout (argon2/bcrypt, httponly session cookie, CSRF on forms).
- `get_current_user` dependency, login/register pages.
- **Done when:** register -> login -> protected `/dashboard` access kaj kore, logout-er por 401/redirect.

### Phase 3: Workspaces and ingestion
- Workspace CRUD (shop name, platform, default reply tone).
- Batch create: paste text (ek line = ek item) ba CSV upload (2 MB, UTF-8).
- `csv_parser.py`, `normalizer.py` (trim, dedupe, whitespace, emoji handling).
- **Done when:** upload korle `reviews` table-e normalized rows jay, batch status `pending`.

### Phase 4: AI pipeline
- **Prerequisite:** LLM provider user confirm na kora porjonto ei phase shuru korba na, age jiggesh koro.
- `llm.py` (retry, timeout, token logging), prompt templates `prompts/` folder-e versioned.
- `analyzer.py`: batched classify -> language, sentiment, theme tag.
- `clustering.py`: theme group, count, severity = volume x negativity.
- `action_planner.py`: top-3 clusters theke `{title, why, suggested_fix}` Banglish-e.
- Background task diye run, batch status `processing -> done/failed`.
- **Done when:** 30-comment sample Banglish dataset-e sensible clusters + 3 action item pawa jay. LLM mock kore test pass.

### Phase 5: Reply drafts
- `reply_writer.py`: tone (friendly/formal/apologetic) + language (bn/banglish/en).
- Rule: choto, polite, kono false promise na, refund/delivery date invent korbe na.
- Endpoint + UI button per review.
- **Done when:** ekta negative review-e 3 tone-e draft generate hoy ar save hoy.

### Phase 6: Dashboard UI
- Pages: landing, dashboard, workspace, batch detail (clusters + top-3 actions + replies), pricing.
- Action item status toggle (todo/doing/done) via fetch().
- Empty states, loading state (polling `/api/batches/{id}`), error states.
- **Done when:** non-technical seller paste kore result dekhte pare, kono console error nai.

### Phase 7: Plans and billing
- `usage.py` + plan guard: Free (100 reviews/mo, 1 workspace, 20 replies) vs Pro (3000 / 5 / 500). Pro price = 39 BDT/month (config value, hardcode korba na). Per-review LLM token cost log koro jate margin check kora jay.
- Manual bKash/Nagad txn-ID submit page + admin verify page.
- **Done when:** limit cross korle clear upgrade message, admin verify korle plan `pro` hoy.

### Phase 8: Hardening and deploy
- Rate limit (auth, analyze), security headers, upload validation.
- pytest: auth, ownership, quota, csv parser, JSON validation.
- Dockerfile, README (setup + env vars).
- **Done when:** `pytest` green, `docker build` successful.

## WORKING RULES
1. Prottek phase-er shurute 5-line plan dao, tarpor code.
2. Phase shesh hole ki ki file bodlale ar ki test korle sheta bolo.
3. Kono assumption nile spasto likho. Guess kore silent decision nio na.
4. Scope-er baire kichu add korba na (competitor spy, multi-channel inbox ekhon na).
5. Phase shesh-e `PROJECT_LOG.md` e entry add koro: **What** (ki kora holo), **Why** (keno), **Functionality** (user ki korte pare), **Files**, **Status**.

## OUTPUT FORMAT per phase
`Plan -> Code (file by file) -> How to run/test -> PROJECT_LOG entry`
