"""Google OAuth2 flow — stores refresh token in OS keyring."""

from __future__ import annotations

import json
from pathlib import Path

import keyring
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from loguru import logger

from career_os.config import get_settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/calendar",
]

KEYRING_SERVICE = "sniqqers"
KEYRING_USERNAME = "google_token"


def _save_creds(creds: Credentials) -> None:
    token_data = {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": creds.scopes,
    }
    keyring.set_password(KEYRING_SERVICE, KEYRING_USERNAME, json.dumps(token_data))
    logger.debug("Google credentials saved to keyring.")


def _load_creds() -> Credentials | None:
    raw = keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)
    if not raw:
        return None
    data = json.loads(raw)
    return Credentials(
        token=data["token"],
        refresh_token=data["refresh_token"],
        token_uri=data["token_uri"],
        client_id=data["client_id"],
        client_secret=data["client_secret"],
        scopes=data["scopes"],
    )


def get_credentials() -> Credentials:
    """Return valid Google credentials, refreshing or re-authorising as needed."""
    creds = _load_creds()

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        logger.info("Refreshing Google token...")
        creds.refresh(Request())
        _save_creds(creds)
        return creds

    # Need full OAuth flow
    return run_oauth_flow()


def run_oauth_flow() -> Credentials:
    """Run the full OAuth2 installed-app flow."""
    settings = get_settings()
    creds_file = Path(settings.GOOGLE_CREDENTIALS_FILE)
    if not creds_file.exists():
        raise FileNotFoundError(
            f"Google credentials file not found at {creds_file}.\n"
            "Download it from Google Cloud Console → APIs & Services → Credentials "
            "and save it to that path."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(creds_file), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent")
    _save_creds(creds)
    return creds
