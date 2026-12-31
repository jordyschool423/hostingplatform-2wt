# Authenticatie (Keycloak) — Hostingplatform SKIL2.1

Keycloak beheert de accounts en rollen en geeft tokens uit. De API controleert bij elke aanvraag dat token.
Onderdeel: **Auth / IdP (Mathias)**. Bedoeld voor de demo van 8 januari 2027, niet voor productie.

```text
gebruiker --(1) naam + wachtwoord--> Keycloak --(2) token--> gebruiker
gebruiker --(3) aanvraag + token--> API --(4) controle token, rol, eigenaar--> uitvoeren of weigeren
```

## Mappen

```text
auth/
├── docker-compose.yaml     # Start Keycloak op http://localhost:8080
├── .env.example            # Voorbeeld voor de wachtwoorden
├── realm/                  # Rollen, clients en testgebruikers (automatisch geïmporteerd)
├── api-voorbeeld/          # auth.py voor de API + een kleine testAPI
└── scripts/                # get-token.sh en test-auth.sh
```

## Starten

Voer alles uit vanuit de map `auth`. Op Windows: gebruik Git Bash of WSL voor de scripts.

```bash
cp .env.example .env        # vul daarna zelf alle wachtwoorden in
docker compose up -d
docker compose logs -f      # wacht op "started in", stop met Ctrl+C
```

De beheerconsole staat op <http://localhost:8080>. Log in met `KC_ADMIN_USER` en `KC_ADMIN_PASSWORD`.

**Let op:** het realmbestand en de wachtwoorden worden enkel bij de eerste start ingelezen.
Iets gewijzigd? Voer `docker compose down -v` uit (wist alle Keycloak-data) en start opnieuw.

## Testgebruikers

| Gebruiker | Rol | Mag |
|---|---|---|
| `demo-admin` | `admin` | alle sites beheren |
| `student-a` | `developer` | enkel eigen sites beheren |
| `student-b` | `developer` | enkel eigen sites beheren |

De wachtwoorden staan in je eigen `.env`.

## Een token ophalen

```bash
TOKEN=$(./scripts/get-token.sh student-a 'jouw-wachtwoord')
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/me
```

In Postman: `POST http://localhost:8080/realms/hostingplatform/protocol/openid-connect/token`,
body `x-www-form-urlencoded` met `grant_type=password`, `client_id=hosting-cli`, `username` en `password`.
Zet `access_token` uit het antwoord bij *Authorization > Bearer Token*. Een token is 15 minuten geldig.

## Voor de API (Daan)

1. Kopieer `api-voorbeeld/auth.py` naar de API en installeer `api-voorbeeld/requirements.txt`.
2. Gebruik in elke route `Depends(require_role("developer", "admin"))`. Zie `main.py`.
3. Bewaar per site de `id` van de maker als eigenaar.
4. Roep `check_owner(user, eigenaar_id)` aan vóór elke actie op een bestaande site.

| Claim in het token | In `auth.py` | Gebruik |
|---|---|---|
| `sub` | `id` | vaste ID: eigenaar van een site en logging |
| `preferred_username` | `name` | leesbare naam |
| `realm_access.roles` | `roles` | `admin` of `developer` |

| Code | Betekenis |
|---|---|
| 401 | geen token, of token ongeldig of verlopen |
| 403 | ingelogd, maar niet de juiste rol |
| 404 | site bestaat niet, of is van iemand anders |
| 503 | Keycloak is niet bereikbaar |

Draait de API in Docker in hetzelfde netwerk, geef dan deze variabelen mee:

```yaml
environment:
  AUTH_ISSUER: http://localhost:8080/realms/hostingplatform         # staat in het token
  AUTH_INTERNAL_URL: http://keycloak:8080/realms/hostingplatform    # adres binnen Docker
```

De SFTP-gebruiker van Bart staat hier los van: Keycloak regelt wie de API mag gebruiken,
de SSH-key regelt wie bestanden mag uploaden.

## Testen

```bash
pip install -r api-voorbeeld/requirements.txt
cd api-voorbeeld && python -m uvicorn main:app --port 8000    # laat dit venster open
```

In een tweede venster, vanuit `auth`: `./scripts/test-auth.sh`. Alle regels moeten met `OK` beginnen.

| Test | Verwacht |
|---|---|
| zonder token | 401 |
| vervalst token | 401 |
| student A vraagt eigen gegevens | 200 |
| student A maakt een site | 201 |
| student B wist de site van A | 404 |
| admin wist de site van A | 204 |

## Bewust vereenvoudigd voor de demo

- Keycloak draait in dev-modus, zonder HTTPS en met een ingebouwde testdatabase. Productie: `start`, HTTPS en PostgreSQL.
- Inloggen gaat met naam en wachtwoord rechtstreeks (*password grant*). Dat wordt afgeraden voor productie.
  De device flow, waarbij je in de browser bevestigt, staat al aan voor SKIL2.2.
- Een token blijft geldig tot het verloopt, ook als een gebruiker intussen geblokkeerd is.
- Gebruikers kunnen zich nog niet zelf registreren.

## Bronnen

- Keycloak. (z.d.). *Running Keycloak in a container*. https://www.keycloak.org/server/containers
- Keycloak. (z.d.). *Importing and exporting realms*. https://www.keycloak.org/server/importExport
- Keycloak. (z.d.). *Configuring the hostname (v2)*. https://www.keycloak.org/server/hostname
- PyJWT. (z.d.). *Usage examples*. https://pyjwt.readthedocs.io/en/stable/usage.html
