# Fiches de révision : le détail

Le « rapport complet » du domaine. **À lire seulement si c'est nécessaire** : un cas que le résumé (`../fiches.md`) ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis. Les mots de l'enseignant y sont mot pour mot ; une décision plus récente l'emporte sur une plus ancienne.

## Les critiques de l'enseignant

| N° | Date | Ce que l'enseignant a dit | La règle qu'on en a tirée | Concerne |
|---|---|---|---|---|
| C18 | 01/12 | « Les fiches de révision sont essentiellement utilisées comme indispensable du cours en format papier : il faut donc éviter liens et déroulants. » | Une fiche de révision se lit entièrement sur papier : aucun lien dans le corps, rien à déplier ; les réponses de « Je m'entraîne » sont en bas, à l'envers, à l'écran comme sur papier. | Fiches de révision |
| C19 | 01/12 | « Pour les fiches, toujours, la section erreurs fréquentes est souvent très faible et inutile (sauf rare exception : erreur Python, IndexError par exemple). Le mieux est de mieux expliquer et détailler le centre du propos. Par exemple les parcours, ou les modifications pour les structures de données, etc. » Précisé à 05:17 : « Non, les erreurs vraiment très fréquentes de Python uniquement ; sur les arbres il n'y en a pas, par exemple. Pour les parcours la méthode des contours est intéressante à rajouter. » | Une fiche de révision n'a pas de section « Erreurs fréquentes ». Seule exception : une erreur de Python vraiment très fréquente pour la notion (IndexError sur les tableaux) ; sur les arbres, aucune. La place sert à détailler le cœur de la notion (parcours déroulés, méthode des contours pour préfixe, infixe et suffixe ; modifications d'une structure montrées avant / après). | Fiches de révision |

## Les règles proposées par les Critiques

Appliquées par délégation, en attendant l'avis de l'enseignant. Sur les numéros : `socle.md`, « La numérotation des règles ».

- **N2.** « une fiche de terminale dit les formes des sujets » Règle : Une fiche de terminale dit une fois les formes d'écriture des sujets de bac (méthodes, interface). *(Critique des fiches (T173), 30/11 ; mots du journal.)*
- **N5.** « une trace écrit de vrais appels » Règle : Une trace d'exécution écrit de vrais appels, obtenus par exécution (constat : de faux appels `taille(5)`). *(Critique des fiches (T173), 30/11 ; mots du journal.)*

## Décisions, cas limites et exceptions
- **C19 précisé** (1/12, 05:17) : « Non, les erreurs vraiment très fréquentes de Python uniquement ; sur les arbres il n'y en a pas, par exemple. Pour les parcours la méthode des contours est intéressante à rajouter. » Puis (05:19), sur `RecursionError` dans la fiche de la récursivité : « On peut la laisser si on a la place : cela permet de parler de la nécessité d'atteindre la condition d'arrêt. »
- **Relevé des erreurs à soumettre pour les 19 autres fiches** : liste, tris (`IndexError`) ; chaînes (`TypeError`, item assignment) ; dictionnaires (`KeyError`) ; piles et files (`pop from empty list`) ; variables (`TypeError`, concaténation) ; fonctions (`NameError`) ; fiche de SNT (`IndentationError`, `SyntaxError`). Aucune n'est décidée.
- **Taille** (clic du 1/12) : on garde 9,5 pt ; le code à 8,25 pt.
- **Réponses à l'envers** (clic du 1/12) : en bas, à l'envers, à l'écran comme sur papier.
- **Parcours en largeur** : dans la fiche des arbres, par son algorithme en 4 lignes (délégation, 30/11).
- **Nom unique** : « méthode des contours » (le TD F3 disait « Le tour de l'arbre »).
- **Chantier ouvert** : les 19 autres fiches ne sont pas pleines (colonne droite de 46 à 93 %) : C14 et C19, par lots.
- **Déroulant** : « ni lien ni déroulant » vaut pour les fiches de révision ; un déroulant est admis dans une page en ligne (`detail/td.md`).

## Décisions remplacées
| Décision remplacée | Remplacée par |
|---|---|
| Section « Erreurs fréquentes » dans chaque fiche | C19 (1/12) |
| Titres « Fiche : … » dans la bibliothèque (18/11) | Préfixe retiré (19/11) ; à revoir avec la règle des titres du 8/12 : question au rapport de la refonte |
| Le préfixe « Fiche : » retiré (19/11) ; « Fiche de révision : … » (clic du 15/12, 10 h) | « Fiche : … » : le préfixe court revient (enseignant, tranché le 15/12 à 11 h 20 ; `coordination/decisions-2026-12-15.md` du projet) |

## Le texte d'avant la refonte

Texte gardé tel qu'il était sur `main` le 9/12/2026, pour mémoire et pour la table de correspondance. Là où il contredit le résumé ou les décisions ci-dessus, plus récentes, ce sont eux qui l'emportent.

### Ancien `CLAUDE.md`, « 5. Les règles de conception »

- **Fiches de révision** (30/11) : une page A4 pleine, pour laquelle le texte reste à 9,5 pt et le code à 8,25 pt (enseignant, 1/12 : exception décidée à « 10 pt au moins ») ; un seul libellé de crédit, « Fiches de révision NSI (dépôt fiches-nsi) » (enseignant, 1/12) ; une fiche de terminale dit une fois les formes d'écriture des sujets de bac (méthodes, interface).
  - **Faites pour le papier** (enseignant, 1/12 : « essentiellement utilisées comme indispensable du cours en format papier : il faut donc éviter liens et déroulants ») : aucun lien dans le corps, rien à déplier ; les réponses de « Je m'entraîne » sont en bas, à l'envers, à l'écran comme sur papier.
  - **Pas de section « Erreurs fréquentes »** (enseignant, 1/12) : seulement une erreur de Python vraiment très fréquente pour la notion (`IndexError` sur les tableaux ; sur les arbres, aucune ; `RecursionError` admise dans la fiche de la récursivité si la place le permet). La place sert à détailler le cœur : les parcours, la méthode des contours, les modifications d'une structure.
