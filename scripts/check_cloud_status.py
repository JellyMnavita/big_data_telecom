"""Vérifie le contenu BigQuery après ingestion + dbt (sans afficher de secret)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str((ROOT / "credentials" / "gcp-sa.json").resolve())

project = os.environ["GCP_PROJECT_ID"]
client = bigquery.Client(project=project)

queries = {
    "raw": f"""
        select count(*) as n,
               countif(iso_code = 'COD') as rdc,
               min(report_date) as dmin,
               max(report_date) as dmax
        from `{project}.telecom_afrique_raw.telecom_indicators_raw`
    """,
    "staging": f"""
        select count(*) as n, countif(iso_code = 'COD') as rdc
        from `{project}.telecom_afrique_analytics_staging.stg_telecom_indicators`
    """,
    "fact": f"""
        select count(*) as n, countif(iso_code = 'COD') as rdc
        from `{project}.telecom_afrique_analytics_marts.fact_telecom_monthly`
    """,
    "dim_country": f"""
        select count(*) as n, countif(iso_code = 'COD') as rdc
        from `{project}.telecom_afrique_analytics_marts.dim_country`
    """,
    "kpis": f"""
        select count(*) as n, countif(is_rdc) as rdc
        from `{project}.telecom_afrique_analytics_marts.mart_telecom_kpis`
    """,
}

for name, sql in queries.items():
    row = list(client.query(sql).result())[0]
    print(name, dict(row))
