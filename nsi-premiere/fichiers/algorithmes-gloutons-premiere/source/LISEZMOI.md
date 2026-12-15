# Sources LaTeX

Par Babash - NSI Tani Malandi et Johanne Bakalara (CC BY-SA 4.0).

Compilation : `latexmk -pdf -shell-escape main-e-sac-a-dos.tex main-e-gloutonneries.tex main-e-tuple-et-voyageur-de-commerce.tex` (pdfLaTeX).

## Pages en ligne (T125)

Les pages HTML sont désormais la référence ; elles se corrigent en ligne et s'impriment en PDF (fait par `charte/imprimer-td.py`, à la même adresse que l'ancien PDF) :
- `main-e-gloutonneries.tex` : `../casse-du-siecle/index.html` (PDF `../casse-du-siecle.pdf`), corrigé calculé par `corrige-casse-du-siecle.py`.
- `main-e-sac-a-dos.tex` : deux feuilles, `../golden-sac/index.html` et `../golden-sac/feuille-2.html` ; le PDF `../golden-sac.pdf` réunit les deux feuilles (4 pages en tout). Corrigé calculé par `corrige-golden-sac.py`.
- `main-e-tuple-et-voyageur-de-commerce.tex` : deux feuilles, `../odyssee-du-livreur/index.html` (les tuples) et `../odyssee-du-livreur/feuille-2.html` (le défi du drone) ; le PDF `../odyssee-du-livreur.pdf` réunit les deux feuilles. Corrigé calculé par `corrige-odyssee-du-livreur.py`. Correction : dans l'analyse de la tournée, Mzouazia est remplacée par Choungui (avec Mzouazia, le glouton était déjà le meilleur trajet et le « défi » n'avait pas de réponse).

Corrections T125b (21/11) : la question 12 de la feuille 1 n'accepte plus `20 in data == True` (comparaison enchaînée, `20 in data and data == True`, qui vaut `False` : vérifié dans `corrige-odyssee-du-livreur.py`) ; un retour explique le piège. Les choix uniques ne trahissent plus la bonne réponse par leur longueur (`qcu_forme.py`). Moins de papier : sur la feuille 2, les questions 5 à 7, puis 9 et 10, s'impriment en tableau comme dans l'original ; l'Odyssée tient en 5 pages (6 avant, 4 pour l'original).

## Golden Sac, corrections T367 (15/12)

Scripts de `golden-sac/` (chaque valeur affichée sur les feuilles est calculée, Python 3.13) :
- `exemple-panier.py` : l'exemple résolu de la feuille 1 (sa console) et la phrase de « À retenir » sur `KeyError` (lire une clé absente donne `KeyError` ; `dico[cle] = valeur` avec une clé absente ajoute la paire).
- `exemple-while.py` : l'exemple résolu de la feuille 2, avant la question 20 (les mangues de 2 kg dans un panier de 5 kg : `poids` vaut 4).
- `bonus-sac-15kg.py` (remplace `bonus-sac-20kg.py`) : questions 21 et 22, le script lancé avec un sac de 15 kg prend la Statue d'or (200 k€) alors qu'il existe 240 k€ (Tableau + Vase + Diadème, 8 kg), trouvé par force brute ; les retours de la question 22 (350, 240, 200) ; et, pour chaque taille de sac de 5 à 30 kg, le glouton contre le meilleur butin : 15 kg est la seule taille où le glouton prend moins.
- `temps-tronc.py` : le temps du tronc de chaque feuille au barème des TD des arbres, × 1,5, comparé à la durée annoncée (feuille 1 : 25,75 min, soit 38,6 min réelles pour 40 ; feuille 2 : 15 min, soit 22,5 pour 30).
