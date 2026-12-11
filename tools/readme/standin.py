"""A local stand-in for the two WiGLE API calls wigle_vault.py makes, for the README recording.

It listens on 127.0.0.1 only and serves made-up uploads: the transaction ids, sizes and every CSV row
are invented here. Nothing in it comes from a real WiGLE account, and nothing leaves this computer.

  GET /api/v2/file/transactions?pagestart=N&pageend=M   -> {"success": true, "results": [...]}
  GET /api/v2/file/csv/<transid>                         -> a WigleWifi-1.4 CSV of the listed size

Both want an "Authorization: Basic ..." header, as WiGLE does, and answer 401 without one.
record_run.py starts this in a thread; every request is noted in .log for the README tiles.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

# Made-up uploads, newest first (the order WiGLE lists them in): (transaction id, size in bytes).
UPLOADS = [
    ("20251018-00417", 2_412_887),
    ("20251011-00392", 868_204),
    ("20250927-01108", 5_930_112),
    ("20250906-00771", 412_650),
    ("20250815-00233", 118_734_009),   # a long road trip in one file
    ("20250802-01560", 3_377_420),
    ("20250719-00048", 64_318),
    ("20250704-00915", 9_104_556),
    ("20250621-00127", 1_245_870),
    ("20250607-00664", 731_002),
    ("20250524-00381", 27_650_331),
    ("20250510-00902", 918),
    ("20250426-00156", 4_816_225),
    ("20250412-00730", 1_903_447),
]
SIZES = dict(UPLOADS)

HEAD = (b"WigleWifi-1.4,appRelease=stand-in,model=stand-in,release=0,device=stand-in,display=stand-in,"
        b"board=stand-in,brand=stand-in\n"
        b"MAC,SSID,AuthMode,FirstSeen,Channel,RSSI,CurrentLatitude,CurrentLongitude,AltitudeMeters,"
        b"AccuracyMeters,Type\n")


def _rows():
    """About 64 KB of invented rows: locally administered MACs, points beside 0 N 0 E."""
    out, n = [], 0
    while sum(map(len, out)) < 65536:
        n += 1
        out.append(("02:00:5E:%02X:%02X:%02X,standin-%04d,[WPA2-PSK-CCMP][ESS],2025-01-01 00:%02d:%02d,%d,%d,"
                    "0.%06d,0.%06d,0,5,WIFI\n" % (n >> 16 & 255, n >> 8 & 255, n & 255, n, n // 60 % 60, n % 60,
                                                  (1, 6, 11)[n % 3], -40 - n % 50, n * 37 % 9000, n * 53 % 9000)
                    ).encode())
    return b"".join(out)


BLOCK = _rows()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    log = []            # filled per request: {"t", "line", "auth", "agent", "status"}
    t0 = time.monotonic()

    def log_message(self, *a):   # keep the console quiet
        pass

    def _note(self, status):
        auth = self.headers.get("Authorization", "")
        Handler.log.append({"t": round(time.monotonic() - Handler.t0, 3), "line": self.requestline, "status": status,
                            "auth": "Basic (token)" if auth.startswith("Basic ") else "(none)",
                            "agent": self.headers.get("User-Agent", "")})

    def _send(self, status, body, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlsplit(self.path)
        if not self.headers.get("Authorization", "").startswith("Basic "):
            self._note(401)
            return self._send(401, b'{"success": false, "message": "Not authorized"}', "application/json")
        if u.path == "/api/v2/file/transactions":
            q = parse_qs(u.query)
            a, b = int(q.get("pagestart", ["0"])[0]), int(q.get("pageend", ["100"])[0])
            res = [{"transid": t, "fileName": t + ".csv", "fileSize": s, "status": "D", "percentDone": 100}
                   for t, s in UPLOADS[a:b]]
            self._note(200)
            return self._send(200, json.dumps({"success": True, "results": res}).encode(), "application/json")
        if u.path.startswith("/api/v2/file/csv/"):
            size = SIZES.get(u.path.rsplit("/", 1)[1])
            if size is None:
                self._note(404)
                return self._send(404, b"not found", "text/plain")
            self._note(200)
            self.send_response(200)
            self.send_header("Content-Type", "text/csv")
            self.send_header("Content-Length", str(size))
            self.end_headers()
            head = HEAD[:size]
            self.wfile.write(head)
            left = size - len(head)
            while left > 0:
                part = BLOCK[:left]
                self.wfile.write(part)
                left -= len(part)
            return
        self._note(404)
        self._send(404, b"not found", "text/plain")


def start():
    """Start the stand-in on a free port of 127.0.0.1. Returns (server, base url)."""
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    Handler.log.clear()
    Handler.t0 = time.monotonic()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d" % srv.server_address[1]
