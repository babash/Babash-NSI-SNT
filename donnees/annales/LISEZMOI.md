# Annales du baccalauréat de NSI

Inventaire (tâche T104, 20/11/2026) des sujets de l'épreuve écrite de terminale depuis 2021 et de l'épreuve pratique. **On lie, on n'héberge pas.**

- `annales-bac-nsi.json` : les données. Une entrée par sujet (89 sujets de 2021 à 2026, le 01/01/2027), avec session, centre, jour, code officiel, pages, exercices
  (points, pages, énoncé résumé, notions du thésaurus, thèmes du programme), liens vers le sujet et le corrigé avec leur état et leur date de vérification.
  `epreuve_ecrite.index_par_notion` donne, pour une notion, la liste des exercices (`<id du sujet>#<n° de l'exercice>`) : c'est l'entrée pour construire une feuille « comme au bac ».
- `outils/` : `donnees_brutes.py` (la saisie), `construire_annales.py` (produit le JSON), `verifier_liens.py` (teste les liens).
- `MISE-A-JOUR.md` : la procédure de chaque 1er août et 1er janvier.
- L'histogramme de la page des annales (T189, `assets/annales-histogramme.js`) compte les exercices par année, par chapitre et par région à partir de ces fichiers, sans rien écrire en dur. La région d'un sujet est son centre sans la précision entre parenthèses (« Métropole (remplacement) » est en Métropole) ; les sujets zéro forment « Sujets zéro ». `python3 scripts/annales_histogramme.py` donne les mêmes nombres (années, sujets et exercices par année et par région, années sans sujet) ; `node scripts/tests/test_annales_histogramme.js` vérifie que les deux calculs concordent.

Les notions sont celles de `donnees/referentiels/notions.json` ; les thèmes du programme sont `nsi-tle-2019.<thème>`. Ce dossier est lu par la page des annales
(`bibliotheque/annales/`), par `scripts/annales_notions.py` (le classement par chapitre) et par `scripts/annales_histogramme.py` ; il n'est
ni construit ni validé avec la bibliothèque : `scripts/construire_bibliotheque.py` et `scripts/valider_donnees.py` ne le lisent pas.

Points à connaître avant d'imprimer : les pages et les points viennent d'une relecture automatique des PDF (à contrôler sur le PDF) ; la pagination des PDF de l'AEIF
est celle d'une recomposition, pas celle du sujet officiel ; les corrigés de kxs ne sont pas officiels ; seule l'AEIF indique une licence (CC BY-SA 4.0).
