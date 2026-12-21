from pathlib import Path

for i, line in enumerate(Path("/var/www/telecom-afrique/.env").read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip() or line.strip().startswith("#") or "=" not in line:
        print(f"{i}: {line}")
        continue
    key, value = line.split("=", 1)
    if any(token in key.upper() for token in ("PASSWORD", "SECRET", "KEY", "PRIVATE")):
        value = "***"
    print(f"{i}: {key}={value}")
