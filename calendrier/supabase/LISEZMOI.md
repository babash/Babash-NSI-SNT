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
| `calendrier/supabase/schema.sql` | — | Le script complet de l'application, pour installer une copie (après le `schema.sql` du socle) : `0001`, l'index de `0002` et, depuis T294, `0003` (partie B) et, depuis T298, `0004` (partie C). Essayé : la même empreinte que les migrations (`scripts/tests/test_calendrier_compte_commun.py`). |
| `calendrier/supabase/0002-index-resultats.sql` (et son inverse) | `vacances_0002_index_resultats` | Ajoute l'index `vacances.resultats_case (calendrier_id, numero)`, qui couvre la clé étrangère des résultats vers les cases (conseiller de performance 0001, relevé après l'application du 20/11). **Appliqué le 24/11 à 13:30 (version 20261124103014)** ; vérifié en lecture : l'index et son commentaire sont en base, identiques au fichier. L'inverse retire l'index sans rien effacer. |
| `calendrier/supabase/0003-compte-commun.sql` (son inverse et sa vérification) | `vacances_0003_compte_commun` | **Écrit le 8/12 (T294) ; relu par un Gardien en trois tours (T296, T299 deux fois) ; montrable ; pas collé.** Relie le Calendrier au compte commun : entrée avec le code de la planque, anciens codes reliés, 5 crédits par case validée et les hauts faits du Calendrier accordés par la base, jeu sans compte. Détail plus bas. À coller par l'enseignant (la délégation du 20/11 ne couvre pas ce qui relie le Calendrier au compte commun). |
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
  - les résultats pas encore reçus par la base (envoi différé, quand le réseau manque) ;
  - le calendrier choisi, et le fait que le code a été noté.

  Tout, sauf la session, est rattaché à l'élève par une **empreinte de son code** (pas le code lui-même) ; pour un compte né de la planque (`vacances_0003`), qui n'a pas de code du Calendrier, par une **empreinte de son compte du Calendrier** (rendue par la base, jamais un code). Un résultat en attente n'est envoyé qu'avec la session de l'élève qui l'a produit : si Lou joue sans réseau, quitte (« Ce n'est pas moi »), puis Sam entre sur le même téléphone, le résultat de Lou n'est ni montré à Sam ni envoyé avec son jeton ; il partira si Lou revient sur ce téléphone avec son code avant l'échéance.

  **L'échéance :** 1 jour après l'écriture, ou 30 jours si l'élève a coché « C'est mon téléphone » (la session : 1 jour ou 30 jours après l'entrée ; entrée par la planque, voir « Ce qui reste ouvert sur l'appareil » plus bas). Après l'échéance, rien n'est plus lu, et tout est effacé à l'ouverture suivante de la page sur cet appareil (une page fermée ne peut rien effacer). « Effacer mes données » efface aussi tout ce que l'appareil garde de l'élève ; « Ce n'est pas moi » ferme la session et laisse seulement les résultats en attente, jusqu'à leur échéance. L'état du calendrier n'est gardé qu'en mémoire, le temps que la page est ouverte. Le choix clair ou obscur (clé `theme`, la même que sur le reste du site depuis T135) n'est rattaché à personne.
- **Les essais au hasard.** Un code faux, un lien de calendrier faux et **un prénom déjà pris** comptent comme des essais. Les seuils, par heure et par réseau : 20 essais pour un code d'élève, 10 pour un code d'enseignant·e, 30 pour un calendrier (lien ou prénom), 60 créations.

### Le texte du champ `donnees_eleves` de la fiche (à transmettre au Bibliothécaire)

Le texte en service (avant `vacances_0003`) :

> Le Calendrier des vacances garde en ligne, dans la base de l'enseignant (Supabase, schéma `vacances`), le prénom ou le pseudo choisi par l'élève (jamais le nom de famille), son code d'accès et, pour chaque case jouée, le niveau, la réussite, les étoiles, le nombre d'essais et de coups de pouce, la durée et la date. Les réponses tapées ne sont jamais envoyées. Un compte est effacé au premier usage de l'application après 12 mois sans visite ; un calendrier et ses résultats, au premier usage après 12 mois suivant sa fin. Sur le téléphone ou l'ordinateur de l'élève, la page garde la session, la partie en cours et les résultats pas encore envoyés (quand le réseau manque), rattachés à l'élève par une empreinte de son code : un résultat n'est jamais envoyé pour un·e autre élève. Ces données ne sont plus lues après 1 jour (30 jours si l'élève a coché « C'est mon téléphone »), et elles sont effacées à l'ouverture suivante de la page. L'élève peut tout effacer à tout moment, en ligne et sur l'appareil (« Effacer mes données ») ; l'enseignant·e peut retirer un·e élève ou supprimer un calendrier. Aucun classement : la classe ne voit que des nombres, sans aucun nom, et seulement si l'enseignant·e a choisi de les montrer.

Le texte proposé pour le jour du collage de `vacances_0003` (à publier avec la branche `archi/t294b-code-dans-calendrier`, pas avant) :

> Le Calendrier des vacances garde en ligne, dans la base de l'enseignant (Supabase, schéma `vacances`), le prénom ou le pseudo de l'élève (celui de sa planque quand il ou elle entre avec le code de sa planque ; jamais le nom de famille), son code du Calendrier s'il en a un et, pour chaque case jouée, le niveau, la réussite, les étoiles, le nombre d'essais et de coups de pouce, la durée et la date. Les réponses tapées ne sont jamais envoyées. Relié à la planque, le compte du Calendrier est lié au compte commun : chaque case validée rapporte 5 crédits (une fois par case) et des hauts faits, inscrits au journal du compte commun ; les camarades de classe voient les hauts faits, jamais les crédits. Un ancien code du Calendrier tapé dans la planque y crée une planque reliée. Sans compte, rien n'est envoyé ni gardé. Un compte est effacé au premier usage de l'application après 12 mois sans visite ; un calendrier et ses résultats, au premier usage de l'application après 12 mois suivant sa fin. Sur l'appareil, la page garde la session : entrée par la planque, dans l'onglet seulement (dans le navigateur, 30 jours au plus, avec « C'est mon téléphone »), abandonnée dès que la page voit que la planque s'est fermée ou a changé ; avec un code du Calendrier, dans l'onglet seulement, un jour au plus (dans le navigateur, 30 jours, avec « C'est mon téléphone »). Elle garde aussi la partie en cours et les résultats pas encore envoyés, rattachés à l'élève par une empreinte (jamais un code), 1 jour (30 avec « C'est mon téléphone »). L'élève peut tout effacer (« Effacer mes données du Calendrier » ; sa planque s'efface dans sa planque) ; l'enseignant·e peut retirer un·e élève ou supprimer un calendrier. Aucun classement.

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
- **Le code du Calendrier d'un·e élève relié·e ouvre aussi sa planque** (décision de l'enseignant du 8/12 : « accepter et le dire »). Qui crée un calendrier (l'espace est ouvert à tous) voit, dans son tableau, le code du Calendrier des élèves qui y entrent, et peut leur en donner un nouveau (« Nouveau code ») : ce code ouvre leur planque (avatar, crédits, classes, « Effacer », la réunion à une autre planque). C'est déjà le cas d'une classe commune créée exprès. La page de l'enseignant·e du Calendrier le dit dans la fenêtre de « Nouveau code » (essayé : le code donné ouvre bien la planque). En échange, l'enseignant·e peut dépanner un·e élève qui a perdu le code de sa planque pendant les vacances.
- **Un code du Calendrier relié à la planque de quelqu'un d'autre** (risque nouveau, à soumettre à l'enseignant, T299). Qui connaît le code du Calendrier d'un·e élève, ou trouve son calendrier ouvert dans un onglet, peut le relier à sa propre planque, en retapant ce code. Les cases de l'élève comptent alors pour cette autre planque, et **ce code ouvre ensuite cette autre planque** (avatar, crédits, classes, « Effacer ») ; l'élève ne peut plus relier son code à sa propre planque par la page. C'est la conséquence d'un code connu : aujourd'hui déjà, ce code permet de jouer à la place de l'élève. La page ne montre ce code qu'à l'élève elle-même ou lui-même, dans une session qui lui est accordée (et à l'enseignant·e, dans son tableau) : jamais derrière la question « Relier … ? », jamais dans un autre onglet sans « C'est mon téléphone ». Restent : un onglet laissé ouvert (« Ce n'est pas moi » le ferme), « C'est mon téléphone » coché sur un appareil qui n'est pas le sien, et un code noté, vu ou dit. « Effacer mes données », dans le Calendrier, retire le lien, avec le compte et ses résultats.
- L'espace enseignant·e est « ouvert tel quel » (24/11).

**Revenir en arrière.** `0003-compte-commun-inverse.sql` remet tout comme avant, mot pour mot. Il est **refusé** dès qu'un compte est relié, qu'un gain du Calendrier a été accordé, ou qu'un compte est né de la planque : il ne retire jamais rien à un·e élève.

**Vérifier.** `0003-compte-commun-verification.sql`, en lecture : 14 lignes, toutes « ok », puis les nombres (`count(*)`).

**La remise à zéro B** : aucune table nouvelle, son plan reste juste (elle vide `vacances.eleves`, ses inscriptions, sessions et résultats, et `commun.liens`, déjà au plan). Elle efface aussi le calendrier d'essai du 8/12 (décision de l'enseignant : « c'était un test »).

### Ce que la page fait (publiée avant le collage)

Le Calendrier se branche quand `COMPTE_COMMUN_CODE_DANS` (`reglages.js`) contient `"vacances"`, le jour du collage (branche `archi/t294b-code-dans-calendrier`). Avant, la page est celle d'avant, mot pour mot (essayé). Après : « Aller à ma planque » (avec `?retour=`), « Continuer en tant que … ? », l'avatar de la planque, les gains annoncés par la base (« +5 crédits pour ta case. », « Haut fait : Première case (+20 crédits). », d'après le barème et le catalogue publics ; sans total), « Relier à ma planque » pour un ancien code, « Jouer sans compte », « Me déconnecter ». La planque dit alors que le code marche dans le Calendrier et que le Calendrier donne des crédits (`APPLICATIONS_RELIEES`, `gains: true`).

### Ce qui reste ouvert sur l'appareil (T298)

La session du Calendrier **suit la planque** et **ne passe jamais avant elle** (`calendrier/eleve.js`, `sessionAccordee`). Entrée par la planque, elle porte la **marque** de la session de la planque (`CompteCommun.qui().marque`, une empreinte courte du jeton, qui ne permet ni de le retrouver ni de s'en servir). « Abandonner » la session du Calendrier, c'est la fermer en base (`cv_deconnexion`) et sur l'appareil ; ses résultats en attente restent, rattachés à leur propriétaire, jusqu'à leur échéance (comme « Ce n'est pas moi »). La vérification se fait à l'ouverture de la page, au retour arrière, quand l'onglet revient au premier plan, et quand la planque change dans un autre onglet.

| Cas | Ce qui se passe | Phrase de « Mon compte » | Essai (`test_calendrier_planque.py`) |
|---|---|---|---|
| Entrée par la planque, sans « C'est mon téléphone » | La session du Calendrier est gardée **dans l'onglet seulement** (`sessionStorage`), comme la planque ; fermer l'onglet ferme les deux. | « Tu es connecté·e dans cet onglet seulement. Ferme l'onglet ou touche « Me déconnecter » : ta planque et ton calendrier se ferment ici. » | A |
| Un autre onglet du même navigateur | Ni planque ni calendrier : la page du lien. | — | B (et le second onglet de `p2` du Gardien) |
| Poste partagé : l'élève suivant·e ouvre sa planque, puis le Calendrier | « Continuer en tant que [son pseudo] ? » ; jamais le calendrier, le code ni la planque du ou de la précédent·e : derrière la question « Relier … ? », rien n'est dessiné (cas H2b). Seule exception : un onglet laissé ouvert (ligne plus bas). | — | C, H, H2b (et `p5_poste_partage.py`, S11 de `a1_appareil.py`, `a10_relier.py` des Gardiens) |
| Entrée par la planque, avec « C'est mon téléphone » | Gardée **dans le navigateur** (`localStorage`), 30 jours après l'entrée au plus (la planque : 30 jours après le dernier usage, donc au moins autant). Un autre onglet y entre aussi, comme la planque. | « Tu restes connecté·e dans ce navigateur. » | D |
| Une autre planque s'ouvre dans ce navigateur | La session du Calendrier est abandonnée ; « Continuer en tant que [l'autre] ? ». Un onglet resté ouvert sur l'ancien calendrier le quitte dès qu'il revient au premier plan. | — | D |
| Planque fermée (« Me déconnecter » ou « Ce n'est pas moi » dans la planque, jeton expiré), puis retour au Calendrier, même par le bouton retour | La session du Calendrier est abandonnée ; la page du lien. | — | E |
| Un code du Calendrier, relié ou non, sans « C'est mon téléphone » (T299) | Avec le réglage : dans l'onglet seulement, un jour au plus ; un autre onglet n'a ni le calendrier ni le code (cas H3). Sans le réglage : comme avant, dans le navigateur, un jour. | Le code | H3, I |
| Un code du Calendrier, avec « C'est mon téléphone » | Dans le navigateur, 30 jours, comme avant : tout onglet de ce navigateur y entre et voit le code. À ne cocher que sur son propre appareil. | Le code | — |
| Un code du Calendrier, puis une planque s'ouvre (autre que celle à laquelle il a été relié sur cet appareil) | La session du code est abandonnée ; « Continuer en tant que [la planque] ? ». Si c'est la même personne, elle entre avec sa planque ; ses anciennes cases restent sur son compte du Calendrier, qu'elle relie en entrant avec son code du Calendrier, planque fermée, puis « Relier à ma planque » (en retapant ce code). | — | F |
| « Relier à ma planque » depuis un code du Calendrier, planque fermée (T299) | La fenêtre propose « Aller à ma planque ». Seul ce bouton note l'intention de relier : dans l'onglet, pour cette session du Calendrier seulement (son propriétaire et l'empreinte de son jeton), 15 minutes. Au retour, la question s'ouvre : « Relier le compte du Calendrier de [pseudo] à la planque de [pseudo] ? ». Le focus est sur « Ne pas relier » ; rien ne se relie sans **retaper le code du Calendrier** ; « Ne pas relier », « Fermer », Échap ou « Ce n'est pas moi » abandonnent la session du code (la planque ouverte passe avant). Une fois relié, la session porte la marque de cette planque. | — | « ancien code relié », H |
| « Relier à ma planque » laissé en plan, puis quelqu'un d'autre ouvre sa planque dans le même onglet (S11, H2b des Gardiens) | Sans « Aller à ma planque », aucune intention : la session du code est abandonnée, « Continuer en tant que [l'autre] ? ». Avec, dans le quart d'heure : la question s'ouvre sur un fond neutre (ni calendrier, ni code, ni « Mon code et mon compte » ; la page derrière est inerte, au clavier comme au lecteur d'écran) ; seules ses actions marchent, toute autre abandonne la session ; l'autre ne peut relier qu'en tapant un code qu'on ne lui montre pas ; « Ce n'est pas moi », « Ne pas relier », « Fermer » ou Échap le ramènent à sa planque. | — | H, H2b |
| Un calendrier laissé ouvert dans un onglet (ancien code) | La personne suivante, dans ce même onglet, a le calendrier et le code, comme aujourd'hui, et peut relier ce compte à sa propre planque en retapant ce code (risque nouveau, plus haut). « Ce n'est pas moi » ferme la session. | Le code | — |
| « Jouer sans compte » après quelqu'un d'autre | On ne l'atteint qu'après la fermeture de la session précédente (« Me déconnecter », ou « Ce n'est pas moi » à « Continuer en tant que … ? ») ; rien n'est envoyé ni gardé. | — | G |
| « Me déconnecter » dans le Calendrier | Ferme la session du Calendrier **et** la planque ouverte sur l'appareil, quel que soit le chemin d'entrée. | — | parcours principal, G |

### Les essais (base locale, données inventées)

- `scripts/tests/test_calendrier_compte_commun.py` : la base reconstruite à l'empreinte de la réelle (fonctions, colonnes, contraintes, index, catalogue : identiques, lues le 8/12), puis 48 vérifications : collage, second collage et mauvaise base refusés, gains d'une case (une fois), autre niveau, case à venir, autre calendrier, résultat fabriqué, plafond du jour et reprise le lendemain, chacun des 8 hauts faits, sans compte, ancien code relié (dans le Calendrier et dans la planque), fusion, pseudo déjà pris, effacements, ménage, vérification en lecture, inverse refusé puis exact (empreinte identique), recollage, `schema.sql` ; depuis T298, les gardes des inverses de `0014` et de `0010` sous `vacances_0003` (53 vérifications).
- `scripts/tests/test_calendrier_planque.py` : dans Chromium, le site servi sous sa vraie adresse : avant et après le réglage, le parcours de la planque, une case jouée avec le vrai moteur, le jeu sans compte, l'ancien code relié, 320, 768 et 1440 px en clair et en obscur ; depuis T298, toutes les pages du Calendrier non vides et sans erreur JavaScript (avec et sans le réglage, avant et après la migration), la page de l'enseignant·e de bout en bout (espace, calendrier, tableau, « Nouveau code », message pour Pronote, deux pseudos identiques), et les cas de l'appareil A à G (133 vérifications).

### Les inverses du socle sous `vacances_0003` (T298)

`0003` s'appuie sur `0010` (hauts faits, récompenses, verrou de `commun.crediter`), pas sur `0014`. L'inverse de `0010` est donc **refusé** tant que `public.cv_entrer_commun(uuid, text)` existe (« défaire d'abord vacances_0003 »), sans rien modifier ; sans `0003`, il passe comme avant. L'inverse de `0014` n'a pas cette faille : il ne touche que le haut à gagner, que le Calendrier n'emploie pas, et il passe avec ou sans `0003` (essayé). Ces inverses ne sont jamais collés sans décision de l'enseignant.
- `scripts/calendrier_inverse_0003.py` fabrique l'inverse à partir de `0001` (`--verifier` dit s'il est à jour).

## vacances_0004 : un calendrier dure 35 jours au plus (T298, 8/12/2026)

**État : écrit et essayé sur une base locale ; relu par un Gardien (T299, 8/12) ; montrable ; pas collé.** Décision de l'enseignant (8/12 au soir) : les vacances de Noël à Mayotte vont du 11 décembre au 11 janvier, 32 jours ; « 35 jours pour le moment, infini dans le futur ». Indépendant de `vacances_0003` : il se colle avant ou après, seul (essayé dans les deux ordres : même empreinte).

**Ce qu'il change**, partout où la durée est écrite :
- la contrainte `vacances.calendriers.calendriers_check` : `fin - debut <= 29` devient `<= 34` ;
- la contrainte `vacances.cases.cases_numero_check` : numéros de 1 à 600, puis de 1 à 700 (20 thèmes au plus, une case par thème et par jour : 20 × 35) ;
- `cv_prof_creer_calendrier` et `cv_prof_modifier_calendrier` : le contrôle des dates et le message (« 35 jours au plus ») ; le reste de leur texte est celui de `0001`, mot pour mot (fabriqué par `scripts/calendrier_duree_0004.py`) ;
- les commentaires qui disaient « 30 jours au plus ».

**Les autres « 30 » du schéma `vacances`** ne sont pas liés à la durée : les sessions effacées après 30 jours sans usage, les 30 échecs par heure et par réseau (liens de calendrier), la jauge rafraîchie toutes les 30 s (page). Le rang d'un exercice (1 à 99) en reste loin (35 au plus par thème).

**Ce qu'il ne touche pas** : aucune ligne (le calendrier de Noël garde ses 30 cases ; « Modifier » peut l'allonger jusqu'à 35 jours, et seules les cases de demain et des jours suivants sont refaites) ; aucune table ; aucune donnée d'élève ; aucune autre fonction ; le compte commun.

**Sûreté** : refusé sur une base sans le Calendrier, par un autre rôle que `postgres`, au second collage, et si les contraintes ne sont pas celles de `0001` ; un contrôle final annule tout s'il manque quelque chose. **L'inverse** remet `0001` mot pour mot ; il est refusé dès qu'un calendrier dure plus de 30 jours (ou a plus de 600 cases). **La vérification** : 6 lignes en lecture, toutes « ok ».

**La page** : la durée qu'elle propose et contrôle est le réglage `DUREE_MAX` de `calendrier/config.js` (30 aujourd'hui) ; il passe à 35 le jour du collage, par la branche `archi/t298c-duree-35-jours`, pas avant. Avec 30, les vacances de Noël proposées (11/12 au 11/01) sont avancées au 9 janvier, et la page le dit. La base reste juge : son message dit sa limite. Un calendrier plus long que `DUREE_MAX` n'est pas envoyé (T299, quatrième tour) : la page écrit « Le calendrier dure 31 jours ; il en dure 30 au plus : avancez le dernier jour. » (la page de `main` affichait « trop long » mais envoyait quand même).

**La borne de triche de `0003` avec 35 jours** (par planque) :
- avec le calendrier de son enseignant·e, une case par jour : 5 × 35 + 170 = **345**, le maximum d'un·e élève honnête ;
- une case par thème et par jour (par un appel direct à la base) : au plus 150 crédits de cases par jour ; 20 thèmes sur 35 jours, 700 cases, donc au plus 3 500 + 170, à 150 par jour ;
- avec un espace du Calendrier créé exprès : au plus 150 par jour, plus les 170 une fois : 150 × 35 + 170 = **5 420** sur 35 jours. Le plafond du jour, lui, ne change pas.

**Le résumé pour l'enseignant (cinq lignes)**
> **Un calendrier de 35 jours (vacances_0004)**
> - Un calendrier dure désormais 35 jours au plus (au lieu de 30) : les vacances de Noël, du 11 décembre au 11 janvier (32 jours), tiennent dans un seul calendrier. Votre calendrier d'essai garde ses 30 cases ; « Modifier » peut l'allonger.
> - Rien d'autre ne change : aucune ligne, aucune donnée d'élève, aucune table ; seulement la limite de durée (et le nombre de cases qui en découle, 700 au plus), dans la base et dans deux fonctions.
> - Avec le Calendrier relié à la planque (vacances_0003), un téléphone trafiqué obtient au plus 345 crédits sur un calendrier d'une case par jour pendant 35 jours (le maximum d'un·e élève honnête), et 5 420 sur 35 jours avec un espace créé exprès (toujours 150 par jour au plus).
> - Coller C3 d'un bloc, puis C4 (lecture) : 6 lignes « ok ». Il se colle avant ou après vacances_0003, seul.
> - Un fichier inverse remet 30 jours ; il est refusé dès qu'un calendrier dure plus de 30 jours.

**Lever la limite plus tard (« infini dans le futur »)** : la durée protège le nombre de cases (`numero`, 700 ; la fabrication des cases et le tableau de l'enseignant·e, qui envoie toutes les cases et tous les résultats en un seul objet), et la charge de la page (la grille, la jauge). Pour une durée libre, il faudrait des calendriers par périodes (ou une fenêtre glissante de cases), un tableau paginé, et revoir les bornes de crédits ; pas avant décision.

**Les essais** : `scripts/tests/test_calendrier_duree.py` (base locale, données inventées) : sûreté (mauvaise base, autre rôle, second collage, aucune ligne modifiée), 31, 32 et 35 jours acceptés (créer et modifier), 36 refusés, 700 cases pour 20 thèmes, vérification, inverse refusé puis exact, recollage, les deux ordres avec `0003`, l'inverse de `0003` avec `0004` en base.
