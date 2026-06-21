# Authentication in MPS — Complete Reference

This document explains every layer of authentication used in the Milk Products Store (MPS) project: how passwords are stored, how tokens are created and verified, how the frontend gates access, and how every HTTP request is authenticated. Reading this end-to-end gives you a full mental model of the auth system.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Two Auth Domains](#2-two-auth-domains)
3. [Password Security](#3-password-security)
4. [Token Mechanism](#4-token-mechanism)
5. [Backend Validation — Schemas](#5-backend-validation--schemas)
6. [Register Flow](#6-register-flow)
7. [Login Flow](#7-login-flow)
8. [Authenticated Request Flow](#8-authenticated-request-flow)
9. [Frontend Auth Gate](#9-frontend-auth-gate)
10. [HTTP Interceptor](#10-http-interceptor)
11. [Route Protection Decorator](#11-route-protection-decorator)
12. [Public vs Protected Routes](#12-public-vs-protected-routes)
13. [Token Lifecycle](#13-token-lifecycle)
14. [Key Design Decisions](#14-key-design-decisions)

---

## 1. Overview

MPS uses **stateless token-based authentication** — no sessions, no cookies, no server-side token storage. Every authenticated request carries a self-contained signed token in the `Authorization` header. The server verifies the token's signature and expiry without hitting the database for the token itself (only to load the user after the ID is extracted).

**Stack used:**

| Layer | Library | Purpose |
|-------|---------|---------|
| Password hashing | `werkzeug.security` (ships with Flask) | bcrypt-based one-way hash |
| Token signing | `itsdangerous` (ships with Flask) | HMAC-SHA1 signed tokens with TTL |
| Input validation | `marshmallow` | Schema-level regex checks before any business logic |
| Frontend validation | Angular `ngModel` validators | Per-field regex before any HTTP call |
| Frontend interceptor | Angular `HttpInterceptorFn` | Automatically attaches token to every outgoing request |

No external JWT library is needed — `itsdangerous.URLSafeTimedSerializer` does the same job (sign a payload, verify signature, enforce expiry) and is already a Flask dependency.

---

## 2. Two Auth Domains

There are two completely separate auth systems that share the same underlying mechanism but are deliberately isolated from each other.

```mermaid
graph TB
    subgraph FE["Frontend"]
        AA["admin-app\n────────────\nToken key: mps_admin_token\n(localStorage)"]
        CA["customer-app\n────────────\nToken key: mps_customer_token\n(localStorage)"]
    end

    subgraph BE["MPS Backend (Flask)"]
        subgraph AD["Admin Auth Domain"]
            A1["Table: admin_users"]
            A2["Salt: mps-admin-auth"]
            A3["Service: AdminAuthService"]
            A4["Decorator: @auth_required"]
            A5["Protects: /api/admin/* (except /auth/)"]
        end
        subgraph CD["Customer Auth Domain"]
            C1["Table: customers"]
            C2["Salt: mps-customer-auth"]
            C3["Service: CustomerAuthService"]
            C4["Decorator: @customer_auth_required"]
            C5["Protects: cart / orders / profile"]
        end
    end

    AA <-->|"Bearer token"| AD
    CA <-->|"Bearer token"| CD
    AD -.-|"same SECRET_KEY · different salt\ncross-use cryptographically prevented"| CD
```

The **salt** is the critical isolation point. A token signed with `mps-admin-auth` salt cannot be verified by the customer auth service (which uses `mps-customer-auth` salt), and vice versa. Even if the same `SECRET_KEY` is used, cross-domain token use is cryptographically prevented.

---

## 3. Password Security

**File:** `backend/app/services/admin_auth_service.py` and `customer_auth_service.py`

```python
from werkzeug.security import check_password_hash, generate_password_hash

# On registration — store a hash, never the raw password
password_hash=generate_password_hash(data["password"])

# On login — compare against the stored hash
check_password_hash(user.password_hash, data["password"])
```

`generate_password_hash` uses **Werkzeug's default hashing method** — `scrypt` in newer versions (bcrypt in older). The output is a string like:

```
scrypt:32768:8:1$salt$hash
```

It embeds the algorithm, parameters, and salt in the stored string so future verification always knows how to re-hash the candidate password. The plain-text password is **never stored or logged** anywhere.

The `password_hash` column is defined in the model:

```python
# backend/app/models/entities.py

class AdminUser(TimestampMixin, db.Model):
    ...
    password_hash = db.Column(db.String(256), nullable=False, server_default="")

class Customer(TimestampMixin, db.Model):
    ...
    password_hash = db.Column(db.String(256), nullable=False, server_default="")
```

---

## 4. Token Mechanism

**File:** `backend/app/services/admin_auth_service.py` (same pattern in `customer_auth_service.py`)

```python
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

_SALT    = "mps-admin-auth"   # customer uses "mps-customer-auth"
_TOKEN_TTL = 86400            # 24 hours

# Create a token
def _make_token(user_id: int) -> str:
    s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return s.dumps(user_id, salt=_SALT)

# Verify a token
def verify_token(token: str):
    s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        user_id = s.loads(token, salt=_SALT, max_age=_TOKEN_TTL)
    except (BadSignature, SignatureExpired):
        return None
    return db.session.get(AdminUser, user_id)
```

### What `URLSafeTimedSerializer` actually produces

`s.dumps(42, salt="mps-admin-auth")` produces a token that looks like:

```
MQ.ajhGpw.Qd-a6XzUdnuK5stT1ocS3...
```

It is three dot-separated parts, base64url-encoded. `s.loads()` verifies all three before returning the `user_id`:

```mermaid
flowchart LR
    subgraph TOKEN["Token  (3 dot-separated base64url parts)"]
        direction TB
        P["① payload\nuser_id"]
        TS["② timestamp\nepoch seconds"]
        SIG["③ HMAC-SHA1\nSECRET_KEY + salt"]
    end

    TOKEN --> V1{"HMAC\nvalid?"}
    V1 -->|No| E1["raise BadSignature\n→ return None"]
    V1 -->|Yes| V2{"age\n≤ 24 h?"}
    V2 -->|No| E2["raise SignatureExpired\n→ return None"]
    V2 -->|Yes| OK["return user_id\n→ db.session.get(User, id)"]
```

The `SECRET_KEY` is configured in:

```python
# backend/app/config.py
_SECRET_KEY = os.getenv("SECRET_KEY", "dev-mps-secret-change-in-production")

class Config:
    SECRET_KEY = _SECRET_KEY
```

> **Production note:** Set `SECRET_KEY` to a long random value in your `.env`. Rotating it invalidates all existing tokens.

---

## 5. Backend Validation — Schemas

**File:** `backend/app/schemas/schemas.py`

Input is validated by Marshmallow before it reaches the service layer. Auth schemas apply regex rules using the `@validates` decorator:

```python
import re
from marshmallow import Schema, ValidationError, fields, validates

_NAME_RE  = re.compile(r"^[a-zA-Z\s]{2,80}$")
_PHONE_RE = re.compile(r"^[6-9]\d{9}$")

def _check_password(value):
    if len(value) < 8:
        raise ValidationError("Password must be at least 8 characters.")
    if not re.search(r"\d", value):
        raise ValidationError("Password must contain at least one number.")


class AdminRegisterSchema(Schema):
    name     = fields.Str(required=True)
    email    = fields.Email(required=True)       # built-in email format check
    password = fields.Str(required=True, load_only=True)

    @validates("name")
    def validate_name(self, value):
        if not _NAME_RE.match(value.strip()):
            raise ValidationError("Name must be 2–80 letters and spaces only.")

    @validates("password")
    def validate_password(self, value):
        _check_password(value)


class CustomerRegisterSchema(Schema):
    name     = fields.Str(required=True)
    email    = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)
    phone    = fields.Str(allow_none=True, load_default=None)

    @validates("name")
    def validate_name(self, value):     # same as admin
        ...

    @validates("password")
    def validate_password(self, value): # same as admin
        ...

    @validates("phone")
    def validate_phone(self, value):
        if value and not _PHONE_RE.match(value):
            raise ValidationError("Enter a valid 10-digit mobile number starting with 6–9.")
```

If any field fails, Flask's `ValidationError` handler (registered in `app/__init__.py`) returns a 422 with field-level errors before the service is ever called.

---

## 6. Register Flow

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant NG as Angular Form
    participant BE as Flask Backend
    participant DB as Database

    U->>NG: fill name / email / password
    NG->>NG: validate fields client-side<br/>name regex · email format · password complexity

    alt validation fails
        NG-->>U: inline field errors (no request sent)
    else all fields valid
        NG->>BE: POST /api/admin/auth/register<br/>{ name, email, password }

        BE->>BE: AdminRegisterSchema.load()<br/>server-side: email · name regex · password rules

        alt schema invalid
            BE-->>NG: 422 field-level errors
            NG-->>U: show errors
        else schema valid
            BE->>DB: SELECT WHERE email = ?
            DB-->>BE: row or None

            alt email already registered
                BE-->>NG: 409 Conflict
                NG-->>U: "Email already registered."
            else new user
                BE->>BE: generate_password_hash(password)
                BE->>DB: INSERT admin_users (name, email, hash)
                DB-->>BE: new row
                BE-->>NG: 201 { id, name, email, role }
                NG-->>U: "Registered. Please sign in."<br/>switch authView → login
            end
        end
    end
```

> **Customer difference:** `CustomerAuthService.register()` also runs `db.session.add(Cart(...))` in the same transaction — every new customer gets an empty cart atomically.

---

## 7. Login Flow

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant NG as Angular Form
    participant BE as Flask Backend
    participant DB as Database
    participant LS as localStorage

    U->>NG: fill email / password
    NG->>NG: required check (no API yet)
    NG->>BE: POST /api/admin/auth/login<br/>{ email, password }

    BE->>BE: AdminLoginSchema.load()<br/>email format only<br/>(no password complexity — avoids blocking old accounts)
    BE->>DB: SELECT WHERE email = ?
    DB-->>BE: user row or None

    BE->>BE: check_password_hash(user.password_hash, password)

    alt user not found OR wrong password
        BE-->>NG: 422 "Invalid email or password."
        Note over BE,NG: Same message for both cases — prevents user enumeration
        NG-->>U: show error
    else credentials valid
        BE->>BE: URLSafeTimedSerializer.dumps(user.id, salt="mps-admin-auth")
        BE-->>NG: 200 { token, admin: { id, name, email } }
        NG->>LS: setItem('mps_admin_token', token)
        NG->>LS: setItem('mps_admin_name', name)
        NG-->>U: isAuthenticated = true → dashboard loads
    end
```

---

## 8. Authenticated Request Flow

Once logged in, every subsequent API call to a protected route follows this path:

```mermaid
sequenceDiagram
    participant C as Angular Component
    participant I as HTTP Interceptor
    participant LS as localStorage
    participant BE as Flask Backend
    participant DB as Database

    C->>I: http.get('/api/admin/products')
    I->>LS: getItem('mps_admin_token')
    LS-->>I: token string

    I->>I: req.clone({ Authorization: "Bearer <token>" })
    I->>BE: GET /api/admin/products<br/>Authorization: Bearer <token>

    BE->>BE: @auth_required decorator<br/>strip "Bearer " prefix from header

    BE->>BE: URLSafeTimedSerializer.loads(token,<br/>  salt="mps-admin-auth", max_age=86400)

    alt BadSignature (tampered)
        BE-->>C: 401 Authentication required
    else SignatureExpired (> 24 h)
        BE-->>C: 401 Authentication required
    else token valid
        BE->>DB: db.session.get(AdminUser, user_id)
        DB-->>BE: AdminUser row
        BE->>BE: call original route handler
        BE-->>C: 200 response data
    end
```

---

## 9. Frontend Auth Gate

Both Angular apps show a **login/register page** when `isAuthenticated === false`. The entire dashboard is wrapped in `<ng-container *ngIf="isAuthenticated">` so it is never rendered (and no API calls are made) until auth succeeds.

```typescript
// admin-app/src/app/app.component.ts

ngOnInit() {
  const token = localStorage.getItem('mps_admin_token');
  const name  = localStorage.getItem('mps_admin_name');
  if (token) {
    this.isAuthenticated = true;
    this.adminName = name ?? 'Admin';
    this.refreshAll();   // ← only called after token confirmed present
  }
}
```

```html
<!-- admin-app/src/app/app.component.html -->

<!-- shown when NOT authenticated -->
<div *ngIf="!isAuthenticated" class="auth-page">
  <div class="auth-card">
    ...login/register form...
  </div>
</div>

<!-- shown only when authenticated -->
<ng-container *ngIf="isAuthenticated">
  ...full dashboard...
</ng-container>
```

### Per-field Validation with `authSubmitted` Flag

The forms use Angular template-driven validators. A key problem with template forms is that `touched` is only `true` after the user blurs a field — so clicking Submit on an empty form shows nothing. The `authSubmitted` flag fixes this:

```typescript
// component
authSubmitted = false;

submitAuth() {
  this.authSubmitted = true;   // ← flip before validation
  const err = this.validateAuth();
  if (err) { this.authError = err; return; }
  // ... API call
}

toggleAuthView() {
  this.authView = ...;
  this.authSubmitted = false;  // ← reset when switching login/register
}
```

```html
<!-- template — errors show on blur OR on submit attempt -->
<input
  type="email"
  name="email"
  [(ngModel)]="authForm.email"
  #emailField="ngModel"
  required
  email
  [class.is-invalid]="emailField.invalid && (emailField.touched || authSubmitted)"
  [class.is-valid]="emailField.valid   && (emailField.touched || authSubmitted)" />

<div class="field-error"
     *ngIf="emailField.invalid && (emailField.touched || authSubmitted)">
  <span *ngIf="emailField.errors?.['required']">Email is required.</span>
  <span *ngIf="emailField.errors?.['email']">Enter a valid email address.</span>
</div>
```

Validation rules per field:

| Field | Validator | Rule |
|-------|-----------|------|
| Name | `pattern` | `/^[a-zA-Z\s]{2,80}$/` |
| Email | Angular `email` | RFC-compliant email format |
| Password (register) | `minlength` + `pattern` | ≥ 8 chars · at least one digit |
| Password (login) | `required` only | No complexity — avoids blocking existing users |
| Phone (customer, optional) | `pattern` | `/^[6-9][0-9]{9}$/` (Indian mobile) |

---

## 10. HTTP Interceptor

**File:** `admin-app/src/main.ts` and `customer-app/src/main.ts`

Angular's functional interceptor API (Angular 15+) is used. It runs on every `HttpClient` request before it leaves the browser.

### Admin interceptor

```typescript
const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = localStorage.getItem('mps_admin_token');
  if (token && req.url.includes('/api/admin') && !req.url.includes('/auth/')) {
    req = req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  }
  return next(req);
};

bootstrapApplication(AppComponent, {
  providers: [provideHttpClient(withInterceptors([authInterceptor]))]
});
```

Conditions before attaching the token:
- Token exists in localStorage
- URL is an `/api/admin` route (not a public endpoint)
- URL does NOT contain `/auth/` (register/login don't need a token)

### Customer interceptor

```typescript
const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = localStorage.getItem('mps_customer_token');
  const isProtected = !req.url.includes('/auth/') &&
    !req.url.match(/\/api\/(products|categories)/);
  if (token && isProtected) {
    req = req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  }
  return next(req);
};
```

Customer's condition is slightly different: products and categories are public, so the token is NOT attached to those requests even when the user is logged in — those routes have no `@customer_auth_required` on the backend.

---

## 11. Route Protection Decorator

**File:** `backend/app/routes/admin.py`

```python
from functools import wraps
from flask import jsonify, request
from app.services.admin_auth_service import AdminAuthService

def auth_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
        if not token or not AdminAuthService.verify_token(token):
            return jsonify({"success": False, "message": "Authentication required."}), 401
        return f(*args, **kwargs)
    return decorated
```

Applied to every route that needs protection:

```python
@bp.post("/products")
@auth_required               # ← applied here
def create_product():
    ...
```

The equivalent in `customer.py` is `@customer_auth_required`, which calls `CustomerAuthService.verify_token()` with the customer salt.

---

## 12. Public vs Protected Routes

### Admin routes (`/api/admin/*`)

| Method | Route | Auth required |
|--------|-------|:---:|
| POST | `/api/admin/auth/register` | No |
| POST | `/api/admin/auth/login` | No |
| GET/POST/PUT/DELETE | `/api/admin/products/*` | **Yes** |
| GET/POST/PUT/DELETE | `/api/admin/categories/*` | **Yes** |
| GET/PUT | `/api/admin/orders/*` | **Yes** |
| GET | `/api/admin/dashboard/stats` | **Yes** |
| GET | `/api/admin/inventory/low-stock` | **Yes** |

### Customer routes (`/api/*`)

| Method | Route | Auth required |
|--------|-------|:---:|
| POST | `/api/auth/register` | No |
| POST | `/api/auth/login` | No |
| GET | `/api/products` | No |
| GET | `/api/products/:id` | No |
| GET | `/api/categories` | No |
| POST/GET/PUT/DELETE | `/api/cart/*` | **Yes** |
| POST/GET | `/api/orders/*` | **Yes** |
| GET/PUT | `/api/customers/*` | **Yes** |

Products and categories are intentionally public — a customer can browse the store without logging in, but cannot add to cart or place an order.

---

## 13. Token Lifecycle

```mermaid
flowchart TD
    A([Register or Login]) --> B["URLSafeTimedSerializer.dumps
SECRET_KEY + salt"]
    B --> C["Token created
base64 payload · timestamp · HMAC"]
    C --> LS[("localStorage
mps_admin_token
or mps_customer_token")]

    LS --> INT["HTTP Interceptor
clones request
Adds Authorization: Bearer header"]
    INT --> VER{"Backend
verify_token"}

    VER -->|"HMAC valid · age ≤ 24 h"| OK["Load user from DB
Route handler runs"]
    VER -->|"BadSignature
(tampered)"| E1[401 Unauthorized]
    VER -->|"SignatureExpired
(> 24 h)"| E2[401 Unauthorized]

    E1 --> LP([User sees login page])
    E2 --> LP

    LS --> LO([Logout triggered])
    LO --> RM["localStorage.removeItem
token + name / profile
isAuthenticated = false"]
    RM --> LP

    OK --> R([200 — response returned])
```

Tokens are **not stored on the server**. There is no revocation list. If a token needs to be invalidated before 24 hours (e.g. forced logout), change `SECRET_KEY` in `.env` — this invalidates all tokens for all users. For per-user revocation, a DB-stored token table would be needed (out of scope for this project).

---

## 14. Key Design Decisions

**Stateless tokens over sessions**
No server memory or DB table needed to track sessions. Each request is self-contained. Scales horizontally without shared session storage.

**`itsdangerous` over a JWT library**
`itsdangerous` ships with Flask — no extra dependency. `URLSafeTimedSerializer` provides signed tokens with expiry, which is all that is needed. JWT would add algorithm choice complexity (`RS256` vs `HS256`, key rotation, etc.) without benefit for a single-server app.

**Salt isolation between admin and customer**
Even though both use the same `SECRET_KEY`, the different `salt` values (`mps-admin-auth` vs `mps-customer-auth`) mean an admin token can never be used to authenticate as a customer, and vice versa. This is cryptographic domain separation at zero extra cost.

**Same error message for "user not found" and "wrong password"**
```python
# admin_auth_service.py
user = AdminUser.query.filter_by(email=data["email"]).first()
if not user or not check_password_hash(user.password_hash, data["password"]):
    raise ValidationAppError("Invalid email or password.")
```
Both failure cases return the same message. This prevents **user enumeration** — an attacker cannot tell whether an email exists in the system.

**Password complexity validated both client-side and server-side**
Client (Angular) runs regex before the request is sent — fast feedback with no round-trip.
Server (Marshmallow `@validates`) re-runs the same rules — defence in depth; the API cannot be bypassed by bypassing the UI.

**`password` field is `load_only=True` in all schemas**
```python
password = fields.Str(required=True, load_only=True)
```
This ensures the password is never serialized back in any response, even by accident.

**Public product browsing, gated cart/checkout**
Products and categories have no auth requirement, so a user can browse the store without an account. Auth is only enforced at the point of intent to purchase (add to cart). This is standard e-commerce UX.
