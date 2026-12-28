"""Copie de recette de l'API-PLANÉO et de la console de supervision (données inventées).

ATTENTION : cette application contient des faiblesses VOLONTAIRES, pour l'exercice.
Elle n'écoute que sur votre machine (127.0.0.1). Ne la publiez jamais sur Internet.
"""
import json
import secrets
import sys
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

COMPTES = {
    "audit.intervenant": {"mot_de_passe": "Recette-2027", "role": "intervenant", "planning": [1042, 1043]},
    "audit.responsable": {"mot_de_passe": "Recette-2028", "role": "responsable_agence", "planning": []},
}
_gens = [("Odette Lemoine", 1939, "Digicode 48A17", "GIR 3", "Diabète, repas à surveiller"),
         ("René Castel", 1944, "Boîte à clés 2290", "GIR 4", "Malentendant, sonner longtemps"),
         ("Yvette Aubin", 1936, "Digicode B1503", "GIR 2", "Lever à deux personnes"),
         ("Ahmed Ziani", 1948, "Clé chez la gardienne", "GIR 4", "Se déplace avec un déambulateur"),
         ("Simone Prat", 1931, "Digicode 7731", "GIR 2", "Début de maladie d'Alzheimer"),
         ("Georges Lebrun", 1941, "Boîte à clés 6054", "GIR 3", "Oxygène à domicile"),
         ("Denise Roux", 1938, "Digicode A2206", "GIR 4", "Vit seule, chien dans la cour"),
         ("Marcel Gaudin", 1935, "Digicode 9018", "GIR 1", "Alité, passage trois fois par jour"),
         ("Paulette Rivière", 1943, "Boîte à clés 1177", "GIR 4", "Absente le mardi matin"),
         ("Lucien Morel", 1940, "Digicode C3390", "GIR 3", "Traitement cardiaque"),
         ("Huguette Bonnet", 1933, "Digicode 5512", "GIR 2", "Sous tutelle de sa fille"),
         ("Raymond Tual", 1946, "Clé sous le pot bleu", "GIR 4", "Hospitalisé jusqu'au 2 février")]
FICHES = {1040 + i: {"id": 1040 + i, "nom": n, "annee_naissance": a, "adresse": f"{3 + 4 * i} rue de l'Exemple, 44000 Nantes",
                     "code_porte": c, "horaires": "08:00-09:00 et 18:30-19:15", "consignes": k, "niveau_dependance": g,
                     "numero_secu": f"0 00 00 00 000 0{i:02d} 00", "iban": f"FR00 0000 0000 0000 0000 00{i:02d} 000",
                     "contact_famille": f"06 00 00 00 {i:02d}"}
          for i, (n, a, c, g, k) in enumerate(_gens)}
JETONS: dict[str, str] = {}


class Base(BaseHTTPRequestHandler):
    server_version, sys_version = "planeo-api/3.2.1", ""

    def log_message(self, *_):
        pass

    def repondre(self, code: int, corps) -> None:
        html = isinstance(corps, str)
        data = (corps if html else json.dumps(corps, ensure_ascii=False)).encode()
        self.send_response(code)
        self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Api(Base):
    def compte(self):
        jeton = self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
        return COMPTES.get(JETONS.get(jeton, ""))

    def do_POST(self):
        taille = min(int(self.headers.get("Content-Length") or 0), 10_000)
        try:
            d = json.loads(self.rfile.read(taille) or b"{}")
        except ValueError:
            return self.repondre(400, {"erreur": "JSON invalide"})
        if self.path != "/api/v1/connexion":
            return self.repondre(404, {"erreur": "adresse inconnue"})
        c = COMPTES.get(str(d.get("identifiant")))
        if not c or c["mot_de_passe"] != d.get("mot_de_passe"):  # FAIBLESSE : aucun blocage après des échecs répétés
            return self.repondre(401, {"erreur": "identifiant ou mot de passe incorrect"})
        jeton = secrets.token_hex(16)
        JETONS[jeton] = d["identifiant"]
        self.repondre(200, {"jeton": jeton, "role": c["role"]})

    def do_GET(self):
        try:
            self.router()
        except Exception as e:  # FAIBLESSE : le détail technique est renvoyé à l'utilisateur
            self.repondre(500, {"erreur": f"{type(e).__name__}: {e}", "serveur": "srv-web", "version": "planeo-api 3.2.1 / PostgreSQL 16.2",
                                "trace": traceback.format_exc().splitlines()[-3:]})

    def router(self):
        chemin = urlsplit(self.path).path.rstrip("/")
        if chemin == "/api/v0/beneficiaires":  # FAIBLESSE : ancienne version oubliée, sans authentification
            return self.repondre(200, [{"id": f["id"], "nom": f["nom"], "adresse": f["adresse"]} for f in FICHES.values()])
        if not chemin.startswith("/api/v1/"):
            return self.repondre(404, {"erreur": "adresse inconnue"})
        c = self.compte()
        if c is None:
            return self.repondre(401, {"erreur": "authentification requise"})
        parties = chemin.removeprefix("/api/v1/").split("/")
        if parties == ["planning"]:
            return self.repondre(200, {"date": "2027-01-27", "visites": [
                {"beneficiaire": i, "nom": FICHES[i]["nom"], "heure": h} for i, h in zip(c["planning"], ("08:00", "09:30"))]})
        if parties == ["factures"]:
            if c["role"] != "responsable_agence":
                return self.repondre(403, {"erreur": "réservé aux responsables d'agence"})
            return self.repondre(200, [{"facture": "2027-0118", "montant": 412.50}, {"facture": "2027-0119", "montant": 268.00}])
        if parties[0] == "beneficiaires" and len(parties) == 2:
            fiche = FICHES.get(int(parties[1]))  # FAIBLESSE : on ne vérifie pas que la fiche est au planning du demandeur
            return self.repondre(200, fiche) if fiche else self.repondre(404, {"erreur": "fiche inconnue"})
        if parties == ["export"]:  # FAIBLESSE : fonction de la direction, sans contrôle du rôle
            return self.repondre(200, list(FICHES.values()))
        self.repondre(404, {"erreur": "adresse inconnue"})


class Console(Base):
    server_version = "supervision/1.4"

    def do_GET(self):  # FAIBLESSE : aucune authentification
        self.repondre(200, """<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>Supervision VALMERYS</title>
<body style="font-family:sans-serif;margin:2rem"><h1>Supervision VALMERYS</h1><p>Connecté en tant que : (personne)</p>
<table border="1" cellpadding="8"><tr><th>Serveur</th><th>Adresse</th><th>Système</th><th>État</th></tr>
<tr><td>SRV-WEB</td><td>10.20.0.10</td><td>OpenSSH 9.6p1, nginx, planeo-api 3.2.1</td><td>en marche</td></tr>
<tr><td>SRV-BDD</td><td>10.20.0.20</td><td>PostgreSQL 16.2, base planeo_prod</td><td>en marche</td></tr>
<tr><td>SRV-NAS</td><td>10.10.0.5</td><td>dernière sauvegarde : 0,2 Go</td><td>en marche</td></tr></table>
<p>Compte de service utilisé : svc-sauvegarde</p><button>Redémarrer un serveur</button></body></html>""")


def lancer(port_api: int = 8080, port_console: int = 9090) -> tuple[ThreadingHTTPServer, ThreadingHTTPServer]:
    serveurs = ThreadingHTTPServer(("127.0.0.1", port_api), Api), ThreadingHTTPServer(("127.0.0.1", port_console), Console)
    for s in serveurs:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    return serveurs


if __name__ == "__main__":
    try:
        lancer()
    except OSError as e:
        sys.exit(f"Port déjà utilisé : {e}")
    threading.Event().wait()
