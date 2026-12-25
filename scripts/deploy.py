"""Publish Reader HTML pages via explicit FTPS and verify their HTTPS bytes."""
import ftplib
import io
import os
from pathlib import Path
import re
import ssl
import sys
import time
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://reader.maschavandeweer.nl/"
# Explicit allowlist: never upload source, configuration or personal files.
PAGES = ("fun.html", "obsidian-updates.html", "readwise-updates.html", "drafts-updates.html", "obsidian.html", "readwise.html", "drafts.html", "tools-updates-drie-jaar.html", "tools-updates-laatste-maand.html", "tools.html", "index.html")


def settings():
    names = ("ANTAGONIST_FTP_HOST", "ANTAGONIST_FTP_DIR",
             "ANTAGONIST_FTP_USER", "ANTAGONIST_FTP_PASSWORD")
    missing = [name for name in names if not os.environ.get(name)]
    if missing:
        raise ValueError("Missing GitHub variables/secrets: " + ", ".join(missing))
    host, directory, user, password = (os.environ[name] for name in names)
    if not re.fullmatch(r"s\d+\.webhostingserver\.nl", host):
        raise ValueError("Use the confirmed Antagonist server hostname.")
    if (".." in directory.split("/")
            or any(ord(c) < 32 for c in directory + user + host)):
        raise ValueError("Invalid FTP path or account setting.")
    return host, directory, user, password


def fetch(relative):
    url = SITE + relative
    request = Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "Reader-publicatie/1"})
    with urlopen(request, timeout=30, context=ssl.create_default_context()) as response:
        final = urlparse(response.url)
        if final.scheme != "https" or final.hostname != "reader.maschavandeweer.nl":
            raise ValueError("The public URL redirected outside the Reader site.")
        return response.read()


def verify_live(expected, token, filename=""):
    for attempt in range(6):
        try:
            if fetch(filename + "?reader_publicatie=" + token) == expected:
                print("Verified live page: " + SITE + filename)
                return
        except (URLError, OSError):
            pass
        if attempt < 5:
            time.sleep(5)
    raise RuntimeError("Upload finished, but the live page does not match. Check the document root, DNS and HTTPS; do not repeat the upload without investigating.")


def publish():
    host, directory, user, password = settings()
    contents = {name: (ROOT / name).read_bytes() for name in PAGES}
    content = contents["index.html"]
    if b'<!-- EDITION_DATA -->' in content or b'id="edition-data"' not in content:
        raise ValueError("Build index.html before publishing.")
    token = uuid4().hex
    probe_name = "reader-target-check-" + token + ".txt"
    staged = {name: "reader-" + token + "-" + name + ".tmp" for name in PAGES}
    probe = token.encode("ascii")
    with ftplib.FTP_TLS(context=ssl.create_default_context(), timeout=30) as ftp:
        ftp.connect(host, 21)
        ftp.login(user, password)
        ftp.prot_p()
        ftp.cwd(directory)  # Never create or guess a destination directory.
        # Prove this FTP directory really serves the requested HTTPS subdomain
        # before touching index.html. Delete only our own temporary probe.
        ftp.storbinary("STOR " + probe_name, io.BytesIO(probe))
        try:
            if fetch(probe_name) != probe:
                raise ValueError("FTP directory does not match the Reader document root. Homepage unchanged.")
        finally:
            ftp.delete(probe_name)
        try:
            # Verify every staged page before changing any public filename.
            for name in PAGES:
                ftp.storbinary("STOR " + staged[name], io.BytesIO(contents[name]))
                received = io.BytesIO()
                ftp.retrbinary("RETR " + staged[name], received.write)
                if received.getvalue() != contents[name]:
                    raise ValueError("FTPS readback differs. Public pages unchanged.")
            # Publish destinations first; add homepage navigation last.
            for name in PAGES:
                ftp.rename(staged[name], name)
        finally:
            # Only remove temporary files created by this run.
            for temporary in staged.values():
                try:
                    ftp.delete(temporary)
                except ftplib.all_errors:
                    pass
    for name in PAGES:
        verify_live(contents[name], token, "" if name == "index.html" else name)


if __name__ == "__main__":
    try:
        publish()
    except Exception as error:
        print("Reader publication failed: " + str(error), file=sys.stderr)
        sys.exit(1)
