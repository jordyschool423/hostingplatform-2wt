"""Voorbeeld om de authenticatie te testen. Dit is NIET de echte platform-API:
sites staan enkel in het geheugen en er worden geen containers gestart."""
from fastapi import Depends, FastAPI, HTTPException

from auth import check_owner, current_user, require_role

app = FastAPI(title="Auth-voorbeeld hostingplatform")
sites: dict[str, str] = {}  # sitenaam -> id (sub) van de eigenaar


@app.get("/me")
def me(user: dict = Depends(current_user)):
    return user


@app.post("/sites/{name}", status_code=201)
def create_site(name: str, user: dict = Depends(require_role("developer", "admin"))):
    if name in sites:
        raise HTTPException(409, "Naam bestaat al")
    sites[name] = user["id"]
    return {"site": name, "owner": user["id"]}


@app.get("/sites")
def list_sites(user: dict = Depends(require_role("developer", "admin"))):
    return [n for n, owner in sites.items() if "admin" in user["roles"] or owner == user["id"]]


@app.delete("/sites/{name}", status_code=204)
def delete_site(name: str, user: dict = Depends(require_role("developer", "admin"))):
    if name not in sites:
        raise HTTPException(404, "Site niet gevonden")
    check_owner(user, sites[name])
    del sites[name]
