# Suds & Shine — Car Wash Management System

A simple, beginner-friendly **Django** project for managing a small car wash business. Uses **SQLite**, **Django ORM**, **Django Forms**, **Django Admin**, and a **Bootstrap 5** dashboard.

## Features

- **Dashboard** — total customers, registered cars, available services, total bookings, recent bookings, and clickable status/date cards (Today's Bookings opens `/bookings/?date=today`)
- **Customers** — add, view, edit, delete, search (name, phone, address); phone numbers are validated server-side; customer names and clickable rows open a dedicated **Customer Detail** page (`/customers/<id>/`) with their profile, registered vehicles, booking history and working Edit/Delete actions
- **Vehicles** — register, view, edit, delete (plate number, model, color, customer); plate numbers are normalized to uppercase and kept unique
- **Services** — add, view, update, delete (name, description, price); negative prices are rejected on the server as well as in the browser; seeded with Basic Wash, Premium Wash, Interior Cleaning, Full Cleaning
- **Bookings** — create, view, edit, delete, search by text, filter by status and/or date (`?date=today` or `?date=YYYY-MM-DD`), and quick status change (Pending / Completed / Cancelled) that keeps your active filters; total price is set automatically from the selected service; new booking forms pre-fill today's date and current time
- **Staff authentication & Django Admin** — staff login at `/accounts/login/` (also `/login/`), POST-only logout, branded login and 404 pages, and a customized Django Admin at `/admin/`

## Project Structure

```
carwash_project/
├── manage.py
├── requirements.txt
├── carwash_project/      # Project settings and root URLs
│   ├── settings.py
│   ├── urls.py
│   ├── forms.py          # Styled staff authentication form
│   ├── views.py          # Dashboard view
│   └── wsgi.py
├── customers/            # Customer model, form, views, URLs, admin
├── vehicles/             # Vehicle model, form, views, URLs, admin
├── services/             # Service model, form, views, URLs, admin
├── bookings/             # Booking model, form, views, URLs, admin, sample data migration
├── templates/            # All HTML templates (base.html, 404.html, registration/login.html + per-app templates)
├── netlify_frontend/     # Static Netlify demo (generated HTML + localStorage JS)
└── static/
    ├── css/style.css     # Blue / white / dark car wash theme
    ├── images/logo.svg
    └── js/main.js        # Vehicle filtering + price preview on booking form
```

The SQLite database is created at `carwash_project/db.sqlite3` when you run migrations. Sample data (4 customers, 5 vehicles, 4 services, 6 bookings) is added automatically by the `bookings.0002_sample_data` migration.

## How to Run

### 1. Install Django

From inside the `carwash_project` folder:

```bash
# Windows
python -m pip install -r requirements.txt

# macOS / Linux
python3 -m pip install -r requirements.txt
```

### 2. Run migrations (creates the SQLite database and sample data)

```bash
# Windows
python manage.py migrate

# macOS / Linux
python3 manage.py migrate
```

### 3. Admin / staff account

For this local workspace, a development superuser already exists in `carwash_project/db.sqlite3` (only if you are using that exact local database file):

- **Username:** `admin`
- **Password:** `Admin@123`

`db.sqlite3` is listed in `.gitignore` and is **never** committed or pushed to GitHub, so this account stays on your machine. Change the password if you ever share this database, and never use `Admin@123` on a public server.

To create another account on a fresh machine (or a fresh database):

```bash
# Windows
python manage.py createsuperuser

# macOS / Linux
python3 manage.py createsuperuser
```

Enter a username, email (optional), and password when prompted.

### 4. Start the development server

```bash
# Windows
python manage.py runserver

# macOS / Linux
python3 manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser for the dashboard.

### Authentication and access rules

- **Dashboard and CRUD pages stay public** (`/`, `/customers/`, `/vehicles/`, `/services/`, `/bookings/`). Anyone can view and manage car wash records without logging in — this is intentional for a single-shop desk dashboard.
- **Django Admin is protected** (`/admin/`). Anonymous visitors are redirected to `/admin/login/`; only staff/superusers can sign in.
- **Staff login page** is available at **`http://127.0.0.1:8000/accounts/login/`** (or `http://127.0.0.1:8000/login/`) for staff who want an authenticated session (e.g. to switch between site and admin without logging in twice).
- **Log out** uses the **Log Out** button in the sidebar (submits a POST form for CSRF safety, never a GET link).

## Useful Commands

| Command | Purpose |
| --- | --- |
| `python manage.py check` | Check for configuration errors |
| `python manage.py test` | Run all model, form, and CRUD tests |
| `python manage.py makemigrations` | Create migrations after changing models |
| `python manage.py migrate` | Apply migrations to SQLite |
| `python manage.py createsuperuser` | Create an admin user |
| `python manage.py runserver` | Start the local development server |
| `python manage.py shell` | Open a Python shell with Django models loaded |

On macOS/Linux replace `python` with `python3`.

## Relationships

- `Vehicle.customer` → ForeignKey to `Customer` (one customer, many vehicles)
- `Booking.customer` → ForeignKey to `Customer` (one customer, many bookings)
- `Booking.vehicle` → ForeignKey to `Vehicle` (one vehicle, many bookings)
- `Booking.service` → ForeignKey to `Service` (one service, many bookings)

## Netlify (Static Demo) Deployment

Netlify cannot run a standard Django + SQLite server as a normal static site. This project contains **one repository** with two clearly separated parts:

- **Django backend (local development):** models, SQLite database, Django Forms/Views/Admin, server-side validation, and Django templates (`python manage.py runserver` → `http://127.0.0.1:8000/`).
- **Static demo site (Netlify):** generated HTML, CSS, Bootstrap 5, and vanilla JavaScript from `netlify_frontend/templates/` via `python netlify_frontend/build.py` (using Django's template engine). Full CRUD works in the browser using **`localStorage`** demo data, seeded to match the Django sample data. It is **not** connected to the Django SQLite database — a banner on every page states this and offers a "Reset demo data" button.

### Deploy to Netlify
1. Connect this GitHub repo in Netlify (the Git repo root is `carwash_project/`, so Netlify detects `netlify.toml` at the repo root).
2. `netlify.toml` sets `command = "python netlify_frontend/build.py"` and `publish = "netlify_frontend/dist"` with `PYTHON_VERSION = "3.13"`.
3. Netlify runs the Python build script, which writes the generated pages and `_redirects` into `netlify_frontend/dist/`, then publishes that folder.

Customer selection works on both: customer names are real links to `/customers/<id>/`, and customer rows carry `data-href` navigation that ignores clicks on Edit/Delete buttons and links. On Netlify, `build.py` writes `customers/detail/index.html` and `_redirects` rewrites `/customers/:id/` to it (status `200`, before the `/*` 404 fallback); `demo.js` renders the matching browser-local customer and handles missing/deleted IDs gracefully.

### Local preview of the static site
```sh
python netlify_frontend/build.py
python netlify_frontend/serve_local.py   # http://127.0.0.1:8765/ (mirrors _redirects)
```
(`python -m http.server` alone does not apply `_redirects`, so `/customers/<id>/` would 404 under it.)

### Production environment variables (optional, for hosting the Django app elsewhere)
`carwash_project/settings.py` reads `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, and `DJANGO_CSRF_TRUSTED_ORIGINS` from the environment. Never commit secret keys or `.env` files.

- **Allowed hosts:** when `DJANGO_DEBUG=True` (default for local development), `ALLOWED_HOSTS` defaults to `127.0.0.1,localhost`. When `DJANGO_DEBUG=False`, `ALLOWED_HOSTS` is empty unless `DJANGO_ALLOWED_HOSTS` is set — always set `DJANGO_ALLOWED_HOSTS` to your domain(s) in production.
- **Netlify asset caching:** `/static/*` uses `Cache-Control: public, max-age=3600` (1 hour, not `immutable`) and CSS/JS links carry a `?v=` version query so updates appear promptly after a deploy.
