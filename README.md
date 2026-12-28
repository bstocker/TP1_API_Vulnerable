# TP1 : audit technique d'un SI

**Master 2 ILMSI · Audit sécurité du SI · Séance de 3 heures**

Au TD1, vous avez cadré l'audit de **VALMÉRYS**, un réseau d'aide à domicile. Nous sommes maintenant fin janvier 2027 :
les autorisations sont signées et les premières preuves sont collectées. Votre mission : les faire parler, compléter par
des tests en direct, puis **qualifier** vos constats sans confondre une faiblesse technique et un risque pour le métier.

📄 À relire avant de commencer (5 min) : [le cas VALMÉRYS](docs/cas-valmerys.md), surtout les sections 2 et 7, et
[le programme de tests](docs/programme-de-tests.md).

---

## Démarrer

1. Sur la page du [dépôt modèle](https://github.com/bstocker/TP1_API_Vulnerable) : **Use this template → Create a new repository**. Choisissez votre compte
   personnel, nommez-le `TP1_API_Vulnerable` et cochez **Private**. Dans *Settings → Collaborators*, ajoutez l'intervenante.
2. Dans votre dépôt : **Code → Codespaces → Create codespace on main**. Patientez 2 à 3 minutes.
3. Dans le terminal, en bas de l'écran, tapez :

   ```bash
   make preuves
   make check
   ```

   La première commande contrôle que personne n'a modifié les preuves. La seconde vous dit où vous en êtes.

> **Pas de Codespace ?** Avec Python 3.10 ou plus sur votre ordinateur : `pip install pyyaml`, puis `make check`. Sans
> la commande `make` (Windows), tapez `python outils/verifier.py`. Toutes les équivalences sont dans [docs/plan-b.md](docs/plan-b.md).

## Comment ça marche

- **Vous n'écrivez pas de code.** Vous tapez des commandes courtes, vous lisez, vous concluez.
- Vos réponses vont dans les fichiers de `travail/`. Les consignes sont en haut de chaque fichier.
- `make check` vérifie vos réponses et vous aide à les corriger. Relancez-la autant que vous voulez.
- Pour les questions ouvertes, l'outil regarde seulement si vous avez répondu. Le fond se discute en séance.
- **Bloqué ?** `make rattrapage EX=3` charge la solution des exercices 1 à 3 (votre version est gardée dans `travail/.sauvegarde/`).
- Travaillez à deux ou trois : une personne au clavier, une qui lit les preuves, une qui note. Changez à chaque exercice.
- Enregistrez : `git add . && git commit -m "Exercice 3" && git push`

> ⚠️ L'application fournie contient des faiblesses **volontaires**. Elle ne tourne que sur votre machine. Ces tests ne se
> font jamais sur un système réel sans l'accord écrit de son propriétaire.

## Les exercices

| # | Exercice | Durée | Guidage | Ce que vous apprenez |
|---|---|---|---|---|
| | Démarrage | 10 min | | |
| 1 | Architecture et exposition des services | 20 min | ●●● | Comparer le prévu et le réel |
| 2 | Comptes et habilitations | 25 min | ●●● | Rapprocher deux sources |
| 3 | Durcissement et vulnérabilités | 20 min | ●●○ | Relativiser une note technique |
| | *Pause* | 10 min | | |
| 4 | Journalisation et sauvegardes | 25 min | ●●○ | Se méfier du voyant vert |
| 5 | Sécurité applicative et API | 30 min | ●○○ | Tester en direct |
| 6 | Qualifier les constats → **livrable** | 30 min | ○○○ | Passer du fait au risque métier |
| | Mise en commun | 10 min | | |
| + | Pour aller plus loin : la chaîne d'attaque | libre | ○○○ | Relier les constats |

---

### Exercice 1 : architecture et exposition des services
Fichier : `travail/ex1_exposition.yaml`

Un **port** est une porte numérotée sur un serveur : 443 pour le web chiffré, 22 pour l'administration à distance (SSH),
5432 pour la base de données. Un **pare-feu** décide qui peut frapper à quelle porte. Comparez trois preuves :

```bash
make voir F=P-01     # la matrice des flux : ce qui est PRÉVU
make voir F=P-02     # les règles du pare-feu : ce qui est RÉGLÉ
make voir F=P-03     # le scan depuis Internet : ce qui est VISIBLE
make console         # la console de supervision, vue par un inconnu
```

<details><summary>💡 Indices</summary>

- Le port 80 est prévu : il renvoie seulement vers le 443.
- « filtered » veut dire que le pare-feu bloque : la porte n'est pas ouverte.
- Le pare-feu lit ses règles de haut en bas et applique la première qui correspond. R12 bloque tout le reste.
</details>

### Exercice 2 : comptes et habilitations
Fichier : `travail/ex2_habilitations.yaml`

La question de l'auditeur : **chaque compte correspond-il à une personne présente, avec les droits de son métier ?** Un
seul fichier ne suffit pas. Il faut rapprocher les comptes (P-04) et les effectifs des RH (P-05), deux sources indépendantes.

```bash
make voir F=P-04 OU=role=admin
make croiser
make echantillon N=10
```

<details><summary>💡 Indices</summary>

- Pour chercher un mot dans le rapprochement : `make croiser | grep parti`
- `h.vasseur` est la directrice générale. A-t-elle besoin d'administrer l'application ?
- `make echantillon` tire des comptes au hasard. Relancez-la 4 ou 5 fois avant de répondre.
</details>

### Exercice 3 : durcissement et vulnérabilités
Fichier : `travail/ex3_durcissement.yaml`

**Durcir** un serveur, c'est fermer tout ce qui ne sert pas et régler strictement le reste. Une **CVE** est une
vulnérabilité publique numérotée. Sa note **CVSS**, de 0 à 10, mesure sa gravité technique **en général**. Elle ne
connaît ni votre réseau, ni votre métier.

```bash
make voir F=P-06
make voir F=P-07
```

<details><summary>💡 Indices</summary>

- `MaxAuthTries` attend 3 **ou moins**.
- Pour la question 5, demandez-vous : qui peut atteindre ce serveur ? à quel moment ? et qu'y trouverait-il ?
- L'outil lit la version affichée par le service. La distribution a parfois corrigé la faille sans changer ce numéro :
  un auditeur prudent écrit « vulnérabilité signalée, à confirmer ».
</details>

### Exercice 4 : journalisation et sauvegardes
Fichier : `travail/ex4_traces_sauvegardes.yaml`

```bash
make voir F=P-08 OU=ECHEC              # les connexions ratées
make voir F=P-08 OU=203.0.113.77       # tout ce qu'a fait une adresse
make voir F=P-09                       # les comptes rendus de sauvegarde
make voir F=P-10                       # l'entretien avec l'infrastructure
```

<details><summary>💡 Indices</summary>

- Quelques échecs le matin sont normaux : tout le monde se trompe de mot de passe.
- Essayer **un** mot de passe courant sur **beaucoup** de comptes évite les blocages. Cette technique s'appelle la pulvérisation de mots de passe.
- Une sauvegarde de 41 Go qui tombe à 0,2 Go, qu'est-ce que cela peut vouloir dire ?
</details>

### Exercice 5 : sécurité applicative et API
Fichier : `travail/ex5_api.yaml`

Une **API** est un guichet : l'application MOBI y demande des données, l'API répond. L'auditeur se présente au guichet et
demande ce qu'il ne devrait pas obtenir. Vous avez deux identités de test, `intervenant` et `responsable`, plus `anonyme`.

```bash
make appel QUI=intervenant URL=/planning
make appel QUI=intervenant URL=/beneficiaires/1047
make essais
```

Chaque appel est noté, avec l'heure, dans `livrables/journal-des-tests.csv` : c'est votre traçabilité.

| OWASP API Security Top 10 (2023) | En clair |
|---|---|
| **API1** Broken Object Level Authorization | Je lis la fiche de quelqu'un d'autre |
| **API2** Broken Authentication | L'identification se contourne ou se force |
| **API3** Broken Object Property Level Authorization | Je reçois ou modifie des champs qui ne me concernent pas |
| **API4** Unrestricted Resource Consumption | Aucune limite au nombre ou à la taille des demandes |
| **API5** Broken Function Level Authorization | J'utilise une fonction réservée à d'autres |
| **API6** Unrestricted Access to Sensitive Business Flows | J'automatise à l'excès une action sensible |
| **API7** Server Side Request Forgery | Je fais envoyer une requête par le serveur |
| **API8** Security Misconfiguration | Un réglage est trop permissif ou trop bavard |
| **API9** Improper Inventory Management | Une vieille version oubliée est encore en ligne |
| **API10** Unsafe Consumption of APIs | L'application fait trop confiance à une API tierce |

<details><summary>💡 Indices</summary>

- Un refus est parfois la bonne réponse : 401 et 403 montrent qu'une protection fonctionne.
- Pour la question 10, imaginez que vous parlez à la fille de Mme Odette L.
- Et si on demande une fiche qui n'est pas un nombre ? Essayez `URL=/beneficiaires/abc` : que révèle la réponse ?
</details>

### Exercice 6 : qualifier les constats
Fichier : `travail/ex6_constats.yaml` · à lire : [`docs/qualifier-un-constat.md`](docs/qualifier-un-constat.md) (3 min)

Vous avez des faits. Faites-en des constats que la direction comprendra. C-01 est un exemple complet. Pour C-02,
l'observation est donnée. Pour C-03, vous choisissez le sujet. C-04 est un piège : note technique maximale, mais pour le métier ?

```bash
make check EX=6
make registre
```

Le second produit **`livrables/registre-constats.md`**. Gardez-le : le TD3 en fera un plan d'action.

<details><summary>💡 Indices</summary>

- Test simple : si votre « risque » peut se dire sans parler d'une personne, d'une visite ou d'une facture, c'est encore une faiblesse.
- Une cause est souvent une organisation : personne ne relit, personne ne prévient, le contrat ne dit rien.
- Pour noter la vraisemblance, comptez les barrières qui restent à franchir.
</details>

### ➕ Pour aller plus loin : la chaîne d'attaque
Fichier : `travail/ex7_chaine.yaml` · `make check EX=+`

Pris un par un, vos constats semblent supportables. Mis bout à bout, ils racontent une nuit de janvier.

---

## Pour réviser

- ANSSI, [Guide d'hygiène informatique](https://messervices.cyber.gouv.fr/guides/en-guideline-healthy-information-system-42-measures) : mesures 5, 6, 8, 9 et 13 (comptes), 19 et 23 (réseau), 34 (mises à jour), 36 (journaux), 37 (sauvegardes)
- ISO/IEC 27002:2022 : 5.15 à 5.18 (accès), 8.2 (privilèges), 8.8 (vulnérabilités), 8.9 (configuration), 8.13 (sauvegarde), 8.15 et 8.16 (journaux et surveillance), 8.20 à 8.22 (réseaux)
- CNIL, [Guide de la sécurité des données personnelles](https://www.cnil.fr/fr/guide-de-la-securite-des-donnees-personnelles-nouvelle-edition-2024) : fiches 4, 5, 8, 9, 16, 17 et 25
- CNIL, [Tracer les opérations](https://cnil.fr/fr/securite-tracer-les-operations) : journaux conservés entre six mois et un an, sauf cas particuliers
- OWASP, [API Security Top 10 2023](https://owasp.org/www-project-api-security/) et [ASVS 5.0](https://owasp.org/www-project-application-security-verification-standard/)
