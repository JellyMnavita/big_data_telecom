#!/usr/bin/env bash
set -euo pipefail
ROOT=/var/www/telecom-afrique
NS=upc.telecom.afrique
USER_EMAIL=$(grep '^KESTRA_BASIC_AUTH_USERNAME=' "$ROOT/.env" | cut -d= -f2-)
PASS=$(grep '^KESTRA_BASIC_AUTH_PASSWORD=' "$ROOT/.env" | cut -d= -f2-)
AUTH="$USER_EMAIL:$PASS"

upload() {
  local src="$1"
  local dest="$2"
  code=$(curl -sS -o /tmp/kestra-upload.out -w '%{http_code}' -u "$AUTH" \
    -F "fileContent=@${src}" \
    "https://kestra.festma.tech/api/v1/main/namespaces/${NS}/files?path=${dest}")
  echo "$code $dest"
}

upload "$ROOT/orchestration/__init__.py" "orchestration/__init__.py"
upload "$ROOT/orchestration/ingest_telecom.py" "orchestration/ingest_telecom.py"
upload "$ROOT/orchestration/export_env.py" "orchestration/export_env.py"
upload "$ROOT/.env" ".env"
upload "$ROOT/credentials/gcp-sa.json" "credentials/gcp-sa.json"

while IFS= read -r -d '' file; do
  rel="${file#$ROOT/}"
  upload "$file" "$rel"
done < <(find "$ROOT/dbt" -type f \( -name '*.sql' -o -name '*.yml' -o -name '*.yaml' \) -print0)

echo DONE
