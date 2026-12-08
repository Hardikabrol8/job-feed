"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first.

Plain WSGI, no dependencies. Run locally:  python -m jobfeed.api
Deploy:  gunicorn jobfeed.api:app
Params: city, q (title contains), fresher (default true; false = all experience levels).
"""
import json
from urllib.parse import parse_qs
from .feed import load, search

_JOBS = load()
_FALSE = {"false", "0", "no"}


def _respond(start_response, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(status, [("Content-Type", "application/json; charset=utf-8"),
                            ("Content-Length", str(len(body))),
                            ("Access-Control-Allow-Origin", "*")])
    return [body]


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/").rstrip("/") or "/"
    if environ.get("REQUEST_METHOD", "GET") not in ("GET", "HEAD"):
        return _respond(start_response, "405 Method Not Allowed", {"error": "use GET"})
    if path == "/":
        return _respond(start_response, "200 OK", {"usage": "GET /jobs?city=Pune&q=analyst"})
    if path != "/jobs":
        return _respond(start_response, "404 Not Found", {"error": "not found"})
    qs = parse_qs(environ.get("QUERY_STRING", ""))
    first = lambda k: (qs.get(k) or [None])[0]
    fresher_only = (first("fresher") or "true").strip().lower() not in _FALSE
    jobs = search(_JOBS, city=first("city"), role_contains=first("q"), fresher_only=fresher_only)
    return _respond(start_response, "200 OK", jobs)


if __name__ == "__main__":
    import os
    from wsgiref.simple_server import make_server
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://localhost:{port}/jobs")
    make_server("", port, app).serve_forever()
