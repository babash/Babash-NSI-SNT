# Les outils du Gardien

*Les contrôles avant et après chaque publication, les outils du dossier `.github/gardien/` et leurs tests. Les règles qu'ils vérifient sont dans [CONTRIBUTING.md](../CONTRIBUTING.md) ; la liste de contrôle complète, dans la fiche du Gardien (`.claude/agents/gardien.md`). Retour au [README](../README.md).*

Avant chaque publication, le Gardien pré-valide la branche avec ses outils, rangés dans
`.github/gardien/` : `python3 -I .github/gardien/controler.py --branche origin/<branche>`
vérifie que la branche part du dernier `main`, construit la bibliothèque dans les copies avant et
après (comme « Publier le site »), puis contrôle les données sensibles (une adresse
électronique est reconnue même écrite sous une forme masquée pour les robots, avec « [point] »,
« (at) » ou « [sur] » ; un code de classe, trois capitales ou chiffres, un tiret et trois autres,
est signalé, et sa valeur masquée dans le rapport), les liens internes, le rendu avant et après de l'accueil, des rubriques et de
la bibliothèque (320, 768 et 1440 px, clair et obscur ; depuis le 24 novembre 2026, `rendu.py` rejoue à
l'identique les tirages au hasard des pages, le paysage du bandeau et la place du margouillat, par un
`Math.random` à graine fixe : avant et après ne diffèrent plus que par de vraies différences), les contrastes (mesurés sur la partie affichée
de chaque texte), la
navigation au clavier (un parcours à la touche Tab ; depuis le 1er décembre 2026, son plafond suit la page,
le nombre d'éléments focalisables plus 50 appuis, et un parcours arrêté au plafond est signalé comme une
mesure incomplète, et non comme un défaut de la page) et l'impression A4 des documents touchés. Depuis la bascule des rubriques vers
la vitrine (T51b), ses outils comptent les cartes attendues (les entrées de la vitrine) d'après la vitrine et les fiches, et
lisent les liens dans les documents des fiches (ils lisent encore les anciennes listes `ressources.js`
pour une version du site d'avant la bascule) ; il lance aussi le contrôle
des pages de [la vérification automatique](VERIFICATION.md). Depuis le 1er décembre 2026, il lance enfin les tests des rubriques et de l'accueil de la branche
(`scripts/tests/test_rubriques.py`, dans Chromium : la vitrine rendue dans l'ordre, les nombres affichés égaux aux ressources
distinctes, une ressource citée deux fois affichée dans ses deux groupes mais une seule fois dans la recherche de l'accueil)
et, depuis le 14 décembre 2026 (T311), ceux des types « Quizz », « QCM Pronote » et « Escape game »
(`scripts/tests/test_types_quizz.py`, dans Chromium : le filtre « Type » et ses nombres, la recherche « quiz », « quizz »,
« QCM » et « escape », l'étiquette « Cours-quizz » sur les seuls cours-quizz),
qui ne tournent pas dans « Vérifier le site » ; celui-ci contrôle en ligne, depuis le 1er décembre 2026, le nombre écrit
dans l'en-tête de chaque rubrique et sur sa carte de l'accueil. La conformité, elle, se vérifie à la lecture : cahier des charges,
décisions de l'enseignant et règles de conception (voir [L'équipe d'agents](AGENTS.md)). Il vérifie de
même les liens vers les dépôts (voir [la règle des liens](LISTES.md#la-règle-des-liens)) : chaque ressource que la branche
ajoute ou modifie et qui a un dépôt le donne en « Code source », et chaque page touchée porte en
pied de page le lien « Code source sur GitHub » ; si l'un de ces liens manque, il est ajouté
dans une branche de suite, sans bloquer la publication. Après la publication,
`bash .github/gardien/attendre_actions.sh <commit>` suit la mise en ligne (« Publier le site »,
dont le job « Mettre en ligne » doit être vert et non sauté) et lit les résultats des contrôles
automatiques, dont celui de la bibliothèque en ligne. Il faut Python avec Playwright et Pillow, Chrome ou Chromium, et
l'outil `gh` de GitHub pour suivre la mise en ligne.

D'autres outils du même dossier servent au cas par cas. Pour le site :

- `caracteres.py` relève, dans les lignes qu'ajoute une branche, les caractères invisibles et
  les points qui imitent le point médian (le vrai point médian, lui, est permis) ; il ignore les
  fichiers binaires, car git lit parfois un PDF comme du texte, et les octets de ses flux compressés
  passeraient pour des caractères invisibles ;
- pour les TD en ligne (style « Signal pirate »), en plus de `charte/verifier-td.py` (qui exécute aussi les tests cachés),
  de `charte/imprimer-td.py`, de `charte/tester-outils.py` (les outils doivent voir une correction, une sortie attendue ou un
  coup de pouce imprimés sur des témoins, et une correction partielle doit être posée à sa place sur le code de départ)
  et de `charte/numeroter-feuilles.py --tout --verifier` (numéros des feuilles 2, 3…) ; depuis le 1er décembre 2026
  (T177), `charte/tester-moteur.py --tout` joue le moteur dans Chromium (réponses acceptées et refusées, échelle
  d'aide, automatismes, corrigé, « Pour aller plus loin ») et mesure, sur sa démonstration et sa page d'essais à
  320, 360, 390 et 414 px, et sur toutes les pages de TD à 320 et 390 px, qu'aucune ligne de code passée à la ligne
  ne fausse son retrait, ne coupe un nom ni ne décale les carets d'un message d'erreur, et, depuis le même jour (T207),
  qu'aucune case de code à trous ne dépasse de son cadre ni de sa ligne (un code aligné en colonnes, c'est-à-dire une
  ligne alignée et celle qu'elle continue, ou un code `data-retour-ligne="non"`, défile dans son cadre par
  construction et n'est pas compté) ; `charte/imprimer-td.py` mesure le blanc de chaque page (`charte/mesurer-blancs.py`),
  signale (T207) chaque ligne d'un message d'erreur coupée sur papier et ne signale plus le bas de la dernière page
  d'un corrigé ; depuis le 2 décembre 2026 (T250, critique C20 de l'enseignant : « une page dense partout »),
  `charte/mesurer-blancs.py` mesure aussi la densité de chaque page (alerte sous 80 %) et les trous à l'intérieur de
  la page (15 × 13 mm à côté d'un bloc ou sous une colonne courte, 8 mm de haut entre deux blocs, 40 mm de large ou
  1000 mm² dans un cadre plus large que son contenu ; ni la prose, ni la ligne d'un titre de partie, ni les 7 mm
  au-dessus d'une ligne d'écriture), et la ligne « blancs : » s'écrit « p. 1 : bas 8 mm, densité 86 %, trous 41×30 » ;
  `--image <dossier>` surligne les trous, `--tableau` fait l'état des lieux ; ses témoins figés (`charte/essais/` :
  page trouée, page dense, intertitres, fins de paragraphes, long code, arbre étiqueté) sont rejoués par
  `charte/tester-outils.py`, et un changement de l'outil se contrôle en regardant, sur l'image, les pages qu'il
  signale de plus ou de moins (mesurée seule, sans le PDF de contrôle d'`imprimer-td.py`, la place pour écrire n'est
  reconnue qu'à un trait foncé : limites dites dans `charte/gabarit-td/LISEZMOI.md`) ; le moteur a trois réglages
  pour remplir la feuille, sur papier seulement (`data-proportions-papier`, `data-equilibre`, qui agrandit la
  dernière zone imprimée de la colonne courte, un cadre ou des lignes jusqu'à 1,5 fois, et
  `data-largeur-papier="pleine"`) ; `charte/verifier-td.py` refuse une valeur inconnue de `data-papier` (seulement
  `non`, sur `<main>`), de `data-proportions-papier` (les valeurs de `data-proportions`, sur un côte à côte ou un bloc
  d'automatismes qui porte sa figure, et il compte la place du code avec elle),
  de `data-erreur`, de `data-cote-reponse` ou de `data-proportions` dans un « Trouve l'erreur » ;
  un changement du moteur se contrôle en rejouant, sur les mêmes saisies, le moteur de `main` et celui de la branche
  (aucune réponse fausse acceptée de plus, aucune juste refusée de plus, sauf ce que la branche dit vouloir ; T328, puis
  T340 sur le moteur du 14 décembre 2026 : 131 pages, 1 970 questions, 60 146 saisies avec chaque moteur, et seuls
  1 148 verdicts changent, de refusé à accepté, tous des élisions justes voulues par T326, comme « l'enfant
  d'Ibrahim » ou « d'25 », sur la feuille 1 des ABR et la page d'essai du moteur ; puis T373 sur le moteur du
  15 décembre 2026, T368, avec en plus, pour chaque réponse et chaque réponse fausse connue, l'unité collée ou
  décollée, des pièges (unité tronquée ou au pluriel, nombre coupé ou faux, autre unité) et les écritures en phrase
  (débuts et unités bornés à 4 par question : les feuilles des ABR en déclarent jusqu'à 1 578 et 40) : 131 pages,
  1 977 questions, 106 840 saisies avec chaque moteur ; aucune réponse acceptée n'est refusée ; 19 verdicts passent de
  refusé à accepté, tous des unités collées justes (« 20kg », « 350k€ », « 240 000€ », « 150L », « 10000kbps »,
  « 8bits »…) ; 1 102 saisies, sur 87 questions, reçoivent le retour ciblé prévu pour leur valeur seule
  (« taille 5 », « 3 appels », « le 8 » : voulu par T368) ; « 4 8kg » reste accepté pour « 48 » avec `data-unite`,
  par les deux moteurs, car un nombre peut s'écrire avec des espaces) ;
  le 15 décembre 2026 (moteur et outils T368, PDF refaits par T369, publiés par T373), **89 PDF figés de TD
  ont été faits avec le moteur publié ce jour-là** (depuis le 28 décembre, les 92 PDF figés de TD sont ce qu'imprime le moteur T472 : plus bas), avec leurs liens cliquables (voir plus bas) : comparés page par page à ceux de
  `main` (`pdftotext`, et `pdftoppm` à 100 ppp), 83 sont identiques en texte et en pixels (seuls des liens
  s'ajoutent) ; 6 changent d'image, au même nombre de pages : Golden Sac, recomposé, et 5 PDF faits avec un moteur
  plus ancien (`dm-premiers-pas`, `exercices-boucles`, `exercices-variables`, `tp-boucles-sapin-juste-prix-des`,
  `td-bac-graphes-2`) ; T373 en a refait 6 avec `charte/imprimer-td.py` de la branche, identiques en texte, en pixels et
  en liens. Trois PDF étaient
  restés tels qu'avant, sans la licence liée au pied de chaque page, à remettre en page puis à refaire (c'est fait le 21 décembre 2026, T457 : plus bas) : `tp-pygame-attrape-objets.pdf` (question 29),
  `seance-revision-eleves.pdf` (l'encadré de la feuille 2, imprimé dans un recueil depuis T368, sépare la question 7 de
  sa place pour répondre) et `dm-conversion-binaire-liste.pdf` (le code de départ de la question 3 s'imprimerait deux
  fois ; fait le 21 novembre 2026, il a la licence liée sur sa dernière page seulement, et le lien « Code source ») ; les 7 témoins du Designer (`charte/essais/`, `charte/td-pilote/`) ne sont pas refaits. Le
  21 décembre 2026 (moteur T393 : « Ta réponse : » n'est plus imprimé, le pied d'une feuille à deux noms passe en
  police du texte), le Gardien T396 a refait 58 des 64 PDF publiés que ce moteur change (sur 59 visés,
  `arbre-phylogenetique-corrige.pdf` reste identique) ; les 6 autres sont parmi les 7 PDF que reprend l'Atelier T394,
  laissés à sa branche : `dm-boucles-while-pyramide.pdf`, `exercices-fonctions.pdf` et `rappels-fonctions.pdf`,
  identiques au moteur de `main`, ne changent que par le pied, et les trois PDF gardés diffèrent déjà de l'un et de
  l'autre moteur (`td-bac-piles-files-2.pdf`, le septième, ne change pas). Chaque recette (pages et ordre,
  `--corrige`, recueil par `pdfunite`, d'après les fiches) est d'abord
  validée en refaisant le PDF publié avec le moteur de `main`, qui le redonne à l'identique en texte et en pixels
  (59 sur 59) ; avec le nouveau moteur, seuls changent le pied (199 pages) et la place de « Ta réponse : »
  (26 pages, la zone de l'étiquette : 21 à 22 mm de large), au même nombre de pages. Au second tour (T451), puis au troisième (T453), sur la
  fusion, les 59 recettes redonnent ces PDF à l'identique (texte, pixels à 100 ppp, liens), et les 27 autres PDF de
  TD faits par le moteur et qu'il ne change pas (recettes tirées des fiches) sont identiques à ce qu'il imprime :
  86 PDF figés de TD sont ainsi ce que donne le moteur publié. Le même jour, T457 publie la remise en page de l'Atelier
  T394 (sept feuilles, pour qu'aucune question ne soit séparée de sa place pour répondre ; consignes imprimées à
  l'infinitif ; l'écran ne change pas), puis les 83 PDF que l'Atelier T454 a refaits pour l'étiquette « COURS-QUIZZ » du
  QR code (les 7 compris) : le Gardien refait lui-même les 92 PDF des recettes (les 59 de T396, les 7 de T394 et les
  26 autres ; les deux recueils par `pdfunite`) avec `charte/imprimer-td.py` de la branche, et l'outil de comparaison
  du Gardien T453 (joint à son rapport, hors du dépôt) les trouve identiques aux PDF de la branche, en texte, en
  pixels à 100 ppp et en liens : **les 92 PDF figés de TD de la bibliothèque sont ce que donne le moteur publié** (les
  7 témoins de `charte/` ne sont pas refaits avec eux ; avec le moteur T459, le PDF du TD pilote l'est, et les quatre
  extraits d'essai qui imprimaient « COURS-QUIZ », des pages figées, sont corrigés au mot près, mesures identiques). Pour une branche qui ne change que la forme, trois
  contrôles s'y ajoutent (outils au rapport T457) : les sources comparées avant et après, balises et mots un à un, en
  version écran (éléments `td-papier-seul` et questions `data-support="papier"` retirés) et en version papier
  (l'inverse, `data-consigne-papier` à la place de sa consigne), la mise en page retirée (`td-cote-a-cote`, `td-col`,
  `data-ensemble`, `data-avec-suivant`, `data-cote`…) : l'écran doit être identique, et le papier ne différer que par
  ce que la branche annonce (ici, les verbes à l'infinitif) ; un remplacement mécanique (« quiz » → « quizz »), relu
  ligne à ligne par une marche simultanée de l'ancienne et de la nouvelle ligne, chaque insertion située (texte
  affiché ou `aria-label` ; une adresse, une classe, un identifiant, une ancre, un `data-*` ou un commentaire est
  refusé), essayé à l'envers sur un témoin faux ; les saisies rejouées sur la même page servie par `main` et par la
  branche, avec le même moteur (T457 : 8 pages, 312 saisies, verdicts et retours identiques). Pour le pilote du
  papier impersonnel (T461, publié par T463 : 13 consignes d'une feuille à l'infinitif), un second contrôle des
  sources remplace chaque consigne par un repère et compare tout le reste à l'octet près (codes et leurs réponses
  `[[…]]`, options et `data-juste`, retours, corrections, attributs, ordre des questions, `data-td-version`), puis
  vérifie qu'un seul mot change dans chaque consigne papier ; l'écran est rejoué à 320, 768 et 1440 px, en clair et
  en obscur, vierge, après de mauvaises saisies et corrigé (horloge figée, `Math.random` à graine fixe) : textes
  identiques dans les 18 cas, captures identiques dans 16 ; les 2 autres (768 px, corrigé, en clair et en obscur)
  diffèrent dans une même bande de 13 px de haut, que l'on retrouve en comparant la page à elle-même (768 px,
  corrigé, en clair) : une capture instable, pas un changement ; le PDF, refait avec le moteur publié, ne change
  que par les 13 lignes des consignes (`pdftotext -layout`, même nombre de lignes par page). Avec le moteur T393, et jusqu'à `mesurer-blancs.py` de T459, la mesure des blancs d'`imprimer-td.py` lit le
  pied : la zone mesurée s'arrête au haut du pied (ou au haut de la marge de 12 mm, quand l'encre de la page touche
  presque le pied), et le nouveau pied commence un peu plus bas ; dans la grille de 1 mm de la mesure, le bas de la
  zone descend de 1 mm sur 177 pages et de 3 mm sur 2 (`arbre-1` p. 1, `dm-poo-pile` p. 1, dont la zone s'arrêtait
  avant à la marge), et sa largeur ne change sur aucun des 57 PDF mesurés ; le blanc du bas compte donc 1 mm de plus
  (2 mm sur ces 2 pages), et cinq alertes naissent du pied seul (densité de 80 à 79 % en page 1 de `dm-premiers-pas`,
  qui perd aussi « Ta réponse : » à la question 8, sans changer de densité ; de 15 à 16 mm de bas en page 4 de
  Golden Sac, 3 de l'Odyssée, 1 de la feuille 3 des arbres et 3 du TD 2 de POO, inchangées au-dessus du pied ;
  au troisième tour, T453, mesures refaites à l'identique). Pour séparer deux effets d'un même moteur, on refait les PDF avec un moteur
  hybride, celui de `main` plus la seule règle à isoler (T451) : le trou de la page 3 de la feuille 1 des arbres
  disparaît parce que « Ta réponse : » n'y est plus imprimé, et non par le pied. La correction se rejoue aussi dans la page elle-même (la saisie et
  « Vérifier » en JavaScript, le moteur de `main` servi à la place de celui de la branche) : 131 pages,
  1 341 questions, 8 268 saisies, aucun verdict ni retour différent (rejoué au second et au troisième tour : de même). Le moteur T459 (21 décembre
  2026 : « Ligne corrigée : » imprimé au lieu de « Écris cette ligne corrigée : », l'étiquette « ERREUR » remontée de
  1,1 mm sur papier, `mesurer-blancs.py` qui ne lit plus le pied d'un TD) a été contrôlé ainsi par T460 : les 92 PDF
  figés de TD refaits avec lui d'après les recettes de T457 (`charte/imprimer-td.py` de la fusion), puis comparés à
  ceux de `main` : 78 identiques en texte, en pixels à 100 ppp et en liens, 14 différents, au même nombre de pages et
  aux mêmes liens, dont le texte ne change que par l'étiquette (27 fois) ; les 14 recettes, rejouées avec le moteur
  de `main`, redonnent les PDF publiés à l'identique (la différence vient du moteur seul) ; `comparer-moteurs.py` :
  13 feuilles publiées changent, aucune de nombre de pages ; 8 268 saisies identiques ; 90 captures d'écran de
  15 feuilles (320, 768 et 1440 px, clair et obscur), identiques d'un moteur à l'autre (deux,
  instables, redonnent la même image à la seconde prise). Les deux essais s'essaient à
  l'envers : `tester-outils.py` avec le `mesurer-blancs.py` d'avant (« le bas de la zone mesurée ne dépend pas du
  pied » échoue) et `tester-moteur.py` avec la feuille de style d'avant (l'étiquette « ERREUR » mord de 6 px sur la
  première ligne du message, contre 1,9 px). Un changement d'outil de mesure se mesure aussi sur les PDF publiés à ce
  moment-là, avec l'ancien et le nouvel outil : sur ceux de `main` `8fa47595` (352 pages), le pied en police du texte
  commence 0,17 mm plus bas que celui en police du code (à 300 ppp), une rangée de plus dans la grille de 1 mm ; le
  nouvel outil compte 1 mm de blanc de moins en bas sur 231 pages (pied de deux noms ou plus), autant sur 120 (pied
  d'un nom), 1 mm de plus sur une ; six alertes « blanc en bas » disparaissent et une alerte de trou revient (page 1
  des rappels sur les fonctions, qui l'avait avec l'ancien pied en police du code) ; sur un PDF fait par LaTeX dont
  le pied est tout entier au-dessus de la marge de 12 mm, ce pied reste mesuré avec la page, et la zone descend de
  2 mm (de 285 à 287 mm). Au second tour (T463, après les corrections du Designer T462), les 14 PDF refaits avec la
  fusion sont identiques à ceux du premier tour (texte, pixels à 100 ppp, liens), et les mesures se refont à
  l'identique ; le nombre de noms du pied, lu page par page et non sur la seule page 1 de chaque PDF, montre que la
  page qui gagne 1 mm a un pied d'un nom (121 pages à pied d'un nom, dont 120 inchangées) : c'est la page 1 de
  `td-bac-processus-3`, dont le code coupé en bas de page descend dans la marge, si près du pied que celui-ci n'est
  reconnu ni par l'ancien outil ni par le nouveau. Un outil qui relie une feuille à son PDF se contrôle sur toutes
  les feuilles, avec l'ancienne et la nouvelle version : `comparer-moteurs.py` de T462 ne relie plus une feuille qu'à
  son PDF et, s'il y en a un, au recueil (5 rattachements changent sur 131 pages, tous justes ; la liste des 14 PDF
  touchés ne change pas, recalculée par `--resume` sur les résultats du premier tour), et l'essai 13 de `tester-outils.py` échoue avec la version d'avant.
  Le moteur T472 (28 décembre 2026 : « Écrire ici les lignes à ajouter. » imprimé au lieu de « Écris ici ce que tu
  ajoutes. », `data-verbe-papier`, et la longueur d'une consigne à deux textes comptée sur son seul texte imprimé) a été
  contrôlé par T477, avec deux moyens de plus, à reprendre à chaque changement du moteur :
  `charte/essais/rejouer-saisies.py`, gardé dans le dépôt, donne les mêmes saisies au moteur de `main` et à celui de la
  copie (131 pages, 1 350 questions, 9 190 saisies, aucune différence ; à l'envers, un moteur qui accepte « zzz » donne
  38 différences sur deux pages) ; et, quand la feuille de style ne change pas, comparer la page que construit chaque
  moteur (`document.documentElement.outerHTML`, une fois chargée, puis après `beforeprint`, horloge et tirages figés)
  montre, sans image, que le rendu est le même : 125 pages identiques, 4 pages publiées où seule change cette phrase, cachée à
  l'écran, et les 2 pages de `charte/` qui emploient le nouvel attribut. Sur papier, 2 feuilles publiées changent
  (`poo-tp` et `dm-poo-itineraire`, page 3, au même nombre de pages ; leurs PDF refaits par T474), et les 92 PDF figés
  de TD sont ce qu'imprime ce moteur, texte et pixels à 100 ppp (66 d'une feuille comparés à la sortie de
  `comparer-moteurs.py --garder`, 23 de plusieurs feuilles et 3 corrigés refaits). Une phrase du mode d'emploi qui dit
  ce que refuse un outil s'essaie aussi, cas par cas.
  Le moteur T510 (28 décembre 2026 : quand la réponse est une commande Linux, un `/` de trop et un mot collé à une chaîne
  entre guillemets sont refusés) a été contrôlé par T511. Le rendu ne change pas : page construite identique sur les 131
  pages, à l'écran comme après `beforeprint`, 0 feuille sur 131 différente sur papier (`comparer-moteurs.py`), trois PDF
  publiés refaits à l'identique. Les verdicts : 9 576 saisies jouées dans les pages, 163 différences, toutes sur
  « Commandes Linux » de première et sur la page d'essais ; 110 527 saisies de plus hors du navigateur (la fonction `egal`
  de chaque moteur chargée dans Node), 2 908 verdicts changés, relus par un juge écrit à part (mots lus par `shlex`,
  chemins résolus dans l'arborescence de l'énoncé). Le juge ne suffit pas : un échantillon de chaque famille, écrit à la
  main (217 commandes, sans `sudo`, dans un dossier jetable ; `kill` sur un processus lancé pour l'essai), a été exécuté
  par un vrai `bash`, et lui seul a montré deux écritures absurdes que Linux exécute et que le moteur refuse désormais :
  `grep password </ L.txt` (l'entrée est branchée sur le dossier `/`, et `grep`, qui a son fichier, ne la lit pas) et
  `kill -9 --/ 450` (une erreur s'affiche, puis le processus s'arrête).
  Le moteur T514 (le même jour : une option de `kill` écrite après le numéro, `kill 450 -KILL`, est refusée) a été contrôlé
  par T515 : page construite identique sur les 131 pages ; 11 421 saisies jouées dans ces pages, aucune différence ; hors du
  navigateur, 142 841 saisies, dont toutes les permutations des mots d'une réponse (six mots au plus) : dans les feuilles, dix
  verdicts changent, de juste à faux, tous à la question 36 de « Commandes Linux » de terminale. Chacune de ces dix écritures a
  été lancée par `bash`, dans un espace de processus à part (`unshare --pid`), sur un programme qui note chaque signal TERM
  qu'il reçoit et continue : `kill 450 -KILL` affiche une erreur et envoie TERM, jamais KILL.
  Le 14 décembre 2026
  (moteur T268, T326 et T331, feuilles T329 et T334, publiés par T340), 82 PDF figés de TD avaient été faits avec le
  moteur publié (feuilles, recueils `arbre.pdf` et `abr.pdf`, corrigés des arbres et de l'arbre
  phylogénétique) : T340 a rejoué les 83 PDF de la branche (`charte/imprimer-td.py`, ou `pdfunite` pour un recueil, ou
  `--corrige`), tous identiques en texte et en pixels, page par page, puis a rendu publics leurs liens locaux (voir
  plus bas) ; `tp-pygame-attrape-objets.pdf` était resté tel qu'avant, sa question 29 se séparant de sa ligne de réponse
  avec ce moteur (corrigé dans la page et refait le 21 décembre 2026, T457). Ce qui suit dit comment on comparait un
  PDF de TD qui n'avait pas encore été refait (depuis le 21 décembre 2026, ils le sont tous). Du 24 novembre 2026 (T123d, puis T123e : questions courtes en tableau, cases à la mesure de la
  réponse, codes coupables, robot à côté de sa grille) au 14 décembre, aucun PDF de TD publié n'était fait avec le
  moteur publié : la feuille régénérée par `charte/imprimer-td.py` en différait. Pour un PDF pas encore refait, on comparait le PDF publié au PDF régénéré avec le
  moteur de `0b44455` (`assets/td-en-ligne.js` et `.css` de ce commit ; `charte/imprimer-td.py` de `main` imprime de même) : au 24 novembre, 77 PDF sur 85 lui
  étaient identiques en texte et en pages (dont les 8 des TD type bac publiés le 24/11) ; les 8 autres (`golden-sac`,
  `dm-cryptographie`, `exercices-liste-ou-dictionnaire`, `dm-conversion-binaire-liste`, `dm-poo-fraction`, `dm-poo-itineraire`,
  `dm-recherche-lineaire-dict`, `dm-trouver-max`) n'avaient pas encore eu leur passe finale et se comparaient au moteur d'avant le
  21 novembre au soir ; ou on contrôle le fond seul (réponses, questions, pages). Sauf `golden-sac` et `dm-cryptographie`,
  refaits le 14 décembre 2026 (T310, publiée par T312) avec le moteur publié ce jour-là : ils se comparent à
  `charte/imprimer-td.py` de `main` (4 et 5 pages, comme avant ; leur ligne « Code source sur GitHub », en fin de feuille,
  écrit l'adresse du dépôt en entier, et ni elle ni la licence ne sont plus des liens cliquables : il n'y reste qu'un
  lien, vers le cours-quizz ; refaits le 15 décembre 2026 par T369, ils ont retrouvé ces deux liens). Leurs pages étaient moins pleines qu'avec l'ancien moteur ; la page de `main` d'avant T310,
  imprimée avec le moteur de `main`, donnait les mêmes mesures et le même lien unique : ces deux changements venaient du
  moteur. Golden Sac est recomposé depuis le 15 décembre 2026 ; la remise en page papier du DM de cryptographie
  (5 pages) reste une suite. Le moteur du 1er décembre 2026
  (T177) change encore l'impression de toutes les feuilles (cases de « Je sais… », lignes d'écriture, choix, deux
  lignes pour une réponse longue) : les PDF figés n'ont alors pas été régénérés (plus de 10 auraient changé ; la liste
  est au rapport du Gardien T181), et chaque feuille garde son nombre de pages. Quand seul l'en-tête d'une page change
  (un nombre de questions faux, T212), ou quelques mots d'une consigne imprimée (T226 : la question 3 des conversions
  OSPF ne dit plus « arrondi à l'entier supérieur »), le PDF figé se refait avec le moteur qui l'a fait : depuis le
  21 décembre 2026, celui de `main` (avant, une copie de `0b44455`, où l'on posait la page corrigée). On vérifie
  d'abord que ce moteur refait à l'identique le PDF publié avec la page de `main`, puis on le refait avec la page
  corrigée : seule la zone changée diffère (comparé au pixel près, page par page). Deux questions à trous (`td-bac-processus` feuille 2 q11,
  `rappels-morpion` q11 ; T225) exécutent le code rempli avec un préambule caché qui lance des appels juste après le
  code de l'élève (`sys.setprofile`), en attendant des tests cachés pour les trous dans le moteur : on les rejoue
  dans une même page, à la suite (combinaisons fausses puis justes, puis une autre question exécutée par Python),
  avec et sans Python (sans connexion, le moteur juge case par case, comme avant). Le moteur coupe chaque réponse
  acceptée à chaque barre « | » (`data-reponse`, cases `[[…]]`) : une barre voulue comme texte en fait plusieurs
  réponses, dont chaque morceau seul (T226, TD type bac SQL 2, q1) ; une ligne de résultat se compare plutôt en
  liste (`data-comparer="liste"`), et `nsi-terminale/fichiers/td-bac-sql-2/source/barres_dans_reponses.py` (T232)
  cherche ces barres dans toutes les pages de TD (chaque soupçon est à relire). L'en-tête d'une feuille annonce le
  nombre de questions et de bonus que compte la jauge du moteur (« Avancement : 0 sur N · bonus 0 sur M ») :
  `nsi-premiere/fichiers/bases-python/source/entetes_td.py` (T234) les compare, page par page, dans Chromium ;
  l'en-tête des feuilles 2 et suivantes ne s'imprime pas dans le PDF d'un TD à plusieurs feuilles. Un « trouve
  l'erreur » d'indentation (`IndentationError`, `TabError`) : une réponse déclarée avec son retrait exige ce retrait
  (une tabulation vaut 4 espaces ; 2 ou 8 espaces sont refusés, comme dans les TD Python de première) ; sans retrait,
  tout retrait valide passe, mais le corrigé imprimé (`tdCorrige`) montrerait la ligne fautive (T237).
  Une case à trous, et une réponse courte comparée en code (`data-comparer="code"`), tiennent compte des majuscules :
  un mot que la consigne fait écrire quand il n'y a rien (« écris `rien` », « `aucun` ») y est refusé avec une
  majuscule tant que ni `data-tolerer="casse"` ni ses variantes (« aucun|Aucun ») ne sont déclarées, et une case
  laissée vide n'est pas lue comme « rien » (T249, T252 : arbres binaires, feuille 1, q6 et q8b). Quand les autres
  cases de la question attendent des noms Python (`stop`, `a`, `i`, `cube`), les variantes se déclarent dans la case
  (`[[aucun|Aucun|AUCUN|…]]`), et non par `data-tolerer="casse"`, qui ferait accepter `Stop` ou `A` (T253, T254 :
  exercices sur les fonctions de première, q1 et q2 ; Golden Sac, feuille 2, q4, la question 18 depuis T310, où `none`
  reste refusé : la réponse y est la valeur que renvoie Python). À l'inverse, dans les deux tableaux de la feuille 1 de
  Golden Sac (q12 et q13 ; T310), les autres cases sont des noms d'objets et des nombres : la casse y est tolérée pour
  toute la question, et « Non », « Non. » sont déclarés pour le prix `None` (essayé par T312 dans Chromium : « none »,
  « NON », « non. » acceptés ; « Oui », « 0 », « N », « No », « Non, » et une case vide refusés).
  `nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/chercher-mots-vides.py` (T249) cherche ce défaut
  dans toutes les pages de TD quand le mot suit le verbe (« écris `aucun` ») ; il ne voit ni « écris ses variables
  locales (`aucune` s'il n'y en a pas) », ni une réponse « rien » qu'aucune consigne n'annonce : chaque soupçon est
  à relire, et ces deux cas se cherchent à la main. Le 2 décembre 2026, après T254, il ne trouve plus aucun défaut
  (132 pages).
  Le recueil d'un TD dont chaque feuille fait une séance (`arbre.pdf`, `abr.pdf` des arbres binaires) met bout à bout
  les PDF de ses feuilles (`pdfunite arbre-1.pdf arbre-2.pdf arbre-3.pdf arbre.pdf`) : chaque feuille y garde « Nom et
  prénom », son pied de page et sa ligne « Code source » ; on le compare page à page à cette mise bout à bout.
  `imprimer-td.py`, avec plusieurs adresses, fait au contraire un PDF d'un seul tenant, avec « Nom et prénom » une
  seule fois (T256, T258). Un corrigé réuni (`--corrige`) se compare à sa version publiée : il garde son nombre de
  pages, ou la fiche change dans la même publication. Depuis le 14 décembre 2026 (moteur T268 et T331, publié par
  T340), les bonus portent **le coffre**, choisi par l'enseignant le 7/12, et ★ ne marque plus que « À retenir » : le
  moteur pose la légende (`<span class="td-legende-bonus"></span>` devient « Question marquée [coffre] : en plus, pour
  aller plus loin. », et une légende déjà écrite avec ★ est convertie), le coffre à côté du numéro d'une question
  `data-bonus` (la pastille « [coffre] bonus » à l'écran ; sur papier, « bonus » en toutes lettres à côté du coffre
  quand la feuille n'a pas de légende), dans le corrigé compact et en tête de « Pour aller plus loin » ; il convertit
  tout ★ écrit pour un bonus (« N bonus ★ » d'un en-tête, ★ d'une question `data-bonus` ou de « Pour aller plus
  loin »). On compare la légende à chaque coffre, à l'écran et sur papier (avant le coffre, T262 et T266 : « ★ : en
  plus » était faux, le premier ★ qui suit étant le titre « ★ À RETENIR »), puis on lance
  `charte/tester-moteur.py --etoiles`, qui vérifie sur toutes les pages de TD, à l'écran et sur papier, qu'aucun ★
  ne désigne un bonus, qu'aucun coffre n'est dans « À retenir » et que chaque « À retenir » garde son ★, et qui liste
  les ★ restants à relire (14 décembre 2026 : 110 coffres sur 132 pages ; un ★ restant, « c) ★ » de la question m10
  de `seance-revision-eleves-2.html`, marque de difficulté sans légende, à décider par l'Atelier). Pour essayer une question « Écris
  le programme » quand Python ne se charge pas depuis jsDelivr (injoignable depuis les sessions le 2 et le 3/12) : le paquet npm
  `pyodide@0.29.3` (registry.npmjs.org) contient `pyodide.js` et les fichiers qu'il charge ; servi en local par un
  petit serveur qui ajoute l'en-tête
  `Access-Control-Allow-Origin`, il se déclare par `add_init_script` (`window.TD_PYODIDE`, jamais dans la page),
  comme dit `charte/gabarit-td/LISEZMOI.md` (T258 : la question 20 de la feuille 1 des arbres, jugée par
  Python 3.13 : trois réponses justes acceptées, cinq fausses refusées avec leur message). Sur une page de TD,
  `pages_depot.py --contrastes` mesure à 1:1 le numéro blanc d'une pastille de question, et parfois le texte d'un
  bouton « Vérifier », avant comme après une branche, alors que les pixels de la capture donnent 18,9:1 (chiffre
  blanc sur pastille presque noire, feuille 1 des arbres, 3/12) : un numéro ou un bouton nouveau y est donc signalé
  comme nouveau, et on le regarde sur la capture. Deux branches d'une même ressource qui touchent ses scripts de
  contrôle (T267 : les feuilles 2 et 3 des arbres, puis les feuilles ABR) : la seconde se fusionne sur le `main` qui
  contient déjà la première ; un conflit fait de deux blocs juxtaposés (deux contrôles du pas vertical dans
  `dessiner-arbres.py`) se résout en gardant les deux, puis on rejoue les scripts (aucune page ne doit changer) ; un
  nombre que le LISEZMOI de la ressource donne pour un script (« `verifier.py` recalcule 275 réponses ») se refait sur
  la fusion, car aucune des deux branches ne compte les ajouts de l'autre. Pour trouver une réponse imprimée ailleurs sur la
  même feuille (C21), on cherche la première réponse acceptée de chaque question courte et de chaque case dans le texte
  du PDF vierge (`pdftotext`) ; chaque occurrence se relit : un « À retenir » peut la contenir sans la donner, une
  consigne non (T267 : la consigne de la question 90 de la feuille 3 donne les deux cases de la question 81).
  Les cinq feuilles des arbres ont depuis leur propre recherche (T269, publiée le 14 décembre 2026 par T306),
  `nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/reponses-ailleurs.py`, qui lit les pages
  elles-mêmes (consignes, retours, coups de pouce, options, codes, exemples résolus, « À retenir », « Je sais… ») ;
  chacune de ses occurrences (91 le 14 décembre 2026) se relit, comme celles du PDF. Une réponse qui est un nœud
  (« de quel nœud devient-il l'enfant ? ») accepte les écritures que pose `source/ecritures-enfant.py`
  (`data-avant`, `data-unite`) : on les essaie dans Chromium avec des écritures que l'Atelier n'a pas listées (T306,
  question 6 d'ABR 1 : 41 écritures justes sur 53 acceptées, contre 17 avant la branche ; aucune du mauvais côté).
  Chaque PDF qu'une branche refait se compare à celui qu'imprime `charte/imprimer-td.py` sur la fusion, et chaque
  recueil à la mise bout à bout (`pdfunite`) : même texte (`pdftotext`) et mêmes pixels, page par page
  (`pdftoppm`). Pour essayer `data-td-version` (une question réussie sur la page de `main`, puis la page de la
  fusion à la même adresse, dans le même navigateur), le serveur local ne doit jamais répondre « 304 » : les deux
  copies n'ont pas les mêmes dates de fichiers, et le navigateur garderait la page de `main` (T306 : sans cette
  précaution, l'essai dit à tort que la version montée ne remet pas l'avancement à zéro).
  `impression.py` (étape 6 de `controler.py`) imprimait sans l'événement `beforeprint` : sur une page de TD, l'éditeur
  d'une question « Écris le programme » dont le code de départ n'est pas imprimé (`data-depart-papier="non"`) restait
  alors en place, invisible, et y était dit « trop large » (T267, puis T306 : feuille ABR 2, question 71,
  `pre.td-ed-rendu`, 20 px de trop à 1200 px ; étape 6 rouge, avant comme après la branche). Depuis T306
  (14 décembre 2026), il déclenche `beforeprint` avant de mesurer et d'imprimer, puis `afterprint`, comme
  l'impression réelle : la feuille ABR 2 n'y dépasse plus, et un bloc vraiment trop large reste signalé (cas
  ajouté à `tests/test_outils.py`). Pour un TD, `imprimer-td.py` (rien hors de la page) fait toujours foi.
  `imprimer-td.py` sert la page en local : un lien relatif de la
  feuille (un programme à télécharger, une autre feuille) devient dans le PDF une adresse `127.0.0.1` (6 PDF publiés
  en avaient une le 1er décembre 2026), et un PDF refait la reprend même si le PDF publié avait été corrigé (T340 :
  `td-tp-tri.pdf`) ; on la remplace par l'adresse publique (`qpdf --qdf`, puis `fix-qdf`), texte et pixels
  inchangés, page par page, et `pdfinfo -url` ne montre plus aucune adresse `127.0.0.1` (T340, 14 décembre 2026 :
  8 liens dans 5 PDF). La source du défaut est un lien relatif de la page, que la règle des PDF interdit (tout lien
  y est une adresse complète). Depuis le 15 décembre 2026 (T368 ; décision de l'enseignant « Rétablir les liens »),
  `imprimer-td.py` récrit avant d'imprimer chaque lien vers le site local en adresse publique
  (`https://babash.github.io/Babash-NSI-SNT/…`, avec une « Attention » si le fichier visé n'est pas dans le dépôt),
  pose un lien vers la licence (`https://creativecommons.org/licenses/by-sa/4.0/deed.fr`) sur « CC BY-SA 4.0 », au
  pied de chaque page (une annotation du PDF : texte et image inchangés), et efface et refuse un PDF qui garde un lien
  local ; la ligne « Code source sur GitHub » de fin de feuille est un vrai lien, qui écrit son adresse en entier, aussi
  avec « Imprimer la feuille » du navigateur, dont le pied (posé par `@page`) reste sans lien vers la licence (essayé par
  T373). `liens_pdf.py` (T373) relit ces liens dans un PDF, sans navigateur :
  `python3 -I .github/gardien/liens_pdf.py --diff origin/main...origin/<branche>` (ou des PDF nommés) dit, pour chaque
  PDF, si la licence est liée sur chaque page et vers CC BY-SA 4.0, si l'adresse du code source existe dans le dépôt et
  est imprimée telle quelle, si chaque lien vers le site vise un fichier du dépôt, et s'il reste un lien local ou
  relatif, ou une ancienne adresse de dépôt (`scripts/depots-renommes/`) ; il ne vérifie pas les autres adresses
  (`babash.github.io` est injoignable depuis les sessions : « Vérifier le site » les contrôle en ligne). Le
  15 décembre 2026 : 89 PDF, 338 pages liées, 0 défaut ; le 21 décembre 2026, les 58 PDF refaits avec le moteur
  T393 : 215 pages liées, 0 défaut ; le même jour (T457), les 83 PDF refaits pour « COURS-QUIZZ » : 320 pages liées,
  0 défaut. `ordonnancement.pdf`, le cours (imprimé par Chromium, sans le moteur des TD), gardait un lien vers
  l'adresse locale de son impression (127.0.0.1) : le Bibliothécaire T398 l'a réécrit vers l'adresse publique, texte
  et pixels inchangés. Depuis le 28 décembre 2026 (T474, publié par T477), la page écrit aussi l'adresse de son code
  source, en entier, au pied de sa dernière page, sur papier seulement : 0 défaut. Depuis le même jour (T483, publié par
  T485), `imprimer-td.py --document` refait ce PDF sans aucun geste à la main : il imprime le texte en Inter et le code
  en DejaVu Sans Mono, deux polices du dépôt (`assets/fonts/`), même si la page demande Roboto et que la machine l'a, et
  pose l'auteur et la licence dans les informations du PDF. Les cinq documents de `nsi-terminale/fichiers/architecture-os/`
  sortent ainsi comme leur PDF publié (texte, place de chaque mot, pixels à 300 ppp, polices, liens : T501), même
  sur une machine réduite à une seule police (un réglage qui ne nomme qu'un dossier de polices, donné dans
  `FONTCONFIG_FILE`), où l'outil d'avant donnait un autre `ordonnancement.pdf`. L'outil refuse, sans écrire de PDF, une page dont un
  caractère sortirait dans une police de la machine : 8 des 21 pages du site faites sans le moteur qui ont un PDF du même
  nom (« → », « ★ » ou « ☐ » absents de la police que la page embarque, un emoji).
  Depuis T489 (28 décembre 2026, publié par T491), il relit aussi le nom des polices dans le PDF qu'il vient de faire et
  refuse celle que la page ne charge pas : le texte d'une image SVG, d'un `iframe` ou d'une zone de saisie est ainsi
  contrôlé, et le PDF déjà en place reste intact après un refus. Sans balise `<meta name="author">`, il pose les deux noms
  d'une page écrite à deux (`controle-systeme-exploitation`, en SNT). Quatre points restent à regarder à la main (au
  28 décembre 2026, aucun des 21 documents n'est dans les trois premiers cas). (1) Un texte qui n'a plus de police dans
  le PDF, parce que Chromium l'imprime en image ou en tracés (`canvas`, filtre, motif, texte d'un masque, image SVG
  répétée en fond, perspective) : on regarde la page. (2) Dans une image SVG ou un `iframe`, une police variable de la machine qui a le nom
  d'une police de la page (Roboto, que sept pages embarquent et que la machine des sessions a) : l'outil prend l'une pour
  l'autre, et écrit le PDF. (3) L'auteur, quand le crédit ne s'écrit pas « … et Prénom Nom » ou « …, Prénom Nom » : après
  « avec », « / » ou « et par », le second nom manque ; « …, relu par Prénom Nom » ne donne que ce nom-là ; un lieu passe
  pour un nom (« …, Mayotte ») ; une page dont le site n'héberge qu'une copie (`snt-escape-game-enigmes`) recevrait le nom
  du site : on relit l'auteur que l'outil affiche ; la balise, elle, l'emporte toujours. (4) Une page que son propre
  script met en pages, comme les trois corrigés `controle-notions-*` : il mesure le texte au chargement, avec les polices
  de la machine, avant que l'outil pose les siennes. Ces corrigés sortent bien sur la machine des sessions, qui a Inter ;
  sur la machine réduite à une seule police, l'outil écrit, sans le dire, trois PDF sans pied sur deux pages, dont deux
  coupent une explication en bas de page.
  Un document qui n'imprime pas l'adresse de son code source compte un défaut dans `liens_pdf.py` : au matin du
  28 décembre 2026 (T477), les quatre autres du même dossier (`architecture-materielle`, `os-fiche`,
  `os-fiche-corrige`, `commandes-terminale-corrige`). Ils l'impriment depuis le même jour (T498, publié par T501), et les
  cinq documents portent « conçu avec l'aide de l'IA » au pied de chaque page, à l'écran et sur papier. Un changement du
  seul pied de page se contrôle en trois temps : hors des `<footer>` et des lignes de style ajoutées, la page est
  identique à l'octet près ; dans le PDF, chaque mot hors du pied garde sa place (`pdftotext -bbox`) et les pixels ne
  changent que dans la bande du pied ; le PDF que le Gardien refait avec `--document` est celui de la branche. Une page
  de hauteur fixe (`.page`, 297 mm) n'a pas toujours la place d'une ligne de plus : dans les deux fiches sur le système
  d'exploitation, celle de l'adresse se pose sous le pied, dans la marge du bas (l'encre finit à 288 mm du haut de la
  feuille, contre 292 mm dans un TD).
  Un TD nouveau, lui, se contrôle avec les outils de `main`,
  dont `imprimer-td.py`, qui signale chaque réponse à l'étroit sur papier (T123e) ; `bandeau_td.py` mesure le bandeau d'une page à seize largeurs d'écran et
  sur papier (rien de coupé, rien de recouvert) ; `qcu_forme.py` dit si la bonne option d'un choix
  unique se repère à sa forme, la consigne étant qu'elle ne le soit jamais : un TD est à revoir quand
  elle est nettement la plus longue (10 % de plus que chacune des autres) dans au moins la moitié de
  ses QCU, et l'outil signale aussi, à relire, une bonne option seule avec du code, du gras ou un
  point final, ou au premier mot à part ;
- `recopier.py` (T353) lit l'énoncé de chaque page de TD (consignes, texte du sujet entre les questions,
  `data-consigne-papier`) et signale « recopi… » ou « reprodui… » près d'un « compl… », et « sur la (votre,
  ta) copie » : la décision de l'enseignant du 7/12 (C22) veut « Compléter », jamais « recopier et
  compléter », et plus de « sur la copie » ; hors champ : les contrôles de terminale (`cc-term-*`), les
  essais du moteur, l'en-tête, le pied, les textes d'écran seuls (« Sur la copie, on rédige… Ici,
  choisis… »), les coups de pouce, retours, corrections, options et le code. Depuis le 28 décembre 2026
  (T477), un bloc qui a deux textes (`data-consigne-papier`, ou `data-verbe-papier` autour d'un mot) est lu
  deux fois, avec les mots de l'écran, puis avec ceux du papier, et la ligne signalée dit lequel : « (à
  l'écran) » ou « (sur papier) ». Au 14/12 : 0 sur 131 pages (49 sur `main` avant la publication de T350) ;
- `td_papier.py` (T124) cherche dans la source d'un TD ce qui ferait voir une réponse, à l'écran
  ou sur papier, sans qu'elle soit un texte caché (que cherchent `imprimer-td.py` et le contrôle des
  PDF) : une balise de question cassée (un attribut inséré dans la valeur d'un autre, dont la fin
  s'affiche alors en clair), une variante papier qui recopie un code à compléter avec ses réponses
  (`[[…]]`), une réponse attendue ou des options dans une question papier ; une question papier « à
  trous » (`data-type="trous"`, C22) n'est pas signalée pour ses `[[…]]` : le moteur imprime une case
  vide à leur place, et `imprimer-td.py` vérifie que le PDF reste vierge (T353) ;
- `zones.py` situe les différences de rendu entre avant et après, pour vérifier par exemple
  qu'un changement se limite au pied de page ; `contraste_zone.py` donne le contraste le plus
  faible d'une zone de la page, le pied de page par défaut ;
- `texte_rendu.py` montre les textes et les liens affichés qu'une branche ajoute ou retire,
  page par page, sans lire le code ;
- `annexes_code_source.py` liste les fiches qui ont un dépôt sans le donner en
  « Code source » ; `chemins_readme.py` vérifie que les chemins cités dans un README existent.

Un contrôle en LaTeX (la plupart des dossiers `cc-*`, dont le sous-dossier `source` garde le LaTeX)
n'a pas de page en ligne : on le contrôle en recompilant ses sources, sur la branche et sur `main`
(`latexmk -pdf`, comme le dit le `LISEZMOI.md` de ce sous-dossier), avec le paquet
`texlive-lang-french`, le français de babel, à vérifier et au besoin à installer dans chaque session :
sans lui, la compilation échoue mais peut laisser un PDF faux (voir [Recompiler un document
LaTeX](ORGANISATION.md#recompiler-un-document-latex)). Chaque PDF
que change la branche doit être celui que donne sa source (pour T458 et T471 : identique octet pour octet, à
ses dates et à son identifiant `ID` près) ; puis on compare la version de `main` et celle de la
branche, page par page : le texte (`pdftotext -layout` : nombre de pages, lignes de chaque page,
première et dernière ligne, lignes changées), les pixels (`pdftoppm` : seules les lignes changées
bougent), et chaque page touchée regardée en image (T458, 21 décembre 2026 : le pilote des consignes
impersonnelles, `cc-prem-types-construits`, sujet de 4 pages et corrigé de 8, aux mêmes coupures).
`liens_pdf.py` est l'outil des PDF de TD : un contrôle en LaTeX n'a ni licence liée ni ligne
« Code source sur GitHub », et l'outil y signale ces deux manques, sur `main` comme sur la branche.

Depuis le 7 décembre 2026 (H01), `homogeneite.py` fait l'inventaire de la tâche hebdomadaire
« Homogénéisation ». Dans le texte affiché du site et des dépôts `quizz-nsi` et `fiches-nsi` (jamais
dans le code, les scripts, les attributs ni les réponses), il compte, par dépôt et par type de
fichier, les écarts de forme (guillemets et espaces insécables, apostrophes, points de suspension,
majuscules sans accent, numéros de chapitre…) et, avec `--noms`, les variantes écrites du nom de
chaque collection, application ou notion (par exemple, pour les Fiches de révision NSI, leur ancien
nom et le nom de leur dépôt) :
`python3 -I .github/gardien/homogeneite.py --depot site=. --depot quizz-nsi=<copie> --depot fiches-nsi=<copie> --noms`
(`--titres`, `--exemples N`, `--json` : voir `--help`). Il ne modifie rien, et son code de sortie est 0
quels que soient les écarts : c'est un inventaire, pas un contrôle. Les fichiers construits de la
bibliothèque (`donnees/bibliotheque*.json`), qui recopient les fiches, ne sont pas comptés. Les
chiffres de chaque passage sont suivis dans `coordination/homogeneisation.md` du projet.
Un lot qui ne change que le titre d'onglet (`<title>`) de pages publiées (T479, 28 décembre 2026,
38 pages) se contrôle en trois temps : hors du `<title>` de son `<head>`, chaque fichier est identique
à l'octet près ; Chromium construit la même page, à l'écran puis après `beforeprint`, et seul
`document.title` change ; la bibliothèque construite garde les mêmes textes (elle n'indexe pas le
`<head>`). Le titre enregistré dans un PDF imprimé par Chromium vient du `<title>` : il ne change que
le jour où le PDF est refait, et le texte et l'image restent alors les mêmes (cinq PDF essayés).
Un lot de dates des fiches (`dates.modification`, avec parfois une note ou un crédit : T469, T482, T492) se contrôle
par script : champ par champ, rien d'autre ne change, ni dans les fiches, ni dans la bibliothèque construite (sa date
de construction mise à part) ; et la liste des fiches se recalcule depuis les fichiers publiés qui ont changé
(`git diff --name-only`), rapportés aux documents que cite chaque fiche, par leur chemin (`fichier`) ou par leur
adresse sur le site (`url`) : sans les adresses, les TD type bac et les QCM Pronote manqueraient. Un crédit qui dit
où se trouve une mention se vérifie sur la page et sur chaque page du PDF.
Une suite de mise en page sur des feuilles publiées (T487, publiée par T488, 28 décembre 2026 : quatre feuilles
des TD type bac) garde le même moteur : on sert donc la page de `main` et celle de la branche, et on compare les
sources balise par balise (mêmes mots, dans le même ordre ; ne changent que les balises et les attributs annoncés),
puis la page que construit Chromium, à l'écran et après `beforeprint`, et les mêmes saisies sur les deux pages
(1 344, puis 22 avec Python chargé dans la page : sans lui, une question à trous `data-execution="oui"` n'est jugée
que case par case). Pour l'avancement, on sert l'ancienne page, puis la nouvelle, à la même adresse : tant que
`data-td-version` ne monte pas, une question réussie le reste. À regarder sur le papier : avec
`data-trous-papier="reponse"`, la largeur de chaque case suit la longueur de sa réponse, ce qui peut en dire une
partie (graphes, feuille 1, question 7 : le nombre d'amis) ; `data-largeur` sur la question donne à toutes ses cases
la même largeur.
Une feuille recomposée (« Les variables », T476, T481 et T490, publiée par T493 le 28 décembre 2026) se contrôle comme
une feuille nouvelle, valeurs comprises : le Gardien (T486) recalcule chaque réponse avec son propre script, sans celui
de l'Atelier ; il refait le PDF avec le moteur publié (texte, pixels, liens) ; il ouvre l'échelle d'aide pour chaque
mauvaise réponse et y cherche une réponse donnée ; il joue, sur la page de `main` et sur celle de la fusion, des
saisies que l'Atelier n'a pas listées. C'est là que se voit un défaut qu'aucun outil ne signale : une case qui
n'affiche plus le nom de la variable (« ligne 1 : » au lieu de « PI = ») doit accepter la réponse écrite avec ce
nom (« PI = 3.1415 », « PI vaut 3.1415 »), déclarée comme une autre réponse permise ; `data-largeur` garde alors la
largeur des cases à l'écran, que cette réponse plus longue agrandirait, et le papier ne change pas (il suit la
première réponse permise). Un correctif qui n'ajoute que des écritures permises se contrôle en les relisant toutes par
script (T493) : sans `data-tolerer`, une case se compare à l'identique, à la forme des guillemets et aux espaces près
(hors d'une chaîne) ; on confronte donc chaque écriture au nom et à la valeur que donne l'exécution du programme de
la page, et chaque liste de noms de `data-unite` (« 3 (a, b, c) ») aux variables de ce programme ; le reste de la page
doit être identique à la version déjà contrôlée. Le navigateur sert ensuite aux réponses fausses proches et à ce que
dit la page.
Quand la page entière porte `data-trous-papier="reponse"`, `data-largeur` ne règle que l'écran : il faut
`data-trous-papier="commune"` sur la question pour que ses cases aient toutes la même largeur sur papier (« True » et
« False » ne se devinent plus à leur case).
Une feuille dont les réponses sont des commandes (« Commandes Linux » de première, T494, T496 et T504, contrôlée par T500,
publiée par T507 le 28 décembre 2026) se contrôle avec Linux pour arbitre. Ce que la page affirme (exemples, retours,
corrections) s'exécute une fois, aux vrais chemins et avec de vrais comptes, dans un espace de montage privé
(`unshare -m`, `/home` en mémoire). Les saisies, elles, ne s'exécutent pas : des milliers de commandes déformées au
hasard, certaines avec `sudo`, n'ont rien à faire sur la machine. Un modèle en Python (l'arborescence de la feuille, les
mots lus comme le shell, les chemins résolus un dossier après l'autre) donne leur verdict ; il se valide d'abord sur des
verdicts réels de Linux (165, sans vrai écart). 3 318 saisies ont été jouées dans la page de `main` et dans celle de la
branche : 270 réponses fausses que `main` acceptait, surtout pour une majuscule de trop, y sont refusées. Deux
réponses fausses y restaient acceptées, un `/` final après un nom de fichier (`L.txt/`) et un guillemet fermant collé au
mot suivant (`grep "password"L.txt`) : le moteur T510 les refuse depuis le même jour (plus haut).
Une espace insécable n'empêche une commande de se couper que si la colonne est assez large : sinon, avec
`overflow-wrap: anywhere`, la coupure passe au milieu d'un mot (« cat notes.c », puis « sv » : 15 commandes du corrigé à
390 px, contre 3 dans la version d'avant). On mesure donc les coupures dans chaque page de la ressource, corrigé compris,
aux largeurs de téléphone, avec les polices de la session puis avec celles que la page demande (Fira Code et Roboto,
tirées de leurs paquets npm `@fontsource`, servies par `commun.polices`). Dans le corrigé publié, sous 768 px, chaque
ligne d'un tableau devient un cadre (la commande, son action, son exemple) : aucune commande des tableaux n'est coupée,
de 320 à 1440 px, et le papier ne change pas.
Sa jumelle de terminale (T502, T505, T508 et T513, contrôlée par T512, publiée par T515 le même jour) se contrôle de même, avec quatre précautions
de plus. Son script `verifier.py` arrête des processus : on le lit avant de le lancer, puis on le lance dans un espace isolé
(`unshare --pid --mount --net`) à côté de processus témoins, dont un du même nom, qui doivent rester en vie. Une réponse juste dans
un ordre peut être fausse dans un autre : on permute les mots de chaque réponse écrite, et l'on essaie dans Linux, un par un, les
ordres que la page accepte en plus.
« kill 450 -KILL » était ainsi accepté à la question 36 : le moteur T514 le refuse (plus haut). Une réponse qui commence par `sudo`
s'essaie aussi, avec un compte fictif et `/etc` recouvert en mémoire : « sudo passwd », accepté d'abord à la question 18, change le
mot de passe de `root` ; il est refusé, avec un retour qui le dit, et « sudo passwd nsi » est accepté.
La place pour écrire se compare case par case, dans le PDF publié et dans celui de la branche (`pdfplumber`) : les 24 cases
« Action » gagnent de 15 à 76 % de surface, même les treize qui sont moins larges, car on y écrit sur deux lignes.
Enfin, les 24 premiers numéros du papier sont écrits à la main dans des tableaux : `charte/numeroter-feuilles.py` les compte depuis
T514 (avant, il voulait renuméroter ces deux feuilles). Il s'essaie à l'envers, sur des copies : premier numéro d'une feuille faux,
premier numéro sur papier faux, question ajoutée, ligne de tableau mal numérotée. Il le dit chaque fois ; dans le dernier cas, il
n'écrit rien dans ce TD.
Un dessin se contrôle comme une phrase : dans le cours sur les processus, aucune des quatre flèches du graphe
d'allocation ne disait ce que dit le texte, et le dessin n'avait pas de cycle, alors que sa légende en lisait un ; aucun
outil ne le signalait (vu par T501, corrigé par T506, publié par T507 le 28 décembre 2026). On lit la place de chaque
légende, la ressource en face et le sens de sa flèche, on en tire un graphe, et on le compare à celui que donnent les
phrases de la page, puis à la convention des autres ressources (une demande va du processus vers la ressource ; une
ressource allouée pointe vers son processus) : à chaque largeur d'écran, car à 320 px P2 passait sous les ressources, et
dans le PDF (`pdftotext -bbox`).

Depuis le 14 décembre 2026 (T305, T308), les consignes des agents ont deux niveaux : `CLAUDE.md`, le
socle ; un résumé d'une page par domaine (`.claude/consignes/<domaine>.md`) ; le détail
(`.claude/consignes/detail/`), qui garde les mots de l'enseignant ; et la table
`.claude/consignes/correspondance.md`, qui dit où est passée chaque ancienne règle. Pour toute
branche qui touche `CLAUDE.md` ou `.claude/` (une branche `orga/`), le Gardien lance
`python3 -I .claude/consignes/outils/verifier-consignes.py --mesure` : chaque numéro de règle (C, R,
N, QCM) est défini une fois dans le détail et cité par un résumé ; chaque ligne de la table pointe
vers un fichier et un titre qui existent ; chaque résumé a sa note d'intention et sa ligne « Quand
lire le détail », et 800 mots au plus (le socle : 1 800) ; les fiches ne citent que des consignes qui
existent. `--mesure` compte les mots lus avant de commencer par un Atelier de TD, un Atelier des
quizz et un Gardien. L'outil vérifie la forme, pas le sens : le Gardien compare lui-même, par
échantillon large, chaque règle reformulée à son détail, et par script les mots de l'enseignant
(C1 à C24) et les règles R1 à R24 au registre d'origine.

Les dépôts de l'enseignant sont renommés sans redirection depuis le 21 novembre 2026 (T100) : le
validateur refuse, dans les fiches et la vitrine, l'ancienne adresse d'un dépôt inscrit dans
`scripts/depots-renommes/`. Pour les autres fichiers d'une branche écrite avant un renommage (pages,
scripts, documentation), le Gardien lance, sur un essai de fusion avec `main` et sur `main`,
`python3 -I scripts/renommer_depots.py <copie> --site --audit` (la copie est une copie Git, par
exemple un `git worktree`), qui liste chaque ligne où reste
un ancien nom (adresse ou nom affiché), et compare les deux listes sans les numéros de ligne : une
adresse ajoutée qui cite l'ancien nom d'un dépôt déjà renommé est à corriger avant la
publication. À l'inverse, une adresse au nouveau nom d'un dépôt pas encore renommé ne répond pas
encore (sauf quand seule la casse change, car GitHub l'ignore) : la branche attend ce renommage.

Pour les autres dépôts de l'enseignant (applications, mini-sites des TD, diaporamas) :

- `pages_depot.py` compare les pages avant et après une branche : erreurs JavaScript,
  débordement, lien « Code source sur GitHub » (adresse, contraste, accès au clavier),
  contrastes et impression A4 ; seul ce qui est nouveau est une alerte. Il fonctionne sans
  réseau : les bibliothèques des CDN sont servies depuis leurs paquets, et Supabase est remplacé
  par un faux client, qui ne lit ni n'écrit aucune donnée ;
- `diapo_dessous.py` vérifie que le pied de page d'un diaporama reveal.js ne cache ni contenu ni
  commande, sur chaque diapositive ;
- `pdf_comparer.py` compare deux versions d'un PDF : pages, mots perdus ou nouveaux, et la
  mention de l'auteur et de la licence sur chaque page ;
- `empreintes_migration.py` vérifie qu'une migration Supabase commence par `begin;` et finit
  par `commit;`, et calcule l'empreinte qui montre que le fichier du dépôt est bien celui qui a
  été appliqué à la base (en ne lisant que des métadonnées) ;
- `depots.sh` suit la mise en ligne de ces dépôts et dit si une branche est déjà contenue dans
  leur `main`.

Pour le compte commun (`eleve/`, `enseignant/`, `assets/compte-commun.js` ; depuis le 24 novembre 2026),
sur un Postgres **local** reconstruit avec `supabase/`, jamais sur la base réelle :
- `api_stricte.py` imite l'API de Supabase plus strictement que le serveur d'essai de
  l'Architecte : une clé inconnue dans le corps de l'appel, ou un paramètre obligatoire absent,
  donne l'erreur 404 de l'API ; une fonction `stable` tourne en lecture seule ; le rôle `anon` a
  son délai de 3 s ; l'en-tête `apikey` doit porter la clé publique de `reglages.js`, et un en-tête
  `Authorization` est relevé comme une faute ;
- `compte_commun.py` rejoue, derrière elle, les parcours de l'Architecte
  (`scripts/tests/test_compte_commun_en_ligne.py`), puis ceux du Gardien : injections par un pseudo,
  un nom de classe, un nom affiché ou un établissement, caractères invisibles et texte de droite à
  gauche, titre de la page, console et stockage relus (aucun code ni jeton), QR code recalculé,
  projection, renommer, retirer, archiver, « Ce n'est pas moi », trop d'essais (élève, classe) et
  « Débloquer le réseau de la salle », base lente, « Effacer mes données », suppression de l'espace ;
  depuis T297 (8 décembre 2026), la seule adresse permise hors du site servi et de l'API est la page de
  séance de QuizzNSI imitée (`https://babash.github.io/quizz-nsi/rejoindre.html?s=…`), où mène « Revenir
  à la séance » dans l'essai de l'Architecte : toute autre requête vers `babash.github.io` reste une faute ;
- `compte_commun_contrastes.py` mesure les contrastes, le débordement et la navigation au clavier
  de ces pages, état par état (l'entrée, la classe, la projection, l'écran à projeter, les sept
  onglets de la planque), à 320, 768 et 1440 px, en clair et en obscur ;
- `compte_commun_exemple.py` rejoue l'exemple « Brancher une application » de
  [COMPTE-COMMUN.md](COMPTE-COMMUN.md) ;
- `compte_commun_combinaisons.py` essaie, avec le fichier de la migration 0010 en argument, les
  quatre combinaisons (0010 en base ou non, réglage `COMPTE_COMMUN_CATALOGUE` vrai ou faux) :
  offrir, archiver puis désarchiver seulement quand les deux sont là, la boutique, les hauts faits,
  les trophées et la loge qui disent vrai, aucun appel à une fonction absente de la base ; puis le
  catalogue illisible au chargement de l'espace. Il passe en entier depuis T132h (réglage à
  `true`) et se rejoue à chaque changement du compte commun ou de 0010 ;
- `empreinte_commun_complement.sql` complète `scripts/supabase_empreinte_commun.sql` (types,
  séquences, déclencheurs, règles, droits de colonnes, propriétaires et volatilité des fonctions,
  publications), à lancer en lecture sur la base réelle et sur la base locale.

Depuis le collage de `0010` et de `0014` (8 décembre 2026, T273), ces outils reconstruisent une base
d'avant le catalogue : pour essayer les pages contre la base d'aujourd'hui, on passe à
`compte_commun_combinaisons.py` (et, dans une copie, au `T.preparer(PSQL, …)` de
`compte_commun_contrastes.py`) le fichier collé de `0010` suivi de `supabase/0014-haut-a-gagner.sql`,
mis bout à bout (`supabase/0010-catalogue.sql`, versé tel que collé le 8 décembre 2026 par T276,
sha256 `40623614…3022c`). La base locale ainsi faite (socle, `0007`, `0008`, `0010`, `0014`)
a la même empreinte que la base réelle le 8 décembre 2026 (506 objets identiques, `service_role`
mis à part). Sur cette base, `compte_commun_contrastes.py` mesure à 1:1 le badge « toi » de
« Ma classe » à 768 px, en clair et en obscur, avant comme après T273 : les pixels de la capture
donnent 7,0:1 et 13,0:1 ; on le regarde sur la capture.

Le retour de la planque vers une application (`eleve/?retour=…`, T281) se contrôle comme une redirection commandée par l'adresse : `scripts/tests/test_retour_planque.py` (en démonstration, et en ligne avec une API imitée par des réponses inventées ; 290 vérifications avec `--avant` depuis T288, dont tous les états de la planque avec `?retour=` et un guet, `GUET_CADRE_VIDE`, qui compte à chaque image affichée tout bandeau visible et vide : il doit rester à 0), puis des valeurs hostiles en plus, jouées par `CompteCommun.adresseDeRetour` dans la page ; la vraie fonction peut aussi s'extraire de `assets/compte-commun.js` (de `var APPLICATIONS_RELIEES` à `lienPlanque`) et se jouer dans Node, qui lit les adresses comme le navigateur (T285 : 145 valeurs hostiles, toutes refusées : schémas `javascript:`, `data:`, `vbscript:` sous toutes leurs formes, hôtes déguisés, `@`, ports, barres et points encodés, Unicode qui se normalise en `/` ou `.`, noms de domaine internationalisés, clés personnelles). Une valeur acceptée doit rester sous l'adresse de l'application une fois lue par le navigateur ; une clé encodée (`?%63ode=`) est refusée aussi depuis T288 (suite S6 : les clés interdites sont cherchées une fois décodées par `URLSearchParams`, sans espaces autour, en minuscules, sans `[]` final). T289 en a essayé 2 430 formes (les neuf noms, encodés en tout ou en partie, en majuscules, avec une espace, `+`, une tabulation, un saut de ligne, une espace insécable, `[]` ou une marque d'ordre des octets, avec ou sans valeur, dans la requête et dans le fragment) : toutes refusées, dans Node comme dans Chromium ; et, sur 2 612 valeurs, aucune n'est acceptée de plus que par la fonction d'avant (aucun contrôle relâché). Restent permises, sans effet, les clés qu'une page ne lit pas comme interdites (`?xcode=`, `?code.=`, `?code%3D1`, `?x=1;code=2`, `#/route?%63ode=1`). On vérifie aussi que la seule trace de l'adresse dans la page est l'attribut `href` du bouton, et que la requête vers l'application, Referer compris, ne porte ni code, ni pseudo, ni jeton.

Un QCM Pronote (`qcm/`, depuis le 8 décembre 2026, T293) se contrôle d'abord avec les outils de son dossier :
- `qcm/outils/construire_qcm.py` : la reconstruction ne change aucun fichier, et les QCM déjà publiés restent identiques à l'octet près, sauf un changement voulu de leurs pages, comparé ligne à ligne ;
- `qcm/outils/verifier_qcm.py` : 0 erreur ;
- le script de calcul du QCM (`qcm/sources/<niveau>/<id>-calculs.py --source …`), quand il en a un : « Tout est cohérent » (arbres) ou « 0 erreur(s) » (bases 2 et 16), et le code de sortie 0 ;
- `qcm/outils/essais_a_l_envers.py` : 0 essai raté ;
- depuis le 21 décembre 2026 (T383), `qcm/outils/controler_changements.py --tache <Txxx>` : la source déclare les changements de la tâche, avant et après mot pour mot (champ `changements_<tâche>`) ; l'outil les applique au XML de `main` et exige l'égalité à l'octet, et tout autre XML doit être identique à `main`.

Le Gardien recalcule ensuite, par son propre code, chaque réponse et chaque fait des retours (chemins, côtés, comptes), et reconstruit les dessins depuis la géométrie des SVG.

Il rejoue les essais à l'envers en regardant où tombe chaque remplacement (le texte visé peut aussi se trouver dans un champ `changements_<tâche>` de la source) et pour quelle raison le script refuse ; pour le QCM « Bases 2 et 16 », `essais_a_l_envers.py` contrôle lui-même la place de chaque remplacement et, pour les formes jugées sur leur valeur, la raison du refus (T468). Le script de calcul de ce QCM refuse, dans le retour d'une option fausse, la bonne réponse, une forme courte de celle-ci, un segment de 4 mots ou plus du retour juste et une égalité de ce retour (T388) ; depuis le 28 décembre 2026 (T468), il juge aussi ce retour sur la valeur de ce qu'il écrit : un calcul, ou un morceau de calcul, qui donne la bonne réponse ou une étape du calcul juste (« 16 × 16 », « 16² », « 256 × 11 », « 2816 + 160 »), et un nombre seul qui vaut l'une d'elles, en chiffres, en lettres ou dans une autre base (« 160 » pour A0). Il ne voit toujours pas, essayé par T471 (une phrase ajoutée à un retour faux dans la source) : un produit dont le signe « × » est collé au nombre de gauche (« 16×16 », alors que « 16 × 16 » et « 16*16 » sont vus), un calcul dit en lettres, en mots ou entre parenthèses (« seize fois seize », « le carré de 16 », « (16) × (16) »), un nombre seul de 0 à 16 ou déjà écrit dans la question, ni une phrase qui désigne la case sans dire « juste », « faux » ou « bien » (« Les deux chiffres changent. ») : chaque retour faux se relit donc à la main. Les autres QCM n'ont pas ce contrôle par la valeur.

Il relit chaque retour d'une valeur fausse qui a plusieurs causes. La règle R1 veut qu'il ne dise « c'est juste » que si c'est vrai pour toutes ces causes. Il énumère lui-même ces causes, car le script ne voit que celles qu'on lui a données : la marque `retour_toutes_causes`, l'empreinte du texte relu, est une attestation, pas une preuve.

Il compare la structure du XML (balises, attributs, formes HTML) à celle des fichiers que l'enseignant a importés (`qcm/essais/`, et le tableau « Ce qui passe dans Pronote » de `qcm/LISEZMOI.md`) :
- toute forme que le fichier est le premier à contenir est un risque d'import, à dire avant la publication ;
- un fichier d'essai qui ne diffère du fichier publié que par des textes garde l'import valable.

Enfin, il regarde l'aperçu et le corrigé à 320, 768 et 1440 px, en clair et en obscur : rien ne déborde, et leurs liens sont à 7:1 au moins sur les fonds clairs (`#0a4f96` depuis le 8 décembre 2026).

Quand une branche ne change que l'affichage des corrigés (T468), il le prouve par son propre code : chaque corrigé donne le même flux de balises, d'attributs et de textes que celui de `main`, une fois retirées les balises d'affichage (`<span class="ins">`), et ce qui change dans le style et dans le script est le même partout. Puis il imprime chaque corrigé avant et après, comme le navigateur (`beforeprint`, puis PDF A4) : même nombre de pages, mêmes mots, et des pages regardées côte à côte.

Les tests de non-régression du Gardien se lancent d'un coup :
`python3 -I .github/gardien/tests/lancer.py --ref origin/<branche>`. Ils vérifient notamment que
la validation des données détecte toujours les fautes graves, applique les règles 19 et 20 et
accepte le point médian dans les textes, que les scripts du contrôle en ligne décident juste (le contrôle complet construit d'abord la
bibliothèque dans chaque copie, comme « Publier le site »),
que le pied de page suit ses réglages et porte le lien « Code source sur GitHub », que l'encadré
d'erreur nomme sa cause, et que les outils du Gardien eux-mêmes trouvent ce qu'ils doivent
trouver. Chaque outil se lance avec `python3 -I` (ou `bash`) ; son en-tête et `--help` en
décrivent l'usage.
