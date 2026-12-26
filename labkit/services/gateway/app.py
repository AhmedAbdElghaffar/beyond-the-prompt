"""[PROTO] Northwind model gateway (lab 07): one OpenAI-compatible endpoint in front of all models.

What it does (and what a production gateway adds, see [PROD-NOTE] comments):
  1. Authenticates the caller by API key -> user (lab: aliases.yaml `keys`; lab 08: OIDC/JWT).
  2. Resolves the alias -> ordered backends.
  3. Applies the classification rule: confidential requests only go to `location: local`.
  4. Tries backends in order; falls back on connection errors, 429 and 5xx.
  5. Logs usage per user/alias/backend (tokens, latency, status) to a JSONL file.

Run:  uvicorn services.gateway.app:app --port 4000
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any

import httpx
import yaml
from fastapi import Body, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse

HERE = Path(__file__).resolve().parent
RETRYABLE = {429, 500, 502, 503, 504}


def _expand_env(value: Any) -> Any:
    """Replace ${VAR} with the environment value (empty if unset)."""
    if isinstance(value, str):
        return re.sub(r"\$\{(\w+)\}", lambda m: os.environ.get(m.group(1), ""), value)
    if isinstance(value, dict):
        return {k: _expand_env(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_expand_env(v) for v in value]
    return value


def load_config(path: Path | None = None) -> dict:
    path = path or Path(os.environ.get("NW_GATEWAY_CONFIG", HERE / "aliases.yaml"))
    return _expand_env(yaml.safe_load(path.read_text(encoding="utf-8")))


def classify(request_body: dict, header_value: str | None, alias_cfg: dict) -> str:
    """The strictest of: alias classification, header, request metadata. Default 'internal'."""
    levels = ["public", "internal", "confidential"]
    found = [alias_cfg.get("classification", "internal"),
             (header_value or "internal").lower(),
             str((request_body.get("metadata") or {}).get("classification", "internal")).lower()]
    found = [f if f in levels else "confidential" for f in found]  # unknown label -> treat as strictest
    return max(found, key=levels.index)


def allowed_backends(alias_cfg: dict, classification: str) -> list[dict]:
    backends = alias_cfg.get("backends", [])
    if classification == "confidential":
        return [b for b in backends if b.get("location") == "local"]
    return list(backends)


class UsageLog:
    def __init__(self, path: Path):
        self.path = path

    def write(self, **record: Any) -> None:
        record["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")


def create_app(config: dict | None = None, transport: httpx.BaseTransport | None = None,
               usage_path: Path | None = None) -> FastAPI:
    cfg = config or load_config()
    usage = UsageLog(usage_path or Path(os.environ.get("NW_GATEWAY_USAGE", HERE / "usage.jsonl")))
    client = httpx.Client(transport=transport, timeout=httpx.Timeout(120.0, connect=5.0))
    app = FastAPI(title="Northwind model gateway", version="0.1")

    def user_for(authorization: str | None) -> str:
        key = (authorization or "").removeprefix("Bearer ").strip()
        user = cfg.get("keys", {}).get(key)
        if not user:
            raise HTTPException(401, "unknown API key")
        return user

    @app.get("/healthz")
    def healthz() -> dict:
        return {"ok": True}

    @app.get("/v1/models")
    def models(authorization: str | None = Header(None)) -> dict:
        user_for(authorization)
        return {"object": "list",
                "data": [{"id": name, "object": "model", "owned_by": "northwind-gateway",
                          "description": a.get("description", "")} for name, a in cfg["aliases"].items()]}

    @app.post("/v1/chat/completions")
    def chat(body: dict = Body(...), authorization: str | None = Header(None),
             x_user: str | None = Header(None),
             x_data_classification: str | None = Header(None)):
        # Plain `def`: FastAPI runs it in a worker thread, so the blocking httpx client is fine here.
        # [PROD-NOTE] use httpx.AsyncClient + async def for many concurrent streams.
        caller = user_for(authorization)
        end_user = x_user or caller                       # the chat front end passes the real user
        alias = body.get("model")
        alias_cfg = cfg["aliases"].get(alias)
        if alias_cfg is None:
            raise HTTPException(404, f"unknown model alias '{alias}'")
        level = classify(body, x_data_classification, alias_cfg)
        candidates = allowed_backends(alias_cfg, level)
        if not candidates:
            usage.write(user=end_user, caller=caller, alias=alias, classification=level,
                        backend=None, status=403, error="no backend allowed for classification")
            raise HTTPException(403, f"alias '{alias}' has no backend allowed for '{level}' data")

        errors: list[str] = []
        for backend in candidates:
            upstream = dict(body, model=backend["model"])
            upstream.pop("metadata", None)                # never forward internal labels to a provider
            key = os.environ.get(backend.get("api_key_env") or "", "")
            headers = {"Authorization": f"Bearer {key or 'none'}"}
            url = backend["base_url"].rstrip("/") + "/chat/completions"
            t0 = time.monotonic()
            try:
                if body.get("stream"):
                    # [EDU] streaming pass-through: open the upstream stream, decide fallback on status only.
                    req = client.build_request("POST", url, json=upstream, headers=headers)
                    resp = client.send(req, stream=True)
                    if resp.status_code in RETRYABLE:
                        resp.close()
                        errors.append(f"{backend['name']}: {resp.status_code}")
                        continue
                    usage.write(user=end_user, caller=caller, alias=alias, classification=level,
                                backend=backend["name"], location=backend["location"],
                                status=resp.status_code, stream=True,
                                latency_ms=round((time.monotonic() - t0) * 1000))
                    # [PROD-NOTE] token usage for streams comes in the final chunk (if the server sends it);
                    # a production gateway parses it while relaying.
                    return StreamingResponse(resp.iter_raw(), status_code=resp.status_code,
                                             media_type=resp.headers.get("content-type", "text/event-stream"))
                resp = client.post(url, json=upstream, headers=headers)
            except httpx.TransportError as exc:
                errors.append(f"{backend['name']}: {type(exc).__name__}")
                continue
            latency = round((time.monotonic() - t0) * 1000)
            if resp.status_code in RETRYABLE:
                errors.append(f"{backend['name']}: {resp.status_code}")
                continue
            data = resp.json()
            u = data.get("usage") or {}
            usage.write(user=end_user, caller=caller, alias=alias, classification=level,
                        backend=backend["name"], location=backend["location"], model=backend["model"],
                        status=resp.status_code, latency_ms=latency,
                        prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"))
            if isinstance(data, dict):
                data["model"] = alias                     # clients see the alias, not the backend
            return JSONResponse(data, status_code=resp.status_code)

        usage.write(user=end_user, caller=caller, alias=alias, classification=level,
                    backend=None, status=502, error="; ".join(errors))
        raise HTTPException(502, "all backends failed: " + "; ".join(errors))

    return app


# Module-level app for uvicorn; created lazily so importing in tests does not need the YAML env.
def __getattr__(name: str):  # PEP 562
    if name == "app":
        return create_app()
    raise AttributeError(name)
