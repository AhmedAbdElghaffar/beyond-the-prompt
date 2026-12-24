"""Tests for the website data extractor and the leak scanner (run: pytest meta/tests)."""
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "meta" / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


extract = load("extract_data")
leak = load("leak_scan")


@pytest.fixture(scope="module")
def roles():
    a = (ROOT / "book" / "Appendix-A-Role-Guide.md").read_text(encoding="utf-8")
    b = (ROOT / "book" / "Appendix-B-Time-Tracks.md").read_text(encoding="utf-8")
    return extract.parse_roles(a, b)


@pytest.fixture(scope="module")
def assessment():
    return extract.parse_assessment((ROOT / "book" / "Appendix-E-Self-Assessment.md").read_text(encoding="utf-8"))


def test_all_chapters_present(roles):
    assert [c["number"] for c in roles["chapters"]] == list(range(13))


def test_hours_add_up_to_appendix_totals(roles):
    for r in roles["roles"]:
        assert round(sum(c["hours"][r] for c in roles["chapters"])) == roles["totals"][r]


def test_every_role_has_a_path_of_existing_chapters(roles):
    numbers = {c["number"] for c in roles["chapters"]}
    for r in roles["roles"]:
        steps = [s["chapter"] for s in roles["paths"][r]["steps"]]
        assert steps and set(steps) <= numbers
        assert steps[-1] == 12  # every path ends with the interviews chapter


def test_time_tracks_have_expected_weeks(roles):
    assert {k: len(v["weeks"]) for k, v in roles["tracks"].items()} == {"standard": 8, "intensive": 6, "relaxed": 12}


def test_chapter_pages_and_labs_exist(roles):
    for c in roles["chapters"]:
        assert (ROOT / c["page"].replace(".html", ".md")).exists()
        for lab in c["labs"]:
            assert (ROOT / lab["page"].replace(".html", ".md")).exists()


def test_assessment_ids_unique_and_roles_covered(assessment):
    ids = [i["id"] for i in assessment["items"]]
    assert len(ids) == len(set(ids)) > 0
    for role in extract.ROLES:
        assert any(role in i["roles"] for i in assessment["items"])
    for i in assessment["items"]:
        assert i["points"], i["id"]


def test_bad_assessment_row_is_rejected():
    bad = "## Chapter 1 — X\n\n| ID | Roles | Level | Q | Good | Proof |\n|---|---|---|---|---|---|\n| E01-01 | AIE, CEO | U | q | a | — |\n"
    with pytest.raises(extract.FormatError):
        extract.parse_assessment(bad)


@pytest.mark.parametrize("line,expected", [
    ("key = sk-ant-api03-" + "a" * 30, True),
    ("token ghp_" + "b" * 36, True),
    ("host 192.168.4.17 is the server", True),
    ("subnet 10.0.1.0/24", False),
    ("contact ops@northwind.test", False),
    ("mail someone@realcompany.de", True),
    ('password: "Hunter2Secret"', True),
    ('SECRET = os.environ["X"]', False),
])
def test_leak_rules(tmp_path, line, expected):
    f = tmp_path / "x.md"
    f.write_text(line + "\n")
    old_root = leak.ROOT
    leak.ROOT = tmp_path
    try:
        found = leak.scan([f], [], set())
    finally:
        leak.ROOT = old_root
    assert bool(found) == expected, found
