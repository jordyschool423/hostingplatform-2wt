#!/bin/sh
set -eu # Stopt bij fouten

# Variabelen
SFTP_STATE_PATH="/var/lib/sftp-state"

# Mappen, rechten en users.db klaar zetten op het volume
mkdir -p "$SFTP_STATE_PATH/host_keys"
mkdir -p "$SFTP_STATE_PATH/authorized_keys"
touch "$SFTP_STATE_PATH/users.db"
chmod 755 "$SFTP_STATE_PATH"
chmod 755 "$SFTP_STATE_PATH/authorized_keys"
chmod 700 "$SFTP_STATE_PATH/host_keys"
chmod 600 "$SFTP_STATE_PATH/users.db"

# host key checken en/of aanmaken
if [ ! -f "$SFTP_STATE_PATH/host_keys/ssh_host_ed25519_key" ]; then
    ssh-keygen -t ed25519 -f "$SFTP_STATE_PATH/host_keys/ssh_host_ed25519_key" -N ""
fi

# users uit users.db terugzetten.
while IFS=: read -r USERNAME USER_UID; do
    [ -z "$USERNAME" ] && continue
    if ! id "$USERNAME" >/dev/null 2>&1; then
        adduser -D -H -u "$USER_UID" -s /sbin/nologin "$USERNAME"
        echo "$USERNAME:*" | chpasswd -e >/dev/null 2>&1
    fi
done < "$SFTP_STATE_PATH/users.db"

# sshd starten als PID1
exec /usr/sbin/sshd -D -e
