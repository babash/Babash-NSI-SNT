# Site, bibliothèque et fiches du site : le détail

Le « rapport complet » du domaine. **À lire seulement si c'est nécessaire** : un cas que le résumé (`../site.md`) ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis. Les mots de l'enseignant y sont mot pour mot ; une décision plus récente l'emporte sur une plus ancienne.

## Les critiques de l'enseignant

| N° | Date | Ce que l'enseignant a dit | La règle qu'on en a tirée | Concerne |
|---|---|---|---|---|
| C13 | 25/11 | « Les ressources externes ne devraient pas être mises en avant sur le site, sauf exception spécifique (Terminus, SQL case pour les terminales, pas les secondes ; Compute-it et ZType en seconde ; Algorea en première). » | Vitrine, séquences et têtes de page ne mettent en avant que les ressources de l'enseignant. Une ressource externe reste dans la bibliothèque, en second plan, sauf ces exceptions, chacune à son niveau seulement. | Vitrine, séquences, pages de niveau |
| C16 | 30/11 | « Les mots-clés sont toujours aussi peu pratiques (ce qui devrait être mis en avant sont les notions de sujet de bac : arbres, graphes, protocoles de routage, POO…) ; à la place on a une architecture peut-être plus riche mais peu pratique. Garde l'ontologie si tu le souhaites mais rends la recherche plus pratique pour un prof. Tu peux prendre exemple sur d'autres sites de ressources. » | La recherche et les filtres mettent en avant une liste courte de notions, celles des sujets de bac ; l'arbre complet des référentiels reste derrière. | Bibliothèque, recherche |

Précisions et remplacements :
- **C16** : Principe d'une liste courte de notions validé le 1/12 ; liste par niveau validée au clic le 14/12 (« Publier telle quelle » ; pastilles sans ressource : « Les garder, en pointillés »), confirmée le 15/12 ; publiée le 15/12 (T366).

## Les règles proposées par les Critiques

Appliquées par délégation, en attendant l'avis de l'enseignant. Sur les numéros : `socle.md`, « La numérotation des règles ».

- **R22.** Une ressource remplacée est retirée, et sa fiche pointe vers la remplaçante ; chaque renvoi pointe vers une ressource et un numéro qui existent. *(Critiques de première (T150), de terminale (T151), des TD type bac (T148) et des contrôles (T158), 25/11.)*

## Décisions, cas limites et exceptions
- **C13** : « SQL case » désigne CyberCase. Les préférences par niveau : `coordination/gout-de-l-enseignant.md`.
- **C16, recherche par notions** : clics du 1/12 : publier les trois entrées ensemble (pastilles, page par notion, recherche) ; la pastille « Arbres » = arbres et ABR ensemble (ABR reste une pastille) ; notions rares repliées. Prototype sur `archi/t171-recherche-notions`, repris par T325 et T404 (`archi/t325-recherche-notions`) ; premier des todos avancés (8/12 : « après l'avatar, la recherche par notions ») ; la liste des notions par niveau a été validée mot pour mot au clic (14/12, confirmée le 15/12), puis publiée le 15/12 (T366).
- **La liste validée** (clic « Publier telle quelle », 14/12 et 15/12 ; source : `coordination/decisions-2026-12-15.md` du projet ; publiée le 15/12 par le Gardien T366, `main` `048fe28`). Texte des pastilles, dans l'ordre de `donnees/referentiels/notions-cles.json`, qui fait foi et qu'un test fige :
  - **Terminale, « Notions du bac »** : POO ; Dictionnaires ; Piles et files ; Arbres ; ABR ; Graphes ; SQL ; Processus ; Routage ; Chiffrement ; Récursivité ; Diviser pour régner ; Programmation dynamique ; Recherche textuelle. Repliées : Mise au point ; Modularité ; Paradigmes ; Calculabilité ; Systèmes sur puce ; Histoire.
  - **Première, « Notions clés »** : Binaire ; Booléens ; Tableaux ; p-uplets ; Dictionnaires ; Données en table ; Web ; Architecture ; Linux ; Réseau ; Conditions et boucles ; Fonctions ; Tris ; Dichotomie ; Gloutons ; k plus proches voisins. Repliées : Flottants et texte ; Variables ; Chaînes de caractères ; Parcours d'un tableau ; Complexité ; Histoire.
  - **Seconde, « Les thèmes de SNT »** : Internet ; Le Web ; Réseaux sociaux ; Données structurées ; Localisation ; Objets connectés ; Photographie numérique ; Intelligence artificielle ; Programmation.
- **Pastilles sans ressource** (14/12, confirmée le 15/12) : les garder, en pointillés. Au 14/12 : Chiffrement, Programmation dynamique, Recherche textuelle ; la règle vaut pour toute notion sans ressource (délégation du chef d'orchestre, 15/12). Publié le 15/12.
- **Étiquette « Quizz » dans les rubriques** (14/12, confirmée le 15/12) : oui ; publiée le 15/12 avec la recherche par notions.
- **Titres dans la bibliothèque** (15/12) : « Fiche : … », « Cours-quizz : … », « Révision-Quizz : … », « QCM Pronote : … » (`detail/ecriture.md`).
- **Types** (7/12, 8/12) : `quizz` (« Quizz »), `qcm-pronote` (« QCM Pronote »), `escape-game` (« Escape game » : « idem escape game, qui devient une catégorie »). Les 16 fiches `qcm-…` perdent « Évaluation ». Les quizz externes : au jugement du Bibliothécaire, dit dans le rapport.
- **Séquence des arbres** : le QCM Pronote de révision va à l'étape « Réviser », après `td-bac-arbres` et `td-bac-abr` (délégation, 8/12).
- **Filtres** (1/12) : « un appui qui tourne » (neutre, inclure, exclure).
- **Annales** (1/12) : histogramme en barres empilées, 11 régions regroupées.
- **Lien externe mort** : la fiche est retirée de la vitrine, ou retirée tout court sur décision de l'enseignant (1/12).
- **Programme de SNT révisé** : à sa parution, l'intelligence artificielle devient un thème de l'arbre des programmes.
- **Visibilité** : « rien n'est caché » : l'enseignant ne craint pas les fuites de sujets (20/11 et 24/11).

## Décisions remplacées
| Décision remplacée | Remplacée par |
|---|---|
| Les élèves ne voient ni l'espace professeur, ni le guide, ni le corrigé, ni le code source (07/11) | Rien n'est caché pour le moment (12/11) |
| Un seul type pédagogique par ressource | Plusieurs types possibles (07/11) |
| Les anciennes listes `*/ressources.js` | Une fiche par ressource (lues depuis le 17/11) |
| Filtre par case et bouton « sans » | Un appui qui tourne (1/12) |
| La recherche par notions « à construire, pas encore publiée » (1/12) | Publiée le 15/12, avec la liste validée « Publier telle quelle » |

## Le texte d'avant la refonte

Texte gardé tel qu'il était sur `main` le 9/12/2026, pour mémoire et pour la table de correspondance. Là où il contredit le résumé ou les décisions ci-dessus, plus récentes, ce sont eux qui l'emportent.

### Ancien `CLAUDE.md`, « 4. Les règles de contenu »

- **Visibilité.** Pour le moment, **rien n'est caché** : tous les documents sont visibles de l'extérieur et des élèves, corrigés, guides, espaces professeur et code source compris ; l'enseignant ne craint pas les fuites de sujets (20/11 et 24/11) et réglera lui-même la visibilité dans l'admin (décision du 12/11).
- **Programmes.** La structure suit les textes officiels : programmes de SNT et de NSI de 2019. La rubrique Professeur principal garde ses thèmes actuels (décision du 07/11) ; la circulaire n° 2018-108 sert de référence. Les thèmes hors programme sont des sections de la vitrine. Tout autre écart est soumis à l'enseignant.
- **Séquences et mise en avant** (25/11). Les ressources sont groupées en séquences ; en terminale : quiz de cours, fiches, TD, TP et activités, TD type bac, contrôle. **Une ressource externe n'est pas mise en avant** (vitrine, séquences, têtes de page), sauf exceptions par niveau : Terminus et CyberCase en terminale (pas en seconde), Compute-it et ZType en seconde, Algorea en première. Les préférences de l'enseignant par niveau : `coordination/gout-de-l-enseignant.md` du projet.

### Ancien `CLAUDE.md`, « 5. Les règles de conception »

**Toute ressource suit les règles de conception de la philosophie éducative (§ 14)** ; elles sont expliquées, type par type, dans `docs/pedagogie/`. Les règles 19 à 22 s'appliquent aux créations de l'enseignant ; une ressource externe ne se modifie pas, mais sa fiche signale ce qui lui manque.
