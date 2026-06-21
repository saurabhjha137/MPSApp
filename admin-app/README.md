# MPS Admin Dashboard

The seller-facing dashboard for **MPS (Milk Products Store)** — a full-stack e-commerce application for a dairy store. The admin app lets the store owner manage the entire catalog, track orders, and monitor inventory from a single interface.

---

## Project Overview

MPS is a three-tier application split across three independent services:

```
┌─────────────────────┐     ┌─────────────────────┐
│   Customer App       │     │    Admin App         │
│   Angular 18         │     │    Angular 18         │
│   localhost:7001     │     │    localhost:7002     │
└──────────┬──────────┘     └──────────┬───────────┘
           │                           │
           └──────────────┬────────────┘
                          ▼
              ┌───────────────────────┐
              │   Flask Backend API   │
              │   localhost:7000      │
              └───────────┬───────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │   NeonDB PostgreSQL   │
              │   (cloud database)    │
              └───────────────────────┘
```

| Service | Tech | Port | Purpose |
|---|---|---|---|
| Backend API | Flask 3, SQLAlchemy, Marshmallow | 7000 | REST API, business logic, DB access |
| Customer App | Angular 18 | 7001 | Browse products, manage cart, place orders |
| Admin App | Angular 18 | 7002 | Manage catalog, orders, and inventory |
| Database | NeonDB PostgreSQL | cloud | Persistent storage for all data |

**Data model at a glance:** Categories → Products → Cart → Orders. A customer browses products, adds items to their cart, and checks out. The admin manages what's in the catalog and fulfills orders by updating their status.

---

## What the Admin App Looks Like

The admin app is a single-page dashboard with a fixed sidebar navigation and a light blue theme. There is no routing — sections are rendered inline based on the active navigation item.

### Layout

```
┌───────────────┬──────────────────────────────────────────┐
│  M MPS Admin  │  Page Title                    Saturday   │
│  Seller Dash  ├──────────────────────────────────────────┤
│               │                                          │
│  Overview     │  Content Area                            │
│  ─ Dashboard  │  (stats cards / tables / modals)         │
│               │                                          │
│  Catalog      │                                          │
│  ─ Products   │                                          │
│  ─ Categories │                                          │
│               │                                          │
│  Commerce     │                                          │
│  ─ Orders     │                                          │
│  ─ Inventory  │                                          │
│               │                                          │
│  Refresh Data │                                          │
└───────────────┴──────────────────────────────────────────┘
```

### Dashboard

The landing section shows four stat cards (Total Products, Total Customers, Total Orders, Total Revenue) followed by a two-column panel: **Recent Orders** (last 5 orders with status badges) and **Low Stock Alerts** (products with stock ≤ 5, highlighted in amber).

### Products

A full data table listing every product with its category, price, discount price, stock count, and availability status. An **Add Product** button opens a modal form with all 10 fields. Clicking **Edit** on any row opens the same modal pre-filled. **Delete** prompts a confirmation dialog before removing the product.

### Categories

A table of all product categories with their active/inactive status. Add and edit via modal form. Deleting a category that has linked products will be rejected by the database (foreign key constraint).

### Orders

A table of all customer orders showing order number, amount, and current status. Each row has an inline status dropdown (PENDING → CONFIRMED → PACKED → OUT\_FOR\_DELIVERY → DELIVERED / CANCELLED) with a **Save** button to push the update to the database.

### Inventory

A filtered view showing only products with low stock. Each row displays the alert level — **Critical** (≤ 5 units) in red or **Low** (6–10 units) in amber — so the seller can prioritise restocking.

### Modals and Notifications

All create/edit forms open as overlay modals with a blurred backdrop. A dismissing toast notification appears in the top-right corner after every successful or failed API call.

---

## How the Admin App Helps

Without the admin app, managing the MPS store would require direct database access or API calls. The admin app eliminates that by providing:

- **Catalog control** — add new dairy products with pricing, unit type, quantity labels, discount offers, and availability toggles. Organise them into categories that also appear in the customer-facing storefront.
- **Live inventory visibility** — the Dashboard and Inventory sections show low-stock alerts immediately, so the seller knows which products need restocking before customers hit an out-of-stock page.
- **Order fulfilment** — as customers place orders through the customer app, they appear here in real time. The seller updates the order status at each fulfilment stage; the customer can track this from their end.
- **Revenue overview** — the Dashboard stat card aggregates total revenue from all delivered orders, giving a quick financial snapshot without needing a separate analytics tool.

---

## Prerequisites

- **Node.js** 18+ and **npm** 9+
- The **MPS Flask backend** running on `http://localhost:7000` (required for all data operations)

---

## Running the Admin App

### 1. Install dependencies

```bash
cd admin-app
npm install
```

### 2. Configure the API URL

Open [src/environments/environment.ts](src/environments/environment.ts). The default points to the local backend:

```ts
export const environment = {
  apiBaseUrl: 'http://localhost:7000/api'
};
```

Change this only if your backend runs on a different host or port.

### 3. Start the dev server

```bash
npm start
```

The app opens at **http://localhost:7002**.

### 4. Build for production

```bash
npm run build
```

Output goes to `dist/admin-app/`. Serve it with any static file host (Nginx, Vercel, etc.) and make sure `apiBaseUrl` in `environment.ts` points to your deployed backend URL before building.

---

## Running the Full Stack Locally

To run all three services together, start each in a separate terminal:

**Terminal 1 — Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then set DATABASE_URL to your NeonDB connection string
flask db upgrade
python seed.py
python run.py
```

**Terminal 2 — Customer App**

```bash
cd customer-app
npm install
npm start                        # runs on http://localhost:7001
```

**Terminal 3 — Admin App**

```bash
cd admin-app
npm install
npm start                        # runs on http://localhost:7002
```

Or use the root helper script to start everything at once:

```bash
./make_run
```

---

## Backend Connection

All API calls go through Angular's `HttpClient` to `http://localhost:7000/api`. The backend has CORS configured to accept requests from both `localhost:7001` and `localhost:7002`.

| Admin Action | HTTP Method | Endpoint |
|---|---|---|
| Load stats | GET | `/admin/dashboard/stats` |
| List products | GET | `/admin/products?per_page=100` |
| Add product | POST | `/admin/products` |
| Edit product | PUT | `/admin/products/:id` |
| Delete product | DELETE | `/admin/products/:id` |
| List categories | GET | `/admin/categories` |
| Add category | POST | `/admin/categories` |
| Edit category | PUT | `/admin/categories/:id` |
| Delete category | DELETE | `/admin/categories/:id` |
| List orders | GET | `/admin/orders` |
| Update order status | PUT | `/admin/orders/:id/status` |
| Low stock items | GET | `/admin/inventory/low-stock` |

---

## Tech Stack

| Layer | Library | Version |
|---|---|---|
| Framework | Angular | 18.0 |
| Language | TypeScript | 5.4 |
| HTTP | `@angular/common/http` | 18.0 |
| Forms | `@angular/forms` (template-driven) | 18.0 |
| Reactivity | RxJS | 7.8 |
| Font | Inter (Google Fonts) | — |
| Styling | Custom CSS with CSS variables | — |

No third-party UI component library is used. All components, modals, tables, and badges are hand-written CSS.

---

## Project Structure

```
admin-app/
├── src/
│   ├── app/
│   │   ├── app.component.ts       # All state, API calls, and business logic
│   │   ├── app.component.html     # Sidebar, sections, modals, toast
│   │   └── app.component.css      # Light blue theme, layout, components
│   ├── environments/
│   │   └── environment.ts         # API base URL config
│   ├── index.html                 # Shell HTML, Google Fonts import
│   ├── main.ts                    # Bootstrap, HttpClient, FormsModule
│   └── styles.css                 # CSS variables, global reset
├── angular.json
├── package.json
└── tsconfig.json
```

The app is intentionally a **single standalone component** — no routing, no lazy loading, no separate service files. All sections (Dashboard, Products, Categories, Orders, Inventory) are toggled by an `activeSection` property. This keeps the code easy to follow while the authentication layer is being designed.
