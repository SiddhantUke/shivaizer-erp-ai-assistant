# Architecture — Shivaizer ERP Assistant

## 1. Components

| Component | Technology | Responsibility |
|-----------|------------|----------------|
| Frontend | Angular (standalone components) | Login, dashboard cards, assistant panel. Renders only the blocks the API returns. Never sends a tenant id. |
| API service | Python FastAPI | Authentication, RBAC enforcement, analytics endpoints, assistant endpoint, audit writes. |
| Database | MySQL 8 | ERP business data (supplied schema + seed) plus one application-owned table, `audit_log`. |

## 2. Request flows

**Login**
1. `POST /auth/login` with username and password (form encoded).
2. The service looks up the user row by username (parameterised query).
3. bcrypt verifies the password. Any failure returns the same
   `401 {"detail": "Invalid username or password"}`.
4. On success a JWT is minted from the database row only
   (claims: `sub`, `username`, `tenant_id`, `role`, `exp`) and the
   attempt is written to `audit_log` (SUCCESS or DENIED).

**Dashboard**
1. Angular calls `GET /reports/summary` with the Bearer token.
2. `get_current_user` verifies the token; `require_permission("dashboard.view")`
   enforces RBAC (403 + audit entry on denial).
3. The handler opens a session as the read-only MySQL user and adds a
   response block only when the role holds the matching permission
   (`sales.view`, `purchase.view`, `margin.view`, `inventory.view`).

**Assistant**
1. `POST /assistant/ask { "question": "..." }`, guarded by
   `assistant.use`.
2. A deterministic router selects one tool from a fixed registry.
3. The tool is executed only if the role holds the tool's permission;
   numbers come exclusively from the analytics layer, using the
   tenant taken from the token.
4. The outcome (ALLOWED / DENIED / UNKNOWN) is audited with the tool
   name only — never the question text.

## 3. Data layer and least privilege

Two MySQL users, created for this prototype:

    CREATE USER 'shivaizer_app'@'%' IDENTIFIED BY 'AppUser@123';
    GRANT SELECT, INSERT, UPDATE, DELETE ON shivaizer_ai_test.* TO 'shivaizer_app'@'%';

    CREATE USER 'shivaizer_ro'@'%' IDENTIFIED BY 'RoUser@123';
    GRANT SELECT ON shivaizer_ai_test.* TO 'shivaizer_ro'@'%';

- `shivaizer_app` is used for login lookups and audit writes.
- `shivaizer_ro` is used for every analytics and assistant read, so the
  entire read path is physically incapable of modifying data; even a
  hypothetical injection in a read query could not write.
- The application never connects as root.

Demo password hashes are provisioned by `backend/provision_users.py`
(the supplied seed contains placeholder hashes by design).

## 4. Security decisions

- **Default-deny RBAC.** One table (`backend/app/permissions.py`) maps
  roles to permissions. Anything not listed is denied.
- **Tenant from the token, only.** Handlers never accept a tenant id
  from the client; analytics functions require the tenant as an
  argument that comes from the verified JWT.
- **Response shaping.** Forbidden metrics are absent keys in JSON,
  so API consumers (including the assistant) cannot receive them.
- **Parameterised SQL everywhere.** No string-built queries.
- **Audit without secrets.** Passwords, tokens and question text are
  never written to the log; each entry carries a correlation UUID.
- **Approved vendors only.** Vendor search filters `approved = TRUE`
  in SQL, so an unapproved vendor cannot surface through the assistant.

## 5. Assistant tool registry

| Tool | Permission | Backed by |
|------|-----------|-----------|
| sales_summary | sales.view | get_total_sales + get_sales_order_count |
| purchase_summary | purchase.view | get_total_purchases |
| margin_summary | margin.view | get_sales_margin |
| top_products | sales.view | get_top_products |
| top_vendors | purchase.view | get_top_vendors |
| low_stock | inventory.view | get_low_stock_items |
| sales_trend | sales.view | get_sales_trend |
| vendor_search | vendors.view | search_vendors (approved only) |

## 6. Integration with the existing Spring Boot ERP

- **Identity:** the ERP's identity provider becomes the token issuer;
  this service validates tokens via the provider's JWKS endpoint.
  Claim names (`tenant_id`, `role`) stay identical.
- **Data:** analytics repositories are re-pointed from direct tables to
  versioned, read-only ERP reporting APIs (or a read replica). Metric
  definitions and permission checks do not change.
- **Frontend:** the Angular dashboard is an independent feature module
  that can be mounted in the ERP's Angular shell; it depends only on
  the REST contract above.
- **Rollout:** run this service beside the monolith first (shadow
  mode), compare its totals against ERP reports, then cut over.

## 7. Configuration

Environment variables (see `backend/.env.example`): `DATABASE_URL`
(application user), `ANALYTICS_DATABASE_URL` (read-only user),
`JWT_SECRET`, `JWT_EXPIRE_MINUTES` (default 60). Docker Compose maps
MySQL to host port 3307; a local MySQL uses 3306.
