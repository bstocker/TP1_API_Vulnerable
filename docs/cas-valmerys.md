# VALMÉRYS : l'organisation fictive du fil rouge

> Ce document sert de décor à **toutes les séances** du module. L'entreprise, les personnes, les chiffres et les
> incidents sont **fictifs**.

## 1. Qui est VALMÉRYS ?

VALMÉRYS est un réseau d'**aide à domicile**. Ses intervenants se rendent chaque jour chez des personnes âgées ou en
situation de handicap : lever, repas, toilette, ménage, courses, compagnie.

| Élément | Valeur |
|---|---|
| Agences | 38, dans l'ouest de la France |
| Bénéficiaires | ≈ 19 500 personnes, dont 70 % ont plus de 80 ans |
| Intervenants à domicile | ≈ 2 480, avec beaucoup de mouvements : 610 départs en 2026 |
| Siège (Nantes) | 140 salariés, dont 8 à la DSI |
| Chiffre d'affaires | ≈ 62 M€, dont 60 % financés par les Départements |

## 2. Le système d'information

| Brique | À quoi elle sert | Hébergement |
|---|---|---|
| **PLANÉO** | Application métier développée sur mesure : fiches des bénéficiaires, plannings, heures réalisées. Utilisée par les agences dans un navigateur | Hébergeur Nuvéa |
| **API-PLANÉO** | La « porte d'entrée » par laquelle les applications demandent des données à PLANÉO | Hébergeur Nuvéa |
| **MOBI** | Application mobile des intervenants : planning du jour, adresse, consignes, code de porte | Téléphones, via API-PLANÉO |
| **PORTAIL-FAMILLES** | Les proches y consultent les passages prévus et réalisés | Hébergeur Nuvéa, via API-PLANÉO |
| **BDD-PLANÉO** | Base de données PostgreSQL de PLANÉO | Hébergeur Nuvéa |
| **SRV-EDITION** | Serveur qui imprime les contrats et les factures, une fois par mois | Local technique du siège, réseau isolé |
| **SUPERVISION** | Console qui affiche l'état des serveurs | Hébergeur Nuvéa |
| **SRV-NAS** | Stockage des sauvegardes | Local technique du siège |
| **SIRH** | Paie et contrats. Source faisant autorité pour les arrivées et les départs | SaaS, éditeur externe |
| **M365** | Messagerie et bureautique | SaaS |

![Schéma du SI](schema-si.svg)

## 3. Les personnes et les organisations

| Qui | Rôle | À savoir |
|---|---|---|
| **Hélène Vasseur** | Directrice générale | A commandé l'audit |
| **Karim Belhadj** | Directeur des opérations | Responsable métier des plannings et des agences |
| **Laurent Quéré** | DSI | 8 personnes, dont 2 pour l'infrastructure |
| **Nadia Ferrand** | RSSI à mi-temps | L'autre moitié de son temps, elle **administre l'infrastructure** |
| **Me Julie Astier** | DPO externe | 2 jours par mois |
| **Claire Rousseau** | Responsable de l'agence de Nantes Nord | Son agence a vécu l'incident |
| **Studio Kori** | Prestataire | Développe et maintient PLANÉO et son API. 3 développeurs ont des comptes d'administration |
| **Nuvéa** | Prestataire | Hébergeur. Les tests techniques sur ses serveurs exigent un accord écrit, demandé 10 jours avant |
| **Les Départements** | Financeurs | Paient sur la base des heures déclarées dans PLANÉO |
| **Bénéficiaires et familles** | Personnes concernées | Leurs données et leur domicile sont en jeu |
| **CSE** | Représentants du personnel | Doit être informé si l'audit observe l'activité des salariés |

## 4. Ce que fait VALMÉRYS, et ce qui compte pour elle

- **Assurer les visites** à domicile, tous les jours, y compris le week-end. Une visite manquée peut mettre une personne en danger.
- **Organiser les plannings** et remplacer les absents en quelques heures.
- **Déclarer les heures** réalisées et facturer les familles et les Départements.
- **Garder la confiance** des bénéficiaires, des familles et des financeurs.

Informations sensibles : **adresse et code de porte**, **horaires de présence** à domicile, **niveau de dépendance et
consignes de santé**, numéro de sécurité sociale, coordonnées bancaires, contacts de la famille.

## 5. Le déclencheur

**Samedi 14 novembre 2026, Nantes.** Un inconnu entre chez Mme Odette L., 87 ans, en composant le bon code de porte. Il
se présente comme « le remplaçant », dix minutes après le départ de l'intervenante habituelle. Il repart avec des bijoux.
La semaine suivante, deux familles de la même agence racontent la même histoire.

La police enquête. VALMÉRYS ne sait pas dire si l'information vient de son système, d'un salarié ou d'une simple
observation dans la rue. Un des Départements financeurs demande un **audit de sécurité indépendant** avant de renouveler
sa convention, le **31 mars 2027**.

## 6. La demande de la direction

> **De :** Hélène Vasseur · **À :** votre cabinet d'audit · **Date :** lundi 11 janvier 2027
>
> Bonjour,
>
> Comme vous le savez, trois de nos bénéficiaires ont été volés en novembre. Le Département veut un audit indépendant
> avant de renouveler notre convention, le 31 mars. Nous avons besoin de savoir si les données de nos bénéficiaires sont
> correctement protégées dans PLANÉO, son API et l'application MOBI, et si les accès sont bien gérés.
>
> Regardez l'application et ses serveurs, les comptes, les sauvegardes. Le SIRH vient d'être audité par son éditeur :
> inutile d'y revenir, nous vous donnerons son rapport. Je ne sais pas s'il faut inclure le Portail Familles, Laurent
> vous dira.
>
> Si possible, dites-moi aussi qui a donné les codes de porte. Et j'aimerais une attestation écrite que nous sommes
> sécurisés, pour rassurer le Département.
>
> Une contrainte : aucune interruption de PLANÉO entre 6 h et 21 h, sept jours sur sept. Vous pouvez venir la semaine du
> 25 janvier. Je voudrais votre rapport pour le 12 février, je le présente au comité de direction le 19.
>
> Merci, Hélène Vasseur

## 7. Les règles internes (extrait de la PSSI de 2023)

La PSSI est la politique de sécurité du système d'information. Elle a été signée par la direction en mars 2023.

| Règle | Texte |
|---|---|
| **PSSI-03** | Chaque compte est nominatif. Le compte d'une personne qui part est désactivé sous 24 heures. |
| **PSSI-04** | Tout compte d'administration est protégé par une authentification multifacteur (MFA). |
| **PSSI-05** | Les droits d'un compte correspondent au métier inscrit au SIRH. |
| **PSSI-07** | Seuls les flux inscrits dans la matrice des flux sont ouverts sur le pare-feu. |
| **PSSI-09** | Sur un serveur exposé à Internet, une vulnérabilité critique ou élevée est corrigée sous 30 jours. |
| **PSSI-10** | Les serveurs respectent le guide de durcissement interne. |
| **PSSI-11** | Les journaux de connexion sont conservés 12 mois et analysés chaque semaine. |
| **PSSI-12** | Les données de PLANÉO sont sauvegardées chaque jour, avec une copie hors ligne. La restauration est testée tous les 6 mois. |
| **PSSI-14** | Les applications doivent être bien sécurisées. |
| **PSSI-15** | Un intervenant n'accède qu'aux fiches des bénéficiaires inscrits à son planning. |

## 8. Ce que l'auditeur peut examiner

| Population | Nombre | Remarque |
|---|---|---|
| Comptes d'administration de PLANÉO | 14 | DSI, siège et Studio Kori |
| Comptes d'intervenants actifs | ≈ 2 480 | |
| Départs enregistrés en 2026 | 610 | Liste fournie par le SIRH |
| Agences | 38 | De 12 à 190 intervenants |
| Règles du pare-feu | 12 | |
| Comptes rendus de sauvegarde | 1 par jour | 12 mois disponibles |
| Documents | PSSI 2023, matrice des flux de 2024, contrat Nuvéa, contrat Studio Kori | Le contrat Studio Kori n'a pas de clause de sécurité |
