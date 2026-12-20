#!/usr/bin/python3
"""Desktop window for a sloppack web demo.

Serves the built page on 127.0.0.1 (inside the sandbox only) and shows it in a WebKit view. Links to
other sites open in the browser; "Save SVG" asks where to save through the file chooser portal.
Usage: sloppack-demo.py APP_ID TITLE SITE_DIRECTORY
"""

import functools
import http.server
import os
from pathlib import Path
import sys
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit", "6.0")
from gi.repository import GLib, Gtk, WebKit  # noqa: E402

APP_ID, TITLE, ROOT = sys.argv[1:4]
TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
         ".html": "text/html", ".png": "image/png", ".wasm": "application/wasm", ".json": "application/json"}


class Files(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, **TYPES}

    def log_message(self, *args):
        pass


def serve():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Files, directory=ROOT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d/" % server.server_address[1]


def save_download(session, download, window):
    def decide(download, suggested):
        # A GTK file chooser requires a portal request. Some desktop portal
        # backends reject chooser requests from these web-view sandboxes, which
        # leaves the download stuck. Flatpak grants only the Downloads folder.
        folder = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
        folder = folder or os.path.expanduser("~/Downloads")
        try:
            Path(folder).mkdir(parents=True, exist_ok=True)
            filename = Path(suggested or f"{APP_ID}.svg").name
            target = Path(folder) / filename
            stem, suffix = target.stem, target.suffix
            counter = 1
            while target.exists():
                target = Path(folder) / f"{stem}-{counter}{suffix}"
                counter += 1
            download.set_destination(str(target))
        except (OSError, GLib.Error) as error:
            print(f"Could not save download: {error}", file=sys.stderr)
            download.cancel()
        return True

    download.connect("decide-destination", decide)


def keep_inside(view, decision, kind, base, window):
    if kind not in (WebKit.PolicyDecisionType.NAVIGATION_ACTION, WebKit.PolicyDecisionType.NEW_WINDOW_ACTION):
        return False
    uri = decision.get_navigation_action().get_request().get_uri()
    if uri.startswith((base, "blob:", "about:", "data:")):
        return False
    decision.ignore()
    Gtk.UriLauncher.new(uri).launch(window, None, None)
    return True


def activate(app, base):
    window = Gtk.ApplicationWindow(application=app, title=TITLE, default_width=780, default_height=660)
    view = WebKit.WebView()
    view.get_network_session().connect("download-started", save_download, window)
    view.connect("decide-policy", keep_inside, base, window)
    view.load_uri(base)
    window.set_child(view)
    window.present()


if __name__ == "__main__":
    app = Gtk.Application(application_id=APP_ID)
    app.connect("activate", activate, serve())
    sys.exit(app.run(sys.argv[:1]))
