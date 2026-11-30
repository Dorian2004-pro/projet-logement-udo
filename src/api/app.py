"""
Chapitre 5 : Dashboard de prédiction du marché locatif étudiant — UDO Douala.

Design : en-tête institutionnel (logos UDO + groupe), formulaire de prédiction,
résultat avec fourchette et accessibilité à pied.

Lancement : streamlit run src/api/app.py

Pour ajouter les logos : déposer les fichiers dans src/api/assets/
  - udo_logo.png  (ou .svg/.jpg) : logo de l'Université de Douala
  - projet_logo.png (optionnel) : logo du groupe / de votre école
"""

import sys
import pandas as pd
import joblib
import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ASSETS = Path(__file__).resolve().parent / "assets"
MODEL_PATH = ROOT / "models" / "modele_prix.joblib"
DATA_PATH = ROOT / "data" / "annonces_propres.csv"

# ---------- Page config ----------
st.set_page_config(
    page_title="Logement Étudiant — UDO Douala",
    page_icon="🏠",
    layout="wide",
)

# ---------- CSS personnalisé (responsive) ----------
components.html("""
<style>
    :root { --bleu:#0d3b7a; --bleu2:#1565c0; --vert:#198754; }

    .udo-header {
        display:flex; align-items:center; justify-content:space-between;
        gap:1rem; padding:1.2rem 1.4rem; margin-bottom:1.2rem;
        background:linear-gradient(120deg,#0d3b7a 0%,#1565c0 60%,#1e88e5 100%);
        border-radius:14px; color:#fff;
        box-shadow:0 4px 14px rgba(13,59,122,.25);
    }
    .udo-header img { height:64px; width:auto; object-fit:contain;
                      background:#fff; border-radius:10px; padding:4px; }
    .udo-header .titles { flex:1; text-align:center; }
    .udo-header h1 { margin:0; font-size:1.45rem; font-weight:800; letter-spacing:.3px; }
    .udo-header p  { margin:.25rem 0 0; font-size:.85rem; opacity:.92; }

    .result-box {
        background:linear-gradient(135deg,#e8f4ff,#d4edda);
        border:1px solid #28a745; border-radius:14px;
        padding:1.4rem 1.6rem; text-align:center; margin-top:1rem;
        box-shadow:0 2px 8px rgba(0,0,0,.06);
    }
    .result-price { font-size:2.3rem; font-weight:800; color:var(--bleu); }
    .result-sub   { color:#555; font-size:.95rem; }
    .walk-ok { color:var(--vert); font-weight:700; }
    .walk-ko { color:#dc3545; font-weight:700; }

    .opt-card {
        border:1px solid #d7e3f0; border-radius:12px; padding:.9rem 1.1rem;
        margin-bottom:.7rem; background:#fbfdff;
        display:flex; flex-wrap:wrap; align-items:center; gap:.5rem 1rem;
    }
    .opt-card .opt-main { flex:2; min-width:200px; }
    .opt-card .opt-price { font-weight:800; color:var(--bleu); font-size:1.05rem; }
    .badge { display:inline-block; padding:.15rem .6rem; border-radius:20px;
             font-size:.78rem; font-weight:700; }
    .badge-ok { background:#d1e7dd; color:#0f5132; }
    .badge-ko { background:#f8d7da; color:#842029; }

    .sidebar-info { font-size:.85rem; color:#666; line-height:1.5; }
    footer { visibility:hidden; }

    @media (max-width: 900px) {
        .udo-header { flex-direction:column; text-align:center; padding:1rem; }
        .udo-header .titles { order:-1; }
        .udo-header img { height:52px; }
        .udo-header h1 { font-size:1.2rem; }
    }
    @media (max-width: 640px) {
        .result-price { font-size:1.7rem; }
        .opt-card { flex-direction:column; align-items:flex-start; }
    }
</style>
""")

# ---------- En-tête avec logos (HTML responsive, logos en base64) ----------
import base64

def _logo_html(path, alt):
    if not path:
        return ""
    b64 = base64.b64encode(path.read_bytes()).decode()
    ext = path.suffix.lstrip(".").lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    return f'<img src="data:image/{mime};base64,{b64}" alt="{alt}">'

logo_udo = next(ASSETS.glob("udo_logo.*"), None)
logo_projet = next(ASSETS.glob("logo-fs.*"), None)

st.markdown(f"""
<div class="udo-header">
  <div>{_logo_html(logo_udo, "UDO")}</div>
  <div class="titles">
    <h1>Prédiction du marché locatif étudiant</h1>
    <p>Université de Douala — campus PK 17 · Ndogbong · Rue Ange Raphaël</p>
  </div>
  <div>{_logo_html(logo_projet, "Projet")}</div>
</div>
""", unsafe_allow_html=True)

# ---------- Chargement modèle + synchro auto des données du site ----------
if not MODEL_PATH.exists():
    st.error("Modèle introuvable. Lancez d'abord : `python src/models/train.py`")
    st.stop()

@st.cache_data(ttl=300)
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data(ttl=300)
def load_categories():
    df = pd.read_csv(DATA_PATH)
    quartiers = sorted(df["quartier"].dropna().astype(str).unique())
    types = sorted(df["type_bien"].dropna().astype(str).unique())
    return quartiers, types


# --- Synchro auto : télécharge les réponses du site + ré-entraîne si nouveau ---
try:
    from src.auto_update import sync_et_reentraîner
    SYNC_RESULT = sync_et_reentraîner()
except Exception as _e:
    SYNC_RESULT = {"message": f"Synchro indisponible : {_e}"}

model = load_model()


quartiers, types = load_categories()

# Distance au campus UDO le plus proche (mètres)
QUARTIER_DISTANCE = {
    "limicoff": 500, "pk 17": 800, "pk17": 800,
    "bonamoussadi": 1000, "ange raphael": 1000, "ange-raphael": 1000,
    "akwa nord": 2000, "akwa": 3000, "deido": 4000,
    "cite des palmiers": 2500, "ndokoti": 3000,
    "ndogbong": 5000, "bali": 6000,
    "bonapriso": 7000, "bonanjo": 8000, "makepe": 12000,
    "bonaberi": 14000, "ndobo": 9000, "bonassama": 15000,
    "kotto": 11000, "logbessou": 16000, "japoma": 19000,
    "yassa": 25000, "bassa": 10000, "logpom": 20000,
    # Quartiers remontés par les enquêtes (estimes - à affiner sur le terrain)
    "lendi": 6000, "basson": 1500, "basson, rue des princesses": 1500,
    "rue des princesses": 1500,
}
VITESSE_MARCHE_M_MIN = 83

# ---------- Sidebar : contexte projet ----------
with st.sidebar:
    st.markdown("### 🔄 Données")
    st.caption(SYNC_RESULT.get("message", ""))
    if st.button("Actualiser maintenant", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.divider()
    st.markdown("### ℹ️ À propos")
    st.markdown(
        "<div class='sidebar-info'>"
        "<p>Pipeline de prédiction du marché locatif étudiant "
        "autour de l'Université de Douala.</p>"
        "<p><b>Modèle</b> : RandomForest (scikit-learn)</p>"
        "<p><b>Cible</b> : loyer mensuel en FCFA</p>"
        "<p><b>Critère étudiant</b> : logement marchable "
        "jusqu'au campus (≤ 20 min)</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown("**Fourchette marché étudiant**")
    st.write("15 000 – 25 000 FCFA/mois (chambre)")
    st.write("30 000 – 80 000 FCFA/mois (studio)")

# Médiane des équipements dans les données (profil "étudiant type")
@st.cache_data(ttl=300)
def load_data_stats():
    df = pd.read_csv(DATA_PATH)
    stats = {"nb_equipements": int(df["nb_equipements"].median()) if "nb_equipements" in df else 2}
    # Distance médiane par quartier (données réelles prioritaires sur la table)
    if "distance_u_m" in df.columns and "quartier" in df.columns:
        stats["dist_quartier"] = (
            df.dropna(subset=["distance_u_m"])
              .groupby("quartier")["distance_u_m"].median().to_dict()
        )
    # Prix médian observé par couple (quartier, type) — données terrain prioritaire
    stats["prix_median"] = (
        df.groupby(["quartier", "type_bien"])["prix_fcfa"]
          .median().to_dict()
    )
    return stats

_STATS = load_data_stats()
nb_equipements_median = _STATS["nb_equipements"]
DIST_QUARTIER_DATA = _STATS.get("dist_quartier", {})
PRIX_MEDIAN_DATA = _STATS.get("prix_median", {})

def prix_estime(quartier, type_bien, X_modele):
    """Prix médian observé si le couple existe dans les données, sinon modèle."""
    cle = (str(quartier).lower().strip(), str(type_bien).lower().strip())
    if cle in PRIX_MEDIAN_DATA:
        return float(PRIX_MEDIAN_DATA[cle])
    return float(model.predict(pd.DataFrame([X_modele]))[0])

def distance_quartier(q):
    """Distance : d'abord la médiane observée dans les données, sinon la table."""
    q_low = str(q).lower().strip()
    if q_low in DIST_QUARTIER_DATA:
        return float(DIST_QUARTIER_DATA[q_low])
    return QUARTIER_DISTANCE.get(q_low)

# ---------- Onglets ----------
onglet_prix, onglet_budget = st.tabs([
    "💰 Estimer le loyer d'un logement",
    "🎯 Trouver un logement selon mon budget",
])

with onglet_prix:
    st.subheader("Caractéristiques du logement")

    col1, col2 = st.columns(2)
    with col1:
        quartier = st.selectbox("Quartier", quartiers, index=0)
        type_logement = st.selectbox("Type de logement", types)
        nb_pieces = st.slider("Nombre de pièces", 1, 5, 1)
        nb_sdb = st.slider("Nombre de salles de bain", 1, 4, 1)
    with col2:
        meuble = st.checkbox("Meublé", value=False)
        groupe_electrogene = st.checkbox("Groupe électrogène", value=True)
        climatisation = st.checkbox("Climatisation", value=False)
        internet = st.checkbox("Internet / Wi-Fi", value=False)
        parking = st.checkbox("Parking", value=False)
        gardiennage = st.checkbox("Gardiennage", value=False)

    nb_equipements = sum([groupe_electrogene, climatisation, internet, parking, gardiennage])
    distance_u = distance_quartier(quartier) or 10000
    temps_marche = distance_u / VITESSE_MARCHE_M_MIN

    if st.button("Prédire le loyer", type="primary", use_container_width=True):
        X = pd.DataFrame([{
            "nb_pieces": nb_pieces,
            "nb_sdb": nb_sdb,
            "distance_u_m": distance_u,
            "temps_marche_min": temps_marche,
            "nb_equipements": nb_equipements,
            "type_bien": type_logement,
            "quartier": quartier,
        }])
        prix_pred = model.predict(X)[0]

        marcheable = temps_marche <= 20
        st.markdown(
            f"<div class='result-box'>"
            f"<div class='result-price'>{prix_pred:,.0f} FCFA</div>"
            f"<div>loyer mensuel estimé</div>"
            f"<hr style='margin:.6rem 0'>"
            f"<b>{quartier}</b> · {type_logement} · {nb_pieces} pièce(s)<br>"
            f"Campus UDO le plus proche : {distance_u/1000:.2f} km "
            f"≈ <b>{temps_marche:.0f} min à pied</b><br>"
            f"<span class='{'walk-ok' if marcheable else 'walk-ko'}'>"
            f"{'✅ Accessible à pied du campus' if marcheable else '⚠️ Trop loin à pied — prévoir un transport'}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.caption(
            "Estimation indicative — les prix réels varient selon l'état du "
            "logement, la caution et la négociation."
        )

with onglet_budget:
    st.subheader("Budget → options de logement")
    st.markdown(
        "Indiquez votre budget mensuel : le système estime le prix de chaque "
        "combinaison **quartier × type de logement** et vous propose les options "
        "accessibles, en priorité celles **marchables jusqu'au campus**."
    )

    budget = st.slider(
        "Budget mensuel (FCFA)", 10_000, 150_000, 25_000, step=5_000,
        help="Fourchette typique étudiant : 15 000 – 40 000 FCFA/mois",
    )
    filtre_type = st.multiselect(
        "Types recherchés (laisser vide = tous)",
        types,
        default=[],
    )

    if st.button("Trouver mes options", type="primary"):
        types_cibles = filtre_type if filtre_type else types

        # Profil étudiant type : 1 pièce, 1 SDB, équipements = médiane des données
        combos = []
        for q in quartiers:
            dist = distance_quartier(q)
            if dist is None:
                continue
            for t in types_cibles:
                combos.append({
                    "quartier": q, "type_bien": t,
                    "nb_pieces": 1, "nb_sdb": 1,
                    "distance_u_m": dist,
                    "temps_marche_min": dist / VITESSE_MARCHE_M_MIN,
                    "nb_equipements": nb_equipements_median,
                })

        if not combos:
            st.warning("Aucune combinaison quartier/type à évaluer.")
        else:
            # Prix : médiane observée dans les données si disponible, sinon modèle
            resultats = pd.DataFrame(combos)
            resultats["prix_estime"] = [
                prix_estime(r["quartier"], r["type_bien"], r)
                for _, r in resultats.iterrows()
            ]
            resultats = resultats[resultats["prix_estime"] <= budget]
            # Tri : d'abord les marchables, puis par temps de marche, puis prix
            resultats["marchable"] = resultats["temps_marche_min"] <= 20
            resultats = resultats.sort_values(
                ["marchable", "temps_marche_min", "prix_estime"],
                ascending=[False, True, True],
            ).head(9)

            if resultats.empty:
                st.warning(
                    f"❌ Aucune option trouvée dans votre budget de "
                    f"**{budget:,} FCFA**.\n\n"
                    "Conseils : augmentez le budget, élargissez les types, "
                    "ou visez les quartiers les plus proches (Limicoff, PK 17, "
                    "Ange Raphaël, Bonamoussadi)."
                )
            else:
                st.success(
                    f"✅ **{len(resultats)} option(s)** dans votre budget de "
                    f"**{budget:,} FCFA/mois** — triées par accessibilité à pied :"
                )
                for _, r in resultats.iterrows():
                    badge_cls = "badge-ok" if r["marchable"] else "badge-ko"
                    badge_txt = "À pied" if r["marchable"] else "Transport"
                    reste = budget - r["prix_estime"]
                    st.markdown(f"""
<div class="opt-card">
  <div class="opt-main">
    <b>{str(r['quartier']).title()}</b> — {r['type_bien']}<br>
    <span class="badge {badge_cls}">{badge_txt}</span>
    <span style="font-size:.85rem;color:#555">
      {r['temps_marche_min']:.0f} min de marche ({r['distance_u_m']/1000:.2f} km)
    </span>
  </div>
  <div class="opt-price">{r['prix_estime']:,.0f} FCFA<span style="font-weight:400;font-size:.8rem">/mois</span></div>
  <div style="font-size:.85rem;color:#555">Reste : <b>{reste:,.0f} FCFA</b></div>
</div>
""", unsafe_allow_html=True)

st.divider()
st.caption(
    "Projet de groupe — Pipeline de prédiction du marché locatif étudiant, "
    "Université de Douala"
)
