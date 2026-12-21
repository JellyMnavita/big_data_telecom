from pathlib import Path

p = Path("/var/www/festive-manager/docker-compose.yml")
text = p.read_text()
if "telecom-edge" in text:
    print("festive compose already networked")
    raise SystemExit(0)

old = """    depends_on:
      web:
        condition: service_healthy
      frontend:
        condition: service_completed_successfully
"""
new = """    depends_on:
      web:
        condition: service_healthy
      frontend:
        condition: service_completed_successfully
    networks:
      - default
      - telecom_edge
"""
if old not in text:
    raise SystemExit("caddy depends_on block not found")
text = text.replace(old, new, 1).rstrip() + """

networks:
  telecom_edge:
    external: true
    name: telecom-edge
"""
p.write_text(text + "\n")
print("festive compose updated")
