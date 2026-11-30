"""
Scraper pour selogercm.com — site d'annonces immobilières au Cameroun.

Étape 1 du projet : collecte des annonces locatives à Douala.

Fonctionnement :
1. Récupère la page "toutes les annonces" et collecte les URLs des fiches
2. Visite chaque fiche et extrait : titre, prix, localisation, description
3. Parse la description pour extraire chambres, SDB, équipements
4. Sauvegarde dans data/annonces_brutes.csv (avec reprise si interrompu)

Lancement :
    python src/scraper/selogercm.py                # scrape complet
    python src/scraper/selogercm.py --test 5       # test sur 5 annonces
"""

import argparse
import re
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "https://selogercm.com"
LISTING_URL = f"{BASE}/toutes-les-annonces"
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "annonces_brutes.csv"
CHECKPOINT = ROOT / "data" / ".deja_scrape.txt"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}
DELAY = 0.7  # secondes entre chaque requête (politesse)

# Types de biens qui nous intéressent (logements, pas terrains/bureaux)
TYPES_LOCATIFS = [
    "appartement", "studio", "chambre", "maison", "villa", "duplex", "loft",
]

# L'UDO a PLUSIEURS sites : PK 17, Ndogbong, rue Ange Raphaël.
# La distance retenue = distance au campus le plus proche (en mètres).
# Quartier "Limicoff" : zone étudiante à proximité immédiate des campus.
QUARTIER_DISTANCE = {
    # Zones collées aux campus UDO (< 1 km, accessibles à pied)
    "limicoff": 500, "pk 17": 800, "pk17": 800,
    "bonamoussadi": 1000, "ange raphael": 1000, "ange-raphael": 1000,
    "akwa nord": 2000, "akwa": 3000, "deido": 4000,
    "cite des palmiers": 2500, "ndokoti": 3000,
    # Zones étudiantes secondaires (5-8 km)
    "ndogbong": 5000, "bali": 6000,
    # Quartiers remontés par les enquêtes (estimes - à affiner sur le terrain)
    "lendi": 6000, "basson": 1500, "basson, rue des princesses": 1500,
    "rue des princesses": 1500,
    # Autres quartiers de Douala (lointains)
    "bonapriso": 7000, "bonanjo": 8000, "makepe": 12000,
    "bonaberi": 14000, "ndobo": 9000, "bonassama": 15000,
    "kotto": 11000, "logbessou": 16000, "japoma": 19000,
    "yassa": 25000, "bassa": 10000, "logpom": 20000,
}

# Vitesse de marche moyenne : ~5 km/h ≈ 83 m/min
VITESSE_MARCHE_M_MIN = 83


def get_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    return s


def collect_urls(session: requests.Session) -> list[str]:
    """Récupère toutes les URLs de fiches /annonce/ depuis la page liste."""
    print(f"Récupération de {LISTING_URL} ...")
    resp = session.get(LISTING_URL, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    urls = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("/annonce/"):
            urls.append(BASE + href)
        elif href.startswith("https://selogercm.com/annonce/"):
            urls.append(href)

    urls = sorted(set(urls))
    print(f"{len(urls)} annonces trouvées")
    return urls


def extract_type(titre: str) -> str:
    t = titre.lower()
    for typ in TYPES_LOCATIFS + ["terrain", "bureau", "entrepot", "local"]:
        if typ in t:
            return typ
    return "autre"


def parse_description(desc: str) -> dict:
    """Extrait chambres, SDB, équipements depuis le texte de description."""
    d = desc.lower()
    info = {
        "nb_chambres": None,
        "nb_sdb": None,
        "meuble": None,
        "groupe_electrogene": "groupe électrogène" in d or "groupe electrogene" in d,
        "climatisation": "climatisation" in d or "climatisé" in d,
        "parking": "parking" in d,
        "gardiennage": "gardien" in d or "gardiennage" in d,
        "piscine": "piscine" in d,
        "ascenseur": "ascenseur" in d,
        "eau": "eau" in d,
        "electricite": "électricité" in d or "electricite" in d or "edison" in d,
        "internet": "internet" in d or "wi-fi" in d or "wifi" in d,
    }

    # Nombre de chambres : "2 chambres", "3 ch", "studio" → 1
    m = re.search(r"(\d+)\s*(?:chambres?|ch\b)", d)
    if m:
        info["nb_chambres"] = int(m.group(1))
    elif "studio" in d:
        info["nb_chambres"] = 1
    elif "chambre" in d and not m:
        info["nb_chambres"] = 1

    m = re.search(r"(\d+)\s*(?:sdb|salles? de bain|douches?|toilettes?|wc)", d)
    if m:
        info["nb_sdb"] = int(m.group(1))

    if "meublé" in d or "meuble" in d and "non meublé" not in d:
        info["meuble"] = "non meublé" not in d and "non meuble" not in d
    elif "non meublé" in d or "non meuble" in d:
        info["meuble"] = False

    return info


def parse_annonce(session: requests.Session, url: str) -> dict | None:
    """Extrait les données d'une fiche annonce."""
    try:
        resp = session.get(url, timeout=20)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  ! Erreur {url}: {e}")
        return None

    soup = BeautifulSoup(resp.text, "html.parser")

    h1 = soup.find("h1")
    titre = h1.get_text(strip=True) if h1 else ""

    # Prix : <p>... FCFA <span>/ mois</span></p>
    prix = None
    periode = None
    for p in soup.find_all("p"):
        txt = p.get_text(" ", strip=True)
        m = re.search(r"([\d\s ]+)\s*FCFA", txt)
        if m:
            prix = int(re.sub(r"\D", "", m.group(1)))
            periode = "mois" if "/ mois" in txt or "mois" in txt else ("jour" if "jour" in txt else "autre")
            break

    # Localisation : <p><strong>Quartier, Ville</strong> · À louer/vendre</p>
    quartier, ville, transaction = None, None, None
    for p in soup.find_all("p"):
        strong = p.find("strong")
        if strong and ("louer" in p.get_text() or "vendre" in p.get_text()):
            loc = strong.get_text(strip=True)
            parts = [x.strip() for x in loc.split(",")]
            if len(parts) >= 2:
                quartier, ville = parts[0], parts[-1]
            elif parts:
                quartier = parts[0]
            ptext = p.get_text().lower()
            if "à louer" in ptext or "a louer" in ptext:
                transaction = "location"
            elif "vendre" in ptext or "vente" in ptext:
                transaction = "vente"
            break

    # Description
    desc_block = soup.find("div", class_="desc-block")
    description = ""
    if desc_block:
        # exclure le h2 "Description"
        for tag in desc_block.find_all(["p", "li"]):
            if tag.name == "p" and tag.get_text(strip=True).lower() in ("description",):
                continue
            description += tag.get_text(" ", strip=True) + " "

    type_bien = extract_type(titre)
    extras = parse_description(description)

    # Estimation superficie (rarement indiquée) — laisser None
    superficie = None
    m = re.search(r"(\d+)\s*m[²2]", description.lower())
    if m:
        superficie = int(m.group(1))

    # Distance à l'université estimée par quartier
    distance = None
    if quartier:
        distance = QUARTIER_DISTANCE.get(quartier.lower())

    return {
        "url": url,
        "titre": titre,
        "transaction": transaction,
        "prix_fcfa": prix,
        "periode": periode,
        "type_bien": type_bien,
        "quartier": quartier,
        "ville": ville,
        "superficie_m2": superficie,
        "nb_pieces": extras["nb_chambres"],
        "nb_sdb": extras["nb_sdb"],
        "meuble": extras["meuble"],
        "eau": extras["eau"],
        "electricite": extras["electricite"],
        "internet": extras["internet"],
        "groupe_electrogene": extras["groupe_electrogene"],
        "climatisation": extras["climatisation"],
        "parking": extras["parking"],
        "gardiennage": extras["gardiennage"],
        "distance_u_m": distance,
        "description": description.strip()[:2000],
    }


def est_location_et_logement(data: dict) -> bool:
    """Garde uniquement les locations de logements (pas les ventes, terrains, bureaux)."""
    titre = (data.get("titre") or "").lower()
    # Exclure les ventes : champ transaction prioritaire, sinon heuristique titre
    if data.get("transaction") == "vente":
        return False
    if data.get("transaction") != "location" and re.search(
        r"vendre|à vendre|vente|for sale|sold", titre
    ):
        return False
    return data.get("type_bien") in TYPES_LOCATIFS


def charger_deja_fait() -> set[str]:
    if CHECKPOINT.exists():
        return set(CHECKPOINT.read_text().splitlines())
    return set()


def marquer_fait(url: str):
    with CHECKPOINT.open("a") as f:
        f.write(url + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", type=int, default=0, help="Nombre d'annonces max (test)")
    parser.add_argument("--delai", type=float, default=DELAY, help="Délai entre requêtes (s)")
    args = parser.parse_args()

    session = get_session()
    urls = collect_urls(session)

    # Garder uniquement les locations (pas les ventes)
    urls = [u for u in urls if "/annonce/" in u]
    print(f"{len(urls)} fiches locatives à scraper")

    if args.test:
        urls = urls[: args.test]
        print(f"MODE TEST : {len(urls)} annonces uniquement")

    deja = charger_deja_fait()
    urls = [u for u in urls if u not in deja]
    print(f"{len(urls)} restantes à scraper ({len(deja)} déjà faites)")

    lignes, erreurs = [], 0
    for i, url in enumerate(urls, 1):
        data = parse_annonce(session, url)
        time.sleep(args.delai)
        if data is None:
            erreurs += 1
            continue
        marquer_fait(url)
        if not est_location_et_logement(data):
            continue
        lignes.append(data)
        if i % 20 == 0 or i == len(urls):
            print(f"  {i}/{len(urls)} traitées ({erreurs} erreurs)")

    # Fusionner avec l'existant et sauvegarder
    nouveau = pd.DataFrame(lignes)
    if OUTPUT.exists() and OUTPUT.stat().st_size > 0:
        ancien = pd.read_csv(OUTPUT)
        df = pd.concat([ancien, nouveau], ignore_index=True)
        df = df.drop_duplicates(subset=["url"], keep="last")
    else:
        df = nouveau

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)
    print(f"\nTerminé : {len(df)} annonces -> {OUTPUT}")
    print(f"Erreurs : {erreurs}")


if __name__ == "__main__":
    main()
