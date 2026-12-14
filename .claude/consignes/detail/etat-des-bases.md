# L'état des bases : un état, pas une règle

**Ce document dit où en sont les bases à une date. Ce n'est pas une règle, et il se périme.** Avant d'agir, on vérifie en lecture (métadonnées seulement), et on lit `supabase/LISEZMOI.md` et `docs/SUPABASE.md`, tenus par l'Architecte et le Gardien, qui font foi. Les règles sont dans `../bases.md` et `bases.md`. Source de cet état : le journal du chef d'orchestre (`coordination/journal-2026-12-02-arbres-papier.md` du projet), jusqu'au 9/12/2026 à midi.

## L'état au 9/12/2026

Relu en métadonnées le 14/12 (Gardien T308) : rien n'a changé. `vacances_0003` et `vacances_0004` ne sont pas collés (ni `vacances.lien_commun`, ni durée de 35 jours) ; `commun` : 148 éléments, 10 emplacements, 33 hauts faits, 35 fonctions `commun_`, 0 compte ; l'historique des migrations finit à `vacances_0002` ; l'ancien projet ne garde que la table `guilde_progression`.

### La base unique (`cukahpyqkljiddmimpyi`, « Babash - applications »)
- Organisation « babash », offre gratuite : 2 projets au plus, aucune sauvegarde ; les limites du temps réel sont partagées par toutes les applications.
- **Collé par l'enseignant le 24/11**, hors historique des migrations : le socle du compte commun (`0007` v2.3, puis `0008`).
- **Collé le 8/12 à 09:19 : `0010`** (catalogue, hauts faits, trophées). Lu ensuite : 147 éléments, 9 trophées de la classe, 33 hauts faits, 9 emplacements, 35 fonctions `commun_`, 24 tables (23 tables et la vue `registre`, relu le 14/12), 0 compte.
- **Collé le 8/12 à 09:21 : `0014`** (le haut à gagner). Lu ensuite : 148 éléments, 10 trophées de la classe, 10 emplacements, 0 compte ; vérification de `0014` : 11 « ok » sur 11.
- Le Calendrier des vacances est en service depuis le 20/11 ; `vacances_0002` (un index) est la dernière migration de l'historique (24/11, par l'outil).
- **Montrés à l'enseignant, pas collés au 9/12 à midi** : `vacances_0004` (durée portée à 35 jours ; fichier C3 envoyé le 8/12, sa vérification C4 après le collage) et `vacances_0003` (Calendrier relié au compte commun ; fichier C1 envoyé le 9/12, sa vérification C2 ensuite). Les deux ordres de collage donnent la même base. Le jour de chaque collage, une petite branche de réglage est à publier : `archi/t298e-duree-35-repli` après `0004`, `archi/t294b-code-dans-calendrier` après `0003`.
- **À réécrire et à faire relire** (leurs fichiers, relus fin novembre, étaient dans un dossier de travail effacé) : `0011` (séances de QuizzNSI), `0012` (niveau), Alien `0002`, `0003`, `0004`. `0010` a été versé au dépôt le 8/12.
- **La remise à zéro des comptes** : le fichier est prêt et relu (53 tables : 34 vidées, 19 gardées ; Hello GO et le questionnaire de SNT 1er jour sont gardés ; le Panthéon et les compteurs de Lagon Arena sont vidés). Elle est irréversible : elle n'est montrée qu'au moment de la coller, après une nouvelle relecture. Demande de l'enseignant du 8/12 : « fais un raz général des comptes ensuite », après l'avatar, l'escape game, le quizz et le Calendrier.
- Schémas en place : `lagon`, `court_circuit`, `vacances`, `commun`, et `grand_oral` (`go_`, Hello GO, autre session). **Pas encore aux règles** : SNT 1er jour (`snt_`), Gombessa (`gb_`) et Alien Python (`alien_`) ont leurs tables dans `public`, sans commentaire ; Alien passe au schéma `alien` avec sa migration `0002`.

### L'ancien projet (`gkyvaugipddjqjvvpopw`, « Lagon Arena »)
- **L'ancien Lagon Arena en est retiré** : l'enseignant a collé le retrait le 8/12 à 11:10 (9 tables et 32 fonctions retirées), puis sa vérification à 11:24 (6 « ok » sur 6). Le projet ne garde que la Guilde (`guilde_progression` et ses fonctions, préfixe `guilde_`), à laquelle on ne touche pas.

### Les pages
- Les pages `eleve/` et `enseignant/` du compte commun sont en service depuis le 24/11.
- Publiés le 8/12 : le moteur d'avatars 2.3 et les pages du haut à gagner ; le bouton « Revenir à la séance » de la planque ; QuizzNSI avec l'avatar commun en séance.
- Publiée le 9/12 : la page du Calendrier relié à la planque (sans la ligne de réglage, la page des élèves reste celle d'avant) ; seul Noël (du 11/12 au 11/01) est prérempli, et la page propose Noël jusqu'au 9 janvier (30 jours) en attendant `vacances_0004`.

## L'état au 25/11/2026 (texte d'avant la refonte, pour mémoire)
Ce texte était dans `CLAUDE.md` (§ 6, « L'état au 25/11 »). Il est périmé là où l'état au 9/12 le contredit.

- **L'état au 25/11** :
  - le socle du compte commun (`0007` v2.3, puis `0008`) a été collé par l'enseignant le 24/11, hors historique des migrations : schéma `commun` de 23 tables, 33 fonctions `commun_`, 9 applications inscrites, la liste de 64 mots « pirates », aucune ligne d'élève ni d'enseignant·e ; les pages `eleve/` et `enseignant/` sont en service ;
  - le Calendrier des vacances est en service depuis le 20/11 ; `vacances_0002` (un index) est la dernière migration de l'historique (24/11, par l'outil) ;
  - relus par un Gardien et pas encore collés, dans cet ordre : Alien `0002` ; `0010` (catalogue, hauts faits, trophées) ; `0012` (niveau) ; `0011` (séances de QuizzNSI) ; `vacances_0003` (Calendrier relié au compte commun) ; Alien `0003`, puis `0004` ;
  - la remise à zéro des comptes (tous, sauf ceux de Hello GO) : « pas encore » (20/11) ; le SQL est prêt, elle est irréversible.

## Ce qui devrait aller dans `supabase/LISEZMOI.md` (fichier de l'Architecte)
- Tout ce document : l'état d'une base est un document d'état, à côté des migrations. Ici, il n'est qu'un relais, tenu par le chef d'orchestre d'après le journal.
- En particulier : la liste « montrés, pas collés », avec l'ordre et la branche à publier le jour du collage ; la liste des fichiers à réécrire ; l'état de l'ancien projet.
