# State Farm Fleet Tracker

A single-page web app that tracks 4 State Farm corporate aircraft (Gulfstream G500s) on a live map with flight logging.

## What You Need

- A free [Cloudflare account](https://dash.cloudflare.com/sign-up)
- [Node.js](https://nodejs.org/) installed (for deploying the worker only)
- An [OpenSky Network account](https://opensky-network.org/) (credentials configured as Worker secrets)

## Setup

### 1. Deploy the Cloudflare Worker

The worker acts as a CORS proxy so the browser can talk to the OpenSky API.

```bash
# Install Wrangler CLI globally (one time)
npm install -g wrangler

# Log in to Cloudflare
wrangler login

# Set your OpenSky credentials as secrets (never committed to code)
wrangler secret put OPENSKY_CLIENT_ID
# Paste your OpenSky client ID when prompted

wrangler secret put OPENSKY_CLIENT_SECRET
# Paste your OpenSky client secret when prompted

# Deploy the worker
wrangler deploy
```

After deploying, you'll get a URL like `https://statefarm-fleet-tracker.YOUR_SUBDOMAIN.workers.dev`.

### 2. Update the Proxy URL in index.html

Open `index.html` and find this line near the top of the `<script>` block:

```js
const PROXY_URL = 'https://statefarm-fleet-tracker.YOUR_SUBDOMAIN.workers.dev';
```

Replace `YOUR_SUBDOMAIN` with your actual Cloudflare Workers subdomain.

### 3. Open the Tracker

Open `index.html` in any modern browser. No web server needed — just double-click the file.

## How It Works

- Polls the OpenSky Network API every 60 seconds via the Cloudflare Worker proxy
- Shows aircraft positions on a dark-themed Leaflet map
- Airplane icons rotate to show heading direction
- Green = airborne, Blue = on ground
- Click any aircraft for detailed info
- Automatically detects departures and arrivals and logs them
- Flight log is saved in your browser's localStorage

## Rate Limits

The free OpenSky API tier allows approximately 400 requests per day with a minimum 10-second interval between requests. The tracker polls every 60 seconds, which is well within these limits for personal use.

## Files

| File | Purpose |
|------|---------|
| `index.html` | The tracker app (open in browser) |
| `worker.js` | Cloudflare Worker CORS proxy (credentials via env secrets) |
| `wrangler.toml` | Cloudflare deploy configuration |

## Security

OpenSky credentials are stored as Cloudflare Worker secrets — they are **never** committed to the repository or exposed in the client-side code.