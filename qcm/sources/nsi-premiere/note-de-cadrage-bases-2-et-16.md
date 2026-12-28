# Note de cadrage : condenser le QCM Pronote « Bases 2 et 16 » (T375)

Atelier des quizz, 15/12/2026. QCM : `qcm/nsi-premiere/nsi1-bases-2-et-16.xml` (source : `qcm/sources/nsi-premiere/nsi1-bases-2-et-16.json`), même identifiant, même fichier.

**La décision** : « Condense-le » (enseignant, 14/12, écrit), confirmé au clic le 15/12 : « Le condenser ». Un seul QCM, plus court ; ni gardé tel quel, ni coupé en deux. La révision touche ici au fond, par sa décision (exception à « la révision d'un quizz existant ne touche que la forme »). La note est validée par le chef d'orchestre, par délégation, si elle tient les critères de la tâche.

**Les critères** (tâche T375) : 30 minutes au plus pour un·e élève (barème × 1,5 compris) ; 12 à 14 questions ; progressif, les premières réussies par tous ; une notion par question ; des façons de répondre variées, toutes corrigées seules par Pronote ; aucun piège ; une réponse à taper seulement là où Pronote accepte seul toutes les écritures justes raisonnables ; aucune forme qui n'a pas été importée avec succès ; les questions gardées ne changent pas, sauf ce que la note dit.

## 1. Ce que le QCM évalue

Programme de première (2019), « Représentation des données : types et valeurs de base », ligne « Écriture d'un entier positif dans une base b ⩾ 2 » (identifiant `nsi-1re-2019.types-de-base.entiers-base-b`) : écrire un entier positif en base 2 et en base 16, passer d'une base à l'autre.

Après le condensé, le QCM vérifie que l'élève sait :
1. reconnaître une base à ses chiffres (2, 10, 16), et les préfixes `0b` et `0x` de Python ;
2. lire la structure de l'écriture hexadécimale : un chiffre hexadécimal = 4 bits ; les poids 1, 16, 256… ; compter en base 16 (la retenue) ; 2 chiffres hexadécimaux = 256 valeurs (un octet) ;
3. passer d'une base à l'autre à la main : hexadécimal vers décimal, décimal vers hexadécimal (une couleur RVB), hexadécimal vers binaire et décimal (un même nombre dans trois bases).

Le passage binaire ↔ décimal (écrire 7, 150, 200 sur 8 bits, lire un octet) est l'objet du QCM voisin « Binaire et architecture » (questions 1 à 9) : il n'est pas reposé ici (N10 : deux quizz voisins ne posent pas la même question).

Notions du référentiel : `donnees.binaire` (Écriture binaire et hexadécimale), `donnees.image.couleur` (Codage des couleurs). `prog.fonction` (Fonction) sort : les deux questions qui la travaillaient (compléter une fonction, remettre ses lignes en ordre) sont retirées.

## 2. Les 21 questions, classées

Temps : `qcm/outils/duree_qcm.py --detail nsi1-bases-2-et-16` (base d'un·e élève moyen·ne, puis × 1,5). « Étapes » : le champ `calcul` de la source (15 s par étape).

| N° | Id | Ce qu'elle vérifie | Type | Base | × 1,5 | Défauts connus, recouvrements | Décision |
|---|---|---|---|---|---|---|---|
| 1 | q01 | la base de chaque numération (2, 10, 16) | association, 3 paires | 0,63 | 0,95 | aucun ; la plus simple, réussie par tous | **gardée** (n° 1) |
| 2 | q02 | 10111 lisible en base 2, 10 et 16 | choix multiple, 3 cases toutes justes | 0,75 | 1,12 | même notion que q03 (« dans quelles bases lire… ») ; toutes les cases sont justes : elle ne distingue rien que q03 ne distingue | **retirée** (redite de q03) |
| 3 | q03 | écarter la base 2 quand un chiffre 3 apparaît ; un nombre hexadécimal n'a pas toujours de lettre | choix multiple, 3 cases | 0,75 | 1,12 | aucun | **gardée** (n° 3) |
| 4 | q04 | une lettre A impose la base 16 | QCU | 0,53 | 0,80 | aucun | **gardée** (n° 2) |
| 5 | q05 | les préfixes `0b` et `0x` de Python | QCU, 2 lignes de code | 0,75 | 1,12 | aucun | **gardée** (n° 4) |
| 6 | q06 | la fonction native `hex()` | QCU | 0,52 | 0,78 | souvenir, mais court ; le seul lien avec Python une fois q16 et q17 retirées | **gardée** (n° 5) |
| 7 | q07 | 0xBAC en décimal (lettres, 3 chiffres) | QCU | 1,19 → 1,44 | 1,78 → 2,16 | Critique T314 : sous-comptée (39 s avant T317, 71 s depuis ; son estimation : 75 s) : étapes recomptées, 3 → 4 (deux produits, deux additions) | **gardée** (n° 10) |
| 8 | q08 | 0x1984 en décimal (sans lettre, 4 chiffres) | QCU | 1,45 | 2,18 | même savoir-faire que q07, plus calculatoire ; « un nombre hexadécimal n'a pas toujours de lettre » est déjà dans q03 | **retirée** (redite de q07, plus calculatoire) |
| 9 | q09 | A340 en binaire, chiffre par chiffre | réponse courte (16 bits à taper) | 1,12 | 1,67 | Critique T314 : refuse « 10100011 01000000 » (par octets), juste ; 16 chiffres à taper sur un téléphone ; le même savoir-faire est dans q13 (option binaire) et q10 | **retirée** (saisie fragile, redite de q13) |
| 10 | q10 | un chiffre hexadécimal s'écrit sur 4 bits | nombre à saisir (4) | 0,70 | 1,05 | aucun : une seule écriture raisonnable, « 4 » | **gardée** (n° 6) |
| 11 | q11 | 1, 10, 100… en base 16 sont les puissances de 16 (les poids) | QCU | 0,65 | 0,97 | aucun ; prépare q07 | **gardée** (n° 7) |
| 12 | q12 | compter en base 16 : le suivant de 9F (retenue) | QCU | 0,42 | 0,63 | aucun | **gardée** (n° 8) |
| 13 | q13 | un même nombre (F16) en décimal et en binaire | choix multiple, 5 cases | 1,55 → 2,05 | 2,33 → 3,08 | étapes recomptées, 3 → 5 (un produit et deux additions pour 3862, puis deux groupes de 4 bits à comparer) ; Critique T314 : 100 s estimées, 123 s au barème | **gardée** (n° 12, la synthèse) |
| 14 | q14 | 2 chiffres hexadécimaux = 256 valeurs (un octet) | QCU | 0,48 | 0,72 | aucun | **gardée** (n° 9) |
| 15 | q15 | décimal vers hexadécimal : la couleur (0, 86, 27) | QCU | 1,18 | 1,77 | aucun ; le seul passage décimal → hexadécimal qui reste | **gardée** (n° 11) |
| 16 | q16 | compléter `dec_vers_hex` (quotient, reste, chaîne HEX) | texte à trous à taper, 6 cases | 2,02 | 3,02 | Critique T314 : refuse `HEX[q] + HEX[r]` écrit autrement (espaces) ; cases à taper dans du code : affichage et notation jamais regardés dans Pronote (« à essayer ») | **retirée** (saisie fragile, forme non confirmée) |
| 17 | q17 | remettre en ordre les 11 lignes de `hex_vers_dec` | association, 11 paires | 2,35 | 3,52 | la plus longue des questions à cliquer : 11 listes de numéros sur un téléphone ; porte sur l'écriture d'une fonction plus que sur les bases | **retirée** (longue, hors du cœur) |
| 18 | q18 | lire 0xe9383f comme trois composantes RVB | réponse courte (3 nombres) | 1,25 | 1,88 | 4 écritures acceptées ; « 233 ; 56 ; 63 », « 233 56 63 », « 233,56 ,63 » refusées, toutes justes | **retirée** (saisie fragile) |
| 19 | q19 | 0xe9383f lu comme un seul nombre (15284287) | nombre à saisir (8 chiffres) | 1,78 | 2,68 | la plus calculatoire des questions de conversion (multiplications par 65 536) ; « 15 284 287 » écrit avec des espaces : refus probable | **retirée** (calculatoire, saisie fragile) |
| 20 | q20 | divisions successives de 44933 par 16 | texte à trous à taper, 5 cases | 2,45 | 3,68 | cases à taper : affichage et notation jamais regardés dans Pronote ; « af85 », « 0xAF85 » : acceptation non sûre | **retirée** (calculatoire, forme non confirmée) |
| 21 | q21 | FAC03 en puissances de 16, et sa valeur | texte à trous à taper, 6 cases | 3,05 | 4,57 | la plus calculatoire du QCM ; Critique T314 : refuse « 1 027 075 » ; forme non confirmée | **retirée** (la plus calculatoire, saisie fragile) |

Les 12 consignes passées au tutoiement le 14/12 (T342) restent telles quelles dans les questions gardées (« Associe… », « Coche toutes les bonnes réponses. », « Réponds par un nombre. »).

## 3. Le choix

**12 questions gardées, 9 retirées.** Dans les questions gardées, rien ne change de ce qui est demandé : énoncés, options, bonnes réponses et barème restent ceux de la version publiée. Seuls changent 17 retours d'options fausses, qui donnaient la bonne réponse (§ 3 bis). Aucune écriture juste n'est ajoutée aux réponses acceptées : la seule réponse à taper qui reste (q10, « 4 ») n'a qu'une écriture raisonnable.

**L'ordre**, du plus sûr au plus riche (les numéros de la version publiée entre parenthèses) :

| Nouveau n° | Question | Pourquoi là |
|---|---|---|
| 1 | Les bases (1) | réussie par tous, sous l'ouverture |
| 2 | 10A11 (4) | un seul choix, une seule idée : la lettre |
| 3 | 10113 (3) | la même idée à l'envers (un chiffre interdit), en choix multiple |
| 4 | Les préfixes 0b et 0x (5) | lire un nombre écrit en Python |
| 5 | `hex()` (6) | la fonction qui écrit en base 16 |
| 6 | 4 bits par chiffre (10) | la structure : le lien entre base 2 et base 16 |
| 7 | Les puissances de 16 (11) | les poids, avant de convertir |
| 8 | Le suivant de 9F (12) | compter, la retenue |
| 9 | 256 valeurs (14) | deux chiffres, un octet |
| 10 | 0xBAC en décimal (7) | première conversion à la main |
| 11 | La couleur (0, 86, 27) (15) | la conversion dans l'autre sens |
| 12 | F16 en trois bases (13) | la synthèse : décimal et binaire à la fois |

Les cinq premières se font sans calcul ; les calculs (deux à quatre étapes) viennent à la fin, un par question.

**Les façons de répondre** : 8 choix uniques, 2 choix multiples, 1 association, 1 nombre à saisir. Toutes ces formes figurent dans les fichiers importés avec succès le 8/12 (choix unique, multiple, association, nombre : essais 00 et 04, et le QCM des arbres). Les trois textes à trous à taper (q16, q20, q21) et les deux réponses courtes (q09, q18), dont l'acceptation par Pronote n'est pas sûre, sont tous retirés.

**La place des bonnes réponses** : chaque choix unique garde la lettre qu'il a dans la version publiée (réglage `positions` : BDCDCBAA, contrôlé : équilibré, sans série de trois, sans période). Le fichier de chaque question gardée est donc identique, à l'octet, à celui de `main`, hors les retours du § 3 bis et l'ouverture de la question 1 (nombre de questions et durée à jour) : `qcm/outils/controler_condense.py` le prouve.

**La durée** : base 10,1 minutes ; × 1,5 = 15,15 ; + 12 retours (3) ; + ouverture (0,5) = 18,65, soit **20 minutes environ** (après T379 : base 10,3 ; × 1,5 = 15,4 ; + 3 + 0,5 = 18,9 ; toujours 20 minutes) (avant : 21 questions, 45 minutes). Sous la cible de 30 minutes : la question la plus calculatoire (q13) prend 3,1 minutes, × 1,5 compris.

**Ce qui change autour des questions** (forme, pour que tout dise vrai) :
- ouverture : « 12 questions, 20 minutes environ : tu cliques, coches, tapes ou relies. » (les façons de répondre sont tirées des types : elles ne changent pas) ; accroche, « Ce QCM t'entraîne… » et « Tu vérifies… » inchangés (toujours vrais : les conversions de nombres et d'une couleur restent) ;
- bloc pour l'enseignant·e : 12 questions et leurs types, 20 minutes, barème « 1 point par question, 12 points » (notation de l'association : à essayer), notions sans « Fonction », version 2.0 du 15/12 ;
- source : objectifs et progression réécrits sur les 12 questions ; notion `prog.fonction` retirée ; les 9 questions retirées restent entières dans la source (réglage `questions_retirees`), avec leur raison dans `retirees` ;
- `duree_qcm.py` : étapes de calcul de q07 (3 → 4) et de q13 (3 → 5) recomptées ; la durée de la version publiée reste 45 minutes avec ce recompte.

## 3 bis. Les retours réécrits (ajouté pendant le temps 2, avant toute publication)

En relisant les 12 questions gardées contre les règles de la tâche (« un retour dit ce qui est juste, ne donne pas la réponse, et reste vrai pour toutes les causes de la valeur fausse » ; N7 ; QCM-7), 17 retours d'options fausses donnaient la bonne réponse (« 2988 », « soit 1B », « la base 16 »), ou la fin du calcul (« 2816 + 160 + 12 »). Ils sont réécrits : l'erreur nommée, puis une question d'enseignant·e. Ce qu'ils expliquent ne change pas ; les retours des bonnes options, et les autres retours, ne changent pas. Liste exacte (champ `retours_t375` de la source) :

| Question | Option | Avant | Après |
|---|---|---|---|
| q04 | Base 10 | La base 10 n'a que les chiffres 0 à 9. La lettre A est un chiffre de la base 16, qui vaut 10. | La base 10 n'a que les chiffres 0 à 9 : la lettre A n'y existe pas. Dans quelle base des lettres servent-elles de chiffres ? |
| q05 | a en base 16, b en base 2 | C'est l'inverse : le b de 0b vient de binary (binaire), le x de 0x vient de hexadecimal. | Regarde la lettre de chaque préfixe : le b de 0b vient de binary (binaire, en anglais), le x de 0x vient de hexadecimal. Quelle base annonce chacun ? |
| q05 | a et b en base 2 | Les chiffres sont les mêmes, mais les préfixes diffèrent : 0x annonce la base 16. | Les chiffres sont les mêmes, mais les préfixes diffèrent : 0b et 0x n'annoncent pas la même base. Que veut dire le x de 0x ? |
| q05 | a et b en base 10 | Les préfixes servent justement à dire que le nombre n'est pas en base 10 : 0b pour la base 2, 0x pour la base 16. | Les préfixes servent justement à dire que le nombre n'est pas écrit en base 10. Que veulent dire le b de 0b et le x de 0x ? |
| q11 | les puissances de 2 | C'est vrai en base 2 : 1, 10, 100 y valent 1, 2, 4. En base 16, chaque zéro ajouté multiplie par 16. | C'est vrai en base 2 : 1, 10, 100 y valent 1, 2, 4, car chaque zéro ajouté multiplie par 2. En base 16, par combien multiplie un zéro ajouté ? |
| q11 | les puissances de 8 | Ce serait le cas en base 8. En base 16, 10 vaut 16, 100 vaut 16² = 256. | Ce serait le cas en base 8, où 10 vaut 8. En base 16, combien vaut 10 ? Et 100 ? |
| q11 | les puissances de 10 | C'est vrai en base 10. En base 16, chaque position vaut 16 fois la précédente. | C'est vrai en base 10, où chaque position vaut 10 fois la précédente. Et en base 16, combien de fois ? |
| q14 | 16 | 16, c'est avec un seul chiffre. Avec deux, chaque chiffre a 16 valeurs : 16 × 16. | 16, c'est avec un seul chiffre. Avec deux, chaque valeur du premier chiffre se combine avec chaque valeur du second : faut-il additionner ou multiplier ? |
| q14 | 128 | 128 = 2⁷, ce serait avec 7 bits. Deux chiffres hexadécimaux font 8 bits : 2⁸ = 256. | 128 = 2⁷, ce serait avec 7 bits. Combien de bits font deux chiffres hexadécimaux ? |
| q07 | 8829 | 8829 ne vient pas du calcul. B est le chiffre de gauche, de poids 256 : B × 256 + A × 16 + C = 2816 + 160 + 12. | 8829 ne vient pas de ce calcul. Le chiffre de gauche a le plus grand poids : quel est le poids de B, de A, de C ? Écris la valeur de chaque chiffre, puis fais la somme des produits. |
| q07 | 8892 | 8892, ce sont les chiffres du bon résultat, 2988, écrits dans l'ordre inverse. Vérifie : B = 11, A = 10, C = 12, et les poids 256, 16, 1. | Vérifie d'abord la valeur de chaque chiffre (B = 11, A = 10, C = 12), puis les poids, de droite à gauche : 1, 16, 256. Calcule chaque produit au brouillon, puis la somme. |
| q07 | 2898 | Presque : les chiffres sont bons, mais deux sont inversés. Refais l'addition : 2816 + 160 + 12. | 2898 est proche, mais ce n'est pas la somme exacte. Écris au brouillon B × 256, A × 16 et C, puis pose l'addition en colonnes. |
| q15 | (0, 134, 1B) | 134 est l'écriture décimale de 0x86 : tu as converti dans le mauvais sens. 86 en décimal vaut 5 × 16 + 6, soit 56. | Deux composantes sur trois sont justes. Mais 134 est l'écriture décimale de 0x86 : pour le vert, tu as converti dans le mauvais sens. Pars de 86, en décimal : combien de fois 16, et quel reste ? |
| q15 | (0, 56, 39) | 56 est juste, mais 39 est l'écriture décimale de 0x27. 27 en décimal vaut 1 × 16 + 11, soit 1B. | Deux composantes sur trois sont justes. Mais 39 est l'écriture décimale de 0x27 : pour le bleu, tu as converti dans le mauvais sens. Pars de 27, en décimal : combien de fois 16, et quel reste ? Écris le reste avec un chiffre hexadécimal. |
| q13 | 3937 (en décimal) | 3937 vaut F61 en hexadécimal : les deux derniers chiffres de F16 sont échangés. F16 vaut F × 256 + 1 × 16 + 6. | 3937 vaut F61 en hexadécimal : les deux derniers chiffres de F16 sont échangés. Lis F16 de droite à gauche : quel est le poids de 6 ? de 1 ? de F ? |
| q13 | 111101100001 (en binaire) | C'est l'écriture binaire de F61 : les groupes 0001 et 0110 sont inversés. | C'est l'écriture binaire de F61 : deux groupes de 4 bits sont dans le mauvais ordre. Écris les 4 bits de chaque chiffre de F16, dans l'ordre des chiffres. |
| q13 | 160 (en décimal) | 160 vaut A0 en hexadécimal. F16 est bien plus grand : F × 256 dépasse déjà 3800. | 160 vaut A0 en hexadécimal. F16 a trois chiffres, et F, le plus grand chiffre hexadécimal, a le poids 256 : F16 est bien plus grand que 160. |

Contrôles : le script de calcul (`nsi1-bases-2-et-16-calculs.py`, lancé par `verifier_qcm.py`) recalcule chaque bonne réponse, chaque option qui vient d'une erreur programmée et chaque nombre écrit dans un retour, et refuse un retour d'option fausse qui contient une bonne réponse.

**Correction (T379, Critique T376, I1).** Cette version de la note affirmait ici que « Deux composantes sur trois sont justes » (q15) ne désignait pas la bonne case. C'était faux : elle ne regardait que la première phrase. Le retour disait aussi quelle composante était fausse ; l'élève savait alors lesquelles étaient justes, et il ne restait qu'une option. De même, « 2898 est proche » (q07) désignait 2988, la seule option proche. Ces retours, et quatre autres, sont repris au § 7.

## 4. Les questions retirées ne sont pas perdues

Gardées entières dans la source (`questions` + réglage `questions_retirees`), elles peuvent nourrir un cours-quizz de révision (QuizzNSI) ou une banque du Calendrier :

| Id | Contenu | Pour |
|---|---|---|
| q02 | 10111 lisible dans trois bases | cours-quizz (choix multiple) |
| q08 | 0x1984 en décimal | Calendrier (une conversion par jour) |
| q09 | A340 en binaire, chiffre par chiffre | Calendrier, ou cours-quizz en choix unique |
| q16 | compléter `dec_vers_hex` | TD ou TP (éditeur de code, tests exécutés) |
| q17 | remettre en ordre `hex_vers_dec` | cours-quizz (type « puzzle ») |
| q18 | 0xe9383f en trois composantes | Calendrier (trois cases, une par composante) |
| q19 | 0xe9383f comme un seul nombre | Calendrier ou TD (« Pour aller plus loin ») |
| q20 | divisions successives de 44933 | TD (exemple résolu, puis à refaire) |
| q21 | FAC03 en puissances de 16 | TD (méthode du développement) |

## 5. L'autre coupe, écartée

13 questions, 25 minutes : la même, plus q17 (remettre en ordre la fonction `hex_vers_dec`), pour garder un lien avec la programmation. Écartée : c'est la plus longue des questions à cliquer (11 listes), elle porte sur l'écriture d'une fonction plus que sur les bases, et la coupe à 12 est la plus prudente pour l'élève (20 minutes annoncées, tenables par un·e élève lent·e).

## 6. Les contrôles avant de rendre

`construire_qcm.py` ; `verifier_qcm.py` (17 QCM, 0 erreur) ; `essais_a_l_envers.py` (0 essai raté ; l'essai « trous à taper annoncés à listes » se fait sur la version complète du QCM, puisque le QCM condensé n'a plus de trous) ; `duree_qcm.py` ; chaque réponse et chaque nombre d'un retour des 12 questions recalculés par exécution (les vérifications de la source, `python3 -I`) ; XML bien formé ; les 15 autres XML identiques à `main` ; aperçu à 320 px et corrigé imprimé regardés ; `caracteres.py`, `sensibles.py`.

## 7. Corrections après la Critique T376 (T379, 15/12)

Verdict de la Critique T376 : « à corriger » (1 bloquant, 4 importants). La révision touche au fond par décision de l'enseignant (« Condense-le », 14/12 ; « Le condenser », 15/12) ; les changements de fond ci-dessous (I2, I3, I4) sont soumis au chef d'orchestre, qui les a demandés (tâche T379). Le passage binaire → hexadécimal, jamais posé, n'est pas ajouté (question posée à l'enseignant) ; le QCM garde 12 questions.

### Changements de fond (avant → après)

| N° | Question | Avant | Après | Raison |
|---|---|---|---|---|
| 8 | q12, le nombre qui suit 9F | options 9F1, 9G, A0, 910 | options AF, 9G, A0, 910 | I2 : A0 était la seule option sans 9. AF (le 1 ajouté au chiffre de gauche, F inchangé) est une erreur typique, calculée par le script (`hex(0x9F + 16)`), et partage le A de la bonne option. Lettre juste inchangée (C). |
| 7 | q11, les nombres 1, 10, 100… en base 16 | « les puissances de 2 / 8 / 10 / 16 » | les mêmes, suivies de leurs premiers termes : (1, 2, 4, 8…), (1, 8, 64, 512…), (1, 10, 100, 1000…), (1, 16, 256, 4096…) | I3 : « les puissances de 2 » était vraie terme à terme (16 = 2⁴, 256 = 2⁸). Les quatre options ont la même forme ; chaque suite est calculée par le script. |
| 3 et 12 | q03 et q13, les deux choix multiples | cases fausses à 0 ; « Coche toutes les bonnes réponses. » | cases fausses à −50 (une case fausse retire autant qu'une case juste rapporte : réglage `penalite_qcm` du QCM modèle des arbres, dont l'import est confirmé) ; « Coche toutes les bonnes réponses, et seulement elles. », la consigne du modèle | I4 : sans cela, si Pronote suit les fractions du fichier, tout cocher rapportait le point. Les deux questions ont deux cases justes : −50, comme le modèle pour deux cases justes (la Critique proposait −100 et −33 ; le modèle applique −100 / nombre de cases justes). La notation reste « à essayer » (bloc pour l'enseignant·e). |

### Changements de forme

- **B1 (N6) : objectifs sans la réponse.** q10 : « Savoir qu'un chiffre hexadécimal s'écrit sur 4 bits. » → « Savoir combien de bits il faut pour écrire un chiffre hexadécimal. » ; q11 : « Relier l'écriture 1 suivi de zéros aux puissances de la base. » → « Lire la valeur des nombres 1, 10, 100… écrits en base 16. » ; q12 : « Compter en base 16 avec une retenue. » → « Compter en base 16. » (« avec une retenue » écartait AF et 9G). Les 12 noms et les 12 objectifs relus : les 9 autres ne contiennent ni la réponse ni le mot qui la distingue. Contrôle ajouté au script (`DISTINCTIFS`).
- **I1 : retours qui désignaient la case**, et retours voisins relus avec `ne_designe_pas` (ajouté au script, comme celui des arbres : au moins deux autres options restent possibles après ce que le retour dit juste ou faux) :

| Question | Option | Avant | Après |
|---|---|---|---|
| q07 | 2898 | 2898 est proche, mais ce n'est pas la somme exacte. Écris au brouillon… | 2898 n'est pas la somme exacte. Écris au brouillon… |
| q07 | 8829 | 8829 ne vient pas de ce calcul. Le chiffre de gauche… | 8829 n'est pas la valeur de 0xBAC. Le chiffre de gauche… (S2 : « ce calcul » sans antécédent) |
| q15 | (0, 134, 1B) | Deux composantes sur trois sont justes. Mais 134… | Le rouge (0) est juste. Mais 134… (restent possibles : (0, 56, 1B), (0, 56, 39)) |
| q15 | (0, 56, 39) | Deux composantes sur trois sont justes. Mais 39… | Le rouge (0) est juste. Mais 39… (restent : (0, 134, 1B), (0, 56, 1B)) |
| q15 | (0, 134, 39) | Les deux composantes ont été converties à l'envers : 0x86 vaut 134 et 0x27 vaut 39. Il faut partir de 86 et de 27, en décimal. | Le rouge (0) est juste. Mais 134 est l'écriture décimale de 0x86 : pour le vert, tu as converti dans le mauvais sens. Refais chaque conversion en partant de 86 et de 27, en décimal : combien de fois 16, et quel reste ? (l'ancien retour, non réécrit en T375, ne laissait que la bonne case) |
| q13 | 111101100001 | C'est l'écriture binaire de F61 : deux groupes de 4 bits sont dans le mauvais ordre. Écris… | C'est l'écriture binaire de F61, pas de F16. Écris… (« dans le mauvais ordre » désignait l'autre option binaire) |
| q05 | a en base 16, b en base 2 | Regarde la lettre de chaque préfixe : le b de 0b vient de binary (binaire, en anglais), le x de 0x vient de hexadecimal. Quelle base annonce chacun ? | Regarde la lettre de chaque préfixe : de quel mot anglais vient le b de 0b ? Et le x de 0x ? Quelle base annonce chacun ? |
| q12 | AF (avant : 9F1) | Ajouter 1, ce n'est pas écrire un 1 à la fin. F + 1 donne 0 avec une retenue sur le chiffre de gauche. | Ici, 1 a été ajouté au 9, et le F n'a pas changé. Quand on ajoute 1, c'est le chiffre de droite qui augmente : que donne F + 1 en base 16 ? |
| q11 | puissances de 2, de 10 | C'est vrai en base 2 (en base 10)… | Ce serait le cas en base 2 (en base 10)… (comme le retour de la base 8) |
| q14 | 32 | 32 = 16 + 16 : on additionne au lieu de multiplier. Chaque valeur du premier chiffre se combine avec les 16 du second. | 32 = 16 + 16. Mais chaque valeur du premier chiffre se combine avec chacune des 16 valeurs du second : combien de paires cela fait-il ? (S3 : l'ancien donnait la fin du raisonnement) |
| q04 | Base 10 | … Dans quelle base des lettres servent-elles de chiffres ? | … Dans quelle base les lettres servent-elles de chiffres ? (S4) |

  Retours relus avec `ne_designe_pas` et gardés en T379 : q12 « 9G » (« on revient à 0 » : restent A0 et 910) et « 910 » (« il s'ajoute au 9 »). **Conclusion fausse, corrigée en T383 (Gardien T381)** : le retour de « 910 » disait aussi « F + 1 donne bien « 10 » » (le F devient 0, avec une retenue), qui écarte AF et 9G : seule A0 restait ; il donnait en plus la fin du raisonnement (« il s'ajoute au 9 »). Seule la phrase « il s'ajoute au 9 » avait été déclarée. Les deux retours sont réécrits en T383 (§ 8).
- **Ouverture et bloc (S1, ne dire que le vrai)** : « Ce QCM t'entraîne à écrire un entier en binaire et en hexadécimal. » → « Ce QCM t'entraîne à lire et à écrire un entier en hexadécimal. » ; objectif du bloc : « S'entraîner aux conversions entre les bases 2, 10 et 16, à la main. » → « Lire l'écriture hexadécimale ; la convertir à la main en décimal et en binaire, et passer du décimal à l'hexadécimal. » ; barème : « les choix multiples sont notés en tout ou rien, sauf réglage de Pronote ; dans le fichier, une case fausse retire autant qu'une case juste rapporte (à essayer dans Pronote) ».

### Durée
Base 10,3 minutes ; × 1,5 = 15,4 ; + 3 (retours) + 0,5 (ouverture) = 18,9 : **20 minutes environ**, inchangé.

### Preuves
`controler_condense.py` applique à `main` les 20 retours déclarés (`retours_t375`, dont 12 repris ou ajoutés en T379) et les 12 changements de `changements_t379` (3 objectifs, 5 options, 2 consignes, 2 réglages de fractions), et exige l'égalité à l'octet des 12 questions ; les 15 autres XML sont identiques à `main` ; pour les listes, seule l'accroche change. Le script de calcul (61 affirmations, 7 retours essayés par `ne_designe_pas`, noms et objectifs contrôlés) est essayé à l'envers par `essais_a_l_envers.py` (5 essais T379 : objectif qui donne la réponse, objectif qui isole la case, « deux composantes justes », « proche », l'ancienne option 9F1 : tous refusés).

## 8. T383 (21/12/2026) : suites du Gardien T381

Tâche du couche-tard (chef d'orchestre). Ni le nombre ni l'ordre des questions, ni une bonne réponse ne changent ; lettres justes BDCDCBAA inchangées. Liste exacte, mot pour mot : champ `changements_t383` de la source ; preuve contre `main` : `python3 -I qcm/outils/controler_changements.py --tache T383`.

| Question | Ce qui change | Avant | Après | Pourquoi |
|---|---|---|---|---|
| Q8 (q12) | retour de « 910 » | F + 1 donne bien « 10 », mais le 1 est une retenue : il s'ajoute au 9, il ne s'écrit pas à part. | 910 a un chiffre de trop : comme 9F, le nombre suivant s'écrit avec deux chiffres. Pense à la base 10 : 19 + 1 s'écrit-il 110 ? Fais le même raisonnement en base 16. (texte de T388, § 9) | désignait A0 et donnait la fin du raisonnement (exigence de qualité, 14 ; QCM-7). Ce qu'il dit laisse AF, 9G et A0 possibles |
| Q8 (q12) | retour de « 9G » | G n'est pas un chiffre hexadécimal : après F (15), on revient à 0 et on ajoute une retenue. | G n'est pas un chiffre hexadécimal : les seize chiffres vont de 0 à F, et il n'y en a pas après F. Pense à la base 10, où il n'y a pas de chiffre après 9 : comment s'écrit 29 + 1 ? | donnait toute la règle de la retenue (fin du raisonnement), même défaut que « 910 » ; laisse AF, A0 et 910 possibles |
| Q9 (q14) | option (fond) | 128 | 65 536 | 256, la bonne option, était l'extrême (exigence de qualité, 11) ; 65 536 = 2¹⁶ vient de deux erreurs typiques (2 et 16 échangés ; un chiffre hexadécimal compté sur 8 bits) ; 128 ne venait d'aucune |
| Q9 (q14) | retour de cette option | 128 = 2⁷, ce serait avec 7 bits. Combien de bits font deux chiffres hexadécimaux ? | 65 536 = 2¹⁶ : c'est le nombre de valeurs qu'on écrit avec 16 bits. Ici, combien de valeurs a un seul chiffre, de 0 à F ? Et deux chiffres ensemble ? | texte de T388 (§ 9) |
| Q10 (q07) | options (fond) | 8829, 8892, 2898 | 3243, 111012, 1212 | des permutations des chiffres de 2988, sans erreur typique (règle 22, QCM-3) ; chaque nouvelle option est une erreur programmée : poids lus à l'envers (C × 256 + A × 16 + B), valeurs des chiffres écrites à la suite (11, 10, 12), poids de la base 10 (B × 100 + A × 10 + C) |
| Q10 (q07) | retour de 8829 → 3243 | 8829 n'est pas la valeur de 0xBAC. Le chiffre de gauche a le plus grand poids : quel est le poids de B, de A, de C ? Écris la valeur de chaque chiffre, puis fais la somme des produits. | Pour 3243, les poids ont été lus à l'envers : le plus grand poids est allé au chiffre de droite. En base 16 comme en base 10, quel chiffre a le poids 1 : celui de gauche ou celui de droite ? | l'erreur nommée, puis une question |
| Q10 (q07) | retour de 8892 → 111012 | Vérifie d'abord la valeur de chaque chiffre (B = 11, A = 10, C = 12), puis les poids, de droite à gauche : 1, 16, 256. Calcule chaque produit au brouillon, puis la somme. | 111012, ce sont les valeurs 11, 10 et 12 écrites l'une après l'autre : aucun chiffre n'a été multiplié par son poids. Quel est le poids de chaque rang en base 16 ? (texte de T388, § 9) | |
| Q10 (q07) | retour de 2898 → 1212 | 2898 n'est pas la somme exacte. Écris au brouillon B × 256, A × 16 et C, puis pose l'addition en colonnes. | 1212, c'est B × 100 + A × 10 + C : ce sont les poids de la base 10. En base 16, par combien multiplie-t-on le poids à chaque rang vers la gauche ? | |
| Bloc pour l'enseignant·e | barème | … les choix multiples sont notés en tout ou rien, sauf réglage de Pronote ; … | … les choix multiples sont notés selon le réglage de Pronote (tout ou rien : à essayer) ; … | jamais vu dans Pronote (QCM-11) ; même phrase que les listes ; même changement dans le QCM des arbres (version 1.2) |
| Bloc | version | Version 2.0, 15/12/2026 | Version 2.1, 21/12/2026 | |
| Source (non affiché) | contexte | Des nombres, des codes de couleurs RVB, deux petites fonctions Python de conversion. | Des nombres et un code de couleur RVB. | q16 et q17 retirées par le condensé |

**Script de calcul** : les nouvelles options sont des erreurs programmées (`ERREURS`) ; chaque nombre des nouveaux retours est recalculé (64 affirmations) ; chaque phrase d'un retour faux qui renseigne sur la bonne option est déclarée à `ne_designe_pas` (10 retours essayés) ; la recherche de la bonne réponse dans un retour faux ignore les majuscules ; une phrase de retour faux qui dit « juste », « faux » ou « bien » doit être déclarée, phrase par phrase ; un retour faux ne reprend aucune égalité entière du retour de la bonne option. Essais à l'envers ajoutés (`essais_a_l_envers.py`) : trois des quatre formes acceptées à tort en T381 (« 9 + 1 = A » dans le retour de 9G, « C'est la base 16. », « Le bleu est faux aussi. »), la bonne réponse en minuscules, l'ancien retour de 910, les anciennes options 128 et 8829 : tous refusés. **Correction (Critique T385, I1)** : cette phrase disait « les quatre formes acceptées à tort en T381 » ; la quatrième, « ce sont les puissances de 16 » dans un retour faux de Q7, n'était ni essayée ni refusée (la comparaison portait sur l'option entière). Elle l'est depuis T388 (§ 9).

**Durée** : inchangée, base 10,3 minutes, 18,9 → 20 minutes.

## 9. T388 (21/12/2026) : second tour, après la Critique T385

Verdict de la Critique T385 : « à corriger, aucun bloquant ». Ni le nombre ni l'ordre des questions, ni une option, ni une bonne réponse ne changent ; lettres justes BDCDCBAA inchangées ; version 2.1 gardée (jamais publiée : elle désigne le texte final de cette branche). Seuls trois retours changent, dans la forme : ce qu'ils disent reste vrai pour toutes les causes, et chacun laisse les mêmes options possibles.

| Question | Ce qui change | Avant (T383) | Après (T388) | Pourquoi |
|---|---|---|---|---|
| Q8 (q12) | retour de « 910 » | 910 a un chiffre de trop : 9F + 1 s'écrit, lui aussi, avec deux chiffres. … | 910 a un chiffre de trop : comme 9F, le nombre suivant s'écrit avec deux chiffres. … | l'incise « lui aussi » obligeait à deviner « aussi que quoi » (D3 ; écriture, règle 1). Restent AF, 9G et A0 possibles |
| Q9 (q14) | retour de « 65 536 » | 65 536 = 2¹⁶ : ce serait avec 16 bits, comme si chaque chiffre hexadécimal valait 8 bits. Compte plutôt les valeurs : combien en a un seul chiffre, de 0 à F ? Et deux chiffres ensemble ? | 65 536 = 2¹⁶ : c'est le nombre de valeurs qu'on écrit avec 16 bits. Ici, combien de valeurs a un seul chiffre, de 0 à F ? Et deux chiffres ensemble ? | 65 536 a deux causes (2 et 16 échangés ; un chiffre compté sur 8 bits) : le retour n'en nomme plus une seule (D1, QCM-7) ; « valait 8 bits » et « combien en a » disparaissent |
| Q10 (q07) | retour de « 111012 » | … : chaque chiffre n'a pas été multiplié par son poids. … | … : aucun chiffre n'a été multiplié par son poids. … | une seule lecture (D2 ; goût, P8) |

**Gardé, par délégation du chef d'orchestre** : le retour réécrit de « 9G » ; l'analogie avec la base 10 dans les retours de Q8 ; l'écriture « 65 536 » (espace entre les classes de trois chiffres à partir de 5 chiffres, 4 chiffres collés : l'usage de tous les QCM publiés, « 4 000 », « 12 000 000 », « 1 000 000 », « 10 000 », et des TD, « 65 536 », « 32 768 » ; « 65536 » n'apparaît que dans du code et dans les réponses acceptées d'un TD). Non appliqué : « lus à l'envers » → « placés à l'envers » (Q10, 3243 ; facultatif, hors de la consigne).

**Script de calcul (I1)** : un retour faux est refusé s'il contient (a) une forme courte de la bonne réponse, sans tenir compte des majuscules ni du reste de l'option (`FORMES_JUSTES` : « puissances de 16 », « A0 », « retenue », « 256 », « octet », « 2988 », « 56 », « 1B »…) ; (b) un segment de 4 mots ou plus du retour juste, avec ou sans « = » (« on écrit 0 et on retient 1 ») ; (c) une égalité du retour juste réduite à ses deux membres, espaces ignorées (« F + 1 = 10 », « F+1=10 »). Seuil de 4 mots : à 3, « en base 16 » (les données de la question, dans les quatre retours de Q7) était refusé à tort. Aucun retour publié ne tombe. Essais à l'envers ajoutés (8) : la forme du Gardien T381 (« ce sont les puissances de 16 », dans un retour faux de Q7), « Ce sont les puissances de 16. », « Ici, F + 1 = 10. » et « F+1=10 » (9G), « Ici, F + 1 = 10 : le 1 est une retenue, il s'ajoute au 9. » et « On écrit 0 et on retient 1. » (910), « un octet » (65 536), « 16×16=256 » (32) : tous refusés, chacun pour la raison visée ; le témoin est accepté. Limite connue : « Les deux chiffres changent. » (une phrase qui désigne A0 sans reprendre le retour juste ni dire « juste ») n'est pas vue ; relecture à la main des 28 retours faux.

**Non appliqué (question ouverte)** : le passage binaire → hexadécimal n'est posé nulle part (garder 12 questions / remplacer la question sur `hex()` / une 13e question). Le retour d'une réponse presque juste ne laisse pas déduire la bonne case (règle actuelle, dans le doute).

## 10. T468 (28/12/2026) : suites du Gardien T395 et de la Critique T385

**Le fichier à importer ne change pas** : version 2.1, sha256 `0fce474e0759f158ee32eb224dd40613db78fd345e8e48e02582588d531e89e1`.

- **Script de calcul** : un retour faux est jugé sur la valeur des calculs et des nombres qu'il écrit. Les six formes acceptées à tort en T395 (« 160 », « 11 × 256 », « 16 × 16 », « 16² », « 2816 + 160 + 12 », « deux cent cinquante-six ») et seize voisines sont refusées ; quatre phrases sans défaut passent. Aucun retour publié ne tombe ; « que donne F + 1 en base 16 ? » (retour de « AF ») est déclaré : le calcul y est posé en question, sans son résultat.
- **Corrigé à l'écran (S1)** : un calcul court (« 29 + 1 ? ») et la ponctuation double ne se coupent plus. Le texte est celui du fichier. Dans Pronote, la coupure reste possible : les espaces insécables d'un retour sont à essayer (essais 27a et 27b).
- **Corrigé imprimé (S2)** : Q10 tient entière sur la page 5 ; toujours 7 pages.
