# Mettre en page un TD, cas par cas (guide des Ateliers, T140)

> « Les nouveaux TD ont une très mauvaise mise en page : leur mise en page doit être réfléchie au cas par cas, notamment en insérant des colonnes lorsque c'est pertinent. » (l'enseignant, 25/11)

Le moteur ne décide plus seul. Il donne des **moyens** ; l'Atelier **regarde la feuille rendue** et choisit, bloc par bloc, ce qui sert la lecture. Une page qui n'emploie aucun moyen garde exactement son rendu (écran et papier).

- Exemple de chaque moyen : [`mise-en-page.html`](mise-en-page.html) (à ouvrir, puis à imprimer).
- Trois TD refaits comme modèles : [`charte/exemples-mise-en-page/`](../exemples-mise-en-page/) (un TD à tableaux, un TD à code, un TD type bac).
- Mode d'emploi du moteur : [`LISEZMOI.md`](LISEZMOI.md).

![Avant / après : TD type bac « OS et processus »](images-mise-en-page/os-processus-avant-apres.jpg)

## 1. Les principes

1. **Ce qui se lit ensemble est côte à côte.** Le code et les questions qui le lisent ; la figure et le texte qui en parle ; l'énoncé et le tableau à compléter ; l'exemple et la question « À ton tour ».
2. **Une question ne se sépare jamais de sa place pour répondre**, ni un titre de ce qui le suit.
3. **La place pour répondre est celle de la réponse écrite à la main** : ni une case où rien ne tient, ni une demi-page pour un mot. On dessine dans un cadre (`data-zone="cadre"`, à sa taille : `data-hauteur`, `data-largeur` en mm), on écrit sur des lignes.
4. **Des pleines pages A4 (C14)** : pas de page presque vide, pas de grand blanc à côté d'une figure étroite ou d'un code étroit ; `imprimer-td.py` mesure chaque blanc, en mm.
5. **La hiérarchie se voit** : partie (h2), exercice (h3), question ; le cours (« L'essentiel », « À retenir ») est un encadré, pas une partie.
6. **Rien n'est répété** : un code est imprimé une fois, et lu à côté.
7. **L'écran aussi** : à 1440 px, un côte à côte s'élargit et le code reste visible pendant qu'on répond ; à 320 px, tout passe en une colonne, dans l'ordre de la page.
8. **Le goût de l'enseignant (25/11)** : un encadré « À retenir » de 5 à 8 lignes en tête de feuille (G6) ; un exemple résolu juste avant chaque question nouvelle, puis « À ton tour » (G5) ; les coups de pouce ne viennent qu'après un essai, au clic (G59, échelle d'aide du moteur) ; une feuille = une séance d'une heure finie par un·e élève moyen·ne (G7) : un TD plus long devient plusieurs feuilles (`feuille-2.html`…), que l'Atelier découpe et signale.

## 2. Décider, bloc par bloc

```
Le bloc est…
├─ un code de 35 caractères ou moins (ou 44, 49, 57)  → côte à côte : le code | ses questions   (data-proportions 1/2, 3/5, 2/3, 3/4)
│                                                        ou la colonne du code à sa largeur : data-largeur-papier="contenu" (T261)
├─ un code plus large, ou une console longue           → toute la largeur ; ses questions dessous, en colonnes si elles sont courtes
├─ une figure étroite (arbre, grille, schéma)          → côte à côte : la figure | le texte et les questions qui la lisent (2/5, 1/3,
│                                                        ou la colonne de la figure à sa largeur : data-largeur-papier="contenu")
├─ deux ou trois petits dessins                        → côte à côte dans une même figure : data-disposition="ligne" (T261)
├─ un exemple résolu avant une question nouvelle       → à côté (exemple 2/5 | question) si la question est étroite ; au-dessus sinon
├─ 2 à 6 petites questions indépendantes               → td-colonnes (2 ou 3 colonnes)
├─ des conversions, des valeurs, des mots à trouver    → td-grille-reponses (cases, place pour le calcul : data-brouillon)
├─ un dessin à faire (arbre, graphe)                   → libre data-zone="cadre" (un cadre vide, pas des lignes)
├─ un rappel de cours                                  → td-encadre (retenir en tête de feuille ; rappel, methode, attention, exemple)
└─ rien de tout cela                                   → une colonne, comme avant
```

Puis : imprimer (`imprimer-td.py`), **regarder chaque page**, corriger. Les « Attention : mise en page » de l'outil montrent les défauts qui se mesurent ; le reste se voit.

## 3. Les moyens

| Moyen | Écriture | Écran | Papier |
|---|---|---|---|
| Côte à côte | `<div class="td-cote-a-cote" data-proportions="3/5"><div class="td-col">…</div><div class="td-col">…</div></div>` (proportion du **premier** bloc : `1/2` par défaut, `1/3`, `2/3`, `2/5`, `3/5`, `1/4`, `3/4` ; depuis le 02/12, sur papier seulement : `data-proportions-papier` (mêmes valeurs), la proportion du papier, l'écran gardant `data-proportions` ; `data-equilibre`, les deux colonnes finissent ensemble, la dernière zone imprimée de la plus courte (cadre, lignes, tableau) grandit, 1,5 fois au plus pour un cadre ou des lignes ; LISEZMOI, « Nouveautés du 02/12 ») | 1000 px et plus : deux colonnes, élargies jusqu'à 72rem ; le premier bloc reste visible (collant) s'il tient dans la fenêtre (`data-collant="non"` l'empêche). En dessous : une colonne, le premier bloc d'abord | deux colonnes, 6 mm entre elles ; le bloc reste sur une page (`data-coupable` pour le laisser passer d'une page à l'autre) |
| Colonnes | `<div class="td-colonnes" data-colonnes="2">` (2 par défaut, ou 3) autour de petites questions | 1000 px et plus : une grille, de gauche à droite (une question qui grandit ne saute pas de colonne) ; en dessous, une colonne | colonnes de journal : la première colonne, puis la deuxième ; `data-sens="lignes"` : de gauche à droite ; filet entre les colonnes ; entier sur une page (`data-coupable`) |
| Grille de réponses | `<div class="td-grille-reponses" data-colonnes="4" data-brouillon="2" data-etiquette-papier="non">` autour de questions `courte` | des cartes en grille (640 px et plus) | des cases : numéro et consigne en haut, place pour le calcul (`data-brouillon` lignes de 7 mm), une case fermée pour le résultat, alignées d'une case à l'autre ; un nombre ne se coupe jamais au milieu |
| Encadré | `<div class="td-encadre" data-genre="retenir">` (aussi `rappel`, `methode`, `attention`, `exemple`) ; un titre à soi : `<p class="td-encadre-titre">L'essentiel 1</p>` ; `data-colonnes="2"` | le titre (« À retenir », « Rappel »…) est un vrai mot, précédé d'un symbole (★ ■ ◆ ▲ →) ; le genre se lit au trait (double, épais, tirets), jamais à la seule couleur | trait noir fin, fond blanc ; entier sur une page, sauf s'il porte un code ou une figure |
| À ton tour | `data-a-ton-tour` sur la question qui suit un exemple résolu | une étiquette « À ton tour » à côté du numéro | idem |
| Exercice | `<section class="td-exercice"><h3 class="td-exercice-titre">Exercice 1 · …<span class="td-exercice-points">4 points</span></h3>…</section>` | un niveau entre la partie et la question (les questions deviennent des titres de niveau 4) | titre de 12 pt, souligné d'un filet, jamais seul en bas de page |
| Saut de page | `data-saut="avant"` ou `"apres"` sur n'importe quel bloc | rien | une nouvelle page, voulue |
| Garder ensemble | `data-ensemble` sur un bloc ; `data-avec-suivant` sur un paragraphe d'introduction | rien | le bloc reste sur une page ; le paragraphe reste avec ce qui le suit |
| Cadre à dessiner | `data-zone="cadre"` sur une `libre` (avec `data-lignes`, ou `data-hauteur` et `data-largeur` en mm) | rien (brouillon) | un cadre vide à la taille du dessin attendu |
| Figure pleine largeur | `data-largeur-papier="pleine"` sur `figure.td-schema` (02/12) | rien | le dessin prend la largeur de sa colonne |
| Code compact | `data-numeros="non"` sur `pre.td-code` ; `data-compact` | sans numéros de ligne | dans une colonne, 3 ou 4 caractères de plus par ligne (tableau ci-dessous) ; `data-compact` : interligne serré, le code est plus court d'environ 10 % (10 pt toujours ; sans effet avant T261, corrigé) |
| Colonne à la largeur de son contenu (T261) | `data-largeur-papier="contenu"` sur **l'un** des deux `div.td-col` d'un côte à côte (pas avec `data-proportions-papier`) | rien (l'écran garde `data-proportions`) | la colonne prend la largeur de son plus large cadre (code, code à trous, console) ou dessin (svg à `width` en px, cadre à `data-largeur`) ; l'autre colonne prend le reste. Calculée par le moteur, la même dans `verifier-td.py` ; 30 mm au moins, 50 mm au moins pour l'autre colonne |
| Verbe propre au papier (T472) | `<span data-verbe-papier="Donner">Donne</span>` autour du mot, dans une consigne, un paragraphe ou un titre | rien | sur papier, le mot de l'attribut ; à l'écran, le mot écrit |
| Consigne propre au papier (T268, C22) | `data-consigne-papier="…"` sur `p.td-consigne` | rien | sur papier, le texte de l'attribut ; à l'écran, la consigne écrite |
| Cases à la taille de l'écriture (T268, C22) | `data-trous-papier="reponse"` sur une question `trous` (ou `<main>`) | rien | sur papier, chaque case à 2,5 mm par caractère de sa réponse modèle, plus 2 mm (12 mm au moins) |
| Côte à côte sur papier seulement (T268, C22) | `data-ecran="pile"` sur `div.td-cote-a-cote` | l'une sous l'autre | côte à côte |
| Cadre à sa largeur (T261) | `data-largeur-papier="contenu"` sur `pre.td-code` (aussi code à trous) ou sur une console | rien | le cadre s'arrête à sa plus longue ligne (au lieu de toute la largeur de sa colonne) |
| Dessins en ligne (T261) | `data-disposition="ligne"` sur une `figure.td-schema` à plusieurs `svg` | côte à côte, centrés, alignés en bas ; à la ligne s'ils ne tiennent pas | idem (sans lui, dans une colonne, ils s'empilent) |
| Ligne pleine (T265) | `data-largeur-papier="pleine"` sur une question `courte` | rien | la ligne d'écriture sous la consigne, jusqu'au bord droit de sa colonne (ni rangée, ni tableau), quelle que soit la réponse modèle |
| Mot insécable (T261) | `<span class="td-insecable">ci-contre</span>` | le mot ne se coupe pas à son trait d'union | idem |
| Typographie revue | `data-mise-en-page="2"` sur `<main>` | rien | numéro court « 7 » dans un cadre, consigne en graisse normale et en retrait suspendu, filets fins entre les questions |

Automatique, sans rien écrire :
- une question placée dans des colonnes ou une grille n'entre pas dans le tableau automatique « N° | Consigne | Réponse » ; dans un côte à côte, les questions courtes qui se suivent forment ce tableau à la largeur de leur colonne (depuis le 30/11, T177) ; dans les trois cas, une question ne se coupe plus elle-même en deux (code | réponse) : l'Atelier a choisi sa place ;
- une `courte` dont la réponse modèle dépasse une ligne pleine reçoit deux lignes d'écriture, ou plus (`data-lignes="2"` le demande aussi) ;
- la numérotation suit l'ordre de la page : c'est l'ordre de lecture à l'écran, sur papier, au clavier et au lecteur d'écran.
- « ? », « ! », « : », « ; » et « » » ne commencent jamais une ligne, « « » n'en finit jamais une : le moteur pose une espace insécable à l'affichage (T261), sauf dans le code. Inutile d'écrire `&nbsp;` dans la page ;
- une question bonus du tronc porte le **coffre** à côté de son numéro (T268, choix de l'enseignant : ★ ne marque que « À retenir ») : dans un tableau, sur la ligne du numéro, la rangée garde sa hauteur (une colonne des numéros étroite passe de 10 ou 12 à 14 mm dans un tableau qui a une telle question) ; rien dans « Pour aller plus loin », dont le titre porte le coffre ; la légende : `<span class="td-legende-bonus"></span>`, que le moteur remplit ;
- la place pour écrire une réponse courte suit sa **première** réponse permise (T261 ; avant, la plus longue des variantes acceptées) : écrire la réponse attendue en premier dans `data-reponse` ; allonger la liste des réponses acceptées n'élargit plus la ligne (pour une ligne sur toute la colonne : `data-largeur-papier="pleine"`) ;
- un bloc d'automatismes qui porte sa figure se met en côte à côte (la figure à gauche) aussi dans une colonne (T265) ; à l'écran, un bloc de moins de 420 px met la case sous la consigne.

### Combien de caractères de code tiennent dans une colonne (papier, 10 pt)

Tableau écrit par `python3 -I charte/verifier-td.py --capacites` (les constantes du contrôle des lignes) ; `charte/tester-moteur.py` (essai 11) imprime une ligne de chaque longueur dans le navigateur : elle tient sur une rangée, et une ligne de 2 caractères de plus passe à la ligne. Revu en T261 : le cadre d'un code sans numéros fait 7 mm, et non 4 ; une ligne de 40 caractères sans numéros se coupait donc dans une colonne 1/2, où le tableau en annonçait 40.

| Colonne | toute la largeur | 3/4 | 2/3 | 3/5 | 1/2 | 2/5 | 1/3 | 1/4 |
|---|---|---|---|---|---|---|---|---|
| avec numéros de ligne | 80 | 57 | 49 | 44 | 35 | 27 | 21 | 14 |
| sans numéros (`data-numeros="non"`, texte, une seule ligne) | 80 | 60 | 53 | 47 | 39 | 30 | 25 | 17 |

Sans numéros : `data-numeros="non"`, un texte (`data-langage="texte"`) ou un code d'une seule ligne. Toute la largeur : 80 caractères au plus (règle du code affiché), même si un ou quatre de plus tiendraient. Pas de proportion intermédiaire (11/20…) : une colonne à la largeur de son code (`data-largeur-papier="contenu"`) donne la largeur juste.

`verifier-td.py` refuse une ligne de code ou de console trop longue pour sa colonne (elle passerait à la ligne) ; `imprimer-td.py` la mesure aussi dans le PDF.

## 4. Les cas types, en image

| Cas | Choix | Modèle |
|---|---|---|
| Un exercice de lecture de code (13 lignes, 45 caractères) et 10 petites questions | le code à gauche (2/3), les 5 premières questions à droite, les 5 suivantes en deux colonnes | [POO, exercice 1](../exemples-mise-en-page/poo/index.html) |
| Un code étroit (32 caractères) et deux questions sur ses lignes | 1/2 \| 1/2 | [POO, exercice 4](../exemples-mise-en-page/poo/feuille-2.html) |
| Une arborescence étroite et quatre questions qui la lisent | la figure (2/5) \| la situation et les questions | [OS et processus, partie 1](../exemples-mise-en-page/os-processus/index.html) |
| Un extrait de console et « dessine l'arbre » | la console (3/5) \| un cadre vide pour dessiner | OS et processus, partie 2 |
| 24 conversions | un exemple résolu, puis une grille de cases avec la place du calcul ; deux parties courtes et jumelles côte à côte | [Conversions](../exemples-mise-en-page/conversions/index.html) |
| Paires de questions courtes (justifier ; une commande) | deux colonnes | OS et processus, questions 6 et 7, 12 et 13, 14 et 15 |

![Avant / après : conversions de bases](images-mise-en-page/conversions-avant-apres.jpg)

![Avant / après : la POO, deux feuilles](images-mise-en-page/poo-avant-apres.jpg)

## 5. Les erreurs à ne pas faire

- **Des colonnes partout.** Une consigne longue, un code large ou une réponse rédigée de plusieurs lignes ont besoin de la largeur. Une colonne de moins de 60 mm ne porte que des réponses d'un mot.
- **Un côte à côte déséquilibré** : un bloc trois fois plus haut que l'autre laisse un grand blanc. Changez la proportion, ou passez une question d'un bloc à l'autre (dans l'ordre de lecture).
- **Changer l'ordre des questions pour remplir un trou** : les numéros suivent la page ; le corrigé et la feuille en ligne aussi. On déplace des blocs, pas l'ordre des questions.
- **Couper le code pour qu'il tienne** dans une colonne trop étroite : élargissez la colonne, ou mettez le code sur toute la largeur.
- **Réimprimer un code** dans chaque question : un seul code, lu à côté.
- **Des lignes pour dessiner** : un cadre (`data-zone="cadre"`).
- **Un TP sur machine avec de grands cadres pour écrire le programme à la main** : sur papier, un TP donne les consignes et la place des réponses courtes ; le code s'écrit sur l'ordinateur (à voir avec l'enseignant·e, `data-support="ecran"` sur la question `code`).
- **Boucher un trou en gonflant** une marge, un interligne, ou un cadre à dessiner deux fois plus grand que le dessin attendu : on déplace un bloc, on change une proportion.
- **Croire qu'un cadre plus étroit remplit la page** : `data-largeur-papier="contenu"` libère de la largeur, il ne la remplit pas. La place gagnée va à l'autre colonne ; si c'est elle la plus haute, le côte à côte raccourcit, sinon le blanc change seulement de place, et une colonne de code plus étroite peut même pousser un bloc à la page suivante (essai à l'aveugle, `charte/essais/essai-contenu.py`, LISEZMOI, « Nouveautés du 07/12 »). Mettre à côté ce qui se lit avec (la figure à côté de son exemple, une question courte à côté de son code), puis regarder la page.
- **Compter sur l'héritage des proportions** : un côte à côte imbriqué sans `data-proportions` est en 1/2 depuis T261, quel que soit son parent. Écrire la proportion voulue.
- **Allonger la liste des réponses acceptées pour élargir une ligne** : seule la première réponse donne la place ; `data-largeur-papier="pleine"` pour une ligne sur toute la colonne.
- **Croire l'outil vert** : il ne voit ni un déséquilibre, ni une figure trop petite, ni une page laide. Regardez.

## 6. La liste de contrôle, page rendue sous les yeux

Imprimer la feuille (`imprimer-td.py`), ouvrir le PDF et le regarder **page par page**, puis l'écran à 1440, 768 et 320 px, en clair et en obscur.

- [ ] Chaque question est sur la même page que sa place pour répondre (outil : « sont séparées »).
- [ ] Aucun titre, aucune phrase d'introduction seul·e en bas de page (outil : « titre orphelin » ; une phrase : `data-avec-suivant`).
- [ ] **Des pleines pages A4 (C14, 30/11)** : aucune page, la dernière comprise, avec plus de 15 mm de blanc en bas (outil : la ligne « blancs : » et les « Attention : mise en page, blanc » ; `data-pages-cible` sur `<main>`). Sinon : changer une proportion, mettre la figure ou le code à côté de ses questions, passer deux petites questions en colonnes, `data-coupable` sur un côte à côte trop haut pour la fin de page.
- [ ] **Une page dense partout (C20, 02/12)** : aucun « trou » signalé, une densité de 80 % au moins (outil : `mesurer-blancs.py --image` les surligne) ; aucun grand blanc à côté d'une figure, d'un code ou d'une console étroite, aucune colonne à moitié vide, aucun vide entre deux blocs, aucun cadre plus grand que le dessin attendu.
- [ ] Le code est entier sur sa ligne (outil : « trop longue pour sa colonne »), avec ses guides d'indentation.
- [ ] Chaque place pour répondre a la taille de la réponse écrite à la main (outil : « réponse à l'étroit ») ; un dessin a un cadre.
- [ ] La hiérarchie se lit en un coup d'œil : partie, exercice, question ; « À retenir » en tête.
- [ ] Rien n'est répété (code, consigne, étiquette qui redit la consigne).
- [ ] À l'écran large, le code reste visible pendant qu'on répond à côté ; à 320 px, une seule colonne, rien ne déborde, l'ordre est celui de la page.
- [ ] Au clavier (Tab), les champs viennent dans l'ordre des numéros.
- [ ] Le nombre de pages : celui d'une séance (4 au plus par feuille) ; dites-le, avec l'original, dans le rapport.
- [ ] Chaque choix de mise en page se justifie en une ligne dans le rapport.
