/**
 * Google Apps Script — Backend du site d'enquête "Logement étudiant UDO".
 *
 * Ce script :
 *  - doPost(e)  : reçoit les réponses du site web → les ajoute à la Sheet
 *  - doGet(e)   : ?format=csv → télécharge TOUTES les réponses en CSV
 *
 * DÉPLOIEMENT (obligatoire, une seule fois) :
 *  1. https://script.google.com → Nouveau projet → coller ce fichier
 *  2. Déployer → Nouvelle implémentation
 *     - Exécuter en tant que : "Moi"
 *     - Qui y a accès : "Tout le monde"   ← IMPORTANT pour le site web
 *  3. Copier l'URL de déploiement (…/exec)
 *  4. La coller dans site/index.html à la place de __APPS_SCRIPT_URL__
 */

// Colonnes de la Sheet = schéma de la pipeline (fusionner.py)
var COLONNES = [
  "source","type_bien","quartier","rue","ville","superficie_m2","nb_pieces","nb_sdb",
  "meuble","eau","electricite","internet","groupe_electrogene","climatisation",
  "parking","gardiennage","piscine","prix_fcfa","periode","caution_mois",
  "distance_u_m","temps_marche_min","description","etudiant_udo",
  "campus_udo","precision_qualite","moderne_percu","toilettes_privees",
  "cuisine","placard","remarques","horodatage"
];

var SHEET_NAME = "Reponses_Enquete";

/** Reçoit une réponse du site web (POST JSON) */
function doPost(e) {
  try {
    var data = JSON.parse(e.postData.contents);
    var sheet = getOrCreateSheet_();

    // Vérifier si cette réponse est un doublon (mêmes champs clés dans la dernière minute)
    var dernieresLignes = sheet.getLastRow() > 1 ? sheet.getRange(2, 1, Math.min(sheet.getLastRow() - 1, 10), COLONNES.length).getValues() : [];
    var quartier = String(data.quartier || "").toLowerCase().trim();
    var typeBien = String(data.type_bien || "").toLowerCase().trim();
    var prix = String(data.prix_fcfa || "");
    var maintenant = new Date().getTime();

    for (var i = 0; i < dernieresLignes.length; i++) {
      var ligne = dernieresLignes[i];
      var idxQuartier = COLONNES.indexOf("quartier");
      var idxType = COLONNES.indexOf("type_bien");
      var idxPrix = COLONNES.indexOf("prix_fcfa");
      var idxHorodatage = COLONNES.indexOf("horodatage");

      if (idxQuartier >= 0 && idxType >= 0 && idxPrix >= 0 && idxHorodatage >= 0) {
        var lQuartier = String(ligne[idxQuartier] || "").toLowerCase().trim();
        var lType = String(ligne[idxType] || "").toLowerCase().trim();
        var lPrix = String(ligne[idxPrix] || "");
        var lHorodatage = ligne[idxHorodatage];

        if (lQuartier === quartier && lType === typeBien && lPrix === prix) {
          // Mêmes champs clés → vérifier si c'est dans la dernière minute
          if (lHorodatage) {
            var diff = maintenant - new Date(lHorodatage).getTime();
            if (diff < 60000) {  // Moins de 60 secondes = doublon probable
              return ContentService
                .createTextOutput(JSON.stringify({ ok: true, doublon: true, message: "Réponse déjà enregistrée (doublon détecté)" }))
                .setMimeType(ContentService.MimeType.JSON);
            }
          }
        }
      }
    }

    var ligne = COLONNES.map(function(col) {
      if (col === "horodatage") return new Date().toISOString();
      if (col === "temps_marche_min" && data.distance_u_m) {
        return Math.round(data.distance_u_m / 83);
      }
      var v = data[col];
      if (v === true) return "oui";
      if (v === false) return "non";
      return (v === undefined || v === null) ? "" : v;
    });
    sheet.appendRow(ligne);
    return ContentService
      .createTextOutput(JSON.stringify({ ok: true }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ ok: false, erreur: String(err) }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

/** GET : ?format=csv → toutes les réponses en CSV (téléchargement) */
function doGet(e) {
  var format = e && e.parameter && e.parameter.format;
  if (format === "csv") {
    var sheet = getOrCreateSheet_();
    var valeurs = sheet.getDataRange().getValues();
    var csv = valeurs.map(function(ligne) {
      return ligne.map(function(cellule) {
        var s = String(cellule === null || cellule === undefined ? "" : cellule);
        if (s.indexOf(",") >= 0 || s.indexOf('"') >= 0 || s.indexOf("\n") >= 0) {
          return '"' + s.replace(/"/g, '""') + '"';
        }
        return s;
      }).join(",");
    }).join("\n");
    return ContentService
      .createTextOutput(csv)
      .setMimeType(ContentService.MimeType.TEXT);
  }
  return ContentService
    .createTextOutput("Backend enquête UDO — utilisez ?format=csv pour exporter")
    .setMimeType(ContentService.MimeType.TEXT);
}

/** Récupère ou crée la Sheet de réponses (ID sauvegardé entre les appels) */
function getOrCreateSheet_() {
  var props = PropertiesService.getScriptProperties();
  var ssId = props.getProperty("SS_ID");
  var ss = null;
  if (ssId) {
    try { ss = SpreadsheetApp.openById(ssId); } catch (e) { ss = null; }
  }
  if (!ss) ss = SpreadsheetApp.getActiveSpreadsheet();

  var sheet = ss ? ss.getSheetByName(SHEET_NAME) : null;
  if (!sheet) {
    if (!ss) {
      // Pas de spreadsheet lié → on en crée un et on mémorise son ID
      ss = SpreadsheetApp.create("Reponses_Enquete_LogementUDO");
      props.setProperty("SS_ID", ss.getId());
    }
    sheet = ss.getSheetByName(SHEET_NAME) || ss.getActiveSheet();
    sheet.setName(SHEET_NAME);
    // En-têtes seulement si la feuille est vide
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(COLONNES);
      sheet.getRange(1, 1, 1, COLONNES.length)
           .setFontWeight("bold").setBackground("#d9e2f3");
      sheet.setFrozenRows(1);
    }
  }
  return sheet;
}
