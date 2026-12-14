# Bases Supabase : le détail

Le « rapport complet » du domaine. **À lire seulement si c'est nécessaire** : un cas que le résumé (`../bases.md`) ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis. Les mots de l'enseignant y sont mot pour mot ; une décision plus récente l'emporte sur une plus ancienne.

## Les critiques de l'enseignant

Aucune critique numérotée n'a ce domaine pour sujet principal ; voir les décisions ci-dessous.

## Les règles proposées par les Critiques

Aucune pour ce domaine.

## Décisions, cas limites et exceptions
- **Pourquoi l'enseignant colle lui-même** (constats des 20/11 et 24/11) : l'outil d'application annule de lui-même toute demande de confirmation, et rien ne tourne.
- **Délégation du Calendrier** (20/11) : le SQL du Calendrier peut passer sans être montré, sauf ce qui le relie au compte commun. `vacances_0003` (lien avec la planque) et `vacances_0004` (durée) ont donc été montrés.
- **Rien sur la vraie base** : le 8/12, un Architecte a créé une table temporaire de session sur la vraie base pour fabriquer un comptage (aucune donnée, disparue) : rappelé à l'ordre.
- **L'ancien projet ne répond pas toujours aux lectures** : l'enseignant colle alors une lecture et renvoie son résultat.
- **Empreintes** : chaque fichier montré a son sha256 ; un fichier corrigé dans ses commentaires seulement se prouve par l'empreinte sans commentaires.
- **Un SQL relu se verse au dépôt** : le 8/12, `0010`, `0011`, `0012`, `vacances_0003` et Alien `0002` à `0004`, relus mais gardés dans le dossier de travail, ont été perdus avec lui (`0010` a été retrouvé dans une pièce jointe).
- **Un SQL irréversible** (remise à zéro des comptes) n'est montré qu'au moment de le coller, après une nouvelle relecture.
- **Clés** : les anciennes clés « anon » au format JWT disparaissent fin 2026 (annonce de Supabase, date à confirmer) ; on n'envoie jamais la clé en `Authorization: Bearer` quand on écrit l'appel soi-même (supabase-js s'en charge seul).
- **Schémas pas encore aux règles** : voir `detail/etat-des-bases.md`.
- **Risques acceptés, à dire dans les résumés** : l'espace enseignant·e « ouvert tel quel » ; le résultat déclaré par la page du Calendrier ; qui connaît le code du Calendrier d'un·e élève peut entrer dans sa planque ou le relier à la sienne (« Accepter et le dire », 9/12).

## Décisions remplacées
| Décision remplacée | Remplacée par |
|---|---|
| Le SQL du Calendrier, à montrer avant toute application (20/11) | Délégué pour le Calendrier seulement (20/11, vers 15:00) |
| « L'état au 25/11 » dans `CLAUDE.md` | `detail/etat-des-bases.md`, document d'état (refonte du 8/12) |

## Le texte d'avant la refonte

Texte gardé tel qu'il était sur `main` le 9/12/2026, pour mémoire et pour la table de correspondance. Là où il contredit le résumé ou les décisions ci-dessus, plus récentes, ce sont eux qui l'emportent.

### Ancien `CLAUDE.md`, « 6. Les bases Supabase »

- Une seule base pour toutes les applications : `cukahpyqkljiddmimpyi`, « Babash - applications », organisation « babash », offre gratuite (2 projets au plus, aucune sauvegarde). L'ancien projet de Lagon Arena, `gkyvaugipddjqjvvpopw`, ne doit garder que les objets `guilde_*`, auxquels on ne touche pas ; ses tables de Lagon y sont encore, à vider par l'enseignant lui-même (SQL approuvé le 20/11, renvoyé le 24/11). Règles : `architecture/regles-supabase.md` ; registre : `architecture/registre-tables.md` ; état et marches : `supabase/LISEZMOI.md`, `docs/SUPABASE.md`.
- Les agents lisent les **métadonnées seulement** (tables, colonnes, fonctions, règles d'accès, droits, conseillers, `count(*)`), jamais une valeur d'une colonne de données d'élèves, même une ligne, même pour essayer. Les essais d'écriture se font sur une reproduction locale, avec des données inventées.
- **Aucune modification de base sans que l'enseignant ait vu le SQL exact.** Seule délégation : le Calendrier des vacances (20/11), sauf ce qui le relie au compte commun.
- **Comment une migration s'applique aujourd'hui** (constats des 20/11 et 24/11 : l'outil d'application annule de lui-même toute demande de confirmation, et rien ne tourne) :
  1. l'Architecte écrit le fichier, son inverse, sa vérification en lecture et un résumé exact, risques acceptés compris ;
  2. **un Gardien relit le SQL avant qu'il soit montré** à l'enseignant ; un fichier régénéré après cette relecture est comparé à la version relue ;
  3. le chef d'orchestre envoie des **fichiers numérotés dans l'ordre, un par un** ; l'enseignant **colle lui-même** chaque fichier tel quel (avec `begin;` et `commit;`) dans l'éditeur SQL ;
  4. le chef d'orchestre lance la vérification en lecture ; un Gardien contrôle (métadonnées, conseillers) et l'inscrit au journal ;
  5. seul un fichier sans instruction à confirmer (un index, par exemple) passe par l'outil (`apply_migration`, au nom du fichier, sans `begin;` ni `commit;`). Un collage ne s'inscrit pas à l'historique des migrations : l'y inscrire est une écriture, à montrer aussi.
- Une migration est un fichier du dépôt de l'application (`supabase/NNNN-….sql`, avec `begin;` et `commit;`), avec son inverse `NNNN-…-inverse.sql` et `LISEZMOI.md` ; le script complet (`schema.sql`) change dans le même commit ; un retrait se fait en deux temps (ajouter, publier la page, retirer). **Une page ne dit jamais ce que la base ne fait pas encore** : elle est publiée avant le collage, avec des textes vrais avant comme après (réglages `COMPTE_COMMUN_…` de `reglages.js`).
- Un schéma par application, jamais exposé à l'API, avec des tables en français et un commentaire sur chaque table et chaque colonne ; seules les fonctions d'entrée sont dans `public`, avec le préfixe de l'application. En place : `lagon`, `court_circuit`, `vacances`, `commun`, et `grand_oral` (`go_`, Hello GO, autre session). **Pas encore** : SNT 1er jour (`snt_`), Gombessa (`gb_`) et Alien Python (`alien_`) ont leurs tables dans `public`, sans commentaire ; Alien passe au schéma `alien` avec sa migration 0002. Une nouvelle application prend son schéma après inscription au registre.
- Tables : RLS partout, aucun droit direct d'`anon`, accès par des fonctions `security definer` à `search_path` fixé ; les exceptions sont listées dans les règles.
- **Clés** : une page utilise la clé « publishable » du projet (`sb_publishable_…`), envoyée dans l'en-tête `apikey`, jamais en `Authorization: Bearer` quand on écrit l'appel soi-même (supabase-js s'en charge seul). Les anciennes clés « anon » au format JWT disparaissent fin 2026 (annonce de Supabase, date à confirmer).
