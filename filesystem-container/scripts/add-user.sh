#!/bin/sh
set -eu # Stopt bij een fout of lege variabelen.

# Variabelen aanmaken.
USERNAME="$1"
PUBKEY="$2"
WEBSERVER_GID="${WEBSERVER_GID:-40000}"

# User aanmaken en mappenstructuur + chroot aanmaken + rechten goed zetten.
adduser -D -H -s /sbin/nologin "$USERNAME"
mkdir -p "/srv/sites/$USERNAME/www"
echo "$PUBKEY" > "/var/lib/sftp-state/authorized_keys/$USERNAME"
chmod 644 "/var/lib/sftp-state/authorized_keys/$USERNAME"
chown "$USERNAME:$WEBSERVER_GID" "/srv/sites/$USERNAME/www"
chmod 2770 "/srv/sites/$USERNAME/www"
echo "$USERNAME:*" | chpasswd -e >/dev/null 2>&1

# User persistent aanmaken in users.db die ook in het named volume komen.
echo "$USERNAME:$(id -u "$USERNAME")" >> /var/lib/sftp-state/users.db

# Laten weten aan gebruiker/API dat script gelukt is.
echo "User $USERNAME has been created!"
