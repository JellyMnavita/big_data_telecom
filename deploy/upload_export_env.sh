#!/usr/bin/env bash
set -euo pipefail
ROOT=/var/www/telecom-afrique
NS=upc.telecom.afrique
USER_EMAIL=$(grep '^KESTRA_BASIC_AUTH_USERNAME=' "$ROOT/.env" | cut -d= -f2-)
PASS=$(grep '^KESTRA_BASIC_AUTH_PASSWORD=' "$ROOT/.env" | cut -d= -f2-)
AUTH="$USER_EMAIL:$PASS"
code=$(curl -sS -o /tmp/kestra-upload.out -w '%{http_code}' -u "$AUTH" \
  -F "fileContent=@${ROOT}/orchestration/export_env.py" \
  "https://kestra.festma.tech/api/v1/main/namespaces/${NS}/files?path=orchestration/export_env.py")
echo "$code orchestration/export_env.py"
test "$code" = "200"
