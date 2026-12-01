-- Après base_unique_0014_haut_a_gagner : vérification en lecture seule (métadonnées, catalogue et count(*) ; aucune
-- valeur d'une colonne de données d'élèves n'est lue). Se colle dans l'éditeur SQL, ou se lance par l'outil execute_sql.
-- Tout doit être « ok ».
with r(controle, attendu, trouve) as (
  select 'genre d''un emplacement : objet, compagnon, tenue', 'oui',
         (select case when pg_get_constraintdef(c.oid) like '%tenue%' then 'oui' else 'non' end
            from pg_constraint c where c.conrelid = 'commun.emplacements'::regclass and c.conname = 'emplacements_genre_check')
  union all select 'emplacement « haut » (Le haut, tenue, 10)', 'Le haut/tenue/10',
         (select nom || '/' || genre || '/' || ordre from commun.emplacements where id = 'haut')
  union all select 'emplacements en tout (8 objets, compagnon, haut)', '10', (select count(*) from commun.emplacements)::text
  union all select 'élément haut:tshirt_tete_de_mort (classe, haut_fait, sans prix, actif)', 'classe/haut_fait//true',
         (select famille || '/' || acces || '/' || coalesce(prix::text, '') || '/' || actif from commun.elements where id = 'haut:tshirt_tete_de_mort')
  union all select 'éléments de l''emplacement haut', '1', (select count(*) from commun.elements where emplacement = 'haut')::text
  union all select 'trophées de la classe offerts par « Offrir un trophée » (famille classe, haut_fait, actifs)', '10',
         (select count(*) from commun.elements where famille = 'classe' and acces = 'haut_fait' and actif)::text
  union all select 'verifier_avatar vérifie un haut du catalogue', 'oui',
         case when position('''haut:'' ||' in pg_get_functiondef('commun.verifier_avatar(uuid, jsonb)'::regprocedure)) > 0 then 'oui' else 'non' end
  union all select 'verifier_avatar : fermée à l''API, search_path fixé, pas security definer', '0',
         (select count(*) from pg_proc p where p.oid = 'commun.verifier_avatar(uuid, jsonb)'::regprocedure
            and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute')
                 or has_function_privilege('public', p.oid, 'execute') or p.prosecdef or p.proconfig is distinct from array['search_path=""']))::text
  union all select 'commentaires (emplacements, genre, éléments, fonction, avatar) à jour', '5',
         ((case when obj_description('commun.emplacements'::regclass, 'pg_class') like '%genre tenue%' then 1 else 0 end)
          + (case when col_description('commun.emplacements'::regclass,
                (select attnum from pg_attribute where attrelid = 'commun.emplacements'::regclass and attname = 'genre')) like '%tenue%' then 1 else 0 end)
          + (case when obj_description('commun.elements'::regclass, 'pg_class') like '%hauts à gagner%' then 1 else 0 end)
          + (case when obj_description('commun.verifier_avatar(uuid, jsonb)'::regprocedure, 'pg_proc') like '%0014%' then 1 else 0 end)
          + (case when col_description('commun.comptes'::regclass,
                (select attnum from pg_attribute where attrelid = 'commun.comptes'::regclass and attname = 'avatar')) like '%qui se gagne%' then 1 else 0 end))::text
  union all select 'comptes qui portent ce haut sans l''avoir reçu', '0',
         (select count(*) from commun.comptes c where c.avatar ->> 'haut' = 'tshirt_tete_de_mort'
            and not exists (select 1 from commun.elements_debloques d where d.compte_id = c.id and d.element_id = 'haut:tshirt_tete_de_mort'))::text
  union all select 'tables de commun sans RLS ou ouvertes', '0', (select count(*) from pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r'
       and (not c.relrowsecurity or has_table_privilege('anon', c.oid, 'select,insert,update,delete')))::text
)
select controle, attendu, trouve, case when attendu = trouve then 'ok' else 'ÉCART' end as verdict from r;
