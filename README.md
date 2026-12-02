# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

<!-- SECTION B : badge CI (ne rien écrire d'autre ici) -->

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

_À compléter par B : ce que fait le workflow, capture ou lien de la CI verte._

<!-- ===================================================================== -->
<!-- SECTION B : Docker et API                                              -->
<!-- ===================================================================== -->
## Docker et API

_À compléter par B : docker compose up, sortie de docker compose ps (healthy),
curl /predict (sortie de concert) et curl avec "meteo": "neige" (422)._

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
| B1 | _à compléter par B_ | | |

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
