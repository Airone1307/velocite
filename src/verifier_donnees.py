"""Vérifie que data/raw/releves.csv est bien le fichier de référence (empreinte md5).

Usage : python src/verifier_donnees.py           (s'arrête avec le code 1 si l'empreinte diffère)
        python src/verifier_donnees.py --ecrire  (enregistre l'empreinte de référence)

hashlib marche partout (Windows, Mac, Linux, CI, Docker), contrairement à md5sum.
"""
import hashlib
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data" / "raw" / "releves.csv"
REFERENCE = RACINE / "data" / "raw" / "releves.csv.md5"


def md5(chemin):
    """Empreinte md5 d'un fichier, lu par blocs."""
    h = hashlib.md5()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def empreinte_attendue():
    """Lit l'empreinte de référence (format md5sum : « <md5>  <fichier> »)."""
    return REFERENCE.read_text(encoding="utf-8").split()[0]


if __name__ == "__main__":
    actuelle = md5(DONNEES)
    if "--ecrire" in sys.argv:
        REFERENCE.write_text(f"{actuelle}  releves.csv\n", encoding="utf-8", newline="\n")
        print("Empreinte enregistrée :", actuelle)
        sys.exit(0)
    attendue = empreinte_attendue()
    if actuelle != attendue:
        print(f"ERREUR : releves.csv a changé (md5 {actuelle}, attendu {attendue})")
        sys.exit(1)
    print("Données vérifiées : md5", actuelle)
