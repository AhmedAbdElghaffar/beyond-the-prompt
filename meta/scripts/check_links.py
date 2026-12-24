"""Check every link in the built website (_site/), offline.

- Links between pages and to assets must point to files that exist in _site/.
- Links into this repository on GitHub (https://github.com/<repo>/blob|tree/main/<path>)
  must point to files or folders that exist in the repository.
External sites are not fetched (that would make CI flaky).

Usage (after building):  python3 meta/scripts/check_links.py
Exit code 1 when a link is broken.
"""
from __future__ import annotations

import os
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "_site"
REPO = os.environ.get("BTP_REPO") or os.environ.get("GITHUB_REPOSITORY") or "AhmedAbdElghaffar/beyond-the-prompt"
GH = re.compile(rf"^https://github\.com/{re.escape(REPO)}/(?:blob|tree)/main/(.*)$")
ATTR = re.compile(r'(?:href|src)="([^"]+)"')


def main() -> int:
    if not SITE.exists():
        print("check_links: _site/ not found, build first", file=sys.stderr)
        return 2
    broken, checked = [], 0
    for page in sorted(SITE.rglob("*.html")):
        html = page.read_text(encoding="utf-8", errors="replace")
        for url in set(ATTR.findall(html)):
            url = url.replace("&amp;", "&")
            m = GH.match(url)
            if m:
                checked += 1
                rel = urllib.parse.unquote(m.group(1).split("#")[0]).rstrip("/")
                if not (ROOT / rel).exists():
                    broken.append(f"{page.relative_to(SITE)} -> {url}")
                continue
            if re.match(r"^(?:[a-z]+:|#|//)", url, re.I):
                continue
            checked += 1
            target = urllib.parse.unquote(url.split("#")[0].split("?")[0])
            if target and not (page.parent / target).exists():
                broken.append(f"{page.relative_to(SITE)} -> {url}")
    for b in broken:
        print("BROKEN", b)
    print(f"check_links: {checked} links checked, {len(broken)} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
