# Momo Codebase Guide

This document explains the entire `Momo` Django codebase: what each file does, how requests flow through the system, what data is stored, and where to make changes. It includes diagrams (Mermaid) and tables.

## 1. What This Project Is

Momo is a small Django application for a dumpling-only restaurant demo. It has:

- A server-rendered web UI (Django templates)
- A session-backed cart
- A dummy checkout flow that creates `Order` and `PaymentAttempt` records
- A reservations form
- A newsletter signup endpoint (footer form)
- Django Admin for viewing/managing everything
- A JSON REST API built with Django REST Framework (DRF), including DRF's browsable API UI

## 2. Repository Layout

The important parts live under `project/` (Django project root). At repo root there is also a `.venv/` used in your local environment; there is *another* virtual environment at `project/.venv/`. Prefer having a single venv to avoid importing packages from the "wrong" environment.

### 2.1 Key Paths

| Path | Type | Purpose |
|---|---|---|
| `README.md` | Doc | Quick start, routes, high-level overview |
| `docs/CODEBASE.md` | Doc | This file |
| `project/manage.py` | Entry point | Django management commands (`runserver`, `migrate`, etc.) |
| `project/requirements.txt` | Dependencies | Pinned runtime dependencies |
| `project/db.sqlite3` | DB | Default SQLite database |
| `project/project/settings.py` | Django config | Apps, middleware, templates, DB, DRF config |
| `project/project/urls.py` | Router | Root URLconf: includes `app.urls`, admin, DRF auth |
| `project/app/` | Django app | Models, views, templates, cart logic, DRF API, migrations |

## 3. Runtime Architecture (High Level)

### 3.1 System Context

```mermaid
flowchart LR
  B[Browser] -->|HTTP| D[Django app]
  D -->|ORM| DB[(SQLite db.sqlite3)]
  D -->|session cookie| B
```

Key ideas:

- The "web UI" endpoints return HTML templates.
- The "API" endpoints return JSON via DRF (and render an HTML browsable UI if you open them in a browser).
- Cart state lives in the server-side session, keyed by a cookie stored in the browser.
- Orders, reservations, newsletter subscribers, etc. are stored in SQLite via Django ORM.

### 3.2 Django Components Used

| Component | Used For | Where |
|---|---|---|
| URL routing | Map paths to view functions | `project/project/urls.py`, `project/app/urls.py` |
| Models | Persist menu items, orders, reservations, etc. | `project/app/models.py` |
| Forms | Server-side validation and HTML form fields | `project/app/forms.py` |
| Templates | HTML pages and partials | `project/app/templates/` |
| Sessions | Cart persistence | `project/app/cart.py`, `django.contrib.sessions` |
| Messages | Flash notifications (toasts) | `project/app/views.py`, `base.html` |
| Admin | Manage data | `project/app/admin.py` |
| DRF | JSON API + browsable API UI | `project/app/api.py` |
| Migrations | Schema + seed data | `project/app/migrations/` |

## 4. URL Routing

### 4.1 Router Graph

```mermaid
flowchart TD
  U[Incoming request] --> P[project/project/urls.py]
  P -->|"" include| A[project/app/urls.py]
  P -->|/admin/| Admin[Django admin site]
  P -->|/api-auth/| Auth[DRF login/logout]
  A --> Web[Web views: app/views.py]
  A --> Api[API views: app/api.py]
```

### 4.2 Web UI Routes (HTML)

Defined in `project/app/urls.py`, implemented in `project/app/views.py`.

| Name | Method | Path | View | Notes |
|---|---:|---|---|---|
| `home` | GET | `/` | `home` | Featured menu items |
| `menu` | GET | `/menu/` | `menu` | Shows active `MenuItem`s |
| `cart` | GET | `/cart/` | `cart` | Renders cart lines from session |
| `cart_add` | POST | `/cart/add/<item_id>/` | `cart_add` | Adds qty to session cart |
| `cart_decrease` | POST | `/cart/decrease/<item_id>/` | `cart_decrease` | Decrements by 1 |
| `cart_remove` | POST | `/cart/remove/<item_id>/` | `cart_remove` | Removes item from cart |
| `cart_clear` | POST | `/cart/clear/` | `cart_clear` | Empties cart |
| `checkout` | GET/POST | `/checkout/` | `checkout` | Dummy payment -> creates order |
| `order_confirmation` | GET | `/order/<order_id>/` | `order_confirmation` | Shows order receipt |
| `reservations` | GET/POST | `/reservations/` | `reservations` | Saves `Reservation` |
| `about` | GET | `/about/` | `about` | Static content |
| `newsletter_subscribe` | POST | `/newsletter/subscribe/` | `newsletter_subscribe` | Upsert `NewsletterSubscriber` |

### 4.3 API Routes (JSON / DRF)

Defined in `project/app/urls.py`, implemented in `project/app/api.py`.

The same patterns exist for cart and checkout, but they return JSON and can be explored via DRF's browsable UI.

| Method | Path | Function | Summary |
|---:|---|---|---|
| GET | `/api/menu/` | `api_menu_list` | List active menu items |
| GET | `/api/menu/<item_id>/` | `api_menu_detail` | One menu item |
| POST | `/api/reservations/` | `api_reservation_create` | Create reservation |
| GET | `/api/cart/` | `api_cart` | Current cart (session) |
| POST | `/api/cart/add/<item_id>/` | `api_cart_add` | Add to cart |
| POST | `/api/cart/remove/<item_id>/` | `api_cart_remove` | Remove from cart |
| POST | `/api/cart/clear/` | `api_cart_clear` | Empty cart |
| POST | `/api/checkout/` | `api_checkout` | Create order + payment attempt |
| GET | `/api/orders/<order_id>/` | `api_order_detail` | Order detail |
| POST | `/api/newsletter/subscribe/` | `api_newsletter_subscribe` | Subscribe email |

## 5. Data Model (Database)

All models are in `project/app/models.py`.

### 5.1 Entity Relationship Diagram (ERD)

```mermaid
erDiagram
  MenuItem {
    bigint id PK
    string name
    text description
    string image_url
    int price_cents
    string currency
    string source_dataset
    string source_dish_name
    text source_ingredients
    bool is_active
    datetime created_at
    datetime updated_at
  }

  Reservation {
    bigint id PK
    string full_name
    string email_address
    string phone_number
    int number_of_guests
    date date
    time preferred_time
    text special_request
    datetime created_at
    datetime updated_at
  }

  NewsletterSubscriber {
    bigint id PK
    string email_address "unique"
    bool is_active
    datetime created_at
  }

  Order {
    bigint id PK
    string status
    string currency
    int subtotal_cents
    int total_cents
    string customer_name
    string customer_email
    datetime created_at
  }

  OrderItem {
    bigint id PK
    string name
    int unit_price_cents
    int quantity
    int line_total_cents
    bigint order_id FK
    bigint menu_item_id FK "nullable"
  }

  PaymentAttempt {
    bigint id PK
    string provider
    string status
    int amount_cents
    string currency
    string card_last4
    datetime created_at
    string failure_reason
    bigint order_id FK
  }

  Order ||--o{ OrderItem : has
  Order ||--o{ PaymentAttempt : has
  MenuItem ||--o{ OrderItem : "referenced by (snapshot)"
```

### 5.2 Model Notes

- `MenuItem.price_display`, `Order.total_display`, and `OrderItem.line_total_display` are Python `@property` helpers for templates/JSON.
- `OrderItem` stores a snapshot of the purchase (`name`, `unit_price_cents`, etc.) and *optionally* points at `MenuItem`. This means even if a menu item changes later, the order still shows what was bought.

## 6. Cart (Sessions)

Cart logic is in `project/app/cart.py`.

### 6.1 Data Shape

| Concept | Storage | Example |
|---|---|---|
| Session key | `CART_SESSION_KEY = "cart"` | `request.session["cart"]` |
| Cart mapping | `dict[str, int]` | `{"1": 2, "7": 1}` |

### 6.2 Core Functions

| Function | Responsibility |
|---|---|
| `get_cart(session)` | Ensure cart exists and is normalized (positive ints, string keys) |
| `cart_count(session)` | Count total quantities |
| `add_item(session, item_id, qty)` | Increment/decrement quantity, remove at 0 |
| `remove_item(session, item_id)` | Remove item key |
| `clear(session)` | Empty cart |
| `build_lines(session)` | Join session IDs to `MenuItem`s and return `CartLine` objects + subtotal |

### 6.3 Cart Flow Diagram

```mermaid
sequenceDiagram
  participant B as Browser
  participant D as Django (views.py/api.py)
  participant S as Session
  participant DB as SQLite (MenuItem)

  B->>D: POST /cart/add/<item_id>/ (qty)
  D->>S: get_cart() / add_item()
  D->>DB: SELECT menu items in cart
  DB-->>D: MenuItem rows
  D-->>B: Redirect (web) or JSON (API)
```

## 7. Web UI Layer (Templates + Views)

### 7.1 View Functions

The server-rendered UI is in `project/app/views.py`.

Key patterns:

- Form submissions (`reservations`, `checkout`, `newsletter_subscribe`) validate input, write to DB, then redirect and set a Django message.
- Cart endpoints are POST-only (via `@require_POST`) and mutate session state.

### 7.2 Templates

Templates are in `project/app/templates/`.

| Template | Purpose | Main Data Inputs |
|---|---|---|
| `base.html` | Global layout, CSS, toast messages, header/footer includes | `messages`, `request`, `cart_count` |
| `partials/header.html` | Site nav + cart badge | `cart_count`, `request.resolver_match` |
| `partials/footer.html` | Newsletter form + contact info | none (posts to `newsletter_subscribe`) |
| `home.html` | Landing page + featured items | `featured_items` |
| `menu.html` | Menu listing + add-to-cart stepper | `items` |
| `cart.html` | Cart display + controls | `lines`, `subtotal_display` |
| `checkout.html` | Dummy payment form | `form`, `subtotal_display`, `total_display` |
| `order_confirmation.html` | Receipt-like page | `order` |
| `reservations.html` | Reservation form | `form` |
| `about.html` | About page content | none |

## 8. API Layer (Django REST Framework)

The API is in `project/app/api.py`. It uses:

- `@api_view([...])` function-based DRF views
- DRF serializers (both `ModelSerializer` and plain `Serializer`)
- `Response(...)` which DRF can render as JSON and as an HTML UI (Browsable API)

### 8.1 Renderer Configuration

`project/project/settings.py` sets:

- JSON renderer
- Browsable API renderer

That is what makes opening `http://127.0.0.1:8000/api/menu/` show an interactive HTML UI.

### 8.2 Checkout (API) Flow Diagram

```mermaid
sequenceDiagram
  participant B as Client (browser or script)
  participant API as DRF api_checkout
  participant S as Session
  participant DB as SQLite

  B->>API: POST /api/checkout/ (customer, card_number)
  API->>S: build_lines(session)
  API->>DB: INSERT Order
  API->>DB: INSERT OrderItem (bulk)
  API->>DB: INSERT PaymentAttempt
  alt card_number == 4242...
    API->>DB: UPDATE Order.status = paid
    API->>S: clear_cart(session)
    API-->>B: 201 {"detail":"Payment successful", "order":...}
  else decline
    API->>DB: UPDATE Order.status = failed
    API-->>B: 402 {"detail":"Card declined (dummy)."}
  end
```

## 9. Forms and Validation

Forms are in `project/app/forms.py`.

| Form | Type | Used By | Notes |
|---|---|---|---|
| `ReservationForm` | `ModelForm` | Web UI reservations page | Uses HTML5 date/time inputs, validates guest count |
| `NewsletterForm` | `ModelForm` | Web UI footer | Basic email validation |
| `DummyPaymentForm` | `Form` | Web UI checkout | Normalizes card number to digits, validates expiry and CVC |

DRF uses its own serializers and validation for API endpoints, separate from Django forms.

## 10. Admin

Admin config is in `project/app/admin.py`.

Highlights:

- `OrderAdmin` uses tabular inlines to show `OrderItem` and `PaymentAttempt` on the order page.
- Admins are registered for `MenuItem`, `Reservation`, `NewsletterSubscriber`, `Order`, `PaymentAttempt`.

## 11. Migrations and Seed Data

Migrations are in `project/app/migrations/`.

| Migration | Category | What It Does |
|---|---|---|
| `0001_initial.py` | Schema | Creates `MenuItem` |
| `0002_seed_menu_items.py` | Data | Seeds 20 dumpling items with deterministic prices |
| `0003_reservation.py` | Schema | Creates `Reservation` |
| `0004_menuitem_image_url.py` | Schema | Adds `MenuItem.image_url` |
| `0005_backfill_menuitem_image_url.py` | Data | Backfills placeholders |
| `0006_newsletter_subscriber.py` | Schema | Creates `NewsletterSubscriber` |
| `0007_menuitem_real_internet_images.py` | Data | Assigns Wikimedia image URLs |
| `0008_orders_and_payments.py` | Schema | Creates `Order`, `OrderItem`, `PaymentAttempt` |

## 12. Management Command: Sync Menu Images

`project/app/management/commands/sync_menu_images.py` defines `manage.py sync_menu_images`:

- Fetches image URLs from Hugging Face's datasets-server API
- Matches `MenuItem.source_dish_name` (or `MenuItem.name`) to dataset rows
- Writes `MenuItem.image_url` (or `--dry-run` to only print)

This command requires network access to Hugging Face at runtime.

## 13. Configuration (settings.py)

Key config in `project/project/settings.py`:

| Setting | Meaning |
|---|---|
| `INSTALLED_APPS` | Django core apps + `app` + `rest_framework` |
| `MIDDLEWARE` | Standard Django stack incl. sessions, CSRF, auth, messages |
| `TEMPLATES` | Uses app templates, includes a custom context processor for cart badge |
| `DATABASES` | SQLite with `db.sqlite3` |
| `REST_FRAMEWORK` | Enables JSON + browsable API renderers |

## 14. Operational Notes

### 14.1 Which Virtualenv To Use

This repo contains two venvs:

- `.venv/` at repo root
- `project/.venv/` inside the Django project directory

Pick one and run everything (pip install, manage.py) from the same venv. If you install packages into one and run Django with the other, you'll hit import errors like `ModuleNotFoundError: No module named 'rest_framework'`.

### 14.2 Security and Production

This project is configured for development:

- `DEBUG = True`
- `SECRET_KEY` is hard-coded
- `ALLOWED_HOSTS = []`
- SQLite DB

For production you would:

- Move secrets to environment variables
- Set `DEBUG = False`
- Configure `ALLOWED_HOSTS`
- Use a production DB (Postgres)
- Add logging/monitoring
- Add authentication/authorization for APIs if exposed publicly

## 15. Where To Make Changes (Common Tasks)

| Task | Primary File(s) |
|---|---|
| Add menu fields | `project/app/models.py` + new migration |
| Change prices/currency formatting | `project/app/models.py` properties |
| Change cart behavior | `project/app/cart.py` |
| Change web UI pages | `project/app/views.py` + `project/app/templates/*.html` |
| Add a new page | `project/app/views.py` + `project/app/urls.py` + template |
| Change API responses/validation | `project/app/api.py` |
| Change admin lists/filters | `project/app/admin.py` |
| Add tests | `project/app/tests.py` (currently empty) |

