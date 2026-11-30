"""
Collecte des annonces immobilières étudiantes autour de l'Université de Douala.

Deux modes :
1. Import d'un CSV existant (recommandé si vous utilisez une enquête Google Forms)
2. Scraping web (à adapter selon le site choisi)

Sortie : data/annonces_brutes.csv
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
OUTPUT = DATA_DIR / "annonces_brutes.csv"


# Correspondance colonnes Google Forms -> schéma du projet
# (adapter selon les questions réellement posées dans votre formulaire)
COLONNES_FORMS = {
    "type de logement": "type_bien",
    "si « autre » : nom du quartier": "quartier_autre",
    "si « autre » : précisez le type": "type_autre",
    "quartier": "quartier",
    "quartier du logement": "quartier",
    "superficie (m²)": "superficie_m2",
    "superficie approximative (m²)": "superficie_m2",
    "superficie": "superficie_m2",
    "nombre de pièces": "nb_pieces",
    "nb pièces": "nb_pieces",
    "nombre de salles de bain": "nb_sdb",
    "salles de bain": "nb_sdb",
    "le logement est-il meublé ?": "meuble",
    "meublé ?": "meuble",
    "eau courante ?": "eau",
    "eau courante": "eau",
    "électricité (socadel) ?": "electricite",
    "electricite": "electricite",
    "groupe électrogène ?": "groupe_electrogene",
    "internet/wi-fi ?": "internet",
    "internet / wi-fi ?": "internet",
    "climatisation ?": "climatisation",
    "parking ?": "parking",
    "gardiennage / sécurité ?": "gardiennage",
    "piscine ?": "piscine",
    "toilettes privatives ?": "toilettes_privees",
    "cuisine ?": "cuisine",
    "placard ou espace de rangement ?": "placard",
    "le logement est-il « moderne » ?": "moderne_percu",
    "précisions sur la qualité (optionnel)": "precision_qualite",
    "loyer mensuel (fcfa)": "prix_fcfa",
    "loyer mensuel": "prix_fcfa",
    "période de paiement du loyer": "periode",
    "caution (mois de loyer)": "caution_mois",
    "caution demandée": "caution_mois",
    "caution demandée (en mois de loyer)": "caution_mois",
    "distance à l'université": "distance_u",
    "distance approximative du campus": "distance_u",
    "distance approximative de votre campus udo": "distance_u",
    "campus udo le plus proche": "campus_udo",
    "étudiant(e) de l'udo ?": "etudiant_udo",
    "remarques libres (optionnel)": "remarques",
    "horodatage": "horodatage",
}


# Normalisation des valeurs type_bien (réponses Forms -> schéma interne)
TYPE_VALEURS = {
    "chambre simple": "chambre_simple",
    "chambre moderne": "chambre_moderne",
    "studio simple": "studio_simple",
    "studio moderne": "studio_moderne",
    "chambre": "chambre_simple",
    "studio": "studio_simple",
}


def normaliser_valeurs(df: pd.DataFrame) -> pd.DataFrame:
    """Convertit les libellés Forms ('Chambre moderne') en codes ('chambre_moderne')."""
    if "type_bien" in df.columns:
        df["type_bien"] = (
            df["type_bien"].astype(str).str.strip().str.lower()
            .map(lambda v: TYPE_VALEURS.get(v, v))
        )
    # distance approximative Forms -> distance_u_m (ordre de grandeur)
    if "distance_u" in df.columns and "distance_u_m" not in df.columns:
        mapping = {
            "moins de 500 m": 400, "500 m – 1 km": 750, "500m-1km": 750,
            "1 – 2 km": 1500, "1-2km": 1500, "plus de 2 km": 3000, ">2km": 3000,
        }
        df["distance_u_m"] = df["distance_u"].astype(str).str.strip().str.lower().map(mapping)
    # Période de paiement Forms -> mois/autre (cohérent avec le scraper)
    if "periode" in df.columns:
        df["periode"] = df["periode"].astype(str).str.strip().str.lower().map(
            lambda v: "mois" if "mensuel" in v or "mois" in v else "autre"
        )
    return df


def normaliser_reponses(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise les réponses oui/non et met les noms de colonnes au schéma."""
    # Renommage insensible à la casse : "Type de logement" -> "type_bien"
    rename_map = {
        c: COLONNES_FORMS.get(c.lower().strip(), c) for c in df.columns
    }
    df = df.rename(columns=rename_map)
    # Les questions Google Forms ajoutent un timestamp en première colonne
    df = df.loc[:, ~df.columns.str.lower().isin(["horodatage", "timestamp"])]
    for col in ["meuble", "eau", "electricite", "internet", "climatisation",
                "groupe_electrogene", "etudiant_udo", "parking", "gardiennage",
                "piscine", "toilettes_privees", "cuisine", "placard",
                "moderne_percu"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower().isin(
                ["oui", "yes", "1", "true", "vrai"]
            )
    # Fusionner les champs « Autre » : quartier_autre -> quartier,
    # type_autre -> type_bien quand le choix principal est "Autre ..."
    if "quartier_autre" in df.columns and "quartier" in df.columns:
        masque = df["quartier"].astype(str).str.lower().str.contains("autre")
        df.loc[masque, "quartier"] = df.loc[masque, "quartier_autre"]
    if "type_autre" in df.columns and "type_bien" in df.columns:
        masque = df["type_bien"].astype(str).str.lower().str.contains("autre")
        df.loc[masque, "type_bien"] = df.loc[masque, "type_autre"]
    df = normaliser_valeurs(df)
    return df


def import_from_csv(source_path: str) -> pd.DataFrame:
    """Importe un CSV (ex: export Google Forms) et le normalise."""
    df = pd.read_csv(source_path)
    df = normaliser_reponses(df)
    df.to_csv(OUTPUT, index=False)
    print(f"{len(df)} annonces importées -> {OUTPUT}")
    return df


def scrape_site(url: str) -> pd.DataFrame:
    """
    TODO (chapitre 1 du projet) :
    - Utiliser requests + BeautifulSoup pour récupérer les annonces
    - Extraire : titre, prix, superficie, quartier, pièces, équipements
    - Respecter les CGU du site, ajouter un délai entre requêtes

    Exemple de squelette :

        import requests
        from bs4 import BeautifulSoup
        import time

        headers = {"User-Agent": "Mozilla/5.0 ..."}
        reponse = requests.get(url, headers=headers)
        soup = BeautifulSoup(reponse.text, "html.parser")
        annonces = soup.select(".carte-annonce")  # adapter le sélecteur
        ...
    """
    raise NotImplementedError("Implémenter le scraping selon le site choisi.")


if __name__ == "__main__":
    # Décommenter selon votre source :
    # import_from_csv("data/export_google_forms.csv")
    # scrape_site("https://site-dannonces.example/")
    print("Voir les instructions dans le docstring de ce fichier.")
