# Changelog

Toutes les évolutions notables du projet VéloCité sont listées ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions en
[SemVer](https://semver.org/lang/fr/).

## [1.0.0] - 2026-12-02

Première version livrable : prototype rendu reproductible, testé, intégré en continu et
conteneurisé.

### Corrigé
- Métriques différentes à chaque exécution : graines de `params.yaml` enfin lues par
  `prepare.py` (découpage) et `train.py` (forêt aléatoire).
- Installation non reproductible : versions épinglées avec `==` dans `requirements.txt`.
- Données non vérifiées : empreinte md5 de `releves.csv` contrôlée avant chaque entraînement.
- Rien n'empêchait de livrer un modèle moins bon : porte de qualité (seuils ROC AUC et F1 dans
  `params.yaml`) appliquée par `run.sh`.
- `metrics.json` différent selon le système : écrit en LF, versionné.
- L'API plantait (erreur 500) sur une valeur inconnue comme `"meteo": "neige"` : réponse 422.
- L'API acceptait des valeurs impossibles (`"heure": 25`, vélos négatifs) et des champs
  inconnus : validation Pydantic stricte, réponse 422.
- `/health` ne disait pas quelle version répond : il renvoie maintenant `version`.

### Ajouté
- `run.sh` : md5, préparation, entraînement, évaluation, porte de qualité.
- Tests : données brutes, porte de qualité, API (cas valides et 11 cas invalides).
- Intégration continue GitHub Actions (`./run.sh` puis `pytest` à chaque push et PR).
- `Dockerfile` (modèle entraîné dans l'image) et `compose.yaml` avec healthcheck.
- Fichier `VERSION`.

### Limite connue
- Métriques probablement optimistes : le découpage train/test est aléatoire sur des relevés
  horaires voisins (voir A8 dans le README).

### Métriques
| ROC AUC | F1 | accuracy |
|---|---|---|
| 0.8588 | 0.5874 | 0.7807 |

Seuils de la porte de qualité : ROC AUC ≥ 0.82, F1 ≥ 0.55.

[1.0.0]: https://github.com/Airone1307/velocite/releases/tag/v1.0.0
