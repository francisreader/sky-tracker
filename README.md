# Sky tracker

Point your phone camera at the sky and each aircraft in view is labelled with its live ADS-B data (callsign, type, altitude, speed, track, vertical rate, squawk, distance). Tap a label for full details.

It needs camera, location and motion-sensor access, so open it from an https:// address or from localhost.

## Data sources

In Automatic mode it tries adsb.lol, then airplanes.live, then OpenSky (anonymous, about 400 requests a day, so it polls every 15 s). Your location is rounded to about 1 km before each request.

Some sources don't allow requests straight from a web page, so they fail on GitHub Pages with "Failed to fetch". If that happens, run the phone proxy below.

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
