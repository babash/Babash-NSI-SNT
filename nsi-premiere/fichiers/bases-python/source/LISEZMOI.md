# TD de boucles et de conditions (NSI 1re) : sources et vérifications

**La page HTML de chaque TD est désormais la référence** (style « Signal pirate », T125) : elle se corrige
toute seule à l'écran et, imprimée, elle est la feuille papier. Le PDF est fait depuis elle par
`charte/imprimer-td.py` (feuille vierge) ; un TD en plusieurs feuilles a un seul PDF, les feuilles à la suite.

| TD | Feuilles (adresses) | PDF |
|---|---|---|
| Boucle fermée : `for` | `td-for.html`, `td-for-2.html`, `td-for-3.html` | `td-for.pdf` |
| Boucle ouverte : `while` | `td-while.html`, `td-while-2.html`, `td-while-3.html` | `td-while.pdf` |
| Instructions conditionnelles | `td-conditions.html`, `td-conditions-2.html`, `td-conditions-3.html` | `td-conditions.pdf` |
| Récapitulatif : conditions et boucles | `td-recapitulatif.html`, `td-recapitulatif-2.html`, `td-recapitulatif-3.html` | `td-recapitulatif.pdf` |

Les anciennes pages statiques (police embarquée) sont remplacées à la même adresse ; elles restent
dans l'historique Git.

## Le robot

Le robot est celui des fiches d'origine (décision de l'enseignant·e) : mêmes fonctions, mêmes grilles.

- `robot.py` : le robot et ses grilles (`for` : 8 x 6, départ A6, TD for, while et récapitulatif ; `si` : 6 x 5, départ A3, TD conditions ; `libre` : sans obstacle).
- `grilles.py` : dessine les grilles en SVG (trait `currentColor` : thème clair, obscur et papier en noir et blanc).
- Chaque page porte, dans un `script.td-preambule` (T123b), le robot sur une grille sans obstacle (8 x 6, départ A6) :
  la page et `charte/verifier-td.py` exécutent donc aussi les programmes qui appellent `nord()`, `est()`…,
  et les questions qui lisent une saisie portent leurs réponses dans `data-entrees`.
- `verifier.py` : les contrôles de `charte/verifier-td.py`, plus chaque case d'arrivée (`data-verifier="robot"`)
  et chaque affichage (`data-verifier="robot-sortie"`), vérifiés par exécution réelle sur la grille de la page.
- `td-for-calculs.py`, `td-while-calculs.py`… (avec `calculs.py`) : les autres réponses calculées
  (choix justifiés, nombres de tours, fonctions, tests du moteur lancés sur les corrections).
- `verifier.py` donne aussi à `input()` des réponses toutes prêtes (5, oui, non…), pour les programmes qui demandent une saisie.

```
python3 -I nsi-premiere/fichiers/bases-python/source/verifier.py --grille for nsi-premiere/fichiers/bases-python/td-for.html nsi-premiere/fichiers/bases-python/td-for-2.html nsi-premiere/fichiers/bases-python/td-for-3.html
python3 -I nsi-premiere/fichiers/bases-python/source/td-for-calculs.py
```

Dans une question « code » du robot, les tests (`script.td-tests`) redéfinissent le robot et sa grille
avant d'appeler la fonction de l'élève : la question s'exécute donc aussi dans la page, avec Python.

## Passe finale (T125c, 22/11)

- Numéros qui continuent d'une feuille à l'autre (`charte/numeroter-feuilles.py`) ; `data-feuille` sur les feuilles 2 et 3.
- « Où se trouve le robot ? » : comme dans l'exercice d'origine, la consigne demande d'**expliquer pas à pas** (déplacements, tests). À l'écran, la case d'arrivée est corrigée ; sur papier, la question d'origine est reprise (`data-support="papier"`) : le code et la grille dans un tableau, avec une case d'écriture sous le code pour l'explication et la case d'arrivée. Le tableau évite que la question soit coupée d'une page à l'autre.
- Récapitulatif, feuille 2 : le tableau de suivi de l'original (Programme A : tour, `x < 20`, `x`, `n` ; Programme B : tour, `i`, `s`, affichage) est imprimé à remplir ; à l'écran, les questions restent corrigées une à une.
- Moins de papier : questions « trouve l'erreur » et robot avec le code à gauche (`data-cote`), lignes des sorties ramenées à celles de l'original (4), tableau « for ou while » en attributs (`data-case-largeur`).

## En-têtes et nombre de questions (T234)

`entetes_td.py` compare l'en-tête de chaque page de TD en ligne (« 9 questions et 3 bonus ★ ») aux nombres de la jauge du moteur (« Avancement : 0 sur N · bonus 0 sur M »), dans Chromium : `python3 nsi-premiere/fichiers/bases-python/source/entetes_td.py [dossier ou page …]` depuis la racine (tout le dépôt sans argument). Les questions de code de la feuille 3 sont obligatoires (`data-code="obligatoire"`, décision du 21/11) : les en-têtes de `td-for-3`, `td-while-3`, `td-conditions-3` et `td-recapitulatif-3` les comptent maintenant parmi les questions. La traduction de la question 4 de `td-for` est rédigée et non corrigée en ligne : « 9 questions (8 corrigées en ligne) » à l'écran, « 9 questions » sur la feuille. L'en-tête des feuilles 2 et 3 n'est pas imprimé dans le PDF (bande de titre fine) : les PDF ne changent pas.
