#!/usr/bin/env python3
"""Sky tracker phone server.

Serves index.html on http://localhost:8080 and forwards aircraft requests to
adsb.lol (then airplanes.live), so the browser never makes a cross-site request.
Standard library only. Run it in Termux on the phone:  python skytracker.py
"""
import http.server, json, os, re, sys, time, urllib.request

PORT = int(os.environ.get("PORT", "8080"))
HERE = os.path.dirname(os.path.abspath(__file__))
UPSTREAMS = os.environ.get(
    "UPSTREAMS",
    "https://api.adsb.lol/v2/point/{lat}/{lon}/{r},https://api.airplanes.live/v2/point/{lat}/{lon}/{r}",
).split(",")
PATH = re.compile(r"^/api/point/(-?\d{1,2}(?:\.\d+)?)/(-?\d{1,3}(?:\.\d+)?)/(\d{1,3})$")
cache = {}  # key -> (time, body)


def fetch(lat, lon, r):
    key = (lat, lon, r)
    hit = cache.get(key)
    if hit and time.time() - hit[0] < 2:
        return hit[1]
    last = None
    for tpl in UPSTREAMS:
        url = tpl.format(lat=lat, lon=lon, r=r)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sky-tracker/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                body = resp.read()
            json.loads(body)  # make sure it is JSON before passing it on
            cache[key] = (time.time(), body)
            return body
        except Exception as e:  # try the next upstream
            last = f"{url.split('/')[2]}: {e}"
    raise RuntimeError(last or "no upstream")


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def do_GET(self):
        m = PATH.match(self.path.split("?")[0])
        if not m:
            if self.path.startswith("/api/"):
                return self.send_error(400, "Bad request")
            return super().do_GET()
        lat, lon, r = float(m[1]), float(m[2]), int(m[3])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180 and 1 <= r <= 250):
            return self.send_error(400, "Out of range")
        try:
            body = fetch(f"{lat:.2f}", f"{lon:.2f}", r)
            code = 200
        except Exception as e:
            body, code = json.dumps({"ac": [], "msg": str(e)}).encode(), 502
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        line = fmt % args
        if "/api/point/" not in line:
            sys.stderr.write(line + "\n")


if __name__ == "__main__":
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print(f"Sky tracker running. Open http://localhost:{PORT} in Chrome. Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
