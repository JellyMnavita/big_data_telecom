#!/usr/bin/env bash
set -euo pipefail
ROOT=/var/www/telecom-afrique
EXEC_ID="${1:?execution id}"
USER_EMAIL=$(grep '^KESTRA_BASIC_AUTH_USERNAME=' "$ROOT/.env" | cut -d= -f2-)
PASS=$(grep '^KESTRA_BASIC_AUTH_PASSWORD=' "$ROOT/.env" | cut -d= -f2-)
AUTH="$USER_EMAIL:$PASS"
curl -sS -u "$AUTH" "https://kestra.festma.tech/api/v1/main/executions/${EXEC_ID}" -o /tmp/kestra-exec-status.json
curl -sS -u "$AUTH" "https://kestra.festma.tech/api/v1/main/logs/${EXEC_ID}" -o /tmp/kestra-exec-logs.json
python3 - <<'PY'
import json
d=json.load(open("/tmp/kestra-exec-status.json", encoding="utf-8"))
print("STATE", d["state"]["current"])
for t in d.get("taskRunList") or []:
    print("TASK", t.get("taskId"), t.get("state", {}).get("current"))
logs=json.load(open("/tmp/kestra-exec-logs.json", encoding="utf-8"))
print("LOGS", len(logs))
for x in logs[-25:]:
    msg=(x.get("message") or "").replace("\n", " ")
    print(x.get("level"), x.get("taskId"), msg[:350])
PY
echo "--- containers ---"
docker ps --format '{{.Names}} {{.Image}} {{.Status}}'
