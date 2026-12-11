#!/usr/bin/env python3
"""Kokon Musik – Desktop-App für ACE Music V1 Flash.

Startet den kleinen Webserver aus server.py auf einem freien Port, sucht den
acemusic-Dienst (Ports 23765–23784) und startet ihn, falls er nicht läuft und
das Programm `acemusic` gefunden wird. Dann öffnet sich ein eigenes Fenster
(pywebview). Ohne pywebview öffnet sich stattdessen der Browser.
"""
import json, os, shutil, socket, subprocess, sys, threading, time, urllib.request, webbrowser

import server

if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)  # Meldungen sofort zeigen, auch im gebauten Programm

APP_NAME = "Kokon Musik"


def find_service():
    """Adresse eines laufenden acemusic-Dienstes, sonst None."""
    for port in range(23765, 23785):
        url = f"http://127.0.0.1:{port}"
        try:
            with urllib.request.urlopen(url + "/api/identity", timeout=0.4) as r:
                if json.load(r).get("service") == "acemusic":
                    return url
        except Exception:
            continue
    return None


def find_cli():
    """Pfad zum Programm `acemusic`. Apps auf dem Mac sehen den PATH der Shell nicht, daher auch die üblichen Orte."""
    if os.environ.get("ACEMUSIC_BIN"):
        return os.environ["ACEMUSIC_BIN"]
    found = shutil.which("acemusic")
    if found:
        return found
    home = os.path.expanduser("~")
    candidates = [
        os.path.join(home, ".local", "bin", "acemusic"),
        os.path.join(home, ".acemusic", "bin", "acemusic"),
        "/opt/homebrew/bin/acemusic",
        "/usr/local/bin/acemusic",
        "/Applications/acemusic.app/Contents/MacOS/acemusic",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "acemusic", "acemusic.exe"),
        os.path.join(home, ".local", "bin", "acemusic.exe"),
    ]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def ensure_service():
    """Im Hintergrund: Dienst finden oder starten und server.ACE darauf zeigen lassen."""
    url = find_service()
    if not url:
        cli = find_cli()
        if not cli:
            print("acemusic nicht gefunden: die App läuft im Demo-Modus, bis der Dienst gestartet ist.")
            return
        print(f"Starte acemusic-Dienst: {cli} service start")
        flags = {"creationflags": 0x08000000} if os.name == "nt" else {"start_new_session": True}  # ohne Konsolenfenster
        try:
            subprocess.Popen([cli, "service", "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **flags)
        except OSError as e:
            print("Konnte acemusic nicht starten:", e)
            return
        for _ in range(120):  # bis zu 2 Minuten auf den Port warten
            time.sleep(1)
            url = find_service()
            if url:
                break
    if url:
        server.ACE = url
        print("acemusic unter", url)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    lan = "--lan" in sys.argv
    port = 8765 if lan else free_port()
    srv = server.Server(("0.0.0.0" if lan else "127.0.0.1", port), server.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/"
    if lan:
        print(f"Im WLAN erreichbar: http://{server.lan_ip()}:{port}")

    # Dienst zuerst kurz suchen, damit die Seite beim Öffnen schon verbunden ist
    found = find_service()
    if found:
        server.ACE = found
    else:
        threading.Thread(target=ensure_service, daemon=True).start()

    try:
        import webview
    except ImportError:
        webbrowser.open(url)
        print(f"{APP_NAME} läuft unter {url} (Strg+C beendet)")
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            return
    webview.settings["ALLOW_DOWNLOADS"] = True
    webview.create_window(APP_NAME, url, width=1280, height=840, min_size=(420, 640), background_color="#F4F4F4")
    webview.start()


if __name__ == "__main__":
    main()
