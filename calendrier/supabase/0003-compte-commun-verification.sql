-- =============================================================================
--  Calendrier des vacances : vérification de vacances_0003_compte_commun (T294)
--  LECTURE SEULE : métadonnées et nombres de lignes, aucune valeur d'élève.
--  À lancer dans l'éditeur SQL après le collage : chaque ligne doit dire « ok ».
-- =============================================================================
select controle, case when vrai then 'ok' else 'ÉCART' end as resultat from (values
  ('01 les 3 fonctions d''entrée nouvelles existent',
   to_regprocedure('public.cv_entrer_commun(uuid, text)') is not null
   and to_regprocedure('public.cv_relier_planque(uuid, uuid)') is not null
   and to_regprocedure('public.cv_calendrier_sans_compte(text)') is not null),
  ('02 25 fonctions cv_, toutes security definer, search_path fixé, anon seul',
   (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%') = 25
   and (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%'
        and p.prosecdef and p.proconfig is not null and has_function_privilege('anon', p.oid, 'execute')
        and not has_function_privilege('authenticated', p.oid, 'execute')) = 25),
  ('03 les 7 fonctions internes existent',
   (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'vacances'::regnamespace
     and p.proname in ('lien_commun', 'eleves_du_meme_compte', 'hauts_faits_de', 'accorder', 'cc_par_code', 'cc_par_id', 'cc_effacer')) = 7),
  ('04 aucune fonction de vacances ni de commun appelable par l''API',
   not exists (select 1 from pg_catalog.pg_proc p where p.pronamespace in ('vacances'::regnamespace, 'commun'::regnamespace)
               and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute')))),
  ('05 les 4 connecteurs du Calendrier dans commun.applications',
   exists (select 1 from commun.applications a where a.id = 'vacances' and a.mode = 'rattachee' and a.active
           and a.fn_par_code::text = 'vacances.cc_par_code(text)' and a.fn_par_id::text = 'vacances.cc_par_id(uuid)'
           and a.fn_hauts_faits::text = 'vacances.hauts_faits_de(uuid)' and a.fn_effacer::text = 'vacances.cc_effacer(uuid)')),
  ('06 le Calendrier n''accorde rien par sa page ; plafond de 150 par jour inchangé',
   exists (select 1 from commun.applications a where a.id = 'vacances' and not a.accord_par_page and a.plafond_xp_jour = 150)),
  ('07 barème mini_jeu_fait : 5, accordé par le serveur, inchangé',
   exists (select 1 from commun.baremes b where b.application = 'vacances' and b.evenement = 'mini_jeu_fait' and b.xp = 5 and not b.activite_connue)
   and (select count(*) from commun.baremes b where b.application = 'vacances') = 1),
  ('08 hauts faits du Calendrier inchangés : 8 actifs accordés par le serveur, 1 inactif',
   (select count(*) from commun.hauts_faits h where h.application = 'vacances' and h.actif and h.accord = 'serveur') = 8
   and (select count(*) from commun.hauts_faits h where h.application = 'vacances') = 9),
  ('09 vacances.eleves : code facultatif, et complet ou vide',
   exists (select 1 from information_schema.columns c where c.table_schema = 'vacances' and c.table_name = 'eleves' and c.column_name = 'code' and c.is_nullable = 'YES')
   and exists (select 1 from pg_catalog.pg_constraint k where k.conrelid = 'vacances.eleves'::regclass and k.conname = 'eleves_code_complet')
   and not exists (select 1 from vacances.eleves e where (e.code is null) <> (e.code_affiche is null))),
  ('10 toujours 9 tables dans vacances, toutes sous RLS, sans règle, fermées à l''API',
   (select count(*) from pg_catalog.pg_class c where c.relnamespace = 'vacances'::regnamespace and c.relkind = 'r') = 9
   and not exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'vacances'::regnamespace and c.relkind = 'r'
                   and (not c.relrowsecurity or has_table_privilege('anon', c.oid, 'select') or has_table_privilege('authenticated', c.oid, 'select')))
   and not exists (select 1 from pg_policies p where p.schemaname = 'vacances')),
  ('11 schémas vacances et commun fermés à l''API',
   not has_schema_privilege('anon', 'vacances', 'usage') and not has_schema_privilege('authenticated', 'vacances', 'usage')
   and not has_schema_privilege('anon', 'commun', 'usage') and not has_schema_privilege('authenticated', 'commun', 'usage')),
  ('12 cv_resultat, cv_reprise et cv_entrer_commun accordent par vacances.accorder',
   pg_get_functiondef('public.cv_resultat(uuid, uuid, integer, integer, boolean, integer, integer, integer, integer)'::regprocedure) like '%vacances.accorder(v)%'
   and pg_get_functiondef('public.cv_reprise(uuid)'::regprocedure) like '%vacances.accorder(v)%'
   and pg_get_functiondef('public.cv_entrer_commun(uuid, text)'::regprocedure) like '%vacances.accorder(e)%'),
  ('13 un commentaire sur chaque fonction nouvelle et sur vacances.eleves',
   not exists (select 1 from pg_catalog.pg_proc p where (p.pronamespace = 'vacances'::regnamespace or (p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%'))
               and coalesce(obj_description(p.oid, 'pg_proc'), '') = '')
   and obj_description('vacances.eleves'::regclass, 'pg_class') like '%commun.liens%'),
  ('14 aucun lien orphelin vers un compte du Calendrier',
   not exists (select 1 from commun.liens l where l.application = 'vacances' and not exists (select 1 from vacances.eleves e where e.id = l.eleve_app_id)))
) as t(controle, vrai)
order by controle;

-- Les nombres (count(*) seulement), à recopier dans le journal
select (select count(*) from vacances.eleves) as comptes_calendrier,
       (select count(*) from vacances.eleves where code is null) as nes_de_la_planque,
       (select count(*) from commun.liens where application = 'vacances') as comptes_relies,
       (select count(*) from commun.hauts_faits_gagnes where application = 'vacances') as hauts_faits_accordes,
       (select count(*) from commun.xp_journal where application = 'vacances') as lignes_de_credits;
