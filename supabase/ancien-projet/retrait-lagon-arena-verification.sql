-- Ancien projet « Lagon Arena » (gkyvaugipddjqjvvpopw), après retrait-lagon-arena.sql : vérification en lecture seule
-- (métadonnées et count(*) ; aucune valeur n'est lue). Se colle dans l'éditeur SQL de l'ancien projet, ou se lance par
-- l'outil execute_sql. Les lignes « ok » doivent l'être toutes ; les lignes « à comparer » se comparent au bilan
-- affiché par le retrait (colonne « Après »).
with
lagon_tables(nom) as (values ('salles'), ('salles_secret'), ('joueurs'), ('joueurs_secret'), ('tortues'), ('scores'),
                             ('compteurs'), ('pantheon'), ('admin_secret')),
lagon_fonctions(nom) as (values
  ('changer_jeton'), ('codes_manche'), ('codes_session'), ('compter'), ('creer_salle'), ('definir_config'),
  ('definir_etablissement'), ('deposer_tortue'), ('enregistrer_scores'), ('etat_depots'), ('heure_serveur'),
  ('liberer_pseudo'), ('ma_tortue'), ('ma_tortue_pantheon'), ('menage'), ('mon_entree_pantheon'),
  ('nom_etablissement'), ('nouveau_jeton_pantheon'), ('pantheon_admin'), ('pantheon_classe'), ('pantheon_lycees'),
  ('pantheon_retirer'), ('pantheon_top'), ('pantheon_valider'), ('piloter_salle'), ('proposer_pantheon'),
  ('rejoindre'), ('retirer_joueur'), ('retrouver_session'), ('statistiques'), ('verifier_admin'), ('verifier_prof')),
r(controle, attendu, trouve) as (
  select 'c''est bien l''ancien projet (ni schéma commun, ni schéma lagon)', 'oui',
         case when to_regnamespace('commun') is null and to_regnamespace('lagon') is null then 'oui' else 'non' end
  union all select 'tables de l''ancien Lagon Arena encore là', '0',
         (select count(*) from pg_class c join lagon_tables l on l.nom = c.relname where c.relnamespace = 'public'::regnamespace)::text
  union all select 'fonctions de l''ancien Lagon Arena encore là', '0',
         (select count(*) from pg_proc p join lagon_fonctions l on l.nom = p.proname where p.pronamespace = 'public'::regnamespace)::text
  union all select 'objets de public hors de la Guilde (hors extensions)', '0',
         ((select count(*) from pg_class c where c.relnamespace = 'public'::regnamespace and c.relkind in ('r', 'p', 'v', 'm', 'S', 'f', 'c')
             and c.relname not like 'guilde\_%' and not exists (select 1 from pg_depend d where d.objid = c.oid and d.deptype in ('e', 'x')))
          + (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname not like 'guilde\_%'
             and not exists (select 1 from pg_depend d where d.objid = p.oid and d.deptype in ('e', 'x'))))::text
  union all select 'tables de l''ancien Lagon Arena dans la publication du temps réel', '0',
         (select count(*) from pg_publication_tables t join lagon_tables l on l.nom = t.tablename where t.schemaname = 'public')::text
  union all select 'table guilde_progression présente', 'oui',
         (select case when count(*) = 1 then 'oui' else 'non' end from pg_class c
            where c.relnamespace = 'public'::regnamespace and c.relname = 'guilde_progression' and c.relkind = 'r')
  union all select 'Guilde : RLS de guilde_progression [à comparer : inchangée par le retrait]', 'à comparer',
         (select case when c.relrowsecurity then 'active' else 'inactive' end from pg_class c
            where c.relnamespace = 'public'::regnamespace and c.relname = 'guilde_progression')
  union all select 'Guilde : objets (tables, séquences, fonctions) [à comparer au bilan]', 'à comparer',
         ((select count(*) from pg_class c where c.relnamespace = 'public'::regnamespace and c.relname like 'guilde\_%' and c.relkind <> 'i')
          + (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'guilde\_%'))::text
  union all select 'Guilde : fonctions appelables par anon [à comparer : 3 attendues]', 'à comparer',
         (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'guilde\_%'
            and has_function_privilege('anon', p.oid, 'execute'))::text
  union all select 'Guilde : lignes de guilde_progression [à comparer au bilan]', 'à comparer',
         (select count(*) from public.guilde_progression)::text
)
select controle, attendu, trouve,
       case when attendu = 'à comparer' then 'à comparer' when attendu = trouve then 'ok' else 'ÉCART' end as verdict
from r;
