# Sky tracker

Point your phone camera at the sky and each aircraft in view is labelled with its live ADS-B data (callsign, type, altitude, speed, track, vertical rate, squawk, distance). Tap a label for full details.

It needs camera, location and motion-sensor access, so open it from an https:// address or from localhost.

## Data sources

In Automatic mode it tries adsb.lol, then airplanes.live, then OpenSky (anonymous, about 400 requests a day, so it polls every 15 s). Your location is rounded to about 1 km before each request.

Some sources don't allow requests straight from a web page, so they fail on GitHub Pages with "Failed to fetch". If that happens, run the phone proxy below.

## Free relay (Cloudflare Worker, no server to run)

adsb.lol, airplanes.live and OpenSky don't send the header browsers need, so a page on GitHub Pages can't read them directly. `worker.js` is a tiny relay that adds it. It runs on Cloudflare's free plan, so there's nothing to keep running.

1. Sign in to the Cloudflare dashboard (a free account is enough).
2. Go to Workers & Pages, create a Worker named `sky-relay`, and deploy the starter.
3. Choose Edit code, replace everything with the contents of `worker.js`, and deploy again.
4. In the sky tracker, open Settings, set Data source to My own URL, and enter
   `https://sky-relay.YOUR-SUBDOMAIN.workers.dev/point/{lat}/{lon}/{r}`

The relay only answers pages on francisreader.github.io (change `ALLOW` at the top if you host elsewhere).

## Phone proxy (Termux on Android)

`skytracker.py` serves the page on http://localhost:8080 and fetches the aircraft data itself, so the browser never makes a cross-site request. Standard library only.

```
pkg install python git
git clone https://github.com/francisreader/sky-tracker
cd sky-tracker
python skytracker.py
```

Then open http://localhost:8080 in Chrome. Leave Termux running in the background while you use it.

## Compass

Use **Align** to correct compass error: tap a plane's label, then tap where the plane really is. This also fixes the difference between magnetic and true north. Settings has test markers due N, E, S and W.
