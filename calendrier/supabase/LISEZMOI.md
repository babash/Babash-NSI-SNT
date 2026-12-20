# Calendrier des vacances : la base

*T105, version de Noël 2026. **`vacances_0001_calendrier` et `base_unique_0009_registre_vacances` sont appliquées le 20/11 (15:31 et 15:33, version `0ecbb1d`) ; `vacances_0002_index_resultats` est appliquée le 24/11 à 13:30 (version 20261124103014), par le chef d'orchestre.** L'enseignant a vu le fichier et délégué (20/11, 14:55, au chef d'orchestre) ; le Gardien relit, puis le chef d'orchestre applique (`apply_migration`). Spécification : `architecture-calendrier-vacances.md` (livrable T105).*

- **Projet :** `cukahpyqkljiddmimpyi` (« Babash - applications »), la base unique.
- **Schéma :** `vacances`. Il n'est pas exposé à l'API, et `anon` comme `authenticated` n'y ont aucun droit.
- **Préfixe des fonctions d'entrée :** `cv_`.
- **Liste de mots :** « les jeux et les loisirs », 64 mots. Elle a été contrôlée contre les cinq listes en service et contre celle du compte commun (T101, « la ville et le réseau ») : aucun recouvrement, aucun mot qui soit le début d'un autre. SKATE, ROLLER, VELO et MANETTE, déjà pris par T101, ont été remplacés par TAQUIN, RALLYE, HOCKEY et SQUASH.
- **Les thèmes (précision de l'enseignant, 20/11, 15:20) :** un calendrier se compose de 1 à 20 thèmes (chapitres ou notions), cochés librement, sans lien avec le niveau de la classe ; les cases alternent entre eux (`mode = 'alternance'`, par défaut), ou une case par thème et par jour (`chaque_theme`). Colonnes `calendriers.themes` et `cases.theme`.
- **Le score :** les étoiles, les cases faites, les rattrapages et les **jours différents** où l'élève a réussi au moins une case. Il n'y a ni série, ni classement, ni rang.

## Les fichiers, dans l'ordre

| Fichier | Nom de migration | Ce qu'il fait |
|---|---|---|
| `calendrier/supabase/0001-calendrier.sql` | `vacances_0001_calendrier` | Crée le schéma, 9 tables, 15 fonctions internes et les 22 fonctions d'entrée. |
| `calendrier/supabase/0001-calendrier-inverse.sql` | — | Retire tout. **Efface les comptes et les résultats** : l'enseignant exporte d'abord les tables (M8). |
| `calendrier/supabase/schema.sql` | — | Le script complet de l'application, pour installer une copie (après le `schema.sql` du socle) : `0001`, l'index de `0002`, `0004` (partie B, depuis T298, publiée avec le repli « durée seule ») et `0003` (partie C, T294). Essayé : la même empreinte que les migrations (`scripts/tests/test_calendrier_compte_commun.py`). |
| `calendrier/supabase/0002-index-resultats.sql` (et son inverse) | `vacances_0002_index_resultats` | Ajoute l'index `vacances.resultats_case (calendrier_id, numero)`, qui couvre la clé étrangère des résultats vers les cases (conseiller de performance 0001, relevé après l'application du 20/11). **Appliqué le 24/11 à 13:30 (version 20261124103014)** ; vérifié en lecture : l'index et son commentaire sont en base, identiques au fichier. L'inverse retire l'index sans rien effacer. |
| `calendrier/supabase/0003-compte-commun.sql` (son inverse et sa vérification) | `vacances_0003_compte_commun` | **Écrit le 8/12 (T294) ; relu par un Gardien (T296, T299 en trois tours) ; montrable ; pas collé.** Relie le Calendrier au compte commun : entrée avec le code de la planque, anciens codes reliés, 5 crédits par case validée et les hauts faits du Calendrier accordés par la base, jeu sans compte. Détail plus bas. À coller par l'enseignant (la délégation du 20/11 ne couvre pas ce qui relie le Calendrier au compte commun). |
| `calendrier/supabase/0004-duree-35-jours.sql` (son inverse et sa vérification) | `vacances_0004_duree_35_jours` | **Écrit le 8/12 (T298) ; relu par un Gardien (T299, 8/12) ; montrable ; pas collé.** Un calendrier dure 35 jours au plus (au lieu de 30). Indépendant de `0003` : il se colle avant ou après, seul. Détail plus bas. |
| `supabase/0009-registre-vacances.sql` | `base_unique_0009_registre_vacances` | Ajoute le schéma `vacances` et le préfixe `cv_` à la vue `commun.registre`. Il passe avant ou après `0001`, et avant ou après `0007` et `0008` du compte commun (T101), qu'il ne touche pas. |
| `supabase/0009-registre-vacances-inverse.sql` | — | Remet la vue de `0006`, sans rien effacer. |

**Ordre proposé :** `vacances_0001_calendrier`, puis `base_unique_0009_registre_vacances`.

**Le numéro 0009 :** `0006` est le dernier du socle appliqué (`list_migrations`, 20/11). `0007` et `0008` sont écrits par T101 (branche `archi/t101-compte-commun`) et ne sont pas appliqués. `0009` ne se heurte donc à rien.

Par `apply_migration`, on retire seulement les lignes `begin;` et `commit;`.

## Les fonctions d'entrée (attendues au conseiller 0028)

**Élèves (10) :**
- `cv_calendrier_par_code(text)`
- `cv_inscription(text, text)`
- `cv_connexion(text)`
- `cv_rejoindre(uuid, text)`
- `cv_reprise(uuid)`
- `cv_calendrier(uuid, uuid)`
- `cv_resultat(uuid, uuid, integer, integer, boolean, integer, integer, integer, integer)`
- `cv_classe(uuid, uuid)`
- `cv_deconnexion(uuid)`
- `cv_effacer_moi(uuid)`

**Enseignant·e·s (12) :**
- `cv_prof_creer_espace(text)`
- `cv_prof_ouvrir(text)`
- `cv_prof_creer_calendrier(text, text, date, date, text[], text, text)`
- `cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)`
- `cv_prof_tableau(text, uuid)`
- `cv_prof_inscriptions(text, uuid, boolean)`
- `cv_prof_nouveau_code_eleve(text, uuid, uuid)`
- `cv_prof_renommer_eleve(text, uuid, uuid, text)`
- `cv_prof_retirer_eleve(text, uuid, uuid, text)`
- `cv_prof_supprimer_calendrier(text, uuid, text)`
- `cv_prof_debloquer_reseau(text)`
- `cv_prof_nouveau_code(text)`

Toutes sont `security definer`, avec `search_path = ''`, propriétaire `postgres` et appelables par `anon` seul. Leurs règles communes :
- elles bornent chaque paramètre ;
- elles répondent `{ "ok": false, "message" }` plutôt que de lever une exception ;
- elles comptent les échecs de code dans `commun.essais`, avec l'application `vacances`.

Les seuils, par heure et par réseau :

| Échec ou création | Seuil |
|---|---|
| Code d'élève faux | 20 |
| Code d'enseignant·e faux | 10 |
| Code de calendrier faux | 30 |
| Création de compte | 60 |

## Les données gardées, et combien de temps

- **Pour chaque élève :**
  - un prénom ou un pseudo (2 à 24 caractères, jamais le nom de famille) ;
  - le code ;
  - un jeton par appareil (5 au plus) ;
  - les calendriers rejoints ;
  - pour chaque case jouée et chaque niveau : réussite, étoiles, nombre d'essais, nombre de coups de pouce, durée, date, et « avant ou après le corrigé ».

  **Jamais les réponses tapées**, ni le nom de famille, ni l'adresse électronique, ni l'adresse IP en clair : seulement son empreinte du jour, dans `commun.essais`, effacée après 24 h.
- **Pour chaque enseignant·e :** le nom affiché (un exemple neutre : « Mme N. ») et l'empreinte du code.
- **Les durées.** Le ménage passe au plus une fois par heure, **au premier usage de l'application après l'échéance** : rien ne s'efface tant que personne n'ouvre l'application.

  | Données | Effacées au premier usage de l'application après… |
  |---|---|
  | Le compte d'un·e élève, ses inscriptions et ses résultats | 12 mois sans visite |
  | Un calendrier, ses cases et ses résultats | 12 mois après sa fin |
  | Un espace d'enseignant·e, avec ses calendriers | 24 mois sans ouverture |
  | Une session | 30 jours sans usage |
- **Effacer avant :**
  - l'élève : « Effacer mes données » (`cv_effacer_moi`) ;
  - l'enseignant·e : retirer un·e élève ou supprimer un calendrier ;
  - en dernier recours : le tableau de bord de Supabase.
- **Sur l'appareil de l'élève** (le stockage du navigateur, clés `cv:`), rien d'autre que :
  - la session : le jeton, le prénom ou pseudo et le code, pour les montrer dans « Mon compte » ;
  - la partie en cours (les réponses de la partie pas finie, pour la reprendre) ;
  - les résultats pas encore reçus par la base (envoi différé, quand le réseau manque, ou quand le service répond par une erreur, comme un 503 : depuis T426, un tel résultat reste sur l'appareil et repart ; seul un refus de la base elle-même, par exemple « Résultat illisible : il n'a pas été gardé. », le retire) ;
  - le calendrier choisi, et le fait que le code a été noté.

  Tout, sauf la session, est rattaché à l'élève par une **empreinte de son code** (pas le code lui-même) ; pour un compte né de la planque (`vacances_0003`), qui n'a pas de code du Calendrier, par une **empreinte de son compte du Calendrier** (rendue par la base, jamais un code). Un résultat en attente n'est envoyé qu'avec la session de l'élève qui l'a produit : si Lou joue sans réseau, quitte (« Ce n'est pas moi »), puis Sam entre sur le même téléphone, le résultat de Lou n'est ni montré à Sam ni envoyé avec son jeton ; il partira si Lou revient sur ce téléphone avec son code avant l'échéance.

  **L'échéance :** 1 jour après l'écriture, ou 30 jours si l'élève a coché « C'est mon téléphone » (la session : 1 jour ou 30 jours après l'entrée ; entrée par la planque, voir « Ce qui reste ouvert sur l'appareil » plus bas). Après l'échéance, rien n'est plus lu, et tout est effacé à l'ouverture suivante de la page sur cet appareil (une page fermée ne peut rien effacer). « Effacer mes données » efface aussi tout ce que l'appareil garde de l'élève ; « Ce n'est pas moi » ferme la session et laisse seulement les résultats en attente, jusqu'à leur échéance. L'état du calendrier n'est gardé qu'en mémoire, le temps que la page est ouverte. Le choix clair ou obscur (clé `theme`, la même que sur le reste du site depuis T135) n'est rattaché à personne.
- **Les essais au hasard.** Un code faux, un lien de calendrier faux et **un prénom déjà pris** comptent comme des essais. Les seuils, par heure et par réseau : 20 essais pour un code d'élève, 10 pour un code d'enseignant·e, 30 pour un calendrier (lien ou prénom), 60 créations.

### Le texte du champ `donnees_eleves` de la fiche (à transmettre au Bibliothécaire)

Le texte en service (avant `vacances_0003`) :

> Le Calendrier des vacances garde en ligne, dans la base de l'enseignant (Supabase, schéma `vacances`), le prénom ou le pseudo choisi par l'élève (jamais le nom de famille), son code d'accès et, pour chaque case jouée, le niveau, la réussite, les étoiles, le nombre d'essais et de coups de pouce, la durée et la date. Les réponses tapées ne sont jamais envoyées. Un compte est effacé au premier usage de l'application après 12 mois sans visite ; un calendrier et ses résultats, au premier usage après 12 mois suivant sa fin. Sur le téléphone ou l'ordinateur de l'élève, la page garde la session, la partie en cours et les résultats pas encore envoyés (quand le réseau manque), rattachés à l'élève par une empreinte de son code : un résultat n'est jamais envoyé pour un·e autre élève. Ces données ne sont plus lues après 1 jour (30 jours si l'élève a coché « C'est mon téléphone »), et elles sont effacées à l'ouverture suivante de la page. L'élève peut tout effacer à tout moment, en ligne et sur l'appareil (« Effacer mes données ») ; l'enseignant·e peut retirer un·e élève ou supprimer un calendrier. Aucun classement : la classe ne voit que des nombres, sans aucun nom, et seulement si l'enseignant·e a choisi de les montrer.

Le texte proposé pour le jour du collage de `vacances_0003` (à publier avec la branche `archi/t294b-code-dans-calendrier`, pas avant) :

> Le Calendrier des vacances garde en ligne, dans la base de l'enseignant (Supabase, schéma `vacances`), le prénom ou le pseudo de l'élève (celui de sa planque quand il ou elle entre avec le code de sa planque ; jamais le nom de famille), son code du Calendrier s'il en a un et, pour chaque case jouée, le niveau, la réussite, les étoiles, le nombre d'essais et de coups de pouce, la durée et la date. Les réponses tapées ne sont jamais envoyées. Relié à la planque, le compte du Calendrier est lié au compte commun : chaque case validée rapporte 5 crédits (une fois par case) et des hauts faits, inscrits au journal du compte commun ; les camarades de classe voient les hauts faits, jamais les crédits. Un ancien code du Calendrier tapé dans la planque y crée une planque reliée. Sans compte, rien n'est envoyé ni gardé. Un compte est effacé au premier usage de l'application après 12 mois sans visite ; un calendrier et ses résultats, au premier usage de l'application après 12 mois suivant sa fin. Sur l'appareil, la page garde la session dans l'onglet seulement, un jour au plus (dans le navigateur, 30 jours au plus, avec « C'est mon téléphone ») ; une session reliée à une planque est abandonnée dès que la page voit que cette planque s'est fermée ou a changé, et le Calendrier ne montre jamais le code d'un compte que la base dit relié (tant qu'un code est à l'écran, la page redemande à la base toutes les 20 secondes environ s'il a été relié : relié, ou sans confirmation de la base, le code quitte l'écran en une trentaine de secondes au plus, onglet au premier plan). Elle garde aussi la partie en cours et les résultats pas encore envoyés, rattachés à l'élève par une empreinte (jamais un code), 1 jour (30 avec « C'est mon téléphone »). L'élève peut tout effacer (« Effacer mes données du Calendrier » ; sa planque s'efface dans sa planque) ; l'enseignant·e peut retirer un·e élève ou supprimer un calendrier. Aucun classement.

## Vérifier après l'application (métadonnées seulement)

Les requêtes a à f du § 6 des règles des bases, plus celles-ci :

```sql
-- les 9 tables ont la RLS, et aucun droit pour anon ni authenticated (attendu : 9 lignes, rls = true, droits = false)
select c.relname, c.relrowsecurity as rls,
       has_table_privilege('anon', c.oid, 'select') or has_table_privilege('authenticated', c.oid, 'select') as droits
from pg_class c where c.relnamespace = 'vacances'::regnamespace and c.relkind = 'r' order by 1;
-- le schéma est fermé (attendu : false)
select has_schema_privilege('anon', 'vacances', 'usage');
-- 22 fonctions cv_ appelables par anon seul (attendu : 22)
select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%'
  and has_function_privilege('anon', p.oid, 'execute') and not has_function_privilege('authenticated', p.oid, 'execute');
-- 64 mots ; 0 compte juste après l'application (count(*) seulement)
select (select count(*) from vacances.mots) as mots, (select count(*) from vacances.eleves) as comptes;
```

**Conseillers attendus :**
- 0008 (RLS sans règle) pour les 9 tables ;
- 0028 pour les 22 fonctions `cv_`.

Rien d'autre.

## Essayé en local

Les essais ont été faits le 20/11, et rejoués après les corrections de l'après-midi (jours différents, liste de mots, numéro 0009), sur Postgres 16, avec les migrations `0001` et `0003` du site. Le droit `maintain`, qui n'existe qu'en Postgres 17, a été retiré pour ces essais seulement. Le script d'essai est `essais-locaux.sql` (à lancer dans une base locale qui a le socle, jamais sur la base en ligne). Ce qui a été vérifié :
- la migration se relance sans erreur, et l'inverse retire tout ;
- les codes ont leur forme, et ils sont lus avec tolérance ;
- les refus marchent : doublon de prénom, caractère invisible, 31 jours, case à venir, étoiles impossibles ;
- au jour 5, les cases sont dans le bon état : deux corrigées, trois ouvertes, les autres à venir ;
- un rattrapage est compté à part, et un moins bon résultat ne remplace pas le meilleur ;
- une modification après le début ne touche pas aux cases déjà ouvertes ;
- en mode « chaque thème », trois cases au plus sont à faire, et les autres attendent ;
- un nouveau code ferme les anciennes sessions ;
- la suppression demande une confirmation ;
- le compteur bloque après 20 échecs ;
- `anon` ne lit aucune table.

Aucune base Supabase n'a été modifiée.

## vacances_0003 : le Calendrier relié au compte commun (T294, 8/12/2026)

**État : écrit (T294) et essayé sur une base locale ; relu par un Gardien en trois tours (T296, T299 deux fois) ; montrable (l'en-tête a été corrigé par T298, dans ses commentaires seulement : empreinte sans commentaires `25ad5e83615bd40b3abe71f15502b292`) ; pas collé.** Il remplace le `vacances_0003` relu en novembre, perdu (il n'était dans aucun dépôt) : c'est un fichier neuf. Il suppose `0007`, `0008` et `0010` (en base) ; il ne dépend ni de `0011`, ni de `0012`, ni de `0014`.

### Le résumé pour l'enseignant

**Ce que ça change pour les élèves.**
- On entre dans le Calendrier avec le code de sa planque. Le code se crée dans la planque, nulle part ailleurs ; le Calendrier ne crée plus de code (sa page ne le propose plus, la fonction reste pour les pages encore en cache).
- Les codes du Calendrier déjà donnés marchent encore. Un·e élève relie le sien à sa planque dans le Calendrier (« Relier à ma planque », en retapant ce code). Tapé à l'entrée de la planque, un ancien code ouvre la planque reliée à ce compte du Calendrier (une nouvelle, si ce compte n'en avait pas) : une planque ouverte n'a pas de champ pour un autre code.
- Un compte relié gagne, par la base : **5 crédits par case validée, une seule fois par case** (rattrapage compris), et les 8 hauts faits du Calendrier déjà au catalogue (`0010`) : Première case, Cinq jours à ton rythme, Dix cases, Calendrier complet, Costaud, Cinq fois costaud, Jamais trop tard, Trois thèmes explorés. Ils débloquent la case-surprise, le bob à fanion et la guirlande de cases. Aucun haut fait nouveau ; « Toutes les sortes de mini-jeux » reste inactif.
- Les cases faites avant de relier son code comptent aussi, au moment du lien.
- « Jouer sans compte » : on joue les cases ouvertes du calendrier ; rien n'est gardé, ni en ligne ni sur l'appareil.

**Ce que ça crée.** 3 fonctions pour les pages (`cv_entrer_commun`, `cv_relier_planque`, `cv_calendrier_sans_compte`) et 7 fonctions internes. **Aucune table.**

**Ce que ça modifie.**
- `vacances.eleves` : le code du Calendrier devient facultatif (un compte né de la planque n'en a pas).
- 5 fonctions de `0001` (même nom, mêmes paramètres) : l'entrée avec un code du Calendrier et la reprise disent si le compte est relié ; la reprise et le résultat d'une case accordent les gains d'un compte relié ; « Effacer mes données » retire aussi le lien ; le ménage retire les liens vers un compte effacé.
- La ligne du Calendrier dans `commun.applications` : ses 4 connecteurs (prévus par `0007`).

**Ce que ça ne touche pas.** Aucune ligne d'élève ; le catalogue (hauts faits, barème, plafond) ; les fonctions `commun_` ; les autres applications ; le compteur d'essais.

**Données d'élèves nouvelles.**
- Le lien entre le compte du Calendrier et le compte commun (`commun.liens`) : effacé avec l'un ou l'autre compte (12 mois sans visite, ou « Effacer mes données »).
- Les crédits et les hauts faits gagnés dans le Calendrier : une ligne par case validée et par haut fait, au journal du compte commun (`commun.xp_journal`, `commun.hauts_faits_gagnes`) ; l'élève voit son solde ; ses camarades de classe voient ses hauts faits, jamais ses crédits ; son enseignant·e de classe voit les deux.
- Le pseudo du compte commun, recopié dans le compte du Calendrier à chaque entrée par la planque (c'est lui que montre le tableau de l'enseignant·e du calendrier). Deux élèves peuvent y porter le même pseudo : ce sont deux lignes distinctes, et le tableau le dit.
- Une planque (compte commun) créée et reliée quand un ancien code du Calendrier est tapé dans la planque (`commun.compte_par_eleve_app` de `0007`, par le connecteur `fn_par_code` que `0003` remplit), avec les hauts faits que ses cases permettent.
- Rien d'autre : toujours jamais les réponses tapées.

**Les risques acceptés.**
- **Le résultat d'une case est celui que la page déclare** (décision de l'enseignant du 8/12 ; la revérification des réponses par la base est un « todo très peu prioritaire »). La base vérifie seulement que l'élève est inscrit·e au calendrier et que la case est ouverte (son jour est arrivé, heure de Mayotte). Les bornes, écrites en base :
  - **par planque**, avec le calendrier de son enseignant·e, un téléphone trafiqué obtient **au plus 5 crédits par case ouverte** (150 par jour au plus) **et 170 crédits de hauts faits, une seule fois**. Pour **30 cases, une par jour** (le réglage du calendrier de Noël) : 150 + 170 = **320**, le maximum d'un·e élève honnête. Un calendrier « une case par thème et par jour » en a plus : avec 5 thèmes sur 30 jours, 150 cases, donc jusqu'à 750 + 170, à 150 par jour au plus (le Gardien en a obtenu 900 en 5 jours) ;
  - **par planque**, avec un espace du Calendrier créé exprès (ouvert à tous, risque accepté le 24/11) et des calendriers à soi : **au plus 150 crédits par jour** (plafond de l'application, `0007`), plus les 170 une seule fois, soit au plus **4 670 crédits sur 30 jours** de vacances. C'est visible au journal des crédits. Pour comparer : un espace enseignant·e du compte commun créé exprès attribue déjà des crédits sans limite (depuis le 24/11).
- **Plusieurs planques réunies gardent ce que chacune a acheté** (décision de l'enseignant du 8/12 : « accepter et le dire »). Un·e élève qui triche sous plusieurs pseudos dans le même calendrier, puis réunit ses planques (« Ajouter un autre de mes codes », que la planque ne montre pas en service tant que `COMPTE_COMMUN_APPLICATIONS` est faux : la réunion passe alors par un appel direct à la base, comme la triche elle-même), cumule leurs achats sur un seul avatar (essai du Gardien : 3 planques, 300 crédits gagnés chacune, 900 d'objets réunis). C'est la fusion du compte commun (`0007`, `0010`), que `0003` ne change pas ; chaque pseudo de plus se voit dans le tableau de l'enseignant·e.
- **Le code du Calendrier d'un·e élève relié·e ouvre aussi sa planque** (décision de l'enseignant du 8/12 : « accepter et le dire »). Qui crée un calendrier (l'espace est ouvert à tous) voit, dans son tableau, le code du Calendrier des élèves qui y entrent, et peut leur en donner un nouveau (« Nouveau code ») : tapé à l'entrée de la planque, ce code ouvre leur planque (avatar, crédits, classes, « Effacer », la réunion à une autre planque), puis le Calendrier ; une fois relié, il n'ouvre plus le Calendrier directement (invariant I1). C'est déjà le cas d'une classe commune créée exprès. La page de l'enseignant·e du Calendrier le dit dans la fenêtre de « Nouveau code » : « Ce code s'entre à l'entrée de sa planque : il ouvre sa planque (avatar, crédits, classes ; une nouvelle, si la sienne a été effacée), puis le Calendrier. » (essayé). En échange, l'enseignant·e peut dépanner un·e élève qui a perdu le code de sa planque pendant les vacances : le nouveau code, tapé à l'entrée de sa planque, l'ouvre.
- **Un code du Calendrier connu d'un·e autre** (risque nouveau, à soumettre à l'enseignant, T299). Un code du Calendrier relié à la planque d'un·e élève **ouvre cette planque** (avatar, crédits, classes, « Effacer »). Qui connaît ce code (noté, vu ou dit, ou visible dans un onglet laissé ouvert sur un ancien code) peut donc entrer dans la planque de l'élève ; et si le code n'est pas encore relié, le relier à sa propre planque en le retapant : les cases de l'élève comptent alors pour cette autre planque, ce code ouvre cette autre planque, et l'élève ne peut plus relier son code à la sienne par la page. Aujourd'hui déjà, ce code permet de jouer à la place de l'élève. **Ce que la page change (invariant I2)** : le Calendrier ne montre jamais le code d'un compte que la base dit relié (il la consulte juste avant, puis toutes les 20 secondes environ tant qu'un code est à l'écran : relié ailleurs, un code déjà affiché, dans la page comme dans la fenêtre, en disparaît en une trentaine de secondes au plus, onglet au premier plan, ou à compter de son retour au premier plan s'il était caché ; c'est l'onglet laissé ouvert), et ne montre celui d'un ancien compte non relié qu'à la session qui lui est accordée, jamais derrière la question « Relier … ? » ni dans un autre onglet sans « C'est mon téléphone » ; un code relié tapé dans le Calendrier n'y ouvre pas de session (on entre par sa planque). Restent : un onglet laissé ouvert sur un ancien code non relié (« Ce n'est pas moi » ou « Me déconnecter » le ferme), « C'est mon téléphone » coché sur un appareil qui n'est pas le sien, un code noté, vu ou dit, et le tableau de l'enseignant·e du calendrier (risque déjà accepté). « Effacer mes données », dans le Calendrier, retire le lien, avec le compte et ses résultats.
- L'espace enseignant·e est « ouvert tel quel » (24/11).

**Revenir en arrière.** `0003-compte-commun-inverse.sql` remet tout comme avant, mot pour mot. Il est **refusé** dès qu'un compte est relié, qu'un gain du Calendrier a été accordé, ou qu'un compte est né de la planque : il ne retire jamais rien à un·e élève.

**Vérifier.** `0003-compte-commun-verification.sql`, en lecture : 14 lignes, toutes « ok », puis les nombres (`count(*)`).

**La remise à zéro B** : aucune table nouvelle, son plan reste juste (elle vide `vacances.eleves`, ses inscriptions, sessions et résultats, et `commun.liens`, déjà au plan). Elle efface aussi le calendrier d'essai du 8/12 (décision de l'enseignant : « c'était un test »).

### Ce que la page fait (publiée avant le collage)

Le Calendrier se branche quand `COMPTE_COMMUN_CODE_DANS` (`reglages.js`) contient `"vacances"`, le jour du collage (branche `archi/t294b-code-dans-calendrier`). Avant, la page est celle d'avant, mot pour mot (essayé), sauf l'écran du calendrier, qui montre depuis T426 la carte (« La carte du calendrier » plus bas), sans un mot de la planque ni des crédits. Après : « Aller à ma planque » (avec `?retour=`), « Continuer en tant que … ? », l'avatar de la planque, les gains annoncés par la base (« +5 crédits pour ta case. », « Haut fait : Première case (+20 crédits). », d'après le barème et le catalogue publics ; sans total), « Relier à ma planque » pour un ancien code, « Jouer sans compte », « Me déconnecter ». La planque dit alors que le code marche dans le Calendrier et que le Calendrier donne des crédits (`APPLICATIONS_RELIEES`, `gains: true`).

### Ce qui reste ouvert sur l'appareil : les invariants (T298, après le quatrième tour du Gardien T299)

Avec le réglage `"vacances"` (sans lui, la page est celle d'avant T294, mot pour mot, sauf la carte de T426). Ils sont écrits en tête de `calendrier/eleve.js` et tenus par construction. **Les décisions sont dans le portier, `calendrier/eleve-portier.js`** (T402), en fonctions pures, essayées sans navigateur (`scripts/tests/test_calendrier_portier.js`) : `accordee` (I1, I4) est le seul endroit qui décide si la session du Calendrier est accordée à la personne présente, `codeAffichable` (I2) le seul qui donne un code à afficher, `intentionValide` (I3) et `nouvelleSession` (I5). **Deux portes dessinent seules un écran entier ou ouvrent une fenêtre**, `afficher()` pour la page (le jeu compris) et `ouvrirFeuille()` pour la fenêtre : elles demandent la décision avant de dessiner, et abandonnent la session sinon (`renoncer()`) ; `calendrier()`, `compte()`, `jouer()` et `reverifier()` la demandent aussi avant d'appeler la base. Après le dessin d'un écran, **quatre mises à jour partielles**, nommées, écrivent encore dans la page sans repasser par une porte : la jauge de la classe (`lancerDirect`), l'avatar de la planque (`dessinerMonAvatar`), les messages de la question « Relier … ? » (`relierOui`) et le jeu, dans `#jeu` (lancé par `jouer()` juste après `afficher("jeu")`, arrêté au dessin suivant). Une réponse de la base n'y est dessinée que pour la session qui l'a demandée (et, pour la jauge, le même calendrier) : c'est ce qui manquait à l'avatar (le défaut C2) et à la jauge, corrigés par T402. `fermer()` retire la fenêtre. `scripts/tests/test_calendrier_structure.py` vérifie, en lisant le texte, que rien d'autre n'écrit dans la page (le contenu, la valeur d'un champ, un attribut, une classe ou un style, écrits par leur nom ; depuis T419 pour les quatre derniers), que chaque réponse attendue par ces quatre fonctions commence par cette vérification, et qu'elles n'ont pas d'autre attente (minuterie, événement) que la minuterie de la jauge. Un code n'est donné que sur une réponse fraîche de la base (`cv_reprise` juste avant, par `avecCodeVerifie()`) qui dit « pas relié » : jamais sur la foi d'un drapeau gardé sur l'appareil, qui peut dater (le compte a pu être relié depuis, dans un autre onglet) ; base injoignable : pas de code. **L'écran d'attente n'a aucun bouton** (hors le thème) : rien n'est cliquable avant la décision. Au retour au premier plan, la page demande aussi à la base si un ancien code a été relié ailleurs ; et des gains reçus en jouant disent qu'il est relié : la session suit alors I1. « Abandonner » une session, c'est la fermer en base (`cv_deconnexion`) et sur l'appareil ; ses résultats en attente restent, rattachés à leur propriétaire, jusqu'à leur échéance.

- **I1.** Une session du Calendrier **reliée à une planque** (entrée par la planque, ou ancien code relié, quel que soit le chemin du lien) ne vit sur l'appareil que tant que **cette planque-là** y est ouverte (même marque : une empreinte du jeton de la planque, `CompteCommun.qui().marque`). Planque fermée (« Me déconnecter », expirée, absente de cet onglet) ou différente : la session est abandonnée avant tout affichage. Un code relié ailleurs (ou en le tapant à l'entrée de la planque) ne suit aucune planque de cet appareil : il est abandonné dès que la page apprend qu'il est relié. Un code relié tapé dans le Calendrier n'y ouvre pas de session : « Ce code du Calendrier est relié à une planque : entre par ta planque, avec le code de ta planque ou avec ce code. ». Avec « C'est mon téléphone », même règle : pas de planque ouverte, pas de calendrier relié.
- **I2.** Le Calendrier n'affiche **jamais le code d'un compte que la base dit relié** à une planque (ce code ouvre la planque) : il la consulte juste avant de montrer un code (« Mon compte », « Voici ton code »), même dans une page restée ouverte, puis, **tant qu'un code est à l'écran, toutes les 20 secondes environ**, onglet au premier plan (onglet caché : aucune demande ; T402). Relié : la session est abandonnée (I1). La base ne le confirme plus : **tous les codes à l'écran sont retirés ensemble** (T410), et ce que devient la session dépend de la réponse (T419) :
  - **la base ne répond pas** (pas de réseau, rien en 10 secondes, ou une erreur du service, comme un 503 ou une réponse illisible) : **la session reste** sur l'appareil, et en base. À l'ouverture d'un code comme pendant la veille, un code dans la page (« Voici ton code ») laisse la place au message, avec « Réessayer », et la fenêtre ouverte par-dessus se ferme. « Mon compte » ouvert sans code dans la page : sans réseau (ou rien en 10 secondes), la fenêtre s'ouvre sans code, avec « Ton code ne s'affiche pas pour l'instant (pas de réseau) » ; sur une erreur du service, elle ne s'ouvre pas, et la page montre le message de l'erreur, avec « Réessayer ». Pendant la veille, un code dans la fenêtre seulement : elle se redessine sans code (pas de réseau) ou se ferme (erreur du service). Avec le réglage, « Réessayer » et le rechargement ne ferment pas la session sur une erreur du service non plus : un·e élève qui n'a pas encore noté son code ne le perd pas ;
  - **la base répond que la session n'existe plus** (« Ta session a expiré… » : fermée ailleurs, nouveau code donné par l'enseignant·e) : à l'ouverture d'un code, la session est fermée ici aussi et la page repart du début, comme sur `main` ; pendant la veille, les codes partent, la page le dit avec « Réessayer » (ou la fenêtre seule se ferme), et la session est fermée ici à la demande suivante.

  **Au retour au premier plan**, la page redemande tout de suite à la base, mais ne réagit qu'à « relié » (le code part aussitôt, la session est abandonnée) ; une base qui ne répond plus n'est vue qu'au tour suivant de la veille. Relié ailleurs, un code déjà affiché peut donc rester à l'écran **une trentaine de secondes au plus**, onglet au premier plan (20 secondes au plus jusqu'au tour suivant, puis 10 secondes d'attente si la base est muette ; onglet caché, ce délai court à compter de son retour au premier plan) : c'est l'onglet laissé ouvert, dit dans le risque. **Sans code à l'écran, la veille s'arrête** : aucune demande de plus. « Voici ton code » ne se dessine jamais sans code : base injoignable, c'est le message « Pas de réseau pour l'instant », avec « Réessayer », comme au rechargement (erreur du service : son message, avec « Réessayer ») ; compte relié à cette planque, le calendrier (T410). « Mon compte » d'un compte relié dit seulement qu'on entre par sa planque. Le code d'un ancien compte **non relié** n'est montré qu'à la session qui lui est accordée, comme sur `main`.
- **I3.** L'intention de relier (notée par « Aller à ma planque », depuis « Relier à ma planque » ; dans l'onglet, pour cette session, 15 minutes) est **consommée au premier retour**, relié ou non, question ouverte ou non.
- **I4.** Rien d'une session non accordée n'est dessiné, lu ni atteignable : la question « Relier le compte du Calendrier de … à la planque de … ? » s'ouvre sur un fond neutre, la page derrière est inerte ; seules ses actions marchent ; aucune session ne se relie sans que la personne présente retape le code ; la fermer sans relier abandonne la session.
- **I5.** Sans « C'est mon téléphone », toute session (planque ou code, relié ou non) vit **dans l'onglet seulement**, un jour au plus ; avec, dans le navigateur (30 jours au plus).

**La table des états** (ce que voit la personne qui arrive ; l'essai `scripts/tests/test_calendrier_invariants.py` parcourt les 80 combinaisons : planque aucune / A dans l'onglet / A dans le navigateur / B ; session aucune / ancien code non relié dans l'onglet / dans le navigateur / entrée par la planque A / code relié à A sur cet appareil / code relié à A ailleurs ; intention oui / non ; arrivée par le lien dans l'onglet, ou dans un autre onglet) :

| Session visible ici (I5) | Planque visible ici | Ce que voit la personne |
|---|---|---|
| aucune | aucune | la page du lien (planque, ancien code, « Jouer sans compte ») |
| aucune | une planque | « Continuer en tant que [pseudo de la planque] ? » |
| ancien code non relié | aucune | son calendrier ; « Mon compte » montre son code (comme `main`) |
| ancien code non relié | une planque, avec l'intention de relier (même onglet) | la question « Relier … ? », sur un fond neutre (I3, I4) |
| ancien code non relié | une planque, sans intention | session abandonnée ; « Continuer en tant que … ? » |
| reliée à A (par la planque, ou relié ici) | A | son calendrier ; « Mon compte » sans code (I2) |
| reliée à A | aucune, ou B | session abandonnée ; la page du lien, ou « Continuer en tant que [B] ? » (I1) |
| code relié ailleurs (sans marque) | n'importe laquelle | session abandonnée dès que la base dit « relié » (I1) |

Une session « visible ici » : dans cet onglet, ou dans le navigateur avec « C'est mon téléphone ». Une planque ouverte dans un **autre onglet** (sans « C'est mon téléphone ») n'est pas visible ici, et ne voit pas la session de cet onglet : celle-ci reste dans son onglet, et en base jusqu'à « Me déconnecter », « Ce n'est pas moi » ou 30 jours sans usage (cas S5 du Gardien). Le retour arrière (cache du navigateur), le retour au premier plan et un changement de planque dans un autre onglet repassent par la même décision. **Un onglet laissé ouvert** sur un ancien code non relié garde son calendrier et son code pour la personne suivante, comme sur `main` : c'est le risque dit plus haut.

### Les essais (base locale, données inventées)

- `scripts/tests/test_calendrier_compte_commun.py` : la base reconstruite à l'empreinte de la réelle (fonctions, colonnes, contraintes, index, catalogue : identiques, lues le 8/12), puis 48 vérifications : collage, second collage et mauvaise base refusés, gains d'une case (une fois), autre niveau, case à venir, autre calendrier, résultat fabriqué, plafond du jour et reprise le lendemain, chacun des 8 hauts faits, sans compte, ancien code relié (dans le Calendrier et dans la planque), fusion, pseudo déjà pris, effacements, ménage, vérification en lecture, inverse refusé puis exact (empreinte identique), recollage, `schema.sql` ; depuis T298, les gardes des inverses de `0014` et de `0010` sous `vacances_0003` (53 vérifications).
- `scripts/tests/test_calendrier_planque.py` : dans Chromium, le site servi sous sa vraie adresse : avant et après le réglage, le parcours de la planque, une case jouée avec le vrai moteur, le jeu sans compte, l'ancien code relié, 320, 768 et 1440 px en clair et en obscur ; depuis T298, toutes les pages du Calendrier non vides et sans erreur JavaScript (avec et sans le réglage, avant et après la migration), la page de l'enseignant·e de bout en bout (espace, calendrier, tableau, « Nouveau code », message pour Pronote, deux pseudos identiques), et les cas de l'appareil (165 vérifications).
- `scripts/tests/test_calendrier_invariants.py` (T298, quatrième tour) : les invariants I1 à I5 sur les 80 combinaisons d'états (215 vérifications), un code relié tapé dans le Calendrier, et les états qui changent pendant que la page est ouverte : le compte relié ailleurs (« Mon compte », retour au premier plan), le rechargement avec la base lente (aucun bouton pendant l'attente), une partie en cours quand la planque se ferme, une autre planque qui s'ouvre dans un autre onglet, des gains reçus en jouant ; depuis T410, I5 nommé à l'entrée (un code tapé, l'entrée par la planque, avec et sans « C'est mon téléphone » : où vit la session, combien de temps, et si un autre onglet la voit) (231 vérifications). Rejoué sur l'ancienne page (`217a60b`), il y trouve 36 écarts, dont H7 et H7-bis : il sait échouer.
- `scripts/tests/test_calendrier_veille.py` (T402) : la veille d'un code affiché, dans Chromium : relié ailleurs pendant que « Mon compte » ou « Voici ton code » est ouvert, sans geste (le code part, la session est abandonnée) ; base injoignable, muette ou qui refuse (le code part, la session reste) ; pas relié (le code reste, une demande toutes les 20 secondes environ) ; fenêtre fermée, ou sans le réglage (aucune demande) ; depuis T410, deux codes à l'écran (« Voici ton code » et « Mon compte » par-dessus), relié ailleurs, puis la base injoignable, muette ou qui refuse (tout part ensemble, en une trentaine de secondes au plus, et la fenêtre ne dit jamais « ne s'affiche pas » sous un code affiché), « Mon compte » sans réseau sur « Voici ton code », de mauvais chiffres sans réseau (le message, jamais « Voici ton code » sans code, puis aucune demande), le compte relié à sa planque depuis « Voici ton code » (le calendrier) ; depuis T419, la base qui refuse par une erreur du service (503) quand un code s'ouvre, sur « Voici ton code » et dans « Mon compte » (aucun code, le message avec « Réessayer », la session gardée, même au rechargement), la base qui répond que la session n'existe plus (fermée ici aussi, comme `main`), la base muette quand un code s'ouvre (le message en 10 secondes), et le retour au premier plan, le compte relié pendant que l'onglet était caché (base qui répond : le code part tout de suite ; base muette : au tour suivant de la veille, en 10 à 30 secondes). Rejoué sur la page d'avant T402, il échoue ; sur la veille d'avant T410, il échoue aussi (V11 à V14) ; sur celle d'avant T419 (`cbdca5f`), 11 échecs (V15 à V17, V19).
- `scripts/tests/test_calendrier_portier.js` et `scripts/tests/test_calendrier_structure.py` (T402, sans base ni navigateur) : les décisions du portier sur toutes les combinaisons, et leur équivalence avec l'écriture d'avant ; les deux portes du rendu, les quatre mises à jour partielles et leurs gardes (rien d'autre n'écrit dans la page : contenu, valeur d'un champ, attribut, classe ou style, écrits par leur nom), et les seuls chemins d'un code jusqu'à l'écran.
- `scripts/tests/test_calendrier_envoi.py` (T426, base simulée, sans base locale ni réseau : `scripts/tests/calendrier_simule.py`) : un résultat en attente à l'ouverture du calendrier, avec et sans le réglage : erreur du service au corps HTML (503) ou JSON, pas de réseau : il reste sur l'appareil, la page le dit, et il part quand la base revient ; refus de la base ou résultat reçu : il quitte l'appareil. Rejoué sur la page d'avant T426 (`--eleve`, `6b78d2c`), il échoue au 503 au corps HTML (le résultat y était perdu).
- `scripts/tests/test_calendrier_courses.py` (T402) : deux défauts trouvés au diagnostic, dans Chromium : après l'abandon au retour au premier plan avec la question « Relier … ? » ouverte, le premier « Oui, c'est moi » ouvre le calendrier (avant, il était perdu) ; l'avatar d'une planque lu pendant que la planque change n'est pas dessiné sur la nouvelle (I1). Rejoué sur la page d'avant T402, il échoue.

### Les inverses du socle sous `vacances_0003` (T298)

`0003` s'appuie sur `0010` (hauts faits, récompenses, verrou de `commun.crediter`), pas sur `0014`. L'inverse de `0010` est donc **refusé** tant que `public.cv_entrer_commun(uuid, text)` existe (« défaire d'abord vacances_0003 »), sans rien modifier ; sans `0003`, il passe comme avant. L'inverse de `0014` n'a pas cette faille : il ne touche que le haut à gagner, que le Calendrier n'emploie pas, et il passe avec ou sans `0003` (essayé). Ces inverses ne sont jamais collés sans décision de l'enseignant.
- `scripts/calendrier_inverse_0003.py` fabrique l'inverse à partir de `0001` (`--verifier` dit s'il est à jour).

## La carte du calendrier (T426) : la page élève, sans rien de nouveau en base

**Ce que l'élève voit.** L'écran du calendrier s'ouvre sur sa route, « Le relais des balises » (choix de l'enseignant du 8/12 ; maquette, feuille `assets/carte-calendrier.css` et note du Designer, `charte/essais/carte-calendrier/`) : une balise par case, sur une route qui traverse quatre paysages au trait ; une balise s'allume quand la case est réussie (dans les temps ou en rattrapage), et l'avatar se tient sur la balise rallumée la plus loin (au départ s'il n'y en a aucune ; il ne recule jamais). L'état de chaque balise se lit à sa forme et à un mot (« Aujourd'hui », « À faire », « Après », « À rallumer », la date seule pour une case à venir, « Envoi… » pour un résultat qui attend sur l'appareil), jamais à la couleur seule ; chaque balise est un bouton, dans l'ordre des jours, avec un nom lu (« Vendredi 25 décembre, Les boucles : la case du jour, à faire. »). « Voir les cases » montre la vue d'avant (tuiles, « À faire maintenant », la grille), « Voir ma route » y revient ; « Me retrouver » ramène la carte à l'avatar. Sur téléphone, la case du jour reste dans une barre en bas ; sur ordinateur, à côté de la carte, avec la jauge de la classe (sans changement).
- **L'avatar** : avec le réglage `"vacances"`, entré·e par la planque ou avec un code relié (sa planque est alors ouverte sur l'appareil, I1), l'avatar de la planque (lu par `commun_reprise`, comme la vignette d'avant) ; sinon (un code du Calendrier, ou sans le réglage, ou la planque qui ne répond pas), l'Esprit en capuche et le margouillat, le compagnon de départ de tout le monde : ils ne sont l'avatar de personne, et la page n'en dit rien. Quand une balise s'est rallumée depuis le dernier dessin (au retour d'une case jouée), l'avatar **marche** jusqu'à sa nouvelle place (état `marche` du moteur d'avatars 2.4), puis saute ; avec le réglage « mouvement réduit » de l'appareil, il y est posé, sans marcher.
- **Plusieurs thèmes par jour** (`chaque_theme`) : de vrais embranchements. Chaque jour s'ouvre sur un carrefour, une branche par thème ; **le chemin du jour est la première branche réussie ce jour-là** (le `fait_le` le plus ancien de ses résultats réussis) : l'élève choisit son chemin en jouant, et la base le garde déjà ; les autres branches restent ouvertes (réussies, ce sont des détours ; 5 crédits chacune avec la planque, comme toute case). Il n'y a pas de bouton « Prendre ce chemin » avant de jouer : ce choix-là demanderait une donnée nouvelle en base (une table des chemins choisis), à montrer à l'enseignant ; rien n'est gardé sur l'appareil.
- **Sans compte** (« Jouer sans compte », avec le réglage) : la même carte, l'Esprit en capuche juste avant la case du jour, aucune route derrière lui, aucune balise rallumée (rien n'est gardé).
- **Rien d'eux** (choix de l'enseignant du 8/12) : aucune donnée d'un·e camarade n'est lue ni montrée sur la carte ; seule la jauge de la classe, sans nom, comme avant. Ni total d'étoiles, ni rang, ni « jours d'affilée » : la ligne de l'élève dit « N balises rallumées · N jours différents ».

**Ce qui ne change pas.** Aucune fonction, aucune table, aucune donnée nouvelle en base ; la page fait les mêmes demandes que celle d'avant, dans le même ordre (essayé : `test_calendrier_carte.py`, A5), donc la même charge pour 40 ou 100 élèves (le moteur d'avatars, 209 Ko, est un fichier du site, mis en cache). Sur l'appareil, rien de nouveau : la vue choisie et la place de l'avatar au dernier dessin restent en mémoire, le temps que la page est ouverte. Les invariants I1 à I5 et la veille d'un code affiché sont ceux d'avant : la carte est dessinée par `afficher()`, puis remplie par **`dessinerCarte()`, une cinquième mise à jour partielle**, nommée et gardée (`encore()` : la même session, le même calendrier, le même état, le même écran), qui se déclare dans `actif` et qu'`afficher()` arrête au dessin suivant (`test_calendrier_structure.py`). Le calcul de la carte est dans `calendrier/carte.js`, en fonctions pures.

**Les essais** (sans base réelle ni réseau) :
- `scripts/tests/test_calendrier_carte.js` (node) : le calcul, sur des états inventés de 1 à 35 jours et de 1 à 8 thèmes, de 260 à 1 100 px : une balise par case dans l'ordre, rallumée = un résultat réussi et rien d'autre, la place de l'avatar et le chemin du jour, le trajet de la marche, sans compte.
- `scripts/tests/test_calendrier_carte.py` (Chromium) : A, sur une base simulée (`calendrier_simule.py`), le dessin (1, 7, 30 et 35 jours au début, au milieu, à la fin et la veille ; 3, 5 et 8 thèmes ; 320, 375, 768, 1 024 et 1 440 px : l'état, le mot et le nom lu de chaque balise, aucun chevauchement, rien hors de la carte, aucun défilement de côté), l'avatar sans et avec la planque, la marche et le mouvement réduit, le clavier, les deux vues, les mêmes demandes que la page d'avant ; B (`--psql`), sur une base locale à l'image de la réelle, avant `vacances_0003`, après, après `0004`, après les deux : la case du jour jouée avec le vrai moteur, l'avatar y marche au retour ; A6, les autres écrans (accueil du lien, « J'ai déjà un code », « Je suis nouveau ou nouvelle », fenêtre d'une case depuis la grille, « Mon compte ») sont ceux de `6b78d2c`, au caractère près, avec et sans le réglage. Le 20/12 : node 5 082 vérifications ; A1 135 cartes sans défaut ; A2 à A6 et B (38 vérifications) : tout passe.
- Les essais d'avant (`test_calendrier_planque.py`, `_invariants`, `_veille`, `_courses`) lisent le calendrier dans l'une ou l'autre vue (`calendrier_vu` : la carte, puis « Voir les cases ») et, là où il ne doit pas être, le cherchent dans les deux (`#app .grille, #app #carte`) : ils gardent leur force. Rejoués le 20/12 : 165, 231, 57 et 4 vérifications, tout passe.

## vacances_0004 : un calendrier dure 35 jours au plus (T298, 8/12/2026)

**État : écrit et essayé sur une base locale ; relu par un Gardien (T299, 8/12) ; montrable ; pas collé.** (La page de la durée est publiée avec le repli « durée seule », `main` 6080653 ; le Calendrier relié à la planque attend sa page.) Décision de l'enseignant (8/12 au soir) : les vacances de Noël à Mayotte vont du 11 décembre au 11 janvier, 32 jours ; « 35 jours pour le moment, infini dans le futur ». Indépendant de `vacances_0003` (pas encore collé : il attend la page du Calendrier relié à la planque) : il se colle seul.

**Ce qu'il change**, partout où la durée est écrite :
- la contrainte `vacances.calendriers.calendriers_check` : `fin - debut <= 29` devient `<= 34` ;
- la contrainte `vacances.cases.cases_numero_check` : numéros de 1 à 600, puis de 1 à 700 (20 thèmes au plus, une case par thème et par jour : 20 × 35) ;
- `cv_prof_creer_calendrier` et `cv_prof_modifier_calendrier` : le contrôle des dates et le message (« 35 jours au plus ») ; le reste de leur texte est celui de `0001`, mot pour mot (fabriqué par `scripts/calendrier_duree_0004.py`) ;
- les commentaires qui disaient « 30 jours au plus ».

**Les autres « 30 » du schéma `vacances`** ne sont pas liés à la durée : les sessions effacées après 30 jours sans usage, les 30 échecs par heure et par réseau (liens de calendrier), la jauge rafraîchie toutes les 30 s (page). Le rang d'un exercice (1 à 99) en reste loin (35 au plus par thème).

**Ce qu'il ne touche pas** : aucune ligne (le calendrier de Noël garde ses 30 cases ; « Modifier » peut l'allonger jusqu'à 35 jours, et seules les cases de demain et des jours suivants sont refaites) ; aucune table ; aucune donnée d'élève ; aucune autre fonction ; le compte commun.

**Sûreté** : refusé sur une base sans le Calendrier, par un autre rôle que `postgres`, au second collage, et si les contraintes ne sont pas celles de `0001` ; un contrôle final annule tout s'il manque quelque chose. **L'inverse** remet `0001` mot pour mot ; il est refusé dès qu'un calendrier dure plus de 30 jours (ou a plus de 600 cases). **La vérification** : 6 lignes en lecture, toutes « ok ».

**La page** : la durée qu'elle propose et contrôle est le réglage `DUREE_MAX` de `calendrier/config.js` (30 aujourd'hui) ; il passe à 35 le jour du collage, par une branche d'une ligne, pas avant. Avec 30, les vacances de Noël proposées (11/12 au 11/01) sont avancées au 9 janvier, et la page le dit. La base reste juge : son message dit sa limite. Un calendrier plus long que `DUREE_MAX` n'est pas envoyé (T299, quatrième tour) : la page écrit « Le calendrier dure 31 jours ; il en dure 30 au plus : avancez le dernier jour. » (la page de `main` affichait « trop long » mais envoyait quand même).

**La borne de triche de `0003` avec 35 jours** (par planque) :
- avec le calendrier de son enseignant·e, une case par jour : 5 × 35 + 170 = **345**, le maximum d'un·e élève honnête ;
- une case par thème et par jour (par un appel direct à la base) : au plus 150 crédits de cases par jour ; 20 thèmes sur 35 jours, 700 cases, donc au plus 3 500 + 170, à 150 par jour ;
- avec un espace du Calendrier créé exprès : au plus 150 par jour, plus les 170 une fois : 150 × 35 + 170 = **5 420** sur 35 jours. Le plafond du jour, lui, ne change pas.

**Le résumé pour l'enseignant (cinq lignes)**
> **Un calendrier de 35 jours (vacances_0004)**
> - Un calendrier dure désormais 35 jours au plus (au lieu de 30) : les vacances de Noël, du 11 décembre au 11 janvier (32 jours), tiennent dans un seul calendrier. Votre calendrier d'essai garde ses 30 cases ; « Modifier » peut l'allonger.
> - Rien d'autre ne change : aucune ligne, aucune donnée d'élève, aucune table ; seulement la limite de durée (et le nombre de cases qui en découle, 700 au plus), dans la base et dans deux fonctions.
> - Avec le Calendrier relié à la planque (vacances_0003), un téléphone trafiqué obtient au plus 345 crédits sur un calendrier d'une case par jour pendant 35 jours (le maximum d'un·e élève honnête), et 5 420 sur 35 jours avec un espace créé exprès (toujours 150 par jour au plus).
> - Coller C3 d'un bloc, puis Run (le fichier contient « drop constraint » : si l'éditeur demande de confirmer, c'est attendu). Puis C4, en lecture : 6 lignes « ok ». Il se colle avant ou après vacances_0003, seul.
> - Un fichier inverse remet 30 jours ; il est refusé dès qu'un calendrier dure plus de 30 jours.

**Lever la limite plus tard (« infini dans le futur »)** : la durée protège le nombre de cases (`numero`, 700 ; la fabrication des cases et le tableau de l'enseignant·e, qui envoie toutes les cases et tous les résultats en un seul objet), et la charge de la page (la grille, la jauge). Pour une durée libre, il faudrait des calendriers par périodes (ou une fenêtre glissante de cases), un tableau paginé, et revoir les bornes de crédits ; pas avant décision.

**Les essais** : `scripts/tests/test_calendrier_duree.py` (base locale, données inventées) : sûreté (mauvaise base, autre rôle, second collage, aucune ligne modifiée), 31, 32 et 35 jours acceptés (créer et modifier), 36 refusés, 700 cases pour 20 thèmes, vérification, inverse refusé puis exact, recollage, les deux ordres avec `0003`, l'inverse de `0003` avec `0004` en base.
