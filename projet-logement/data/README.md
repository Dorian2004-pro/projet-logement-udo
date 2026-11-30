# Structure du CSV pour l'enquête Google Forms / terrain

Export Google Forms : `Fichier > Télécharger > CSV`. Le script
`src/scraper/collecte.py → import_from_csv()` adapte les colonnes.

## Colonnes cibles (adapter les noms dans import_from_csv si besoin)

| Colonne | Description | Exemple |
|---------|-------------|---------|
| type_bien | Chambre simple/moderne, Studio simple/moderne | chambre_moderne |
| quartier | Quartier du logement | Limicoff |
| superficie_m2 | Surface approximative | 15 |
| nb_pieces | Nombre de pièces | 1 |
| nb_sdb | Salles de bain | 1 |
| meuble | Meublé ? | oui |
| eau | Eau courante ? | oui |
| electricite | Électricité (Socadel) ? | oui |
| groupe_electrogene | Groupe électrogène ? | non |
| internet | Internet/Wi-Fi ? | oui |
| climatisation | Climatisation ? | non |
| prix_fcfa | Loyer mensuel en FCFA | 20000 |
| caution_mois | Caution en mois de loyer (1-12) | 2 |
| distance_u_m | Distance au campus UDO le plus proche (m) | 800 |
| etudiant_udo | Répondant étudiant de l'UDO ? | oui |

## Contexte marché étudiant (retour terrain)

- Cible : **chambres étudiantes** proches de l'UDO
- L'UDO a **plusieurs sites** : **PK 17, Ndogbong, rue Ange Raphaël**
- La distance se mesure au **campus le plus proche**
- Zones clés : **Limicoff, PK 17, rue Ange Raphaël, Bonamoussadi, Akwa Nord,
  Deïdo, Cité des Palmiers, Ndogbong (INSET), Bali, Ndokoti**
- Critère étudiant : pouvoir **marcher jusqu'au campus** (≤ ~20 min ≈ 1,6 km ;
  vitesse de marche ~83 m/min → variables `temps_marche_min`, `accessible_pied`)
- Fourchette prix : **15 000 – 25 000 FCFA/mois** pour l'étudiant moyen
- Caution : parfois jusqu'à **1 an** de loyer demandé à l'avance
- Électricité : fournisseur **Socadel** (ex-ENEO)
