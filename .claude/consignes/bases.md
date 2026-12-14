# Bases Supabase : le résumé

Pour qui écrit, relit ou vérifie un SQL, ou branche une page sur la base. Détail : `detail/bases.md`. **L'état de la base (ce qui est collé, ce qui attend) n'est pas une règle** : `detail/etat-des-bases.md`, puis `supabase/LISEZMOI.md` et `docs/SUPABASE.md`.

## Ce que l'enseignant cherche
Garder la main sur tout ce qui touche aux données de ses élèves : il voit le SQL exact avant qu'il s'applique, et c'est lui qui le colle. La base est gratuite et sans sauvegarde : une erreur ne se rattrape pas.

## Avant tout
1. **Aucune modification de base sans que l'enseignant ait vu le SQL exact.** Un choix par délégation ne vaut jamais accord pour une base. Seule délégation : le Calendrier des vacances, sauf ce qui le relie au compte commun. (20/11)
2. **Les agents lisent les métadonnées seulement** (tables, colonnes, fonctions, règles d'accès, droits, conseillers, `count(*)`), jamais une valeur d'une colonne de données d'élèves. Les essais d'écriture se font sur une reproduction locale, avec des données inventées. Rien n'est créé sur la vraie base, même de passager.
3. **Une seule base pour toutes les applications** : `cukahpyqkljiddmimpyi`, « Babash - applications ». L'ancien projet `gkyvaugipddjqjvvpopw` ne garde que les objets `guilde_*`, auxquels on ne touche pas.

## Comment une migration s'applique
4. **L'Architecte écrit** le fichier (`supabase/NNNN-….sql`, avec `begin;` et `commit;`), son inverse, sa vérification en lecture et un résumé exact, risques acceptés compris ; `schema.sql` change dans le même commit.
5. **Un Gardien relit le SQL avant qu'il soit montré** ; un fichier régénéré est comparé à la version relue (empreinte). (contrôle : `.github/gardien/empreintes_migration.py`)
6. **Le chef d'orchestre envoie des fichiers numérotés, un par un ; l'enseignant colle lui-même** chaque fichier dans l'éditeur SQL.
7. **Après le collage** : vérification en lecture, contrôle d'un Gardien (métadonnées, conseillers), ligne au journal.
8. Seul un fichier sans instruction à confirmer (un index) passe par l'outil d'application. Un collage ne s'inscrit pas à l'historique : l'y inscrire est une écriture, à montrer aussi.
9. **La page avant la base** : une page est publiée avant le collage, avec des textes vrais avant comme après (réglages `COMPTE_COMMUN_…` de `reglages.js`). Une page ne dit jamais ce que la base ne fait pas encore.
10. Un retrait se fait en deux temps : ajouter, publier la page, retirer.

## La forme d'un schéma
11. **Un schéma par application**, jamais exposé à l'API, tables en français, un commentaire sur chaque table et chaque colonne ; seules les fonctions d'entrée sont dans `public`, avec le préfixe de l'application. Une nouvelle application prend son schéma après inscription au registre.
12. **RLS partout, aucun droit direct d'`anon`**, accès par des fonctions `security definer` à `search_path` fixé ; les exceptions sont listées dans les règles.
13. **Qui voit quoi est tenu par la base**, pas par la page.

## Les clés et les données
14. **Une page utilise la clé « publishable »**, envoyée dans l'en-tête `apikey`, jamais en `Authorization: Bearer` quand on écrit l'appel soi-même. Une clé « service_role » ou « secret » n'est jamais écrite, nulle part.
15. **Toute donnée nouvelle sur les élèves est dite à l'enseignant** dans le résumé du SQL, et dans le champ `donnees_eleves` de la fiche.
16. Jamais de code de classe réel, de code ou de pseudo d'élève dans un fichier, un exemple ou un essai : des valeurs inventées.

## Quand lire le détail
Avant d'écrire ou de relire un SQL, pour un cas de délégation, une clé, un schéma pas encore aux règles, ou la remise à zéro des comptes : `detail/bases.md`, puis `architecture/regles-supabase.md` et `architecture/registre-tables.md` du projet. Pour savoir ce qui est en base aujourd'hui : `detail/etat-des-bases.md`, à vérifier en lecture.
