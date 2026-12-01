"""
Fusion des données collectées par tout le groupe.

Sources possibles (déposez les fichiers dans data/) :
- annonces_scrape.csv   : export du scraper selogercm (optionnel)
- enquete_forms.csv     : export Google Forms (réponses du sondage en ligne)
- facebook.csv          : relevé manuel des groupes Facebook (mêmes colonnes)
- terrain.csv           : relevé de l'enquête de terrain (agents, étudiants)

Sortie : data/annonces_all.csv  → puis lancer nettoyage.py

Lancement :
    python src/preprocessing/fusionner.py
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.scraper.collecte import normaliser_reponses
DATA = ROOT / "data"
OUTPUT = DATA / "annonces_all.csv"

# Fichiers sources à fusionner (ceux qui existent)
SOURCES = [
    "enquete_site.csv",   # réponses du site web Vercel (export CSV Apps Script)
    "enquete_forms.csv",  # export Google Forms (si utilisé)
    "annonces_scrape.csv",
    "facebook.csv",
    "terrain.csv",
]

# Colonnes du schéma final (union des champs utiles)
SCHEMA = [
    "source", "url", "titre", "transaction", "type_bien", "quartier", "rue", "ville",
    "superficie_m2", "nb_pieces", "nb_sdb", "meuble", "eau", "electricite",
    "internet", "groupe_electrogene", "climatisation", "parking", "gardiennage",
    "prix_fcfa", "periode", "caution_mois", "distance_u_m", "description",
    "etudiant_udo", "campus_udo",
]


def charger_source(nom_fichier: str) -> pd.DataFrame | None:
    """Charge et normalise une source de données."""
    chemin = DATA / nom_fichier
    if not chemin.exists() or chemin.stat().st_size == 0:
        return None
    print(f"  + {nom_fichier}")
    df = pd.read_csv(chemin)
    source = nom_fichier.replace(".csv", "")
    df["source"] = source

    # Appliquer le mapping Google Forms si des colonnes correspondent
    df = normaliser_reponses(df)
    return df


def harmoniser(df: pd.DataFrame) -> pd.DataFrame:
    """Met le dataframe au schéma commun (colonnes manquantes -> NaN)."""
    for col in SCHEMA:
        if col not in df.columns:
            df[col] = pd.NA
    return df[SCHEMA]


def main():
    frames = []
    for nom in SOURCES:
        df = charger_source(nom)
        if df is not None and len(df) > 0:
            frames.append(harmoniser(df))

    # Inclure aussi le brut scrapé s'il existe et n'est pas dans les sources
    brut = DATA / "annonces_brutes.csv"
    if brut.exists() and brut.stat().st_size > 0 and "annonces_scrape.csv" not in [
        p.name for p in DATA.glob("*.csv") if p.name in SOURCES
    ]:
        print("  + annonces_brutes.csv (scraper)")
        df = pd.read_csv(brut)
        df["source"] = "scraper"
        frames.append(harmoniser(df))

    if not frames:
        print("Aucune source de données trouvée dans data/.")
        print("Déposez enquete_forms.csv, facebook.csv ou terrain.csv.")
        return

    df = pd.concat(frames, ignore_index=True)

    # Déduplication : même URL, ou même titre+quartier+rue+prix (réponses en double)
    avant = len(df)
    df["_cle"] = (
        df["url"].fillna("") + "|" +
        df["type_bien"].fillna("").astype(str).str.lower() + "|" +
        df["quartier"].fillna("").astype(str).str.lower() + "|" +
        df["rue"].fillna("").astype(str).str.lower() + "|" +
        df["prix_fcfa"].fillna(0).astype(str) + "|" +
        df["nb_pieces"].fillna(0).astype(str)
    )
    df = df.drop_duplicates(subset=["_cle"], keep="first").drop(columns=["_cle"])
    print(f"{avant} lignes -> {len(df)} après déduplication")

    # Statistiques par source
    print("\nRépartition par source :")
    print(df["source"].value_counts().to_string())

    df.to_csv(OUTPUT, index=False)
    print(f"\nFusion écrite -> {OUTPUT}")
    print("Prochaine étape : python src/preprocessing/nettoyage.py")


if __name__ == "__main__":
    main()
