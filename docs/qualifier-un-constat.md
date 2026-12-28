# Qualifier un constat sans confondre faiblesse et risque

## Quatre mots, quatre choses différentes

| Mot | Question | Exemple |
|---|---|---|
| **Observation** (un fait) | Qu'ai-je vu, où, quand ? | « Le 25 janvier, 12 règles de pare-feu sur 12 examinées. La règle R12 ouvre le port 21. » |
| **Non-conformité** | Quel critère n'est pas respecté ? | « Ce port n'est pas dans la matrice des flux : écart à PSSI-07. » |
| **Vulnérabilité** (une faiblesse) | Qu'est-ce qu'un attaquant pourrait exploiter ? | « Ce service transmet les mots de passe en clair. » |
| **Risque** | Qu'arriverait-il au **métier**, avec quelle gravité et quelle vraisemblance ? | « Un tiers modifie les plannings : des visites ne sont pas assurées. » |

Une non-conformité n'est pas toujours un risque élevé. Un risque élevé n'est pas toujours une non-conformité : la règle
peut manquer. Une faiblesse très grave sur le papier peut peser peu, si rien ne permet de l'atteindre.

## La phrase qui aide

> **Parce que** *[cause]*, **on a observé** *[fait + preuve]*, **alors que** *[critère]* **demande** *[attendu]*.
> **Il pourrait en résulter** *[scénario métier]*, **avec** *[gravité]* **et** *[vraisemblance]*.

## Les échelles

| | Gravité (pour le métier) | Vraisemblance |
|---|---|---|
| **1** | Mineure : gêne interne | Peu vraisemblable : il faudrait franchir plusieurs barrières solides |
| **2** | Significative : quelques bénéficiaires ou une agence perturbés | Vraisemblable : possible avec du temps ou un accès interne |
| **3** | Grave : atteinte à la vie privée ou service perturbé à grande échelle | Très vraisemblable : à la portée d'un attaquant ordinaire |
| **4** | Critique : danger pour des personnes, ou survie de l'entreprise | Quasi certaine : déjà arrivé, ou faisable en quelques minutes |

**Criticité = gravité × vraisemblance** : 1 à 3 faible · 4 à 7 moyenne · 8 à 11 élevée · 12 à 16 critique.

Ces échelles sont propres à ce module. Dans un vrai audit, elles sont validées avec le client **avant** les tests.
