"""
Génère la présentation PowerPoint pour la soutenance du projet.

Usage:
    python scripts/generer_presentation.py

Le fichier généré : docs/presentation.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# Configuration des couleurs
BLEU = RGBColor(13, 59, 122)
BLEU_CLAIR = RGBColor(21, 101, 192)
VERT = RGBColor(25, 135, 84)
GRIS = RGBColor(60, 60, 60)
BLANC = RGBColor(255, 255, 255)


def creer_presentation():
    prs = Presentation()

    # ============================================
    # Slide 1: Titre
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

    # Fond bleu
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BLEU

    # Titre
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.text = "Prédiction du marché locatif étudiant"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(36)
    title_para.font.bold = True
    title_para.font.color.rgb = BLANC
    title_para.alignment = PP_ALIGN.CENTER

    # Sous-titre
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(9), Inches(1))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "Université de Douala — Campus PK 17, Ndogbong, Rue Ange Raphaël"
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.font.size = Pt(20)
    subtitle_para.font.color.rgb = RGBColor(200, 200, 200)
    subtitle_para.alignment = PP_ALIGN.CENTER

    # Auteurs
    authors_box = slide.shapes.add_textbox(Inches(0.5), Inches(5), Inches(9), Inches(0.8))
    authors_frame = authors_box.text_frame
    authors_frame.text = "Groupe de génie logiciel"
    authors_para = authors_frame.paragraphs[0]
    authors_para.font.size = Pt(18)
    authors_para.font.color.rgb = BLANC
    authors_para.alignment = PP_ALIGN.CENTER

    # Date
    date_box = slide.shapes.add_textbox(Inches(0.5), Inches(6), Inches(9), Inches(0.5))
    date_frame = date_box.text_frame
    date_frame.text = "Décembre 2026"
    date_para = date_frame.paragraphs[0]
    date_para.font.size = Pt(16)
    date_para.font.color.rgb = RGBColor(180, 180, 180)
    date_para.alignment = PP_ALIGN.CENTER

    # ============================================
    # Slide 2: Contexte et problématique
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content
    slide.shapes.title.text = "Contexte et problématique"

    content = slide.placeholders[1].text_frame
    content.text = "Problème :"

    p = content.add_paragraph()
    p.text = "• Les étudiants de l'UDO ont du mal à estimer un prix de loyer raisonnable"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Difficulté à connaître les quartiers accessibles à pied selon leur budget"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Manque de visibilité sur les caractéristiques qui influencent le prix"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Solution :"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Système de prédiction basé sur des données réelles du marché"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Dashboard pour estimer les prix et recommander des logements"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Collecte multi-sources : web, enquête en ligne, terrain"
    p.level = 1

    # ============================================
    # Slide 3: Objectifs
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Objectifs du projet"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "1. Collecter des données sur le marché locatif étudiant autour de l'UDO"
    p.level = 0

    p = content.add_paragraph()
    p.text = "2. Construire un modèle de prédiction des prix de location"
    p.level = 0

    p = content.add_paragraph()
    p.text = "3. Créer un dashboard pour estimer les prix et recommander des logements"
    p.level = 0

    p = content.add_paragraph()
    p.text = "4. Déployer le système pour qu'il soit accessible aux étudiants"
    p.level = 0

    p = content.add_paragraph()
    p.text = "5. Documenter le processus pour la reproductibilité"
    p.level = 0

    # ============================================
    # Slide 4: Architecture technique
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Architecture technique"

    content = slide.placeholders[1].text_frame
    content.text = "Pipeline de données :"

    p = content.add_paragraph()
    p.text = "Sources → Fusion → Nettoyage → Entraînement → Dashboard"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Technologies :"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Python (pandas, scikit-learn, streamlit)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Machine Learning : RandomForest"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Google Apps Script (backend enquête)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Vercel (hébergement site d'enquête)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Streamlit Cloud (dashboard)"
    p.level = 1

    # ============================================
    # Slide 5: Sources de données
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Sources de données"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "1. Scraper web (selogercm.com)"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• 111 annonces collectées automatiquement"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Reprise automatique (checkpoint)"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "2. Site d'enquête (Vercel + Google Apps Script)"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Formulaire web diffusé aux étudiants"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Stockage dans Google Sheet + export CSV"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• 31 réponses collectées (en cours)"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "3. Enquête terrain (PDF)"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Fiches papier remplies par enquêteurs"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Retranscription CSV → intégration pipeline"
    p.level = 1

    # ============================================
    # Slide 6: Pipeline de traitement
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Pipeline de traitement"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "1. Fusion (fusionner.py)"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Combine les 3 sources de données"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Normalise les colonnes"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Déduplique par URL"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "2. Nettoyage (nettoyage.py)"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Normalise quartiers et types de bien"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Convertit équipements en booléens"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Crée feature temps_marche_min"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Supprime valeurs aberrantes"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "3. Entraînement (train.py)"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• RandomForestRegressor"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Features : type, quartier, superficie, équipements, distance"
    p.level = 1

    # ============================================
    # Slide 7: Modèle de prédiction
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Modèle de prédiction"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "Algorithme : RandomForestRegressor"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Robuste aux données hétérogènes"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Capture les relations non linéaires"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Résistant au surapprentissage"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Performance actuelle (~20 annonces nettoyées) :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• R² ≈ 0.31 (31% de variabilité expliquée)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• MAE ≈ 25 000 FCFA (erreur moyenne)"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Features les plus influentes :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "1. Type de bien (moderne vs simple)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "2. Quartier (emplacement)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "3. Superficie"
    p.level = 1

    p = content.add_paragraph()
    p.text = "4. Temps de marche"
    p.level = 1

    # ============================================
    # Slide 8: Dashboard Streamlit
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Dashboard Streamlit"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "Onglet 1 : Estimer le loyer d'un logement"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• L'étudiant décrit un logement"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Le modèle prédit le prix"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Affiche la fourchette marché et l'accessibilité"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Onglet 2 : Trouver selon mon budget"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• L'étudiant entre son budget"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Le système recommande les options"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Trie par accessibilité puis prix"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Fonctionnalités :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Synchro automatique des réponses du site"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Design responsive (desktop/mobile)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Déployé sur Streamlit Cloud"
    p.level = 1

    # ============================================
    # Slide 9: Site d'enquête
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Site d'enquête"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "Architecture :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Frontend : HTML/JS (Vercel)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Backend : Google Apps Script"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Stockage : Google Sheet"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Fonctionnalités :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Quartier : liste + saisie libre"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Prix : validation automatique"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Section Qualité : validation 'moderne'"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Bouton télécharger CSV"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Avantages :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Gratuit (Vercel + Google)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Accessible depuis mobile"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Intégration automatique pipeline"
    p.level = 1

    # ============================================
    # Slide 10: Résultats
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Résultats"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "Données collectées :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Scraper web : 111 annonces"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Site d'enquête : 31 réponses"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Enquête terrain : à venir"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Prix observés (FCFA/mois) :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Chambre simple : 15 000 - 25 000"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Chambre moderne : 20 000 - 35 000"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Studio simple : 30 000 - 50 000"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Studio moderne : 40 000 - 70 000"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Quartiers accessibles à pied (≤ 20 min) :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Limicoff, PK 17, Rue Ange Raphaël"
    p.level = 1

    # ============================================
    # Slide 11: Limites et perspectives
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Limites et perspectives"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "Limites actuelles :"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Taille du dataset limitée (~20 annonces nettoyées)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Données web biaisées (prix élevés)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Cloud read-only (dashboard figé)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Distances estimées (pas de carte interactive)"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Perspectives :"
    p.level = 0
    p.font.bold = True

    p = content.add_paragraph()
    p.text = "• Augmenter le dataset (enquête terrain)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Tester d'autres algorithmes (XGBoost)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Carte interactive (Folium)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Backend temps réel (base de données + API)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Système d'alertes pour les étudiants"
    p.level = 1

    # ============================================
    # Slide 12: Conclusion
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Conclusion"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "Ce projet a permis de :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Collecter des données multi-sources sur le marché locatif étudiant"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Construire un pipeline de traitement automatique"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Développer un dashboard fonctionnel et déployé"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Mettre en place une architecture auto-alimentée"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Le système est opérationnel et prêt à être enrichi avec les données terrain."
    p.level = 0
    p.font.italic = True

    # ============================================
    # Slide 13: Déploiement
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Déploiement"

    content = slide.placeholders[1].text_frame
    content.text = ""

    p = content.add_paragraph()
    p.text = "GitHub :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "https://github.com/Dorian2004-pro/projet-logement-udo"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Streamlit Cloud :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "https://share.streamlit.io"
    p.level = 1

    p = content.add_paragraph()
    p.text = "Repository : Dorian2004-pro/projet-logement-udo"
    p.level = 1

    p = content.add_paragraph()
    p.text = "Fichier : src/api/app.py"
    p.level = 1

    p = content.add_paragraph()
    p.text = ""
    p.level = 0

    p = content.add_paragraph()
    p.text = "Architecture hybride :"
    p.level = 0

    p = content.add_paragraph()
    p.text = "• Dashboard local : version vivante (synchro auto)"
    p.level = 1

    p = content.add_paragraph()
    p.text = "• Dashboard cloud : figé au dernier push"
    p.level = 1

    # ============================================
    # Slide 14: Merci
    # ============================================
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

    # Fond bleu
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BLEU

    # Titre
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.text = "Merci de votre attention"
    title_para = title_frame.paragraphs[0]
    title_para.font.size = Pt(40)
    title_para.font.bold = True
    title_para.font.color.rgb = BLANC
    title_para.alignment = PP_ALIGN.CENTER

    # Questions
    q_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.5), Inches(9), Inches(1))
    q_frame = q_box.text_frame
    q_frame.text = "Questions ?"
    q_para = q_frame.paragraphs[0]
    q_para.font.size = Pt(28)
    q_para.font.color.rgb = RGBColor(200, 200, 200)
    q_para.alignment = PP_ALIGN.CENTER

    # Sauvegarde
    output_path = "/home/mbaih/Bureau/projet-logement/docs/presentation.pptx"
    prs.save(output_path)
    print(f"Présentation générée : {output_path}")


if __name__ == "__main__":
    creer_presentation()
