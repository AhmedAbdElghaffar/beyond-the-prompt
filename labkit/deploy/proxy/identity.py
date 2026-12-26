"""[PROTO] Lab identity shim for Lab 08: a stand-in for a real OIDC login at the proxy.

What it does
- Caddy (or nginx) calls GET /auth for every protected request (forward_auth / auth_request).
- The shim checks HTTP Basic credentials of the lab users (alice, bob, carol) against NW_LAB_PASSWORDS.
- On success it returns 200 with two headers the proxy copies to the upstream request:
    X-User        the user name (what labs 03-07 trusted blindly)
    X-User-Token  a short-lived HMAC-signed token: base64url(payload).hex(signature)
- Services call `verify_token(token)` and take the user from the token, not from X-User.

[PROD-NOTE] In production this is an OIDC proxy (for example oauth2-proxy) in front of your identity
provider, and the token is a JWT signed by the IdP (RS256/ES256) that services verify with the IdP's
public keys (issuer, audience, expiry). Never hand-roll login or token formats in production.

Run:  uvicorn deploy.proxy.identity:app --host 0.0.0.0 --port 9000
Env:  NW_LAB_PASSWORDS="alice:<pw>,bob:<pw>,carol:<pw>"   NW_TOKEN_SECRET=<32+ random bytes>
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import os
import secrets
import time

from fastapi import FastAPI, Header, HTTPException, Response

AUDIENCE = "northwind-lab"
TTL_S = 300


def _secret() -> bytes:
    s = os.environ.get("NW_TOKEN_SECRET", "")
    if len(s) < 32:
        raise RuntimeError("NW_TOKEN_SECRET must be set to at least 32 characters")
    return s.encode()


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def make_token(user: str, now: float | None = None, ttl_s: int = TTL_S) -> str:
    now = time.time() if now is None else now
    payload = {"sub": user, "aud": AUDIENCE, "iat": int(now), "exp": int(now) + ttl_s}
    body = _b64(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode())
    sig = hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


def verify_token(token: str, now: float | None = None) -> str:
    """Return the user name if the token is valid; raise ValueError otherwise."""
    now = time.time() if now is None else now
    try:
        body, sig = token.split(".", 1)
    except ValueError:
        raise ValueError("malformed token") from None
    expected = hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):          # constant-time compare
        raise ValueError("bad signature")
    try:
        payload = json.loads(_unb64(body))
    except (binascii.Error, json.JSONDecodeError):
        raise ValueError("bad payload") from None
    if payload.get("aud") != AUDIENCE:
        raise ValueError("wrong audience")
    if now >= payload.get("exp", 0):
        raise ValueError("expired")
    return payload["sub"]


def _passwords() -> dict[str, str]:
    raw = os.environ.get("NW_LAB_PASSWORDS", "")
    pairs = (p.split(":", 1) for p in raw.split(",") if ":" in p)
    return {u.strip(): pw.strip() for u, pw in pairs}


app = FastAPI(title="Northwind lab identity shim (fictional)")


@app.get("/auth")
def auth(response: Response, authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Basic "):
        raise HTTPException(401, "login required", headers={"WWW-Authenticate": 'Basic realm="northwind-lab"'})
    try:
        user, pw = base64.b64decode(authorization[6:]).decode().split(":", 1)
    except (binascii.Error, UnicodeDecodeError, ValueError):
        raise HTTPException(401, "bad credentials") from None
    known = _passwords().get(user)
    if known is None or not secrets.compare_digest(pw, known):
        raise HTTPException(401, "bad credentials", headers={"WWW-Authenticate": 'Basic realm="northwind-lab"'})
    response.headers["X-User"] = user
    response.headers["X-User-Token"] = make_token(user)
    return {"ok": True}


@app.get("/healthz")
def healthz():
    return {"ok": True}
