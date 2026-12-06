# Modular E-Commerce Order Processing Engine

FastAPI backend for an e-commerce platform. The project demonstrates classic design patterns and is being extended toward a multi-customer application.

## Current API foundation

- Customer registration and login with Argon2 password hashing and JWT access tokens
- Customer-specific carts persisted through SQLAlchemy
- SQLite for local development; PostgreSQL via `DATABASE_URL` for deployment
- Cart ownership enforced by the authenticated user
- API documentation at `/docs`

## Run locally

Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Set a unique secret before starting the application:

Windows PowerShell:
```powershell
$env:JWT_SECRET = "replace-with-a-long-random-secret"
uvicorn main:app --reload
```

macOS/Linux:
```bash
export JWT_SECRET="replace-with-a-long-random-secret"
uvicorn main:app --reload
```

The local SQLite database is created as `ecommerce.db`. For PostgreSQL, set `DATABASE_URL` to a SQLAlchemy PostgreSQL URL and install a matching PostgreSQL driver (for example, `psycopg[binary]`).

## API quick start

1. `POST /api/auth/register` — create a customer account.
2. `POST /api/auth/login` — receive a bearer token.
3. Send `Authorization: Bearer <token>` to `GET /api/auth/me` and cart endpoints.
4. `POST /api/cart/items` — add an item to your own cart.
5. `GET /api/cart` — view your cart.
6. `DELETE /api/cart/items/{item_id}` — remove an item from your cart.

Example registration:
```json
{"email":"customer@example.com","full_name":"Demo Customer","password":"a-long-unique-password"}
```

Example add-to-cart request:
```json
{"product_name":"Keyboard","unit_price":2500,"quantity":1,"gift_wrap":false,"express_shipping":true}
```

Prices in API requests are INR rupees; stored monetary values are integer paise to avoid floating-point storage errors. Gift wrap adds ₹50 and express shipping adds ₹120, matching the original demo rules.

## Tests

```bash
pytest -q
```

## Important production notes

- Set `JWT_SECRET` using a secrets manager; never commit it.
- The default SQLite database is for development. Use PostgreSQL and Alembic migrations for production.
- Admin accounts must be provisioned securely; public registration always creates a customer.
- Payment processing, stock reservation, purchase-limit enforcement, tenant isolation, rate limiting, and production deployment are not implemented yet.
- Do not treat this version as production-ready until those controls and integration tests are complete.
