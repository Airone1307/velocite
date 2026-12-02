"""Tests de la porte de qualité : elle doit refuser un modèle trop faible."""
import json
import sys

import yaml

sys.path.insert(0, "src")
from qualite import verifier  # noqa: E402

SEUILS = {"roc_auc_min": 0.82, "f1_min": 0.55}


def test_accepte_un_bon_modele():
    assert verifier({"roc_auc": 0.86, "f1": 0.59}, SEUILS) == []


def test_refuse_un_roc_auc_trop_bas():
    problemes = verifier({"roc_auc": 0.70, "f1": 0.59}, SEUILS)
    assert len(problemes) == 1 and "roc_auc" in problemes[0]


def test_refuse_un_f1_trop_bas():
    problemes = verifier({"roc_auc": 0.86, "f1": 0.40}, SEUILS)
    assert len(problemes) == 1 and "f1" in problemes[0]


def test_refuse_une_metrique_absente():
    assert verifier({"roc_auc": 0.86}, SEUILS) != []


def test_seuils_definis_et_plausibles():
    with open("params.yaml", encoding="utf-8") as f:
        seuils = yaml.safe_load(f)["qualite"]
    assert 0.5 < seuils["roc_auc_min"] < 1      # au-dessus du hasard (0,5)
    assert 0 < seuils["f1_min"] < 1


def test_le_modele_actuel_passe_la_porte():
    """metrics.json (produit par ./run.sh) respecte les seuils de params.yaml."""
    with open("params.yaml", encoding="utf-8") as f:
        seuils = yaml.safe_load(f)["qualite"]
    with open("metrics.json", encoding="utf-8") as f:
        metrics = json.load(f)
    assert verifier(metrics, seuils) == []
