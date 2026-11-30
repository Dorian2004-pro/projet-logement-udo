"""
Chapitre 4 : Entraînement et évaluation du modèle de prédiction de prix.

Entrée  : data/annonces_propres.csv
Sortie  : models/modele_prix.joblib + affichage des métriques
"""

import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "annonces_propres.csv"
MODEL_DIR = ROOT / "models"

FEATURES_NUM = ["nb_pieces", "nb_sdb", "distance_u_m", "temps_marche_min", "nb_equipements"]
FEATURES_CAT = ["type_bien", "quartier"]
CIBLE = "prix_fcfa"


def build_pipeline():
    """Pipeline sklearn : imputation + encodage + modèle."""
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), FEATURES_NUM),
            ("cat", OneHotEncoder(handle_unknown="ignore"), FEATURES_CAT),
        ]
    )
    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", RandomForestRegressor(
                n_estimators=300, random_state=42, n_jobs=-1
            )),
        ]
    )
    return model


def main():
    df = pd.read_csv(INPUT)
    print(f"{len(df)} annonces, cible = {CIBLE}")

    # Une ligne = une annonce ; on prédit le loyer mensuel
    features = FEATURES_NUM + FEATURES_CAT
    X = df[features]
    y = df[CIBLE]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = build_pipeline()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = mean_squared_error(y_test, y_pred) ** 0.5
    r2 = r2_score(y_test, y_pred)

    print(f"\n=== Évaluation (sur {len(X_test)} annonces test) ===")
    print(f"MAE  : {mae:,.0f} FCFA  (erreur moyenne absolue)")
    print(f"RMSE : {rmse:,.0f} FCFA")
    print(f"R²   : {r2:.3f}  (1 = prédiction parfaite)")

    # Importance des variables (noms réels après encodage one-hot)
    reg = model.named_steps["regressor"]
    pre = model.named_steps["preprocessor"]
    all_features = list(pre.get_feature_names_out())
    importance = pd.Series(reg.feature_importances_, index=all_features)
    print("\nTop variables influentes :")
    print(importance.sort_values(ascending=False).head(10).to_string())

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_DIR / "modele_prix.joblib")
    print("\nModèle sauvegardé -> models/modele_prix.joblib")


if __name__ == "__main__":
    main()
