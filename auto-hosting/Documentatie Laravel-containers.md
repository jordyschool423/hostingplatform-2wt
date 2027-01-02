# Documentatie Hosting-containers

## Overzicht

De omgeving draait een Laravel-applicatie met twee containers. Nginx en PHP-FPM zitten samen in één container, MariaDB in een tweede.

| Service | Containernaam | Image | Poort | Opslag |
| --- | --- | --- | --- | --- |
| `webserver` | `laravel-webserver` | eigen build op `nginx:1.31.10-alpine` | 8081 (host) naar 8081 (container) | `./laravel` op `/var/www/html` |
| `mariadb` | `laravel-mariadb` | `mariadb:11.8` | niet gepubliceerd | volume `mariadb_data` op `/var/lib/mysql` |

Een aanvraag loopt zo: browser → poort 8081 → Nginx → Unix-socket `/run/php/php-fpm.sock` → PHP-FPM → MariaDB (hostnaam `mariadb`).

## Dockerfile

**Basisimage:** `nginx:1.31.10-alpine`.

**PHP 8.4:** geïnstalleerd met `apk`: `cli`, `fpm`, `pdo`, `pdo_mysql`, `mbstring`, `curl`, `xml`, `dom`, `session`, `tokenizer`, `bcmath`, `ctype`, `fileinfo` en `openssl`. Composer is niet geïnstalleerd.

**PHP-FPM-configuratie** (`/etc/php84/php-fpm.d/www.conf`, aangepast met `sed`):

- FPM luistert op de socket `/run/php/php-fpm.sock`.
- De socket is eigendom van `nginx:nginx` met rechten `0660`, zodat Nginx ermee kan verbinden.
- De PHP-processen draaien als gebruiker en groep `app` (UID en GID 40000).

**Opstarten:** `php-fpm84 -D` start PHP-FPM op de achtergrond. Daarna vervangt `exec nginx -g 'daemon off;'` de shell, zodat Nginx het hoofdproces (PID 1) wordt. Als PHP-FPM later stopt, blijft de container gewoon draaien.

## Nginx-configuratie

| Instelling | Waarde | Betekenis |
| --- | --- | --- |
| `worker_connections` | 1024 | maximum aantal verbindingen per worker |
| `sendfile` | aan | efficiënt versturen van statische bestanden |
| `keepalive_timeout` | 65 | seconden dat een verbinding open blijft |
| `listen` | 8081 | poort in de container |
| `server_name` | 127.0.0.1 | als enig serverblok beantwoordt het ook andere hostnamen |
| `root` | `/usr/share/nginx/html/public` | webroot |

Afhandeling van aanvragen:

- `location /` zoekt eerst het bestand of de map en stuurt anders door naar `index.php` met de querystring.
- Alleen `index.php` wordt via FastCGI uitgevoerd, met vergrote buffers. De header `X-Powered-By` wordt verborgen.
- Elk ander `.php`-bestand geeft een 404.
- Bestanden die met `.ht` beginnen worden geweigerd.
- Een 404 van Nginx wordt door `index.php` afgehandeld.

## Docker Compose

**webserver** wordt gebouwd uit de huidige map en start pas wanneer MariaDB `healthy` is.

**mariadb** maakt bij de eerste start de database `laravel` en de gebruiker `laravel` aan. De wachtwoorden staan in `compose.yaml`. Wijzigingen aan deze variabelen hebben geen effect meer zodra het volume bestaat.

**Healthcheck:** `healthcheck.sh --connect --innodb_initialized`, elke 5 seconden, timeout 5 seconden, 10 pogingen, startperiode 30 seconden.

Beide services hebben `restart: unless-stopped`.

## Installatie en gebruik

Mapstructuur:

```
project/
├── Dockerfile
├── nginx.conf
├── compose.yaml
└── laravel/        (de Laravel-applicatie)
```

1. Zorg dat `laravel/vendor` bestaat (voer `composer install` buiten deze container uit).
2. Zet in `laravel/.env` de databasegegevens:

```
DB_CONNECTION=mariadb
DB_HOST=mariadb
DB_PORT=3306
DB_DATABASE=laravel
DB_USERNAME=laravel
DB_PASSWORD=laravelpassword
```


3. Bouw en start, en initialiseer Laravel (`key:generate` alleen als `APP_KEY` nog leeg is; dit vereist dat `app` in `.env` mag schrijven, anders vul je de sleutel buiten de container in):
(dit wordt nog voorzien in het script om de container automatisch op te starten)

```
docker compose up -d --build
docker compose exec -u app -w /var/www/html webserver php84 artisan key:generate
docker compose exec -u app -w /var/www/html webserver php84 artisan migrate
```

De applicatie is daarna bereikbaar op `http://localhost:8081` (na de correctie hieronder).

## Beheer

| Taak | Commando |
| --- | --- |
| Status bekijken | `docker compose ps` |
| Logs volgen | `docker compose logs -f` |
| Nginx-configuratie testen | `docker compose exec webserver nginx -t` |
| Shell in de webserver | `docker compose exec webserver sh` |
| Opnieuw bouwen na wijziging | `docker compose up -d --build` |
| Stoppen | `docker compose down` |

`docker compose down -v` verwijdert ook het volume `mariadb_data` en dus alle databasegegevens.

Back-up van de database:

```
docker compose exec -T mariadb mariadb-dump -u root -prootpassword laravel > backup.sql
```

