import os, shutil, pathlib

root = pathlib.Path(__file__).resolve().parent
repo = root.parent
out = root
# copy static assets
for rel in ['static/css/style.css','static/js/main.js','static/images/logo.svg']:
    src = repo / rel
    dst = out / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
# write config.js
backend = os.environ.get('DJANGO_BACKEND_URL', '').rstrip('/')
(out / 'static/js/config.js').write_text(f"window.BACKEND_URL = {backend!r};\n", encoding='utf-8')
# write _redirects
redirects = f"""# Proxy Django backend routes when DJANGO_BACKEND_URL is configured at build time.
/admin/* {backend}/admin/:splat 200
/customers/* {backend}/customers/:splat 200
/vehicles/* {backend}/vehicles/:splat 200
/services/* {backend}/services/:splat 200
/bookings/* {backend}/bookings/:splat 200
/* /index.html 200
""" if backend else """/* /index.html 200
"""
(out / '_redirects').write_text(redirects, encoding='utf-8')
print('built', backend or '(no backend configured)')
