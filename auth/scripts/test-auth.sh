#!/bin/sh
# Test Keycloak + de voorbeeld-API. Beide moeten draaien. Uitvoeren vanuit de map auth.
set -eu
eval "$(tr -d "\r" < .env)"   # ook met Windows-regeleinden
API="${API_URL:-http://localhost:8000}"
SITE="test$(date +%s)"
FAIL=0
A=$(./scripts/get-token.sh student-a "$DEMO_STUDENT_A_PASSWORD")
B=$(./scripts/get-token.sh student-b "$DEMO_STUDENT_B_PASSWORD")
ADMIN=$(./scripts/get-token.sh demo-admin "$DEMO_ADMIN_PASSWORD")

check() { # omschrijving, verwachte code, methode, pad, token
  if [ -n "$5" ]; then CODE=$(curl -s -o /dev/null -w '%{http_code}' -X "$3" -H "Authorization: Bearer $5" "$API$4")
  else CODE=$(curl -s -o /dev/null -w '%{http_code}' -X "$3" "$API$4"); fi
  if [ "$CODE" = "$2" ]; then echo "OK    $1 ($CODE)"; else echo "FOUT  $1: verwacht $2, kreeg $CODE"; FAIL=1; fi
}
check "zonder token geweigerd"              401 GET    /me ""
check "vervalst token geweigerd"            401 GET    /me "${A%?????}AAAAA"
check "student A ziet eigen gegevens"       200 GET    /me "$A"
check "student A maakt site"                201 POST   "/sites/$SITE" "$A"
check "student B kan site van A niet wissen" 404 DELETE "/sites/$SITE" "$B"
check "admin kan site van A wel wissen"     204 DELETE "/sites/$SITE" "$ADMIN"
exit $FAIL
