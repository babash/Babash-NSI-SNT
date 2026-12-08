# Essais d'import dans Pronote : les arbres (8/12/2026)

Neuf petits QCM d'essai, un fichier par chose essayée. Chacun a **son propre nom de QCM** (« Essai 3 : quatre arbres en une image »…) : après l'import, la liste des QCM de Pronote montre d'un coup d'œil ceux qui sont passés. Tout ce qui n'est pas la chose essayée reprend la forme des 16 QCM publiés, qui s'importent bien (enseignant, 8/12).

## Comment faire
1. Dans le **client Pronote** : clic droit dans la liste des QCM, « Importer des QCM », « Depuis des fichiers XML ».
2. Importer les neuf fichiers **un par un** (un fichier refusé en silence ne doit pas en cacher un autre).
3. Regarder la liste des QCM : noter les numéros présents.
4. Ouvrir chaque QCM présent et le faire comme un·e élève (voir ce qu'il faut regarder ci-dessous).
5. Supprimer ensuite ces QCM d'essai.

## Ce que chaque essai tranche
| Fichier | Ce qu'il essaie | Ce qu'il faut regarder |
|---|---|---|
| `essai-00-…` | **témoin** : une question copiée à l'octet près d'un QCM publié | Il doit apparaître. S'il manque, le problème est ailleurs (lieu de l'import, filtre de niveau ou de matière). |
| `essai-01-image-pronote` | une image dans la forme d'un export de Pronote (`<image_base64>` après l'énoncé, PNG en base64 coupé en lignes de 76 caractères, `<editeur>0</editeur>`) | Le QCM apparaît-il ? L'arbre est-il dessiné ? Sur téléphone : lisible ? trop grand ou trop petit ? |
| `essai-02-image-sur-une-ligne` | la même image, base64 sur une seule ligne | Comme l'essai 1 : la coupe en lignes compte-t-elle ? |
| `essai-03-quatre-arbres-en-une-image` | quatre arbres étiquetés « Arbre 1 » à « Arbre 4 » dans une seule image (2 × 2), options en texte | Les quatre arbres sont-ils lisibles, sur ordinateur et sur téléphone ? |
| `essai-04-types-deja-publies` | choix multiple, nombre, réponse courte, association, texte à trous à listes, dans la forme des QCM publiés | Le contrôle : tout passe. Notation du choix multiple (cocher 4 et 8 ; puis 4 seul ; puis 4, 8 et 3) ; réponse courte : `u` minuscule accepté ? `U` suivi d'une espace ? Association : une paire fausse donne 0 ou une partie du point ? Texte à trous : un seul trou juste donne 0 ou une partie ? |
| `essai-05-retours-par-valeur` | des retours pour une réponse fausse précise (nombre : 3, 4, toute autre valeur ; lettre : R, toute autre ; un retour par choix de liste) | Le QCM apparaît-il ? Taper 3, puis 7 : quel retour s'affiche ? Taper R, puis Z ? Choisir `None` dans la première liste : un retour s'affiche-t-il ? |
| `essai-06-ecran-description` | un écran sans réponse (type `description`) avant une question | Le QCM apparaît-il ? L'écran « Où en es-tu sur les arbres ? » est-il là, en premier ? |
| `essai-07-image-img-data-dans-le-texte` | une image `<img src="data:…">` dans le texte de l'énoncé | Le QCM apparaît-il ? L'arbre est-il dessiné ? |
| `essai-08-description-du-qcm-et-mots-cles` | la catégorie avec une description (`<info>`, `<idnumber>`) et des mots-clés (`<tags>`) | Le QCM apparaît-il ? La description et les mots-clés se voient-ils quelque part ? |

## Après
Les résultats décident de la forme du QCM des arbres : la forme d'image (essai 1, 2 ou 7), une image à quatre arbres (3), les retours par valeur (5), l'écran d'ouverture (6 ; sinon, son texte va dans la consigne du devoir), les informations pour l'enseignant·e (8 ; sinon, le nom du QCM et un commentaire en tête du fichier).

Fichiers construits par `construire_essais.py` (dans ce dossier). Babash - NSI Tani Malandi, CC BY-SA 4.0. Conçu avec l'aide de l'IA.
