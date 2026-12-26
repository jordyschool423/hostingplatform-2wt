# Fileserver Container (SFTP) — Hostingplatform (SKIL2.1)

Geharde **SFTP-fileserver** op basis van Alpine Linux voor het API-gestuurde PHP/MySQL-hostingplatform (**SKIL2.1 — Thomas More Geel**, demo 8 januari 2027).  
Onderdeel: **webserver filesystem / fileserver (Bart)**.

*Laatst bijgewerkt: 26 december 2026*

---

## Overzicht

Deze container slaat websitebestanden (`.php`, `.html`, `.css`, media, ...) veilig en per klant geïsoleerd op via **SFTP over SSH**, met een zo klein mogelijk aanvalsoppervlak:

- **Minimaal image:** `alpine:3.21` met uitsluitend `openssh-server` en `openssh-keygen` (`--no-cache`).
- **Alleen SFTP over SSH:** poort `22` (lokaal gemapt op `127.0.0.1:2222`), geen SMB/FTP en geen interactieve shell.
- **Sterke cryptografie:** alleen een `ed25519` host key (`/etc/ssh/ssh_host_ed25519_key`).
- **Key-only authenticatie:** geen root-login, geen wachtwoorden, geen keyboard-interactive authenticatie.
- **Volledige klantisolatie:** elke gebruiker krijgt `/sbin/nologin`, geen home-directory (`-H`) en een eigen OpenSSH-chroot (`/srv/sites/%u`) via `internal-sftp`.
- **Geen hardcoded gebruikers:** het image start leeg; nieuwe gebruikers worden dynamisch aangemaakt via `/usr/local/bin/add-user.sh` zonder `sshd` te herstarten.

> **Scope-afbakening database:** live databestanden van MariaDB (`/var/lib/mysql`) horen *niet* op deze fileserver, maar op een eigen Docker volume bij de database-container. Deze container beheert uitsluitend websitebestanden onder `/srv/sites`.

---

## Mappen- en bestandsstructuur

```text
filesystem-container/
├── Dockerfile              # Bouwt het minimale Alpine 3.21 + OpenSSH image (zonder testgebruikers)
├── docker-compose.yaml     # Start de service 'filesystem' met named volume en lokale poortmapping
├── config/
│   └── sshd_config         # Geharde OpenSSH-config (ed25519, public keys, internal-sftp + chroot per %u)
├── scripts/
│   └── add-user.sh         # Provisioning-script om dynamisch gebruikers, mappen en SSH-keys aan te maken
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
gebruiker site1 is aangemaakt!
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

### 4. Verifiëren dat een gewone SSH-shell geweigerd wordt
```bash
ssh -p 2222 -i ~/.ssh/site1 site1@127.0.0.1
```
Verwachte output:
```text
This service allows sftp connections only.
Connection to 127.0.0.1 closed.
```

### 5. Handige beheercommando's
| Actie | Commando |
| :--- | :--- |
| Logs bekijken | `docker compose logs -f filesystem` |
| OpenSSH-config controleren | `docker compose exec filesystem /usr/sbin/sshd -t` |
| Shell openen als beheerder (`root`) | `docker compose exec filesystem sh` |
| Stoppen + volume volledig opruimen | `docker compose down -v` |

---

## How-to voor teamgenoten (integratie)

### Voor de API (Daan) — Nieuwe klanten automatisch aanmaken

De fileserver is bewust zo ontworpen dat de API geen Linux-commando's of OpenSSH-permissies hoeft te kennen. De API hoeft uitsluitend het script `/usr/local/bin/add-user.sh` in de draaiende `filesystem`-container aan te roepen.

#### 1. Service opnemen in de gezamenlijke `docker-compose.yaml`
```yaml
services:
  filesystem:
    build: ./filesystem-container
    volumes:
      - website-files:/srv/sites
    ports:
      - "127.0.0.1:2222:22"   # Tijdens productie/demo eventueel aanpassen naar gewenste interface/poort

volumes:
  website-files:
```

#### 2. Contract van `add-user.sh`
Het script staat in de container op `/usr/local/bin/add-user.sh` (in `$PATH`, rechten `700`, eigendom van `root`).

**Aanroep (via Docker CLI / Docker Compose of Docker Engine API `exec`):**
```bash
docker compose exec -T filesystem add-user.sh "<username>" "<ssh_public_key>"
```
*(Gebruik `-T` bij geautomatiseerde/non-interactieve aanroepen vanuit code/scripts zodat Docker geen TTY probeert te openen.)*

| Parameter | Voorbeeld | Verwacht formaat / eisen |
| :--- | :--- | :--- |
| `$1` (`USERNAME`) | `site2` | Unieke gebruikersnaam (kleine letters, cijfers, `-` of `_`; geen spaties of padtekens zoals `..`). |
| `$2` (`PUBKEY`) | `ssh-ed25519 AAAA... site2` | Volledige SSH public key regel als **één** argument (inclusief quotes bij shell-aanroep). |

**Gedrag bij uitvoering:**
- Maakt Linux-gebruiker `<username>` aan zonder wachtwoord, home-map of shell (`/sbin/nologin`) en zet `/etc/shadow` op `*` voor key-authenticatie.
- Maakt `/srv/sites/<username>` (`root:root`, `755`) en `/srv/sites/<username>/www` (`<username>:<username>`, `750`) aan.
- Schrijft de public key weg naar `/etc/ssh/authorized_keys/<username>` (`root:root`, `644`).
- **Exitcode `0`** + `gebruiker <username> is aangemaakt!` op `stdout` bij succes.
- **Non-zero exitcode** bij fouten (dankzij `set -eu`, bv. als de gebruiker al bestaat of een argument ontbreekt).
- **`sshd` hoeft niet herstart te worden:** dankzij `%u` in `config/sshd_config` kan de nieuwe gebruiker direct na het commando inloggen via SFTP.

#### 3. Aandachtspunten voor de API-laag
- **Valideer `<username>` in de API** voordat het script wordt aangeroepen (bv. regex `^[a-z][a-z0-9_-]{1,31}$` en nooit `root`).
- **Klant-verbinding:** geef de gebruiker na aanmaak zijn SFTP-gegevens terug (`host`, poort `2222`, `username` en uploadmap `/www`). De private key blijft altijd bij de klant (of wordt éénmalig bij aanmaak gedownload).

---

### Voor de Webserver (Jordy) — Websitebestanden koppelen

De webserver kan hetzelfde named volume `website-files` mounten om de geüploade `.php`/`.html`-bestanden te serveren, bij voorkeur **read-only (`:ro`)**:

```yaml
services:
  webserver:
    # ...
    volumes:
      - website-files:/srv/sites:ro
```

- De document root van elke klant is `/srv/sites/<username>/www`.
- **Let op permissies:** `/srv/sites/<username>/www` staat momenteel op `750` (`<username>:<username>`). Stem samen af onder welke gebruiker/groep de webserver (bv. `www-data` of `nginx`) draait, zodat PHP/de webserver de bestanden kan lezen (via groepsrechten of een gedeelde webserver-groep).

---

## Architectuur & Permissiemodel

### Mappen- en bestandsrechten in de container

| Pad in container | Eigenaar:Groep | Rechten | Functie & beveiligingsreden |
| :--- | :--- | :--- | :--- |
| `/srv/sites/<user>` | `root:root` | `755` | Chroot-root ("kluis") van de klant. Moet van `root` zijn en niet schrijfbaar voor anderen (harde veiligheidseis van OpenSSH). `5` voor anderen laat de gebruiker er wel doorheen. |
| `/srv/sites/<user>/www` | `<user>:<user>` | `750` | Enige schrijfmap voor websitebestanden (`.php`, HTML, media, submappen). Volledige rechten voor de klant (`7`), lezen/doorheen voor groep (`5`), niets voor anderen (`0`). |
| `/etc/ssh/authorized_keys` | `root:root` | `755` | Centrale map voor gebruikers-public keys buiten de chroot. |
| `/etc/ssh/authorized_keys/<user>` | `root:root` | `644` | Public key van `<user>`. Door `root` beheerd zodat de klant zijn eigen toegangskeys niet kan wijzigen; leesbaar voor `sshd`. |
| `/etc/ssh/sshd_config` | `root:root` | `644` | Geharde OpenSSH-serverconfiguratie. |
| `/usr/local/bin/add-user.sh` | `root:root` | `700` | Provisioning-script, uitsluitend leesbaar en uitvoerbaar door `root`. |

### Belangrijkste instellingen in `config/sshd_config`
- `HostKey /etc/ssh/ssh_host_ed25519_key`: gebruikt alleen de `ed25519` server-identiteit.
- `PermitRootLogin no`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `PermitEmptyPasswords no`: laat uitsluitend SSH public keys toe.
- `AuthorizedKeysFile /etc/ssh/authorized_keys/%u`: `%u` wordt bij het inloggen automatisch vervangen door de gebruikersnaam.
- `AllowTcpForwarding no`, `AllowAgentForwarding no`, `X11Forwarding no`, `PermitTunnel no`, `PermitTTY no`: voorkomt dat de container als proxy/tunnel of interactieve shell misbruikt wordt.
- `Subsystem sftp internal-sftp`, `ChrootDirectory /srv/sites/%u`, `ForceCommand internal-sftp`: dwingt SFTP af binnen de chroot. `internal-sftp` is ingebouwd in `sshd` zelf, waardoor er geen externe binaries of libraries in elke klant-chroot gekopieerd hoeven te worden.

---

## Stappenplan: hoe deze container is opgebouwd

Dit stappenplan legt stap voor stap uit hoe de container vanaf nul is opgebouwd en getest, zodat medestudenten elke beslissing makkelijk kunnen volgen of opnieuw kunnen uitvoeren.

### Stap 1 — Minimaal Alpine-image & `ed25519` host key
- Gestart vanuit Alpine Linux (klein image, weinig bloat) met OpenSSH.
- Een eigen server-identiteit (host key) aangemaakt met `ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""`.
  - *Verschil om te onthouden:* de **host key** bewijst de identiteit van de *server* aan de client (`~/.ssh/known_hosts`), terwijl een **user key** de identiteit van de *klant* aan de server bewijst (`/etc/ssh/authorized_keys/<user>`).
- Configuratie gevalideerd met `/usr/sbin/sshd -t` (geen output = geldig).

### Stap 2 — `sshd` als PID 1 in Docker Compose
- `sshd` gestart in exec-vorm met `CMD ["/usr/sbin/sshd", "-D", "-e"]`:
  - `-D` (*no daemonize*): houdt `sshd` op de voorgrond zodat de container blijft draaien.
  - `-e`: stuurt logs naar `stderr`, zodat alles zichtbaar is via `docker compose logs`.
- Poort `22` tijdens lokaal ontwikkelen alleen gebonden aan `127.0.0.1:2222:22` (*defense-in-depth*, niet bereikbaar vanaf andere toestellen op bv. school-wifi).
- Opslag gekoppeld aan een Docker **named volume** (`website-files:/srv/sites`) in plaats van een bind mount, zodat Linux-UID's en permissies in de container niet botsen met gebruikers op het host-systeem.

### Stap 3 — Chroot-structuur, gebruiker & permissies testen
- Eerst met één testgebruiker (`site1`) het permissiemodel bewezen:
  - Gebruiker aangemaakt met `adduser -D -H -s /sbin/nologin site1` (`-D` zonder wachtwoord, `-H` zonder home-map, `-s /sbin/nologin` zonder interactieve shell).
  - Accountstatus in `/etc/shadow` omgezet van `!` (gelocked — blokkeert op Alpine ook SSH-keys) naar `*` (wachtwoord uit, SSH-key wél toegestaan) via `echo "site1:*" | chpasswd -e`.
  - Chroot-root `/srv/sites/site1` (`root:root`, `755`) en schrijfmap `/srv/sites/site1/www` (`site1:site1`, `750`) opgezet.
  - Public key opgeslagen in `/etc/ssh/authorized_keys/site1` (`root:root`, `644`), buiten de chroot en buiten schrijfrechten van de klant.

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
- De handmatige stappen uit Stap 3 gegoten in `scripts/add-user.sh` (`#!/bin/sh`, `set -eu`, argumenten `$1` = `USERNAME` en `$2` = `PUBKEY`, `chpasswd -e >/dev/null 2>&1` zodat ook `stderr` stil blijft).
- Gekopieerd naar `/usr/local/bin/add-user.sh` met rechten `700`.
- Live een tweede gebruiker (`site2`) aangemaakt zonder `sshd` te herstarten, en bewezen dat:
  - `site2` de bestanden van `site1` niet kan zien,
  - inloggen als `site1` met de key van `site2` wordt geweigerd.
- Daarna de `Dockerfile` opgeschoond voor oplevering:
  - Testgebruiker `site1` en `keys/site1.pub` volledig verwijderd zodat alle gebruikers via `add-user.sh` lopen.
  - Basisimage vastgezet op `alpine:3.21` (reproduceerbare builds).
  - Alleen `openssh-server` en `openssh-keygen` geïnstalleerd (`--no-cache`, geen overbodige `openssh-client` of losse `apk update`).

---

## Geparkeerde aandachtspunten (voor doorontwikkeling)

- **Persistentie bij container-herbouw:** `/srv/sites` staat al op het named volume `website-files`, maar de SSH host key en dynamisch aangemaakte gebruikers (`/etc/passwd`, `/etc/shadow`, `/etc/ssh/authorized_keys`) leven nu nog in de containerlaag. Voor de definitieve productie-opzet is een klein state-volume of synchronisatie vanuit de API/database bij opstarten (`entrypoint.sh`) met vaste UID's nodig, zodat eigenaarschap op `website-files` en de server-identiteit behouden blijven.
- **Extra beveiliging & beheer in scripts:** optioneel inputvalidatie op `USERNAME`/`PUBKEY` direct in `add-user.sh` toevoegen en een tegenhanger `delete-user.sh` voorzien als de API ook accounts moet kunnen opruimen.
- **Webserver-koppeling (Jordy):** leesrechten op `/srv/sites/<user>/www` (`750`) afstemmen met de gebruikers-/groepsconfiguratie van de webservercontainer.
- **Backup-strategie:** sitebestanden (`website-files`) en MariaDB `.sql`-dumps periodiek back-uppen op een aparte locatie buiten schrijfrechten van SFTP-gebruikers.
