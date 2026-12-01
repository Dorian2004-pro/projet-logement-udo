# Documentation Projet — Prédiction du marché locatif étudiant (UDO Douala)

**Équipe** : Groupe de génie logiciel  
**Contexte** : Université de Douala — campus PK 17, Ndogbong, Rue Ange Raphaël  
**Technologies** : Python, Streamlit, RandomForest, Google Apps Script, Vercel

---

## Table des matières

1. [Résumé exécutif](#résumé-exécutif)
2. [Contexte et problématique](#contexte-et-problématique)
3. [Objectifs](#objectifs)
4. [Architecture technique](#architecture-technique)
5. [Sources de données](#sources-de-données)
6. [Pipeline de traitement](#pipeline-de-traitement)
7. [Modèle de prédiction](#modèle-de-prédiction)
8. [Dashboard Streamlit](#dashboard-streamlit)
9. [Site d'enquête](#site-denquête)
10. [Enquête terrain](#enquête-terrain)
11. [Déploiement](#déploiement)
12. [Résultats et analyses](#résultats-et-analyses)
13. [Limites et perspectives](#limites-et-perspectives)
14. [Guide d'utilisation](#guide-dutilisation)

---

## Résumé exécutif

Ce projet vise à prédire les prix de location des logements étudiants autour de l'Université de Douala (UDO) en utilisant l'apprentissage automatique. Le système combine :

- Un **scraper web** pour collecter les annonces de selogercm.com
- Un **site d'enquête** (Vercel + Google Apps Script) pour recueillir les données réelles des étudiants
- Un **modèle RandomForest** entraîné sur ces données
- Un **dashboard Streamlit** pour estimer les prix et recommander des logements selon le budget

Le projet est entièrement **auto-alimenté** : chaque nouvelle réponse sur le site d'enquête déclenche automatiquement la mise à jour des données et le ré-entraînement du modèle.

---

## Contexte et problématique

### Le problème

Les étudiants de l'UDO ont du mal à :
- Estimer un prix de loyer raisonnable pour un logement
- Connaître les quartiers accessibles à pied selon leur budget
- Identifier les caractéristiques qui influencent le prix (modernité, équipements, distance)

### La solution

Un système de prédiction et de recommandation basé sur :
- Des données réelles du marché (annonces web + enquêtes terrain)
- Un modèle de machine learning (RandomForest)
- Une interface utilisateur intuitive (dashboard web)

---

## Objectifs

1. **Collecter des données** sur le marché locatif étudiant autour de l'UDO
2. **Construire un modèle** de prédiction des prix de location
3. **Créer un dashboard** pour estimer les prix et recommander des logements
4. **Déployer le système** pour qu'il soit accessible aux étudiants
5. **Documenter le processus** pour la reproductibilité

---

## Architecture technique

```
┌─────────────────────────────────────────────────────────────────┐
│                    Sources de données                          │
├──────────────────────┬──────────────────────┬───────────────────┤
│  Scraper web         │  Site d'enquête      │  Enquête terrain   │
│  (selogercm.com)     │  (Vercel + Apps S.)  │  (PDF → CSV)       │
└──────────┬───────────┴──────────┬───────────┴──────────┬────────┘
           │                      │                      │
           v                      v                      v
┌─────────────────────────────────────────────────────────────────┐
│  data/annonces_brutes.csv  │  data/enquete_site.csv   │  terrain │
└─────────────────────────────────────────────────────────────────┘
                              │
                              v
┌─────────────────────────────────────────────────────────────────┐
│  Pipeline de traitement                                           │
├─────────────────────────────────────────────────────────────────┤
│  fusionner.py     → fusionne toutes les sources                  │
│  nettoyage.py     → normalise, valide, crée les features         │
│  train.py         → entraîne le modèle RandomForest               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              v
┌─────────────────────────────────────────────────────────────────┐
│  data/annonces_propres.csv  │  models/modele_prix.joblib         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              v
┌─────────────────────────────────────────────────────────────────┐
│  Dashboard Streamlit (src/api/app.py)                            │
│  - Onglet 1 : Prédiction de prix                                 │
│  - Onglet 2 : Recommandation par budget                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Sources de données

### 1. Scraper web (selogercm.com)

**Script** : `src/scraper/selogercm.py`

**Données collectées** :
- Quartier
- Type de bien (chambre simple/moderne, studio simple/moderne)
- Prix (FCFA)
- Description
- URL de l'annonce

**Processus** :
```bash
python src/scraper/selogercm.py
```

Le scraper enregistre les annonces dans `data/annonces_brutes.csv` et reprend automatiquement là où il s'était arrêté (checkpoint `data/.deja_scrape.txt`).

### 2. Site d'enquête (Vercel + Google Apps Script)

**Fichiers** :
- `site/index.html` : formulaire web
- `scripts/backend_site.gs` : backend Apps Script

**Données collectées** :
- Quartier (liste + saisie libre)
- Type de logement
- Superficie, nombre de pièces
- Équipements (eau, électricité Socadel, Wi-Fi, clim...)
- Prix mensuel, caution
- Campus concerné, distance, temps de marche
- Qualité (toilettes, cuisine, placard) → validation "moderne"

**Processus** :
1. Déployer le backend Apps Script (mode "Application Web", accès "Tout le monde")
2. Copier l'URL `/exec` dans `site/index.html`
3. Déployer le dossier `site/` sur Vercel
4. Diffuser le lien aux étudiants

**Export des réponses** :
- Automatique : le dashboard télécharge le CSV depuis `WEB_APP_URL?format=csv`
- Manuel : Google Sheet → Fichier → Télécharger → CSV

### 3. Enquête terrain

**Fichier** : `docs/questionnaire_terrain.pdf`

**Données collectées** :
- Quartier, repère, source (agence/Facebook/bouche-à-oreille)
- Caractéristiques (type, surface, pièces, SDB, meublé)
- Équipements détaillés
- Prix et caution
- Accessibilité UDO (campus, distance, temps de marche)
- Qualitatif (profil locataire, quartier recherché, remarques)

**Processus** :
1. Imprimer le PDF
2. Les enquêteurs remplissent une fiche par logement
3. Retranscrire dans `data/modele_collecte.csv`
4. Exporter en `data/terrain.csv`
5. Intégrer via la pipeline (`fusionner.py`)

---

## Pipeline de traitement

### 1. Fusion des sources (`src/preprocessing/fusionner.py`)

**Entrées** :
- `data/annonces_brutes.csv` (scraper)
- `data/enquete_site.csv` (site d'enquête)
- `data/terrain.csv` (enquête terrain, optionnel)

**Sortie** : `data/annonces_all.csv`

**Fonctionnalités** :
- Normalise les colonnes des différentes sources
- Ajoute une colonne `source` pour tracer l'origine
- Déduplique par URL (pour les annonces web)

**Exécution** :
```bash
python src/preprocessing/fusionner.py
```

### 2. Nettoyage et feature engineering (`src/preprocessing/nettoyage.py`)

**Entrée** : `data/annonces_all.csv`

**Sortie** : `data/annonces_propres.csv`

**Fonctionnalités** :
- Normalise les quartiers (accents, casse, variantes : "ange raphael" → "ange raphaël")
- Normalise les types de bien (chambre_simple, chambre_moderne, studio_simple, studio_moderne)
- Convertit les équipements en booléens (meuble, eau, elec, wifi, clim...)
- Crée la variable `temps_marche_min` (distance / 83 m/min)
- Encode le campus le plus proche (pk17, ndogbong, ange_raphaël)
- Supprime les valeurs aberrantes (prix > 500 000 FCFA, surface > 200 m²)

**Exécution** :
```bash
python src/preprocessing/nettoyage.py
```

### 3. Entraînement du modèle (`src/models/train.py`)

**Entrée** : `data/annonces_propres.csv`

**Sortie** : `models/modele_prix.joblib`

**Algorithme** : RandomForestRegressor

**Features utilisées** :
- `type_bien` (encodé)
- `quartier` (encodé)
- `superficie_m2`
- `nb_pieces`
- `nb_sdb`
- `meuble`
- `eau`, `elec`, `wifi`, `clim`
- `distance_u_m` (au campus le plus proche)
- `temps_marche_min`

**Cible** : `prix_fcfa`

**Métriques** :
- R² (coefficient de détermination)
- MAE (erreur absolue moyenne)
- RMSE (erreur quadratique moyenne)

**Exécution** :
```bash
python src/models/train.py
```

---

## Modèle de prédiction

### Choix de l'algorithme

**RandomForestRegressor** a été choisi pour :
- Sa robustesse aux données hétérogènes
- Sa capacité à capturer des relations non linéaires
- Sa résistance au surapprentissage (bagging)
- Son interprétabilité (feature importance)

### Performance

Avec les données actuelles (~20 annonces nettoyées), le modèle atteint :
- **R² ≈ 0.31** (variabilité expliquée : 31%)
- **MAE ≈ 25 000 FCFA** (erreur moyenne de prédiction)

⚠️ La performance est limitée par la taille du dataset. L'enquête terrain permettra d'augmenter significativement la qualité du modèle.

### Feature importance

Les features les plus influentes sur le prix sont :
1. `type_bien` (chambre moderne vs simple)
2. `quartier` (emplacement)
3. `superficie_m2`
4. `temps_marche_min`

---

## Dashboard Streamlit

**Fichier** : `src/api/app.py`

### Onglet 1 — Estimer le loyer d'un logement

L'étudiant décrit un logement et le modèle prédit son prix.

**Champs** :
- Quartier (liste déroulante)
- Type de logement (chambre simple/moderne, studio simple/moderne)
- Superficie (m²)
- Nombre de pièces
- Nombre de salles de bain
- Équipements (meublé, eau, électricité, Wi-Fi, clim)

**Résultat** :
- Prix estimé (FCFA)
- Fourchette (moyenne du marché étudiant)
- Accessibilité à pied (badge vert/rouge)
- Temps de marche au campus le plus proche

### Onglet 2 — Trouver un logement selon mon budget

L'étudiant entre son budget et le système recommande les options.

**Champs** :
- Budget mensuel (slider 10k-150k FCFA)
- Types de logement (optionnel)

**Algorithme** :
1. Estime le prix de chaque combinaison quartier × type
2. Filtre ≤ budget
3. Trie par accessibilité (marchable d'abord, puis temps de marche, puis prix)
4. Affiche les options sous forme de cartes

**Résultat** :
- Quartier, type, prix estimé
- Temps de marche
- Reste du budget
- Badge "À pied" ou "Transport"

### Synchro automatique

À chaque ouverture du dashboard, `src/auto_update.py` :
1. Télécharge le CSV depuis le site d'enquête
2. Compare avec la version précédente (hash MD5)
3. Si nouvelles réponses → relance la pipeline (fusionner → nettoyage → train)
4. Affiche le statut dans la sidebar

### Design

- Bannière dégradé bleu institutionnel avec logos UDO + projet
- Responsive (desktop / mobile)
- Cartes CSS pour les résultats
- Footer Streamlit masqué

### Lancement

**Local** :
```bash
streamlit run src/api/app.py
```

**Cloud** : https://share.streamlit.io (repo `Dorian2004-pro/projet-logement-udo`, branche `main`, fichier `src/api/app.py`)

---

## Site d'enquête

**Fichier** : `site/index.html`

### Fonctionnalités

- Quartier : liste déroulante + champ libre "Autre"
- Type de logement : liste déroulante
- Prix : saisie libre validée (1 000 - 5 000 000 FCFA)
- Section Qualité : 3 cases (toilettes, cuisine, placard) + question "moderne ?"
- Équipements, contexte, campus, distance
- Bouton "Télécharger les réponses (CSV)"

### Déploiement

1. **Backend Apps Script** :
   - Aller sur script.google.com
   - Coller `scripts/backend_site.gs`
   - Déployer "Application Web" → "Tout le monde"
   - Copier l'URL `/exec`

2. **Frontend Vercel** :
   - Remplacer `__APPS_SCRIPT_URL__` dans `site/index.html` par l'URL backend
   - Aller sur vercel.com → Add New Project
   - Glisser le dossier `site/`
   - Deploy

### Architecture

```
[Site Vercel] --(POST)--> [Apps Script] --> Google Sheet
       |                                    |
       +--- bouton CSV ---------------------+
```

---

## Enquête terrain

**Fichier** : `docs/questionnaire_terrain.pdf`

### Structure de la fiche

| Section | Contenu |
|---------|---------|
| A. Identification | Quartier, repère, source |
| B. Caractéristiques | Type, surface, pièces, SDB, meublé |
| C. Équipements | Eau, Socadel, électrogène, Wi-Fi, clim, parking, gardiennage, piscine |
| D. Prix | Loyer mensuel, période, caution (mois), frais annexes |
| E. Accessibilité UDO | Campus, distance, temps de marche, marchable |
| F. Qualitatif | Profil locataire, quartier recherché, négociabilité, disponibilité, remarques |

### Processus

1. Imprimer le PDF
2. Enquêteurs : 50-100 fiches sur les zones cibles (Limicoff, PK 17, Ange Raphaël)
3. Retranscription dans `data/modele_collecte.csv`
4. Export en `data/terrain.csv`
5. Intégration via `fusionner.py`

---

## Déploiement

### GitHub

**Repo** : https://github.com/Dorian2004-pro/projet-logement-udo

**Structure** :
```
projet-logement/
├── data/                    # CSV de données
├── models/                  # Modèle entraîné
├── site/                    # Site d'enquête
├── scripts/                 # Scripts utilitaires
├── src/                     # Code source
│   ├── api/                 # Dashboard Streamlit
│   ├── auto_update.py       # Synchro auto
│   ├── config.py            # Configuration
│   ├── scraper/             # Collecte web
│   ├── preprocessing/      # Fusion + nettoyage
│   └── models/              # Entraînement
├── docs/                    # Documentation
├── requirements.txt         # Dépendances Python
└── README.md
```

### Streamlit Cloud

**URL** : https://share.streamlit.io

**Configuration** :
- Repository : `Dorian2004-pro/projet-logement-udo`
- Branch : `main`
- Main file path : `src/api/app.py`
- Python version : 3.11 ou 3.12

**Limites** :
- Le filesystem est en lecture seule → la synchro auto ne peut pas ré-entraîner le modèle
- Le dashboard cloud affiche les données figées au moment du `git push`
- Le dashboard local reste la version vivante (architecture hybride)

### Mise à jour du cloud

```bash
# 1. Sync locale
python src/auto_update.py --force

# 2. Commit
git add -A
git commit -m "Mise à jour"

# 3. Push
git push

# 4. Reboot cloud (sur share.streamlit.io)
Manage app → Reboot
```

---

## Résultats et analyses

### Données collectées

- **Scraper web** : 111 annonces
- **Site d'enquête** : 31 réponses (en cours)
- **Enquête terrain** : à venir

### Quartiers couverts

Limicoff, PK 17, Rue Ange Raphaël, Bonamoussadi, Akwa Nord, Deido, Cité des Palmiers, Ndokoti, Ndogbong, Bali, Lendi, Basson, etc.

### Prix observés

- **Chambre simple** : 15 000 - 25 000 FCFA
- **Chambre moderne** : 20 000 - 35 000 FCFA
- **Studio simple** : 30 000 - 50 000 FCFA
- **Studio moderne** : 40 000 - 70 000 FCFA

### Accessibilité

- **À pied** (≤ 20 min) : Limicoff, PK 17, Rue Ange Raphaël
- **Transport requis** : Bonamoussadi, Akwa Nord, Deido

---

## Limites et perspectives

### Limites actuelles

1. **Taille du dataset** : ~20 annonces nettoyées → performance modèle limitée
2. **Qualité des données** : annonces web biaisées (prix élevés), peu de données terrain
3. **Cloud read-only** : le dashboard cloud ne se met pas à jour automatiquement
4. **Géolocalisation** : distances estimées par tableau manuel (pas de carte interactive)

### Perspectives

1. **Augmenter le dataset** : enquête terrain (50-100 fiches), diffusion du site d'enquête
2. **Améliorer le modèle** : essayer d'autres algorithmes (XGBoost, Gradient Boosting)
3. **Carte interactive** : intégrer Folium pour visualiser les logements sur une carte
4. **Backend temps réel** : passer sur une vraie base de données + API pour le cloud
5. **Alertes** : notifier les étudiants quand un logement correspondant à leur critère apparaît

---

## Guide d'utilisation

### Pour les développeurs

**Cloner le repo** :
```bash
git clone https://github.com/Dorian2004-pro/projet-logement-udo.git
cd projet-logement-udo
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Lancer le scraper** :
```bash
python src/scraper/selogercm.py
```

**Traiter les données** :
```bash
python src/preprocessing/fusionner.py
python src/preprocessing/nettoyage.py
python src/models/train.py
```

**Lancer le dashboard** :
```bash
streamlit run src/api/app.py
```

### Pour les enquêteurs

1. Imprimer `docs/questionnaire_terrain.pdf`
2. Remplir une fiche par logement visité
3. Retranscrire dans `data/modele_collecte.csv`
4. Suivre les instructions du document pour l'export

### Pour les étudiants

1. Aller sur le site d'enquête (lien Vercel)
2. Remplir le formulaire avec votre logement actuel
3. Consulter le dashboard (URL Streamlit Cloud) pour estimer les prix

---

## Annexes

### Dépendances Python

- pandas : manipulation de données
- scikit-learn : RandomForest
- joblib : sérialisation du modèle
- streamlit : dashboard
- requests : téléchargement CSV
- python-pptx : génération PowerPoint

### Références

- Documentation Streamlit : https://docs.streamlit.io
- Documentation scikit-learn : https://scikit-learn.org
- Google Apps Script : https://developers.google.com/apps-script

---

**Version** : 1.0  
**Date** : Décembre 2026  
**Auteurs** : Groupe de génie logiciel — Université de Douala
