"""Produit livrables/registre-constats.md à partir de l'exercice 6."""
from commun import GRIS, FIN, LIVRABLES, VERT, JAUNE
from verifier import charger, csv_registre, dico, ex6, executer, note, txt


def niveau(n: int) -> str:
    return "critique" if n >= 12 else "élevée" if n >= 8 else "moyenne" if n >= 4 else "faible"


def cellule(v) -> str:
    v = ", ".join(map(str, v)) if isinstance(v, list) else txt(v)
    return v.replace("|", "\\|").replace("\n", " ") or "*à compléter*"


def main() -> None:
    d = charger("ex6_constats.yaml")
    lignes = []
    for cid, c in dico(d.get("constats")).items():
        c = dico(c)
        n = c["gravite"] * c["vraisemblance"] if note(c.get("gravite")) and note(c.get("vraisemblance")) else 0
        lignes.append((n, cid, c))
    lignes.sort(key=lambda x: (-x[0], x[1]))
    s = ["# Registre des constats : audit technique de VALMÉRYS", "", "Du plus critique au moins critique. Document confidentiel (organisation fictive).", "",
         "| Constat | Titre | Gravité | Vraisemblance | Criticité |", "|---|---|---|---|---|"]
    for n, cid, c in lignes:
        s.append(f"| {cid} | {cellule(c.get('titre'))} | {cellule(c.get('gravite'))} | {cellule(c.get('vraisemblance'))} | {f'**{n}** ({niveau(n)})' if n else '*à compléter*'} |")
    for n, cid, c in lignes:
        s += ["", f"## {cid} · {cellule(c.get('titre'))}", "", "| | |", "|---|---|"]
        for cle, lib in (("observation", "Observation"), ("preuves", "Preuves"), ("critere", "Critère"), ("cause", "Cause"),
                         ("scenario", "Risque pour le métier"), ("justification", "Justification des notes"), ("recommandation", "Recommandation")):
            s.append(f"| **{lib}** | {cellule(c.get(cle))} |")
    pf = dico(d.get("point_fort"))
    s += ["", "## Point fort relevé", "", f"{cellule(pf.get('constat'))} (preuves : {cellule(pf.get('preuves'))})", "", "## Preuves utilisées", "",
          "| Réf. | Collectée le | Source | Méthode | Empreinte (début) |", "|---|---|---|---|---|"]
    s += [f"| {p['ref']} | {p['collectee_le']} | {p['source']} | {p['methode']} | `{p['empreinte_sha256'][:12]}…` |" for p in csv_registre()]
    LIVRABLES.mkdir(exist_ok=True)
    (LIVRABLES / "registre-constats.md").write_text("\n".join(s) + "\n", encoding="utf-8")
    print(f"{VERT}livrables/registre-constats.md est prêt.{FIN} {GRIS}Dans VS Code : clic droit sur le fichier, puis Open Preview.{FIN}")
    if not executer(ex6).ok:
        print(f"{JAUNE}Il reste des points à revoir : make check EX=6{FIN}")


if __name__ == "__main__":
    main()
