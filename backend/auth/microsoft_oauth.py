import os
from typing import Dict, Any
from urllib.parse import urlencode

import httpx
from dotenv import load_dotenv

load_dotenv()

TENANT_ID = os.getenv("MICROSOFT_TENANT_ID")
CLIENT_ID = os.getenv("MICROSOFT_CLIENT_ID")
CLIENT_SECRET = os.getenv("MICROSOFT_CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:3000/auth/callback")

AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
AUTHORIZE_ENDPOINT = f"{AUTHORITY}/oauth2/v2.0/authorize"
TOKEN_ENDPOINT = f"{AUTHORITY}/oauth2/v2.0/token"

SCOPES = ["openid", "profile", "email", "User.Read"]


def get_authorization_url(state: str = None) -> str:
    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "response_mode": "query",
        "scope": " ".join(SCOPES),
        "prompt": "select_account",  # Good UX - use cached auth when possible
        # Note: Roles may be cached for up to 1 hour by Microsoft
        # Session TTL of 60 min ensures roles refresh on next login
    }

    if state:
        params["state"] = state

    return f"{AUTHORIZE_ENDPOINT}?{urlencode(params)}"


async def exchange_code_for_tokens(authorization_code: str) -> Dict[str, Any]:
    token_data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": authorization_code,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
        "scope": " ".join(SCOPES),
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            TOKEN_ENDPOINT,
            data=token_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        response.raise_for_status()
        return response.json()
