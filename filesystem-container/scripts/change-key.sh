#!/bin/sh
set -eu #Stopt bij fouten

# Variabelen
USERNAME="$1"
PUBKEY="$2"

# Controleren of user bestaat
id "$USERNAME" >/dev/null 2>&1

# Key wijzigen
echo "$PUBKEY" > "/var/lib/sftp-state/authorized_keys/$USERNAME"
chmod 644 "/var/lib/sftp-state/authorized_keys/$USERNAME"

# Bevestiging doorgeven
echo "key from user $USERNAME changed succesfully!"
