# PoE 2 Currency Exchange

A 192x32 Glance Scroll ticker for the current Path of Exile 2 league or
Standard. Glance Scroll cycles between three pages: Exalted per Divine, Chaos
per Divine, then the Divine Orb price of a Mirror of Kalandra. Each page pairs
its market label and league with a prominent rate, an original pixel-art orb,
and a filled seven-day trend chart with the percentage change.

## Settings

- **League:** `CURRENT` follows the active PoE 2 league automatically;
  `STANDARD` switches to the permanent league.

## Data and refresh

Exchange data comes from poe.ninja's PoE 2 Currency economy endpoint. The
current league name comes from the official Path of Exile 2 trade league list.
Rates refresh every five minutes and may be delayed or unavailable during
feed outages. Each graph is independently scaled to show the rate's movement
over the seven days returned by poe.ninja. Mirror prices may be unavailable in
leagues where poe.ninja does not list a Mirror rate.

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

In the GLANCE Setup App, open **Apps → Private Apps → +** and add three images.
Replace `<MAC-LAN-IP>` with your Mac's local network address. Set each width to
`192` and refresh interval to `300` seconds:

- `http://<MAC-LAN-IP>:8767/exalted.png?league=CURRENT`
- `http://<MAC-LAN-IP>:8767/chaos.png?league=CURRENT`
- `http://<MAC-LAN-IP>:8767/mirror.png?league=CURRENT`

Use `league=STANDARD` in each URL to show Standard league rates instead. The
Mirror page displays an unavailable message if poe.ninja has no Standard
Mirror listing. Each image is a separate private app, so the Glance Scroll can
cycle between the three rates.
