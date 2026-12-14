# Relire, contrôler, publier, vérifier : le résumé

Pour le ou la Critique, le Gardien, et tout agent qui prépare une branche à publier. Détail : `detail/publication.md`. Outils : `docs/GARDIEN.md`, `docs/VERIFICATION.md`.

## Ce que l'enseignant cherche
Mettre en ligne dès que c'est sûr, sans jamais afficher un fait faux ; un contrôle proportionné à l'enjeu, pour que le temps aille aux ressources ; et qu'aucune de ses critiques ne puisse être refaite.

## Le chemin d'une branche
1. **Toute ressource pédagogique passe par le ou la Critique avant le Gardien** : TD, TP, cours, contrôle, quizz, fiche de révision, exercices d'une application ; sauf accord du chef d'orchestre, inscrit au journal. (C11)
2. **Le ou la Critique juge et ne modifie rien.** Verdicts : « à refaire », « à corriger », « bonne à publier ». Il ou elle lit le portrait du goût et sépare l'erreur, la règle et le goût. (C11, C12)
3. **Seul un Gardien publie sur `main`**, par fusion, sans jamais forcer. Verdicts : « conforme, publié », « publié avec suites », « à corriger », « à soumettre ».
4. **On publie dès que c'est sûr** : un point d'écriture mineur ne bloque pas, il part dans une branche de suite. (10/11)
5. **Un fait faux à l'écran n'est jamais une suite** : phrase qui annonce ce que la page ou la base ne fait pas, chiffre faux, réponse fausse renvoient la branche, même après un « bonne à publier ». (1/12)
6. **Un changement structurel attend l'accord de l'enseignant**, ou un choix par délégation inscrit au registre des décisions. Jamais pour une base.

## Le contrôle proportionné
7. **Trois circuits** : léger (notices, crédits, documentation : un Gardien relit le diff, sans rejeu complet ni navigateur) ; normal (une ressource : Critique, puis Gardien) ; lourd (le moteur, les données d'élèves, les bases). (1/12)
8. **Deux tours au plus** : au troisième, ce qui n'est ni un fait faux ni un cas exclu des suites part en suite. (1/12)
9. **Aucun circuit ne lève un contrôle de sécurité** : données sensibles, caractères, secrets, bases, publication sur `main`. (contrôles : `.github/gardien/sensibles.py`, `caracteres.py`)

## Regarder
10. **Chaque page touchée est rendue en image et regardée** (sauf circuit léger) : à 320, 768 et 1440 px, en clair et en obscur, et en PDF A4 pour ce qui s'imprime. (C9 ; outils : `.github/gardien/controler.py`, `charte/imprimer-td.py`, `charte/mesurer-blancs.py`)
11. **Les faits** : tout ce qu'une page, une fiche ou un LISEZMOI affirme est comparé à ce que fait vraiment la page ou la base.
12. Une ressource : on la fait en entier comme un·e élève, puis on la corrige comme un·e correcteur·rice ; on donne de mauvaises réponses, puis les bonnes.

## Publier à plusieurs
13. **Plusieurs Gardiens publient en même temps** : chacun refait le fetch complet avant chaque fusion et chaque poussée, et fusionne sur un `main` à jour. Un Gardien qui reprend une branche refusée ne relit que les corrections, et rejoue les outils du précédent.
14. **La fiche du site suit la ressource** : une republication entraîne la mise à jour de la fiche. (1/12)
15. **Le README et `docs/` sont mis à jour à chaque publication.**

## Après la publication
16. **`babash.github.io` est inaccessible depuis les sessions** : on vérifie en ligne par le workflow `.github/workflows/verifier.yml`, lu avec `gh api repos/babash/Babash-NSI-SNT/actions/runs`. « Vérifier le site » rouge pour une cause étrangère à la branche ne bloque pas, si elle n'ajoute aucun lien mort.
17. **Le journal, les rapports et les listes vont dans le projet au fil de l'eau** : le dossier de travail d'une session est effacé sans prévenir. (7/12)
18. Le Gardien prépare la liste des branches fusionnées ; l'enseignant les supprime.

## Les SQL
19. Un Gardien relit chaque SQL avant qu'il soit montré, et contrôle après le collage. (voir `bases.md`)

## Quand lire le détail
Pour ce que « publié avec suites » exclut, une fusion partielle, un circuit à choisir, un contrôle rouge étranger à la branche, ou la relecture d'un SQL : `detail/publication.md`, puis la fiche du rôle.
