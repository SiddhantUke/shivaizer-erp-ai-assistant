# Shivaizer — AI-Powered ERP Assistant (Prototype)

A working prototype of an AI assistant for a multi-tenant ERP: secure login with
role-based access control (RBAC), strict tenant isolation, business analytics
computed live from MySQL, and a natural-language assistant that answers only
through permission-checked backend tools.

## What is included

- **Authentication & RBAC** — bcrypt password hashing, JWT (JSON Web Token)
  sessions, one generic error for every login failure, and a single
  permission table that drives both the API and the UI.
- **Tenant isolation** — the tenant is taken only from the verified token,
  minted from the database row at login. Client-supplied tenant values are
  never trusted. Every analytics query is tenant-bound on both sides of
  every join.
- **Analytics dashboard (Angular)** — totals for sales, purchases, margin and
  low stock, computed live from MySQL on every request. Nothing is hardcoded;
  response blocks a role may not see are absent from the JSON, not hidden
  in the UI.
- **AI assistant** — questions are routed to a fixed registry of backend
  tools. Each tool requires a permission; every number in an answer comes
  from tool output. There is no free-form SQL generation.
- **Audit log** — logins (success and denied), permission denials and
  assistant decisions are recorded with a correlation ID. Passwords, tokens
  and question text are never logged.
- **Automated tests** — 16 pytest cases covering authentication, RBAC,
  data accuracy, tenant isolation and the assistant (including a
  prompt-injection case). See `docs/test-results.md`.

## Architecture

    Angular dashboard (port 4200)
        |  HTTP + JWT (Bearer)
    FastAPI service (port 8000)
        |-- /auth/login, /auth/me, /auth/permissions
        |-- /reports/summary, /reports/margin   (read-only DB user)
        |-- /assistant/ask                      (controlled tools)
        |  SQLAlchemy, parameterised queries only
    MySQL 8 (database: shivaizer_ai_test)
        |-- shivaizer_app  : login lookups + audit writes (SELECT/INSERT/UPDATE/DELETE)
        |-- shivaizer_ro   : analytics + assistant reads (SELECT only)

The read path is physically unable to modify data: it connects as a
SELECT-only MySQL user.

## Metric definitions

- **Eligible sales orders:** status CONFIRMED or SHIPPED.
  Total sales = SUM(quantity x unit_price) over those orders' lines.
- **Eligible purchase orders:** status APPROVED or RECEIVED.
  Total purchases = SUM(quantity x unit_price) over those orders' lines.
- **Sales margin** = SUM(quantity x (unit_price - unit_cost)) over eligible
  sales lines. Margin is a restricted metric (margin.view permission).
- **Low stock:** items whose total available quantity, summed across
  warehouses, is below the item's reorder level.

These definitions live in exactly one place in the code
(`backend/app/analytics.py`) and are used by the dashboard and the
assistant alike.

## Verified figures from the supplied seed data

| Tenant | Total sales | Total purchases | Sales margin | Low-stock items |
|--------|-------------|-----------------|--------------|-----------------|
| T001 Alpha Manufacturing | Rs. 86,800 | Rs. 232,600 | Rs. 19,500 | 2 |
| T002 Beta Manufacturing  | Rs. 96,000 | Rs. 390,000 | (restricted) | — |

### A note on `test_scenarios.md`

The supplied `test_scenarios.md` states T001 eligible sales as
Rs. 46,700 (with order SO-001 shown as Rs. 11,900). Recomputing from the
same document's own definition and the supplied seed lines gives
SO-001 = Rs. 52,000 and a total of Rs. 86,800:

- SO-001: 40 x 850 + 30 x 600 = 52,000
- SO-002: 200 x 60 + 120 x 90 = 22,800
- SO-005: 20 x 600 = 12,000
- Total = 86,800 (the CANCELLED order SO-003 is excluded)

Notably, the purchase total in the same document (Rs. 232,600) matches
its definition exactly, which suggests the sales figure is an arithmetic
slip in the document. This implementation follows the **definition**,
never a hardcoded total, and the line-by-line recomputation above is
reproducible directly from `db/seed_data.sql`. The automated tests
assert Rs. 86,800.

## Security model (summary)

- Passwords stored as bcrypt hashes; demo passwords are provisioned by
  `backend/provision_users.py` (the seed file ships placeholder hashes).
- JWT claims (user, tenant, role) are minted only from the database row
  after password verification — never from request input.
- Authorisation is default-deny: a role receives exactly the permissions
  in `backend/app/permissions.py`; a missing permission returns HTTP 403
  and is written to the audit log.
- All SQL is parameterised. The assistant cannot emit SQL; it can only
  call registered tools with the caller's own tenant and role.
- Vendor search returns approved vendors only, enforced in SQL.

## Demo credentials

| Username    | Password      | Tenant | Role       |
|-------------|---------------|--------|------------|
| admin_a     | AdminA@123    | T001   | ADMIN      |
| sales_a     | SalesA@123    | T001   | SALES      |
| purchase_a  | PurchaseA@123 | T001   | PURCHASE   |
| manager_a   | ManagerA@123  | T001   | MANAGEMENT |
| admin_b     | AdminB@123    | T002   | ADMIN      |
| sales_b     | SalesB@123    | T002   | SALES      |

## How to run

### Option A — Docker Compose (database) + local apps

1. `docker compose up -d` — starts MySQL 8 on host port 3307 and loads
   `db/schema.sql` + `db/seed_data.sql` automatically.
2. Create `backend/.env` from `backend/.env.example` (point the URLs at
   port 3307), then run `db/app_tables.sql` once in MySQL to create the
   audit table, and create the two MySQL users described in
   `docs/architecture.md`.
3. Backend: `cd backend`, create the virtual environment,
   `pip install -r requirements.txt`, `python provision_users.py`,
   `uvicorn app.main:app --port 8000`.
4. Frontend: `cd frontend`, `npm install`, `npm start` — open
   http://localhost:4200.

### Option B — Local MySQL 8 (no Docker)

Identical, except MySQL runs locally on port 3306 and the SQL files are
executed in MySQL Workbench (schema, then seed, then app_tables).

### Tests

    cd backend
    python -m pytest tests -v

The suite runs against the real database (no mocks) and must be run
after provisioning.

## Integrating with the existing ERP (Java Spring Boot / MySQL / Angular)

This prototype is deliberately built as a separate service that talks to
the ERP over versioned HTTP APIs, so it can be integrated without
modifying the ERP core:

- The ERP remains the owner of identity and master data. In production,
  the ERP's identity provider issues the JWT and this service validates
  it against the provider's JWKS (JSON Web Key Set) endpoint; tenant and
  role claims keep the same names used here.
- The analytics layer reads through repository interfaces; in production
  they are re-pointed at read-only ERP reporting APIs (or a read
  replica), keeping the same metric definitions and permission checks.
- The Angular dashboard is a feature module that can be mounted inside
  the ERP's Angular shell; it already depends only on the REST contract.

## Honest scope and limitations

- The assistant's language understanding is a deterministic rule-based
  router over a fixed tool registry — by design, so that no question can
  produce an unreviewed query. An LLM (Large Language Model) phrasing
  layer can be added on top; numbers would still come only from tools.
- Access tokens are short-lived (60 minutes) and stored by the demo
  frontend in localStorage; a production deployment should use
  httpOnly cookies and refresh-token rotation.
- Secrets are environment-based for the prototype (`backend/.env`,
  excluded from version control).
