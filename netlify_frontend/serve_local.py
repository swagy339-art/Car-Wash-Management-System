"""Local preview server that mirrors Netlify's _redirects for the static build.

Usage:
    python netlify_frontend/build.py
    python netlify_frontend/serve_local.py            # http://127.0.0.1:8765/
    python netlify_frontend/serve_local.py 9000       # custom port

`python -m http.server` cannot read Netlify `_redirects`, so visiting
/customers/1/ directly would 404 with it. This tiny stdlib server applies the
same rules (including the /customers/:id/ detail rewrite and 404 fallback).
"""

import http.server
import pathlib
import sys
import urllib.parse

DIST = pathlib.Path(__file__).resolve().parent / 'dist'


def load_redirect_rules():
    rules = []
    redirect_file = DIST / '_redirects'
    if not redirect_file.exists():
        return rules
    for raw in redirect_file.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) >= 3:
            rules.append((parts[0], parts[1], int(parts[2])))
    return rules


RULES = None


def match_pattern(pattern, path):
    """Match a Netlify _redirects path pattern with :param placeholders."""
    p_parts = [seg for seg in pattern.strip('/').split('/') if seg != '']
    u_parts = [seg for seg in path.strip('/').split('/') if seg != '']
    # Netlify ignores trailing slashes on source patterns when matching :param rules,
    # so '/customers/:id/' also matches '/customers/1' (without trailing slash).
    pattern_trailing = pattern.endswith('/')
    if pattern_trailing and pattern != '/':
        p_parts = [seg for seg in pattern.strip('/').split('/') if seg != '']
        u_parts = [seg for seg in path.strip('/').split('/') if seg != '']
    if not pattern_trailing and path.endswith('/'):
        return None
    if not p_parts and not u_parts:
        return {}

    params = {}
    if len(u_parts) != len(p_parts):
        return None
    for expected, seg in zip(p_parts, u_parts):
        if expected.startswith(':'):
            params[expected[1:]] = seg
        elif expected != seg:
            return None
    return params


class NetlifyPreviewHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def file_for(self, fs_path):
        candidate = (DIST / fs_path.lstrip('/')).resolve()
        try:
            candidate.relative_to(DIST.resolve())
        except ValueError:
            return None
        if candidate.is_dir():
            candidate = candidate / 'index.html'
        return candidate if candidate.is_file() else None

    def resolve_path(self, raw_path):
        global RULES
        if RULES is None:
            RULES = load_redirect_rules()
        parsed = urllib.parse.urlsplit(raw_path)
        path = urllib.parse.unquote(parsed.path)
        query = ('?' + parsed.query) if parsed.query else ''

        # Directories normalize to a trailing slash, just like Netlify.
        if path != '/' and not path.endswith('/') and (DIST / path.lstrip('/')).is_dir():
            return 301, path + '/' + query

        # Existing static files are served first (Netlify shadowing behavior).
        direct = self.file_for(path)
        if direct is not None:
            return 200, direct

        for src, dest, status in RULES:
            if src == '/*':
                continue
            if src == path:
                params = {}
            else:
                params = match_pattern(src, path)
                if params is None:
                    continue

            out = dest
            for key, value in params.items():
                out = out.replace(':' + key, value)
            if status in (301, 302, 308):
                return status, out
            resolved = self.file_for(out)
            if resolved is not None:
                return 200, resolved

        return 404, DIST / '404.html'

    def do_GET(self):
        status, result = self.resolve_path(self.path)
        if status in (301, 302, 308):
            self.send_response(status)
            self.send_header('Location', str(result))
            self.end_headers()
            return
        content_type = self.guess_type(str(result))
        data = result.read_bytes()
        self.send_response(status)
        self.send_header('Content-Type', content_type + ('; charset=utf-8' if content_type.startswith('text/') else ''))
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_HEAD(self):
        status, result = self.resolve_path(self.path)
        self.send_response(status)
        if isinstance(result, str):
            self.send_header('Location', result)
        else:
            self.send_header('Content-Type', self.guess_type(str(result)))
            self.send_header('Content-Length', str(result.stat().st_size))
        self.end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write('%s - %s\n' % (self.address_string(), fmt % args))


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = http.server.ThreadingHTTPServer(('127.0.0.1', port), NetlifyPreviewHandler)
    print(f'Serving {DIST} with Netlify-style routing at http://127.0.0.1:{port}/')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
