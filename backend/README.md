# MPS Backend

Flask backend for MPS - Milk Products Store. The backend is organized around routes, Marshmallow schemas, services, repositories, SQLAlchemy models, and shared response/error helpers.

## Architecture

```text
app/
  config.py        Environment-based settings
  extensions.py    SQLAlchemy, migrations, CORS
  models/          Database tables and enums
  routes/          Flask blueprints
  schemas/         Request validation and response serialization
  services/        Business rules
  repositories/    Reusable DB access base
  utils/           Response helpers
```

## Environment

```bash
cp .env.example .env
```

Required:

```text
DATABASE_URL=postgresql://username:password@host/dbname?sslmode=require
CUSTOMER_FRONTEND_URL=http://localhost:7001
ADMIN_FRONTEND_URL=http://localhost:7002
```

## Run

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
flask --app run.py run --port 7000
```

## Migrations

```bash
flask --app run.py db init
flask --app run.py db migrate -m "initial schema"
flask --app run.py db upgrade
```

## Seed Data

```bash
python seed.py
```

## Tests

```bash
pytest
```

## API List

- `GET /api/products`
- `GET /api/products/<id>`
- `GET /api/categories`
- `POST /api/customers`
- `GET /api/customers/<id>`
- `PUT /api/customers/<id>`
- `POST /api/cart/items`
- `GET /api/cart/<customer_id>`
- `PUT /api/cart/items/<id>`
- `DELETE /api/cart/items/<id>`
- `POST /api/orders`
- `GET /api/orders/customer/<customer_id>`
- `GET /api/orders/<id>`
- `POST /api/admin/products`
- `GET /api/admin/products`
- `GET /api/admin/products/<id>`
- `PUT /api/admin/products/<id>`
- `DELETE /api/admin/products/<id>`
- `POST /api/admin/categories`
- `GET /api/admin/categories`
- `PUT /api/admin/categories/<id>`
- `DELETE /api/admin/categories/<id>`
- `GET /api/admin/orders`
- `GET /api/admin/orders/<id>`
- `PUT /api/admin/orders/<id>/status`
- `GET /api/admin/dashboard/stats`
- `GET /api/admin/inventory/low-stock`

## Response Format

Success:

```json
{"success": true, "message": "OK", "data": {}, "meta": {}}
```

Error:

```json
{"success": false, "message": "Validation failed.", "errors": {}}
```

## Schema

The database includes categories, products, customers, carts, cart items, orders, order items, and placeholder admin users. Orders snapshot product name and unit price so historical order totals remain stable after catalog edits.
