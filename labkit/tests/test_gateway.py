"""Offline tests for the model gateway (lab 07). Upstream models are faked with httpx.MockTransport."""
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from services.gateway.app import allowed_backends, classify, create_app

CFG = {
    "aliases": {
        "nw-default": {"backends": [
            {"name": "hosted-main", "location": "hosted", "base_url": "https://hosted.example/v1",
             "api_key_env": "", "model": "hosted-model"},
            {"name": "local", "location": "local", "base_url": "http://ollama:11434/v1",
             "api_key_env": "", "model": "local-model"}]},
        "nw-confidential": {"classification": "confidential", "backends": [
            {"name": "local", "location": "local", "base_url": "http://ollama:11434/v1",
             "api_key_env": "", "model": "local-model"}]},
        "nw-hosted-only": {"backends": [
            {"name": "hosted-main", "location": "hosted", "base_url": "https://hosted.example/v1",
             "api_key_env": "", "model": "hosted-model"}]},
    },
    "keys": {"k-alice": "alice", "k-owui": "openwebui"},
}


def completion(model: str) -> dict:
    return {"id": "x", "object": "chat.completion", "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": f"from {model}"},
                         "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 3, "total_tokens": 13}}


def make_client(tmp_path, handler):
    seen = []

    def wrapped(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request)

    app = create_app(CFG, transport=httpx.MockTransport(wrapped), usage_path=tmp_path / "usage.jsonl")
    return TestClient(app), seen


def ask(client, alias, key="k-alice", headers=None, **extra):
    h = {"Authorization": f"Bearer {key}", **(headers or {})}
    return client.post("/v1/chat/completions", headers=h,
                       json={"model": alias, "messages": [{"role": "user", "content": "hi"}], **extra})


def ok_handler(request):
    return httpx.Response(200, json=completion(json.loads(request.content)["model"]))


def test_unknown_key_is_rejected(tmp_path):
    client, _ = make_client(tmp_path, ok_handler)
    assert ask(client, "nw-default", key="wrong").status_code == 401


def test_alias_hides_backend_model(tmp_path):
    client, seen = make_client(tmp_path, ok_handler)
    r = ask(client, "nw-default")
    assert r.status_code == 200
    assert r.json()["model"] == "nw-default"
    assert seen[0].url.host == "hosted.example"


def test_fallback_to_local_on_429(tmp_path):
    def handler(request):
        if request.url.host == "hosted.example":
            return httpx.Response(429, json={"error": "rate limited"})
        return ok_handler(request)
    client, seen = make_client(tmp_path, handler)
    r = ask(client, "nw-default")
    assert r.status_code == 200
    assert r.json()["choices"][0]["message"]["content"] == "from local-model"
    assert [s.url.host for s in seen] == ["hosted.example", "ollama"]


def test_fallback_on_connection_error(tmp_path):
    def handler(request):
        if request.url.host == "hosted.example":
            raise httpx.ConnectError("down")
        return ok_handler(request)
    client, _ = make_client(tmp_path, handler)
    assert ask(client, "nw-default").status_code == 200


def test_confidential_header_never_reaches_hosted(tmp_path):
    client, seen = make_client(tmp_path, ok_handler)
    r = ask(client, "nw-default", headers={"X-Data-Classification": "confidential"})
    assert r.status_code == 200
    assert {s.url.host for s in seen} == {"ollama"}


def test_confidential_metadata_is_not_forwarded(tmp_path):
    client, seen = make_client(tmp_path, ok_handler)
    ask(client, "nw-default", metadata={"classification": "confidential"})
    sent = json.loads(seen[0].content)
    assert "metadata" not in sent and seen[0].url.host == "ollama"


def test_confidential_with_hosted_only_alias_is_refused(tmp_path):
    client, seen = make_client(tmp_path, ok_handler)
    r = ask(client, "nw-hosted-only", headers={"X-Data-Classification": "confidential"})
    assert r.status_code == 403 and seen == []


def test_confidential_alias_overrides_request(tmp_path):
    client, seen = make_client(tmp_path, ok_handler)
    ask(client, "nw-confidential", headers={"X-Data-Classification": "public"})
    assert {s.url.host for s in seen} == {"ollama"}


def test_unknown_label_is_treated_as_confidential():
    assert classify({}, "secret-ish", {}) == "confidential"
    assert classify({}, None, {}) == "internal"


def test_usage_log_records_end_user(tmp_path):
    client, _ = make_client(tmp_path, ok_handler)
    ask(client, "nw-default", key="k-owui", headers={"X-User": "alice"})
    rec = json.loads((tmp_path / "usage.jsonl").read_text().splitlines()[-1])
    assert rec["user"] == "alice" and rec["caller"] == "openwebui"
    assert rec["prompt_tokens"] == 10 and rec["backend"] == "hosted-main"


def test_all_backends_fail_gives_502(tmp_path):
    client, _ = make_client(tmp_path, lambda r: httpx.Response(503))
    assert ask(client, "nw-default").status_code == 502


def test_models_lists_aliases_only(tmp_path):
    client, _ = make_client(tmp_path, ok_handler)
    ids = [m["id"] for m in client.get("/v1/models", headers={"Authorization": "Bearer k-alice"}).json()["data"]]
    assert ids == ["nw-default", "nw-confidential", "nw-hosted-only"]


@pytest.mark.parametrize("level,expected", [("internal", 2), ("confidential", 1)])
def test_allowed_backends(level, expected):
    assert len(allowed_backends(CFG["aliases"]["nw-default"], level)) == expected
