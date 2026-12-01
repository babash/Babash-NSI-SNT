# Sources LaTeX

Par Babash - NSI Tani Malandi et Johanne Bakalara (CC BY-SA 4.0).

Compilation : `latexmk -pdf -shell-escape main-conversions.tex` (pdfLaTeX).

## Page en ligne (T125, lot L7)

**La page HTML est désormais la référence** : `../conversions/index.html` (en ligne, auto-corrective, corrigé compris). Le PDF `../conversions.pdf` est fait depuis la page (`charte/imprimer-td.py`, feuille vierge ; une seule feuille). Réponses obtenues par un calcul exact : `../conversions/source/verifier.py`.

## Coûts sans arrondi (T232)

La page et le PDF donnent les coûts exacts, comme la fiche de cours (Giga Ethernet 0,1 ; fibre 0,01) : la colonne « Coût (arrondi à l'entier sup) » du tableau de l'exercice 2 de `chap-conversions.tex` s'appelle maintenant « Coût », et `verifier.py` calcule sans arrondi et compare chaque réponse à celle de la page. Le PDF publié ne vient pas de ces sources LaTeX : il n'y a rien à recompiler.
