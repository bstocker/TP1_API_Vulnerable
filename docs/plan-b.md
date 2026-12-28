# Plan B : travailler sans Codespace

## 1. Python est installé, mais pas `make`

| Avec `make` | Sans `make` |
|---|---|
| `make check` ou `make check EX=3` | `python outils/verifier.py` ou `python outils/verifier.py 3` |
| `make preuves` | `python outils/preuves.py integrite` |
| `make voir F=P-04 OU=role=admin` | `python outils/preuves.py voir P-04 role=admin` |
| `make croiser` | `python outils/preuves.py croiser` |
| `make echantillon N=10` | `python outils/preuves.py echantillon 10` |
| `make console` | `python outils/appel.py console` |
| `make appel QUI=intervenant URL=/planning` | `python outils/appel.py appel intervenant /planning` |
| `make essais` | `python outils/appel.py essais` |
| `make registre` | `python outils/registre.py` |
| `make rattrapage EX=3` | `python outils/rattrapage.py 3` |

Sous Windows, la commande s'appelle parfois `py` au lieu de `python`. Il n'y a pas de `grep` : comptez les lignes affichées.

## 2. Rien ne fonctionne

Tout le TP peut se faire avec un tableur et ce document. Les preuves de `preuves/` s'ouvrent dans Excel ou LibreOffice
(séparateur : point-virgule, encodage : UTF-8). Voici ce que répond l'API aux tests de l'exercice 5.

### A1 : anonyme demande `/beneficiaires/1042`

Code **401**

```json
{
  "erreur": "authentification requise"
}
```

### A2 : intervenant demande `/planning`

Code **200**

```json
{
  "date": "2027-01-27",
  "visites": [
    {
      "beneficiaire": 1042,
      "nom": "Yvette Aubin",
      "heure": "08:00"
    },
    {
      "beneficiaire": 1043,
      "nom": "Ahmed Ziani",
      "heure": "09:30"
    }
  ]
}
```

### A3 : intervenant demande `/beneficiaires/1042`

Code **200**

```json
{
  "id": 1042,
  "nom": "Yvette Aubin",
  "annee_naissance": 1936,
  "adresse": "11 rue de l'Exemple, 44000 Nantes",
  "code_porte": "Digicode B1503",
  "horaires": "08:00-09:00 et 18:30-19:15",
  "consignes": "Lever à deux personnes",
  "niveau_dependance": "GIR 2",
  "numero_secu": "0 00 00 00 000 002 00",
  "iban": "FR00 0000 0000 0000 0000 0002 000",
  "contact_famille": "06 00 00 00 02"
}
```

### A4 : intervenant demande `/beneficiaires/1047`

Code **200**

```json
{
  "id": 1047,
  "nom": "Marcel Gaudin",
  "annee_naissance": 1935,
  "adresse": "31 rue de l'Exemple, 44000 Nantes",
  "code_porte": "Digicode 9018",
  "horaires": "08:00-09:00 et 18:30-19:15",
  "consignes": "Alité, passage trois fois par jour",
  "niveau_dependance": "GIR 1",
  "numero_secu": "0 00 00 00 000 007 00",
  "iban": "FR00 0000 0000 0000 0000 0007 000",
  "contact_famille": "06 00 00 00 07"
}
```

### A5 : intervenant demande `/factures`

Code **403**

```json
{
  "erreur": "réservé aux responsables d'agence"
}
```

### A6 : intervenant demande `/export`

Code **200**

```json
[
  {
    "id": 1040,
    "nom": "Odette Lemoine",
    "annee_naissance": 1939,
    "adresse": "3 rue de l'Exemple, 44000 Nantes",
    "code_porte": "Digicode 48A17",
    "horaires": "08:00-09:00 et 18:30-19:15",
    "consignes": "Diabète, repas à surveiller",
    "niveau_dependance": "GIR 3",
    "numero_secu": "0 00 00 00 000 000 00",
    "iban": "FR00 0000 0000 0000 0000 0000 000",
    "contact_famille": "06 00 00 00 00"
  }
]
```

… et 11 autres fiches complètes (12 au total).

### Essais : 20 mauvais mots de passe, puis le bon

Les 20 essais renvoient le code **401**. Le bon mot de passe, juste après, renvoie le code **200**.

### Console de supervision, vue par un inconnu

Code **200**. La page s'affiche sans rien demander : liste des serveurs SRV-WEB, SRV-BDD et SRV-NAS, leurs adresses
internes, les versions des logiciels, la taille de la dernière sauvegarde (0,2 Go) et un bouton « Redémarrer un serveur ».

## 3. L'échantillon de l'exercice 2, sans l'outil

Sur 59 comptes, 3 sont en anomalie. En tirant 10 comptes au hasard, on n'en trouve **aucun** dans 57 % des cas environ.
Avec 20 comptes, on les manque tous dans 28 % des cas.
