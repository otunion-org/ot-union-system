"""Google OAuth authorization helpers for Gmail read-only mailbox linking.

These helpers only construct a PKCE authorization request. The caller must persist
state/verifier/nonce server-side with a short TTL, bind it to the authenticated actor
and mailbox, consume it exactly once, validate the callback, and exchange the code
server-to-server. No token exchange or credential persistence occurs here.
"""
from __future__ import annotations

import base64
import hashlib
import secrets
from dataclasses import dataclass
from urllib.parse import urlencode, urlparse

from app.mailbox_registry import GMAIL_READONLY_SCOPE, normalize_mailbox_address

GOOGLE_AUTHORIZATION_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"


@dataclass(frozen=True)
class OAuthAuthorizationRequest:
    mailbox_email: str
    state: str
    nonce: str
    code_verifier: str
    code_challenge: str
    authorization_url: str


def _b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def validate_redirect_uri(redirect_uri: str) -> str:
    parsed = urlparse(redirect_uri)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("OAuth redirect URI must be HTTPS and contain no embedded credentials")
    if parsed.fragment:
        raise ValueError("OAuth redirect URI must not contain a fragment")
    return redirect_uri


def create_gmail_authorization_request(
    *,
    mailbox_email: str,
    client_id: str,
    redirect_uri: str,
) -> OAuthAuthorizationRequest:
    """Create high-entropy OAuth state, nonce and S256 PKCE values."""
    address = normalize_mailbox_address(mailbox_email)
    if not client_id.strip():
        raise ValueError("Google OAuth client ID is required")
    redirect = validate_redirect_uri(redirect_uri)
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = _b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    params = {
        "client_id": client_id.strip(),
        "redirect_uri": redirect,
        "response_type": "code",
        "scope": GMAIL_READONLY_SCOPE,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
        "login_hint": address,
        "state": state,
        "nonce": nonce,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    }
    return OAuthAuthorizationRequest(
        mailbox_email=address,
        state=state,
        nonce=nonce,
        code_verifier=verifier,
        code_challenge=challenge,
        authorization_url=f"{GOOGLE_AUTHORIZATION_ENDPOINT}?{urlencode(params)}",
    )
