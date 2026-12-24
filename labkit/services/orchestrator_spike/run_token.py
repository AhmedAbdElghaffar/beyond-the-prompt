"""[PROTO] Run token: signed, scoped, expiring claims issued by the gateway (book chapter 11).

Format: base64url(JSON claims) + "." + base64url(HMAC-SHA256(claims_part)).
[PROD-NOTE] Use a vetted JWT/PASETO library, asymmetric keys (gateway signs, verifiers only verify),
key rotation with a key id, and an audience claim per verifier. This spike shows the principle only.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass


class TokenError(PermissionError):
    """Raised for any invalid token. The message is safe to log, never echo claims back."""


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64d(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


@dataclass(frozen=True)
class Claims:
    run_id: str
    project: str
    user: str
    allowed_roles: tuple[str, ...]
    hub_namespaces: tuple[str, ...]
    max_delegations: int
    exp: float

    def to_dict(self) -> dict:
        return {"run_id": self.run_id, "project": self.project, "user": self.user,
                "allowed_roles": list(self.allowed_roles), "hub_namespaces": list(self.hub_namespaces),
                "max_delegations": self.max_delegations, "exp": self.exp}

    @staticmethod
    def from_dict(d: dict) -> "Claims":
        return Claims(run_id=d["run_id"], project=d["project"], user=d["user"],
                      allowed_roles=tuple(d["allowed_roles"]), hub_namespaces=tuple(d["hub_namespaces"]),
                      max_delegations=int(d["max_delegations"]), exp=float(d["exp"]))


def issue(project: str, user: str, allowed_roles: list[str], key: bytes, *, ttl_s: int = 7200,
          max_delegations: int = 6, now: float | None = None) -> str:
    """Gateway side: called only after the project was resolved from the preset id and the
    user's group membership was checked. The model never chooses these values."""
    now = time.time() if now is None else now
    claims = Claims(run_id=f"r-{secrets.token_hex(6)}", project=project, user=user,
                    allowed_roles=tuple(allowed_roles), hub_namespaces=(project, "shared"),
                    max_delegations=max_delegations, exp=now + ttl_s)
    body = _b64e(json.dumps(claims.to_dict(), sort_keys=True, separators=(",", ":")).encode())
    sig = _b64e(hmac.new(key, body.encode(), hashlib.sha256).digest())
    return f"{body}.{sig}"


def verify(token: str, key: bytes, *, now: float | None = None) -> Claims:
    """Verifier side (broker, hub). Constant-time signature check, then expiry."""
    if not isinstance(token, str) or token.count(".") != 1:
        raise TokenError("malformed token")
    body, sig = token.split(".")
    expected = _b64e(hmac.new(key, body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expected):
        raise TokenError("bad signature")
    try:
        claims = Claims.from_dict(json.loads(_b64d(body)))
    except (ValueError, KeyError, TypeError) as exc:
        raise TokenError("bad claims") from exc
    if (time.time() if now is None else now) >= claims.exp:
        raise TokenError("expired")
    return claims
