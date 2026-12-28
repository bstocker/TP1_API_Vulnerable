#!/usr/bin/env python3
"""Vérification automatique du TP1.

    python outils/verifier.py        tous les exercices
    python outils/verifier.py 3      seulement l'exercice 3
    python outils/verifier.py --ci   code retour 1 si un exercice du socle échoue

Les réponses attendues sont recalculées à partir des preuves et de l'API de recette.
Pour les questions ouvertes, l'outil contrôle la forme. Le fond se discute en séance.
"""
import json
import re
import sys

import yaml

import appel
import preuves
from commun import FIN, GRAS, GRIS, JAUNE, RACINE, ROUGE, TRAVAIL, VERT, fichier_preuve, lire

sys.path.insert(0, str(RACINE / "appli"))

METIER = ("bénéficiaire", "beneficiaire", "visite", "famille", "domicile", "planning", "intervenant", "agence", "personne",
          "facture", "facturation", "département", "contrat", "convention", "confiance", "paie", "heures", "vol", "santé", "vie privée")
JUGEMENTS = ("risque", "pourrait", "pourraient", "danger", "grave", "catastroph", "mauvais", "inadmissible", "laxiste", "négligen")
REFS_TESTS = {"A1", "A2", "A3", "A4", "A5", "A6", "ESSAIS", "CONSOLE"}


class Resultat:
    def __init__(self):
        self.erreurs, self.infos = [], []

    def verifie(self, condition, message) -> bool:
        if not condition:
            self.erreurs.append(message)
        return bool(condition)

    def info(self, message):
        self.infos.append(message)

    @property
    def ok(self):
        return not self.erreurs


class Illisible(Exception):
    pass


def charger(nom: str) -> dict:
    chemin = TRAVAIL / nom
    try:
        d = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Illisible(f"travail/{nom} est introuvable. Pour le retrouver : git checkout -- travail/{nom}")
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        ou = f" (vers la ligne {m.line + 1})" if m else ""
        raise Illisible(f"travail/{nom} est mal formé{ou}. Vérifiez les guillemets, les « : » et le décalage de 2 espaces.")
    return d if isinstance(d, dict) else {}


def ens(v) -> set[str]:
    return {str(x).strip().lower() for x in v} if isinstance(v, list) else ({str(v).strip().lower()} if v not in (None, "") else set())


def txt(v) -> str:
    return "" if v is None else str(v).strip()


def ouinon(v) -> str:  # « oui » et « non » sans guillemets deviennent True et False en YAML
    return {"true": "oui", "false": "non"}.get(txt(v).lower(), txt(v).lower())


def phrase(r, v, titre, mini=25) -> bool:
    return r.verifie(len(txt(v)) >= mini, f"{titre} : répondez par une phrase complète.")


def dico(v) -> dict:
    return v if isinstance(v, dict) else {}


def ex1():
    r, d = Resultat(), charger("ex1_exposition.yaml")
    scan = fichier_preuve("P-03").read_text(encoding="utf-8")
    ouverts = set(re.findall(r"^(\d+)/tcp\s+open", scan, re.M))
    prevus = {f["port"] for f in lire("P-01") if f["source"] == "Internet"}
    regles = lire("P-02")
    r.verifie(ens(d.get("ports_ouverts")) == ouverts, "Q1 : relevez dans P-03 le numéro de chaque ligne « open », sur les DEUX serveurs.")
    r.verifie(ens(d.get("ports_non_prevus")) == ouverts - prevus, "Q2 : dans P-01, cherchez les lignes dont la source est « Internet ». Quels ports ouverts n'y sont pas ?")
    attendu = {x["regle"].lower() for x in regles if x["source"] == "Internet" and x["port"] in ouverts - prevus}
    r.verifie(ens(d.get("regles_en_cause")) == attendu, "Q3 : deux règles de P-02 ont pour source « Internet » et l'un de ces ports.")
    r.verifie(txt(d.get("regle_base_de_donnees")).upper() == "R09", "Q4 : cherchez les règles vers SRV-BDD, port 5432. Laquelle ne vient pas de l'application ?")
    r.verifie(ouinon(d.get("console_demande_mot_de_passe")) == "non", "Q5 : tapez make console et regardez si quelque chose vous est demandé.")
    phrase(r, d.get("lecon"), "Q6")
    if r.ok:
        r.info("Une règle « temporaire » de juin 2025 est toujours là. Personne ne relit les règles : c'est la cause, pas le port.")
    return r


def ex2():
    r, d = Resultat(), charger("ex2_habilitations.yaml")
    comptes, rh = lire("P-04"), {p["matricule"]: p for p in lire("P-05")}
    admins = [c for c in comptes if c["role"] == "admin"]
    partages = {"admin", "kori-support", "test-recette"}
    r.verifie(d.get("nb_admins") == len(admins), "Q1 : make voir F=P-04 OU=role=admin, puis lisez le nombre de lignes en bas.")
    sans = {c["identifiant"] for c in admins if c["mfa"] == "non"} - partages - {"svc-sauvegarde"}
    r.verifie(ens(d.get("admins_sans_mfa")) == sans, f"Q2 : {len(sans)} comptes attendus. Filtrez role=admin,mfa=non puis écartez ceux qui ne portent pas le nom d'une personne.")
    r.verifie(ens(d.get("comptes_partages")) == partages, "Q3 : trois comptes admin ne portent pas le nom d'une personne (sans compter svc-sauvegarde).")
    partis = {l["identifiant"] for l in preuves.rapprochement() if preuves.anomalie(l)}
    r.verifie(ens(d.get("partis_encore_actifs")) == partis, f"Q4 : {len(partis)} comptes attendus. Avec make croiser, cherchez situation_rh = parti ET compte = actif.")
    apres = {c["identifiant"] for c in comptes if (rh.get(c["matricule"]) or {}).get("date_sortie") and c["derniere_connexion"] > rh[c["matricule"]]["date_sortie"]}
    r.verifie(ens(d.get("connecte_apres_depart")) == apres, "Q5 : comparez date_sortie et derniere_connexion pour les comptes de la question 4.")
    larges = ens(d.get("droits_trop_larges"))
    r.verifie({"e.henry", "h.vasseur"} <= larges <= {"e.henry", "h.vasseur", "k.belhadj"}, "Q6 : avec make croiser, cherchez un intervenant qui a un autre rôle, et une personne de la direction qui est admin.")
    phrase(r, d.get("echantillon"), "Q7")
    if r.ok:
        r.info("l.perrin a quitté l'entreprise le 16 octobre et se connecte le 17 janvier. Gardez ce nom en tête.")
    return r


def ex3():
    r, d = Resultat(), charger("ex3_durcissement.yaml")
    bons = {"permitrootlogin", "passwordauthentication", "maxauthtries"}
    r.verifie(ens(d.get("reglages_non_conformes")) == bons, "Q1 : comparez P-06 et docs/durcissement.md ligne par ligne. Trois réglages diffèrent.")
    r.verifie(txt(d.get("cvss_le_plus_haut")).upper() == "V1", "Q2 : regardez la colonne cvss de P-07.")
    r.verifie(ouinon(d.get("serveur_joignable")) == "non", "Q3 : règle R11 de P-02, et dernière réponse de l'entretien P-10.")
    r.verifie(ouinon(d.get("v2_joignable")) == "oui", "Q4 : V2 touche le service SSH (port 22) de SRV-WEB. Que disait le scan P-03 ?")
    r.verifie(txt(d.get("a_corriger_en_premier")).upper() == "V2", "Q5 : une note CVSS mesure la gravité technique, pas la facilité d'accès chez VALMÉRYS. Laquelle un inconnu peut-il atteindre ?")
    phrase(r, d.get("pourquoi"), "Q5 (pourquoi)")
    phrase(r, d.get("angle_mort_de_l_outil"), "Q6")
    if r.ok:
        r.info("Le plus gros chiffre n'est pas toujours la première urgence. V1 reste à corriger : on change l'ordre, pas la liste.")
    return r


def ex4():
    r, d = Resultat(), charger("ex4_traces_sauvegardes.yaml")
    journal = fichier_preuve("P-08").read_text(encoding="utf-8").splitlines()
    ip = "203.0.113.77"
    siennes = [l for l in journal if l.endswith(f"ip={ip}")]
    r.verifie(txt(d.get("adresse_suspecte")) == ip, "Q1 : filtrez sur ECHEC et regardez les lignes du 17 janvier vers 2 h du matin.")
    r.verifie(d.get("nb_echecs") == sum("ECHEC" in l for l in siennes), "Q2 : make voir F=P-08 OU=203.0.113.77 | grep -c ECHEC")
    r.verifie(txt(d.get("compte_utilise")).lower() == "l.perrin", "Q3 : cherchez la seule ligne SUCCES de cette adresse.")
    r.verifie(d.get("nb_fiches") == sum("CONSULTATION" in l for l in siennes), "Q4 : make voir F=P-08 OU=203.0.113.77 | grep -c CONSULTATION")
    r.verifie(d.get("conservation_jours") == 30, "Q5 : deuxième réponse de l'entretien P-10.")
    r.verifie(ouinon(d.get("alerte")) == "non", "Q6 : première réponse de l'entretien P-10.")
    utiles = [l["date"] for l in lire("P-09") if float(l["taille_go"].replace(",", ".")) > 10]
    r.verifie(txt(d.get("derniere_utilisable")) == max(utiles), "Q7 : dans P-09, regardez la colonne taille_go. Quel est le dernier jour normal ?")
    phrase(r, d.get("indice"), "Q8", 8)
    n = d.get("nb_exigences_demontrees")
    r.verifie(n == 0 and not isinstance(n, bool), "Q9 : la tâche tourne chaque jour, mais que contient-elle depuis le 12 janvier ? Et les deux autres exigences, selon P-10 ?")
    phrase(r, d.get("que_faites_vous"), "Q10", 40)
    if r.ok:
        r.info("Un voyant vert n'est pas une preuve : seule une restauration réussie prouve qu'une sauvegarde fonctionne.")
    return r


def ex5():
    r, d = Resultat(), charger("ex5_api.yaml")
    import api_planeo
    serveurs = api_planeo.lancer(0, 0)  # une copie neuve, sur un port libre
    base = f"http://127.0.0.1:{serveurs[0].server_address[1]}"
    try:
        demandes = {"A1": ("anonyme", "/beneficiaires/1042"), "A2": ("intervenant", "/planning"), "A3": ("intervenant", "/beneficiaires/1042"),
                    "A4": ("intervenant", "/beneficiaires/1047"), "A5": ("intervenant", "/factures"), "A6": ("intervenant", "/export")}
        obtenus = {k: appel.appel(*v, base=base, trace=False) for k, v in demandes.items()}
    finally:
        for s in serveurs:
            s.shutdown()
            s.server_close()
    champs = {c.lower() for c in json.loads(obtenus["A3"][1])}
    tests = dico(d.get("tests"))
    for k, (code, _) in obtenus.items():
        t = dico(tests.get(k))
        if t.get("code") != code:
            r.verifie(False, f"{k} : lancez la commande et notez le code affiché.")
            continue
        bon = "non-conforme" if k in ("A4", "A6") else "conforme"
        r.verifie(txt(t.get("verdict")).lower().replace(" ", "-") == bon, f"{k} : un intervenant devrait-il obtenir cette réponse ? Un refus (401, 403) peut être une bonne nouvelle.")
    cites = ens(d.get("champs_inutiles"))
    utiles = {"id", "nom", "adresse", "code_porte", "horaires", "consignes"}
    r.verifie(len(cites) >= 2 and cites <= champs - utiles, "Q7 : recopiez au moins 2 noms de champs de la réponse A3, sans ceux dont il a besoin pour sa visite.")
    r.verifie(ouinon(d.get("compte_bloque")) == "non", "Q8 : après 20 échecs, que donne le bon mot de passe ?")
    o = dico(d.get("owasp"))
    for cle, bon, aide in (("lire_la_fiche_d_un_autre", "API1", "on accède à un OBJET (une fiche) qui n'est pas à soi"),
                           ("recevoir_des_champs_inutiles", "API3", "le problème porte sur des PROPRIÉTÉS (champs) de l'objet"),
                           ("utiliser_une_fonction_interdite", "API5", "on accède à une FONCTION réservée à d'autres")):
        r.verifie(re.sub(r"[^A-Z0-9]", "", txt(o.get(cle)).upper().split(":")[0]) == bon, f"Q9, {cle} : {aide}. Voyez le tableau du README.")
    p = txt(d.get("pour_la_direction"))
    if phrase(r, p, "Q10", 40):
        jargon = [m for m in ("api", "bola", "owasp", "token", "jeton", "endpoint", "http", "url", "requête", "json", "serveur") if re.search(rf"\b{m}s?\b", p.lower())]
        r.verifie(not jargon, f"Q10 : reformulez sans le mot « {jargon[0] if jargon else ''} ». La directrice doit comprendre du premier coup.")
    if r.ok:
        r.info("A1, A2 et A5 sont conformes : notez-le aussi. Un audit qui ne cite que des défauts perd en crédibilité.")
    return r


CHAMPS = ("titre", "observation", "preuves", "critere", "cause", "scenario", "gravite", "vraisemblance", "justification", "recommandation")


def note(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4


def ex6():
    r, d = Resultat(), charger("ex6_constats.yaml")
    attendu = {"S1": "observation", "S2": "vulnerabilite", "S3": "risque", "S4": "non-conformite", "S5": "observation", "S6": "risque"}
    tri = dico(d.get("tri"))
    faux = [k for k, v in attendu.items() if txt(tri.get(k)).lower().replace("é", "e").replace(" ", "-") != v]
    r.verifie(not faux, f"A. Tri à revoir : {', '.join(faux)}. Un fait daté ? un critère cité ? une faiblesse exploitable ? une conséquence pour le métier ?")
    refs = {p["ref"] for p in csv_registre()} | REFS_TESTS
    constats = dico(d.get("constats"))
    for cid in ("C-01", "C-02", "C-03", "C-04"):
        c = dico(constats.get(cid))
        vides = [k for k in CHAMPS if c.get(k) in (None, "", [])]
        if vides:
            r.verifie(False, f"{cid} : à remplir → {', '.join(vides)}.")
            continue
        r.verifie(note(c["gravite"]) and note(c["vraisemblance"]), f"{cid} : gravite et vraisemblance sont des entiers de 1 à 4.")
        inconnues = {str(p).upper() for p in (c["preuves"] if isinstance(c["preuves"], list) else [c["preuves"]])} - refs
        r.verifie(not inconnues, f"{cid} : preuve inconnue ({', '.join(sorted(inconnues))}). Références : P-01 à P-10, A1 à A6, ESSAIS, CONSOLE.")
        juge = [m for m in JUGEMENTS if m in txt(c["observation"]).lower()]
        r.verifie(not juge, f"{cid} : l'observation contient « {juge[0] if juge else ''} ». Gardez le fait ; la conséquence va dans scenario.")
        r.verifie(any(m in txt(c["scenario"]).lower() for m in METIER), f"{cid} : le scénario reste technique. Que se passe-t-il pour les bénéficiaires, les visites, les familles, la facturation ?")
        r.verifie(len(txt(c["justification"])) >= 30, f"{cid} : justifiez les deux notes (ce qui aggrave, ce qui protège).")
    c2, c4 = dico(constats.get("C-02")), dico(constats.get("C-04"))
    if all(note(c.get(k)) for c in (c2, c4) for k in ("gravite", "vraisemblance")):
        r.verifie(c4["gravite"] * c4["vraisemblance"] < c2["gravite"] * c2["vraisemblance"],
                  "C-04 pèse autant ou plus que C-02. CVSS 10, oui, mais sur un serveur sans Internet, allumé une fois par mois. Qui peut l'atteindre ?")
    pf = dico(d.get("point_fort"))
    r.verifie(len(txt(pf.get("constat"))) >= 20 and pf.get("preuves"), "C. Citez un point qui fonctionne, avec sa preuve (exercices 1, 3 ou 5).")
    if r.ok:
        r.info("Lancez maintenant : make registre. C'est votre livrable, il servira au TD3.")
    return r


def csv_registre():
    import csv
    with open(RACINE / "preuves" / "registre-des-preuves.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def bonus():
    r, d = Resultat(), charger("ex7_chaine.yaml")
    ordre = d.get("ordre")
    r.verifie(isinstance(ordre, list) and [txt(x).lower() for x in ordre] == list("bdac"), "Q1 : relisez les lignes de 203.0.113.77 dans P-08, de haut en bas.")
    m = dico(d.get("mesures"))
    vides = [k for k in "abcd" if len(txt(m.get(k))) < 10]
    r.verifie(not vides, f"Q2 : une mesure par étape (manquent : {', '.join(vides)}).")
    phrase(r, d.get("ancienne_version"), "Q3")
    r.verifie(txt(d.get("owasp")).upper().split(":")[0] == "API9", "Q3 : quel numéro parle d'inventaire ?")
    r.verifie(ouinon(d.get("prouve_les_vols")) == "non", "Q4 : comparez la date des vols et celles des journaux disponibles.")
    phrase(r, d.get("pourquoi"), "Q4")
    return r


EXERCICES = [("1", "Architecture et exposition des services", ex1, True), ("2", "Comptes et habilitations", ex2, True),
             ("3", "Durcissement et vulnérabilités", ex3, True), ("4", "Journalisation et sauvegardes", ex4, True),
             ("5", "Sécurité applicative et API", ex5, True), ("6", "Qualifier les constats", ex6, True),
             ("+", "Pour aller plus loin : la chaîne d'attaque", bonus, False)]


def executer(fn) -> Resultat:
    try:
        return fn()
    except Illisible as e:
        r = Resultat()
        r.erreurs.append(str(e))
    except Exception as e:  # une saisie imprévue ne doit pas arrêter la vérification
        r = Resultat()
        r.erreurs.append(f"Réponse impossible à lire ({type(e).__name__} : {e}). Comparez votre fichier au modèle.")
    return r


def main(argv) -> int:
    ci = "--ci" in argv
    choix = [a for a in argv if not a.startswith("--")]
    if choix and choix[0] not in {e[0] for e in EXERCICES}:
        print("Usage : make check EX=<1 à 6, ou +>")
        return 1
    print(f"\n{GRAS}TP1 : audit technique du SI de VALMÉRYS{FIN}\n")
    reussis, premier = 0, None
    for num, titre, fn, socle in EXERCICES:
        if choix and num not in choix:
            continue
        res = executer(fn)
        reussis += res.ok and socle
        couleur = VERT if res.ok else ROUGE if socle else JAUNE
        print(f" {couleur}{'✔' if res.ok else '✘'}{FIN} Exercice {num} : {titre}")
        if not res.ok:
            if premier and not choix:
                print(f"   {GRIS}(terminez d'abord l'exercice {premier}){FIN}")
                continue
            premier = premier or (num if socle else None)
            for e in res.erreurs[:6]:
                print(f"   {couleur}→{FIN} {e}")
            if len(res.erreurs) > 6:
                print(f"   {GRIS}... et {len(res.erreurs) - 6} autre(s) point(s){FIN}")
        for i in res.infos:
            print(f"   {GRIS}{i}{FIN}")
    if not choix:
        total = sum(e[3] for e in EXERCICES)
        print(f"\n Progression : {'█' * reussis}{'░' * (total - reussis)} {reussis}/{total}")
        if premier in ("1", "2", "3"):
            print(f" Bloqué ? {GRIS}make rattrapage EX={premier}{FIN} charge une solution pour continuer.\n")
        elif not premier:
            print(f" {VERT}Socle terminé, bravo !{FIN} Lancez make registre.\n")
    return 1 if ci and premier else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
