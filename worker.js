// Sky tracker data relay for Cloudflare Workers (free plan is plenty).
// Paste this into a new Worker, deploy, and give the page its URL.
// It fetches aircraft near a point from adsb.lol (then airplanes.live)
// and adds the CORS header the browser needs.
const ALLOW = ["https://francisreader.github.io"]; // pages allowed to use this relay
const UPSTREAMS = [
  "https://api.adsb.lol/v2/point/{lat}/{lon}/{r}",
  "https://api.airplanes.live/v2/point/{lat}/{lon}/{r}",
];
const PATH = /^\/point\/(-?\d{1,2}(?:\.\d+)?)\/(-?\d{1,3}(?:\.\d+)?)\/(\d{1,3})$/;

export default {
  async fetch(request) {
    const origin = request.headers.get("Origin") || "";
    const cors = {
      "Access-Control-Allow-Origin": ALLOW.includes(origin) ? origin : ALLOW[0],
      "Vary": "Origin",
      "Cache-Control": "no-store",
      "Content-Type": "application/json",
    };
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors, "Access-Control-Allow-Methods": "GET" } });
    const m = PATH.exec(new URL(request.url).pathname);
    if (request.method !== "GET" || !m) return new Response('{"msg":"use /point/lat/lon/radius"}', { status: 400, headers: cors });
    const lat = +m[1], lon = +m[2], r = +m[3];
    if (Math.abs(lat) > 90 || Math.abs(lon) > 180 || r < 1 || r > 250) return new Response('{"msg":"out of range"}', { status: 400, headers: cors });
    let last = "no upstream";
    for (const t of UPSTREAMS) {
      const url = t.replace("{lat}", lat.toFixed(2)).replace("{lon}", lon.toFixed(2)).replace("{r}", String(r));
      try {
        const res = await fetch(url, { headers: { "User-Agent": "sky-tracker/1.0", Accept: "application/json" }, signal: AbortSignal.timeout(8000) });
        if (!res.ok) throw new Error("HTTP " + res.status);
        const body = await res.text();
        JSON.parse(body);
        return new Response(body, { headers: cors });
      } catch (e) {
        last = new URL(url).host + ": " + (e.message || e);
      }
    }
    return new Response(JSON.stringify({ ac: [], msg: last }), { status: 502, headers: cors });
  },
};
