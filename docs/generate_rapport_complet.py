"""Génère le rapport PDF complet du capstone Télécom Afrique.

Les chiffres de résultats correspondent à la couche Gold BigQuery
interrogée le 21 décembre 2026.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Flowable,
    HRFlowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

DOCS = Path(__file__).resolve().parent
OUT = DOCS / "rapport-projet-telecom-afrique.pdf"

NAVY = colors.Color(0.04, 0.12, 0.20)
TEAL = colors.Color(0.0, 0.64, 0.63)
TEAL_L = colors.Color(0.88, 0.96, 0.96)
SLATE = colors.Color(0.22, 0.28, 0.33)
WARM = colors.Color(1.0, 0.54, 0.24)
WHITE = colors.white
LIGHT = colors.Color(0.96, 0.97, 0.98)
LINE = colors.Color(0.72, 0.82, 0.82)

PAGE_W = A4[0] - 36 * mm


def fr(value, digits=2) -> str:
    if value is None:
        return "n.d."
    text = f"{float(value):.{digits}f}".replace(".", ",")
    return text


class HBarChart(Flowable):
    """Barres horizontales pour un indicateur, pays sélectionnés."""

    def __init__(self, rows, width, title, max_value, color=TEAL):
        super().__init__()
        self.rows = rows
        self.chart_width = width
        self.title = title
        self.max_value = max_value
        self.color = color
        self.row_h = 14
        self.height = 22 + len(rows) * self.row_h

    def wrap(self, aw, ah):
        self.chart_width = min(self.chart_width, aw)
        return self.chart_width, self.height

    def draw(self):
        self.canv.setFillColor(NAVY)
        self.canv.setFont("Helvetica-Bold", 8)
        self.canv.drawString(0, self.height - 10, self.title)
        label_w = 92
        bar_w = self.chart_width - label_w - 36
        y = self.height - 24
        for name, value, highlight in self.rows:
            self.canv.setFillColor(WARM if highlight else SLATE)
            self.canv.setFont("Helvetica-Bold" if highlight else "Helvetica", 7)
            self.canv.drawString(0, y, name)
            self.canv.setFillColor(colors.Color(0.90, 0.93, 0.94))
            self.canv.roundRect(label_w, y - 2, bar_w, 9, 2, fill=1, stroke=0)
            if value is not None and self.max_value:
                w = max(2, bar_w * float(value) / self.max_value)
                self.canv.setFillColor(WARM if highlight else self.color)
                self.canv.roundRect(label_w, y - 2, w, 9, 2, fill=1, stroke=0)
            self.canv.setFillColor(NAVY)
            self.canv.setFont("Helvetica", 7)
            self.canv.drawRightString(self.chart_width, y, fr(value, 1) if value is not None else "n.d.")
            y -= self.row_h


def styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("CoverH", fontName="Helvetica-Bold", fontSize=26, leading=31,
                         textColor=WHITE, alignment=TA_CENTER, spaceAfter=8))
    s.add(ParagraphStyle("CoverS", fontName="Helvetica", fontSize=11, leading=15,
                         textColor=TEAL_L, alignment=TA_CENTER, spaceAfter=4))
    s.add(ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=13.5, leading=17,
                         textColor=NAVY, spaceBefore=11, spaceAfter=6))
    s.add(ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=11, leading=14,
                         textColor=TEAL, spaceBefore=8, spaceAfter=4))
    s.add(ParagraphStyle("Body", fontName="Helvetica", fontSize=9.4, leading=13.2,
                         textColor=SLATE, alignment=TA_JUSTIFY, spaceAfter=6))
    s.add(ParagraphStyle("BodyL", fontName="Helvetica", fontSize=9.2, leading=12.6,
                         textColor=SLATE, alignment=TA_LEFT, spaceAfter=3))
    s.add(ParagraphStyle("BulletBody", fontName="Helvetica", fontSize=9.2, leading=12.4,
                         textColor=SLATE, leftIndent=8, spaceAfter=2))
    s.add(ParagraphStyle("Th", fontName="Helvetica-Bold", fontSize=7.6, leading=9.6, textColor=WHITE))
    s.add(ParagraphStyle("Td", fontName="Helvetica", fontSize=7.6, leading=9.6, textColor=SLATE))
    s.add(ParagraphStyle("TdB", fontName="Helvetica-Bold", fontSize=7.6, leading=9.6, textColor=NAVY))
    s.add(ParagraphStyle("Cap", fontName="Helvetica-Oblique", fontSize=7.6, leading=10,
                         textColor=SLATE, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8))
    s.add(ParagraphStyle("Toc", fontName="Helvetica", fontSize=10, leading=15, textColor=NAVY, spaceAfter=2))
    s.add(ParagraphStyle("Note", fontName="Helvetica", fontSize=8.4, leading=11.4,
                         textColor=NAVY, alignment=TA_LEFT, spaceAfter=4))
    return s


S = styles()


def P(text, style="Body"):
    return Paragraph(text, S[style])


def tbl(rows, widths, emphasize_last=False):
    data = []
    for i, row in enumerate(rows):
        line = []
        for cell in row:
            if i == 0:
                line.append(Paragraph(str(cell), S["Th"]))
            elif emphasize_last and i == len(rows) - 1:
                line.append(Paragraph(str(cell), S["TdB"]))
            else:
                line.append(Paragraph(str(cell), S["Td"]))
        data.append(line)
    table = Table(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, TEAL_L]),
        ("GRID", (0, 0), (-1, -1), 0.3, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return table


def bullets(items):
    return ListFlowable(
        [ListItem(Paragraph(item, S["BulletBody"]), leftIndent=12) for item in items],
        bulletType="bullet",
        start="•",
        leftIndent=12,
        bulletFontName="Helvetica",
        bulletFontSize=9,
        spaceAfter=6,
    )


def note(text):
    box = Table([[Paragraph(text, S["Note"])]], colWidths=[PAGE_W])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL_L),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBEFORE", (0, 0), (0, 0), 3, TEAL),
    ]))
    return box


def cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    c.setFillColor(TEAL)
    c.rect(0, 0, A4[0], 38 * mm, fill=1, stroke=0)
    c.setFillColor(WARM)
    c.rect(0, 38 * mm, A4[0], 2.4 * mm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("Helvetica", 9)
    c.drawCentredString(A4[0] / 2, 22 * mm, "Document source pour la présentation orale")
    c.drawCentredString(A4[0] / 2, 14 * mm, "Dépôt : github.com/JellyMnavita/big_data_telecom")
    c.restoreState()


def later(c, doc):
    c.saveState()
    c.setFillColor(TEAL)
    c.rect(0, A4[1] - 8 * mm, A4[0], 8 * mm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("Helvetica", 8)
    c.drawString(16 * mm, A4[1] - 5.4 * mm, "UPC FASI  ·  Capstone Big Data 2026  ·  Télécom Afrique")
    c.setFillColor(NAVY)
    c.rect(0, 0, A4[0], 12 * mm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("Helvetica", 8)
    c.drawString(16 * mm, 4.5 * mm, "Rapport technique complet  ·  ISAMBO · LUKALI · MAWEJA")
    c.drawRightString(A4[0] - 16 * mm, 4.5 * mm, f"Page {doc.page}")
    c.restoreState()


def build() -> None:
    story = []

    # ----- Couverture -----
    story.append(Spacer(1, 48 * mm))
    story.append(P("TÉLÉCOM AFRIQUE", "CoverH"))
    story.append(P("Rapport technique complet", "CoverS"))
    story.append(P(
        "Capstone Big Data &amp; Data Engineering<br/>Plateforme Modern Data Stack — focus RDC",
        "CoverS",
    ))
    story.append(Spacer(1, 10 * mm))
    story.append(P(
        "ISAMBO Elika Louis (SI023922)<br/>LUKALI Bukasa Daniel (SI013522)<br/>MAWEJA Navita Jelly (SI004022)",
        "CoverS",
    ))
    story.append(Spacer(1, 6 * mm))
    story.append(P("UPC FASI · Master Big Data Analytics 2026<br/>Titulaire : Professeur Mukenze N.J.", "CoverS"))
    story.append(Spacer(1, 10 * mm))
    story.append(P(
        "Domaine groupe : TÉLÉCOM<br/>Dataset : Banque mondiale ICT, hors NYC Taxi<br/>"
        "Stack : Terraform · Docker / Kestra · GCS · BigQuery · dbt · Streamlit",
        "CoverS",
    ))
    story.append(PageBreak())

    # ----- Sommaire -----
    story.append(P("Sommaire", "H1"))
    for line in [
        "1. Objet du rapport et question métier",
        "2. Groupe, périmètre et jeu de données",
        "3. Architecture générale",
        "4. Infrastructure Terraform et cloud GCP",
        "5. Conteneurs, Kestra et déploiement",
        "6. Ingestion et couche Bronze",
        "7. Entrepôt BigQuery et optimisations",
        "8. Modélisation dbt et qualité",
        "9. Dashboard Streamlit",
        "10. Résultats observés",
        "11. Lecture décisionnelle pour la RDC",
        "12. Limites, reproductibilité et barème",
        "Annexe. Trame conseillée pour le diaporama",
    ]:
        story.append(P(line, "Toc"))
    story.append(Spacer(1, 4 * mm))
    story.append(note(
        "<b>Comment lire ce document.</b> Il décrit le projet tel qu’il est réalisé : "
        "technologies, infrastructure, flux de données et résultats chiffrés de la couche Gold. "
        "Les sections sont autonomes afin de servir de source à une présentation PPTX."
    ))

    # ----- 1 -----
    story.append(P("1. Objet du rapport et question métier", "H1"))
    story.append(P(
        "Ce capstone demande une plateforme de données de bout en bout, et non une simple analyse "
        "dans un notebook. Le groupe TÉLÉCOM a construit un observatoire des indicateurs numériques "
        "africains, centré sur la République démocratique du Congo. La plateforme ingère des séries "
        "ouvertes, les stocke dans un lake cloud, les transforme dans un entrepôt, contrôle leur "
        "qualité, puis les restitue dans un tableau de bord."
    ))
    story.append(P(
        "<b>Question centrale.</b> Comment industrialiser les indicateurs télécom ouverts pour fournir "
        "aux décideurs en RDC des KPI actualisables, comparés aux pays pairs africains, afin d’éclairer "
        "les priorités de couverture, d’accès Internet et d’offres data ?"
    ))
    story.append(P(
        "Le besoin métier vient d’un constat simple : un pays peut avoir une diffusion mobile déjà "
        "engagée, tout en restant en retard sur l’usage réel d’Internet et sur le haut débit fixe. "
        "L’écart entre abonnements mobiles et usage Internet devient alors un indicateur d’opportunité, "
        "à condition d’être calculé de façon reproductible et comparable."
    ))
    story.append(tbl(
        [
            ["KPI", "Indicateur", "Usage décisionnel"],
            ["KPI-1", "Abonnements mobiles / 100 hab.", "Suivre la pénétration mobile dans le temps"],
            ["KPI-2", "Utilisateurs Internet (%)", "Mesurer l’adoption réelle du réseau"],
            ["KPI-3", "Broadband fixe / 100 hab.", "Comparer le haut débit fixe, proxy marché disponible"],
            ["KPI-4", "RDC versus pairs", "Situer la RDC dans sa région et face aux pays de référence"],
            ["KPI-5", "Écart mobile − Internet", "Repérer l’opportunité data non convertie en usage"],
        ],
        [2.2 * cm, 6.2 * cm, 8.6 * cm],
    ))
    story.append(P("Tableau 1 — KPI cibles du projet", "Cap"))

    # ----- 2 -----
    story.append(P("2. Groupe, périmètre et jeu de données", "H1"))
    story.append(tbl(
        [
            ["Matricule", "Nom", "Postnom", "Prénom"],
            ["SI023922", "ISAMBO", "ELIKA", "LOUIS"],
            ["SI013522", "LUKALI", "BUKASA", "DANIEL"],
            ["SI004022", "MAWEJA", "NAVITA", "JELLY"],
        ],
        [3.4 * cm, 4.2 * cm, 4.2 * cm, 5.2 * cm],
    ))
    story.append(P("Tableau 2 — Composition du groupe", "Cap"))
    story.append(KeepTogether([
        P("2.1 Source", "H2"),
        P(
            "La source principale est l’API publique de la Banque mondiale, sur la période 2000-2024. "
            "Trois indicateurs ICT sont retenus. Le jeu NYC Taxi est exclu, conformément à la contrainte "
            "d’examen. Le dataset possède une dimension temporelle, des dimensions catégorielles "
            "(pays, région, code ISO) et des mesures quantitatives."
        ),
    ]))
    story.append(tbl(
        [
            ["Code", "Champ produit", "Définition"],
            ["IT.CEL.SETS.P2", "mobile_subs_per_100", "Abonnements de téléphonie mobile pour 100 habitants"],
            ["IT.NET.USER.ZS", "internet_users_pct", "Part de la population utilisant Internet"],
            ["IT.NET.BBND.P2", "fixed_broadband_per_100", "Abonnements haut débit fixe pour 100 habitants"],
        ],
        [3.6 * cm, 5.2 * cm, 8.2 * cm],
    ))
    story.append(P("Tableau 3 — Indicateurs Banque mondiale utilisés", "Cap"))
    story.append(P("2.2 Périmètre géographique", "H2"))
    story.append(P(
        "Vingt pays africains sont suivis, répartis en cinq sous-régions de quatre pays. La RDC "
        "(code ISO COD) est le pays focus. Les pairs servent de référentiel de comparaison, "
        "notamment le Rwanda, le Kenya, le Nigeria, l’Afrique du Sud et le Sénégal dans le dashboard."
    ))
    story.append(tbl(
        [
            ["Sous-région", "Pays"],
            ["Afrique centrale", "RDC, Congo, Rwanda, Cameroun"],
            ["Afrique de l’Est", "Ouganda, Kenya, Tanzanie, Éthiopie"],
            ["Afrique de l’Ouest", "Nigeria, Ghana, Sénégal, Côte d’Ivoire"],
            ["Afrique australe", "Afrique du Sud, Zambie, Angola, Mozambique"],
            ["Afrique du Nord", "Maroc, Égypte, Tunisie, Algérie"],
        ],
        [4.5 * cm, 12.5 * cm],
    ))
    story.append(P("Tableau 4 — Pays et sous-régions", "Cap"))
    story.append(P("2.3 Grain et volume", "H2"))
    story.append(P(
        "La Banque mondiale publie ces séries par année. Le pipeline conserve l’année et construit "
        "un grain pays × mois en reportant la valeur annuelle sur les douze mois. Ce choix donne "
        "une dimension temporelle exploitable par le dashboard, sans inventer une variation "
        "intra-annuelle. Le volume obtenu est de <b>6 000 lignes</b> : 20 pays × 25 années × 12 mois, "
        "du 1er janvier 2000 au 1er décembre 2024. La RDC représente 300 lignes."
    ))
    story.append(note(
        "<b>Point de méthode.</b> Les colonnes ARPU, trafic data, abonnés actifs, churn et population "
        "existent dans le schéma, mais elles restent vides lorsque la source est la Banque mondiale. "
        "Elles ne sont renseignées que par le générateur de secours, utilisé seulement si l’API est "
        "indisponible. Dans l’exécution retenue, la source est la Banque mondiale : l’ARPU n’est donc "
        "pas un résultat observé. Le dashboard compare le broadband fixe à la place."
    ))

    # ----- 3 -----
    story.append(P("3. Architecture générale", "H1"))
    story.append(P(
        "L’architecture suit une chaîne Modern Data Stack en six couches. Chaque couche a un rôle "
        "distinct : créer l’infrastructure, orchestrer, stocker le brut, entreposer, transformer, "
        "puis restituer."
    ))
    story.append(tbl(
        [
            ["#", "Couche", "Technologie", "Rôle concret"],
            ["1", "IaC", "Terraform", "Créer le bucket GCS et les datasets / table BigQuery"],
            ["2", "Orchestration", "Docker, Kestra, Python", "Enchaîner ingestion, dbt run et dbt test"],
            ["3", "Data lake Bronze", "GCS Parquet", "Conserver le fichier brut daté et la version latest"],
            ["4", "Entrepôt", "BigQuery", "Table raw partitionnée et clusterisée"],
            ["5", "Transformation", "dbt", "Silver, star schema Gold, tests"],
            ["6", "Restitution", "Streamlit", "Lire uniquement les tables Gold"],
        ],
        [1.1 * cm, 3.3 * cm, 4.2 * cm, 8.4 * cm],
    ))
    story.append(P("Tableau 5 — Les six couches de la plateforme", "Cap"))
    story.append(P(
        "Le flux d’une exécution est le suivant. Terraform prépare le cloud. Kestra lance le script "
        "Python. Le script interroge la Banque mondiale, écrit un Parquet, le dépose sur GCS, puis "
        "charge BigQuery. dbt lit la table brute, produit les modèles staging et marts, et exécute "
        "les tests. Streamlit interroge ensuite fact_telecom_monthly et mart_telecom_kpis."
    ))
    story.append(tbl(
        [
            ["Étape", "Entrée", "Sortie"],
            ["1. Provisionnement", "Code Terraform", "Bucket GCS + BigQuery raw / analytics"],
            ["2. Extraction", "API Banque mondiale", "DataFrame pays × mois"],
            ["3. Bronze", "Parquet local", "gs://…/bronze/telecom/"],
            ["4. Raw", "Parquet", "telecom_afrique_raw.telecom_indicators_raw"],
            ["5. Silver", "Table raw", "telecom_afrique_analytics_staging.stg_telecom_indicators"],
            ["6. Gold", "Staging", "dims, fact_telecom_monthly, mart_telecom_kpis"],
            ["7. BI", "Tables Gold", "Dashboard Streamlit local et en ligne"],
        ],
        [3.6 * cm, 5.4 * cm, 8.0 * cm],
    ))
    story.append(P("Tableau 6 — Enchaînement d’une exécution", "Cap"))
    story.append(P(
        "Le modèle suit aussi une logique médaillon. Bronze est le Parquet brut sur GCS et la table "
        "raw. Silver est la vue typée. Gold est le star schema et le mart KPI consommés par la BI."
    ))

    # ----- 4 -----
    story.append(P("4. Infrastructure Terraform et cloud GCP", "H1"))
    story.append(P(
        "Terraform est l’outil d’Infrastructure as Code du projet. Il ne transforme aucune donnée. "
        "Il déclare l’état cible du cloud, puis l’applique. Le code se trouve dans terraform/main.tf, "
        "terraform/variables.tf et terraform/outputs.tf. Le fournisseur est hashicorp/google, "
        "version compatible 5.x, avec Terraform 1.5 ou plus."
    ))
    story.append(P("4.1 Ressources créées", "H2"))
    story.append(P(
        "L’état Terraform local confirme que l’infrastructure a déjà été appliquée sur le projet "
        "GCP project-0b3bad03-dba0-4bba-ac3, en localisation EU, avec la région europe-west1."
    ))
    story.append(tbl(
        [
            ["Ressource", "Nom / identifiant", "Rôle"],
            ["APIs", "Storage, BigQuery, IAM", "Activer les services nécessaires"],
            ["Bucket GCS", "upc-telecom-afrique-423037641046", "Data lake Bronze"],
            ["Préfixe", "bronze/telecom/", "Zone de dépôt des Parquet"],
            ["Préfixe", "landing/telecom/", "Zone d’atterrissage réservée"],
            ["Dataset", "telecom_afrique_raw", "Données brutes"],
            ["Dataset", "telecom_afrique_analytics", "Zone de travail dbt"],
            ["Table", "telecom_indicators_raw", "Table brute partitionnée et clusterisée"],
        ],
        [3.2 * cm, 7.0 * cm, 6.8 * cm],
    ))
    story.append(P("Tableau 7 — Inventaire Terraform appliqué", "Cap"))
    story.append(P("4.2 Choix de stockage", "H2"))
    story.append(bullets([
        "Le bucket est en accès uniforme, classe STANDARD, avec versioning activé.",
        "Une règle de cycle de vie passe les objets de plus de 90 jours en NEARLINE.",
        "Les datasets BigQuery sont en EU, comme le bucket, pour éviter les lectures inter-régions.",
        "La table brute est partitionnée par jour sur report_date et clusterisée par region puis iso_code.",
        "Les sorties Terraform exposent le bucket, les datasets et l’identifiant complet de la table raw.",
    ]))
    story.append(P(
        "Les variables sensibles ou propres à l’environnement restent hors Git : terraform.tfvars "
        "n’est pas versionné. Le dépôt ne contient que terraform.tfvars.example. La commande "
        "d’exploitation est terraform init, puis terraform plan, puis terraform apply. "
        "Le Makefile reprend ces étapes avec make init-terraform, make plan et make apply."
    ))

    # ----- 5 -----
    story.append(P("5. Conteneurs, Kestra et déploiement", "H1"))
    story.append(P("5.1 Docker Compose", "H2"))
    story.append(P(
        "L’orchestration locale repose sur Docker Compose. Deux services sont définis : PostgreSQL 15, "
        "qui stocke l’état de Kestra, et Kestra en mode standalone. Kestra monte les flows, le code "
        "d’orchestration, le fichier d’environnement et le compte de service GCP. En local, l’interface "
        "est prévue sur le port 8080."
    ))
    story.append(KeepTogether([
        P("5.2 Déploiement sur le VPS", "H2"),
        P(
            "En production d’examen, Kestra tourne sur le VPS du groupe, derrière Caddy. L’interface "
            "publique est https://kestra.festma.tech. Les ports 8080 et 8081 ne sont pas publiés sur "
            "Internet : le fichier d’override VPS retire les ports hôte et rattache Kestra au réseau "
            "interne. Le site Festive Manager, déjà présent sur le même serveur, continue d’être "
            "servi sur les ports 80 et 443."
        ),
    ]))
    story.append(tbl(
        [
            ["Composant", "Emplacement", "Rôle"],
            ["Kestra 2.1", "VPS, https://kestra.festma.tech", "Exécuter le DAG telecom"],
            ["PostgreSQL Kestra", "Conteneur interne", "Métadonnées et file d’exécution"],
            ["Caddy", "Ports 80 / 443", "TLS et reverse proxy"],
            ["Compte de service", "credentials/gcp-sa.json, hors Git", "Droits GCS et BigQuery"],
            ["Streamlit Cloud", "https://bigdatatelecom.streamlit.app/", "Dashboard public"],
        ],
        [3.8 * cm, 6.6 * cm, 6.6 * cm],
    ))
    story.append(P("Tableau 8 — Déploiement observé", "Cap"))
    story.append(P("5.3 Le flow Kestra", "H2"))
    story.append(P(
        "Le flow ingest_telecom_daily appartient au namespace upc.telecom.afrique. Il enchaîne "
        "quatre tâches : un log de démarrage, l’ingestion Python dans une image python:3.11-slim, "
        "dbt deps / run / test dans une seconde image, puis un log de succès. Les fichiers du "
        "namespace incluent le code, .env et les credentials. Le script orchestration/export_env.py "
        "charge .env en quoting les valeurs, car certaines variables contiennent des espaces."
    ))
    story.append(P(
        "Le chargement cloud est idempotent : le Parquet latest est écrasé, et BigQuery est rechargé "
        "en WRITE_TRUNCATE. Un trigger quotidien à 06:00 est déclaré, mais il est désactivé. "
        "L’exécution de référence a été lancée manuellement et s’est terminée avec succès : "
        "ingestion, chargement cloud, puis tests dbt."
    ))

    # ----- 6 -----
    story.append(P("6. Ingestion et couche Bronze", "H1"))
    story.append(P(
        "Le script orchestration/ingest_telecom.py est le cœur de l’extraction. Il peut tourner "
        "seul, ou être appelé par Kestra. L’option --local-only s’arrête après le Parquet local."
    ))
    story.append(P("6.1 Extraction", "H2"))
    story.append(bullets([
        "Pour chaque indicateur, le script appelle l’API Banque mondiale sur les 20 codes ISO, de 2000 à 2024.",
        "Les valeurs nulles sont ignorées à la lecture, puis les trois séries sont jointes par pays et année.",
        "Chaque année est dépliée en douze dates mensuelles, au premier jour du mois.",
        "Le pays, la sous-région, le flag RDC et le flag Afrique sont ajoutés.",
        "Si l’API échoue ou renvoie trop peu de lignes, un générateur synthétique prend le relais.",
        "La variable USE_SAMPLE_DATA peut forcer ce mode de secours. Elle est désactivée dans l’exécution cloud.",
    ]))
    story.append(P("6.2 Écritures", "H2"))
    story.append(P(
        "Après typage de la date et ajout de l’horodatage d’ingestion, le script écrit un fichier "
        "Parquet local. Ce fichier est un artefact d’ingestion : il n’est pas la source du dashboard. "
        "En mode cloud, le même Parquet est envoyé vers deux objets du bucket. Le premier est daté, "
        "sous le préfixe bronze/telecom. Le second est la version latest, réécrite à chaque exécution. "
        "Enfin, les lignes sont chargées dans la table brute BigQuery telecom_indicators_raw."
    ))
    story.append(tbl(
        [
            ["Contrôle", "Résultat de l’exécution de référence"],
            ["Lignes brutes BigQuery", "6 000"],
            ["Pays distincts", "20"],
            ["Lignes RDC", "300"],
            ["Première date", "2000-01-01"],
            ["Dernière date", "2024-12-01"],
            ["Objet Bronze", "Parquet daté + latest sur GCS"],
        ],
        [6.5 * cm, 10.5 * cm],
    ))
    story.append(P("Tableau 9 — Contrôle de la couche Bronze / raw", "Cap"))

    # ----- 7 -----
    story.append(KeepTogether([
        P("7. Entrepôt BigQuery et optimisations", "H1"),
        P(
            "BigQuery est l’entrepôt. Le dataset raw reçoit la table chargée par l’ingestion. "
            "Le dataset analytics reçoit les objets créés par dbt. La séparation évite de mélanger "
            "le brut et les tables de consommation."
        ),
    ]))
    story.append(P("7.1 Partitionnement et clustering", "H2"))
    story.append(P(
        "Deux mécanismes d’optimisation sont en place, conformément au barème qui demande les deux."
    ))
    story.append(tbl(
        [
            ["Table", "Partition", "Clustering", "Pourquoi"],
            ["telecom_indicators_raw", "report_date, grain jour", "region, iso_code", "Filtrer la période et le pays dès le raw"],
            ["fact_telecom_monthly", "report_date, grain mois", "region, iso_code", "Servir les filtres du dashboard"],
        ],
        [4.3 * cm, 4.0 * cm, 3.5 * cm, 5.2 * cm],
    ))
    story.append(P("Tableau 10 — Optimisations BigQuery", "Cap"))
    story.append(P(
        "Le dashboard filtre par années, sous-régions et pays. La partition réduit le volume lu "
        "quand la période est restreinte. Le clustering regroupe les lignes d’une même région et "
        "d’un même pays, ce qui accélère les comparaisons RDC / pairs. Le grain mensuel de la "
        "table de faits correspond au grain de restitution."
    ))
    story.append(P("7.2 Schéma raw", "H2"))
    story.append(P(
        "La table brute contient l’identité du pays, la date, les trois indicateurs ICT, les champs "
        "marché réservés, les flags is_rdc et is_africa, ainsi que l’horodatage d’ingestion. "
        "Les types sont déclarés dès Terraform : texte, date, entiers, flottants, booléens et timestamp."
    ))

    # ----- 8 -----
    story.append(P("8. Modélisation dbt et qualité", "H1"))
    story.append(P(
        "dbt est le moteur de transformation. Le projet telecom_afrique lit le profil "
        "dbt/profiles.yml, qui se connecte à BigQuery avec le compte de service. Les modèles "
        "staging sont matérialisés en vues dans le schéma telecom_afrique_analytics_staging. "
        "Les marts sont des tables dans telecom_afrique_analytics_marts."
    ))
    story.append(P("8.1 Silver", "H2"))
    story.append(P(
        "stg_telecom_indicators lit la source raw, caste chaque colonne, reconstruit is_rdc à "
        "partir du code COD si besoin, et écarte les lignes sans pays ou sans date. C’est la "
        "couche de conformité : même grain que le brut, types fiables."
    ))
    story.append(P("8.2 Star schema Gold", "H2"))
    story.append(tbl(
        [
            ["Modèle", "Type", "Grain", "Contenu"],
            ["dim_country", "Dimension", "1 ligne / pays", "Région, population, derniers niveaux mobile et Internet"],
            ["dim_date", "Dimension", "1 ligne / date", "Année, mois, trimestre, année-mois"],
            ["fact_telecom_monthly", "Fait", "pays × mois", "Indicateurs + écart mobile − Internet"],
            ["mart_telecom_kpis", "Mart", "snapshot + année", "Dernier mois de chaque pays, et moyennes annuelles"],
        ],
        [4.0 * cm, 2.3 * cm, 3.2 * cm, 7.5 * cm],
    ))
    story.append(P("Tableau 11 — Modèles dbt", "Cap"))
    story.append(P(
        "Le star schema se lit ainsi : dim_date et dim_country encadrent fact_telecom_monthly. "
        "La clé du fait est un hash de iso_code et report_date. L’écart mobile_internet_gap est "
        "calculé dans le fait, pas dans le dashboard, afin que la règle métier reste dans la couche Gold."
    ))
    story.append(P(
        "mart_telecom_kpis empile deux grains. country_snapshot garde, pour chaque pays, la ligne "
        "du mois le plus récent, ici décembre 2024. yearly_trend calcule les moyennes annuelles. "
        "Le mart contient 520 lignes : 20 snapshots et 500 tendances annuelles."
    ))
    story.append(P("8.3 Tests", "H2"))
    story.append(P(
        "Les tests déclarés couvrent l’unicité et la non-nullité des clés, la non-nullité des "
        "pays, dates et régions, ainsi que les relations du fait vers dim_country et dim_date. "
        "Le test singulier assert_rdc_present échoue si la RDC est absente de dim_country. "
        "Lors de l’exécution Kestra de référence, dbt run puis dbt test se sont terminés avec succès."
    ))
    story.append(KeepTogether([
        tbl(
            [
                ["Objet Gold", "Lignes", "Dont RDC"],
                ["stg_telecom_indicators", "6 000", "300"],
                ["dim_country", "20", "1"],
                ["fact_telecom_monthly", "6 000", "300"],
                ["mart_telecom_kpis", "520", "26"],
            ],
            [7.0 * cm, 5.0 * cm, 5.0 * cm],
        ),
        P("Tableau 12 — Volumes Gold contrôlés dans BigQuery", "Cap"),
    ]))

    # ----- 9 -----
    story.append(P("9. Dashboard Streamlit", "H1"))
    story.append(P(
        "Le dashboard dashboard/app.py est la couche BI. Il ne lit plus de CSV ni de Parquet local. "
        "Il interroge BigQuery : la table de faits pour les séries, et le mart pour le snapshot pays. "
        "En local, l’accès passe par le compte de service. Sur Streamlit Community Cloud, le même "
        "accès passe par les secrets de l’application, jamais commités."
    ))
    story.append(P(
        "L’URL publique est https://bigdatatelecom.streamlit.app/. La source affichée dans le "
        "bandeau latéral est « BigQuery Gold · fact_telecom_monthly + mart_telecom_kpis »."
    ))
    story.append(P("9.1 Filtres et lectures", "H2"))
    story.append(bullets([
        "Filtres : sous-région, pays, période en années.",
        "Pays proposés par défaut : RDC, Rwanda, Kenya, Nigeria, Afrique du Sud, Sénégal.",
        "Cartes KPI : nombre de pays suivis, mobile, Internet, broadband, écart digital, niveau RDC.",
        "Onglet Temporalité : aires et courbes d’évolution mobile et Internet, plus une heatmap annuelle.",
        "Onglet Comparaisons : barres catégorielles, scatter Internet / mobile, classement de l’écart digital.",
        "Onglet RDC Radar : profil normalisé de la RDC face aux pairs.",
        "Onglet Snapshot : tableau du dernier point par pays.",
    ]))
    story.append(P(
        "Le barème demande au moins deux visualisations, une temporelle et une catégorielle. "
        "Le dashboard en fournit davantage, tout en gardant ces deux familles. Les membres du "
        "groupe sont affichés dans le bandeau latéral."
    ))

    # ----- 10 -----
    story.append(P("10. Résultats observés", "H1"))
    story.append(P(
        "Les chiffres ci-dessous viennent de la couche Gold interrogée le 21 décembre 2026. "
        "Ils décrivent le snapshot de décembre 2024, sauf mention contraire. Une valeur n.d. "
        "signifie que la Banque mondiale ne publie pas l’indicateur pour ce pays à cette date."
    ))
    story.append(P("10.1 Vue d’ensemble 2024", "H2"))
    story.append(tbl(
        [
            ["Périmètre", "Mobile / 100", "Internet %", "Broadband / 100", "Écart"],
            ["Moyenne des 20 pays", "106,97", "48,33", "3,62", "58,55"],
            ["RDC", "58,53", "19,67", "0,03", "38,86"],
            ["Afrique centrale", "88,87", "36,22", "0,31", "52,65"],
            ["Afrique du Nord", "120,81", "79,94", "11,85", "40,88"],
            ["Afrique de l’Ouest", "123,05", "54,27", "1,60", "68,78"],
            ["Afrique de l’Est", "100,32", "24,26", "1,02", "76,06"],
            ["Afrique australe", "101,81", "46,53", "1,66", "52,99"],
        ],
        [4.4 * cm, 3.1 * cm, 3.0 * cm, 3.6 * cm, 2.9 * cm],
    ))
    story.append(P(
        "Tableau 13 — Snapshot décembre 2024. Les moyennes régionales portent sur quatre pays. "
        "La moyenne Internet exclut les valeurs manquantes.",
        "Cap",
    ))
    story.append(P(
        "En 2024, la RDC reste nettement sous la moyenne du panel : 58,5 abonnements mobiles "
        "pour 100 habitants contre 107,0, et 19,7 % d’usagers Internet contre 48,3 %. "
        "Le broadband fixe y est quasi absent, à 0,03 pour 100 habitants, alors que l’Afrique "
        "du Nord dépasse 11. L’écart mobile − Internet de la RDC, 38,9 points, est inférieur "
        "à la moyenne du panel, 58,6, parce que le mobile congolais est lui-même encore bas. "
        "Le retard principal est donc un retard de niveau, pas seulement un écart entre deux usages."
    ))

    story.append(KeepTogether([
        P("10.2 Trajectoire de la RDC", "H2"),
        tbl(
        [
            ["Année", "Mobile / 100", "Internet %", "Broadband / 100", "Écart"],
            ["2000", "0,03", "0,01", "n.d.", "0,02"],
            ["2005", "4,67", "0,24", "n.d.", "4,43"],
            ["2010", "17,24", "0,72", "0,00", "16,52"],
            ["2015", "46,59", "3,80", "0,00", "42,79"],
            ["2016", "34,41", "10,10", "0,00", "24,31"],
            ["2018", "40,50", "11,70", "0,01", "28,80"],
            ["2020", "42,50", "14,51", "0,03", "27,99"],
            ["2022", "48,68", "18,00", "0,03", "30,68"],
            ["2023", "53,19", "18,97", "0,02", "34,22"],
            ["2024", "58,53", "19,67", "0,03", "38,86"],
        ],
        [3.2 * cm, 3.5 * cm, 3.3 * cm, 3.8 * cm, 3.2 * cm],
        emphasize_last=True,
        ),
        P("Tableau 14 — Moyennes annuelles de la RDC, couche Gold", "Cap"),
    ]))
    story.append(P(
        "La trajectoire congolaise a trois temps. De 2000 à 2014, le mobile progresse fortement, "
        "jusqu’à 47,3, tandis qu’Internet reste sous 3 %. En 2016, la série mobile recule à 34,4 "
        "alors qu’Internet passe à 10,1 : l’écart se réduit, non parce que le mobile accélère, "
        "mais parce que les deux séries se rapprochent. De 2018 à 2024, le mobile remonte à 58,5 "
        "et Internet à 19,7. L’écart se rouvre, de 28,8 à 38,9, car le mobile croît plus vite "
        "que l’usage Internet."
    ))
    story.append(P(
        "Sur le panel entier, la moyenne mobile passe de 2,1 en 2000 à 107,0 en 2024, et la "
        "moyenne Internet de 0,6 % à 48,3 %. La RDC a donc progressé, mais moins vite que "
        "l’ensemble des pays suivis, surtout sur Internet."
    ))

    story.append(P("10.3 Comparaison des pays en 2024", "H2"))
    story.append(HBarChart(
        [
            ("Côte d’Ivoire", 183.88, False),
            ("Afrique du Sud", 179.34, False),
            ("Maroc", 153.06, False),
            ("Kenya", 126.48, False),
            ("Sénégal", 123.89, False),
            ("Nigeria", 70.76, False),
            ("RDC", 58.53, True),
            ("Mozambique", 49.50, False),
        ],
        PAGE_W,
        "Abonnements mobiles pour 100 habitants — décembre 2024",
        200,
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(HBarChart(
        [
            ("Maroc", 91.18, False),
            ("Afrique du Sud", 78.36, False),
            ("Sénégal", 62.26, False),
            ("Nigeria", 41.21, False),
            ("Kenya", 34.98, False),
            ("Rwanda", 31.70, False),
            ("RDC", 19.67, True),
            ("Ouganda", 8.95, False),
        ],
        PAGE_W,
        "Utilisateurs Internet (%) — décembre 2024",
        100,
        color=colors.Color(0.16, 0.55, 0.78),
    ))
    story.append(P("Figures 1 et 2 — Position de la RDC sur le mobile et sur Internet", "Cap"))

    story.append(tbl(
        [
            ["Pays", "Région", "Mobile", "Internet", "Broadband", "Écart"],
            ["Côte d’Ivoire", "Ouest", "183,88", "41,43", "1,61", "142,44"],
            ["Afrique du Sud", "Australe", "179,34", "78,36", "5,35", "100,98"],
            ["Tanzanie", "Est", "126,56", "31,16", "0,25", "95,40"],
            ["Kenya", "Est", "126,48", "34,98", "3,01", "91,50"],
            ["Ouganda", "Est", "83,17", "8,95", "0,21", "74,22"],
            ["Cameroun", "Centrale", "108,21", "46,26", "n.d.", "61,95"],
            ["Maroc", "Nord", "153,06", "91,18", "7,42", "61,88"],
            ["Sénégal", "Ouest", "123,89", "62,26", "4,04", "61,64"],
            ["Rwanda", "Centrale", "93,20", "31,70", "0,60", "61,50"],
            ["Congo", "Centrale", "95,53", "47,25", "n.d.", "48,28"],
            ["Éthiopie", "Est", "65,08", "21,94", "0,59", "43,14"],
            ["Ghana", "Ouest", "113,65", "72,18", "0,66", "41,47"],
            ["Tunisie", "Nord", "117,61", "76,50", "14,98", "41,11"],
            ["RDC", "Centrale", "58,53", "19,67", "0,03", "38,86"],
            ["Algérie", "Nord", "115,46", "77,42", "13,32", "38,04"],
            ["Nigeria", "Ouest", "70,76", "41,21", "0,08", "29,55"],
            ["Angola", "Australe", "69,70", "40,70", "0,36", "29,00"],
            ["Mozambique", "Australe", "49,50", "20,53", "0,14", "28,98"],
            ["Égypte", "Nord", "97,13", "74,65", "11,69", "22,48"],
            ["Zambie", "Australe", "108,70", "n.d.", "0,79", "n.d."],
        ],
        [3.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.7 * cm, 2.3 * cm],
    ))
    story.append(P(
        "Tableau 15 — Snapshot décembre 2024, classé par écart mobile − Internet. "
        "La Tanzanie a un broadband de 0,25. Les taux mobiles supérieurs à 100 indiquent "
        "plusieurs abonnements par habitant, ce qui est courant dans ces séries.",
        "Cap",
    ))

    # ----- 11 -----
    story.append(P("11. Lecture décisionnelle pour la RDC", "H1"))
    story.append(P(
        "Trois enseignements ressortent des tables Gold, et peuvent être montrés directement "
        "dans le dashboard."
    ))
    story.append(P("11.1 Un retard de niveau", "H2"))
    story.append(P(
        "La RDC n’est pas seulement en écart avec elle-même. En 2024, son taux Internet, 19,7 %, "
        "est proche de celui du Mozambique, 20,5 %, et loin du Rwanda, 31,7 %, du Kenya, 35,0 %, "
        "ou du Sénégal, 62,3 %. Sur le mobile, elle reste sous le Nigeria, 70,8, et sous ses "
        "voisins d’Afrique centrale : Rwanda 93,2, Congo 95,5, Cameroun 108,2."
    ))
    story.append(P("11.2 Un usage Internet qui ne suit pas le mobile", "H2"))
    story.append(P(
        "Depuis 2018, chaque hausse du mobile congolais s’accompagne d’une hausse plus lente "
        "d’Internet. L’écart passe de 28,8 à 38,9. Cela signifie qu’une partie de la diffusion "
        "des cartes SIM ne se traduit pas encore par un usage Internet comparable. Pour un "
        "décideur, la priorité n’est pas uniquement d’ajouter des abonnements, mais de convertir "
        "la couverture mobile en accès data abordable et effectivement utilisé."
    ))
    story.append(P("11.3 Un haut débit fixe encore marginal", "H2"))
    story.append(P(
        "Le broadband fixe congolais est à 0,03 pour 100 habitants en 2024. Dans le même panel, "
        "la Tunisie est à 14,98, l’Algérie à 13,32 et l’Égypte à 11,69. Le fixe ne constitue "
        "donc pas, à ce stade, le levier principal d’accès. La comparaison utile pour la RDC "
        "est celle du mobile et de l’Internet, le fixe servant surtout de contraste avec "
        "l’Afrique du Nord."
    ))
    story.append(note(
        "<b>Message pour la soutenance.</b> La plateforme montre que la RDC a gagné en pénétration "
        "mobile depuis 2000, mais qu’elle reste sous ses pairs en 2024, avec un Internet encore "
        "faible et un broadband fixe quasi nul. L’écart mobile − Internet s’est rouvert depuis 2018. "
        "La décision suggérée est de prioriser la conversion de la couverture mobile en usage data, "
        "plutôt que le seul volume d’abonnements."
    ))

    # ----- 12 -----
    story.append(P("12. Limites, reproductibilité et barème", "H1"))
    story.append(P("12.1 Limites", "H2"))
    story.append(bullets([
        "Les séries Banque mondiale sont annuelles. Le grain mensuel répète la valeur de l’année ; il ne mesure pas une saisonnalité.",
        "Certaines valeurs manquent : 12 lignes sans mobile, 108 sans Internet, 1 284 sans broadband. En 2024, l’Internet de la Zambie et le broadband du Cameroun et du Congo sont absents.",
        "L’ARPU n’est pas observé dans l’exécution Banque mondiale. Le KPI marché est donc porté par le broadband fixe.",
        "Un taux mobile supérieur à 100 ne signifie pas que toute la population est couverte : il compte des abonnements, parfois multiples.",
        "Le trigger quotidien Kestra est prêt, mais désactivé. L’actualisation dépend d’un lancement manuel.",
        "La capsule vidéo demandée pour la soutenance reste à enregistrer ; seul le plan de tournage est rédigé.",
    ]))
    story.append(P("12.2 Reproductibilité et sécurité", "H2"))
    story.append(P(
        "Le dépôt GitHub public est https://github.com/JellyMnavita/big_data_telecom. Il contient "
        "le code Terraform, le flow Kestra, l’ingestion, dbt, le dashboard, le README, le runbook "
        "et la CI GitHub Actions. La CI vérifie l’arborescence, l’absence de clé privée commitée, "
        "et la syntaxe Python. Le Makefile raccourcit les commandes d’exploitation."
    ))
    story.append(P(
        "Les secrets restent hors dépôt : .env, credentials/gcp-sa.json et les secrets Streamlit. "
        "Le dashboard en ligne ne fonctionne que si ces secrets BigQuery sont enregistrés dans "
        "Streamlit Community Cloud. C’est ce qui permet à l’application publique de lire la couche Gold."
    ))
    story.append(P("12.3 Couverture du barème", "H2"))
    story.append(tbl(
        [
            ["Critère", "Pts", "Preuve dans le projet"],
            ["Problématique et dataset", "2", "Télécom, Afrique, RDC, Banque mondiale, hors NYC Taxi"],
            ["Cloud et IaC", "3", "Terraform : bucket GCS, datasets et table BigQuery appliqués"],
            ["Ingestion et orchestration", "4", "Python + DAG Kestra, exécution réussie sur le VPS"],
            ["Entrepôt et optimisation", "3", "Partition report_date et clustering region, iso_code"],
            ["dbt et qualité", "3", "Star schema, mart KPI, tests unique / not_null / relationships / RDC"],
            ["Dashboard BI", "2", "Streamlit : vue temporelle et vues catégorielles, source Gold"],
            ["Reproductibilité", "3", "README, runbook, CI, dépôt public"],
            ["Bonus", "+2", "Makefile et GitHub Actions"],
        ],
        [4.6 * cm, 1.4 * cm, 11.0 * cm],
    ))
    story.append(P("Tableau 16 — Correspondance avec le barème", "Cap"))

    story.append(P("12.4 Chaîne de démarrage", "H2"))
    story.append(P(
        "Pour reproduire la plateforme : cloner le dépôt, renseigner .env et le compte de service, "
        "appliquer Terraform, démarrer Kestra, lancer le flow ou python -m orchestration.ingest_telecom, "
        "exécuter dbt run puis dbt test, enfin ouvrir le dashboard. Le détail opératoire est dans "
        "docs/RUNBOOK-UBUNTU.pdf."
    ))

    # ----- Annexe -----
    story.append(P("Annexe. Trame conseillée pour le diaporama", "H1"))
    story.append(P(
        "Cette trame sert uniquement de guide si le rapport est utilisé pour produire le PPTX. "
        "Elle suit l’ordre de démonstration le plus clair pour une soutenance."
    ))
    story.append(tbl(
        [
            ["Slide", "Titre", "Message à retenir"],
            ["1", "Titre et groupe", "Télécom Afrique, UPC 2026, trois membres"],
            ["2", "Problématique", "Industrialiser les KPI télécom pour décider en RDC"],
            ["3", "Dataset", "Banque mondiale, 20 pays, 2000-2024, hors NYC Taxi"],
            ["4", "Architecture", "Terraform → Kestra → GCS → BigQuery → dbt → Streamlit"],
            ["5", "Terraform", "Bucket, datasets, table raw partitionnée et clusterisée"],
            ["6", "Ingestion", "API, Parquet Bronze, 6 000 lignes, chargement idempotent"],
            ["7", "dbt", "Star schema, écart digital, tests de qualité"],
            ["8", "Dashboard", "Filtres, temporalité, comparaisons, radar RDC"],
            ["9", "Résultat RDC", "2024 : mobile 58,5 ; Internet 19,7 % ; broadband 0,03"],
            ["10", "Comparaison", "RDC sous la moyenne du panel et sous ses voisins"],
            ["11", "Décision", "Convertir la couverture mobile en usage Internet"],
            ["12", "Limites et bilan", "Séries annuelles, ARPU absent, barème couvert"],
        ],
        [1.6 * cm, 4.0 * cm, 11.4 * cm],
    ))
    story.append(P("Tableau 17 — Proposition de déroulé PPTX", "Cap"))
    story.append(Spacer(1, 4 * mm))
    story.append(HRFlowable(width="100%", thickness=1.4, color=TEAL, spaceAfter=6))
    story.append(P(
        "<b>Télécom Afrique</b> — Groupe TÉLÉCOM · Capstone Big Data UPC FASI 2026. "
        "Les résultats chiffrés de ce rapport proviennent des tables Gold BigQuery "
        "fact_telecom_monthly et mart_telecom_kpis.",
        "BodyL",
    ))

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title="Télécom Afrique — Rapport technique complet",
        author="Groupe TELECOM UPC",
        subject="Capstone Big Data 2026 — technologies, infrastructure et résultats",
    )
    doc.build(story, onFirstPage=cover, onLaterPages=later)
    print(f"PDF: {OUT}")


if __name__ == "__main__":
    build()
