# Netlify frontend (static) for the Django Car Wash Management System

Netlify cannot run a standard Django + SQLite backend as a normal static site.
This folder contains a static frontend build that Netlify can host.

## What Netlify hosts
- `index.html` (frontend landing/dashboard)
- `static/css/style.css`, `static/js/main.js`, `static/images/logo.svg` (copied from the Django app)

## What Django still hosts
- Real CRUD, admin, database, authentication, and server-side validation
- Run locally: `python manage.py runserver` then open `http://127.0.0.1:8000/`

## Connect the Django backend
1. Deploy the Django project to a Python host (Render, Railway, PythonAnywhere, Fly.io, etc.).
2. In Netlify site settings, set environment variable `DJANGO_BACKEND_URL` to that URL (e.g. `https://your-app.onrender.com`).
3. Redeploy. The build writes `static/js/config.js` and `_redirects` so backend routes proxy to Django.

## Local preview
```sh
python netlify_frontend/build.py
# then serve netlify_frontend/ with any static server
```
