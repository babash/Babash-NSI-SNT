-- =============================================================================
--  Calendrier des vacances : vérification de vacances_0004_duree_35_jours (T298)
--  LECTURE SEULE : aucune écriture. Une ligne par contrôle, « ok » ou « ÉCART ».
--  Attendu après le collage : 6 lignes, toutes « ok ».
-- =============================================================================
select controle, case when vrai then 'ok' else 'ÉCART' end as etat from (values
  ('1. un calendrier dure 35 jours au plus (contrainte)',
   (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
     where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check')
   = 'CHECK (((fin >= debut) AND ((fin - debut) <= 34)))'),
  ('2. cases numérotées de 1 à 700 (contrainte)',
   (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
     where c.conrelid = 'vacances.cases'::regclass and c.conname = 'cases_numero_check')
   = 'CHECK (((numero >= 1) AND (numero <= 700)))'),
  ('3. créer un calendrier : contrôle à 35 jours',
   (select p.prosrc like '%p_fin - p_debut > 34 then%' and p.prosrc like '%dure 35 jours au plus%'
     from pg_catalog.pg_proc p where p.oid = 'public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure)),
  ('4. modifier un calendrier : contrôle à 35 jours',
   (select p.prosrc like '%p_fin - p_debut > 34 then%' and p.prosrc like '%dure 35 jours au plus%'
     from pg_catalog.pg_proc p where p.oid = 'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure)),
  ('5. les deux fonctions : security definer, anon seul',
   (select bool_and(p.prosecdef and has_function_privilege('anon', p.oid, 'execute') and not has_function_privilege('authenticated', p.oid, 'execute'))
     from pg_catalog.pg_proc p where p.oid in ('public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure,
                                               'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure))),
  ('6. commentaires à 35 jours',
   obj_description('vacances.calendriers'::regclass, 'pg_class') like '%35 jours au plus%'
   and col_description('vacances.calendriers'::regclass, (select a.attnum from pg_catalog.pg_attribute a where a.attrelid = 'vacances.calendriers'::regclass and a.attname = 'fin')) like '%35 jours au plus%')
) as t(controle, vrai) order by controle;
