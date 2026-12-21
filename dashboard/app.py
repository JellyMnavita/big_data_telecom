"""
Dashboard BI Télécom Afrique — Capstone Big Data UPC 2026
Groupe : ISAMBO · LUKALI · MAWEJA
Source : BigQuery Gold (fact_telecom_monthly + mart_telecom_kpis).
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

GROUP = [
    {"matricule": "SI023922", "nom": "ISAMBO", "postnom": "ELIKA", "prenom": "LOUIS"},
    {"matricule": "SI013522", "nom": "LUKALI", "postnom": "BUKASA", "prenom": "DANIEL"},
    {"matricule": "SI004022", "nom": "MAWEJA", "postnom": "NAVITA", "prenom": "JELLY"},
]

COUNTRY_FR = {
    "Democratic Republic of Congo": "RDC",
    "Congo": "Congo",
    "Rwanda": "Rwanda",
    "Uganda": "Ouganda",
    "Kenya": "Kenya",
    "Tanzania": "Tanzanie",
    "Ethiopia": "Éthiopie",
    "Nigeria": "Nigeria",
    "Ghana": "Ghana",
    "Senegal": "Sénégal",
    "Cote d'Ivoire": "Côte d'Ivoire",
    "Cameroon": "Cameroun",
    "South Africa": "Afrique du Sud",
    "Zambia": "Zambie",
    "Angola": "Angola",
    "Mozambique": "Mozambique",
    "Morocco": "Maroc",
    "Egypt": "Égypte",
    "Tunisia": "Tunisie",
    "Algeria": "Algérie",
}

PALETTE = ["#1F6FEB", "#00A3A1", "#F59E0B", "#7C3AED", "#EF4444", "#0EA5E9", "#16A34A", "#DB2777"]
NAVY = "#0B1F3A"
BLUE = "#1F6FEB"
TEAL = "#0F9D8E"
ORANGE = "#F59E0B"

st.set_page_config(
    page_title="Télécom Afrique | BI",
    page_icon=str(FAVICON) if FAVICON.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@600;700&display=swap');

  .stApp { background: #F3F6FB; font-family: 'DM Sans', sans-serif; }
  [data-testid="stHeader"] { background: rgba(0,0,0,0); }
  .block-container { padding-top: 1.1rem; padding-bottom: 2rem; max-width: 1440px; }
  [data-testid="stSidebar"] [data-baseweb="tag"] { max-width: 100%; }
  [data-testid="stSidebar"] [data-testid="stMultiSelect"] { max-height: 148px; overflow: auto; }
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1F3A 0%, #123056 100%);
    border-right: 0;
  }
  [data-testid="stSidebar"] * { color: #E8EEF7 !important; }
  [data-testid="stSidebar"] .stRadio label { padding: 0.35rem 0; }
  [data-testid="stSidebar"] button {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.22) !important;
    color: #FFFFFF !important;
  }
  [data-testid="stSidebar"] button p { color: #FFFFFF !important; }
  [data-testid="stSidebar"] [data-baseweb="select"] > div,
  [data-testid="stSidebar"] [data-baseweb="input"] {
    background: rgba(255,255,255,0.08) !important;
    border-color: rgba(255,255,255,0.18) !important;
  }
  [data-testid="stSidebar"] [data-baseweb="tag"] {
    background: #1F6FEB !important;
  }
  h1, h2, h3, .bi-title { font-family: 'Space Grotesk', sans-serif !important; }
  [data-testid="stMain"] h1,
  [data-testid="stMain"] h2,
  [data-testid="stMain"] h3,
  [data-testid="stMain"] h4,
  [data-testid="stMain"] h5,
  [data-testid="stMain"] h6 { color: #0B1F3A !important; }
  [data-testid="stMain"] [data-testid="stCaptionContainer"],
  [data-testid="stMain"] [data-testid="stCaptionContainer"] p { color: #5C6B7A !important; }

  .bi-top {
    background: #fff;
    border: 1px solid #E4EAF3;
    border-radius: 16px;
    padding: 1rem 1.2rem 0.85rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 8px 24px rgba(15, 35, 70, 0.04);
  }
  .bi-kicker {
    color: #1F6FEB; font-size: 0.74rem; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase; margin: 0;
  }
  .bi-title { color: #0B1F3A; font-size: 1.7rem; margin: 0.15rem 0 0.15rem; }
  .bi-sub { color: #5C6B7A; margin: 0; font-size: 0.95rem; line-height: 1.45; }

  .kpi {
    background: #fff;
    border: 1px solid #E4EAF3;
    border-radius: 14px;
    padding: 0.8rem 0.95rem 0.55rem;
    box-shadow: 0 8px 20px rgba(15, 35, 70, 0.04);
    min-height: 148px;
    margin-bottom: 0.85rem;
  }
  .kpi-spark { margin-top: 0.35rem; height: 36px; }
  .kpi-spark svg { display: block; width: 100%; height: 36px; }
  .kpi-label { color: #6B7C8D; font-size: 0.78rem; font-weight: 600; }
  .kpi-value {
    color: #0B1F3A; font-size: 1.35rem; font-weight: 700;
    font-family: 'Space Grotesk', sans-serif; line-height: 1.15; margin-top: 0.15rem;
    white-space: nowrap;
  }
  .kpi { overflow: hidden; }
  .kpi-delta { font-size: 0.72rem; font-weight: 700; margin-top: 0.2rem; line-height: 1.25; }
  @media (max-width: 1200px) {
    .kpi-value { font-size: 1.15rem; }
    .kpi-delta { font-size: 0.66rem; }
  }
  @media (max-width: 1100px) {
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] {
      flex-wrap: wrap !important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
      flex: 1 1 100% !important;
      width: 100% !important;
      min-width: 100% !important;
    }
  }
  .kpi-delta.up { color: #15803D; }
  .kpi-delta.down { color: #C2410C; }
  .kpi-delta.flat { color: #64748B; }

  .panel {
    background: #fff;
    border: 1px solid #E4EAF3;
    border-radius: 14px;
    padding: 0.75rem 0.85rem 0.35rem;
    box-shadow: 0 8px 20px rgba(15, 35, 70, 0.04);
    margin-bottom: 0.75rem;
  }
  .panel h3 {
    color: #0B1F3A !important; font-size: 0.98rem !important;
    margin: 0 0 0.2rem 0 !important;
  }
  .insight {
    background: #fff;
    border: 1px solid #E4EAF3;
    border-left: 4px solid #1F6FEB;
    border-radius: 12px;
    padding: 0.7rem 0.85rem;
    margin-bottom: 0.55rem;
  }
  .insight b { color: #0B1F3A; }
  .insight span { color: #4B5C6B; font-size: 0.86rem; }
  div[data-testid="stPlotlyChart"] { overflow: hidden; background: #fff; border-radius: 12px; }
  div[data-testid="stMetric"] {
    background: #fff;
    border: 1px solid #E4EAF3;
    border-radius: 14px;
    padding: 0.65rem 0.85rem 0.45rem;
    box-shadow: 0 8px 20px rgba(15, 35, 70, 0.04);
  }
  [data-testid="stVerticalBlockBorderWrapper"] {
    background: #fff;
    border-color: #E4EAF3 !important;
    box-shadow: 0 8px 20px rgba(15, 35, 70, 0.04);
  }
  .member {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 0.55rem 0.7rem;
    margin-bottom: 0.4rem;
  }
  .member-name { font-weight: 700; }
  .member-id { color: #8FB4FF !important; font-size: 0.78rem; }
  div[data-testid="stMetricValue"] { color: #0B1F3A !important; }
</style>
""",
    unsafe_allow_html=True,
)

DARK_CSS = """
<style>
  html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: #0B1220 !important;
  }
  [data-testid="stHeader"] { background: rgba(0,0,0,0) !important; }
  [data-testid="stMain"] h1,
  [data-testid="stMain"] h2,
  [data-testid="stMain"] h3,
  [data-testid="stMain"] h4,
  [data-testid="stMain"] h5,
  [data-testid="stMain"] h6 { color: #F4F7FB !important; }
  [data-testid="stMain"] [data-testid="stCaptionContainer"],
  [data-testid="stMain"] [data-testid="stCaptionContainer"] p,
  [data-testid="stMain"] .stCaption { color: #9FB0C3 !important; }
  .bi-top, .kpi, .insight, [data-testid="stVerticalBlockBorderWrapper"] {
    background: #12263F !important;
    border-color: #2A4060 !important;
    box-shadow: none;
  }
  .bi-title, .kpi-value, .insight b { color: #F4F7FB !important; }
  .bi-sub, .kpi-label, .insight span { color: #9FB0C3 !important; }
  .kpi-delta.up { color: #4ADE80; }
  .kpi-delta.down { color: #FB923C; }
  .kpi-delta.flat { color: #94A3B8; }
  div[data-testid="stPlotlyChart"] { background: #12263F; }
  [data-testid="stDataFrame"] { background: #12263F; }
  div[data-testid="stMetricValue"] { color: #F4F7FB !important; }
</style>
"""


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


def label_country(name: str) -> str:
    return COUNTRY_FR.get(name, name)


def dark_mode() -> bool:
    return bool(st.session_state.get("dark_mode", False))


def chart_theme() -> dict[str, str]:
    if dark_mode():
        return {
            "plot": "#12263F",
            "font": "#E8EEF7",
            "grid": "#2A4060",
            "title": "#F4F7FB",
        }
    return {
        "plot": "#FFFFFF",
        "font": "#243140",
        "grid": "#EEF2F6",
        "title": NAVY,
    }


def plot_layout(
    fig: go.Figure,
    height: int = 340,
    title: str | None = None,
    left_margin: int = 8,
) -> go.Figure:
    theme = chart_theme()
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=theme["title"])) if title else None,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=theme["plot"],
        font=dict(color=theme["font"], family="DM Sans", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=theme["font"])),
        margin=dict(l=left_margin, r=28, t=48 if title else 18, b=12),
        xaxis=dict(gridcolor=theme["grid"], zeroline=False, automargin=True, color=theme["font"]),
        yaxis=dict(gridcolor=theme["grid"], zeroline=False, automargin=True, color=theme["font"]),
    )
    if any(getattr(trace, "type", "") == "scatterpolar" for trace in fig.data):
        fig.update_layout(
            polar=dict(
                bgcolor=theme["plot"],
                radialaxis=dict(gridcolor=theme["grid"], linecolor=theme["grid"], color=theme["font"], range=[0, 100]),
                angularaxis=dict(gridcolor=theme["grid"], linecolor=theme["grid"], color=theme["font"]),
            )
        )
    return fig


def sparkline_svg(values: pd.Series, color: str) -> str:
    series = [float(v) for v in values.dropna().tolist()]
    if len(series) < 2:
        return ""
    width, height = 180, 36
    low, high = min(series), max(series)
    span = high - low or 1.0
    points = []
    for index, value in enumerate(series):
        x = index / (len(series) - 1) * width
        y = height - 3 - ((value - low) / span) * (height - 8)
        points.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = f"0,{height} " + line + f" {width},{height}"
    fill = color + "22"
    return (
        f'<div class="kpi-spark"><svg viewBox="0 0 {width} {height}" preserveAspectRatio="none" aria-hidden="true">'
        f'<polygon points="{area}" fill="{fill}"></polygon>'
        f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2.2" '
        f'stroke-linejoin="round" stroke-linecap="round"></polyline></svg></div>'
    )


def yoy(series: pd.Series) -> tuple[str, str]:
    clean = series.dropna()
    if len(clean) < 2:
        return "Pas assez d'historique", "flat"
    prev, last = float(clean.iloc[-2]), float(clean.iloc[-1])
    if prev == 0:
        return "n.d.", "flat"
    pct = (last - prev) / abs(prev) * 100
    tone = "up" if pct >= 0 else "down"
    arrow = "▲" if pct >= 0 else "▼"
    return f"{arrow} {pct:+.1f}% vs année préc.", tone


def fmt(value, suffix: str = "", digits: int = 1) -> str:
    if value is None or pd.isna(value):
        return "n.d."
    return f"{float(value):.{digits}f}{suffix}"


def kpi_block(label: str, value: str, delta: str, tone: str, series: pd.Series | None, color: str) -> None:
    spark = sparkline_svg(series, color) if series is not None else ""
    st.markdown(
        f'<div class="kpi"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-delta {tone}">{delta}</div>{spark}</div>',
        unsafe_allow_html=True,
    )


def panel_title(text: str) -> None:
    st.markdown(f"##### {text}")


def main() -> None:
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

    df = df.copy()
    df["pays"] = df["country_name"].map(label_country)
    if mart is not None and not mart.empty:
        mart = mart.copy()
        mart["pays"] = mart["country_name"].map(label_country)

    with st.sidebar:
        st.markdown("### TÉLÉCOM AFRIQUE")
        st.caption("BI décisionnel · focus RDC")
        page = st.radio(
            "Pages",
            ["Vue exécutive", "Analyse RDC"],
            label_visibility="collapsed",
        )
        st.toggle("Mode sombre", key="dark_mode")
        if dark_mode():
            st.markdown(DARK_CSS, unsafe_allow_html=True)
        st.markdown("---")
        st.caption("Filtres")
        regions = sorted(df["region"].dropna().unique().tolist())
        if st.button("Réinitialiser", width="stretch"):
            st.session_state["flt_regions"] = regions
            st.session_state["flt_countries"] = sorted(df["country_name"].unique().tolist())
            years_all = sorted(int(y) for y in df["year"].dropna().unique().tolist())
            st.session_state["flt_years"] = (years_all[0], years_all[-1])
            st.rerun()

        region_args = {} if "flt_regions" in st.session_state else {"default": regions}
        sel_regions = st.multiselect("Régions", regions, key="flt_regions", **region_args)
        base = df[df["region"].isin(sel_regions)] if sel_regions else df.iloc[0:0]
        country_opts = sorted(base["country_name"].dropna().unique().tolist())
        if "flt_countries" in st.session_state:
            st.session_state["flt_countries"] = [
                country for country in st.session_state["flt_countries"] if country in country_opts
            ]
        country_args = {} if "flt_countries" in st.session_state else {"default": country_opts}
        selected = st.multiselect(
            "Pays",
            country_opts,
            format_func=label_country,
            key="flt_countries",
            **country_args,
        )
        years = sorted(int(y) for y in base["year"].dropna().unique().tolist())
        if years:
            current_years = st.session_state.get("flt_years")
            if not (isinstance(current_years, tuple) and len(current_years) == 2):
                st.session_state["flt_years"] = (years[0], years[-1])
            y0, y1 = st.select_slider(
                "Période",
                options=years,
                key="flt_years",
            )
        else:
            y0, y1 = 2000, 2024

        st.markdown("---")
        st.caption("Groupe")
        for member in GROUP:
            st.markdown(
                f'<div class="member"><div class="member-name">{member["prenom"]} {member["nom"]}</div>'
                f'<div class="member-id">{member["matricule"]}</div></div>',
                unsafe_allow_html=True,
            )
        st.caption(source)

    if not selected:
        st.warning("Sélectionnez au moins un pays.")
        st.stop()

    start, end = pd.Timestamp(f"{int(y0)}-01-01"), pd.Timestamp(f"{int(y1)}-12-31")
    filtered = df[
        df["country_name"].isin(selected)
        & df["region"].isin(sel_regions)
        & (df["report_date"] >= start)
        & (df["report_date"] <= end)
    ].copy()
    if filtered.empty:
        st.warning("Aucun point pour cette sélection.")
        st.stop()

    filtered["mobile_internet_gap"] = filtered["mobile_subs_per_100"] - filtered["internet_users_pct"]
    latest = filtered.sort_values("report_date").groupby("country_name", as_index=False).tail(1)
    if mart is not None and not mart.empty and "report_date" in mart.columns:
        mart_max = mart["report_date"].max()
        if pd.notna(mart_max) and start <= mart_max <= end:
            mart_latest = mart[
                mart["country_name"].isin(selected) & mart["region"].isin(sel_regions)
            ].copy()
            if not mart_latest.empty:
                latest = mart_latest

    yearly = (
        filtered.groupby("year", as_index=True)[
            ["mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100", "mobile_internet_gap"]
        ]
        .mean()
        .sort_index()
    )
    latest_year = int(filtered["year"].max())
    mobile_avg = latest["mobile_subs_per_100"].mean()
    inet_avg = latest["internet_users_pct"].mean()
    bb_avg = latest["fixed_broadband_per_100"].mean()
    gap_avg = latest["mobile_internet_gap"].mean()

    st.markdown(
        f"""
        <div class="bi-top">
          <p class="bi-kicker">CAPSTONE BIG DATA · UPC FASI 2026 · DOMAINE TÉLÉCOM</p>
          <p class="bi-title">{"Vue exécutive" if page == "Vue exécutive" else "Analyse RDC"}</p>
          <p class="bi-sub">{"Vue panel" if page == "Vue exécutive" else "Focus République démocratique du Congo"} · {len(selected)} pays · {y0}–{y1} · snapshot {latest_year} · mobile, Internet, broadband et écart digital</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    d_mob, t_mob = yoy(yearly["mobile_subs_per_100"])
    d_net, t_net = yoy(yearly["internet_users_pct"])
    d_bb, t_bb = yoy(yearly["fixed_broadband_per_100"])
    d_gap, t_gap = yoy(yearly["mobile_internet_gap"])

    if page == "Vue exécutive":
        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            kpi_block("Pays suivis", str(latest["country_name"].nunique()), f"{y0}–{y1}", "flat", yearly["mobile_subs_per_100"], BLUE)
        with k2:
            kpi_block("Mobile / 100", fmt(mobile_avg), d_mob, t_mob, yearly["mobile_subs_per_100"], BLUE)
        with k3:
            kpi_block("Internet", fmt(inet_avg, "%"), d_net, t_net, yearly["internet_users_pct"], TEAL)
        with k4:
            kpi_block("Broadband", fmt(bb_avg, digits=2), d_bb, t_bb, yearly["fixed_broadband_per_100"], ORANGE)
        with k5:
            kpi_block("Écart digital", fmt(gap_avg), d_gap, t_gap, yearly["mobile_internet_gap"], "#7C3AED")
        render_executive(filtered, latest, yearly)
    else:
        render_rdc(filtered, latest, yearly, panel_mobile=mobile_avg, panel_internet=inet_avg)

    st.caption(
        "Groupe Télécom — ISAMBO Elika Louis · LUKALI Bukasa Daniel · MAWEJA Navita Jelly · "
        "UPC FASI Master Big Data Analytics 2026"
    )
    if dark_mode():
        st.markdown(DARK_CSS, unsafe_allow_html=True)


def render_executive(filtered: pd.DataFrame, latest: pd.DataFrame, yearly: pd.DataFrame) -> None:
    left, right = st.columns([1.7, 1])
    with left:
        with st.container(border=True):
            panel_title("Évolution moyenne — mobile et Internet")
            trend = yearly.reset_index().melt(
                id_vars="year",
                value_vars=["mobile_subs_per_100", "internet_users_pct"],
                var_name="indicateur",
                value_name="valeur",
            )
            trend["indicateur"] = trend["indicateur"].map(
                {"mobile_subs_per_100": "Mobile / 100", "internet_users_pct": "Internet %"}
            )
            fig = px.line(
                trend,
                x="year",
                y="valeur",
                color="indicateur",
                markers=True,
                color_discrete_sequence=[BLUE, TEAL],
            )
            fig.update_layout(xaxis_title=None, yaxis_title=None, legend_title=None)
            st.plotly_chart(plot_layout(fig, 340), width="stretch", config={"displayModeBar": False}, key="exec-trend")
    with right:
        with st.container(border=True):
            panel_title("Pays selon le niveau Internet")
            tiers = latest.dropna(subset=["internet_users_pct"]).copy()
            tiers["niveau"] = pd.cut(
                tiers["internet_users_pct"],
                bins=[-0.1, 30, 60, 1000],
                labels=["Faible < 30%", "Moyen 30–60%", "Élevé ≥ 60%"],
            )
            counts = tiers["niveau"].value_counts().rename_axis("niveau").reset_index(name="pays")
            fig_d = px.pie(
                counts,
                names="niveau",
                values="pays",
                hole=0.62,
                color="niveau",
                color_discrete_map={
                    "Faible < 30%": "#F59E0B",
                    "Moyen 30–60%": "#1F6FEB",
                    "Élevé ≥ 60%": "#0F9D8E",
                },
            )
            fig_d.update_traces(textinfo="percent", textposition="inside", insidetextorientation="horizontal")
            fig_d.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.08, x=0))
            st.plotly_chart(plot_layout(fig_d, 340), width="stretch", config={"displayModeBar": False}, key="exec-donut")

    c1, c2, c3 = st.columns([1.15, 1.15, 0.9])
    snap = latest.copy()
    with c1:
        with st.container(border=True):
            panel_title("Internet % par pays")
            bar = snap.dropna(subset=["internet_users_pct"]).sort_values("internet_users_pct")
            fig_b = px.bar(
                bar,
                x="internet_users_pct",
                y="pays",
                orientation="h",
                color_discrete_sequence=[BLUE],
                text=bar["internet_users_pct"].round(1),
            )
            fig_b.update_traces(textposition="outside", cliponaxis=False)
            fig_b.update_layout(xaxis_title=None, yaxis_title=None)
            st.plotly_chart(plot_layout(fig_b, 520, left_margin=108), width="stretch", config={"displayModeBar": False}, key="exec-internet")
    with c2:
        with st.container(border=True):
            panel_title("Broadband fixe / 100")
            bb = snap.dropna(subset=["fixed_broadband_per_100"]).sort_values("fixed_broadband_per_100")
            fig_bb = px.bar(
                bb,
                x="fixed_broadband_per_100",
                y="pays",
                orientation="h",
                color_discrete_sequence=[TEAL],
                text=bb["fixed_broadband_per_100"].round(2),
            )
            fig_bb.update_traces(textposition="outside", cliponaxis=False)
            fig_bb.update_layout(xaxis_title=None, yaxis_title=None)
            st.plotly_chart(plot_layout(fig_bb, 520, left_margin=108), width="stretch", config={"displayModeBar": False}, key="exec-broadband")
    with c3:
        with st.container(border=True):
            st.markdown("### Points clés")
            for title, text in build_insights(latest):
                st.markdown(
                    f'<div class="insight"><b>{title}</b><br><span>{text}</span></div>',
                    unsafe_allow_html=True,
                )

    b1, b2 = st.columns([1, 1.2])
    with b1:
        with st.container(border=True):
            panel_title("Écart digital moyen par région")
            region = (
                latest.groupby("region", as_index=False)["mobile_internet_gap"]
                .mean()
                .sort_values("mobile_internet_gap")
            )
            fig_r = px.bar(
                region,
                x="mobile_internet_gap",
                y="region",
                orientation="h",
                color_discrete_sequence=["#7C3AED"],
                text=region["mobile_internet_gap"].round(1),
            )
            fig_r.update_traces(textposition="outside", cliponaxis=False)
            fig_r.update_layout(xaxis_title=None, yaxis_title=None)
            st.plotly_chart(plot_layout(fig_r, 340, left_margin=120), width="stretch", config={"displayModeBar": False}, key="exec-region")
    with b2:
        with st.container(border=True):
            panel_title("Snapshot pays — dernier point disponible")
            show = latest[
                ["pays", "region", "mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100", "mobile_internet_gap"]
            ].rename(
                columns={
                    "pays": "Pays",
                    "region": "Région",
                    "mobile_subs_per_100": "Mobile/100",
                    "internet_users_pct": "Internet %",
                    "fixed_broadband_per_100": "Broadband/100",
                    "mobile_internet_gap": "Écart",
                }
            )
            show = show.sort_values("Internet %", ascending=False).copy()
            for col, digits in (("Mobile/100", 1), ("Internet %", 1), ("Broadband/100", 2), ("Écart", 1)):
                show[col] = show[col].map(lambda v, d=digits: "n.d." if pd.isna(v) else f"{float(v):.{d}f}")
            st.dataframe(
                show,
                width="stretch",
                hide_index=True,
                height=340,
            )


def render_rdc(
    filtered: pd.DataFrame,
    latest: pd.DataFrame,
    yearly: pd.DataFrame,
    panel_mobile: float,
    panel_internet: float,
) -> None:
    rdc = latest[latest["country_name"] == "Democratic Republic of Congo"]
    if rdc.empty:
        st.warning("Ajoutez la RDC dans les filtres pays pour ouvrir cette page.")
        return

    rdc_row = rdc.iloc[0]
    panel_avg_inet = panel_internet
    panel_avg_mob = panel_mobile
    rdc_hist = (
        filtered[filtered["country_name"] == "Democratic Republic of Congo"]
        .groupby("year", as_index=True)[["mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100", "mobile_internet_gap"]]
        .mean()
        .sort_index()
    )
    d_mob, t_mob = yoy(rdc_hist["mobile_subs_per_100"]) if not rdc_hist.empty else ("n.d.", "flat")
    d_net, t_net = yoy(rdc_hist["internet_users_pct"]) if not rdc_hist.empty else ("n.d.", "flat")
    d_bb, t_bb = yoy(rdc_hist["fixed_broadband_per_100"]) if not rdc_hist.empty else ("n.d.", "flat")
    d_gap, t_gap = yoy(rdc_hist["mobile_internet_gap"]) if not rdc_hist.empty else ("n.d.", "flat")

    a, b, c, d = st.columns(4)
    with a:
        kpi_block("RDC mobile / 100", fmt(rdc_row["mobile_subs_per_100"]), d_mob, t_mob, rdc_hist["mobile_subs_per_100"] if not rdc_hist.empty else None, ORANGE)
    with b:
        kpi_block("RDC Internet", fmt(rdc_row["internet_users_pct"], "%"), d_net, t_net, rdc_hist["internet_users_pct"] if not rdc_hist.empty else None, TEAL)
    with c:
        kpi_block("RDC broadband / 100", fmt(rdc_row["fixed_broadband_per_100"], digits=2), d_bb, t_bb, rdc_hist["fixed_broadband_per_100"] if not rdc_hist.empty else None, BLUE)
    with d:
        kpi_block("RDC écart digital", fmt(rdc_row["mobile_internet_gap"]), d_gap, t_gap, rdc_hist["mobile_internet_gap"] if not rdc_hist.empty else None, "#7C3AED")

    st.caption(
        f"Écart au panel sélectionné : mobile {fmt(rdc_row['mobile_subs_per_100'] - panel_avg_mob, ' pts')} · "
        f"Internet {fmt(rdc_row['internet_users_pct'] - panel_avg_inet, ' pts')}"
    )

    left, right = st.columns([1.4, 1])
    with left:
        with st.container(border=True):
            panel_title("RDC versus moyenne de la sélection")
            rdc_year = (
                filtered[filtered["country_name"] == "Democratic Republic of Congo"]
                .groupby("year", as_index=False)[["mobile_subs_per_100", "internet_users_pct"]]
                .mean()
            )
            panel_year = yearly.reset_index()[["year", "mobile_subs_per_100", "internet_users_pct"]]
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=rdc_year["year"], y=rdc_year["mobile_subs_per_100"], name="RDC mobile", line=dict(color=ORANGE, width=3)))
            fig.add_trace(go.Scatter(x=panel_year["year"], y=panel_year["mobile_subs_per_100"], name="Panel mobile", line=dict(color=BLUE, width=2, dash="dot")))
            fig.add_trace(go.Scatter(x=rdc_year["year"], y=rdc_year["internet_users_pct"], name="RDC Internet", line=dict(color=TEAL, width=3)))
            fig.add_trace(go.Scatter(x=panel_year["year"], y=panel_year["internet_users_pct"], name="Panel Internet", line=dict(color="#7C3AED", width=2, dash="dot")))
            fig.update_layout(xaxis_title=None, yaxis_title=None, legend_title=None)
            st.plotly_chart(plot_layout(fig, 380), width="stretch", config={"displayModeBar": False}, key="rdc-trend")
    with right:
        with st.container(border=True):
            panel_title("Profil normalisé RDC vs pairs")
            metrics = ["mobile_subs_per_100", "internet_users_pct", "fixed_broadband_per_100"]
            labels = ["Mobile", "Internet", "Broadband"]
            peer = latest.dropna(subset=metrics, how="all").copy()
            for metric in metrics:
                mx = peer[metric].max()
                peer[f"n_{metric}"] = (peer[metric] / mx * 100) if pd.notna(mx) and mx > 0 else 0
            fig_radar = go.Figure()
            focus = ["Democratic Republic of Congo", "Rwanda", "Kenya", "South Africa", "Senegal"]
            for _, row in peer[peer["country_name"].isin(focus)].iterrows():
                vals = [0 if pd.isna(row[f"n_{m}"]) else float(row[f"n_{m}"]) for m in metrics]
                vals.append(vals[0])
                is_rdc = row["country_name"] == "Democratic Republic of Congo"
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=vals,
                        theta=labels + [labels[0]],
                        fill="toself",
                        name=row["pays"],
                        opacity=0.75 if is_rdc else 0.28,
                        line=dict(width=3 if is_rdc else 1.4, color=ORANGE if is_rdc else None),
                    )
                )
            fig_radar.update_layout(polar=dict(radialaxis=dict(range=[0, 100], visible=True)))
            st.plotly_chart(plot_layout(fig_radar, 380), width="stretch", config={"displayModeBar": False}, key="rdc-radar")

    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            panel_title("Position mobile de la RDC")
            val = float(rdc_row["mobile_subs_per_100"]) if pd.notna(rdc_row["mobile_subs_per_100"]) else 0
            fig_g = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=val,
                    delta={"reference": float(panel_avg_mob) if pd.notna(panel_avg_mob) else val},
                    gauge={
                        "axis": {"range": [0, 180]},
                        "bar": {"color": BLUE},
                        "steps": [
                            {"range": [0, 50], "color": "#3F1D2A" if dark_mode() else "#FEE2E2"},
                            {"range": [50, 100], "color": "#1E3A5F" if dark_mode() else "#DBEAFE"},
                            {"range": [100, 180], "color": "#16382C" if dark_mode() else "#D1FAE5"},
                        ],
                    },
                )
            )
            st.plotly_chart(plot_layout(fig_g, 260), width="stretch", config={"displayModeBar": False}, key="rdc-gauge-mobile")
    with g2:
        with st.container(border=True):
            panel_title("Position Internet de la RDC")
            val2 = float(rdc_row["internet_users_pct"]) if pd.notna(rdc_row["internet_users_pct"]) else 0
            fig_g2 = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=val2,
                    number={"suffix": "%"},
                    delta={"reference": float(panel_avg_inet) if pd.notna(panel_avg_inet) else val2},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": TEAL},
                        "steps": [
                            {"range": [0, 30], "color": "#3F2E14" if dark_mode() else "#FEF3C7"},
                            {"range": [30, 60], "color": "#1E3A5F" if dark_mode() else "#DBEAFE"},
                            {"range": [60, 100], "color": "#16382C" if dark_mode() else "#D1FAE5"},
                        ],
                    },
                )
            )
            st.plotly_chart(plot_layout(fig_g2, 260), width="stretch", config={"displayModeBar": False}, key="rdc-gauge-internet")

    with st.container(border=True):
        panel_title("Heatmap mobile / 100 — pays × année")
        heat = (
            filtered.groupby(["year", "pays"], as_index=False)["mobile_subs_per_100"]
            .mean()
            .pivot(index="pays", columns="year", values="mobile_subs_per_100")
        )
        heat_scale = ["#10233A", "#1F6FEB", "#D6E6FF"] if dark_mode() else ["#EFF6FF", "#1F6FEB", "#0B1F3A"]
        fig_heat = px.imshow(heat, aspect="auto", color_continuous_scale=heat_scale)
        fig_heat.update_layout(xaxis_title=None, yaxis_title=None)
        st.plotly_chart(plot_layout(fig_heat, 460, left_margin=108), width="stretch", config={"displayModeBar": False}, key="rdc-heatmap")

    st.markdown(
        f"""
        <div class="insight">
          <b>Lecture RDC</b><br>
          <span>Mobile {fmt(rdc_row["mobile_subs_per_100"])} / 100, Internet {fmt(rdc_row["internet_users_pct"], "%")},
          broadband {fmt(rdc_row["fixed_broadband_per_100"], digits=2)}.
          L’écart de {fmt(rdc_row["mobile_internet_gap"])} points indique une diffusion mobile encore peu convertie en usage Internet.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_insights(latest: pd.DataFrame) -> list[tuple[str, str]]:
    insights: list[tuple[str, str]] = []
    inet = latest.dropna(subset=["internet_users_pct"])
    if not inet.empty:
        best = inet.loc[inet["internet_users_pct"].idxmax()]
        worst = inet.loc[inet["internet_users_pct"].idxmin()]
        insights.append(("Internet le plus élevé", f"{best['pays']} · {best['internet_users_pct']:.1f} %"))
        insights.append(("Internet le plus faible", f"{worst['pays']} · {worst['internet_users_pct']:.1f} %"))
    gap = latest.dropna(subset=["mobile_internet_gap"])
    if not gap.empty:
        top_gap = gap.loc[gap["mobile_internet_gap"].idxmax()]
        insights.append(("Plus grand écart digital", f"{top_gap['pays']} · {top_gap['mobile_internet_gap']:.1f} pts"))
    rdc = latest[latest["country_name"] == "Democratic Republic of Congo"]
    if not rdc.empty and pd.notna(rdc.iloc[0]["internet_users_pct"]):
        row = rdc.iloc[0]
        insights.append(
            (
                "Focus RDC",
                f"Internet {row['internet_users_pct']:.1f} % · mobile {row['mobile_subs_per_100']:.1f} / 100 · broadband {fmt(row['fixed_broadband_per_100'], digits=2)}",
            )
        )
    insights.append(("Source", "Tables Gold BigQuery, pas de fichier local."))
    return insights


if __name__ == "__main__":
    main()
