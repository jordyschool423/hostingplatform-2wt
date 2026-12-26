# Fileserver Container (SFTP) — SKIL2.1

Prototype van de SFTP-fileserver voor het API-gestuurde PHP/MySQL-hostingplatform (SKIL2.1, Thomas More Geel — demo 8 januari 2027).  
Onderdeel van **Bart** (webserver filesystem / fileserver).

*Laatst bijgewerkt: 26 december 2026*

---

## Doel van deze container

Websitebestanden (`.php`, `.html`, `.css`, media, ...) veilig opslaan en per klant geïsoleerd aanbieden via **SFTP over SSH**, met een zo klein mogelijk aanvalsoppervlak:

* **Basisimage:** Alpine Linux (`apk --no-cache`) tegen onnodige bloat.
* **Protocol:** SFTP over SSH (poort `22`), geen SMB.
* **Server-identiteit:** alleen een `ed25519` host key (`/etc/ssh/ssh_host_ed25519_key`).
* **Authenticatie:** alleen SSH public keys (geen wachtwoorden, geen root-login).
* **Isolatie:** geen interactieve shell (`/sbin/nologin`), geen home-directory (`-H`), alleen SFTP binnen een eigen chroot per gebruiker.
* **Netwerk tijdens ontwikkeling:** poort `22` alleen gebonden aan `127.0.0.1:2222` (niet bereikbaar vanaf andere toestellen op het lokale netwerk).

> **Scope-afbakening database:** live databestanden van MariaDB (`/var/lib/mysql`) horen *niet* op deze SFTP-fileserver, maar op een eigen Docker volume bij de database-container. Deze fileserver bewaart uitsluitend sitebestanden.

---

## Huidige mappen- en bestandsstructuur

```text
filesystem-container/
├── Dockerfile              # Bouwt het Alpine + OpenSSH image en zet testgebruiker/rechten klaar
├── docker-compose.yaml     # Start de service 'filesystem' met named volume en lokale poortmapping
├── config/
│   └── sshd_config         # Geharde OpenSSH-config (alleen ed25519, public keys, internal-sftp + chroot op %u)
├── keys/
│   └── site1.pub           # Public key van testgebruiker site1 (private key blijft buiten de repo in ~/.ssh/)
└── README.md               # Deze documentatie
```

---

## Wat er nu gebouwd is en waarom

### 1. Container & Compose (`Dockerfile` + `docker-compose.yaml`)
* **`sshd` als PID 1:** gestart in exec-vorm met `/usr/sbin/sshd -D -e` zodat de daemon op de voorgrond draait (container blijft leven) en logs naar `stderr` (`docker compose logs`) stuurt.
* **Named volume (`website-files:/srv/sites`):** bewust gekozen boven een bind mount, zodat container-UID's/permissies niet botsen met gebruikers op het host-systeem. Bij de eerste start op een leeg volume neemt Docker de mappen en rechten uit de `Dockerfile` automatisch over. Opruimen kan via `docker compose down -v`.
* **Lokale poortmapping (`127.0.0.1:2222:22`):** *defense-in-depth* tijdens lokaal testen zodat de testserver niet openstaat op bv. school-wifi.

### 2. Mappenstructuur & permissiemodel (FHS + SFTP-chroot)
Opslag gebeurt onder `/srv/sites/` (conform Linux FHS: `/srv` = *service data*). Per klant wordt een eigen chroot-structuur gebruikt waarbij de mapnaam overeenkomt met de gebruikersnaam (zodat OpenSSH later algemeen met `%u` kan werken):

| Pad in container | Eigenaar:Groep | Rechten | Functie & reden |
| :--- | :--- | :--- | :--- |
| `/srv/sites/site1` | `root:root` | `755` | Chroot-root ("kluis") van `site1`. Moet van `root` zijn en niet schrijfbaar voor anderen (harde veiligheidseis van OpenSSH). `5` voor anderen is nodig zodat `site1` erdoorheen mag. |
| `/srv/sites/site1/www` | `site1:site1` | `750` | Schrijfmap voor websitebestanden (`.php`, HTML, ...). `site1` heeft volledige rechten (`7`), groep `site1` alleen lezen/doorheen (`5`), andere gebruikers niets (`0`). |
| `/etc/ssh/authorized_keys` | `root:root` | `755` | Centrale, door `root` beheerde map voor gebruikers-public keys buiten de chroot. |
| `/etc/ssh/authorized_keys/site1` | `root:root` | `644` | Public key van `site1`. Door `root` beheerd zodat de gebruiker zijn eigen toegangskeys niet kan wijzigen; leesbaar voor `sshd` namens `site1`. *(Optioneel aan te scherpen naar `root:site1` met `640`.)* |

### 3. Testgebruiker `site1`
* Aangemaakt met `adduser -D -H -s /sbin/nologin site1`: geen interactieve shell, geen overbodige `/home/site1`.
* Accountstatus in `/etc/shadow` gezet van `!` (gelocked — blokkeert op Alpine ook SSH-keys) naar `*` (wachtwoord uitgeschakeld, maar SSH-key login toegestaan) via `echo 'site1:*' | chpasswd -e` (zonder extra pakket zoals `shadow`/`usermod`).

### 4. Geharde OpenSSH-config (`config/sshd_config`)
* **Identiteit & authenticatie:** alleen `ed25519` host key, geen root-login (`PermitRootLogin no`), geen wachtwoorden of keyboard-interactive (`PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `PermitEmptyPasswords no`), public keys uit `/etc/ssh/authorized_keys/%u` met `StrictModes yes`.
* **Geen shell of forwarding:** `AllowTcpForwarding no`, `AllowAgentForwarding no`, `X11Forwarding no`, `PermitTunnel no`, `PermitTTY no`.
* **SFTP-only chroot:** globaal `Subsystem sftp internal-sftp`, `ChrootDirectory /srv/sites/%u` en `ForceCommand internal-sftp`, zodat elke nieuwe gebruiker automatisch geïsoleerd wordt zonder `sshd_config` te hoeven aanpassen.

---

## Handige commando's tijdens ontwikkelen

* **Vers bouwen zonder cache:** `docker compose build --no-cache`
* **Starten:** `docker compose up -d`
* **Stoppen + named volume opruimen:** `docker compose down -v`
* **Status en logs bekijken:** `docker compose ps` en `docker compose logs`
* **Binnenstappen in draaiende container:** `docker compose exec filesystem sh`
* **Config testen in container:** `/usr/sbin/sshd -t`

---

## Voortgang & vervolgstappen

- [x] **Stap 1:** `ed25519` host key op `/etc/ssh/ssh_host_ed25519_key` en `sshd -t` zonder fouten.
- [x] **Stap 2:** `sshd` als PID 1 in Docker Compose met alleen poort 22 (`127.0.0.1:2222:22`); container blijft draaien.
- [x] **Stap 3a:** Testgebruiker `site1` zonder shell/home + chroot-mappenstructuur en permissies op named volume.
- [x] **Stap 3b:** `ed25519` gebruikerskey gegenereerd op host, alleen `.pub` in `/etc/ssh/authorized_keys/site1`, account op `*` in `/etc/shadow`.
- [x] **Stap 3c:** `config/sshd_config` invullen (alleen `ed25519`, geen root, geen wachtwoorden, geen forwarding, `AuthorizedKeysFile /etc/ssh/authorized_keys/%u`, `internal-sftp` + `ChrootDirectory /srv/sites/%u`), kopiëren in `Dockerfile` en testen met `sshd -t`.
- [x] **Stap 4:** Vanaf de host verbinden via `sftp` als `site1` en bewijzen dat uploaden in `www` werkt én uitbreken uit de chroot of een shell openen niet lukt.
- [ ] **Stap 5:** Tweede gebruiker (`site2`) aanmaken — direct via een eerste eigen aanmaakscriptje — en isolatie tussen `site1` en `site2` bewijzen.
- [ ] **Stap 6:** Opschonen voor definitief image (Alpine-versie pinnen, overbodige `apk update --no-cache` weghalen, nagaan of `openssh-server` + `openssh-sftp-server` volstaat i.p.v. heel `openssh`, `.gitignore` voor testkeys indien gewenst).

---

## Geparkeerde aandachtspunten (voor team / later)

* **Dynamische provisioning (met Daan's API):** zodra `site1` en `site2` bewezen zijn, de gebruikers- en map-aanmaak gieten in een herbruikbaar script dat door de API aangeroepen kan worden (gekoppeld aan Mathias' 3rd-party auth op de API-laag).
* **Koppeling met webserver (met Jordy):** afspreken hoe de webserver het named volume `website-files` aankoppelt (bv. read-only `:ro` en via groepsrechten).
* **Persistentie bij container-herbouw:** `/srv/sites` staat al op het named volume `website-files`, maar de SSH host key en dynamisch aangemaakte gebruikers (met vaste UID's + public keys) leven nu nog in de containerlaag. Voor de definitieve versie vastleggen via een klein state-volume of synchronisatie vanuit de API/database bij opstarten (`entrypoint.sh`), zodat UID's op `website-files` en de server-identiteit behouden blijven.
* **Backup-strategie:** sitebestanden (volume `website-files`) en MariaDB `.sql`-dumps periodiek back-uppen op een aparte locatie buiten schrijfrechten van SFTP-gebruikers.
