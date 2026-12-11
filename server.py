#!/usr/bin/env python3
"""Kokon – kleine Weboberfläche für ACE Music V1 Flash.

Liefert index.html aus und leitet /api/* und /examples.json an den lokalen
acemusic-Dienst weiter (Standard http://127.0.0.1:23765). Nur Python-Standardbibliothek.

Für die Desktop-App siehe app.py. Ohne App:

  python server.py                 # nur auf diesem Rechner: http://127.0.0.1:8765
  python server.py --lan           # auch für Handy/Tablet im selben WLAN
  python server.py --ace http://127.0.0.1:23766 --port 9000
"""
import argparse, http.server, os, socket, socketserver, sys, urllib.error, urllib.request, webbrowser

# Im gebauten App-Paket (PyInstaller) liegen die Dateien unter sys._MEIPASS.
ROOT = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "web")
FILES = {"/": ("index.html", "text/html; charset=utf-8"),
         "/index.html": ("index.html", "text/html; charset=utf-8"),
         "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
         "/icon.svg": ("icon.svg", "image/svg+xml"),
         "/icon-192.png": ("icon-192.png", "image/png"),
         "/icon-512.png": ("icon-512.png", "image/png")}
ACE = "http://127.0.0.1:23765"
HOP = {"connection", "keep-alive", "transfer-encoding", "upgrade", "proxy-connection", "te", "trailer", "host", "content-length"}


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        if "/events" not in self.path and "/pcm" not in self.path:
            sys.stderr.write("%s %s\n" % (self.command, self.path))

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in FILES:
            name, ctype = FILES[path]
            with open(os.path.join(HERE, name), "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(body)
        elif path.startswith("/api/") or path == "/examples.json":
            self.proxy()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path.startswith("/api/"):
            self.proxy()
        else:
            self.send_error(404)

    def proxy(self):
        n = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(n) if n else (b"" if self.command == "POST" else None)
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        req = urllib.request.Request(ACE + self.path, data=data, headers=headers, method=self.command)
        try:
            reply = urllib.request.urlopen(req, timeout=600)
        except urllib.error.HTTPError as e:
            reply = e
        except (urllib.error.URLError, OSError):
            body = b'{"error": "acemusic-Dienst nicht erreichbar. Starte ihn mit: acemusic service start"}'
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        with reply:
            self.send_response(reply.status if hasattr(reply, "status") else reply.code)
            for k, v in reply.headers.items():
                if k.lower() not in HOP:
                    self.send_header(k, v)
            length = reply.headers.get("Content-Length")
            if length is not None:
                self.send_header("Content-Length", length)
                self.end_headers()
                while chunk := reply.read(65536):
                    self.wfile.write(chunk)
            else:  # unbekannte Länge: chunked weiterreichen
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                while chunk := reply.read(65536):
                    self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                self.wfile.write(b"0\r\n\r\n")


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "IP-dieses-Rechners"


def main():
    global ACE
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--ace", default=os.environ.get("ACE_URL", ACE), help="Adresse des acemusic-Dienstes")
    p.add_argument("--lan", action="store_true", help="auch im lokalen Netz erreichbar machen (z. B. fürs Android-Handy)")
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args()
    ACE = a.ace.rstrip("/")
    host = "0.0.0.0" if a.lan else "127.0.0.1"
    srv = Server((host, a.port), Handler)
    url = f"http://127.0.0.1:{a.port}"
    print(f"Kokon läuft: {url}  →  acemusic unter {ACE}")
    if a.lan:
        print(f"Im WLAN (z. B. Android): http://{lan_ip()}:{a.port}  (kein Passwort: nur in vertrauenswürdigen Netzen nutzen)")
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
