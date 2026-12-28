# QCM Pronote

Les QCM de NSI et de SNT, au format XML Moodle, que Pronote importe et exporte. Auteur : Babash - NSI Tani Malandi, licence CC BY-SA 4.0 (le code des outils : MIT).

Chaque quiz suit la règle 22 de la philosophie éducative :
- des QCU à 4 options, une seule juste, et trois distracteurs tirés d'erreurs typiques ;
- un feedback bienveillant et explicatif pour chaque option, au tutoiement ;
- l'objectif affiché au début de chaque question, et un nom « [Thème] … » ;
- du code coloré, exécuté et vérifié ;
- une bonne réponse jamais mise en avant, placée sans motif.

## Les quiz

17 quiz, 305 questions. Chacun s'ouvre sur un texte adressé à l'élève, en tête de la question 1 (voir « Ouverture et informations »). Chaque quiz a trois fichiers, dans `qcm/<niveau>/` :
- `<id>.xml` : le fichier à importer dans Pronote ;
- `<id>.html` : l'aperçu **élève**, avec les questions et les options dans l'ordre du fichier, sans aucune marque de la bonne réponse et sans les retours ;
- `<id>-corrige.html` : le **corrigé enseignant·e**, où chaque bonne réponse est écrite en toutes lettres (« Bonne réponse : C »), avec tous les retours. Il ne se donne pas aux élèves.

| Niveau | Notion | Questions | Fichier à importer | Aperçu élève | Corrigé |
|---|---|---|---|---|---|
| Seconde (SNT) | Photographie numérique : pixels, couleurs RVB, traitement d'image | 19, 25 minutes | [`snt/snt-pixels-couleurs.xml`](snt/snt-pixels-couleurs.xml) | [aperçu](snt/snt-pixels-couleurs.html) | [corrigé](snt/snt-pixels-couleurs-corrige.html) |
| Première | Écriture binaire, texte en ASCII, transistor et mémoires | 12, 20 minutes | [`nsi-premiere/nsi1-binaire-architecture.xml`](nsi-premiere/nsi1-binaire-architecture.xml) | [aperçu](nsi-premiere/nsi1-binaire-architecture.html) | [corrigé](nsi-premiere/nsi1-binaire-architecture-corrige.html) |
| Première | Écriture d'un entier en base 2 et en base 16 (version condensée du 15/12) | 12 (8 QCU, 2 choix multiples, 1 appariement, 1 réponse numérique), 20 minutes | [`nsi-premiere/nsi1-bases-2-et-16.xml`](nsi-premiere/nsi1-bases-2-et-16.xml) | [aperçu](nsi-premiere/nsi1-bases-2-et-16.html) | [corrigé](nsi-premiere/nsi1-bases-2-et-16-corrige.html) |
| Première | Types, expressions et affectations | 20 (dont 1 appariement, 1 réponse numérique), 25 minutes | [`nsi-premiere/nsi1-types-expressions.xml`](nsi-premiere/nsi1-types-expressions.xml) | [aperçu](nsi-premiere/nsi1-types-expressions.html) | [corrigé](nsi-premiere/nsi1-types-expressions-corrige.html) |
| Première | Conditions : if, elif, else | 21, 30 minutes | [`nsi-premiere/nsi1-conditions-1.xml`](nsi-premiere/nsi1-conditions-1.xml) | [aperçu](nsi-premiere/nsi1-conditions-1.html) | [corrigé](nsi-premiere/nsi1-conditions-1-corrige.html) |
| Première | Conditions : blocs imbriqués et erreurs | 17, 30 minutes | [`nsi-premiere/nsi1-conditions-2.xml`](nsi-premiere/nsi1-conditions-2.xml) | [aperçu](nsi-premiere/nsi1-conditions-2.html) | [corrigé](nsi-premiere/nsi1-conditions-2-corrige.html) |
| Première | Listes Python | 16 (dont 1 choix multiple), 25 minutes | [`nsi-premiere/nsi1-listes.xml`](nsi-premiere/nsi1-listes.xml) | [aperçu](nsi-premiere/nsi1-listes.html) | [corrigé](nsi-premiere/nsi1-listes-corrige.html) |
| Première | Dictionnaires Python | 20, 25 minutes | [`nsi-premiere/nsi1-dictionnaires.xml`](nsi-premiere/nsi1-dictionnaires.xml) | [aperçu](nsi-premiere/nsi1-dictionnaires.html) | [corrigé](nsi-premiere/nsi1-dictionnaires-corrige.html) |
| Première | Lire les erreurs de Python (sans fonctions) | 15, 25 minutes | [`nsi-premiere/nsi1-erreurs-python-1.xml`](nsi-premiere/nsi1-erreurs-python-1.xml) | [aperçu](nsi-premiere/nsi1-erreurs-python-1.html) | [corrigé](nsi-premiere/nsi1-erreurs-python-1-corrige.html) |
| Première | Lire les erreurs de Python (avec des fonctions) | 15, 25 minutes | [`nsi-premiere/nsi1-erreurs-python-2.xml`](nsi-premiere/nsi1-erreurs-python-2.xml) | [aperçu](nsi-premiere/nsi1-erreurs-python-2.html) | [corrigé](nsi-premiere/nsi1-erreurs-python-2-corrige.html) |
| Première | Coût d'un algorithme : compter les opérations | 20, 30 minutes | [`nsi-premiere/nsi1-cout-1-compter.xml`](nsi-premiere/nsi1-cout-1-compter.xml) | [aperçu](nsi-premiere/nsi1-cout-1-compter.html) | [corrigé](nsi-premiere/nsi1-cout-1-compter-corrige.html) |
| Première | Coût d'un algorithme : ordres de grandeur | 20, 25 minutes | [`nsi-premiere/nsi1-cout-2-ordres-de-grandeur.xml`](nsi-premiere/nsi1-cout-2-ordres-de-grandeur.xml) | [aperçu](nsi-premiere/nsi1-cout-2-ordres-de-grandeur.html) | [corrigé](nsi-premiere/nsi1-cout-2-ordres-de-grandeur-corrige.html) |
| Première | Ligne de commande (Linux) | 20 (dont 1 appariement, 3 textes à trous à listes), 25 minutes | [`nsi-premiere/nsi1-ligne-de-commande.xml`](nsi-premiere/nsi1-ligne-de-commande.xml) | [aperçu](nsi-premiere/nsi1-ligne-de-commande.html) | [corrigé](nsi-premiere/nsi1-ligne-de-commande-corrige.html) |
| Terminale | Programmation orientée objet | 20, 35 minutes | [`nsi-terminale/nsit-poo-1.xml`](nsi-terminale/nsit-poo-1.xml) | [aperçu](nsi-terminale/nsit-poo-1.html) | [corrigé](nsi-terminale/nsit-poo-1-corrige.html) |
| Terminale | SQL : modèle relationnel et requêtes | 20, 30 minutes | [`nsi-terminale/nsit-sql-1-requetes.xml`](nsi-terminale/nsit-sql-1-requetes.xml) | [aperçu](nsi-terminale/nsit-sql-1-requetes.html) | [corrigé](nsi-terminale/nsit-sql-1-requetes-corrige.html) |
| Terminale | SQL : jointures et mises à jour | 20, 30 minutes | [`nsi-terminale/nsit-sql-2-jointures-mises-a-jour.xml`](nsi-terminale/nsit-sql-2-jointures-mises-a-jour.xml) | [aperçu](nsi-terminale/nsit-sql-2-jointures-mises-a-jour.html) | [corrigé](nsi-terminale/nsit-sql-2-jointures-mises-a-jour-corrige.html) |
| Terminale | Arbres binaires et ABR (révision), avec les arbres dessinés | 18 (9 QCU, 2 choix multiples, 4 nombres, 1 réponse courte, 1 association, 1 texte à trous), 35 minutes | [`nsi-terminale/nsit-arbres-revision.xml`](nsi-terminale/nsit-arbres-revision.xml) | [aperçu](nsi-terminale/nsit-arbres-revision.html) | [corrigé](nsi-terminale/nsit-arbres-revision-corrige.html) |

Les deux quiz de conditions conviennent aussi en seconde (SNT, partie programmation), comme « Types, expressions et affectations ».

Le coût des algorithmes est rangé en première : c'est là qu'il est au programme (parcours séquentiel, tris, dichotomie). Les deux quiz servent aussi de rappel en terminale.

« Binaire et architecture » réunit les 12 questions retirées du quiz SNT (le binaire, le texte et l'architecture sont au programme de NSI 1re). Il est plus court que les autres : il se prête à une séance courte (20 minutes environ).

**Les fichiers XML restent dans ce dépôt public**, même s'ils contiennent les réponses (Pronote en a besoin à l'import) : l'enseignant a décidé le 20/11/2026 que la fuite d'un corrigé ne l'inquiète pas à ce stade.

## Importer un quiz dans Pronote
1. Télécharger le fichier `.xml` du quiz (et non un des aperçus `.html`) : sur GitHub, ouvrir le fichier, puis « Download raw file » (télécharger le fichier brut).
2. Dans le **client** Pronote : clic droit dans la liste des QCM, « Importer des QCM », « Depuis des fichiers XML » (le geste de l'enseignant pour les essais du 8/12).
3. Choisir le fichier. Pronote crée les questions, avec le titre du quiz (par exemple « QCM Pronote : NSI 1re · Les listes Python »), le niveau et la matière indiqués dans le fichier. **Un QCM déjà importé sous son ancien nom n'est pas remplacé** : le nouvel import en ajoute un second, sous le nouveau nom (« QCM Pronote : … ») ; supprimer l'ancien à la main dans Pronote si l'on n'en veut qu'un.
4. Relire le QCM dans Pronote avant de le donner, surtout la première fois : le code doit être coloré et bien indenté, et chaque option doit avoir son retour. Le corrigé `…-corrige.html` aide à cette relecture.
5. Le donner aux élèves comme un devoir ou une évaluation, avec la correction et les retours affichés après chaque réponse : ce sont des quiz formatifs, et l'ouverture dit à l'élève « lis le retour » (ce réglage du devoir n'a pas encore été vu dans Pronote : à essayer ; la notation des choix multiples en tout ou rien aussi). Coller dans la consigne du devoir le texte « Consigne du devoir », en tête du corrigé (et dans le commentaire en tête du fichier XML).

La bonne réponse est déjà placée dans un ordre équilibré et sans motif : le mélange des réponses n'est pas nécessaire. S'il est activé dans Pronote, il reste sans danger.

## Ce qui reste à essayer à l'import
Les fichiers reprennent les balises que Pronote exporte lui-même : `name`, `questiontext`, `externallink`, `usecase`, `defaultgrade`, `single`, `answer` et `feedback`. On y ajoute `shuffleanswers` sur les QCU et `tolerance` sur les réponses numériques. Le fichier `essais/essai-import.xml` sert à essayer, dans un QCM de test, ce qui n'est pas encore sûr :

| Essai | Question à se poser | Si ça marche | Sinon |
|---|---|---|---|
| 1 | Pronote accepte-t-il `<penalty>`, `<hidden>` et `<generalfeedback>` ? Le texte « À retenir » s'affiche-t-il ? | on pourra ajouter un « À retenir » à chaque question | on ne les ajoute pas : ils manquent déjà aux fichiers actuels, sans gêner l'import |
| 2 | Les options qui contiennent `<` (par exemple `<__main__.Segment object at 0x…>`, `profondeur < 20`, `a<b`) s'affichent-elles en entier ? Les espaces multiples sont-ils gardés ? | rien à changer | signaler les options concernées à l'Atelier des quiz : elles seront réécrites |
| 3 | L'appariement affiche-t-il son explication générale ? | on l'ajoutera aux appariements (pour l'instant, elle n'est que dans l'aperçu) | l'explication reste dans l'aperçu |
| 4 | La réponse numérique avec `<tolerance>` est-elle acceptée ? | rien à changer | retirer `tolerance` dans `construire_qcm.py` |

Il faut aussi vérifier que les textes à trous (`cloze`, avec `{:SHORTANSWER:…}` et `{:MULTICHOICE:…}`) s'affichent bien à l'intérieur d'un bloc de code.

## Ce qui passe dans Pronote (essais de l'enseignant, client Pronote, 8/12/2026)

La référence pour tout nouveau QCM. Essais : `essais/arbres/` (première série), `essais/arbres-vectoriel/` (seconde série), `essais/arbres-association/` (essai 21 : retours et explication générale d'une association et d'un choix multiple, pas essayé à ce jour), `essais/arbres-complet/` (le QCM des arbres entier, sous un nom d'essai : essai 22, 20 questions, après la Critique T287 ; essai 23, 18 questions ; essai 24, 18 questions après la Critique T291, importé le 8/12 ; essai 25, la version publiée, qui ne diffère de l'essai 24 que par des textes) ; un fichier par chose essayée, chacun avec un nom de QCM parlant.

| Ce qu'on met dans le fichier | Résultat |
|---|---|
| Choix unique, choix multiple, nombre, réponse courte, association, texte à trous **à listes** (`{:MULTICHOICE:}`) : les types de l'essai 04 (l'essai 00 est un choix unique copié d'un QCM publié) | s'importent et s'affichent (essais 00 et 04) |
| Les 16 QCM publiés avant le 8/12, fichiers entiers (exports de Pronote retouchés), dont les 3 textes à trous **à compléter au clavier** (`{:SHORTANSWER:}`) de « base 2 et base 16 » (questions 16, 20 et 21 de la version de 21 questions, retirées par le condensé du 15/12) | s'importent (enseignant, 8/12, 11:15 : « les 16 QCM du site s'importent bien ») ; **l'affichage des cases à taper dans le code et leur notation n'ont pas été regardés : à essayer dans Pronote** (essai 26 ; plus aucun QCM publié n'a cette forme depuis T375) |
| Les 16 QCM avec leur ouverture (T313, T317 : texte en tête de la question 1, `&nbsp;` avant « ? » et « : ») | **à essayer dans Pronote** : même forme que l'ouverture du QCM des arbres (importé), mais pas encore importés ; essai 26 (`essais/ouvertures/`, le QCM « base 2 et base 16 » sous un nom d'essai) |
| Retours d'une réponse fausse précise (nombre, réponse courte, avec `*` pour toute autre réponse) et d'un choix de liste (`#retour` du texte à trous) | affichés après la réponse (05) |
| Image PNG à la façon de Pronote : `<image_base64>` après `<questiontext>`, base64 en lignes de 76 caractères, `<editeur>0</editeur>` | affichée, à la bonne taille avec un PNG à 2 pixels par pixel (01, 02, 03) |
| **SVG écrit dans le texte de l'énoncé** (attributs de présentation seulement, fond blanc dessiné, police du système) | **affiché** (10), quatre arbres aussi (15) |
| SVG dans une balise `<img src="data:image/svg+xml…">` (base64 ou encodé en adresse) | affiché (11, 12) ; mais un PNG en `<img src="data:…">` ne l'est pas (07, message « Certaines images n'ont pas pu être récupérées ») : forme incertaine, non retenue |
| L'arbre en HTML et CSS en ligne (ronds, traits tournés par `transform`) | affiché (13) ; non retenu (dépend de `transform`) |
| **Des SVG à la place du texte des options** (`<answer format="html">`) | **affichés** (17) |
| Un dessin dans le **retour** d'une réponse | **l'import échoue, sans message** (16) : jamais de dessin dans un retour |
| Type `description` (écran sans réponse) | retiré à l'import (06) |
| `<info>`, `<idnumber>` dans la catégorie, `<tags>` | ignorés : il ne reste que le nom, le niveau et la matière (08) |
| **Une espace insécable dans un retour** (`&nbsp;`, essai 27a ; U+00A0, essai 27b ; `essais/insecables/`) | **à essayer dans Pronote** : aucun QCM importé n'en a. D'ici là, aucun fichier publié n'en porte ; dans le **corrigé** (HTML), les calculs courts et la ponctuation double des retours ne se coupent plus (`retour_html`, `construire_qcm.py`, T468) : l'affichage seul change, pas le texte |
| **Le QCM des arbres entier** (essai 24 : 18 questions, 19 SVG, un choix multiple à options-dessins, des points négatifs dans les choix multiples, `<hr>`, `<wbr>`) | **importé, et il apparaît ; le choix multiple à options-dessins (question 10) s'affiche** (enseignant, client Pronote, 8/12, 15:32 : « import ok, question 10 ok ») |
| Un fichier qui mélangeait `<file>` + `@@PLUGINFILE@@`, SVG, images dans les réponses, `description`, `<info>`, `<tags>` | « importé » sans apparaître dans la liste : **une seule forme refusée peut faire disparaître tout le QCM, sans message** |

Règles qui en découlent : aucune balise hors de celles des exports de Pronote (et des formes ci-dessus) sans un essai qui le prouve ; un essai = un fichier = une chose essayée.

### À regarder dans Pronote (pas encore vu)
L'import réussit ; ces points ne se voient qu'en faisant le QCM, ou dans ses résultats :
- le code (Q9, Q13 à Q16, Q18) : l'indentation, le passage à la ligne, et **aucun « <wbr> » affiché en texte** ;
- le moment où s'affichent les retours : après chaque question, ou à la fin du devoir (dans ce cas, compter 40 minutes) ;
- la notation de l'association (Q7) et du texte à trous (Q18 : sur 1 point ou sur 2) ;
- les points négatifs des choix multiples (Q3, Q10) si l'on assouplit leur correction dans Pronote ;
- la numérotation des options : si Pronote les numérote de 1 à 4 au lieu de A à D, le corrigé donne aussi le rang de chaque bonne réponse (« la troisième option… numéro 3 ») ;
- la vue des résultats pour des options-dessins (Q9, Q10) : le corrigé donne l'erreur visée de chaque dessin.

### Les règles de la Critique T287 (8/12), contrôlées par `verifier_qcm.py` pour les QCM écrits depuis
1. La bonne option n'est jamais l'option à part : aucun mot, nombre ou signe commun aux trois distracteurs ne lui manque.
2. Dans une question « au plus », « au moins », « pire cas »…, la bonne valeur n'est pas l'extrême des options ; sinon, la question se pose en nombre à saisir.
3. Un retour qui affirme un chemin, un côté, un compte ou une valeur est produit ou contrôlé par le script de calcul du quiz (`AFFIRMATIONS`, comparées mot pour mot aux retours).
4. Le corrigé et la fiche ne décrivent que ce que contient le fichier importé ; un retour écrit mais non envoyé est marqué « non envoyé ».
5. Deux questions ne dessinent pas la même forme d'arbre.
6. Aucun « < » ni « > » dans un retour : on écrit « plus petit que », « plus grand que ».
7. Le code et les consoles passent à la ligne, avec un retrait de suite (réglage `code_souple`) : rien ne sort du cadre ni ne défile de côté à 320 px.

## Les arbres dessinés et les réglages (T282)

- **Forme retenue (chef d'orchestre, par délégation, 8/12)** : le SVG écrit dans le texte (`reglages.forme_image: "svg"`). Repli d'un mot : `"pronote"` (l'image PNG de l'essai 01) ; `"html"` existe aussi.
- **Quatre dessins à comparer** (`reglages.dessins_en_options: true`) : les options sont les dessins eux-mêmes, sans étiquette, à 85 % de leur taille. Sur un téléphone, ils se suivent l'un sous l'autre, chacun lisible ; si Pronote mélange les réponses, rien ne devient faux (aucune étiquette « Arbre k ») ; le corrigé montre chaque dessin avec « Bonne réponse » ou « Distracteur ». L'autre forme, gardée en réglage (`false`, et forme `pronote`) : une grille des quatre arbres étiquetés « Arbre 1 » à « Arbre 4 » dans l'énoncé, et des options en texte.
- **Les dessins** : `outils/dessiner_arbres_qcm.py` (géométrie de l'outil des TD des arbres, importé sans modification, agrandie de 1,15 ; style du site ; police du système Arial, Helvetica ou sans-serif dans Pronote ; fond blanc dessiné, donc lisibles en mode sombre ; `role="img"`, `aria-label` et `<title>` qui décrivent l'arbre sans réponse ; ni `id`, ni classe, ni `<style>`, ni script). Les PNG du repli sont dans `<niveau>/<id>-dessins/` (`construire_qcm.py --dessins`). Un SVG se réduit à la largeur de l'écran (`max-width: 100%`) : dans l'aperçu, le plus petit texte d'un nœud mesure 13,1 px à 320 px, et 13,6 px à 768 et 1440 px.
- **Les réglages d'un quiz** (champ `reglages` de la source ; liste et valeurs par défaut dans `REGLAGES` de `construire_qcm.py`) : la forme des dessins, les dessins en options, `<editeur>`, la place de l'ouverture, le bloc enseignant·e, les mots-clés `<tags>`, les retours d'une association, par valeur fausse et par choix de liste, la couleur de l'objectif, les consignes (`tu` ou `impersonnel`), une version plus courte (`questions_retirees`), les lettres justes imposées (`positions`). `en_qcu` (liste d'identifiants) pose en choix unique une réponse courte, une association ou un texte à trous qui a son `repli_qcu`.
- **Contrôles ajoutés** à `verifier_qcm.py` : aucune balise hors de celles de Pronote, sauf réglage ; aucun dessin dans un retour ; chaque SVG bien formé, avec fond blanc et texte de remplacement, sans élément ni attribut interdit ni police embarquée ; image PNG valide (base64, signature, lignes de 76 caractères) ; dessins à jour, contrastes du dessin à 7:1, largeur (340 px pour un arbre, 460 pour une grille) ; option juste = lettre = dessin ; texte d'ouverture de 40 et 60 mots au plus ; retours des valeurs fausses ; et le **script de calcul** du quiz (`sources/<niveau>/<id>-calculs.py`), qui recalcule chaque réponse, programme chaque erreur typique et compare à la source.

### Les décisions de l'enseignant du 8/12 sur le QCM des arbres (T290)
- **18 questions, 35 minutes** : la version publiée. Durée calculée question par question (temps d'un·e élève moyen·ne × 1,5, plus la lecture des retours). Les deux questions retirées de la version de 20 sont gardées en entier dans la source (champ `retirees`).
- **Consignes au tutoiement**, comme les TD (« Écris un nombre. », « Coche toutes les bonnes réponses, et seulement elles. ») : réglage `consignes: "tu"` ; `"impersonnel"` reste possible d'un mot.
- **Le retour d'une réponse presque juste dit d'abord ce qui est juste**, puis pose une question d'enseignant·e sur le seul pas fautif. Modèle : « Le chemin jusqu'à 26 est juste. Au dernier pas, compare 24 et 26 : de quel côté va la clé la plus petite ? ». Il ne donne ni la bonne réponse, ni la fin du raisonnement. Ce qu'il dit juste ne suffit pas à cocher la bonne case : il ne reprend pas le mot qui distingue la bonne option, et, dans un choix unique, au moins deux autres options restent compatibles avec lui (contrôle `ne_designe_pas` du script de calcul). Les retours des réponses franchement fausses gardent leur forme : l'erreur nommée, puis une question.
- **Une valeur fausse qui a plusieurs causes** (règle R1, chef d'orchestre par délégation, 8/12, après la Critique T291) : son retour ne dit « c'est juste », « bien », « le bon »… que si c'est vrai pour toutes ses causes. Le script de calcul énumère les erreurs programmées (oubli d'un nœud, autre chemin, autre convention, côté inversé à chaque pas) et refuse un tel retour s'il n'est pas marqué `retour_toutes_causes`, de l'empreinte du texte relu (changer le texte annule la marque). Exemples : Q1, « 3 » vient d'oublier la racine H, d'oublier U, ou de compter des arêtes, et le retour dit « Tu n'as pas tout compté » ; Q16, « 4 » vient aussi d'oublier le premier appel, et le retour dit « Compte un appel par nœud visité, le premier compris ».
- **Le corrigé donne le rang de chaque bonne réponse** (« la troisième option… numéro 3 si Pronote numérote les options ») et **l'erreur visée de chaque dessin** (champ `erreur`), et, dans un choix multiple, celle de qui ne coche pas une bonne case (`erreur_si_non_coche`) : quand les options sont des dessins, c'est la seule clé des statistiques de Pronote (règle R3 de la Critique T291).
- **Les contrôles s'essaient à l'envers** (règle R2) : `python3 -I qcm/outils/essais_a_l_envers.py` fabrique, pour chaque règle, des cas qui l'enfreignent sous plusieurs formes, et vérifie qu'ils sont refusés (et que le QCM des arbres passe).
- **Pour l'enseignant·e, deux phrases vraies** (Pronote ne garde que le nom, le niveau et la matière : elles sont dans la fiche) : si Pronote n'affiche les retours qu'à la fin, compter 40 minutes ; si l'on fait refaire le QCM à un·e élève, plusieurs retours l'aident à trouver la réponse au second passage.
- **Écart connu à la décision du 7/12 (code qui passe à la ligne)** : la ligne passe à la suite, avec un retrait de 2 caractères, mais **sans la flèche** de continuation des TD. D'après les essais, Pronote garde les styles écrits dans les balises (aucune feuille de style n'a été essayée) : sans `::before`, pas de flèche possible sans ajouter un caractère dans le code lui-même (qu'on recopierait).
- **Les lettres justes** peuvent être imposées (réglage `positions`), contrôlées comme les autres : celles tirées de l'identifiant donnaient ADABCBDCA, où ADA et BCB se répondent.

### Ouverture et informations (enseignant, 8/12)
Chaque QCM Pronote s'ouvre sur un texte adressé à l'élève : à quoi il sert, les notions, le nombre de questions et la durée, comment on répond, un brouillon, un mot de mise en confiance ; il ne donne aucune réponse. Pronote retire le type `description` : ce texte est donc **en tête de l'énoncé de la question 1** (40 mots au plus, séparé de la question par un filet) et, en version un peu plus longue (60 mots au plus, avec « Tu vérifies que tu sais… »), **dans la consigne du devoir**, à coller dans Pronote (il est en tête du corrigé, dans le commentaire du fichier et dans la fiche du site). Si l'enseignant·e mélange les questions dans Pronote, seule la consigne reste en premier.

Pour l'enseignant·e, Pronote ne garde que le nom du QCM (« QCM Pronote : … »), le niveau et la matière de la catégorie. Le reste (notions et programme, objectif, moment conseillé, durée, nombre et types de questions, « tout se corrige seul », barème, auteur, licence, adresse de la fiche, version et date) est dans le commentaire en tête du fichier, dans le corrigé et dans la fiche du site. Sources : champs `ouverture` et `enseignant` (modèle : `sources/nsi-terminale/nsit-arbres-revision.json`).

**Les 17 QCM ont leur ouverture et leur bloc pour l'enseignant·e (T313, 14/12)**, sous la forme exacte du QCM des arbres, la seule dont l'import est confirmé : nom « QCM Pronote : … » (le titre de la fiche du site), niveau et matière dans la catégorie ; ouverture en tête de la question 1 ; consigne du devoir et bloc pour l'enseignant·e dans le commentaire en tête du fichier et dans le corrigé. Pour les 16 QCM écrits avant le 8/12 :
- **rien d'autre ne change dans le fichier** : leurs réglages (`objectif_couleur: true`, code sans passage à la ligne, positions tirées de l'identifiant) gardent chaque question à l'octet près. `python3 -I qcm/outils/controler_ouverture.py` le prouve contre `origin/main` (ou `--ref <commit>`) : en-tête identique hors commentaire et nom ; question 1 identique une fois l'ouverture retirée ; questions 2 à n identiques à l'octet ;
- **la durée** est calculée par `python3 -I qcm/outils/duree_qcm.py` (`--detail <id>` pour le détail) : temps de chaque question selon un barème écrit (lecture, lignes de code, réflexion selon le type, et, depuis T317, **15 s par étape de calcul** pour une question à calcul en plusieurs étapes : champ `calcul` de la question dans la source, une étape = un produit, une division, une somme, la conversion d'un chiffre ou un état à noter dans une trace longue), calé sur la table du QCM des arbres, × 1,5 (« mes élèves sont 1,5 fois plus lents »), + 15 s de retour par question, + 30 s d'ouverture, arrondi aux 5 minutes supérieures ;
- durées avant / après le temps de calcul (T317, Critique T314) : base 2 et 16, 35 → 45 minutes ; binaire et architecture, 15 → 20 ; coût 1, 25 → 30 ; programmation objet, 30 → 35 ; les 12 autres ne changent pas ; le QCM des arbres reste à 35 (il n'a pas de champ `calcul`) ;
- `nombres_en_lettres` (champ de l'ouverture) écrit « Douze questions, vingt minutes » quand la réponse de la question 1 est ce nombre (binaire et architecture : 1100 en binaire, réponse 12) ;
- le réglage `regles_t287: false` les dispense des règles de la Critique T287, écrites pour les QCM conçus depuis ; leurs écarts à ces règles et ceux de leurs fiches sont des points « à relire », pas des erreurs ;
- `verifier_qcm.py` refuse un QCM sans ouverture, avec une ouverture ailleurs qu'en tête de la question 1, de plus de 40 mots en tête de la question 1 ou de plus de 60 mots dans la consigne du devoir, sans bloc pour l'enseignant·e, ou dont le nom n'est pas « QCM Pronote : … » (essayé à l'envers par `essais_a_l_envers.py`) ;
- **le bloc pour l'enseignant·e se lit dans le fichier produit** (T317, Critique T314) : le libellé d'un texte à trous vient de ses trous dans le XML (`{:MULTICHOICE:}` : « à listes » ; `{:SHORTANSWER:}` : « à compléter au clavier ») ; les lignes « Programme (2019) » sont les intitulés exacts de `donnees/referentiels/programmes.json` ; le bloc ne dit plus « et la difficulté monte » (non vérifié, faux pour « Conditions 2 ») ; il dit le réglage du devoir dont dépend « lis le retour » (à essayer) ; « comment on répond » est écrit par le générateur à partir des types (« tu cliques sur une seule réponse », sinon « tu cliques, coches, tapes, relies ou choisis » selon les types présents) ; espace insécable avant « ? » et « : » dans l'ouverture et la consigne. Le réglage `bloc_t317: false` garde le QCM des arbres tel qu'il a été importé et publié. `verifier_qcm.py` contrôle les trois premiers points, et `essais_a_l_envers.py` les essaie à l'envers.

La ligne « Objectif » du QCM des arbres n'a pas de couleur imposée (réglage `objectif_couleur`) : elle suit le thème de Pronote. Les 16 QCM publiés l'écrivent en gris `#3b3b3b`, sans fond : à revoir si Pronote a un mode sombre.

## Le code affiché
D'après la décision de l'enseignant du 20/11/2026, le code se lit aussi imprimé en noir et blanc :
- fond clair, contraste d'au moins 7:1 pour chaque couleur ;
- mots-clés en gras, fonctions soulignées, chaînes en italique, commentaires en gris italique ;
- un filet par niveau d'indentation, sur une bande grise ;
- consoles compactes : une ligne de console par ligne de texte ; le message d'erreur est en couleur, et son type (par exemple `TypeError`) en gras ;
- « trouve l'erreur » : toujours le message réel et complet de Python 3.13, ou de SQLite pour le SQL, vérifié par exécution.

## Les retours et les noms
- Un retour qui dit « tu as fait telle erreur » n'est écrit que si le calcul ou l'exécution montre que cette erreur mène bien à l'option. Sinon, le retour explique seulement la bonne démarche.
- Le nom et l'objectif d'une question disent la compétence travaillée, jamais la réponse : aucun mot de la seule bonne option n'y figure.
- Les choix d'une liste déroulante (texte à trous) et les lignes d'un appariement sont mélangés de façon stable : leur ordre ne donne pas la solution.

## Construire et vérifier
Les quiz s'écrivent dans `sources/<niveau>/<id>.json`. Les fichiers XML, les aperçus élève et les corrigés sont produits par un outil : on ne les modifie jamais à la main.

```bash
python3 -I qcm/outils/construire_qcm.py   # écrit qcm/<niveau>/<id>.xml, <id>.html et <id>-corrige.html
python3 -I qcm/outils/verifier_qcm.py     # contrôle tout ; code de sortie 1 en cas d'erreur
```

`verifier_qcm.py` contrôle :
- la structure : XML bien formé et à jour, balises obligatoires ;
- les QCU : 4 options, une seule juste, des options toutes différentes ;
- les feedbacks : au moins 40 caractères, au tutoiement, sans formule sèche ;
- l'objectif affiché au début, et le nom de chaque question ;
- les positions de la bonne réponse : équilibrées, sans série, sans motif ;
- la longueur de la bonne réponse : elle ne doit pas la faire repérer (erreur si elle est nettement la plus longue dans plus de 40 % des QCU ; avertissement si elle est simplement la plus longue dans plus de 40 % des QCU) ;
- les aperçus : l'aperçu élève ne marque jamais la bonne réponse, ne montre aucun retour et garde l'ordre du XML ; le corrigé écrit « Bonne réponse : X » pour chaque QCU ;
- les contrastes des couleurs du code (7:1 au moins), et une coloration qui se lit aussi en noir et blanc ;
- les consoles : chaque message d'erreur est coloré, et une console SQL affiche le vrai message de SQLite ;
- l'ordre : la bonne réponse d'une liste déroulante ne suit pas le numéro du trou, et un appariement n'est pas rangé dans l'ordre de la solution ;
- les noms et les objectifs : un avertissement signale un mot de la seule bonne option ;
- les caractères invisibles ;
- les doublons, dans un quiz ou entre deux quiz ;
- l'exécution :
  - chaque extrait Python est lancé avec `python3 -I` (Python 3.13 est la référence pour les messages d'erreur) ;
  - chaque requête SQL est lancée dans SQLite, en mémoire, sur la petite base décrite dans la source.


### Suites de T342 (14/12) : consignes au tutoiement, notation à essayer, corrigés imprimés
- **Consignes au tutoiement** (clic de l'enseignant du 8/12 : « tutoiement, comme les TD ») : les 19 consignes à l'infinitif des 16 QCM écrits avant le 8/12 passent à l'impératif (« Compléter les cases. » → « Complète les cases. », « Cocher… » → « Coche… », « Écrire… » → « Écris… », « Répondre… » → « Réponds… », « Associer… » → « Associe… ») : 12 dans base 2 et 16, 4 dans ligne de commande, 2 dans types et expressions, 1 dans listes. **Seul le verbe change** : sens, données, options, réponses et retours sont identiques. Les lignes « Objectif : » restent à l'infinitif, comme dans le QCM des arbres. `python3 -I qcm/outils/controler_tutoiement.py` (`--liste` pour les 19 avant → après) le prouve contre `origin/main` : il applique au fichier de la référence les 19 changements déclarés et la mention de notation ci-dessous, et exige l'égalité à l'octet des 17 fichiers XML. `controler_ouverture.py` sert à la preuve de T313 contre un `main` d'avant les ouvertures (`--ref 4459dd2`).
- **Notation à essayer** (règle QCM-11) : un total « 1 point par question » suppose une notation que personne n'a encore vue dans Pronote pour les textes à trous et les associations. Le barème le dit : « (notation des textes à trous et des associations : à essayer dans Pronote) » (ligne de commande ; types et expressions ; arbres) ; « (notation de l'association : à essayer dans Pronote) » (base 2 et 16, depuis T375).
- **Corrigés imprimés en pleines pages** (enseignant, 30/11 ; seule la dernière page d'un corrigé peut rester en partie vide) : à l'impression (`beforeprint`), un script du corrigé (`PAGINER`, `CSS_IMPRESSION` dans `construire_qcm.py`) met la page à la largeur A4 (186 mm, marges de 12 mm, texte à 10,5 pt, retours à 10,1 pt), mesure chaque bloc, et choisit par programmation dynamique les sauts de page qui laissent le moins de blanc en bas des pages. Depuis T468, une coupure entre deux options coûte plus cher, surtout si elle laisse une option seule d'un côté (sur les 17 corrigés : 42 options seules → 12, 182 pages dans les deux cas) ; elle reste permise quand l'éviter laisserait un grand blanc. Les coupures permises : avant une question, entre les paragraphes du bloc pour l'enseignant·e, après l'ouverture de la question 1, avant « Bonne réponse », entre deux options ; jamais dans un titre, un énoncé ou un bloc de code. Pour faire tenir une page, il serre au besoin des blocs : deux options côte à côte, le code à côté du texte quand il est étroit, la position de la bonne réponse sur la ligne de « Bonne réponse ». La consigne du devoir passe avant le bloc pour l'enseignant·e (sur papier seulement), qui se coupe entre ses paragraphes. Les cadres gris disparaissent sur papier (un filet sépare les questions) : un cadre coupé en bas de page cachait le blanc à la mesure. **Limite** : une question fait souvent 150 à 200 mm, dont un énoncé avec son code de 80 à 110 mm qui ne se coupe pas ; certaines pages gardent un blanc de 16 à 50 mm (la page 1 surtout : l'ouverture et le code de la question 1 ne tiennent pas sous le bloc pour l'enseignant·e). Mesure : `charte/mesurer-blancs.py` sur les PDF imprimés par Chromium (A4, `window.paginerCorrige()` puis impression).

### Le condensé de « base 2 et 16 » et l'ouverture des listes (T375, 15/12)
- **« Le condenser »** (enseignant, 14/12 et 15/12) : un seul QCM, plus court. 21 questions et 45 minutes → **12 questions et 20 minutes** (barème × 1,5, retours et ouverture compris). Note de cadrage : `sources/nsi-premiere/note-de-cadrage-bases-2-et-16.md` (les 21 questions classées, la coupe et ses raisons, l'autre coupe écartée). Retirées : les redites (q02, q08), les plus calculatoires (q19, q20, q21), les saisies que Pronote ne corrige pas sûrement (q09, q16, q18 ; « 10100011 01000000 », `HEX[q] + HEX[r]` étaient refusés) et la plus longue des questions à cliquer (q17, 11 listes) ; « 1 027 075 », juste et refusé, était la réponse de q21. Les 9 questions restent entières dans la source (réglage `questions_retirees`), pour un cours-quizz, le Calendrier ou un TD. Les 12 gardées vont du plus sûr au plus riche ; il ne reste que des formes importées avec succès le 8/12 (choix unique et multiple, association, nombre).
- **Ce qui change dans les questions gardées** : en T375, rien de ce qui est demandé (énoncés, options, bonnes réponses, lettres justes : réglage `positions`, BDCDCBAA, celles de la version de 21 questions) ; T379 change ensuite une option de q12, le texte des options de q11 et les fractions des choix multiples, et T383 des options de q14 et q07 (ci-dessous) ; 17 retours d'options fausses qui donnaient la bonne réponse ou la fin du calcul sont réécrits (champ `retours_t375` de la source : avant et après ; 20 depuis T379) ; les étapes de calcul de q07 (3 → 4) et q13 (3 → 5), pour la durée seulement ; notion « Fonction » retirée (plus aucune question ne la travaille).
- **Le script de calcul** `sources/nsi-premiere/nsi1-bases-2-et-16-calculs.py` (lancé par `verifier_qcm.py`) recalcule chaque bonne réponse, chaque option qui vient d'une erreur programmée et chaque nombre écrit dans un retour, et refuse un retour d'option fausse qui contient une bonne réponse (écrite comme l'option, majuscules comprises jusqu'en T383 ; sans tenir compte des majuscules depuis) ; depuis T388 (Critique T385, I1), il refuse aussi un retour faux qui contient une forme courte de la bonne réponse, sans le reste de l'option (`FORMES_JUSTES` : « puissances de 16 », « A0 », « retenue », « 256 », « octet »…), un segment de 4 mots ou plus du retour juste, avec ou sans « = » (« on écrit 0 et on retient 1 »), ou une égalité du retour juste réduite à ses deux membres, espaces ignorées (« F + 1 = 10 », sans « en base 16 ») ; depuis T468 (Gardien T395), il juge aussi un retour faux sur la **valeur** de ce qu'il écrit : un calcul, ou un morceau de calcul, qui donne la bonne réponse ou une étape du calcul juste (« 16 × 16 », « 16² », « 16 fois 16 », « 256 × 11 », « 2816 + 160 + 12 »), et un nombre seul qui vaut la bonne réponse ou une étape, en chiffres, en lettres ou dans une autre base (« 160 » pour A0, « deux cent cinquante-six ») ; un calcul posé exprès en question (« que donne F + 1 en base 16 ? ») se déclare mot pour mot dans `CALCULS_POSES`. `essais_a_l_envers.py` l'essaie à l'envers (47 formes depuis T468, plus 4 phrases sans défaut qui doivent passer ; les 22 formes ajoutées doivent être refusées pour la raison visée, et chaque remplacement doit tomber dans une question gardée, pas dans un champ `changements_…`). Limites connues : un produit écrit tout en lettres (« seize fois seize »), des facteurs entre parenthèses (« (16) × (16) »), et une phrase qui désigne la case sans dire « juste », « faux » ou « bien » et sans reprendre le retour juste (« Les deux chiffres changent. ») ne sont pas vus : relecture à la main.
- **La preuve contre `main`** : `python3 -I qcm/outils/controler_condense.py` (`--ref <commit>`) : 15 fichiers XML identiques à l'octet ; pour les listes, seule l'accroche change ; pour les bases, chaque question gardée identique à l'octet hors retours déclarés (la question 1 hors ouverture), et les questions absentes sont celles du réglage.
- **Listes** (enseignant, 14/12 : « tableaux (les listes de Python) ») : l'accroche devient « Où en es-tu sur les tableaux (les listes de Python) ? », en tête de la question 1 (38 mots) et dans la consigne du devoir (53 mots). Le mot « liste » est donc écrit au-dessus de la question 1, dont la réponse est « Une liste (list) » : c'est la décision de l'enseignant (le titre du QCM le disait déjà).
- **Après la Critique T376 (T379, 15/12)** : objectifs de q10, q11 et q12 sans la réponse ni un indice qui isole la bonne option (N6) ; option « 9F1 » remplacée par « AF » (le 1 ajouté au chiffre de gauche : « A0 » n'est plus la seule option sans 9) ; options de q11 suivies de leurs premiers termes (« les puissances de 2 » était vraie terme à terme) ; dans les deux choix multiples, une case fausse retire autant qu'une case juste rapporte (−50), et « Coche toutes les bonnes réponses, et seulement elles. », comme le QCM des arbres ; 12 retours repris pour qu'aucun ne désigne la bonne case (« 2898 est proche », « Deux composantes sur trois sont justes »…). Le script de calcul contrôle désormais les noms et les objectifs (`DISTINCTIFS`) et essaie chaque retour qui dit ce qui est juste contre les options (`ne_designe_pas`, comme celui des arbres). `controler_condense.py` applique aussi les changements déclarés dans `changements_t379`. Durée inchangée : 20 minutes (18,9 au barème). Détail avant → après : § 7 de la note de cadrage.
- **Suites du Gardien T381 (T383, 21/12)** : Q8 (q12), les retours de « 910 » (il disait « F + 1 donne bien « 10 » », ce qui ne laissait que A0, et « il s'ajoute au 9 », la fin du raisonnement) et de « 9G » (toute la règle de la retenue) sont réécrits : l'erreur nommée, puis une question par analogie avec la base 10 ; Q9 (q14), « 128 » devient « 65 536 » (2¹⁶ : 2 et 16 échangés, ou un chiffre hexadécimal compté sur 8 bits ; 256 n'est plus l'extrême) ; Q10 (q07), « 8829 », « 8892 », « 2898 » (des permutations, sans erreur typique) deviennent « 3243 » (poids lus à l'envers), « 111012 » (valeurs des chiffres écrites à la suite), « 1212 » (poids de la base 10) ; barème : « notés selon le réglage de Pronote (tout ou rien : à essayer) », ici et dans le QCM des arbres (version 1.2) ; version 2.1. Le script de calcul déclare à `ne_designe_pas` chaque phrase d'un retour faux qui dit ce qui est juste ou faux, et refuse un retour faux qui reprend une égalité entière du retour de la bonne option (T383 ; élargi en T388 aux formes courtes, aux segments et aux égalités réduites : voir le script de calcul ci-dessus). Détail avant → après : § 8 de la note de cadrage. **Second tour (T388, Critique T385)** : trois retours retouchés dans la forme, sans changer ce qu'ils disent (« 910 » : « comme 9F, le nombre suivant s'écrit avec deux chiffres » au lieu de l'incise « lui aussi » ; « 65 536 » : « c'est le nombre de valeurs qu'on écrit avec 16 bits », qui ne nomme plus l'une des deux causes ; « 111012 » : « aucun chiffre » au lieu de « chaque chiffre n'a pas ») ; § 9 de la note de cadrage. **Preuve** : `python3 -I qcm/outils/controler_changements.py --tache T383` (`--ref <commit>`) : chaque source déclare les changements d'une tâche (champ `changements_<tâche>`, avant et après mot pour mot) ; l'outil les applique au fichier de la référence et exige l'égalité à l'octet ; tout autre XML doit être identique à l'octet. Il vaut pour toute tâche à venir.
- **Suites de la version 2.1 (T468, 28/12)** : aucun XML ne change (`controler_changements.py --tache T468`). Le script de calcul des bases est durci, les corrigés ne coupent plus un calcul court dans un retour, et Q10 des bases tient sur une page imprimée. Non fait, en question : la phrase sur les cases fausses dans le bloc pour l'enseignant·e des arbres (elle change le commentaire du XML et ajoute une page au corrigé imprimé).
- `controler_condense.py` prouve T375 et T379 contre leur référence d'alors (`--ref 728f2c3`) ; contre `main` d'aujourd'hui, il signale des écarts attendus.
- `controler_ouverture.py` et `controler_tutoiement.py` prouvent T313 et T342 contre leur référence d'alors (`--ref 4459dd2`, et le `main` d'avant T342) ; contre `main` d'aujourd'hui, ils signalent des écarts attendus.

Le reste se relit à la main : les distracteurs viennent-ils d'erreurs typiques ? Les énoncés sont-ils courts et au tutoiement (les QCM Pronote tutoient, comme les TD : décision de l'enseignant du 8/12 ; depuis T342, les consignes des 16 QCM écrits avant le 8/12 tutoient aussi ; leurs questions « Qu'affiche ce programme ? » restent impersonnelles, comme au bac), le vocabulaire anglais traduit, le contexte de Mayotte sans cliché ?

### Le format d'une source
Un quiz est un fichier JSON, proche du format des cours-quiz de QuizzNSI. Ses champs :
- `id`, `titre`, `niveau`, `programme`, `notions`, `objectifs`, `sources`, `auteur` ;
- `forme` et `retirees`, pour l'avant/après ;
- `prelude_python` et `schema_sql`, pour les vérifications ;
- `questions`.

Chaque question a :
- `nom`, `objectif`, `enonce`, `code` (avec `langage` : `python`, `sql` ou `bash`), `console`, `question` ;
- selon son `type` :
  - `qcu`, par défaut, ou `qcm` : des `options` avec `texte`, `feedback` et `juste` ;
  - `appariement` : des `paires` ;
  - `numerique` : `reponse` et `tolerance` ;
  - `reponse_courte` : `reponses` et `casse` ;
  - `trous` : des `lignes` avec `[[réponse|variante]]`, ou `[[*juste|faux]]` pour une liste déroulante ;
- des `verifications` exécutées (`sortie`, `message`, `erreur`, `sql` avec `resultat` ou `erreur_sql`), ou une `note_verification` ;
- `origine` et `fond`, pour la trace des corrections de fond : avant, après, raison.

## Les règles de révision
- La révision d'un quiz existant ne change que la forme. Le fond (ce qui est demandé, la bonne réponse, les distracteurs, le barème) ne change qu'avec l'accord de l'enseignant.
- Chaque changement de fond est tracé dans le champ `fond` de la question, et repris dans l'avant/après.
- Aucune donnée d'élève : les prénoms des énoncés sont fictifs, sans nom de famille. Un export de Pronote peut contenir des noms : on n'en garde que les questions.
