# Arbres binaires : exercices de terminale

Par Babash - NSI Tani Malandi et Johanne Bakalara (CC BY-SA 4.0 ; scripts sous licence MIT).

## Les cinq feuilles (refonte T168, 30/11/2026)

Une feuille = un objectif = une séance de 35 à 45 minutes, finie par tous. Chaque feuille a la même forme : « À retenir » (rappel court et arbre dessiné), « Automatismes » (les gestes de la feuille d'avant, sur un nouveau petit arbre), un exemple résolu avant chaque demande nouvelle, des exercices du guidé à l'autonome, « Je sais… ».

| Feuille | Page en ligne | Objectif |
|---|---|---|
| 1 | `../arbre/index.html` | Lire un arbre : vocabulaire, taille, hauteur, profondeur, du code au dessin et retour, encadrer la hauteur, lire la convention d'un sujet |
| 2 | `../arbre/feuille-2.html` | Un arbre est récursif : dérouler `taille` et `hauteur`, compter les appels, la méthode « mystère » (comme au bac), corriger une récursion sans fin, écrire `nb_feuilles` |
| 3 | `../arbre/feuille-3.html` | Les parcours : préfixe, infixe, suffixe, en largeur, à la main puis en Python (traces, `infixe`, `suffixe`, la file) |
| ABR 1 | `../abr/index.html` | L'arbre binaire de recherche, à la main : la propriété, chercher, insérer, l'ordre d'insertion, le coût |
| ABR 2 | `../abr/feuille-2.html` | L'ABR en Python : dérouler et corriger `rechercher`, compléter `inserer`, compter les appels, écrire `minimum` |

PDF vierges (faits par `charte/imprimer-td.py`, une feuille par séance, chaque feuille sur ses pages) : `../arbre-1.pdf`, `../arbre-2.pdf`, `../arbre-3.pdf`, `../abr-1.pdf`, `../abr-2.pdf` ; réunis : `../arbre.pdf` (feuilles 1 à 3) et `../abr.pdf` (ABR 1 et 2). Corrigés : `../arbre-corrige.pdf` et `../abr-corrige.pdf` (faits par `corrige-pdf.py`).

Conventions (les mêmes que le cours-quiz, les fiches de révision et les TD type bac) : classe `Noeud(valeur, g=None, d=None)`, arbre vide `None`, fonctions `taille(a)`, `hauteur(a)`, `prefixe(a)`… ; **hauteur en arêtes** : un nœud seul 0, l'arbre vide −1 ; un sujet qui compte les nœuds est signalé. Arbres de référence : l'arbre des lettres `A(B(D, E(G, _)), C(_, F))`, l'arbre 7 `7(3(1, 5(4, _)), 9)`, l'ABR 12 `12(5(2, 9), 18(15, _))`, l'arbre I de l'enseignant et son ABR de racine 8.

## Les outils

- `dessiner-arbres.py` : dessine tous les arbres (SVG originaux, une colonne par nœud dans l'ordre infixe, `currentColor`) et les range dans les pages entre `<!--arbre:nom-->` et `<!--/arbre-->` ; pose aussi les écritures acceptées d'une suite de valeurs (`data-parcours` : espaces, virgules, tirets, points-virgules, barres, flèches, « et » avant la dernière, liste ; `data-niveaux` : un parcours en largeur écrit niveau par niveau), d'une réponse avec son unité (`data-unite` : « 6 nœuds »), avec le mot de la consigne (`data-mot` : « hauteur 3 », « h = 3 ») et d'autres écritures justes (`data-plus`). Le moteur lit « 1 3 13 » comme un nombre (il retire les espaces) : le script refuse une suite que d'autres valeurs du même arbre écriraient pareil sans espaces.
- `verifier.py` : recalcule par exécution 58 réponses et les compare aux pages.
- `corrige-pdf.py` : le PDF corrigé (la feuille, les réponses dans les cases, la correction sous chaque question).

Après une modification : `dessiner-arbres.py`, `charte/verifier-td.py` (chaque page), `verifier.py`, `charte/numeroter-feuilles.py` (dossiers `arbre` et `abr`), puis les PDF.

## Les sources d'origine (LaTeX)

`chap-arbre.tex` et `chap-abr.tex` (et `main-*.tex`, `environnements/`, les figures TikZ) sont les exercices de l'enseignant, gardés comme source. La refonte garde leurs objectifs et leurs exercices : l'arbre `I` (dessiner, `I.droit.gauche.valeur`, atteindre B, l'écrire en une instruction), le parcours infixe puis « que changer pour le suffixe », la fonction mystère (la hauteur) puis la somme et le compte écrits sur son modèle, l'ABR de racine 8 (sa clé 1 devient 2 : le moteur lit « 1 3 … 13 » comme un seul nombre, si bien qu'un ordre faux, « 13 … 1 3 », serait accepté ; à rendre quand le moteur ne retirera plus les espaces d'une suite de nombres), « appliquez le parcours infixe : que remarquez-vous ? », la recherche récursive à compléter, et la somme à compléter puis le compte des feuilles à écrire sur le modèle de `taille`. Elle retire les listes imbriquées (une seule représentation, la classe du cours) et l'insertion itérative `insertionABRnr` (remplacée par l'insertion récursive).
