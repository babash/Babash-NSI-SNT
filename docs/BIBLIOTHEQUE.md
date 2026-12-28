# Les données de la bibliothèque (dossier `donnees/`)

*L'onglet Bibliothèque, le format des fiches des ressources, leur validation et leur construction à chaque publication. Retour au [README](../README.md).*

Le site réunit toutes les ressources dans une bibliothèque unique : l'**onglet Bibliothèque**
(`bibliotheque/`), depuis le 17 novembre 2026. Son format a été validé par l'enseignant le
7 novembre 2026. Depuis le 17 novembre 2026, les pages des rubriques et l'accueil la lisent aussi :
elles montrent la vitrine (`donnees/vitrine.json`) et les fiches, et non plus les anciennes listes
`ressources.js` ([LISTES.md](LISTES.md)).

## L'onglet Bibliothèque

La page `bibliotheque/` montre les ressources qui ont au moins un document visible de
l'extérieur (aujourd'hui toutes, puisque rien n'est caché), avec ces documents seulement :

- une **recherche** par mots-clés et par notions : elle comprend les synonymes du thésaurus,
  tolère les fautes de frappe et fouille aussi le texte des documents hébergés sur le site
  (chargé à la première recherche) ;
- des **filtres** sur tous les classements : enseignement, niveau, notions clés (depuis le
  15 décembre 2026, voir plus bas), programme officiel, toutes les notions du thésaurus (le filtre
  « Notions travaillées » d'avant le 15 décembre 2026), type, modalités, prérequis, durée, documents,
  formats, langages, données d'élèves, origine, autrices et auteurs, compétences Pix, statut de la
  fiche. Depuis le 1er décembre 2026
  (T192), dans les filtres en liste, un même bouton rond tourne : rien, inclure (✓), exclure
  (« sans », valeur barrée), puis rien ; au clavier, Espace ou Entrée, et Suppr remet à rien. Les
  valeurs incluses d'un même filtre s'ajoutent ; une valeur exclue retire toujours. L'adresse note
  une exclusion par `sans-<filtre>=…` (`?sans-type=evaluation`), et les anciens liens restent
  valides. « Programme officiel » et « Toutes les notions (thésaurus) » gardent leurs cases à cocher et se
  déplient par un chevron (l'aide écrite au-dessus des filtres les nomme ainsi depuis le 21 décembre
  2026) ; depuis T207, ces cases carrées sont dessinées par la feuille de style :
  vide, un cadre seul, en clair comme en obscur ; cochée, un carré plein dans le cadre, et le nom
  en gras souligné. Le style des filtres et de l'histogramme des annales est dans
  `assets/style.css` (§ 8 et 8 bis), et non plus injecté par les scripts ;
- un tri, deux vues (liste ou cartes), une troisième pour une seule notion clé choisie sans
  recherche (« Par étape », la vue par défaut de la page d'une notion, voir plus bas ; `vue=liste` ou
  `vue=cartes` dans l'adresse pour les deux autres), et la **fiche complète** de chaque ressource
  (`?r=identifiant`), avec ses documents, ses notions clés et sa place dans les rubriques ;
- depuis le 1er décembre 2026 (T218, demande de l'enseignant : « une sorte de tf-idf »), le tri
  **« Pertinence »**, choisi par défaut dès qu'une recherche ou une valeur incluse d'un filtre est
  active (`assets/recherche.js`, `Pertinence`, et `assets/bibliotheque.js`). On range d'abord par le
  nombre de critères satisfaits : les valeurs incluses que porte la ressource, et les mots de la
  recherche trouvés. Puis par un poids : un critère compte plus s'il est rare dans la bibliothèque
  (idf = ln(1 + N/df), N ressources, df celles qui le portent) et dans une ressource qui porte peu de
  valeurs du même filtre (tf = 1/√n ; une notion et sa notion plus large comptent pour une) ; ce poids,
  ramené entre 0 et 1, s'ajoute au score de la recherche, ramené de même. Le total est multiplié par
  1,25 pour les ressources de l'enseignant et de ses collègues (décisions de l'enseignant du
  1er décembre 2026 : un léger bonus, et ses collègues comptent comme lui), et pour les exceptions de
  la mise en avant (Terminus et CyberCase en terminale, Compute-it et ZType en seconde, Algorea en
  première : `MISES_EN_AVANT`, que `scripts/tests/test_bibliotheque.py` compare à la vitrine)
  seulement quand leur niveau est choisi dans le filtre « Niveau ». À égalité, ces ressources passent
  d'abord, puis le titre. Une valeur exclue (« sans ») retire des ressources, sans classer les autres.
  Aucun score n'est montré. Sans recherche ni filtre, l'ordre reste celui des titres. Un tri choisi
  dans le menu s'écrit dans l'adresse (`tri=`), et un ancien lien qui en porte un le garde. Le même
  jour, un mot de trois lettres au plus déjà connu de la bibliothèque n'est plus pris pour un début
  de mot : « bac » ne trouve plus « backup ». Depuis le 21 décembre 2026 (T384), à nombre égal de
  critères satisfaits et avant le poids, une ressource obsolète passe après les autres (le « Quiz
  piles et files » de lyceum.fr est le dernier des 89 résultats de « quiz », et non plus le premier),
  puis, quand la recherche ne nomme qu'un type (son libellé ou un libellé alternatif du référentiel :
  « quizz », « TD », « contrôle »… ; un mot de niveau en plus ne compte pas), les ressources de ce type
  passent d'abord : « cours-quizz » demande un cours-quizz (types Cours et Quizz), « quizz de
  révision » un quizz sans le type Cours, et « QCM », libellé des deux, un quizz ou un QCM Pronote ;
  une recherche qui a un autre mot (« contrôle arbres ») garde l'ordre de la pertinence seule.
  Tests : `scripts/tests/test_recherche.js` et `scripts/tests/test_bibliotheque.py` (chacun écrit à la fin
  combien de cas il a joués et combien ont échoué) ; `scripts/pilote_pertinence.py` donne les premiers
  résultats de requêtes réalistes, avant et après ;
- la **recherche par notions** (critique C16 de l'enseignant ; T171, T325 et T404 ; liste validée mot pour
  mot par l'enseignant le 14 décembre 2026, confirmée le 15, et publiée le 15 décembre 2026 par T366 ;
  `donnees/referentiels/notions-cles.json`, `assets/notions-cles.js`) : une rangée de
  pastilles par niveau passe devant le thésaurus. Terminale, « Notions du bac » : POO, Dictionnaires,
  Piles et files, Arbres, ABR, Graphes, SQL, Processus, Routage, Chiffrement, Récursivité, Diviser pour
  régner, Programmation dynamique, Recherche textuelle (repliées sous « Autres notions du programme » :
  Mise au point, Modularité, Paradigmes, Calculabilité, Systèmes sur puce, Histoire). Première,
  « Notions clés » : Binaire, Booléens, Tableaux, p-uplets, Dictionnaires, Données en table, Web,
  Architecture, Linux, Réseau, Conditions et boucles, Fonctions, Tris, Dichotomie, Gloutons, k plus
  proches voisins (repliées : Flottants et texte, Variables, Chaînes de caractères, Parcours d'un
  tableau, Complexité, Histoire). SNT : les sept thèmes, l'intelligence artificielle (hors programme)
  et Programmation. Le chiffre d'une pastille compte les ressources de la bibliothèque qui ont le
  niveau de la liste et dont une notion travaillée entre dans la notion clé (avec ses notions plus
  étroites ; en SNT, le programme suffit) : sur la page de niveau aussi, c'est toute la bibliothèque,
  pas seulement la rubrique. Une notion sans ressource garde sa pastille, en pointillés, avec 0, et la
  légende le dit en mots (choix de l'enseignant du 14 décembre 2026, confirmé le 15) ; le 21 décembre
  2026, quatre pastilles de rangée sont dans ce cas (Programmation dynamique et Recherche textuelle
  en terminale, k plus proches voisins en première, Objets connectés en SNT), ainsi que trois notions
  repliées de terminale (Modularité, Paradigmes, Calculabilité). Chiffrement en était une cinquième jusqu'au
  21 décembre 2026 : ce jour-là, le TD type bac des dictionnaires, dont la feuille 1 fait chiffrer et
  déchiffrer par substitution, a reçu cette notion (1 ressource). Pour un lecteur d'écran, le nom de
  chaque pastille commence par le texte court qu'elle affiche (« POO (Programmation orientée objet) :
  20 ressources, 90 exercices du bac » ; depuis le 21 décembre 2026). Une pastille
  ouvre **la page de la notion**
  (`?cle=<niveau>:<notion>`, par exemple `?cle=terminale:arbres`) : ses ressources rangées par étape
  de séquence (cours-quizz, fiches, TD, TP et activités, TD type bac en terminale, réviser, contrôle,
  puis pour l'enseignant·e et ailleurs sur le web ; une proposition déduite du type, des mots-clés,
  du titre et de l'origine de chaque ressource, en attendant les séquences), les étapes vides dites en
  une ligne, et le nombre
  d'exercices du bac qui portent sur la notion, avec un lien vers la page des annales
  (`bibliotheque/annales/?chapitre=…`, ou `?notion=<identifiant du thésaurus>` pour une notion sans
  chapitre des fiches de révision : `?notion=secu.chiffrement`). Une notion sans ressource le dit
  pour son niveau, car la recherche peut montrer juste en dessous une ressource d'un autre niveau
  (« Aucune ressource de terminale sur … pour l'instant », de même « de première » et « de SNT »,
  depuis le 21 décembre 2026), et garde ce lien. L'en-tête de la page et la carte de la recherche
  accordent le nombre (« 1 ressource, rangée par étape… », depuis le 21 décembre 2026). Depuis le
  même jour, une adresse qui nomme une valeur de filtre que la bibliothèque ne connaît pas (par
  exemple une adresse mal recopiée) le dit : une notion clé, une notion du thésaurus ou une partie du
  programme (`?cle=`, `?notion=`, `?prog=` ; T390), et, depuis T466, un enseignement, un niveau, un
  type, une modalité, un prérequis, une durée, un rôle de document, un format, un langage, un choix de
  données d'élèves, une origine, une compétence Pix ou un statut (`?ens=`, `?niv=`, `?type=`,
  `?usage=`, `?prerequis=`, `?duree=`, `?doc=`, `?format=`, `?lang=`, `?donnees=`, `?orig=`, `?pix=`,
  `?statut=`), que la valeur soit choisie ou exclue (`?sans-type=`…). La page donne la valeur entre
  guillemets et un lien vers toute la bibliothèque (« L'adresse que tu as suivie nomme un type inconnu
  (« … ») : voir toute la bibliothèque. »), au lieu de « Aucune ressource ne correspond à ces
  filtres » ; plusieurs filtres inconnus se suivent dans la phrase, « A, B et C » depuis le 28 décembre
  2026 (T473 : « un niveau inconnu (« … »), un type inconnu (« … ») et une durée inconnue (« … ») ») ; si
  une autre valeur de l'adresse donne des résultats, la même phrase vient en note au-dessus de la
  liste. Les valeurs connues sont celles des référentiels (`valeurs.json`, où une
  modalité est de la famille « modalite » et un prérequis de la famille « prerequis », ou « aucun » ;
  `competences-pix.json`) et celles de la page (les durées, dont « inconnue », affichée « Non
  précisée », et les données d'élèves « aucune », « facultative », « collecte »). Une notion clé n'est
  dite inconnue que si la liste des notions clés a pu être lue, et la valeur d'un filtre tiré d'un
  référentiel, que si ce référentiel a été lu et n'est pas vide. Un nom d'autrice ou d'auteur absent n'est
  pas signalé, car cette liste est ouverte : l'adresse garde « Aucune ressource ne correspond à ces
  filtres ». Essayé le 21 décembre 2026 : aucune des 177 notions du thésaurus, des 129 nœuds des
  programmes (programmes, thèmes et contenus) et des 51 notions clés n'est dite inconnue, ni aucune
  des 105 valeurs des autres filtres en liste, choisie ou exclue ; une valeur inconnue de chacun des
  16 filtres est dite ; 32 adresses donnent les mêmes résultats, dans le même ordre, qu'avant T466. Une recherche qui
  nomme une notion clé (« arbre binaire de recherche », « chiffrement ») montre d'abord la carte de
  sa page ; un mot de niveau (« terminale », « 1re ») est lu comme le niveau. Les pages SNT, NSI
  première et NSI terminale montrent la rangée de leur niveau. Les textes courts des pastilles sont
  des libellés du thésaurus : dix y ont été ajoutés comme libellés alternatifs (« piles et files »,
  « mise au point », « paradigmes », « calculabilité », « flottants et texte », « Web »,
  « architecture », « conditions et boucles », « gloutons », « parcours d'un tableau » ; Linux,
  Réseau et Tris l'étaient déjà). La recherche lit donc ces mots comme la notion qui les porte : le
  15 décembre 2026, « web » trouve 43 ressources au lieu de 18, « conditions et boucles » 124 au lieu
  de 46 (une seule notion, Structures de contrôle, au lieu de deux mots exigés), « piles et files »
  35 au lieu de 24, « parcours d'un tableau » 13 au lieu de 60 et « mise au point » 14 au lieu de 35 ;
  « quiz », « quizz », « QCM », « questionnaire », « boucle », « arbres », « routage » ou
  « chiffrement » trouvent les mêmes ressources qu'avant. Tests :
  `node scripts/tests/test_notions_cles.js` (50 cas le 15 décembre 2026, dont la liste validée, mot
  pour mot et dans l'ordre) ;
- une adresse qui garde la recherche, les filtres, le tri et la vue : elle se partage telle quelle.

Son chapeau mène aussi à **la page des annales du bac NSI par notion** (`bibliotheque/annales/`,
depuis le 20 novembre 2026, `assets/annales.js`). Elle lit l'inventaire des sujets
(`donnees/annales/annales-bac-nsi.json`) et le classement de leurs exercices dans les 22 chapitres
des fiches de révision (`donnees/annales/notions-par-exercice.json`, construit par
`scripts/annales_notions.py` à partir des notions et de l'en-tête de chaque exercice). Ce
classement est une proposition automatique : tant que `verifie` vaut `false`, la page écrit
« classement automatique, à vérifier » sur chaque exercice, et les classements écartés y sont
expliqués. Un exercice relu se corrige à la main dans ce fichier (`"chapitres": ["tris"],
"verifie": true`, puis on relance le script ; mode d'emploi dans `donnees/README.md`) : la page
écrit alors « classement vérifié ». Sa recherche porte sur les en-têtes des exercices. Le lien principal de chaque exercice mène directement au PDF du sujet, sur le site qui
le publie ; `?vue=imprimer` donne une version imprimable avec un QR code par sujet.

Depuis le 1er décembre 2026 (T189), la page s'ouvre sur **l'histogramme des chapitres au bac,
année par année** (`assets/annales-histogramme.js` : un SVG dessiné à la largeur réelle de sa
place, sans bibliothèque). Une barre empilée par année montre les 6 chapitres les plus fréquents,
les autres réunis et, à part, les exercices à classer (sans chapitre) ; chaque segment porte un
motif et son nombre, une légende les nomme, et le bouton « Part de l'année » passe des nombres
aux parts (en part, chaque barre fait 100 % des classements de l'année). Un exercice classé dans
plusieurs chapitres compte dans chacun. Choisir un chapitre (menu, segment ou légende) donne son
propre histogramme ; « Voir chaque chapitre » en donne un petit par chapitre, tous à la même
échelle ; un tableau de données équivalent suit. Les textes du dessin font 13,5 px (10 pt) ; sur
papier, le graphique s'imprime à sa taille réelle sur la largeur de la page, sa légende dessous,
sur deux colonnes (T207). Le filtre « Région » réunit les 17 centres
d'examen en 11 régions : un sujet de remplacement, de candidats libres ou d'un groupe de centres
compte dans sa région, et les sujets zéro sont à part ; une ancienne adresse `?centre=…` mène à
sa région. `scripts/annales_histogramme.py` recompte tout à partir des données, et
`scripts/tests/test_annales_histogramme.js` vérifie que les deux calculs concordent.

Elle ne lit pas les fiches une à une : `scripts/construire_bibliotheque.py` les rassemble en
trois fichiers, à chaque publication, dans le workflow « Publier le site » (voir
[la mise en ligne](VERIFICATION.md#la-mise-en-ligne)) :

- `donnees/bibliotheque.json`, la vue de l'extérieur, avec les référentiels et la vitrine, que la
  page lit ;
- `donnees/bibliotheque-complete.json`, tout, avec ce que voit chaque public, pour
  l'[espace administrateur](ADMIN.md), qui modifie les fiches et la vitrine ;
- `donnees/bibliotheque-textes.json`, le texte des documents hébergés (pages HTML, textes, PDF),
  pour la recherche dans le contenu.

Ces fichiers ne sont **jamais commités** (`.gitignore` les écarte) : les fiches restent la seule
source, et une fiche modifiée suffit à mettre la bibliothèque à jour à la publication suivante.
La construction commence par la validation complète : une seule erreur l'arrête, et rien n'est
publié. Pour essayer la bibliothèque sur ton ordinateur, à la racine du dépôt :
`python3 scripts/construire_bibliotheque.py`, puis `python3 -m http.server`, et
`http://localhost:8000/bibliotheque/`. Ses tests : `python3 -I -B scripts/tests/test_bibliotheque.py`
et `node scripts/tests/test_recherche.js`, et `node scripts/tests/test_notions_cles.js` ; pour la page des annales,
`node scripts/tests/test_annales_histogramme.js`. Le contrôle du site en ligne vérifie la bibliothèque
publiée après chaque envoi sur `main` ([VERIFICATION.md](VERIFICATION.md)).

## Les fichiers

```
donnees/
  README.md                     le format en détail, pour l'enseignant et pour les agents
  ressources/<id>.json          une fiche par ressource : 238 fiches (239 créées, dont une retirée le
                                1er décembre 2026 à la demande de l'enseignant : « Sujets du bac 2023
                                en LaTeX (eval-nsi) », dont l'adresse ne répondait plus ; créée le
                                même jour, ZType, le jeu de frappe au clavier, exception de mise en
                                avant en seconde, pas encore dans l'onglet SNT ; le 2 décembre 2026,
                                l'escape game de première, « Escape game : Le Margouillat a
                                parlé (représentation des données) » (dépôt escape-nsi), que
                                l'enseignant a voulu dans la bibliothèque seulement ; la dernière
                                créée, le 8 décembre 2026, est le QCM Pronote « Arbres binaires
                                et ABR (révision) », placé le 14 décembre 2026 dans l'onglet NSI
                                Terminale, aux arbres binaires et aux arbres binaires de
                                recherche, après le TD type bac de chacun).
                                Les 174 premières : 82 pour les 90 entrées des
                                listes (une ressource placée dans deux rubriques n'a qu'une fiche),
                                8 pour des fichiers récupérés des conversations de l'enseignant,
                                19 pour des activités Capytale, 4 pour des ressources tirées d'une
                                archive de projets de l'enseignant, 1 pour un site externe demandé
                                par l'enseignant (l'entraînement à l'épreuve pratique d'exomorphisme.fr),
                                35 pour des cours, TD, devoirs et contrôles de NSI faits avec
                                Johanne Bakalara (projets Overleaf, PDF et sources LaTeX ; les
                                contrôles avec leurs corrigés), 14 pour des cours, TD, fiches et
                                séances tirés d'une archive de cours de l'enseignant (dont 3 séances
                                de SNT faites avec Johanne Bakalara), 10 pour les fiches de révision
                                que la refonte de FichesNSI a ajoutées (22 fiches en tout sur ce site ;
                                les 10 nouvelles sont dans la bibliothèque ; depuis le 1er décembre
                                2026, celle des arbres binaires de recherche est aussi dans l'onglet
                                NSI Terminale, les 9 autres pas encore)
                                et 1 pour le cours-quizz « Piles et files » de QuizzNSI (dans son propre
                                dépôt, et dans l'onglet NSI Terminale depuis le 19 novembre 2026).
                                Depuis, 48 de plus : les trois contrôles de notions de terminale
                                (arbres, piles et files, programmation objet), le contrôle, la séance
                                et le quizz de révision de première « Conditions, boucles, fonctions »,
                                deux recueils d'annales (l'écrit de Math93, la pratique de KXS), la
                                page des annales par notion (dans l'onglet NSI Terminale), le
                                Calendrier des vacances, les 22 autres cours-quizz de QuizzNSI
                                (21 d'introduction et la révision « Piles et files ») : dans les
                                onglets NSI, chaque cours-quizz ouvre son thème, et les deux quizz de
                                révision ferment le leur (21 novembre 2026) ; et les 16 QCM Pronote
                                du dossier qcm/, dans la bibliothèque seulement : l'aperçu élève en
                                lien principal, puis le corrigé enseignant·e, le fichier XML et la
                                source (21 novembre 2026). Puis 13 : les 11 TD type bac (dictionnaires,
                                graphes, piles et files, processus, routage, SQL 1 et SQL 2,
                                21 novembre 2026 ; arbres binaires, arbres binaires de recherche,
                                POO et récursivité, 24 novembre 2026) et, le 24 novembre 2026, le contrôle de terminale
                                « POO, pile, file et rappels de 1re », dans la bibliothèque seulement,
                                et le quizz de révision « POO, piles, files et rappels » de QuizzNSI,
                                qui ferme les piles et les files dans l'onglet NSI Terminale. Puis 1,
                                le 1er décembre 2026 : le TP « Arbre phylogénétique », sur machine seule,
                                dans la bibliothèque seulement
  vitrine.json                  la mise en avant de la partie extérieure : ce que le site affiche
                                aujourd'hui, plus la section « Intelligence artificielle » de SNT
                                et la grille d'évaluation du Grand oral
  vitrine.exemple.json          l'exemple de mise en avant qui a servi à valider le format
  referentiels/                 l'arbre des programmes, le thésaurus des notions, les listes de valeurs,
                                les compétences Pix
  schema/                       la description exacte du format (JSON Schema)
  correspondance-etiquettes.md  comment les listes actuelles seront converties
  bibliotheque*.json            construits à chaque publication, jamais commités (ci-dessus)
scripts/valider_donnees.py      la validation des données
scripts/tests/test_notions.py   ses tests pour le thésaurus, les notions des fiches et la visibilité
scripts/depots-renommes/        les dépôts renommés : leur ancienne adresse est refusée dans les fiches
scripts/construire_bibliotheque.py  la construction des fichiers de l'onglet Bibliothèque
bibliotheque/                   la page de l'onglet ; son programme est assets/bibliotheque.js,
                                et sa recherche assets/recherche.js
```

## Les fiches

Une fiche décrit une ressource et ses documents (activité, version PDF, corrigé, code
source…). Chaque document a deux réglages de visibilité, pour l'extérieur et pour les élèves.
Pour l'instant, on ne cache rien : tous les documents sont visibles de l'extérieur comme des
élèves, et l'enseignant réglera lui-même la visibilité, à la main (consigne du 12 novembre 2026).
La fiche signale aussi si la ressource collecte des données d'élèves (`donnees_eleves`). Depuis
le 14 décembre 2026 (T315), un détail qui commence par la réponse (« Non : rien n'est envoyé… »)
ne la redit pas : la ligne s'écrit « aucune collecte : rien n'est envoyé… », et non plus
« aucune collecte : Non : … » (20 fiches) ; un détail qui contredit la case cochée reste affiché
tel quel.
Elle crédite ses auteurs et autrices (`auteurs`, `credits`) ; une ressource reprise et
modifiée crédite toute la chaîne. Par exemple, la fiche de la version notebook (Capytale) de
SQL Murder Mystery cite le jeu de Joon Park et Cathy He (Knight Lab, Northwestern University),
son adaptation pour le Web par Joe Germuska, son adaptation en notebook par Germain Becker,
puis la copie hébergée sur ce site. Une ressource externe à laquelle l'enseignant n'a pas
participé est créditée à son site d'origine, sans « reprise » : CyberCase est d'Etienne Clave
(exomorphisme.fr), et s'inspire de The SQL Murder Mystery de Joon Park et Cathy He.
Les fiches de révision de l'enseignant ont un seul libellé de crédit, « Fiches de révision NSI
(dépôt fiches-nsi) » (décision de l'enseignant du 1er décembre 2026) : les 22 fiches de la
collection le portent et, depuis le 7 décembre 2026, les 25 fiches qui s'appuient sur l'une d'elles
(cours-quizz et quizz de révision de QuizzNSI, contrôles de notions, annales par notion) la citent
sous ce nom. « FichesNSI », l'ancien nom de la collection, reste un mot-clé de la fiche « Fiche : Les
variables et les opérateurs en Python » : la recherche de ce mot la trouve encore.

Une fiche porte un ou plusieurs **types** (`types`, le principal en premier) : les types ne sont
pas exclusifs (enseignant, 7 décembre 2026 : « le cas de quizz cours »). Depuis le 14 décembre
2026, trois types de plus, à sa demande : « Quizz » (`quizz`, avec deux z partout), « QCM Pronote »
(`qcm-pronote` : « QCM reste QCM ») et « Escape game » (`escape-game`, 8 décembre 2026). Un
cours-quizz d'introduction de QuizzNSI porte « Cours » et « Quizz » (22 fiches) : c'est ce qui lui
donne, dans les onglets et dans la bibliothèque, le cadre et l'étiquette « Cours-quizz » (l'ancien
mot-clé `cours-quiz` est toujours lu) ; un quizz de révision porte « Quizz » seul (3 fiches), et
n'a pas l'étiquette ; un QCM Pronote porte « QCM Pronote » seul (17 fiches, qui ne sont plus au
type « Évaluation ») ; les deux escape games portent « Escape game » et « Jeu ». Le « Quiz piles et
files » de lyceum.fr, une ressource externe, porte « Quizz » et « Exerciseur ». Le filtre « Type »
compte donc 26 quizz, 17 QCM Pronote et 2 escape games. Pour la recherche, « quiz », « QCM » et
« cours-quiz » sont des synonymes de « Quizz », « quizz Pronote » et « QCM » de « QCM Pronote »,
« escape » et « énigmes » d'« Escape game » ; « QCM » n'est plus un synonyme d'« Évaluation », ni
« escape game » de « Jeu », ni, depuis le 14 décembre 2026 (T315), « questionnaire » de « Quizz » :
il mettait le questionnaire d'orientation pour Parcoursup en tête des recherches « quiz », « quizz »,
« QCM » et « cours-quiz » (la recherche « questionnaire » le trouve toujours, en tête), ce que
`scripts/tests/test_recherche.js` vérifie sur les vraies fiches. Le même jour, le fichier XML d'un
QCM Pronote est affiché « Fichier de données », et non plus « Page web ». `scripts/types_quizz.py` vérifie les types de
ces fiches, et `scripts/tests/test_types_quizz.py` les essaie dans Chromium (filtres, recherche,
étiquette). Règle de l'enseignant du 8 décembre 2026 pour les titres : « tout ce qui est TD
commence par TD, idem pour le reste », sous la forme « Type : titre », avec une espace insécable
avant les deux-points. Les deux escape games la suivent depuis le 14 décembre 2026 (« Escape game :
six énigmes en SNT »). Depuis le 15 décembre 2026 (décisions de l'enseignant des 14 et 15 décembre),
la suivent aussi les 22 fiches de révision (« Fiche : Les piles et les files » ; leur accroche ne
redit plus « Fiche de révision : »), les 22 cours-quizz de QuizzNSI (« Cours-quizz : Piles et
files »), ses 3 quizz de révision (« Révision-Quizz : Piles et files », sans le « Révision : » de
leur titre dans QuizzNSI) et les 17 QCM Pronote (« QCM Pronote : … », qui y gagnent l'espace
insécable). Ces titres sont ceux des fiches du site (bibliothèque et onglets) : QuizzNSI n'ajoute
pas ces préfixes à ses titres, l'étiquette de sa carte suffisant (décision du 15 décembre 2026), et
le site des fiches de révision affiche les siens sans « Fiche : ». L'ancien titre se retrouve toujours par
la recherche : « QuizzNSI » est un mot-clé des 25 fiches de QuizzNSI, et « fiche de révision » un
mot-clé des 22 fiches de révision. Le 21 décembre 2026 (troisième lot de l'homogénéisation),
d'autres titres ont suivi : l'espace avant les deux-points est devenue insécable dans les 106 titres
qui avaient encore une espace ordinaire (dont les 12 TD type bac et les 24 contrôles et
évaluations), si bien que les 165 titres à deux-points l'ont tous ; « TD : » commence le titre de
6 TD de l'enseignant et « TP : » celui de 5 de ses TP, qui ne nommaient pas leur type (« TD : Arbres
binaires : exercices de Terminale », « TP : Découverte des listes : notebook d'exercices ») ; et le
titre de l'activité de SNT s'écrit « Alien Python en SNT : … », sans tiret (ses crédits gardent
Alien-Python, le nom du projet d'origine, de Mathieu Degrange). Aucun mot n'a été retiré ni changé,
sauf ce tiret : la recherche de la bibliothèque retrouve par son ancien titre chacune des 107 fiches
retouchées qu'elle montre (la 108e est un contrôle caché de l'extérieur). Restent sans préfixe pour
le moment, leur forme étant à trancher par l'enseignant : les contrôles (« Contrôle de Terminale :
… »), les devoirs maison, les titres qui nomment déjà leur type autrement (« POO, TD 1 : … »), les
ressources à plusieurs types (« La boucle for : cours et TD »), les jeux et les applications, et les
ressources externes. Le 28 décembre 2026 (quatrième lot, T479), l'onglet du navigateur suit dans
38 pages de 9 des 11 TD et TP préfixés le 21 : leur `<title>` commence par leur type (« TD : Lire un
arbre », « TP : Voyageur de commerce à Mayotte »), et celui des TD ne finit plus par « : TD en
ligne ». Le titre affiché dans la page ne change pas, ni le titre enregistré dans 22 PDF à imprimer,
que montre l'onglet d'un lecteur de PDF (« Lire un arbre : TD en ligne ») : ils attendent le choix de
l'enseignant sur le bandeau des feuilles. Le même jour, « Les variables », recomposée, a aussi son
onglet « TD : Les variables » (39 pages en tout), et son PDF, refait, le même titre enregistré ; puis
« Commandes Linux » (première), reprise à son tour : « TD : Commandes Linux » pour la page et son PDF,
« TD : Commandes Linux, corrigé » pour son corrigé (41 pages en tout) ; sa fiche garde son titre,
« Les commandes Linux (NSI première) ». Sa jumelle de terminale suit le même jour : « TD : Commandes
Linux » et « TD : Commandes Linux (feuille 2) » pour ses deux feuilles, « TD : Commandes Linux, corrigé »
pour son corrigé (44 pages en tout), et les mêmes titres dans ses deux PDF ; sa fiche garde son titre,
« Commandes et système Linux (terminale), à compléter et corrigé ». Les
autres pages de TD gardent pour le moment leur ancien titre d'onglet.

Une fiche range aussi la ressource selon ce qu'elle fait apprendre, plus finement que le
programme : ses **notions** (`notions`), tirées du thésaurus `referentiels/notions.json`, avec
leur rôle : travaillées (`travaillees`) ou prérequises (`prerequises`). Les notions travaillées
réunissent ce que la ressource fait apprendre et ce qu'elle évalue (les propriétés `teaches` et
`assesses` que schema.org a reprises de LRMI pour les ressources pédagogiques) ; les prérequises
correspondent à `competencyRequired`. Qu'une ressource évalue se lit à son type pédagogique
(évaluation, quizz) et à ses usages (auto-correctif) : séparer les notions enseignées et les
notions évaluées était, pour l'enseignant, une mauvaise nomenclature (décision du 13 novembre
2026). Le thésaurus suit le modèle de SKOS (W3C) et de la norme ISO 25964 : 177 notions en
12 domaines, de la plus large à la plus précise (programmation › structures de contrôle ›
boucle › boucle bornée), avec leurs synonymes, leurs termes anglais, les mots du code, les
thèmes du programme où elles sont enseignées, leurs correspondances avec le *K–12 Computer
Science Framework*, l'*Informatics Reference Framework for School* et CS2023, et, pour 36
d'entre elles, 57 difficultés connues des élèves, avec leurs sources : des études, et des
relevés d'enseignant·e·s, dont le constat de l'enseignant dans ses classes (la trace
d'exécution, la modélisation d'un problème et la compréhension globale d'un programme). Un
historique dit ce que chaque version a ajouté ou modifié. Il sert à la recherche et aux filtres
de l'onglet Bibliothèque. Proposé par l'Architecte, publié le 12 novembre 2026 et complété le
même jour, il a été validé le 13 novembre 2026 par l'enseignant, qui peut toujours revenir sur
une notion. Un identifiant de notion publié ne disparaît jamais : une notion abandonnée
reste, marquée obsolète. Les mots-clés libres (`mots_cles`) restent ; la fiche complète d'une
ressource les affiche, sauf « quiz » et « cours-quiz », que la recherche trouve toujours (« Quizz
avec deux z partout », décision de l'enseignant du 7 décembre 2026 ; depuis le 21 décembre 2026).

Quand c'est utile, la fiche note aussi :

- les **compétences Pix** d'une ressource de SNT (`competences_pix`), choisies parmi les 16 de
  `referentiels/competences-pix.json`. Les intitulés affichés sont ceux de la plateforme Pix,
  que voient les élèves. Quand le décret de 2019 (cadre de référence des compétences
  numériques) les écrit autrement, son texte est gardé dans `libelle_decret` : c'est le cas
  de « Création de contenu » (« de contenus » dans le décret) et de « Construire un
  environnement numérique » (« Évoluer dans un environnement numérique ») ;
- pour une ressource où l'élève écrit du code : l'usage `editeur-de-code`, qui servira de
  filtre dans la bibliothèque, et le champ `editeur_code`. Ce champ note les cinq critères de
  la règle 20, chacun par `true` ou `false` : `coloration` (coloration syntaxique),
  `indentation` (la touche Tab indente), `guides_indentation` (les blocs visibles, sur le
  modèle de Lagon Arena), `autocompletion` (contextualisée) et `erreurs_expliquees` (l'erreur
  telle quelle, puis traduite ou expliquée en français), avec une `remarque` facultative ;
- pour un TD, le champ facultatif `td_en_ligne` (règle 19) : la page en ligne est-elle
  `responsive` (du téléphone au grand écran) et `auto_corrective` (un formulaire corrigé dans
  le navigateur) ? La version PDF et la page HTML, elles, se lisent dans les documents ;
- les critères de réussite (`criteres_reussite`), au cas par cas.

Pour une création de l'enseignant, un critère à `false`, ou un éditeur de code dont les
critères ne sont pas notés, donne un avertissement du script de validation ; pour une
ressource externe, qui ne se modifie pas, c'est une simple information. Le bilan, à la fin
du script, donne leur nombre. Certains avertissements sont des écarts réels, à reprendre lors de
la revue des ressources publiées : l'éditeur d'Alien Python, dont la fiche ne coche aucun des
cinq critères ; les pages de TD qui ne sont pas auto-correctives ; la licence de la fiche Python
de SNT, faite d'après la fiche Compute-it, qui n'est pas connue ; deux sites de collègues qui ne
sont qu'en `http://` ; les critères de l'éditeur de notebooks Capytale de l'enseignant, à noter.
D'autres sont des rappels à relire, souvent normaux : une notion de première revue en terminale,
par exemple. D'ici là, la validation avec `--strict` (ci-dessous) échoue.

Les fiches écrites le 12 novembre 2026 ont le statut « à revoir » : l'enseignant les relira. Le
Système d'exploitation humain, jamais essayé en classe et pas fini, a le statut « brouillon ».
L'onglet « Bibliothèque » les affiche toutes, avec leur statut ; les rubriques, elles, montrent
celles que la vitrine place (depuis le 17 novembre 2026). Les huit ressources récupérées des
conversations (quatre fiches de réseaux de terminale, les commandes Linux de première et leur
corrigé, la fiche des erreurs Python, le diaporama sur l'IA en SNT, la grille du Grand oral) sont
en ligne dans les dossiers `fichiers/` des rubriques et dans la bibliothèque ; la vitrine place
déjà le diaporama sur l'IA (section « Intelligence artificielle » de SNT) et la grille du Grand
oral (NSI terminale, « Préparer le bac »), pas encore les six autres.

Il en va de même pour les 21 activités Capytale ajoutées le 16 novembre 2026, à partir des
exports de l'enseignant : 19 fiches nouvelles et deux fiches complétées (le sapin des fonctions
et le Pokédex), au statut « à revoir ». Leurs fichiers sont dans les dossiers `fichiers/capytale/`
des rubriques (voir [L'organisation du dépôt](ORGANISATION.md#les-activités-capytale)) : le
notebook, sorties vidées, sans donnée d'élève, une page de lecture et les fichiers à joindre ; leur
lien principal est la page de lecture. Les activités qui ne nomment pas d'autre auteur·rice sont
attribuées à l'enseignant, à confirmer. Celles de collègues sont hébergées avec toute la chaîne de
leurs crédits, seulement quand leur licence permet de les diffuser, et gardent cette licence : la
fiche le dit (`licence`, `credits`), et trois d'entre elles sont sous licence non commerciale
(voir [Licence](../README.md#licence)). Quand un original public existe, la fiche le donne aussi en
« Code source ». Les activités sans auteur nommé ou sans licence connue sont restées de côté.

De même pour quatre ressources tirées, le 16 novembre 2026, d'une archive de projets de
l'enseignant, au statut « à revoir » : la découverte des listes (sujet et corrigé, notebooks,
`nsi-terminale/fichiers/decouverte-listes/`), l'Opération GHOST, la version de première de MIRAGE
(`nsi-premiere/fichiers/operation-ghost/`), le TP de SNT « le reboucheur de donuts », une page web
en 20 défis (`snt/fichiers/web-interview-donuts/`), et le voyageur de commerce à Mayotte, une page
sans connexion (`nsi-terminale/fichiers/voyageur-de-commerce-mayotte/`). Les bibliothèques que le
TP des donuts emploie (Bootstrap, reveal.js) sont copiées dans son dossier, avec leur licence : la
page ne charge rien d'un autre site.

De même pour les cours, TD, devoirs et contrôles de NSI faits avec Johanne Bakalara, tirés le
16 novembre 2026 de leurs projets Overleaf, au statut « à revoir » : chaque dossier garde ses PDF
et leurs sources LaTeX (`source/`, avec un `LISEZMOI.md`). Les 20 contrôles continus (dossiers
`cc-prem-*` et `cc-term-*`) sont publiés avec leurs 24 corrigés détaillés, écrits le 17 novembre
2026 à la demande de l'enseignant et donnés au rôle « corrigé » de leur fiche ; comme pour les
autres évaluations, rien n'est caché pour le moment.

De même pour quatorze ressources tirées, le 16 novembre 2026, d'une archive de cours de
l'enseignant, au statut « à revoir » : les cours et TD des bases de Python, en pages et en PDF
(`nsi-premiere/fichiers/bases-python/`), le vocabulaire de NSI, l'architecture matérielle et les
systèmes d'exploitation de terminale (`nsi-terminale/fichiers/architecture-os/`), la fiche action
contre le cyberharcèlement, le questionnaire d'orientation pour Parcoursup (sur papier : sa fiche
le signale dans `donnees_eleves`) et trois séances de SNT faites avec Johanne Bakalara
(Alien Python, le binaire et le contrôle sur le système d'exploitation).

Pour valider les données, depuis le dossier du site : `python3 scripts/valider_donnees.py`
(Python 3 seul, rien à installer ; avec `--strict`, les avertissements bloquent aussi). Chaque
message donne le fichier et le champ. Le script signale comme erreur, entre autres, un lien
principal vers GitHub, un identifiant en double, une référence inexistante (une notion absente
du thésaurus comprise), un document sans réglage de visibilité, et tout ce qui ressemble à un
mot de passe, un identifiant ou une clé secrète. Depuis le 21 novembre 2026, il refuse aussi
l'ancienne adresse d'un dépôt renommé (`babash.github.io/<ancien nom>/…`,
`github.com/babash/<ancien nom>`…, en toutes casses), dans les fiches et la vitrine : les dépôts
sont renommés sans redirection. L'ancienne adresse de leur site ne mène nulle part, et celle du
dépôt sur GitHub ne tient qu'à une redirection de GitHub, qui cesse si un dépôt reprend l'ancien
nom. Les notes datées
d'une fiche gardent les adresses de leur époque. La liste des renommages est dans
`scripts/depots-renommes/`, un fichier par dépôt, ajouté avec le commit qui corrige ses adresses ;
ses tests : `python3 -I -B scripts/tests/test_depots_renommes.py`. Il vérifie aussi le thésaurus lui-même :
notions plus larges et associées existantes, hiérarchie sans cycle, libellés préférés uniques
(la recherche compare les racines des mots : « test » et « Tests » se confondraient), historique
cohérent. Les anciens rôles des notions (`enseignees`, `evaluees`) sont refusés depuis la
conversion des fiches du 13 novembre 2026 (`scripts/convertir_notions_t64.py`) ; l'option
`--anciens-roles signaler` les tolère encore, pour vérifier une copie pas encore convertie. Avec `--avant F`, il compare le thésaurus à une version précédente `F` (celle de
`main`, par exemple : `git show origin/main:donnees/referentiels/notions.json > F`) : une notion
de `F` qui a disparu est une erreur. Ses tests : `python3 -I -B scripts/tests/test_notions.py`.

Le format en détail, pour l'enseignant et pour les agents : [`donnees/README.md`](../donnees/README.md).
