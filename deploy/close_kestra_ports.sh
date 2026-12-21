#!/usr/bin/env bash
set -euo pipefail
cd /var/www/telecom-afrique
docker compose -f docker-compose.yml -f deploy/docker-compose.vps.yml --env-file .env config > /tmp/kestra-compose.rendered.yml
python3 - <<'PY'
from pathlib import Path
text = Path("/tmp/kestra-compose.rendered.yml").read_text(encoding="utf-8")
# Show only the kestra service port section.
lines = text.splitlines()
start = next(i for i, line in enumerate(lines) if line.startswith("  kestra:"))
end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("  ") and not lines[i].startswith("    ") and lines[i].endswith(":")), len(lines))
block = "\n".join(lines[start:end])
print(block)
if "published:" in block or "8080:8080" in block or "target: 8080" in block:
    raise SystemExit("kestra ports still published in rendered compose")
print("RENDER_OK")
PY
docker compose -f docker-compose.yml -f deploy/docker-compose.vps.yml --env-file .env up -d --no-deps --force-recreate kestra
echo "--- ports ---"
docker port upc-kestra || true
echo "--- ps ---"
docker ps --format '{{.Names}} {{.Status}}'
