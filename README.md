# Sky tracker

Point your phone camera at the sky and each aircraft in view is labelled with its live ADS-B data (callsign, type, altitude, speed, track, vertical rate, squawk, distance). Tap a label for full details.

Open it over HTTPS (GitHub Pages works). It needs camera, location and motion-sensor access. Data comes from adsb.lol, with airplanes.live as a backup. Your location is rounded to about 1 km before each request.

Use **Align** to correct compass error: tap a plane's label, then tap where the plane really is.
