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

## Netlify (Frontend) Deployment

This is a Django project (server-rendered). Netlify cannot run a standard Django + SQLite backend as a normal static site, so the repo includes a **static frontend** for Netlify plus the full Django backend.

- **Netlify hosts:** `netlify_frontend/` (static dashboard frontend, Bootstrap/CSS/JS/images).
- **Django hosts:** all real CRUD pages, admin, database, and validation (`python manage.py runserver`).

### Deploy
1. Connect this GitHub repo in Netlify.
2. Build settings are in `netlify.toml` (`base=carwash_project`, `publish=netlify_frontend`, `command=python netlify_frontend/build.py`).
3. To connect the live Django backend, deploy Django to a Python host (Render/Railway/PythonAnywhere/Fly.io) and set Netlify env var `DJANGO_BACKEND_URL` (e.g. `https://your-app.onrender.com`), then redeploy. The build writes the backend URL into the frontend and proxy redirect rules.

Without `DJANGO_BACKEND_URL`, Netlify serves the frontend UI and management links explain how to connect the Django backend.
