begin;
-- =============================================================================
--  Ancien projet « Lagon Arena » (gkyvaugipddjqjvvpopw) : retrait de l'ancien
--  Lagon Arena. La Guilde reste, intacte.
--  Fichier : supabase/ancien-projet/retrait-lagon-arena.sql du dépôt du site (T276)
--  À coller par l'enseignant dans l'éditeur SQL DE L'ANCIEN PROJET (Lagon Arena),
--  tout le fichier d'un bloc, puis Run. Jamais dans « Babash - applications ».
-- =============================================================================
--  IRRÉVERSIBLE. L'offre gratuite n'a aucune sauvegarde : ce qui est retiré
--  ne revient pas.
--
--  Ce qui est perdu (le jeu tourne dans la base unique depuis le 19/11, et
--  rien de ce qui suit n'y sert plus). Nombres lus le 8/12 par count(*),
--  sans aucune valeur :
--   - les salles de l'ancien jeu (7 salles), leurs joueur·euse·s (70, des
--     pseudos), leurs programmes de tortues (67), leurs scores (110) et
--     leurs secrets de pilotage ;
--   - l'ancien Panthéon (4 entrées : tortues, pseudos et codes Panthéon) :
--     décision de l'enseignant du 19/11, « On repart avec un panthéon de 0 » ;
--     le Panthéon de la base unique est parti de zéro ;
--   - les anciens compteurs de l'accueil : ils ont été recopiés dans la base
--     unique le 19/11 (4 lignes, lagon.compteurs) ; ceux de l'ancien projet
--     ne servent plus.
--  Aucun mot de passe n'est perdu : la table admin_secret est vide (0 ligne),
--  l'ancien projet n'a jamais eu de mot de passe d'administration.
--  Le bilan affiché à la fin donne les nombres de lignes retirées le jour du
--  collage.
--
--  Ce que ce fichier retire, dans le schéma public de l'ancien projet :
--   - les 9 tables de l'ancien Lagon Arena (salles, salles_secret, joueurs,
--     joueurs_secret, tortues, scores, compteurs, pantheon, admin_secret),
--     avec leurs index, leurs contraintes, leurs règles d'accès (RLS), leurs
--     droits et la séquence du Panthéon ;
--   - ses fonctions : toutes celles qui portent l'un des 32 noms de l'ancien
--     jeu (liste plus bas), quelle que soit leur signature.
--  Celles qui existent seulement : une table ou une fonction déjà retirée est
--  passée sans erreur.
--
--  Ce qu'il ne touche pas : la Guilde (tout objet dont le nom commence par
--  guilde_ : sa table, ses fonctions, ses droits, ses règles, ses lignes). Il
--  ne fait que la LIRE : il relève avant et après la liste de ses objets (avec
--  leur définition et leurs droits) et le nombre de lignes de chaque table, et
--  annule tout si quelque chose a changé. Aucune instruction ne la modifie.
--  Rien d'autre non plus : extensions, autres schémas, droits par défaut.
--
--  Il s'arrête sans rien modifier :
--   - si ce n'est pas l'ancien projet (le schéma commun ou lagon existe, ou
--     aucune table de l'ancien Lagon Arena n'est là : déjà retiré) ;
--   - s'il trouve dans public un objet qui n'est ni de l'ancien Lagon Arena
--     ni de la Guilde (il le nomme) : on regarde, on ne devine pas ;
--   - si un objet de la Guilde se sert d'un objet de l'ancien Lagon Arena
--     (fonction, règle d'accès, vue, clé étrangère ou valeur par défaut) ;
--   - si la Guilde a changé pendant le retrait.
--
--  Le bilan « avant → après » est la dernière requête, après commit : elle ne
--  fait que LIRE (aucune écriture ; elle relit les nombres relevés pendant la
--  transaction) ; elle est placée là pour que l'éditeur SQL l'affiche. Elle ne
--  s'affiche que si tout est passé. Sinon, l'éditeur montre le message
--  d'arrêt, et rien n'a été modifié.
--  Avant : retrait-lagon-arena-lecture.sql (lecture seule), dont le résultat
--  confirme les listes de ce fichier.
--  Vérifier ensuite : retrait-lagon-arena-verification.sql (lecture seule).
--  Essayé sur une reproduction locale de l'ancien projet (LISEZMOI.md).
-- =============================================================================

-- Les listes de l'ancien Lagon Arena (dépôt lagon-arena, supabase.sql jusqu'au
-- commit 8c6ed83, et migration lagon_0001_pantheon_automatique).
create temporary table retrait_lagon_tables (nom text primary key) on commit preserve rows;
insert into retrait_lagon_tables values
  ('salles'), ('salles_secret'), ('joueurs'), ('joueurs_secret'), ('tortues'),
  ('scores'), ('compteurs'), ('pantheon'), ('admin_secret');
create temporary table retrait_lagon_fonctions (nom text primary key) on commit preserve rows;
insert into retrait_lagon_fonctions values
  ('changer_jeton'), ('codes_manche'), ('codes_session'), ('compter'), ('creer_salle'), ('definir_config'),
  ('definir_etablissement'), ('deposer_tortue'), ('enregistrer_scores'), ('etat_depots'), ('heure_serveur'),
  ('liberer_pseudo'), ('ma_tortue'), ('ma_tortue_pantheon'), ('menage'), ('mon_entree_pantheon'),
  ('nom_etablissement'), ('nouveau_jeton_pantheon'), ('pantheon_admin'), ('pantheon_classe'), ('pantheon_lycees'),
  ('pantheon_retirer'), ('pantheon_top'), ('pantheon_valider'), ('piloter_salle'), ('proposer_pantheon'),
  ('rejoindre'), ('retirer_joueur'), ('retrouver_session'), ('statistiques'), ('verifier_admin'), ('verifier_prof');

-- L'empreinte de la Guilde, en lecture : chaque objet guilde_ de public, sa
-- définition et ses droits, et le nombre de lignes de chaque table.
create temporary table retrait_guilde (moment text, objet text, empreinte text) on commit preserve rows;
create function pg_temp.empreinte_guilde(p_moment text) returns void language plpgsql as $$
declare r record; n bigint;
begin
  insert into retrait_guilde
  select p_moment, 'relation ' || c.relname,
         md5(c.relkind::text || '|' || c.relrowsecurity::text || '|' || coalesce(c.relacl::text, '') || '|' || pg_get_userbyid(c.relowner) || '|'
             || coalesce((select string_agg(a.attname || ':' || format_type(a.atttypid, a.atttypmod) || ':' || a.attnotnull::text || ':'
                                            || coalesce(pg_get_expr(d.adbin, d.adrelid), ''), ',' order by a.attnum)
                          from pg_attribute a left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum
                          where a.attrelid = c.oid and a.attnum > 0 and not a.attisdropped), '') || '|'
             || coalesce((select string_agg(pg_get_constraintdef(k.oid), ',' order by k.conname) from pg_constraint k where k.conrelid = c.oid), '') || '|'
             || coalesce((select string_agg(pg_get_indexdef(i.indexrelid), ',' order by 1) from pg_index i where i.indrelid = c.oid), '') || '|'
             || coalesce((select string_agg(po.polname || po.polcmd::text || coalesce(pg_get_expr(po.polqual, po.polrelid), '')
                                            || coalesce(pg_get_expr(po.polwithcheck, po.polrelid), '') || po.polroles::text, ',' order by po.polname)
                          from pg_policy po where po.polrelid = c.oid), '') || '|'
             || coalesce((select string_agg(t.tgname || pg_get_triggerdef(t.oid), ',' order by t.tgname) from pg_trigger t
                          where t.tgrelid = c.oid and not t.tgisinternal), '') || '|'
             || coalesce(obj_description(c.oid, 'pg_class'), ''))
  from pg_class c
  where c.relnamespace = 'public'::regnamespace and c.relname like 'guilde\_%' and c.relkind <> 'i';
  insert into retrait_guilde
  select p_moment, 'fonction ' || p.oid::regprocedure::text,
         md5(pg_get_functiondef(p.oid) || '|' || coalesce(p.proacl::text, '') || '|' || pg_get_userbyid(p.proowner) || '|'
             || coalesce(obj_description(p.oid, 'pg_proc'), ''))
  from pg_proc p
  where p.pronamespace = 'public'::regnamespace and p.proname like 'guilde\_%';
  for r in select c.oid::regclass as t, c.relname from pg_class c
           where c.relnamespace = 'public'::regnamespace and c.relname like 'guilde\_%' and c.relkind = 'r' loop
    execute format('select count(*) from %s', r.t) into n;
    insert into retrait_guilde values (p_moment, 'lignes ' || r.relname, n::text);
  end loop;
end $$;

-- Le bilan, rempli au fil du fichier.
create temporary table retrait_bilan (ordre int, quoi text, avant text, apres text) on commit preserve rows;

-- -----------------------------------------------------------------------------
-- 1. Garde-fou : le bon rôle, le bon projet, aucun objet inattendu
-- -----------------------------------------------------------------------------
do $$
declare inattendus text; liens text;
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres (éditeur SQL de Supabase), pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regnamespace('commun') is not null or to_regnamespace('lagon') is not null then
    raise exception 'Ce fichier est pour l''ancien projet « Lagon Arena » (gkyvaugipddjqjvvpopw), pas pour « Babash - applications » : arrêt, rien n''a été modifié.';
  end if;
  if not exists (select 1 from pg_class c join retrait_lagon_tables l on l.nom = c.relname
                 where c.relnamespace = 'public'::regnamespace and c.relkind = 'r') then
    raise exception 'Aucune table de l''ancien Lagon Arena n''est là (déjà retiré ?) : arrêt, rien n''a été modifié.';
  end if;

  -- Tout objet de public qui n'est ni de l'ancien Lagon Arena ni de la Guilde.
  select string_agg(x, ', ' order by x) into inattendus from (
    -- tables, vues, séquences, types composites, tables étrangères
    select case c.relkind when 'r' then 'table ' when 'p' then 'table ' when 'v' then 'vue ' when 'm' then 'vue matérialisée '
                          when 'S' then 'séquence ' when 'f' then 'table étrangère ' else 'type ' end || c.relname as x
    from pg_class c
    where c.relnamespace = 'public'::regnamespace and c.relkind in ('r', 'p', 'v', 'm', 'S', 'f', 'c')
      and c.relname not like 'guilde\_%'
      and c.relname not in (select nom from retrait_lagon_tables)
      and not exists (select 1 from pg_depend d where d.objid = c.oid and d.deptype in ('e', 'x'))
      -- une séquence d'identité ou serial d'une table de l'ancien Lagon Arena
      and not (c.relkind = 'S' and exists (select 1 from pg_depend d join pg_class t on t.oid = d.refobjid
                                          where d.classid = 'pg_class'::regclass and d.objid = c.oid and d.deptype in ('a', 'i')
                                            and d.refclassid = 'pg_class'::regclass and t.relnamespace = 'public'::regnamespace
                                            and t.relname in (select nom from retrait_lagon_tables)))
    union all
    -- fonctions et procédures (hors extensions)
    select 'fonction ' || p.oid::regprocedure::text
    from pg_proc p
    where p.pronamespace = 'public'::regnamespace and p.proname not like 'guilde\_%'
      and p.proname not in (select nom from retrait_lagon_fonctions)
      and not exists (select 1 from pg_depend d where d.objid = p.oid and d.deptype in ('e', 'x'))
    union all
    -- types énumérés, domaines, intervalles (hors extensions et hors types des tables)
    select 'type ' || t.typname
    from pg_type t
    where t.typnamespace = 'public'::regnamespace and t.typtype in ('e', 'd', 'r', 'm') and t.typname not like 'guilde\_%'
      and not exists (select 1 from pg_depend d where d.objid = t.oid and d.deptype in ('e', 'x', 'i'))
  ) s;
  if inattendus is not null then
    raise exception 'Objets inattendus dans public (ni de l''ancien Lagon Arena, ni de la Guilde) : %. Arrêt, rien n''a été modifié : les montrer à l''Architecte.', inattendus;
  end if;

  -- La Guilde ne doit se servir d'aucun objet de l'ancien Lagon Arena.
  select string_agg(x, ', ' order by x) into liens from (
    select 'fonction ' || p.proname || ' → ' || l.nom as x
    from pg_proc p, retrait_lagon_fonctions l
    where p.pronamespace = 'public'::regnamespace and p.proname like 'guilde\_%'
      and p.prosrc ~* ('\m' || l.nom || '\s*\(')
    union all
    select 'fonction ' || p.proname || ' → ' || l.nom
    from pg_proc p, retrait_lagon_tables l
    where p.pronamespace = 'public'::regnamespace and p.proname like 'guilde\_%'
      and p.prosrc ~* ('(\mpublic\.' || l.nom || '\M|\m(from|join|into|update|table)\s+' || l.nom || '\M)')
    union all
    select 'règle ' || po.polname || ' → ' || l.nom
    from pg_policy po join pg_class c on c.oid = po.polrelid, retrait_lagon_fonctions l
    where c.relnamespace = 'public'::regnamespace and c.relname like 'guilde\_%'
      and (coalesce(pg_get_expr(po.polqual, po.polrelid), '') || ' ' || coalesce(pg_get_expr(po.polwithcheck, po.polrelid), ''))
          ~* ('\m' || l.nom || '\s*\(')
    union all
    select 'dépendance ' || coalesce(g.relname, gp.proname, gr.relname, gk.relname, ga.relname) || ' → ' || coalesce(lc.relname, lp.proname)
    from pg_depend d
    left join pg_class g on d.classid = 'pg_class'::regclass and g.oid = d.objid
    left join pg_proc gp on d.classid = 'pg_proc'::regclass and gp.oid = d.objid
    left join pg_rewrite rw on d.classid = 'pg_rewrite'::regclass and rw.oid = d.objid
    left join pg_class gr on gr.oid = rw.ev_class
    left join pg_constraint k on d.classid = 'pg_constraint'::regclass and k.oid = d.objid
    left join pg_class gk on gk.oid = k.conrelid
    left join pg_attrdef ad on d.classid = 'pg_attrdef'::regclass and ad.oid = d.objid
    left join pg_class ga on ga.oid = ad.adrelid
    left join pg_class lc on d.refclassid = 'pg_class'::regclass and lc.oid = d.refobjid
    left join pg_proc lp on d.refclassid = 'pg_proc'::regclass and lp.oid = d.refobjid
    where coalesce(g.relname, gp.proname, gr.relname, gk.relname, ga.relname) like 'guilde\_%'
      and ((lc.relnamespace = 'public'::regnamespace and lc.relname in (select nom from retrait_lagon_tables))
           or (lp.pronamespace = 'public'::regnamespace and lp.proname in (select nom from retrait_lagon_fonctions)))
  ) s;
  if liens is not null then
    raise exception 'La Guilde se sert d''objets de l''ancien Lagon Arena : %. Arrêt, rien n''a été modifié.', liens;
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 2. Avant : la Guilde et ce qui va être retiré (des nombres, jamais de valeurs)
-- -----------------------------------------------------------------------------
do $$ begin perform pg_temp.empreinte_guilde('avant'); end $$;

do $$
declare r record; n bigint;
begin
  insert into retrait_bilan
  select 10, 'Ancien Lagon Arena : tables', count(*)::text, null
  from pg_class c join retrait_lagon_tables l on l.nom = c.relname where c.relnamespace = 'public'::regnamespace and c.relkind = 'r';
  insert into retrait_bilan
  select 11, 'Ancien Lagon Arena : fonctions', count(*)::text, null
  from pg_proc p join retrait_lagon_fonctions l on l.nom = p.proname where p.pronamespace = 'public'::regnamespace;
  for r in select c.oid::regclass as t, c.relname from pg_class c join retrait_lagon_tables l on l.nom = c.relname
           where c.relnamespace = 'public'::regnamespace and c.relkind = 'r' order by c.relname loop
    execute format('select count(*) from %s', r.t) into n;
    insert into retrait_bilan values (20, 'Ancien Lagon Arena : lignes de ' || r.relname, n::text, null);
  end loop;
  insert into retrait_bilan
  select 30, 'Guilde : objets (tables, séquences, fonctions)', count(*)::text, null from retrait_guilde where moment = 'avant' and objet not like 'lignes %';
  insert into retrait_bilan
  select 31, 'Guilde : ' || objet, empreinte, null from retrait_guilde where moment = 'avant' and objet like 'lignes %';
end $$;

-- -----------------------------------------------------------------------------
-- 3. Le retrait : les fonctions, puis les tables (sans cascade : une
--    dépendance oubliée arrête tout au lieu d'emporter autre chose)
-- -----------------------------------------------------------------------------
do $$
declare f regprocedure; tables text;
begin
  for f in select p.oid::regprocedure from pg_proc p join retrait_lagon_fonctions l on l.nom = p.proname
           where p.pronamespace = 'public'::regnamespace order by 1::text loop
    execute format('drop function %s', f);
  end loop;
  select string_agg(c.oid::regclass::text, ', ' order by c.relname) into tables
  from pg_class c join retrait_lagon_tables l on l.nom = c.relname where c.relnamespace = 'public'::regnamespace and c.relkind = 'r';
  -- Les tables en une seule instruction : leurs clés étrangères mutuelles partent avec elles.
  execute format('drop table %s', tables);
end $$;

-- -----------------------------------------------------------------------------
-- 4. Après : contrôle. Au moindre écart, tout est annulé.
-- -----------------------------------------------------------------------------
do $$ begin perform pg_temp.empreinte_guilde('apres'); end $$;

do $$
declare reste text; ecart text;
begin
  select string_agg(distinct objet, ', ' order by objet) into ecart from (
    (select objet, empreinte from retrait_guilde where moment = 'avant' except select objet, empreinte from retrait_guilde where moment = 'apres')
    union
    (select objet, empreinte from retrait_guilde where moment = 'apres' except select objet, empreinte from retrait_guilde where moment = 'avant')
  ) s;
  if ecart is not null then
    raise exception 'La Guilde a changé (%) : tout est annulé, rien n''a été modifié.', ecart;
  end if;
  select string_agg(x, ', ') into reste from (
    select c.relname as x from pg_class c join retrait_lagon_tables l on l.nom = c.relname where c.relnamespace = 'public'::regnamespace
    union all select p.oid::regprocedure::text from pg_proc p join retrait_lagon_fonctions l on l.nom = p.proname where p.pronamespace = 'public'::regnamespace
    union all select c.relname from pg_class c where c.relnamespace = 'public'::regnamespace and c.relname not like 'guilde\_%'
      and c.relkind in ('r', 'p', 'v', 'm', 'S', 'f') and not exists (select 1 from pg_depend d where d.objid = c.oid and d.deptype in ('e', 'x'))
  ) s;
  if reste is not null then
    raise exception 'Il reste des objets hors de la Guilde dans public (%) : tout est annulé, rien n''a été modifié.', reste;
  end if;
  update retrait_bilan set apres = '0' where ordre in (10, 11);
  update retrait_bilan set apres = 'retirée' where ordre = 20;
  update retrait_bilan b set apres = (select count(*)::text from retrait_guilde where moment = 'apres' and objet not like 'lignes %') where ordre = 30;
  update retrait_bilan b set apres = (select g.empreinte from retrait_guilde g where g.moment = 'apres' and 'Guilde : ' || g.objet = b.quoi) where ordre = 31;
  insert into retrait_bilan values (40, 'Guilde : définitions et droits identiques', 'oui', 'oui');
end $$;

commit;

-- Le bilan (s'affiche seulement si tout est passé).
select quoi as "Ce qui est compté", avant as "Avant", apres as "Après" from retrait_bilan order by ordre, quoi;
