# L'équipe d'agents

*Qui entretient le site, qui possède quels fichiers, et les règles de conception que suit chaque ressource. Retour au [README](../README.md).*

Le site est entretenu par une équipe d'agents Claude (Gardien, Critique, Architecte, Bibliothécaire,
Designer, Atelier, Atelier des quizz et Vigie), coordonnés par un chef d'orchestre. Leur socle commun
est dans `CLAUDE.md`, à la racine du dépôt ; les règles de chaque domaine, en deux niveaux (un
résumé d'une page, puis le détail, qui garde les mots de l'enseignant et qu'un agent ne lit que si
c'est nécessaire), dans `.claude/consignes/` ; la fiche de chaque rôle dans `.claude/agents/`.
Chaque tâche se fait sur sa propre branche ; seul le Gardien publie sur `main`, après ses contrôles,
et dès que c'est sûr : un point d'écriture mineur ne bloque pas, il part dans une branche de suite ;
un fait faux à l'écran (une phrase qui annonce ce que la page ou la base ne fait pas encore, un
chiffre faux, une réponse fausse) renvoie toujours la branche. Plusieurs Gardiens peuvent publier
en même temps, sur des branches différentes.
Les règles du travail sur GitHub sont détaillées dans [CONTRIBUTING.md](../CONTRIBUTING.md).

**L'exigence de qualité** (l'enseignant, 25 novembre 2026 : « tout ce que tu rends doit être
d'une extrême qualité ») s'impose à tout agent, et le temps n'est pas une contrainte. Un outil
vert ne suffit pas : chaque page rendue est regardée, à l'écran et sur papier (sauf en circuit
léger, plus bas). Une ressource
reprise d'un ancien document de l'enseignant fait mieux que l'original : elle garde ses
objectifs, ses exercices et ses bonnes réponses, et chaque changement de fond est listé (les
énoncés officiels du bac, eux, restent mot pour mot). La mise en page d'un TD se pense feuille
par feuille, avec des colonnes quand c'est pertinent. Deux ressources jumelles (le même TP en
première et en terminale) ont la même structure et le même comportement. Dans un contrôle, une
question ne demande qu'une chose, le sujet se fait dans le temps annoncé, et il y a peu de
fonctions entières à écrire.

**Le ou la Critique** (rôle créé le 25 novembre 2026, à la demande de l'enseignant) relit chaque
ressource pédagogique avant le Gardien : TD, TP, cours, contrôle, quizz, fiche de révision,
exercices d'une application (sauf accord du chef d'orchestre, inscrit au journal). Il ou elle fait la ressource en entier, comme un·e élève puis comme
un·e correcteur·rice, et la juge du point de vue des attendus du bac, de la pédagogie, de la
notation et de la compétence travaillée, au crible du registre des critiques de l'enseignant,
que le chef d'orchestre tient dans le projet. Il ou elle ne modifie rien et n'a pas de branche :
ses rapports vont dans le projet, avec un verdict par ressource, « à refaire », « à corriger » ou
« bonne à publier ». Le Gardien vérifie ensuite, comme toujours, que la branche est sûre et
conforme.

Chaque fichier a un rôle propriétaire, indiqué dans le tableau « Qui possède quoi » de
`CLAUDE.md` : par exemple, les anciennes listes `ressources.js` (plus lues depuis le 17 novembre 2026) au Bibliothécaire, le moteur
(`assets/site.js`) et les pages `index.html` à l'Architecte ; la palette et les polices communes
(`assets/signal-commun.css`), la feuille de style et l'icône du site (`assets/favicon.svg`), le
moteur, le gabarit et les outils des TD (`assets/td-en-ligne.js` et `.css`, `charte/`), le moteur
d'avatars (`assets/equipage.js`) et l'habillage des applications (`assets/applis.css`) au
Designer ; le README, la documentation (`CONTRIBUTING.md` et `docs/`), le
fichier de licence du dépôt (`LICENSE`) et les outils de `.github/gardien/` au Gardien ;
`CLAUDE.md`, les fiches des rôles et les consignes par domaine (`.claude/`) au chef d'orchestre. Le dossier `donnees/` de
la bibliothèque est à l'Architecte (notamment le format des données et les
référentiels), sauf les fiches des ressources (`donnees/ressources/`) et la vitrine
(`donnees/vitrine.json`), qui sont au Bibliothécaire ; l'Architecte peut y créer des fiches
d'exemple pour illustrer le format, et un Atelier ou l'Atelier des quizz y écrit la fiche en
brouillon de la ressource qu'il crée. Le dossier `qcm/` (les sources XML des QCM Pronote,
leurs aperçus et leurs outils) est à l'Atelier des quizz. Le compte commun (`eleve/`,
`enseignant/`, `assets/compte-commun.js`), le Calendrier des vacances (`calendrier/`) et le socle
de la base (`supabase/`) sont à l'Architecte, sauf les banques d'exercices du Calendrier
(`calendrier/exercices/<thème>.json`), écrites par les Ateliers. Un Atelier ne modifie ni le
moteur, ni la feuille de style, ni le gabarit des TD : un défaut ou un manque du moteur, il le
décrit dans son rapport, pour le Designer.
Un agent ne modifie que ses fichiers ; pour les autres, il le signale dans son rapport.
Une session Claude que l'enseignant lance lui-même pour développer une application suit
toutes ces règles, publication par le Gardien comprise.
Les sessions des agents n'ont pas le droit de supprimer une branche sur GitHub : le Gardien
prépare la liste des branches fusionnées ou devenues inutiles, après avoir vérifié qu'il n'y a
rien à récupérer, et l'enseignant les supprime.

Toute ressource produite ou retravaillée suit les règles de conception de la philosophie
éducative de l'enseignant : une version en ligne utilisable sur téléphone et une version
papier A4 en noir et blanc, peu de texte, des erreurs expliquées, la correction automatique
chaque fois que c'est possible… Quatre règles s'appliquent toujours aux créations de
l'enseignant :

- un **TD** existe en deux versions : un PDF imprimable (A4, noir et blanc) et une page HTML
  qui s'adapte à l'écran, du téléphone au grand écran, et se corrige seule : l'élève répond
  dans un formulaire et la correction s'affiche aussitôt. La correction se fait dans le
  navigateur, sans envoyer les réponses ailleurs (ce serait une collecte de données, soumise
  à l'enseignant) ;
- un **éditeur de code** (toute ressource où l'élève écrit du code) a la coloration
  syntaxique ; l'indentation automatique (la touche Tab indente) ; des guides d'indentation
  qui montrent les blocs (quel `if`, quelle boucle contient quelle ligne), sur le modèle de
  l'éditeur de Lagon Arena ; l'autocomplétion contextualisée, qui propose ce qui a du sens à
  cet endroit (mots-clés, variables et fonctions déjà définies, méthodes du type en cours) ;
  et des erreurs lisibles : l'erreur s'affiche d'abord telle que le langage la donne, puis
  l'élève peut la faire traduire ou expliquer en français, grâce à des explications intégrées
  à la ressource, sans service commercial ;
- une **application de jeu** (Lagon Arena, Expédition Gombessa, Alien Python…) donne à chaque
  élève un code unique en mots et chiffres (comme `CORAIL-MANTA-482`), qui suffit pour revenir
  depuis n'importe où ; l'enseignant·e a aussi un code et voit ceux de ses élèves, et un lien
  de classe, avec son QR code, permet de rejoindre la classe. Depuis le 24 novembre 2026, c'est
  **le modèle commun** : chaque application se centralise sur le compte commun du site (les mêmes
  codes, 2 mots de la liste « pirates » et 3 chiffres pour l'élève, un seul code pour
  l'enseignant·e, les mêmes classes), reste utilisable sans compte, par une entrée discrète, et
  ne laisse pas un téléphone se donner un gain : hauts faits et crédits viennent du serveur ou
  de la séance que tient l'enseignant·e. Une application pas encore branchée garde son entrée et
  ses codes. Les pages en ligne des TD, elles, restent sans compte ni envoi de données ;
- un **quizz** (un QCM pour Pronote) part d'une note de cadrage validée avant toute génération :
  depuis le 20 novembre 2026, l'enseignant a délégué au chef d'orchestre la validation et la
  correction des QCM Pronote. Ses questions sont, par défaut, des QCU à 4 options : une juste et trois distracteurs
  tirés des erreurs typiques des élèves, avec pour chaque option un feedback bienveillant qui
  explique, et l'objectif affiché au début de chaque question ; on y analyse du code et on y
  cherche des erreurs. Le fichier suit le format XML Moodle que lit Pronote, avec toutes ses
  balises obligatoires et le code coloré ; la bonne réponse n'est jamais mise en avant ni placée
  selon un motif. La révision d'un quizz existant ne touche que la forme, jamais le fond. Depuis le
  8 décembre 2026, tous les QCM Pronote se corrigent seuls (aucune question à corriger à la main) et
  tutoient l'élève ; d'autres types de questions que le QCU, avec mesure, se décident dans la note de cadrage.

Une ressource externe ne se modifie pas : sa fiche peut signaler ce qui lui manque. Le ou la
Critique, puis le Gardien, vérifient ces règles avant la publication d'une ressource. Depuis le
25 novembre 2026, des Critiques relisent aussi les TD déjà en ligne.

Les décisions de l'enseignant du 20 novembre 2026 s'y ajoutent (`.claude/consignes/` : `ecriture.md`,
`design.md`, `applications.md`, `quizz.md`) :
- « On ne se compare pas, mais on peut être fier·e de ce qu'on a appris » : aucun classement,
  aucun rang, aucun score visible, aucune « série de jours » (on dit « jours différents ») ;
  l'XP reste cachée et se dépense en apparences d'avatar ;
- on ne demande jamais son genre à un·e élève, et toute personnalisation va sur tout avatar ;
- dans un exercice « trouve l'erreur », le message d'erreur réel est toujours donné (Python 3.13,
  ou SQLite pour le SQL), avec la coloration syntaxique ; le code affiché a une indentation très
  visible et une coloration qui se lit aussi en noir et blanc, et les consoles sont compactes ;
- les exemples viennent du quotidien des élèves à Mayotte (la barge, le taxi, le marché, le
  lagon…), et aussi d'ailleurs, avec des prénoms variés, sans nom de famille ni marque ; aucun
  mot n'est interdit, mais une ressource ou une série ne ramène pas toujours Mayotte aux mêmes
  images (précision du 21 novembre : la présence d'un mot n'est pas un motif de refus) ;
- l'univers « Mamoudzou 2046 » ne sert qu'aux jeux et aux avatars ; le nouveau style des
  feuilles, « Signal pirate », s'applique aux TD depuis le 21 novembre (gabarit
  `charte/gabarit-td/`, conversion des TD en cours) et, depuis le même soir, au site lui-même
  (accueil, rubriques, bibliothèque, annales, espaces élève et enseignant·e, admin : maquette
  validée par l'enseignant), puis, depuis le 24 novembre, aux applications (le socle du site et
  une touche de l'univers propre à chacune) ; pas encore aux fiches de révision, et les contrôles
  gardent le style LaTeX des contrôles de l'enseignant ;
- le cours-quizz (dépôt QuizzNSI) vient en tête de séquence, avant le cours ou le TD ;
- le soir : « on ne promeut aucune religion, mais on ne fait pas comme si c'était problématique
  qu'elles existent ou d'en avoir une » (un emblème national, comme le croissant et les étoiles du
  drapeau des Comores sur un maillot, est admis) ; un clin d'œil à une œuvre connue passe par le
  nom et l'idée, jamais par la forme ; « Imprimer la feuille », dans un TD en ligne, imprime la
  feuille vierge.

Puis celles du 24 novembre 2026 : aucun piège propre au langage ni hors programme (« le but est
de mettre les élèves en confiance ») ; un seul vocabulaire, celui des référentiels du site, dans
le site et dans les applications (les synonymes ne servent qu'à la recherche) ; aucun numéro de
chapitre ; le modèle commun des applications (plus haut) ; l'espace enseignant·e du compte
commun reste « ouvert tel quel » : n'importe qui peut s'en créer un, et les résumés disent ce
risque accepté.

Et celles du 25 novembre 2026 : l'exigence de qualité et le ou la Critique (plus haut) ; les
ressources seront groupées en séquences (en terminale, typiquement : cours-quizz, fiches, TD, TP et
activités, TD type bac, contrôle) ; une ressource externe ne sera plus mise en avant sur le site,
sauf quelques exceptions, chacune à son niveau (`.claude/consignes/site.md`). Ces deux changements du site
sont en cours.

Puis celles du 30 novembre et du 1er décembre 2026 (`.claude/consignes/` : `publication.md`, `td.md`,
`fiches.md`) : chaque page
imprimée est pleine jusqu'en bas, et une feuille de TD fait 2 ou 4 pages, jamais 3 ; une feuille
de TD est un cours-TD (« À retenir » en tête, des automatismes, un exemple résolu avant chaque
exercice, « Je sais… » ; sauf les TD type bac), avec un tronc fini par tous, puis « Pour aller plus
loin » ; une fiche de révision se lit sur papier : ni lien dans le corps, ni déroulant, sa réponse
écrite à l'envers en bas de la fiche, et pas de section « Erreurs fréquentes », sauf pour une
erreur de Python vraiment très fréquente pour la notion ; dans une page en ligne, un déroulant
reste admis pour ce qui n'est pas nécessaire pour répondre ; les cours-quizz d'introduction
affichent « 20 minutes environ ». Le travail s'organise aussi autrement : une note de cadrage et
une feuille pilote avant le reste ; un contrôle proportionné, en trois circuits (léger pour les
notices, les crédits et la documentation : le Gardien relit le diff, sans navigateur ; normal pour
une ressource : le ou la Critique, puis le Gardien ; lourd pour le moteur, les données d'élèves et les
bases) ; les défauts déjà rencontrés deviennent des contrôles que l'atelier passe lui-même ; un
point à l'enseignant par jalon ; et les fondations d'abord : le moteur est publié avant la
ressource qui en dépend.

Puis celles du 2 au 8 décembre 2026 : une page imprimée est dense partout, pas seulement en bas ;
une question porte ce dont elle a besoin (son arbre, son code, ses données), sans renvoi à une autre
question ou à une autre feuille ; sur papier, « Compléter », jamais « recopier et compléter », sauf
dans les contrôles de terminale ; l'exemple d'un exercice est le plus pertinent possible ; les élèves
sont 1,5 fois plus lents que le calcul : le temps d'un tronc, calculé au barème, est multiplié par
1,5 avant d'être comparé à la durée annoncée ; « quizz » s'écrit avec deux z dans les textes ; le
titre d'une ressource commence par son type (« TD : … ») ; une application de classe est conçue pour
40 élèves en même temps, et 100 si possible. Le 14 décembre 2026, à la demande de l'enseignant
(8 décembre : « faire comme le GIEC : des versions pour les dirigeants et des versions
détaillées »), les consignes ont été refondues : `CLAUDE.md` est un socle court ; chaque domaine a
un résumé d'une page (`.claude/consignes/`) et un détail (`.claude/consignes/detail/`) ; la table
`.claude/consignes/correspondance.md` dit où est passée chaque ancienne règle. Le 15 décembre 2026,
résumés et détail reprennent les réponses de l'enseignant des 14 et 15 décembre : tout TD annonce
30 minutes, avec un tronc de 20 minutes au plus au barème (sauf la feuille 1 de Golden Sac) ; la
feuille imprimée d'un TD est impersonnelle et sa page en ligne tutoie (dans un TD type bac, la
consigne reprise du sujet dit « Compléter » à l'écran comme sur papier) ; un contrôle reste
impersonnel (le 15 décembre, 24 des 26 sujets publiés des contrôles `cc-*` vouvoient encore au
moins une fois : à reprendre) ; les titres « Fiche : … », « QCM Pronote : … », et
« Cours-quizz : … » ou « Révision-Quizz : … » dans les fiches du site seulement.

Règle d'écriture : les pages du site et les documents pour les élèves s'écrivent en langage
inclusif chaque fois que c'est pertinent (formulations épicènes, double flexion, féminisation
des fonctions et point médian, comme « enseignant·e·s »), selon la décision de l'enseignant du
7 novembre 2026.

Les documents de coordination (cahier des charges, philosophie éducative, registre des
décisions, organisation des agents, tableau des tâches, journal des publications, rapport du
Gardien) sont dans le projet claude.ai « Site SNT-NSI ». Leur partie pédagogique, la
philosophie, les règles universelles et les types de ressources, est publiée dans
[La pédagogie du site](pedagogie/README.md).
