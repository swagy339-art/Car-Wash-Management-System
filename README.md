# Suds & Shine — Car Wash Management System

A simple, beginner-friendly **Django** project for managing a small car wash business. Uses **SQLite**, **Django ORM**, **Django Forms**, **Django Admin**, and a **Bootstrap 5** dashboard.

## Features

- **Dashboard** — total customers, registered cars, available services, total bookings, and recent bookings
- **Customers** — add, view, edit, delete, search (name, phone, address)
- **Vehicles** — register, view, edit, delete (plate number, model, color, customer)
- **Services** — add, view, update, delete (name, description, price); seeded with Basic Wash, Premium Wash, Interior Cleaning, Full Cleaning
- **Bookings** — create, view, edit, delete, search/filter, and quick status change (Pending / Completed / Cancelled); total price is set automatically from the selected service

## Project Structure

```
carwash_project/
├── manage.py
├── requirements.txt
├── carwash_project/      # Project settings and root URLs
│   ├── settings.py
│   ├── urls.py
│   ├── views.py          # Dashboard view
│   └── wsgi.py
├── customers/            # Customer model, form, views, URLs, admin
├── vehicles/             # Vehicle model, form, views, URLs, admin
├── services/             # Service model, form, views, URLs, admin
├── bookings/             # Booking model, form, views, URLs, admin, sample data migration
├── templates/            # All HTML templates (base.html + per-app templates)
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

### 3. Create an admin (superuser) account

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

Open **http://127.0.0.1:8000/** in your browser for the dashboard, and **http://127.0.0.1:8000/admin/** to log in with your superuser account.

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

### Local preview of the static site
```sh
python netlify_frontend/build.py
python -m http.server 8765 --bind 127.0.0.1 --directory netlify_frontend/dist
```

### Production environment variables (optional, for hosting the Django app elsewhere)
`carwash_project/settings.py` reads `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, and `DJANGO_CSRF_TRUSTED_ORIGINS` from the environment. Never commit secret keys or `.env` files.
