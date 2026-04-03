# Momo (Django Restaurant Demo)

Momo is a small Django app for a dumpling-only restaurant. It includes:

- A Menu page backed by a database table of menu items
- A session-based Cart
- A dummy Checkout flow that creates Orders in the database
- A Reservations form
- A Newsletter signup form in the footer
- A Django Admin backend to view and manage everything
- A REST API (Django REST Framework) for all core operations

This README explains the main components and how data flows through the system.

## Quick Start

From repo root:

```bash
cd project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open:

- `http://127.0.0.1:8000/` — web UI
- `http://127.0.0.1:8000/admin/` — Django admin
- `http://127.0.0.1:8000/api/menu/` — browsable REST API

Create an admin user:

```bash
cd project
source .venv/bin/activate
python manage.py createsuperuser
```

Run tests:

```bash
cd project
source .venv/bin/activate
python manage.py test app
```

## URL Routing

High level:

- The project router includes the app router at the root.
  - `project/project/urls.py` includes `app.urls`
- All product routes live in `project/app/urls.py`

Key routes:

- `/` Home
- `/menu/` Menu (select quantity, add to cart)
- `/reservations/` Reservations form (writes to DB)
- `/about/` About page
- `/cart/` Cart (increase/decrease quantity)
- `/checkout/` Dummy checkout (creates Order + PaymentAttempt)
- `/order/<id>/` Order confirmation
- `/newsletter/subscribe/` Footer newsletter POST endpoint (writes to DB)
- `/admin/` Django admin
- `/api/` REST API (see below)

## REST API

The REST API is built with Django REST Framework. All endpoints return JSON.
The browsable API UI is available in the browser at any `/api/` URL.

### Menu

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/menu/` | List all active menu items |
| GET | `/api/menu/<id>/` | Single menu item detail |

Example response (item):
```json
{
  "id": 1,
  "name": "Boiled Dumplings",
  "description": "Classic boiled dumplings.",
  "image_url": "https://...",
  "price_cents": 1999,
  "price_display": "$19.99",
  "currency": "USD"
}
```

### Reservations

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/reservations/` | Create a reservation |

Request body:
```json
{
  "full_name": "Jane Doe",
  "email_address": "jane@example.com",
  "phone_number": "555-1234",
  "number_of_guests": 4,
  "date": "2026-05-01",
  "preferred_time": "19:00",
  "special_request": "Window seat please"
}
```

### Cart

Cart state is stored server-side in the session (session cookie required).

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/cart/` | View current cart |
| POST | `/api/cart/add/<item_id>/` | Add item to cart (optional `qty` body param, default 1) |
| POST | `/api/cart/remove/<item_id>/` | Remove item entirely from cart |
| POST | `/api/cart/clear/` | Empty the cart |

Cart response shape:
```json
{
  "lines": [
    {
      "item_id": 1,
      "name": "Boiled Dumplings",
      "price_cents": 1999,
      "price_display": "$19.99",
      "quantity": 2,
      "line_total_cents": 3998,
      "line_total_display": "$39.98"
    }
  ],
  "subtotal_cents": 3998,
  "subtotal_display": "$39.98"
}
```

### Checkout

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/checkout/` | Place an order using the dummy payment gateway |

Request body:
```json
{
  "customer_name": "Jane Doe",
  "customer_email": "jane@example.com",
  "card_number": "4242424242424242"
}
```

Dummy gateway card numbers:
- `4242424242424242` — success (HTTP 201, clears cart)
- `4000000000000002` — insufficient funds (HTTP 402)
- Any other 16-digit number — generic decline (HTTP 402)

Success response (HTTP 201):
```json
{
  "detail": "Payment successful.",
  "order": { "id": 42, "status": "paid", ... }
}
```

### Order Detail

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/orders/<order_id>/` | Retrieve order and its line items |

### Newsletter

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/newsletter/subscribe/` | Subscribe an email address |

Request body:
```json
{ "email_address": "jane@example.com" }
```

## Data Model (Database Tables)

All models live in `project/app/models.py` and are stored in SQLite (`project/db.sqlite3`) by default.

Menu

- `MenuItem`: a dumpling menu item shown on `/menu/`
  - `name`, `description`, `price_cents`, `currency`
  - `image_url` for card images
  - `source_*` fields for provenance/experimentation (dataset-derived seed data)
  - `is_active` to hide items without deleting them

Reservations

- `Reservation`: stored when the Reservations form is submitted
  - name, email, phone, guests, date/time, special request

Newsletter

- `NewsletterSubscriber`: stored when the footer newsletter form is submitted
  - unique `email_address`
  - `is_active` for soft unsubscribe/resubscribe behavior

Orders and payments (dummy)

- `Order`: created on successful (or failed) checkout
  - `status` is one of `pending`, `paid`, `failed`, `cancelled`
  - `subtotal_cents`, `total_cents`, `currency`
  - `customer_name`, `customer_email`
- `OrderItem`: snapshot of what was purchased
  - points at `MenuItem` (nullable) and stores `name`, `unit_price_cents`, `quantity`, `line_total_cents`
- `PaymentAttempt`: a record of the dummy charge attempt
  - `status` is `succeeded` or `failed`
  - `card_last4` and `failure_reason` for debugging

## Migrations (Schema + Seed Data)

Migrations are in `project/app/migrations/`.

- `0001_initial.py`: creates the `MenuItem` table
- `0002_seed_menu_items.py`: seeds 20 dumpling menu items (fixed random prices)
- `0003_reservation.py`: creates the `Reservation` table
- `0004_menuitem_image_url.py`: adds `MenuItem.image_url`
- `0005_backfill_menuitem_image_url.py`: backfills placeholder image URLs
- `0006_newsletter_subscriber.py`: creates the `NewsletterSubscriber` table
- `0007_menuitem_real_internet_images.py`: sets real internet image URLs for the seeded dumplings
- `0008_orders_and_payments.py`: creates `Order`, `OrderItem`, `PaymentAttempt`

## Views and Page Flow

Views live in `project/app/views.py`.

Home

- `home`: renders `home.html` and includes `featured_items` (first 6 active menu items) for the featured grid

Menu -> Cart

- `menu`: renders `menu.html` with all active `MenuItem` rows
- `cart_add`: POST endpoint to add `qty` of a menu item to the session cart

Cart

- `cart`: renders `cart.html` with cart lines and subtotal
- `cart_decrease`: decrements quantity by 1 (removes at 0)
- `cart_remove`: removes the item entirely
- `cart_clear`: empties the cart

Checkout -> Order

- `checkout`: renders `checkout.html` and on POST:
  - builds cart lines from session
  - creates an `Order` + `OrderItem` rows
  - creates a `PaymentAttempt`
  - clears the cart on success and redirects to order confirmation
- `order_confirmation`: renders `order_confirmation.html` for an order id

Dummy payment rules

- Success card: `4242 4242 4242 4242`
- Failure card: `4000 0000 0000 0002` (insufficient funds message)

Reservations

- `reservations`: GET shows the form; POST saves a `Reservation` row and redirects back with a message

Newsletter

- `newsletter_subscribe`: POST endpoint that upserts a `NewsletterSubscriber` and shows a message

## Forms and Validation

Forms live in `project/app/forms.py`.

- `ReservationForm`: model form with HTML5 widgets (`type="date"`, `type="time"`) and guest count validation
- `NewsletterForm`: model form for `NewsletterSubscriber`
- `DummyPaymentForm`: plain form with basic formatting/validation (card number digits only, expiry `MM/YY`, CVC)

## Cart Implementation (Session)

Cart logic lives in `project/app/cart.py`.

- Stored in session under key `cart` as a dict: `{ "<menu_item_id>": quantity }`
- `build_lines()` converts session data into `CartLine` objects and computes subtotal cents
- The navbar cart badge uses a context processor.

Cart badge

- `project/app/context_processors.py` exposes `cart_count` to all templates
- Enabled in `project/project/settings.py` under `TEMPLATES[0].OPTIONS.context_processors`

## Templates, Layout, and Partials

Templates live in `project/app/templates/`.

Layout

- `base.html` provides global styling, message banners, and includes header/footer partials
- `partials/header.html` contains the navbar (including the cart badge)
- `partials/footer.html` contains contact info and the newsletter form

Pages

- `home.html`: landing page with a dumpling animation SVG component
- `menu.html`: menu cards with quantity stepper and add-to-cart
- `cart.html`: cart line items with +/- controls and checkout link
- `checkout.html`: dummy checkout form
- `order_confirmation.html`: "thank you" page after payment
- `reservations.html`: reservations form UI
- `about.html`: long-form about page content

## Admin

Admin configuration is in `project/app/admin.py`.

- Registers `MenuItem`, `Reservation`, `NewsletterSubscriber`
- Registers `Order` with inline `OrderItem` + `PaymentAttempt` so you can inspect a full order from one screen
- Registers `PaymentAttempt` for payment debugging

## Management Commands

`project/app/management/commands/sync_menu_images.py`:

- Pulls `image_url` values from a Hugging Face dataset (datasets-server API) by `dish_name`
- Intended for experimentation or swapping images without editing migrations

Run:

```bash
cd project
source .venv/bin/activate
python manage.py sync_menu_images --dry-run
python manage.py sync_menu_images
```