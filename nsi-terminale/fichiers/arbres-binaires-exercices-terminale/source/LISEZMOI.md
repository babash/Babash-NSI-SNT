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
- `verifier.py` : recalcule par exécution 98 réponses et les compare aux pages.
- `mesurer-densite.py` (T249, critique C20 « des trous partout ») : imprime une feuille comme `charte/imprimer-td.py`, la place pour répondre grisée, et mesure sur chaque page la part de blanc à l'intérieur de la zone imprimable et les « trous » (rectangles vides d'au moins 20 × 10 mm), avec une image où le vide est teinté (`--png dossier`). Feuille 1 (pilote T249) : 22 trous, 278 cm² avant ; voir le rapport de T249 pour après.
- `chercher-mots-vides.py` (T249) : cherche dans toutes les pages de TD du site les questions dont la consigne dit quel mot écrire quand il n'y a rien (« rien », « aucun », « None »…) et dont la correction refuse ce mot ou ses majuscules.
- `messages-erreur.py` : exécute (Python 3.13) les programmes des questions « Trouve l'erreur » et compare chaque message d'erreur à celui de la page, mot pour mot.

Après une modification : `dessiner-arbres.py`, `charte/verifier-td.py` (chaque page), `verifier.py`, `messages-erreur.py`, `charte/numeroter-feuilles.py` (dossiers `arbre` et `abr`), puis les PDF.

## Les sources d'origine (LaTeX)

`chap-arbre.tex` et `chap-abr.tex` (et `main-*.tex`, `environnements/`, les figures TikZ) sont les exercices de l'enseignant, gardés comme source. La refonte garde leurs objectifs et leurs exercices : l'arbre `I` (dessiner, `I.droit.gauche.valeur`, atteindre B, l'écrire en une instruction), le parcours infixe puis « que changer pour le suffixe », la fonction mystère (la hauteur) puis la somme et le compte écrits sur son modèle, l'ABR de racine 8, avec ses clés d'origine (le mode liste du moteur refuse « 1 3 … 13 » écrit collé), « appliquez le parcours infixe : que remarquez-vous ? », la recherche récursive à compléter, et la somme à compléter puis le compte des feuilles à écrire sur le modèle de `taille`. Elle retire les listes imbriquées (une seule représentation, la classe du cours) et l'insertion itérative `insertionABRnr` (remplacée par l'insertion récursive).
