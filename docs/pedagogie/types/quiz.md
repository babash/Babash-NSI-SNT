# Le QCM Pronote

*Des questions à choix unique, avec une explication pour chaque réponse. Retour aux [types de ressources](../types-de-ressources.md).*

**En bref.** Un QCM Pronote est un QCM court, importé dans Pronote, pour installer des automatismes ou faire un diagnostic. Sa force est dans ses mauvaises réponses : chacune vient d'une erreur typique des élèves, et chacune a son explication. Ces règles viennent du « Générateur de Quizz Pronote » de l'auteur (sa règle 22).

## À quoi ça sert

- **Installer des automatismes** par un travail court et régulier, faisable sur téléphone.
- **Diagnostiquer** : la mauvaise réponse choisie dit quelle erreur l'élève fait.
- **Donner un retour tout de suite**, qui explique comment raisonner, sans rien corriger à la main.

## Comment s'en servir en classe

1. **Importe le fichier dans Pronote** : le quizz est au format XML Moodle, celui que Pronote lit. Dans le client Pronote : clic droit dans la liste des QCM, « Importer des QCM », « Depuis des fichiers XML ». Le mode d'emploi complet est dans [qcm/LISEZMOI.md](../../../qcm/LISEZMOI.md).
2. **En rituel de début de séance.** En SNT, l'auteur commence par un quizz noté d'une vingtaine de minutes ; en NSI, le quizz ouvre le temps de lancement.
3. **À la maison**, en entraînement : c'est un des engagements que l'élève peut choisir en fin de séance.
4. **Reviens sur les erreurs les plus choisies** : elles disent ce qu'il faut reprendre.

## Les règles fondamentales

### Avant d'écrire : la note de cadrage

Une note de cadrage décrit le quizz : ses objectifs d'apprentissage, son découpage (nombre, type et nom des questions), son périmètre technique, ses contextes locaux. **L'enseignant la valide avant toute génération.** Elle reste la référence du quizz ; un changement notable se valide de nouveau.

### Les questions

| La règle | Pourquoi |
|---|---|
| **Des questions à choix unique, à 4 options** : une juste, trois fausses | C'est le format de base retenu par l'auteur ; les autres types servent à varier |
| **Chaque mauvaise réponse vient d'une erreur typique** des élèves | C'est « l'ingénierie de l'erreur » : la réponse choisie révèle le raisonnement |
| **De l'analyse de code** (Python, SQL) **et de la recherche d'erreur**, de préférence | On fait travailler le raisonnement, pas la mémoire seule |
| **« Trouve l'erreur » : toujours le message d'erreur réel** (celui de Python, ou de SQLite pour le SQL), avec la coloration syntaxique | Lire une erreur s'apprend |
| **Un feedback pour chaque option** : bienveillant, il explique l'erreur, ou consolide l'automatisme pour la bonne réponse | Un retour sur la démarche vaut mieux qu'un simple « faux » |
| **L'objectif affiché au début de chaque question**, et un nom de question choisi avec soin | L'élève sait ce qu'on vérifie |
| **Un peu de variété, avec mesure** : association par paires, réponse numérique simple, réponse courte de 1 à 3 mots avec ses variantes d'orthographe | Varier sans piéger sur la saisie |
| **Des contextes d'aujourd'hui et de Mayotte**, sans cliché ; des illustrations dessinées dans le fichier (SVG) | [Règles universelles](../regles-universelles.md#25-des-exemples-connus-à-mayotte-sans-cliché) |
| **Un français sans anglicisme** ; le terme technique anglais est expliqué | Le français est une langue seconde pour beaucoup |
| **Aucune question de genre**, aucune étiquette ni norme de genre | Décision de l'auteur du 20 novembre 2026 |
| **Des consignes et des retours au tutoiement**, comme dans la page en ligne d'un TD (« Écris un nombre. », « Coche toutes les bonnes réponses, et seulement elles. ») | Décision de l'auteur du 8 décembre 2026 ; [Le ton](../regles-universelles.md#22-le-ton--le-tutoiement-en-ligne-limpersonnel-sur-la-feuille-dun-td-et-dans-un-contrôle) |
| **Un texte d'ouverture adressé à l'élève** : à quoi sert le QCM, ses notions, le nombre de questions et la durée, comment on répond, un mot de mise en confiance, sans aucune réponse ; en tête de la question 1 (40 mots au plus) et dans la consigne du devoir (60 mots au plus) | Décision de l'auteur du 8 décembre 2026 ; Pronote retire l'écran sans question |
| **Tout se corrige seul**, sans intervention de l'enseignant·e : chaque type de question est noté par Pronote | Décision de l'auteur du 8 décembre 2026 |
| **Le retour d'une réponse presque juste dit d'abord ce qui est juste, puis pose une question** sur le seul pas fautif, sans donner la réponse ; il ne dit « c'est juste » que si c'est vrai pour toutes les causes possibles de l'erreur | Décision de l'auteur du 8 décembre 2026, et règle du chef d'orchestre du même jour, par délégation |
| **Une durée annoncée tenable** : le temps d'un·e élève moyen·ne, calculé question par question, multiplié par 1,5, plus la lecture des retours (le QCM de révision des arbres : 18 questions, 35 minutes, au choix de l'auteur le 8 décembre 2026) | L'auteur, 8 décembre 2026 : « Compte que mes élèves sont 1,5 fois plus lents que ce que tu penses » |

### La bonne réponse ne se devine pas

- Elle n'est **jamais mise en avant** : ni gras, ni formulation à part.
- Elle est **placée sans motif**, de façon équilibrée entre les quatre positions.

### Le fichier

- Le **format XML Moodle** de Pronote, avec **toutes les balises obligatoires** de chaque type de question. Leur oubli est la première cause d'échec à l'import.
- Les **caractères spéciaux** sont gérés.
- Le **code est coloré**, de la même façon dans tout le quizz, et reste lisible sur un écran peu contrasté.
- **Seulement des formes que Pronote accepte** : celles de ses propres exports, et celles que les essais de l'auteur ont vues passer le 8 décembre 2026 (des arbres en SVG dans l'énoncé ou à la place des options, des retours par valeur fausse et par choix de liste ; le QCM des arbres entier s'importe). Un dessin dans un retour fait échouer l'import, et une seule forme refusée peut faire disparaître tout le QCM, sans message. Le tableau à jour est dans [qcm/LISEZMOI.md](../../../qcm/LISEZMOI.md), à « Ce qui passe dans Pronote ».

### Avant de livrer, et après

- **Tout est vérifié** : chaque question, chaque option, chaque extrait de code est exécuté.
- **Réviser un quizz existant ne touche que la forme** (la clarté, la typographie, les feedbacks, la conformité du fichier), **jamais le fond** : ce qui est demandé, la bonne réponse, les mauvaises réponses, le barème. Seule exception, décidée par l'enseignant le 15 décembre 2026 : le QCM Pronote « Écrire un entier en base 2 et en base 16 », condensé (« Le condenser ») ; ses options fausses ont encore été revues le 21 décembre 2026, avec l'accord du chef d'orchestre, à qui l'enseignant a délégué les QCM Pronote.

## Un exemple du site

Dix-sept QCM Pronote sont publiés (dossier `qcm/`) ; chacun a sa fiche dans la bibliothèque, avec l'aperçu élève, le corrigé enseignant·e et le fichier à importer. Depuis le 14 décembre 2026, ces fiches portent le type « QCM Pronote », seul (« QCM reste QCM », décision de l'enseignant du 7 décembre 2026) : le filtre « Type » de la bibliothèque les réunit, et la recherche « QCM » les trouve tous. Le QCM des arbres est aussi dans l'onglet NSI Terminale, aux arbres binaires et aux arbres binaires de recherche. Le plus complet est le **[QCM de révision des arbres](https://babash.github.io/Babash-NSI-SNT/bibliotheque/?r=qcm-nsit-arbres-revision)** (terminale, 8 décembre 2026) : des arbres dessinés, six façons de répondre, un retour par option et par valeur fausse typique (sauf l'association, dont les retours ne sont pas essayés à ce jour), un texte d'ouverture, et un corrigé qui donne l'erreur visée par chaque distracteur des choix uniques et par chaque dessin. Les cours-quizz de QuizzNSI, comme **[« Piles et files »](https://babash.github.io/Babash-NSI-SNT/bibliotheque/?r=quizznsi-piles-files)**, montrent les mêmes règles en classe : chaque question a son objectif, quatre options tirées d'erreurs fréquentes, et un feedback par option.

## Où on en est

Les 17 QCM Pronote ont leur texte d'ouverture (en tête de la question 1 et dans la consigne du devoir), leur nom « QCM Pronote : … » (décisions du 8 décembre 2026) et la mention « conçu avec l'aide de l'IA » au pied de leurs aperçus et de leurs corrigés, comme sur toutes les pages du site : les 16 premiers, publiés le 20 novembre 2026, les ont reçus le 14 décembre 2026, avec un bloc pour l'enseignant·e (notions, programme, moment conseillé, durée calculée, barème) en tête du fichier et du corrigé ; rien d'autre n'a changé ce jour-là dans leurs questions. L'import de cette version avec ouverture reste à essayer dans Pronote : les fichiers d'avant le 14 décembre s'importaient (essais de l'auteur, 8 décembre 2026), et l'ouverture a la même forme que celle du QCM des arbres, qui s'importe. Depuis le 14 décembre 2026 (T342), leurs consignes tutoient aussi, comme les TD : les 19 consignes encore à l'infinitif, dans 4 QCM (bases 2 et 16, ligne de commande, types et expressions, listes), sont passées à l'impératif (« Coche… », « Écris… », « Complète… »), seul le verbe changeant ; les lignes « Objectif : » restent à l'infinitif, et les questions « Qu'affiche ce programme ? », impersonnelles, comme au bac. Le barème de 4 QCM (bases 2 et 16, ligne de commande, types et expressions, arbres) dit que la notation des textes à trous et des associations reste à essayer dans Pronote. À l'impression, chaque corrigé choisit ses sauts de page pour remplir les pages A4 (texte à 10,5 pt, deux options côte à côte quand elles tiennent). Le 15 décembre 2026, à la demande de l'enseignant, le QCM « Écrire un entier en base 2 et en base 16 » est condensé : 12 questions et 20 minutes au lieu de 21 questions et 45 minutes ; les 9 questions retirées restent dans sa source ; 20 retours d'options fausses, 3 objectifs et 5 options sont revus, et une case fausse de ses deux choix multiples retire des points, comme dans le QCM des arbres ; l'import de cette version reste à essayer dans Pronote. Le même jour, l'ouverture du QCM des listes devient « Où en es-tu sur les tableaux (les listes de Python) ? ». Le 21 décembre 2026, ce QCM « Écrire un entier en base 2 et en base 16 » passe en version 2.1, sans changer le nombre, l'ordre ni les bonnes réponses de ses questions : les retours des options « 910 » et « 9G » de la question 8 nomment l'erreur puis posent une question, sans donner la fin du raisonnement ; dans les questions 9 et 10, quatre options fausses qui ne venaient d'aucune erreur typique (128 ; 8829, 8892 et 2898, des permutations de 2988) laissent la place à des erreurs typiques (65 536 ; des poids lus à l'envers, 3243 ; les valeurs des chiffres écrites à la suite, 111012 ; les poids de la base 10, 1212) ; son barème et celui du QCM des arbres (version 1.2) disent que la notation des choix multiples suit le réglage de Pronote (tout ou rien : à essayer). L'import de la version 2.1 reste à essayer dans Pronote. Il est prévu d'en avoir pour chaque chapitre.
