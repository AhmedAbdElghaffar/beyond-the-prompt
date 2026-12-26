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

echo "== pdf"
QUARTO="$QUARTO" python3 meta/scripts/build_pdf.py

echo "== done: _site/ and _site/downloads/Beyond-the-Prompt.pdf"
