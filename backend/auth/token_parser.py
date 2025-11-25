import os
from typing import Dict, Any

import httpx
import jwt
from dotenv import load_dotenv

load_dotenv()

TENANT_ID = os.getenv("MICROSOFT_TENANT_ID")
CLIENT_ID = os.getenv("MICROSOFT_CLIENT_ID")

JWKS_URI = f"https://login.microsoftonline.com/{TENANT_ID}/discovery/v2.0/keys"


async def get_signing_keys() -> Dict[str, Any]:
    async with httpx.AsyncClient() as client:
        response = await client.get(JWKS_URI)
        response.raise_for_status()
        jwks = response.json()

    keys = {}
    for key in jwks.get("keys", []):
        keys[key["kid"]] = key

    return keys


def parse_id_token(id_token: str, verify: bool = True) -> Dict[str, Any]:
    if not verify:
        return jwt.decode(id_token, options={"verify_signature": False})

    unverified_header = jwt.get_unverified_header(id_token)
    kid = unverified_header.get("kid")

    if not kid:
        raise jwt.InvalidTokenError("Token missing 'kid' in header")

    import asyncio
    signing_keys = asyncio.run(get_signing_keys())

    if kid not in signing_keys:
        raise jwt.InvalidTokenError(f"Key ID {kid} not found in JWKS")

    public_key = jwt.algorithms.RSAAlgorithm.from_jwk(signing_keys[kid])

    decoded_token = jwt.decode(
        id_token,
        key=public_key,
        algorithms=["RS256"],
        audience=CLIENT_ID,
        issuer=f"https://login.microsoftonline.com/{TENANT_ID}/v2.0"
    )

    return decoded_token


def extract_user_info(token_claims: Dict[str, Any]) -> Dict[str, Any]:
    user_info = {
        "user_id": token_claims.get("oid") or token_claims.get("sub"),
        "email": token_claims.get("email") or token_claims.get("preferred_username"),
        "name": token_claims.get("name"),
        "roles": token_claims.get("roles", [])
    }

    if not isinstance(user_info["roles"], list):
        user_info["roles"] = [user_info["roles"]] if user_info["roles"] else []

    return user_info


async def parse_and_extract_user_data(id_token: str, verify: bool = True) -> Dict[str, Any]:
    token_claims = parse_id_token(id_token, verify=verify)
    user_data = extract_user_info(token_claims)
    return user_data
