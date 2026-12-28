# Programme de tests retenu pour l'audit technique

C'est la **version de référence** issue du TD1. Tout le monde part de la même base, quel que soit le travail rendu au TD1.
Comparez-la à la vôtre : qu'aviez-vous prévu en plus ? en moins ?

## Périmètre du TP1

PLANÉO, API-PLANÉO, leurs serveurs chez Nuvéa, les comptes PLANÉO, les sauvegardes, SRV-EDITION.
**Hors périmètre :** le SIRH (rapport de son éditeur), M365, l'enquête sur les vols.

## Les tests

| Test | Question posée | Critère | Preuves | Exercice |
|---|---|---|---|---|
| T1 | Quels services sont visibles depuis Internet ? Étaient-ils prévus ? | PSSI-07 | P-01, P-02, P-03 | 1 |
| T2 | Les comptes correspondent-ils à des personnes présentes, avec les bons droits ? | PSSI-03, 04, 05 | P-04, P-05 | 2 |
| T3 | Les serveurs sont-ils durcis et à jour ? | PSSI-09, 10 | P-06, P-07 | 3 |
| T4 | Une attaque laisserait-elle des traces, et quelqu'un les lirait-il ? | PSSI-11 | P-08, P-10 | 4 |
| T5 | Pourrait-on repartir après la perte des données ? | PSSI-12 | P-09, P-10 | 4 |
| T6 | L'API ne donne-t-elle à chacun que ce dont il a besoin ? | PSSI-15 | tests en direct | 5 |

L'échantillon de comptes (P-04) contient les **14 comptes d'administration**, soit tous ceux qui existent, et les comptes de
**deux agences** : Nantes Nord (l'incident) et Angers (choisie au hasard).

## Les règles d'engagement

1. Autorisation écrite de VALMÉRYS (15 janvier) et de l'hébergeur Nuvéa (18 janvier).
2. Tests sur la **copie de recette** de l'API, avec deux comptes de test. Jamais avec le compte d'un salarié.
3. On **prouve** une faiblesse avec le minimum de données. On ne copie pas la base.
4. Aucune modification, aucune suppression, aucun test de saturation.
5. Si l'on découvre une intrusion ou un danger immédiat, on **prévient tout de suite** la direction et la RSSI, sans attendre le rapport.

> Ces techniques ne s'utilisent que sur un système dont le propriétaire a donné son accord écrit. En France, l'accès non
> autorisé à un système est un délit (articles 323-1 et suivants du Code pénal).
