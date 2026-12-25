from __future__ import annotations

import logging
import os
import struct
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


APP_DIR = Path(__file__).resolve().parent
GDN = Path(sys.prefix) / "bin" / "gdn"
PAGES = {"/exalted.png": 1, "/chaos.png": 2, "/mirror.png": 3}
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8767"))
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class ImageHandler(BaseHTTPRequestHandler):
    def _error(self, status: int, message: str) -> None:
        body = (message + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        page = PAGES.get(parsed.path)
        if page is None:
            self._error(404, "Unknown image")
            return

        query = parse_qs(parsed.query, keep_blank_values=True)
        leagues = query.get("league", ["CURRENT"])
        if len(leagues) != 1:
            self._error(400, "Choose one league: CURRENT or STANDARD")
            return
        league = leagues[0].strip().upper()
        if league not in ("CURRENT", "STANDARD"):
            self._error(400, "Choose a league: CURRENT or STANDARD")
            return
        if not GDN.is_file():
            logging.error("GDN executable not found at %s", GDN)
            self._error(503, "GDN renderer is unavailable")
            return

        try:
            with tempfile.TemporaryDirectory(prefix="poe-exchange-image-") as temp_dir:
                output = Path(temp_dir) / "image.png"
                result = subprocess.run(
                    [
                        str(GDN), "render", str(APP_DIR),
                        "--page", str(page),
                        "--input", f"league={league}",
                        "--out", str(output),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=45,
                    check=False,
                )
                if result.returncode != 0:
                    logging.error(
                        "GDN render failed for page %s (exit %s): %s",
                        page,
                        result.returncode,
                        (result.stderr or result.stdout).strip(),
                    )
                    self._error(503, "Image render failed; check the server log")
                    return
                image = output.read_bytes()
        except subprocess.TimeoutExpired:
            logging.exception("GDN render timed out for page %s", page)
            self._error(504, "Image render timed out")
            return
        except OSError:
            logging.exception("Could not read the rendered image for page %s", page)
            self._error(503, "Rendered image is unavailable")
            return

        if len(image) < 24 or not image.startswith(PNG_SIGNATURE):
            logging.error("GDN returned an invalid PNG for page %s", page)
            self._error(502, "Renderer returned an invalid PNG")
            return
        width, height = struct.unpack(">II", image[16:24])
        if width > 192 or height != 32:
            logging.error("Unexpected image size for page %s: %sx%s", page, width, height)
            self._error(502, "Renderer returned an unsupported image size")
            return

        self.send_response(200)
        self.send_header("Content-Type", "image/png")
        self.send_header("Content-Length", str(len(image)))
        self.send_header("Cache-Control", "public, max-age=300")
        self.end_headers()
        self.wfile.write(image)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), ImageHandler)
    print(f"PoE 2 private-app images listening on {HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
