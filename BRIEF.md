# State Farm Aircraft Tracker

## Goal
Build a single-page web app that tracks 4 State Farm corporate aircraft on a live map, with a log table showing origin, destination, and timestamps for each flight.

## Aircraft (all Gulfstream G500)
| Tail # | ICAO24 | Model | Serial |
|--------|--------|-------|--------|
| N22SF | a1e03e | Gulfstream GVII-G500 | 72108 |
| N43SF | a5225b | Gulfstream GVII-G500 | 72116 |
| N44SF | a549da | Gulfstream GVII-G500 | 72122 |
| N76SF | aa40c5 | Gulfstream GVII-G500 | 72124 |

## Data Source
OpenSky Network REST API (free): https://opensky-network.org/api
- Endpoint: GET /states/all?icao24=a1e03e&icao24=a5225b&icao24=a549da&icao24=aa40c5
- Returns real-time state vectors (lat/lon/altitude/velocity/callsign/on_ground/etc.)
- Rate limited (free tier: ~400 requests/day, 10s minimum interval)
- OAuth2 required (client credentials) — user will need to register at opensky-network.org

## CORS Problem
OpenSky API does NOT send CORS headers, so browser-side fetch will fail.
Solution: Include a tiny Cloudflare Worker (also in this repo) that proxies the API and adds CORS headers.

## Architecture (keep SIMPLE)
1. **index.html** — single file containing all HTML/CSS/JS
   - Load Leaflet.js + tiles from CDN (no build step, no npm)
   - Poll OpenSky API via the Cloudflare Worker proxy every 60 seconds
   - Plot aircraft on map with custom markers (airplane icons, rotated by heading)
   - Side panel with aircraft table: tail #, callsign, altitude, speed, on_ground status, last seen
   - Flight log table below map: each row = timestamp, tail #, origin (nearest airport or lat/lon), destination, departure time, arrival time
   - Use localStorage to persist flight log history between page reloads
   - Detect state transitions (on_ground → airborne = departure, airborne → on_ground = arrival) to log flights
   - Clean, modern UI: dark theme, card-based layout, responsive for mobile

2. **worker.js** — Cloudflare Worker (single file)
   - Receives request from index.html
   - Fetches from OpenSky API with OAuth2 credentials
   - Returns response with Access-Control-Allow-Origin: *
   - Handles token refresh/caching

3. **wrangler.toml** — Cloudflare config for deploying the worker

4. **README.md** — setup instructions (OpenSky account, Cloudflare deploy, environment variables)

## UI Requirements
- Dark theme, modern look (think Flightradar24 but simpler)
- Map takes top 60% of screen, info panel below
- Aircraft markers should be airplane-shaped icons rotated by true_track heading
- Color-coded: green = airborne, blue = on ground
- Click aircraft → popup with details
- Flight log table: scrollable, columns = Time | Tail # | Event | Details
- Mobile responsive (map stacks above panel on small screens)
- Title: "State Farm Fleet Tracker"
- No login required — this is a personal tool

## Constraints
- NO build step (no webpack, no npm, no react)
- NO backend server (just the Cloudflare Worker for CORS proxy)
- Everything in the repo should work by opening index.html in a browser (with the worker deployed)
- Keep it simple — YAGNI

## OpenSky OAuth2
OpenSky now requires OAuth2 client credentials flow:
1. Register at opensky-network.org
2. Get client_id and client_secret from account page
3. POST to https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token
   with grant_type=client_credentials, client_id, client_secret
4. Use access_token in Authorization: Bearer header for API calls
5. Token expires — worker should cache and refresh as needed

## Deliverable
Push everything to this git repo. The user will deploy the Cloudflare Worker themselves and open index.html locally or host it somewhere simple.
