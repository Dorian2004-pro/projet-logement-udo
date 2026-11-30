"""
Synchronisation automatique des réponses de l'enquête de site web.

À chaque appel :
1. Télécharge le CSV depuis le backend Apps Script (?format=csv)
2. Si les données ont changé -> écrit data/enquete_site.csv
3. Relance la chaîne : fusionner -> nettoyage -> train

Utilisé par app.py au démarrage du dashboard.
"""

import hashlib
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import WEB_APP_URL

DATA = ROOT / "data"
SITE_CSV = DATA / "enquete_site.csv"
HASH_FILE = DATA / ".site_hash.txt"
PYTHON = sys.executable  # fonctionne en local (.venv) et sur Streamlit Cloud


def _empreinte(texte: str) -> str:
    return hashlib.md5(texte.encode("utf-8")).hexdigest()


def telecharger_csv() -> str | None:
    """Télécharge le CSV des réponses. Retourne le contenu ou None."""
    try:
        r = requests.get(f"{WEB_APP_URL}?format=csv", timeout=20,
                         allow_redirects=True)
        r.raise_for_status()
        texte = r.text
        # Vérifier que c'est bien du CSV (en-têtes attendus)
        if "prix_fcfa" in texte.split("\n", 1)[0] or "type_bien" in texte:
            return texte
        return None
    except Exception as e:
        print(f"  [sync] téléchargement impossible : {e}")
        return None


def sync_et_reentraîner(force: bool = False) -> dict:
    """
    Synchronise les données du site et ré-entraîne si nécessaire.
    Retourne un résumé {nouvelles_reponses, reentraine, message}.
    """
    resultat = {"nouvelles_reponses": False, "reentraine": False, "message": ""}

    csv = telecharger_csv()
    if csv is None:
        resultat["message"] = "Site d'enquête injoignable (mode hors-ligne ?)"
        return resultat

    empreinte = _empreinte(csv)
    ancien = HASH_FILE.read_text().strip() if HASH_FILE.exists() else ""

    if not force and empreinte == ancien:
        resultat["message"] = "Données déjà à jour"
        return resultat

    # Sur Streamlit Cloud le système de fichiers est en lecture seule :
    # on ne peut pas écrire ni ré-entraîner -> on utilise les données commitées.
    try:
        SITE_CSV.write_text(csv, encoding="utf-8")
        HASH_FILE.write_text(empreinte)
    except OSError:
        resultat["message"] = "Nouvelles réponses détectées (sync désactivée en lecture seule)"
        return resultat
    resultat["nouvelles_reponses"] = True

    # Relancer la chaîne complète
    for script in [
        "src/preprocessing/fusionner.py",
        "src/preprocessing/nettoyage.py",
        "src/models/train.py",
    ]:
        print(f"  [sync] python {script}")
        subprocess.run([str(PYTHON), script], cwd=ROOT, check=True,
                       capture_output=True, text=True)

    resultat["reentraine"] = True
    resultat["message"] = "Nouvelles réponses intégrées + modèle ré-entraîné"
    return resultat


if __name__ == "__main__":
    print(sync_et_reentraîner(force="--force" in sys.argv))
