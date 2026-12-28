"""Interroger l'API de recette et la console, sans écrire de code. Chaque test est noté dans livrables/journal-des-tests.csv."""
import csv
import html
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime

from commun import FIN, GRAS, GRIS, LIVRABLES, RACINE, VERT

API, CONSOLE = "http://127.0.0.1:8080", "http://127.0.0.1:9090"
SENS = {200: "OK, la réponse est donnée", 401: "refusé : il faut s'identifier", 403: "refusé : ce compte n'a pas le droit",
        404: "cette adresse n'existe pas", 500: "erreur du serveur"}
sans_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http(url: str, donnees: dict | None = None, jeton: str = "") -> tuple[int, str]:
    entetes = {"Content-Type": "application/json"} | ({"Authorization": f"Bearer {jeton}"} if jeton else {})
    req = urllib.request.Request(url, json.dumps(donnees).encode() if donnees is not None else None, entetes)
    try:
        with sans_proxy.open(req, timeout=5) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def en_marche() -> bool:
    try:
        http(API + "/")
        http(CONSOLE + "/")
        return True
    except OSError:
        return False


def demarrer(bavard: bool = False) -> None:
    if not en_marche():
        subprocess.Popen([sys.executable, str(RACINE / "appli" / "api_planeo.py")], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(50):
            time.sleep(0.1)
            if en_marche():
                break
        else:
            raise SystemExit("L'API ne démarre pas. Utilisez les captures : docs/plan-b.md")
    if bavard:
        print(f"{VERT}L'API de recette et la console sont démarrées.{FIN}")


def noter(qui: str, quoi: str, resultat: str) -> None:
    LIVRABLES.mkdir(exist_ok=True)
    chemin = LIVRABLES / "journal-des-tests.csv"
    nouveau = not chemin.exists()
    with open(chemin, "a", encoding="utf-8", newline="") as f:
        c = csv.writer(f, delimiter=";", lineterminator="\n")
        if nouveau:
            c.writerow(["date_heure", "compte", "test", "resultat"])
        c.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), qui, quoi, resultat])


def appel(qui: str, url: str, base: str = API, trace: bool = True) -> tuple[int, str]:
    qui = qui.strip().lower()
    if qui not in ("anonyme", "intervenant", "responsable"):
        raise SystemExit("QUI vaut anonyme, intervenant ou responsable. Exemple : make appel QUI=intervenant URL=/planning")
    if not url.startswith("/"):
        raise SystemExit("URL commence par « / ». Exemple : make appel QUI=intervenant URL=/planning")
    jeton = ""
    if qui != "anonyme":
        mdp = {"intervenant": "Recette-2027", "responsable": "Recette-2028"}[qui]
        jeton = json.loads(http(base + "/api/v1/connexion", {"identifiant": f"audit.{qui}", "mot_de_passe": mdp})[1])["jeton"]
    adresse = url if url.startswith("/api/") else "/api/v1" + url
    code, corps = http(base + adresse, jeton=jeton)
    if trace:
        noter(qui, adresse, f"code {code}")
    return code, corps


def essais(base: str = API, nb: int = 20) -> tuple[list[int], int]:
    codes = [http(base + "/api/v1/connexion", {"identifiant": "audit.intervenant", "mot_de_passe": f"essai-{i}"})[0] for i in range(1, nb + 1)]
    return codes, http(base + "/api/v1/connexion", {"identifiant": "audit.intervenant", "mot_de_passe": "Recette-2027"})[0]


def main(args: list[str]) -> None:
    action = args[0] if args else ""
    if action == "demarrer":
        return demarrer(True)
    if action not in ("appel", "essais", "console"):
        raise SystemExit("Actions : demarrer, appel, essais, console")
    demarrer()
    if action == "appel":
        qui, url = (args[1:] + ["", ""])[:2]
        code, corps = appel(qui, url)
        print(f"\n{GRAS}Code {code}{FIN} : {SENS.get(code, '')}\n")
        try:
            d = json.loads(corps)
            print(json.dumps(d, ensure_ascii=False, indent=2))
            if isinstance(d, list):
                print(f"{GRIS}{len(d)} élément(s){FIN}")
        except ValueError:
            print(corps)
        print(f"\n{GRIS}Test noté dans livrables/journal-des-tests.csv{FIN}")
    elif action == "essais":
        codes, final = essais()
        for i, c in enumerate(codes, 1):
            print(f" essai {i:2} : code {c}")
        print(f" bon mot de passe, juste après : {GRAS}code {final}{FIN} ({SENS.get(final)})")
        noter("anonyme", "20 mauvais mots de passe puis le bon", f"codes {sorted(set(codes))} puis {final}")
    else:
        code, page = http(CONSOLE + "/")
        texte = re.sub(r"</(tr|h1|p|button|title)>", "\n", page)
        texte = re.sub(r"</t[hd]>", " | ", texte)
        print(f"\n{GRAS}Code {code}{FIN} : {SENS.get(code)}\n")
        print(html.unescape(re.sub(r"<[^>]+>", "", texte)).strip())
        noter("anonyme", "console de supervision", f"code {code}")


if __name__ == "__main__":
    main(sys.argv[1:])
