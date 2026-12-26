"""Scan the repository for things that must never be published.

Checks every tracked text file for:
  - API keys and tokens (OpenAI/Anthropic-style, GitHub, AWS, Slack, Google, private keys)
  - private IP addresses (10.x, 172.16-31.x, 192.168.x) outside the allow list
  - e-mail addresses outside reserved example domains
  - passwords written into configuration

Usage:  python3 meta/scripts/leak_scan.py [--extra-patterns FILE]
  --extra-patterns  optional file with one regular expression per line (case-insensitive),
                    for names that must not appear but cannot be listed in a public repo.
                    Keep that file outside the repository.
Allowed exceptions: meta/leak-allow.txt (one exact string per line; documented examples only).
Exit code 1 when something is found.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT_SUFFIXES = {".md", ".qmd", ".py", ".yml", ".yaml", ".json", ".jsonl", ".txt", ".toml", ".sh", ".lua",
                 ".typ", ".js", ".css", ".scss", ".html", ".csv", ".conf", ".example", ".cfg", ".ini", ""}
SKIP_DIRS = {".git", "_site", "_build", ".quarto", "__pycache__", ".venv", "node_modules"}
SKIP_FILES = {"meta/scripts/leak_scan.py", "meta/leak-allow.txt", "meta/tests/test_build_scripts.py"}

RULES: list[tuple[str, re.Pattern]] = [
    ("api-key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("aws-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("google-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    # network addresses (x.x.x.0) and CIDR ranges are teaching examples, single hosts are not
    ("private-ip", re.compile(r"\b(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.(?!0\b)\d{1,3}\b(?!/\d)")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    # a literal value with letters and digits; variable names, env lookups and placeholders pass
    ("password", re.compile(r"(?i)\b(?:password|passwd|pwd|secret)\s*[:=]\s*[\"']?(?![<{$*]|changeme|change-me|example|your|xxx|test-only)(?=[^\s\"'#(\[]*\d)(?=[^\s\"'#(\[]*[a-z])[^\s\"'#(\[,]{6,}(?![(\[])")),
]
SAFE_EMAIL_DOMAINS = re.compile(r"@(?:[\w.-]+\.)?(?:example\.(?:com|org|net)|example|test|invalid|localhost|northwind\.test|anthropic\.com)$", re.I)


def tracked_files() -> list[Path]:
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        files = [ROOT / l for l in out.splitlines() if l]
    except (subprocess.CalledProcessError, FileNotFoundError):
        files = [p for p in ROOT.rglob("*") if p.is_file()]
    result = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts) or rel in SKIP_FILES:
            continue
        if p.suffix.lower() in TEXT_SUFFIXES and p.is_file():
            result.append(p)
    return result


def scan(files: list[Path], extra: list[re.Pattern], allow: set[str]) -> list[str]:
    findings = []
    rules = RULES + [("private-name", r) for r in extra]
    for p in files:
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = p.relative_to(ROOT).as_posix()
        for n, line in enumerate(text.splitlines(), 1):
            for name, rx in rules:
                for m in rx.finditer(line):
                    hit = m.group(0)
                    if hit in allow:
                        continue
                    if name == "email" and SAFE_EMAIL_DOMAINS.search(hit):
                        continue
                    shown = hit if name != "private-name" else hit[:2] + "…"
                    findings.append(f"{rel}:{n}: {name}: {shown}")
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra-patterns", type=Path)
    args = ap.parse_args()
    extra = []
    if args.extra_patterns:
        extra = [re.compile(l.strip(), re.I) for l in args.extra_patterns.read_text().splitlines() if l.strip() and not l.startswith("#")]
    allow_file = ROOT / "meta" / "leak-allow.txt"
    allow = {l.rstrip("\n") for l in allow_file.read_text().splitlines() if l.strip() and not l.startswith("#")} if allow_file.exists() else set()
    files = tracked_files()
    findings = scan(files, extra, allow)
    for f in findings:
        print(f)
    print(f"leak_scan: {len(files)} files, {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
