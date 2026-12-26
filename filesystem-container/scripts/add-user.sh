#!/bin/sh
set -eu # Stopt bij een fout of lege variabelen.

# Variabelen aanmaken.
USERNAME="$1"
PUBKEY="$2"

# User aanmaken en mappenstructuur + chroot aanmaken + rechten goed zetten.
adduser -D -H -s /sbin/nologin "$USERNAME"
mkdir -p "/srv/sites/$USERNAME/www"
echo "$PUBKEY" > "/etc/ssh/authorized_keys/$USERNAME"
chmod 644 "/etc/ssh/authorized_keys/$USERNAME"
chown "$USERNAME:$USERNAME" "/srv/sites/$USERNAME/www"
chmod 750 "/srv/sites/$USERNAME/www"
echo "$USERNAME:*" | chpasswd -e >/dev/null 2>&1

# Laten weten aan gebruiker/API dat script gelukt is.
echo "gebruiker $USERNAME is aangemaakt!"