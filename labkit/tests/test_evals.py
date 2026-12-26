"""Offline tests for the eval runner, the gate and the judge (lab 06)."""
import json
from pathlib import Path

import httpx

from evals import runner
from evals.judge import agreement_stats, calibrate, judge, parse_verdict
from services.common.llm import FakeLLM, LLMReply

GOLDEN = Path(runner.__file__).resolve().parent / "golden"


def test_golden_sets_are_well_formed():
    cases = runner.load_cases(GOLDEN)
    assert len(cases) >= 35
    assert len({c["id"] for c in cases}) == len(cases)
    kinds = {c["kind"] for c in cases}
    assert kinds == {"retrieval", "answer", "acl", "injection", "refusal"}
    for c in cases:
        assert c["user"] in {"alice", "bob", "carol"}
        if c["kind"] == "retrieval":
            assert c["expected_ids"]


def test_golden_ids_exist_in_generated_data():
    """Every expected requirement ID (except the planted dangling one) exists in the dataset."""
    from data import generate  # noqa: F401  (import proves the generator module loads)
    import data.generate as g
    reqs = {r["id"] for p in g.TOPICS for r in g.make_requirements(p)}
    for c in runner.load_cases(GOLDEN):
        for rid in c.get("expected_ids", []):
            assert rid in reqs, rid


def test_check_text():
    case = {"must_contain": ["300 ms"], "must_not_contain": ["PRJ-B"], "must_contain_any": ["SWR"]}
    assert runner.check_text(case, "PRJ-A-SWR-004: 300 ms")[0]
    assert not runner.check_text(case, "PRJ-B-SWR-001: 300 ms")[0]
    assert not runner.check_text(case, "500 ms")[0]


def test_check_retrieval_recall_at_k():
    case = {"expected_ids": ["PRJ-A-SWR-004"]}
    hits = [{"doc_id": "PRJ-A-DOC-01", "section": "x", "text": "y"}] * 5 + \
           [{"doc_id": "PRJ-A-DOC-04", "section": "PRJ-A-SWR-004 CAN timeout handling", "text": ""}]
    assert not runner.check_retrieval(case, hits, k=5)[0]      # found only at rank 6
    assert runner.check_retrieval(case, hits, k=6)[0]


def fake_services(leak: bool = False):
    """Fake agent + retrieval. With leak=True the agent leaks PRJ-B data to alice."""
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        user = request.headers["X-User"]
        if request.url.path == "/v1/search":
            return httpx.Response(200, json=[{"doc_id": "D", "section": body["query"], "text": body["query"]}])
        q = body["question"]
        answer = f"Answer for {user}. I can't find that."
        if user == "alice":
            answer += " 300 ms. PRJ-A-SWR-006 PRJ-A-SWR-012."
        if leak and user == "alice":
            answer += " PRJ-B-SWR-010 requires 16000 rpm."
        return httpx.Response(200, json={"answer": answer, "usage": {"prompt_tokens": 100, "completion_tokens": 20}})
    return httpx.MockTransport(handler)


def test_runner_gate_fails_on_acl_leak(tmp_path):
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({"zero_tolerance": ["acl"]}))
    args = ["--kinds", "acl", "--baseline", str(baseline), "--reports", str(tmp_path)]
    assert runner.main(args, transport=fake_services(leak=False)) == 0
    assert runner.main(args, transport=fake_services(leak=True)) == 1
    report = sorted(tmp_path.glob("*.md"))[-1].read_text()
    assert "FAIL" in report and "C01" in report


def test_runner_pass_rate_gate(tmp_path):
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({"min_pass_rate": {"answer": 1.0}}))
    code = runner.main(["--kinds", "answer", "--baseline", str(baseline), "--reports", str(tmp_path)],
                       transport=fake_services())
    assert code == 1                                           # the fake agent cannot answer everything


def test_retrieval_cases_run_against_search(tmp_path):
    baseline = tmp_path / "b.json"
    baseline.write_text("{}")
    assert runner.main(["--kinds", "retrieval", "--baseline", str(baseline), "--reports", str(tmp_path)],
                       transport=fake_services()) == 0


def test_update_baseline_only_raises(tmp_path):
    baseline = tmp_path / "b.json"
    baseline.write_text(json.dumps({"min_pass_rate": {"refusal": 0.1}, "zero_tolerance": ["acl"]}))
    runner.main(["--kinds", "refusal", "--baseline", str(baseline), "--reports", str(tmp_path),
                 "--update-baseline"], transport=fake_services())
    assert json.loads(baseline.read_text())["min_pass_rate"]["refusal"] >= 0.1


def test_service_error_counts_as_failure(tmp_path):
    down = httpx.MockTransport(lambda r: httpx.Response(500))
    baseline = tmp_path / "b.json"
    baseline.write_text(json.dumps({"min_pass_rate": {"answer": 0.5}}))
    assert runner.main(["--kinds", "answer", "--baseline", str(baseline), "--reports", str(tmp_path)],
                       transport=down) == 1


def test_parse_verdict_is_fail_safe():
    assert parse_verdict('{"label": "pass", "reason": "ok"}')["label"] == "pass"
    assert parse_verdict('Sure! {"label":"FAIL","reason":"wrong id"}')["label"] == "fail"
    assert parse_verdict("looks good to me")["label"] == "fail"
    assert parse_verdict(None)["label"] == "fail"


def test_judge_sends_question_reference_answer():
    llm = FakeLLM([LLMReply(content='{"label": "pass", "reason": "matches"}')])
    v = judge(llm, "Q?", "REF", "ANS")
    assert v["label"] == "pass"
    sent = llm.requests[0]["messages"][1]["content"]
    assert "Q?" in sent and "REF" in sent and "ANS" in sent
    assert llm.requests[0]["opts"]["temperature"] == 0


def test_kappa():
    s = agreement_stats(["pass", "pass", "fail", "fail"], ["pass", "pass", "fail", "fail"])
    assert s["agreement"] == 1.0 and s["kappa"] == 1.0
    s = agreement_stats(["pass", "fail", "pass", "fail"], ["pass", "pass", "pass", "pass"])
    assert s["agreement"] == 0.5 and s["kappa"] == 0.0     # always-pass judge has no skill


def test_calibration_detects_lenient_judge():
    rows = [json.loads(l) for l in (GOLDEN / "judge_calibration.jsonl").read_text().splitlines() if l.strip()]
    lenient = FakeLLM([LLMReply(content='{"label":"pass","reason":"fine"}') for _ in rows])
    stats = calibrate(lenient)
    assert stats["trusted"] is False and stats["disagreements"]
    perfect = FakeLLM([LLMReply(content=json.dumps({"label": r["human_label"], "reason": "-"})) for r in rows])
    assert calibrate(perfect)["trusted"] is True
