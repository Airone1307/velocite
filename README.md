# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

<!-- SECTION B : badge CI (ne rien écrire d'autre ici) -->
[![CI](https://github.com/Airone1307/velocite/actions/workflows/ci.yml/badge.svg)](https://github.com/Airone1307/velocite/actions/workflows/ci.yml)

TP maison du cours MLOps (aivancity, PGE3), en binôme : **NOM1** et **NOM2**.
Le prototype d'un data scientist, transformé en service reproductible, testé, intégré en
continu, conteneurisé et livré en deux versions (v1.0.0 et v1.1.0).

## Le cas

VéloCité est une équipe **fictive** d'exploitation de vélos en libre-service. Elle
s'occupe d'une station bien réelle : celle de **Paris-Bercy, devant l'Accor Arena**
(12e). À la sortie d'un concert, des centaines de spectateurs cherchent un vélo
en même temps ; le week-end, Bercy Village et le parc de Bercy attirent du monde.
L'équipe veut prévoir **si la station sera vide dans l'heure** pour y envoyer à
l'avance un camion de vélos.

## Les données (`data/raw/`)

`releves.csv` : un relevé par heure, du 1er octobre au 25 novembre 2026 (1344 lignes).

- **Réel** : dates, vacances de la Toussaint (zone C), 1er et 11 Novembre, programmation
  de l'Accor Arena (relevée sur des billetteries en ligne, une date a pu changer),
  météo heure par heure à Bercy (`meteo_bercy.csv`, Open-Meteo, licence CC BY 4.0).
- **Simulé** : le nombre de vélos et la cible. Ce ne sont **pas** des données d'un
  opérateur de vélos. Le script `src/generer_donnees.py` les recrée à l'identique.

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` (vraie météo de l'heure) |
| `temperature` | température de l'heure, en °C (Open-Meteo) |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

<!-- ===================================================================== -->
<!-- SECTION A : Relancer tout depuis un poste neuf (commandes)             -->
<!-- ===================================================================== -->
## Relancer tout depuis un poste neuf

_À compléter par A._

<!-- ===================================================================== -->
<!-- SECTION A : Métriques, stabilité, seuils de qualité                    -->
<!-- ===================================================================== -->
## Métriques et reproductibilité

_À compléter par A : métriques obtenues, preuve que deux ./run.sh donnent les mêmes,
justification des seuils ROC AUC et F1._

<!-- ===================================================================== -->
<!-- SECTION B : Intégration continue                                       -->
<!-- ===================================================================== -->
## Intégration continue

Le workflow `.github/workflows/ci.yml` se lance à **chaque push et chaque pull request**.
Sur une machine Ubuntu neuve, il :

1. récupère le code (`actions/checkout`) ;
2. installe Python 3.12 avec un cache pip (`actions/setup-python`) ;
3. installe `requirements.txt` ;
4. lance `./run.sh` : vérification md5, préparation, entraînement, évaluation et **porte de qualité**
   (le job échoue si le modèle passe sous les seuils) ;
5. lance `pytest -v` (données, qualité, prédiction, API).

Un modèle moins bon ou une API cassée ne peut donc plus arriver sur `main` sans que la CI
passe au rouge. Historique des exécutions : onglet
[Actions](https://github.com/Airone1307/velocite/actions/workflows/ci.yml) du dépôt.

<!-- ===================================================================== -->
<!-- SECTION B : Docker et API                                              -->
<!-- ===================================================================== -->
## Docker et API

Le modèle est entraîné **pendant le build** (`RUN ./run.sh`) : chaque image contient le modèle
de sa version (`velocite:1.0.0`, `velocite:1.1.0`), et revenir en arrière revient à relancer
l'ancienne image. Le healthcheck de `compose.yaml` appelle `/health` en Python (`curl`
n'existe pas dans `python:3.12-slim`).

```bash
docker compose up -d --build
docker compose ps
```
```
NAME             IMAGE            COMMAND                  SERVICE   STATUS                   PORTS
velocite-api-1   velocite:1.0.0   "uvicorn app.main:ap…"   api       Up 6 seconds (healthy)   0.0.0.0:8000->8000/tcp
```

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok","version":"1.0.0"}
```

Sortie de concert, mardi 22 h, pluie, 3 vélos restants :
```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json"   -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
# {"risque":0.773,"vide_dans_1h":true}
```

Météo inconnue : l'API répond **422** avec la raison (et non plus 500) :
```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json"   -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"neige","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
# HTTP 422
# {"detail":[{"type":"literal_error","loc":["body","meteo"],"msg":"Input should be 'soleil', 'nuageux' or 'pluie'","input":"neige",...}]}
```

<!-- ===================================================================== -->
<!-- SECTION A : Deux versions (v1.0.0 -> v1.1.0)                           -->
<!-- ===================================================================== -->
## Deux versions : v1.0.0 et v1.1.0

_À compléter par A (après la v1.1.0) : ce qui a changé, la v1.1.0 est-elle meilleure ?
la garderiez-vous ? sortie de /health pour velocite:1.1.0 puis velocite:1.0.0._

<!-- ===================================================================== -->
<!-- SECTION A + B : Défauts trouvés (A remplit A1.., B remplit B1..)       -->
<!-- ===================================================================== -->
## Défauts trouvés

| # | Défaut | Cause | Correction |
|---|---|---|---|
| A1 | _à compléter par A_ | | |

<!-- (laisser cette ligne vide entre les deux tableaux pour éviter les conflits Git) -->

| # | Défaut | Cause | Correction |
|---|---|---|---|
| B1 | `"meteo": "neige"` fait planter l'API (erreur 500) | `meteo: str` accepte toute chaîne, puis `METEO["neige"]` lève un `KeyError` | `Literal["soleil","nuageux","pluie"]` dans `Releve` : 422 avec un message clair |
| B2 | `"heure": 25` acceptée, prédiction absurde renvoyée | `heure: int` sans bornes | `Field(ge=0, le=23)` ; bornes aussi sur `velos_dispo`, `temperature`, `Literal` sur les autres champs |
| B3 | Champs inconnus acceptés en silence (ex. `pluie_mm`) | Pydantic ignore les champs en trop par défaut | `ConfigDict(extra="forbid")` |
| B4 | `/health` ne dit pas quelle version répond | renvoyait seulement `{"status": "ok"}` | fichier `VERSION` lu par l'API (chemin absolu) : `{"status":"ok","version":"1.0.0"}` |
| B5 | Pas de conteneur : installation différente selon le poste | aucun Dockerfile | `Dockerfile` (modèle entraîné dans l'image), `.dockerignore`, `compose.yaml` avec healthcheck |
| B6 | Pas d'intégration continue : rien n'empêche de casser `main` | aucun workflow | `.github/workflows/ci.yml` : `./run.sh` + `pytest` à chaque push et PR |
| B7 | Tests de l'API vides (`pytest.skip`) | squelette jamais complété | `tests/test_api.py` : 200 sur un relevé valide, 422 sur 11 cas invalides, version dans `/health` |

<!-- ===================================================================== -->
<!-- SECTION A : Bonus A                                                    -->
<!-- ===================================================================== -->
## Bonus (A)

_À compléter par A : ruff + pre-commit, Dependabot (deux lignes chacun : à quoi ça sert)._

<!-- ===================================================================== -->
<!-- SECTION B : Bonus B                                                    -->
<!-- ===================================================================== -->
## Bonus (B)

_À compléter par B : image non-root, publication sur GHCR (deux lignes chacun)._

<!-- ===================================================================== -->
<!-- SECTION A : Structure du projet                                        -->
<!-- ===================================================================== -->
## Structure du projet

```
data/raw/releves.csv       données (cible incluse)
data/raw/meteo_bercy.csv   vraie météo horaire à Bercy
params.yaml                paramètres
src/generer_donnees.py     recrée releves.csv (déjà fait)
src/prepare.py             encodage + découpage -> data/processed/
src/train.py               entraînement -> models/model.pkl
src/evaluate.py            évaluation -> metrics.json
src/predict.py             prédiction sur un CSV
app/main.py                API FastAPI (/health, /predict)
tests/                     tests pytest
```
