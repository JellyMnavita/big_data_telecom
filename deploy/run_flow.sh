#!/usr/bin/env bash
set -euo pipefail
ROOT=/var/www/telecom-afrique
USER_EMAIL=$(grep '^KESTRA_BASIC_AUTH_USERNAME=' "$ROOT/.env" | cut -d= -f2-)
PASS=$(grep '^KESTRA_BASIC_AUTH_PASSWORD=' "$ROOT/.env" | cut -d= -f2-)
AUTH="$USER_EMAIL:$PASS"
code=$(curl -sS -o /tmp/kestra-exec.out -w '%{http_code}' -u "$AUTH" \
  -X POST 'https://kestra.festma.tech/api/v1/main/executions/upc.telecom.afrique/ingest_telecom_daily')
echo "POST $code"
python3 - <<'PY'
import json
d=json.load(open("/tmp/kestra-exec.out", encoding="utf-8"))
print(d.get("id"), d.get("state", {}).get("current"))
PY
