"""Porte de qualité : refuse un modèle dont les métriques passent sous les seuils.

Lit metrics.json (écrit par evaluate.py) et la section « qualite » de params.yaml.
Sort avec le code 1 si une métrique est sous son seuil : run.sh et la CI s'arrêtent.
"""
import json
import sys

import yaml

# métrique de metrics.json -> clé du seuil dans params.yaml
SEUILS = {"roc_auc": "roc_auc_min", "f1": "f1_min"}


def verifier(metrics, seuils):
    """Renvoie la liste des problèmes (vide si le modèle passe la porte)."""
    problemes = []
    for metrique, cle in SEUILS.items():
        if metrique not in metrics:
            problemes.append(f"{metrique} absente de metrics.json")
        elif metrics[metrique] < seuils[cle]:
            problemes.append(f"{metrique} = {metrics[metrique]} < seuil {seuils[cle]}")
    return problemes


if __name__ == "__main__":
    with open("params.yaml", encoding="utf-8") as f:
        seuils = yaml.safe_load(f)["qualite"]
    with open("metrics.json", encoding="utf-8") as f:
        metrics = json.load(f)
    problemes = verifier(metrics, seuils)
    if problemes:
        print("PORTE DE QUALITE : modele refuse")
        for p in problemes:
            print(" -", p)
        sys.exit(1)
    print("PORTE DE QUALITE : modele accepte", metrics)
