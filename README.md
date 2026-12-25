# PoE 2 Currency Exchange

A 128x32 Glance Scroll ticker for the current Path of Exile 2 league or
Standard. Glance Scroll cycles between two pages: Exalted per Divine, then
Chaos per Divine. Each page has pixel-art orb icons and its own seven-day line
graph.

## Settings

- **League:** `CURRENT` follows the active PoE 2 league automatically;
  `STANDARD` switches to the permanent league.

## Data and refresh

Exchange data comes from poe.ninja's PoE 2 Currency economy endpoint. The
current league name comes from the official Path of Exile 2 trade league list.
Rates refresh every five minutes and may be delayed or unavailable during
feed outages. Each graph is independently scaled to show the rate's movement
over the seven days returned by poe.ninja.

## Use as Glance private apps

Glance private apps display publicly reachable images over plain HTTP. These
endpoints show public PoE 2 market data only; do not use them for account data
or other sensitive content. The image server runs on your Mac, so keep it
awake and on the same network as your Glance.

From the Glance SDK checkout, start the image server with its virtual
environment:

```sh
source /path/to/glance-dev-network/.venv/bin/activate
export SSL_CERT_FILE="$(python -m certifi)"
python "$HOME/poe-exchange-private/private_image_server.py"
```

In the GLANCE Setup App, open **Apps → Private Apps → +** and add two images.
Replace `<MAC-LAN-IP>` with your Mac's local network address. Set each width to
`128` and refresh interval to `300` seconds:

- `http://<MAC-LAN-IP>:8767/exalted.png?league=CURRENT`
- `http://<MAC-LAN-IP>:8767/chaos.png?league=CURRENT`

Use `league=STANDARD` in either URL to show Standard league rates instead.
Each image is a separate private app, so the Glance Scroll can cycle between
the two rates.
