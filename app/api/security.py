import json
import secrets

from fastapi import Header, HTTPException

from app.config import get_settings


def current_user(authorization: str | None = Header(default=None)) -> str:
    """Resolve a document owner from a configured bearer token.

    Local single-user mode must be explicitly enabled with ALLOW_LOCAL_AUTH=true.
    Missing production credentials fail closed rather than sharing a global owner.
    """
    settings = get_settings()
    configured = settings.user_tokens_json
    if not configured:
        if getattr(settings, "allow_local_auth", False):
            return "local"
        raise HTTPException(503, "Authentication is not configured. Set USER_TOKENS_JSON.")

    try:
        token_owners = json.loads(configured)
    except json.JSONDecodeError as exc:
        raise HTTPException(500, "USER_TOKENS_JSON is not valid JSON.") from exc

    if not isinstance(token_owners, dict):
        raise HTTPException(500, "USER_TOKENS_JSON must map access tokens to user IDs.")
    if not token_owners:
        raise HTTPException(503, "USER_TOKENS_JSON contains no configured users.")

    scheme, _, provided = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not provided:
        raise HTTPException(401, "A valid bearer token is required.", headers={"WWW-Authenticate": "Bearer"})

    for token, owner_id in token_owners.items():
        if not isinstance(token, str) or not token:
            continue
        if isinstance(owner_id, str) and owner_id.strip() and len(owner_id) <= 128:
            if secrets.compare_digest(token, provided):
                return owner_id

    raise HTTPException(401, "A valid bearer token is required.", headers={"WWW-Authenticate": "Bearer"})
