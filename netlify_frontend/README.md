# Static Netlify frontend for Suds & Shine

Netlify cannot run a standard Django + SQLite server as a static site. This folder holds a **static demo frontend** generated from Django templates by `build.py`.

## What is generated

`python netlify_frontend/build.py` uses Django's template engine (`templates/`) to write these files into `dist/`:

- `index.html` — Dashboard (totals, status counts, recent bookings)
- `customers/index.html` — Add, view, search, edit, delete customers
- `vehicles/index.html` — Register, view, search, edit, delete vehicles
- `services/index.html` — Add, view, search, edit, delete services and prices
- `bookings/index.html` — Create, view, search, filter, edit, change status, delete bookings
- `404.html` and `_redirects`
- `static/css/style.css` (copied from the Django app), `static/css/demo.css`, `static/js/demo.js`, `static/images/logo.svg`

Only HTML5, Bootstrap 5, vanilla JavaScript, CSS, Python and Django are used.

## Storage is separate from Django

The generated pages use **JavaScript `localStorage`** (`suds_and_shine_demo_v1`) seeded with the same sample records as the Django migration. Edits, additions and deletions affect only the visitor's browser. A banner on every page says so and offers **Reset demo data**.

Validation and filtering match the Django app: non-negative service prices, phone number validation, uppercase plate numbers, customer–vehicle matching, and booking search + status + date filters (including `?date=today` from the dashboard's Today's Bookings card and `?status=...` from the status cards).

The real Django backend and SQLite database are untouched in this repository:

```sh
python manage.py runserver   # http://127.0.0.1:8000/
```

## Local preview

```sh
python netlify_frontend/build.py
python -m http.server 8765 --bind 127.0.0.1 --directory netlify_frontend/dist
```
