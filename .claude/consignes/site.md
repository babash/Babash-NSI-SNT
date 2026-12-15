# Site, bibliothèque et fiches du site : le résumé

Pour qui écrit une fiche de ressource, règle la vitrine ou les séquences, ou fait évoluer la bibliothèque et ses données. À lire avec `ecriture.md`. Détail : `detail/site.md`. Références : `coordination/cahier-des-charges.md` du projet, `docs/ORGANISATION.md`, `docs/BIBLIOTHEQUE.md`.

## Ce que l'enseignant cherche
Un site pratique pour un·e prof qui cherche une ressource : ses propres créations en avant, groupées en séquences, retrouvées par les notions des sujets de bac. Et des fiches qui ne disent que le vrai.

## Les fiches
1. **Une fiche ne dit que ce qui est vrai aujourd'hui** : chaque phrase se compare à la ressource publiée ; aucun « chaque », « tous », « toujours » non vérifié. Un fait faux dans une fiche renvoie la branche. (1/12)
2. **Une ressource republiée entraîne dans la foulée la mise à jour de sa fiche** par le Bibliothécaire. (1/12)
3. **Une ressource remplacée est retirée**, et sa fiche pointe vers la remplaçante ; chaque renvoi pointe vers une ressource qui existe. (R22)
4. **Toute collecte de données d'élèves est dite** dans le champ `donnees_eleves`, par une phrase exacte. (voir `CLAUDE.md`)
5. Le lien principal va droit à la ressource ; une ressource qui a un dépôt le donne en document « Code source ». (10/11)
6. Les descriptions sont écrites du point de vue de l'enseignant·e qui cherche : ce que font les élèves, la durée, ce qu'il faut pour lancer.

## Le classement
7. **La structure suit les programmes officiels** de SNT et de NSI de 2019 ; la rubrique Professeur principal garde ses thèmes. Tout autre écart est soumis à l'enseignant. (07/11)
8. **Les types ne sont pas exclusifs.** Trois types récents : « Quizz », « QCM Pronote », « Escape game ». Un QCM Pronote porte « QCM Pronote » seul ; un cours-quizz d'introduction, « Cours » et « Quizz » ; un quizz de révision, « Quizz ». L'étiquette « Quizz » est affichée dans les rubriques. (7/12, 8/12, 15/12)
9. **Les libellés sont ceux des référentiels** ; un synonyme va dans les mots-clés de recherche, jamais dans un titre ou un classement. (C2)
10. **Le titre commence par le type** (« TD : … », « Fiche : … », « Cours-quizz : … ») ; la recherche retrouve toujours l'ancien titre. (8/12, 15/12 ; voir `ecriture.md`)

## La vitrine et les séquences
11. **Les ressources sont groupées en séquences** ; en terminale : cours-quizz, fiches, TD, TP et activités, TD type bac, « Réviser », contrôle. Le cours-quizz vient en tête. (25/11)
12. **Une ressource externe n'est pas mise en avant** (vitrine, séquences, têtes de page). Exceptions, chacune à son niveau seulement : Terminus et CyberCase en terminale, Compute-it et ZType en seconde, Algorea en première. (C13 ; contrôle : `scripts/tests/test_bibliotheque.py`)
13. Une ressource externe ne se modifie pas ; sa fiche est créditée à son site d'origine et signale ce qui lui manque.

## La recherche
14. **Une liste courte de « notions du bac » par niveau passe devant le thésaurus** (pastilles, page par notion, recherche) ; « Arbres » réunit arbres et ABR ; les notions rares sont repliées ; une pastille sans ressource reste, en pointillés. Publiée le 15/12, avec la liste validée « telle quelle » : `donnees/referentiels/notions-cles.json`. (C16, 1/12, 15/12)
15. Les filtres ont trois états : rien, inclure, exclure. (1/12)

## La visibilité
16. **Pour le moment, rien n'est caché** : corrigés, guides, espaces professeur et code source sont visibles de tous ; l'enseignant réglera lui-même la visibilité dans l'admin. (12/11, 20/11, 24/11)

## Ce qui est structurel
17. Le format des données, les référentiels, les adresses, les rubriques ou thèmes, une nouvelle partie du site : validés par l'enseignant, ou choisis par délégation et inscrits au registre des décisions. (voir `CLAUDE.md`)

## Quand lire le détail
Pour un classement douteux, une exception de mise en avant, la place d'une ressource dans une séquence, ou pour relire comme Gardien : `detail/site.md`, puis `coordination/decisions.md` du projet.
