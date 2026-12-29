#!/bin/sh
set -eu # Stopt bij een fout

# Variabelen
USERNAME='$1'

# User en mappen verwijderen
deluser "$USERNAME"
rm -fr "/srv/sites/$USERNAME"
rm -f "/var/lib/sftp-state/authorized_keys/$USERNAME"
