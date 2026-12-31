#!/bin/sh
# Gebruik: ./scripts/get-token.sh <gebruiker> <wachtwoord>   -> print het access token
set -eu
AUTH_URL="${AUTH_URL:-http://localhost:8080/realms/hostingplatform}"
ANTWOORD=$(curl -sS "$AUTH_URL/protocol/openid-connect/token" \
  -d grant_type=password -d client_id=hosting-cli \
  --data-urlencode "username=$1" --data-urlencode "password=$2")
TOKEN=$(printf '%s' "$ANTWOORD" | sed -n 's/.*"access_token":"\([^"]*\)".*/\1/p')
if [ -z "$TOKEN" ]; then echo "Geen token gekregen: $ANTWOORD" >&2; exit 1; fi
echo "$TOKEN"
