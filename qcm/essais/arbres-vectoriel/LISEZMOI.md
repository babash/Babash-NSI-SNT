# Essais d'import dans Pronote : arbres vectoriels (8/12/2026)

Seconde série, après la première (toutes importées ; l'image PNG de Pronote s'affiche à la bonne taille). Un fichier par forme de dessin, avec le même arbre (racine 5) et la même question que l'essai 01, pour comparer. Chaque fichier a son propre nom de QCM : « Essai 1N : … ».

**Comment faire** : dans le client Pronote, clic droit dans la liste des QCM, « Importer des QCM », « Depuis des fichiers XML » ; un fichier à la fois ; puis ouvrir chaque QCM comme un·e élève.

Pour chaque essai, regarder : 1. le QCM est-il dans la liste ? 2. le dessin s'affiche-t-il ? 3. reste-t-il net en zoomant ? 4. est-il lisible sur téléphone ? 5. si vous utilisez le mode sombre de Pronote : reste-t-il lisible ?

| Fichier | La forme essayée | En plus |
|---|---|---|
| `essai-10-svg-en-ligne` | le dessin en SVG, écrit directement dans le texte de l'énoncé | La forme vectorielle la plus simple. |
| `essai-11-svg-en-image-data-base64` | le même SVG dans une balise image (`data:image/svg+xml;base64`) | L'essai 07 a montré qu'une image `data:` passe à l'import : s'affiche-t-elle en SVG ? |
| `essai-12-svg-en-image-data-encode-en-url` | le même SVG, encodé en adresse (`data:image/svg+xml;utf8`) | Au cas où le base64 SVG serait filtré. |
| `essai-13-arbre-en-html-et-css` | l'arbre en HTML seulement : des ronds et des traits tracés par le style des blocs, sans image ni SVG | Les traits relient-ils bien les ronds ? |
| `essai-15-quatre-arbres-en-svg-en-ligne` | quatre arbres en SVG en ligne (2 × 2), question de l'essai 03 | Les quatre arbres tiennent-ils sur un téléphone ? |
| `essai-16-dessin-dans-un-retour` | un dessin SVG dans le **retour** d'une réponse | Répondre, puis regarder le retour : le dessin est-il là ? |
| `essai-17-dessins-dans-les-options` | des dessins SVG **à la place du texte des options** | Les options montrent-elles les dessins ? |

Il n'y a pas d'essai 14 (tableau HTML sans `transform` ni `position`) : les arêtes en caractères ou en bordures ne donnent rien de propre ; ce repli ferait moins bien que l'image PNG, qui marche déjà.

Les dessins ont leur fond blanc (dans le SVG, ou dans le bloc HTML) : en mode sombre, ils restent des cartes blanches lisibles. La police est celle du système (Arial ou Helvetica) : aucune police n'est embarquée.

Fichiers construits par `construire_essais_vectoriels.py` (dans ce dossier) ; aperçu : `apercu.html`. Babash - NSI Tani Malandi, CC BY-SA 4.0. Conçu avec l'aide de l'IA.
