# Applications, jeux, avatars et escape game : le résumé

Pour qui écrit, branche, relit ou publie une application de classe (QuizzNSI, Calendrier des vacances, Lagon Arena, Gombessa, Alien Python, Court-circuit, escape game, compte commun). À lire avec `exigence-de-qualite.md` ; pour l'habillage, `design.md` ; pour toute donnée gardée en ligne, `bases.md`. Détail : `detail/applications.md`. Modes d'emploi : `docs/COMPTE-COMMUN.md`, `charte/applis.md`.

## Ce que l'enseignant cherche
« On ne se compare pas, mais on peut être fier·e de ce qu'on a appris. » Des applications qui marchent pour une classe entière, sans compte obligatoire, où l'on garde le moins de données possible et où un téléphone ne peut pas tricher.

## Ni classement ni comparaison
1. **Ni classement, ni rang, ni score visible, ni « série de jours »** (on dit « jours différents »), ni total d'XP montré : l'XP reste cachée et se dépense en apparences d'avatar. (règle 21, 20/11)
2. **Exceptions assumées, et seulement elles** : dans QuizzNSI, le podium, les points et les flammes ; dans le jeu Timeline, le score, la série et le record ; dans Lagon Arena, le Panthéon. (24/11, 8/12)
3. Avatars et hauts faits ne sont visibles que des camarades de la classe ; l'enseignant·e voit tout pour ses classes et peut attribuer de l'XP. Les hauts faits de fidélité sont visibles de toute la classe, en sachant qu'un redoublement peut se deviner. (20/11, 24/11)

## Le modèle commun
4. **Chaque application est centralisée sur le compte commun et utilisable sans compte**, par une entrée discrète. La même entrée, les mêmes codes, les mêmes classes, un lien de classe et son QR code. (24/11)
5. **Le code d'un·e élève se crée à un seul endroit, la planque**, et sert dans toutes les applications. (8/12)
6. **Un téléphone ne se donne rien** : hauts faits et crédits sont accordés par le serveur ou par la séance que tient l'enseignant·e. (24/11)
7. **L'espace enseignant·e tutoie et reste « ouvert tel quel »** : n'importe qui peut en créer un et s'y donner crédits, trophées et niveau ; ce risque est accepté, et les résumés le disent. Le niveau d'un·e élève n'est changé que par l'enseignant·e. Le ménage efface un compte 12 mois après sa dernière visite. (24/11)
8. Une page ne dit sur les données que ce qui est vrai aujourd'hui ; une application pas encore branchée garde son entrée actuelle. Le Calendrier des vacances tutoie l'élève. (voir `bases.md` ; 15/12)

## La capacité
9. **Tout tient avec 40 élèves en même temps, et 100 si possible** : toute application de classe est essayée à 40 participants avant publication (écran projeté lisible, messages et connexions sous les limites du service) et chiffrée à 100. Aucun plafond du nombre d'élèves. (8/12, règle 21)

## Les avatars
10. **Jamais de question de genre**, aucune étiquette ni norme ; toute personnalisation va sur tout avatar. (20/11)
11. Le margouillat est le compagnon de départ ; kishali et bandana libres ; 40 crédits par objet, 100 pour le dos et les effets ; les trophées de la classe ne sont jamais en boutique. (20/11)
12. **En séance** : avatar figé de la première question au podium ; un avatar ne parle que par les phrases de la liste fermée du moteur. (24/11)

## Les éditeurs de code
13. **Toujours** : coloration, indentation automatique, guides d'indentation, autocomplétion contextualisée, et l'erreur affichée telle quelle, puis expliquée en français à la demande. (règle 20)

## Les escape games (dépôt `babash/escape-nsi`)
14. **Aucune valeur d'exemple n'est la réponse d'un groupe** ; le contrôle lit le texte réellement affiché. (R25, R29 ; contrôle : `source/calculer.py --r25` du jeu)
15. **Un message ne dit que l'état vrai** du poste et du verrou. (R26)
16. Une réponse juste écrite autrement reçoit un retour qui le dit ; un retour ne tranche qu'entre des causes départagées. (R27, R28)
17. « Le Margouillat a parlé » : une vraie bombe est admise (exception à « aucune arme », pour l'escape game seulement) ; le jeu ne donne jamais la solution. Type de ressource « Escape game ». (1/12, 8/12)

## Quand lire le détail
Pour une exception, un risque accepté, les règles d'une séance de QuizzNSI, le catalogue des avatars, un chiffrage de capacité, ou pour relire comme Critique ou Gardien : `detail/applications.md`, puis `architecture/compte-commun.md` du projet.
