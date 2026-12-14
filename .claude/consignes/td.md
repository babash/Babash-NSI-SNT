# TD et TP : le résumé

Pour une feuille de TD, un TP ou un TD type bac. À lire avec `exigence-de-qualite.md` et `ecriture.md`. Détail : `detail/td.md`. Mode d'emploi du moteur : `charte/gabarit-td/LISEZMOI.md`.

## Ce que l'enseignant cherche
Un **cours-TD** : une feuille qui porte son cours, que toute la classe finit, « tassée » sur papier et autocorrective en ligne.

## Les deux supports
1. **Toujours un PDF imprimable et une page en ligne** autocorrective, sans compte ni envoi de données. « Imprimer la feuille » imprime la feuille vierge ; le PDF publié est celui-là ; aucune réponse ne reste dans un PDF. (règle 19, R14 ; contrôles : `charte/verifier-td.py`, `.github/gardien/td_papier.py`)
2. Exception : le TP « arbre phylogénétique » se fait sur machine seule. Un déroulant est admis en ligne pour ce qui n'est pas nécessaire pour répondre. (1/12)
3. La page ne dépend d'aucun service extérieur, et ne montre jamais la mécanique de sa correction. (R4, R1)

## Le plan d'une feuille
4. **« À retenir », « Automatismes » (4 à 6 questions), un exemple résolu avant chaque demande nouvelle, des exercices du guidé à l'autonome, « Je sais… ».** L'exemple précède sa question dans l'ordre de la page. Un TD type bac ne porte pas de cours. (C15, C17, N16)
5. Les numéros de questions continuent d'une feuille à l'autre ; une seule numérotation, sur papier et à l'écran. En SNT, la feuille nomme la capacité du programme. (1/12, R17, R9)

## Le tronc et les bonus
6. **Un tronc fini par tous**, puis « Pour aller plus loin » ; « Je sais… » ne porte que sur le tronc. **Temps calculé au barème × 1,5 ≤ durée annoncée.** Arbres : annoncé « 30 minutes », 20 au plus au barème ; autres TD : question posée à l'enseignant le 14/12. (C24, 8/12)
7. **On remplit la page par des bonus, jamais en allongeant le tronc.** Un bonus peut rester à sa place, marqué par le moteur : le coffre, l'étoile ne gardant que « À retenir » (moteur `design/t268`, pas encore publié). (1/12, 2/12, 7/12)
8. **Fonction récursive** : à compléter dans le tronc ; « écris-la en entier » est un bonus. Les deux écritures (une ligne comme au bac ; trois lignes `g`, `d`, `return`) sont montrées dans « À retenir », acceptées partout, données au corrigé. (1/12, 3/12)

## Le papier
9. **Pleines pages A4, denses partout** : remplies jusqu'en bas, sans trou à côté d'un dessin ou d'un code. 2 ou 4 pages par feuille, jamais 3 ; seule la dernière page d'un corrigé peut rester en partie vide. (C14, C20 ; contrôle : `charte/mesurer-blancs.py`, alerte sous 80 %)
10. On remplit par la composition et du contenu utile : jamais en gonflant marges ou zones de réponse, ni en retirant un verbe ou une ligne vide du code. On raccourcit l'explication, jamais la question. (N3, N12)
11. **Mise en page au cas par cas** : ce qui va ensemble est côte à côte ; aucune question séparée de sa zone de réponse ou de ce qu'elle utilise ; aucun titre orphelin. (C5, R10, R8)
12. **La règle papier** : ce qui s'écrit dans l'original garde sa question ouverte et sa ligne ; « Écris le programme » reste. Aucune phrase d'écran n'est imprimée. (21/11, R15)
13. **« Compléter », jamais « recopier et compléter »** : le code est imprimé avec ses cases, et à l'écran aussi on écrit « Compléter ». « Sur la copie » est retiré des TD type bac. Exception : les contrôles de terminale. (C22)
14. **La place est celle de l'écriture à la main** : une case se mesure sur le corrigé ; « en une phrase » = deux lignes ; un dessin demandé a un cadre blanc. (N17, R18)
15. Un dessin s'agrandit pour remplir sa colonne, jamais déformé ; un dessin-réponse n'est pas dessiné ailleurs sur la feuille. On garde la forme du sujet (chronogramme, tables, schéma), jamais sa traduction en Python. (N13, N11, R11)

## La page en ligne
16. Le SQL est corrigé par son résultat, les commandes Linux comme Linux les lit ; des cases liées se corrigent ensemble ; « Écris le programme » n'est jamais validé par une seule sortie fixe. (R12, R13, R20)
17. **Code** : 80 caractères au plus par ligne en A4. À l'écran, rien ne sort du cadre : une ligne trop large passe à la suite avec la flèche, et on l'évite au maximum. (7/12, R23)
18. Toute question qui change fait monter `data-td-version`. (N14)

## Quand lire le détail
Pour une exception (TD type bac, recueil, corrigé), une mesure contestée, le barème du temps, ou pour relire comme Critique ou Gardien : `detail/td.md`.
