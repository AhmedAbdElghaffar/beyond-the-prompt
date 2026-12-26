"""[EDU] Scoped access token: short-lived claims for one tenant, one user and a set of scopes
(book chapter 11). Issued by the token service after the API gateway authenticated the user and the
policy engine allowed the tenant; narrowed again for each agent call (token-exchange style).

Format: JWT-like, base64url(JSON claims) + "." + base64url(HMAC-SHA256(claims_part)).
Standard library only so the lab runs offline. This is educational code, not a JWT implementation.
[PROD-NOTE] Use a vetted JWT/PASETO library, asymmetric keys (only the token service signs,
verifiers fetch public keys from the issuer's JWKS endpoint), key ids and rotation, and OAuth 2.0
token exchange (RFC 8693) at a real authorization server.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass, replace


class TokenError(PermissionError):
    """Raised for any invalid token. The message is safe to log; never echo claims back."""


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64d(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


@dataclass(frozen=True)
class Claims:
    jti: str                     # token id; also groups delegations of one request
    sub: str                     # user
    tenant: str
    scopes: tuple[str, ...]      # e.g. ("agent:research", "agent:coding", "retrieval:prj-a")
    aud: str                     # intended verifier, e.g. "tool-gateway" or "retrieval"
    exp: float
    max_delegations: int = 6

    def has(self, scope: str) -> bool:
        return scope in self.scopes

    def to_dict(self) -> dict:
        return {"jti": self.jti, "sub": self.sub, "tenant": self.tenant,
                "scope": " ".join(self.scopes), "aud": self.aud, "exp": self.exp,
                "max_delegations": self.max_delegations}

    @staticmethod
    def from_dict(d: dict) -> "Claims":
        return Claims(jti=d["jti"], sub=d["sub"], tenant=d["tenant"],
                      scopes=tuple(d["scope"].split()), aud=d["aud"], exp=float(d["exp"]),
                      max_delegations=int(d["max_delegations"]))


def _sign(claims: Claims, key: bytes) -> str:
    body = _b64e(json.dumps(claims.to_dict(), sort_keys=True, separators=(",", ":")).encode())
    sig = _b64e(hmac.new(key, body.encode(), hashlib.sha256).digest())
    return f"{body}.{sig}"


def issue(tenant: str, user: str, scopes: list[str], key: bytes, *, aud: str = "tool-gateway",
          ttl_s: int = 900, max_delegations: int = 6, now: float | None = None) -> str:
    """Token-service side: called only after authentication and a policy decision for this
    user and tenant. The model never chooses these values."""
    now = time.time() if now is None else now
    claims = Claims(jti=f"r-{secrets.token_hex(6)}", sub=user, tenant=tenant, scopes=tuple(scopes),
                    aud=aud, exp=now + ttl_s, max_delegations=max_delegations)
    return _sign(claims, key)


def verify(token: str, key: bytes, *, audience: str, now: float | None = None) -> Claims:
    """Verifier side (tool gateway, retrieval). Constant-time signature check, audience, expiry."""
    if not isinstance(token, str) or token.count(".") != 1:
        raise TokenError("malformed token")
    body, sig = token.split(".")
    expected = _b64e(hmac.new(key, body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expected):
        raise TokenError("bad signature")
    try:
        claims = Claims.from_dict(json.loads(_b64d(body)))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise TokenError("bad claims") from exc
    if claims.aud != audience:
        raise TokenError("wrong audience")
    if (time.time() if now is None else now) >= claims.exp:
        raise TokenError("expired")
    return claims


def narrow(token: str, key: bytes, *, scopes: list[str], audience: str, new_audience: str,
           ttl_s: int | None = None, now: float | None = None) -> str:
    """Token-exchange style narrowing: the result keeps tenant, user and request id, holds only a
    subset of the original scopes and never outlives the original."""
    claims = verify(token, key, audience=audience, now=now)
    missing = [s for s in scopes if not claims.has(s)]
    if missing:
        raise TokenError(f"cannot widen scope: {' '.join(missing)}")
    exp = claims.exp
    if ttl_s is not None:
        exp = min(exp, (time.time() if now is None else now) + ttl_s)
    return _sign(replace(claims, scopes=tuple(scopes), aud=new_audience, exp=exp), key)
