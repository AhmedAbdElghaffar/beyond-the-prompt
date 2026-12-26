"""Offline tests for the agent loop (lab 04). FakeLLM scripts the model; no network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.agent.loop import Tool, run_agent  # noqa: E402
from services.common.llm import FakeLLM, LLMReply, ToolCall  # noqa: E402

COVERAGE = {"project": "PRJ-A", "total": 30, "covered": 26, "uncovered": ["PRJ-A-SWR-006"], "failing": []}


def coverage_tool(calls):
    def fn(project):
        calls.append(project)
        return COVERAGE
    return Tool("get_coverage", "coverage", {"type": "object", "properties": {"project": {"type": "string"}},
                                             "required": ["project"]}, fn)


def test_tool_call_then_answer():
    calls = []
    llm = FakeLLM([LLMReply(None, [ToolCall("c1", "get_coverage", {"project": "PRJ-A"})]),
                   LLMReply("PRJ-A-SWR-006 has no test.")])
    res = run_agent(llm, [coverage_tool(calls)], "Which PRJ-A requirements have no test?")
    assert res.status == "done" and "SWR-006" in res.answer
    assert calls == ["PRJ-A"] and res.steps == 2
    tool_msg = llm.requests[1]["messages"][-1]
    assert tool_msg["role"] == "tool" and tool_msg["content"].startswith("<tool_result")


def test_step_limit_stops_a_looping_model():
    llm = FakeLLM([LLMReply(None, [ToolCall(f"c{i}", "get_coverage", {"project": "PRJ-A"})]) for i in range(10)])
    res = run_agent(llm, [coverage_tool([])], "loop forever", max_steps=3)
    assert res.status == "max_steps" and res.steps == 3


def test_unknown_tool_and_missing_args_are_reported_not_executed():
    calls = []
    llm = FakeLLM([LLMReply(None, [ToolCall("c1", "delete_everything", {}),
                                   ToolCall("c2", "get_coverage", {})]),
                   LLMReply("ok")])
    res = run_agent(llm, [coverage_tool(calls)], "q")
    assert calls == []
    errors = [t["result_preview"] for t in res.trace if t["type"] == "tool"]
    assert "unknown_tool" in errors[0] and "invalid_arguments" in errors[1]


def test_tool_exception_becomes_result_not_crash():
    def boom(project):
        raise TimeoutError("tracehub did not answer")
    t = Tool("get_coverage", "c", {"type": "object", "required": ["project"]}, boom)
    llm = FakeLLM([LLMReply(None, [ToolCall("c1", "get_coverage", {"project": "PRJ-A"})]),
                   LLMReply("The coverage service is not reachable right now.")])
    res = run_agent(llm, [t], "q")
    assert res.status == "done" and "TimeoutError" in res.trace[0]["result_preview"]


def test_write_tool_needs_confirmation():
    saved = []
    w = Tool("save_test_draft", "write", {"type": "object", "required": ["req_id", "content"]},
             lambda req_id, content: saved.append(req_id) or {"id": 1}, writes=True)
    script = lambda: [LLMReply(None, [ToolCall("c1", "save_test_draft", {"req_id": "PRJ-A-SWR-001", "content": "x"})]),
                      LLMReply("done")]
    run_agent(FakeLLM(script()), [w], "save it")                      # default confirm = deny
    assert saved == []
    run_agent(FakeLLM(script()), [w], "save it", confirm=lambda n, a: True)
    assert saved == ["PRJ-A-SWR-001"]


def test_large_results_are_truncated():
    big = Tool("get_coverage", "c", {"type": "object", "required": ["project"]}, lambda project: "x" * 10000)
    llm = FakeLLM([LLMReply(None, [ToolCall("c1", "get_coverage", {"project": "PRJ-A"})]), LLMReply("ok")])
    run_agent(llm, [big], "q", max_result_chars=500)
    assert len(llm.requests[1]["messages"][-1]["content"]) < 700
