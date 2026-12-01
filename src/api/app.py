import base64
import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ASSETS = Path(__file__).resolve().parent / "assets"
MODEL_PATH = ROOT / "models" / "modele_prix.joblib"
DATA_PATH = ROOT / "data" / "annonces_propres.csv"

# ---------- Configuration de la page ----------
st.set_page_config(
    page_title="Logement Étudiant — UDO Douala",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Thème & CSS responsive ----------
st.markdown(
    """
<style>
    :root {
        --primary: #0b2d5c;
        --primary-mid: #144a8a;
        --accent: #0f766e;
        --accent-soft: #ecfdf5;
        --warn-soft: #fef2f2;
        --warn-text: #b91c1c;
        --surface: #ffffff;
        --surface-alt: #f8fafc;
        --border: #e2e8f0;
        --text: #0f172a;
        --muted: #475569;
        --radius-lg: 16px;
        --radius-md: 12px;
        --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
        --shadow-md: 0 10px 25px -5px rgba(11, 45, 92, 0.14), 0 4px 10px -2px rgba(11, 45, 92, 0.06);
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1200px;
    }

    /* En-tête institutionnel */
    .udo-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.25rem;
        padding: 1.35rem 1.75rem;
        margin-bottom: 1.5rem;
        background: linear-gradient(125deg, #082042 0%, #0b2d5c 52%, #15569c 100%);
        border-radius: var(--radius-lg);
        color: #ffffff;
        box-shadow: var(--shadow-md);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .udo-logo-box {
        display: flex;
        align-items: center;
        justify-content: center;
        background: #ffffff;
        border-radius: 12px;
        padding: 6px 10px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        flex-shrink: 0;
    }
    .udo-header img {
        height: 52px;
        width: auto;
        max-width: 110px;
        object-fit: contain;
        display: block;
    }
    .udo-header .titles {
        flex: 1;
        text-align: center;
        min-width: 0;
    }
    .udo-badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        background: rgba(255, 255, 255, 0.14);
        color: #e0f2fe;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    .udo-header h1 {
        margin: 0;
        font-size: clamp(1.25rem, 2.4vw, 1.85rem);
        font-weight: 800;
        letter-spacing: -0.015em;
        line-height: 1.2;
        color: #ffffff;
    }
    .udo-header p {
        margin: 0.35rem 0 0;
        font-size: clamp(0.82rem, 1.3vw, 0.95rem);
        color: #dbeafe;
        font-weight: 400;
    }

    /* Carte de résultat principal */
    .result-box {
        background: linear-gradient(145deg, #ffffff 0%, #f0f9ff 65%, #ecfdf5 100%);
        border: 1px solid #bae6fd;
        border-top: 4px solid var(--accent);
        border-radius: var(--radius-lg);
        padding: 1.75rem 1.5rem;
        text-align: center;
        margin-top: 1.25rem;
        box-shadow: var(--shadow-md);
    }
    .result-label {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--muted);
        font-weight: 700;
    }
    .result-price {
        font-size: clamp(1.85rem, 4vw, 2.65rem);
        font-weight: 800;
        color: var(--primary);
        line-height: 1.15;
        margin: 0.35rem 0 0.2rem;
    }
    .result-meta {
        color: var(--text);
        font-size: 0.96rem;
        line-height: 1.6;
    }
    .result-divider {
        border: 0;
        border-top: 1px solid #cbd5e1;
        margin: 0.9rem auto;
        max-width: 520px;
    }
    .walk-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        font-size: 0.88rem;
        font-weight: 700;
        margin-top: 0.4rem;
    }
    .walk-ok {
        background: var(--accent-soft);
        color: var(--accent);
        border: 1px solid #a7f3d0;
    }
    .walk-ko {
        background: var(--warn-soft);
        color: var(--warn-text);
        border: 1px solid #fecaca;
    }

    /* Cartes d'options (onglet budget) */
    .opt-card {
        border: 1px solid var(--border);
        border-left: 4px solid var(--primary-mid);
        border-radius: var(--radius-md);
        padding: 1rem 1.25rem;
        margin-bottom: 0.8rem;
        background: var(--surface);
        box-shadow: var(--shadow-sm);
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem 1.25rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .opt-card:hover {
        transform: translateY(-1px);
        box-shadow: var(--shadow-md);
    }
    .opt-main {
        flex: 2 1 240px;
    }
    .opt-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: var(--text);
        margin-bottom: 0.3rem;
    }
    .opt-sub {
        font-size: 0.85rem;
        color: var(--muted);
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        flex-wrap: wrap;
    }
    .opt-metrics {
        display: flex;
        align-items: baseline;
        gap: 1.25rem;
        flex-wrap: wrap;
    }
    .opt-price {
        font-weight: 800;
        color: var(--primary);
        font-size: 1.15rem;
        white-space: nowrap;
    }
    .opt-price span {
        font-weight: 500;
        font-size: 0.82rem;
        color: var(--muted);
    }
    .opt-reste {
        font-size: 0.86rem;
        color: var(--muted);
        background: var(--surface-alt);
        padding: 0.3rem 0.65rem;
        border-radius: 8px;
        border: 1px solid var(--border);
        white-space: nowrap;
    }
    .opt-reste b {
        color: var(--text);
    }

    .badge {
        display: inline-block;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
    }
    .badge-ok {
        background: var(--accent-soft);
        color: var(--accent);
    }
    .badge-ko {
        background: var(--warn-soft);
        color: var(--warn-text);
    }

    .sidebar-info {
        font-size: 0.86rem;
        color: var(--muted);
        line-height: 1.55;
    }

    /* Boutons primaires plus nets */
    div.stButton > button[kind="primary"] {
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.1rem;
    }

    footer { visibility: hidden; }

    /* Tablette & mobile */
    @media (max-width: 820px) {
        .block-container {
            padding-top: 1rem;
            padding-left: 0.85rem;
            padding-right: 0.85rem;
        }
        .udo-header {
            flex-direction: column;
            text-align: center;
            padding: 1.1rem 1rem;
            gap: 0.8rem;
        }
        .udo-header .titles {
            order: -1;
        }
        .udo-header img {
            height: 40px;
        }
    }

    @media (max-width: 600px) {
        .result-box {
            padding: 1.25rem 1rem;
        }
        .opt-card {
            flex-direction: column;
            align-items: flex-start;
            padding: 0.9rem 1rem;
        }
        .opt-metrics {
            width: 100%;
            justify-content: space-between;
            padding-top: 0.5rem;
            border-top: 1px dashed var(--border);
        }
    }
</style>
""",
    unsafe_allow_html=True,
)


# ---------- En-tête avec logos ----------
def _logo_box_html(path: Path | None, alt: str) -> str:
    if not path or not path.exists():
        return ""
    b64 = base64.b64encode(path.read_bytes()).decode()
    ext = path.suffix.lstrip(".").lower()
    mime = "svg+xml" if ext == "svg" else ("jpeg" if ext in ("jpg", "jpeg") else ext)
    return (
        f'<div class="udo-logo-box">'
        f'<img src="data:image/{mime};base64,{b64}" alt="{alt}">'
        f"</div>"
    )


logo_udo = next(ASSETS.glob("udo_logo.*"), None) if ASSETS.exists() else None
logo_projet = next(ASSETS.glob("logo-fs.*"), None) if ASSETS.exists() else None

st.markdown(
    f"""
<div class="udo-header">
  {_logo_box_html(logo_udo, "Logo Université de Douala")}
  <div class="titles">
    <div class="udo-badge">Observatoire Locatif Étudiant · Douala</div>
    <h1>Prédiction du marché locatif étudiant</h1>
    <p>Université de Douala — Campus PK 17 · Ndogbong · Rue Ange Raphaël</p>
  </div>
  {_logo_box_html(logo_projet, "Logo Projet")}
</div>
""",
    unsafe_allow_html=True,
)

# ---------- Chargement modèle + données ----------
if not MODEL_PATH.exists():
    st.error("Modèle introuvable. Lancez d'abord : `python src/models/train.py`")
    st.stop()


@st.cache_data(ttl=300)
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data(ttl=300)
def load_categories():
    df = pd.read_csv(DATA_PATH)
    quartiers_list = sorted(df["quartier"].dropna().astype(str).unique())
    types_list = sorted(df["type_bien"].dropna().astype(str).unique())
    return quartiers_list, types_list


try:
    from src.auto_update import sync_et_reentraîner

    SYNC_RESULT = sync_et_reentraîner()
except Exception as _e:
    SYNC_RESULT = {"message": f"Synchro indisponible : {_e}"}

model = load_model()
quartiers, types = load_categories()

QUARTIER_DISTANCE = {
    "limicoff": 500,
    "pk 17": 800,
    "pk17": 800,
    "bonamoussadi": 1000,
    "ange raphael": 1000,
    "ange-raphael": 1000,
    "akwa nord": 2000,
    "akwa": 3000,
    "deido": 4000,
    "cite des palmiers": 2500,
    "ndokoti": 3000,
    "ndogbong": 5000,
    "bali": 6000,
    "bonapriso": 7000,
    "bonanjo": 8000,
    "makepe": 12000,
    "bonaberi": 14000,
    "ndobo": 9000,
    "bonassama": 15000,
    "kotto": 11000,
    "logbessou": 16000,
    "japoma": 19000,
    "yassa": 25000,
    "bassa": 10000,
    "logpom": 20000,
    "lendi": 6000,
    "basson": 1500,
    "basson, rue des princesses": 1500,
    "rue des princesses": 1500,
}
VITESSE_MARCHE_M_MIN = 83


@st.cache_data(ttl=300)
def load_data_stats():
    df = pd.read_csv(DATA_PATH)
    stats = {
        "nb_equipements": int(df["nb_equipements"].median())
        if "nb_equipements" in df
        else 2
    }
    if "distance_u_m" in df.columns and "quartier" in df.columns:
        stats["dist_quartier"] = (
            df.dropna(subset=["distance_u_m"])
            .groupby("quartier")["distance_u_m"]
            .median()
            .to_dict()
        )
    stats["prix_median"] = (
        df.groupby(["quartier", "type_bien"])["prix_fcfa"].median().to_dict()
    )
    return stats


_STATS = load_data_stats()
nb_equipements_median = _STATS["nb_equipements"]
DIST_QUARTIER_DATA = _STATS.get("dist_quartier", {})
PRIX_MEDIAN_DATA = _STATS.get("prix_median", {})


def prix_estime(quartier_nom, type_bien_nom, X_modele):
    cle = (str(quartier_nom).lower().strip(), str(type_bien_nom).lower().strip())
    if cle in PRIX_MEDIAN_DATA:
        return float(PRIX_MEDIAN_DATA[cle])
    return float(model.predict(pd.DataFrame([X_modele]))[0])


def distance_quartier(q):
    q_low = str(q).lower().strip()
    if q_low in DIST_QUARTIER_DATA:
        return float(DIST_QUARTIER_DATA[q_low])
    return QUARTIER_DISTANCE.get(q_low)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### 🔄 Données & Synchro")
    st.caption(SYNC_RESULT.get("message", ""))
    if st.button("Actualiser les données", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown("### ℹ️ À propos du projet")
    st.markdown(
        "<div class='sidebar-info'>"
        "<p>Outil d'aide à l'estimation du loyer étudiant autour de "
        "l'Université de Douala.</p>"
        "<p><b>Modèle :</b> RandomForest (scikit-learn)<br>"
        "<b>Unité :</b> Loyer mensuel (FCFA)<br>"
        "<b>Critère marche :</b> ≤ 20 min du campus</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("### 📊 Repères marché étudiant")
    st.caption("Chambre : 15 000 – 25 000 FCFA / mois")
    st.caption("Studio : 30 000 – 80 000 FCFA / mois")

# ---------- Onglets principaux ----------
onglet_prix, onglet_budget = st.tabs(
    [
        "💰 Estimer un loyer",
        "🎯 Rechercher selon mon budget",
    ]
)

with onglet_prix:
    st.markdown("#### Caractéristiques du logement")

    col1, col2 = st.columns(2, gap="large")
    with col1:
        with st.container(border=True):
            st.markdown("**Localisation & configuration**")
            quartier = st.selectbox("Quartier", quartiers, index=0)
            type_logement = st.selectbox("Type de logement", types)
            nb_pieces = st.slider("Nombre de pièces", 1, 5, 1)
            nb_sdb = st.slider("Nombre de salles de bain", 1, 4, 1)

    with col2:
        with st.container(border=True):
            st.markdown("**Équipements & confort**")
            meuble = st.checkbox("Logement meublé", value=False)
            groupe_electrogene = st.checkbox("Groupe électrogène", value=True)
            climatisation = st.checkbox("Climatisation", value=False)
            internet = st.checkbox("Internet / Wi-Fi", value=False)
            parking = st.checkbox("Parking", value=False)
            gardiennage = st.checkbox("Gardiennage", value=False)

    nb_equipements = sum(
        [groupe_electrogene, climatisation, internet, parking, gardiennage]
    )
    distance_u = distance_quartier(quartier) or 10000
    temps_marche = distance_u / VITESSE_MARCHE_M_MIN

    st.write("")
    if st.button("Calculer l'estimation du loyer", type="primary", use_container_width=True):
        X = pd.DataFrame(
            [
                {
                    "nb_pieces": nb_pieces,
                    "nb_sdb": nb_sdb,
                    "distance_u_m": distance_u,
                    "temps_marche_min": temps_marche,
                    "nb_equipements": nb_equipements,
                    "type_bien": type_logement,
                    "quartier": quartier,
                }
            ]
        )
        prix_pred = model.predict(X)[0]
        marcheable = temps_marche <= 20
        equip_label = f"{nb_equipements} équipement(s)" + (
            " · Meublé" if meuble else ""
        )

        st.markdown(
            f"""
            <div class="result-box">
                <div class="result-label">Loyer mensuel estimé</div>
                <div class="result-price">{prix_pred:,.0f} FCFA</div>
                <hr class="result-divider">
                <div class="result-meta">
                    <strong>{str(quartier).title()}</strong> · {type_logement} ·
                    {nb_pieces} pièce(s), {nb_sdb} SDB · {equip_label}<br>
                    Distance campus UDO : <strong>{distance_u/1000:.2f} km</strong>
                    (~<strong>{temps_marche:.0f} min</strong> à pied)
                </div>
                <div class="walk-pill {'walk-ok' if marcheable else 'walk-ko'}">
                    {'Accessible à pied du campus' if marcheable else 'Trajet motorisé conseillé (> 20 min à pied)'}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "Estimation indicative basée sur les données collectées et le modèle "
            "statistique ; l'état du bien, les charges et la négociation peuvent faire varier le loyer."
        )

with onglet_budget:
    st.markdown("#### Trouver des options selon votre budget mensuel")
    st.caption(
        "Les propositions sont filtrées selon votre budget et triées en priorité "
        "par accessibilité à pied (≤ 20 min du campus), puis par durée de marche et loyer."
    )

    with st.container(border=True):
        col_b1, col_b2 = st.columns([1.2, 1], gap="large")
        with col_b1:
            budget = st.slider(
                "Budget mensuel maximum (FCFA)",
                min_value=10_000,
                max_value=150_000,
                value=25_000,
                step=5_000,
            )
        with col_b2:
            filtre_type = st.multiselect(
                "Types de logement (vide = tous)",
                types,
                default=[],
            )

    if st.button("Afficher les options compatibles", type="primary"):
        types_cibles = filtre_type if filtre_type else types
        combos = []
        for q in quartiers:
            dist = distance_quartier(q)
            if dist is None:
                continue
            for t in types_cibles:
                combos.append(
                    {
                        "quartier": q,
                        "type_bien": t,
                        "nb_pieces": 1,
                        "nb_sdb": 1,
                        "distance_u_m": dist,
                        "temps_marche_min": dist / VITESSE_MARCHE_M_MIN,
                        "nb_equipements": nb_equipements_median,
                    }
                )

        if not combos:
            st.warning("Aucune combinaison quartier / type disponible.")
        else:
            resultats = pd.DataFrame(combos)
            resultats["prix_estime"] = [
                prix_estime(r["quartier"], r["type_bien"], r)
                for _, r in resultats.iterrows()
            ]
            resultats = resultats[resultats["prix_estime"] <= budget]
            resultats["marchable"] = resultats["temps_marche_min"] <= 20
            resultats = resultats.sort_values(
                ["marchable", "temps_marche_min", "prix_estime"],
                ascending=[False, True, True],
            ).head(9)

            if resultats.empty:
                st.warning(
                    f"Aucune option trouvée pour un budget de **{budget:,.0f} FCFA**. "
                    "Essayez d'augmenter légèrement le budget, d'élargir les types "
                    "ou de cibler les zones proches (Limicoff, PK 17, Ange Raphaël, Bonamoussadi)."
                )
            else:
                st.success(
                    f"**{len(resultats)} option(s)** trouvée(s) dans votre budget "
                    f"de **{budget:,.0f} FCFA / mois** :"
                )
                for _, r in resultats.iterrows():
                    badge_cls = "badge-ok" if r["marchable"] else "badge-ko"
                    badge_txt = "À pied (≤ 20 min)" if r["marchable"] else "Transport"
                    reste = budget - r["prix_estime"]
                    st.markdown(
                        f"""
                        <div class="opt-card">
                            <div class="opt-main">
                                <div class="opt-title">{str(r['quartier']).title()} — {r['type_bien']}</div>
                                <div class="opt-sub">
                                    <span class="badge {badge_cls}">{badge_txt}</span>
                                    <span>{r['temps_marche_min']:.0f} min ({r['distance_u_m']/1000:.2f} km)</span>
                                </div>
                            </div>
                            <div class="opt-metrics">
                                <div class="opt-price">{r['prix_estime']:,.0f} FCFA <span>/ mois</span></div>
                                <div class="opt-reste">Reste : <b>{reste:,.0f} FCFA</b></div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

st.divider()
st.caption(
    "Projet académique — Analyse et prédiction du marché locatif étudiant, Université de Douala"
)