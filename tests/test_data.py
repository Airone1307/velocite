"""Tests sur les données brutes : un CSV corrompu ou modifié doit être détecté."""
import sys

import pandas as pd
import pytest

sys.path.insert(0, "src")
from verifier_donnees import DONNEES, empreinte_attendue, md5  # noqa: E402

COLONNES = ["date_heure", "heure", "jour_semaine", "vacances_scolaires", "jour_ferie", "meteo",
            "temperature", "velos_dispo", "evenement_arena", "evenement_nom", "vide_dans_1h"]


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(DONNEES)


def test_empreinte_md5(df):
    assert md5(DONNEES) == empreinte_attendue()


def test_colonnes_et_nombre_de_lignes(df):
    assert list(df.columns) == COLONNES
    assert len(df) == 1344                     # une ligne par heure, du 1er octobre au 25 novembre


def test_pas_de_valeur_manquante(df):
    # evenement_nom est vide quand il n'y a pas d'événement : c'est normal
    assert df.drop(columns=["evenement_nom"]).notna().all().all()


def test_bornes_numeriques(df):
    assert df["heure"].between(0, 23).all()
    assert df["velos_dispo"].between(0, 35).all()
    assert df["temperature"].between(-30, 50).all()


@pytest.mark.parametrize("colonne, valeurs", [
    ("jour_semaine", {"lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"}),
    ("meteo", {"soleil", "nuageux", "pluie"}),
    ("evenement_arena", {"aucun", "concert", "spectacle"}),
    ("vacances_scolaires", {0, 1}),
    ("jour_ferie", {0, 1}),
    ("vide_dans_1h", {0, 1}),
])
def test_valeurs_connues(df, colonne, valeurs):
    assert set(df[colonne].unique()) <= valeurs


def test_les_deux_classes_sont_presentes(df):
    assert 0.05 < df["vide_dans_1h"].mean() < 0.95
