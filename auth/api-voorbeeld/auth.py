"""Controleert tokens van Keycloak. Kopieer dit bestand naar de API."""
import os

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# Adres dat in het token staat. Moet gelijk zijn aan KC_HOSTNAME + /realms/<realm>.
ISSUER = os.getenv("AUTH_ISSUER", "http://localhost:8080/realms/hostingplatform")
# Adres waarop de API Keycloak bereikt. In Docker: http://keycloak:8080/realms/hostingplatform
INTERNAL = os.getenv("AUTH_INTERNAL_URL", ISSUER)
AUDIENCE = "hosting-api"

_keys = jwt.PyJWKClient(f"{INTERNAL}/protocol/openid-connect/certs")
_bearer = HTTPBearer(auto_error=False)


def current_user(cred: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> dict:
    """Geeft {id, name, roles} terug, of 401 bij een ontbrekend of ongeldig token."""
    if cred is None:
        raise HTTPException(401, "Token ontbreekt", {"WWW-Authenticate": "Bearer"})
    try:
        key = _keys.get_signing_key_from_jwt(cred.credentials).key
        claims = jwt.decode(
            cred.credentials, key, algorithms=["RS256"], audience=AUDIENCE, issuer=ISSUER,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWKClientConnectionError:
        raise HTTPException(503, "Keycloak is niet bereikbaar")
    except jwt.PyJWTError:
        raise HTTPException(401, "Token ongeldig of verlopen", {"WWW-Authenticate": "Bearer"})
    return {
        "id": claims["sub"],
        "name": claims.get("preferred_username", ""),
        "roles": claims.get("realm_access", {}).get("roles", []),
    }


def require_role(*allowed: str):
    """Laat enkel gebruikers met een van deze rollen toe, anders 403."""
    def check(user: dict = Depends(current_user)) -> dict:
        if not set(allowed) & set(user["roles"]):
            raise HTTPException(403, "Geen rechten")
        return user
    return check


def check_owner(user: dict, owner_id: str) -> None:
    """Een admin mag alles, een developer enkel zijn eigen site."""
    if "admin" not in user["roles"] and user["id"] != owner_id:
        raise HTTPException(404, "Site niet gevonden")  # 404: verraadt niet dat de site bestaat
