"""
Chapitre 2 & 3 : Nettoyage et feature engineering.

Entrée  : data/annonces_brutes.csv  (produit par src/scraper/selogercm.py)
Sortie  : data/annonces_propres.csv
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.scraper.selogercm import QUARTIER_DISTANCE

# Charger la table de correspondance quartier+rue -> campus
CORRESPONDANCE_FILE = ROOT / "src" / "data" / "quartiers_rues_campus.json"
with open(CORRESPONDANCE_FILE, "r", encoding="utf-8") as f:
    CORRESPONDANCE = json.load(f)["correspondance"]

DATA_DIR = ROOT / "data"
# Priorité au fichier fusionné (toutes sources du groupe), sinon au brut scraper
INPUT = DATA_DIR / "annonces_all.csv"
if not INPUT.exists():
    INPUT = DATA_DIR / "annonces_brutes.csv"
OUTPUT = DATA_DIR / "annonces_propres.csv"

# Types de logements ciblés : logements étudiants uniquement
# chambre/studio × simple/moderne
# "Moderne" = toilettes privatives + cuisine + placard (retour terrain)
TYPES_LOGEMENTS = [
    "chambre_simple", "chambre_moderne",
    "studio_simple", "studio_moderne",
]

# Indicateurs de confort "moderne" dans la description
MOTS_MODERNE = [
    "wc", "toilette", "toilettes", "douche privée", "sdb privée",
    "cuisine", "placard", "kitchen", "bain",
]
# Indicateurs de logement "simple" (sanitaires/cuisine partagés ou absents)
MOTS_SIMPLE = [
    "simple", "douches externes", "douche externe", "toilettes externes",
    "toilettes communes", "douches communes", "pas de cuisine", "sans cuisine",
    "cuisine commune", "douche commune",
]


def detecter_type_base(titre: str) -> str:
    t = titre.lower()
    if re.search(r"studio", t):
        return "studio"
    if re.search(r"\bchambre\b|\bch\b", t):
        return "chambre"
    return "autre"


def detecter_confort(texte: str) -> str:
    """'moderne' si sanitaires/cuisine/placard privatifs, sinon 'simple'."""
    t = " " + texte.lower() + " "
    if any(m in t for m in MOTS_SIMPLE):
        return "simple"
    if any(m in t for m in MOTS_MODERNE):
        return "moderne"
    return "simple"  # par défaut : pas d'infos confort = simple


def detecter_periode_texte(texte: str) -> str:
    """'mois' si location mensuelle, 'autre' si jour/nuit/hebdo."""
    t = texte.lower()
    if re.search(r"/\s*(jr|jour|nuit|semaine|hebdo)|par (jour|nuit)|par jour|à la nuitée", t):
        return "autre"
    if re.search(r"mois|mensuel|/\s*mois|par mois|par mois", t):
        return "mois"
    return "inconnu"


def detecter_nb_pieces(texte: str):
    t = texte.lower()
    m = re.search(r"(\d+)\s*(?:chambres?|ch\b)", t)
    if m:
        return int(m.group(1))
    if "studio" in t or re.search(r"\bchambre\b", t):
        return 1
    return pd.NA


def normaliser_quartier(q) -> str:
    """'Rue Ange Raphaël' -> 'ange raphael' (minuscules, sans accents, sans 'rue')."""
    if pd.isna(q):
        return ""
    q = unicodedata.normalize("NFKD", str(q))
    q = "".join(c for c in q if not unicodedata.combining(c))
    q = q.lower().strip()
    q = re.sub(r"^rue\s+", "", q)
    q = re.sub(r"\s+", " ", q)
    return q


def distance_depuis_quartier(q) -> float | None:
    return QUARTIER_DISTANCE.get(normaliser_quartier(q))


def determiner_campus(quartier: str, rue: str = "") -> str:
    """
    Détermine le campus le plus proche selon le quartier et la rue.

    Si la rue est fournie et existe dans la table de correspondance,
    on utilise le campus associé. Sinon, on utilise le campus par défaut du quartier.
    """
    q_norm = normaliser_quartier(quartier)
    if not q_norm:
        return "pk17"  # Par défaut

    # Chercher dans la table de correspondance
    if q_norm in CORRESPONDANCE:
        if rue:
            r_norm = normaliser_quartier(rue)
            if "rues" in CORRESPONDANCE[q_norm] and r_norm in CORRESPONDANCE[q_norm]["rues"]:
                return CORRESPONDANCE[q_norm]["rues"][r_norm]
        return CORRESPONDANCE[q_norm].get("default", "pk17")

    return "pk17"  # Par défaut si quartier inconnu


def nettoyer(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoyage : doublons, manquants, formats."""
    # Déduplication par URL pour les données scrapées (les NaN = enquêtes
    # sont conservées telles quelles ; fusionner.py gère déjà leurs doublons)
    if "url" in df.columns:
        avec_url = df[df["url"].notna()]
        sans_url = df[df["url"].isna()]
        df = pd.concat([avec_url.drop_duplicates(subset=["url"]), sans_url])
    df = df.copy()

    # Harmoniser le nom des quartiers (accents, 'Rue ...', casse)
    if "quartier" in df.columns:
        df["quartier"] = df["quartier"].map(normaliser_quartier)
        df["quartier"] = df["quartier"].replace("", pd.NA).fillna("inconnu")

    # Normaliser la rue si présente
    if "rue" in df.columns:
        df["rue"] = df["rue"].map(normaliser_quartier).fillna("")

    # Déterminer le campus le plus proche selon quartier + rue
    df["campus_plus_proche"] = df.apply(
        lambda row: determiner_campus(row["quartier"], row.get("rue", "")),
        axis=1
    )

    # Si campus_udo n'est pas fourni ou est vide, utiliser campus_plus_proche
    if "campus_udo" in df.columns:
        df["campus_udo"] = df["campus_udo"].fillna(df["campus_plus_proche"])
    else:
        df["campus_udo"] = df["campus_plus_proche"]

    # Remplir distance_u_m manquante via la table quartier -> campus
    if "distance_u_m" in df.columns:
        df["distance_u_m"] = df["distance_u_m"].fillna(
            df["quartier"].map(distance_depuis_quartier)
        )

    texte = df["titre"].fillna("") + " " + df["description"].fillna("") \
        if "titre" in df.columns else pd.Series("", index=df.index)

    # Type : recalculé depuis le titre SI possible (données scrapées),
    # sinon on conserve la valeur déjà normalisée (données Forms/enquêtes)
    base = df["titre"].fillna("").map(detecter_type_base) if "titre" in df.columns \
        else pd.Series("autre", index=df.index)
    if "type_bien" in df.columns:
        existant = df["type_bien"].astype(str).str.strip().str.lower()
    else:
        existant = pd.Series("autre", index=df.index)
    confort = texte.map(detecter_confort) if len(texte) else pd.Series("simple", index=df.index)
    nouveau_type = base + "_" + confort
    df["type_bien"] = nouveau_type.where(base != "autre", existant)
    df = df[df["type_bien"].isin(TYPES_LOGEMENTS)]

    # Le scraper a déjà détecté "/ mois" ; pour les enquêtes (pas de période),
    # on suppose location mensuelle. On exclut seulement les mentions jour/nuit.
    if "periode_texte" not in df.columns:
        df["periode_texte"] = texte.map(detecter_periode_texte)
    if "periode" in df.columns:
        df = df[(df["periode"].isna() | (df["periode"] == "mois"))
                & (df["periode_texte"] != "autre")]
    else:
        df = df[df["periode_texte"] != "autre"]

    # nb_pieces : depuis le texte, sinon conserver la colonne Forms si présente
    nb_texte = texte.map(detecter_nb_pieces)
    if "nb_pieces" in df.columns:
        df["nb_pieces"] = nb_texte.fillna(pd.to_numeric(df["nb_pieces"], errors="coerce"))
    else:
        df["nb_pieces"] = nb_texte

    df = df[df["prix_fcfa"].notna()]

    # Filtrer les prix aberrants (loyer étudiant plausible : 10k – 2M FCFA/mois)
    df = df[(df["prix_fcfa"] >= 10_000) & (df["prix_fcfa"] <= 2_000_000)]

    # Quartier manquant → "inconnu"
    df["quartier"] = df["quartier"].fillna("inconnu")

    # Harmoniser les champs oui/non (scraper met True/False/NaN)
    bool_cols = ["meuble", "eau", "electricite", "internet", "groupe_electrogene",
                 "climatisation", "parking", "gardiennage"]
    for col in bool_cols:
        if col in df.columns:
            df[col] = df[col].map({True: True, False: False}).astype("boolean")

    return df


def feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    """Création de nouvelles variables."""
    # Prix au m² si superficie connue (rare) — sinon on garde prix_fcfa comme cible
    df["prix_m2"] = (
        df["prix_fcfa"] / df["superficie_m2"]
        if "superficie_m2" in df and df["superficie_m2"].notna().any()
        else pd.NA
    )

    # Standing approximatif du quartier (à affiner selon vos données)
    # On compte les équipements mentionnés dans chaque annonce
    equip_cols = ["groupe_electrogene", "climatisation", "parking",
                  "gardiennage", "internet"]
    df["nb_equipements"] = df[equip_cols].fillna(False).sum(axis=1)

    # Quartiers proches de l'université (< 5 km)
    df["proche_u"] = df["distance_u_m"].fillna(99999) < 5000

    # Distance à pied : vitesse de marche ~5 km/h ≈ 83 m/min
    # Un étudiant peut raisonnablement marcher jusqu'à ~20 min (≈ 1,6 km)
    df["temps_marche_min"] = df["distance_u_m"] / 83
    df["accessible_pied"] = df["distance_u_m"].fillna(99999) <= 1600

    # Profil "logement étudiant" : chambre/studio proche de l'UDO
    # Fourchette de prix étudiant observée sur le terrain : 15k – 25k FCFA/mois
    df["profil_etudiant"] = (
        df["type_bien"].str.contains("chambre|studio")
        & df["proche_u"]
        & df["prix_fcfa"].between(10_000, 60_000)
    )

    return df


def main():
    df = pd.read_csv(INPUT)
    print(f"Brut : {len(df)} annonces")
    df = nettoyer(df)
    print(f"Après nettoyage : {len(df)} annonces")
    df = feature_engineering(df)
    df.to_csv(OUTPUT, index=False)
    print(f"-> {OUTPUT}")


if __name__ == "__main__":
    main()
