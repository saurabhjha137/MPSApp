# MPS Customer App

Modern Angular storefront for browsing dairy products, saving a customer profile, managing a cart, and placing cash-on-delivery orders.

## Overview

This app is the customer-facing frontend of the MPS project. It talks to the Flask backend at `http://localhost:7000/api` and is designed to run on `http://localhost:7001`.

The current version includes a UI revamp with a light blue and light orange theme, a cleaner storefront layout, and a more user-friendly shopping flow.

## What Was Updated

- Revamped the customer storefront UI with a softer light blue and light orange visual system
- Reworked the page into a more modern layout with:
  - Hero section
  - Customer profile card
  - Search and category filter area
  - Featured product strip
  - Improved product cards
  - Sidebar cart and orders panels
- Added helper view logic for:
  - Cart item count
  - Cart subtotal
  - Featured products
  - Customer initials
  - Clear filters
  - Category pill selection
  - Safer price formatting
- Fixed Angular runtime bootstrapping by adding `zone.js`
- Kept the build offline-safe by removing external Google Font dependencies

## Main Customer Features

- Product browsing grid
- Search by product name
- Category-based filtering
- Quick product preview
- Customer profile save/update
- Add to cart
- Cart quantity updates and item removal
- Checkout with cash on delivery
- Order history panel

## Tech Notes

- Framework: Angular 18
- Bootstrap style: standalone Angular app
- HTTP layer: Angular `HttpClient`
- Forms: Angular `FormsModule`
- Runtime dependency: `zone.js`

The app entrypoint is:

```ts
customer-app/src/main.ts
```

It bootstraps the standalone root component and imports `zone.js`.

## API Configuration

The customer app uses:

```ts
apiBaseUrl: 'http://localhost:7000/api'
```

This lives in:

```ts
customer-app/src/environments/environment.ts
```

## Project Files You’ll Care About

- `src/app/app.component.html`: main storefront structure
- `src/app/app.component.css`: customer app visual design and layout
- `src/app/app.component.ts`: customer app behavior and API calls
- `src/main.ts`: Angular bootstrap setup
- `src/environments/environment.ts`: backend API URL

## How To Run The Customer App Only

From the `customer-app` folder:

```bash
npm install
npm start
```

The app will run at:

```text
http://localhost:7001
```

Important:

- The backend must already be running on `http://localhost:7000`
- The backend should have seeded data, otherwise the UI loads but product/category lists will be empty

## How To Run It With The Whole Project

From the repo root:

```bash
./make_run
```

This starts:

- Backend on `http://localhost:7000`
- Customer app on `http://localhost:7001`
- Admin app on `http://localhost:7002`

The root launcher also:

- Checks whether required ports are already in use
- Disables the Angular analytics prompt
- Seeds the local backend database automatically before startup

## Build The Customer App

From the `customer-app` folder:

```bash
npm run build
```

Build output goes to:

```text
customer-app/dist/customer-app
```

## Troubleshooting

- Blank page on load:
  - Make sure the app was started after the `zone.js` fix
  - Hard refresh the browser once
- No products showing:
  - Confirm the backend is running on port `7000`
  - Confirm the backend database is seeded
- Port already in use:
  - Stop the existing process using `7000`, `7001`, or `7002`
  - Or run the full stack with custom ports:

```bash
BACKEND_PORT=7010 CUSTOMER_PORT=7011 ADMIN_PORT=7012 ./make_run
```

## Verified State

The customer app has been verified to:

- Build successfully with `npm run build`
- Use the updated modern storefront UI
- Run on port `7001`
- Point to the backend on port `7000`
