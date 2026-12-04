# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

<!-- SECTION B : badge CI (ne rien écrire d'autre ici) -->
[![CI](https://github.com/Airone1307/velocite/actions/workflows/ci.yml/badge.svg)](https://github.com/Airone1307/velocite/actions/workflows/ci.yml)

TP maison du cours MLOps (aivancity, PGE3), en binôme : **Erwan SIE** et **Tao LAOU-HAO**.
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

Prérequis : Git, Python 3.12, Bash (Git Bash sous Windows). Depuis un dossier vide :

```bash
git clone https://github.com/Airone1307/velocite.git
cd velocite
python -m venv .venv
source .venv/bin/activate            # Windows (Git Bash) : source .venv/Scripts/activate
pip install -r requirements.txt      # versions épinglées avec ==
./run.sh                             # md5 -> prepare -> train -> evaluate -> porte de qualité
pytest                               # tests données, qualité, prédiction et API
```

`./run.sh` s'arrête avec un code d'erreur si `data/raw/releves.csv` n'a pas l'empreinte md5
attendue (`data/raw/releves.csv.md5`) ou si le modèle passe sous les seuils de `params.yaml`.
Il produit `models/model.pkl` (non versionné) et `metrics.json` (versionné : identique à chaque
exécution, donc `git status` reste propre).

<!-- ===================================================================== -->
<!-- SECTION A : Métriques, stabilité, seuils de qualité                    -->
<!-- ===================================================================== -->
## Métriques et reproductibilité

### Métriques obtenues (v1.0.0, jeu de test de 269 heures)

| ROC AUC | F1 | accuracy |
|---|---|---|
| 0.8588 | 0.5874 | 0.7807 |

### Preuve qu'elles ne changent plus

Avant correction, deux exécutions de suite du kit donnaient des métriques différentes
(ROC AUC 0.8948 puis 0.8752, F1 0.6515 puis 0.5846). Après correction :

```text
$ ./run.sh && cp metrics.json /tmp/m1.json && ./run.sh > /dev/null && diff /tmp/m1.json metrics.json && echo IDENTIQUES
...
PORTE DE QUALITE : modele accepte {'accuracy': 0.7807, 'f1': 0.5874, 'roc_auc': 0.8588}
IDENTIQUES
$ git status --short
$
```

### Seuils de la porte de qualité (`params.yaml`, section `qualite`)

| Seuil | Valeur | Justification |
|---|---|---|
| `roc_auc_min` | **0.82** | Un modèle au hasard a un ROC AUC de 0,5. Le modèle actuel obtient 0,859 : le seuil laisse une marge d'environ 0,04 pour de petites évolutions, mais refuse un modèle qui classe nettement moins bien les heures à risque. |
| `f1_min` | **0.55** | Seulement 20 % des heures sont « vide dans l'heure ». Prédire toujours « vide » donnerait un F1 d'environ 0,33. Le modèle obtient 0,587 : en dessous de 0,55, on rate trop de stations vides ou on envoie trop de camions pour rien. |

Avant de fixer ces seuils, nous avons vérifié que des variantes raisonnables du modèle
(`max_depth` de 4 à 12, `n_estimators` de 100 à 400) restent toutes au-dessus
(ROC AUC 0,848 à 0,863 ; F1 0,574 à 0,615) : la porte bloque une régression, pas une évolution.
Si on relève le seuil à 0,95, `./run.sh` s'arrête bien avec le code 1 (« modele refuse »).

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

### Ce qui a changé

Un seul réglage : `train.max_depth` passe de **8 à 12** dans `params.yaml` (branche
`modele-1.1.0`, pull request relue et fusionnée par l'autre membre). Données, découpage, graines
et seuils sont identiques : l'écart de métriques vient uniquement de ce réglage. Détail dans le
[CHANGELOG](CHANGELOG.md).

| Version | `max_depth` | ROC AUC | F1 | précision | rappel | stations vides manquées (sur 54) | fausses alertes |
|---|---|---|---|---|---|---|---|
| v1.0.0 | 8 | **0.8588** | 0.5874 | 0.4719 | **0.7778** | **12** | 47 |
| v1.1.0 | 12 | 0.8526 | **0.6154** | **0.5263** | 0.7407 | 14 | **36** |

Les deux versions passent la porte de qualité (ROC AUC ≥ 0.82, F1 ≥ 0.55) : la CI reste verte.

### La v1.1.0 est-elle meilleure ? La garderiez-vous ?

**Meilleure en F1 et en précision** (11 camions envoyés pour rien en moins), **mais moins bonne
là où c'est le plus grave** : elle rate 2 stations vides de plus et son ROC AUC baisse.
Une station vide à la sortie d'un concert coûte plus cher qu'un camion inutile : **nous gardons
la v1.0.0 en service** ; la v1.1.0 reste étiquetée et son image disponible si l'on veut privilégier
la réduction des tournées inutiles.

### Passer d'une version à l'autre (et revenir en arrière)

Chaque image contient le modèle de sa version (entraîné pendant le build) :

```bash
git checkout v1.0.0 && docker build -t velocite:1.0.0 .
git checkout v1.1.0 && docker build -t velocite:1.1.0 .
git checkout main

docker run -d --name velocite -p 8000:8000 velocite:1.1.0
curl http://127.0.0.1:8000/health
docker rm -f velocite                                   # retour arrière :
docker run -d --name velocite -p 8000:8000 velocite:1.0.0
curl http://127.0.0.1:8000/health
```

Sortie obtenue :

```text
$ docker run -d --name velocite -p 8000:8000 velocite:1.1.0
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.1.0"}
$ docker rm -f velocite
velocite
$ docker run -d --name velocite -p 8000:8000 velocite:1.0.0
35d85034840b
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.0.0"}
$ docker rm -f velocite
velocite
```

<!-- ===================================================================== -->
<!-- SECTION A + B : Défauts trouvés (A remplit A1.., B remplit B1..)       -->
<!-- ===================================================================== -->
## Défauts trouvés

| # | Défaut | Cause | Correction |
|---|---|---|---|
| A1 | Métriques différentes à chaque exécution (découpage) | `train_test_split` appelé sans `random_state` : la graine `prepare.seed` de `params.yaml` n'était pas lue | `random_state=params["seed"]` dans `src/prepare.py` |
| A2 | Métriques différentes à chaque exécution (modèle) | `RandomForestClassifier` créé sans `random_state` : la graine `train.seed` n'était pas lue | `random_state=params["seed"]` dans `src/train.py` |
| A3 | L'installation ne sera pas la même dans six mois | `requirements.txt` sans aucune version : `pip` installe la dernière version disponible | Versions épinglées avec `==` (dont `pydantic`, utilisé directement par l'API) |
| A4 | Rien ne garantit que les données sont les bonnes | Aucune empreinte de `releves.csv` | `src/verifier_donnees.py` compare le md5 (`hashlib`, marche aussi sur Mac et dans la CI) à `data/raw/releves.csv.md5` ; `.gitattributes` impose des fins de ligne LF pour que l'empreinte soit la même sous Windows |
| A5 | On peut livrer un modèle moins bon sans s'en rendre compte | Aucun seuil de qualité, aucun script qui enchaîne tout | Seuils ROC AUC et F1 dans `params.yaml`, `src/qualite.py` qui sort en erreur sous les seuils, `run.sh` (`set -euo pipefail`) qui enchaîne toute la chaîne |
| A6 | `metrics.json` différent selon le système | Écrit en mode texte : fins de ligne CRLF sous Windows | Écrit avec `newline="\n"` ; versionné, il prouve la stabilité |
| A7 | Aucun test sur les données ni sur la qualité | Seul `preparer()` était testé | `tests/test_data.py` (md5, colonnes, bornes, valeurs connues) et `tests/test_qualite.py` |
| A8 | *Limite (non corrigée)* : métriques probablement optimistes | Découpage aléatoire de relevés horaires : deux heures voisines peuvent se retrouver l'une en entraînement, l'autre en test | Signalé ; un découpage temporel (entraîner sur octobre, tester sur novembre) serait plus honnête, mais changerait les métriques et les seuils |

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

**Image non-root.** Le `Dockerfile` crée un utilisateur `appuser` et lance l'API avec lui
(`USER appuser`). Si quelqu'un trouve une faille dans l'API, il n'a pas les droits root dans le conteneur.

```bash
docker compose up -d --build
docker compose exec api whoami
# appuser
```

**Publication sur GHCR.** Le workflow `.github/workflows/publish.yml` construit l'image à chaque
étiquette `v*` et la publie sur GitHub Container Registry, avec le jeton automatique
`secrets.GITHUB_TOKEN` (aucun secret à créer). Chaque version est téléchargeable par tous,
sans rebuild : onglet « Packages » du dépôt.

```bash
docker pull ghcr.io/airone1307/velocite:v1.1.0
```

<!-- ===================================================================== -->
<!-- SECTION A : Structure du projet                                        -->
<!-- ===================================================================== -->
## Structure du projet

```
data/raw/releves.csv       données (cible incluse)
data/raw/releves.csv.md5   empreinte md5 de référence des données
data/raw/meteo_bercy.csv   vraie météo horaire à Bercy
params.yaml                paramètres : graines, hyperparamètres, seuils de qualité
run.sh                     enchaîne toute la chaîne (md5 -> ... -> porte de qualité)
metrics.json               métriques du modèle (versionnées)
src/generer_donnees.py     recrée releves.csv (déjà fait)
src/verifier_donnees.py    vérifie le md5 de releves.csv
src/prepare.py             encodage + découpage -> data/processed/
src/train.py               entraînement -> models/model.pkl
src/evaluate.py            évaluation -> metrics.json
src/qualite.py             porte de qualité (seuils de params.yaml)
src/predict.py             prédiction sur un CSV
app/main.py                API FastAPI (/health, /predict)
tests/                     tests pytest (données, qualité, prédiction, API)
```
