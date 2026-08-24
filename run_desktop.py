"""
Desktop launcher for StorePOS.

This is what gets turned into the installable .exe / AppImage with PyInstaller.
It starts the Django app on a local port using waitress (a small, steady,
pure-Python production web server — better suited to this than Django's own
'runserver'), then opens a native desktop window pointed at it with pywebview.
No browser address bar, no internet connection required — it only ever talks
to itself on 127.0.0.1 (this same computer).

Run it directly during development too:
    python run_desktop.py
"""
import glob
import os
import socket
import sys
import threading
import time

# On Linux, pywebview's window needs 'gi' (PyGObject) — the Python bindings
# for GTK/WebKit. This is a *system* package (installed via apt, tied to
# GTK's C libraries) — it isn't on PyPI and can't be safely bundled into a
# portable executable. Both a virtualenv and a PyInstaller-frozen exe run an
# *isolated* Python that can't see system packages by default, so we add the
# system site-packages folder here, before anything tries to import gi.
if sys.platform.startswith('linux'):
    for _path in glob.glob('/usr/lib/python3*/dist-packages'):
        if _path not in sys.path:
            sys.path.append(_path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'storepos.settings')

import django  # noqa: E402

django.setup()

# Django's INSTALLED_APPS only reference these by string, so PyInstaller's
# static analysis can't "see" them on its own. Importing them directly here
# forces PyInstaller to bundle every app module into the packaged .exe.
import accounts.apps, accounts.views, accounts.urls, accounts.models, accounts.forms, accounts.decorators  # noqa: E401,F401
import inventory.apps, inventory.views, inventory.urls, inventory.models, inventory.forms, inventory.admin  # noqa: E401,F401
import sales.apps, sales.views, sales.urls, sales.models, sales.admin  # noqa: E401,F401
import dashboard.apps, dashboard.views, dashboard.urls, dashboard.models, dashboard.forms, dashboard.admin  # noqa: E401,F401

import webview  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402
from waitress import serve  # noqa: E402


def _free_local_port() -> int:
    """Ask the OS for any free local port instead of hardcoding one."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def _run_server(port: int) -> None:
    application = get_wsgi_application()
    serve(application, host='127.0.0.1', port=port, threads=8)


def main() -> None:
    # Brings the database up to date on every launch — covers the very first
    # run on a new till, AND picking up new migrations after you ship an update.
    call_command('migrate', interactive=False, verbosity=0)

    port = _free_local_port()
    threading.Thread(target=_run_server, args=(port,), daemon=True).start()
    time.sleep(0.6)  # tiny head start so the window doesn't load before the server's ready

    webview.create_window(
        'StorePOS',
        f'http://127.0.0.1:{port}/',
        width=1320, height=860, min_size=(1024, 640),
    )
    webview.start()


if __name__ == '__main__':
    main()
