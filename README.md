# MPS - Milk Products Store

MPS is a backend-focused full-stack CRUD application for a simple milk and dairy e-commerce store. It includes a Flask API, NeonDB PostgreSQL integration through `.env`, a customer Angular app, and an admin Angular app.

## Architecture

```mermaid
flowchart TD
    Customer[Customer Angular App] --> API[Flask Backend API]
    Admin[Admin Angular App] --> API
    API --> DB[(NeonDB PostgreSQL)]
```

```mermaid
flowchart TD
    A[Browse Products] --> B[Add to Cart]
    B --> C[Checkout]
    C --> D[Create Order]
    D --> E[Reduce Stock]
    E --> F[Order Confirmation]
```

```mermaid
flowchart TD
    A[Admin Dashboard] --> B[Manage Products]
    B --> C[Add Product]
    B --> D[Edit Product]
    B --> E[Delete Product]
    B --> F[Manage Stock]
```

```mermaid
flowchart TD
    A[Angular UI] --> B[Flask Route]
    B --> C[Validation Schema]
    C --> D[Service Layer]
    D --> E[Repository/DB Layer]
    E --> F[(NeonDB)]
    F --> E
    E --> D
    D --> G[JSON Response]
```

## Tech Stack

- Backend: Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-CORS, Marshmallow
- Database: NeonDB PostgreSQL via `DATABASE_URL`
- Backend API: Flask on `http://localhost:7000`
- Customer frontend: Angular on `http://localhost:7001`
- Admin frontend: Angular on `http://localhost:7002`

## Folder Structure

```text
backend/       Flask API, models, routes, services, schemas, seed, tests
customer-app/  Angular customer storefront
admin-app/     Angular seller/admin dashboard
```

## Local Setup

Backend:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `DATABASE_URL` in `backend/.env` to your NeonDB connection string. Do not hardcode it in source.

Database:

```bash
flask --app run.py db init
flask --app run.py db migrate -m "initial schema"
flask --app run.py db upgrade
python seed.py
```

Run backend:

```bash
flask --app run.py run --port 7000
```

Customer app:

```bash
cd customer-app
npm install
npm start
```

Admin app:

```bash
cd admin-app
npm install
npm start
```

Run everything from the repo root:

```bash
./make_run
```

## API Overview

Customer APIs include products, categories, customers, cart, checkout, and order history. Admin APIs include product CRUD, category CRUD, order management, dashboard stats, and low-stock inventory. OpenAPI starter document: `GET http://localhost:7000/api/openapi.json`.

## Future Hosting Notes

Deploy Flask behind a production WSGI server, set CORS origins to the deployed Angular domains, keep NeonDB SSL enabled, run migrations in CI/CD, and move static media to object storage or a CDN.

## What Was Built

The project includes the requested data model, CRUD endpoints, cart/order flow with stock reduction, seed dairy catalog, tests for order flow, responsive Angular customer/admin UIs, and complete local setup documentation.
