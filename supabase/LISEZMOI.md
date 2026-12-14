# La base unique : le socle commun

Ce dossier contient les migrations qui ne relèvent d'aucune application : les préalables de la base unique (n° 2 de l'ordre d'ensemble, `architecture/base-unique.md`, § 3) et le schéma `commun`. Les migrations d'une application restent dans son propre dépôt (règle M1).

- **Le projet cible :** `cukahpyqkljiddmimpyi`, nom affiché « Babash - applications » (renommé ; lu le 8/12/2026). Il porte le compte commun (schéma `commun`), SNT 1er jour, Expédition Gombessa, Alien Python, le temps réel de Court-circuit et son schéma `court_circuit` (depuis le 13/11/2026), Lagon Arena (schéma `lagon`, depuis le 19/11), le Calendrier des vacances (schéma `vacances`) et Hello GO (schéma `grand_oral`, autre session).
- **Une exception :** `0004` et `ancien-projet/` visent l'ancien projet de Lagon Arena, `gkyvaugipddjqjvvpopw`. Ils ne touchent à aucun objet `guilde_*`.
- **Les règles suivies :** `architecture/regles-supabase.md` (P2, P4, P8 corrigée, M1 à M8) et la spécification des codes, `architecture/codes-acces.md` (§ 1.10).

## L'état au 14 décembre 2026

Ce fichier est le document d'état des bases (depuis la refonte des consignes du 14/12, les états datés ne sont plus dans les règles ; `.claude/consignes/detail/etat-des-bases.md` n'en est qu'un relais). Les règles : `.claude/consignes/bases.md`.

- **Lu en métadonnées le 14/12/2026 vers 06:20 (heure de Mayotte), par l'Architecte (T315)**, après la relecture du Gardien T308 le même jour (« rien n'a changé ») ; métadonnées et `count(*)` seulement, aucune valeur d'élève :
  - **base unique** (`cukahpyqkljiddmimpyi`) : l'historique des migrations finit toujours à `vacances_0002_index_resultats` (24/11) ; `commun` a 24 objets (23 tables et la vue `registre`) et 35 fonctions `commun_` ; 148 éléments, 10 emplacements, 33 hauts faits, 21 récompenses, 134 activités ; **0 compte d'élève, 0 espace d'enseignant·e, 0 classe** ;
  - **`0010` et `0014` sont en base** (collés le 8/12, hors historique, détail ci-dessous) ;
  - **`vacances_0003` n'est pas collé** : aucune fonction `vacances.lien_commun` (15 fonctions dans `vacances`) ;
  - **`vacances_0004` n'est pas collé** : la contrainte `calendriers_check` dit encore `fin - debut <= 29` (30 jours), et `cases_numero_check` `numero <= 600` ;
  - **ancien projet** (`gkyvaugipddjqjvvpopw`) : `public` ne garde que la table `guilde_progression` (la Guilde) ; plus de séquence ni de table de l'ancien Lagon Arena.
- **Montrés à l'enseignant, pas collés** : `vacances_0004` (fichier C3 envoyé le 8/12, sa vérification C4 après le collage) et `vacances_0003` (fichier C1 envoyé le 9/12, sa vérification C2 ensuite) ; tous deux relus par un Gardien (T296, T299). Les deux ordres de collage donnent la même base. Le jour de chaque collage, une petite branche de réglage est à publier : `archi/t298e-duree-35-repli` après `vacances_0004`, `archi/t294b-code-dans-calendrier` après `vacances_0003` (d'après le relais du chef d'orchestre, état au 9/12).
- **À réécrire, puis à faire relire** (fichiers perdus, voir plus bas) : `0011` (les séances de QuizzNSI), `0012` (le niveau), Alien Python `0002`, `0003` et `0004`. `0013` (les avis des élèves) est sur sa branche, jamais relu.
- **`0015`** (« quizz » avec deux z dans 32 textes du catalogue ; détail plus bas, « 0015 ») : écrit le 14/12 (T333), relu par un Gardien (T336) le 14/12 pour le code ; à montrer à l'enseignant ; pas collé.
- **La remise à zéro des comptes** (`remise-a-zero-des-comptes.sql`) : prête et relue, pas collée ; irréversible ; montrée seulement au moment de la coller, après une nouvelle relecture (détail plus bas).

### Le 8 décembre 2026 (pour mémoire)

- **`0010` (le catalogue) a été collé le 8/12 à 09:19, puis `0014` (le haut à gagner) à 09:21 (heure de Mayotte)**, par l'enseignant lui-même, dans l'éditeur SQL du projet `cukahpyqkljiddmimpyi`. Comme le 24/11, ces collages ne sont **pas inscrits à l'historique des migrations** (il s'arrête toujours à `vacances_0002_index_resultats`, le 24/11).
- **Dans la base** (lecture du 8/12, métadonnées et `count(*)`) : 148 éléments au catalogue, dont 10 trophées de la classe ; 33 hauts faits ; 10 emplacements, dont « Le haut » ; 35 fonctions `commun_` ; **aucun compte** (0 compte d'élève, 0 espace d'enseignant·e, 0 classe).
- **Perdus** : les fichiers de `0011`, `0012`, `vacances_0003` et Alien Python `0002` à `0004`, relus en novembre, n'étaient dans aucun dépôt. Ils sont à réécrire, puis à faire relire, avant d'être montrés (détail plus bas).
- **`vacances_0003` réécrit le 8/12 (T294)** : `calendrier/supabase/0003-compte-commun.sql` (le Calendrier relié au compte commun), son inverse et sa vérification. **Écrit et essayé en local ; relu par un Gardien en trois tours (T296, T299 deux fois) ; montrable ; pas collé.** L'inverse de `0010` est désormais refusé tant que `vacances_0003` est en base (T298). Il ne crée aucune table : le plan de la remise à zéro reste juste. Détail : `calendrier/supabase/LISEZMOI.md`.
- **`vacances_0004` écrit le 8/12 (T298)** : `calendrier/supabase/0004-duree-35-jours.sql` (un calendrier dure 35 jours au plus), son inverse et sa vérification. **Relu par un Gardien (T299, 8/12) ; montrable ; pas collé.** Indépendant de `vacances_0003`. Aucune table nouvelle. Détail : `calendrier/supabase/LISEZMOI.md`.
- **Le retrait de l'ancien Lagon Arena** (`ancien-projet/retrait-lagon-arena.sql`) **a été collé par l'enseignant le 8/12 vers 11:10 (heure de Mayotte)**. Son bilan est conforme. Sa vérification en lecture (A2), collée vers 11:24, l'est aussi : 6 « ok » sur 6, et la Guilde comme au bilan (RLS active, 5 objets, 3 fonctions ouvertes à `anon`, 1 ligne). **Le retrait est terminé** : l'ancien projet ne garde que la Guilde. **La remise à zéro des comptes** (`remise-a-zero-des-comptes.sql`) **n'est pas collée** (détail plus bas).
- **Publiés le 8/12** (T273, `main` `92ddbef`) : le moteur d'avatars 2.3 (T214) et les pages du haut à gagner (T217b).

| Fichier collé | sha256 | md5 | Ce qu'il a fait |
|---|---|---|---|
| `0010-catalogue.sql` (version 5 du 24/11) | `4062361434c133820b650083c0745d6b19ba25f59635c415cf1ee9b45343022c` | `2fbc5fab042cd9ceab916cf262b45f1e` | le catalogue : 146 éléments et le margouillat, 33 hauts faits (29 actifs), 21 récompenses, 134 activités reconnues, « Offrir un trophée », classes archivées, 10 index (l'en-tête du fichier dit « 11 » par erreur : il en crée 10, de 38 à 48 ; le fichier n'est pas corrigé, il doit rester identique à celui qui a été collé) |
| `0014-haut-a-gagner.sql` | `7f0041be9215846854011a8ebed0067e934456e52659366e3b5e03153033e811` | `5b788ea2b02cbea060ec87c610632303` | le tee-shirt noir à tête de mort, haut à gagner (trophée de la classe) |

- **`0010` est versé ici octet pour octet** (T276) : la copie que l'enseignant a collée (pièce jointe `1-catalogue-0010.sql`) a l'empreinte ci-dessus, et `0010-catalogue.sql` a la même. Ce fichier n'était jusque-là dans aucun dépôt.
- **La lecture du 8/12** (métadonnées et `count(*)`, aucune valeur d'élève) : 24 objets dans `commun` (23 tables et la vue `registre`), 35 fonctions `commun_`, 148 éléments, 10 trophées de la classe, 10 emplacements, 33 hauts faits, 21 récompenses, 134 activités ; 0 compte d'élève, 0 espace d'enseignant·e, 0 classe. `0010-catalogue-verification.sql` : 19 contrôles sur 19 « ok » (dans l'état « 0014 »).
- **La preuve de fidélité** (T276, comme T132d) : l'empreinte du schéma `commun` (`scripts/supabase_empreinte_commun.sql`, 11 genres d'objets : fonctions, droits, commentaires, tables, colonnes, contraintes, 48 index, vue, schéma, données des référentiels) est **identique** entre la base réelle et une base locale construite avec les fichiers de ce dossier (socle, `0007`, `0008`, `0010`, `0014`), et entre la base réelle et `schema.sql` lancé dans une base neuve. Seul écart, attendu : `service_role` peut exécuter les 35 fonctions `commun_` sur la base réelle (droits de la plateforme) ; mis à part, les droits sont identiques.

**Les fichiers relus en novembre et perdus.** Les fichiers de `0011` (les séances de QuizzNSI), `0012` (le niveau), `vacances_0003` (le Calendrier relié au compte commun) et des migrations `0002`, `0003` et `0004` d'Alien Python **n'ont jamais été versés dans un dépôt** : ils ne sont ni dans Git (aucune branche, aucun historique), ni sur le disque des sessions. Ils sont **perdus**, et **à réécrire** contre la base d'aujourd'hui, puis à faire relire par un Gardien comme des fichiers neufs. Leur relecture de novembre ne vaut plus pour rien. `0013` (les avis des élèves, T163) est sur sa branche, jamais relu.

**Préparés le 8/12 (T276), relus par un Gardien en deux tours (T278 ; commentaires corrigés par T283, code inchangé). Le premier a été collé le 8/12 vers 11:10 (heure de Mayotte) : bilan conforme ; sa vérification (A2), collée vers 11:24, est conforme. Le second n'est pas collé :**
- `ancien-projet/retrait-lagon-arena.sql` (et sa vérification) : retirer l'ancien Lagon Arena de l'ancien projet, sans toucher à la Guilde (plus bas) ;
- `remise-a-zero-des-comptes.sql` (et sa vérification) : la remise à zéro générale des comptes, sauf Hello GO, à coller **après** la publication de l'avatar dans les applications prioritaires (plus bas). Décision du chef d'orchestre, par délégation (8/12) : ce fichier ne sera montré à l'enseignant qu'au moment de le coller, après une nouvelle relecture par un Gardien (il changera si `0011` ou `vacances_0003` ajoutent des tables).

## Où en est la base (24/11/2026) : le compte commun est en place

**Le compte commun (`0007` v2.3, puis `0008`) est en base depuis le 24/11, vers 11:20 (heure de Mayotte).** L'enseignant a collé lui-même, dans l'éditeur SQL du projet `cukahpyqkljiddmimpyi`, dans cet ordre :

| Fichier collé | md5 du fichier | Ce qu'il a fait |
|---|---|---|
| `2026-11-24-retour-avant-socle.sql` | `70531585ed1af164648b81513dbd4199` | a retiré la **version 1** du compte commun (voir ci-dessous) |
| `0007-compte-commun.sql` (v2.3) | `f4e939976f3dc72bcdb0649b3de12912` | les élèves : comptes, codes (64 mots « pirates »), avatar, hauts faits, XP cachée, crédits |
| `0008-enseignants-communs.sql` | `5e49dbf387d4b9bfb80478b4ab7c61c7` | l'espace commun des enseignant·e·s, les classes communes |

- **Le contrôle du chef d'orchestre** (`verification.sql`, en lecture) : 24 contrôles sur 24 « ok » : 23 tables dans `commun`, 33 fonctions `public.commun_…`, 33 fonctions internes, RLS partout et aucune règle, aucun droit d'`anon` ni d'`authenticated` sur les tables ni sur le schéma, 64 mots, 9 applications, 9 emplacements, le margouillat, 9 barèmes, 0 ligne d'élève ou d'enseignant·e.
- **La preuve de fidélité (T132d)** : la base réelle et une base locale construite avec les fichiers de ce dossier (socle, puis `0007`, puis `0008`) ont été comparées **objet par objet**, par les métadonnées : définition de chaque fonction (`pg_get_functiondef`, fins de ligne normalisées), droits et commentaires des fonctions, colonnes (type, défaut, nullabilité, commentaire), contraintes, index, vue, droits et RLS des tables, commentaires, droits du schéma, contenu des tables de référence (applications, mots, emplacements, éléments, barèmes, hauts faits, récompenses, activités, ménage). **550 objets de chaque côté, 550 identiques.** Le seul écart attendu : sur la base réelle, `service_role` a aussi le droit d'exécuter les 33 fonctions `commun_` (droits par défaut de la plateforme, que `0001` laisse à `service_role`) ; une fois `service_role` mis à part, les droits sont identiques. La requête : `scripts/supabase_empreinte_commun.sql`.
- **Le même jour, à 13:30**, le chef d'orchestre a appliqué `vacances_0002_index_resultats` (`calendrier/supabase/0002-index-resultats.sql`, version 20261124103014) : l'index `vacances.resultats_case`, qui couvre la clé étrangère signalée par le conseiller. Le `schema.sql` du Calendrier le contenait déjà.
- **Rien n'est inscrit dans l'historique des migrations** (collage à la main). La requête qui l'inscrirait est plus bas (« Inscrire le collage à l'historique ») : c'est une écriture en base, à montrer d'abord à l'enseignant.
- **Les conseillers, après le collage** (24/11, 11:28) : « RLS sans règle » (INFO) pour les 23 tables de `commun` et « security definer appelable par anon » (WARN) pour les 33 fonctions `commun_` : attendus. **Nouveaux** : « reg* non pris en charge » (WARN, 7 colonnes `regprocedure` des connecteurs dans `commun.applications`, qui gêneraient un `pg_upgrade`) ; 9 clés étrangères sans index et 9 index pas encore servis (INFO, tables vides). À reprendre dans une prochaine migration (connecteurs en `text` vérifié par `to_regprocedure`, index des clés étrangères). Les index des clés étrangères sont venus avec `0010` : le 8/12, les conseillers ne signalent plus aucune clé étrangère sans index ; « reg* non pris en charge » reste.

### Le retour avant le socle (pièce du 24/11)

`2026-11-24-retour-avant-socle.sql` n'est pas une migration à rejouer : c'est la pièce de ce qui a été fait le 24/11. La base contenait alors la **toute première version** du compte commun (`0007` et `0008` du 20/11, commit `a33a640` de la branche `archi/t101-compte-commun`, jamais publiée : ni XP, ni crédits, ni classes), et non la version 2.2 approuvée. Ce fichier a retiré, objet par objet et sans `cascade` : 18 fonctions `public.commun_…`, 22 fonctions internes et 15 tables du schéma `commun` (avec leurs 24 index ; les 7 applications, 64 mots, 17 emplacements et la ligne de ménage partaient avec leurs tables, aucune donnée d'élève). Il a gardé le socle (`0003`, `0009`) : `commun.secret`, `commun.essais`, la vue `commun.registre` et ses 6 fonctions. Il refusait de tourner si une table d'élèves ou d'enseignant·e·s avait une ligne, si un objet inconnu était dans `commun`, ou si un objet d'application dépendait du compte commun. Essayé en local avant d'être collé (base v1 reconstruite, empreinte identique à la base réelle).

## Où en est la base (13/11/2026)

**`0005` est appliqué**, après l'accord de l'enseignant sur le SQL exact (« Ok base Court-circuit », 13/11 à 06:45, heure de Mayotte ; règle M4) : `base_unique_0005_registre_court_circuit`, le 13/11 à 06:49 (version 20261113034900), par le chef d'orchestre, sans les lignes `begin;` et `commit;`, juste après la migration de Court-circuit (`court_circuit_0001_codes_eleves`, 06:48). Le texte enregistré a la même empreinte que le fichier (md5 sans commentaires, espaces ni `;` : `22e6c1b4…`). Vérifié par les métadonnées seulement : la vue lit `court_circuit`, elle reste fermée à `anon` et à `authenticated`, et elle range les 4 tables de Court-circuit (`eleves` et `programmes` : données d'élèves ; `mots` et `menage` : non), sur 15 lignes en tout. Il ne change que la vue `commun.registre` et deux commentaires (voir « 0005 » plus bas).

**Les quatre premières migrations sont appliquées**, après l'accord de l'enseignant (« Ok base 2 », 11/11 à 16:29, heure de Mayotte).
- Le chef d'orchestre les a appliquées par `apply_migration`, sans leurs lignes `begin;` et `commit;`.
- Chaque texte enregistré a la même empreinte que le fichier du commit `cff652e` (le même texte qu'en `88c4cd7` et `d113879`, ses identifiants avant les rebases ; md5 sans commentaires, espaces ni `;`) : **les fichiers `0001` à `0004` de ce dossier sont exactement ceux qui ont été appliqués**, et ne se modifient plus.
- **L'ordre recommandé a été suivi :** l'étape 0 de Gombessa (`gombessa_0001_espaces`, version 20261110161938) était déjà appliquée. Il n'y a donc pas de `0002` à relancer.

| Fichier | Projet | Migration | Version | Heure (Mayotte) |
|---|---|---|---|---|
| `0001` | `cukahpyqkljiddmimpyi` | `base_unique_0001_droits_par_defaut` | 20261111133048 | 11/11, 16:30 |
| `0002` | `cukahpyqkljiddmimpyi` | `base_unique_0002_retrait_authenticated_et_sequences` | 20261111133115 | 11/11, 16:31 |
| `0003` | `cukahpyqkljiddmimpyi` | `base_unique_0003_schema_commun` | 20261111133240 | 11/11, 16:32 |
| `0004` | `gkyvaugipddjqjvvpopw` | `base_unique_0004_ancien_projet_sequence_pantheon` | 20261111133334 | 11/11, 16:33 |

**Les contrôles après l'application**, par les métadonnées seulement :
- **0001 :** les droits par défaut de `postgres` ne donnent plus rien qu'à `postgres` et `service_role`, dans `public` comme pour toutes les fonctions. Ceux du schéma `storage`, qui viennent de la plateforme, sont inchangés.
- **0002, les fonctions :** 33 fonctions de `public` restent appelables par `anon`, comme avant. Pour `authenticated`, il ne reste que `snt_taille_max`, comme prévu.
- **0002, les séquences et les tables :** les deux séquences sont fermées à `anon` et à `authenticated`. Sur les tables, il reste seulement INSERT sur `snt_responses`, pour `anon` et pour `authenticated`.
- **0002, les ajouts sans droit sur les séquences :** les deux séquences sont celles de colonnes d'identité (`pg_depend`, `deptype = 'i'`, ce que vérifie aussi le garde-fou), et Postgres remplit une colonne d'identité sans vérifier de droit sur sa séquence. Les ajouts de Gombessa et de Lagon Arena passent par des fonctions `security definer`, propriété de `postgres`.
- **0003, le schéma commun :** `essais` et `secret` ont la RLS ; `secret` a une ligne et `essais` aucune. Les 6 fonctions ne sont ouvertes à personne, et `anon` n'a pas l'usage du schéma.
- **0003, le registre :** la vue liste 11 tables. La colonne `donnees_eleves` reste vide pour les tables d'application qui n'ont pas encore de commentaire : elles en recevront un à leur déplacement dans leur schéma.
- **0004 :** `anon` n'a plus de droit sur `pantheon_id_seq` ; `authenticated` garde le sien ; les objets `guilde_*` sont intacts. Seules des fonctions `security definer` ajoutent au Panthéon.
- **Les conseillers :** seulement « RLS sans règle » (INFO, 9 tables) et « security definer appelable par anon » (WARN, 31 : les fonctions d'entrée des pages). L'avertissement sur `authenticated` (0029) a disparu.

On ne fait jamais d'essai sur une table de données d'élèves de la base en ligne, même dans une transaction annulée : les essais d'écriture se font sur la reproduction locale, avec des données inventées (voir « L'essai local »).

**Reste à confirmer au premier essai en ligne :** l'en-tête qui donne l'adresse du réseau dans `commun.reseau()`, `cf-connecting-ip` ou, à défaut, le premier élément de `x-forwarded-for`. Le compteur sert depuis le 13/11 à Court-circuit, depuis le 20/11 au Calendrier et depuis le 24/11 au compte commun. L'en-tête n'a pas encore été vérifié : on le fait le jour d'un échec de saisie de code, avec la requête ci-dessous.
- **Le risque :** si l'API ne transmettait aucun des deux en-têtes, l'adresse vaudrait « inconnu » pour tout le monde. Tous les élèves partageraient alors le même compteur.
- **La vérification**, sans lire aucune valeur : après un premier échec de saisie de code depuis une page, et le même jour, on lance la requête ci-dessous dans l'éditeur SQL. Il n'y a pas d'en-tête : `commun.reseau()` y donne l'empreinte de « inconnu », et on compte les lignes qui la portent.

  ```sql
  -- attendu : 0 (l'empreinte enregistrée vient d'une vraie adresse)
  select count(*) from commun.essais where reseau = commun.reseau();
  ```

## Les fichiers

| Fichier | Projet | Nom de migration (`apply_migration`) | Ce qu'il fait |
|---|---|---|---|
| `0001-droits-par-defaut.sql` | cible | `base_unique_0001_droits_par_defaut` | Ferme les droits par défaut : un objet créé plus tard n'est ouvert à personne sans un droit exprès. |
| `0002-retrait-authenticated-et-sequences.sql` | cible | `base_unique_0002_retrait_authenticated_et_sequences` | Retire `authenticated` (et `public`) des fonctions de `public`, et ferme les deux séquences. Les droits d'`anon` ne changent pas. |
| `0003-schema-commun.sql` | cible | `base_unique_0003_schema_commun` | Crée le schéma `commun` : le compteur d'essais, le sel secret, six fonctions internes et le registre des tables. |
| `0004-ancien-projet-sequence-pantheon.sql` | **ancien projet de Lagon Arena** | `base_unique_0004_ancien_projet_sequence_pantheon` | Retire à `anon` ses droits sur `pantheon_id_seq`. |
| `0005-registre-court-circuit.sql` | cible | `base_unique_0005_registre_court_circuit` | Range le schéma `court_circuit` et le préfixe `cc_` dans le registre des tables. |
| `0009-registre-vacances.sql` (et son inverse) | cible | `base_unique_0009_registre_vacances` | Range le schéma `vacances` et le préfixe `cv_` (Calendrier des vacances, T105) dans le registre. Il reprend la vue de `0006` (Hello GO, appliquée le 17/11 ; ses fichiers sont sur la branche `gardien/t73-registre`). Les numéros `0007` et `0008` sont pris par le compte commun (T101), qui ne touche pas au registre. **Appliqué le 20/11 (15:33).** Mode d'emploi : `calendrier/supabase/LISEZMOI.md`. Le `schema.sql` du socle le contient depuis T132d (le 24/11). |
| `0007-compte-commun.sql` (v2.3, et son inverse) | cible | `base_unique_0007_compte_commun` | Le compte commun des élèves : 16 tables, 19 fonctions internes, 12 fonctions `commun_` pour `anon`. **En base depuis le 24/11** (collé à la main). L'inverse refuse si `0008` est là, ou si une application s'est branchée. |
| `0008-enseignants-communs.sql` (et son inverse) | cible | `base_unique_0008_enseignants_communs` | L'espace commun des enseignant·e·s (code de 3 mots et 4 chiffres, gardé en empreinte), les classes communes (code de 4 lettres, lien, QR code) : 5 tables, 8 fonctions internes, 21 fonctions `commun_`. **En base depuis le 24/11.** Inverse : avant celui de `0007`. |
| `0010-catalogue.sql` (son inverse et sa vérification) | cible | `base_unique_0010_catalogue` | **En base depuis le 8/12** (collé à la main ; fichier versé tel quel par T276). Le catalogue de l'avatar, les hauts faits et leurs récompenses, les activités reconnues, « Offrir un trophée », l'archivage des classes. L'inverse (T276) est refusé dès qu'un élément a été débloqué ou un haut fait gagné, si une classe est archivée, si `0014` est là ou si une autre migration a ajouté au catalogue. La vérification compare à l'état « après 0010 » ou « après 0014 », selon ce que porte la base. |
| `0014-haut-a-gagner.sql` (son inverse et sa vérification) | cible | `base_unique_0014_haut_a_gagner` | **En base depuis le 8/12** (collé à la main, après `0010`). Le tee-shirt noir à tête de mort, haut à gagner : un emplacement « Le haut » (genre `tenue`), l'élément `haut:tshirt_tete_de_mort` (trophée de la classe), et la vérification de l'avatar qui refuse un haut du catalogue à qui ne l'a pas. Suppose `0010`. Détail plus bas. |
| `0015-quizz-deux-z.sql` (son inverse et sa vérification) | cible | `base_unique_0015_quizz_deux_z` | **Écrit le 14/12 (T333), relu par un Gardien (T336) le 14/12 pour le code ; à montrer à l'enseignant ; pas collé.** « Quizz » avec deux z (décision du 7/12) dans 32 textes du catalogue : 3 descriptions d'objets, 3 de hauts faits, 1 ligne du barème, 25 noms d'activités. Aucune clé, aucune structure. Suppose `0010` et `0014`. Détail plus bas. |
| `remise-a-zero-des-comptes.sql` (et sa vérification) | cible | (aucun : pas une migration) | **Préparé le 8/12 (T276), pas collé.** Vide tous les comptes d'élèves et d'enseignant·e·s de toutes les applications, sauf Hello GO. Irréversible. Détail plus bas. |
| `ancien-projet/retrait-lagon-arena.sql` (et sa vérification) | **ancien projet de Lagon Arena** | (aucun) | **Préparé le 8/12 (T276) ; collé par l'enseignant le 8/12 vers 11:10 (heure de Mayotte), bilan conforme ; vérification (A2) collée vers 11:24, conforme : le retrait est terminé.** Retire l'ancien Lagon Arena ; la Guilde reste intacte. Irréversible. Détail plus bas. |
| `2026-11-24-retour-avant-socle.sql` | cible | (aucun : pièce du 24/11) | Retrait de la version 1 du compte commun avant `0007` v2.3 (voir plus haut). Ne se relance pas : il s'arrête sans rien modifier sur la base d'aujourd'hui. |
| `NNNN-…-inverse.sql` | le même | `…_inverse` | Le SQL inverse de chaque migration. |
| `schema.sql` | un projet neuf | — | Le script complet du socle (0001, 0003, 0005, 0009, puis le compte commun 0007 et 0008, le catalogue 0010, le haut à gagner 0014 et « quizz » à deux z 0015), pour la copie d'un·e collègue. Fabriqué par `scripts/supabase_schema.py`. |

Chaque fichier commence par `begin;` et finit par `commit;`, chacun sur sa ligne. Il se colle d'un bloc dans l'éditeur SQL. Par `apply_migration`, on retire seulement ces deux lignes : le reste est appliqué tel quel.

## L'ordre

1. **Recommandé : après l'étape 0 de Gombessa** (n° 1 du plan, `0001-espaces.sql` du dépôt `gombessa`).
   - Si le n° 2 passe avant l'étape 0, tout marche aussi, mais l'étape 0 redonne le droit à `authenticated` sur ses 25 fonctions (elle les ouvre « à anon, authenticated »).
   - Il suffit alors de relancer `0002` juste après l'étape 0, sous le nom `base_unique_0002_retrait_authenticated_et_sequences_bis`. Le fichier se relance sans risque.
2. **Puis `0001`, `0002` et `0003`, dans cet ordre.** Chacun passe aussi seul.
3. **`0004`, quand on veut**, sur l'autre projet.
4. **`0005`, quand on veut, avant ou après la migration de Court-circuit** (`court_circuit_0001_codes_eleves`, dossier `snt/fichiers/court-circuit/supabase/`). Tant que le schéma `court_circuit` n'existe pas, le registre donne les mêmes lignes qu'avant.

**Aucune page n'est touchée, et il n'y a aucune interruption.** Aucune ligne n'est modifiée : l'export des tables (règle M8) n'est pas nécessaire.

**Les migrations qui attendent** (14/12) : `vacances_0003` (réécrit le 8/12) et `vacances_0004` sont relus et montrés à l'enseignant, pas collés ; `0011`, `0012` et Alien Python `0002` à `0004` sont à réécrire (fichiers perdus, voir plus haut) ; `0013` est à relire. L'ordre retenu le 1/12 reste le point de départ : Alien Python `0002`, `0012` (le niveau), `0011` (les séances de QuizzNSI), `vacances_0003`, Alien Python `0003` et `0004`. Chacun suppose désormais `0010` et `0014`, qui sont en base. En arrière, l'inverse de `0014` passe avant celui de `0010`. **`0015`** (« quizz » avec deux z, T333 ; relu par un Gardien (T336) le 14/12 pour le code ; à montrer à l'enseignant ; pas collé) est indépendant de tous ceux-là : il se colle avant ou après eux ; en arrière, son inverse passe avant ceux de `0014` et de `0010`.

Autour de `0010` et `0014` (fait le 8/12, gardé pour mémoire) : `0010` collé à 09:19, puis `0014` à 09:21 (heure de Mayotte) ; la vérification de `0010` donne, lancée juste après lui, 147 éléments et 9 trophées de la classe, et après `0014` 148 et 10 (elle reconnaît d'elle-même l'état de la base). Le même jour, T273 a publié **ensemble** le moteur d'avatars 2.3 (T214) et les pages du haut à gagner (T217b) (`main` `92ddbef`) : la marche du 1/12 est faite, et le tee-shirt peut désormais être offert.

Entre le collage de `0014` et cette publication, la page enseignant·e de `main` proposait déjà le tee-shirt parmi les trophées à offrir (elle lit le catalogue), et la planque de chaque élève le montrait parmi les trophées à gagner, avec l'étiquette brute « haut », sans le dessiner. C'est pourquoi on n'offrait pas le tee-shirt avant cette publication.

## Ce que fait chaque fichier

### 0001 : les droits par défaut (règle P8, forme corrigée)

- **Il modifie** seulement les droits par défaut du rôle `postgres` (`pg_default_acl`) :
  - dans `public`, `anon` et `authenticated` ne reçoivent plus rien sur les nouvelles tables (MAINTAIN compris, nouveau dans Postgres 17), séquences et fonctions ;
  - dans tous les schémas, `public` ne reçoit plus le droit d'exécution des nouvelles fonctions. Ce droit est global : la ligne n'a pas de `in schema`.
- **Il ne change** aucun objet existant. `postgres` et `service_role` gardent leurs droits par défaut. Ceux du rôle `supabase_admin` (la plateforme) restent : `postgres` ne peut pas les changer.
- **La conséquence pour les migrations suivantes :** une nouvelle fonction d'entrée doit recevoir `grant execute on function public.<app>_…(…) to anon;` dans sa migration. Sinon, la page reçoit « permission denied for function ». C'est voulu (règle P4).
- **Une correction de la règle P8 :** le texte de la règle énumère les droits des tables sans MAINTAIN. Le fichier écrit `revoke all`, qui le comprend.

### 0002 : authenticated retiré, séquences fermées (règles P2 et P4)

- **Les séquences :** `public.gb_evenements_id_seq` et `public.snt_responses_id_seq` perdent tout droit pour `anon` et `authenticated`.
  - Ce sont les séquences de deux colonnes d'identité : Postgres les remplit sans vérifier de droit, et l'essai local le confirme (ajout d'une réponse de SNT 1er jour en `anon`, journal de Gombessa).
  - Le garde-fou s'arrête si l'une n'est pas une séquence d'identité.
- **Les fonctions de `public` qui appartiennent à `postgres` :**
  - chaque fonction qu'`anon` peut appeler reçoit d'abord un droit exprès pour `anon`, qu'il avait déjà ;
  - puis `authenticated` et `public` perdent le droit d'exécution ;
  - un contrôle, fonction par fonction, arrête tout si le droit d'`anon` a bougé ou si `authenticated` peut encore appeler la fonction.
- **Combien :** 28 fonctions perdent le droit d'`authenticated` avant l'étape 0 de Gombessa, 32 après. Les 6 fonctions d'Alien Python perdent aussi celui de `public`.
- **Ce qui reste, et pourquoi :**
  - les fonctions d'une extension ;
  - les fonctions dont une table se sert (contrainte, valeur par défaut, index, règle d'accès, vue), qui s'exécutent avec les droits de qui écrit. Aujourd'hui, c'est seulement `public.snt_taille_max`, la contrainte de taille des mots-clés de SNT 1er jour. Elle part avec sa table au n° 3 ;
  - le droit d'ajout d'`authenticated` sur `public.snt_responses` et la règle « Ajout d'une réponse » : c'est l'état accepté avec T36. Ils disparaissent au n° 3 (déplacement de SNT 1er jour).

### 0003 : le schéma commun (spécification des codes, § 1.10)

**Il crée, et ne modifie rien d'autre :**

| Objet | Ce que c'est |
|---|---|
| schéma `commun` | Ce qui sert à toutes les applications. Il n'est pas exposé à l'API, et `anon` comme `authenticated` n'y ont aucun droit. |
| table `commun.secret` | Une ligne : un sel de 32 octets, tiré une fois au hasard. **Ne se lit jamais** : ni par un agent, ni dans un message. On compte ses lignes, sans plus. |
| table `commun.essais` | Les échecs de saisie de code, par application, réseau, type (`eleve`, `enseignant`, `classe`, `creation`) et heure. Le réseau est une empreinte, jamais l'adresse. Les lignes de plus de 24 h sont effacées. |
| `commun.reseau()` | L'empreinte du réseau de la requête : SHA-256 de l'adresse (`cf-connecting-ip`, sinon le premier élément de `x-forwarded-for`), du sel et de la date du jour (UTC). Sans en-tête, par exemple dans l'éditeur SQL, l'adresse vaut « inconnu ». L'en-tête est à confirmer au premier essai en ligne. |
| `commun.essai_permis(app, type, max)` | Vrai si ce réseau a fait moins de `max` échecs de ce type dans l'heure. |
| `commun.noter_echec(app, type)` | Compte un échec (ou une création), fait le ménage des compteurs de plus de 24 h, et renvoie le nombre de l'heure. |
| `commun.debloquer_reseau(app)` | Remet à zéro les compteurs de ce réseau pour une application : c'est « débloquer le réseau » depuis l'espace enseignant·e. |
| `commun.echecs_heure(app)` | Le nombre d'échecs de l'heure dans une application, tous réseaux confondus, sans les créations : au-delà de 200, l'alarme. |
| `commun.menage_essais()` | Efface les compteurs de plus de 24 h. |
| vue `commun.registre` | La liste des tables de toutes les applications, avec leur description, l'indication « données d'élèves » et un nombre de lignes approché. Une table encore dans `public` est rangée selon son préfixe. |

- **Les fonctions internes :** toutes `security definer`, avec `set search_path = ''` et des noms complets. Personne n'a le droit de les appeler, sauf leur propriétaire `postgres`. Les fonctions d'entrée des applications, qui appartiennent aussi à `postgres`, s'en servent.
- **Les commentaires :** tout a son commentaire, que le tableau de bord affiche. Le contrôle c4 ne trouve rien à redire.
- **Un contrôle à la fin** arrête tout si quelque chose est ouvert à `anon` ou à `authenticated`, si une table n'a pas la RLS, ou si le sel n'a pas exactement une ligne.
- **Le fichier peut être relancé :** il ne crée que ce qui manque, et ne tire jamais un second sel.
- **Le registre dans le tableau de bord :** Table Editor, le schéma `commun`, puis `registre`.

### 0004 : l'ancien projet de Lagon Arena

- **Il retire** `usage`, `select` et `update` à `anon` sur `public.pantheon_id_seq`, la séquence de la colonne d'identité du Panthéon.
- **Rien d'autre ne change** : aucun objet `guilde_*`, aucune table, aucune fonction, aucun droit par défaut.
- **Ce qui restait :** les droits d'`authenticated` sur cette séquence, parce que la consigne de T42 se limitait à `anon` pour ce projet. Depuis le retrait de l'ancien Lagon Arena (collé et vérifié le 8/12, voir plus bas), cette séquence n'existe plus : elle est partie avec la table du Panthéon.

### 0005 : Court-circuit dans le registre (12/11)

- **Pourquoi :** Court-circuit prend le schéma `court_circuit` et le préfixe `cc_` (inscrits au registre des applications, `architecture/regles-supabase.md`, § 2). La vue `commun.registre` de `0003` ne lit que les schémas qu'elle nomme : sans `0005`, les tables de Court-circuit n'y apparaîtraient pas.
- **Il modifie** seulement :
  - la vue `commun.registre` (`create or replace view`) : `court_circuit` dans la liste des schémas, et `cc_` → `court_circuit` pour une table encore dans `public`. Les colonnes, leur ordre, `security_invoker`, le propriétaire, les droits et le commentaire de la vue ne changent pas ;
  - deux commentaires de colonne, qui nomment maintenant Court-circuit : `commun.registre.application` et `commun.essais.application`.
- **Il ne change** aucune table, aucune ligne, aucune fonction, aucun droit, aucune page.
- **Un contrôle à la fin** arrête tout si la vue s'ouvre à `anon` ou à `authenticated`, si elle perd `security_invoker`, ou si une table de `court_circuit` n'y est pas rangée.
- **L'inverse** rend la vue et les deux commentaires exactement comme `0003` les a créés. Il n'efface rien : les tables de Court-circuit restent, simplement absentes du registre.
- **Pour la prochaine application :** la même petite migration, avec son schéma et son préfixe (voir « Pour une application » plus bas).

### 0015 : « quizz » avec deux z (écrit le 14/12, T333 ; relu par un Gardien (T336) le 14/12 pour le code ; à montrer à l'enseignant ; pas collé)

**Ce que ça change à l'écran**, pour l'enseignant (décision du 7/12 : « Quizz avec deux z partout » ; « QCM reste QCM ») : les pages du site (bibliothèque, planque, moteur des avatars) écrivent « quizz » et « cours-quizz », mais pas encore partout. Au 14/12, 14 h, sur `main` (bc8ea98), 109 pages HTML de TD en ligne (60 de terminale, 49 de première ; aucune de `charte/`) affichent encore « Cours-quiz » à un z sous le QR code du cours-quizz (et dans son étiquette pour les lecteurs d'écran) : ce sont des pages générées avant le correctif du générateur des TD (`main` aacedcd, ce 14/12), à régénérer par les Ateliers, hors de cette migration. La bibliothèque affiche aussi les mots-clés de recherche des fiches (`assets/bibliotheque.js`, l. 1137-1138) : « cours-quiz » dans 21 fiches et « quiz » dans 27, à un z ; ce code n'est pas corrigé ici, car la branche `archi/t325-recherche-notions`, en attente de l'enseignant, modifie ce fichier. Dans la base, 32 textes du catalogue écrivent « cours-quiz ». `0015` change ces **32**, dans **4 tables**, et rien d'autre. Où ils s'affichent **aujourd'hui** (vérifié page par page le 14/12) :
- **3 descriptions d'objets d'avatar** (`commun.elements`) : le chapeau-pion, le dé de la Flottille, la flamme apprivoisée (« Se gagne avec un haut fait : Suis ton premier cours-quizz jusqu’au bout, en classe. »…) : servies aux pages par `commun_catalogue`, mais **affichées par aucune page** (la boutique et les trophées de la planque montrent le nom de l'objet et une phrase écrite par la page, `assets/planque.js`) ;
- **3 descriptions de hauts faits de QuizzNSI** (`commun.hauts_faits`) : Jusqu’au bout, Tour du plateau, Rebond : **le seul texte affiché aujourd'hui**, dans la planque de l'élève, onglet « Hauts faits », partie QuizzNSI (si une de ses classes utilise QuizzNSI, ou s'il ou elle a gagné un de ces hauts faits). « Ma classe » ne montre que les noms des hauts faits des camarades, l'espace enseignant·e aussi ;
- **1 ligne du barème** (`commun.baremes`, `quizz_nsi` / `cours_quiz_suivi`) : « Cours-quizz suivi jusqu'au bout » : **affichée par aucune page** ; le journal des crédits de l'élève prend le nom de l'activité, et celui du barème seulement pour un gain sans activité inscrite, que ce barème refuse ;
- **25 noms d'activités reconnues** (`commun.activites`, `quizz_nsi`) : « Cours-quizz : Graphes »… : **affichés par aucune page aujourd'hui** ; ils s'afficheront dans le journal des crédits de la planque (« D'où viennent tes crédits ») quand QuizzNSI donnera des crédits, par ses séances (`0011`, à réécrire). Le 14/12, QuizzNSI ne peut pas en donner (`accord_par_page` faux, aucune fonction de séance) et la base n'a aucun gain de QuizzNSI (`count(*)`). Le journal de la classe, dans l'espace enseignant·e, montre l'application et la clé de l'événement (« QuizzNSI : cours quiz suivi »), pas ces noms.

**Ce qui ne change pas :** aucune clé (`quiz:graphes`, `cours_quiz_suivi`, `jusqu-au-bout`, `quizz_nsi`…), aucune table, colonne, fonction ni droit ; les commentaires techniques des tables (que les élèves ne voient pas) gardent « cours-quiz ». **Aucun effacement, aucune donnée d'élève** lue, écrite ou nouvelle : un gain pointe vers l'activité par sa clé, et affichera le nouveau nom. Risque accepté, inchangé : l'espace enseignant·e reste ouvert tel quel (24/11).

**Comment :** chaque texte est changé **par sa clé, et seulement s'il est exactement le texte attendu** (une table de travail de 32 lignes « avant → après », effacée à la fin de la transaction ; aucun remplacement sur toute une table). Avant toute modification, le fichier s'arrête si une ligne manque ou si un texte n'est pas celui attendu (il nomme la ligne), si la migration est déjà là (« déjà là »), ou si le rôle n'est pas `postgres`. Le contrôle final annule tout si les 32 textes ne sont pas à deux z, ou si un texte affiché du catalogue garde « quiz » à un z.

**L'inventaire** (14/12, T333) : les fichiers SQL du dépôt (`0007`, `0010`, `0014`) et la base réelle (lecture du catalogue seulement : éléments, hauts faits, barèmes, activités, emplacements, applications, et le corps des fonctions) donnent les mêmes 32 textes. Aucune fonction ne contient « quiz » à un z ; aucun autre texte affiché n'en contient.

**`0010` et `schema.sql` :** `0010-catalogue.sql` **n'est pas réécrit** : c'est le fichier collé le 8/12, octet pour octet (empreinte plus haut). `schema.sql`, le script complet, change dans le même commit : `scripts/supabase_schema.py` y ajoute la partie I (le texte de `0015`, tel quel, après `0010` et `0014`).

**Retour en arrière :** `0015-quizz-deux-z-inverse.sql` remet les 32 textes à un z, par leur clé, seulement s'ils sont exactement ceux que `0015` a mis ; il s'arrête sans rien modifier si `0015` n'est pas là. À passer avant les inverses de `0014` et de `0010`.

**Vérification (en lecture) :** `0015-quizz-deux-z-verification.sql`, 8 contrôles : les textes à deux z (3/3/1/25), 0 texte du catalogue à un z, les clés gardées (25 activités `quiz:…`, le barème à 15, les 3 hauts faits, les 3 objets), le catalogue sans perte (148 éléments, 33 hauts faits, 9 barèmes, 134 activités : les comptes du 14/12, qu'une migration qui ajoute au catalogue changera), RLS partout. Lancée sur la base réelle le 14/12 (avant le collage, en lecture) : « ÉCART » pour les deux premiers (0/0/0/0 et 32), « ok » pour les six autres, comme attendu.

**Après le collage, ce qui devient vrai :** les conditions des trois objets de QuizzNSI dans `assets/equipage.js` (« cours-quizz ») et la note de `assets/equipage.js` et de `charte/applis.md` qui dit les conditions alignées sur la migration 0010 redeviennent exactes (elles le sont pour le texte dès le collage ; la mention « 0010 » est à compléter par « et 0015 », par le Designer). Avant le collage, la planque montre « cours-quiz » dans l'onglet « Hauts faits » (les 3 descriptions de QuizzNSI), et le moteur « cours-quizz » : c'est l'écart que `0015` comble à l'écran ; les 29 autres textes changent avant d'être affichés.

**Essai local** (14/12, PostgreSQL 16, `scripts/tests/test_supabase_0015.py`, données inventées) : base construite comme la réelle (socle, Calendrier, `0007`, `0008`, `0010`, `0014`) ; son empreinte du schéma `commun` (`scripts/supabase_empreinte_commun.sql`, plus le détail des activités) est **identique à celle de la base réelle**, genre par genre, sauf les droits des fonctions (`service_role`, attendu). Puis : refus sans rien modifier par un autre rôle, si un texte a changé, si une ligne manque ; `0015` passe : seules les données de 4 tables changent, 8 « ok » sur 8 ; un compte inventé voit « Cours-quizz : Graphes » dans le journal de ses crédits ; **une seconde application s'arrête (« déjà là ») sans rien modifier** ; l'inverse rend exactement l'empreinte de départ, et relancé s'arrête ; `0015` se recolle ; `schema.sql` dans une base neuve donne la même empreinte qu'après `0015`.

| Fichier (14/12, T338 : commentaires corrigés après la relecture T336 ; code inchangé) | sha256 |
|---|---|
| `0015-quizz-deux-z.sql` | `13e34b34b22960b2d4137e3e1a6302a64c53139d8fa395ac96260b2e58aa3054` |
| `0015-quizz-deux-z-verification.sql` | `060bd5974cc8ef65f234c0ba51f27ae78bda3afb2610210ed76a79d61f026d22` |
| `0015-quizz-deux-z-inverse.sql` | `def0f47063150df9ee59321a10caf20f5b3274a4342aa093f729b438080f3334` |

### 0014 : le haut à gagner (proposé le 1/12, T217 ; collé le 8/12)

**Ce que ça change**, pour l'enseignant (décision du 1/12 : le tee-shirt noir à tête de mort est un vrai haut à gagner) :

- Le catalogue reçoit un emplacement « Le haut », d'un genre nouveau, `tenue` (le contrôle du genre accepte `objet`, `compagnon` et `tenue`), et un élément : « Tee-shirt noir à tête de mort », famille `classe` (les gimmicks de la classe), accès `haut_fait`, sans prix, sans haut fait associé pour l'instant. Il ne s'achète pas ; il s'offre par « Offrir un trophée » (fonction de `0010`, qui le propose dès lors avec les 9 autres trophées de la classe), et pourra se gagner par un haut fait plus tard.
- `commun.verifier_avatar` refuse un haut **inscrit au catalogue** (emplacement `haut`) que le compte n'a ni libre ni débloqué. Les hauts absents du catalogue (tee-shirt, maillots, veste…) restent gratuits pour tout avatar. Un haut glissé parmi les objets est refusé, comme avant (l'emplacement `haut` n'est pas un objet).
- Un compte qui porterait déjà ce haut sans l'avoir reçu retrouve le haut par défaut. Au collage du 8/12, la base n'avait aucun compte (lecture du même jour) : aucune ligne n'a donc été modifiée, et l'export des tables (**règle M8**) était inutile. Pour une relance sur une autre base, on compte d'abord en lecture les comptes qui portent ce haut (`select count(*) from commun.comptes where avatar ->> 'haut' = 'tshirt_tete_de_mort';`, attendu : 0) ; s'il en donne plus de 0, on ne colle pas et l'enseignant·e décide (export d'abord, ou non). Le collage affiche aussi ce nombre (une `NOTICE`), mais l'éditeur SQL ne la montre pas toujours : c'est le comptage qui fait foi.
- Les commentaires de `commun.emplacements` (table et genre), de `commun.elements` (le catalogue compte désormais des hauts à gagner), de la fonction et de `commun.comptes.avatar` sont mis à jour.
- Aucune table, colonne, fonction d'entrée ni droit nouveau. **Données d'élèves nouvelles : aucune** (le motif d'un trophée offert est celui de `0010`).

**Risques acceptés :** l'espace enseignant·e est ouvert à tous (décision du 24/11) : qui en crée un peut offrir ce trophée aux comptes de ses propres classes, le sien compris ; c'est visible au journal de la classe.

**Avant le collage du 8/12** (le trou que `0014` a fermé) : les hauts n'étaient pas vérifiés, et un·e élève aurait pu inscrire ce haut à son avatar en écrivant sa requête à la main (`commun_porter`), sans passer par la page, qui ne le proposait pas. Le moteur d'avatars de `main` ne le dessinait pas, et le moteur 2.3 (T214), qui le dessine, n'a été publié qu'après le collage de `0014` : il n'y a donc eu aucune fenêtre où ce tee-shirt se voyait sans avoir été offert. Aucun compte n'existait d'ailleurs à ce moment.

**Retour en arrière :** `0014-haut-a-gagner-inverse.sql`, refusé dès que le tee-shirt a été offert (rien n'est retiré à un·e élève). Il remet la vérification de `0007` mot pour mot, retire l'élément et l'emplacement, et le contrôle du genre d'avant. Essayé : l'empreinte des métadonnées du schéma `commun` (fonctions, tables, contraintes, commentaires, droits, lignes du catalogue) est identique à celle d'avant `0014`.

**Vérifier :** `0014-haut-a-gagner-verification.sql`, en lecture (11 contrôles ; le 9e compte 5 commentaires à jour). Sur la base réelle, le 8/12 : 11 « ok » sur 11 (Gardiens T273 et T278).

**Essai local** (1/12, PostgreSQL 17.11, base reconstruite comme le 25/11 puis `0010`, comptes et classe inventés) : `0014` refusé sans `0010` et relancé ; avant `0014`, un haut à gagner écrit à la main passe (le trou) ; au collage, ce compte revient au haut par défaut (« 1 ») ; ensuite : haut à gagner non reçu refusé, haut hors catalogue accepté, haut glissé dans les objets refusé, tee-shirt offert par « Offrir un trophée » puis accepté, un haut du catalogue libre accepté et, retiré du catalogue, refusé ; inverse refusé après un trophée offert ; puis, le trophée retiré à la main dans l'essai (ligne de `commun.elements_debloques` effacée, haut ôté de l'avatar du compte inventé), inverse appliqué, empreinte identique ; `0014` se recolle.

### 0010 : le catalogue (collé le 8/12)

Le fichier dit lui-même ce qu'il fait, en dix points, en tête. En bref : les éléments de l'avatar et leurs prix (40 crédits, 100 pour le dos et les effets), les pièces libres (bandana, kishali), les trophées de la classe, les objets des applications et de saison ; les hauts faits et ce qu'ils débloquent ; les activités reconnues (feuilles de TD, cours-quiz) ; « Offrir un trophée » avec un motif court ; l'archivage des classes ; les index des clés étrangères ; le verrou du plafond de 150 crédits par jour. **Données d'élèves nouvelles** : le motif d'un trophée offert (texte libre de 3 à 80 caractères) et l'enseignant·e qui l'a offert. **Risques acceptés** : les feuilles de TD déclarent elles-mêmes « feuille validée » (jusqu'à 150 crédits par jour et 3 hauts faits sans faire les feuilles, 20/11) ; l'espace enseignant·e est ouvert à tous (24/11).

- **Son inverse** (`0010-catalogue-inverse.sql`, écrit le 8/12 par T276, fabriqué par `scripts/supabase_inverse_0010.py`) remet mot pour mot les 5 fonctions de `0007` et `0008` que `0010` remplace, retire ses 2 fonctions, ses 4 colonnes et ses 10 index, et vide le catalogue jusqu'au margouillat. Il refuse, sans rien modifier, si `0014` est là, dès qu'un élément a été débloqué ou un haut fait gagné, si une classe est archivée, ou si le catalogue n'est pas exactement celui de `0010`.
- **Sa vérification** (`0010-catalogue-verification.sql`, lecture) : 19 contrôles, avec deux colonnes d'attendus (juste après `0010`, après `0014`) ; elle reconnaît l'état de la base (l'emplacement « haut ») et compare à la bonne colonne.

### La remise à zéro des comptes (préparée le 8/12, T276)

`remise-a-zero-des-comptes.sql`, à coller par l'enseignant dans l'éditeur SQL de la base unique, **après** la publication de l'avatar dans les applications prioritaires (décision du 8/12), à un moment sans élève connecté·e. **Irréversible** : aucune sauvegarde sur l'offre gratuite.

- **Il vide** tous les comptes d'élèves et d'enseignant·e·s, et ce qui en dépend : compte commun (12 tables : comptes, codes, sessions, liens, inscriptions, classes et leurs liens, enseignant·e·s et leurs liens, éléments débloqués, hauts faits gagnés, journal de l'XP), Expédition Gombessa (4 tables `gb_`), Alien Python (3 tables `alien_`), Lagon Arena (8 tables : salles, secrets, joueurs, jetons, programmes, scores, et, sur décision de l'enseignant du 8/12 (« Tout effacer »), le Panthéon et les compteurs de l'accueil), Court-circuit (élèves, programmes), Calendrier des vacances (7 tables, calendriers et cases compris : ils appartiennent aux espaces d'enseignant·e·s).
- **Il garde** les référentiels et ce qui n'est pas un compte : `commun.applications`, `mots`, `emplacements`, `elements`, `hauts_faits`, `recompenses`, `baremes`, `activites`, `secret`, `essais` (compteur d'échecs par réseau, sans compte, effacé seul en 24 h), `menage` ; les mots et le ménage de Court-circuit et du Calendrier ; la table du mot de passe d'administration du Panthéon de Lagon Arena (`lagon.pantheon_admin`, un réglage), gardée **vide** : aucun mot de passe n'a été choisi (0 ligne le 8/12) ; on en choisit un, le jour venu, par `select lagon.definir_mot_de_passe_admin('…');` dans l'éditeur SQL ; les réponses du questionnaire de SNT 1er jour (`snt_responses`, exception décidée par l'enseignant le 8/12). En tout : 36 tables vidées, 17 gardées. Le fichier donne, table par table, « vidée » ou « gardée » et la raison.
- **Hello GO** (`grand_oral`, fonctions `go_`) : rien n'est touché ; le fichier relève avant et après ses lignes et la définition de ses tables et fonctions, et annule tout si elles ont changé.
- **Ce qui serait perdu, lu le 8/12 par `count(*)`** : Gombessa 1 espace d'enseignant·e, 1 classe, 25 élèves et 2 840 événements ; Court-circuit 4 élèves et 3 programmes ; Lagon Arena les 4 compteurs de l'accueil (et le Panthéon, vide) ; rien d'autre (compte commun, Alien Python, salles de Lagon Arena et Calendrier sont vides).
- **Les compteurs de Lagon Arena** : effacés (lignes supprimées), pas remis à zéro. `lagon.compter` et `lagon.menage` recréent chaque ligne au premier usage (`insert … on conflict`), `lagon_statistiques` lit chaque nombre avec `coalesce(…, 0)`, et l'accueil (`js/accueil.js`) n'affiche pas la boîte des nombres tant qu'ils valent 0. Essayé : après la remise à zéro, `lagon_statistiques()` renvoie 0 partout, puis la ligne du ménage et celle des salles reviennent dès le premier appel et la première salle créée.
- **Les garde-fous** : le bon rôle et la bonne base ; chaque table du plan existe, et chaque table d'application est dans le plan (sinon une migration est passée : arrêt, le fichier est à revoir) ; aucune table gardée ni de Hello GO ne dépend d'une table vidée ; aucun déclencheur. Puis verrou en écriture, nombres d'avant, effacement des enfants vers les parents, et contrôle final : chaque table vidée est vide, chaque table gardée a le même nombre de lignes, Hello GO est identique ; sinon tout est annulé. Le bilan « avant → après » s'affiche à la fin : c'est la dernière requête, après `commit;`, et elle ne fait que lire (choix du 8/12, pour que l'éditeur l'affiche). La règle M3 vise les migrations ; ce fichier n'en est pas une, et l'outil du Gardien répond « M3 NON », ce qui est attendu : le Gardien (T278) a jugé l'écart acceptable (la requête ne lit que les tables temporaires de la session, et en cas d'arrêt l'éditeur montre le vrai message, jamais un faux bilan). Lu sur la base réelle le 8/12 (requêtes du garde-fou en lecture) : 53 tables au plan, aucune manquante, aucune inconnue, aucune clé à risque, aucun déclencheur.
- **À revoir si une migration passe d'ici le collage** : toute migration qui ajoute, déplace ou retire une table d'application (Gombessa ou Alien dans leur schéma, `0011`, `0012`, `0013`, `vacances_0003`, le rattachement de Lagon Arena ou de Court-circuit au compte commun, un schéma `snt_`) fait refuser le fichier : on met le plan à jour (une ligne par table, « vidée » ou « gardée »), on le refait relire. Une migration qui ne fait qu'ajouter au catalogue (des éléments, des hauts faits) ne change rien.
- **Vérifier** : `remise-a-zero-des-comptes-verification.sql` (lecture) : chaque table vidée à 0, les autres à comparer au bilan ; il rappelle les nombres du 8/12.
- **Quand le montrer** (décision du chef d'orchestre, par délégation, 8/12) : ce fichier n'est montré à l'enseignant qu'au moment de le coller, après une nouvelle relecture par un Gardien ; d'ici là, il changera si `0011` ou `vacances_0003` ajoutent des tables.

### Le retrait de l'ancien Lagon Arena (préparé le 8/12, T276 ; collé et vérifié le 8/12)

`ancien-projet/retrait-lagon-arena.sql`, à coller par l'enseignant dans l'éditeur SQL de **l'ancien projet** (« Lagon Arena », `gkyvaugipddjqjvvpopw`), jamais dans la base unique (le fichier le refuse). Demande de l'enseignant du 8/12 : « Guilde sert, mais plus Lagon Arena sur cette base. » **Irréversible.**

**Collé par l'enseignant le 8/12 vers 11:10 (heure de Mayotte). Le bilan est conforme. La vérification (A2), collée vers 11:24, l'est aussi : 6 « ok » sur 6 ; la Guilde comme au bilan (RLS active, 5 objets, 3 fonctions ouvertes à `anon`, 1 ligne). Le retrait est terminé : l'ancien projet ne garde que la Guilde.**

- **Il retire** les 9 tables de l'ancien jeu (`salles`, `salles_secret`, `joueurs`, `joueurs_secret`, `tortues`, `scores`, `compteurs`, `pantheon`, `admin_secret`), avec leurs index, contraintes, règles d'accès, droits et la séquence du Panthéon (aucune n'est dans la publication du temps réel : lu le 8/12), et toutes les fonctions qui portent l'un des 32 noms de l'ancien jeu (liste tirée du dépôt `lagon-arena` : `supabase.sql` jusqu'au commit `8c6ed83`, et `lagon_0001`).
- **Ce qui est perdu** (lu le 8/12 par `count(*)` dans l'ancien projet, sans aucune valeur) : l'historique des salles de l'ancien jeu, soit 7 salles, 70 joueur·euse·s, 67 programmes de tortues et 110 scores (et leurs secrets) ; l'ancien Panthéon, 4 entrées, que l'enseignant a choisi de ne pas reprendre (« On repart avec un panthéon de 0 », 19/11 ; lu le 8/12 : `lagon.pantheon` compte 0 ligne dans la base unique) ; les anciens compteurs de l'accueil, déjà recopiés le 19/11 (lu le 8/12 : `lagon.compteurs` compte 4 lignes dans la base unique, que la remise à zéro effacera ensuite). **Aucun mot de passe n'est perdu** : `admin_secret` est vide (0 ligne), l'ancien projet n'en a jamais eu.
- **La Guilde** (tout objet `guilde_…`) : seulement lue ; le fichier relève avant et après chaque objet (définition, droits, règles, déclencheurs, propriétaire) et le nombre de lignes de chaque table, et annule tout si quelque chose a changé.
- **Il s'arrête sans rien modifier** : mauvais rôle ; base unique (schéma `commun` ou `lagon`) ; plus aucune table de l'ancien jeu (déjà retiré) ; un objet de `public` qui n'est ni de l'ancien jeu ni de la Guilde (il le nomme) ; un objet de la Guilde qui se sert de l'ancien jeu (code de fonction, règle, vue, clé étrangère, valeur par défaut). Aucun `cascade` : une dépendance oubliée arrête tout au lieu d'emporter autre chose.
- **La liste a été confirmée le 8/12.** L'enseignant a collé `ancien-projet/retrait-lagon-arena-lecture.sql` (lecture seule : noms et sortes des objets de `public`, règles, déclencheurs, aucune valeur ni aucun nombre de lignes) ; le retour est conforme : les 9 tables de l'ancien jeu, la séquence du Panthéon (celle de la colonne d'identité `pantheon.id`), 32 noms de fonctions, tous dans la liste du fichier, et, pour le reste, seulement la table `guilde_progression` et 4 fonctions `guilde_…` ; aucun type, aucun déclencheur. Le même jour, un Gardien (T278) a lu les métadonnées de l'ancien projet : conformes, et le garde-fou du fichier, rejoué en lecture, n'y trouve aucun objet inattendu. Le fichier ne devine rien pour autant : il compare `public` à ses listes et s'arrête au moindre objet inattendu. En résumé, la requête de lecture :

  ```sql
  -- Lecture seule, dans l'ancien projet : les objets de public (hors extensions)
  select 'relation' as genre, c.relname as nom, c.relkind::text as sorte from pg_class c
   where c.relnamespace = 'public'::regnamespace and c.relkind in ('r','p','v','m','S','f','c')
     and not exists (select 1 from pg_depend d where d.objid = c.oid and d.deptype = 'e')
  union all select 'fonction', p.oid::regprocedure::text, p.prokind::text from pg_proc p
   where p.pronamespace = 'public'::regnamespace and not exists (select 1 from pg_depend d where d.objid = p.oid and d.deptype = 'e')
  order by 1, 2;
  ```

- **Le bilan** est la dernière requête, après `commit;` : elle ne fait que lire (même choix que pour la remise à zéro).
- **Vérifier** : `ancien-projet/retrait-lagon-arena-verification.sql` (lecture) : plus aucun objet de l'ancien jeu, plus rien hors de la Guilde dans `public`, rien de l'ancien jeu dans le temps réel ; la Guilde à comparer au bilan (3 de ses fonctions sont appelables par `anon` : `guilde_empreinte` ne l'est pas).
- **Après** : la page de Lagon Arena perd sa compatibilité avec l'ancienne forme (`js/db.js`), et le retour à l'ancien projet n'est plus possible (étape 8 du déménagement, dépôt `lagon-arena`).

## Avant

*Cette section et la suivante décrivent la marche suivie le 11/11 ; elles restent comme modèle pour une relance ou pour une copie.*

1. **L'enseignant lit le SQL exact** des quatre fichiers et donne son accord.
2. Rien d'autre : aucune donnée n'est modifiée.

## Appliquer

1. **Le chef d'orchestre** applique chaque fichier avec `apply_migration` : le bon projet, le nom de migration du tableau, et le contenu du fichier sans sa première ligne (`begin;`) ni sa dernière (`commit;`).
2. **Supabase demande une confirmation** avant d'appliquer : l'enseignant l'accepte.
3. **Une ligne va au journal** : date, projet, migration, résultat de la vérification (règle M5).

Dans l'éditeur SQL de Supabase, on colle le fichier tel quel, puis Run.

## Vérifier (métadonnées seulement)

Les requêtes du § 6 des règles. Les résultats attendus, après `0001` à `0003` sur le projet cible :

| Requête | Attendu |
|---|---|
| a. tables sans RLS | aucune |
| b. règles d'accès | une seule : « Ajout d'une réponse » sur `public.snt_responses` |
| c. droits directs | seulement INSERT sur `public.snt_responses`, pour `anon` et `authenticated` |
| c2. séquences | aucune ouverte à `anon` ni à `authenticated` |
| c3. schémas des applications | `commun` : `false` (les autres schémas n'existent pas encore) |
| c4. commentaires | aucune table ni colonne sans commentaire |
| d. fonctions appelables par `anon` | **inchangées** : 29 avant l'étape 0 de Gombessa, 33 après |
| f. droits par défaut de `public` | plus rien pour `anon` ni `authenticated` |

**Pour le schéma commun :**

```sql
-- le sel existe, sans le lire (attendu : 1)
select count(*) from commun.secret;
-- personne d'autre que postgres ne peut appeler une fonction de commun (attendu : 0)
select count(*) from pg_proc p where p.pronamespace = 'commun'::regnamespace
  and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute')
       or exists (select 1 from aclexplode(p.proacl) a where a.grantee = 0));
```

**Pour 0005** (attendu : `true`, `true`, puis 4 lignes `court_circuit` une fois la migration de Court-circuit appliquée, 0 avant) :

```sql
select pg_get_viewdef('commun.registre') like '%court_circuit%' as schema_lu,
       not has_table_privilege('anon', 'commun.registre', 'select') as ferme;
select application, schema_nom, table_nom, donnees_eleves from commun.registre where application = 'court_circuit';
```

**Pour 0004, sur l'autre projet** : jusqu'au 8/12, `select has_sequence_privilege('anon', 'public.pantheon_id_seq', 'usage, select, update');` rendait `false`. Depuis le retrait de l'ancien Lagon Arena (8/12), la séquence n'existe plus et cette requête échoue (« relation does not exist ») ; on vérifie donc qu'elle est bien partie (attendu : `true` ; lu le 14/12 : seule `guilde_progression` reste dans `public`) :

```sql
select to_regclass('public.pantheon_id_seq') is null as sequence_retiree;
```

**Les conseillers (`get_advisors`) :**
- 0029 (fonction `security definer` appelable par `authenticated`) disparaît ;
- 0028 reste pour les fonctions d'entrée des pages : 27 avant l'étape 0 de Gombessa, 31 après ;
- 0008 (RLS sans règle) compte `commun.essais` et `commun.secret` en plus : c'est voulu ;
- aucun 0010 : la vue `commun.registre` est `security_invoker`.

## Les fonctions des pages, qui restent appelables par anon (règle M7, état du 11/11)

| Page | Ce qu'elle appelle | Après le n° 2 |
|---|---|---|
| SNT 1er jour (dépôt `snt-premier-jour`, `7242eb7`) | `snt_nuage()`, et l'ajout direct dans `snt_responses`, qui passe par la contrainte `snt_taille_max` | inchangé |
| Expédition Gombessa (dépôt `gombessa`, `646c38a`), après l'étape 0 | `gb_classe_par_code`, `gb_connexion`, `gb_equipage`, `gb_inscription`, `gb_journal`, `gb_presence`, `gb_prof_classes`, `gb_prof_creer_classe`, `gb_prof_creer_espace`, `gb_prof_eleves`, `gb_prof_evenements`, `gb_prof_flux`, `gb_prof_modifier_classe`, `gb_prof_modifier_espace`, `gb_prof_nouveau_code`, `gb_prof_nouveau_code_classe`, `gb_prof_nouvelle_cle`, `gb_prof_ouvrir`, `gb_prof_renommer_eleve`, `gb_prof_supprimer_classe`, `gb_prof_supprimer_eleve`, `gb_prof_supprimer_espace`, `gb_reprise`, `gb_sauvegarde` (24) | les 24 restent appelables |
| Alien Python (`snt/fichiers/alien-python/`) | `alien_class_view`, `alien_create_class`, `alien_join_class`, `alien_save_progress`, `alien_student_login`, `alien_teacher_overview` | inchangé |
| Lagon Arena (`lagon-arena`, `c3d8acd`), ancien projet | 26 fonctions, dont `pantheon_classe`, et la lecture directe de `salles`, `joueurs`, `tortues` et `scores`. La migration du Panthéon automatique est appliquée depuis le 10/11 à 23:09 (`lagon_0001_pantheon_automatique`, version 20261110200903) : `pantheon_classe` est en ligne, `security definer`, appelable par `anon` (métadonnées du 11/11). | inchangé : les 26 restent appelables par `anon` |

Le contrôle, nom par nom (attendu : `true` partout) :

```sql
select f, exists (select 1 from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname = f
                  and has_function_privilege('anon', p.oid, 'execute')) as appelable
from unnest(array['snt_nuage', 'alien_join_class', 'gb_connexion' /* … la liste du tableau */]) f;
```

## Revenir en arrière

- **Dans l'ordre inverse :** `0005-…-inverse.sql`, `0003-schema-commun-inverse.sql`, puis `0002-…-inverse.sql`, puis `0001-…-inverse.sql`. Chacun passe aussi seul : `0003-…-inverse.sql` supprime la vue, il n'a pas besoin de `0005-…-inverse.sql` avant lui. Pour l'autre projet : `0004-…-inverse.sql`.
- **`0005-registre-court-circuit-inverse.sql` n'efface rien** : il rend la vue de `0003`.
- **`0003-schema-commun-inverse.sql` efface le sel et les compteurs d'essais.** Ce ne sont pas des données d'élèves : les compteurs repartent de zéro.
  - Il s'arrête, sans rien modifier, si le schéma contient un objet d'une autre migration, ou si une fonction d'application se sert déjà de `commun`. Il faut alors d'abord défaire la migration de cette application.
- **Les inverses rendent exactement l'état d'avant :** métadonnées, droits d'`anon` et d'`authenticated`, droits par défaut (voir l'essai local).

## Le script complet `schema.sql` (règle M2)

- **Pour qui :** un·e collègue qui installe sa copie. On le lance dans un projet neuf, avant le script complet d'une application.
- **Ce qu'il contient :** le texte de `0001`, de `0003` et de `0005` (parties A, B et C), sans le contrôle du projet de l'enseignant ; pour `0005`, sans son garde-fou, puisque celui de `0003`, en tête, vérifie déjà le rôle et l'origine du registre. La vue est donc créée par B, puis remplacée par C, dans la même transaction. `0002` n'y est pas : il corrige des objets qui existaient déjà.
- **Il ne se modifie pas à la main :**
  - on le fabrique avec `python3 scripts/supabase_schema.py` ;
  - `python3 scripts/supabase_schema.py --verifier` dit s'il est à jour ;
  - il change dans le même commit que les migrations.
- **`0010` et `0014` y sont depuis T276** (parties G et H), texte recopié tel quel à partir de leur garde-fou (ni l'un ni l'autre n'a de contrôle du projet de l'enseignant). Essai : `schema.sql` dans une base neuve donne la même empreinte du schéma `commun` que les migrations, et que la base réelle (hors `service_role`) ; relancé, il s'arrête au garde-fou de E sans rien modifier.
- **`0015` y est depuis T333** (partie I), texte recopié tel quel à partir de son garde-fou ; `0010` reste le fichier collé. Essai : `schema.sql` dans une base neuve donne la même empreinte que les migrations jusqu'à `0015`.

## Pour une application : se servir du compteur

Une fonction d'entrée qui vérifie un code (spécification des codes, § 1.10) :
- elle est `security definer`, appartient à `postgres` et a `set search_path = ''` ;
- elle ne lève pas d'exception sur un échec, qui annulerait le compteur : elle répond `{ "ok": false }`.

```sql
if not commun.essai_permis('gombessa', 'eleve', 20) then
  return json_build_object('ok', false, 'message',
    'Trop d''essais depuis ce réseau. Attends un peu, ou demande ton code à ton enseignant·e.');
end if;
select … into e from gombessa.eleves where code = v_code;
if not found then
  perform commun.noter_echec('gombessa', 'eleve');
  return json_build_object('ok', false, 'message', 'Code inconnu.');
end if;
```

- **Les seuils, par heure et par réseau :** 20 pour un code d'élève, 10 pour un code d'enseignant·e, 30 pour un code de classe, 60 créations.
- **Débloquer le réseau :** la fonction `<app>_prof_debloquer_reseau(code)` vérifie le code de l'enseignant·e, puis appelle `commun.debloquer_reseau('<app>')`.
- **L'alarme :** l'espace enseignant·e affiche un bandeau si `commun.echecs_heure('<app>')` dépasse 200.
- **Ne jamais** faire `grant usage on schema commun`, ni donner un droit sur un objet de `commun`.
- **Le registre :** une nouvelle application, inscrite au registre des applications (préfixe, schéma, liste de mots), demande une petite migration du socle, sur le modèle de `0005`, pour que `commun.registre` lise son schéma et son préfixe.

## Ce que fait l'enseignant

1. **Lire et accepter le SQL** des quatre fichiers : fait le 11/11 à 16:29.
2. **Accepter la confirmation de Supabase** au moment où le chef d'orchestre applique : fait le 11/11.
3. **Renommer le projet** en « Babash - applications » (Project Settings, puis General, puis Project name) : fait (nom lu le 8/12). L'adresse et l'identifiant du projet n'ont pas changé : aucune page n'a été touchée.

## L'essai local (10/11/2026)

- **Sur un PostgreSQL 17.11, comme en ligne**, avec les rôles et les droits par défaut de Supabase et le chemin de recherche relevé en ligne.
- **Les deux projets reproduits :**
  - structure, fonctions (avec leur code), droits, règles et droits par défaut, à partir des scripts des dépôts, complétés par les métadonnées en ligne ;
  - l'empreinte des métadonnées locales est identique à celle relevée en ligne, catégorie par catégorie ;
  - aucune donnée réelle : les données sont inventées et ajoutées en `anon`, comme les pages.
- **Les essais :**
  - application dans les deux ordres avec l'étape 0 de Gombessa, comme dans l'éditeur SQL et comme `apply_migration` ;
  - contrôles des règles et des droits, scénario de chaque page en `anon`, scénario du schéma commun ;
  - relance sans effet ;
  - inverses : retour exact à l'état d'avant ;
  - nouvelle application ;
  - garde-fous : mauvais projet, mauvais rôle, schéma `commun` venu d'ailleurs, retour refusé quand une application se sert de `commun` ;
  - `schema.sql` dans un projet neuf : le même socle que les migrations.
- **Le résultat :** 343 contrôles, 0 échec.

## L'essai local de 0005 (12/11/2026)

- **Sur un PostgreSQL 16 local**, avec les rôles de Supabase (`anon`, `authenticated`, `service_role`), `pgcrypto` dans `extensions`, `0001` et `0003` appliqués, et des données inventées. Pour Postgres 16, qui ne connaît pas le droit MAINTAIN, le mot est retiré de la copie d'essai seulement.
- **Les essais :**
  - `0005` avant, puis après la migration de Court-circuit : les 4 tables de `court_circuit` sont rangées (avec « données d'élèves » oui ou non), une table `cc_…` de `public` aussi, et les autres lignes ne changent pas ;
  - la vue reste fermée à `anon` et à `authenticated`, `security_invoker`, avec le même propriétaire, les mêmes droits et le même commentaire ;
  - relance sans effet ; l'inverse rend exactement la vue et les commentaires de `0003`, et se relance ; `0003-schema-commun-inverse.sql` marche encore après `0005` ;
  - garde-fous : mauvais rôle, mauvais projet, registre venu d'ailleurs, `0003` absent ;
  - `schema.sql` dans un projet neuf : le même registre et les mêmes droits que `0001`, `0003` et `0005` ; puis le script complet de Court-circuit et son scénario en `anon`.
- **Le résultat :** 34 contrôles, 0 échec, et 78 pour le scénario de Court-circuit.

## L'essai local de T276 (8/12/2026)

Sur un PostgreSQL 16 local (le mot `maintain`, propre à Postgres 17, retiré des copies d'essai seulement), avec les rôles de Supabase et `pgcrypto` dans `extensions`, et des données **inventées**.
- **`0010`** : socle, `0007`, `0008`, puis `0010` (le fichier versé) et `0014` ; empreinte du schéma `commun` identique à celle de la base réelle (hors `service_role`). Vérification de `0010` : 19 « ok » juste après `0010`, 19 « ok » après `0014`, et 19 « ok » sur la base réelle (en lecture).
- **L'inverse de `0010`** : refusé avec `0014` ; refusé après un achat, un haut fait gagné, une classe archivée, un haut fait ajouté par une autre migration ; appliqué sur une base propre (après l'inverse de `0014`) : empreinte identique à celle d'avant `0010` ; `0010` se recolle ensuite, empreinte identique.
- **`schema.sql`** dans une base neuve : empreinte identique aux migrations ; relancé, il s'arrête sans rien modifier.
- **La remise à zéro** : base locale complète (socle, `0010`, `0014`, puis les scripts complets de Gombessa, Alien Python, Court-circuit, Lagon Arena, du Calendrier et de Hello GO : les mêmes 53 tables et 5 de Hello GO que la base réelle), une ligne inventée ou plus dans chaque table. Bilan juste (36 tables vidées, 17 gardées inchangées, Hello GO inchangé ; reprise le 8/12 après les décisions de l'enseignant : Panthéon et compteurs vidés), puis Lagon Arena encore utilisable (statistiques à 0, compteurs recréés au premier usage). Refus, sans aucune ligne modifiée : table inconnue (Gombessa dans un schéma), table du plan manquante (Alien déplacé), table gardée ou de Hello GO qui dépend d'une table vidée, déclencheur, mauvaise base, mauvais rôle ; et, par une copie d'essai qui écrit pendant le fichier : Hello GO qui change, table gardée qui change, table vidée qui se remplit (les compteurs). Relancé après succès : passe sans rien effacer.
- **Le retrait de l'ancien Lagon Arena** : reproduction de l'ancien projet (ancien `supabase.sql` du dépôt `lagon-arena`, commit `8c6ed83`, `lagon_0001`, `0004`, temps réel) avec une table `guilde_progression` et 4 fonctions `guilde_` **factices**. Bilan juste (9 tables, 32 fonctions retirées ; la Guilde identique, 3 lignes). Refus, sans rien modifier : objet inattendu (table, fonction, type), Guilde qui appelle une fonction ou lit une table de l'ancien jeu, clé étrangère, vue ou valeur par défaut de la Guilde vers l'ancien jeu, Guilde qui change pendant le retrait (lignes, droits ; par un déclencheur d'essai), base unique, mauvais rôle, relance après succès. Retrait partiel (des tables déjà retirées) : passe. Vérification : 7 « ok » après, des écarts avant. Lecture d'avant (`retrait-lagon-arena-lecture.sql`) : les 9 tables, la séquence, les 32 fonctions et les objets de la Guilde factice, rien d'autre.

## Inscrire le collage à l'historique (proposition, non exécutée)

Les collages du 24/11 et du 8/12 n'ont laissé aucune trace dans `supabase_migrations.schema_migrations`. Cette requête l'y inscrirait, **sans rien rejouer** : c'est une écriture en base, à montrer à l'enseignant avant que le chef d'orchestre ne la lance (`execute_sql`). Les versions sont l'heure du collage (11:20 à Mayotte, 08:20 UTC) ; le texte enregistré est une note qui renvoie au fichier et à son md5, pas le fichier lui-même.

```sql
insert into supabase_migrations.schema_migrations (version, name, statements, created_by)
values
  ('20261124082000', 'base_unique_0007_0008_retour_version_1',
   array['-- Collé à la main le 24/11/2026 dans l''éditeur SQL : supabase/2026-11-24-retour-avant-socle.sql du dépôt du site, md5 70531585ed1af164648b81513dbd4199.'],
   'enseignant (éditeur SQL)'),
  ('20261124082100', 'base_unique_0007_compte_commun',
   array['-- Collé à la main le 24/11/2026 dans l''éditeur SQL : supabase/0007-compte-commun.sql (version 2.3) du dépôt du site, md5 f4e939976f3dc72bcdb0649b3de12912.'],
   'enseignant (éditeur SQL)'),
  ('20261124082200', 'base_unique_0008_enseignants_communs',
   array['-- Collé à la main le 24/11/2026 dans l''éditeur SQL : supabase/0008-enseignants-communs.sql du dépôt du site, md5 5e49dbf387d4b9bfb80478b4ab7c61c7.'],
   'enseignant (éditeur SQL)'),
  -- Le 8/12 : 0010 collé à 09:19, 0014 à 09:21 (heure de Mayotte) ; les versions ci-dessous ne donnent que la date et l'ordre.
  ('20261208000100', 'base_unique_0010_catalogue',
   array['-- Collé à la main le 8/12/2026 dans l''éditeur SQL : supabase/0010-catalogue.sql du dépôt du site, md5 2fbc5fab042cd9ceab916cf262b45f1e.'],
   'enseignant (éditeur SQL)'),
  ('20261208000200', 'base_unique_0014_haut_a_gagner',
   array['-- Collé à la main le 8/12/2026 dans l''éditeur SQL : supabase/0014-haut-a-gagner.sql du dépôt du site, md5 5b788ea2b02cbea060ec87c610632303.'],
   'enseignant (éditeur SQL)')
on conflict (version) do nothing;
```
