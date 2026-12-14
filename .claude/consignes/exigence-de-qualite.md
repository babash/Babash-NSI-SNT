# Qualité et pédagogie : le résumé commun à toute ressource

Pour tout agent qui produit, reprend, relit ou publie une ressource pédagogique. Détail : `detail/exigence-de-qualite.md`.

## Ce que l'enseignant cherche
Ses élèves lisent lentement, souvent en français langue seconde, et doutent d'eux. Il veut des ressources qui mettent en confiance, qu'il distribue sans retouche, et meilleures que ses anciens documents. Le temps n'est pas une contrainte ; la qualité en est une. Un défaut qu'on laisse passer, c'est lui qui le trouve.

## Regarder et essayer
1. **On regarde le résultat rendu**, pas le code : chaque page en image, à l'écran et sur papier, comme un·e élève puis comme un·e correcteur·rice. Un outil vert ne prouve rien. (C9)
2. **Tout ce qui est annoncé est essayé réellement** : commande, lien, bouton, correction automatique, avec de bonnes réponses, des réponses justes écrites autrement et des réponses fausses proches. (C6)
3. **Toute réponse qui se calcule vient d'une exécution réelle**, par un script gardé dans `source/` ; un retour qui affirme un chemin, un côté ou un compte est produit ou contrôlé par ce script. (règle 19 ; R21 ; QCM-3)
4. **Aucun fait faux** : un message, une notice ou une fiche ne dit que ce qui est vrai aujourd'hui ; un chiffre ou une règle de droit a sa source et sa date. (R3, R7, R26)
5. **Les défauts déjà rencontrés sont des contrôles**, passés par l'atelier avant de rendre : blancs mesurés, renvois, réponse donnée ailleurs, place pour écrire, temps du tronc calculé. Un contrôle s'essaie aussi à l'envers : il doit refuser un cas faux. (1/12, QCM-8)

## Les questions
6. **Pas de piège** : rien ne repose sur une subtilité du langage ni sur du hors programme ; les premières questions sont réussies par tout le monde ; on vérifie ce qui a été travaillé. (C1)
7. **Une question demande une seule chose**, avec une seule réponse attendue. (C7)
8. **Une question porte ce dont elle a besoin** (sa figure, son code, ses données) : aucun renvoi à une autre question, une autre partie, une autre feuille, un autre écran. (C21)
9. **La réponse n'est donnée nulle part ailleurs sur la feuille ou dans le quizz** : ni par une consigne, un titre, un objectif, une légende, un exemple, une option, un retour, un coup de pouce, ni par « Je sais… » ou une autre question (sur une autre feuille : admis). (R15, N6, N7, N11, N15, R25)
10. **L'exemple est le plus pertinent possible** : il montre ce que la question veut faire voir (un arbre asymétrique quand la gauche et la droite comptent) ; l'atelier dit pourquoi celui-là. (C23)
11. **La bonne option ne se repère jamais à sa forme** : ni la plus longue, ni la seule en code, ni l'option à part, ni l'extrême, ni toujours à la même place. On précise les distracteurs, sans dégrader la bonne option. (règle 22 ; QCM-1, QCM-2 ; contrôle : `.github/gardien/qcu_forme.py`)
12. **« Trouve l'erreur »** : le message d'erreur réel, obtenu par exécution (Python 3.13, SQLite), coloré, cité en entier. (R20, R21, N8)

## La durée
13. **Les élèves sont 1,5 fois plus lents que le calcul** : le temps calculé est multiplié par 1,5 avant d'être comparé à la durée annoncée. On fait plus court ; au-delà, on coupe. (C24, R16)

## L'aide et les retours
14. **L'aide en trois temps** : essayer, puis un coup de pouce (une question d'enseignant·e), puis la correction. Un retour ou un coup de pouce ne donne ni la réponse ni la fin du raisonnement. (25/11)
15. **Une réponse juste écrite autrement est acceptée**, ou reçoit un retour qui le dit ; la correction accepte tout ce que la page déclare juste. (R2, R12, R27)
16. **Un retour ne dit « c'est juste » ou « il te manque… » que si c'est vrai pour toutes les causes possibles** de la réponse donnée. (R28, QCM-7)

## Reprendre et harmoniser
17. **Mieux que l'original** : une reprise garde les objectifs, les exercices et les bonnes réponses, et améliore le reste ; tout changement de fond est listé avant / après dans le rapport. Les énoncés officiels du bac restent mot pour mot, avec leur référence. (C10)
18. **Une ressource dont on retire une partie reste faisable de bout en bout.** (R6)
19. **Homogène** : deux ressources jumelles ont la même structure, les mêmes mots et le même comportement, sauf différence voulue et dite. (C6)

## Quand lire le détail
Pour un cas non tranché, une règle à interpréter, une exception à proposer, ou pour relire comme Critique ou Gardien : `detail/exigence-de-qualite.md`. Le goût de l'enseignant par niveau : `coordination/gout-de-l-enseignant.md` du projet.
