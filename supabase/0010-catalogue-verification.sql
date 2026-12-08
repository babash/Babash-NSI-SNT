-- Après base_unique_0010_catalogue : vérification en lecture seule (métadonnées, catalogue et count(*) ; aucune
-- valeur d'une colonne de données d'élèves n'est lue). Se colle dans l'éditeur SQL, ou se lance par l'outil execute_sql.
-- Deux colonnes d'attendus : juste après 0010, et après 0014 (le haut à gagner, collé ensuite le 8/12/2026).
-- La colonne « etat » dit lequel des deux la base porte (0014 est là si l'emplacement « haut » existe), et le verdict
-- compare à l'attendu de cet état. Tout doit être « ok ».
with etat as (select case when exists (select 1 from commun.emplacements where id = 'haut') then '0014' else '0010' end as e),
r(controle, apres_0010, apres_0014, trouve) as (
  select 'éléments du catalogue (146 de 0010 et le margouillat ; + le tee-shirt de 0014)', '147', '148',
         (select count(*) from commun.elements)::text
  union all select 'trophées de la classe (famille classe, haut_fait, actifs)', '9', '10',
         (select count(*) from commun.elements where famille = 'classe' and acces = 'haut_fait' and actif)::text
  union all select 'pièces libres (margouillat, bandana, kishali sur la tête et sur les épaules)', '4', '4',
         (select count(*) from commun.elements where acces = 'libre')::text
  union all select 'objets à acheter : à 40 crédits / à 100 (dos et autour) / autre prix', '89/22/0', '89/22/0',
         (select count(*) filter (where prix = 40) || '/' || count(*) filter (where prix = 100) || '/'
                 || count(*) filter (where prix is distinct from case when emplacement in ('dos', 'autour') then 100 else 40 end)
            from commun.elements where acces = 'credits')
  union all select 'objets à gagner (acces haut_fait)', '32', '33',
         (select count(*) from commun.elements where acces = 'haut_fait')::text
  union all select 'objets des applications, chacun récompense d''un seul haut fait', '15/0', '15/0',
         (select count(*) || '/' || count(*) filter (where (select count(*) from commun.recompenses r where r.element_id = e.id) <> 1)
            from commun.elements e where e.famille = 'applis' and e.acces = 'haut_fait')
  union all select 'objets de saison (famille fidelite)', '4', '4',
         (select count(*) from commun.elements where famille = 'fidelite' and acces = 'haut_fait')::text
  union all select 'objets retirés par l''enseignant (bouchon de Mamoudzou, perche) au catalogue', '0', '0',
         (select count(*) from commun.elements where id in ('tete:bouchon_mamoudzou', 'main:perche_extensible'))::text
  union all select 'hauts faits : en tout / actifs / applications', '33/29/9', '33/29/9',
         (select count(*) || '/' || count(*) filter (where actif) || '/' || count(distinct application) from commun.hauts_faits)
  union all select 'récompenses (haut fait → objet)', '21', '21', (select count(*) from commun.recompenses)::text
  union all select 'activités reconnues : feuilles de TD / cours-quiz / cours-quiz sans thème', '109/25/0', '109/25/0',
         (select count(*) filter (where application = 'td') || '/' || count(*) filter (where application = 'quizz_nsi') || '/'
                 || count(*) filter (where application = 'quizz_nsi' and theme is null) from commun.activites)
  union all select 'colonnes de 0010 (motif, enseignant_id, archivee, theme)', '4', '4',
         (select count(*) from information_schema.columns where table_schema = 'commun'
            and ((table_name = 'elements_debloques' and column_name in ('motif', 'enseignant_id'))
                 or (table_name = 'classes' and column_name = 'archivee') or (table_name = 'activites' and column_name = 'theme')))::text
  union all select 'emplacements (+ « Le haut » de 0014)', '9', '10', (select count(*) from commun.emplacements)::text
  union all select 'fonctions public.commun_ (33 de 0007 et 0008, + offrir et archiver)', '35', '35',
         (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%')::text
  union all select 'commun_prof_offrir et commun_prof_archiver_classe : security definer, appelables par anon', '2', '2',
         (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace
            and p.proname in ('commun_prof_offrir', 'commun_prof_archiver_classe') and p.prosecdef
            and has_function_privilege('anon', p.oid, 'execute'))::text
  union all select 'fonctions commun_ mal fermées (authenticated, pas anon, pas security definer, search_path libre)', '0', '0',
         (select count(*) from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%'
            and (has_function_privilege('authenticated', p.oid, 'execute') or not has_function_privilege('anon', p.oid, 'execute')
                 or not p.prosecdef or p.proconfig is null))::text
  union all select 'fonctions internes de commun appelables par anon ou authenticated', '0', '0',
         (select count(*) from pg_proc p where p.pronamespace = 'commun'::regnamespace
            and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute')))::text
  union all select 'clés étrangères de commun sans index', '0', '0',
         (select count(*) from pg_constraint c where c.contype = 'f' and c.connamespace = 'commun'::regnamespace
            and not exists (select 1 from pg_index i where i.indrelid = c.conrelid
                            and (i.indkey::int2[])[0:cardinality(c.conkey) - 1] @> c.conkey
                            and (i.indkey::int2[])[0:cardinality(c.conkey) - 1] <@ c.conkey))::text
  union all select 'tables de commun sans RLS ou ouvertes à anon', '0', '0',
         (select count(*) from pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r'
            and (not c.relrowsecurity or has_table_privilege('anon', c.oid, 'select,insert,update,delete')))::text
)
select controle, apres_0010, apres_0014, trouve, (select e from etat) as etat,
       case when trouve = case (select e from etat) when '0014' then apres_0014 else apres_0010 end then 'ok' else 'ÉCART' end as verdict
from r;
