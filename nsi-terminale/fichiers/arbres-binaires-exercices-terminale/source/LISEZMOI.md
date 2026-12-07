# Arbres binaires : exercices de terminale

Par Babash - NSI Tani Malandi et Johanne Bakalara (CC BY-SA 4.0 ; scripts sous licence MIT).

## Les cinq feuilles (refonte T168, 30/11/2026)

Une feuille = un objectif = une séance : un tronc d'environ 30 minutes (45 au plus pour un·e élève fragile), fini par tous, puis des exercices « pour aller plus loin ». Chaque feuille a la même forme : « À retenir » (rappel court et arbre dessiné), « Automatismes » (sur un nouveau petit arbre, les gestes de la feuille d'avant ; pour la première feuille d'une suite, ceux du cours-quiz), un exemple résolu avant chaque demande nouvelle, des exercices du guidé à l'autonome, « Je sais… ».

| Feuille | Page en ligne | Objectif |
|---|---|---|
| 1 | `../arbre/index.html` | Lire un arbre : vocabulaire, taille, hauteur, profondeur, du code au dessin et retour, encadrer la hauteur, lire la convention d'un sujet |
| 2 | `../arbre/feuille-2.html` | Un arbre est récursif : dérouler `taille` et `hauteur`, compter les appels, la méthode « mystère » (comme au bac), corriger une récursion sans fin, écrire `nb_feuilles` |
| 3 | `../arbre/feuille-3.html` | Les parcours : préfixe, infixe, suffixe, en largeur, à la main puis en Python (traces, `infixe`, `suffixe`, la file) |
| ABR 1 | `../abr/index.html` | L'arbre binaire de recherche, à la main : la propriété, chercher, insérer, l'ordre d'insertion, le coût |
| ABR 2 | `../abr/feuille-2.html` | L'ABR en Python : dérouler et corriger `rechercher`, compléter `inserer`, compter les appels, écrire `minimum` |

PDF vierges (faits par `charte/imprimer-td.py`, une feuille par séance, chaque feuille sur ses pages) : `../arbre-1.pdf`, `../arbre-2.pdf`, `../arbre-3.pdf`, `../abr-1.pdf`, `../abr-2.pdf` ; réunis : `../arbre.pdf` (feuilles 1 à 3) et `../abr.pdf` (ABR 1 et 2). Corrigés : `../arbre-corrige.pdf` et `../abr-corrige.pdf` (faits par `charte/imprimer-td.py --corrige`). Chaque feuille fait 4 pages A4 pleines (`data-pages-cible="4"`) : un tronc d'environ 30 minutes, puis une partie « Pour aller plus loin » (`section.td-aller-plus-loin`), hors de la validation de la feuille.

Conventions (les mêmes que le cours-quiz, les fiches de révision et les TD type bac) : classe `Noeud(valeur, g=None, d=None)`, arbre vide `None`, fonctions `taille(a)`, `hauteur(a)`, `prefixe(a)`… ; **hauteur en arêtes** : un nœud seul 0, l'arbre vide −1 ; un sujet qui compte les nœuds est signalé. Arbres de référence : l'arbre des lettres `A(B(D, E(G, _)), C(_, F))`, l'arbre 7 `7(3(1, 5(4, _)), 9)`, l'ABR 12 `12(5(2, 9), 18(15, _))`, l'arbre I de l'enseignant et son ABR de racine 8.

## Les outils

- `dessiner-arbres.py` : dessine tous les arbres (SVG originaux, une colonne par nœud dans l'ordre infixe, `currentColor`) et les range dans les pages entre `<!--arbre:nom-->` et `<!--/arbre-->`. Les écritures acceptées sont celles du moteur (T177) : `data-comparer="liste"` pour une suite de valeurs, `data-avant` pour le mot de la consigne, `data-unite` pour l'unité.
- `verifier.py` : recalcule par exécution 249 réponses (dont chaque écriture acceptée des nœuds à écrire en Python, exécutée) et les compare aux pages.
- `chercher-mots-vides.py` (T249) : cherche dans toutes les pages de TD du site les questions dont la consigne dit quel mot écrire quand il n'y a rien (« rien », « aucun », « None »…) et dont la correction refuse ce mot ou ses majuscules.
- `messages-erreur.py` : exécute (Python 3.13) les programmes des questions « Trouve l'erreur » et compare chaque message d'erreur à celui de la page, mot pour mot.

Après une modification : `dessiner-arbres.py`, `charte/verifier-td.py` (chaque page), `verifier.py`, `messages-erreur.py`, `charte/numeroter-feuilles.py` (dossiers `arbre` et `abr`), puis les PDF.

## Les sources d'origine (LaTeX)

`chap-arbre.tex` et `chap-abr.tex` (et `main-*.tex`, `environnements/`, les figures TikZ) sont les exercices de l'enseignant, gardés comme source. La refonte garde leurs objectifs et leurs exercices : l'arbre `I` (dessiner, `I.droit.gauche.valeur`, atteindre B, l'écrire en une instruction), le parcours infixe puis « que changer pour le suffixe », la fonction mystère (la hauteur) puis la somme et le compte écrits sur son modèle, l'ABR de racine 8, avec ses clés d'origine (le mode liste du moteur refuse « 1 3 … 13 » écrit collé), « appliquez le parcours infixe : que remarquez-vous ? », la recherche récursive à compléter, et la somme à compléter puis le compte des feuilles à écrire sur le modèle de `taille`. Elle retire les listes imbriquées (une seule représentation, la classe du cours) et l'insertion itérative `insertionABRnr` (remplacée par l'insertion récursive).

## Les feuilles ABR, refaites pour le papier (T257, 2/12/2026)

Critiques C20 (« des trous partout ») et C21 (« ils doivent aller chercher à quoi correspond l'arbre I ») : chaque question a à côté d'elle l'arbre ou la fonction qu'elle lit (l'ABR 12, l'arbre des automatismes, l'arbre qui n'est pas un ABR sont redessinés en petit là où on les lit ; `appartient`, `inserer` et `infixe` sont rappelées en une phrase), et aucune ne renvoie plus à une partie, une question ou une autre feuille. Les deux feuilles gardent 4 pages chacune.

- `dessiner-arbres.py` : les dessins T257 sont dans un bloc à part (`FIGURES.update`, avant `ranger`), avec deux aides : `rangee` (plusieurs arbres dans un seul SVG, car une figure à plusieurs SVG s'empile dans une colonne) et `note_racine` (« — racine » à côté de la racine de l'ABR des prénoms).
- `verifier.py` : un bloc T257 (avant `premiere`) recalcule les réponses des questions ajoutées ou changées, et vérifie que les ordres d'insertion acceptés par les deux questions « propose un ordre » sont exactement les bons : 79 ordres qui redonnent l'ABR complet de 40, 20, 60, 10, 30, 50, 70 (l'ordre donné est refusé, avec un retour), et les 64 ordres qui donnent un ABR de hauteur 6.

## Les feuilles ABR, suites de la Critique T260 (T264, 7/12/2026)

- Aucune consigne ne donne la réponse d'une autre : les questions 8 et 9 d'ABR 1 demandent « la clé mal placée, ou « aucune » » ; la 10 « justifie ta réponse » ; la 19 porte sur d'autres clés (2, 4, 5, 9, 11, 16, 17, 20, 23) que celles de la 13 ; la question d'ABR 2 sur l'arbre qui n'est pas un ABR demande ce que fait la recherche au nœud 9 (plus « pourquoi elle ne trouve pas 10 »).
- À l'écran, un arbre à dessiner se rend par son **parcours préfixe** (questions 13, 32 et 41 d'ABR 1) : ni l'ordre d'insertion donné, ni le parcours en largeur, qui lui est égal pour les arbres des questions 32 et 41, ne se recopient de l'énoncé.
- « Justifie / Explique en une phrase » : deux lignes de 120 mm ou plus, ou trois en colonne étroite ; la première phrase de la correction tient dans cette place.
- `dessiner-arbres.py` refuse, pour les pages `abr/`, un dessin au pas vertical sous 40 ; les dessins qui ne servaient plus (f4-qa, f4-qb, f4-qc, f4-filiforme, f5-pas-abr, f5-r3-s, f5-r3-7) sont retirés ; les arbres corrigés des questions 32 et 41 (f4-complet, f4-bac) sont à la taille de leur cadre.
- `verifier.py` : un bloc T264 recalcule les préfixes, la hauteur de la 19 (et l'ordre de hauteur 3 de sa correction), l'infixe de la consigne 46 et les chemins cités par les corrections des questions 30, 62 et 69.
