# HOW Reviews (Banglish F-commerce Review Copilot): Architecture Blueprint

## 1. Product in one line
Bangladeshi online seller-ra Facebook comment / Messenger chat / CSV paste kore, AI complaint cluster kore, **weekly top-3 fix action list** ar **Banglish reply draft** dey.

## 2. Scope
| Phase | Feature | Why |
|---|---|---|
| MVP (v1) | Paste/CSV upload, Banglish-aware analysis, complaint clusters, weekly action list, reply drafts, auth, free/pro billing | Core value + moat (Banglish) |
| v2 | Competitor spy mode (public reviews analysis) | Paid-tier upsell |
| v3 | Multi-channel unified inbox | Only if users ask |

## 3. Tech stack
- **Backend:** FastAPI (async), Pydantic v2, SQLAlchemy 2.0 + Alembic
- **DB:** SQLite (dev) -> PostgreSQL (prod)
- **Frontend:** Jinja2 templates + vanilla HTML/CSS/JS (no build step)
- **AI:** LLM API (provider-agnostic wrapper in `services/llm.py`), JSON-mode outputs
- **Auth:** Email + password (argon2/bcrypt) + signed session cookie (httponly)
- **Background jobs:** FastAPI BackgroundTasks for MVP; upgrade path -> Celery/RQ
- **Payments (BD):** Manual bKash/Nagad txn-ID verification for MVP; SSLCommerz / bKash API in v2
- **Deploy:** Docker + single VPS (Render/Railway/DigitalOcean)

## 4. Folder structure
```
review-copilot/
├── app/
│   ├── main.py                 # FastAPI app factory, router include
│   ├── config.py               # Settings (env based)
│   ├── db.py                   # engine, session, Base
│   ├── deps.py                 # get_db, get_current_user, plan guards
│   ├── models/
│   │   ├── user.py
│   │   ├── workspace.py        # a seller's shop/page
│   │   ├── batch.py            # one upload/analysis run
│   │   ├── review.py           # single comment/chat item
│   │   ├── cluster.py          # complaint theme
│   │   ├── action_item.py      # weekly fix tasks
│   │   ├── reply_draft.py
│   │   └── payment.py
│   ├── schemas/                # Pydantic request/response models
│   ├── routers/
│   │   ├── auth.py
│   │   ├── workspaces.py
│   │   ├── batches.py          # upload + analyze
│   │   ├── insights.py         # clusters, actions
│   │   ├── replies.py
│   │   ├── billing.py
│   │   └── pages.py            # HTML pages (Jinja2)
│   ├── services/
│   │   ├── llm.py              # provider wrapper, retries, JSON parsing
│   │   ├── normalizer.py       # Banglish/Bangla text cleaning
│   │   ├── analyzer.py         # pipeline orchestrator
│   │   ├── clustering.py       # theme grouping
│   │   ├── action_planner.py   # top-3 fix generation
│   │   ├── reply_writer.py     # tone-aware reply drafts
│   │   ├── csv_parser.py
│   │   └── usage.py            # quota / plan limits
│   ├── prompts/                # versioned prompt templates (.txt/.jinja)
│   ├── templates/              # base.html, dashboard.html, batch_detail.html ...
│   └── static/ (css/, js/)
├── migrations/                 # Alembic
├── tests/
├── .env.example
├── Dockerfile
├── requirements.txt
└── PROJECT_LOG.md
```

## 5. Database schema
- **users**: id, email (unique), password_hash, name, plan (`free|pro`), plan_expires_at, created_at
- **workspaces**: id, user_id (FK), shop_name, platform (`facebook|instagram|daraz|other`), default_reply_tone, created_at
- **batches**: id, workspace_id (FK), source (`paste|csv`), status (`pending|processing|done|failed`), item_count, error_msg, created_at, finished_at
- **reviews**: id, batch_id (FK), raw_text, normalized_text, language (`bn|banglish|en|mixed`), sentiment (`pos|neu|neg`), cluster_id (FK nullable), created_at
- **clusters**: id, batch_id (FK), label (delivery, quality, price, size, packaging, service, other), summary, review_count, severity (1-5)
- **action_items**: id, batch_id (FK), cluster_id (FK), title, why, suggested_fix, priority (1-3), status (`todo|doing|done`), created_at
- **reply_drafts**: id, review_id (FK), tone (`friendly|formal|apologetic`), language (`bn|banglish|en`), text, created_at
- **payments**: id, user_id (FK), method (`bkash|nagad|bank`), txn_id, amount, status (`pending|verified|rejected`), created_at
- **usage_counters**: id, user_id (FK), period (YYYY-MM), reviews_analyzed, replies_generated

Indexes: `reviews(batch_id)`, `clusters(batch_id)`, `batches(workspace_id, created_at)`, `payments(txn_id unique)`.

## 6. API routes (JSON)
| Method | Path | Purpose |
|---|---|---|
| POST | /api/auth/register | account create |
| POST | /api/auth/login | session cookie set |
| POST | /api/auth/logout | clear session |
| GET | /api/me | current user + plan + usage |
| POST/GET | /api/workspaces | create / list shops |
| POST | /api/workspaces/{id}/batches | paste text or CSV upload, starts analysis |
| GET | /api/batches/{id} | status + summary |
| GET | /api/batches/{id}/clusters | complaint themes |
| GET | /api/batches/{id}/actions | top-3 fix list |
| PATCH | /api/actions/{id} | update status |
| POST | /api/reviews/{id}/reply | generate reply draft (tone param) |
| POST | /api/billing/submit-payment | submit bKash/Nagad txn |
| POST | /api/admin/payments/{id}/verify | admin verify |

## 7. HTML pages (Jinja2)
`/` landing, `/login`, `/register`, `/dashboard`, `/workspaces/{id}`, `/batches/{id}` (insights + actions + replies), `/pricing`, `/billing`, `/admin/payments`.

## 8. AI pipeline
1. **Ingest:** parse paste/CSV -> list of raw items (cap per plan).
2. **Normalize:** trim, dedupe, emoji strip (keep sentiment emojis as a signal), common Banglish spelling variants map (`khub kharap`, `bhalo na`, `delivery late`).
3. **Classify (LLM, batched):** per item -> language, sentiment, theme tag, JSON only.
4. **Cluster:** group by theme, count, compute severity = volume x negativity.
5. **Action planner (LLM):** top 3 clusters -> `{title, why, suggested_fix}` in Banglish.
6. **Reply writer (LLM, on demand):** tone + language param, short, polite, no false promises.
7. **Guardrails:** strict JSON schema validation, retry once on parse fail, log tokens per call.

## 9. Auth and security
- Argon2/bcrypt hashing, httponly + samesite cookie, CSRF token on forms.
- Ownership check on every workspace/batch query (`user_id` scope).
- Rate limit on auth + analyze endpoints.
- Upload limits: 2 MB CSV, UTF-8 only.
- Never store API keys in code; `.env` only.

## 10. Plans and billing
| | Free | Pro |
|---|---|---|
| Price | 0 BDT | 39 BDT / month |
| Reviews / month | 100 | 3,000 |
| Workspaces | 1 | 5 |
| Reply drafts / month | 20 | 500 |
| History | 30 days | unlimited |
| Competitor spy (v2) | no | yes |

Payment flow (MVP): user bKash/Nagad-e pay kore -> txn ID submit -> admin verify -> plan `pro` for 30 days. `usage.py` enforces limits via `deps.py` plan guard.

## 11. Testing and quality
- pytest: auth, ownership, quota limits, CSV parser, JSON-schema validation.
- LLM calls mock kora in tests; separate small golden set of 30 real Banglish comments for manual prompt evaluation.

## 12. Risks
| Risk | Mitigation |
|---|---|
| Banglish accuracy | Golden set + prompt iteration, few-shot examples |
| LLM cost | Batch items, cache by text hash, plan caps |
| Manual payment friction | Move to SSLCommerz/bKash API in v2 |
| Privacy of customer chats | Delete-on-request, no training use, minimal retention |
| 39 BDT price vs LLM cost + payment fees | Cost per review track kora (token logging), Pro cap rakha, cheap model for classify step, price pore bariye dekha jabe |
