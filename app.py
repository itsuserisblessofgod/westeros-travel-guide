"""Westeros Travel Guide API: a tiny HTTP service with Prometheus metrics."""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from locations import LOCATIONS

REQUESTS = Counter("http_requests_total", "Requests served by method, route and status.",
                   ["method", "route", "code"])
DURATION = Histogram("http_request_duration_seconds", "Time to answer a request in seconds.",
                     ["method", "route"])


def route_label(path):
    """Use route templates, never arbitrary URLs, to bound the number of series."""
    path = path.split("?", 1)[0].rstrip("/") or "/"
    if path in {"/", "/healthz", "/locations", "/metrics"}:
        return path
    if path.startswith("/locations/"):
        return "/locations/<slug>"
    return "unmatched"


def route(path):
    """Map a request path to (status_code, json_body). Pure function: easy to test."""
    path = path.split("?", 1)[0].rstrip("/") or "/"

    if path == "/":
        return 200, {"message": "Welcome to the Westeros Travel Guide. Try /locations"}
    if path == "/healthz":
        return 200, {"status": "ok"}
    if path == "/locations":
        return 200, {"locations": sorted(LOCATIONS)}
    if path.startswith("/locations/"):
        slug = path[len("/locations/"):].lower()
        if slug in LOCATIONS:
            return 200, LOCATIONS[slug]
        return 404, {"error": f"Unknown location: {slug}"}
    return 404, {"error": "Not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        start = time.perf_counter()
        label = route_label(self.path)
        if label == "/metrics":
            status, data, content_type = 200, generate_latest(), CONTENT_TYPE_LATEST
        else:
            status, body = route(self.path)
            data = json.dumps(body).encode("utf-8")
            content_type = "application/json"
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        finally:
            seconds = time.perf_counter() - start
            REQUESTS.labels("GET", label, str(status)).inc()
            DURATION.labels("GET", label).observe(seconds)
            print(json.dumps({"level": "info", "msg": "request", "method": "GET",
                              "route": label, "status": status,
                              "duration_s": round(seconds, 6)}), flush=True)

    def log_message(self, fmt, *args):
        pass  # The structured request log replaces the default access log.


def make_server(port):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(json.dumps({"level": "info", "msg": "Westeros Travel Guide listening",
                      "port": port}), flush=True)
    make_server(port).serve_forever()
