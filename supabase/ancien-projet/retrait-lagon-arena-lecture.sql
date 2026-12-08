-- Ancien projet « Lagon Arena » (gkyvaugipddjqjvvpopw) : inventaire du schéma public, AVANT retrait-lagon-arena.sql.
-- LECTURE SEULE : des noms d'objets et leurs sortes (métadonnées), aucune valeur d'aucune table, aucun nombre de lignes.
-- Se colle dans l'éditeur SQL de l'ancien projet, puis Run ; le résultat (un tableau) est à renvoyer tel quel.
-- Ce qu'on en attend : les 9 tables de l'ancien Lagon Arena, la séquence du Panthéon, des fonctions qui portent les
-- 32 noms de l'ancien jeu, et, pour tout le reste, seulement des objets dont le nom commence par guilde_ ; tout autre
-- nom, ou une fonction de la Guilde qui ne commence pas par guilde_, fait revoir les listes de retrait-lagon-arena.sql.
select 'relation' as genre, c.relname as nom,
       case c.relkind when 'r' then 'table' when 'p' then 'table' when 'v' then 'vue' when 'm' then 'vue matérialisée'
                      when 'S' then 'séquence' when 'f' then 'table étrangère' when 'c' then 'type composite' end as sorte
  from pg_class c
 where c.relnamespace = 'public'::regnamespace and c.relkind in ('r', 'p', 'v', 'm', 'S', 'f', 'c')
   and not exists (select 1 from pg_depend d where d.objid = c.oid and d.deptype = 'e')
union all
select 'fonction', p.oid::regprocedure::text,
       case p.prokind when 'f' then 'fonction' when 'p' then 'procédure' when 'a' then 'agrégat' else 'fenêtre' end
         || case when p.prosecdef then ', security definer' else '' end
         || case when has_function_privilege('anon', p.oid, 'execute') then ', appelable par anon' else '' end
  from pg_proc p
 where p.pronamespace = 'public'::regnamespace
   and not exists (select 1 from pg_depend d where d.objid = p.oid and d.deptype = 'e')
union all
select 'type', t.typname, case t.typtype when 'e' then 'énuméré' when 'd' then 'domaine' when 'r' then 'intervalle' else 'multi-intervalle' end
  from pg_type t
 where t.typnamespace = 'public'::regnamespace and t.typtype in ('e', 'd', 'r', 'm')
   and not exists (select 1 from pg_depend d where d.objid = t.oid and d.deptype in ('e', 'i'))
union all
select 'règle d''accès', po.polname || ' sur ' || c.relname, po.polcmd::text
  from pg_policy po join pg_class c on c.oid = po.polrelid
 where c.relnamespace = 'public'::regnamespace
union all
select 'déclencheur', t.tgname || ' sur ' || c.relname, ''
  from pg_trigger t join pg_class c on c.oid = t.tgrelid
 where c.relnamespace = 'public'::regnamespace and not t.tgisinternal
union all
select 'schéma', n.nspname, ''
  from pg_namespace n
 where n.nspname in ('commun', 'lagon', 'grand_oral', 'vacances', 'court_circuit')
order by 1, 2;
