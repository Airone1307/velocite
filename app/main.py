"""API de prédiction VéloCité."""
import sys
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

# Chemins absolus : l'API marche quel que soit le dossier d'où on la lance.
RACINE = Path(__file__).resolve().parent.parent
sys.path.append(str(RACINE / "src"))
from predict import charger_modele, preparer  # noqa: E402

VERSION = (RACINE / "VERSION").read_text(encoding="utf-8").strip()

app = FastAPI(title="VéloCité - station Accor Arena vide dans l'heure", version=VERSION)
model = charger_modele(RACINE / "models" / "model.pkl")


class Releve(BaseModel):
    """Un relevé horaire. Toute valeur hors contrat est refusée avec une 422."""
    model_config = ConfigDict(extra="forbid")          # refuse les champs inconnus
    heure: int = Field(ge=0, le=23)
    jour_semaine: Literal["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
    vacances_scolaires: Literal[0, 1]
    jour_ferie: Literal[0, 1]
    meteo: Literal["soleil", "nuageux", "pluie"]
    temperature: float = Field(ge=-30, le=50)
    velos_dispo: int = Field(ge=0, le=35)
    evenement_arena: Literal["aucun", "concert", "spectacle"]


@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION}


@app.post("/predict")
def predict(releve: Releve):
    X = preparer(pd.DataFrame([releve.model_dump()]), model.feature_names_in_)
    risque = float(model.predict_proba(X)[0, 1])
    return {"risque": round(risque, 3), "vide_dans_1h": risque >= 0.5}
