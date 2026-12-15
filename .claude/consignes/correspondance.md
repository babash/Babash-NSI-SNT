# La table de correspondance : où est passée chaque ancienne règle

Écrite par la refonte des consignes (T305, demande de l'enseignant du 8/12/2026). **Rien ne se perd** : chaque ligne de l'ancien `CLAUDE.md` (version de `main` au 9/12/2026), chaque section sortie d'une fiche de rôle, chaque critique (C1 à C24) et chaque règle (R1 à R29, N1 à N17, QCM-1 à QCM-9) a ici son nouvel emplacement : le résumé qui la reformule, et le détail qui la garde mot pour mot.

Contrôle : `python3 -I .claude/consignes/outils/verifier-consignes.py` vérifie que chaque numéro est dans le détail et cité par un résumé, et que chaque ligne de cette table pointe vers un fichier et un titre qui existent.

## Les anciens paragraphes de `CLAUDE.md`

| Ancien § | Devenu |
|---|---|
| § 1, le contexte et les documents | `CLAUDE.md` § 1 et § 2 (le sommaire « quel fichier pour quelle tâche ») |
| § 2, l'organisation | `CLAUDE.md` § 3 et § 5 ; `publication.md` ; `detail/socle.md` |
| § 3, le travail sur Git | `CLAUDE.md` § 4 |
| § 4, les règles de contenu | `ecriture.md`, `design.md`, `site.md` ; données sensibles et caractères : `CLAUDE.md` § 6 |
| § 5, les règles de conception | `exigence-de-qualite.md`, `td.md`, `controles.md`, `quizz.md`, `fiches.md`, `applications.md` |
| § 6, les bases Supabase | `bases.md` ; l'état daté : `detail/etat-des-bases.md` |
| § 7, qui possède quoi | `CLAUDE.md` § 7 |
| § 8, vérifier | `CLAUDE.md` § 8 ; `publication.md` |
| § 9, le rapport de fin de tâche | `CLAUDE.md` § 9 |

## L'ancien `CLAUDE.md`, ligne par ligne

| Ancienne règle (section, ligne, premiers mots) | Résumé | Détail |
|---|---|---|
| § en-tête, l. 3 : « Ce fichier s'applique à toute session Claude qui travaille… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 6 : « Site publié par GitHub Pages : https://babash.github.io/Babash-NSI-SNT/ (dépôt public… » | `CLAUDE.md` « 1. Le contexte » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 7 : « Le site : une bibliothèque unique de ressources et… » | `CLAUDE.md` « 1. Le contexte » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 8 : « Documents du projet à lire avant tout travail (outil… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 9 : « `coordination/philosophie-educative.md` : le public, la pédagogie et les valeurs… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 10 : « `coordination/cahier-des-charges.md` : ce qu'on construit ; » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 11 : « `coordination/organisation-des-agents.md` : qui fait quoi ; » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 12 : « `coordination/decisions.md` : ce que l'enseignant a décidé ; la… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 13 : « `coordination/critiques-enseignant.md` : le registre des critiques de l'enseignant et… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 14 : « `coordination/taches.md` : le tableau des tâches ; » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 15 : « `gardien/rapport.md` et `coordination/journal.md` : les contrôles et les publications… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 16 : « selon la tâche : `design/charte.md` et `design/univers.md` (l'univers «… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 17 : « Documents du dépôt, selon la tâche : `docs/ORGANISATION.md` (les… » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 18 : « Sans l'outil Projects (c'est le cas dans les copies… » | `CLAUDE.md` « 1. Le contexte » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 19 : « Le chef d'orchestre exporte ces documents, et ceux que… » | `CLAUDE.md` « 1. Le contexte » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 1, l. 20 : « Un agent écrit ses livrables destinés au projet dans… » | `CLAUDE.md` « 1. Le contexte » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 23 : « Le chef d'orchestre est le seul interlocuteur de l'enseignant.… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 24 : « Toute question à l'enseignant est une question fermée, à… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 25 : « L'exigence de qualité (enseignant, 25/11) s'impose à tout agent… » | `.claude/consignes/exigence-de-qualite.md` « Ce que l'enseignant cherche » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 2, l. 26 : « Chaque agent ne modifie que les fichiers de son… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 27 : « L'enseignant valide les changements structurels : le format des… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 28 : « Un choix fait par délégation vaut l'accord de l'enseignant… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » ; `.claude/consignes/publication.md` « Le chemin d'une branche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 29 : « Le chef d'orchestre ne modifie pas le site. Il… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 30 : « Les sessions de développement d'une application, lancées par l'enseignant… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 31 : « Toute ressource pédagogique passe par le ou la Critique… » | `.claude/consignes/publication.md` « Le chemin d'une branche » ; `CLAUDE.md` « 5. Publier » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 2, l. 32 : « Seul un Gardien publie sur `main`. On met en… » | `.claude/consignes/publication.md` « Le chemin d'une branche » ; `CLAUDE.md` « 5. Publier » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 2, l. 33 : « Une ressource republiée entraîne dans la foulée la mise… » | `.claude/consignes/publication.md` « Publier à plusieurs » ; `.claude/consignes/site.md` « Les fiches » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 2, l. 34 : « Plusieurs Gardiens publient en même temps, sur des branches… » | `.claude/consignes/publication.md` « Publier à plusieurs » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 2, l. 35 : « Cadrage puis pilote (enseignant, 1/12) : avant de produire,… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » ; `.claude/consignes/design.md` « Le moteur » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 36 : « Contrôle proportionné (enseignant, 1/12) : circuit léger (notices, crédits,… » | `.claude/consignes/publication.md` « Le contrôle proportionné » ; `CLAUDE.md` « 5. Publier » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 2, l. 37 : « Les défauts déjà rencontrés deviennent des contrôles (enseignant, 1/12),… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 2, l. 38 : « Un point par jalon (enseignant, 1/12) : le chef… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 2, l. 39 : « Ce que la session ne peut pas faire :… » | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 42 : « Une branche par tâche, partant de `origin/main` à jour.… » | `CLAUDE.md` « 4. Git » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 43 : « Jamais de travail dans un clone partagé : chaque… » | `CLAUDE.md` « 4. Git » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 44 : « Avant de commencer et avant de pousser : `git… » | `CLAUDE.md` « 4. Git » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 45 : « Messages de commit : `[T02][archi] Format des données :… » | `CLAUDE.md` « 4. Git » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 46 : « Jamais d'envoi forcé sur `main`. Sur sa propre branche,… » | `CLAUDE.md` « 4. Git » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 47 : « Pousser sa branche avant de rendre son rapport :… » | `CLAUDE.md` « 4. Git » ; `.claude/consignes/publication.md` « Après la publication » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 3, l. 48 : « Ne jamais supprimer une branche qui n'est pas la… » | `CLAUDE.md` « 4. Git » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 4, l. 51 : « Liens. Le lien principal d'une ressource pointe directement vers… » | `.claude/consignes/ecriture.md` « Les liens et les adresses » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 52 : « Adresses. Les huit dépôts des ressources sont en minuscules… » | `.claude/consignes/ecriture.md` « Les liens et les adresses » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 53 : « Données sensibles. Aucune donnée sensible dans le dépôt, qui… » | `CLAUDE.md` « 6. Sécurité, données et bases » ; `.claude/consignes/bases.md` « Les clés et les données » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 4, l. 54 : « Données d'élèves. Toute ressource qui collecte des données d'élèves… » | `CLAUDE.md` « 6. Sécurité, données et bases » ; `.claude/consignes/site.md` « Les fiches » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 4, l. 55 : « Visibilité. Pour le moment, rien n'est caché : tous… » | `.claude/consignes/site.md` « La visibilité » | `.claude/consignes/detail/site.md` « Le texte d'avant la refonte » |
| § 4, l. 56 : « Programmes. La structure suit les textes officiels : programmes… » | `.claude/consignes/site.md` « Le classement » | `.claude/consignes/detail/site.md` « Le texte d'avant la refonte » |
| § 4, l. 57 : « Arbres (terminale ; choix par délégation du 30/11, que… » | `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/ecriture.md` « Les titres et les mots » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 58 : « Séquences et mise en avant (25/11). Les ressources sont… » | `.claude/consignes/site.md` « La vitrine et les séquences » | `.claude/consignes/detail/site.md` « Le texte d'avant la refonte » |
| § 4, l. 59 : « Libellés (24/11). Un seul vocabulaire partout : les identifiants… » | `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/site.md` « La recherche » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 60 : « Licences et auteur. Documents pédagogiques de l'enseignant en CC… » | `.claude/consignes/ecriture.md` « Les licences et les crédits » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 61 : « Écriture. Français clair, phrases courtes, tutoiement des élèves, et… » | `.claude/consignes/ecriture.md` « La langue » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 62 : « Exemples de Mayotte (19/11, précisé le 21/11). Les cours,… » | `.claude/consignes/ecriture.md` « Les exemples » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 63 : « Clichés : « Le problème n'est pas de dire… » | `.claude/consignes/ecriture.md` « Les exemples » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 64 : « Marques et noms : aucune marque dans un exemple… » | `.claude/consignes/ecriture.md` « Les exemples » ; `.claude/consignes/ecriture.md` « Les exemples » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 65 : « Religions (20/11). « On ne promeut aucune religion, mais… » | `.claude/consignes/ecriture.md` « Les exemples » | `.claude/consignes/detail/ecriture.md` « Le texte d'avant la refonte » |
| § 4, l. 66 : « Clins d'œil aux œuvres connues (20/11). Par le nom… » | `.claude/consignes/design.md` « Le dessin et l'univers » ; `.claude/consignes/design.md` « Le dessin et l'univers » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 67 : « Design : le style « Signal pirate » (trait… » | `.claude/consignes/design.md` « Le style « Signal pirate » » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 68 : « les TD (depuis le 21/11) : gabarit, moteur et… » | `.claude/consignes/design.md` « Où il s'applique » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 69 : « le site (depuis le 21/11) et le Calendrier :… » | `.claude/consignes/design.md` « Où il s'applique » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 70 : « les applications (24/11) : la « piste B »,… » | `.claude/consignes/design.md` « Où il s'applique » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 71 : « pas encore : les fiches de révision, et les… » | `.claude/consignes/design.md` « Où il s'applique » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 72 : « Univers « Mamoudzou 2046 » (la Flottille, l'équipage, les… » | `.claude/consignes/design.md` « Le dessin et l'univers » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 4, l. 73 : « Caractères spéciaux. Les outils d'écriture de fichiers remplacent une… » | `CLAUDE.md` « 6. Sécurité, données et bases » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 5, l. 76 : « Toute ressource suit les règles de conception de la… » | `.claude/consignes/site.md` « La vitrine et les séquences » ; `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/site.md` « Le texte d'avant la refonte » |
| § 5, l. 78 : « L'exigence de qualité (enseignant, 25/11 ; texte complet :… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 79 : « La qualité, pas le temps. On rend ce qu'un·e… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 80 : « Mieux que l'original. Une ressource reprise d'un ancien document… » | `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 81 : « Mise en page des TD au cas par cas,… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 82 : « Pleines feuilles A4 (enseignant, 30/11 : « Toutes les… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/fiches.md` « Une page faite pour le papier » ; `.claude/consignes/controles.md` « La forme » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 83 : « Homogène et fonctionnel. Deux ressources jumelles (le même TP… » | `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 84 : « Contrôles. Une question = une seule chose demandée, notée… » | `.claude/consignes/controles.md` « Les questions et le barème » | `.claude/consignes/detail/controles.md` « Le texte d'avant la refonte » |
| § 5, l. 87 : « TD (règle 19) : toujours en PDF imprimable et… » | `.claude/consignes/td.md` « Les deux supports » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 88 : « Une feuille de TD (enseignant, 30/11 : « il… » | `.claude/consignes/td.md` « Le plan d'une feuille » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 89 : « Tronc et bonus (enseignant, 1/12) : une feuille =… » | `.claude/consignes/td.md` « Le tronc et les bonus » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 90 : « L'aide en trois temps (enseignant, 25/11) : essayer, seul·e… » | `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 91 : « La règle papier (21/11) : toute réponse qui s'écrit… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/td.md` « Le tronc et les bonus » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 92 : « La bonne option ne se repère jamais à sa… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 93 : « Pas de piège, mise en confiance (24/11) : aucun… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 94 : « « Trouve l'erreur » : on donne toujours le… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| § 5, l. 95 : « Code affiché : un filet par niveau d'indentation et… » | `.claude/consignes/design.md` « Le code affiché » ; `.claude/consignes/td.md` « La page en ligne » | `.claude/consignes/detail/design.md` « Le texte d'avant la refonte » |
| § 5, l. 96 : « Éditeurs de code (règle 20) : toujours la coloration… » | `.claude/consignes/applications.md` « Les éditeurs de code » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 5, l. 97 : « Quiz (règle 22) : une note de cadrage validée… » | `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Le texte d'avant la refonte » |
| § 5, l. 98 : « Cours-quiz (dépôt `babash/quizz-nsi`) : en tête de séquence, et… » | `.claude/consignes/quizz.md` « Les cours-quizz » ; `.claude/consignes/applications.md` « Ni classement ni comparaison » | `.claude/consignes/detail/quizz.md` « Le texte d'avant la refonte » |
| § 5, l. 99 : « Fiches de révision (30/11) : une page A4 pleine,… » | `.claude/consignes/fiches.md` « Une page faite pour le papier » | `.claude/consignes/detail/fiches.md` « Le texte d'avant la refonte » |
| § 5, l. 100 : « Faites pour le papier (enseignant, 1/12 : « essentiellement… » | `.claude/consignes/fiches.md` « Une page faite pour le papier » | `.claude/consignes/detail/fiches.md` « Le texte d'avant la refonte » |
| § 5, l. 101 : « Pas de section « Erreurs fréquentes » (enseignant, 1/12)… » | `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/fiches.md` « Le texte d'avant la refonte » |
| § 5, l. 102 : « Déroulant (enseignant, 1/12) : admis dans une page en… » | `.claude/consignes/td.md` « Les deux supports » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| § 5, l. 104 : « Applications (règle 21 ; décisions des 20/11 et 24/11)… » | `.claude/consignes/applications.md` « Ni classement ni comparaison » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 5, l. 105 : « « On ne se compare pas, mais on peut… » | `.claude/consignes/applications.md` « Ni classement ni comparaison » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 5, l. 106 : « Le modèle commun (24/11) : chaque application est centralisée… » | `.claude/consignes/applications.md` « Le modèle commun » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 5, l. 107 : « L'espace enseignant·e tutoie, et reste « ouvert tel quel… » | `.claude/consignes/applications.md` « Le modèle commun » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 5, l. 108 : « Avatars : on ne demande jamais son genre à… » | `.claude/consignes/applications.md` « Les avatars » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 5, l. 109 : « En séance : l'avatar est pris à l'entrée, modifiable… » | `.claude/consignes/applications.md` « Les avatars » | `.claude/consignes/detail/applications.md` « Le texte d'avant la refonte » |
| § 6, l. 112 : « Une seule base pour toutes les applications : `cukahpyqkljiddmimpyi`,… » | `.claude/consignes/bases.md` « Avant tout » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 113 : « Les agents lisent les métadonnées seulement (tables, colonnes, fonctions,… » | `.claude/consignes/bases.md` « Avant tout » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 114 : « Aucune modification de base sans que l'enseignant ait vu… » | `.claude/consignes/bases.md` « Avant tout » ; `CLAUDE.md` « 6. Sécurité, données et bases » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 115 : « Comment une migration s'applique aujourd'hui (constats des 20/11 et… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 116 : « l'Architecte écrit le fichier, son inverse, sa vérification en… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 117 : « un Gardien relit le SQL avant qu'il soit montré… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 118 : « le chef d'orchestre envoie des fichiers numérotés dans l'ordre,… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 119 : « le chef d'orchestre lance la vérification en lecture ;… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 120 : « seul un fichier sans instruction à confirmer (un index,… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 121 : « Une migration est un fichier du dépôt de l'application… » | `.claude/consignes/bases.md` « Comment une migration s'applique » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 122 : « Un schéma par application, jamais exposé à l'API, avec… » | `.claude/consignes/bases.md` « La forme d'un schéma » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 123 : « Tables : RLS partout, aucun droit direct d'`anon`, accès… » | `.claude/consignes/bases.md` « La forme d'un schéma » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 124 : « Clés : une page utilise la clé « publishable… » | `.claude/consignes/bases.md` « Les clés et les données » | `.claude/consignes/detail/bases.md` « Le texte d'avant la refonte » |
| § 6, l. 125 : « L'état au 25/11 : » | `.claude/consignes/bases.md` « Quand lire le détail » | `.claude/consignes/detail/etat-des-bases.md` « L'état au 25/11/2026 (texte d'avant la refonte, pour mémoire) » |
| § 6, l. 126 : « le socle du compte commun (`0007` v2.3, puis `0008`)… » | `.claude/consignes/bases.md` « Quand lire le détail » | `.claude/consignes/detail/etat-des-bases.md` « L'état au 25/11/2026 (texte d'avant la refonte, pour mémoire) » |
| § 6, l. 127 : « le Calendrier des vacances est en service depuis le… » | `.claude/consignes/bases.md` « Quand lire le détail » | `.claude/consignes/detail/etat-des-bases.md` « L'état au 25/11/2026 (texte d'avant la refonte, pour mémoire) » |
| § 6, l. 128 : « relus par un Gardien et pas encore collés, dans… » | `.claude/consignes/bases.md` « Quand lire le détail » | `.claude/consignes/detail/etat-des-bases.md` « L'état au 25/11/2026 (texte d'avant la refonte, pour mémoire) » |
| § 6, l. 129 : « la remise à zéro des comptes (tous, sauf ceux… » | `.claude/consignes/bases.md` « Quand lire le détail » | `.claude/consignes/detail/etat-des-bases.md` « L'état au 25/11/2026 (texte d'avant la refonte, pour mémoire) » |
| § 7, l. 132 : « Fichiers / Rôle / » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 133 : «  » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 134 : « `CLAUDE.md`, `.claude/agents/` (dont `critique.md`), `.claude/consignes/` ; dans le projet,… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 135 : « Les rapports `critique/` du projet / Critique / » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 136 : « `README.md`, `CONTRIBUTING.md`, `docs/` (la documentation du README), `LICENSE`, `.github/gardien/`,… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 137 : « `assets/*.js` sauf ceux du Designer (donc `assets/site.js`, `assets/compte-commun.js`, `assets/compte-commun-pages.js`,… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 138 : « `*/ressources.js` (anciennes listes, plus lues depuis le 17/11), `donnees/ressources/`… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 139 : « `assets/signal-commun.css`, `assets/style.css`, `assets/applis.css`, `assets/td-en-ligne.css`, `assets/td-en-ligne.js`, `assets/td/`, `assets/equipage.js`, `assets/equipage/`, `assets/fonts/`,… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 140 : « Les fichiers d'une ressource en cours de création ou… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 141 : « `qcm/` (les sources XML des quiz Pronote, leurs aperçus… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 142 : «  » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 7, l. 143 : « Un Atelier ne modifie ni le moteur, ni la… » | `CLAUDE.md` « 7. Qui possède quoi » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 8, l. 146 : « Le dossier temporaire de la session est partagé entre… » | `CLAUDE.md` « 8. Travailler et vérifier » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 8, l. 147 : « Regarder, pas seulement mesurer (§ 5) : chaque page… » | `.claude/consignes/publication.md` « Regarder » ; `CLAUDE.md` « 8. Travailler et vérifier » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 8, l. 148 : « `babash.github.io` est inaccessible depuis les sessions. Pour vérifier le… » | `.claude/consignes/publication.md` « Après la publication » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 8, l. 149 : « Le README et `docs/` sont mis à jour à… » | `.claude/consignes/publication.md` « Publier à plusieurs » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| § 9, l. 152 : « Chaque agent termine par un rapport au chef d'orchestre,… » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 9, l. 153 : « Fait : ce qui a été fait, en quelques… » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 9, l. 154 : « Branche : son nom et le dernier commit poussé. » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 9, l. 155 : « À valider par l'enseignant : les choix structurels (§… » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 9, l. 156 : « Questions : ce qui bloque ou reste incertain, en… » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 9, l. 157 : « Hors de mon domaine : les fichiers d'un autre… » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |
| § 9, l. 158 : « Reste à faire, et ce qui laisse encore insatisfait·e… » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/socle.md` « Le texte d'avant la refonte » |

## L'ancien `.claude/consignes/exigence-de-qualite.md`

| Ancienne règle (premiers mots) | Résumé | Détail |
|---|---|---|
| « Ce que l'enseignant a dit, mot pour mot » | `.claude/consignes/exigence-de-qualite.md` « Ce que l'enseignant cherche » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Le temps n'est pas une contrainte, la qualité si.… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Mieux que l'original. Une ressource reprise d'un ancien document… » | `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Mise en page des TD, au cas par cas.… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Homogène et fonctionnel. Deux ressources jumelles (le même TP… » | `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » ; `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Contrôles. » | `.claude/consignes/controles.md` « Les questions et le barème » ; `.claude/consignes/controles.md` « La longueur » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Les règles déjà en vigueur (`CLAUDE.md`, § 4 et… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/ecriture.md` « La langue » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| « Le rapport » | `CLAUDE.md` « 9. Le rapport de fin de tâche » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |

## Les sections sorties des fiches de rôle

Les fiches gardent la mission, les fichiers, la méthode et les verdicts du rôle ; ce qui doublait les résumés en sort.

| Ancienne section (fiche, ligne, premiers mots) | Résumé | Détail |
|---|---|---|
| `.claude/agents/atelier.md`, l. 19 : « Un TD » | `.claude/consignes/td.md` « Le plan d'une feuille » ; `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/td.md` « Le tronc et les bonus » | `.claude/consignes/detail/td.md` « Le texte d'avant la refonte » |
| `.claude/agents/atelier.md`, l. 27 : « Un contrôle » | `.claude/consignes/controles.md` « Les questions et le barème » | `.claude/consignes/detail/controles.md` « Le texte d'avant la refonte » |
| `.claude/agents/atelier.md`, l. 33 : « Pour toute ressource » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/quizz.md` « Les cours-quizz » ; `.claude/consignes/fiches.md` « Une page faite pour le papier » | `.claude/consignes/detail/exigence-de-qualite.md` « Le texte d'avant la refonte » |
| `.claude/agents/critique.md`, l. 24 : « Ce qui a déjà échappé (30/11 et 1/12). » | `.claude/consignes/publication.md` « Regarder » ; `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/quizz.md` « Les cours-quizz » ; `.claude/consignes/fiches.md` « Le contenu » ; `.claude/consignes/site.md` « Les fiches » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |
| `.claude/agents/quiz.md`, l. 56 : « Les cours-quiz (dépôt `babash/quizz-nsi`) » | `.claude/consignes/quizz.md` « Les cours-quizz » ; `.claude/consignes/quizz.md` « Les QCM Pronote » ; `.claude/consignes/ecriture.md` « La langue » | `.claude/consignes/detail/quizz.md` « Le texte d'avant la refonte » |
| `.claude/agents/quiz.md`, l. 67 : « Les règles de conception d'un quiz (règle 22) » | `.claude/consignes/quizz.md` « Pour tous les quizz » ; `.claude/consignes/quizz.md` « Les QCM Pronote » ; `.claude/consignes/ecriture.md` « La langue » | `.claude/consignes/detail/quizz.md` « Le texte d'avant la refonte » |
| `.claude/agents/gardien.md`, l. 59 : « Les règles de contenu et de conception de `CLAUDE.md`… » | `.claude/consignes/publication.md` « Regarder » ; `.claude/consignes/applications.md` « Ni classement ni comparaison » ; `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/design.md` « Le dessin et l'univers » | `.claude/consignes/detail/publication.md` « Le texte d'avant la refonte » |

## Les critiques de l'enseignant (C1 à C24)

| Numéro (date, premiers mots) | Résumé | Détail |
|---|---|---|
| C1 (24/11) : « Pas de pièges de niveau costaud propres à… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/controles.md` « Les questions et le barème » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |
| C2 (24/11) : « Il faudrait le même choix de libellé partout,… » | `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/site.md` « Le classement » | `.claude/consignes/detail/ecriture.md` « Les critiques de l'enseignant » |
| C3 (24/11) : « Enlève partout toutes les mentions de chapitre 1,… » | `.claude/consignes/ecriture.md` « Les titres et les mots » | `.claude/consignes/detail/ecriture.md` « Les critiques de l'enseignant » |
| C4 (24/11) : « Pour les questions je préférais le style d'avant,… » | `.claude/consignes/quizz.md` « Les cours-quizz » ; `.claude/consignes/design.md` « Le code affiché » | `.claude/consignes/detail/design.md` « Les critiques de l'enseignant » |
| C5 (25/11) : « Les nouveaux TD ont une très mauvaise mise… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les critiques de l'enseignant » |
| C6 (25/11) : « Certaines choses sont mal homogénéisées ou non fonctionnelles,… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » ; `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |
| C7 (25/11) : « Pour les contrôles tu as tendance à poser… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/controles.md` « Les questions et le barème » | `.claude/consignes/detail/controles.md` « Les critiques de l'enseignant » |
| C8 (25/11) : « Ils sont aussi trop longs, généralement beaucoup de… » | `.claude/consignes/controles.md` « La longueur » | `.claude/consignes/detail/controles.md` « Les critiques de l'enseignant » |
| C9 (25/11) : « De manière générale tout ce que tu rends… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » ; `.claude/consignes/publication.md` « Regarder » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |
| C10 (25/11) : « Mes vieilles ressources sont moins pertinentes que les… » | `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |
| C11 (25/11) : « Créer un agent critique particulièrement pointilleux, dont le… » | `.claude/consignes/publication.md` « Le chemin d'une branche » | `.claude/consignes/detail/publication.md` « Les critiques de l'enseignant » |
| C12 (25/11) : « Le critique devra aussi comprendre mon goût, ce… » | `.claude/consignes/publication.md` « Le chemin d'une branche » | `.claude/consignes/detail/publication.md` « Les critiques de l'enseignant » |
| C13 (25/11) : « Les ressources externes ne devraient pas être mises… » | `.claude/consignes/site.md` « La vitrine et les séquences » | `.claude/consignes/detail/site.md` « Les critiques de l'enseignant » |
| C14 (30/11) : « Toutes les feuilles produites doivent être des pleines… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/controles.md` « La forme » ; `.claude/consignes/fiches.md` « Une page faite pour le papier » | `.claude/consignes/detail/td.md` « Les critiques de l'enseignant » |
| C15 (30/11) : « Les TD (pas type annales), moches et décevants… » | `.claude/consignes/td.md` « Le plan d'une feuille » ; `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/td.md` « Les critiques de l'enseignant » |
| C16 (30/11) : « Les mots-clés sont toujours aussi peu pratiques (ce… » | `.claude/consignes/site.md` « La recherche » | `.claude/consignes/detail/site.md` « Les critiques de l'enseignant » |
| C17 (01/12) : « Les feuilles de TD doivent contenir des rappels… » | `.claude/consignes/td.md` « Le plan d'une feuille » | `.claude/consignes/detail/td.md` « Les critiques de l'enseignant » |
| C18 (01/12) : « Les fiches de révision sont essentiellement utilisées comme… » | `.claude/consignes/fiches.md` « Une page faite pour le papier » | `.claude/consignes/detail/fiches.md` « Les critiques de l'enseignant » |
| C19 (01/12) : « Pour les fiches, toujours, la section erreurs fréquentes… » | `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/fiches.md` « Les critiques de l'enseignant » |
| C20 (02/12) : « Les TD version numérique sont plutôt bien, mais… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les critiques de l'enseignant » |
| C21 (02/12) : « Il y a beaucoup de questions qui se… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/controles.md` « La forme » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |
| C22 (07/12) : « Sur le papier, les "recopier et compléter" deviennent… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/controles.md` « La forme » | `.claude/consignes/detail/td.md` « Les critiques de l'enseignant » |
| C23 (08/12) : « Pour les exercices, trouve toujours un exemple illustratif… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |
| C24 (08/12) : « Compte que mes élèves sont 1,5 fois plus… » | `.claude/consignes/exigence-de-qualite.md` « La durée » ; `.claude/consignes/td.md` « Le tronc et les bonus » ; `.claude/consignes/controles.md` « La longueur » | `.claude/consignes/detail/exigence-de-qualite.md` « Les critiques de l'enseignant » |

## Les règles des Critiques (R1 à R29)

| Numéro (date, premiers mots) | Résumé | Détail |
|---|---|---|
| R1 (25/11) : « La feuille ne montre jamais la mécanique de… » | `.claude/consignes/td.md` « Les deux supports » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R2 (25/11) : « Une réponse juste écrite avec son unité ou… » | `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » | `.claude/consignes/detail/exigence-de-qualite.md` « Les règles proposées par les Critiques » |
| R3 (25/11) : « Les messages automatiques ne disent que le vrai… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/exigence-de-qualite.md` « Les règles proposées par les Critiques » |
| R4 (25/11) : « Une feuille ne dépend d'aucun service extérieur (CDN,… » | `.claude/consignes/td.md` « Les deux supports » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R5 (25/11) : « Aucun numéro de séance ou de dossier hérité… » | `.claude/consignes/ecriture.md` « Les titres et les mots » | `.claude/consignes/detail/ecriture.md` « Les règles proposées par les Critiques » |
| R6 (25/11) : « Une ressource dont on retire une partie n'est… » | `.claude/consignes/exigence-de-qualite.md` « Reprendre et harmoniser » | `.claude/consignes/detail/exigence-de-qualite.md` « Les règles proposées par les Critiques » |
| R7 (25/11) : « Un chiffre ou une règle de droit a… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » ; `.claude/consignes/ecriture.md` « Les exemples » | `.claude/consignes/detail/ecriture.md` « Les règles proposées par les Critiques » |
| R8 (25/11) : « Une feuille à grille montre la grille à… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R9 (25/11) : « Chaque feuille de SNT nomme la capacité du… » | `.claude/consignes/td.md` « Le plan d'une feuille » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R10 (25/11) : « Jamais de saut de page entre une question… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R11 (25/11) : « Sur papier, la forme du sujet (chronogramme, tables,… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R12 (25/11) : « La correction accepte tout ce que la page… » | `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » ; `.claude/consignes/td.md` « La page en ligne » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R13 (25/11) : « Le SQL est corrigé par son résultat ;… » | `.claude/consignes/td.md` « La page en ligne » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R14 (25/11) : « Le PDF publié est ce que donne «… » | `.claude/consignes/td.md` « Les deux supports » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R15 (25/11) : « Aucune phrase d'écran n'est imprimée ; une réponse… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R16 (25/11) : « Le temps d'une feuille se calcule ; au-delà… » | `.claude/consignes/exigence-de-qualite.md` « La durée » | `.claude/consignes/detail/exigence-de-qualite.md` « Les règles proposées par les Critiques » |
| R17 (25/11) : « Une seule numérotation, la même sur papier et… » | `.claude/consignes/td.md` « Le plan d'une feuille » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R18 (25/11) : « Un dessin demandé a un cadre blanc à… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R19 (25/11) : « Ce qui n'est pas du code n'est pas… » | `.claude/consignes/design.md` « Le code affiché » | `.claude/consignes/detail/design.md` « Les règles proposées par les Critiques » |
| R20 (25/11) : « Trouve l'erreur » d'indentation : le retrait est… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/td.md` « La page en ligne » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| R21 (25/11) : « Tout message d'erreur cité est vérifié avec la… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » ; `.claude/consignes/exigence-de-qualite.md` « Les questions » | `.claude/consignes/detail/exigence-de-qualite.md` « Les règles proposées par les Critiques » |
| R22 (25/11) : « Une ressource remplacée est retirée, et sa fiche… » | `.claude/consignes/site.md` « Les fiches » | `.claude/consignes/detail/site.md` « Les règles proposées par les Critiques » |
| R23 (25/11) : « Sur téléphone, aucune ligne de code ne défile… » | `.claude/consignes/td.md` « La page en ligne » ; `.claude/consignes/design.md` « Le code affiché » | `.claude/consignes/detail/design.md` « Les règles proposées par les Critiques » |
| R24 (25/11) : « Contrôles : un savoir n'est noté qu'une fois… » | `.claude/consignes/controles.md` « Les questions et le barème » ; `.claude/consignes/controles.md` « Le corrigé et ce qui entoure le contrôle » | `.claude/consignes/detail/controles.md` « Les règles proposées par les Critiques » |
| R25 (1/12) : « aucune valeur d'exemple n'est une réponse. Une valeur… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/applications.md` « Les règles proposées par les Critiques » |
| R26 (1/12) : « un message ne dit que l'état vrai du… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » ; `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/applications.md` « Les règles proposées par les Critiques » |
| R27 (1/12) : « une réponse juste écrite autrement (une autre base,… » | `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » ; `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/applications.md` « Les règles proposées par les Critiques » |
| R28 (1/12) : « un retour ne tranche qu'entre des causes départagées.… » | `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » ; `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/applications.md` « Les règles proposées par les Critiques » |
| R29 (1/12) : « le contrôle R25 lit le texte réellement affiché… » | `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/applications.md` « Les règles proposées par les Critiques » |

## Les règles N1 à N17

| Numéro (date, premiers mots) | Résumé | Détail |
|---|---|---|
| N1 (30/11) : « liens complets dans un PDF » | `.claude/consignes/fiches.md` « Une page faite pour le papier » ; `.claude/consignes/ecriture.md` « Les liens et les adresses » | `.claude/consignes/detail/ecriture.md` « Les règles proposées par les Critiques » |
| N2 (30/11) : « une fiche de terminale dit les formes des… » | `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/fiches.md` « Les règles proposées par les Critiques » |
| N3 (30/11) : « ne jamais remplir en retirant verbe ou ligne… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| N4 (30/11) : « aucune colonne hors écran à 320 px » | `.claude/consignes/fiches.md` « La forme » ; `.claude/consignes/design.md` « Le code affiché » | `.claude/consignes/detail/design.md` « Les règles proposées par les Critiques » |
| N5 (30/11) : « une trace écrit de vrais appels » | `.claude/consignes/fiches.md` « Le contenu » | `.claude/consignes/detail/fiches.md` « Les règles proposées par les Critiques » |
| N6 (30/11) : « titre/objectif sans la réponse » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| N7 (30/11) : « feedback d'option fausse sans la bonne réponse » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| N8 (30/11) : « trouve l'erreur » au symptôme dépendant de l'entrée » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| N9 (30/11) : « première question ≤ 40 mots » | `.claude/consignes/quizz.md` « Les cours-quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| N10 (30/11) : « pas de même question dans deux quiz voisins » | `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| N11 (2/12) : « Un arbre qui est la réponse d'une question… » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| N12 (2/12) : « On raccourcit l'explication, jamais la question. » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| N13 (2/12) : « Pas vertical d'un arbre ≥ 40 (agrandi oui,… » | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/design.md` « Le dessin et l'univers » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| N14 (2/12) : « Toute question qui change fait monter `data-td-version`. » | `.claude/consignes/td.md` « La page en ligne » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| N15 (3/12) : « Une réponse n'est pas donnée par une consigne,… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » | `.claude/consignes/detail/exigence-de-qualite.md` « Les règles proposées par les Critiques » |
| N16 (3/12) : « L'exemple résolu précède sa question dans l'ordre de… » | `.claude/consignes/td.md` « Le plan d'une feuille » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |
| N17 (3/12) : « Une case se mesure sur l'écriture du corrigé. » | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Les règles proposées par les Critiques » |

## Les règles des Critiques du QCM Pronote des arbres (QCM-1 à QCM-9) et de la Critique T314 (QCM-10 et QCM-11)

| Numéro (date, premiers mots) | Résumé | Détail |
|---|---|---|
| QCM-1 (8/12) : « La bonne option n'est jamais l'option à part… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-2 (8/12) : « Dans une question « pire cas », «… » | `.claude/consignes/exigence-de-qualite.md` « Les questions » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-3 (8/12) : « Un retour qui affirme un chemin, un côté… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-4 (8/12) : « Le corrigé et la fiche ne décrivent que… » | `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-5 (8/12) : « Deux questions d'un même QCM ne réutilisent pas… » | `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-6 (8/12) : « Une option fausse n'est jamais une phrase vraie… » | `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-7 (8/12) : « Un retour ne dit « c'est juste »… » | `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » ; `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-8 (8/12) : « Un contrôle de règle s'essaie à l'envers sur… » | `.claude/consignes/exigence-de-qualite.md` « Regarder et essayer » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-9 (8/12) : « Dans un QCM à options-dessins, le corrigé donne… » | `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-10 (14/12) : « Une durée compte le travail, pas seulement la lecture… » | `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |
| QCM-11 (14/12) : « Un texte produit par un générateur se lit… » | `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Les règles proposées par les Critiques » |

## Les règles et décisions du 2 au 9/12 sans numéro

| Règle ou décision | Résumé | Détail |
|---|---|---|
| 8/12, titres : « tout ce qui est TD commence par TD, idem pour le reste, CC, etc. » ; « Plutôt TD : » | `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/site.md` « Le classement » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/ecriture.md` « Décisions, cas limites et exceptions » |
| 7/12 : « Quizz avec deux z partout » ; « QCM reste QCM » | `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Décisions, cas limites et exceptions » |
| 7/12 et 8/12, types « Quizz », « QCM Pronote », « Escape game » | `.claude/consignes/site.md` « Le classement » ; `.claude/consignes/quizz.md` « Les QCM Pronote » ; `.claude/consignes/quizz.md` « Les cours-quizz » ; `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/site.md` « Décisions, cas limites et exceptions » |
| 8/12, capacité : « tenir avec 40 élèves en simultané en rythme de croisière, et 100 si possible » | `.claude/consignes/applications.md` « La capacité » ; `.claude/consignes/quizz.md` « Les cours-quizz » | `.claude/consignes/detail/applications.md` « Décisions, cas limites et exceptions » |
| 8/12 : « tous les QCM Pronote s'autocorrigent, pas d'intervention enseignant » | `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Décisions, cas limites et exceptions » |
| 8/12 : « tous les QCM Pronote devraient démarrer par un slide… adressé à l'élève » | `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Décisions, cas limites et exceptions » |
| 8/12, clic : consignes des QCM Pronote au « tutoiement, comme les TD » | `.claude/consignes/quizz.md` « Les QCM Pronote » ; `.claude/consignes/ecriture.md` « La langue » | `.claude/consignes/detail/quizz.md` « Décisions, cas limites et exceptions » |
| 8/12, clic : le retour d'une réponse presque juste « dit ce qui est juste » | `.claude/consignes/quizz.md` « Les QCM Pronote » ; `.claude/consignes/exigence-de-qualite.md` « L'aide et les retours » | `.claude/consignes/detail/quizz.md` « Décisions, cas limites et exceptions » |
| 8/12, essais : « ce qui passe dans Pronote » | `.claude/consignes/quizz.md` « Les QCM Pronote » | `.claude/consignes/detail/quizz.md` « Décisions, cas limites et exceptions » |
| 2/12 et 7/12 : on remplit par des bonus ; le coffre marque les bonus | `.claude/consignes/td.md` « Le tronc et les bonus » ; `.claude/consignes/design.md` « Le dessin et l'univers » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 3/12 : fonctions récursives, « Le mieux serait qu'il y ait les deux » | `.claude/consignes/td.md` « Le tronc et les bonus » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 7/12 : code trop large à l'écran, « 3 mais éviter au maximum » | `.claude/consignes/td.md` « La page en ligne » ; `.claude/consignes/design.md` « Le code affiché » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 2/12 : un dessin agrandi, jamais déformé (« Agrandi, ça me va ») | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/design.md` « Le dessin et l'univers » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 8/12, 10:20 : « Finir en 30 min pour de vrai » | `.claude/consignes/td.md` « Le tronc et les bonus » ; `.claude/consignes/exigence-de-qualite.md` « La durée » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 2/12 : « en une phrase » = deux lignes ; recueil = feuilles bout à bout | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 1/12 : neuvième dépôt `escape-nsi` | `.claude/consignes/ecriture.md` « Les liens et les adresses » ; `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » | `.claude/consignes/detail/ecriture.md` « Décisions, cas limites et exceptions » |
| 1/12 : une vraie bombe, assumée, pour l'escape game seulement (clic de l'enseignant, noté par le chef d'orchestre) | `.claude/consignes/applications.md` « Les escape games (dépôt `babash/escape-nsi`) » ; `.claude/consignes/ecriture.md` « Les exemples » | `.claude/consignes/detail/applications.md` « Décisions, cas limites et exceptions » |
| 8/12 : le code d'un·e élève se crée à un seul endroit, la planque | `.claude/consignes/applications.md` « Le modèle commun » | `.claude/consignes/detail/applications.md` « Décisions, cas limites et exceptions » |
| 8/12, clic : le Panthéon de Lagon Arena, « exception assumée » | `.claude/consignes/applications.md` « Ni classement ni comparaison » | `.claude/consignes/detail/applications.md` « Décisions, cas limites et exceptions » |
| 7/12 : le dossier de travail est effacé sans prévenir ; journal et rapports dans le projet au fil de l'eau | `CLAUDE.md` « 4. Git » ; `.claude/consignes/publication.md` « Après la publication » | `.claude/consignes/detail/socle.md` « Décisions, cas limites et exceptions » |
| 7/12 : la tâche hebdomadaire « couche-tard » et sa todo list | `CLAUDE.md` « 3. Qui parle à qui, qui décide » | `.claude/consignes/detail/socle.md` « Décisions, cas limites et exceptions » |
| 8/12 : la refonte des consignes, « comme le GIEC » | `CLAUDE.md` « 2. Deux niveaux de lecture » | `.claude/consignes/detail/socle.md` « Décisions, cas limites et exceptions » |

## Les décisions des 14 et 15/12 (T372)

Source : `coordination/decisions-2026-12-15.md` du projet (17 réponses de l'enseignant ; la colonne « Réponse qui vaut » fait foi). Aucun numéro nouveau : les plages C, R, N et QCM ne changent pas.

| Règle ou décision | Résumé | Détail |
|---|---|---|
| 14 et 15/12 : durée de tout TD, « 30 min, 20 au barème » ; exception Golden Sac, feuille 1, « Garder (une séance) » | `.claude/consignes/td.md` « Le tronc et les bonus » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |
| 14 et 15/12 : impersonnel sur papier, « tu » en ligne ; le Calendrier tutoie ; les contrôles restent impersonnels | `.claude/consignes/td.md` « Le papier » ; `.claude/consignes/ecriture.md` « La langue » ; `.claude/consignes/controles.md` « La forme » ; `.claude/consignes/applications.md` « Le modèle commun » | `.claude/consignes/detail/ecriture.md` « Décisions, cas limites et exceptions » |
| 14 et 15/12, titres : « QCM Pronote : … » ; « Fiche : … » ; cours-quizz : « Bibliothèque seulement » | `.claude/consignes/ecriture.md` « Les titres et les mots » ; `.claude/consignes/quizz.md` « Pour tous les quizz » ; `.claude/consignes/site.md` « Le classement » ; `.claude/consignes/fiches.md` « La forme » | `.claude/consignes/detail/ecriture.md` « Décisions, cas limites et exceptions » |
| 15/12 : QCM « Bases 2 et 16 », « Le condenser » ; ouverture du QCM des listes, « tableaux (les listes de Python) » | `.claude/consignes/quizz.md` « Pour tous les quizz » | `.claude/consignes/detail/quizz.md` « Les décisions des 14 et 15/12 » |
| 14 et 15/12 : recherche par notions, « Publier telle quelle » ; pastilles sans ressource en pointillés ; étiquette « Quizz » dans les rubriques | `.claude/consignes/site.md` « La recherche » ; `.claude/consignes/site.md` « Le classement » | `.claude/consignes/detail/site.md` « Décisions, cas limites et exceptions » |
| 14 et 15/12 : liens de la licence et de « Code source » rétablis dans les PDF des TD | `.claude/consignes/design.md` « Le moteur » ; `.claude/consignes/ecriture.md` « Les liens et les adresses » | `.claude/consignes/detail/design.md` « Décisions, cas limites et exceptions » |
| 15/12 : « sur la copie », « Oui, retirer partout » ; TD des arbres, question 55 et « hauteur 1 » (confirmations) ; graphes, feuille 2, question 15, « Indiquer, parmi… » (appliquée le 15/12) | `.claude/consignes/td.md` « Le papier » | `.claude/consignes/detail/td.md` « Décisions, cas limites et exceptions » |

## Ce qui ne bouge pas

- Dans le projet : `coordination/philosophie-educative.md` (les règles de conception 1 à 22), `coordination/decisions.md`, `coordination/gout-de-l-enseignant.md` (le portrait, traits P, 2de, 1re, Tle), `coordination/critiques-enseignant.md` (le registre, regroupé par thème par la refonte ; `critiques-enseignant-suite.md` y est fondu).
- Dans le dépôt : `docs/pedagogie/`, `charte/gabarit-td/LISEZMOI.md`, `docs/GARDIEN.md`, `supabase/LISEZMOI.md` : modes d'emploi tenus par leur rôle ; ils renvoient encore à d'anciens paragraphes de `CLAUDE.md` (liste des phrases à changer : `coordination/refonte-des-consignes.md` du projet).
