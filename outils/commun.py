"""Chemins, couleurs et lecture des fichiers, partagés par les outils du TP."""
import csv
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PREUVES, TRAVAIL, LIVRABLES = RACINE / "preuves", RACINE / "travail", RACINE / "livrables"
VERT, ROUGE, JAUNE, GRIS, GRAS, FIN = "\033[32m", "\033[31m", "\033[33m", "\033[90m", "\033[1m", "\033[0m"

for flux in (sys.stdout, sys.stderr):  # accents corrects aussi sous Windows
    if hasattr(flux, "reconfigure"):
        flux.reconfigure(encoding="utf-8")


def fichier_preuve(ref: str) -> Path:
    """« P-04 », « p4 » ou un nom complet : retrouve le fichier de la preuve."""
    chiffres = "".join(c for c in ref.split("-")[1] if c.isdigit()) if "-" in ref else "".join(c for c in ref if c.isdigit())
    if chiffres:
        trouves = sorted(PREUVES.glob(f"P-{int(chiffres):02d}-*"))
        if trouves:
            return trouves[0]
    raise SystemExit(f"Preuve « {ref} » introuvable. Exemple : make voir F=P-04")


def lire(ref: str) -> list[dict]:
    with open(fichier_preuve(ref), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def tableau(lignes: list[dict]) -> None:
    if not lignes:
        print("Aucune ligne.")
        return
    cols = list(lignes[0])
    larg = {c: max(len(c), *(len(str(l[c])) for l in lignes)) for c in cols}
    print(GRAS + "  ".join(c.ljust(larg[c]) for c in cols) + FIN)
    for l in lignes:
        print("  ".join(str(l[c]).ljust(larg[c]) for c in cols))
    print(f"{GRIS}{len(lignes)} ligne(s){FIN}")
