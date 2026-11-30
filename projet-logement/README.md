# Projet : Prédiction du marché locatif étudiant autour de l'Université de Douala

Pipeline de collecte, nettoyage, analyse et prédiction du prix des logements
étudiants, avec un modèle d'IA (RandomForest/XGBoost) et un dashboard Streamlit.

## Structure

```
projet-logement/
├── data/                  # données brutes et traitées
├── notebooks/             # notebooks d'exploration (EDA)
├── models/                # modèles entraînés sauvegardés
├── src/
│   ├── scraper/           # collecte des données (scraping / import CSV)
│   ├── preprocessing/     # nettoyage, features, pipeline sklearn
│   ├── models/            # entraînement et évaluation
│   └── api/               # (optionnel) API FastAPI
├── docs/                  # documentation
└── requirements.txt
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancement du dashboard

```bash
streamlit run src/api/app.py
```

## Étapes du projet

1. **Collecte** : `python src/scraper/selogercm.py` → `data/annonces_brutes.csv` (scraping de selogercm.com, reprend automatiquement si interrompu)
2. **Nettoyage + EDA** : notebook `notebooks/01_eda.ipynb`
3. **Entraînement** : `python src/models/train.py` → `models/modele_prix.joblib`
4. **Prédiction** : dashboard Streamlit
