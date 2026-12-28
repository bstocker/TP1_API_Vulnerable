"""Consulter les preuves : intégrité, affichage, rapprochement, échantillon."""
import csv
import hashlib
import random
import sys

from commun import FIN, GRAS, GRIS, PREUVES, ROUGE, VERT, fichier_preuve, lire, tableau


def empreinte(chemin) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def integrite() -> int:
    alterees = 0
    with open(PREUVES / "registre-des-preuves.csv", encoding="utf-8-sig", newline="") as f:
        for l in csv.DictReader(f, delimiter=";"):
            chemin = PREUVES / l["fichier"]
            ok = chemin.exists() and empreinte(chemin) == l["empreinte_sha256"]
            alterees += not ok
            etat = f"{VERT}intacte {FIN}" if ok else f"{ROUGE}MODIFIÉE{FIN}"
            print(f" {etat}  {l['ref']}  {l['collectee_le']}  {l['fichier']}")
    print("\nToutes les preuves sont identiques à celles collectées sur place." if not alterees else
          f"\n{ROUGE}{alterees} preuve(s) ne correspondent plus à l'original : elles ne sont plus recevables.{FIN}\n"
          "Pour revenir à l'original : git checkout -- preuves")
    return 1 if alterees else 0


def voir(ref: str, ou: str) -> None:
    chemin = fichier_preuve(ref)
    if chemin.suffix != ".csv":
        texte = chemin.read_text(encoding="utf-8").splitlines()
        print("\n".join(l for l in texte if not ou or ou.lower() in l.lower()))
        return
    lignes = lire(ref)
    if ou:
        for cond in ou.split(","):
            if "=" not in cond:
                lignes = [l for l in lignes if cond.lower() in " ".join(l.values()).lower()]
                continue
            col, val = (x.strip() for x in cond.split("=", 1))
            if col not in lire(ref)[0]:
                raise SystemExit(f"La colonne « {col} » n'existe pas. Colonnes : {', '.join(lire(ref)[0])}")
            lignes = [l for l in lignes if l[col].lower() == val.lower()]
    tableau(lignes)


def rapprochement() -> list[dict]:
    rh = {l["matricule"]: l for l in lire("P-05")}
    res = []
    for c in lire("P-04"):
        p = rh.get(c["matricule"])
        res.append({"identifiant": c["identifiant"], "role_planeo": c["role"], "metier_rh": p["metier"] if p else c["matricule"] or "(personne)",
                    "compte": c["statut"], "situation_rh": p["situation"] if p else "inconnu du SIRH",
                    "date_sortie": p["date_sortie"] if p else "", "derniere_connexion": c["derniere_connexion"]})
    return res


def anomalie(l: dict) -> bool:
    return l["situation_rh"] == "parti" and l["compte"] == "actif"


def echantillon(n: int) -> None:
    comptes = rapprochement()
    n = min(max(n, 1), len(comptes))
    total = sum(map(anomalie, comptes))
    tirage = random.sample(comptes, n)
    tableau(tirage)
    print(f"\n{GRAS}{sum(map(anomalie, tirage))}{FIN} compte(s) de personne partie encore actif(s) dans ce tirage de {n}.")
    rates = sum(not any(map(anomalie, random.sample(comptes, n))) for _ in range(2000))
    print(f"{GRIS}Sur 2 000 tirages de {n} comptes parmi {len(comptes)}, {rates / 20:.0f} % n'en trouvent AUCUN, alors qu'il y en a {total}.{FIN}")


if __name__ == "__main__":
    action, *args = sys.argv[1:] or [""]
    if action == "integrite":
        sys.exit(integrite())
    elif action == "voir":
        voir(args[0] if args else "", args[1] if len(args) > 1 else "")
    elif action == "croiser":
        tableau(rapprochement())
    elif action == "echantillon":
        if not args or not args[0].isdigit():
            raise SystemExit("Exemple : make echantillon N=10")
        echantillon(int(args[0]))
    else:
        raise SystemExit("Actions : integrite, voir, croiser, echantillon")
