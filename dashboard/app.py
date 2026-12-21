"""
Dashboard Télécom Afrique — Capstone Big Data UPC 2026
Groupe : ISAMBO · LUKALI · MAWEJA
UI vivante : animations, KPIs dynamiques, multi-graphiques.
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FAVICON = Path(__file__).resolve().parent / "favicon.png"

ICONS = {
    "tune": "M3 17v2h6v-2H3zM3 5v2h10V5H3zm10 16v-2h8v-2h-8v-2h-2v6h2zM7 9v2H3v2h4v2h2V9H7zm14 4v-2H11v2h10zm-6-4h2V7h4V5h-4V3h-2v6z",
    "groups": "M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5s-3 1.34-3 3 1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5C15 14.17 10.33 13 8 13zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z",
    "public": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z",
    "smartphone": "M17 1.01 7 1c-1.1 0-2 .9-2 2v18c0 1.1.9 2 2 2h10c1.1 0 2-.9 2-2V3c0-1.1-.9-1.99-2-1.99zM17 19H7V5h10v14z",
    "wifi": "M1 9l2 2c4.97-4.97 13.03-4.97 18 0l2-2C16.93 2.93 7.08 2.93 1 9zm8 8 3 3 3-3c-1.65-1.66-4.34-1.66-6 0zm-4-4 2 2c2.76-2.76 7.24-2.76 10 0l2-2C15.14 9.14 8.87 9.14 5 13z",
    "lan": "M13 22h8v-7h-3v-4h-5V9h3V2H8v7h3v2H6v4H3v7h8v-7H8v-2h8v2h-3v7zM10 7V4h4v3h-4zM9 17H5v3h4v-3zm10 0h-4v3h4v-3z",
    "compare": "M10 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h5v2h2V1h-2v2zm0 15H5l5-6v6zm9-15h-5v2h5v13l-5-6v9h5c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z",
    "flag": "M14.4 6 14 4H5v17h2v-7h5.6l.4 2h7V6h-5.6z",
    "trending_up": "M16 6l2.29 2.29-4.88 4.88-4-4L2 16.59 3.41 18l6-6 4 4 6.3-6.29L22 12V6h-6z",
    "trending_down": "M16 18l2.29-2.29-4.88-4.88-4 4L2 7.41 3.41 6l6 6 4-4 6.3 6.29L22 12v6h-6z",
    "remove": "M19 13H5v-2h14v2z",
}

GROUP = [
    {"matricule": "SI023922", "nom": "ISAMBO", "postnom": "ELIKA", "prenom": "LOUIS"},
    {"matricule": "SI013522", "nom": "LUKALI", "postnom": "BUKASA", "prenom": "DANIEL"},
    {"matricule": "SI004022", "nom": "MAWEJA", "postnom": "NAVITA", "prenom": "JELLY"},
]

PALETTE = ["#00A3A1", "#3DDCFF", "#FF8A3D", "#7CFFB2", "#FFD166", "#A78BFA", "#F472B6", "#38BDF8"]

st.set_page_config(
    page_title="Télécom Afrique | UPC Big Data",
    page_icon=str(FAVICON) if FAVICON.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@500;700&display=swap');

  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(18px); }
    to { opacity: 1; transform: translateY(0); }
  }
  @keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(0,163,161,0.35); }
    50% { box-shadow: 0 0 22px 2px rgba(61,220,255,0.25); }
  }
  @keyframes shimmer {
    0% { background-position: 0% 50%; }
    100% { background-position: 100% 50%; }
  }
  @keyframes floatSoft {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-4px); }
  }

  .stApp {
    background: radial-gradient(1200px 600px at 10% -10%, rgba(0,163,161,0.22), transparent 55%),
                radial-gradient(900px 500px at 90% 0%, rgba(61,220,255,0.12), transparent 50%),
                linear-gradient(165deg, #071626 0%, #0B1F33 45%, #0E3D4A 100%);
    font-family: 'DM Sans', sans-serif;
  }
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #050E18 0%, #0B1F33 100%);
    border-right: 1px solid rgba(61,220,255,0.15);
  }
  [data-testid="stSidebar"] * { color: #D7E6F0 !important; }
  h1, h2, h3, .hero-brand { font-family: 'Space Grotesk', sans-serif !important; }

  .hero {
    background: linear-gradient(120deg, rgba(0,163,161,0.28), rgba(61,220,255,0.08), rgba(255,138,61,0.08));
    background-size: 200% 200%;
    animation: fadeUp 0.7s ease-out, shimmer 8s ease infinite;
    border: 1px solid rgba(61,220,255,0.28);
    border-radius: 20px;
    padding: 1.5rem 1.7rem 1.3rem;
    margin-bottom: 1.1rem;
    position: relative;
    overflow: hidden;
  }
  .hero::after {
    content: "";
    position: absolute;
    width: 180px; height: 180px;
    right: -40px; top: -50px;
    background: radial-gradient(circle, rgba(61,220,255,0.25), transparent 70%);
    animation: floatSoft 4s ease-in-out infinite;
  }
  .hero-brand {
    font-size: 2.4rem; font-weight: 700; color: #fff;
    letter-spacing: 0.04em; margin: 0;
    animation: fadeUp 0.9s ease-out;
  }
  .hero-sub { color: #9FB6C7; font-size: 1.02rem; margin-top: 0.4rem; }
  .pill {
    display: inline-block; background: #00A3A1; color: #fff !important;
    padding: 0.25rem 0.8rem; border-radius: 999px; font-size: 0.72rem;
    font-weight: 700; letter-spacing: 0.07em; margin-bottom: 0.55rem;
    animation: pulseGlow 2.8s ease-in-out infinite;
  }

  .kpi-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(61,220,255,0.18);
    border-radius: 16px; padding: 1rem 1.1rem;
    backdrop-filter: blur(8px);
    animation: fadeUp 0.65s ease-out both;
    transition: transform 0.25s ease, border-color 0.25s ease;
  }
  .kpi-card:hover {
    transform: translateY(-4px);
    border-color: rgba(61,220,255,0.55);
  }
  .kpi-card.d1 { animation-delay: 0.05s; }
  .kpi-card.d2 { animation-delay: 0.12s; }
  .kpi-card.d3 { animation-delay: 0.19s; }
  .kpi-card.d4 { animation-delay: 0.26s; }
  .kpi-card.d5 { animation-delay: 0.33s; }
  .kpi-card.d6 { animation-delay: 0.40s; }
  .ui-icon {
    display: inline-flex; align-items: center; justify-content: center;
    width: 1.15rem; height: 1.15rem; vertical-align: -0.18rem;
    color: #3DDCFF;
  }
  .ui-icon svg { width: 100%; height: 100%; fill: currentColor; }
  .kpi-icon {
    width: 2rem; height: 2rem; border-radius: 10px; margin-bottom: 0.45rem;
    background: rgba(61,220,255,0.12); color: #3DDCFF;
  }
  .side-title {
    display: flex; align-items: center; gap: 0.45rem;
    color: #fff; font-size: 1.15rem; font-weight: 700; margin: 0.2rem 0 0.6rem;
  }
  .kpi-label { color: #8FA7B8; font-size: 0.78rem; margin-bottom: 0.2rem; }
  .kpi-value {
    color: #fff; font-size: 1.5rem; font-weight: 700;
    font-family: 'Space Grotesk', sans-serif;
  }
  .kpi-delta { font-size: 0.78rem; margin-top: 0.25rem; font-weight: 600; }
  .kpi-delta.up { color: #7CFFB2; }
  .kpi-delta.down { color: #FF8A3D; }
  .kpi-delta.flat { color: #9FB6C7; }

  .section-title {
    color: #fff !important; font-size: 1.2rem !important;
    margin-top: 0.6rem !important; animation: fadeUp 0.5s ease-out;
  }
  .member-card {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(0,163,161,0.35);
    border-radius: 12px; padding: 0.85rem 1rem; margin-bottom: 0.5rem;
    transition: transform 0.2s ease, border-color 0.2s;
  }
  .member-card:hover { transform: translateX(4px); border-color: #3DDCFF; }
  .member-name { color: #fff; font-weight: 700; }
  .member-id { color: #3DDCFF; font-size: 0.82rem; font-family: monospace; }
  .insight-box {
    background: rgba(0,163,161,0.12);
    border-left: 4px solid #00A3A1;
    border-radius: 0 12px 12px 0;
    padding: 0.95rem 1.15rem; color: #D5E7F0;
    animation: fadeUp 0.7s ease-out;
  }
  .chart-wrap {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(61,220,255,0.12);
    border-radius: 16px; padding: 0.4rem 0.6rem 0.2rem;
    animation: fadeUp 0.55s ease-out;
    margin-bottom: 0.6rem;
  }
  div[data-testid="stMetricValue"] { color: #fff !important; }
  div[data-testid="stMetricLabel"] { color: #9FB6C7 !important; }
  .stMarkdown, .stCaption, label, p { color: #D7E6F0 !important; }
  [data-testid="stHeader"] { background: rgba(0,0,0,0); }
  .stTabs [data-baseweb="tab-list"] {
    gap: 8px; background: transparent;
  }
  .stTabs [data-baseweb="tab"] {
    background: rgba(255,255,255,0.05);
    border-radius: 10px; color: #9FB6C7;
    border: 1px solid rgba(61,220,255,0.12);
  }
  .stTabs [aria-selected="true"] {
    background: rgba(0,163,161,0.25) !important;
    color: #fff !important;
    border-color: #00A3A1 !important;
  }
</style>
""",
    unsafe_allow_html=True,
)


def _setting(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name, default)
    try:
        if name in st.secrets:
            secret = st.secrets[name]
            if secret not in (None, ""):
                return str(secret)
    except Exception:
        pass
    return value


def _bigquery_client(project: str):
    from google.cloud import bigquery

    try:
        if "gcp_service_account" in st.secrets:
            from google.oauth2 import service_account

            info = dict(st.secrets["gcp_service_account"])
            credentials = service_account.Credentials.from_service_account_info(info)
            return bigquery.Client(project=project, credentials=credentials)
    except Exception:
        pass

    cred_path = _setting("GOOGLE_APPLICATION_CREDENTIALS")
    if cred_path:
        path = Path(cred_path)
        if not path.is_absolute():
            path = (PROJECT_ROOT / path).resolve()
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(path)
    return bigquery.Client(project=project)


@st.cache_data(ttl=600)
def load_telecom() -> tuple[pd.DataFrame | None, pd.DataFrame | None, str]:
    """Lit la couche Gold BigQuery : fait mensuel + mart KPI."""
    project = _setting("GCP_PROJECT_ID")
    analytics = _setting("BQ_DATASET_ANALYTICS", "telecom_afrique_analytics")
    if not project or not analytics:
        return None, None, ""

    client = _bigquery_client(project)
    fact = _setting(
        "BQ_FACT_TABLE",
        f"{project}.{analytics}_marts.fact_telecom_monthly",
    )
    mart = _setting(
        "BQ_MART_TABLE",
        f"{project}.{analytics}_marts.mart_telecom_kpis",
    )
    fact_df = client.query(
        f"select * from `{fact}` where is_africa = true"
    ).to_dataframe()
    mart_df = client.query(
        f"select * from `{mart}` where grain = 'country_snapshot'"
    ).to_dataframe()
    if fact_df.empty:
        return None, None, ""
    fact_df["report_date"] = pd.to_datetime(fact_df["report_date"])
    if not mart_df.empty and "last_report_date" in mart_df.columns:
        mart_df["report_date"] = pd.to_datetime(mart_df["last_report_date"])
    return fact_df, mart_df, "BigQuery Gold · fact_telecom_monthly + mart_telecom_kpis"


def plot_layout(fig: go.Figure, height: int = 420) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(11,31,51,0.35)",
        font=dict(color="#D7E6F0", family="DM Sans"),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", yanchor="bottom", y=1.02),
        margin=dict(l=20, r=20, t=50, b=20),
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)", zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)", zeroline=False),
        transition={"duration": 500, "easing": "cubic-in-out"},
    )
    return fig


def svg_icon(name: str, extra_class: str = "") -> str:
    path = ICONS[name]
    cls = f"ui-icon {extra_class}".strip()
    return (
        f'<span class="{cls}">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>'
        f"</span>"
    )


def kpi_card(
    label: str,
    value: str,
    delay: str = "d1",
    delta: str | None = None,
    up: bool | None = None,
    icon: str = "public",
) -> str:
    delta_html = ""
    if delta is not None:
        cls = "flat" if up is None else ("up" if up else "down")
        trend = "remove" if up is None else ("trending_up" if up else "trending_down")
        delta_html = f'<div class="kpi-delta {cls}">{svg_icon(trend)} {delta}</div>'
    return (
        f'<div class="kpi-card {delay}">'
        f'{svg_icon(icon, "kpi-icon")}'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f"{delta_html}</div>"
    )


def yoy_delta(series_by_year: pd.Series) -> tuple[str | None, bool | None]:
    years = sorted(series_by_year.dropna().index.tolist())
    if len(years) < 2:
        return None, None
    a, b = series_by_year[years[-2]], series_by_year[years[-1]]
    if pd.isna(a) or pd.isna(b) or a == 0:
        return None, None
    pct = (b - a) / abs(a) * 100
    return f"{pct:+.1f}% vs {int(years[-2])}", pct >= 0


def main() -> None:
    st.markdown(
        """
        <div class="hero">
          <div class="pill">CAPSTONE BIG DATA · UPC FASI 2026 · DOMAINE TÉLÉCOM · LIVE</div>
          <p class="hero-brand">TÉLÉCOM AFRIQUE</p>
          <p class="hero-sub">
            Observatoire décisionnel animé — pénétration mobile, Internet, broadband &amp; écart digital · focus RDC
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        df, mart, source = load_telecom()
    except Exception as exc:  # noqa: BLE001
        st.error(f"Lecture BigQuery Gold impossible : {exc}")
        st.stop()
    if df is None or df.empty:
        st.error(
            "Aucune donnée Gold. Lancez l'ingestion puis `dbt run`, "
            "et vérifiez les accès BigQuery."
        )
        st.stop()

    with st.sidebar:
        st.markdown(
            f'<div class="side-title">{svg_icon("tune")} Cockpit filtres</div>',
            unsafe_allow_html=True,
        )
        st.caption(f"Source : {source}")
        animate = st.toggle("Animations graphiques", value=True)
        regions = sorted(df["region"].dropna().unique().tolist()) if "region" in df.columns else []
        sel_regions = st.multiselect("Régions", regions, default=regions)
        base = df[df["region"].isin(sel_regions)] if sel_regions else df
        countries = sorted(base["country_name"].dropna().unique().tolist())
        default = [
            c
            for c in (
                "Democratic Republic of Congo",
                "Rwanda",
                "Kenya",
                "Nigeria",
                "South Africa",
                "Senegal",
            )
            if c in countries
        ] or countries[:5]
        selected = st.multiselect("Pays", countries, default=default)

        years = sorted(base["year"].dropna().unique().tolist()) if "year" in base.columns else []
        if years:
            y0, y1 = st.select_slider("Période (années)", options=years, value=(years[0], years[-1]))
            start, end = pd.Timestamp(f"{int(y0)}-01-01"), pd.Timestamp(f"{int(y1)}-12-31")
        else:
            start, end = base["report_date"].min(), base["report_date"].max()

        st.markdown("---")
        st.markdown(
            f'<div class="side-title">{svg_icon("groups")} Groupe Télécom</div>',
            unsafe_allow_html=True,
        )
        for member in GROUP:
            st.markdown(
                f'<div class="member-card">'
                f'<div class="member-name">{member["prenom"]} {member["nom"]} {member["postnom"]}</div>'
                f'<div class="member-id">{member["matricule"]}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
        st.caption("Master Big Data Analytics — UPC")

    filtered = df[
        (df["country_name"].isin(selected)) & (df["report_date"] >= start) & (df["report_date"] <= end)
    ].copy()
    if filtered.empty:
        st.warning("Aucun point pour cette sélection.")
        st.stop()

    filtered["mobile_internet_gap"] = filtered["mobile_subs_per_100"] - filtered["internet_users_pct"]
    latest = filtered.sort_values("report_date").groupby("country_name", as_index=False).tail(1)
    if mart is not None and not mart.empty and "report_date" in mart.columns:
        mart_max = mart["report_date"].max()
        if pd.notna(mart_max) and start <= mart_max <= end:
            mart_latest = mart[mart["country_name"].isin(selected)].copy()
            if sel_regions and "region" in mart_latest.columns:
                mart_latest = mart_latest[mart_latest["region"].isin(sel_regions)]
            if not mart_latest.empty:
                latest = mart_latest
    first = filtered.sort_values("report_date").groupby("country_name", as_index=False).head(1)
    rdc_latest = latest[latest.get("is_rdc", False) == True]  # noqa: E712

    # deltas YoY moyens sur la sélection (dernier vs avant-dernier année)
    yearly = (
        filtered.groupby("year", as_index=True)[["mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100"]]
        .mean()
    )
    d_mob, up_mob = yoy_delta(yearly["mobile_subs_per_100"])
    d_net, up_net = yoy_delta(yearly["internet_users_pct"])
    d_bb, up_bb = yoy_delta(yearly["fixed_broadband_per_100"])

    mobile_avg = latest["mobile_subs_per_100"].mean()
    inet_avg = latest["internet_users_pct"].mean()
    bb_avg = latest["fixed_broadband_per_100"].mean()
    gap_avg = latest["mobile_internet_gap"].mean()
    rdc_mobile = float(rdc_latest["mobile_subs_per_100"].iloc[0]) if len(rdc_latest) else None
    rdc_inet = float(rdc_latest["internet_users_pct"].iloc[0]) if len(rdc_latest) else None

    # growth since start of period (mean)
    growth_mobile = None
    if len(first) and len(latest):
        g0 = first["mobile_subs_per_100"].mean()
        g1 = latest["mobile_subs_per_100"].mean()
        if pd.notna(g0) and g0 != 0:
            growth_mobile = (g1 - g0) / abs(g0) * 100

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        st.markdown(kpi_card("Pays suivis", str(len(selected)), "d1", icon="public"), unsafe_allow_html=True)
    with k2:
        st.markdown(
            kpi_card("Mobile / 100", f"{mobile_avg:.1f}" if pd.notna(mobile_avg) else "—", "d2", d_mob, up_mob, icon="smartphone"),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            kpi_card("Internet %", f"{inet_avg:.1f}%" if pd.notna(inet_avg) else "—", "d3", d_net, up_net, icon="wifi"),
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            kpi_card("Broadband / 100", f"{bb_avg:.2f}" if pd.notna(bb_avg) else "—", "d4", d_bb, up_bb, icon="lan"),
            unsafe_allow_html=True,
        )
    with k5:
        st.markdown(
            kpi_card(
                "Écart digital",
                f"{gap_avg:.1f}" if pd.notna(gap_avg) else "—",
                "d5",
                "mobile − internet",
                None,
                icon="compare",
            ),
            unsafe_allow_html=True,
        )
    with k6:
        if rdc_mobile is not None:
            st.markdown(
                kpi_card(
                    "RDC mobile",
                    f"{rdc_mobile:.1f}",
                    "d6",
                    f"{rdc_mobile - mobile_avg:+.1f} vs moy.",
                    rdc_mobile >= mobile_avg,
                    icon="flag",
                ),
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                kpi_card(
                    "Croissance période",
                    f"{growth_mobile:+.1f}%" if growth_mobile is not None else "—",
                    "d6",
                    "mobile moyen",
                    growth_mobile is not None and growth_mobile >= 0,
                    icon="trending_up",
                ),
                unsafe_allow_html=True,
            )

    st.markdown("")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            ":material/timeline: Temporalité",
            ":material/bar_chart: Comparaisons",
            ":material/radar: RDC Radar",
            ":material/table_chart: Snapshot",
        ]
    )

    # —— TAB 1 Temporal ——
    with tab1:
        st.markdown(
            '<p class="section-title">Évolution mobile &amp; Internet (aires empilées / courbes)</p>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            fig_area = px.area(
                filtered.sort_values("report_date"),
                x="report_date",
                y="mobile_subs_per_100",
                color="country_name",
                line_group="country_name",
                labels={
                    "report_date": "Date",
                    "mobile_subs_per_100": "Mobile / 100 hab.",
                    "country_name": "Pays",
                },
                color_discrete_sequence=PALETTE,
            )
            fig_area.update_traces(line=dict(width=1.5), opacity=0.55)
            if animate:
                fig_area.update_layout(transition_duration=600)
            st.plotly_chart(plot_layout(fig_area, 420), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)
            st.caption("Pénétration mobile — vue temporelle")

        with c2:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            fig_inet_line = px.line(
                filtered.sort_values("report_date"),
                x="report_date",
                y="internet_users_pct",
                color="country_name",
                labels={
                    "report_date": "Date",
                    "internet_users_pct": "% Internet",
                    "country_name": "Pays",
                },
                color_discrete_sequence=PALETTE,
            )
            fig_inet_line.update_traces(line=dict(width=2.4))
            st.plotly_chart(plot_layout(fig_inet_line, 420), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)
            st.caption("Adoption Internet — courbes animées Plotly")

        # heatmap année × pays (mobile)
        st.markdown('<p class="section-title">Heatmap — mobile / 100 par année</p>', unsafe_allow_html=True)
        heat = (
            filtered.groupby(["year", "country_name"], as_index=False)["mobile_subs_per_100"]
            .mean()
            .pivot(index="country_name", columns="year", values="mobile_subs_per_100")
        )
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        fig_heat = px.imshow(
            heat,
            aspect="auto",
            color_continuous_scale=["#071626", "#00A3A1", "#3DDCFF"],
            labels=dict(color="Mobile/100"),
        )
        st.plotly_chart(plot_layout(fig_heat, 380), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # —— TAB 2 Comparaisons ——
    with tab2:
        st.markdown(
            '<p class="section-title">Comparaisons catégorielles &amp; scatter opportunité data</p>',
            unsafe_allow_html=True,
        )
        snap = latest.sort_values("internet_users_pct", ascending=False)
        a, b = st.columns(2)
        with a:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            fig_bar = px.bar(
                snap,
                x="country_name",
                y="internet_users_pct",
                color="internet_users_pct",
                color_continuous_scale=["#0B1F33", "#00A3A1", "#3DDCFF"],
                labels={"country_name": "Pays", "internet_users_pct": "% Internet"},
                text=snap["internet_users_pct"].round(1),
            )
            fig_bar.update_traces(textposition="outside", marker_line_width=0)
            fig_bar.update_layout(showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(plot_layout(fig_bar, 400), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with b:
            y_col = "fixed_broadband_per_100"
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            fig_bb = px.bar(
                snap.sort_values(y_col, ascending=False),
                x="country_name",
                y=y_col,
                color=y_col,
                color_continuous_scale=["#0B1F33", "#FF8A3D", "#FFD166"],
                labels={"country_name": "Pays", y_col: "Broadband / 100"},
            )
            fig_bb.update_layout(showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(plot_layout(fig_bb, 400), width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        fig_sc = px.scatter(
            latest,
            x="mobile_subs_per_100",
            y="internet_users_pct",
            size="fixed_broadband_per_100",
            color="region" if "region" in latest.columns else "country_name",
            hover_name="country_name",
            size_max=42,
            color_discrete_sequence=PALETTE,
            labels={
                "mobile_subs_per_100": "Mobile / 100",
                "internet_users_pct": "% Internet",
                "fixed_broadband_per_100": "Broadband",
            },
        )
        # diagonale référence
        mx = float(np.nanmax(latest["mobile_subs_per_100"])) if len(latest) else 100
        fig_sc.add_trace(
            go.Scatter(
                x=[0, mx],
                y=[0, mx],
                mode="lines",
                name="Égalité mobile=internet",
                line=dict(dash="dash", color="rgba(255,255,255,0.35)"),
            )
        )
        st.plotly_chart(plot_layout(fig_sc, 460), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)
        st.caption("Au-dessus de la diagonale = Internet relativement fort · en dessous = opportunité data")

        # ranking gap
        st.markdown('<p class="section-title">Classement écart digital (mobile − Internet)</p>', unsafe_allow_html=True)
        gap_df = latest.sort_values("mobile_internet_gap", ascending=True)
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        fig_gap = px.bar(
            gap_df,
            x="mobile_internet_gap",
            y="country_name",
            orientation="h",
            color="mobile_internet_gap",
            color_continuous_scale=["#7CFFB2", "#0B1F33", "#FF8A3D"],
            labels={"mobile_internet_gap": "Écart", "country_name": "Pays"},
        )
        fig_gap.update_layout(showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(plot_layout(fig_gap, 360), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # —— TAB 3 Radar RDC ——
    with tab3:
        st.markdown(
            '<p class="section-title">Radar RDC vs pairs — profil télécom normalisé</p>',
            unsafe_allow_html=True,
        )
        metrics = ["mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100"]
        labels_m = ["Mobile", "Internet", "Broadband"]
        peer = latest.copy()
        # normalize 0-100 within selection
        for m in metrics:
            mx = peer[m].max()
            peer[f"n_{m}"] = (peer[m] / mx * 100) if pd.notna(mx) and mx > 0 else 0

        fig_radar = go.Figure()
        highlight = peer[peer["country_name"].isin(selected)].head(8)
        for _, row in highlight.iterrows():
            vals = [row[f"n_{m}"] for m in metrics]
            vals = vals + [vals[0]]
            is_rdc = bool(row.get("is_rdc", False)) or row["country_name"] == "Democratic Republic of Congo"
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=vals,
                    theta=labels_m + [labels_m[0]],
                    fill="toself",
                    name=row["country_name"],
                    opacity=0.55 if is_rdc else 0.25,
                    line=dict(width=3 if is_rdc else 1.2, color="#FF8A3D" if is_rdc else None),
                )
            )
        fig_radar.update_layout(
            polar=dict(
                bgcolor="rgba(11,31,51,0.35)",
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(255,255,255,0.1)"),
                angularaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
            ),
        )
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        st.plotly_chart(plot_layout(fig_radar, 520), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

        g1, g2 = st.columns(2)
        with g1:
            # gauge RDC mobile
            val = rdc_mobile if rdc_mobile is not None else (mobile_avg or 0)
            fig_g = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=val,
                    delta={"reference": mobile_avg or val, "increasing": {"color": "#7CFFB2"}},
                    title={"text": "RDC — Mobile / 100", "font": {"color": "#D7E6F0"}},
                    gauge={
                        "axis": {"range": [0, max(150, val * 1.3)], "tickcolor": "#9FB6C7"},
                        "bar": {"color": "#00A3A1"},
                        "bgcolor": "rgba(255,255,255,0.05)",
                        "borderwidth": 0,
                        "steps": [
                            {"range": [0, 50], "color": "rgba(255,138,61,0.25)"},
                            {"range": [50, 100], "color": "rgba(0,163,161,0.2)"},
                            {"range": [100, 200], "color": "rgba(61,220,255,0.15)"},
                        ],
                    },
                    number={"font": {"color": "#fff"}},
                )
            )
            st.plotly_chart(plot_layout(fig_g, 280), width="stretch")
        with g2:
            val2 = rdc_inet if rdc_inet is not None else (inet_avg or 0)
            fig_g2 = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=val2,
                    delta={"reference": inet_avg or val2},
                    title={"text": "RDC — Internet %", "font": {"color": "#D7E6F0"}},
                    gauge={
                        "axis": {"range": [0, 100], "tickcolor": "#9FB6C7"},
                        "bar": {"color": "#FF8A3D"},
                        "bgcolor": "rgba(255,255,255,0.05)",
                        "borderwidth": 0,
                        "steps": [
                            {"range": [0, 30], "color": "rgba(255,138,61,0.25)"},
                            {"range": [30, 60], "color": "rgba(0,163,161,0.2)"},
                            {"range": [60, 100], "color": "rgba(61,220,255,0.15)"},
                        ],
                    },
                    number={"font": {"color": "#fff"}, "suffix": "%"},
                )
            )
            st.plotly_chart(plot_layout(fig_g2, 280), width="stretch")

        if rdc_mobile is not None:
            st.markdown(
                f"""
                <div class="insight-box">
                  <b>Focus RDC vivant</b> — Mobile <b>{rdc_mobile:.1f}</b> / 100 hab.
                  ({rdc_mobile - mobile_avg:+.1f} vs moyenne sélection).
                  Internet <b>{rdc_inet:.1f}%</b> · écart digital
                  <b>{(rdc_mobile - rdc_inet):.1f}</b> pts — levier prioritaire pour les offres data.
                </div>
                """,
                unsafe_allow_html=True,
            )

    # —— TAB 4 Snapshot ——
    with tab4:
        st.markdown('<p class="section-title">Tableau snapshot pays</p>', unsafe_allow_html=True)
        show_cols = [
            c
            for c in [
                "country_name",
                "region",
                "mobile_subs_per_100",
                "internet_users_pct",
                "fixed_broadband_per_100",
                "mobile_internet_gap",
                "arpu_usd",
                "churn_rate_pct",
                "data_traffic_pb",
            ]
            if c in latest.columns
        ]
        st.dataframe(
            latest[show_cols].sort_values("mobile_subs_per_100", ascending=False).reset_index(drop=True),
            width="stretch",
            hide_index=True,
        )

        # mini multi-metric bars
        st.markdown('<p class="section-title">Vue multi-métriques (dernier point)</p>', unsafe_allow_html=True)
        melt = latest.melt(
            id_vars=["country_name"],
            value_vars=[c for c in ["mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100"] if c in latest.columns],
            var_name="metric",
            value_name="value",
        )
        melt["metric"] = melt["metric"].map(
            {
                "mobile_subs_per_100": "Mobile/100",
                "internet_users_pct": "Internet %",
                "fixed_broadband_per_100": "Broadband/100",
            }
        )
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        fig_group = px.bar(
            melt,
            x="country_name",
            y="value",
            color="metric",
            barmode="group",
            color_discrete_sequence=PALETTE,
            labels={"country_name": "Pays", "value": "Valeur", "metric": "Métrique"},
        )
        st.plotly_chart(plot_layout(fig_group, 420), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
            <div class="insight-box" style="margin-top:0.8rem">
              <b>Insights décisionnels</b><br/>
              • <b>Temporel</b> : trajectoires mobile/Internet pour planifier 4G/5G en RDC.<br/>
              • <b>Catégoriel</b> : ranking Internet/broadband et écart digital = priorisation commerciale.<br/>
              • <b>Radar / gauges</b> : position relative RDC vs pairs en un coup d’œil.<br/>
              • Pipeline : Bronze Parquet/GCS → dbt Gold → ce BI Streamlit.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption(
        "Groupe Télécom — ISAMBO Elika Louis · LUKALI Bukasa Daniel · MAWEJA Navita Jelly · "
        "UPC FASI Master Big Data Analytics 2026"
    )


if __name__ == "__main__":
    main()
