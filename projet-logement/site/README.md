# 🌐 Site d'enquête — Logement étudiant UDO

Site web gratuit pour collecter les réponses de l'enquête, hébergé sur **Vercel**,
avec backend **Google Apps Script** (stockage dans Google Sheets + export CSV).

## Architecture

```
Visiteur → site Vercel (index.html) → POST JSON → Apps Script → Google Sheet
                                                        ↑
                              Bouton "Télécharger CSV" ← doGet ?format=csv
                                        ↓
                              data/enquete_forms.csv → pipeline
```

## Déploiement en 2 temps (≈ 15 min, tout gratuit)

### Étape 1 — Backend Google Apps Script

1. Allez sur **script.google.com** (compte Google du groupe)
2. **Nouveau projet** → collez le contenu de `scripts/backend_site.gs`
3. **Déployer → Nouvelle implémentation** :
   - Exécuter en tant que : **Moi**
   - Qui y a accès : **Tout le monde** ⚠️ (obligatoire pour le site)
4. **Déployer** → copiez l'URL (se termine par `/exec`)

### Étape 2 — Frontend sur Vercel

1. Allez sur **vercel.com** → connectez GitHub ou utilisez le drag & drop
2. Option A (le plus simple) : dans `index.html`, remplacez `__APPS_SCRIPT_URL__`
   par l'URL du backend, puis sur vercel.com → **Add New → Project** →
   glissez-déposez le dossier `site/`
3. Option B : poussez le dossier `site/` sur GitHub → **Import** dans Vercel

### Étape 3 — Tester

- Ouvrez l'URL Vercel → remplissez le formulaire → "Envoyer"
- Vérifiez que la réponse arrive dans la Google Sheet créée
- Cliquez "Télécharger les réponses (CSV)" → vous obtenez le CSV

## Importer les réponses dans la pipeline

```bash
cd ~/Bureau/projet-logement
# 1. Renommez le CSV téléchargé :
mv ~/Téléchargements/Reponses*.csv data/enquete_forms.csv
# 2. Lancez la chaîne :
source .venv/bin/activate
python src/preprocessing/fusionner.py
python src/preprocessing/nettoyage.py
python src/models/train.py
```

> Le CSV exporté utilise déjà les **noms de colonnes du schéma interne**
> (pas besoin de mapping Forms) — `normaliser_reponses` les laisse passer telles quelles.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `site/index.html` | Le site complet (formulaire + bouton CSV) — un seul fichier |
| `scripts/backend_site.gs` | Backend Apps Script (doPost + doGet CSV) |
| `scripts/google_form_setup.gs` | (Alternative) création d'un Google Form classique |

## Avantages vs Google Forms

- ✅ Design aux couleurs du projet, mobile-friendly
- ✅ Logique métier côté client (distance quartier→campus calculée en JS)
- ✅ Collecte structurée directement au bon format CSV
- ✅ URL propre à partager : `votre-projet.vercel.app`
- ✅ 100% gratuit (Vercel + Google)
