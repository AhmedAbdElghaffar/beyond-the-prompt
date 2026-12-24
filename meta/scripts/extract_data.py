"""Generate the website data files from the book appendices.

Reads:
  book/Appendix-A-Role-Guide.md     (A.3 chapters by role, A.4 hours, A.5 study paths)
  book/Appendix-B-Time-Tracks.md    (B.2-B.4 week-by-week calendars)
  book/Appendix-E-Self-Assessment.md (question bank)
Writes:
  site/data/roles.json
  site/data/assessment.json

Run from the repository root:  python3 meta/scripts/extract_data.py
Quarto runs it automatically before each render (see _quarto.yml, pre-render).
The script fails loudly when an appendix no longer matches the expected format,
so a broken table is caught in CI instead of producing an empty web page.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROLES = ["AIE", "SYS", "FDE", "PO"]
ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "book"
OUT = ROOT / "site" / "data"

MARKS = {"●": "full", "◐": "core", "○": "skim"}


class FormatError(ValueError):
    pass


def section(text: str, heading_prefix: str) -> str:
    """Return the body of the '## <heading_prefix>...' section."""
    m = re.search(rf"^## {re.escape(heading_prefix)}.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise FormatError(f"section '## {heading_prefix}' not found")
    return m.group(1)


def table_rows(body: str) -> list[list[str]]:
    """Rows of the first Markdown table in body, header and separator removed."""
    lines = [l.strip() for l in body.splitlines() if l.strip().startswith("|")]
    if len(lines) < 3:
        raise FormatError("table not found")
    rows = []
    for l in lines[2:]:
        rows.append([c.strip() for c in l.strip("|").split("|")])
    return rows


def plain(s: str) -> str:
    return re.sub(r"\*\*(.*?)\*\*", r"\1", s).strip()


def chapter_numbers(label: str) -> list[int]:
    """'0-1' -> [0, 1]; '7' -> [7]; '0 How to use' -> [0]."""
    m = re.match(r"(\d+)(?:-(\d+))?", label.strip())
    if not m:
        raise FormatError(f"no chapter number in '{label}'")
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    return list(range(a, b + 1))


def parse_roles(a_text: str, b_text: str) -> dict:
    chapters = []
    for row in table_rows(section(a_text, "A.3")):
        if len(row) != 5:
            raise FormatError(f"A.3 row has {len(row)} cells: {row}")
        label = row[0]
        num = chapter_numbers(label)[0]
        entry = {"number": num, "title": re.sub(r"^\d+\s*", "", label), "roles": {}}
        for role, cell in zip(ROLES, row[1:]):
            mark = cell[:1]
            if mark not in MARKS:
                raise FormatError(f"A.3 unknown mark '{cell}' for chapter {num}")
            note = cell[1:].strip().strip("()").strip()
            entry["roles"][role] = {"mode": MARKS[mark], "note": note}
        chapters.append(entry)

    hours: dict[int, dict[str, float]] = {}
    totals = {}
    for row in table_rows(section(a_text, "A.4")):
        label = plain(row[0])
        values = [plain(c).lstrip("~") for c in row[1:]]
        if label.lower() == "total":
            totals = {r: int(v) for r, v in zip(ROLES, values)}
            continue
        nums = chapter_numbers(label)
        for n in nums:  # a shared row such as '0-1' is split evenly
            hours[n] = {r: int(v) / len(nums) for r, v in zip(ROLES, values)}
    for c in chapters:
        c["hours"] = hours.get(c["number"], {r: 0 for r in ROLES})
        files = sorted(BOOK.glob(f"{c['number']:02d}-*.md"))
        if len(files) != 1:
            raise FormatError(f"expected one book file for chapter {c['number']}, found {len(files)}")
        c["page"] = "book/" + files[0].with_suffix(".html").name
        c["labs"] = []
        for lab in sorted((ROOT / "labkit" / "labs").glob(f"lab-{c['number']:02d}-*.md")):
            h1 = next((l[2:].strip() for l in lab.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), lab.stem)
            c["labs"].append({"page": "labkit/labs/" + lab.with_suffix(".html").name, "title": h1.replace(" — ", ": ", 1)})

    paths = {}
    for m in re.finditer(r"^- \*\*(\w+) path:\*\* (.+?)\. Strength to show: (.+)$", section(a_text, "A.5"), re.M):
        steps = []
        for tok in m.group(2).split("→"):
            tok = tok.strip()
            steps.append({"chapter": int(re.match(r"\d+", tok).group()), "core_only": "◐" in tok})
        paths[m.group(1)] = {"steps": steps, "strength": m.group(3).strip()}
    if set(paths) != set(ROLES):
        raise FormatError(f"A.5 study paths found for {sorted(paths)}, expected {ROLES}")

    tracks = {}
    for key, prefix in (("standard", "B.2"), ("intensive", "B.3"), ("relaxed", "B.4")):
        body = section(b_text, prefix)
        title = re.search(rf"^## {re.escape(prefix)} (.+)$", b_text, re.M).group(1)
        weeks = []
        for row in table_rows(body):
            if len(row) != 5:
                raise FormatError(f"{prefix} row has {len(row)} cells: {row}")
            weeks.append({"week": int(row[0]), "plan": dict(zip(ROLES, row[1:]))})
        tracks[key] = {"title": title.strip(), "weeks": weeks}

    return {"roles": ROLES, "chapters": chapters, "totals": totals, "paths": paths, "tracks": tracks}


def parse_assessment(e_text: str) -> dict:
    items, seen = [], set()
    for m in re.finditer(r"^## Chapter (\d+) — (.+?)$(.*?)(?=^## |\Z)", e_text, re.M | re.S):
        chap, title, body = int(m.group(1)), m.group(2).strip(), m.group(3)
        for row in table_rows(body):
            if len(row) != 6:
                raise FormatError(f"Appendix E row has {len(row)} cells: {row}")
            iid, roles, level, question, good, proof = row
            if not re.fullmatch(r"E\d{2}-\d{2}", iid) or iid in seen:
                raise FormatError(f"bad or duplicate ID '{iid}'")
            seen.add(iid)
            rl = [r.strip() for r in roles.split(",")]
            if not set(rl) <= set(ROLES) or level not in "AUBOL" or len(level) != 1:
                raise FormatError(f"bad roles/level in {iid}")
            items.append({
                "id": iid, "chapter": chap, "chapter_title": title, "roles": rl, "level": level,
                "question": question, "points": [p.strip() for p in good.split(" ; ") if p.strip()],
                "proof": proof,
            })
    if not items:
        raise FormatError("no assessment items found")
    return {"items": items}


def main() -> int:
    a = (BOOK / "Appendix-A-Role-Guide.md").read_text(encoding="utf-8")
    b = (BOOK / "Appendix-B-Time-Tracks.md").read_text(encoding="utf-8")
    e = (BOOK / "Appendix-E-Self-Assessment.md").read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    roles = parse_roles(a, b)
    assessment = parse_assessment(e)
    (OUT / "roles.json").write_text(json.dumps(roles, ensure_ascii=False, indent=1), encoding="utf-8")
    site = {"repo": os.environ.get("BTP_REPO", "AhmedAbdElghaffar/beyond-the-prompt")}
    (OUT / "site.json").write_text(json.dumps(site), encoding="utf-8")
    (OUT / "assessment.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"extract_data: {len(roles['chapters'])} chapters, {len(assessment['items'])} assessment items")
    return 0


if __name__ == "__main__":
    sys.exit(main())
