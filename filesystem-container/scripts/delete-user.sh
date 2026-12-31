#!/bin/sh
set -eu # Stopt bij een fout

# Variabelen
USERNAME="$1"

# User en mappen verwijderen
deluser "$USERNAME"
rm -fr "/srv/sites/$USERNAME"
rm -f "/var/lib/sftp-state/authorized_keys/$USERNAME"

# User uit users.db halen
sed -i "/^${USERNAME}:/d" /var/lib/sftp-state/users.db

# Feedback als het script geslaagd is
echo "$USERNAME is deleted successfully!"
