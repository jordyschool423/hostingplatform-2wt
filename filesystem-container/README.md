# Fileserver Container (SFTP) — Hostingplatform (SKIL2.1)

Geharde **SFTP-fileserver** op basis van Alpine Linux voor het API-gestuurde PHP/MySQL-hostingplatform (**SKIL2.1 — Thomas More Geel**, demo 8 januari 2027).  
Onderdeel: **webserver filesystem / fileserver (Bart)**.

*Laatst bijgewerkt: 31 december 2026*

---

## Overzicht

Deze container slaat websitebestanden (`.php`, Laravel-projecten, `.html`, `.css`, media, ...) veilig en per klant geïsoleerd op via **SFTP over SSH**, met een zo klein mogelijk aanvalsoppervlak:

- **Minimaal image:** `alpine:3.21` met uitsluitend `openssh-server` en `openssh-keygen` (`--no-cache`).
- **Alleen SFTP over SSH:** poort `22` (lokaal gemapt op `127.0.0.1:2222`), geen SMB/FTP en geen interactieve shell.
- **Sterke cryptografie:** alleen een `ed25519` host key (`/var/lib/sftp-state/host_keys/ssh_host_ed25519_key`).
- **Key-only authenticatie:** geen root-login, geen wachtwoorden, geen keyboard-interactive authenticatie.
- **Volledige klantisolatie:** elke gebruiker krijgt `/sbin/nologin`, geen home-directory (`-H`) en een eigen OpenSSH-chroot (`/srv/sites/%u`) via `internal-sftp -u 0007`.
- **Volledig dynamisch & persistent:** geen hardcoded gebruikers; accounts worden beheerd via `add-user.sh`, `change-key.sh` en `delete-user.sh` zonder `sshd` te herstarten. Host key, public keys en gebruikers-UID's blijven behouden over container-herstarts en rebuilds heen via het named volume `sftp-state` en `entrypoint.sh`.
- **Webserver-integratie via configureerbare GID:** `/srv/sites/<user>/www` krijgt groeps-eigenaar `WEBSERVER_GID` (standaard `40000`) met `2770` (setgid), zodat nieuwe bestanden en mappen automatisch de webserver-groep erven en `others` op `0` blijft.

> **Scope-afbakening database:** live databestanden van MariaDB (`/var/lib/mysql`) horen *niet* op deze fileserver, maar op een eigen Docker volume bij de database-container. Deze container beheert uitsluitend websitebestanden onder `/srv/sites` en SFTP-state onder `/var/lib/sftp-state`.

---

## Mappen- en bestandsstructuur

```text
filesystem-container/
├── Dockerfile              # Bouwt het minimale Alpine 3.21 + OpenSSH image
├── docker-compose.yaml     # Start 'filesystem' met volumes website-files & sftp-state en WEBSERVER_GID
├── config/
│   └── sshd_config         # Geharde OpenSSH-config (ed25519, public keys, internal-sftp -u 0007 + chroot per %u)
├── scripts/
│   ├── entrypoint.sh       # Initialiseert sftp-state, host key en herstelt users uit users.db; start sshd als PID 1
│   ├── add-user.sh         # Maakt dynamisch gebruiker, chroot/www-map, SSH-key en users.db-entry aan
│   ├── change-key.sh       # Vervangt de SSH public key van een bestaande gebruiker
│   └── delete-user.sh      # Verwijdert gebruiker, site-map, SSH-key en users.db-entry
└── README.md               # Documentatie, integratiegids en opbouw-stappenplan
```

---

## Quick Start (lokaal starten & testen)

### 1. Container bouwen en starten
```bash
docker compose up -d --build
```

### 2. Testgebruiker aanmaken
Genereer (indien nodig) een test-key op je eigen PC:
```bash
ssh-keygen -t ed25519 -f ~/.ssh/site1 -C "site1" -N ""
```

Maak de gebruiker aan in de draaiende container:
```bash
docker compose exec filesystem add-user.sh site1 "$(cat ~/.ssh/site1.pub)"
```
Verwachte output:
```text
User site1 has been created!
```

### 3. Verbinden via SFTP
```bash
sftp -P 2222 -i ~/.ssh/site1 site1@127.0.0.1
```
Binnen `sftp>` zit je opgesloten in `/` (`/srv/sites/site1`, alleen-lezen) en kun je bestanden uploaden in `/www`:
```text
cd www
put README.md
ls -la
rm README.md
exit
```

### 4. SSH-key vervangen of gebruiker verwijderen
```bash
# Nieuwe public key instellen (oude key wordt direct geweigerd)
docker compose exec filesystem change-key.sh site1 "$(cat ~/.ssh/site1_nieuw.pub)"

# Gebruiker, sitebestanden, key en users.db-entry opruimen
docker compose exec filesystem delete-user.sh site1
```

### 5. Verifiëren dat een gewone SSH-shell geweigerd wordt
```bash
ssh -p 2222 -i ~/.ssh/site1 site1@127.0.0.1
```
Verwachte output:
```text
This service allows sftp connections only.
Connection to 127.0.0.1 closed.
```

### 6. Handige beheercommando's
| Actie | Commando |
| :--- | :--- |
| Logs bekijken | `docker compose logs -f filesystem` |
| OpenSSH-config controleren | `docker compose exec filesystem /usr/sbin/sshd -t` |
| Persistent geregistreerde users bekijken | `docker compose exec filesystem cat /var/lib/sftp-state/users.db` |
| Shell openen als beheerder (`root`) | `docker compose exec filesystem sh` |
| Stoppen met behoud van sites & users | `docker compose down` |
| Stoppen + volumes volledig opruimen | `docker compose down -v` |

---

## How-to voor teamgenoten (integratie)

### Voor de API (Daan) — Accounts aanmaken, updaten en verwijderen

De fileserver is bewust zo ontworpen dat de API geen Linux-commando's of OpenSSH-permissies hoeft te kennen. De API roept uitsluitend de beheerscripts onder `/usr/local/bin/` (in `$PATH`, rechten `700`, eigendom van `root`) aan in de draaiende `filesystem`-container.

#### 1. Service opnemen in de gezamenlijke `docker-compose.yaml`
```yaml
services:
  filesystem:
    build: ./filesystem-container
    volumes:
      - website-files:/srv/sites
      - sftp-state:/var/lib/sftp-state
    ports:
      - "127.0.0.1:2222:22"   # Tijdens productie/demo eventueel aanpassen naar gewenste interface/poort
    environment:
      - WEBSERVER_GID=40000

volumes:
  website-files:
  sftp-state:
```

#### 2. Scriptcontracten
*(Gebruik `-T` bij geautomatiseerde/non-interactieve aanroepen vanuit code/scripts zodat Docker geen TTY probeert te openen.)*

##### Gebruiker aanmaken (`add-user.sh`)
```bash
docker compose exec -T filesystem add-user.sh "<username>" "<ssh_public_key>"
```
- **Parameters:** `$1` = unieke gebruikersnaam (kleine letters, cijfers, `-` of `_`; geen spaties of padtekens zoals `..`), `$2` = volledige SSH public key regel als **één** argument (inclusief quotes bij shell-aanroep).
- **Acties:** maakt Linux-user (`/sbin/nologin`, `/etc/shadow` op `*`), `/srv/sites/<username>` (`root:root`, `755`), `/srv/sites/<username>/www` (`<username>:<WEBSERVER_GID>`, `2770`), `/var/lib/sftp-state/authorized_keys/<username>` (`644`) en voegt `<username>:<uid>` toe aan `/var/lib/sftp-state/users.db`.
- **Succes:** exitcode `0` + `User <username> has been created!` op `stdout`.
- **Fout:** non-zero exitcode (dankzij `set -eu`, bv. als de gebruiker al bestaat of een argument ontbreekt).

##### SSH public key vervangen (`change-key.sh`)
```bash
docker compose exec -T filesystem change-key.sh "<username>" "<new_ssh_public_key>"
```
- **Acties:** controleert met `id "$USERNAME"` of de gebruiker bestaat, overschrijft `/var/lib/sftp-state/authorized_keys/<username>` en zet rechten op `644`. De nieuwe key werkt direct; de oude wordt direct geweigerd.
- **Succes:** exitcode `0` + `key from user <username> changed succesfully!` op `stdout`.
- **Fout:** non-zero exitcode als de gebruiker niet bestaat of een argument ontbreekt.

##### Gebruiker verwijderen (`delete-user.sh`)
```bash
docker compose exec -T filesystem delete-user.sh "<username>"
```
- **Acties:** verwijdert Linux-user (`deluser`), `/srv/sites/<username>`, `/var/lib/sftp-state/authorized_keys/<username>` en de exacte regel `^<username>:` uit `/var/lib/sftp-state/users.db` (zodat de gebruiker na herstart niet terugkomt).
- **Succes:** exitcode `0` + `<username> is deleted successfully!` op `stdout`.
- *(Opmerking: BusyBox `deluser` logt soms `deluser: can't find <username> in /etc/group` op `stderr` omdat de gebruiker in geen extra groepen zit; dit is onschuldig en levert gewoon exitcode `0` op.)*

> **`sshd` hoeft bij geen van de scripts herstart te worden:** dankzij `%u` in `config/sshd_config` zijn wijzigingen direct actief.

#### 3. Aandachtspunten voor de API-laag
- **Valideer `<username>` in de API** voordat een script wordt aangeroepen (bv. regex `^[a-z][a-z0-9_-]{1,31}$` en nooit `root`).
- **Vaste site-ID als gebruikersnaam:** koppel domein-/websitenamen in de API-database aan een vaste gebruikersnaam (bv. `site1`), zodat het wijzigen van een websitenaam geen Linux-rename vereist.
- **Klant-verbinding:** geef de gebruiker na aanmaak zijn SFTP-gegevens terug (`host`, poort `2222`, `username` en uploadmap `/www`). De private key blijft altijd bij de klant (of wordt éénmalig bij aanmaak gedownload).

---

### Voor de Webserver (Jordy) — Websitebestanden koppelen

De webserver mount hetzelfde named volume `website-files` **met schrijfrechten** (zonder `:ro`), omdat Laravel moet kunnen schrijven in mappen zoals `storage/` en `bootstrap/cache/`:

```yaml
services:
  webserver:
    # ...
    volumes:
      - website-files:/srv/sites
```

*(Indien er per website een losse webserver-container wordt gestart, kan dat eveneens op dit named volume via Docker's `volume.subpath` naar `<username>/www`.)*

- **Document root:** `/srv/sites/<username>/www` (voor Laravel: `/srv/sites/<username>/www/public`).
- **Afgestemde GID (`40000`):** `add-user.sh` zet groep `WEBSERVER_GID` (standaard `40000`, instelbaar in `docker-compose.yaml`) en rechten `2770` op `/srv/sites/<username>/www`.
- **Nginx + PHP-FPM in dezelfde groep:** PHP-FPM draait als gebruiker/groep `app` (`40000:40000`). Door in de webserver-`Dockerfile` ook `nginx` aan groep `app` (`40000`) toe te voegen, kunnen zowel Nginx (statische bestanden / `public/`) als PHP-FPM (uitvoeren + schrijven in `storage/` en `bootstrap/cache/`) bij de sitebestanden terwijl `others` op `0` blijft.
- **Rechten op geüploade bestanden (`-u 0007` + setgid `2770`):**
  - Nieuwe submappen krijgen automatisch `drwxrws---` (`2770`) met groep `40000` → PHP (`40000`) kan er nieuwe cache-/logbestanden in aanmaken.
  - Bestanden die een klant vanaf zijn PC uploadt (standaard lokaal `644`) krijgen `-rw-r-----` (`640`) met groep `40000` → Nginx en PHP kunnen `.php`-code lezen/uitvoeren zonder dat PHP de geüploade broncode kan overschrijven.

---

## Architectuur & Permissiemodel

### Mappen- en bestandsrechten in de container

| Pad in container | Eigenaar:Groep | Rechten | Functie & beveiligingsreden |
| :--- | :--- | :--- | :--- |
| `/srv/sites/<user>` | `root:root` | `755` | Chroot-root ("kluis") van de klant. Moet van `root` zijn en niet schrijfbaar voor anderen (harde veiligheidseis van OpenSSH). `5` voor anderen laat gebruiker en webserver er doorheen. |
| `/srv/sites/<user>/www` | `<user>:40000` | `2770` | Enige schrijfmap voor websitebestanden. Volledige rechten voor klant (`7`) en webserver-groep (`7`), niets voor anderen (`0`). De `2` (setgid-bit) zorgt dat nieuwe bestanden en submappen automatisch groep `40000` erven. |
| `/var/lib/sftp-state` | `root:root` | `755` | Named volume (`sftp-state`) voor persistente SFTP-state. |
| `/var/lib/sftp-state/host_keys` | `root:root` | `700` | Map voor de persistente server host key (`ssh_host_ed25519_key`), alleen toegankelijk voor `root`. |
| `/var/lib/sftp-state/authorized_keys` | `root:root` | `755` | Centrale map voor gebruikers-public keys buiten de chroot. |
| `/var/lib/sftp-state/authorized_keys/<user>` | `root:root` | `644` | Public key van `<user>`. Door `root` beheerd zodat de klant zijn eigen toegangskeys niet kan wijzigen; leesbaar voor `sshd`. |
| `/var/lib/sftp-state/users.db` | `root:root` | `600` | Persistente lijst van gebruikers in formaat `<username>:<uid>`, alleen lees-/schrijfbaar voor `root`. |
| `/etc/ssh/sshd_config` | `root:root` | `644` | Geharde OpenSSH-serverconfiguratie. |
| `/usr/local/bin/*.sh` | `root:root` | `700` | Beheerscripts (`entrypoint.sh`, `add-user.sh`, `change-key.sh`, `delete-user.sh`), uitsluitend voor `root`. |

### Belangrijkste instellingen in `config/sshd_config`
- `HostKey /var/lib/sftp-state/host_keys/ssh_host_ed25519_key`: gebruikt alleen de persistente `ed25519` server-identiteit op het state-volume.
- `PermitRootLogin no`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `PermitEmptyPasswords no`, `StrictModes yes`: laat uitsluitend SSH public keys toe.
- `AuthorizedKeysFile /var/lib/sftp-state/authorized_keys/%u`: `%u` wordt bij het inloggen automatisch vervangen door de gebruikersnaam.
- `AllowTcpForwarding no`, `AllowAgentForwarding no`, `X11Forwarding no`, `PermitTunnel no`, `PermitTTY no`: voorkomt dat de container als proxy/tunnel of interactieve shell misbruikt wordt.
- `Subsystem sftp internal-sftp`, `ChrootDirectory /srv/sites/%u`, `ForceCommand internal-sftp -u 0007`: dwingt SFTP af binnen de chroot en past umask `0007` toe op uploads zodat `others` altijd `0` blijft terwijl groep `40000` toegang behoudt. `internal-sftp` is ingebouwd in `sshd` zelf, waardoor er geen externe binaries of libraries in elke klant-chroot gekopieerd hoeven te worden.

---

## Stappenplan: hoe deze container is opgebouwd

Dit stappenplan legt stap voor stap uit hoe de container vanaf nul is opgebouwd en getest, zodat medestudenten elke beslissing makkelijk kunnen volgen of opnieuw kunnen uitvoeren.

### Stap 1 — Minimaal Alpine-image & `ed25519` host key
- Gestart vanuit Alpine Linux (klein image, weinig bloat) met OpenSSH.
- Een eigen server-identiteit (host key) aangemaakt met `ssh-keygen -t ed25519`.
  - *Verschil om te onthouden:* de **host key** bewijst de identiteit van de *server* aan de client (`~/.ssh/known_hosts`), terwijl een **user key** de identiteit van de *klant* aan de server bewijst (`/var/lib/sftp-state/authorized_keys/<user>`).
- Configuratie gevalideerd met `/usr/sbin/sshd -t` (geen output = geldig).

### Stap 2 — `sshd` als PID 1 in Docker Compose
- `sshd` gestart in exec-vorm (`exec /usr/sbin/sshd -D -e` vanuit `entrypoint.sh`):
  - `-D` (*no daemonize*): houdt `sshd` op de voorgrond zodat de container blijft draaien.
  - `-e`: stuurt logs naar `stderr`, zodat alles zichtbaar is via `docker compose logs`.
- Poort `22` tijdens lokaal ontwikkelen alleen gebonden aan `127.0.0.1:2222:22` (*defense-in-depth*, niet bereikbaar vanaf andere toestellen op bv. school-wifi).
- Opslag gekoppeld aan Docker **named volumes** (`website-files:/srv/sites` en `sftp-state:/var/lib/sftp-state`) in plaats van bind mounts, zodat Linux-UID's en permissies in de container niet botsen met gebruikers op het host-systeem.

### Stap 3 — Chroot-structuur, gebruiker & permissies testen
- Eerst met één testgebruiker (`site1`) het permissiemodel bewezen:
  - Gebruiker aangemaakt met `adduser -D -H -s /sbin/nologin site1` (`-D` zonder wachtwoord, `-H` zonder home-map, `-s /sbin/nologin` zonder interactieve shell).
  - Accountstatus in `/etc/shadow` omgezet van `!` (gelocked — blokkeert op Alpine ook SSH-keys) naar `*` (wachtwoord uit, SSH-key wél toegestaan) via `echo "site1:*" | chpasswd -e`.
  - Chroot-root `/srv/sites/site1` (`root:root`, `755`) en schrijfmap `/srv/sites/site1/www` opgezet.
  - Public key opgeslagen buiten de chroot en buiten schrijfrechten van de klant (`root:root`, `644`).

### Stap 4 — Geharde `sshd_config` schrijven & valideren
- Alle default-regels vervangen door een minimale, expliciete `config/sshd_config` met `%u`-placeholders voor zowel `AuthorizedKeysFile` als `ChrootDirectory`, en `ForceCommand internal-sftp`.
- Gekopieerd in de `Dockerfile` naar `/etc/ssh/sshd_config` (`chmod 644`) en getest met `docker compose exec filesystem /usr/sbin/sshd -t`.

### Stap 5 — SFTP-, chroot- en shell-isolatie bewijzen
Vanaf de host getest met `sftp -P 2222` en `ssh -p 2222`:
- `pwd` toonde `/` en `ls -la` toonde alleen `www`.
- `cd ..` bleef in `/` en `mkdir verboden` in `/` faalde met `Permission denied` (chroot + root-eigenaarschap werkt).
- `cd www` → `put` en `rm` werkten zonder fouten.
- Gewone `ssh`-login werd direct geweigerd met `This service allows sftp connections only.`.

### Stap 6 — Dynamisch aanmaakscript (`add-user.sh`), multi-user isolatie & opschonen
- De handmatige stappen uit Stap 3 gegoten in `scripts/add-user.sh` (`#!/bin/sh`, `set -eu`, argumenten `$1` = `USERNAME` en `$2` = `PUBKEY`, `chpasswd -e >/dev/null 2>&1`).
- Live een tweede gebruiker (`site2`) aangemaakt zonder `sshd` te herstarten, en bewezen dat:
  - `site2` de bestanden van `site1` niet kan zien,
  - inloggen als `site1` met de key van `site2` wordt geweigerd.
- Daarna de `Dockerfile` opgeschoond (`alpine:3.21`, alleen `openssh-server` en `openssh-keygen` met `--no-cache`, geen testgebruikers of keys in het image).

### Stap 7 — Persistentie via `sftp-state` volume & `entrypoint.sh`
- Een tweede named volume `sftp-state:/var/lib/sftp-state` toegevoegd voor `host_keys/`, `authorized_keys/` en `users.db`.
- `scripts/entrypoint.sh` gemaakt als `ENTRYPOINT`:
  - Zet de mappenstructuur en strikte permissies (`700` op `host_keys`, `600` op `users.db`) klaar.
  - Genereert de `ed25519` host key enkel wanneer deze nog niet bestaat (voorkomt `REMOTE HOST IDENTIFICATION HAS CHANGED` na container-herbouw).
  - Leest `users.db` (`<username>:<uid>`) uit en herstelt elke gebruiker met zijn oorspronkelijke UID (`adduser -D -H -u "$USER_UID"`), zodat bestands-eigenaarschap op `website-files` altijd blijft kloppen.
  - Start daarna `exec /usr/sbin/sshd -D -e` als PID 1.

### Stap 8 — Volledig accountbeheer & webserver-permissies (`WEBSERVER_GID`, `2770`, `-u 0007`)
- `scripts/change-key.sh` toegevoegd om een SSH public key van een bestaande gebruiker live te vervangen (checkt eerst `id "$USERNAME"`).
- `scripts/delete-user.sh` toegevoegd om Linux-gebruiker, `/srv/sites/<user>`, `authorized_keys/<user>` en de exacte regel `^<user>:` uit `users.db` op te ruimen.
- `WEBSERVER_GID=40000` configureerbaar gemaakt via `docker-compose.yaml` (met fallback `${WEBSERVER_GID:-40000}` in `add-user.sh`), `/www` op `2770` gezet en `ForceCommand internal-sftp -u 0007` toegevoegd zodat de Laravel/Nginx-container (`app` / GID `40000`) bestanden kan lezen en in submappen kan schrijven zonder rechten aan `others` te geven.
- Volledige end-to-end test gedraaid (`add-user` met overlappende prefix `testsite1`/`testsite10`, SFTP-upload met verificatie van `drwxrws---` / `-rw-r-----` en groep `40000`, `change-key`, `docker compose down && up -d` persistentiecheck met `StrictHostKeyChecking=yes`, en `delete-user` + herstartcheck).

---

## Geparkeerde aandachtspunten (voor doorontwikkeling)

- **Extra inputvalidatie in scripts:** naast validatie in de API is het een goede extra laag (*defense-in-depth*) om `$USERNAME` ook direct in `add-user.sh`, `change-key.sh` en `delete-user.sh` te valideren (geen lege waarde, `root`, of padtekens zoals `..` / `/`).
- **Eind-integratietest met API & Webserver:** gezamenlijk verifiëren dat Daan's API de beheerscripts aanroept en dat Jordy's Nginx + PHP-FPM-container (met `nginx` in groep `app` / GID `40000`) geüploade Laravel-bestanden direct kan serveren en wegschrijven in `storage/`.
- **Backup-strategie:** sitebestanden (`website-files`), `sftp-state` en MariaDB `.sql`-dumps periodiek back-uppen op een aparte locatie buiten schrijfrechten van SFTP-gebruikers.
