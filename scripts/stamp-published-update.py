"""Stamp the homepage using the prior public site's content fingerprint.

The fingerprint covers all published site inputs (pages, config, styling, and
public resources). It deliberately excludes transient Quarto output, Git data,
and administrative documentation. The previous deployed homepage is the
authoritative record of the last publication timestamp.
"""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "_site" / "index.html"
MARKER = re.compile(r'<p id="site-updated" class="site-updated" data-content-sha256="([0-9a-f]*)">Updated on: ([^<]*)</p>')
STAMP = re.compile(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2} UTC')


def fingerprint():
    files = {ROOT / "_quarto.yml", ROOT / "CNAME"}
    for pattern in ("*.qmd", "*.css", "*.html", "*.js"):
        files.update(ROOT.glob(pattern))
    for directory in ("assets", "publications"):
        files.update(p for p in (ROOT / directory).rglob("*") if p.is_file())
    h = sha256()
    for p in sorted(files):
        if not p.is_file() or p.name == ".DS_Store":
            continue
        name = p.relative_to(ROOT).as_posix().encode()
        h.update(len(name).to_bytes(8, "big"))
        h.update(name)
        h.update(sha256(p.read_bytes()).digest())
    return h.hexdigest()


def live_homepage(url):
    # A fresh public GET is needed to avoid carrying forward a stale stamp.
    for attempt in range(3):
        try:
            request = Request(url + ("&" if "?" in url else "?") + "stamp-check=" + str(time.time_ns()),
                              headers={"Cache-Control": "no-cache", "User-Agent": "Menagerie publication check"})
            with urlopen(request, timeout=20) as response:
                return response.read().decode("utf-8")
        except (OSError, UnicodeError) as exc:
            if attempt == 2:
                raise RuntimeError("Cannot read prior published homepage; refusing to reset the timestamp") from exc
            time.sleep(3)


def main():
    parser = ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--previous-url", help="Live homepage from the previous deployment")
    source.add_argument("--previous-html", type=Path, help="Saved homepage for local testing")
    args = parser.parse_args()
    old = live_homepage(args.previous_url) if args.previous_url else args.previous_html.read_text(encoding="utf-8")
    digest = fingerprint()
    prior = MARKER.search(old)
    if prior and prior.group(1) == digest:
        stamp = prior.group(2)
        if not STAMP.fullmatch(stamp):
            raise RuntimeError("Previous publication timestamp has an invalid format")
        action = "unchanged; retained timestamp"
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        action = "published content changed; new timestamp"
    page = HOME.read_text(encoding="utf-8")
    if len(MARKER.findall(page)) != 1:
        raise RuntimeError("Expected exactly one publication timestamp placeholder")
    replacement = f'<p id="site-updated" class="site-updated" data-content-sha256="{digest}">Updated on: {stamp}</p>'
    HOME.write_text(MARKER.sub(replacement, page, count=1), encoding="utf-8")
    print(f"{action}: {stamp}")


if __name__ == "__main__":
    main()
