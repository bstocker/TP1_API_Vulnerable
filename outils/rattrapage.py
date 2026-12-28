"""Charge la solution des exercices 1 à N (N ≤ 3) qui ne sont pas encore réussis. Votre version est sauvegardée."""
import shutil
import sys

import verifier
from commun import RACINE, TRAVAIL

FICHIERS = {"1": "ex1_exposition.yaml", "2": "ex2_habilitations.yaml", "3": "ex3_durcissement.yaml"}

if __name__ == "__main__":
    n = sys.argv[1] if len(sys.argv) > 1 else ""
    if n not in FICHIERS:
        sys.exit("Usage : make rattrapage EX=3 (de 1 à 3). Pour la suite, demandez à votre intervenante.")
    for num, _, fn, _ in verifier.EXERCICES[:int(n)]:
        if verifier.executer(fn).ok:
            print(f"Exercice {num} : déjà réussi, rien à changer.")
            continue
        (TRAVAIL / ".sauvegarde").mkdir(exist_ok=True)
        if (TRAVAIL / FICHIERS[num]).exists():
            shutil.copy(TRAVAIL / FICHIERS[num], TRAVAIL / ".sauvegarde" / FICHIERS[num])
        shutil.copy(RACINE / "rattrapage" / FICHIERS[num], TRAVAIL / FICHIERS[num])
        print(f"Exercice {num} : solution chargée. Votre version est dans travail/.sauvegarde/. Lisez-la avant de continuer.")
