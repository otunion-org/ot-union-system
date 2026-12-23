from urllib.parse import parse_qs, urlparse

import pytest

from app.gmail_oauth import (
    GOOGLE_AUTHORIZATION_ENDPOINT,
    create_gmail_authorization_request,
    validate_redirect_uri,
)


def test_gmail_oauth_request_uses_readonly_scope_and_pkce():
    request = create_gmail_authorization_request(
        mailbox_email="USER@gmail.com",
        client_id="client-id.apps.googleusercontent.com",
        redirect_uri="https://union.example.org/oauth/gmail/callback",
    )
    parsed = urlparse(request.authorization_url)
    params = parse_qs(parsed.query)
    assert f"{parsed.scheme}://{parsed.netloc}{parsed.path}" == GOOGLE_AUTHORIZATION_ENDPOINT
    assert params["login_hint"] == ["user@gmail.com"]
    assert params["scope"] == ["https://www.googleapis.com/auth/gmail.readonly"]
    assert params["code_challenge_method"] == ["S256"]
    assert params["code_challenge"] == [request.code_challenge]
    assert params["state"] == [request.state]
    assert params["nonce"] == [request.nonce]
    assert params["response_type"] == ["code"]


def test_oauth_request_rejects_non_https_redirect():
    with pytest.raises(ValueError):
        validate_redirect_uri("http://union.example.org/oauth/callback")


def test_oauth_request_rejects_redirect_with_credentials_or_fragment():
    with pytest.raises(ValueError):
        validate_redirect_uri("https://user:pass@union.example.org/callback")
    with pytest.raises(ValueError):
        validate_redirect_uri("https://union.example.org/callback#token")


def test_oauth_request_requires_client_id():
    with pytest.raises(ValueError):
        create_gmail_authorization_request(
            mailbox_email="user@gmail.com",
            client_id=" ",
            redirect_uri="https://union.example.org/oauth/callback",
        )
