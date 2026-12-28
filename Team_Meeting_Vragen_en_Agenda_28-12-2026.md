---
type: course
domein: Systems Engineering & Cloud Project
status: actief
tags: [wiki/course, skil21, meeting, docker, sftp, thomas-more, k2]
bronnen: ["[[Skills_Integration_Lab_2.1_Knowledge_Base]]", "[[Les_4_Architectuur_Docker_Volumes_en_Actiepunten]]", "[[01_Project_Scope_en_Business_Case]]", "[[Research_EU_Authenticatieplatform_OAuth_OIDC]]"]
bijgewerkt: 2026-12-28
---
# 📋 SKIL2.1 — Teams Meeting Vragen & Agenda (28/12/2026)

> [[Home|🏠 Home]] › [[Courses Overzicht|Vakken]] › [[Skills_Integration_Lab_2.1_Knowledge_Base|Skills Integration Lab 2.1]] › Teams Meeting 28/12/2026

**Doel:** Afspraken en technische contracten vastleggen richting de **klantdemo en Docker PoC op 08/01/2027** (status Bart: geharde SFTP-fileserver klaar en gepusht op branch `filesystem-container`).

---

## 🔥 Top 5 — Moet vandaag beslist worden

- Integratiecontract tussen jouw SFTP-container, **Daan (API)** en **Jordy (Webserver)**.
- Exacte demo-scope voor **08/01** (live demo vs. *Product Backlog Docker*).
- Datum voor samenvoegen `docker-compose.yaml` + volledige dry-run vóór **08/01**.
- Taakverdeling voor het **CCS Analyserapport** (WRM, Threat Model, Testplan, CIS Controls, FR/NFR).
- **Jira-hygiëne** en meeting log in `Team Files` (coaches + PA-factor).

---

## 1. SFTP-koppeling (`filesystem-container`)

- **Daan (API):** Hoe roept de API `add-user.sh` aan (`docker exec` of interne wrapper) en hoe beveiligen we die koppeling?
  > Script schrijven alsof het gerunt of gedraaid wordt van een andere container. Zonder dat we webhooks moeten gebruiken. Daan moet het script kunnen runnen vanuit de API, zonder dat het op de fileserver staat.

- **Daan (API):** Welke username-conventie gebruiken we en wie genereert de SSH-key (gebruiker of API)?
  > Als username-conventie zullen we website namen gebruiken (hostnames). Copy paste van zelf gegenereerde pub key bij runnen script.

- **Daan (API):** Moeten `delete-user.sh`, persistentie bij container-herstart (`entrypoint.sh` + `sftp-state` + vaste UID's) en opslagquota al klaar zijn voor 08/01, of gaan die naar de backlog?
  > Verder na te gaan. Maar persistentie voor user bij shutdown van containers moet er wel zijn.

- **Jordy (Webserver):** Welke webserver is definitief gekozen en onder welke UID/GID draait die (voor leesrechten op de `750`-map `www` via `website-files:/srv/sites:ro`)?
  > Nginx is gekozen. UID GID moet nog bekeken worden. Verder op te volgen.

- **Jordy (Webserver):** Welke mappenstructuur verwacht Laravel (`/srv/sites/<user>/www/public`?) en hoe worden nieuwe sites/vhosts aangemaakt of herladen?
  > Jordy mount op de rootfolder van hetgeen op de fileserver momenteel bezit. Normaal moet dit wel goed komen.

### Webserver + Database Server

- Voorlopige webserver/database opzet is per user een eigen webserver container en database container (mariadb)
- Nog te bekijken hoe we bij het aanmaken van de user een database user en wachtwoord aanmaken met het `add-user.sh`. Voorlopig voorgesteld om het script aan te passen of een extern script te laten triggeren, aangezien we deze toch buiten de fileserver gaan plaatsen.

---

## 2. Status PoC & Integratie

- Waar staat iedereen concreet met **API**, **TUI** (of `curl`), **Webserver**, **MySQL/MariaDB** en **Auth**?
  > - **Authenticatie:** Als er nog geen authenticatie besloten is gaat het keycloak worden. Faable kunnen we ook bekijken als het toch EU moet blijven.
  > - **API:** Begrip is er. Scripts moeten eerst klaar zijn om echt te testen.
  > - **TUI (frontend):** Nader te bepalen als backend volledig werkt.
  > - **Webserver en db server:** Scripts maken en testen, voor de rest klaar.
  > - **Webserver voor API:** Poortenmapping voor host nader te bepalen. **Fullstack Dockerfile hiervoor gebruiken.**
  > - **Fileserver:** Enkel nog scripts opstellen om volledig CRUD-proof te zijn.

- Wie bouwt MySQL/MariaDB en krijgt elke site automatisch een eigen database + user op een intern Docker-netwerk?
  > Wordt bepaald in script.

- Zit **Auth/IdP** al in de demo van 08/01 (incl. rollen/RBAC en user-ID voor logging), of mocken we dit eerst?
  > Authenticatieplatform voorziet dit.

- Deployen we voor de demo **BookStack** of een minimale Laravel-app, en welke SFTP-client tonen we aan de klant?
  > We deployen een applicatie van APPDEV. gemiddeld niveau. sftp in CLI of GUI (filezilla, winscp)

- Wie merget alle branches in één centrale `docker-compose.yaml`?
  > Uitzoeken of er een manier is om een algemene compose file te hebben om alle sub compose files aan te spreken. Of bash script.

- Op welke datum koppelen we alles aan elkaar (bv. 05/01) en wanneer doen we de dry-run (bv. 06/01 of 07/01)?
  > We mikken op 03/01 of in de loop van de dagen erna.

---

## 3. Demo 08/01 & Scope

- Wat is de exacte end-to-end demo-flow die we aan de klant laten zien?
  > Uploaden, starten, stoppen, aanpassen (naam, files), starten, verwijderen

- Zit iedereen op één lijn dat een webfrontend voor het hostingplatform **out of scope / Could have** blijft voor 08/01?
  > Hangt af van de backend. Hoe snel die klaar is.
  >
  > Postman/swagger UI is de minimum eis.

- Wie levert de **Product Backlog Docker** op?
  > Al gebeurd

- Wie schrijft het **verslag van de demomeeting** op 08/01 of 15/01?
  > Hendrik gaat dit opstellen.

- Wie presenteert welk onderdeel tijdens de live demo?
  > Hendrik leidt de presentatie. Eventuele technische diepgang over bepaalde stukken wordt dan de persoon in kwestie voor opgeroepen.

---

## 4. Analyserapport, CIS Controls & Jira

- Wie schrijft welke sectie van het **CCS Analyserapport**?
  > Hendrik schrijft het volledige rapport.
  >
  > Zoveel mogelijk technische documentatie voorzien in `README.md`'s van elk subsysteem.

  - MoSCoW + FR/NFR (5–8 ISO 25010 kenmerken)
  - WRM webservers (Apache / Nginx / Caddy)
  - Protocolkeuze fileserver (SFTP vs. SMB — overdrachtprotocol, geen filesystem)
  - Auth/IdP-vergelijking (EU SaaS vs. self-hosted, GDPR/CLOUD Act)
  - Threat Model (Top assets, STRIDE, DFD, risicomatrix)
  - Testplan (functioneel, load/stress/schaalbaarheid/responstijd, security, disaster recovery)

- Is bij de coach al uitgeklaard of we **20 of 30 CIS-safeguards** moeten uitwerken, en wie mapt ze op de architectuur?
  > Maybe out of scope

- Houdt iedereen direct zijn **APA-bronnen** bij (URL, auteur, datum, CRAAP)?
  > Dit moet iedereen voor zich nog opmaken per subsysteem. Daarna doorgeven aan Hendrik

- Staan alle vakantietaken op **Jira** (story points, 1 owner in `In Progress`, peer review in `Waiting`) en wie zet de notulen van vandaag in `Team Files`?
  > Ik zal dit document in team files plaatsen.
  >
  > In progress en waiting moet ieder voor zijn eigen subsysteem aanpassen in Jira.

---

## 📝 Beslissingen & Actiepunten (Live notities)

| Onderwerp                                     | Beslissing / Afspraak                            | Eigenaar | Deadline |
| :-------------------------------------------- | :----------------------------------------------- | :------- | :------- |
| API ↔ SFTP (`add-user.sh` / `delete-user.sh`) | Scripts opmaken, daarna wachten op feedback Daan | Bart     |          |
| Webserver ↔ SFTP (`750` / UID-GID / vhosts)   | Feedback tussen Jordi en Bart                    |          |          |
| Database (MySQL/MariaDB)                      | Jordy                                            |          |          |
| Auth / IdP                                    | Wachtend op Mathias. Anders keycloak of faable.  |          |          |
| Integratie & Dry-run `docker-compose.yaml`    | Te bekijken na dat alle subsystemen done zijn    |          |          |
| CCS Analyserapport & CIS Controls             | Hendrik                                          |          |          |

---

## 🔗 Zie ook

- [[Skills_Integration_Lab_2.1_Knowledge_Base]] — Centrale vak-hub, planning & CIS Controls v8.1
- [[Les_4_Architectuur_Docker_Volumes_en_Actiepunten]] — Architectuur, volumes & actiepunten
- [[01_Project_Scope_en_Business_Case]] — Scope, Jira-regels, APA & structuur Analyserapport
- [[Research_EU_Authenticatieplatform_OAuth_OIDC]] — Werkdossier Auth/IdP

---

*Laatst bewerkt door AI op: 2026-12-28 20:35*
