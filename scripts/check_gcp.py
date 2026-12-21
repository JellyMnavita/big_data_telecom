"""Vérifie que le compte de service accède à GCS et BigQuery (sans afficher de secret)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
key = ROOT / os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials/gcp-sa.json")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(key.resolve())
project = os.environ["GCP_PROJECT_ID"]

print(f"Projet : {project}")
print(f"Clé présente : {key.exists()}")

try:
    from google.cloud import bigquery

    bq = bigquery.Client(project=project)
    datasets = [d.dataset_id for d in bq.list_datasets()]
    print(f"BigQuery OK — datasets : {datasets or 'aucun'}")
except Exception as exc:  # noqa: BLE001
    print(f"BigQuery ÉCHEC : {type(exc).__name__}: {exc}")

try:
    from google.cloud import storage

    gcs = storage.Client(project=project)
    buckets = [b.name for b in gcs.list_buckets()]
    print(f"GCS OK — buckets : {buckets or 'aucun'}")
except Exception as exc:  # noqa: BLE001
    print(f"GCS ÉCHEC : {type(exc).__name__}: {exc}")
