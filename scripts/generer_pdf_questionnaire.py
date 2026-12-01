"""
Génère le questionnaire de terrain PDF (docs/questionnaire_terrain.pdf).

Lancement : .venv/bin/python scripts/generer_pdf_questionnaire.py
"""

from pathlib import Path
from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "questionnaire_terrain.pdf"


class PDF(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 10)
        self.set_text_color(120)
        self.cell(0, 6, "Questionnaire d'enquete terrain - Marche locatif etudiant - UDO Douala",
                  new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_draw_color(13, 59, 122)
        self.set_line_width(0.4)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(2)

    def footer(self):
        self.set_y(-12)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(140)
        self.cell(0, 8, f"Page {self.page_no()}/{{nb}} - Projet academique - Reponses anonymes",
                  align="C")

    def section(self, titre):
        self.set_font("helvetica", "B", 12)
        self.set_text_color(13, 59, 122)
        self.cell(0, 9, titre, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0)

    def question(self, label, width=None):
        self.set_font("helvetica", "", 10)
        if width:
            self.cell(width, 6, label)
        else:
            self.multi_cell(0, 6, label)

    def ligne(self, label="", n=1):
        for _ in range(n):
            self.set_font("helvetica", "", 10)
            self.cell(0, 6, label)
            self.ln(6)


def cases(pdf, options, y_start=None):
    """Affiche des cases a cocher sur une ou plusieurs lignes."""
    pdf.set_font("helvetica", "", 9)
    x = pdf.get_x()
    y = pdf.get_y()
    for opt in options:
        # case
        pdf.rect(x, y + 1, 3.5, 3.5)
        pdf.set_xy(x + 5, y)
        pdf.cell(pdf.get_string_width(opt) + 6, 5, opt)
        x = pdf.get_x() + 4
        if x > 185:
            pdf.set_xy(12, y + 6)
            x = 12
            y += 6
    pdf.set_xy(12, y + 6)
    pdf.ln(1)


def build():
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(True, 15)
    pdf.add_page()
    pdf.set_left_margin(12)
    pdf.set_right_margin(12)

    # ---------- Titre ----------
    pdf.set_font("helvetica", "B", 16)
    pdf.set_text_color(13, 59, 122)
    pdf.multi_cell(0, 9, "FICHE ENQUETE - LOGEMENT ETUDIANT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    pdf.set_text_color(60)
    pdf.multi_cell(0, 6,
        "Marche locatif etudiant autour de l'Universite de Douala (UDO). "
        "Une fiche par logement. Cible : chambres et studios proches des "
        "campus PK 17, Ndogbong et rue Ange Raphael.", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # ---------- A. Le logement ----------
    pdf.section("A. LE LOGEMENT")
    pdf.question("Quartier :")
    cases(pdf, ["Limicoff", "PK 17", "Rue Ange Raphael", "Bonamoussadi",
                "Akwa Nord", "Deido", "Cite des Palmiers", "Ndokoti",
                "Ndogbong", "Bali", "Autre : ____________"])

    pdf.ligne("Rue / adresse precise (optionnel) : _______________________________________________")
    pdf.set_font("helvetica", "I", 8)
    pdf.cell(0, 5, "Ex : Rue des Princesses, Lotissement PK14, Cite UDO...",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 10)

    pdf.question("Type de logement :")
    cases(pdf, ["Chambre simple", "Chambre moderne", "Studio simple",
                "Studio moderne", "Autre : ____________"])
    pdf.set_font("helvetica", "I", 8)
    pdf.cell(0, 5, "Rappel : 'Moderne' = toilettes priva\u00e9es + cuisine + placard.",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 10)

    pdf.ligne("Superficie (m2) : ________      Pieces : ________      Salles de bain : ________")
    pdf.ligne("Meuble ?  [ ] Oui   [ ] Non      Source : [ ] Facebook  [ ] Agence  [ ] Etudiant  [ ] Panneau  [ ] Autre : ________")

    # ---------- B. Prix et qualite ----------
    pdf.section("B. PRIX ET QUALITE")
    pdf.ligne("Loyer mensuel : ________ FCFA      Periode : [ ] Mensuel [ ] Trimestriel [ ] Semestriel [ ] Annuel")
    pdf.ligne("Caution : ________ mois de loyer      Autres frais : ________ FCFA/mois")

    pdf.question("Validation 'logement moderne' - cocher ce qui existe :")
    cases(pdf, ["Toilettes priva\u00e9es", "Cuisine", "Placard / rangement"])
    pdf.ligne("Le logement est-il 'moderne' (les 3 elements) ?  [ ] Oui   [ ] Non   [ ] Je ne sais pas")
    pdf.ligne("Precisions qualite : ______________________________________________________________________")
    pdf.ligne("__________________________________________________________________________________________")

    # ---------- C. Equipements ----------
    pdf.section("C. EQUIPEMENTS")
    equip = ["Eau courante", "Electricite (Socadel)", "Groupe electrogene",
             "Internet / Wi-Fi", "Climatisation", "Parking",
             "Gardiennage / securite", "Piscine"]
    x = 12
    y = pdf.get_y()
    for i, e in enumerate(equip):
        if i % 2 == 0 and i > 0:
            y += 6
            x = 12
        col = x
        pdf.set_xy(col, y)
        pdf.rect(col, y + 1, 3.5, 3.5)
        pdf.set_xy(col + 5, y)
        pdf.cell(80, 5, e)
        pdf.set_xy(col + 90, y)
        pdf.rect(col + 90, y + 1, 3.5, 3.5)
        pdf.set_xy(col + 95, y)
        pdf.cell(80, 5, "Non")
        x = col + 105
    pdf.set_xy(12, y + 8)
    pdf.ln(2)

    # ---------- D. Accessibilite ----------
    pdf.section("D. ACCESSIBILITE AUX CAMPUS UDO")
    pdf.ligne("Campus le plus proche : [ ] PK 17   [ ] Ndogbong   [ ] Rue Ange Raphael   [ ] Autre : ________")
    pdf.ligne("Distance approximative : ________ m      Temps de marche : ________ min")
    pdf.ligne("L'etudiant peut-il y aller a pied ?  [ ] Oui   [ ] Non")

    # ---------- E. Contexte ----------
    pdf.section("E. CONTEXTE ET OBSERVATIONS")
    pdf.question("Profil du locataire type :")
    cases(pdf, ["Etudiant", "Jeune actif", "Famille", "Expatrie"])
    pdf.ligne("Quartier recherche par les etudiants ?  [ ] Tres   [ ] Moyennement   [ ] Peu")
    pdf.ligne("Negociabilite du prix :  [ ] Fixe   [ ] Negociable   [ ] Tres negociable")
    pdf.ligne("Disponibilite :  [ ] Disponible   [ ] Occupe   [ ] Liste d'attente")
    pdf.ligne("Remarques libres : ___________________________________________________________________")
    pdf.ligne("__________________________________________________________________________________________")
    pdf.ligne("__________________________________________________________________________________________")

    # ---------- Synthese ----------
    pdf.add_page()
    pdf.section("GRILLE DE SYNTHESE (fin de journee)")
    pdf.set_font("helvetica", "", 8)
    headers = ["Quartier", "Nb fiches", "Prix min", "Prix median", "Prix max", "Chambres", "Studios"]
    widths = [45, 20, 25, 25, 25, 25, 25]
    pdf.set_fill_color(230, 240, 250)
    for h, w in zip(headers, widths):
        pdf.cell(w, 7, h, border=1, fill=True)
    pdf.ln()
    for q in ["Limicoff", "PK 17", "Rue Ange Raphael", "Bonamoussadi", "Akwa Nord",
              "Deido", "Cite des Palmiers", "Ndogbong", "Bali", "Ndokoti", "Autres : ________"]:
        pdf.cell(widths[0], 7, q, border=1)
        for w in widths[1:]:
            pdf.cell(w, 7, "", border=1)
        pdf.ln()
    pdf.ln(4)
    pdf.question("Observations de terrain pour le rapport :")
    for _ in range(4):
        pdf.ligne("- ____________________________________________________________________________________")

    pdf.output(str(OUTPUT))
    print(f"PDF genere -> {OUTPUT}")


if __name__ == "__main__":
    build()
