# Applications, jeux, avatars et escape game : le détail

Le « rapport complet » du domaine. **À lire seulement si c'est nécessaire** : un cas que le résumé (`../applications.md`) ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis. Les mots de l'enseignant y sont mot pour mot ; une décision plus récente l'emporte sur une plus ancienne.

## Les critiques de l'enseignant

Aucune critique numérotée n'a ce domaine pour sujet principal ; voir les décisions ci-dessous.

## Les règles proposées par les Critiques

Appliquées par délégation, en attendant l'avis de l'enseignant. Sur les numéros : `socle.md`, « La numérotation des règles ».

- **R25.** aucune valeur d'exemple n'est une réponse. Une valeur montrée en exemple (indice, coup de pouce, retour, légende d'une photo) est tirée hors des réponses de tous les groupes de la partie, et hors des étapes de leur calcul. Le script de `source/` du jeu le vérifie sur des milliers de codes de partie, de 3 à 16 groupes. *(Critique de l'escape game, 1/12 et 2/12 ; texte de `commun/LISEZMOI.md` du dépôt `escape-nsi`.)*
- **R26.** un message ne dit que l'état vrai du poste et du verrou, dans chaque mode (en direct, sans réseau, groupe retiré, validé à la main, repris ailleurs) : « rendu » n'est pas « ouvert », « juste sur ce poste » n'est pas « compté par l'écran de l'enseignant·e ». `P.compte(s)` dit si l'écran a compté l'étape s ; un code de passage dit s'il a changé quelque chose. *(Critique de l'escape game, 1/12 et 2/12 ; texte de `commun/LISEZMOI.md` du dépôt `escape-nsi`.)*
- **R27.** une réponse juste écrite autrement (une autre base, une autre casse) reçoit un retour qui le dit, sans être acceptée à tort ; un retour n'affirme jamais une erreur qu'il n'a pas vérifiée. *(Critique de l'escape game, 1/12 et 2/12 ; texte de `commun/LISEZMOI.md` du dépôt `escape-nsi`.)*
- **R28.** un retour ne tranche qu'entre des causes départagées. Avant de dire « il te manque… » d'après l'écart avec la réponse, on l'essaie contre les autres erreurs courantes qui donnent le même écart ; s'il y en a, le retour dit quoi vérifier. Outil : `J.diagnostic(v, causes)` dans « Le Margouillat a parlé » (rend le message d'une seule cause, ou rien). *(Critique de l'escape game, 1/12 et 2/12 ; texte de `commun/LISEZMOI.md` du dépôt `escape-nsi`.)*
- **R29.** le contrôle R25 lit le texte réellement affiché (indices, retours, coups de pouce, légendes), octet par octet et composante par composante, pas une liste d'exemples recopiée à part. *(Critique de l'escape game, 1/12 et 2/12 ; texte de `commun/LISEZMOI.md` du dépôt `escape-nsi`.)*

## Décisions, cas limites et exceptions
- **Capacité** (8/12, 10:26) : « tout doit être designé pour tenir avec 40 élèves en simultané en rythme de croisière, et 100 si possible. » Concerne QuizzNSI, l'escape game, le Calendrier, le compte commun, Lagon Arena… Mesures du 8/12 sur QuizzNSI, à 40 (simulé) : lobby 42 événements/s, présence 15/s (limite 20), questions 88/s (limite 100) ; les limites sont partagées par tout le projet Supabase. À 100, le temps réel ne tient pas sur l'offre gratuite. Clics : « Un rythme pour la classe » ; « S'en tenir à 40 » (pour QuizzNSI). L'écran projeté montre tous les avatars à 40 en 1280 × 720.
- **Le code à un seul endroit** (8/12) : « Avatar accepté, créé depuis un tel, mais on redirige toutes les créations au même endroit » ; « son code unique à la planque pour toutes les app ». Gombessa : « codes de la planque, on repart de zéro », et l'avatar commun remplace le sien. SNT 1er jour : on n'y touche pas.
- **Panthéon de Lagon Arena** : « exception assumée » (clic du 8/12). Les anciens compteurs et le Panthéon : « Tout effacer ».
- **QuizzNSI** : « bonnes réponses d'affilée dans la séance, rien d'enregistré » est la lecture du chef d'orchestre pour les flammes (demandées par l'enseignant le 24/11). Publié le 8/12 avec l'avatar commun en séance ; la planque porte un bouton « Revenir à la séance » (« Attendre le bouton »).
- **Tee-shirt à tête de mort** : offert par l'enseignant·e seulement (8/12).
- **Calendrier** (8/12 et 9/12) : crédits et hauts faits fondés sur le résultat déclaré par la page (risque accepté, borné par le jour d'ouverture) ; « 5 par case validée » ; la revérification par la base est « en todo très peu prioritaire » ; risques « Accepter et le dire » ; durée : « 35 jours pour le moment, infini dans le futur » ; février : « Ne rien proposer » ; la carte : « Le relais des balises », « De vrais embranchements », des camarades « Rien d'eux ».
- **Escape game « Le Margouillat a parlé »** (1/12 et 2/12) : une vraie bombe, assumée, exception voulue à « aucune arme », pour ce jeu seulement (clic de l'enseignant, noté par le chef d'orchestre : ce ne sont pas ses mots) ; « exceptionnellement, le jeu ne donne jamais la solution » : des niveaux d'aide, dont le dernier est un exemple résolu sur d'autres valeurs ; adversaire inventé, aucune personne réelle ; pas de photo d'une personne réelle ; outils : « tout est permis » ; le lien entre postes « comme QuizzNSI » ; les avatars du groupe à l'écran (8/12). Autres règles du socle : P1 (un écran non relié ne dit que ce qu'il a compté), P2 (un poste sans nouvelles de l'écran depuis 30 s passe en « sans réseau »), P3 (« ouvert » seulement pour un verrou réellement ouvert sur les postes) ; un inventaire des phrases par état, gardé comme test.
- **Pas encore au modèle commun** : une application pas encore branchée garde son entrée et sa liste de mots.
- **Plafonds** : le plafond de 30 élèves de Lagon Arena était contraire à la règle 21 ; une séance de QuizzNSI au-delà de 40 se dégrade proprement.

## Décisions remplacées
| Décision remplacée | Remplacée par |
|---|---|
| « Rien n'est compté : pas de points » (20/11, premières propositions) | De l'XP cachée, à dépenser (20/11, 14:41) |
| Chaque application crée ses codes (règle 21 d'origine) | Les codes sont donnés par le compte commun (24/11), et créés à la planque seulement (8/12) |
| Lagon Arena : « on repart avec un Panthéon vide » dans la base unique (19/11) | Le Panthéon est une exception assumée (8/12) |
| QuizzNSI : essayer à 100 | « S'en tenir à 40 » pour QuizzNSI (8/12) ; la règle générale garde « chiffré à 100 » |

## Le texte d'avant la refonte

Texte gardé tel qu'il était sur `main` le 9/12/2026, pour mémoire et pour la table de correspondance. Là où il contredit le résumé ou les décisions ci-dessus, plus récentes, ce sont eux qui l'emportent.

### Ancien `CLAUDE.md`, « 5. Les règles de conception »

- **Éditeurs de code** (règle 20) : toujours la coloration syntaxique, l'indentation automatique, des guides d'indentation qui montrent les blocs (modèle : Lagon Arena), l'autocomplétion contextualisée, et l'erreur affichée telle quelle, puis traduite ou expliquée en français à la demande.
**Applications** (règle 21 ; décisions des 20/11 et 24/11) :
- **« On ne se compare pas, mais on peut être fier·e de ce qu'on a appris. »** Ni classement, ni rang, ni score visible, ni « série de jours » (on dit « jours différents »), ni total d'XP montré : l'XP reste cachée et se dépense en apparences d'avatar. Avatars et hauts faits ne sont visibles que des camarades de la classe ; l'enseignant·e voit tout pour ses classes et peut attribuer de l'XP. **Exceptions assumées** : dans QuizzNSI, le podium, les points et les flammes (demandées par l'enseignant le 24/11 ; « bonnes réponses d'affilée dans la séance, rien d'enregistré » est la lecture du chef d'orchestre) ; dans le jeu Timeline, le score, la série et le record.
- **Le modèle commun** (24/11) : chaque application est centralisée sur le compte commun, **utilisable sans compte** (par une entrée discrète, sans la mettre en avant), et pour le reste homogène : la même entrée, les mêmes codes donnés par le compte commun (2 mots de la liste « pirates » et 3 chiffres pour l'élève, un seul code pour l'enseignant·e, avec ses classes), les mêmes classes, un lien de classe et son QR code, aucun plafond du nombre d'élèves. Un téléphone ne se donne rien : hauts faits et crédits sont accordés par le serveur (réponse revérifiée, barème en base) ou par la séance que tient l'enseignant·e. Une application pas encore branchée garde son entrée et sa liste de mots actuelles. Mode d'emploi : `docs/COMPTE-COMMUN.md` ; spécification : `architecture/compte-commun.md`.
- **L'espace enseignant·e** tutoie, et reste « ouvert tel quel » (24/11) : n'importe qui peut en créer un et s'y donner crédits, trophées et niveau ; **ce risque est accepté, et les résumés le disent**. Le niveau d'un·e élève (indiqué à l'inscription) n'est changé que par l'enseignant·e. Le ménage efface un compte 12 mois après sa dernière visite.
- **Avatars** : on ne demande jamais son genre à un·e élève, aucune étiquette ni norme de genre, toute personnalisation va sur tout avatar ; le margouillat est le compagnon de départ de tout le monde ; le kishali et le bandana sont libres dès le départ ; 40 crédits par objet, 100 pour le dos et les effets ; les « gimmicks de la classe » sont des trophées (liés à un haut fait ou offerts par l'enseignant·e, avec un motif en texte libre), jamais en boutique ; l'association haut fait → objet se construit au fur et à mesure, et un jeu peut donner un objet comme élément d'histoire (20/11). Les hauts faits de fidélité sont visibles de toute la classe (24/11, en sachant qu'un redoublement peut se deviner).
- **En séance** : l'avatar est pris à l'entrée, modifiable au lobby, figé de la première question au podium (règle du chef d'orchestre, 24/11) ; un avatar ne parle que par les phrases de la liste fermée du moteur, jamais par un texte libre ; pendant la question, la variante discrète ; les pseudos du lobby sont visibles, masquables d'un clic.
