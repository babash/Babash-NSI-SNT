# Écrire un TD en ligne, style « Signal pirate » (mode d'emploi pour les Ateliers)

Un TD est **une seule page HTML** : à l'écran, elle se corrige toute seule ; imprimée, elle **est** la feuille papier (A4, bandeau de 28 mm, code, consoles, lignes de réponse, margouillat, pied de page). On n'écrit jamais de PDF à part.

- Moteur : `assets/td-en-ligne.js` (ne pas le réécrire) ; style : `assets/td-en-ligne.css` (écran clair, écran obscur, papier).
- Modèle : `charte/gabarit-td/modele.html` (commenté) ; exemple rendu : `charte/gabarit-td/index.html` ; TD complet : `charte/td-pilote/`.
- Outils : `charte/nouveau-td.py` (le squelette), `charte/verifier-td.py` (le code exécuté pour de vrai), `charte/imprimer-td.py` (le PDF vierge et les contrôles de mise en page).

## Résumé : ce qu'il faut savoir pour écrire une feuille

Les sections datées gardent l'histoire du moteur ; pour écrire une feuille, ceci suffit.

**La page.** Une page HTML par feuille : corrigée à l'écran, elle est aussi la feuille papier. Le squelette : `nouveau-td.py` (§ 1). Ni style ni script dans la page : ce qui manque se demande au Designer.

**Le plan** (§ 3 ; `.claude/consignes/td.md`). « À retenir » (`div.td-encadre[data-genre="retenir"]`), « Automatismes » (4 à 6 questions), un exemple résolu avant chaque demande nouvelle, des exercices du guidé à l'autonome, « Je sais… » sur le tronc. Le tronc est fini par tous : temps au barème × 1,5 ≤ durée annoncée (« 30 minutes » pour tout TD, donc 20 minutes au plus au barème ; 15/12). Puis `section.td-aller-plus-loin`. Les numéros continuent d'une feuille à l'autre.

**Les questions** (§ 3, tableau des types). La réponse modèle en premier dans `data-reponse` : elle seule donne la place pour écrire. `data-avant` et `data-unite` acceptent le mot de la consigne devant la valeur, l'unité après, et l'élision (« d'Ibrahim »). Les coups de pouce (`p.td-aide`) et les retours (`data-retour`, `p.td-retour`) ne donnent jamais la réponse (Nouveautés du 30/11, § 5 et 7).

**Écran et papier** (Nouveautés du 21/11, décision 1). Une question ouverte sur papier et un choix à l'écran : deux jumelles `data-support="papier"` et `data-support="ecran"`, au même numéro. **Sur papier, la consigne est impersonnelle, à l'infinitif ; à l'écran, elle tutoie** (enseignant, 15/12 : « Impersonnel sur papier, "tu" en ligne » ; les feuilles nouvelles ou recomposées d'abord) : seul le verbe change le plus souvent : `<span data-verbe-papier="Compléter">Complète</span> la fonction` ; si toute la phrase change, `data-consigne-papier="…"` sur la consigne (Nouveautés du 28/12) ; une question `data-support="papier"` s'écrit directement à l'infinitif. Sur papier « Compléter », à l'écran « Complète », jamais « recopier et compléter » (Nouveautés du 07/12, « Pour C22 »). Le moteur n'imprime pas « Ta réponse : », l'étiquette par défaut d'une réponse courte (Nouveautés du 21/12, T393), et un « Trouve l'erreur » imprime « Ligne corrigée : » là où l'écran dit « Écris cette ligne corrigée : » (Nouveautés du 21/12, T459) ; une `data-etiquette` est imprimée telle quelle : à l'infinitif ou sans « tu » (« Requête : »).

**Les bonus.** Une question bonus du tronc : `data-bonus`. Le moteur pose le coffre et sa légende, `<span class="td-legende-bonus"></span>`. N'écris ni ★ ni coffre : ★ ne marque que « À retenir » (Nouveautés du 07/12). Dans l'en-tête, « 9 questions et 1 bonus `<span class="td-marque-bonus"></span>` » : le moteur y met le coffre (T331).

**La mise en page** (`MISE-EN-PAGE.md`, avec les exemples rendus de `charte/exemples-mise-en-page/`). Ce qui va ensemble est côte à côte : `div.td-cote-a-cote` avec `data-proportions`, `div.td-colonnes`, des `courte` qui se suivent (le moteur en fait un tableau). Une colonne à la largeur de son code ou de son dessin : `data-largeur-papier="contenu"`. Plusieurs petits dessins : `data-disposition="ligne"`. Le moteur garde une question avec sa réponse et un titre avec ce qui le suit.

**Le papier** (§ 5 ; Nouveautés du 02/12). 2 ou 4 pages A4 pleines par feuille, jamais 3, denses partout : aucun trou signalé, 80 % au moins par page. On remplit par la composition et par des bonus, jamais en gonflant marges ou zones de réponse.

**Le code.** 80 caractères au plus par ligne. « Trouve l'erreur » : le message de Python 3.13, en entier (`verifier-td.py --erreur`). À l'écran, une ligne trop large passe à la suite avec « → » : `tester-moteur.py --lignes-coupees` donne la liste des lignes à raccourcir.

**Avant de rendre** (§ 4 et 5).
1. `verifier-td.py` : « tout est juste ».
2. `imprimer-td.py` : PDF vierge, pages, blancs ; `--image` pour voir les trous.
3. Plusieurs feuilles : `numeroter-feuilles.py <dossier> --verifier`.
4. Regarder chaque page en image, et l'écran à 320, 768 et 1440 px, clair et obscur.
5. `caracteres.py`.

## Nouveautés du 28/12 (T510) : les commandes Linux, `data-comparer="commande"`

- **Compte** : la casse, l'ordre des mots, les guillemets : `"password"` et `password` sont deux écritures, à mettre toutes les deux dans `data-reponse`. Un mot va jusqu'à l'espace suivante : `grep "password"L.txt` est refusé.
- **Ne compte pas** : les espaces en plus, l'invite `$`, l'ordre et la place des options d'une lettre (`ls TP1 -l` vaut `ls -l TP1`), les espaces autour de `<`, `>`, `;` et `&&`.
- **`kill`** : une option écrite après le numéro est refusée (`kill 450 -KILL`), comme par bash.
- **Le `/` final** : `cd Projets/` vaut `cd Projets`, `cat L.txt/` est refusé. Tu n'as rien à écrire : le moteur refuse le `/` après une commande, un nom à extension (`L.txt`, `*.html`), les droits de `chmod`, le nom de `chown`, la source de `cp` et le nom de `rm` sans `-r`, et tous les mots d'une commande qui ne prend pas de dossier (`cat`, `grep`, `kill`, `man`…).
- **Deux cas à déclarer** :
  - un **fichier sans extension** : `data-fichiers="Makefile|LISEZMOI"`, sur la question ou `<main>`. Sans cela, `mv Makefile/ ../TP1` est accepté ;
  - un **dossier que le moteur refuserait** (un point dans son nom, ou une commande hors de sa liste) : écris-le avec son `/` dans `data-reponse` (`ls conf.d/`, `grep -r nsi cours/`). Les deux écritures sont alors acceptées.
- **Les retours ciblés** (`data-si`) ne regardent pas le `/` final : `cp ../TP1/ web.html` reçoit le retour de `cp ../TP1 web.html`.
- **Limite** : `|` sépare les réponses dans `data-reponse` ; une réponse qui contient un tube ne s'écrit pas encore.

## Nouveautés du 28/12 (T483, T489) : le titre de l'onglet, le PDF d'un document

- **Le `<title>` d'une feuille commence par son genre** : « TD&#xa0;: Titre », avec l'espace insécable écrite par son code (`<title>TD&#xa0;: Lire un arbre</title>`). Enseignant, 8/12 : « tout ce qui est TD commence par TD » ; « Plutôt TD : ». `nouveau-td.py` l'écrit, avec le genre de `--genre` (« DM&#xa0;: … », « TP&#xa0;: … »), ou « CC&#xa0;: … » avec `--controle`, quel que soit `--genre` (la puce du bandeau reste « Contrôle ») ; plus de « : TD en ligne » à la fin. **Le bandeau (`h1`) garde le titre seul** : sa puce dit déjà le genre. Donner à `--titre` le titre sans préfixe.
- **`imprimer-td.py --document`.** Une pile de polices qui finit par `sans-serif` est imprimée en Inter, une pile qui finit par `monospace` en DejaVu Sans Mono, toutes deux hébergées dans `assets/fonts/`, même si la première police nommée (Roboto, par exemple) est installée. Une police que la page charge elle-même depuis le site est gardée. L'outil relit ensuite les polices dans le PDF lui-même : si l'une n'est ni chargée par la page ni hébergée pour elle (caractère absent, pile `serif`, texte d'une image SVG ou d'un `iframe`, `local()`), il la nomme et n'écrit pas de PDF ; celui qui était à cette place reste intact. Pour une image SVG à texte : mettre le `<svg>` dans la page, ou son texte en tracés. À regarder à l'œil : un texte que Chromium imprime en image (`canvas` ; image SVG avec un filtre, un masque ou un motif), qui n'a plus de police dans le PDF. Un caractère qui manque se demande au Designer (`charte/polices-documents.py`). Le rendu peut encore changer avec la version de Chromium.
- **`imprimer-td.py --document` pose l'auteur et la licence** dans les informations du PDF (`Author`, `Subject`), s'ils sont écrits dans la page : `<meta name="author" content="…">` ; la licence, d'après le lien vers CC BY-SA 4.0. Une page qui ne les écrit pas donne une « Attention », et rien n'est posé. Le PDF d'une feuille de TD ne les porte que dans son pied de page.
- Essais : `tester-outils.py` (14 à 16), `tester-moteur.py` (`data-verbe-papier` dans `code`, `kbd`, `samp`).

## Nouveautés du 28/12 (T472) : le verbe du papier, `data-verbe-papier`

Pour « Impersonnel sur papier, "tu" en ligne » (enseignant, 15/12).

| Ce qui change sur papier | Écrire |
|---|---|
| Un mot, d'habitude le verbe (**le cas courant**) | `<p class="td-consigne"><span data-verbe-papier="Donner">Donne</span> la valeur de <code>notes[1]</code>.</p>` : à l'écran « Donne », sur papier « Donner » |
| Deux verbes | un `span` pour chacun : `<span data-verbe-papier="Lire">Lis</span> le code, puis <span data-verbe-papier="expliquer">explique</span>…` |
| Toute la consigne, sans code dedans | `data-consigne-papier="…"` sur `p.td-consigne` (du texte seulement) |
| Un passage qui contient du code | deux `span` : `<span class="td-ecran-seul">…</span><span class="td-papier-seul">…</span>` |
| La question n'existe que sur papier (`data-support="papier"`) | la consigne, directement à l'infinitif |
| L'étiquette d'une réponse (`data-etiquette`) | elle est imprimée telle quelle : l'écrire sans « tu » (« Requête : ») |

- **Où** : une consigne, un paragraphe (`p.td-intro`, « Pour chaque programme : … »), une cellule, un titre de partie ou d'exercice. **Autour du mot seul** : aucune balise dans le `span`, jamais dans un code ni dans le titre de la page (`h1`), jamais dans une consigne qui porte déjà `data-consigne-papier` ; `verifier-td.py` refuse le reste. La phrase et son code ne sont écrits qu'une fois. Le guillemet droit `"` ne s'écrit pas tel quel dans un attribut (`&quot;`).
- **La mise en page ne compte que le texte imprimé.** Une réponse courte tient sur une rangée, ou dans un tableau, d'après la longueur de sa consigne ; le moteur comptait les deux textes d'une consigne qui en porte deux, et une consigne courte pouvait sortir de sa rangée ou faire passer un tableau de deux colonnes à une. Il ne compte plus ce qui est réservé à l'écran, avec les trois moyens. Un infinitif est souvent plus long d'une lettre : regarder la page imprimée, une ligne pleine peut passer à la suivante.
- **« Écrire ici les lignes à ajouter. »** : c'est ce que le moteur imprime, à la place de « Écris ici ce que tu ajoutes. », sous la consigne d'une question dont le code de départ a plus de 20 lignes (rien avec `data-depart-papier="non"` ; le code lui-même avec `"oui"`).
- Essai : `tester-moteur.py` (page `charte/essais/moteur.html`, repères `v0` à `v5` : le verbe sur papier et à l'écran, le code gardé, quatre consignes courtes à deux textes dans un tableau de deux colonnes) ; un `span` mal écrit est refusé.
- **Rejouer les saisies** : `charte/essais/rejouer-saisies.py [--ref origin/main] [page.html …]` donne les mêmes réponses, justes et fausses, au moteur de REF et à celui de la copie, et compare le verdict et le retour (les questions « code » ne sont pas jouées). À lancer à chaque changement du moteur, avec `comparer-moteurs.py`.
- **Ce qui change pour les TD existants** (mesuré le 28/12 contre `main` c643151a, 131 pages) : à l'écran, rien ; 9 190 saisies sur 1 350 questions reçoivent le même verdict et le même retour. Sur papier, deux feuilles publiées changent, au même nombre de pages, par la seule phrase « Écrire ici les lignes à ajouter. » : `poo-tp` (page 3, deux fois) et `dm-poo-itineraire` (page 3). La mesure de la longueur imprimée ne change aucune feuille publiée.

## Nouveautés du 21/12 (T459) : « Ligne corrigée : », l'étiquette « ERREUR », les outils

Rien à écrire dans les pages.
- **« Trouve l'erreur » : sur papier, « Ligne corrigée : »** (R15 ; enseignant, 15/12 : « Impersonnel sur papier, "tu" en ligne »). Le moteur imprimait « Écris cette ligne corrigée : » devant la ligne à remplir. Il imprime maintenant « Ligne corrigée : » ; l'écran garde « Écris cette ligne corrigée : » (et, pour une erreur d'indentation, « …, avec ses espaces de début de ligne : »). L'étiquette reste imprimée parce que la consigne ne dit pas toujours d'écrire la ligne : 15 des 23 questions concernées ne le disent pas (`td-conditions`, `td-for`, `td-while`, `td-recapitulatif` : 13 fois « Robot. Ce programme ne se lance pas. » ou « Ce programme ne se lance pas. ») ; sans l'étiquette, la feuille ne dirait pas quoi écrire sur la ligne. Au-dessus, « Quelle ligne faut-il corriger ? Ligne n° …… » était déjà impersonnel.
- **L'étiquette « ERREUR » ne cache plus la première ligne du message** (Atelier T394 : `exercices-fonctions`, question 6, dans une colonne de 2/5 : le haut de « line 1 » passait sous l'étiquette). Sur papier, l'étiquette remonte de 1,1 mm, à cheval sur le filet du haut du cadre. Elle est déplacée par `top` : aucune hauteur ne change, rien d'autre ne bouge. L'écran ne change pas : à 320 px, un message plus large que l'écran défile sous l'étiquette, comme avant. Essai des deux points : `tester-moteur.py` (« Ligne corrigée : » sur papier, l'écran inchangé ; la boîte de l'étiquette mord de 1,9 px sur celle de la première ligne, dans l'interligne, contre 6 px avec la feuille de style d'avant, où l'essai échoue).
- **`mesurer-blancs.py` : la mesure ne dépend plus du pied de page d'un TD.** La règle : pour un TD, la zone mesurée s'arrête à 10 mm du bord du bas et ne lit pas le pied (son encre, dans la marge de 12 mm, est effacée de la grille). Avant, elle s'arrêtait au haut de l'encre du pied : le pied de deux noms en police du texte (T393) commence un peu plus bas que le pied en police du code (0,17 mm à 300 ppp, mais une rangée plus bas dans la grille de 1 mm de la mesure), et le blanc du bas gagnait 1 mm sans que la page change (4 alertes nées du pied seul, Nouveautés du 21/12, T393). Les 10 mm sont l'endroit où la zone s'arrêtait avec le pied en police du code, quand les seuils ont été calibrés (30/11, 2/12). Un autre document (LaTeX) : un pied qui commence au-dessus de la marge de 12 mm (à moins de 25 mm du bord) et descend dedans (un sujet) arrête la zone au-dessus de lui, comme avant ; un pied tout entier au-dessus de la marge (un cours) n'est pas reconnu comme un pied : il est mesuré avec la page, comme avant, et la zone, qui s'arrêtait à 12 mm du bord, s'arrête à 10 mm. Essai : `tester-outils.py` (« le bas de la zone mesurée ne dépend pas du pied » : la même page sans pied, et avec un pied plus haut ou plus bas) ; avec l'outil d'avant, cet essai échoue. Ce que cela a changé à la publication (mesuré le 21/12 par le Gardien T460, refait par le Designer T462 sur la branche `gardien/t460-suites-moteur` 5bfac786, puis par le Gardien T463 : les 92 PDF figés de TD de `main` 8fa47595, dont les 14 refaits avec le moteur T459 ; 352 pages ; `mesurer-blancs.py` d'avant puis d'après) : le blanc du bas compte 1 mm de moins sur les 231 pages à pied de deux noms ou plus ; il ne change pas sur 120 des 121 pages à pied d'un nom, et compte 1 mm de plus sur la 121e (`td-bac-processus-3` p. 1 : son code, coupé en bas de page, descend dans la marge de 12 mm ; le pied, sans 3 mm de blanc au-dessus de lui dans la grille, n'y est reconnu ni avant ni après, et la zone, qui s'arrêtait à 12 mm du bord, s'arrête à 10 mm) ; la densité ne change pas sur 305 pages et monte de 1 à 4 points sur 47, sans jamais baisser. 6 alertes « blanc en bas » disparaissent (16 → 15 mm) : les 4 nées du pied seul (Golden Sac p. 4, Odyssée du livreur p. 3, `arbre-3` p. 1, TD 2 de POO p. 3), la même page d'`arbre-3` dans le recueil `arbre.pdf` (p. 9) et la page 6 du TP Pygame « Attrape les objets » ; une alerte de trou revient, que le pied de deux noms avait fait disparaître (`rappels-fonctions` p. 1 : 17 × 15 mm, dans un code coupé en bas de page) ; les alertes de densité (310) ne changent pas.
- **`imprimer-td.py --document`** : une page faite sans le moteur des TD (un cours, une fiche) s'imprime avec ses liens relatifs récrits en adresse publique (N1 : dans un PDF, tout lien est une adresse complète). Sans les contrôles d'un TD. Exemple : `python3 -I charte/imprimer-td.py --document http://127.0.0.1:8000/nsi-terminale/fichiers/architecture-os/ordonnancement.html ordonnancement.pdf` (21/12 : 4 pages, 9 liens, tous publics, dont « TD Ordonnancement » en `https://babash.github.io/Babash-NSI-SNT/nsi-terminale/fichiers/architecture-os/ordonnancement-td/` ; imprimée par Chromium sans récriture, la même page écrivait `http://127.0.0.1:…`). Essai : `tester-outils.py`, avec l'essai à l'envers.
- **`comparer-moteurs.py` trouve le PDF d'une feuille par ce qu'il imprime** : parmi les PDF des fiches qui citent la page et ceux que donne le nom du dossier, ceux qui contiennent les consignes de ses deux premières questions imprimées (ou ses deux premiers titres) ; s'il y en a plusieurs, ceux qui impriment le plus de ses consignes : le PDF de la feuille et le recueil (T462 : les feuilles 2 et 3 des arbres commencent par les mêmes automatismes, et chacune était reliée aussi au PDF de l'autre ; essai 13 de `tester-outils.py`). Avant, il prenait le premier PDF qui suivait la page dans la fiche : `td-for.html` donnait `cours-for.pdf`, le PDF du cours.
- **Les témoins de `charte/`** impriment « COURS-QUIZZ » : `td-pilote/td-boucles.pdf` est refait par `imprimer-td.py` (3 pages, avec ses liens) ; les quatre extraits d'essai qui portaient « COURS-QUIZ » (`charte/essais/blancs-troue.pdf`, `prose-*.pdf`) sont des pages figées, étalons de `tester-outils.py` : seul le mot y est corrigé (l'étiquette du QR code garde sa largeur ; « cours-quizz » dans la ligne « Dans la séance » de `blancs-troue.pdf`), et leurs mesures sont identiques.
- **Ce qui change pour les TD existants** (mesuré le 21/12 contre `main` 9955d85c) : à l'écran, rien (captures identiques à 320, 768 et 1440 px sur `td-conditions`, `exercices-fonctions` et `abr`, feuille 2) ; 8 268 saisies rejouées avec chaque moteur sur les 131 pages (1 341 questions) reçoivent le même verdict et le même retour. Sur papier (`comparer-moteurs.py`), aucune feuille ne change de nombre de pages, ni sur `main` (131 pages), ni avec les pages remises en page par l'Atelier T394 (8 pages). 13 feuilles publiées changent, seulement dans la zone de l'étiquette de la ligne corrigée et de l'étiquette « ERREUR ». 14 PDF publiés en sortent différents : `td-conditions`, `td-for`, `td-while`, `td-recapitulatif`, `exercices-fonctions`, `seance-revision-eleves`, `abr-2`, `abr`, `arbre-1`, `arbre-2`, `arbre-3`, `arbre`, `rappels-fonctions`, `td-bac-piles-files-2` ; aucun corrigé.

## Nouveautés du 21/12 (T393) : papier impersonnel, pied de deux noms, « Cours-quizz »

Rien à écrire dans les pages pour les deux premiers points.
- **« Ta réponse : » n'est plus imprimé** (R15 : aucune phrase d'écran sur papier ; enseignant, 15/12 : « Impersonnel sur papier, "tu" en ligne »). L'étiquette par défaut d'une réponse courte n'était cachée sur papier que sur une rangée ; elle restait devant une ligne sous la consigne ou à côté d'un code (43 questions sur 25 pages, dont `dm-premiers-pas`, question 8). La ligne à remplir prend sa place, sur la même rangée. Une `data-etiquette` reste imprimée telle quelle : sur une feuille nouvelle ou recomposée, l'écrire sans « tu » (« Requête : », pas « Ta requête : »).
- **Le pied de deux noms** (`data-auteurs` de 37 à 46 caractères) passe en police du texte, comme un pied long : en police du code, il allait à 4,5 mm des bords de la feuille, dans la marge que beaucoup d'imprimantes n'impriment pas ; il est maintenant à 32 mm des bords. Le seuil d'un pied long passe de 46 à 36 caractères (10 mm de chaque côté au moins).
- **« Cours-quizz » sous le QR code** : `nouveau-td.py` l'écrit avec deux z depuis le 14/12 ; une page faite avant écrit encore « Cours-quiz » (le texte est dans la page, pas dans le moteur). La correction d'une page (par l'Atelier ou le Bibliothécaire qui en a la charge), puis la régénération de son PDF :
  `sed -i -e 's#<span>Cours-quiz</span>#<span>Cours-quizz</span>#' -e 's#aria-label="Le cours-quiz du chapitre (QR code)"#aria-label="Le cours-quizz du chapitre (QR code)"#' page.html`
  Essai (21/12, sur les 109 pages concernées) : `bandeau_td.py` ne signale rien (16 largeurs d'écran et papier) ; la boîte du QR code s'élargit de 1 mm vers la gauche, rien d'autre ne bouge.
- **Ce qui change pour les TD existants** (mesuré le 21/12 contre `main` f63910a) : à l'écran, rien ; les réponses courtes de toutes les pages, saisies avec chaque moteur, reçoivent la même réponse. Sur papier (`comparer-moteurs.py`, 131 pages), aucune feuille ne change de nombre de pages : 25 feuilles perdent « Ta réponse : » (seule la zone de l'étiquette change), 79 feuilles à deux noms changent de pied (rien au-dessus du pied). La mesure des blancs lisait alors le pied, et des alertes changeaient sans que la page change (corrigé le 21/12, T459 : voir plus haut). Mesuré par `imprimer-td.py` (la mesure qui donne les alertes), avec chaque moteur, sur les 57 PDF publiés faits par `imprimer-td.py` que la publication du moteur refait ou contrôle (sans les deux recueils ; 197 pages) : la densité ne change pas sur 160 pages, baisse d'un point sur 27, de 2 à 4 points sur 7, monte d'un point sur 3 (la zone mesurée s'arrête au haut du pied, et le nouveau pied commence plus bas : la zone gagne en bas, sans changer de largeur ; des 3 pages qui montent, une monte par le pied, deux parce que « Ta réponse : » n'y est plus imprimé) ; le blanc du bas compte 1 mm de plus sur 177 pages, 2 mm sur 2. Cinq alertes naissent du pied seul : `dm-premiers-pas` p. 1 passe de 80 à 79 % de densité (« Ta réponse : » y disparaît aussi, à la question 8, sans changer la densité) ; 4 pages inchangées au-dessus du pied passent de 15 à 16 mm de blanc en bas (Golden Sac p. 4, Odyssée du livreur p. 3, `arbre-3` p. 1, TD 2 de POO p. 3). Une alerte de trou disparaît parce que « Ta réponse : » n'est plus imprimé (`arbre-1` p. 3, question 29 : ses deux lignes prennent toute la largeur). Chaque PDF de TD publié que ce moteur change est refait avec lui, hors témoins de `charte/`, qui ne sont pas refaits : le 21/12, il en change 64, dont 58 refaits dans la publication du moteur et 6 dans celle de l'Atelier T394, qui remet leurs feuilles en page ; les PDF du QR code, après la correction des 109 pages.

## Nouveautés du 15/12 (T368) : des liens cliquables dans le PDF, le recueil, les retours en phrase

Rien à écrire dans les pages. Essais : `charte/tester-outils.py` (essai 12) et `charte/tester-moteur.py` (questions `e-unite`, `e-unite2`, `e-phrase` de `charte/essais/moteur.html`).
- **Les liens du PDF se cliquent** (enseignant, 15/12 : « Rétablir les liens ») et l'adresse reste écrite en entier sur papier :
  - « Code source sur GitHub : github.com/… », la ligne de fin de feuille, est un vrai lien (dans `imprimer-td.py` comme avec « Imprimer la feuille » du navigateur), au même rendu qu'avant ;
  - `imprimer-td.py` pose un lien vers la licence (https://creativecommons.org/licenses/by-sa/4.0/deed.fr) sur « CC BY-SA 4.0 », dans le pied de **chaque page** A4. Ce pied est posé par la règle `@page`, qui ne peut pas porter de lien : le lien est ajouté au PDF après coup (texte et image inchangés). Avec « Imprimer la feuille » du navigateur, ce pied reste sans lien ;
  - tout lien de la page vers le site local (la page est servie en `http://127.0.0.1:PORT/`, un lien relatif comme `feuille-2.html` y devenait une adresse locale) est récrit en **adresse publique** (`https://babash.github.io/Babash-NSI-SNT/…`) avant d'imprimer ; une « Attention » dit si le fichier visé n'est pas dans le dépôt ;
  - un PDF qui garde un **lien local** (`localhost`, `127.…`, `file:`) est **refusé et effacé** (« lien local dans le PDF ») ; la ligne « liens : » dit combien de liens porte le PDF.
- **Recueil** : une feuille `data-nouvelle-page` imprime maintenant son encadré (objectif, « Je sais… ») comme quand elle est imprimée seule, en plus de « Nom et prénom » et « Classe » (Golden Sac, PDF réuni : 45 mm de blanc en bas de la page 3 sans l'encadré, mesure du Gardien T373 sur le moteur d'avant ; 10 mm avec (PDF du 15/12), 11 mm avec le pied du 21/12, mesurés par `imprimer-td.py`).
- **Retour ciblé d'une réponse écrite en phrase** : avec `data-avant` ou `data-unite`, « il y en a 5 », « renvoie 5 », « 5 jours » reçoivent le retour `data-si="5"`, avec exactement la tolérance qui accepte « il y en a 7 » pour la bonne réponse. Sans ces attributs, rien ne change (« il y en a 5 » n'est pas lu « 5 », pas plus que « il y en a 7 » n'est accepté). Aucune réponse fausse n'est acceptée.
- **L'espace entre un nombre et son unité ne compte pas** : « 20kg » = « 20 kg », « 350k€ » = « 350 k€ », en comparaison de texte, seulement devant une unité de la liste du moteur (`UNITES` : kg, g, k€, €, %, °, L, km, m, s, min, h, Mbps, bits, octets…) suivie d'une fin de mot ; jamais devant un autre mot (« 20points », « chmod 600logs.txt », « ps7ps6 » restent refusés) ni entre deux nombres (« 2 0kg »).
- **Ce qui change pour les TD existants** (mesuré le 15/12 contre `main` 9cc5222) : à l'écran, rien de visible ; la correction rejouée sur les 131 pages (1 975 questions, 92 938 essais : outil du Gardien T328) ne change pour aucune réponse déjà essayée, et accepte en plus « 48kg », « 240k€ », « 150L », « 10Mbps », « 8bits » là où la page attend l'unité. Sur papier, `comparer-moteurs.py` : aucune feuille ne change d'image ni de nombre de pages ; seul le recueil `seance-revision-eleves.pdf` change (pages 3 et 4 : l'encadré de la feuille 2), toujours en 8 pages. Les PDF faits par le moteur (99, mesuré le 21/12 avec `pdfinfo -url`) : 89 ont été refaits avec leurs liens le 15/12, avant la fusion (Atelier T369, contrôlés par le Gardien T373) ; 3 PDF publiés gardent leur version d'avant, sans la licence liée au pied de chaque page, en attendant leur remise en page par un Atelier (`seance-revision-eleves.pdf`, `tp-pygame-attrape-objets.pdf`, et `dm-conversion-binaire-liste.pdf`, du 21/11, qui a la licence liée sur sa dernière page seulement, la page 2). Les témoins du Designer : `charte/td-pilote/td-boucles.pdf` a ses liens depuis le 21/12 (T459) ; les extraits d'essai `charte/essais/*.pdf` sont des pages figées, étalons des essais, sans la licence liée (ils gardent les liens de leur page : QR code, sujets du bac).

## Nouveautés du 14/12 (T331) : les ★ des bonus, `data-ensemble`

- **Un ★ écrit pour un bonus devient le coffre**, à l'écran comme sur papier (★ ne marque que « À retenir », 7/12) : « N bonus ★ » dans l'en-tête, « ★ bonus », et tout ★ d'une question `data-bonus` ou de la partie « Pour aller plus loin ». Un titre « Pour aller plus loin » écrit hors d'une section `.td-aller-plus-loin` porte aussi le coffre. Le ★ d'« À retenir » (posé par la feuille de style) ne change pas. Une page neuve n'écrit pas de ★ : `<span class="td-marque-bonus"></span>` là où le coffre doit être.
- **Le coffre d'une phrase** (la légende, « 1 bonus [coffre] ») est lu « coffre » par un lecteur d'écran ; celui qui accompagne un numéro ou le mot « bonus » reste caché aux lecteurs d'écran (la question est déjà annoncée « bonus »).
- **`data-ensemble` posé sur une question** était sans effet quand la question avait un code, un tableau ou une figure : des règles plus précises de la feuille de style la laissaient se couper. Il l'emporte maintenant toujours (sur papier).
- **Essai** : `python3 -I charte/tester-moteur.py --etoiles` parcourt toutes les pages de TD, à l'écran et sur papier : aucun ★ ne désigne un bonus, aucun coffre dans « À retenir », et il liste les ★ que le moteur ne reconnaît pas sûrement (fichier, lignes, texte).

## Nouveautés du 14/12 (T326) : petites suites du moteur

Rien à écrire dans les pages ; essais : `charte/tester-moteur.py` (question `e-elision` de `charte/essais/moteur.html`) et `--tout`.
- **Espaces insécables partout** : avant « ? », « ! », « : », « ; », « » » et après « « », aussi dans ce que le moteur écrit après coup (le retour `data-retour` d'une option, les messages de la zone de retour, et depuis T331 « Avancement : » de la barre et « Rien n'est envoyé : » du pied), à l'écran comme sur papier.
- **`data-avant` et l'élision** : « l'enfant droit d'Ibrahim » est accepté avec `l'enfant droit de` (voir « `data-avant` et les articles »).
- **Téléphone (moins de 769 px)** : une ligne alignée sur une autre (ligne « figée ») qui porte une case passe à la suite, avec « → », pour que la case reste dans le cadre (Golden Sac, questions 12 et 13), sauf si sa première rangée resterait vide ; un cadre qui défile encore porte une ombre à droite, l'indice qu'il y a plus loin.
- **Papier** : la suite d'une ligne de message d'erreur passée à la ligne est décalée de deux caractères (« … object has no » / « attribute 'valeur' » se lisait comme deux lignes du message).

## Nouveautés du 07/12 (T261, T265, T268) : ce qui empêchait de remplir les pages de code ; le coffre des bonus ; le code large à l'écran

**Deux décisions de l'enseignant (7/12), appliquées en T268 :**
- **★ ne marque que « À retenir » ; le coffre marque une question en plus.** Une question bonus porte un petit coffre au trait (dessin du moteur, `SYMBOLE_BONUS` dans `assets/td-en-ligne.js`) : à côté de son numéro sur papier (titre ou tableau), dans la pastille « bonus » à l'écran, dans le corrigé compact, et en tête du titre « Pour aller plus loin ». Ni étoile, ni « ★ bonus » en toutes lettres. La légende, c'est le moteur qui l'écrit : `<span class="td-legende-bonus"></span>` là où elle doit être (dans « Dans la séance », par exemple) devient « Question marquée [coffre] : en plus, pour aller plus loin. » ; une légende déjà écrite « Question marquée ★ » (les cinq feuilles des arbres) est lue de même, son « ★ » devient le coffre. Aucune page n'écrit le symbole.
- **Un code trop large à l'écran ne sort plus de son cadre** (« couper la ligne, mais éviter au maximum ») : voir « Le code à l'écran », plus bas. Ce qui passe encore à la suite se relève par `python3 -I charte/tester-moteur.py --lignes-coupees` : c'est la liste des lignes à raccourcir.

Trois Ateliers ont recomposé les cinq feuilles des arbres : les pages de dessins montent à 85-90 %, les pages de code plafonnent à 69-78 %. Ce qu'ils ont signalé, vérifié puis levé dans le moteur et les outils (T261, repris et fini en T265). Essais : `charte/tester-moteur.py`, essai 11 (page `charte/essais/moteur.html`, parties « Remplir la page (T261) » et « Remplir la page, suites (T265) »), et `charte/tester-outils.py`, essais 10 et 11.

### Le mode d'emploi en cinq lignes

1. Un code, une console ou un dessin plus étroit que sa colonne : `data-largeur-papier="contenu"` sur **sa** colonne (`div.td-col`) ; elle prend la largeur du cadre, l'autre colonne prend le reste. Sur un `pre` seul : le cadre s'arrête à sa plus longue ligne.
2. Puis **remplir** la place gagnée : la figure à côté de son exemple (un côte à côte imbriqué, avec ses `data-proportions` écrites), une question courte à côté de son code. Un cadre plus étroit ne remplit rien à lui seul.
3. Plusieurs petits dessins : `data-disposition="ligne"` sur leur `figure.td-schema`. Une courte dont la ligne doit prendre toute sa colonne : `data-largeur-papier="pleine"` sur la question.
4. La réponse attendue **en premier** dans `data-reponse` : elle seule donne la place pour écrire (les variantes acceptées n'y changent rien).
5. Rien à écrire pour « ? » ou « : » seuls à la ligne, ni pour la marque des bonus (le coffre) : le moteur s'en charge ; la légende : `<span class="td-legende-bonus"></span>` ; « ci-contre » : `<span class="td-insecable">ci-contre</span>`.

### Pour C22 (7/12) : « recopier et compléter » devient « compléter » sur papier

L'enseignant : « Sur le papier, les "recopier et compléter" deviennent juste des "compléter", avec la place nécessaire, sauf pour les CC de term. » Ce que le moteur donne (T268 ; essais : `tester-moteur.py`, essai 11, page `charte/essais/moteur.html`, question `t1`) :

| Besoin | Écrire | Effet |
|---|---|---|
| Une autre consigne sur papier | `<p class="td-consigne" data-consigne-papier="Compléter la fonction dans les cases.">Recopie et complète la fonction.</p>` (du texte seulement ; si seul le verbe change, `data-verbe-papier`, Nouveautés du 28/12) | le moteur en fait les deux `span` (`td-ecran-seul`, `td-papier-seul`) : à l'écran la consigne écrite, sur papier celle de l'attribut |
| Des cases à la taille de l'écriture à la main | `data-trous-papier="reponse"` sur la question (ou son code, ou `<main>`) | sur papier, chaque case a sa largeur : 2,5 mm par caractère de sa réponse modèle (la **première** permise), plus 2 mm, 12 mm au moins (« 0 » : 12 mm ; « taille(a.droit) » : 40 mm) ; à l'écran, la largeur commune ne change pas (elle ne trahit pas la réponse). `verifier-td.py` et la largeur d'un cadre à son contenu en tiennent compte |
| Un côte à côte sur papier seulement | `data-ecran="pile"` sur le `div.td-cote-a-cote` | à l'écran, les deux colonnes l'une sous l'autre, à la largeur du texte ; sur papier, côte à côte |
| (automatique) | rien | dans un code à trous imprimé, la hauteur d'écriture (6,2 mm) ne vaut que pour les lignes qui ont une case ; les autres gardent la hauteur d'un code ordinaire (4,7 mm à 10 pt). Essai (7/12) : le pilote de l'Atelier T270 (feuille 2 du TD type bac « processus », branche `atelier/t270-completer-papier` 652e4e1), à 3 pages avec le moteur de `main`, tient en 2 pages avec celui-ci (densité 80 et 71 %, 17 mm de blanc en bas de la page 2 : encore à resserrer). Tous les PDF à code à trous changent (liste : `comparer-moteurs.py`) |

### Une colonne, un cadre à la largeur de leur contenu

```html
<div class="td-cote-a-cote" data-proportions="2/3">
  <div class="td-col" data-largeur-papier="contenu">
    <pre class="td-code">…</pre>
  </div>
  <div class="td-col">… les questions qui lisent le code …</div>
</div>
```

- **Sur papier seulement** : l'écran garde `data-proportions` (à 1000 px et plus) et sa colonne unique en dessous.
- **Ce qui compte** dans la colonne : ses cadres de code (et de code à trous, de code de départ), ses consoles, ses messages d'erreur, ses dessins (`svg` dont `width` est un nombre de px) et ses cadres à dessiner (`data-largeur` en mm), ce qui s'imprime seulement (ni correction, ni sortie attendue, ni bloc d'écran, ni choix). Le plus large donne la largeur, plus 1 mm, arrondie au mm ; 30 mm au moins ; l'autre colonne garde 50 mm au moins (40 % de la place dans un côte à côte imbriqué). Une colonne où rien n'a de largeur connue est refusée par `verifier-td.py`.
- **La même largeur partout** : elle est **calculée** à partir du texte (pas mesurée à l'écran), par la même règle dans le moteur (`assets/td-en-ligne.js`, `largeurContenuMm`) et dans `verifier-td.py` (`largeur_contenu_mm`) : 2,117 mm par caractère de code, le cadre (14,3 mm avec les numéros de ligne, 7 mm sans, 6 mm pour une console), chaque case d'un code à trous (sa largeur en caractères, 12 mm au moins, plus 1,2 mm), le filet de chaque niveau d'indentation. Le moteur s'en sert pour la place des réponses, `verifier-td.py` pour la longueur des lignes de l'autre colonne, et l'impression pour la grille. Essais (`tester-moteur.py`, essai 11) : sur 132 pages de TD du dépôt, les 964 cadres et dessins ont la même largeur dans le moteur et dans `verifier-td.py` ; sur la page d'essai, les colonnes imprimées ont la largeur calculée, à 0,3 mm près, sans ligne coupée.
- **Refusé** par `verifier-td.py` : `contenu` sur les deux colonnes, avec `data-proportions-papier` sur le même côte à côte, ou sur une colonne sans rien de largeur connue ; `data-largeur-papier` ailleurs que sur une figure ou une question courte (`pleine`), une colonne, un `pre.td-code` ou une console (`contenu`).
- **Ce qui ne change pas** : une page sans l'attribut.

**L'essai sur des pages de code** : `python3 -I charte/essais/essai-contenu.py feuille.html` pose l'attribut, à l'aveugle, sur chaque colonne de code d'une copie de la page, et imprime la page et sa copie. Sur les pages de code des branches en cours (7/12 ; la mesure d'`imprimer-td.py` de cette version) :

**feuille 2 des arbres (`atelier/t249c-arbres-f2-f3`, 0da2b58)** (4 colonnes à la largeur de leur code ; `verifier-td.py` : tout est juste)

| Page | Densité | Trous |
|---|---|---|
| 1 | 81 % → 81 % | 15×29 → 15×29 |
| 2 | 87 % → 88 % | 20×56 → 20×56 |
| 3 | 82 % → 88 % | aucun → 58×15, 15×22, 16×15 |
| 4 | 88 % → 95 % | 27×43 → aucun |
| 5 | — → 1 % | aucun → aucun |
| pages | 4 → 5 | |

**feuille 3 des arbres (même branche)** (3 colonnes à la largeur de leur code ; `verifier-td.py` : tout est juste)

| Page | Densité | Trous |
|---|---|---|
| 1 | 84 % → 84 % | aucun → aucun |
| 2 | 85 % → 87 % | 40×14 → 40×14 |
| 3 | 86 % → 86 % | aucun → aucun |
| 4 | 85 % → 87 % | 17×42 → 24×46, 19×41 |
| pages | 4 → 4 | |

**feuille ABR 2 (`atelier/t257-abr-papier-dense`, dc55c92)** (7 colonnes à la largeur de leur code ; `verifier-td.py` : tout est juste)

| Page | Densité | Trous |
|---|---|---|
| 1 | 83 % → 81 % | 57×13 → 57×13 |
| 2 | 79 % → 82 % | 25×14 → 24×14, 17×46, 22×14 |
| 3 | 72 % → 79 % | aucun → aucun |
| 4 | 83 % → 86 % | aucun → aucun |
| pages | 4 → 4 | |

Ce que l'essai montre : posé à l'aveugle, l'attribut fait gagner quelques points sur une page dont la colonne voisine du code est la plus haute ; ailleurs, il déplace le blanc, et il peut même allonger la feuille (une colonne de code plus étroite et plus haute pousse un bloc à la page suivante). **Il libère de la largeur ; c'est la composition qui la remplit** (MISE-EN-PAGE.md, § 5).

### Un cadre de code à sa largeur n'est plus compté comme troué (la mesure)

Dans le PDF de contrôle d'`imprimer-td.py`, un cadre de code, de console ou de message d'erreur **dont la plus longue ligne remplit la largeur** (à 3 mm près) est grisé, comme la place pour répondre : le blanc à droite de ses lignes courtes est la forme du code, comme la fin des lignes d'un paragraphe, pas un trou qu'une mise en page pourrait remplir. Un cadre **plus large que son contenu** (un code court dans un cadre pleine largeur) n'est pas grisé : son blanc reste mesuré et signalé, et `data-largeur-papier="contenu"` le resserre. Essai (`tester-outils.py`, essai 11) : un code de 9 lignes dont une seule est longue, dans un cadre à sa largeur, n'a aucun blanc mesuré dans le cadre ; le même code dans un cadre pleine largeur est signalé « dans un cadre plus large que son contenu ». Règle gardée par le chef d'orchestre (7/12). Son effet, chiffré par `python3 -I charte/essais/essai-cadre-occupe.py` (7/12, moteur de la branche, pages de `main`) : densité de chaque page avec la règle, sans elle (`imprimer-td.py --cadres-non-occupes`, pour l'essai seulement), et `mesurer-blancs.py` seul :

| Feuille | Page | Avec la règle | Sans | `mesurer-blancs.py` seul |
|---|---|---|---|---|
| arbres, feuille 2 | 2 | 83 % | 80 % | 78 %, un trou 27×13 |
| arbres, feuille 3 | 2 | 77 % | 73 % | 73 % |
| arbres, feuille 3 | 4 | 83 % | 78 % | 78 %, un trou de plus (23×13) |
| ABR, feuille 2 | 2 | 76 % | 70 % | 69 % |

Elle ne change aucun trou signalé sur ces trois feuilles (seulement la densité, de 3 à 6 points sur les pages de code) ; les autres pages ne bougent pas. `mesurer-blancs.py` lancé seul sur un PDF publié ne grise rien : il compte toujours ce blanc.

### Les capacités des colonnes (MISE-EN-PAGE.md, § 3)

Le cadre d'un code **sans** numéros de ligne fait 7 mm, et non 4,1 : `verifier-td.py` acceptait 40 caractères dans une colonne 1/2, il n'en tient que 39 ; et chaque niveau d'indentation ajoute son filet (0,3 à 0,7 mm), d'où les lignes de 38 ou 39 caractères coupées que les Ateliers ont vues. `verifier-td.py` compte maintenant le cadre juste et les filets, ligne par ligne ; il compte aussi sans numéros un texte (`data-langage="texte"`) et un code d'une seule ligne, comme le moteur. Le tableau est écrit par `python3 -I charte/verifier-td.py --capacites` et essayé dans le navigateur (essai 11 : une ligne de chaque longueur tient sur une rangée, une ligne de 2 caractères de plus passe à la ligne).

### Un côte à côte imbriqué

`data-proportions="1/2"` (et son absence) a maintenant sa règle : un côte à côte placé dans une colonne, sans `data-proportions` ou avec `1/2`, est en 1/2 ; avant, il prenait les proportions de son parent. **Une page publiée en dépendait** : la feuille 1 des arbres (`arbre/index.html`, partie 5, le côte à côte des deux petits arbres, écrit `data-proportions="1/2"` dans un parent `2/5`) ; elle passerait de 4 à 5 pages. Pour garder son rendu : y écrire `data-proportions="2/5"` (essai : 4 pages, le rendu de `main`). C'est aussi le moyen de mettre une figure **à côté** d'un bloc d'automatismes placé dans une colonne ; depuis T265, le moteur le fait aussi seul (ci-dessous).

```html
<div class="td-col">
  <div class="td-cote-a-cote" data-proportions="1/3">
    <div class="td-col" data-largeur-papier="contenu"><figure class="td-schema">…</figure></div>
    <div class="td-col"><div class="td-automatismes">…</div></div>
  </div>
</div>
```

À l'écran large (1000 px et plus), un côte à côte imbriqué fait deux colonnes dans la colonne : à regarder à 1000 et à 1440 px.

### Les autres corrections

| Défaut signalé | Ce qui change | Où |
|---|---|---|
| Dans un tableau de questions, la rangée d'une question bonus deux fois plus haute (« ★ » seul sous le numéro) ; et « ★ » seul marque aussi « À retenir » | (T268, choix de l'enseignant) le **coffre** à côté du numéro, sur la même ligne : la rangée garde sa hauteur. Une colonne des numéros de 17 mm ne change pas ; une colonne étroite (10 mm, tableau dans une colonne ; 12 mm, tableau sur deux colonnes) passe à 14 mm, seulement dans un tableau qui a une question bonus du tronc (un numéro à deux chiffres et le coffre n'y tiennent pas). Dans un tableau de « Pour aller plus loin », rien (le titre de la partie porte le coffre et la mention en mots). La légende est posée par le moteur | papier |
| Une courte dont la ligne d'écriture doit prendre toute sa colonne : les Ateliers allongeaient la liste des réponses acceptées | `data-largeur-papier="pleine"` sur la question : sur papier, la ligne sous la consigne, jusqu'au bord droit de la colonne (sans « Ta réponse : » devant elle depuis le 21/12) (ni rangée, ni tableau) ; et la place suit la **première** réponse permise de `data-reponse`, la réponse modèle (aussi dans la mesure « réponse à l'étroit » d'`imprimer-td.py`), et non plus la plus longue variante acceptée | papier |
| À 320 px, une question bonus et « À ton tour » d'un bloc d'automatismes : la consigne serrée à côté du titre débordait, la page défilait | sous 560 px, le titre d'une telle question prend sa rangée, la consigne passe dessous | écran |
| Dans un bloc d'automatismes étroit (une colonne, 1000 à 1100 px de fenêtre), la consigne réduite à quelques mots par ligne | le bloc ne met la case sur la rangée de la consigne que s'il a **420 px au moins** (la consigne a alors 170 px environ, ou plus) ; plus étroit, la case passe sous la consigne, comme sur téléphone | écran |
| Un bloc d'automatismes qui porte sa figure, placé dans une colonne : la figure restait au-dessus du tableau | le moteur pose le côte à côte (la figure à gauche, `data-proportions` du bloc, `1/3` par défaut) aussi dans une colonne ; dans une colonne trop étroite pour un tableau, les questions restent en rangées | papier et écran |
| Plusieurs `svg` d'une figure empilés dans une colonne | `data-disposition="ligne"` sur la figure : côte à côte (sans lui, rien ne change) | écran et papier |
| « ? », « : » seuls à la ligne (67 pages à 320 px) | le moteur pose une espace insécable (U+00A0) à l'affichage devant « ? », « ! », « : », « ; », « » » et après « « », jamais dans le code ni les champs. Pas d'espace **fine** insécable (U+202F) : la police Atkinson Hyperlegible ne l'a pas, le PDF passerait à une police de remplacement ; l'espace insécable a la largeur d'une espace ordinaire | écran et papier |
| « ci-contre » coupé à son trait d'union | `<span class="td-insecable">ci-contre</span>` (`white-space: nowrap` ; le trait d'union insécable U+2011 n'est pas dans la police non plus) | écran et papier |
| À l'écran, une ligne de code passée à la ligne : les bandes grises et les filets d'indentation descendaient sur ses rangées de suite, qu'on lisait comme un niveau de plus | ils s'arrêtent à la première rangée de la ligne ; « → » marque la suite | écran |
| À l'écran, un code large coupé, avec ses « → », même à 1440 px | trois causes : la mesure (`ajusterCodes`) ne voyait jamais déborder une ligne qui avait un `<wbr>` (posé après « , », « ( », « [ »), ni une case de code à trous (plafonnée à la largeur de sa rangée) ; la réduction s'arrêtait à 8 % ; et le cadre gardait ses marges. En T265, un code plus large débordait dans la marge de droite : **retiré en T268** (l'enseignant : pas de débord hors du cadre). Maintenant, à partir de 769 px : 1. toute la largeur du cadre ; 2. une police plus petite, jusqu'à **10 pt** ; 3. seulement ensuite, la ligne passe à la suite avec « → » (détail : « Le code à l'écran ») | écran |
| `data-compact` ne gagnait presque rien sur papier | l'interligne serré s'applique aussi aux rangées et aux bandes d'indentation : 10 % de hauteur en moins pour un code de 4 lignes (essai 11) ; deux pages l'emploient : le TP « Arbre phylogénétique » (sans papier) et la feuille 2 d'« Arbres binaires de recherche » (`abr/feuille-2.html`, sur papier) | papier |
| `data-erreur="dessous"` : un vide à droite d'un code court (le code prenait la moitié de la largeur) | le code à la largeur de ses lignes (35 mm au moins), la zone de réponse prend le reste ; aucune page publiée ne l'emploie | papier |
| `verifier-td.py` ne contrôlait ni `data-largeur-papier`, ni `data-equilibre` | il refuse une valeur ou une place inconnue, et un 6e bloc entre la consigne et la réponse de la zone que `data-equilibre` fait grandir (le 6e passait sous la réponse) | outil |
| `imprimer-td.py` ne mesurait pas les cases d'un code à trous | « réponse à l'étroit » pour une case plus étroite que sa réponse modèle (la première permise) écrite à la main, à 2,5 mm par caractère ; le remède : `data-largeur` (en caractères) plus grand sur la question | outil |
| Un blanc sous un dessin, dans un encadré (« À retenir » : le texte à gauche, la figure à droite, rien sous la figure), n'était pas vu : 78 × 16 mm dans « À retenir » d'ABR 1 | c'est un trou (« dans un encadré, sous un dessin ») : un dessin, ou une boîte grisée du PDF de contrôle, couvre au moins la moitié du blanc, juste au-dessus (12 mm au plus : sa légende peut être entre eux) ou juste au-dessous | outil |

### Les images des trous : `imprimer-td.py --image dossier/`

`imprimer-td.py --image dossier/ adresse feuille.pdf` écrit chaque page de la feuille avec ses trous surlignés, **mesurés sur le PDF de contrôle** : les mêmes que la ligne « blancs : » et les alertes. Dans ce PDF de contrôle, la boîte de chaque dessin (`svg`) est grisée, comme la place pour répondre (et, depuis T265, un cadre de code à sa largeur) : le blanc entre les cases d'un arbre de dossiers ou de prénoms (des cases rectangulaires reliées par des traits droits) n'est plus compté comme un trou ; le blanc **autour** d'un dessin, si. `mesurer-blancs.py`, lancé seul sur un PDF publié, ne voit ni la place pour répondre grisée, ni la boîte des dessins à traits droits, ni les cadres à leur largeur : il donne une autre densité, le plus souvent plus basse : sur le même PDF de la feuille 3 des arbres (branche `atelier/t249c-arbres-f2-f3`), pages 1 à 4, 85/84, 78/85, 81/86, 80/85 % (seul / `imprimer-td.py`). Pour les images, utiliser `imprimer-td.py --image`. (Un essai pour reconnaître ces dessins dans le PDF seul a été écarté en T261 : il prenait aussi pour des dessins les cases d'un code à trous et des tableaux.)

### Ce qui change pour les TD existants

Mesuré de nouveau le 14/12 (T326) sur les 131 pages de TD du dépôt (hors `modele.html`), moteur de `main` (a65e73b) contre moteur de la branche, page par page (PDF A4 de la feuille vierge, imprimé comme `imprimer-td.py`, comparé à 50 ppp ; écran en pleine page à 320, 768 et 1440 px). Pour le rejouer : `python3 -I charte/essais/comparer-moteurs.py --ecran --sortie /tmp/cmp.jsonl` (15 à 30 minutes ; reprend là où il s'est arrêté ; `--garder dossier` garde les deux PDF de chaque page), puis `--resume --sortie /tmp/cmp.jsonl` pour le résumé seul. La liste feuille par feuille (pages, densités, ce qu'il faut poser) est un livrable de T326, hors du dépôt.

Le résumé, tel que l'écrit le script :

```
Moteur de origin/main → moteur de la copie, 131 pages de TD.
Papier : 102 feuilles changent (96 publiées, 192 pages de feuilles publiées).
Feuilles qui changent de nombre de pages : 8
Écran à 320 px : 119 pages changent
Écran à 768 px : 68 pages changent
Écran à 1440 px : 88 pages changent
PDF publiés touchés : 75
```

- **Papier** : les causes possibles, par feuille, sont dans la sortie du script (ce qui est présent sur la page : espaces insécables, code à trous, réponse modèle, coffre, légende, côte à côte imbriqué, ligne pleine, colonne des numéros à 14 mm ; depuis T326, la suite décalée d'une ligne de message d'erreur). Le TP « Arbre phylogénétique », sans papier, est compté mais n'a rien à régénérer.
- **Huit feuilles changent de nombre de pages** ; la correction de chacune, essayée (même mesure : la feuille garde ses pages) :

| Feuille | Pages | Cause | Correction dans la page |
|---|---|---|---|
| `nsi-terminale/…/arbres-binaires-exercices-terminale/arbre/index.html` | 4 → 5 | côte à côte imbriqué en 1/2 | ligne 328 : `data-proportions="1/2"` → `data-proportions="2/5"` (4 pages) |
| `nsi-premiere/…/algorithmes-gloutons-premiere/casse-du-siecle/index.html` | 4 → 3 | code à trous | `data-trous-lignes="toutes"` sur `<main>` (4 pages) ; mieux, à terme : recomposer en 2 ou 4 pages pleines |
| `nsi-premiere/…/dm-flash-premiere/dm-noel/index.html` | 4 → 3 | code à trous | idem (4 pages, le PDF de `main` au pixel ; sa page 4 était déjà presque vide sur `main` : à recomposer) |
| `nsi-terminale/…/dm-flash-terminale/dm-poo-itineraire/index.html` | 4 → 3 | code à trous | idem (4 pages, le PDF de `main` au pixel ; sa page 4 était déjà presque vide sur `main` : à recomposer) |
| `nsi-terminale/…/td-bac-recursivite/feuille-2.html` | 4 → 3 | code à trous | idem (4 pages, le PDF de `main` au pixel ; sa page 4 était déjà presque vide sur `main` : à recomposer) |
| `nsi-premiere/…/algorithmes-gloutons-premiere/odyssee-du-livreur/index.html` | 3 → 2 | code à trous | aucune : une feuille de 3 pages (interdit) passe à 2 (densité 87 et 74 %, bas de la page 2 : 16 mm) |
| `nsi-premiere/…/bases-python/td-recapitulatif-3.html` | 3 → 2 | code à trous | aucune : 3 → 2 (densité 74 et 81 %, bas : 13 et 4 mm) |
| `nsi-terminale/…/td-bac-processus/feuille-3.html` | 5 → 4 | code à trous | aucune (`data-pages-max="5"`) ; la page 4 a 77 mm de blanc en bas : à remplir à la recomposition (C22, Atelier T270) |

- **Écran** : causes, à 320 px, les bandes d'indentation arrêtées à la première rangée, les espaces insécables et (T326) les lignes figées à cases passées à la suite ; à 768 et 1440 px, le code qui prend toute la largeur de son cadre puis est réduit (jusqu'à 10 pt) au lieu de passer à la suite, et la pastille « [coffre] bonus ».
- **Corrigés** : non mesurés par `comparer-moteurs.py` ; un corrigé compact change dès qu'une de ses feuilles a une question bonus (le coffre remplace « ★ ») ou un code à trous ; à régénérer avec les feuilles.
- **Outils** : `verifier-td.py` : les 131 pages passent (12 reçoivent une note : une question bonus du tronc imprimée sans légende ; le moteur écrit alors « bonus » en toutes lettres à côté du coffre).

## Nouveautés du 02/12 (T250) : une page dense partout (critique C20)

L'enseignant, sur le TD des arbres (2/12) : « Les TD version numérique sont plutôt bien, mais la version papier, quand on l'imprime, il y a des trous partout : c'est vraiment quelque chose à vérifier. On avait dit que tout devait être tassé, et là ce n'est pas du tout le cas. » Les pages allaient jusqu'en bas (C14), mais elles étaient trouées **à l'intérieur**. L'ancienne mesure ne voyait que le bas de page et les vides de 50 × 20 mm. Règle C20 : **une page imprimée est dense partout, pas seulement en bas.**

### Ce que l'outil mesure, et ses seuils

`charte/mesurer-blancs.py` (appelé par `imprimer-td.py` : ligne « blancs : » et alertes « Attention : mise en page, blanc ») lit chaque page en grille de 1 mm. Pour chaque page :

- **la densité** (en %) : la part occupée de la zone imprimée. Comptent comme occupés : l'encre et ce qui l'entoure de près (un blanc de moins de 10 mm dans un sens) ; **la place pour écrire** (l'intérieur d'un cadre vide, une case de tableau à remplir, l'espace entre deux lignes d'écriture) ; **la boîte d'un dessin** (le blanc entre les branches d'un arbre). Alerte **sous 80 %** ;
- **les trous**, un par alerte, avec la page, la position (x, y en mm depuis le coin haut gauche), la taille et ce qui les borde :
  - **à côté d'un bloc** (dessin, tableau, code, texte), **sous une colonne plus courte que sa voisine**, ou **à côté d'un bloc étroit laissé seul** : 15 mm de large et 13 mm de haut au moins ;
  - **entre deux blocs**, sur 60 % de la largeur au moins : 8 mm de haut au moins, que le bloc du dessous soit du texte, un encadré ou un tableau ;
  - **dans un cadre plus large que son contenu** (un code court dans un cadre pleine largeur, quand même sa plus longue ligne s'arrête à 40 mm ou plus du bord) : 40 mm de large ou 1000 mm² au moins ; plus petit, c'est une « Remarque », qui ne fait pas de la page une page trouée ;
- **le bas de page** : 15 mm au plus (C14, inchangé), mesuré jusqu'à 10 mm du bord du bas, quel que soit le pied (T459).

Ne sont pas des trous : une gouttière (6 mm), un interligne, l'espace ordinaire entre deux blocs (2 à 5 mm) ; la ligne d'un titre de partie, posé sur son filet (seul compte le blanc au-dessus du titre) ; les 7 mm au-dessus d'une ligne d'écriture (un trait seul, sans montant à ses bouts : pas le haut ni le bas d'un cadre ou d'un tableau) ; la fin de lignes courtes d'un paragraphe contre la marge droite ; un petit écart à l'intérieur d'un cadre (un commentaire aligné dans un code).

Sur un PDF publié (`mesurer-blancs.py` appelé seul), la place pour écrire est reconnue à son trait, si ce trait est foncé (moteur actuel) : un essai de huit questions courtes en tableau pleine largeur n'a aucun trou. Deux limites : les lignes claires d'un PDF ancien ne sont pas reconnues (« Exercices sur les variables », page 1, question 3 : un trou de 189 × 27 mm) ; et un cadre de code à écrire dont le code de départ est imprimé en tête compte comme un trou (« TP boucles, sapin, juste prix, dés », `nsi-premiere/fichiers/tp-python-premiere/tp-boucles-sapin-juste-prix-des.pdf`, page 2, question 3 : 120 × 9 mm à droite de `from random import randint`, 187 × 10 mm au bas du cadre). `imprimer-td.py`, lui, mesure un PDF de contrôle où toute la place pour répondre est grisée (et, depuis T261, la boîte de chaque dessin ; depuis T265, un cadre de code à sa largeur) : ces deux limites ne le touchent pas. Un cadre dont le trait n'est pas imprimé n'est pas reconnu comme cadre : son blanc est signalé comme un trou ordinaire.

**Calibrage, en regardant les pages** (2/12) :
- les cinq PDF des arbres, jugés troués par l'enseignant (les versions d'avant T249 ; la feuille 1 recomposée est publiée depuis le 3/12, les quatre autres sont en cours) : les 20 pages sont signalées (densité 61 à 89 %, 60 trous, vérifiés sur l'image). La page 1 de « Parcourir un arbre » (89 %) n'a qu'un trou : le cadre du code de « À retenir » est 40 mm plus large que sa plus longue ligne ;
- les pages denses du dépôt : « Commandes Linux » (terminale) page 2 : 92 %, aucune alerte ; « Fonctions sur les listes » pages 1 et 2 : 89 et 88 %, aucun trou ni alerte de densité (la page 2 a 33 mm de blanc en bas, signalés par C14) ;
- les témoins du Gardien T255 (`temoins_seuils.py`, rejoué le 2/12) : un blanc de 12 mm entre deux paragraphes, au-dessus d'un encadré, au-dessus d'un tableau, à côté d'un dessin avec ou sans trait dessous, un code de longueurs inégales dans un cadre trop large : signalés. Son code court dans un cadre pleine largeur, au trait de 1 px, n'est pas signalé : un trait aussi fin échappe à la grille de 1 mm, et les lignes courtes du code comptent alors comme de la prose. Dans un cadre de code du moteur, le code court dans un cadre pleine largeur est signalé (essai de `tester-outils.py`) ;
- les contrôles LaTeX de l'enseignant ne servent pas de repère : on y répond sur copie, et leurs figures sont centrées avec du blanc de part et d'autre (40 à 60 %).

**Voir les trous** : `python3 -I charte/mesurer-blancs.py feuille.pdf --image dossier/` écrit chaque page avec ses trous surlignés en rouge, numérotés comme les alertes, et les petits blancs dans un cadre en tirets orange. `--tableau` donne une ligne par PDF (pages, pages trouées, trous, remarques, densité la plus basse, densité moyenne).

L'outil ne remplace pas le regard : il compte un cadre vide comme occupé, et ne voit donc pas un cadre trop grand pour ce qu'on y dessine ; il ne voit ni une figure trop petite, ni une page laide. **Regardez chaque page.**

### Remplir la page : ce que le gabarit offre

| Le trou | Le moyen | Écriture |
|---|---|---|
| Blanc de part et d'autre d'une figure ou d'un code étroit, dans une colonne trop large | une proportion plus étroite pour cette colonne ; depuis T261, la colonne à la largeur de son code ou de son dessin | `data-proportions` (`1/4`, `1/3`, `2/5`…) ; `data-proportions-papier="1/4"`, la proportion sur papier seulement (l'écran garde `data-proportions`) ; `data-largeur-papier="contenu"` sur la colonne (T261, ci-dessus) |
| Une colonne plus courte que sa voisine (tableau de questions à côté d'un grand arbre, cadre à côté d'un long code) | les deux colonnes finissent ensemble : la **dernière zone imprimée** de la colonne courte grandit | **nouveau** : `data-equilibre` sur le côte à côte (ou sur un `div.td-automatismes` qui porte sa figure) ; mieux encore : passer une question d'une colonne à l'autre, dans l'ordre de lecture |
| Une petite figure seule dans une colonne large, et rien à mettre à côté | le dessin à la largeur de sa colonne (il grandit aussi en hauteur) | **nouveau** : `data-largeur-papier="pleine"` sur `figure.td-schema` |
| Une question courte seule sur toute la largeur, ou deux petites questions l'une sous l'autre | deux colonnes, ou le tableau « N° \| Consigne \| Réponse » | `div.td-colonnes`, ou des `courte` qui se suivent (le moteur fait le tableau) |
| Une figure, puis ses questions dessous | côte à côte : la figure \| ses questions | `div.td-cote-a-cote` (MISE-EN-PAGE.md, § 3) |
| Un cadre à dessiner trop grand ou trop petit | un cadre à la taille du dessin attendu | `data-hauteur` et `data-largeur` (en mm) sur la question `libre` à `data-zone="cadre"` |
| Des lignes d'écriture en trop | autant de lignes que la réponse modèle en demande à la main | `data-lignes` |
| Un vide en bas de page après un bloc insécable | « Pour aller plus loin », une question remontée, ou `data-coupable` sur un côte à côte trop haut | `section.td-aller-plus-loin` |

Les trois moyens nouveaux n'agissent **que sur papier**, et **que sur une page qui les déclare**. Vérifié le 2/12 : huit TD imprimés avec le moteur de la branche et celui de `main` donnent des PDF identiques au pixel près (dont la feuille 1 des arbres, la feuille 2 de l'ABR et la démonstration du gabarit) ; trois pages ont le même écran à 320, 768 et 1440 px, en clair et en obscur (sauf une petite zone de « TD type bac, processus », feuille 3, qui change d'une capture à l'autre sur le même moteur) ; et, sur un témoin, l'écran est le même avec et sans les attributs.

**`data-proportions-papier`** prend les valeurs de `data-proportions`. Le moteur (place des réponses) et `verifier-td.py` (longueur des lignes de code) comptent la colonne papier avec elle. Essai : une ligne de code de 27 caractères, dans le premier bloc, est refusée par `verifier-td.py` et coupée à l'impression en `1/4` ; elle est acceptée et imprimée entière en `1/2`.

**`data-equilibre`** :
- ce qui grandit : la **dernière zone imprimée** de la colonne la plus courte, si c'est une question `libre` (cadre à dessiner ou lignes d'écriture, hors rangée) ou un tableau de questions (aussi celui que le moteur construit avec des `courte` qui se suivent, et le bloc d'automatismes). Une jumelle d'écran (`data-support="ecran"`) placée après elle n'y change rien ;
- **plafond** (chef d'orchestre, 2/12) : un cadre à dessiner ou des lignes grandissent jusqu'à **1,5 fois** leur taille écrite, pas plus ; le blanc qui reste est signalé comme un trou. Un tableau n'a pas de plafond : ses rangées grandissent jusqu'au bas de la colonne voisine ;
- ce qui ne grandit pas : un code, une figure, une `courte` en rangée, un paragraphe. Le blanc reste, et l'outil le signale ;
- l'ordre ne change pas : les blocs d'une question (consigne, code, paragraphe, réponse) restent dans l'ordre de la page, cinq blocs au plus entre la consigne et la réponse ;
- essais (`tester-outils.py`) : un cadre de 20 mm suivi de sa jumelle d'écran passe à 30 mm ; un tableau de trois `courte` passe de 27 à 67 mm, jusqu'au bas de l'arbre voisin ; deux lignes d'écriture sous un code et un paragraphe passent de 14 à 21 mm, l'ordre étant gardé.

![Avant / après : la feuille 1 des arbres, pages 1 et 2, avec data-equilibre et data-proportions-papier (essai, la page n'a pas été modifiée)](images-mise-en-page/remplir-avant-apres.jpg)

**L'essai sur la feuille 1 des arbres** (2/12, la version d'avant T249 ; script `charte/essais/essai-remplir.py`, sur une copie de travail ; la page n'est pas modifiée). Attributs posés : `data-equilibre` sur les dix côte à côte de premier niveau de la feuille et sur le bloc d'automatismes de la partie 1 ; `data-proportions-papier="1/3"` sur le côte à côte du tournoi (partie 2). La copie passe `verifier-td.py` (« tout est juste »), son PDF est vierge, toujours en 4 pages. Mesure d'`imprimer-td.py`, avant → après :

Tableau écrit par le script (« remarques » : les petits blancs dans un cadre, comptés à part) :

| Page | Trous | Remarques | Densité |
|---|---|---|---|
| 1 | 3 → 3 | 0 → 0 | 78 → 81 % |
| 2 | 2 → 2 | 1 → 1 | 77 → 82 % |
| 3 | 5 → 3 | 0 → 0 | 74 → 80 % |
| 4 | 3 → 2 | 1 → 1 | 78 → 81 % |
| en tout | 13 → 10 | 2 → 2 | |

Ce qu'on voit sur les pages : en page 1, le tableau des automatismes descend jusqu'au bas de l'arbre 7 et le tournoi passe dans une colonne de 60 mm ; en page 2, le tableau des questions 9 à 13 finit avec le cadre de la question 8 ; en page 3, les tableaux de « Pour aller plus loin » finissent avec la figure voisine. Densité : +3 à +6 points selon la page. Le reste demande une vraie remise en page (ci-dessous) : les attributs ne remplacent pas la composition.

### Pourquoi les pages des arbres sont trouées (et le remède, pour l'Atelier)

Mesuré le 2/12 sur `arbre-1.pdf` à `abr-2.pdf`, les versions d'avant T249 (la feuille 1 recomposée est publiée depuis le 3/12) ; les numéros sont ceux de l'outil (`--image`).

1. **Figures à leur taille fixe, centrées dans une colonne plus large** (le tournoi, l'arbre 7, les arbres de la partie 5) : la largeur du SVG est fixée en pixels (57 mm pour un arbre de 216 px), la colonne fait 90 mm, et une figure seule dans sa colonne est centrée. Remède : une proportion plus étroite (`data-proportions` ou `data-proportions-papier`), ou la figure à la largeur de sa colonne.
2. **Colonnes déséquilibrées** : un tableau de 5 questions (41 mm) à côté d'un arbre de 49 mm ; une `courte` (« Combien de matchs ? ») à côté d'un tournoi de 30 mm ; un code de 7 lignes à côté d'un cadre de 50 mm. Le côte à côte aligne ses colonnes en haut : la plus courte laisse un blanc dessous. Remède : `data-equilibre`, ou une question de plus dans la colonne courte.
3. **Cadres de code pleine largeur pour un code étroit** : un `pre.td-code` prend toute sa colonne, même pour 25 caractères. Remède : le code dans un côte à côte à sa mesure, ses questions à côté (depuis T261 : `data-largeur-papier="contenu"` sur la colonne du code, ou sur le `pre` seul).
4. **Cadres à dessiner à hauteur fixe** (`data-hauteur="50"`), choisis avant la mise en page : ils fixent la hauteur de la colonne et creusent la voisine. Remède : la taille du dessin attendu, puis l'équilibre.
5. **Paragraphes sur toute la largeur après un bloc en colonnes** : le paragraphe suit la plus haute des deux colonnes, la plus courte reste vide (« vide entre deux blocs »). Remède : mettre le paragraphe dans la colonne courte.

Le moteur ne déplace aucun bloc ; il n'agrandit que ce qu'une page lui demande d'agrandir (un cadre ou des lignes jusqu'à 1,5 fois, un tableau sans plafond) (C5 : la mise en page se pense feuille par feuille).

## Nouveautés du 01/12 (T207) : petites suites, toutes à déclarer ou sans effet sur les TD existants

### « Trouve l'erreur » au code étroit (`data-cote="oui"`) : trois réglages pour le papier

| Attribut (sur la question) | Effet sur papier |
|---|---|
| `data-proportions="3/5"` | la part du **code** (comme un côte à côte : `1/2` par défaut, `1/3`, `2/5`, `3/5`, `2/3`…) ; le message d'erreur prend le reste |
| `data-cote-reponse="dessous"` | « Quelle ligne faut-il corriger ? Ligne n° … » et « Ligne corrigée : ____ » passent **sous le code et le message**, sur toute la largeur, sur une même rangée (au lieu d'être sous le code seul, en face d'un vide quand le message est plus haut que le code) |
| `data-erreur="dessous"` | le message d'erreur passe **sous le code, sur toute la largeur** : ses lignes ne se coupent plus ; la zone de réponse monte à droite du code. Coûte de la hauteur (un message de 9 lignes : environ 45 mm) |

Rien n'est automatique : sans ces attributs, la mise en page ne change pas. `imprimer-td.py` signale maintenant chaque ligne d'un message d'erreur qui se coupe sur papier (« Attention : ligne d'un message d'erreur coupée sur papier, q8 : « File "rechercher.py", line 10, in <modul » ») : on choisit alors `data-erreur="dessous"` si la page a la place, ou on le laisse (la ligne se coupe, comme avant). `verifier-td.py` refuse une autre valeur.

```html
<section class="td-q" data-type="erreur" id="q8" data-cote="oui" data-cote-reponse="dessous" data-fichier="rechercher.py" data-ligne="7" data-reponse="…">
```

**Le cas réel : `abr/feuille-2.html` des arbres, question 44 (`id="q8"`)** : ajouter `data-cote-reponse="dessous"` supprime le rectangle vide de 96 × 27 mm de la page 2 (mesuré : page 2, « bas 14 mm », plus aucun vide ; 4 pages, « PDF vierge : oui »). `data-erreur="dessous"` y ferait passer la feuille à 5 pages : à éviter ; `data-proportions="2/5"` couperait le code.

### `data-avant` et les articles

Un article devant la valeur est un mot entier suivi d'une espace (sauf « l' », qui peut être collé), essayé du plus long au plus court : « les Mammifères » est accepté (avant : « le » était retiré, il restait « s Mammifères », refusé) ; « une … » aussi (avant : « un » était retiré, il restait « e … ») ; « l'… » comme avant. Un article collé à la suite n'est plus retiré : « le3 », « lahauteur 3 » étaient acceptés, ils sont maintenant refusés. « lesMammifères », « les Oiseaux » restent refusés. Seules les réponses avec `data-avant` ou `data-unite` sont concernées.

**L'élision (T326, 14/12)** : un début de `data-avant` qui finit par « de », « le », « la » ou « que » est aussi essayé élidé, collé à la valeur : avec `l'enfant droit de`, « l'enfant droit d'Ibrahim » est accepté (avant : refusé) ; « l'enfant droit d'Anli » reste refusé quand la réponse est Ibrahim, comme « dIbrahim ». La valeur est toujours comparée seule : aucune réponse fausse ne passe (essai : `charte/tester-moteur.py`, essai 12).

### Les cases d'un code à trous à l'écran

Une case fait 5 caractères de large au moins quand sa rangée a cette place ; dans un code très indenté sur un écran de 320 px, la rangée peut être plus étroite : la case prend alors toute la place de la rangée (22 px au plus étroit dans les TD publiés au 1/12, contre 14 px avant). Elle n'est jamais coupée au bord du cadre et ne le fait jamais défiler, hors d'une ligne alignée ou d'un code `data-retour-ligne="non"`, qui ne passent jamais à la ligne et défilent dans leur cadre comme avant (§ 6) ; depuis T326, sur un écran de moins de 769 px, une ligne alignée qui porte une case passe quand même à la suite (Golden Sac, questions 12 et 13 : les cases sortaient du cadre à 320 px) (le contrôle : `tester-moteur.py --tout`, à 320 et 390 px). Elle reste avec ce qui la touche : le mot d'avant (« append( ») passe à la ligne avec elle quand ils tiennent ensemble sur une rangée, sinon il reste seul au bout de la rangée d'avant ; ce qui la suit (« ) », « ), », « ): ») reste toujours sur sa rangée. Le mot déplacé garde sa coloration. Sur papier, rien ne change.

### Une feuille sans papier : `data-papier="non"`

Sur `<main>` (`<main class="td" … data-papier="non">`) : le bouton « Imprimer la feuille » disparaît (TP fait sur machine seule : le TP « Arbre phylogénétique », décision du 1/12). L'impression par le navigateur reste possible et donne toujours la feuille vierge. `verifier-td.py` n'accepte que la valeur `non`.

### Le corrigé : la dernière page

La dernière page d'un corrigé peut rester en partie vide (enseignant, 1/12) : `imprimer-td.py --corrige` ne signale plus son bas (les rectangles vides, eux, restent signalés).

### Ce qui change pour les TD existants

Rien à l'écran ni sur papier pour les TD qui n'emploient pas ces attributs, sauf : les cases des codes à trous à l'écran (largeur minimale, gardées avec leur mot) ; avec `data-avant` ou `data-unite`, « les … » et « une … » maintenant acceptés, et un article collé (« le3 », « lahauteur 3 ») maintenant refusé ; de nouvelles alertes de `imprimer-td.py` (lignes de message d'erreur coupées), non bloquantes.

## Nouveautés du 30/11 (T177)

Démonstration de tout ce qui suit : [`demonstration.html`](demonstration.html) (à ouvrir à 1440 et 320 px, puis à imprimer). Cas limites joués par `charte/tester-moteur.py` sur `charte/essais/moteur.html`. Ce moteur reprend aussi les moyens de T140 (section suivante) et les corrections de T140b, jamais publiés avant.

### 1. La figure à côté de ses questions, même avec un tableau d'automatismes

Un côte à côte (T140) accepte maintenant les questions courtes que le moteur regroupe sur papier en tableau « N° | Consigne | Réponse » : le tableau se construit **dans la colonne**, à la largeur de la colonne (numéro de 10 mm ; case « Réponse » de 30 mm au moins, élargie pour la plus longue réponse). Avant, un tableau empêchait la mise côte à côte.

```html
<div class="td-cote-a-cote" data-proportions="1/3">
  <div class="td-col">
    <figure class="td-schema"><svg …>…</svg><figcaption>L'arbre 7.</figcaption></figure>
  </div>
  <div class="td-col">
    <div class="td-automatismes">
      <section class="td-q" data-type="courte" id="q1" data-comparer="liste" data-reponse="1 4 9">
        <p class="td-consigne">Ses feuilles, de gauche à droite ?</p>
        <div class="td-correction"><p>1, 4 et 9.</p></div>
      </section>
      <section class="td-q" data-type="courte" id="q2" data-reponse="6" data-unite="nœuds|noeuds" data-avant="taille">
        <p class="td-consigne">Sa taille ?</p>
        <div class="td-correction"><p>6 nœuds.</p></div>
      </section>
    </div>
  </div>
</div>
```

| | Écran | Papier |
|---|---|---|
| `data-proportions` | la part du **premier** bloc : `1/3` (une figure étroite), `1/4`, `2/5`, `1/2`, `3/5`, `2/3`, `3/4` | la même |
| À 1000 px et plus | deux colonnes ; la figure (premier bloc) est **épinglée** (`position: sticky`) tant qu'on répond à côté, si elle tient dans la fenêtre et si l'autre bloc est plus long ; `data-collant="non"` l'empêche | deux colonnes, 6 mm entre elles |
| Au-dessous de 1000 px | une colonne, **la figure d'abord** (l'ordre de la page) | |
| Tableau d'automatismes | | dans la colonne de droite, à côté de la figure ; deux colonnes de questions seulement sur toute la largeur |
| Le bloc reste entier sur une page | | oui ; `data-coupable` le laisse passer d'une page à l'autre entre ses questions |

Une figure seule dans sa colonne est centrée dans la colonne.

### 2. Le bloc « Automatismes »

`div.td-automatismes` autour de petites questions (`courte`, `qcu`, `cases`, `libre` ; un paragraphe et la figure sont admis ; `verifier-td.py` refuse le reste). **La figure peut être dans le bloc** (`figure`, `svg` ou `.td-schema` enfant direct) : le moteur pose alors lui-même le côte à côte, la figure à gauche (`data-proportions` du bloc, `1/3` par défaut ; `data-coupable` passe au côte à côte), depuis T265 aussi dans une colonne d'un côte à côte :

```html
<div class="td-automatismes" data-proportions="1/3">
  <figure class="td-schema"><svg …>…</svg></figure>
  <section class="td-q" data-type="courte" id="q1" data-reponse="6"><p class="td-consigne">Sa taille ?</p>…</section>
  <section class="td-q" data-type="courte" id="q2" data-reponse="3"><p class="td-consigne">Sa hauteur ?</p>…</section>
</div>
```
 **À l'écran** : des rangées compactes (numéro, consigne, case sur une même rangée dès 560 px, si le bloc a 420 px au moins : T265) et **un seul bouton** « Vérifier les N réponses » : il juge chaque question remplie, laisse les vides, et dit l'état du bloc (« Tout est juste », « Reprends celles marquées « à reprendre » », « 2 questions ne sont pas encore remplies »). Chaque question garde son état, son coup de pouce et sa correction (échelle d'aide) ; Entrée dans une case vérifie cette question seule. **Sur papier** : rien de propre au bloc, ses questions courtes forment le tableau habituel. Le titre de la partie (« 1. Automatismes ») reste dans la page (`h2.td-partie`).

### 3. Pleines pages A4 (C14) : mesurer le blanc

> **Revu le 02/12 (T250, C20)** : la mesure compte aussi les trous à l'intérieur de la page et donne une densité par page ; voir « Nouveautés du 02/12 » en tête de ce fichier. Les rectangles de 50 × 20 mm ci-dessous sont remplacés par les trous (15 × 13 mm, 8 mm entre deux blocs) et la ligne « blancs : » s'écrit « p. 1 : bas 8 mm, densité 86 %, trous 41×30 ».

- `imprimer-td.py` écrit pour chaque feuille une ligne **« blancs : p. 1 : bas 8 mm, vides 51×24 ; p. 2 : … »** et une alerte « Attention : mise en page, blanc, … » pour : un blanc de plus de **15 mm en bas** d'une page (la dernière comprise) ; chaque **rectangle vide d'au moins 50 × 20 mm à l'intérieur** d'une page (à côté d'une figure étroite, à droite d'un code court dans son cadre, sous une colonne plus courte que l'autre), avec sa position ; un nombre de pages différent de la **cible**. La place pour répondre (lignes, cases, cadres de dessin, tableaux à remplir) n'est pas un blanc : la mesure se fait sur un PDF de contrôle où elle est grisée, avec la même mise en page. Ces alertes remplacent les pourcentages de T140 (« plus d'un tiers de blanc », « remplie à moins d'un tiers »).
- **`data-pages-cible="2"`** (ou 4) sur `<main>` : le nombre de pages visé pour la feuille. **Une feuille fait 2 pages A4 pleines (recto verso), ou 4, jamais 3** (cible du chef d'orchestre, 30/11) : sans cible déclarée, une feuille d'un nombre impair de pages (plus d'une) est signalée. `data-pages-max` (4 par défaut) reste la limite qui bloque.
- **`charte/mesurer-blancs.py feuille.pdf [--bas 15] [--cible 2] [--dense 80] [--image dossier/] [--tableau]`** mesure un PDF déjà fait (depuis le 02/12, un cadre de dessin vide et les lignes d'écriture y sont reconnus à leur trait : ils ne comptent pas comme un blanc ; `--rect` est accepté et ignoré).
- Remplir sans gonfler, dans cet ordre : mettre côte à côte ce qui va ensemble (la figure et son tableau, un code court et ses questions) ; `data-coupable` sur un côte à côte trop haut pour la fin de page ; remonter une question courte ; **en dernier**, donner la place réelle d'une réponse (`data-lignes`, `data-hauteur`). Jamais de lignes en trop pour boucher un trou.

### 4. « À retenir » imprimé, cadre de dessin, lignes nettes, « Je sais… », choix

| Quoi | Écriture | Effet |
|---|---|---|
| « À retenir » | `<div class="td-encadre" data-genre="retenir">…</div>` (T140), avec, au besoin, un côte à côte dedans (texte \| figure) | imprimé **et** à l'écran, une seule copie (plus de `section.td-memo` doublée d'une copie `data-support="papier"`) ; trait double, titre « ★ À retenir » posé par le moteur |
| Cadre de dessin (R18) | `<section class="td-q" data-type="libre" data-zone="cadre" data-hauteur="45" data-largeur="90" data-lignes="0">` | sur papier, un cadre blanc à trait noir de 90 × 45 mm (en mm, avec `data-zone="cadre"` seulement ; sans `data-largeur` : toute la largeur de la colonne ; sans `data-hauteur` : `data-lignes` × 7 mm) |
| Lignes d'écriture | `data-lignes="5"` (libre, sortie, code) | des lignes **nettes**, noires, de 7 mm : une couche pleine par ligne (le dégradé répété d'avant sortait gris et dédoublé dans le PDF) ; même place qu'avant |
| « Je sais… » | `<ul class="td-criteres">` (en tête ou en fin de feuille) | sur papier, une **case vide** à bord noir devant chaque ligne, à cocher au stylo (avant : un carré noir plein) |
| Choix à 4 options | rien | sur papier, **jamais trois puis une** : quatre options courtes (12 caractères au plus) sur une ligne, sinon deux par ligne ; 5 options courtes : trois puis deux |

### Le corrigé imprimé : `imprimer-td.py --corrige` (compact) et `--corrige-feuille`

```
python3 -I charte/imprimer-td.py --corrige http://localhost:8000/…/arbre/index.html http://localhost:8000/…/arbre/feuille-2.html …/arbre-corrige.pdf
```

**Le nom du PDF doit finir par `-corrige.pdf`** (sinon le script refuse : une feuille vierge n'est jamais écrasée).

- **`--corrige` : le corrigé compact** (C14 vaut aussi pour un corrigé). Toutes les feuilles d'un seul tenant (comme le PDF réuni) ; chacune garde son bandeau (avec « Corrigé ») et est remplacée par une liste serrée sur deux colonnes : pour chaque question imprimée, son numéro papier (le coffre pour une question « pour aller plus loin » ou bonus), la réponse attendue en gras (en code pour du code ; la ligne d'un « Trouve l'erreur » avec son retrait ; la sortie attendue ; les lignes d'une question « ordre » dans l'ordre) et l'explication de sa correction (celle de sa jumelle d'écran pour une question papier qui n'en a pas). Un code de plus de 38 caractères, une figure de plus de 330 px de large ou un tableau prennent toute la largeur ; une petite figure reste dans sa colonne. Les consignes, figures de l'énoncé et « À retenir » ne sont pas recopiés : le corrigé se lit avec la feuille. Les blancs sont mesurés ; un nombre impair de pages est signalé (recto verso). Exemple réel : les trois feuilles « arbres » de T168, 5 pages au lieu de 22 ; les deux feuilles ABR, 4 au lieu de 13.
- **`--corrige-feuille` : le corrigé sur la feuille** (l'ancien `--corrige` du 30/11) : chaque feuille remplie par le moteur (`window.tdCorrige()`) : la première réponse permise dans chaque case, les bonnes options cochées et marquées ✓, les cases des codes à trous, la sortie attendue, la ligne et la correction des « Trouve l'erreur » (avec son retrait) ; la correction de chaque question dans un cadre « Correction » ; dans les tableaux de questions courtes, la réponse et son explication. « Nom et prénom » disparaît, « Corrigé » s'ajoute au bandeau ; les feuilles sont mises bout à bout, chacune sur ses pages. Plus long : à réserver à une feuille qu'on veut corrigée telle quelle.

Rien ne change à l'écran ni sur la feuille vierge. Le `source/corrige-pdf.py` de l'Atelier T168 n'est plus utile.

### « Pour aller plus loin » : la partie bonus d'une feuille (décision de l'enseignant, 01/12)

Chaque feuille a un tronc fini par tous (sa durée : le temps calculé au barème × 1,5 ne dépasse pas la durée annoncée ; `.claude/consignes/td.md`, règle 6), puis, au besoin, des exercices pour aller plus loin :

```html
<section class="td-aller-plus-loin">
  <h2 class="td-partie">Pour aller plus loin</h2>
  <section class="td-q" data-type="courte" id="q30" data-reponse="7">…</section>
</section>
```

- Le titre porte le coffre des bonus (écran et papier ; avant T268 : « ★ ») et le moteur ajoute dessous, en mots : « Pour aller plus loin, quand le reste de la feuille est fini : ces questions ne comptent pas pour valider la feuille. » La section est séparée du tronc par un trait en tirets. Sans `h2`, le moteur pose le titre « Pour aller plus loin ».
- Ses questions sont hors du tronc : « Feuille validée » ne dépend que du tronc, et l'avancement les compte à part : « Avancement : 18 sur 18, et 3 sur 9 pour aller plus loin ». Elles ne portent pas chacune le coffre (le titre de la section le porte).
- Imprimée comme le reste de la feuille (ce n'est pas `.td-plus-loin`, bloc d'écran seulement, qui reste inchangé). Les numéros continuent.
- Une feuille sans cette section ne change pas (l'avancement garde « · bonus 0 sur 3 » pour ses questions `data-bonus`).

### Une réponse longue dans un tableau d'automatismes

Dans une colonne étroite (côte à côte), une réponse qui ne tient pas sur une ligne de la case « Réponse » mais tient sur **deux** reste dans le tableau : sa case a deux lignes d'écriture de 7 mm (l'étiquette passe au-dessus). Sur toute la largeur, rien ne change (une réponse trop longue pour la case de 100 mm sort du tableau, comme avant). `imprimer-td.py` compte les deux lignes dans sa mesure « réponse à l'étroit ».

### Texte de figure sous 10 pt

`imprimer-td.py` nomme maintenant la figure fautive : « texte sous 10 pt : … — dans la figure « L'arbre 7… » (q3) : agrandir la figure ou son texte » (l'identifiant du SVG ou de sa figure, sinon son titre, son `aria-label` ou sa légende, et la question).

### 5. L'échelle d'aide (G59), réglable

| Moment | Ce que voit l'élève |
|---|---|
| Avant tout essai | la question et « Vérifier », rien d'autre |
| Après 1 essai faux | « Pas encore. Réessaie. » et le bouton **« Un coup de pouce »** : le premier clic montre ce qui ne va pas dans la dernière réponse (« Ta dernière réponse » : le retour `data-si`, le `data-retour` de l'option choisie, les cases fausses marquées, la ligne où la sortie diffère, le test qui échoue), les clics suivants les coups de pouce `p.td-aide`, un par un |
| Après 2 essais faux, ou quand tous les coups de pouce sont lus | « Voir la correction » (« Pas encore. Tu peux réessayer, ou voir la correction. ») |
| Réponse juste | « Juste ! » et la correction, pour comparer |
| Réponse rédigée (`libre`) | la correction dès que quelque chose est écrit |

Le message d'un essai faux dit toujours ce que proposent les boutons visibles (« Pas encore. Tu peux réessayer, ou voir la correction. » seulement quand « Voir la correction » est affiché), y compris pour un avancement enregistré avec l'ancien moteur. Dans un « Trouve l'erreur » d'indentation, une ligne au bon texte mais au mauvais retrait reçoit, au coup de pouce, une question sur le retrait (« dans quel bloc doit-elle être ? »), sans le nombre d'espaces.

Réglages, sur `<main>`, une partie ou une question : **`data-seuils="1 2"`** (défaut : essais faux avant le coup de pouce, avant la correction) ; **`data-retours="aussitot"`** : le retour ciblé tout de suite, sans clic (comportement d'avant). Le message d'erreur de Python d'une question « code » reste toujours affiché tout de suite. Les messages tirés au hasard ont disparu (R3) : plus de « Presque ? », de « Suis le programme ligne par ligne », de « Un coup de pouce peut t'aider ».

**Au contenu (Ateliers)** : un retour ciblé ou un coup de pouce ne donne jamais la valeur attendue ni la fin du raisonnement (l'aide en trois temps, décision de l'enseignant du 25/11 : `.claude/consignes/exigence-de-qualite.md`, règle 14) ; le moteur ne peut pas le vérifier.

### 6. Le code sur téléphone (R23), sans fausser la structure (revu après le Gardien T181)

À l'écran, à toute largeur, une ligne de **code** trop longue pour son cadre passe à la ligne ainsi :
- le moteur range chaque ligne en trois parts : son numéro, ses bandes d'indentation, son contenu (`span.td-c`). **Seul le contenu passe à la ligne** : la première rangée garde toujours le vrai retrait de la ligne (jamais de rangée vide avant le premier mot) ;
- chaque rangée de suite porte **« → » dans la marge des numéros** (comme la suite d'une ligne coupée sur papier), est décalée de **6 caractères** de plus que le début de la ligne (plus qu'un niveau d'indentation, pour ne pas ressembler au bloc suivant), sans bande grise ni filet d'indentation (depuis T265 ; avant, les bandes descendaient avec elle, et se lisaient comme un niveau de plus) ;
- la coupure se fait à une espace, ou juste après `,`, `(`, `[`, ou un `.` suivi d'un nom ; **jamais au milieu d'un nom** : un nom plus long que la largeur restante fait défiler cette ligne dans son cadre ;
- **une ligne alignée sur la précédente** (retrait qui n'est pas un multiple de 4 : la suite d'une parenthèse alignée, les rangées d'une matrice, un dictionnaire aligné) **et la ligne qu'elle continue ne passent jamais à la ligne** : elles défilent dans leur cadre, leurs colonnes gardent leur sens. `data-retour-ligne="non"` sur un `pre.td-code` l'impose à tout le code ;
- **un message d'erreur de Python et une console ne passent jamais à la ligne** : ils défilent dans leur cadre, et les carets `^^^` restent sous le bon mot ;
- **avant de passer une ligne à la suite** (à partir de 769 px ; T268, décision de l'enseignant : « couper la ligne, mais éviter au maximum ») : le code prend **toute la largeur de son cadre** (la marge des numéros resserrée de 2,6 à 1,75 em, presque plus de blanc à droite, et, dans une question ou un encadré hors colonnes, ses marges intérieures, jusqu'à 3 px du bord : le code ne sort jamais du cadre) ; s'il ne tient toujours pas, sa police est réduite, **jamais sous 10 pt** (13,33 px ; la taille d'écran est 15,2 px, soit 12 % de moins au plus) ; s'il ne tient pas à 10 pt, il garde sa taille et la ligne passe à la suite. Ce qui passe encore à la suite : `python3 -I charte/tester-moteur.py --lignes-coupees` (page par page, à 1440 et 1000 px) ; une ligne de 80 caractères au plus, dans une question pleine largeur, tient (essai : question 8 de la démonstration) ; la mesure est refaite au chargement complet de la page et quand une police arrive (et, depuis T265, elle voit une ligne qui a un `<wbr>` : avant, une telle ligne n'était jamais mesurée comme trop longue) ;
- sur téléphone (560 px et moins), un commentaire de fin de ligne passe au-dessus de sa ligne (avec ses bandes), un commentaire aligné de code à trous perd son alignement, et une case de code à trous plus large que la ligne est réduite à la largeur disponible ;
- les lignes d'une question « ordre » suivent les mêmes règles (sans numéro ni « → ») ;
- l'éditeur (« Écris le programme ») garde son défilement : c'est l'élève qui tape.

Mesuré sur toutes les pages de TD du dépôt (`charte/tester-moteur.py --tout`) : 129 pages, 3 872 lignes de code, à 320 et à 390 px : 0 ligne au retrait faussé, 0 nom coupé, 0 caret décalé, aucune page qui défile (01/12). Des blocs défilent encore dans leur cadre, comme voulu : à 320 px, 27 à cause d'une ligne alignée, 36 à cause d'un nom ou d'une chaîne plus longs que la place, 4 à cause d'une case ; à 390 px, 30 et 10. Sur `main`, 358 et 287 blocs défilaient.

Rien à écrire dans la page. Le papier ne change pas (ses propres règles : une ligne de plus de 80 caractères est refusée par `imprimer-td.py`).

**Pourquoi « 2010153025 » n'est pas refusé partout** : la tolérance des nombres (`5` = `5.0`, `1 000` = `1000`) lit aujourd'hui toute réponse dont on retire les espaces ; la restreindre aux espaces des milliers changerait 27 verdicts dans 17 pages du dépôt (mesuré : binaire en groupes de 4 « 1000 0000 », listes collées « 321 » pour « 3 2 1 »…). La liste refuse donc l'écriture collée **seulement en mode `data-comparer="liste"`** (opt-in), là où elle est ambiguë.

### 7. Les réponses acceptées (R2, R12)

| Attribut | Accepté | Refusé (essayé) |
|---|---|---|
| `data-comparer="liste"` (courte) + `data-reponse="1 4 9"` | `1 4 9`, `1, 4 et 9`, `1,4,9`, `1;4;9`, `1/4/9`, `1 \| 4 \| 9`, `1 → 4 → 9`, `1-4-9`, `[1, 4, 9]`, et collé `149` **si chaque valeur fait un caractère** ; `-1, 4, -3` (un tiret collé devant un nombre est son signe) | `1 5 9`, `9 4 1`, `1 4`, `2010153025` pour `20 10 15 30 25` |
| `data-comparer="ensemble"` | la même liste dans n'importe quel ordre (`N et P` pour `P N`) | une valeur de trop, de moins, en double |
| `data-avant="hauteur\|h"` | `hauteur 3`, `la hauteur : 3`, `h = 3`, `h=3`, `la hauteur est 3`, `hauteur vaut 3` ; un article seul devant la valeur (`le 10`) | `h = 4`, `hauteur 33` |
| `data-unite="arêtes\|aretes"` (T140) | `3 arêtes` ; avec `data-avant` : `hauteur = 3 arêtes` | `33 arêtes` |
| question `sortie`, ligne qui commence par `[` `(` `{` et finit par `]` `)` `}` | `[1,2,5,8]` pour `[1, 2, 5, 8]` (espaces après une virgule, un deux-points, contre un crochet) ; automatique | `[1, 2, 8, 5]`, `1 2 5 8` |
| `data-tolerer="casse"` (question, partie ou `<main>`) | `select nom from eleve` en mode `code` | toute autre requête |
| `data-tolerer="accord"` | `droit`, `droites` pour `droite` (le e et le s de fin de mot) | `gauche` |
| `data-comparer="commande"` (T140, T510) | comme le shell : `ls -al` = `ls -l -a` = `ls -la`, invite `$`, espaces multiples, `dossier/` (Nouveautés du 28/12, T510) | `LS -la`, `ls -l`, `cat L.txt/`, `grep "password"L.txt` |
| `data-distinct` (trous, T140) | deux cases qui demandent deux éléments différents n'acceptent pas la même réponse | |

`verifier-td.py` refuse une valeur inconnue de `data-comparer`, `data-tolerer`, `data-seuils`, `data-pages-cible`, `data-hauteur`/`data-largeur` d'un cadre hors de 10 à 260 mm (attention : sur une question `trous`, `data-largeur` reste la largeur des cases en caractères, T123b), et une question d'un autre type dans `td-automatismes`.

### 8. Les ligatures

Aucune ligature de la police de code, nulle part dans la feuille (code, `code` dans une phrase, cases, éditeur) : `==`, `!=`, `>=`, `->`, `__init__`, `//` s'affichent et s'impriment tels qu'on les tape.

### Ce qui change pour les TD existants (sans retoucher les pages)

- **Écran** : l'échelle d'aide (plus de « Un coup de pouce » avant d'essayer, retours ciblés au clic) ; les lignes de code trop longues passent à la ligne selon les règles du § 6 au lieu de défiler (téléphone et écran large), sauf les lignes alignées, qui défilent comme avant ; les messages d'erreur et les consoles défilent comme avant ; plus aucune ligature.
- **Papier** : lignes d'écriture nettes ; cases vides de « Je sais… » ; choix à 4 options sur deux colonnes au lieu de trois puis une (et 5 options courtes : trois puis deux) ; soulignement simple des nombres et deux lignes d'écriture pour une réponse courte plus longue qu'une ligne pleine (T140) ; plus de numéros de ligne sur un `pre` en `data-langage="texte"` (T140). **Chaque feuille garde son nombre de pages** (121 PDF refaits et comparés à ceux de `main` le 01/12 : même nombre de pages pour chacun). **Un PDF réuni peut gagner une page** : celui de `td-bac-sql-1` passe de 5 à 6 pages (la 6e presque vide), parce que ses réponses `INSERT` reçoivent maintenant deux lignes d'écriture (elles n'avaient pas la place d'être écrites) ; il est à remettre en page par son Atelier avant d'être régénéré (C14). Les PDF publiés ne changent pas tant qu'on ne les régénère pas.
- **Correction** : les listes de valeurs justes écrites autrement ne sont acceptées qu'avec `data-comparer="liste"` ; seule la tolérance des espaces dans une liste affichée par Python est automatique (`sortie` et `courte` en mode texte).
- **Outils** : `imprimer-td.py` mesure les blancs (nouvelles alertes, non bloquantes) ; `verifier-td.py` contrôle les nouveaux attributs ; `charte/tester-moteur.py` joue le moteur dans un navigateur.

## Nouveautés du 25/11 (T140) : la mise en page au cas par cas

**Guide : [`MISE-EN-PAGE.md`](MISE-EN-PAGE.md)** (comment décider, cas par cas, et la liste de contrôle à passer en regardant les pages). Exemple de chaque moyen : [`mise-en-page.html`](mise-en-page.html). Trois TD refaits comme modèles : `charte/exemples-mise-en-page/`.

Une page qui n'emploie aucun des moyens nouveaux garde sa mise en page (mais voir « Ce qui change pour les TD existants » au 30/11 : l'échelle d'aide et le code à la ligne changent l'écran de toutes les pages). Les moyens, déclarés dans la page :

| Attribut ou classe | Effet |
|---|---|
| `div.td-cote-a-cote` > deux `div.td-col`, `data-proportions` (`1/2`, `1/3`, `2/3`, `2/5`, `3/5`, `1/4`, `3/4`) | deux blocs côte à côte (code \| questions, figure \| texte, exemple \| question), sur papier et à l'écran large (élargi, premier bloc collant) ; une colonne à moins de 1000 px |
| `div.td-colonnes`, `data-colonnes="2\|3"`, `data-sens="lignes"` | petites questions en colonnes (papier : colonne après colonne) |
| `div.td-grille-reponses`, `data-colonnes="2"` à `"6"`, `data-brouillon="1"` à `"5"`, `data-etiquette-papier="non"` | réponses courtes en cases, avec la place du calcul |
| `div.td-encadre`, `data-genre="retenir\|rappel\|methode\|attention\|exemple"`, `data-colonnes="2"` | encadrés (« À retenir » en tête de feuille) |
| `data-a-ton-tour` (question) | « À ton tour », après un exemple résolu |
| `section.td-exercice` > `h3.td-exercice-titre` | un niveau entre partie et question |
| `data-saut="avant\|apres"`, `data-ensemble`, `data-avec-suivant`, `data-coupable` | sauts voulus, blocs gardés ensemble (papier) |
| `pre.td-code[data-numeros="non"]`, `[data-compact]` | code sans numéros, interligne serré |
| `data-zone="cadre"` (libre) | un cadre vide pour dessiner, au lieu de lignes |
| `data-mise-en-page="2"` (`<main>`) | typographie papier revue : numéro court, consigne en graisse normale et retrait suspendu, filets fins |

Automatique : une question placée dans des colonnes (`td-colonnes`) ou une grille n'entre pas dans le tableau des questions courtes (dans un côte à côte, elle y entre depuis le 30/11, à la largeur de la colonne) ; **une `courte` dont la réponse dépasse une ligne pleine a deux lignes d'écriture ou plus** (suite du Gardien 33 : GHOST q7 et q8, les `INSERT` de SQL 1 et 2), et `data-lignes` vaut aussi pour une `courte`.

Outils :
- `verifier-td.py` refuse une mise en page mal écrite (côte à côte sans ses deux blocs, proportion, colonnes ou genre inconnus) et une ligne de code ou de console **trop longue pour sa colonne** sur papier ;
- `imprimer-td.py` signale les **défauts de page** lus dans le PDF (« Attention : mise en page ») : question dont la consigne et la place pour répondre sont sur deux pages, titre ou introduction orphelin en bas de page, page avec plus d'un tiers de blanc en bas (sauf avant un saut voulu), dernière page remplie à moins d'un tiers ; et une réponse à l'étroit dans une case de grille ;
- `tester-outils.py` : l'ordre de lecture (papier, 320 px, clavier), les témoins de ces contrôles, GHOST.

## Corrections justes (25/11, T140b)

Deux défauts de correction en ligne, trouvés par la Critique T150, corrigés dans le moteur (aucune page à retoucher) :

- **« Trouve l'erreur » d'indentation** (le message réel est une `IndentationError` ou une `TabError`) : le décalage de la ligne corrigée compte. Le code, avec la ligne de l'élève à sa place, doit avoir des blocs justes (comme les lit Python) ; et si `data-reponse` porte un décalage (`    nord()`), le même (une tabulation vaut 4 espaces). La ligne fautive recopiée telle quelle est refusée. À l'écran, l'étiquette devient « Écris cette ligne corrigée, avec ses espaces de début de ligne : » ; la feuille imprimée dit « Ligne corrigée : » (depuis le 21/12, T459 ; avant, « Écris cette ligne corrigée : »). Les autres « Trouve l'erreur » ne changent pas.
- **Cases liées** d'une question `trous` qui a sa sortie attendue (`pre.td-attendu`, en Python) : quand **toutes** les cases sont acceptées une par une mais qu'elles sont liées (deux cases sur une même ligne dont l'une a plusieurs réponses permises ; ou deux cases aux mêmes réponses permises remplies de la même façon), le code rempli est **exécuté** (Python, comme dans `verifier-td.py`) et doit donner la sortie attendue : `while n >= 0` (chaque case permise seule, le programme affiche 0 de trop) est refusé ; la même ligne écrite deux fois aussi. L'exécution ne sert qu'à **refuser** une combinaison fausse : elle n'accepte jamais une case refusée (une réponse juste qui n'est pas dans les réponses permises, comme `while n != 0`, s'ajoute dans la page). Sinon rien ne change (Python n'est pas chargé). Depuis le 01/12 (Gardien T181), la **réponse de référence** (la première réponse permise de chaque case, que `verifier-td.py` exécute) est acceptée sans charger Python ; toute autre combinaison liée reste exécutée. Sans connexion, la correction case par case reprend. `data-execution="non"` sur la question l'empêche ; `data-execution="oui"` l'impose dès que toutes les cases sont acceptées.

Reste au contenu des pages (Ateliers) : « Écris le programme » validé par une seule sortie fixe (`print(5050)` passe) ; il faut un second essai (`pre.td-attendu` avec d'autres `data-entrees`) ou des tests cachés (`script.td-tests`).

## Nouveautés du 24/11 (T123e)

Rien ne change **à l'écran** (comparé au pixel sur toutes les pages de TD, à 320, 768 et 1440 px, en clair et en obscur). Ce qui change : **l'impression** des questions courtes regroupées (T123d), où beaucoup de réponses n'avaient plus la place d'être écrites, et deux outils.

### Chaque réponse a la place d'être écrite à la main (le moteur la mesure)

| Mesure | Règle |
|---|---|
| **Place demandée** par une réponse | **2,5 mm par caractère** de la réponse modèle (écriture d'un·e élève, prévue large), **20 mm au moins**. Réponse modèle : pour une `courte`, la **première** réponse permise de `data-reponse` (depuis T261 ; avant : la variante acceptée la plus longue) ; pour une `libre`, sa jumelle d'écran (la question `data-support="ecran"` qui la précède : `data-reponse`, options justes ou correction), sinon sa propre correction. Une `libre` sans réponse modèle n'entre jamais dans un tableau. |
| Place d'une **étiquette** imprimée (10 pt) | 1,9 mm par caractère, plus 1 mm. |
| **Tableau** « N° \| Consigne \| Réponse » | Une question n'y entre que si sa réponse tient dans la case. La case fait 58 mm (64 mm avec une réponse rédigée) et **s'élargit jusqu'à 100 mm** pour la plus longue réponse du tableau ; une question qui ne tiendrait pas dans 100 mm reste hors tableau, et coupe le groupe. |
| **Étiquette** dans une case | sur la ligne d'écriture si elle en prend **un tiers au plus** et laisse la place de la réponse ; sinon **au-dessus**, avec une ligne d'écriture entière dessous. |
| **Deux colonnes** de questions | à partir de 4 questions à consigne de 48 caractères au plus, et seulement si **chaque réponse tient** dans une case de 30 mm (40 mm avec une réponse rédigée), élargie jusqu'à 44 mm, l'étiquette tenant sur une ligne. Sinon une colonne. |
| `libre` à `data-lignes="1"` **seule** | **jamais sur la rangée de sa consigne** : elle garde sa ligne pleine (186 mm), comme avant T123d. |
| `courte` **seule** | sur la rangée de sa consigne si sa réponse (et son étiquette) tiennent dans la ligne, de 64 mm, allongée jusqu'à 110 mm ; sinon sa ligne pleine. Hors rangée, sa ligne fait au moins la place de la réponse, et passe sous l'étiquette s'il le faut. |
| **Code dans une case** | il ne se coupe qu'à une espace, jamais au milieu d'une expression (`pokemons[1]["types"]` reste entier). |

Ce que le moteur ne peut pas régler : une réponse plus longue qu'une **ligne pleine** (74 caractères environ). `imprimer-td.py` la signale (« Attention : réponse à l'étroit … ligne pleine : data-lignes="2" ») : dans la page, `data-lignes="2"` sur la `libre`. Une alerte « à signaler au Designer » (dans un tableau ou sur une rangée) ne doit jamais apparaître : c'est un défaut du moteur.

`data-regrouper="non"` et `data-lignes="2"` gardent leur effet (T123d). Les PDF publiés ne changent pas tant qu'ils ne sont pas régénérés (passe des Ateliers) : régénérez-les avec `imprimer-td.py` et lisez ses « Attention ».

### Les outils

- `imprimer-td.py` signale, sans bloquer, chaque **réponse à l'étroit** (réponse modèle plus longue que sa place, à 2,5 mm par caractère) : dans un tableau, sur une rangée ou sur une ligne pleine.
- `verifier-td.py` : quand une correction partielle **posée sur le code de départ** échoue, le message est celui de la correction posée (celui que verrait l'élève, par exemple l'assertion des tests cachés) ; celui de la correction seule (souvent un `NameError`) vient en second, après « la correction seule ».
- `tester-outils.py` : deux essais de plus (la correction posée fausse ; les réponses à l'étroit, avec un témoin aux cases de 15 mm).
- `symboles-td.py` : la liste des symboles se reporte dans l'`unicode-range` de « TD Symboles » de `assets/signal-commun.css` (et non plus de `td-en-ligne.css`).

## Nouveautés du 22/11 (T123d)

Rien ne change **à l'écran** (comparé au pixel sur toutes les pages de TD, à 320, 768 et 1440 px, en clair et en obscur). Ce qui change : **l'impression** de toutes les pages (plus courte, sans rien écrire), un outil corrigé et deux options.

### Moins de papier (décision du 22/11 « Regrouper les questions courtes »)

Sans rien changer aux pages :

| Quoi | Sur papier |
|---|---|
| **Questions courtes qui se suivent** : `courte` sur une rangée, et `libre` à `data-lignes="1"` à consigne courte (150 caractères au plus, sans code ni tableau) | **automatique** à partir de 2 : un tableau « N° \| Consigne \| Réponse » (numéros de la suite papier, `data-etiquette` dans la case de réponse, le coffre à côté du numéro d'un bonus du tronc) ; **deux colonnes de questions** à partir de 4 si chaque consigne a 48 caractères au plus. Case de réponse : 58 mm (64 mm s'il y a une réponse rédigée), une ligne de 7 mm. **Depuis T123e** : seulement si la réponse tient dans la case (voir plus haut). Le tableau peut passer d'une page à l'autre entre deux rangées (l'en-tête est répété). Les questions `data-support="ecran"` placées entre elles ne coupent pas le groupe. |
| `libre` à `data-lignes="1"` et consigne courte, seule | ~~sur une rangée~~ : **retiré en T123e**, elle garde sa ligne pleine |
| Code de **plus de 15 lignes**, code à trous de **plus de 10 lignes** (plus d'un tiers de page avec la consigne) | il peut se couper **entre deux lignes**, 3 lignes au moins de chaque côté (avant : 40 lignes) |
| « Écris le programme » avec **une grille ou un schéma** (le robot), code de départ de 48 caractères au plus | la figure **à droite**, le cadre à remplir à sa gauche, la question entière |
| « Trouve l'erreur » au code étroit (`data-cote`) | « Ligne n° » et la ligne corrigée **sous le code, à gauche**, à côté du message d'erreur |
| Question à code étroit (`data-cote`, dont `data-cote-reponse="gauche"`) | reste **entière** : coupée, elle renvoyait tout le reste à la page suivante |
| Titre de partie suivi de son paragraphe ; bande de titre d'une feuille 2, 3… | restent avec ce qui les suit (jamais seuls en bas de page) |

Pourquoi automatique : la règle vaut pour tous les TD (cohérence), elle ne demande aucune retouche des 64 TD en ligne, et elle ne touche que le papier. Pour l'empêcher : **`data-regrouper="non"`** sur `<main>`, sur un bloc qui contient les questions, ou sur une question (elle reste seule et coupe le groupe) ; une question qui ne doit pas être dans un tableau (une consigne qui s'appuie sur la ligne de réponse) : `data-regrouper="non"`. `data-cote="non"` sur une question « Écris le programme » garde la figure au-dessus du cadre.

Défaut corrigé (T123c) : une question sur une rangée (`courte`) restait collée à la question suivante (le `break-after` de sa consigne passait à toute la rangée) et partait avec elle à la page suivante, en laissant du blanc.

**À faire par les Ateliers** : rien dans les pages. Dans la passe finale, **régénérez le PDF** (`imprimer-td.py`) et relisez-le : un tableau de questions courtes se lit-il bien ? une case de réponse suffit-elle ? Sinon, `data-regrouper="non"` ou `data-lignes="2"` (une question à deux lignes n'est jamais regroupée). Une feuille déjà au plus court peut, rarement, prendre une page de plus ou de moins : `imprimer-td.py` dit le nombre de pages.

`numeroter-feuilles.py` : inchangé. Faire commencer la numérotation papier après un tableau numéroté à la main n'est plus utile : le regroupement remplace ces tableaux (une question courte par numéro, `data-support` inutile).

### `verifier-td.py` : correction partielle posée comme le fait l'élève

Une correction qui ne donne que la fonction ou la méthode à écrire est posée sur le code de départ **à sa place** : une fonction du départ est remplacée là où elle est (avant les instructions qui l'appellent) ; une méthode (même nom qu'une méthode du départ, ou premier paramètre `self`) va **dans sa classe** ; une fonction nouvelle va avant la première instruction de premier niveau ; une correction écrite en retrait est d'abord ramenée à gauche. Dix cas des TD type bac (abr, arbres, POO, récursivité) et quatre cas écrits sont dans les essais (`charte/tester-outils.py`, `charte/essais/corrections-partielles.json`).

### `reattribuer-bandeaux.py` : limité à des pages ou à un dossier

```
python3 -I charte/reattribuer-bandeaux.py nsi-premiere/fichiers/bases-python                  # montre, pour ce dossier
python3 -I charte/reattribuer-bandeaux.py --appliquer nsi-terminale/fichiers/td-bac-poo/index.html
```

La répartition est toujours calculée sur tous les TD du dépôt (le bandeau d'une page est celui d'un passage complet) ; seules les pages choisies sont rendues, montrées et écrites.

### Une seule palette

`assets/td-en-ligne.css` charge la palette et les polices par `@import url("signal-commun.css");` (sa première règle) : elles ne sont plus que dans `assets/signal-commun.css`, commun au site et aux TD. Rendu identique (comparé au pixel, écran et papier). Une copie de `td-en-ligne.css` hors du dossier `assets/` doit emporter `signal-commun.css`.

## Nouveautés du 21/11 après-midi (T123c)

Comme pour T123b : une page sans les nouveaux attributs garde son rendu à l'écran. Ce qui change pour toutes les pages : **l'impression** (plus courte, voir « Moins de papier »), et les défauts corrigés (liste à la fin).

### Les numéros continuent d'une feuille à l'autre (décision du 21/11)

La feuille 2 d'un TD ne recommence plus à « Question 1 ». Sur `<main>` :

| Attribut | Effet |
|---|---|
| `data-premiere-question="13"` | la première question de la feuille porte le numéro 13 (à l'écran et sur papier) |
| `data-premiere-question-papier="11"` | seulement si le premier numéro **sur papier** est différent (des questions d'un seul support sur les feuilles d'avant) |

**Ne les écrivez pas à la main** : `charte/numeroter-feuilles.py` les calcule et les pose, dans la **passe finale** d'un lot (après le dernier ajout ou retrait de question). Les lignes numérotées à la main d'un tableau papier (`<div class="td-table" data-support="papier">`, `<th scope="row">12</th>`) comptent ; si elles ne se suivent pas, il le dit et n'écrit rien :

```
python3 -I charte/numeroter-feuilles.py nsi-premiere/fichiers/…/mission-fonctions     # un TD (son dossier)
python3 -I charte/numeroter-feuilles.py --tout                                       # tous les TD à plusieurs feuilles
python3 -I charte/numeroter-feuilles.py --tout --verifier                            # contrôle seul (sortie 1 si à refaire)
```

Les feuilles d'un TD sont reconnues dans **les deux rangements** : un dossier (`index.html`, `feuille-2.html`, `feuille-3.html`…) ou des pages de même nom (`td-for.html`, `td-for-2.html`, `td-for-3.html`…) ; un dossier peut contenir plusieurs TD. L'ordre : `data-feuille` s'il est écrit, sinon le nom (`index.html` et `td-for.html` sont la feuille 1). Un TD mal rangé (deux feuilles au même rang) est signalé sans arrêter les autres. Le script ne touche qu'à ces deux attributs.

**Une suite de numéros par support.** Une question `data-support="ecran"` ne compte qu'à l'écran, une `data-support="papier"` que sur papier : sur papier, les numéros ne sautent plus. Une paire écran/papier garde un seul numéro. Exemple : 5 questions à l'écran (`data-support="ecran"`, numéros 5 à 9) pour un seul tableau sur papier (`data-support="papier"`, numéro 5) : la question suivante est la 10 à l'écran et la 6 sur papier (le moteur écrit les deux numéros, un seul se voit).

### Moins de papier (décision « Resserrer »)

Sans rien changer aux pages :
- **Réponses courtes** (`courte` avec une seule consigne, sans code, tableau ni figure, 150 caractères au plus) : sur papier, la consigne et la ligne à remplir tiennent **sur une seule ligne** ; à la suite, elles se resserrent. L'étiquette par défaut « Ta réponse : » n'est pas imprimée (depuis le 21/12, nulle part sur papier) ; une `data-etiquette` l'est.
- **Lignes d'écriture** : 7 mm, le minimum lisible à la main (inchangé).
- **Le pied de la page** : les noms, la licence et l'IA sont déjà au pied de chaque page A4 ; sur papier, il ne reste du pied de la feuille qu'**une ligne en fin de feuille**, « Code source sur GitHub : github.com/babash/Babash-NSI-SNT/tree/main/… » (l'adresse lisible), un lien cliquable dans le PDF depuis le 15/12 (T368), avec son trait et le margouillat s'il s'y cache. Elle reste avec la fin de la dernière question : **aucune page ne porte que cette ligne** (`imprimer-td.py` le refuse). Si le pied nomme d'autres personnes que `data-auteurs`, il reste imprimé en entier, l'adresse après « Code source sur GitHub ».
- **Pied long** (`data-auteurs` de plus de 36 caractères ; 46 jusqu'au 21/12) : police du texte et séparateurs simples, **sur une ligne** (jusqu'à 72 caractères de noms environ), à 10 mm au moins des bords de la feuille.
- **Code de plus de 40 lignes** : il peut passer à la page suivante, coupé entre deux lignes, au lieu d'être poussé entier.
- **Grandes questions** (un code, un tableau ou une figure, et des lignes à remplir) : elles peuvent passer d'une page à l'autre **entre leurs blocs**, qui restent entiers (moins de blanc en bas de page).
- **PDF réuni** (plusieurs feuilles) : les objectifs ne sont imprimés qu'une fois, sur la première feuille.
- **`data-nouvelle-page`** sur `<main>` d'une feuille 2, 3… : dans le PDF réuni, elle commence une nouvelle page, avec « Nom et prénom » et « Classe » (un mini-contrôle que les élèves s'échangent) ; depuis le 15/12 (T368), avec aussi son encadré d'objectifs et « Je sais… », comme imprimée seule.
- **`data-cote`** marche aussi sur une question `libre` (le code à gauche, les lignes à droite ; automatique pour un code de 34 caractères au plus) et, avec `data-cote="oui"` seulement, sur `erreur`.
- **`data-cote-reponse="gauche"`** (avec `data-cote`) : la ligne à remplir passe **sous le code, à gauche**, et la grille ou le schéma reste à droite (question robot : « Case d'arrivée »).
- **`data-lignes="0"`** sur une question `libre` : **aucune ligne** sur papier (réponse dans un tableau, « entoure sur le code »). Sans `data-lignes` : 3 lignes.
- **Une mention imprimée dans une phrase** : `<span class="td-papier-seul">(sur ta feuille)</span>` reste dans la ligne (aussi `b`, `i`, `em`, `strong`, `code`, `a`, `small`) ; un bloc (`p`, `div`) reste un bloc.

### Le code de départ est imprimé

Le squelette d'une question `code` (`pre.td-depart`) est imprimé en haut du cadre à remplir, en code de 10 pt avec ses numéros de ligne ; dessous, les lignes d'écriture de 7 mm. Avec un squelette, `data-lignes` donne la **hauteur de tout le cadre** (en lignes de 7 mm, squelette compris ; une ligne de code vaut 2/3 de ligne d'écriture), avec 2 lignes d'écriture au moins ; sans `data-lignes` : le squelette et 3 lignes d'écriture. Il n'est pas imprimé s'il est déjà affiché dans la question (même `pre.td-code`). Un long squelette coûte de la place : `imprimer-td.py` dit si la feuille dépasse ses pages. **Un squelette de plus de 20 lignes n'est pas imprimé** (il coûterait une page) : une ligne le dit à sa place (« Code de départ : N lignes, dans la page en ligne. Écrire ici les lignes à ajouter. »). `data-depart-papier="oui"` sur la question l'imprime quand même ; `data-depart-papier="non"` ne l'imprime jamais. **Une ligne du squelette de plus de 80 caractères passe à la ligne** sur papier (après une virgule ou à une espace, jamais dans une chaîne) : la suite est décalée de 4 espaces et porte « → » à la place du numéro de ligne. La page ne change pas.

### Tableau à remplir

```html
<div class="td-table"><table data-case-largeur="25" data-case-hauteur="2">
  <thead><tr><th>Mot</th><th data-case-largeur="40">En binaire</th></tr></thead>
  <tbody><tr><td>A</td><td></td></tr></tbody>
</table></div>
```

| Attribut | Où | Effet |
|---|---|---|
| `data-case-largeur="25"` | `<table>` | chaque cellule **vide** fait 25 mm de large (écran et papier) |
| `data-case-hauteur="2"` | `<table>` | chaque cellule vide a la hauteur de 2 lignes d'écriture (7 mm chacune sur papier) |
| `data-case-largeur="40"` | `<th>` | la largeur de cette colonne (mm) |
| `data-pleine-largeur` | `<table>` | le tableau prend toute la largeur (les colonnes sans largeur se partagent le reste) |

Dans un tableau qui porte l'un de ces attributs, le texte passe à la ligne (les autres tableaux restent sur une ligne par cellule). Aucun `style` dans la page, ni `width`, ni `<col width>`, ni espaces cadratins : retirez-les au passage, le moteur pose les mesures. Trait noir plein (contrôlé par `imprimer-td.py`).

### Le margouillat ne touche jamais le texte du bandeau

`reattribuer-bandeaux.py` rend chaque page (Chromium) à 681, 768, 1024, 1440, 1920 px et en A4 : si le margouillat touche le niveau, le titre ou l'accroche, il prend une autre place du même bandeau. `nouveau-td.py` fait de même à la création. `imprimer-td.py` le signale (« Attention »). **Ne lancez pas `reattribuer-bandeaux.py --appliquer` sur vos pages** : une branche à part le fera après les lots.

### Défauts corrigés

- `input("Ton âge ? ")` : l'invite n'entre plus dans la sortie comparée (moteur et `verifier-td.py`) ; à l'écran, la console montre l'invite et la saisie, comme un terminal. `pre.td-attendu` ne contient que ce qu'affiche `print`.
- Les `print` des tests cachés (`script.td-tests`) sont affichés, mais n'entrent plus dans la sortie comparée.
- `verifier-td.py` lit `data-langage` sur le `<pre>` du code, puis sur la question et la page.
- `imprimer-td.py` : plus de faux « texte caché imprimé » quand la consigne cite la sortie attendue ; le motif de « PDF vierge : NON » est toujours écrit (feuille trop longue comprise).
- Une feuille sans question corrigée en ligne n'affiche plus « Feuille validée » d'office.
- Code à trous : des commentaires alignés en fin de ligne restent alignés malgré les cases.
- « Je sais » sur papier : un espace entre les deux colonnes.
- Une figure à plusieurs SVG les met côte à côte.
- À l'écran (769 px et plus), un code qui dépassait de quelques pixels (8 % au plus de sa largeur) est un peu réduit au lieu de défiler (depuis T268 : toute la largeur du cadre, puis jusqu'à 10 pt ; voir « Le code à l'écran »).
- Cases à trous : `t[[[i]]]` (après un nom, une parenthèse ou un crochet) est « `t[` + case `i` + `]` » ; `= [[[1, 2]]]` reste une case qui contient la liste `[1, 2]` (moteur et `verifier-td.py`).
- `verifier-td.py` exécute aussi les **tests cachés** (`script.td-tests`) après chaque correction d'une question « code » ; une correction qui ne donne que la partie à compléter est posée sur le code de départ (sans les blocs qu'elle réécrit), comme le fait l'élève.
- `imprimer-td.py` voit une correction, un coup de pouce ou un retour imprimé : il les lit dans la source de la page, ligne par ligne, et contrôle qu'aucun n'est rendu sur papier. Une question « ordre » `data-support="ecran"` n'est plus cherchée dans le PDF.
- Un mot insécable trop long du titre passe à la ligne ; `nouveau-td.py` prévient (mot de plus de 18 caractères, accroche dans un contrôle).

## Nouveautés du 21/11 (T123b)

Tout ajout passe par un **attribut nouveau** : une page écrite avant le 21/11, sans ces attributs, garde son comportement à l'écran (les options restent dans l'ordre écrit, le code reste en bonus…). Seules changent pour toutes les pages : **l'impression, plus serrée** (voir plus bas), la largeur des cases à trous, et les corrections de défauts (case `[[t[0]]]`, coloration, « n'affiche rien »).

### Décisions de l'enseignant (21/11)

**1. Deux supports pour une question ouverte.** En ligne, un choix auto-corrigé ; sur papier, la question ouverte avec des lignes. Les deux variantes **se suivent** et portent le même numéro (depuis T123c : une suite de numéros par support, voir plus haut).

```html
<section class="td-q" data-type="qcu" id="q4" data-support="ecran"> … </section>
<section class="td-q" data-type="libre" id="q4-papier" data-support="papier" data-lignes="4">
  <p class="td-consigne">Expliquer pourquoi la boucle ne s'arrête pas.</p>
</section>
```

| Attribut | Effet |
|---|---|
| `data-support="papier"` | n'apparaît qu'à l'impression (et dans le PDF) ; ne compte ni dans l'avancement ni dans « Feuille validée » |
| `data-support="ecran"` | n'apparaît qu'à l'écran |
| `data-type="libre"` + `data-lignes="4"` | réponse rédigée : 4 lignes noires à remplir sur papier ; à l'écran (si elle n'est pas `papier`), une zone de brouillon non corrigée, avec « Voir la correction » ; jamais comptée |

Les attributs `data-support` valent aussi pour tout autre élément (un paragraphe, une figure).

**2. « Écris le programme » est obligatoire** pour valider la feuille : `nouveau-td.py` écrit `data-code="obligatoire"` sur `<main>`. Une question `code` marquée `data-bonus` reste un bonus. (Une page sans `data-code` garde l'ancien défaut : code en bonus, sauf `data-obligatoire`.)

```html
<main class="td" data-td="nsi1-boucles-td1" data-td-version="1" data-ordre="melange" data-code="obligatoire">
```

**3. Tous les noms sur chaque page imprimée** (forme fixée le 21/11, T123c : les noms **séparés par « ; »** ; « et » reste accepté, mais ne l'écrivez plus) : `data-auteurs` sur `<main>` (rempli par `nouveau-td.py --auteurs`). Le pied de chaque page A4 devient « Noms · CC BY-SA 4.0 · conçu avec l'aide de l'IA · page / pages » (sans l'attribut : « Babash - NSI Tani Malandi »). Mettez les mêmes noms dans le pied de la page (`footer.td-pied`) : `nouveau-td.py` le fait.

```html
<main class="td" … data-auteurs="Babash - NSI Tani Malandi ; Etienne Clave ; Marion Dufour">
```

### Nouveaux attributs, un exemple chacun

| Attribut | Où | Exemple et effet |
|---|---|---|
| `data-ordre="melange"` | `<main>` ou question `qcu`/`cases` | options mélangées, toujours de la même façon pour cette question (défaut de `nouveau-td.py`) |
| `data-ordre="fixe"` | question | `<section class="td-q" data-type="qcu" data-ordre="fixe">` : l'ordre écrit est gardé (options « 1, 2, 3, 4 ») |
| `data-lignes` | question `sortie`, `code`, `libre` | `data-lignes="6"` : 6 lignes de 7 mm sur papier (cadre de l'éditeur compris ; sans lui : 30 mm pour le code, autant de lignes que de lignes attendues pour une sortie) |
| `data-largeur` | question `trous` ou `<main>` | `data-largeur="12"` : toutes les cases font 12 caractères. Sans lui, toutes les cases d'une question ont **la même largeur** (la plus longue réponse, arrondie à 6, 10, 16, 24, 32 ou 48) : la largeur ne trahit plus la réponse |
| `data-espaces="exact"` | question `sortie` ou `code` | `data-espaces="exact"` : les espaces de début de ligne comptent (motifs centrés, pyramides) |
| `data-entrees` | question `code`, ou chaque `pre.td-attendu` | `<pre class="td-attendu" data-entrees="4">8</pre>` : chaque `input()` lit une ligne ; plusieurs `pre.td-attendu` = plusieurs essais (tous doivent passer). Plusieurs saisies : une par ligne (`data-entrees="12&#10;5"`) |
| `data-graine` | question `code`, ou `pre.td-attendu` | `data-graine="7"` : `random` donne toujours les mêmes tirages (même résultat dans le moteur et dans `verifier-td.py`) |
| `script.td-preambule` | dans la question, ou dans `<main>` pour toute la page | `<script type="text/x-python" class="td-preambule">def est(): …</script>` : du Python exécuté avant le programme de l'élève (le robot, des données, une classe) ; les numéros de ligne des erreurs restent ceux de l'élève |
| `data-langage` | `<pre>`, question ou `<main>` | `data-langage="sql"` : coloration SQL, et `verifier-td.py` exécute la requête avec SQLite sur les tables de la page ; `data-langage="texte"` : aucune coloration, rien à exécuter (lignes d'un résultat dans une question `ordre`) |
| `script.td-tables` | question ou `<main>` | `<script type="text/x-sql" class="td-tables">CREATE TABLE … ; INSERT …</script>` : les tables pour vérifier le SQL |
| `data-cote` | question | sur papier, un code étroit (34 caractères au plus) se met à gauche et la réponse (lignes, choix, grille) à droite ; `data-cote="non"` l'empêche, `data-cote="oui"` le force |
| `data-pages-max` | `<main>` | `data-pages-max="5"` : 5 pages admises par `imprimer-td.py` (exercice de bac de 6 points) ; 4 par défaut |
| `data-feuille` | `<main>` | `data-feuille="2"` : deuxième feuille d'un TD ; sur papier, une bande de titre fine au lieu du bandeau (`nouveau-td.py --feuille 2`) |
| `class="td-plus-loin"` | un bloc | un encadré d'écran seulement (comme le mémo) ; `data-support="papier"` pour l'imprimer. **Depuis le 1/12, la partie « Pour aller plus loin » d'une feuille (des questions bonus, imprimées) s'écrit `section.td-aller-plus-loin`** (voir les nouveautés du 30/11) |

### Tableaux, schémas, symboles

```html
<div class="td-table"><table>
  <caption>Table eleve</caption>
  <thead><tr><th>id</th><th>prenom</th></tr></thead>
  <tbody><tr><td class="td-nb">1</td><td>Anli</td></tr></tbody>
</table></div>

<figure class="td-schema">
  <svg viewBox="0 0 200 60" role="img" aria-label="Deux nœuds reliés"> … tracé en currentColor … </svg>
  <figcaption>Le graphe.</figcaption>
</figure>
```

- Tableau : trait noir, en-tête grisé, 10 pt sur papier, défilement dans son cadre sur téléphone (jamais la page) ; `td-nb` aligne un nombre à droite.
- Schéma SVG : `max-width: 100%`, hauteur proportionnelle ; tracez en `currentColor`, il suit l'encre (claire en obscur, noire sur papier). Un dessin aux couleurs fixes : `<figure class="td-schema" data-couleurs="fixes">` (fond blanc en obscur). Le texte d'un SVG est mesuré **à sa taille imprimée réelle** (échelle comprise) : 10 pt au moins.
- `<sup>` et `<sub>` : 10 pt au moins sur papier. Un `<code>` long sans espace passe à la ligne (plus de défilement à 320 px).
- Police « TD Symboles » : ← ↑ → ↓ ↔ ⇒ ⇔ ∧ ∨ ¬ × ≠ ≤ ≥ ≈ ≡ Δ Σ π λ √ ∞ ∑ ∈ ∉ ∅ ∩ ∪ ■ □ ▲ ▼ ◆ ★ ☆ ✓ ✗ (refaite par `python3 -I charte/symboles-td.py`).

### Le bandeau et sa puce

- `--genre TD|DM|TP|Activité|Séance` : la puce du bandeau (et le titre de l'onglet ; `--controle` l'emporte sur les deux).
- **Le bandeau est tiré de l'identifiant** (SHA-256 modulo 4) : même identifiant, même bandeau, sur toutes les branches, sans regarder le dépôt. Des lots convertis en parallèle ne prennent donc plus tous les mêmes bandeaux.
- `python3 -I charte/reattribuer-bandeaux.py` montre la répartition exacte de tous les TD du dépôt (1, 2, 3, 4, 1…, les feuilles d'un même dossier sur des bandeaux différents) ; `--appliquer` l'écrit (data-bandeau et place du margouillat). À lancer une fois, après les fusions.
- Un titre, une accroche ou un chapitre trop longs ne sont plus coupés : le titre rapetisse, puis passe sur deux lignes, et le bandeau grandit. `nouveau-td.py` prévient, `imprimer-td.py` le signale.

### L'impression, resserrée (toutes les pages)

Objectif : le PDF d'un TD converti ne dépasse pas l'original de plus d'une page, sans descendre sous 10 pt.
- Marges et espacements réduits ; texte à 10 pt, code à 10 pt plus serré ; le numéro de la question sur la ligne de la consigne.
- Une question courte reste entière ; une longue (message d'erreur, schéma, tableau, éditeur) peut passer à la page suivante, mais un code, une console, un tableau, un schéma ou une liste de choix restent entiers, et le titre reste avec sa consigne.
- Code étroit : la réponse à côté (voir `data-cote`). Options courtes : 3 ou 4 colonnes.
- Lignes de réponse : autant que de lignes attendues (`data-lignes` pour régler). L'étiquette « Ce que le programme affiche… » n'est pas imprimée (la consigne le dit).
- Le mémo et l'encadré `.td-plus-loin` : à l'écran seulement (`data-support="papier"` pour les imprimer). La partie bonus `section.td-aller-plus-loin` (1/12) est imprimée.
- Un message d'erreur ou une console trop longs passent à la ligne au lieu d'être refusés.
- **TD à plusieurs feuilles : un seul PDF continu.** Donnez toutes les adresses à `imprimer-td.py`, dans l'ordre :
  ```
  python3 -I charte/imprimer-td.py http://localhost:8000/…/td-for.html http://localhost:8000/…/td-for-2.html http://localhost:8000/…/td-for-3.html …/td-for.pdf
  ```
  Chaque feuille est contrôlée seule (et doit tenir en 4 pages, ou `data-pages-max`), puis le PDF est fait d'un seul tenant : pas de saut de page entre les feuilles, une bande de titre fine pour la deuxième et les suivantes, « Nom et prénom » et le pied une seule fois.

### Vérifier : `verifier-td.py`

- Préambule, `data-entrees`, `data-graine`, plusieurs essais, `data-espaces` : comme dans le moteur.
- SQL (`data-langage="sql"`) : exécuté avec SQLite sur `script.td-tables` ; sans tables, la question est notée « SQL non vérifié » (sans erreur). `data-langage="texte"` : rien à exécuter.
- « Trouve l'erreur » d'indentation : si la ligne corrigée garde le décalage fautif, le bon décalage est cherché (0, 4, 8… espaces).
- Les cases `[[…]]` sont découpées comme dans le moteur (`[[t[0]]]` reste entier).

### Essayer sans connexion : Python local

Le moteur charge Python 3.13 (Pyodide 0.29.3) depuis jsDelivr au premier clic. Pour les essais hors ligne, servez une copie locale de Pyodide et déclarez-la **avant** le moteur, ou sur `<main>` :

```html
<script>window.TD_PYODIDE = 'http://localhost:8000/pyodide/pyodide.js';</script>
<!-- ou --> <main class="td" data-pyodide="http://localhost:8000/pyodide/pyodide.js" …>
```

Avec Playwright : `context.add_init_script("window.TD_PYODIDE='http://localhost:8000/pyodide/pyodide.js'")`. Ne laissez jamais cette ligne dans une page publiée.

## 1. Créer le squelette

À la racine du dépôt :

```
python3 -I charte/nouveau-td.py nsi1/fichiers/boucles-td1 \
  --id nsi1-boucles-td1 --titre "Les boucles \`for\` et \`while\`" \
  --niveau "1re NSI" --chapitre "Programmer en Python" \
  --quiz "https://babash.github.io/quizz-nsi/revision.html?cours=conditions-boucles" \
  --accroche "Répéter des instructions"
```

| Option | Ce qu'elle fait |
|---|---|
| `--id` | identifiant **unique et stable** (minuscules, chiffres, tirets). Il sert au stockage sur l'appareil, au futur compte commun et à la cachette du margouillat. Ne le changez plus ensuite. |
| `--titre` | le titre, sans « TD : » (le script l'ajoute dans l'onglet, `<title>`) ; un mot entre accents graves devient du code (`` `while` ``). Court : il tient sur une ligne du bandeau (26 caractères environ, en capitales). |
| `--niveau`, `--chapitre` | la ligne au-dessus du titre. Ensemble, **40 caractères au plus** (au-delà, elle passe à la ligne et le bandeau grandit, sur papier aussi). |
| `--bandeau` | facultatif : force le paysage. Sans lui, le bandeau est **tiré de l'identifiant** (le même sur toutes les branches ; voir § 2). |
| `--quiz` | l'adresse du cours-quizz du chapitre : le QR code est calculé **hors ligne** (avec `assets/qrcode-generator.js`). **Sans `--quiz`, pas de QR code** : c'est le cas d'un chapitre sans cours-quizz. |
| `--accroche` | une ligne sous le titre, facultative (25 caractères environ). |

| `--controle` | variante de contrôle : bandeau de 20 mm, puce « Contrôle », onglet « CC&#xa0;: … ». |
| `--genre` | la puce du bandeau : `TD` (défaut), `DM`, `TP`, `Activité`, `Séance`. |
| `--auteurs` | tous les noms, séparés par « ; » (pied de page et pied de chaque page imprimée). |
| `--feuille`, `--pages-max` | numéro de la feuille (2, 3… : bande de titre fine sur papier) ; pages A4 admises (4 par défaut). |
| `--remplacer`, `--cachette` | écraser une page existante ; forcer la cachette du margouillat (`b1` à `b4`, `memo`, `pied`). |

**Textes trop longs.** Au-delà de ces longueurs, rien n'est coupé ni recouvert : le titre est imprimé plus petit (au-delà de 26 caractères), puis passe sur deux lignes (au-delà de 31), la ligne du niveau et du chapitre passe à la ligne, et **le bandeau grandit** (sur papier aussi). `nouveau-td.py` prévient (« Attention : … ») et `imprimer-td.py` signale un bandeau de plus de 28 mm (20 mm pour un contrôle) ; il refuse un texte coupé, sorti du bandeau (un mot insécable trop long compris : son étendue réelle est mesurée) ou qui recouvre le QR code, « Nom et prénom » ou les objectifs. Raccourcissez plutôt.

Le script écrit `index.html` dans le dossier, avec les bons chemins vers `assets/`, le lien « Code source sur GitHub » et le pied de page complet.

## 2. Le bandeau : il tourne

**Aucune correspondance entre bandeau et chapitre** : les quatre bandeaux tournent. Sans `--bandeau`, `nouveau-td.py` tire le bandeau **de l'identifiant** (le même sur toutes les branches, sans regarder le dépôt) ; une page qui existe déjà garde le sien. Après les fusions, `charte/reattribuer-bandeaux.py --appliquer` rééquilibre exactement tous les TD. `--bandeau N` le force, si besoin.

| N° | Paysage (aucun nom de lieu : les élèves devinent) | Fichiers |
|---|---|---|
| 1 | le cône vu de la baie, et son téléphérique de pirogues | `assets/td/bandeau-1.svg` |
| 2 | l'îlot de sable blanc, et le feu rouge dans le lagon | `assets/td/bandeau-2.svg` |
| 3 | la ville, le mont et la barge-drone | `assets/td/bandeau-3.svg` |
| 4 | le baobab de plage, ses paraboles et ses lampions | `assets/td/bandeau-4.svg` |

Chaque bandeau a sa variante de 20 mm pour les contrôles (`bandeau-N-controle.svg`) et ses versions `-obscur` pour l'écran obscur. Ils se refont avec `python3 -I charte/bandeaux-td.py`.

**Le margouillat** (vert, petite turbine au bout de la queue) se cache tout seul : dans le bandeau, sur le cadre du mémo ou sur le trait du pied de page, à une place tirée de l'identifiant ; le script évite une cachette déjà prise par un autre TD du même bandeau. Il n'entre jamais dans un exercice. Ne le supprimez pas.

## 3. Écrire le TD, pas à pas

Le plan d'une feuille est toujours le même (`.claude/consignes/td.md`, « Le plan d'une feuille ») : « À retenir », « Automatismes » (4 à 6 questions rapides), un exemple résolu avant chaque demande nouvelle, des exercices du guidé à l'autonome, « Je sais… » ; c'est le **tronc**, fini par tous : le temps calculé au barème, multiplié par 1,5, ne dépasse pas la durée annoncée (tous les TD : « 30 minutes » annoncées, 20 au plus au barème, le surplus en bonus ; enseignant, 14 et 15/12 ; exception : Golden Sac, feuille 1, une séance de 40 minutes) ; puis, au besoin, « Pour aller plus loin » (`section.td-aller-plus-loin`), qui remplit la page sans allonger le tronc. Une feuille fait **2 ou 4 pages A4 pleines, jamais 3**, et chaque page est **dense partout** (C20, 02/12) : pas seulement jusqu'en bas, mais sans trou à côté d'un dessin, d'un tableau ou d'un code, sans colonne à moitié vide ni vide entre deux blocs (« Remplir la page », Nouveautés du 02/12 ; guide : `MISE-EN-PAGE.md`).

1. **L'objectif** : une phrase, un verbe d'action (« lire et écrire une boucle… »).
2. **Les critères de réussite** : 3 à 5 « Je sais… », vérifiables par l'élève, sur le tronc seulement.
3. **La durée** et le nombre de questions (`30 minutes · 11 questions, et 3 pour aller plus loin`).
4. **Les parties** : `<h2 class="td-partie">1. …</h2>`, du plus simple au plus dur ; « À retenir » (`div.td-encadre[data-genre="retenir"]`, imprimé) en tête, les automatismes (`div.td-automatismes`, avec leur figure) ensuite. Le moteur numérote les questions ; les numéros continuent d'une feuille à l'autre d'un même TD (`numeroter-feuilles.py`).
5. **Les questions** : remplacez les exemples du squelette. Chaque question est une `<section class="td-q" data-type="…" id="qN">`, avec :
   - `<p class="td-consigne">` : la consigne, courte, en langage inclusif ; à l'écran elle tutoie, sur papier elle est impersonnelle, à l'infinitif (`<span data-verbe-papier="Donner">Donne</span>` pour le verbe, `data-consigne-papier="…"` pour toute la phrase) ;
   - `<pre class="td-code">` : le code affiché (écrire `&lt;` et `&gt;`) ;
   - `<p class="td-aide">` : **les coups de pouce**, des questions d'enseignant·e, du plus léger au plus précis (1 à 3), offerts seulement après un essai faux, au clic, un par un (échelle d'aide, § 5 des nouveautés du 30/11) ; jamais la réponse ;
   - `<div class="td-correction">` : **la correction**, qui explique (proposée après deux essais faux, ou quand les coups de pouce sont lus) ;
   - `<p class="td-retour" data-si="72">` : un retour ciblé sur une erreur typique (montré au premier clic sur « Un coup de pouce ») ; jamais la valeur attendue ni la fin du raisonnement.
6. **Le mémo** (`section.td-memo`) : facultatif, à l'écran seulement ; le rappel de cours imprimé est « À retenir », en tête.

Les types de questions du moteur (`data-type`) :

| Type | Ce qu'on écrit | Correction |
|---|---|---|
| `sortie` | `pre.td-code` + `<pre class="td-attendu">` (la sortie exacte) | ligne par ligne, casse et espaces tolérés |
| `courte` | `data-reponse="60\|soixante"` ; `data-comparer="code"` pour du code ; `data-verifier="sortie"` si la réponse est ce qu'affiche le programme | casse, accents, espaces, guillemets, `5` = `5.0` = `5,0` |
| `qcu` | `<ul class="td-options">` : un `<li data-juste>`, les autres avec `data-retour="pourquoi c'est faux"` | une seule bonne réponse |
| `cases` | la même liste, plusieurs `data-juste` | toutes les bonnes, aucune fausse |
| `trous` | dans le code : `range([[1]], [[11]])` ; plusieurs réponses : `[[i\|k]]` | seules les cases fausses sont marquées |
| `ordre` | `<ol class="td-lignes">` **dans l'ordre juste** (4 espaces par niveau) | le moteur mélange, toujours de la même façon |
| `erreur` | `pre.td-code` + `pre.td-erreur` + `data-fichier="taxi.py" data-ligne="3" data-reponse="ligne corrigée"` | la bonne ligne, puis la ligne corrigée |
| `code` | `<pre class="td-depart">` + `pre.td-attendu` (un ou plusieurs, avec `data-entrees`) et/ou `<script type="text/x-python" class="td-tests">` + `<pre class="td-code" data-verifier="correction">` | exécuté par Python 3.13, chargé au clic ; **obligatoire** avec `data-code="obligatoire"` sur `<main>` (défaut des nouvelles pages), `data-bonus` pour un bonus |
| `libre` | `data-lignes="4"` (souvent avec `data-support="papier"`) | jamais corrigée ni comptée : des lignes sur papier, un brouillon et la correction à l'écran |

« Trouve l'erreur » : **toujours le vrai message de Python 3.13**, en entier (« Did you mean » compris). Pour l'obtenir : écrire le programme dans un fichier du nom de `data-fichier`, puis `python3 -I charte/verifier-td.py --erreur taxi.py`, et copier la sortie telle quelle dans `pre.td-erreur`. Le moteur la colore et l'étiquette « erreur ».

Le contenu : exemples variés de la vie réelle des élèves (la barge, le bouchon, le marché, les marées… et d'ailleurs), prénoms variés sans nom de famille, aucune marque, aucune arme ; aucune question de genre ; on ne promeut aucune religion, sans en faire un problème ; **ni personnage ni récit** sur une feuille. Jamais de note ni de score : le moteur affiche une jauge d'avancement, puis « Feuille validée ».

## 4. Vérifier et faire le PDF

```
python3 -I charte/verifier-td.py nsi1/fichiers/boucles-td1/index.html
python3 -m http.server 8000            # à la racine du dépôt, dans un autre terminal
python3 -I charte/imprimer-td.py http://localhost:8000/nsi1/fichiers/boucles-td1/index.html nsi1/fichiers/boucles-td1/td.pdf
```

`verifier-td.py` exécute chaque programme et compare (sorties, messages d'erreur mot pour mot, corrections). `imprimer-td.py` imprime **la feuille vierge** (il remplit tout, déclenche l'impression et vérifie qu'aucune réponse, aucun coup de pouce ni aucune correction n'est dans le PDF), puis contrôle la mise en page : 4 pages au plus, aucun texte sous 10 pt, aucune ligne de code coupée, rien hors de la page, aucune requête hors du site, seules les polices du site dans le PDF, et chaque élément à remplir tracé d'un trait plein d'au moins 0,5 pt et 7:1.

Sur papier, l'en-tête demande **« Nom et prénom » et « Classe »** (la feuille se rend à l'enseignant·e). La page en ligne ne demande rien.

## 5. Liste de contrôle avant de livrer

- [ ] `verifier-td.py` : « tout est juste ».
- [ ] TD à plusieurs feuilles : `python3 -I charte/numeroter-feuilles.py <dossier>` (passe finale), puis `--verifier` : « Numéros à jour ».
- [ ] `imprimer-td.py` : « PDF vierge : oui » ; **2 ou 4 pages A4 pleines par feuille, jamais 3** (`data-pages-cible="2"` ou `"4"` sur `<main>` ; `data-pages-max` reste la limite qui bloque, 4 par défaut, plus pour un exercice de bac) ; un TD à plusieurs feuilles : toutes les adresses, un seul PDF.
- [ ] **Pleines pages (C14)** : la ligne « blancs : » de `imprimer-td.py` (ou `charte/mesurer-blancs.py`) : pas plus de 15 mm de blanc en bas d'une page ; on remplit par la composition (côte à côte, colonnes) et par « Pour aller plus loin », jamais en gonflant marges, interlignes ou zones de réponse.
- [ ] **Une page dense partout (C20, 02/12)** : aucun « trou » signalé (à côté d'un dessin, d'un tableau ou d'un code, sous une colonne plus courte, entre deux blocs) et une densité de 80 % au moins sur chaque page ; **et on regarde chaque page** (`mesurer-blancs.py feuille.pdf --image dossier/` montre les trous surlignés) : ni blanc à côté d'une figure, ni colonne à moitié vide, ni cadre à dessiner plus grand que le dessin attendu (l'outil, lui, compte un cadre vide comme occupé). Moyens : « Remplir la page » (Nouveautés du 02/12).
- [ ] Le corrigé : `imprimer-td.py --corrige … feuille-corrige.pdf` : pages pleines, sauf la dernière, qui peut rester en partie vide (enseignant, 1/12).
- [ ] **10 pt au moins** partout sur papier (contrôlé par le script).
- [ ] **Code : 80 caractères au plus par ligne** dans une question (mesuré : 80 colonnes de JetBrains Mono à 10 pt sur A4) ; **35 au plus** dans une option de `qcu` ou `cases` (les options s'impriment sur deux colonnes). Visez 70 pour garder de la marge ; une ligne trop longue est signalée (« ligne de code coupée »).
- [ ] Pas de débordement : la page à **320 px** sans défilement horizontal, en clair et en obscur ; puis 768 et 1440 px.
- [ ] Contraste : ne changez aucune couleur dans la page ; tout est dans `assets/td-en-ligne.css` (7:1 pour le texte et le code, vérifié).
- [ ] Rien d'essentiel par la couleur seule (une consigne ne dit jamais « la ligne rouge »).
- [ ] Le **margouillat** est présent (`data-cachette`) ; le **QR code** pointe vers le bon cours-quizz (ou il n'y en a pas), avec « Cours-quizz » dessous (deux z ; une page faite avant le 14/12 écrit encore « Cours-quiz » : voir Nouveautés du 21/12).
- [ ] **Sur papier, tout ce que l'élève remplit se voit nettement**, même en noir et blanc sur une imprimante fatiguée : lignes de réponse, cases du code, cases à cocher et ronds, cadre de l'éditeur, « Nom et prénom » et « Classe » ont un trait **plein, noir, de 0,5 pt au moins** (contrôlé par `imprimer-td.py`). Le rose et le cyan ne servent qu'au décor, jamais à une case à remplir ni à une information.
- [ ] Le **pied de page** : auteur, licence CC BY-SA 4.0, « conçu avec l'aide de l'IA », « Code source sur GitHub ».
- [ ] La **feuille imprimée est vierge** : ouvrez le PDF et regardez-le.
- [ ] `python3 -I .github/gardien/caracteres.py --diff origin/main...HEAD` : aucun caractère invisible.
