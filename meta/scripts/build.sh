#!/usr/bin/env bash
# Build the website (_site/) and the PDF (_site/downloads/Beyond-the-Prompt.pdf).
# Usage:  bash meta/scripts/build.sh            (from the repository root)
# Env:    BTP_REPO=owner/name  (GitHub Actions sets GITHUB_REPOSITORY; used for links)
#         QUARTO=/path/to/quarto (default: quarto on PATH)
set -euo pipefail
cd "$(dirname "$0")/../.."

export BTP_REPO="${BTP_REPO:-${GITHUB_REPOSITORY:-AhmedAbdElghaffar/beyond-the-prompt}}"
export BTP_ROOT="$PWD"
QUARTO="${QUARTO:-quarto}"
owner="${BTP_REPO%%/*}"; name="${BTP_REPO#*/}"

# Repository-specific website settings (merged into _quarto.yml by the "repo" profile).
cat > _quarto-repo.yml <<YML
website:
  site-url: "https://${owner,,}.github.io/${name}/"
  repo-url: "https://github.com/${BTP_REPO}"
YML

echo "== website ($BTP_REPO)"
QUARTO_PROFILE=repo "$QUARTO" render
touch _site/.nojekyll

# The root page is only a redirect to site/index.html; give it the same link-preview
# tags so a shared root URL still shows the card (LinkedIn does not follow the redirect).
base="https://${owner,,}.github.io/${name}/"
python3 - "$base" <<'PY'
import re, sys
base = sys.argv[1]
src = open("_site/site/index.html", encoding="utf-8").read()
tags = "\n".join(re.findall(r'<meta (?:property|name)="(?:og|twitter):[^>]*>', src))
tags += f'\n<meta property="og:url" content="{base}">\n<meta property="og:type" content="website">'
html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Beyond the Prompt</title>
<link rel="canonical" href="{base}site/index.html">
{tags}
<meta http-equiv="refresh" content="0;URL='site/index.html'">
</head><body><a href="site/index.html">Beyond the Prompt</a></body></html>
"""
open("_site/index.html", "w", encoding="utf-8").write(html)
PY

echo "== pdf"
QUARTO="$QUARTO" python3 meta/scripts/build_pdf.py

echo "== done: _site/ and _site/downloads/Beyond-the-Prompt.pdf"
