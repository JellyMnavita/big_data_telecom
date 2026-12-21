#!/usr/bin/env bash
set -euo pipefail
ROOT=/var/www/telecom-afrique
FLOW="$ROOT/orchestration/kestra/ingest_telecom_daily.yml"
USER_EMAIL=$(grep '^KESTRA_BASIC_AUTH_USERNAME=' "$ROOT/.env" | cut -d= -f2-)
PASS=$(grep '^KESTRA_BASIC_AUTH_PASSWORD=' "$ROOT/.env" | cut -d= -f2-)
AUTH="$USER_EMAIL:$PASS"

# Normalize Windows line endings before import.
sed -i 's/\r$//' "$FLOW"

echo "=== local cron ==="
grep -n 'cron:' "$FLOW"

code=$(curl -sS -o /tmp/kestra-flow-put.out -w '%{http_code}' -u "$AUTH" \
  -H 'Content-Type: application/x-yaml' \
  -X PUT --data-binary @"$FLOW" \
  'https://kestra.festma.tech/api/v1/main/flows/upc.telecom.afrique/ingest_telecom_daily')
echo "PUT $code"
python3 - <<'PY'
import json
d=json.load(open("/tmp/kestra-flow-put.out", encoding="utf-8"))
print("revision", d.get("revision"))
src=d.get("source") or ""
for line in src.splitlines():
    if "cron" in line or "WORKING_DIR" in line or "workingDir" in line:
        print(line)
if "0 6 * * *" not in src:
    raise SystemExit("cron not restored")
if "workingDir" in src:
    raise SystemExit("workingDir still present")
PY

echo "=== pull python ==="
docker pull python:3.11-slim
echo DONE
