# E-Commerce Backend — Architecture & Implementation Plan

## Context

The goal is to build a single-vendor e-commerce backend from scratch as a learning/portfolio project. The workspace (`/home/ensai/Documents/agentic-workspace_trial`) is a blank Python/FastAPI repo. The user wants to do proper upfront design before writing any code — choosing production-grade tooling, designing the data model and API surface, then implementing incrementally.

---

## Stack (State of the Art, Most Used)

| Tool | Purpose | Why |
|------|----------|-----|
| Python 3.13+ | Runtime | Latest stable, best async performance |
| FastAPI | Web framework | Async-first, auto OpenAPI docs, native Pydantic v2 |
| SQLAlchemy 2 (async) | ORM | Type-safe, async-native, industry standard |
| Alembic | DB migrations | SQLAlchemy's official tool, auto-generation support |
| Pydantic v2 | Validation/serialization | Rust-backed, tight FastAPI integration |
| PostgreSQL 16 | Primary datastore | ACID, JSONB, ENUM, widely hosted |
| Redis 7 | Cart, cache, token store | Sub-ms latency, Hash type maps directly to cart |
| uv | Package manager | Fastest Python resolver, native pyproject.toml |
| Docker + Compose | Containerization | Dev/prod parity, bundles Postgres + Redis |
| JWT (python-jose) | Auth tokens | Stateless access + revocable refresh tokens |
| passlib (bcrypt) | Password hashing | Industry-standard adaptive hashing |
| Stripe Python SDK | Payments | Best DX, test mode, webhook infrastructure |
| pytest + httpx | Testing | async test support, drives FastAPI test client |
| Ruff | Lint + format | Replaces flake8/isort/black, Rust speed |

---

## Architecture: Modular Monolith

```
ecommerce-backend/
├── pyproject.toml               # uv-managed
├── uv.lock
├── .env.example
├── docker-compose.yml           # app + postgres:16 + redis:7-alpine
├── docker-compose.test.yml      # isolated test DB
├── Dockerfile                   # multi-stage builder + slim runtime
├── Makefile                     # dev, test, migrate, lint targets
├── alembic/
│   ├── env.py                   # async-compatible
│   └── versions/
├── tests/
│   ├── conftest.py              # async DB session, test client, auth headers fixtures
│   ├── test_auth.py
│   ├── test_products.py
│   ├── test_cart.py
│   ├── test_orders.py
│   └── test_payments.py
└── app/
    ├── main.py                  # create_app() factory, router registration, lifespan
    ├── dependencies.py          # get_db, get_redis, get_current_user, require_admin
    ├── core/
    │   ├── config.py            # pydantic-settings, reads .env
    │   ├── database.py          # async engine + AsyncSession factory
    │   ├── redis_client.py      # aioredis connection pool
    │   ├── security.py          # JWT encode/decode, bcrypt hashing
    │   ├── exceptions.py        # custom HTTPException subclasses + global handlers
    │   └── middleware.py        # CORS, request-id injection
    ├── users/                   # router, models, schemas, service, dependencies
    ├── products/                # router, models, schemas, service, dependencies
    ├── cart/                    # router, schemas, service, dependencies (Redis-only, no models)
    ├── orders/                  # router, models, schemas, service, dependencies
    └── payments/                # router, models, schemas, service, dependencies
```

---

## Database Design (PostgreSQL)

### Tables

**users** — `id` UUID PK, `email` UNIQUE, `hashed_password`, `full_name`, `role` ENUM(admin|customer), `is_active`, timestamps

**refresh_tokens** — `id`, `user_id` FK→users, `token_hash` (SHA-256, not raw), `expires_at`, `revoked` BOOL

**categories** — `id`, `name` UNIQUE, `slug` UNIQUE, `description`, `parent_id` FK→self (sub-categories)

**products** — `id`, `category_id` FK→categories, `name`, `slug` UNIQUE, `description`, `price` NUMERIC(10,2), `stock_quantity` INT, `is_active`, timestamps

**product_images** — `id`, `product_id` FK→products CASCADE, `url`, `alt_text`, `is_primary`, `display_order`

**orders** — `id`, `user_id` FK→users, `status` ENUM(pending|paid|processing|shipped|delivered|cancelled|refunded), `total_amount`, `shipping_address` JSONB, timestamps

**order_items** — `id`, `order_id` FK→orders, `product_id` FK→products RESTRICT, `product_name` (snapshot), `unit_price` (snapshot), `quantity`, `subtotal`

**payments** — `id`, `order_id` FK→orders UNIQUE, `stripe_payment_intent_id` UNIQUE, `stripe_charge_id`, `amount`, `currency`, `status` ENUM(...), timestamps

> **Key design decisions:**
> - `order_items.product_name` and `unit_price` are intentional snapshots — historical orders must reflect prices at purchase time, not current prices.
> - `orders.shipping_address` is JSONB to avoid over-normalizing address data.
> - `refresh_tokens` stores a hash of the token, never the raw value.

### Critical Indexes
- `products(slug)`, `products(is_active, category_id)` composite
- `orders(user_id, created_at DESC)` for paginated history
- `payments(stripe_payment_intent_id)` for fast webhook lookups
- `refresh_tokens(token_hash)`

---

## API Endpoints (`/api/v1`)

### Auth & Users
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /auth/register | Public | Create customer account |
| POST | /auth/login | Public | Authenticate, return JWT pair |
| POST | /auth/refresh | Public | Exchange refresh token for new access token |
| POST | /auth/logout | Customer | Revoke refresh token |
| GET | /users/me | Customer | Get own profile |
| PATCH | /users/me | Customer | Update own profile |
| GET | /users | Admin | List all users |
| PATCH | /users/{id} | Admin | Update user (role, active state) |

### Products & Categories
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | /products | Public | List active products (filter, paginate) |
| GET | /products/{id} | Public | Single product with images |
| POST | /products | Admin | Create product |
| PATCH | /products/{id} | Admin | Update product |
| DELETE | /products/{id} | Admin | Soft-delete (is_active=false) |
| PATCH | /products/{id}/stock | Admin | Adjust stock |
| POST/DELETE | /products/{id}/images | Admin | Add/remove image URLs |
| GET/POST/PATCH/DELETE | /categories | Admin | CRUD for categories |

### Cart (Redis-only)
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | /cart | Customer | Get cart with computed totals |
| POST | /cart/items | Customer | Add item (or increment) |
| PUT | /cart/items/{product_id} | Customer | Set exact quantity |
| DELETE | /cart/items/{product_id} | Customer | Remove item |
| DELETE | /cart | Customer | Clear cart |

### Orders
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /orders | Customer | Checkout: cart → order |
| GET | /orders | Customer | Own order history |
| GET | /orders/{id} | Customer | Own order detail |
| GET | /orders/admin | Admin | All orders, filterable |
| PATCH | /orders/{id}/status | Admin | Update status |
| POST | /orders/{id}/cancel | Customer | Cancel (pending only) |

### Payments
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /payments/intent | Customer | Create Stripe PaymentIntent |
| GET | /payments/{order_id} | Customer | Payment status |
| POST | /webhooks/stripe | Stripe signature | Handle Stripe events |

---

## Redis Key Convention

| Key Pattern | Type | TTL | Purpose |
|---|---|---|---|
| `cart:{user_id}` | Hash | 30 days | Cart (field=product_id, value=JSON qty+timestamp) |
| `blacklist:token:{jti}` | String | Token remaining lifetime | Logout / revocation |
| `cache:products:list:{params_hash}` | String | 5 min | Product list cache |
| `cache:product:{product_id}` | String | 10 min | Single product cache |
| `session:{user_id}` | Set | 30 days | All active refresh token JTIs |

> Cart stores only IDs + quantities. Prices are always fetched from Postgres at read time — so price changes are reflected instantly without a cart update.

---

## Implementation Phases

### Phase 1 — Scaffold + Infrastructure
`docker-compose.yml`, `Dockerfile`, `pyproject.toml` (uv), `core/config.py`, `core/database.py`, `core/redis_client.py`, `main.py` with lifespan + `/healthz`, `alembic/env.py`.
**Done when:** `docker compose up` starts all 3 containers, `/healthz` returns 200.

### Phase 2 — Auth Module
`users/models.py` + first Alembic migration, `core/security.py` (JWT + bcrypt), `users/service.py`, `users/router.py`, `dependencies.py` (`get_current_user`, `require_admin`), `tests/test_auth.py`.
**Done when:** register → login → use access token → logout → token rejected.

### Phase 3 — Product Catalog
`products/models.py` + migration, full CRUD service + router, Redis caching for list/detail, `tests/test_products.py`.
**Done when:** admin can CRUD, public can browse, cache invalidates on write.

### Phase 4 — Shopping Cart
`cart/schemas.py`, `cart/service.py` (Redis Hash ops), `cart/router.py`, `tests/test_cart.py`.
**Done when:** cart persists across login sessions, totals computed from live Postgres prices.

### Phase 5 — Orders & Checkout
`orders/models.py` + migration, `orders/service.py` with atomic checkout transaction (`SELECT ... FOR UPDATE` on stock), `tests/test_orders.py`.
**Done when:** checkout decrements stock atomically, clears cart, creates order; concurrent requests can't oversell.

### Phase 6 — Payments (Stripe)
`payments/models.py` + migration, `payments/service.py` (PaymentIntent + webhook handler), `payments/router.py` (raw body for signature verification), Stripe CLI for local webhook testing.
**Done when:** full flow register→cart→checkout→pay→webhook→order status=paid.

### Phase 7 — Hardening
Rate limiting (`slowapi`) on auth endpoints, structured JSON request logging, `Makefile`, `scripts/smoke_test.sh`, final README with curl examples.

---

## Verification Strategy

1. **pytest (async)** — function-scoped transactions rolled back after each test; no manual cleanup needed. `conftest.py` provides `db`, `client`, `admin_token`, `customer_token` fixtures. Coverage target: 80%+ on all service layers.
2. **Integration tests** — full HTTP request cycles via httpx through all modules.
3. **Stripe webhook** — Stripe CLI (`stripe listen --forward-to localhost:8000/api/v1/webhooks/stripe`) exercises the real SDK in test mode; no mocking needed.
4. **Smoke test script** — `scripts/smoke_test.sh` walks the full happy path end-to-end with curl.
5. **OpenAPI docs** — review `/docs` after each phase for correctness.

---

## Critical Files

- `app/core/config.py` — foundation; env var mistakes break everything
- `app/core/database.py` — wrong async session scoping causes connection leaks
- `app/orders/service.py` — most complex logic: atomic checkout with stock lock
- `app/payments/router.py` — raw body must be read before Pydantic parses; easy to break Stripe signature silently
- `alembic/env.py` — must use async engine's synchronous proxy wrapper
