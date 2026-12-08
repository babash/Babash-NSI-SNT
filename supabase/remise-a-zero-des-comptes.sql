begin;
-- =============================================================================
--  Base unique « Babash - applications » (cukahpyqkljiddmimpyi) :
--  remise à zéro générale des comptes, sauf Hello GO
--  Fichier : supabase/remise-a-zero-des-comptes.sql du dépôt du site (T276)
--  À coller par l'enseignant dans l'éditeur SQL du projet, tout le fichier
--  d'un bloc, puis Run. Pas une migration : il ne change aucune structure.
--  Quand : APRÈS la publication de l'avatar dans les applications prioritaires
--  (décision de l'enseignant du 8/12), à un moment sans élève connecté·e.
-- =============================================================================
--  IRRÉVERSIBLE. L'offre gratuite n'a aucune sauvegarde : ce qui est effacé
--  ne revient pas. Écrit pour la base du 8/12/2026 ; si une migration qui
--  ajoute, déplace ou retire une table d'application passe d'ici le collage,
--  il s'arrête sans rien faire (voir plus bas), et il faut le revoir. Une
--  migration qui ne touche pas aux tables (ajout au catalogue, colonne,
--  fonction) ne l'arrête pas.
--
--  Ce qui est effacé : tous les comptes d'élèves et d'enseignant·e·s, et tout
--  ce qui en dépend, dans toutes les applications sauf Hello GO. Lu le 8/12
--  par count(*), sans aucune valeur, il y avait :
--   - compte commun : 0 compte d'élève, 0 espace d'enseignant·e, 0 classe ;
--   - Expédition Gombessa : 1 espace d'enseignant·e, 1 classe, 25 élèves et
--     2 840 événements de leur journal (leur progression) ;
--   - Court-circuit : 4 élèves et 3 programmes gardés (« Mes codes ») ;
--   - Lagon Arena : le Panthéon (0 tortue) et les 4 compteurs de l'accueil
--     (parties, joueur·euse·s, salles, date du dernier ménage) : l'accueil
--     n'affiche plus de nombres jusqu'à la prochaine partie, et le Panthéon
--     repart vide (décision de l'enseignant du 8/12 : « Tout effacer ») ;
--   - Alien Python, salles de Lagon Arena, Calendrier des vacances : 0 ligne.
--  Les nombres du jour du collage s'affichent dans le bilan (colonne Avant).
--  Les enseignant·e·s (vous compris) recréent leur espace et leurs classes ;
--  les élèves recréent leur code. Les anciens codes et liens de classe ne
--  marchent plus.
--
--  Ce qui est gardé : les référentiels et ce qui n'est pas un compte (liste
--  complète plus bas, avec la raison de chaque table) : le catalogue de
--  l'avatar, les hauts faits, les mots des codes, les barèmes, les
--  applications, le sel secret, la table du mot de passe d'administration du
--  Panthéon de Lagon Arena (lagon.pantheon_admin, un réglage : elle est vide
--  le 8/12, aucun mot de passe n'est choisi ; on en choisit un, le jour venu,
--  par select lagon.definir_mot_de_passe_admin('…');), les réponses du
--  questionnaire de SNT 1er jour (exception décidée par l'enseignant le 8/12).
--  Hello GO (schéma grand_oral, fonctions go_) : rien n'est touché ; le
--  fichier le vérifie (lignes et définitions identiques avant et après).
--
--  Il s'arrête sans rien modifier :
--   - si ce n'est pas la base unique, ou pas en postgres ;
--   - s'il trouve une table d'application qui n'est pas dans ses listes (une
--     migration est passée : Gombessa ou Alien dans leur schéma, 0011, 0012,
--     vacances_0003…) ou si une table de ses listes manque : on revoit le
--     fichier, on ne devine pas ;
--   - si une table gardée dépend d'une table vidée (l'effacement l'emporterait),
--     ou si un déclencheur est posé sur une de ces tables ;
--   - au contrôle final : une table vidée n'est pas vide, une table gardée n'a
--     plus le même nombre de lignes, ou Hello GO a changé. Alors tout est
--     annulé.
--  Les tables touchées sont verrouillées en écriture le temps du fichier
--  (quelques secondes) : une page qui écrit à ce moment attend, puis reçoit
--  la base remise à zéro.
--  Les compteurs d'identifiants (séquences) ne repartent pas de 1 : ce n'est
--  pas utile, et ce n'est pas une donnée.
--
--  Le bilan « avant → après » est la dernière requête, après commit : elle ne
--  fait que LIRE (aucune écriture ; elle relit les nombres relevés pendant la
--  transaction) ; elle est placée là pour que l'éditeur SQL l'affiche. Elle ne
--  s'affiche que si tout est passé. Sinon, l'éditeur montre le message
--  d'arrêt, et rien n'a été modifié.
--  Vérifier ensuite : remise-a-zero-des-comptes-verification.sql (lecture).
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 0. Le plan : chaque table des applications, « vidée » ou « gardée », et pourquoi.
--    L'ordre des tables vidées suit les clés étrangères (les enfants d'abord).
-- -----------------------------------------------------------------------------
create temporary table raz_plan (
  ordre int, schema_nom text, table_nom text, sort text check (sort in ('vidée', 'gardée')), raison text,
  avant bigint, apres bigint, primary key (schema_nom, table_nom)
) on commit preserve rows;
insert into raz_plan (ordre, schema_nom, table_nom, sort, raison) values
  -- Le compte commun : les comptes, et ce qui leur appartient
  (101, 'commun', 'sessions',           'vidée',  'jetons de session des comptes'),
  (102, 'commun', 'codes',              'vidée',  'codes des élèves'),
  (103, 'commun', 'liens',              'vidée',  'liens entre un compte commun et un compte d''application'),
  (104, 'commun', 'inscriptions',       'vidée',  'élèves inscrit·e·s dans les classes'),
  (105, 'commun', 'elements_debloques', 'vidée',  'objets achetés, gagnés ou offerts (motifs des trophées compris)'),
  (106, 'commun', 'hauts_faits_gagnes', 'vidée',  'hauts faits gagnés'),
  (107, 'commun', 'xp_journal',         'vidée',  'journal de l''XP et des crédits'),
  (108, 'commun', 'classes_liens',      'vidée',  'classes d''applications reliées aux classes communes'),
  (109, 'commun', 'enseignants_liens',  'vidée',  'espaces d''applications reliés aux espaces communs'),
  (110, 'commun', 'classes',            'vidée',  'classes des enseignant·e·s'),
  (111, 'commun', 'comptes',            'vidée',  'comptes des élèves (pseudo, avatar, XP, crédits)'),
  (112, 'commun', 'enseignants',        'vidée',  'espaces des enseignant·e·s'),
  -- Expédition Gombessa (tables gb_ encore dans public)
  (201, 'public', 'gb_evenements',      'vidée',  'journal de progression des élèves'),
  (202, 'public', 'gb_eleves',          'vidée',  'comptes des élèves'),
  (203, 'public', 'gb_classes',         'vidée',  'classes des enseignant·e·s'),
  (204, 'public', 'gb_profs',           'vidée',  'espaces des enseignant·e·s'),
  -- Alien Python (tables alien_ encore dans public)
  (301, 'public', 'alien_progress',     'vidée',  'progression des élèves'),
  (302, 'public', 'alien_students',     'vidée',  'comptes des élèves'),
  (303, 'public', 'alien_classes',      'vidée',  'classes des enseignant·e·s'),
  -- Lagon Arena
  (401, 'lagon', 'scores',              'vidée',  'résultats des manches (pseudos)'),
  (402, 'lagon', 'programmes',          'vidée',  'programmes des tortues des élèves'),
  (403, 'lagon', 'joueurs_jetons',      'vidée',  'jetons et codes de session des joueurs'),
  (404, 'lagon', 'salles_secrets',      'vidée',  'secrets de pilotage des salles des enseignant·e·s'),
  (405, 'lagon', 'joueurs',             'vidée',  'joueurs des salles'),
  (406, 'lagon', 'salles',              'vidée',  'salles des enseignant·e·s'),
  (407, 'lagon', 'pantheon',            'vidée',  'le Panthéon : pseudos et tortues (décision du 8/12 : « Tout effacer »)'),
  (408, 'lagon', 'compteurs',           'vidée',  'les nombres de l''accueil (décision du 8/12) ; les fonctions recréent chaque ligne au premier usage'),
  -- Court-circuit
  (501, 'court_circuit', 'programmes',  'vidée',  'programmes gardés par les élèves (« Mes codes »)'),
  (502, 'court_circuit', 'eleves',      'vidée',  'comptes des élèves'),
  -- Calendrier des vacances
  (601, 'vacances', 'resultats',        'vidée',  'résultats des élèves'),
  (602, 'vacances', 'sessions',         'vidée',  'jetons de session des élèves'),
  (603, 'vacances', 'inscriptions',     'vidée',  'élèves inscrit·e·s dans les calendriers'),
  (604, 'vacances', 'cases',            'vidée',  'cases des calendriers des enseignant·e·s'),
  (605, 'vacances', 'calendriers',      'vidée',  'calendriers des enseignant·e·s'),
  (606, 'vacances', 'eleves',           'vidée',  'comptes des élèves'),
  (607, 'vacances', 'enseignants',      'vidée',  'espaces des enseignant·e·s'),
  -- Gardées : référentiels, réglages, et ce qui n'est pas un compte
  (901, 'commun', 'applications',       'gardée', 'référentiel : les applications et leurs connecteurs'),
  (902, 'commun', 'mots',               'gardée', 'référentiel : les 64 mots des codes'),
  (903, 'commun', 'emplacements',       'gardée', 'référentiel : les emplacements de l''avatar'),
  (904, 'commun', 'elements',           'gardée', 'référentiel : le catalogue de l''avatar'),
  (905, 'commun', 'hauts_faits',        'gardée', 'référentiel : les hauts faits'),
  (906, 'commun', 'recompenses',        'gardée', 'référentiel : haut fait → objet'),
  (907, 'commun', 'baremes',            'gardée', 'référentiel : le barème de l''XP'),
  (908, 'commun', 'activites',          'gardée', 'référentiel : les activités reconnues'),
  (909, 'commun', 'secret',             'gardée', 'le sel secret (le changer rendrait faux les compteurs d''essais)'),
  (910, 'commun', 'essais',             'gardée', 'compteur des échecs de code par réseau, sans compte ; effacé seul après 24 h'),
  (911, 'commun', 'menage',             'gardée', 'date du dernier ménage'),
  (912, 'court_circuit', 'mots',        'gardée', 'référentiel : les mots des codes'),
  (913, 'court_circuit', 'menage',      'gardée', 'date du dernier ménage'),
  (916, 'lagon', 'pantheon_admin',      'gardée', 'le mot de passe de l''administration du Panthéon (réglage, pas un compte ; décision du 8/12)'),
  (917, 'vacances', 'mots',             'gardée', 'référentiel : les mots des codes'),
  (918, 'vacances', 'menage',           'gardée', 'date du dernier ménage'),
  (919, 'public', 'snt_responses',      'gardée', 'réponses au questionnaire de SNT 1er jour (exception décidée le 8/12)');

-- Les schémas qui ne sont pas des applications (plateforme Supabase), et Hello GO, protégé.
create temporary table raz_hors (schema_nom text primary key) on commit preserve rows;
insert into raz_hors values
  ('auth'), ('storage'), ('realtime'), ('_realtime'), ('extensions'), ('graphql'), ('graphql_public'), ('vault'),
  ('supabase_migrations'), ('supabase_functions'), ('net'), ('pgbouncer'), ('cron'), ('pgsodium'), ('pgsodium_masks'),
  ('_analytics'), ('information_schema'), ('pg_catalog'), ('pg_toast'), ('grand_oral');

-- L'empreinte de Hello GO, en lecture : ses tables, colonnes, contraintes,
-- index, règles, droits et commentaires ; ses fonctions go_ ; ses lignes.
create temporary table raz_hello_go (moment text, objet text, empreinte text) on commit preserve rows;
create function pg_temp.empreinte_hello_go(p_moment text) returns void language plpgsql as $$
declare r record; n bigint;
begin
  insert into raz_hello_go
  select p_moment, 'relation ' || c.relname,
         md5(c.relkind::text || '|' || c.relrowsecurity::text || '|' || coalesce(c.relacl::text, '') || '|'
             || coalesce((select string_agg(a.attname || ':' || format_type(a.atttypid, a.atttypmod) || ':' || a.attnotnull::text || ':'
                                            || coalesce(pg_get_expr(d.adbin, d.adrelid), ''), ',' order by a.attnum)
                          from pg_attribute a left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum
                          where a.attrelid = c.oid and a.attnum > 0 and not a.attisdropped), '') || '|'
             || coalesce((select string_agg(pg_get_constraintdef(k.oid), ',' order by k.conname) from pg_constraint k where k.conrelid = c.oid), '') || '|'
             || coalesce((select string_agg(pg_get_indexdef(i.indexrelid), ',' order by 1) from pg_index i where i.indrelid = c.oid), '') || '|'
             || coalesce((select string_agg(po.polname || po.polcmd::text || coalesce(pg_get_expr(po.polqual, po.polrelid), ''), ',' order by po.polname)
                          from pg_policy po where po.polrelid = c.oid), '') || '|'
             || coalesce(obj_description(c.oid, 'pg_class'), ''))
  from pg_class c
  where c.relnamespace = 'grand_oral'::regnamespace and c.relkind <> 'i';
  insert into raz_hello_go
  select p_moment, 'fonction ' || p.oid::regprocedure::text,
         md5(pg_get_functiondef(p.oid) || '|' || coalesce(p.proacl::text, '') || '|' || coalesce(obj_description(p.oid, 'pg_proc'), ''))
  from pg_proc p
  where p.pronamespace = 'grand_oral'::regnamespace or (p.pronamespace = 'public'::regnamespace and p.proname like 'go\_%');
  for r in select c.oid::regclass as t, c.relname from pg_class c where c.relnamespace = 'grand_oral'::regnamespace and c.relkind = 'r' loop
    execute format('select count(*) from %s', r.t) into n;
    insert into raz_hello_go values (p_moment, 'lignes ' || r.relname, n::text);
  end loop;
end $$;

-- -----------------------------------------------------------------------------
-- 1. Garde-fou : le bon rôle, la bonne base, le plan à jour
-- -----------------------------------------------------------------------------
do $$
declare manque text; inconnu text; risque text; declencheurs text;
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres (éditeur SQL de Supabase), pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regnamespace('commun') is null or to_regclass('commun.comptes') is null or to_regnamespace('grand_oral') is null then
    raise exception 'Ce fichier est pour la base unique « Babash - applications » (cukahpyqkljiddmimpyi) : arrêt, rien n''a été modifié.';
  end if;
  -- Chaque table du plan existe.
  select string_agg(p.schema_nom || '.' || p.table_nom, ', ' order by p.ordre) into manque
  from raz_plan p where to_regclass(format('%I.%I', p.schema_nom, p.table_nom)) is null;
  if manque is not null then
    raise exception 'Tables du plan introuvables (%) : la base a changé depuis le 8/12, le fichier est à revoir. Arrêt, rien n''a été modifié.', manque;
  end if;
  -- Chaque table d'application est dans le plan (hors plateforme et hors Hello GO).
  select string_agg(n.nspname || '.' || c.relname, ', ' order by 1) into inconnu
  from pg_class c join pg_namespace n on n.oid = c.relnamespace
  where c.relkind in ('r', 'p') and n.nspname not like 'pg\_%'
    and n.nspname not in (select schema_nom from raz_hors)
    and not exists (select 1 from pg_depend d where d.objid = c.oid and d.deptype = 'e')
    and not exists (select 1 from raz_plan p where p.schema_nom = n.nspname and p.table_nom = c.relname);
  if inconnu is not null then
    raise exception 'Tables d''applications absentes du plan (%) : une migration est passée depuis le 8/12, le fichier est à revoir. Arrêt, rien n''a été modifié.', inconnu;
  end if;
  -- Aucune table gardée (ni de Hello GO) ne dépend d'une table vidée : l'effacement l'emporterait.
  select string_agg(k.conrelid::regclass::text || ' → ' || k.confrelid::regclass::text, ', ') into risque
  from pg_constraint k
  join raz_plan v on to_regclass(format('%I.%I', v.schema_nom, v.table_nom)) = k.confrelid and v.sort = 'vidée'
  where k.contype = 'f'
    and not exists (select 1 from raz_plan e where to_regclass(format('%I.%I', e.schema_nom, e.table_nom)) = k.conrelid and e.sort = 'vidée');
  if risque is not null then
    raise exception 'Une table gardée dépend d''une table vidée (%) : arrêt, rien n''a été modifié.', risque;
  end if;
  -- Aucun déclencheur sur les tables du plan : un effacement n'écrit nulle part ailleurs.
  select string_agg(t.tgname || ' (' || t.tgrelid::regclass::text || ')', ', ') into declencheurs
  from pg_trigger t join raz_plan p on to_regclass(format('%I.%I', p.schema_nom, p.table_nom)) = t.tgrelid
  where not t.tgisinternal;
  if declencheurs is not null then
    raise exception 'Déclencheurs sur des tables du plan (%) : le fichier est à revoir. Arrêt, rien n''a été modifié.', declencheurs;
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 2. Verrou en écriture, puis les nombres d'avant (count(*), jamais de valeur)
-- -----------------------------------------------------------------------------
do $$
declare r record; n bigint;
begin
  for r in select schema_nom, table_nom from raz_plan order by ordre loop
    execute format('lock table %I.%I in share row exclusive mode', r.schema_nom, r.table_nom);
  end loop;
  for r in select schema_nom, table_nom from raz_plan loop
    execute format('select count(*) from %I.%I', r.schema_nom, r.table_nom) into n;
    update raz_plan set avant = n where schema_nom = r.schema_nom and table_nom = r.table_nom;
  end loop;
  perform pg_temp.empreinte_hello_go('avant');
end $$;

-- -----------------------------------------------------------------------------
-- 3. L'effacement : les tables vidées, enfants d'abord (delete, sans cascade
--    implicite à deviner : chaque table est nommée)
-- -----------------------------------------------------------------------------
do $$
declare r record;
begin
  for r in select schema_nom, table_nom from raz_plan where sort = 'vidée' order by ordre loop
    execute format('delete from %I.%I', r.schema_nom, r.table_nom);
  end loop;
end $$;

-- -----------------------------------------------------------------------------
-- 4. Contrôle final : au moindre écart, tout est annulé
-- -----------------------------------------------------------------------------
do $$
declare r record; n bigint; ecart text;
begin
  for r in select schema_nom, table_nom from raz_plan loop
    execute format('select count(*) from %I.%I', r.schema_nom, r.table_nom) into n;
    update raz_plan set apres = n where schema_nom = r.schema_nom and table_nom = r.table_nom;
  end loop;
  select string_agg(schema_nom || '.' || table_nom, ', ') into ecart from raz_plan where sort = 'vidée' and apres <> 0;
  if ecart is not null then
    raise exception 'Tables pas vides après l''effacement (%) : tout est annulé, rien n''a été modifié.', ecart;
  end if;
  select string_agg(schema_nom || '.' || table_nom, ', ') into ecart from raz_plan where sort = 'gardée' and apres <> avant;
  if ecart is not null then
    raise exception 'Tables gardées dont le nombre de lignes a changé (%) : tout est annulé, rien n''a été modifié.', ecart;
  end if;
  perform pg_temp.empreinte_hello_go('apres');
  select string_agg(distinct objet, ', ' order by objet) into ecart from (
    (select objet, empreinte from raz_hello_go where moment = 'avant' except select objet, empreinte from raz_hello_go where moment = 'apres')
    union
    (select objet, empreinte from raz_hello_go where moment = 'apres' except select objet, empreinte from raz_hello_go where moment = 'avant')
  ) s;
  if ecart is not null then
    raise exception 'Hello GO a changé pendant la remise à zéro (% ; un·e élève l''utilisait ?) : tout est annulé, rien n''a été modifié. Relancer plus tard.', ecart;
  end if;
end $$;

commit;

-- Le bilan (s'affiche seulement si tout est passé). Hello GO : une ligne par table, inchangée.
select application as "Application", tab as "Table", sort as "Sort", avant as "Avant", apres as "Après", raison as "Pourquoi"
from (
  select ordre, case schema_nom when 'commun' then 'Compte commun' when 'court_circuit' then 'Court-circuit'
                when 'lagon' then 'Lagon Arena' when 'vacances' then 'Calendrier des vacances'
                else case when table_nom like 'gb\_%' then 'Expédition Gombessa' when table_nom like 'alien\_%' then 'Alien Python'
                          else 'SNT 1er jour' end end as application,
         schema_nom || '.' || table_nom as tab, sort, avant, apres, raison
  from raz_plan
  union all
  select 1000, 'Hello GO', 'grand_oral.' || substr(a.objet, 8), 'intouchée', a.empreinte::bigint, b.empreinte::bigint, 'autre session : on n''y touche pas'
  from raz_hello_go a join raz_hello_go b on b.objet = a.objet and b.moment = 'apres'
  where a.moment = 'avant' and a.objet like 'lignes %'
) s
order by ordre, tab;
