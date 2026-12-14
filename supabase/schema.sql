begin;
-- =============================================================================
--  Base unique : le socle commun, script complet
-- =============================================================================
--  À quoi il sert : installer le socle commun dans un projet Supabase neuf
--  (la copie d'un·e collègue), avant le script complet d'une application.
--  Il réunit, dans une seule transaction :
--   A. les droits par défaut fermés (migration 0001) ;
--   B. le schéma commun : compteur d'essais, sel secret, fonctions internes
--      et registre des tables (migration 0003) ;
--   C. le registre mis à jour : Court-circuit en plus (migration 0005) ;
--   D. le registre mis à jour : le Calendrier des vacances (migration 0009) ;
--   E. le compte commun des élèves : codes, avatar, hauts faits, XP et
--      crédits (migration 0007, version 2.3) ;
--   F. l'espace commun des enseignant·e·s et les classes communes
--      (migration 0008) ;
--   G. le catalogue : objets d'avatar, hauts faits, récompenses, activités
--      reconnues, « Offrir un trophée », classes archivées (migration 0010) ;
--   H. le haut à gagner : le tee-shirt noir à tête de mort (migration 0014) ;
--   I. « quizz » avec deux z dans les textes affichés du catalogue
--      (migration 0015).
--  La migration 0002 n'y est pas : elle corrige les droits d'objets qui
--  existaient déjà dans le projet de l'enseignant.
--
--  Mode d'emploi : dans le tableau de bord de Supabase, SQL Editor, coller
--  tout le fichier, puis Run. Relancé sur un projet déjà installé, il
--  s'arrête au garde-fou du compte commun (E) sans rien modifier : tout est
--  dans une seule transaction, et le sel n'est jamais tiré deux fois.
--
--  NE PAS MODIFIER À LA MAIN : ce fichier est fabriqué à partir de 0001,
--  0003, 0005, 0009, 0007, 0008, 0010, 0014 et 0015 par scripts/supabase_schema.py (même texte, sans le
--  contrôle du projet de l'enseignant). Il change dans le même commit qu'eux
--  (règle M2).
--  Détails : LISEZMOI.md.
-- =============================================================================

-- Garde-fou : le bon rôle, pgcrypto, et aucun objet « commun » venu d'ailleurs. Sinon, arrêt avant toute modification.
do $$
declare o text;
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres (éditeur SQL de Supabase ou apply_migration), pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regprocedure('extensions.gen_random_bytes(integer)') is null then
    raise exception 'L''extension pgcrypto manque dans le schéma extensions : arrêt, rien n''a été modifié.';
  end if;
  if to_regnamespace('commun') is not null
     and (pg_catalog.pg_get_userbyid((select nspowner from pg_catalog.pg_namespace where nspname = 'commun')) <> 'postgres'
          or coalesce(obj_description(to_regnamespace('commun'), 'pg_namespace'), '') not like 'Commun%') then
    raise exception 'Un schéma commun existe déjà et ne vient pas de cette migration : arrêt, rien n''a été modifié.';
  end if;
  foreach o in array array['commun.secret', 'commun.essais', 'commun.registre'] loop
    if to_regclass(o) is not null and coalesce(obj_description(to_regclass(o), 'pg_class'), '') not like 'Commun.%' then
      raise exception '% existe déjà et ne vient pas de cette migration : arrêt, rien n''a été modifié.', o;
    end if;
  end loop;
end $$;

-- =============================================================================
-- A. Les droits par défaut (migration 0001)
-- =============================================================================
-- A1. Schéma public : anon et authenticated ne reçoivent plus rien d'office.
alter default privileges for role postgres in schema public
  revoke all on tables from anon, authenticated;
alter default privileges for role postgres in schema public
  revoke all on sequences from anon, authenticated;
alter default privileges for role postgres in schema public
  revoke all on functions from anon, authenticated;

-- A2. Tous les schémas : public ne reçoit plus le droit d'exécution d'office.
--    Pas de « in schema » ici : ce droit est global.
alter default privileges for role postgres
  revoke execute on functions from public;

-- =============================================================================
-- B. Le schéma commun (migration 0003)
-- =============================================================================
-- -----------------------------------------------------------------------------
-- B1. Le schéma
-- -----------------------------------------------------------------------------
create schema if not exists commun authorization postgres;
revoke all on schema commun from public, anon, authenticated;
comment on schema commun is
  'Commun : ce qui sert à toutes les applications (le compteur d''essais, le sel secret, le registre des tables ; plus tard, l''identité commune). Jamais exposé à l''API ; aucun droit pour anon ni pour authenticated.';

-- -----------------------------------------------------------------------------
-- B2. Le sel secret : une seule ligne, tirée une fois
-- -----------------------------------------------------------------------------
create table if not exists commun.secret (
  seule_ligne boolean primary key default true check (seule_ligne),
  sel         text not null check (sel ~ '^[0-9a-f]{64}$'),
  cree_le     timestamptz not null default now()
);
alter table commun.secret enable row level security;
revoke all on commun.secret from public, anon, authenticated;
insert into commun.secret (sel) values (encode(extensions.gen_random_bytes(32), 'hex'))
  on conflict (seule_ligne) do nothing;
comment on table commun.secret is
  'Commun. Le sel secret du projet, tiré une fois au hasard, qui rend les empreintes de réseau impossibles à retrouver (commun.reseau). Une seule ligne. Ne se lit, ne se copie et ne se montre jamais. Données d''élèves : non.';
comment on column commun.secret.seule_ligne is 'Toujours vrai : garantit que la table n''a qu''une ligne.';
comment on column commun.secret.sel is 'Le sel : 32 octets tirés au hasard, en hexadécimal. Secret.';
comment on column commun.secret.cree_le is 'La date du tirage du sel.';

-- -----------------------------------------------------------------------------
-- B3. Le compteur d'essais (spécification des codes, § 1.10)
-- -----------------------------------------------------------------------------
create table if not exists commun.essais (
  application text not null check (application ~ '^[a-z][a-z_]{1,29}$'),
  reseau      text not null check (reseau ~ '^[0-9a-f]{64}$'),
  type        text not null check (type in ('eleve', 'enseignant', 'classe', 'creation')),
  heure       timestamptz not null,
  echecs      integer not null default 0 check (echecs >= 0),
  primary key (application, reseau, type, heure)
);
create index if not exists essais_heure on commun.essais (heure);
alter table commun.essais enable row level security;
revoke all on commun.essais from public, anon, authenticated;
comment on table commun.essais is
  'Commun. Les échecs de saisie de code, par application, réseau (empreinte du jour, jamais l''adresse), type d''essai et heure. Effacés après 24 h. Données d''élèves : non.';
comment on column commun.essais.application is 'L''application qui compte : son schéma (gombessa, alien, lagon, snt_premier_jour).';
comment on column commun.essais.reseau is 'L''empreinte du réseau de la requête (commun.reseau) : SHA-256 de l''adresse, du sel secret et de la date du jour. Jamais l''adresse elle-même.';
comment on column commun.essais.type is 'Le type d''essai : eleve (code d''élève), enseignant (code d''enseignant·e), classe (code de classe) ou creation (création de compte ou de réponse).';
comment on column commun.essais.heure is 'Le début de l''heure (UTC) où les échecs ont eu lieu.';
comment on column commun.essais.echecs is 'Le nombre d''échecs dans l''heure ; pour le type creation, le nombre de créations.';

-- -----------------------------------------------------------------------------
-- B4. Les fonctions internes : aucun droit pour personne. Seules les fonctions
--    d'entrée des applications (security definer, propriété de postgres)
--    les appellent.
-- -----------------------------------------------------------------------------

-- Le réseau de la requête, en empreinte qui change chaque jour.
-- L'adresse vient de l'en-tête cf-connecting-ip, sinon du premier élément
-- de x-forwarded-for (à confirmer au premier essai en ligne).
create or replace function commun.reseau()
returns text
language sql stable security definer
set search_path = ''
as $$
  select encode(sha256(convert_to(
           coalesce(nullif(btrim(e.h ->> 'cf-connecting-ip'), ''),
                    nullif(btrim(split_part(e.h ->> 'x-forwarded-for', ',', 1)), ''),
                    'inconnu')
           || '|' || s.sel || '|' || to_char(now() at time zone 'UTC', 'YYYY-MM-DD'),
           'UTF8')), 'hex')
  from (select nullif(current_setting('request.headers', true), '')::json as h) e,
       commun.secret s
$$;

-- Vrai si ce réseau a encore droit à un essai dans l'heure.
create or replace function commun.essai_permis(p_app text, p_type text, p_max integer)
returns boolean
language sql stable security definer
set search_path = ''
as $$
  select coalesce((select e.echecs from commun.essais e
                   where e.application = p_app and e.reseau = commun.reseau() and e.type = p_type
                     and e.heure = date_trunc('hour', now(), 'UTC')), 0) < p_max
$$;

-- Efface les compteurs de plus de 24 h. Renvoie le nombre de lignes effacées.
create or replace function commun.menage_essais()
returns integer
language sql volatile security definer
set search_path = ''
as $$
  with efface as (delete from commun.essais where heure < now() - interval '24 hours' returning 1)
  select count(*)::integer from efface
$$;

-- Compte un échec pour ce réseau. Renvoie le nombre d'échecs de l'heure.
create or replace function commun.noter_echec(p_app text, p_type text)
returns integer
language sql volatile security definer
set search_path = ''
as $$
  select commun.menage_essais();
  insert into commun.essais as e (application, reseau, type, heure, echecs)
  values (p_app, commun.reseau(), p_type, date_trunc('hour', now(), 'UTC'), 1)
  on conflict (application, reseau, type, heure) do update set echecs = e.echecs + 1
  returning e.echecs
$$;

-- Remet à zéro les compteurs de ce réseau pour une application (l'enseignant·e
-- « débloque son réseau »). Renvoie le nombre de lignes effacées.
create or replace function commun.debloquer_reseau(p_app text)
returns integer
language sql volatile security definer
set search_path = ''
as $$
  select commun.menage_essais();
  with efface as (delete from commun.essais where application = p_app and reseau = commun.reseau() returning 1)
  select count(*)::integer from efface
$$;

-- Le nombre d'échecs de l'heure dans une application, tous réseaux confondus
-- (sans les créations) : au-delà de 200, l'espace enseignant·e affiche une alarme.
create or replace function commun.echecs_heure(p_app text)
returns integer
language sql stable security definer
set search_path = ''
as $$
  select coalesce(sum(e.echecs), 0)::integer from commun.essais e
  where e.application = p_app and e.type <> 'creation' and e.heure = date_trunc('hour', now(), 'UTC')
$$;

revoke all on function commun.reseau(), commun.essai_permis(text, text, integer), commun.menage_essais(),
  commun.noter_echec(text, text), commun.debloquer_reseau(text), commun.echecs_heure(text)
  from public, anon, authenticated;

comment on function commun.reseau() is
  'Commun, interne. L''empreinte du réseau de la requête : SHA-256 de l''adresse (cf-connecting-ip, sinon x-forwarded-for), du sel secret et de la date du jour (UTC). Jamais l''adresse elle-même.';
comment on function commun.essai_permis(text, text, integer) is
  'Commun, interne. Vrai si ce réseau a fait moins de p_max échecs de ce type dans l''heure, pour cette application. Appelée avant de chercher un code.';
comment on function commun.menage_essais() is
  'Commun, interne. Efface les compteurs d''essais de plus de 24 h. Renvoie le nombre de lignes effacées.';
comment on function commun.noter_echec(text, text) is
  'Commun, interne. Compte un échec (ou une création) pour ce réseau, cette application et ce type, puis renvoie le nombre de l''heure. Fait aussi le ménage des compteurs de plus de 24 h.';
comment on function commun.debloquer_reseau(text) is
  'Commun, interne. Remet à zéro les compteurs de ce réseau pour une application : appelée par la fonction « débloquer le réseau » de l''espace enseignant·e, après vérification de son code. Renvoie le nombre de lignes effacées.';
comment on function commun.echecs_heure(text) is
  'Commun, interne. Le nombre d''échecs de l''heure dans une application, tous réseaux confondus, sans les créations : au-delà de 200, l''espace enseignant·e affiche une alarme.';

-- -----------------------------------------------------------------------------
-- B5. Le registre : la liste des tables de toutes les applications
--    (tableau de bord : Table Editor, schéma commun, puis registre).
--    Tant qu'une table est dans public, son application se lit à son préfixe.
-- -----------------------------------------------------------------------------
create or replace view commun.registre with (security_invoker = true) as
select
  case
    when n.nspname <> 'public' then n.nspname::text
    when c.relname like 'snt\_%' then 'snt_premier_jour'
    when c.relname like 'gb\_%' then 'gombessa'
    when c.relname like 'alien\_%' then 'alien'
    when c.relname like 'lagon\_%' then 'lagon'
    else 'à identifier'
  end as application,
  n.nspname::text as schema_nom,
  c.relname::text as table_nom,
  case c.relkind when 'v' then 'vue' when 'm' then 'vue matérialisée' when 'p' then 'table partitionnée' else 'table' end as genre,
  case
    when obj_description(c.oid, 'pg_class') like '%Données d''élèves : oui%' then 'oui'
    when obj_description(c.oid, 'pg_class') like '%Données d''élèves : non%' then 'non'
  end as donnees_eleves,
  obj_description(c.oid, 'pg_class') as description,
  case when c.relkind in ('r', 'p', 'm') then greatest(c.reltuples, 0)::bigint end as lignes_environ
from pg_catalog.pg_class c
join pg_catalog.pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p', 'v', 'm')
  and n.nspname in ('public', 'snt_premier_jour', 'gombessa', 'alien', 'lagon', 'commun')
order by 1, 2, 3;
revoke all on commun.registre from public, anon, authenticated;
comment on view commun.registre is
  'Commun. La liste des tables de toutes les applications, avec leur description, tirée des commentaires des tables. Données d''élèves : non.';
comment on column commun.registre.application is 'L''application : le schéma de la table, ou, pour une table encore dans public, l''application de son préfixe (snt_, gb_, alien_, lagon_).';
comment on column commun.registre.schema_nom is 'Le schéma où se trouve la table.';
comment on column commun.registre.table_nom is 'Le nom de la table.';
comment on column commun.registre.genre is 'Table, table partitionnée, vue ou vue matérialisée.';
comment on column commun.registre.donnees_eleves is 'oui ou non, d''après la description de la table ; vide si la table n''a pas encore de description.';
comment on column commun.registre.description is 'Le commentaire de la table : « Application. Ce que contient la table. Données d''élèves : oui ou non. »';
comment on column commun.registre.lignes_environ is 'Le nombre de lignes, environ (statistiques de Postgres, sans compter) ; vide pour une vue.';

-- -----------------------------------------------------------------------------
-- B6. Contrôle : rien d'ouvert à l'API. Sinon, arrêt : rien n'est appliqué.
-- -----------------------------------------------------------------------------
do $$
begin
  if has_schema_privilege('anon', 'commun', 'usage') or has_schema_privilege('authenticated', 'commun', 'usage') then
    raise exception 'Le schéma commun est ouvert à anon ou à authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'commun'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction de commun est appelable par anon ou par authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind in ('r', 'v')
             and (has_table_privilege('anon', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain')
                  or has_table_privilege('authenticated', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain'))) then
    raise exception 'Une table de commun est ouverte à anon ou à authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r' and not c.relrowsecurity) then
    raise exception 'Une table de commun n''a pas la RLS : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.secret) <> 1 then
    raise exception 'commun.secret doit avoir exactement une ligne : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- =============================================================================
-- C. Le registre : Court-circuit en plus (migration 0005)
-- =============================================================================
-- -----------------------------------------------------------------------------
-- C1. Le registre : la liste des tables de toutes les applications, Court-circuit
--    compris (tableau de bord : Table Editor, schéma commun, puis registre).
--    Tant qu'une table est dans public, son application se lit à son préfixe.
-- -----------------------------------------------------------------------------
create or replace view commun.registre with (security_invoker = true) as
select
  case
    when n.nspname <> 'public' then n.nspname::text
    when c.relname like 'snt\_%' then 'snt_premier_jour'
    when c.relname like 'gb\_%' then 'gombessa'
    when c.relname like 'alien\_%' then 'alien'
    when c.relname like 'lagon\_%' then 'lagon'
    when c.relname like 'cc\_%' then 'court_circuit'
    else 'à identifier'
  end as application,
  n.nspname::text as schema_nom,
  c.relname::text as table_nom,
  case c.relkind when 'v' then 'vue' when 'm' then 'vue matérialisée' when 'p' then 'table partitionnée' else 'table' end as genre,
  case
    when obj_description(c.oid, 'pg_class') like '%Données d''élèves : oui%' then 'oui'
    when obj_description(c.oid, 'pg_class') like '%Données d''élèves : non%' then 'non'
  end as donnees_eleves,
  obj_description(c.oid, 'pg_class') as description,
  case when c.relkind in ('r', 'p', 'm') then greatest(c.reltuples, 0)::bigint end as lignes_environ
from pg_catalog.pg_class c
join pg_catalog.pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p', 'v', 'm')
  and n.nspname in ('public', 'snt_premier_jour', 'gombessa', 'alien', 'lagon', 'court_circuit', 'commun')
order by 1, 2, 3;
revoke all on commun.registre from public, anon, authenticated;
comment on column commun.registre.application is 'L''application : le schéma de la table, ou, pour une table encore dans public, l''application de son préfixe (snt_, gb_, alien_, lagon_, cc_).';
comment on column commun.essais.application is 'L''application qui compte : son schéma (snt_premier_jour, gombessa, alien, lagon, court_circuit).';

-- -----------------------------------------------------------------------------
-- C2. Contrôle : la vue reste fermée à l'API et security_invoker, et elle range
--    chaque table de court_circuit. Sinon, arrêt : rien n'est appliqué.
-- -----------------------------------------------------------------------------
do $$
begin
  if has_table_privilege('anon', 'commun.registre', 'select, insert, update, delete, truncate, references, trigger, maintain')
     or has_table_privilege('authenticated', 'commun.registre', 'select, insert, update, delete, truncate, references, trigger, maintain') then
    raise exception 'La vue commun.registre est ouverte à anon ou à authenticated : arrêt, rien n''a été modifié.';
  end if;
  if not exists (select 1 from pg_catalog.pg_class c where c.oid = 'commun.registre'::regclass
                 and 'security_invoker=true' = any(c.reloptions)) then
    raise exception 'La vue commun.registre n''est plus security_invoker : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.registre r where r.schema_nom = 'court_circuit' and r.application = 'court_circuit')
     <> (select count(*) from pg_catalog.pg_class c where c.relnamespace = to_regnamespace('court_circuit') and c.relkind in ('r', 'p', 'v', 'm')) then
    raise exception 'Le registre ne range pas toutes les tables de court_circuit : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- =============================================================================
-- D. Le registre : le Calendrier des vacances (migration 0009)
-- =============================================================================
create or replace view commun.registre with (security_invoker = true) as
select
  case
    when n.nspname <> 'public' then n.nspname::text
    when c.relname like 'snt\_%' then 'snt_premier_jour'
    when c.relname like 'gb\_%' then 'gombessa'
    when c.relname like 'alien\_%' then 'alien'
    when c.relname like 'lagon\_%' then 'lagon'
    when c.relname like 'cc\_%' then 'court_circuit'
    when c.relname like 'go\_%' then 'grand_oral'
    when c.relname like 'cv\_%' then 'vacances'
    else 'à identifier'
  end as application,
  n.nspname::text as schema_nom,
  c.relname::text as table_nom,
  case c.relkind when 'v' then 'vue' when 'm' then 'vue matérialisée' when 'p' then 'table partitionnée' else 'table' end as genre,
  case
    when obj_description(c.oid, 'pg_class') like '%Données d''élèves : oui%' then 'oui'
    when obj_description(c.oid, 'pg_class') like '%Données d''élèves : non%' then 'non'
  end as donnees_eleves,
  obj_description(c.oid, 'pg_class') as description,
  case when c.relkind in ('r', 'p', 'm') then greatest(c.reltuples, 0)::bigint end as lignes_environ
from pg_catalog.pg_class c
join pg_catalog.pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p', 'v', 'm')
  and n.nspname in ('public', 'snt_premier_jour', 'gombessa', 'alien', 'lagon', 'court_circuit', 'grand_oral', 'vacances', 'commun')
order by 1, 2, 3;
revoke all on commun.registre from public, anon, authenticated;
comment on column commun.registre.application is 'L''application : le schéma de la table, ou, pour une table encore dans public, l''application de son préfixe (snt_, gb_, alien_, lagon_, cc_, go_, cv_).';
comment on column commun.essais.application is 'L''application qui compte : son schéma (snt_premier_jour, gombessa, alien, lagon, court_circuit, grand_oral, vacances).';

-- =============================================================================
-- E. Le compte commun des élèves (migration 0007, version 2.3)
-- =============================================================================
-- Garde-fou : le bon rôle, le socle 0003, pgcrypto, et aucun
-- objet de même nom venu d'ailleurs. Sinon, arrêt avant toute modification.
do $$
declare o text;
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres (éditeur SQL de Supabase ou apply_migration), pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regprocedure('commun.essai_permis(text, text, integer)') is null or to_regprocedure('commun.noter_echec(text, text)') is null then
    raise exception 'Le socle commun (0003) manque : l''appliquer d''abord. Arrêt, rien n''a été modifié.';
  end if;
  if to_regprocedure('extensions.gen_random_bytes(integer)') is null then
    raise exception 'L''extension pgcrypto manque dans le schéma extensions : arrêt, rien n''a été modifié.';
  end if;
  foreach o in array array['commun.applications', 'commun.mots', 'commun.comptes', 'commun.codes', 'commun.liens',
                           'commun.sessions', 'commun.emplacements', 'commun.elements', 'commun.hauts_faits',
                           'commun.recompenses', 'commun.hauts_faits_gagnes', 'commun.elements_debloques',
                           'commun.baremes', 'commun.activites', 'commun.xp_journal', 'commun.menage'] loop
    if to_regclass(o) is not null then
      raise exception '% existe déjà : arrêt, rien n''a été modifié.', o;
    end if;
  end loop;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%') then
    raise exception 'Une fonction public.commun_… existe déjà : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- E1. Les applications et leurs connecteurs
-- -----------------------------------------------------------------------------
create table commun.applications (
  id                 text primary key check (id ~ '^[a-z][a-z_]{1,29}$'),
  nom                text not null check (char_length(nom) between 2 and 60),
  adresse            text check (adresse ~ '^https://babash\.github\.io/[A-Za-z0-9._/-]*$'),
  adresse_prof       text check (adresse_prof ~ '^https://babash\.github\.io/[A-Za-z0-9._/-]*$'),
  mode               text not null check (mode in ('site', 'rattachee', 'native', 'sans_compte')),
  fn_par_code        regprocedure,
  fn_par_id          regprocedure,
  fn_hauts_faits     regprocedure,
  fn_effacer         regprocedure,
  fn_fusion          regprocedure,
  accord_par_page    boolean not null default false,
  pseudo_a_confirmer boolean not null default false,
  plafond_xp_jour    integer not null default 150 check (plafond_xp_jour between 0 and 1000),
  active             boolean not null default true,
  cree_le            timestamptz not null default now()
);
alter table commun.applications enable row level security;
revoke all on commun.applications from public, anon, authenticated;
comment on table commun.applications is
  'Commun. Les applications qui partagent le compte commun, et leurs connecteurs : les fonctions internes de chaque application que le compte commun appelle. Écrite seulement par les migrations. Données d''élèves : non.';
comment on column commun.applications.id is 'L''identifiant de l''application : son schéma (court_circuit, gombessa…), commun pour le site, td pour les feuilles de TD en ligne.';
comment on column commun.applications.nom is 'Le nom affiché aux élèves (« Expédition Gombessa »).';
comment on column commun.applications.adresse is 'L''adresse publique de l''application, sur babash.github.io.';
comment on column commun.applications.adresse_prof is 'L''adresse du tableau de bord enseignant·e de l''application, vers lequel renvoie la page d''une classe commune.';
comment on column commun.applications.mode is 'site : le site lui-même ; rattachee : l''application garde ses comptes et les relie au compte commun ; native : l''application se sert directement du compte commun ; sans_compte : aucune table d''élève (feuilles de TD, QuizzNSI).';
comment on column commun.applications.fn_par_code is 'Connecteur facultatif (p_code text) returns table(eleve_id uuid, pseudo text, code_affiche text) : le compte de l''application qui a ce code (forme canonique), s''il existe.';
comment on column commun.applications.fn_par_id is 'Connecteur facultatif (p_eleve uuid) returns table(eleve_id uuid, pseudo text, code_affiche text) : le pseudo et le code d''un compte de l''application.';
comment on column commun.applications.fn_hauts_faits is 'Connecteur facultatif (p_eleve uuid) returns text[] : les hauts faits que la progression déjà enregistrée dans l''application permet d''accorder.';
comment on column commun.applications.fn_effacer is 'Connecteur facultatif (p_eleve uuid) returns void : efface le compte de l''application, quand l''élève demande « Effacer partout ».';
comment on column commun.applications.fn_fusion is 'Connecteur facultatif (p_garder uuid, p_absorber uuid) returns void, pour une application native : reporte ses lignes d''un compte commun sur l''autre avant une fusion.';
comment on column commun.applications.accord_par_page is 'Vrai si la page de l''application, sans fonction de serveur, peut déclarer ses événements et ses hauts faits de genre page (feuilles de TD, QuizzNSI).';
comment on column commun.applications.pseudo_a_confirmer is 'Vrai si le pseudo copié de cette application doit être confirmé par l''élève à sa première entrée sur le site (Hello GO : prénom et initiale du nom, qui ne sont plus nécessaires).';
comment on column commun.applications.plafond_xp_jour is 'L''XP qu''un compte peut gagner au plus par jour dans cette application, hauts faits et attributions de l''enseignant·e non compris (anti-abus).';
comment on column commun.applications.active is 'Faux pour une application retirée : ce qui a été gagné reste, elle n''accorde plus rien.';
comment on column commun.applications.cree_le is 'La date de l''inscription de l''application.';

insert into commun.applications (id, nom, adresse, adresse_prof, mode, accord_par_page, pseudo_a_confirmer) values
  ('commun',        'Ressources NSI et SNT',  'https://babash.github.io/Babash-NSI-SNT/eleve/', 'https://babash.github.io/Babash-NSI-SNT/enseignant/', 'site', false, false),
  ('td',            'Feuilles de TD en ligne', 'https://babash.github.io/Babash-NSI-SNT/', null, 'sans_compte', true, false),
  ('vacances',      'Calendrier des vacances', 'https://babash.github.io/Babash-NSI-SNT/calendrier/', 'https://babash.github.io/Babash-NSI-SNT/calendrier/', 'rattachee', false, false),
  ('quizz_nsi',     'QuizzNSI',               'https://babash.github.io/quizz-nsi/', 'https://babash.github.io/quizz-nsi/', 'sans_compte', false, false),
  ('gombessa',      'Expédition Gombessa',    'https://babash.github.io/gombessa/', 'https://babash.github.io/gombessa/prof.html', 'rattachee', false, false),
  ('court_circuit', 'Court-circuit',          'https://babash.github.io/court-circuit/', 'https://babash.github.io/court-circuit/prof.html', 'rattachee', false, false),
  ('grand_oral',    'Hello GO',               null, null, 'rattachee', false, true),
  ('lagon',         'Lagon Arena',            'https://babash.github.io/lagon-arena/', 'https://babash.github.io/lagon-arena/prof.html', 'native', false, false),
  ('alien',         'Alien Python',           'https://babash.github.io/Babash-NSI-SNT/snt/fichiers/alien-python/', null, 'native', false, false);

-- -----------------------------------------------------------------------------
-- E2. Les mots des codes nés dans le compte commun
-- -----------------------------------------------------------------------------
create table commun.mots (
  application text not null references commun.applications (id),
  rang        smallint not null check (rang between 0 and 63),
  mot         text not null unique check (mot ~ '^[A-Z]{4,8}$'),
  primary key (application, rang)
);
alter table commun.mots enable row level security;
revoke all on commun.mots from public, anon, authenticated;
comment on table commun.mots is
  'Commun. Les 64 mots des codes tirés par le compte commun, par application : ceux du site (thème : les pirates informatiques et la flibuste), puis ceux de chaque application native. Aucun mot n''est dans la liste d''une autre application, ni le début d''un autre mot (scripts/verifier_listes_mots.py). Données d''élèves : non.';
comment on column commun.mots.application is 'L''application dont la liste contient ce mot (commun pour le site).';
comment on column commun.mots.rang is 'Le rang du mot dans sa liste, de 0 à 63 : un octet tiré au hasard, modulo 64, le choisit sans biais.';
comment on column commun.mots.mot is 'Le mot, en majuscules sans accent, de 4 à 8 lettres.';

insert into commun.mots (application, rang, mot) values
('commun', 0, 'PIRATE'), ('commun', 1, 'CORSAIRE'), ('commun', 2, 'FLIBUSTE'), ('commun', 3, 'GALION'),
('commun', 4, 'BRICK'), ('commun', 5, 'GOELETTE'), ('commun', 6, 'JONQUE'), ('commun', 7, 'BARQUE'),
('commun', 8, 'CHALOUPE'), ('commun', 9, 'BABORD'), ('commun', 10, 'TRIBORD'), ('commun', 11, 'ETRAVE'),
('commun', 12, 'CABESTAN'), ('commun', 13, 'COFFRE'), ('commun', 14, 'DOUBLON'), ('commun', 15, 'PIASTRE'),
('commun', 16, 'LINGOT'), ('commun', 17, 'RUBIS'), ('commun', 18, 'SAPHIR'), ('commun', 19, 'EMERAUDE'),
('commun', 20, 'BUTIN'), ('commun', 21, 'REPAIRE'), ('commun', 22, 'CAVERNE'), ('commun', 23, 'ETENDARD'),
('commun', 24, 'DRAPEAU'), ('commun', 25, 'TONNEAU'), ('commun', 26, 'BARIL'), ('commun', 27, 'VIGIE'),
('commun', 28, 'OURAGAN'), ('commun', 29, 'ALIZE'), ('commun', 30, 'ESTUAIRE'), ('commun', 31, 'TOUCAN'),
('commun', 32, 'ADMIN'), ('commun', 33, 'KERNEL'), ('commun', 34, 'GLITCH'), ('commun', 35, 'PROXY'),
('commun', 36, 'BINAIRE'), ('commun', 37, 'TERMINAL'), ('commun', 38, 'SERVEUR'), ('commun', 39, 'PAREFEU'),
('commun', 40, 'JETON'), ('commun', 41, 'CACHE'), ('commun', 42, 'PING'), ('commun', 43, 'HEXA'),
('commun', 44, 'ALGO'), ('commun', 45, 'MATRICE'), ('commun', 46, 'VECTEUR'), ('commun', 47, 'OCTET'),
('commun', 48, 'ARCHIVE'), ('commun', 49, 'DOMAINE'), ('commun', 50, 'BOUCLE'), ('commun', 51, 'CURSEUR'),
('commun', 52, 'PROMPT'), ('commun', 53, 'UNICODE'), ('commun', 54, 'CODEX'), ('commun', 55, 'CRYPTO'),
('commun', 56, 'LOGIN'), ('commun', 57, 'FORMAT'), ('commun', 58, 'NOYAU'), ('commun', 59, 'FLUX'),
('commun', 60, 'CLEF'), ('commun', 61, 'NUAGE'), ('commun', 62, 'MEMOIRE'), ('commun', 63, 'FLOTTE');

-- -----------------------------------------------------------------------------
-- E3. Les comptes, leurs codes, leurs liens et leurs sessions
-- -----------------------------------------------------------------------------
create table commun.comptes (
  id                 uuid primary key default gen_random_uuid(),
  pseudo             text not null check (char_length(pseudo) between 2 and 24),
  pseudo_provisoire  boolean not null default false,
  origine            text not null references commun.applications (id),
  avatar             jsonb not null default '{"v": 1, "lignee": "humain", "teint": 5, "corps": "moyenne", "coiffure": "court", "cheveux": "noirs", "haut": "tshirt", "bas": "pantalon", "chaussures": "baskets", "objets": {"tete": "aucun", "visage": "aucun", "cou": "aucun", "dos": "aucun", "main": "aucun", "epaule": "aucun", "pieds": "aucun", "autour": "aucun"}, "fauteuil": false, "compagnon": "margouillat", "couleurs": {"haut": "canard", "bas": "anthracite", "accent": "cyan", "chaussures": "blanches", "yeux": "bruns"}}'::jsonb
                     check (jsonb_typeof(avatar) = 'object' and octet_length(avatar::text) <= 600),
  xp                 integer not null default 0 check (xp >= 0),
  credits            integer not null default 0 check (credits >= 0),
  cree_le            timestamptz not null default now(),
  vu_le              timestamptz not null default now()
);
create index comptes_vu_le on commun.comptes (vu_le);
alter table commun.comptes enable row level security;
revoke all on commun.comptes from public, anon, authenticated;
comment on table commun.comptes is
  'Commun. Un compte par élève, pour toutes les applications : son prénom ou son pseudo (jamais le nom de famille), l''avatar porté, son XP et ses crédits. L''XP n''est montrée à aucun·e élève ; les crédits seulement à l''élève, comme un solde à dépenser. Effacé 12 mois après la dernière visite, ou à la demande de l''élève. Données d''élèves : oui.';
comment on column commun.comptes.id is 'L''identifiant du compte, tiré au hasard. Pour une application native, c''est aussi l''identifiant de l''élève dans ses tables.';
comment on column commun.comptes.pseudo is 'Le prénom ou le pseudo choisi par l''élève, de 2 à 24 caractères, jamais le nom de famille ni son initiale.';
comment on column commun.comptes.pseudo_provisoire is 'Vrai si le pseudo a été copié d''une application qui demande une confirmation (Hello GO) : la page demande à l''élève de choisir son pseudo.';
comment on column commun.comptes.origine is 'L''application où le compte est né : le site (commun) ou l''application du premier code.';
comment on column commun.comptes.avatar is 'L''avatar porté : la description du moteur d''avatars du site (assets/equipage.js, version 1) : lignée, teint, corps, coiffure, cheveux, haut, bas, chaussures, fauteuil, couleurs (gratuits, pour tout avatar), objets (8 emplacements) et compagnon (libres, gagnés ou achetés). Que des identifiants, jamais de texte libre. Vérifié par commun.verifier_avatar. 600 octets au plus.';
comment on column commun.comptes.xp is 'L''XP gagnée depuis la création du compte : elle ne baisse jamais (les achats n''y touchent pas). Somme des gains du journal. Cachée à tous les élèves ; vue par l''enseignant·e de ses classes.';
comment on column commun.comptes.credits is 'Les crédits à dépenser en apparences : l''XP gagnée moins les achats. Jamais négatifs. Montrés à l''élève seul·e, comme un solde.';
comment on column commun.comptes.cree_le is 'La date de création du compte commun.';
comment on column commun.comptes.vu_le is 'La date de la dernière visite, sur le site ou dans une application branchée. Sert au ménage des 12 mois.';

create table commun.codes (
  code          text primary key check (code ~ '^[A-Z]{8,32}[0-9]{3,4}$'),
  code_affiche  text not null check (code_affiche ~ '^[A-Z]{4,8}(-[A-Z]{4,8}){1,2}-[0-9]{3,4}$'),
  compte_id     uuid not null references commun.comptes (id) on delete cascade,
  application   text not null references commun.applications (id),
  principal     boolean not null default true,
  cree_le       timestamptz not null default now()
);
create index codes_compte on commun.codes (compte_id);
create unique index codes_un_principal on commun.codes (compte_id) where principal;
alter table commun.codes enable row level security;
revoke all on commun.codes from public, anon, authenticated;
comment on table commun.codes is
  'Commun. Les codes tirés par le compte commun (codes nés sur le site ou dans une application native) : 2 mots et 3 chiffres. Les codes des applications rattachées restent dans leurs tables et sont lus par leurs connecteurs. Secret. Données d''élèves : oui.';
comment on column commun.codes.code is 'Le code sous sa forme canonique (majuscules, sans séparateur) : CLAVIERFRESQUE482. Unique dans tout le projet, grâce aux listes de mots disjointes.';
comment on column commun.codes.code_affiche is 'Le code tel qu''on l''affiche et l''imprime : PROXY-CORSAIRE-482.';
comment on column commun.codes.compte_id is 'Le compte que ce code ouvre.';
comment on column commun.codes.application is 'L''application dont la liste de mots a servi au tirage.';
comment on column commun.codes.principal is 'Vrai pour le code à donner en premier à l''élève ; faux pour un code gagné par une fusion, qui reste valable.';
comment on column commun.codes.cree_le is 'La date du tirage.';

create table commun.liens (
  application   text not null references commun.applications (id),
  eleve_app_id  uuid not null,
  compte_id     uuid not null references commun.comptes (id) on delete cascade,
  depuis        timestamptz not null default now(),
  primary key (application, eleve_app_id)
);
create index liens_compte on commun.liens (compte_id);
alter table commun.liens enable row level security;
revoke all on commun.liens from public, anon, authenticated;
comment on table commun.liens is
  'Commun. Les comptes des applications rattachées reliés à chaque compte commun : un code de Gombessa, de Court-circuit ou de Hello GO ouvre le compte commun qui lui est relié. Effacés avec le compte commun ; le compte de l''application, lui, reste. Données d''élèves : oui (un lien entre deux comptes).';
comment on column commun.liens.application is 'L''application rattachée.';
comment on column commun.liens.eleve_app_id is 'L''identifiant de l''élève dans cette application (gb_eleves.id, court_circuit.eleves.id…).';
comment on column commun.liens.compte_id is 'Le compte commun relié.';
comment on column commun.liens.depuis is 'La date du lien.';

create table commun.sessions (
  jeton        uuid primary key default gen_random_uuid(),
  compte_id    uuid not null references commun.comptes (id) on delete cascade,
  garde_jours  smallint not null default 1 check (garde_jours in (1, 30)),
  cree_le      timestamptz not null default now(),
  vu_le        timestamptz not null default now()
);
create index sessions_compte on commun.sessions (compte_id);
alter table commun.sessions enable row level security;
revoke all on commun.sessions from public, anon, authenticated;
comment on table commun.sessions is
  'Commun. Les jetons de session du compte commun : un par appareil où l''élève est entré·e avec son code, 5 au plus (le plus ancien part). Un jeton vaut 1 jour (poste partagé, par défaut) ou 30 jours depuis son dernier usage (« mon appareil »). Données d''élèves : oui (un jeton au hasard et deux dates).';
comment on column commun.sessions.jeton is 'Le jeton, tiré au hasard, que la page garde et renvoie à chaque appel. Secret.';
comment on column commun.sessions.compte_id is 'Le compte ouvert par ce jeton.';
comment on column commun.sessions.garde_jours is '1 : le jeton expire un jour après sa création (poste partagé) ; 30 : il expire 30 jours après son dernier usage (appareil personnel).';
comment on column commun.sessions.cree_le is 'La date de l''entrée avec le code.';
comment on column commun.sessions.vu_le is 'La date du dernier usage du jeton.';

-- -----------------------------------------------------------------------------
-- E4. L'avatar : les emplacements et les éléments
-- -----------------------------------------------------------------------------
create table commun.emplacements (
  id           text primary key check (id ~ '^[a-z_]{2,20}$'),
  nom          text not null check (char_length(nom) between 2 and 40),
  genre        text not null check (genre in ('objet', 'compagnon')),
  ordre        smallint not null default 0
);
alter table commun.emplacements enable row level security;
revoke all on commun.emplacements from public, anon, authenticated;
comment on table commun.emplacements is
  'Commun. Les emplacements des objets de l''avatar (sur la tête, dans la main…) et celui du compagnon, ceux du moteur d''avatars du site. L''identité et les tenues (lignée, teint, corps, coiffure, haut, bas, chaussures, couleurs) ne sont pas des emplacements : elles sont gratuites pour tout avatar. Le dessin n''est pas ici : la page le fait avec le moteur. Données d''élèves : non.';
comment on column commun.emplacements.id is 'L''identifiant de l''emplacement, qui ouvre l''identifiant de ses éléments (tete:…, compagnon:…), et la clé de l''objet dans la description de l''avatar.';
comment on column commun.emplacements.nom is 'Le nom affiché dans la loge de l''avatar (« Sur la tête »).';
comment on column commun.emplacements.genre is 'objet : un objet porté, un seul par emplacement ; compagnon : l''animal ou le robot qui accompagne l''avatar.';
comment on column commun.emplacements.ordre is 'L''ordre d''affichage dans la loge.';

insert into commun.emplacements (id, nom, genre, ordre) values
  ('tete',      'Sur la tête',            'objet',     1),
  ('visage',    'Sur le visage',          'objet',     2),
  ('cou',       'Au cou et à la taille',  'objet',     3),
  ('dos',       'Dans le dos',            'objet',     4),
  ('main',      'Dans la main',           'objet',     5),
  ('epaule',    'Sur les épaules',        'objet',     6),
  ('pieds',     'Aux pieds',              'objet',     7),
  ('autour',    'Autour',                 'objet',     8),
  ('compagnon', 'Compagnon',              'compagnon', 9);

create table commun.elements (
  id           text primary key check (id ~ '^[a-z_]{2,20}:[a-z0-9_]{1,40}$'),
  emplacement  text not null references commun.emplacements (id),
  famille      text check (famille ~ '^[a-z_]{2,20}$'),
  nom          text not null check (char_length(nom) between 2 and 60),
  description  text not null default '' check (char_length(description) <= 200),
  acces        text not null check (acces in ('libre', 'haut_fait', 'credits')),
  prix         integer check (prix between 1 and 2000),
  ordre        smallint not null default 0,
  actif        boolean not null default true,
  ajoute_le    timestamptz not null default now(),
  check (split_part(id, ':', 1) = emplacement),
  check ((acces = 'credits') = (prix is not null))
);
alter table commun.elements enable row level security;
revoke all on commun.elements from public, anon, authenticated;
comment on table commun.elements is
  'Commun. Le catalogue des objets et des compagnons de l''avatar : un identifiant, un nom, une famille et la façon de l''obtenir (libre, gagné par un haut fait, ou acheté avec des crédits). Aucun n''est réservé à une lignée ni à un genre. Le dessin n''est pas ici : le moteur d''avatars le trouve par l''identifiant. Un élément n''est jamais supprimé : retiré du catalogue, il reste à qui l''a. Rempli par la migration du catalogue (0010), sauf le margouillat. Données d''élèves : non.';

insert into commun.elements (id, emplacement, nom, description, acces, ordre) values
  ('compagnon:margouillat', 'compagnon', 'Le margouillat', 'Le compagnon de départ de tout le monde.', 'libre', 0);
comment on column commun.elements.id is 'L''identifiant : l''emplacement, deux-points, l''identifiant de l''objet dans le moteur d''avatars (tete:passoire_pensee, compagnon:maki). Ne change jamais.';
comment on column commun.elements.famille is 'La famille du catalogue du moteur (clin, classe, heros…), pour ranger la boutique ; vide pour un compagnon. Son nom affiché vient du catalogue, jamais de la base.';
comment on column commun.elements.emplacement is 'L''emplacement de l''élément (le début de son identifiant).';
comment on column commun.elements.nom is 'Le nom affiché (« La passoire à lire les pensées »), 60 caractères au plus.';
comment on column commun.elements.description is 'Une phrase de description, 200 caractères au plus.';
comment on column commun.elements.acces is 'libre : à tout le monde dès le début (le margouillat) ; haut_fait : un trophée, gagné par un haut fait (table recompenses), qui ne s''achète pas ; credits : s''achète avec des crédits.';
comment on column commun.elements.prix is 'Le prix en crédits, pour un élément de genre credits seulement.';
comment on column commun.elements.ordre is 'L''ordre d''affichage dans la loge.';
comment on column commun.elements.actif is 'Faux pour un élément retiré du catalogue : il n''est plus proposé, mais qui l''a le garde et peut le porter.';
comment on column commun.elements.ajoute_le is 'La date de l''ajout au catalogue.';

-- -----------------------------------------------------------------------------
-- E5. Les hauts faits : le catalogue, les récompenses, ce qui est gagné
-- -----------------------------------------------------------------------------
create table commun.hauts_faits (
  application  text not null references commun.applications (id),
  id           text not null check (id ~ '^[a-z0-9-]{2,40}$'),
  nom          text not null check (char_length(nom) between 2 and 40),
  description  text not null check (char_length(description) between 5 and 200),
  categorie    text not null check (categorie in ('premiers_pas', 'exploration', 'perseverance', 'creation', 'entraide', 'maitrise')),
  secret       boolean not null default false,
  indice       text check (char_length(indice) <= 120),
  accord       text not null default 'serveur' check (accord in ('serveur', 'page', 'enseignant', 'seance')),
  xp           smallint not null default 20 check (xp between 0 and 200),
  ordre        smallint not null default 0,
  actif        boolean not null default true,
  ajoute_le    timestamptz not null default now(),
  primary key (application, id),
  check (not secret or indice is not null)
);
alter table commun.hauts_faits enable row level security;
revoke all on commun.hauts_faits from public, anon, authenticated;
comment on table commun.hauts_faits is
  'Commun. Le catalogue des hauts faits de chaque application : ce qu''il faut faire, en une phrase. Ni rang, ni série de jours, ni comparaison entre élèves : un haut fait se gagne une fois et ne se perd jamais. Écrit par les migrations des applications. Données d''élèves : non.';
comment on column commun.hauts_faits.application is 'L''application qui accorde ce haut fait (commun pour ceux de l''enseignant·e).';
comment on column commun.hauts_faits.id is 'L''identifiant court, unique dans l''application (premier-circuit). Ne change jamais.';
comment on column commun.hauts_faits.nom is 'Le nom affiché (« Premier circuit »), 40 caractères au plus.';
comment on column commun.hauts_faits.description is 'Ce qu''il faut faire, en une phrase de 200 caractères au plus.';
comment on column commun.hauts_faits.categorie is 'Le genre de haut fait, pour ranger la collection : premiers_pas, exploration, perseverance, creation, entraide, maitrise.';
comment on column commun.hauts_faits.secret is 'Vrai pour une surprise : avant qu''il soit gagné, on n''en montre que l''indice.';
comment on column commun.hauts_faits.indice is 'L''indice montré à la place du nom et de la description d''un haut fait secret.';
comment on column commun.hauts_faits.accord is 'Qui l''accorde : serveur (une fonction de l''application), page (la page d''une application sans serveur), enseignant (l''enseignant·e), seance (la page projetée d''une séance, avec le code de l''enseignant·e : QuizzNSI, migration 0011).';
comment on column commun.hauts_faits.xp is 'L''XP rapportée une fois, quand le haut fait est gagné (20 par défaut). Hors du plafond journalier.';
comment on column commun.hauts_faits.ordre is 'L''ordre d''affichage dans la collection de l''application.';
comment on column commun.hauts_faits.actif is 'Faux pour un haut fait retiré : il ne s''accorde plus, mais qui l''a le garde.';
comment on column commun.hauts_faits.ajoute_le is 'La date de l''ajout au catalogue.';

create table commun.recompenses (
  application  text not null,
  haut_fait    text not null,
  element_id   text not null references commun.elements (id),
  primary key (application, haut_fait, element_id),
  foreign key (application, haut_fait) references commun.hauts_faits (application, id)
);
create index recompenses_element on commun.recompenses (element_id);
alter table commun.recompenses enable row level security;
revoke all on commun.recompenses from public, anon, authenticated;
comment on table commun.recompenses is
  'Commun. Les éléments d''avatar que débloque chaque haut fait. Un élément peut être débloqué par plusieurs hauts faits, d''applications différentes. Données d''élèves : non.';
comment on column commun.recompenses.application is 'L''application du haut fait.';
comment on column commun.recompenses.haut_fait is 'L''identifiant du haut fait.';
comment on column commun.recompenses.element_id is 'L''élément débloqué.';

create table commun.hauts_faits_gagnes (
  compte_id    uuid not null references commun.comptes (id) on delete cascade,
  application  text not null,
  haut_fait    text not null,
  gagne_le     timestamptz not null default now(),
  par          text not null check (par in ('application', 'reprise', 'page', 'enseignant', 'seance')),
  primary key (compte_id, application, haut_fait),
  foreign key (application, haut_fait) references commun.hauts_faits (application, id)
);
alter table commun.hauts_faits_gagnes enable row level security;
revoke all on commun.hauts_faits_gagnes from public, anon, authenticated;
comment on table commun.hauts_faits_gagnes is
  'Commun. Les hauts faits gagnés par chaque élève, toutes applications réunies : une ligne par haut fait, sans nombre ni score. Vus par l''élève, ses camarades de classe et ses enseignant·e·s. Jamais effacés, sauf avec le compte. Données d''élèves : oui.';
comment on column commun.hauts_faits_gagnes.compte_id is 'Le compte de l''élève.';
comment on column commun.hauts_faits_gagnes.application is 'L''application du haut fait.';
comment on column commun.hauts_faits_gagnes.haut_fait is 'L''identifiant du haut fait.';
comment on column commun.hauts_faits_gagnes.gagne_le is 'La date où il a été gagné (la plus ancienne, après une fusion).';
comment on column commun.hauts_faits_gagnes.par is 'Comment il a été accordé : application, reprise (progression déjà enregistrée), page, enseignant, seance (la page projetée d''une séance).';

create table commun.elements_debloques (
  compte_id   uuid not null references commun.comptes (id) on delete cascade,
  element_id  text not null references commun.elements (id),
  origine     text not null default 'haut_fait' check (origine in ('haut_fait', 'achat')),
  depuis      timestamptz not null default now(),
  primary key (compte_id, element_id)
);
alter table commun.elements_debloques enable row level security;
revoke all on commun.elements_debloques from public, anon, authenticated;
comment on table commun.elements_debloques is
  'Commun. Les éléments d''avatar débloqués par chaque élève, par un haut fait ou par un achat. Gardés même si le catalogue change : on ne perd jamais ce qu''on a gagné ou acheté. Les éléments libres n''y sont pas. Données d''élèves : oui.';
comment on column commun.elements_debloques.compte_id is 'Le compte de l''élève.';
comment on column commun.elements_debloques.element_id is 'L''élément débloqué.';
comment on column commun.elements_debloques.origine is 'haut_fait : une récompense ; achat : acheté avec des crédits.';
comment on column commun.elements_debloques.depuis is 'La date du déblocage.';

-- -----------------------------------------------------------------------------
-- E6. L'XP : le barème, les activités reconnues, le journal
-- -----------------------------------------------------------------------------
create table commun.baremes (
  application      text not null references commun.applications (id),
  evenement        text not null check (evenement ~ '^[a-z_]{2,30}$'),
  nom              text not null check (char_length(nom) between 2 and 60),
  xp               smallint not null check (xp between 1 and 200),
  activite_connue  boolean not null default false,
  primary key (application, evenement)
);
alter table commun.baremes enable row level security;
revoke all on commun.baremes from public, anon, authenticated;
comment on table commun.baremes is
  'Commun. Le barème de l''XP : ce que rapporte chaque genre d''événement de chaque application. La page ne choisit jamais le montant. Écrit par les migrations. Données d''élèves : non.';
comment on column commun.baremes.application is 'L''application de l''événement.';
comment on column commun.baremes.evenement is 'Le genre d''événement (feuille_validee, quiz_termine, mission_reussie…).';
comment on column commun.baremes.nom is 'Le nom affiché dans le journal (« Feuille de TD validée en ligne »).';
comment on column commun.baremes.xp is 'L''XP rapportée par un événement, de 1 à 200.';
comment on column commun.baremes.activite_connue is 'Vrai si l''événement doit porter la clé d''une activité inscrite (table activites) : c''est le cas de tout ce qu''une page déclare elle-même.';

insert into commun.baremes (application, evenement, nom, xp, activite_connue) values
  ('td',            'feuille_validee',  'Feuille de TD validée en ligne',            30, true),
  ('td',            'exercice_valide',  'Exercice de TD validé en ligne',             5, true),
  ('quizz_nsi',     'cours_quiz_suivi', 'Cours-quiz suivi jusqu''au bout',            15, true),
  ('vacances',      'mini_jeu_fait',    'Mini-jeu du calendrier des vacances',        5, false),
  ('gombessa',      'mission_reussie',  'Mission réussie dans Expédition Gombessa',  10, false),
  ('court_circuit', 'challenge_reussi', 'Challenge réussi dans Court-circuit',       10, false),
  ('grand_oral',    'etape_dossier',    'Étape du dossier de Grand oral',            15, false),
  ('lagon',         'manche_jouee',     'Manche jouée dans Lagon Arena',              5, false),
  ('alien',         'exercice_reussi',  'Exercice réussi dans Alien Python',          5, false);

create table commun.activites (
  application  text not null,
  evenement    text not null,
  cle          text not null check (cle ~ '^[a-z0-9][a-z0-9:/_.-]{0,79}$'),
  nom          text not null check (char_length(nom) between 2 and 80),
  actif        boolean not null default true,
  primary key (application, cle),
  foreign key (application, evenement) references commun.baremes (application, evenement)
);
alter table commun.activites enable row level security;
revoke all on commun.activites from public, anon, authenticated;
comment on table commun.activites is
  'Commun. Les activités reconnues (une feuille de TD, un cours-quiz) : une page ne peut déclarer que ces clés, une seule fois par élève. Générée depuis la bibliothèque du site par un script. Données d''élèves : non.';
comment on column commun.activites.application is 'L''application de l''activité.';
comment on column commun.activites.evenement is 'Le genre d''événement qu''elle déclenche (son barème).';
comment on column commun.activites.cle is 'La clé de l''activité, unique dans l''application (td:poo-td1, quiz:piles-files).';
comment on column commun.activites.nom is 'Le nom affiché dans le journal.';
comment on column commun.activites.actif is 'Faux pour une activité retirée : elle ne rapporte plus rien.';

create table commun.xp_journal (
  id             uuid primary key default gen_random_uuid(),
  compte_id      uuid not null references commun.comptes (id) on delete cascade,
  application    text not null references commun.applications (id),
  evenement      text not null check (evenement ~ '^[a-z_]{2,30}$'),
  cle            text check (cle ~ '^[a-z0-9][a-z0-9:/_.-]{0,79}$'),
  xp             integer not null check (xp between -2000 and 200 and xp <> 0),
  motif          text check (char_length(motif) between 3 and 80),
  enseignant_id  uuid,
  par            text not null check (par in ('application', 'page', 'seance', 'haut_fait', 'enseignant', 'achat')),
  cree_le        timestamptz not null default now()
);
create unique index xp_journal_une_fois on commun.xp_journal (compte_id, application, cle) where cle is not null;
create index xp_journal_compte on commun.xp_journal (compte_id, cree_le);
alter table commun.xp_journal enable row level security;
revoke all on commun.xp_journal from public, anon, authenticated;
comment on table commun.xp_journal is
  'Commun. Le journal de l''XP de chaque élève : chaque gain (événement, haut fait, attribution d''un·e enseignant·e, avec son motif) et chaque achat (montant négatif). Une même activité ne rapporte qu''une fois. Vu par l''élève (sans total d''XP) et par ses enseignant·e·s. Données d''élèves : oui.';
comment on column commun.xp_journal.id is 'L''identifiant de la ligne, tiré au hasard.';
comment on column commun.xp_journal.compte_id is 'Le compte de l''élève.';
comment on column commun.xp_journal.application is 'L''application de l''événement (commun pour une attribution de l''enseignant·e ou un achat).';
comment on column commun.xp_journal.evenement is 'Le genre d''événement : celui du barème, ou haut_fait, attribution, achat.';
comment on column commun.xp_journal.cle is 'La clé qui empêche de gagner deux fois la même chose (td:poo-td1, hf:premier-circuit, achat:tete:casque-led) ; vide pour une attribution.';
comment on column commun.xp_journal.xp is 'L''XP gagnée (positive) ou les crédits dépensés (négatifs).';
comment on column commun.xp_journal.motif is 'Le motif court d''une attribution par l''enseignant·e (« Aide à un camarade »), 80 caractères au plus.';
comment on column commun.xp_journal.enseignant_id is 'L''enseignant·e qui a attribué l''XP (commun.enseignants, avec 0008) ; vide sinon.';
comment on column commun.xp_journal.par is 'D''où vient la ligne : application, page, seance (la page projetée d''une séance), haut_fait, enseignant, achat.';
comment on column commun.xp_journal.cree_le is 'La date de la ligne.';

create table commun.menage (
  seule_ligne  boolean primary key default true check (seule_ligne),
  fait_le      timestamptz not null default now()
);
alter table commun.menage enable row level security;
revoke all on commun.menage from public, anon, authenticated;
insert into commun.menage default values;
comment on table commun.menage is
  'Commun. La date du dernier ménage des comptes communs et des sessions (une seule ligne) : il se fait au plus une fois par heure. Données d''élèves : non.';
comment on column commun.menage.seule_ligne is 'Toujours vrai : garantit que la table n''a qu''une ligne.';
comment on column commun.menage.fait_le is 'La date du dernier ménage.';

-- -----------------------------------------------------------------------------
-- E7. Les fonctions internes : aucun droit pour personne
-- -----------------------------------------------------------------------------

-- La forme canonique d'un code : majuscules, sans accent ni séparateur.
create function commun.normaliser_code(p_code text)
returns text language sql immutable set search_path = '' as $$
  select regexp_replace(upper(translate(replace(replace(left(coalesce(p_code, ''), 80), 'œ', 'oe'), 'Œ', 'OE'),
    'àâäáãåçéèêëíìîïñóòôöõúùûüýÿÀÂÄÁÃÅÇÉÈÊËÍÌÎÏÑÓÒÔÖÕÚÙÛÜÝ',
    'aaaaaaceeeeiiiinooooouuuuyyAAAAAACEEEEIIIINOOOOOUUUUY')), '[^A-Z0-9]', '', 'g')
$$;

-- Un texte propre (espaces réduits, sans caractère de contrôle ni invisible),
-- de p_min à p_max caractères, sinon null.
create function commun.nettoyer_texte(p_texte text, p_min integer, p_max integer)
returns text language sql immutable set search_path = '' as $$
  select case when char_length(x.t) between p_min and p_max
               and x.t !~ ('[' || chr(1) || '-' || chr(31) || chr(127) || '-' || chr(159) || chr(173) || chr(8203) || '-' || chr(8207)
                           || chr(8232) || '-' || chr(8238) || chr(8288) || '-' || chr(8303) || chr(65279) || ']')
              then x.t end
  from (select btrim(regexp_replace(left(coalesce(p_texte, ''), 200), '\s+', ' ', 'g')) as t) x
$$;

-- Un prénom ou un pseudo propre (2 à 24 caractères), sinon null.
create function commun.nettoyer_pseudo(p_texte text)
returns text language sql immutable set search_path = '' as $$
  select commun.nettoyer_texte(p_texte, 2, 24)
$$;

-- Un code neuf de 2 mots et 3 chiffres, tiré sans biais dans la liste d'une
-- application (64 mots : un octet modulo 64 ; les chiffres par rejet).
create function commun.nouveau_code(p_app text, out code text, out code_affiche text)
language plpgsql volatile set search_path = '' as $$
declare b bytea; v integer; w1 text; w2 text; d text; essai integer := 0;
begin
  if (select count(*) from commun.mots m where m.application = p_app) <> 64 then
    raise exception 'La liste de mots de % n''a pas 64 mots.', p_app;
  end if;
  loop
    essai := essai + 1;
    if essai > 200 then raise exception 'Impossible de tirer un code libre.'; end if;
    b := extensions.gen_random_bytes(4);
    v := get_byte(b, 2) * 256 + get_byte(b, 3);
    continue when v >= 64000;
    select m.mot into w1 from commun.mots m where m.application = p_app and m.rang = get_byte(b, 0) % 64;
    select m.mot into w2 from commun.mots m where m.application = p_app and m.rang = get_byte(b, 1) % 64;
    d := lpad((v % 1000)::text, 3, '0');
    code := w1 || w2 || d;
    code_affiche := w1 || '-' || w2 || '-' || d;
    exit when not exists (select 1 from commun.codes c where c.code = nouveau_code.code);
  end loop;
end $$;

-- Ouvre une session : un nouveau jeton, 5 au plus par compte.
create function commun.ouvrir_session(p_compte uuid, p_garde_jours integer)
returns uuid language plpgsql volatile set search_path = '' as $$
declare j uuid;
begin
  insert into commun.sessions (compte_id, garde_jours)
  values (p_compte, case when p_garde_jours = 30 then 30 else 1 end)
  returning jeton into j;
  delete from commun.sessions s
   where s.compte_id = p_compte
     and s.jeton not in (select x.jeton from commun.sessions x where x.compte_id = p_compte order by x.vu_le desc limit 5);
  update commun.comptes c set vu_le = now() where c.id = p_compte;
  return j;
end $$;

-- Le compte d'un jeton valable (et la visite notée), sinon null.
create function commun.compte_par_jeton(p_jeton uuid)
returns uuid language plpgsql volatile set search_path = '' as $$
declare v uuid;
begin
  update commun.sessions s set vu_le = now()
   where s.jeton = p_jeton
     and ((s.garde_jours = 1 and s.cree_le > now() - interval '1 day')
          or (s.garde_jours = 30 and s.vu_le > now() - interval '30 days'))
  returning s.compte_id into v;
  if v is not null then
    update commun.comptes c set vu_le = now() where c.id = v and c.vu_le < now() - interval '10 minutes';
  end if;
  return v;
end $$;

-- Crée un compte commun (pseudo déjà nettoyé).
create function commun.creer_compte(p_pseudo text, p_origine text, p_provisoire boolean default false)
returns uuid language sql volatile set search_path = '' as $$
  insert into commun.comptes (pseudo, origine, pseudo_provisoire) values (p_pseudo, p_origine, p_provisoire) returning id
$$;

-- Ajoute une ligne au journal de l'XP et met à jour l'XP et les crédits.
-- Renvoie l'XP gagnée (0 si la clé a déjà rapporté, ou si le plafond du jour
-- est atteint). Seule cette fonction et commun.acheter écrivent le journal.
create function commun.crediter(p_compte uuid, p_app text, p_evenement text, p_cle text, p_xp integer,
                                p_par text, p_motif text default null, p_enseignant uuid default null)
returns integer language plpgsql volatile set search_path = '' as $$
declare v integer := p_xp; deja integer;
begin
  if p_compte is null or v is null or v <= 0 then return 0; end if;
  if p_par in ('application', 'page', 'seance') then
    -- Le plafond du jour, par application (hors hauts faits et attributions).
    select coalesce(sum(j.xp), 0) into deja from commun.xp_journal j
     where j.compte_id = p_compte and j.application = p_app and j.par in ('application', 'page', 'seance')
       and j.cree_le >= date_trunc('day', now(), 'Indian/Mayotte');
    v := least(v, greatest(0, (select a.plafond_xp_jour from commun.applications a where a.id = p_app) - deja));
    if v <= 0 then return 0; end if;
  end if;
  insert into commun.xp_journal (compte_id, application, evenement, cle, xp, motif, enseignant_id, par)
  values (p_compte, p_app, p_evenement, p_cle, v, p_motif, p_enseignant, p_par)
  on conflict (compte_id, application, cle) where cle is not null do nothing;
  if not found then return 0; end if;
  update commun.comptes c set xp = c.xp + v, credits = c.credits + v, vu_le = now() where c.id = p_compte;
  return v;
end $$;

-- Un événement d'une application : l'XP de son barème, une fois par clé.
create function commun.gagner_xp(p_compte uuid, p_app text, p_evenement text, p_cle text, p_par text)
returns integer language plpgsql volatile set search_path = '' as $$
declare b commun.baremes;
begin
  select x.* into b from commun.baremes x join commun.applications a on a.id = x.application and a.active
   where x.application = p_app and x.evenement = p_evenement;
  if b.application is null then return 0; end if;
  if b.activite_connue and not exists (select 1 from commun.activites t where t.application = p_app and t.cle = p_cle
                                         and t.evenement = p_evenement and t.actif) then
    return 0;
  end if;
  return commun.crediter(p_compte, p_app, p_evenement, p_cle, b.xp, p_par);
end $$;

-- Accorde des hauts faits à un compte, débloque leurs récompenses et
-- rapporte leur XP. p_par : application, reprise, page ou enseignant.
-- Seuls les hauts faits actifs, de l'application donnée et du bon genre
-- d'accord, sont accordés ; les autres identifiants sont ignorés. Renvoie
-- les nouveautés : {"hauts_faits": [...], "elements": [...], "credits": n}.
create function commun.accorder(p_compte uuid, p_app text, p_ids text[], p_par text)
returns jsonb language plpgsql volatile set search_path = '' as $$
declare r jsonb; h record; gain integer := 0; nouveaux text[];
begin
  if p_compte is null or p_ids is null or cardinality(p_ids) = 0 then
    return jsonb_build_object('hauts_faits', '[]'::jsonb, 'elements', '[]'::jsonb, 'credits', 0);
  end if;
  with n as (
    insert into commun.hauts_faits_gagnes (compte_id, application, haut_fait, par)
    select p_compte, x.application, x.id, p_par
      from commun.hauts_faits x
      join commun.applications a on a.id = x.application and a.active
     where x.application = p_app and x.id = any(p_ids[1:100]) and x.actif
       and x.accord = case p_par when 'enseignant' then 'enseignant' when 'page' then 'page' when 'seance' then 'seance' else 'serveur' end
    on conflict do nothing
    returning haut_fait
  )
  select coalesce(array_agg(n.haut_fait), '{}'::text[]) into nouveaux from n;
  if cardinality(nouveaux) = 0 then
    return jsonb_build_object('hauts_faits', '[]'::jsonb, 'elements', '[]'::jsonb, 'credits', 0);
  end if;
  insert into commun.elements_debloques (compte_id, element_id, origine)
  select distinct p_compte, r.element_id, 'haut_fait'
    from commun.recompenses r where r.application = p_app and r.haut_fait = any(nouveaux)
  on conflict do nothing;
  for h in select x.id, x.xp from commun.hauts_faits x where x.application = p_app and x.id = any(nouveaux) loop
    gain := gain + commun.crediter(p_compte, p_app, 'haut_fait', 'hf:' || h.id, h.xp, 'haut_fait');
  end loop;
  select jsonb_build_object(
    'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', x.application, 'id', x.id, 'nom', x.nom))
                               from commun.hauts_faits x where x.application = p_app and x.id = any(nouveaux)), '[]'::jsonb),
    'elements', coalesce((select jsonb_agg(distinct jsonb_build_object('id', e.id, 'nom', e.nom))
                            from commun.recompenses r join commun.elements e on e.id = r.element_id
                           where r.application = p_app and r.haut_fait = any(nouveaux)), '[]'::jsonb),
    'credits', gain)
  into r;
  update commun.comptes c set vu_le = now() where c.id = p_compte;
  return r;
end $$;

-- Les hauts faits que la progression déjà enregistrée dans une application
-- permet d'accorder (son connecteur fn_hauts_faits), ou une liste vide.
create function commun.reprise_ids(p_app text, p_eleve uuid)
returns text[] language plpgsql volatile set search_path = '' as $$
declare f regprocedure; v text[];
begin
  select a.fn_hauts_faits into f from commun.applications a where a.id = p_app and a.active;
  if f is null then return '{}'::text[]; end if;
  begin
    execute format('select %s($1)', f::oid::regproc) into v using p_eleve;
  exception when others then
    raise warning 'commun.reprise_ids : le connecteur de % a échoué (%)', p_app, sqlerrm;
  end;
  return coalesce(v, '{}'::text[]);
end $$;

-- Le compte commun relié au compte d'une application rattachée. S'il
-- n'existe pas, il est créé (pseudo du compte de l'application, provisoire si
-- l'application le demande) et relié ; avec p_reprise, la progression déjà
-- enregistrée est reprise aussitôt. Null si l'application n'a pas ce compte.
create function commun.compte_par_eleve_app(p_app text, p_eleve uuid, p_reprise boolean default true)
returns uuid language plpgsql volatile set search_path = '' as $$
declare a commun.applications; v uuid; v_pseudo text;
begin
  select l.compte_id into v from commun.liens l where l.application = p_app and l.eleve_app_id = p_eleve;
  if v is not null then return v; end if;
  select * into a from commun.applications x where x.id = p_app and x.active and x.mode = 'rattachee';
  if a.id is null or a.fn_par_id is null then return null; end if;
  execute format('select t.pseudo from %s($1) t limit 1', a.fn_par_id::oid::regproc) into v_pseudo using p_eleve;
  if v_pseudo is null then return null; end if;
  v := commun.creer_compte(coalesce(commun.nettoyer_pseudo(v_pseudo), 'Élève'), p_app, a.pseudo_a_confirmer);
  insert into commun.liens (application, eleve_app_id, compte_id) values (p_app, p_eleve, v);
  if p_reprise then
    perform commun.accorder(v, p_app, commun.reprise_ids(p_app, p_eleve), 'reprise');
  end if;
  return v;
end $$;

-- Le compte commun qu'ouvre un code, quelle que soit l'application qui l'a
-- donné : d'abord les codes du compte commun, puis les connecteurs des
-- applications rattachées. Null pour un code inconnu.
create function commun.compte_par_code(p_code text)
returns uuid language plpgsql volatile set search_path = '' as $$
declare c text := commun.normaliser_code(p_code); a record; v_eleve uuid; v uuid;
begin
  if c !~ '^[A-Z]{8,32}[0-9]{3,4}$' then return null; end if;
  select x.compte_id into v from commun.codes x where x.code = c;
  if v is not null then return v; end if;
  for a in select x.id, x.fn_par_code from commun.applications x
            where x.active and x.mode = 'rattachee' and x.fn_par_code is not null order by x.id loop
    -- Un connecteur en panne ne bloque pas les autres applications : il est
    -- sauté, et l'erreur part dans le journal de la base (avertissement).
    begin
      execute format('select t.eleve_id from %s($1) t limit 1', a.fn_par_code::oid::regproc) into v_eleve using c;
    exception when others then
      raise warning 'commun.compte_par_code : le connecteur de % a échoué (%)', a.id, sqlerrm;
      v_eleve := null;
    end;
    if v_eleve is not null then
      return commun.compte_par_eleve_app(a.id, v_eleve);
    end if;
  end loop;
  return null;
end $$;

-- L'application rattachée signale une visite de son élève : le compte
-- commun relié, s'il existe, reste vivant (ménage des 12 mois).
create function commun.visite_app(p_app text, p_eleve uuid)
returns void language sql volatile set search_path = '' as $$
  update commun.comptes c set vu_le = now()
    from commun.liens l
   where l.application = p_app and l.eleve_app_id = p_eleve and c.id = l.compte_id
     and c.vu_le < now() - interval '10 minutes'
$$;

-- L'application rattachée accorde des hauts faits à son élève (et, au
-- premier lien, ceux de sa progression déjà enregistrée), et lui fait gagner
-- l'XP de ses événements (p_evenements : [{"evenement": …, "cle": …}]).
-- Renvoie les nouveautés, pour que sa page les annonce.
create function commun.accorder_app(p_app text, p_eleve uuid, p_ids text[], p_evenements jsonb default null)
returns jsonb language plpgsql volatile set search_path = '' as $$
declare v uuid := commun.compte_par_eleve_app(p_app, p_eleve, false); r jsonb; e jsonb; gain integer := 0;
begin
  if v is null then return null; end if;
  r := commun.accorder(v, p_app, coalesce(p_ids, '{}'::text[]) || commun.reprise_ids(p_app, p_eleve), 'application');
  if jsonb_typeof(p_evenements) = 'array' then
    for e in select * from jsonb_array_elements(p_evenements) limit 50 loop
      gain := gain + commun.gagner_xp(v, p_app, left(e ->> 'evenement', 30), left(e ->> 'cle', 80), 'application');
    end loop;
  end if;
  return jsonb_set(r, '{credits}', to_jsonb((r ->> 'credits')::integer + gain));
end $$;

-- Vérifie un avatar (la description du moteur d'avatars) pour un compte.
-- Renvoie l'avatar propre, ou null. L'identité et les tenues sont libres pour
-- tout avatar : seule leur forme est vérifiée (un identifiant court, une
-- couleur), et une valeur que le moteur ne connaît pas n'est pas dessinée.
-- Un objet ou un compagnon doit être libre, gagné ou acheté par ce compte.
create function commun.verifier_avatar(p_compte uuid, p_avatar jsonb)
returns jsonb language plpgsql stable set search_path = '' as $$
declare k text; v jsonb;
begin
  if p_avatar is null or jsonb_typeof(p_avatar) <> 'object' or octet_length(p_avatar::text) > 600
     or (p_avatar ->> 'v') is distinct from '1'
     or exists (select 1 from jsonb_object_keys(p_avatar) x
                where x not in ('v', 'lignee', 'teint', 'corps', 'coiffure', 'cheveux', 'haut', 'bas', 'chaussures',
                                'objets', 'fauteuil', 'compagnon', 'couleurs')) then
    return null;
  end if;
  -- L'identité et les tenues : un identifiant court (ou, pour les cheveux, une couleur).
  for k, v in select * from jsonb_each(p_avatar - array['v', 'teint', 'objets', 'fauteuil', 'couleurs']) loop
    if jsonb_typeof(v) <> 'string' or (v #>> '{}') !~ '^([a-z0-9_]{1,30}|#[0-9a-fA-F]{6})$' then return null; end if;
  end loop;
  if p_avatar ? 'teint' and ((p_avatar ->> 'teint') !~ '^[1-8]$' or jsonb_typeof(p_avatar -> 'teint') <> 'number') then
    return null;
  end if;
  if p_avatar ? 'fauteuil' and jsonb_typeof(p_avatar -> 'fauteuil') <> 'boolean' then return null; end if;
  if p_avatar ? 'couleurs' then
    if jsonb_typeof(p_avatar -> 'couleurs') <> 'object' then return null; end if;
    for k, v in select * from jsonb_each(p_avatar -> 'couleurs') loop
      if k !~ '^[a-z_]{1,20}$' or jsonb_typeof(v) <> 'string'
         or (v #>> '{}') !~ '^([a-z0-9_]{1,30}|#[0-9a-fA-F]{6})$' then
        return null;
      end if;
    end loop;
  end if;
  -- Les objets : un par emplacement, aucun, ou un objet libre, gagné ou acheté.
  if p_avatar ? 'objets' then
    if jsonb_typeof(p_avatar -> 'objets') <> 'object' then return null; end if;
    for k, v in select * from jsonb_each(p_avatar -> 'objets') loop
      if jsonb_typeof(v) <> 'string'
         or not exists (select 1 from commun.emplacements m where m.id = k and m.genre = 'objet') then
        return null;
      end if;
      continue when (v #>> '{}') = 'aucun';
      if not exists (select 1 from commun.elements x
                      where x.id = k || ':' || (v #>> '{}')
                        and ((x.acces = 'libre' and x.actif)
                             or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
        return null;
      end if;
    end loop;
  end if;
  -- Le compagnon : aucun, ou un compagnon libre (le margouillat), gagné ou offert.
  if p_avatar ? 'compagnon' and (p_avatar ->> 'compagnon') is distinct from 'aucun' then
    if jsonb_typeof(p_avatar -> 'compagnon') <> 'string'
       or not exists (select 1 from commun.elements x
                       where x.id = 'compagnon:' || (p_avatar ->> 'compagnon')
                         and ((x.acces = 'libre' and x.actif)
                              or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
      return null;
    end if;
  end if;
  return p_avatar;
end $$;

-- La fiche d'un compte, pour l'élève lui-même ou elle-même : pseudo, avatar,
-- ses codes, ses applications, ses hauts faits, ses éléments, son solde de
-- crédits et son journal (les 100 dernières lignes). Jamais le total d'XP.
create function commun.fiche(p_compte uuid)
returns jsonb language plpgsql stable set search_path = '' as $$
declare c commun.comptes; codes jsonb := '[]'::jsonb; l record; v_code text;
begin
  select * into c from commun.comptes x where x.id = p_compte;
  if c.id is null then return null; end if;
  select coalesce(jsonb_agg(jsonb_build_object('application', x.application, 'code_affiche', x.code_affiche, 'principal', x.principal)
                            order by x.principal desc, x.cree_le), '[]'::jsonb)
    into codes from commun.codes x where x.compte_id = p_compte;
  for l in select li.application, li.eleve_app_id, a.fn_par_id
             from commun.liens li join commun.applications a on a.id = li.application
            where li.compte_id = p_compte and a.fn_par_id is not null order by li.depuis loop
    v_code := null;
    begin
      execute format('select t.code_affiche from %s($1) t limit 1', l.fn_par_id::oid::regproc) into v_code using l.eleve_app_id;
    exception when others then
      raise warning 'commun.fiche : le connecteur de % a échoué (%)', l.application, sqlerrm;
    end;
    if v_code is not null then
      codes := codes || jsonb_build_array(jsonb_build_object('application', l.application, 'code_affiche', v_code, 'principal', false));
    end if;
  end loop;
  return jsonb_build_object(
    'pseudo', c.pseudo,
    'pseudo_provisoire', c.pseudo_provisoire,
    'avatar', c.avatar,
    'credits', c.credits,
    'codes', codes,
    'applications', coalesce((select jsonb_agg(distinct li.application) from commun.liens li where li.compte_id = p_compte), '[]'::jsonb),
    'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'nom', h.nom,
                                                                 'description', h.description, 'gagne_le', g.gagne_le)
                                              order by g.gagne_le)
                               from commun.hauts_faits_gagnes g
                               join commun.hauts_faits h on h.application = g.application and h.id = g.haut_fait
                              where g.compte_id = p_compte), '[]'::jsonb),
    'elements', coalesce((select jsonb_agg(d.element_id order by d.depuis) from commun.elements_debloques d where d.compte_id = p_compte), '[]'::jsonb),
    'trophees', coalesce((select jsonb_agg(jsonb_build_object('element', d.element_id, 'origine', d.origine, 'depuis', d.depuis) order by d.depuis)
                            from commun.elements_debloques d where d.compte_id = p_compte and d.origine <> 'achat'), '[]'::jsonb),
    'journal', coalesce((select jsonb_agg(jsonb_build_object('le', j.cree_le, 'application', j.application, 'evenement', j.evenement,
                                                            'nom', coalesce(t.nom, b.nom), 'credits', j.xp, 'motif', j.motif) order by j.cree_le desc)
                           from (select * from commun.xp_journal x where x.compte_id = p_compte order by x.cree_le desc limit 100) j
                           left join commun.baremes b on b.application = j.application and b.evenement = j.evenement
                           left join commun.activites t on t.application = j.application and t.cle = j.cle), '[]'::jsonb),
    'cree_le', c.cree_le);
end $$;

-- Fusionne deux comptes : p_absorber rejoint p_garder. Rien n'est perdu : les
-- liens, les codes (qui restent valables), les hauts faits, les éléments et le
-- journal passent sur le compte gardé ; une activité comptée deux fois ne
-- l'est plus qu'une ; l'XP et les crédits sont recalculés depuis le journal.
create function commun.fusionner(p_garder uuid, p_absorber uuid)
returns void language plpgsql volatile set search_path = '' as $$
declare a record;
begin
  if p_garder is null or p_absorber is null or p_garder = p_absorber then return; end if;
  for a in select x.fn_fusion from commun.applications x where x.mode = 'native' and x.fn_fusion is not null loop
    execute format('select %s($1, $2)', a.fn_fusion::oid::regproc) using p_garder, p_absorber;
  end loop;
  update commun.liens set compte_id = p_garder where compte_id = p_absorber;
  update commun.codes set compte_id = p_garder, principal = false where compte_id = p_absorber;
  insert into commun.hauts_faits_gagnes (compte_id, application, haut_fait, gagne_le, par)
  select p_garder, g.application, g.haut_fait, g.gagne_le, g.par from commun.hauts_faits_gagnes g where g.compte_id = p_absorber
  on conflict (compte_id, application, haut_fait) do update set gagne_le = least(commun.hauts_faits_gagnes.gagne_le, excluded.gagne_le);
  insert into commun.elements_debloques (compte_id, element_id, origine, depuis)
  select p_garder, d.element_id, d.origine, d.depuis from commun.elements_debloques d where d.compte_id = p_absorber
  on conflict (compte_id, element_id) do update set depuis = least(commun.elements_debloques.depuis, excluded.depuis);
  update commun.xp_journal j set compte_id = p_garder
   where j.compte_id = p_absorber
     and (j.cle is null or not exists (select 1 from commun.xp_journal k where k.compte_id = p_garder
                                         and k.application = j.application and k.cle = j.cle));
  delete from commun.comptes where id = p_absorber;
  update commun.comptes c set
    xp = coalesce((select sum(j.xp) from commun.xp_journal j where j.compte_id = p_garder and j.xp > 0), 0),
    credits = greatest(0, coalesce((select sum(j.xp) from commun.xp_journal j where j.compte_id = p_garder), 0)),
    vu_le = now()
  where c.id = p_garder;
end $$;

-- Le ménage, au plus une fois par heure : les sessions expirées, et les
-- comptes sans visite depuis 12 mois (avec tout ce qui leur appartient).
create function commun.menage_si_besoin()
returns void language plpgsql volatile set search_path = '' as $$
begin
  update commun.menage set fait_le = now() where fait_le < now() - interval '1 hour';
  if not found then return; end if;
  delete from commun.sessions s
   where (s.garde_jours = 1 and s.cree_le < now() - interval '1 day')
      or (s.garde_jours = 30 and s.vu_le < now() - interval '30 days');
  delete from commun.comptes c where c.vu_le < now() - interval '12 months';
end $$;

revoke all on function commun.normaliser_code(text), commun.nettoyer_texte(text, integer, integer), commun.nettoyer_pseudo(text),
  commun.nouveau_code(text), commun.ouvrir_session(uuid, integer), commun.compte_par_jeton(uuid),
  commun.creer_compte(text, text, boolean), commun.crediter(uuid, text, text, text, integer, text, text, uuid),
  commun.gagner_xp(uuid, text, text, text, text), commun.accorder(uuid, text, text[], text), commun.reprise_ids(text, uuid),
  commun.compte_par_eleve_app(text, uuid, boolean), commun.compte_par_code(text), commun.visite_app(text, uuid),
  commun.accorder_app(text, uuid, text[], jsonb), commun.verifier_avatar(uuid, jsonb), commun.fiche(uuid),
  commun.fusionner(uuid, uuid), commun.menage_si_besoin()
  from public, anon, authenticated;

comment on function commun.normaliser_code(text) is 'Commun, interne. La forme canonique d''un code : majuscules, accents et séparateurs retirés (spécification des codes, § 1.2).';
comment on function commun.nettoyer_texte(text, integer, integer) is 'Commun, interne. Un texte de p_min à p_max caractères, espaces réduits, sans caractère de contrôle ni invisible ; sinon null.';
comment on function commun.nettoyer_pseudo(text) is 'Commun, interne. Un prénom ou un pseudo de 2 à 24 caractères (commun.nettoyer_texte) ; sinon null.';
comment on function commun.nouveau_code(text) is 'Commun, interne. Un code neuf de 2 mots et 3 chiffres, tiré sans biais dans la liste de mots d''une application, libre dans commun.codes.';
comment on function commun.ouvrir_session(uuid, integer) is 'Commun, interne. Un nouveau jeton de session (1 ou 30 jours) ; 5 jetons au plus par compte, le plus ancien part.';
comment on function commun.compte_par_jeton(uuid) is 'Commun, interne. Le compte d''un jeton encore valable, sinon null ; note l''usage du jeton et la visite.';
comment on function commun.creer_compte(text, text, boolean) is 'Commun, interne. Crée un compte commun avec un pseudo déjà nettoyé, son application d''origine, et un pseudo provisoire ou non.';
comment on function commun.crediter(uuid, text, text, text, integer, text, text, uuid) is 'Commun, interne. Écrit un gain au journal de l''XP (une fois par clé, dans le plafond du jour pour les événements) et augmente l''XP et les crédits ; renvoie l''XP gagnée.';
comment on function commun.gagner_xp(uuid, text, text, text, text) is 'Commun, interne. L''XP d''un événement d''après le barème, une fois par clé ; une page ne peut déclarer qu''une activité inscrite.';
comment on function commun.accorder(uuid, text, text[], text) is 'Commun, interne. Accorde des hauts faits (selon leur genre d''accord), débloque leurs récompenses, rapporte leur XP, et renvoie les nouveautés.';
comment on function commun.reprise_ids(text, uuid) is 'Commun, interne. Les hauts faits que la progression déjà enregistrée dans une application permet d''accorder (connecteur fn_hauts_faits).';
comment on function commun.compte_par_eleve_app(text, uuid, boolean) is 'Commun, interne. Le compte commun relié au compte d''une application rattachée ; le crée et le relie s''il manque, et reprend alors la progression déjà enregistrée (p_reprise).';
comment on function commun.compte_par_code(text) is 'Commun, interne. Le compte commun qu''ouvre un code, né sur le site, dans une application native ou dans une application rattachée (par son connecteur) ; null si inconnu.';
comment on function commun.visite_app(text, uuid) is 'Commun, interne. Appelée par une application rattachée quand son élève entre : le compte commun relié reste vivant.';
comment on function commun.accorder_app(text, uuid, text[], jsonb) is 'Commun, interne. Appelée par une fonction d''une application rattachée, après sa propre vérification : hauts faits, reprise au premier lien, et XP de ses événements.';
comment on function commun.verifier_avatar(uuid, jsonb) is 'Commun, interne. L''avatar (description du moteur d''avatars, 600 octets au plus) si ses clés sont connues, ses valeurs bien formées, et chaque objet et le compagnon libres ou débloqués pour ce compte ; sinon null. Aucune vérification de lignée ni de genre.';
comment on function commun.fiche(uuid) is 'Commun, interne. La fiche d''un compte pour l''élève : pseudo, avatar, codes, applications, hauts faits (avec leur nom, secrets gagnés compris), éléments, trophées, solde de crédits et journal ; jamais le total d''XP.';
comment on function commun.fusionner(uuid, uuid) is 'Commun, interne. Réunit deux comptes de la même personne : tout passe sur le compte gardé, les codes restent valables, une activité n''est comptée qu''une fois.';
comment on function commun.menage_si_besoin() is 'Commun, interne. Au plus une fois par heure : efface les sessions expirées et les comptes sans visite depuis 12 mois.';

-- -----------------------------------------------------------------------------
-- E8. Les fonctions d'entrée, appelées par la page élève du site et par les
--    pages des applications : anon seul. Un échec répond { ok: false,
--    message }, jamais par une exception.
-- -----------------------------------------------------------------------------

-- Créer son code sur le site.
create function public.commun_creer(p_pseudo text, p_garde_jours integer default 1)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v_pseudo text := commun.nettoyer_pseudo(p_pseudo); v uuid; n record; j uuid;
begin
  if not commun.essai_permis('commun', 'creation', 60) then
    return jsonb_build_object('ok', false, 'message', 'Trop de comptes créés depuis ce réseau en une heure. Attends un peu.');
  end if;
  if v_pseudo is null then
    return jsonb_build_object('ok', false, 'message', 'Choisis un prénom ou un pseudo de 2 à 24 caractères (jamais ton nom de famille).');
  end if;
  perform commun.menage_si_besoin();
  perform commun.noter_echec('commun', 'creation');
  v := commun.creer_compte(v_pseudo, 'commun');
  select * into n from commun.nouveau_code('commun');
  insert into commun.codes (code, code_affiche, compte_id, application) values (n.code, n.code_affiche, v, 'commun');
  j := commun.ouvrir_session(v, p_garde_jours);
  return jsonb_build_object('ok', true, 'code_affiche', n.code_affiche, 'jeton', j, 'fiche', commun.fiche(v));
end $$;

-- Entrer avec n'importe lequel de ses codes.
create function public.commun_entrer(p_code text, p_garde_jours integer default 1)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid;
begin
  if not commun.essai_permis('commun', 'eleve', 20) then
    return jsonb_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu, ou demande ton code à ton enseignant·e.');
  end if;
  v := commun.compte_par_code(left(coalesce(p_code, ''), 80));
  if v is null then
    perform commun.noter_echec('commun', 'eleve');
    perform pg_sleep(0.3);
    return jsonb_build_object('ok', false, 'message', 'Ce code n''existe pas. Vérifie-le dans ton cahier.');
  end if;
  perform commun.menage_si_besoin();
  return jsonb_build_object('ok', true, 'jeton', commun.ouvrir_session(v, p_garde_jours), 'fiche', commun.fiche(v));
end $$;

-- Reprendre avec son jeton.
create function public.commun_reprise(p_jeton uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton);
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  perform commun.menage_si_besoin();
  return jsonb_build_object('ok', true, 'fiche', commun.fiche(v));
end $$;

-- Le catalogue public : applications, emplacements, éléments (et leurs
-- prix), hauts faits, récompenses et barème. Aucune donnée d'élève.
create function public.commun_catalogue()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'version', 1,
    'applications', coalesce((select jsonb_agg(jsonb_build_object('id', a.id, 'nom', a.nom, 'adresse', a.adresse) order by a.id)
                                from commun.applications a where a.active), '[]'::jsonb),
    'emplacements', (select jsonb_agg(jsonb_build_object('id', m.id, 'nom', m.nom, 'genre', m.genre)
                                      order by m.ordre, m.id) from commun.emplacements m),
    'elements', coalesce((select jsonb_agg(jsonb_build_object('id', e.id, 'emplacement', e.emplacement, 'famille', e.famille, 'nom', e.nom,
                                   'description', e.description, 'acces', e.acces, 'prix', e.prix, 'actif', e.actif)
                                   order by e.emplacement, e.ordre, e.id) from commun.elements e), '[]'::jsonb),
    'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', h.application, 'id', h.id,
                                   'nom', case when h.secret then null else h.nom end,
                                   'description', case when h.secret then null else h.description end,
                                   'indice', h.indice, 'categorie', h.categorie, 'secret', h.secret, 'accord', h.accord,
                                   'xp', h.xp, 'actif', h.actif,
                                   'recompenses', coalesce((select jsonb_agg(r.element_id order by r.element_id) from commun.recompenses r
                                                             where r.application = h.application and r.haut_fait = h.id and not h.secret), '[]'::jsonb))
                                   order by h.application, h.ordre, h.id) from commun.hauts_faits h), '[]'::jsonb),
    'bareme', coalesce((select jsonb_agg(jsonb_build_object('application', b.application, 'evenement', b.evenement, 'nom', b.nom, 'credits', b.xp)
                               order by b.application, b.evenement) from commun.baremes b), '[]'::jsonb))
$$;

-- Porter un avatar.
create function public.commun_porter(p_jeton uuid, p_avatar jsonb)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); a jsonb;
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  if p_avatar is null or octet_length(p_avatar::text) > 600 then
    return jsonb_build_object('ok', false, 'message', 'Cet avatar est trop lourd.');
  end if;
  a := commun.verifier_avatar(v, p_avatar);
  if a is null then
    return jsonb_build_object('ok', false, 'message', 'Un objet ou un compagnon n''est pas encore à toi, ou n''est pas à sa place : ton avatar n''a pas changé.');
  end if;
  update commun.comptes c set avatar = a where c.id = v;
  return jsonb_build_object('ok', true, 'avatar', a);
end $$;

-- Acheter une apparence avec ses crédits. Un achat ne se rembourse pas, et
-- ce qui est acheté ne se perd jamais.
create function public.commun_acheter(p_jeton uuid, p_element text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); e commun.elements; reste integer;
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  select * into e from commun.elements x where x.id = left(p_element, 62) and x.acces = 'credits' and x.actif;
  if e.id is null then
    return jsonb_build_object('ok', false, 'message', 'Cet élément ne s''achète pas.');
  end if;
  if exists (select 1 from commun.elements_debloques d where d.compte_id = v and d.element_id = e.id) then
    return jsonb_build_object('ok', false, 'message', 'Tu l''as déjà.');
  end if;
  update commun.comptes c set credits = c.credits - e.prix where c.id = v and c.credits >= e.prix returning c.credits into reste;
  if reste is null then
    return jsonb_build_object('ok', false, 'message', 'Pas encore assez de crédits pour celui-ci.');
  end if;
  insert into commun.elements_debloques (compte_id, element_id, origine) values (v, e.id, 'achat');
  insert into commun.xp_journal (compte_id, application, evenement, cle, xp, par)
  values (v, 'commun', 'achat', 'achat:' || e.id, -e.prix, 'achat');
  return jsonb_build_object('ok', true, 'element', e.id, 'credits', reste);
end $$;

-- Changer de prénom ou de pseudo (et confirmer un pseudo provisoire).
create function public.commun_renommer(p_jeton uuid, p_pseudo text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); p text := commun.nettoyer_pseudo(p_pseudo);
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  if p is null then
    return jsonb_build_object('ok', false, 'message', 'Choisis un prénom ou un pseudo de 2 à 24 caractères (jamais ton nom de famille).');
  end if;
  update commun.comptes c set pseudo = p, pseudo_provisoire = false where c.id = v;
  return jsonb_build_object('ok', true, 'pseudo', p);
end $$;

-- Réunir un autre de ses codes (d'une autre application) à ce compte.
create function public.commun_lier_code(p_jeton uuid, p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); autre uuid;
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  if not commun.essai_permis('commun', 'eleve', 20) then
    return jsonb_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu.');
  end if;
  autre := commun.compte_par_code(left(coalesce(p_code, ''), 80));
  if autre is null then
    perform commun.noter_echec('commun', 'eleve');
    perform pg_sleep(0.3);
    return jsonb_build_object('ok', false, 'message', 'Ce code n''existe pas. Vérifie-le dans ton cahier.');
  end if;
  if autre = v then
    return jsonb_build_object('ok', true, 'message', 'Ce code ouvre déjà ton compte.', 'fiche', commun.fiche(v));
  end if;
  perform commun.fusionner(v, autre);
  return jsonb_build_object('ok', true, 'message', 'Tes deux codes ouvrent maintenant le même compte, avec tout ce que tu as gagné.', 'fiche', commun.fiche(v));
end $$;

-- Une page sans serveur (feuille de TD, QuizzNSI, calendrier) déclare une
-- activité faite : l'XP de son barème, une fois par activité inscrite.
create function public.commun_evenement_page(p_jeton uuid, p_application text, p_evenement text, p_cle text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); a text := left(p_application, 30); g integer;
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Entre ton code pour garder tes crédits.');
  end if;
  if not exists (select 1 from commun.applications x where x.id = a and x.active and x.accord_par_page) then
    return jsonb_build_object('ok', false, 'message', 'Cette page ne donne pas de crédits.');
  end if;
  g := commun.gagner_xp(v, a, left(p_evenement, 30), left(p_cle, 80), 'page');
  return jsonb_build_object('ok', true, 'credits_gagnes', g,
    'message', case when g > 0 then 'Bien joué : c''est gardé.' else 'C''est déjà gardé (une activité ne compte qu''une fois).' end);
end $$;

-- Une page sans serveur accorde l'un de ses hauts faits de genre « page ».
create function public.commun_haut_fait_page(p_jeton uuid, p_application text, p_haut_fait text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton);
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  if not exists (select 1 from commun.applications a where a.id = left(p_application, 30) and a.active and a.accord_par_page) then
    return jsonb_build_object('ok', false, 'message', 'Cette application n''accorde pas de haut fait depuis sa page.');
  end if;
  return jsonb_build_object('ok', true, 'nouveautes', commun.accorder(v, left(p_application, 30), array[left(p_haut_fait, 40)], 'page'));
end $$;

-- « Ce n'est pas moi » ou « Me déconnecter » : le jeton de cet appareil disparaît.
create function public.commun_quitter(p_jeton uuid)
returns jsonb language sql volatile security definer set search_path = '' as $$
  with d as (delete from commun.sessions s where s.jeton = p_jeton returning 1)
  select jsonb_build_object('ok', true)
$$;

-- Effacer son compte commun (et, si demandé, ses comptes dans les
-- applications qui le permettent). La confirmation est le mot EFFACER.
create function public.commun_effacer_moi(p_jeton uuid, p_confirmation text, p_partout boolean default false)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); l record; restent jsonb := '[]'::jsonb;
begin
  if v is null then
    return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  if coalesce(upper(btrim(p_confirmation)), '') <> 'EFFACER' then
    return jsonb_build_object('ok', false, 'message', 'Écris EFFACER pour confirmer.');
  end if;
  for l in select li.application, li.eleve_app_id, a.fn_effacer, a.nom
             from commun.liens li join commun.applications a on a.id = li.application where li.compte_id = v loop
    if p_partout and l.fn_effacer is not null then
      execute format('select %s($1)', l.fn_effacer::oid::regproc) using l.eleve_app_id;
    else
      restent := restent || to_jsonb(l.nom);
    end if;
  end loop;
  delete from commun.comptes c where c.id = v;
  return jsonb_build_object('ok', true, 'restent', restent,
    'message', case when jsonb_array_length(restent) = 0 then 'Ton compte commun est effacé.'
                    else 'Ton compte commun est effacé. Tes comptes de ces applications restent : efface-les depuis chacune.' end);
end $$;

revoke all on function public.commun_creer(text, integer), public.commun_entrer(text, integer), public.commun_reprise(uuid),
  public.commun_catalogue(), public.commun_porter(uuid, jsonb), public.commun_acheter(uuid, text), public.commun_renommer(uuid, text),
  public.commun_lier_code(uuid, text), public.commun_evenement_page(uuid, text, text, text),
  public.commun_haut_fait_page(uuid, text, text), public.commun_quitter(uuid), public.commun_effacer_moi(uuid, text, boolean)
  from public, anon, authenticated;
grant execute on function public.commun_creer(text, integer), public.commun_entrer(text, integer), public.commun_reprise(uuid),
  public.commun_catalogue(), public.commun_porter(uuid, jsonb), public.commun_acheter(uuid, text), public.commun_renommer(uuid, text),
  public.commun_lier_code(uuid, text), public.commun_evenement_page(uuid, text, text, text),
  public.commun_haut_fait_page(uuid, text, text), public.commun_quitter(uuid), public.commun_effacer_moi(uuid, text, boolean)
  to anon;

comment on function public.commun_creer(text, integer) is 'Compte commun, entrée. Crée un compte avec un prénom ou un pseudo et renvoie son code (2 mots, 3 chiffres), un jeton et la fiche. 60 créations par heure et par réseau.';
comment on function public.commun_entrer(text, integer) is 'Compte commun, entrée. Entre avec un code né sur le site, ou avec le code d''une application branchée (son connecteur) ; renvoie un jeton et la fiche. 20 échecs par heure et par réseau.';
comment on function public.commun_reprise(uuid) is 'Compte commun, entrée. La fiche de l''élève, avec son jeton.';
comment on function public.commun_catalogue() is 'Compte commun, entrée. Le catalogue public des applications, emplacements, éléments, hauts faits et du barème ; aucune donnée d''élève.';
comment on function public.commun_porter(uuid, jsonb) is 'Compte commun, entrée. Change l''avatar porté, après vérification de chaque élément.';
comment on function public.commun_acheter(uuid, text) is 'Compte commun, entrée. Achète une apparence avec ses crédits ; sans remboursement, et jamais perdue.';
comment on function public.commun_renommer(uuid, text) is 'Compte commun, entrée. Change le prénom ou le pseudo du compte commun (et confirme un pseudo provisoire).';
comment on function public.commun_lier_code(uuid, text) is 'Compte commun, entrée. Réunit au compte un autre code de l''élève : les deux comptes fusionnent, rien n''est perdu.';
comment on function public.commun_evenement_page(uuid, text, text, text) is 'Compte commun, entrée. Une page sans serveur déclare une activité inscrite faite (feuille de TD, cours-quiz, mini-jeu) : les crédits du barème, une fois, dans le plafond du jour.';
comment on function public.commun_haut_fait_page(uuid, text, text) is 'Compte commun, entrée. Une page sans serveur (accord_par_page) accorde l''un de ses hauts faits de genre page.';
comment on function public.commun_quitter(uuid) is 'Compte commun, entrée. Supprime le jeton de cet appareil (« Ce n''est pas moi », « Me déconnecter »).';
comment on function public.commun_effacer_moi(uuid, text, boolean) is 'Compte commun, entrée. Efface le compte commun, ses hauts faits, son avatar et son journal ; avec p_partout, aussi les comptes des applications qui le permettent.';

-- -----------------------------------------------------------------------------
-- E9. Contrôle : rien d'ouvert à l'API. Sinon, arrêt : rien n'est appliqué.
-- -----------------------------------------------------------------------------
do $$
begin
  if has_schema_privilege('anon', 'commun', 'usage') or has_schema_privilege('authenticated', 'commun', 'usage') then
    raise exception 'Le schéma commun est ouvert à anon ou à authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'commun'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction de commun est appelable par anon ou par authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind in ('r', 'v')
             and (has_table_privilege('anon', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain')
                  or has_table_privilege('authenticated', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain'))) then
    raise exception 'Une table de commun est ouverte à anon ou à authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r' and not c.relrowsecurity) then
    raise exception 'Une table de commun n''a pas la RLS : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%'
             and (has_function_privilege('authenticated', p.oid, 'execute') or not has_function_privilege('anon', p.oid, 'execute')
                  or not p.prosecdef or p.proconfig is null)) then
    raise exception 'Une fonction commun_ n''a pas les bons droits ou son search_path : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.emplacements) <> 9 or not exists (select 1 from commun.elements where id = 'compagnon:margouillat' and acces = 'libre') then
    raise exception 'Les 9 emplacements et le margouillat de départ sont attendus : arrêt, rien n''a été modifié.';
  end if;
  if commun.verifier_avatar(gen_random_uuid(), '{"v": 1, "lignee": "humain", "teint": 5, "corps": "moyenne", "coiffure": "court", "cheveux": "noirs", "haut": "tshirt", "bas": "pantalon", "chaussures": "baskets", "objets": {"tete": "aucun", "visage": "aucun", "cou": "aucun", "dos": "aucun", "main": "aucun", "epaule": "aucun", "pieds": "aucun", "autour": "aucun"}, "fauteuil": false, "compagnon": "margouillat", "couleurs": {"haut": "canard", "bas": "anthracite", "accent": "cyan", "chaussures": "blanches", "yeux": "bruns"}}'::jsonb) is null then
    raise exception 'L''avatar de départ est refusé par commun.verifier_avatar : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.mots where application = 'commun') <> 64 then
    raise exception 'La liste des mots du site doit avoir 64 mots : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- =============================================================================
-- F. L'espace commun des enseignant·e·s et les classes communes (migration 0008)
-- =============================================================================
do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.comptes') is null or to_regclass('commun.xp_journal') is null then
    raise exception 'Le compte commun (0007, version 2) manque : l''appliquer d''abord. Arrêt, rien n''a été modifié.';
  end if;
  if to_regclass('commun.enseignants') is not null or to_regclass('commun.classes') is not null then
    raise exception 'Les tables des enseignant·e·s ou des classes existent déjà : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- F1. Les tables
-- -----------------------------------------------------------------------------
create table commun.enseignants (
  id              uuid primary key default gen_random_uuid(),
  code_empreinte  text not null unique check (code_empreinte ~ '^[0-9a-f]{64}$'),
  nom             text not null check (char_length(nom) between 2 and 40),
  etablissement   text check (char_length(etablissement) between 2 and 80),
  cree_le         timestamptz not null default now(),
  vu_le           timestamptz not null default now()
);
alter table commun.enseignants enable row level security;
revoke all on commun.enseignants from public, anon, authenticated;
comment on table commun.enseignants is
  'Commun. Un espace par enseignant·e, pour toutes les applications : le nom affiché aux élèves, l''établissement (facultatif) et l''empreinte de son code (3 mots et 4 chiffres, montré une seule fois, gardé nulle part en clair). Ouvert à tout·e collègue. Supprimé seulement par l''enseignant·e. Données d''élèves : non.';
comment on column commun.enseignants.id is 'L''identifiant de l''espace, tiré au hasard.';
comment on column commun.enseignants.code_empreinte is 'L''empreinte SHA-256 de la forme canonique du code : on retrouve l''espace à partir du code, jamais le code à partir de l''empreinte.';
comment on column commun.enseignants.nom is 'Le nom affiché aux élèves (« Mme Ali », « M. B. »), choisi par l''enseignant·e.';
comment on column commun.enseignants.etablissement is 'L''établissement, facultatif.';
comment on column commun.enseignants.cree_le is 'La date de création de l''espace.';
comment on column commun.enseignants.vu_le is 'La date de la dernière ouverture de l''espace.';

create table commun.enseignants_liens (
  application        text not null references commun.applications (id),
  enseignant_app_id  uuid not null,
  enseignant_id      uuid not null references commun.enseignants (id) on delete cascade,
  depuis             timestamptz not null default now(),
  primary key (application, enseignant_app_id)
);
create index enseignants_liens_enseignant on commun.enseignants_liens (enseignant_id);
alter table commun.enseignants_liens enable row level security;
revoke all on commun.enseignants_liens from public, anon, authenticated;
comment on table commun.enseignants_liens is
  'Commun. Les espaces enseignant·e·s des applications reliés à chaque espace commun : le code commun ouvre l''espace de chaque application, et l''ancien code de l''application reste valable. Données d''élèves : non.';
comment on column commun.enseignants_liens.application is 'L''application.';
comment on column commun.enseignants_liens.enseignant_app_id is 'L''identifiant de l''espace dans cette application (grand_oral.enseignants.id, gb_profs.id…).';
comment on column commun.enseignants_liens.enseignant_id is 'L''espace commun relié.';
comment on column commun.enseignants_liens.depuis is 'La date du lien.';

create table commun.classes (
  id             uuid primary key default gen_random_uuid(),
  enseignant_id  uuid not null references commun.enseignants (id) on delete cascade,
  nom            text not null check (char_length(nom) between 2 and 40),
  code           text not null unique check (code ~ '^[A-HJ-NP-Z]{4}$'),
  ouverte        boolean not null default true,
  applications   text[] not null default '{}'::text[] check (cardinality(applications) <= 20),
  cree_le        timestamptz not null default now()
);
create index classes_enseignant on commun.classes (enseignant_id);
alter table commun.classes enable row level security;
revoke all on commun.classes from public, anon, authenticated;
comment on table commun.classes is
  'Commun. Les classes communes de chaque enseignant·e : nom, code de classe public (4 lettres, dans le lien et le QR code), inscriptions ouvertes ou fermées, applications de la classe. Aucun plafond du nombre d''élèves. Supprimée seulement par l''enseignant·e ; les comptes des élèves restent. Données d''élèves : non.';
comment on column commun.classes.id is 'L''identifiant de la classe, tiré au hasard.';
comment on column commun.classes.enseignant_id is 'L''espace de l''enseignant·e de la classe.';
comment on column commun.classes.nom is 'Le nom de la classe (« TNSI 2 »).';
comment on column commun.classes.code is 'Le code de classe, public : 4 lettres sans I ni O (spécification des codes, § 1.1). Lien : …/eleve/?classe=CODE.';
comment on column commun.classes.ouverte is 'Vrai si l''on peut encore rejoindre la classe par son lien.';
comment on column commun.classes.applications is 'Les applications de la classe (identifiants de commun.applications) : la page de l''élève montre leurs hauts faits à gagner.';
comment on column commun.classes.cree_le is 'La date de création de la classe.';

create table commun.inscriptions (
  classe_id  uuid not null references commun.classes (id) on delete cascade,
  compte_id  uuid not null references commun.comptes (id) on delete cascade,
  depuis     timestamptz not null default now(),
  primary key (classe_id, compte_id)
);
create index inscriptions_compte on commun.inscriptions (compte_id);
alter table commun.inscriptions enable row level security;
revoke all on commun.inscriptions from public, anon, authenticated;
comment on table commun.inscriptions is
  'Commun. Les élèves de chaque classe commune (un·e élève peut être dans plusieurs classes) : c''est ce qui borne ce que voit un·e élève de ses camarades, et ce que voit l''enseignant·e. Effacée avec la classe ou le compte. Données d''élèves : oui (l''appartenance à une classe).';
comment on column commun.inscriptions.classe_id is 'La classe.';
comment on column commun.inscriptions.compte_id is 'Le compte de l''élève.';
comment on column commun.inscriptions.depuis is 'La date d''arrivée dans la classe.';

create table commun.classes_liens (
  classe_id    uuid not null references commun.classes (id) on delete cascade,
  application  text not null references commun.applications (id),
  reference    text not null check (reference ~ '^[A-Za-z0-9_-]{1,64}$'),
  primary key (classe_id, application, reference)
);
alter table commun.classes_liens enable row level security;
revoke all on commun.classes_liens from public, anon, authenticated;
comment on table commun.classes_liens is
  'Commun. Les classes ou salles des applications rattachées à une classe commune : la page de la classe renvoie vers le tableau de bord de chacune (adresse_prof de l''application, puis #classe=référence). Données d''élèves : non.';
comment on column commun.classes_liens.classe_id is 'La classe commune.';
comment on column commun.classes_liens.application is 'L''application.';
comment on column commun.classes_liens.reference is 'La classe dans l''application : son code (ABC123 pour Gombessa, ABCD pour une salle de Lagon Arena) ou son identifiant.';

alter table commun.applications
  add column fn_prof_par_code regprocedure,
  add column fn_prof_eleves   regprocedure;
comment on column commun.applications.fn_prof_par_code is 'Connecteur facultatif (p_code text) returns table(enseignant_app_id uuid, nom text) : l''espace enseignant·e de l''application qui a ce code (tel que tapé), s''il existe.';
comment on column commun.applications.fn_prof_eleves is 'Connecteur facultatif (p_enseignant_app uuid) returns table(eleve_id uuid, pseudo text, classe text) : les élèves des classes de cet espace, dans l''application.';

alter table commun.xp_journal
  add constraint xp_journal_enseignant_fkey foreign key (enseignant_id) references commun.enseignants (id) on delete set null;

-- -----------------------------------------------------------------------------
-- F2. Les fonctions internes : aucun droit pour personne
-- -----------------------------------------------------------------------------

-- Un code d'enseignant·e neuf : 3 mots et 4 chiffres de la liste du site.
create function commun.nouveau_code_enseignant(out code text, out code_affiche text)
language plpgsql volatile set search_path = '' as $$
declare b bytea; v integer; w text[]; d text;
begin
  loop
    b := extensions.gen_random_bytes(5);
    v := get_byte(b, 3) * 256 + get_byte(b, 4);
    continue when v >= 60000;
    select array_agg(m.mot order by k.i) into w
      from generate_series(0, 2) k(i) join commun.mots m on m.application = 'commun' and m.rang = get_byte(b, k.i) % 64;
    d := lpad((v % 10000)::text, 4, '0');
    code := w[1] || w[2] || w[3] || d;
    code_affiche := w[1] || '-' || w[2] || '-' || w[3] || '-' || d;
    exit when not exists (select 1 from commun.enseignants e
                           where e.code_empreinte = encode(sha256(convert_to(nouveau_code_enseignant.code, 'UTF8')), 'hex'));
  end loop;
end $$;

create function commun.empreinte_enseignant(p_code text)
returns text language sql immutable set search_path = '' as $$
  select encode(sha256(convert_to(commun.normaliser_code(p_code), 'UTF8')), 'hex')
$$;

-- Un code de classe neuf : 4 lettres sans I ni O, tirées sans biais.
create function commun.nouveau_code_classe()
returns text language plpgsql volatile set search_path = '' as $$
declare lettres constant text := 'ABCDEFGHJKLMNPQRSTUVWXYZ'; b bytea; c text; i integer;
begin
  loop
    c := '';
    while char_length(c) < 4 loop
      b := extensions.gen_random_bytes(1);
      i := get_byte(b, 0);
      continue when i >= 240;
      c := c || substr(lettres, 1 + i % 24, 1);
    end loop;
    exit when not exists (select 1 from commun.classes x where x.code = c);
  end loop;
  return c;
end $$;

-- L'espace commun qu'ouvre un code : le code commun, sinon le code d'un
-- espace d'application (par son connecteur), qui est alors relié (et l'espace
-- commun créé, au nom de l'espace de l'application). Null si inconnu.
create function commun.enseignant_par_code(p_code text)
returns uuid language plpgsql volatile set search_path = '' as $$
declare v uuid; a record; v_app uuid; v_nom text;
begin
  select e.id into v from commun.enseignants e where e.code_empreinte = commun.empreinte_enseignant(p_code);
  if v is not null then return v; end if;
  for a in select x.id, x.fn_prof_par_code from commun.applications x
            where x.active and x.fn_prof_par_code is not null order by x.id loop
    begin
      execute format('select t.enseignant_app_id, t.nom from %s($1) t limit 1', a.fn_prof_par_code::oid::regproc)
        into v_app, v_nom using left(coalesce(p_code, ''), 80);
    exception when others then
      raise warning 'commun.enseignant_par_code : le connecteur de % a échoué (%)', a.id, sqlerrm;
      v_app := null;
    end;
    if v_app is not null then
      select l.enseignant_id into v from commun.enseignants_liens l where l.application = a.id and l.enseignant_app_id = v_app;
      if v is null then
        -- Un espace commun sans code commun (empreinte au hasard) : l'ancien
        -- code de l'application l'ouvre ; « Nouveau code » en donne un.
        insert into commun.enseignants (code_empreinte, nom)
        values (encode(extensions.gen_random_bytes(32), 'hex'), coalesce(commun.nettoyer_texte(v_nom, 2, 40), 'Enseignant·e'))
        returning id into v;
        insert into commun.enseignants_liens (application, enseignant_app_id, enseignant_id) values (a.id, v_app, v);
      end if;
      return v;
    end if;
  end loop;
  return null;
end $$;

-- Vérifie un code d'enseignant·e avec le compteur d'essais (10 échecs par
-- heure et par réseau). Renvoie l'espace, ou null et un message.
create function commun.verifier_enseignant(p_code text, out prof uuid, out message text)
language plpgsql volatile set search_path = '' as $$
begin
  if not commun.essai_permis('commun', 'enseignant', 10) then
    message := 'Trop d''essais depuis ce réseau. Attends la fin de l''heure.';
    return;
  end if;
  prof := commun.enseignant_par_code(p_code);
  if prof is null then
    perform commun.noter_echec('commun', 'enseignant');
    perform pg_sleep(0.3);
    message := 'Ce code d''enseignant·e n''existe pas.';
    return;
  end if;
  update commun.enseignants e set vu_le = now() where e.id = prof;
end $$;

-- Les élèves des espaces d'application reliés à un espace commun, avec leur
-- compte commun s'il existe (applications rattachées).
create function commun.eleves_de(p_prof uuid)
returns table (application text, eleve_app_id uuid, pseudo text, classe text, compte_id uuid)
language plpgsql volatile set search_path = '' as $$
declare l record;
begin
  for l in select li.application, li.enseignant_app_id, a.fn_prof_eleves
             from commun.enseignants_liens li join commun.applications a on a.id = li.application
            where li.enseignant_id = p_prof and a.active and a.fn_prof_eleves is not null loop
    begin
      return query execute format(
        'select $1::text, t.eleve_id, t.pseudo, t.classe, (select k.compte_id from commun.liens k where k.application = $1 and k.eleve_app_id = t.eleve_id)
           from %s($2) t', l.fn_prof_eleves::oid::regproc)
        using l.application, l.enseignant_app_id;
    exception when others then
      raise warning 'commun.eleves_de : le connecteur de % a échoué (%)', l.application, sqlerrm;
    end;
  end loop;
end $$;

-- Vrai si la classe est à cet·te enseignant·e.
create function commun.classe_du_prof(p_prof uuid, p_classe uuid)
returns boolean language sql stable set search_path = '' as $$
  select exists (select 1 from commun.classes c where c.id = p_classe and c.enseignant_id = p_prof)
$$;

-- Vrai si l'élève est dans une classe commune de cet·te enseignant·e, ou
-- dans une classe d'un de ses espaces d'application reliés.
create function commun.eleve_visible(p_prof uuid, p_compte uuid)
returns boolean language plpgsql volatile set search_path = '' as $$
begin
  if p_compte is null then return false; end if;
  if exists (select 1 from commun.inscriptions i join commun.classes c on c.id = i.classe_id
              where i.compte_id = p_compte and c.enseignant_id = p_prof) then
    return true;
  end if;
  return exists (select 1 from commun.eleves_de(p_prof) x where x.compte_id = p_compte);
end $$;

revoke all on function commun.nouveau_code_enseignant(), commun.empreinte_enseignant(text), commun.nouveau_code_classe(),
  commun.enseignant_par_code(text), commun.verifier_enseignant(text), commun.eleves_de(uuid),
  commun.classe_du_prof(uuid, uuid), commun.eleve_visible(uuid, uuid) from public, anon, authenticated;
comment on function commun.nouveau_code_enseignant() is 'Commun, interne. Un code d''enseignant·e neuf : 3 mots de la liste du site et 4 chiffres, tirés sans biais, dont l''empreinte est libre.';
comment on function commun.empreinte_enseignant(text) is 'Commun, interne. L''empreinte SHA-256 de la forme canonique d''un code d''enseignant·e.';
comment on function commun.nouveau_code_classe() is 'Commun, interne. Un code de classe neuf : 4 lettres sans I ni O, tirées sans biais, libre.';
comment on function commun.enseignant_par_code(text) is 'Commun, interne. L''espace commun qu''ouvre un code : le code commun, ou celui d''un espace d''application relié (créé et relié à la première ouverture).';
comment on function commun.verifier_enseignant(text) is 'Commun, interne. Vérifie un code d''enseignant·e avec le compteur d''essais (10 échecs par heure et par réseau).';
comment on function commun.eleves_de(uuid) is 'Commun, interne. Les élèves des classes des espaces d''application reliés à un espace commun, avec leur compte commun s''il existe.';
comment on function commun.classe_du_prof(uuid, uuid) is 'Commun, interne. Vrai si la classe commune appartient à cet·te enseignant·e.';
comment on function commun.eleve_visible(uuid, uuid) is 'Commun, interne. Vrai si l''élève est dans une classe commune de cet·te enseignant·e ou dans une classe d''un de ses espaces d''application reliés.';

-- -----------------------------------------------------------------------------
-- F3. Les fonctions d'entrée de l'enseignant·e : anon seul
-- -----------------------------------------------------------------------------

create function public.commun_prof_creer_espace(p_nom text, p_etablissement text default null)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v_nom text := commun.nettoyer_texte(p_nom, 2, 40);
        v_etab text := commun.nettoyer_texte(p_etablissement, 2, 80);
        n record;
begin
  if not commun.essai_permis('commun', 'creation', 60) then
    return jsonb_build_object('ok', false, 'message', 'Trop d''espaces créés depuis ce réseau en une heure. Attends un peu.');
  end if;
  if v_nom is null then
    return jsonb_build_object('ok', false, 'message', 'Donne un nom affiché de 2 à 40 caractères (« Mme Ali », « M. B. »).');
  end if;
  if v_etab is null and nullif(btrim(coalesce(p_etablissement, '')), '') is not null then
    return jsonb_build_object('ok', false, 'message', 'L''établissement a de 2 à 80 caractères.');
  end if;
  perform commun.noter_echec('commun', 'creation');
  select * into n from commun.nouveau_code_enseignant();
  insert into commun.enseignants (code_empreinte, nom, etablissement)
  values (commun.empreinte_enseignant(n.code), v_nom, v_etab);
  return jsonb_build_object('ok', true, 'code_affiche', n.code_affiche,
    'message', 'Voici ton code. Il n''est montré qu''une fois : note-le ou imprime-le.');
end $$;

-- Ouvrir son espace : son nom, ses classes, ses applications reliées.
create function public.commun_prof_ouvrir(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; e commun.enseignants;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into e from commun.enseignants x where x.id = v.prof;
  return jsonb_build_object('ok', true, 'nom', e.nom, 'etablissement', e.etablissement,
    'classes', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'nom', c.nom, 'code', c.code, 'ouverte', c.ouverte,
                                 'applications', to_jsonb(c.applications),
                                 'eleves', (select count(*) from commun.inscriptions i where i.classe_id = c.id)) order by c.nom)
                           from commun.classes c where c.enseignant_id = e.id), '[]'::jsonb),
    'applications', coalesce((select jsonb_agg(jsonb_build_object('id', a.id, 'nom', a.nom, 'adresse_prof', a.adresse_prof) order by a.nom)
                                from commun.applications a
                               where exists (select 1 from commun.enseignants_liens l where l.enseignant_id = e.id and l.application = a.id)), '[]'::jsonb),
    'alarme', commun.echecs_heure('commun') > 200);
end $$;

-- Relier à son espace commun l'espace d'une application (son ancien code),
-- ou réunir deux espaces communs. Rien n'est perdu.
create function public.commun_prof_lier_code(p_code text, p_autre_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; autre uuid;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  autre := commun.enseignant_par_code(p_autre_code);
  if autre is null then
    perform commun.noter_echec('commun', 'enseignant');
    perform pg_sleep(0.3);
    return jsonb_build_object('ok', false, 'message', 'Cet autre code n''existe pas.');
  end if;
  if autre <> v.prof then
    update commun.enseignants_liens set enseignant_id = v.prof where enseignant_id = autre;
    update commun.classes set enseignant_id = v.prof where enseignant_id = autre;
    update commun.xp_journal set enseignant_id = v.prof where enseignant_id = autre;
    delete from commun.enseignants where id = autre;
  end if;
  return jsonb_build_object('ok', true, 'message', 'Ton code commun ouvre aussi cet espace. L''autre code reste valable dans son application.');
end $$;

create function public.commun_prof_creer_classe(p_code text, p_nom text, p_applications text[] default '{}')
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; n text := commun.nettoyer_texte(p_nom, 2, 40); c commun.classes;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if n is null then return jsonb_build_object('ok', false, 'message', 'Donne un nom de classe de 2 à 40 caractères.'); end if;
  insert into commun.classes (enseignant_id, nom, code, applications)
  values (v.prof, n, commun.nouveau_code_classe(),
          coalesce((select array_agg(a.id order by a.id) from commun.applications a where a.id = any(p_applications[1:20])), '{}'::text[]))
  returning * into c;
  return jsonb_build_object('ok', true, 'id', c.id, 'code', c.code,
    'lien', 'https://babash.github.io/Babash-NSI-SNT/eleve/?classe=' || c.code);
end $$;

create function public.commun_prof_modifier_classe(p_code text, p_classe uuid, p_nom text, p_ouverte boolean, p_applications text[])
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; n text := commun.nettoyer_texte(p_nom, 2, 40);
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  if n is null then return jsonb_build_object('ok', false, 'message', 'Donne un nom de classe de 2 à 40 caractères.'); end if;
  update commun.classes c set nom = n, ouverte = coalesce(p_ouverte, c.ouverte),
         applications = coalesce((select array_agg(a.id order by a.id) from commun.applications a where a.id = any(p_applications[1:20])), '{}'::text[])
   where c.id = p_classe;
  return jsonb_build_object('ok', true);
end $$;

create function public.commun_prof_supprimer_classe(p_code text, p_classe uuid, p_confirmation text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  if coalesce(upper(btrim(p_confirmation)), '') <> 'SUPPRIMER' then
    return jsonb_build_object('ok', false, 'message', 'Écris SUPPRIMER pour confirmer.');
  end if;
  delete from commun.classes c where c.id = p_classe;
  return jsonb_build_object('ok', true, 'message', 'La classe est supprimée. Les comptes des élèves restent, avec tout ce qu''ils ont gagné.');
end $$;

-- Relier à une classe commune la classe d'une application (ou retirer ce
-- lien avec p_retirer).
create function public.commun_prof_lier_classe(p_code text, p_classe uuid, p_application text, p_reference text, p_retirer boolean default false)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  if not exists (select 1 from commun.applications a where a.id = left(p_application, 30))
     or coalesce(p_reference, '') !~ '^[A-Za-z0-9_-]{1,64}$' then
    return jsonb_build_object('ok', false, 'message', 'Application ou classe de l''application inconnue.');
  end if;
  if p_retirer then
    delete from commun.classes_liens l where l.classe_id = p_classe and l.application = p_application and l.reference = p_reference;
  else
    insert into commun.classes_liens (classe_id, application, reference) values (p_classe, p_application, p_reference) on conflict do nothing;
  end if;
  return jsonb_build_object('ok', true);
end $$;

-- La page d'une classe : les élèves (pseudo, avatar, codes nés sur le site,
-- hauts faits, XP, crédits, dernière visite) et les tableaux de bord des
-- applications de la classe. Un seul objet JSON (règle P7). Rangé par pseudo.
create function public.commun_prof_classe(p_code text, p_classe uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; c commun.classes;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into c from commun.classes x where x.id = p_classe and x.enseignant_id = v.prof;
  if c.id is null then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  return jsonb_build_object('ok', true,
    'classe', jsonb_build_object('id', c.id, 'nom', c.nom, 'code', c.code, 'ouverte', c.ouverte, 'applications', to_jsonb(c.applications),
      'lien', 'https://babash.github.io/Babash-NSI-SNT/eleve/?classe=' || c.code,
      'tableaux', coalesce((select jsonb_agg(jsonb_build_object('application', a.id, 'nom', a.nom, 'reference', l.reference,
                                     'adresse', case when a.adresse_prof is not null then a.adresse_prof || '#classe=' || l.reference end)
                                     order by a.nom, l.reference)
                              from commun.classes_liens l join commun.applications a on a.id = l.application where l.classe_id = c.id), '[]'::jsonb)),
    'eleves', coalesce((select jsonb_agg(jsonb_build_object(
                 'compte', k.id, 'pseudo', k.pseudo, 'avatar', k.avatar, 'xp', k.xp, 'credits', k.credits, 'vu_le', k.vu_le,
                 'codes', coalesce((select jsonb_agg(x.code_affiche order by x.principal desc) from commun.codes x where x.compte_id = k.id), '[]'::jsonb),
                 'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'gagne_le', g.gagne_le)
                                                           order by g.gagne_le) from commun.hauts_faits_gagnes g where g.compte_id = k.id), '[]'::jsonb))
               order by lower(k.pseudo))
             from commun.inscriptions i join commun.comptes k on k.id = i.compte_id where i.classe_id = c.id), '[]'::jsonb));
end $$;

-- Les élèves des espaces d'application reliés (applications rattachées), et
-- leurs hauts faits de cette application. Aucun total, aucun classement.
create function public.commun_prof_eleves(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  return jsonb_build_object('ok', true, 'eleves', coalesce((
    select jsonb_agg(jsonb_build_object(
             'application', x.application, 'eleve_app_id', x.eleve_app_id, 'pseudo', x.pseudo, 'classe', x.classe, 'compte', x.compte_id,
             'avatar', (select k.avatar from commun.comptes k where k.id = x.compte_id),
             'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'gagne_le', g.gagne_le)
                                                       order by g.gagne_le)
                                        from commun.hauts_faits_gagnes g where g.compte_id = x.compte_id), '[]'::jsonb))
           order by x.application, x.classe, lower(x.pseudo))
      from commun.eleves_de(v.prof) x), '[]'::jsonb));
end $$;

-- Attribuer de l'XP (donc des crédits) à un·e élève de ses classes, avec un
-- motif court, inscrit au journal (1 à 50 par attribution).
create function public.commun_prof_attribuer_xp(p_code text, p_compte uuid, p_xp integer, p_motif text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; m text := commun.nettoyer_texte(p_motif, 3, 80); g integer;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if p_xp is null or p_xp not between 1 and 50 then
    return jsonb_build_object('ok', false, 'message', 'Une attribution va de 1 à 50.');
  end if;
  if m is null then return jsonb_build_object('ok', false, 'message', 'Donne un motif de 3 à 80 caractères.'); end if;
  if not commun.eleve_visible(v.prof, p_compte) then
    return jsonb_build_object('ok', false, 'message', 'Cet·te élève n''est dans aucune de tes classes.');
  end if;
  g := commun.crediter(p_compte, 'commun', 'attribution', null, p_xp, 'enseignant', m, v.prof);
  return jsonb_build_object('ok', true, 'xp', g);
end $$;

-- Le journal de l'XP des élèves d'une classe (500 dernières lignes) : gains,
-- attributions (avec leur motif et leur auteur·e) et achats.
create function public.commun_prof_journal_xp(p_code text, p_classe uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  return jsonb_build_object('ok', true, 'journal', coalesce((
    select jsonb_agg(jsonb_build_object('le', j.cree_le, 'compte', j.compte_id, 'pseudo', k.pseudo, 'application', j.application,
                                        'evenement', j.evenement, 'xp', j.xp, 'motif', j.motif,
                                        'par', (select e.nom from commun.enseignants e where e.id = j.enseignant_id)) order by j.cree_le desc)
      from (select x.* from commun.xp_journal x join commun.inscriptions i on i.compte_id = x.compte_id and i.classe_id = p_classe
             order by x.cree_le desc limit 500) j
      join commun.comptes k on k.id = j.compte_id), '[]'::jsonb));
end $$;

-- Accorder un haut fait de genre « enseignant » (l'entraide, par exemple).
create function public.commun_prof_accorder(p_code text, p_compte uuid, p_application text, p_haut_fait text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.eleve_visible(v.prof, p_compte) then
    return jsonb_build_object('ok', false, 'message', 'Cet·te élève n''est dans aucune de tes classes, ou n''a pas encore de compte commun.');
  end if;
  return jsonb_build_object('ok', true, 'nouveautes', commun.accorder(p_compte, left(p_application, 30), array[left(p_haut_fait, 40)], 'enseignant'));
end $$;

create function public.commun_prof_retirer_eleve(p_code text, p_classe uuid, p_compte uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  delete from commun.inscriptions i where i.classe_id = p_classe and i.compte_id = p_compte;
  return jsonb_build_object('ok', true, 'message', 'L''élève n''est plus dans la classe ; son compte reste.');
end $$;

create function public.commun_prof_renommer_eleve(p_code text, p_compte uuid, p_pseudo text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; p text := commun.nettoyer_pseudo(p_pseudo);
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if p is null then return jsonb_build_object('ok', false, 'message', 'Un prénom ou un pseudo de 2 à 24 caractères.'); end if;
  if not exists (select 1 from commun.inscriptions i join commun.classes c on c.id = i.classe_id
                  where i.compte_id = p_compte and c.enseignant_id = v.prof) then
    return jsonb_build_object('ok', false, 'message', 'Cet·te élève n''est dans aucune de tes classes communes.');
  end if;
  update commun.comptes k set pseudo = p, pseudo_provisoire = false where k.id = p_compte;
  return jsonb_build_object('ok', true, 'pseudo', p);
end $$;

-- Un nouveau code pour un·e élève dont le code est né sur le site (code
-- perdu ou divulgué) : l'ancien cesse de marcher, ses sessions sont fermées.
-- Pour un code d'une application rattachée, c'est l'application qui le donne.
create function public.commun_prof_nouveau_code_eleve(p_code text, p_compte uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; n record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not exists (select 1 from commun.inscriptions i join commun.classes c on c.id = i.classe_id
                  where i.compte_id = p_compte and c.enseignant_id = v.prof) then
    return jsonb_build_object('ok', false, 'message', 'Cet·te élève n''est dans aucune de tes classes communes.');
  end if;
  if not exists (select 1 from commun.codes x where x.compte_id = p_compte and x.application = 'commun') then
    return jsonb_build_object('ok', false, 'message', 'Son code vient d''une application : donne-lui un nouveau code depuis cette application.');
  end if;
  delete from commun.codes x where x.compte_id = p_compte and x.application = 'commun';
  select * into n from commun.nouveau_code('commun');
  insert into commun.codes (code, code_affiche, compte_id, application, principal)
  values (n.code, n.code_affiche, p_compte, 'commun', not exists (select 1 from commun.codes y where y.compte_id = p_compte and y.principal));
  delete from commun.sessions s where s.compte_id = p_compte;
  return jsonb_build_object('ok', true, 'code_affiche', n.code_affiche);
end $$;

create function public.commun_prof_nouveau_code(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; n record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into n from commun.nouveau_code_enseignant();
  update commun.enseignants e set code_empreinte = commun.empreinte_enseignant(n.code) where e.id = v.prof;
  return jsonb_build_object('ok', true, 'code_affiche', n.code_affiche,
    'message', 'Voici ton nouveau code commun ; l''ancien ne marche plus. Les codes de tes applications restent valables.');
end $$;

create function public.commun_prof_debloquer_reseau(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  return jsonb_build_object('ok', true, 'effaces', commun.debloquer_reseau('commun'));
end $$;

create function public.commun_prof_supprimer_espace(p_code text, p_confirmation text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if coalesce(upper(btrim(p_confirmation)), '') <> 'SUPPRIMER' then
    return jsonb_build_object('ok', false, 'message', 'Écris SUPPRIMER pour confirmer.');
  end if;
  delete from commun.enseignants e where e.id = v.prof;
  return jsonb_build_object('ok', true, 'message', 'Ton espace commun et tes classes communes sont supprimés. Les comptes des élèves restent, ainsi que tes espaces dans chaque application.');
end $$;

-- -----------------------------------------------------------------------------
-- F4. Les fonctions d'entrée de l'élève pour les classes : anon seul
-- -----------------------------------------------------------------------------

-- La classe derrière un lien : son nom et l'enseignant·e, sans aucun élève.
create function public.commun_classe_par_code(p_code_classe text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare c record;
begin
  if not commun.essai_permis('commun', 'classe', 30) then
    return jsonb_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu.');
  end if;
  select x.nom, x.ouverte, e.nom as enseignant into c
    from commun.classes x join commun.enseignants e on e.id = x.enseignant_id
   where x.code = commun.normaliser_code(left(coalesce(p_code_classe, ''), 20));
  if c.nom is null then
    perform commun.noter_echec('commun', 'classe');
    perform pg_sleep(0.3);
    return jsonb_build_object('ok', false, 'message', 'Ce code de classe n''existe pas.');
  end if;
  return jsonb_build_object('ok', true, 'nom', c.nom, 'enseignant', c.enseignant, 'ouverte', c.ouverte);
end $$;

-- Rejoindre une classe avec son compte (après commun_creer ou commun_entrer).
create function public.commun_rejoindre(p_jeton uuid, p_code_classe text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); c commun.classes; p text;
begin
  if v is null then return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.'); end if;
  if not commun.essai_permis('commun', 'classe', 30) then
    return jsonb_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu.');
  end if;
  select * into c from commun.classes x where x.code = commun.normaliser_code(left(coalesce(p_code_classe, ''), 20));
  if c.id is null then
    perform commun.noter_echec('commun', 'classe');
    return jsonb_build_object('ok', false, 'message', 'Ce code de classe n''existe pas.');
  end if;
  if exists (select 1 from commun.inscriptions i where i.classe_id = c.id and i.compte_id = v) then
    return jsonb_build_object('ok', true, 'message', 'Tu es déjà dans cette classe.', 'classe', c.nom);
  end if;
  if not c.ouverte then
    return jsonb_build_object('ok', false, 'message', 'Les inscriptions de cette classe sont fermées. Demande à ton enseignant·e.');
  end if;
  select k.pseudo into p from commun.comptes k where k.id = v;
  if exists (select 1 from commun.inscriptions i join commun.comptes k on k.id = i.compte_id
              where i.classe_id = c.id and lower(k.pseudo) = lower(p)) then
    return jsonb_build_object('ok', false, 'message', 'Ce pseudo est déjà pris dans la classe. Si c''est toi, entre avec ton code ; sinon, change de pseudo.');
  end if;
  insert into commun.inscriptions (classe_id, compte_id) values (c.id, v);
  return jsonb_build_object('ok', true, 'message', 'Bienvenue dans la classe.', 'classe', c.nom);
end $$;

-- Ce que l'élève voit de ses classes : pour chacune, son nom, ses
-- applications, et ses camarades (pseudo, avatar, hauts faits), rangé·e·s par
-- pseudo. Jamais l'XP, les crédits, les codes ni l'identifiant d'un compte.
create function public.commun_ma_classe(p_jeton uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton);
begin
  if v is null then return jsonb_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.'); end if;
  return jsonb_build_object('ok', true, 'classes', coalesce((
    select jsonb_agg(jsonb_build_object('nom', c.nom, 'enseignant', e.nom, 'applications', to_jsonb(c.applications),
             'camarades', (select jsonb_agg(jsonb_build_object('pseudo', k.pseudo, 'avatar', k.avatar, 'moi', k.id = v,
                                     'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait)
                                                                               order by g.gagne_le)
                                                                from commun.hauts_faits_gagnes g where g.compte_id = k.id), '[]'::jsonb))
                                   order by lower(k.pseudo))
                             from commun.inscriptions j join commun.comptes k on k.id = j.compte_id where j.classe_id = c.id))
           order by c.nom)
      from commun.inscriptions i join commun.classes c on c.id = i.classe_id join commun.enseignants e on e.id = c.enseignant_id
     where i.compte_id = v), '[]'::jsonb));
end $$;

revoke all on function public.commun_prof_creer_espace(text, text), public.commun_prof_ouvrir(text),
  public.commun_prof_lier_code(text, text), public.commun_prof_creer_classe(text, text, text[]),
  public.commun_prof_modifier_classe(text, uuid, text, boolean, text[]), public.commun_prof_supprimer_classe(text, uuid, text),
  public.commun_prof_lier_classe(text, uuid, text, text, boolean), public.commun_prof_classe(text, uuid),
  public.commun_prof_eleves(text), public.commun_prof_attribuer_xp(text, uuid, integer, text),
  public.commun_prof_journal_xp(text, uuid), public.commun_prof_accorder(text, uuid, text, text),
  public.commun_prof_retirer_eleve(text, uuid, uuid), public.commun_prof_renommer_eleve(text, uuid, text),
  public.commun_prof_nouveau_code_eleve(text, uuid), public.commun_prof_nouveau_code(text),
  public.commun_prof_debloquer_reseau(text), public.commun_prof_supprimer_espace(text, text),
  public.commun_classe_par_code(text), public.commun_rejoindre(uuid, text), public.commun_ma_classe(uuid)
  from public, anon, authenticated;
grant execute on function public.commun_prof_creer_espace(text, text), public.commun_prof_ouvrir(text),
  public.commun_prof_lier_code(text, text), public.commun_prof_creer_classe(text, text, text[]),
  public.commun_prof_modifier_classe(text, uuid, text, boolean, text[]), public.commun_prof_supprimer_classe(text, uuid, text),
  public.commun_prof_lier_classe(text, uuid, text, text, boolean), public.commun_prof_classe(text, uuid),
  public.commun_prof_eleves(text), public.commun_prof_attribuer_xp(text, uuid, integer, text),
  public.commun_prof_journal_xp(text, uuid), public.commun_prof_accorder(text, uuid, text, text),
  public.commun_prof_retirer_eleve(text, uuid, uuid), public.commun_prof_renommer_eleve(text, uuid, text),
  public.commun_prof_nouveau_code_eleve(text, uuid), public.commun_prof_nouveau_code(text),
  public.commun_prof_debloquer_reseau(text), public.commun_prof_supprimer_espace(text, text),
  public.commun_classe_par_code(text), public.commun_rejoindre(uuid, text), public.commun_ma_classe(uuid)
  to anon;

comment on function public.commun_prof_creer_espace(text, text) is 'Compte commun, entrée enseignant·e. Crée un espace commun et renvoie son code (3 mots, 4 chiffres), montré une seule fois. Ouvert à tout·e collègue ; 60 créations par heure et par réseau.';
comment on function public.commun_prof_ouvrir(text) is 'Compte commun, entrée enseignant·e. Ouvre l''espace avec le code commun ou le code d''un espace d''application : nom, classes communes, applications reliées. 10 échecs par heure et par réseau.';
comment on function public.commun_prof_lier_code(text, text) is 'Compte commun, entrée enseignant·e. Relie à l''espace commun l''espace d''une application (son code), ou réunit deux espaces communs.';
comment on function public.commun_prof_creer_classe(text, text, text[]) is 'Compte commun, entrée enseignant·e. Crée une classe commune et renvoie son code et son lien.';
comment on function public.commun_prof_modifier_classe(text, uuid, text, boolean, text[]) is 'Compte commun, entrée enseignant·e. Renomme une classe, ouvre ou ferme ses inscriptions, change ses applications.';
comment on function public.commun_prof_supprimer_classe(text, uuid, text) is 'Compte commun, entrée enseignant·e. Supprime une classe commune (confirmation : SUPPRIMER) ; les comptes des élèves restent.';
comment on function public.commun_prof_lier_classe(text, uuid, text, text, boolean) is 'Compte commun, entrée enseignant·e. Relie à une classe commune la classe d''une application (ou retire ce lien), pour le renvoi vers son tableau de bord.';
comment on function public.commun_prof_classe(text, uuid) is 'Compte commun, entrée enseignant·e. La page d''une classe : élèves (pseudo, avatar, codes, hauts faits, XP, crédits) et tableaux de bord des applications, en un objet JSON, rangés par pseudo.';
comment on function public.commun_prof_eleves(text) is 'Compte commun, entrée enseignant·e. Les élèves des espaces d''application reliés et leurs hauts faits, en un objet JSON ; aucun total, aucun classement.';
comment on function public.commun_prof_attribuer_xp(text, uuid, integer, text) is 'Compte commun, entrée enseignant·e. Attribue de 1 à 50 XP (et autant de crédits) à un·e élève de ses classes, avec un motif court, inscrit au journal.';
comment on function public.commun_prof_journal_xp(text, uuid) is 'Compte commun, entrée enseignant·e. Le journal de l''XP des élèves d''une classe (500 dernières lignes), avec les motifs et les auteur·e·s des attributions.';
comment on function public.commun_prof_accorder(text, uuid, text, text) is 'Compte commun, entrée enseignant·e. Accorde un haut fait de genre enseignant à un·e élève de ses classes.';
comment on function public.commun_prof_retirer_eleve(text, uuid, uuid) is 'Compte commun, entrée enseignant·e. Retire un·e élève d''une classe commune ; son compte reste.';
comment on function public.commun_prof_renommer_eleve(text, uuid, text) is 'Compte commun, entrée enseignant·e. Renomme le compte commun d''un·e élève de ses classes communes.';
comment on function public.commun_prof_nouveau_code_eleve(text, uuid) is 'Compte commun, entrée enseignant·e. Donne un nouveau code (né sur le site) à un·e élève de ses classes communes ; l''ancien cesse de marcher.';
comment on function public.commun_prof_nouveau_code(text) is 'Compte commun, entrée enseignant·e. Remplace le code commun (il faut donner l''ancien) ; les codes des applications restent valables.';
comment on function public.commun_prof_debloquer_reseau(text) is 'Compte commun, entrée enseignant·e. Remet à zéro le compteur d''essais du réseau de la salle, pour le compte commun.';
comment on function public.commun_prof_supprimer_espace(text, text) is 'Compte commun, entrée enseignant·e. Supprime l''espace commun et ses classes communes (confirmation : SUPPRIMER) ; les comptes des élèves et les espaces des applications restent.';
comment on function public.commun_classe_par_code(text) is 'Compte commun, entrée élève. La classe derrière un lien : son nom, l''enseignant·e, inscriptions ouvertes ou non ; aucun élève. 30 échecs par heure et par réseau.';
comment on function public.commun_rejoindre(uuid, text) is 'Compte commun, entrée élève. Rejoint une classe commune avec son compte ; refuse un pseudo déjà pris dans la classe.';
comment on function public.commun_ma_classe(uuid) is 'Compte commun, entrée élève. Les camarades de ses classes seulement : pseudo, avatar et hauts faits ; jamais l''XP, les crédits ni les codes.';

-- -----------------------------------------------------------------------------
-- F5. Contrôle
-- -----------------------------------------------------------------------------
do $$
begin
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'commun'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction de commun est appelable par anon ou par authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r' and not c.relrowsecurity) then
    raise exception 'Une table de commun n''a pas la RLS : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind in ('r', 'v')
             and (has_table_privilege('anon', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain')
                  or has_table_privilege('authenticated', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain'))) then
    raise exception 'Une table de commun est ouverte à anon ou à authenticated : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%'
             and (has_function_privilege('authenticated', p.oid, 'execute') or not has_function_privilege('anon', p.oid, 'execute')
                  or not p.prosecdef or p.proconfig is null)) then
    raise exception 'Une fonction commun_ n''a pas les bons droits : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- =============================================================================
-- G. Le catalogue (migration 0010)
-- =============================================================================
do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.elements') is null or to_regclass('commun.classes') is null
     or to_regprocedure('public.commun_prof_classe(text, uuid)') is null then
    raise exception 'Le compte commun (0007) et les classes communes (0008) manquent : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.elements) <> 1 or exists (select 1 from commun.hauts_faits)
     or exists (select 1 from commun.activites) or exists (select 1 from commun.recompenses) then
    raise exception 'Le catalogue n''est pas vide (seul le margouillat est attendu) : arrêt, rien n''a été modifié.';
  end if;
  if to_regprocedure('public.commun_prof_offrir(text, uuid, text, text)') is not null
     or exists (select 1 from information_schema.columns where table_schema = 'commun'
                and ((table_name = 'elements_debloques' and column_name = 'motif') or (table_name = 'classes' and column_name = 'archivee'))) then
    raise exception 'La fonction commun_prof_offrir, la colonne du motif ou celle d''archivage existe déjà : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- G1. Deux colonnes : le motif d'un trophée offert, le thème d'une activité
-- -----------------------------------------------------------------------------
alter table commun.elements_debloques drop constraint elements_debloques_origine_check;
alter table commun.elements_debloques
  add constraint elements_debloques_origine_check check (origine in ('haut_fait', 'achat', 'enseignant')),
  add column motif text check (char_length(motif) between 3 and 80),
  add column enseignant_id uuid references commun.enseignants (id) on delete set null,
  add constraint elements_debloques_motif_offert check (motif is null or origine = 'enseignant');
comment on column commun.elements_debloques.origine is 'haut_fait : une récompense ; achat : acheté avec des crédits ; enseignant : un trophée offert par l''enseignant·e, avec un motif.';
comment on column commun.elements_debloques.motif is 'Pour un trophée offert : le motif court écrit par l''enseignant·e (« A remis en état les feutres de la salle »), 80 caractères au plus. Vu par l''élève et par ses enseignant·e·s, jamais par ses camarades. Effacé avec le compte. Données d''élèves : oui.';
comment on column commun.elements_debloques.enseignant_id is 'Pour un trophée offert : l''enseignant·e qui l''a offert (commun.enseignants) ; vide sinon.';

create index elements_debloques_enseignant on commun.elements_debloques (enseignant_id);

alter table commun.classes add column archivee boolean not null default false;
comment on column commun.classes.archivee is 'Vrai pour une classe archivée par l''enseignant·e (inscriptions fermées, rangée à part) ; rien n''est effacé.';

-- Les clés étrangères sans index (conseiller de performance 0001, relevé sur la base le 24/11).
create index comptes_origine on commun.comptes (origine);
create index codes_application on commun.codes (application);
create index elements_emplacement on commun.elements (emplacement);
create index hauts_faits_gagnes_haut_fait on commun.hauts_faits_gagnes (application, haut_fait);
create index elements_debloques_element on commun.elements_debloques (element_id);
create index activites_evenement on commun.activites (application, evenement);
create index xp_journal_application on commun.xp_journal (application);
create index xp_journal_enseignant on commun.xp_journal (enseignant_id);
create index classes_liens_application on commun.classes_liens (application);

alter table commun.activites add column theme text check (theme ~ '^[a-z0-9][a-z0-9.-]{1,79}$');
comment on column commun.activites.theme is 'Le thème du programme de l''activité (nsi-tle-2019.structures-de-donnees), lu dans sa fiche ; sert au haut fait « Tour du plateau » (trois thèmes différents). Vide si la fiche n''en a pas.';

-- -----------------------------------------------------------------------------
-- G2. Les objets d'avatar (générés)
-- -----------------------------------------------------------------------------
insert into commun.elements (id, emplacement, famille, nom, description, acces, prix, ordre) values
  ('tete:passoire_pensee', 'tete', 'clin', 'La passoire à lire les pensées', '', 'credits', 40, 1),
  ('tete:casque_mabawa', 'tete', 'clin', 'Le bonnet à mabawa', '', 'credits', 40, 2),
  ('tete:cornes_zebu', 'tete', 'clin', 'Le serre-tête cornes de zébu', '', 'credits', 40, 3),
  ('tete:crete_recurer', 'tete', 'clin', 'La crête à récurer', '', 'credits', 40, 4),
  ('tete:meches_vives', 'tete', 'heros', 'Mèches électriques', '', 'credits', 40, 5),
  ('tete:bandeau_noue', 'tete', 'heros', 'Bandeau noué au vent', '', 'credits', 40, 6),
  ('tete:tricorne', 'tete', 'pirate', 'Tricorne à plume', '', 'credits', 40, 7),
  ('tete:bandana', 'tete', 'pirate', 'Bandana à pois', '', 'libre', null, 8),
  ('tete:chapeau_paille', 'tete', 'pirate', 'Chapeau de pêcheur tressé', '', 'credits', 40, 9),
  ('tete:casquette_mabawa', 'tete', 'lycee', 'Casquette « PLATA O MABAWA »', '', 'credits', 40, 10),
  ('tete:ski_front', 'tete', 'lycee', 'Lunettes de ski sur le front', '', 'credits', 40, 11),
  ('tete:peigne', 'tete', 'lycee', 'Peigne planté dans les cheveux', '', 'credits', 40, 12),
  ('tete:crete_pics', 'tete', 'punk', 'Crête à pics', '', 'credits', 40, 13),
  ('tete:casque_audio', 'tete', 'punk', 'Casque audio', '', 'credits', 40, 14),
  ('tete:antennes', 'tete', 'cyber', 'Antennes à ressort', '', 'credits', 40, 15),
  ('tete:antenne_parabole', 'tete', 'cyber', 'Antenne parabole', '', 'credits', 40, 16),
  ('tete:soudure', 'tete', 'cyber', 'Lunettes de soudure', '', 'credits', 40, 17),
  ('tete:couronne_feuilles', 'tete', 'nature', 'Couronne de feuilles', '', 'credits', 40, 18),
  ('tete:couronne_fleurs', 'tete', 'nature', 'Couronne de fleurs', '', 'credits', 40, 19),
  ('tete:bonnet', 'tete', 'classique', 'Bonnet à pompon', '', 'credits', 40, 20),
  ('tete:casquette', 'tete', 'classique', 'Casquette sans marque', '', 'credits', 40, 21),
  ('tete:frontale', 'tete', 'classique', 'Lampe frontale', '', 'credits', 40, 22),
  ('tete:bandeau', 'tete', 'classique', 'Bandeau de sport', '', 'credits', 40, 23),
  ('tete:kishali_tete', 'tete', 'classique', 'Kishali sur la tête', '', 'libre', null, 24),
  ('tete:chapeau_pion', 'tete', 'applis', 'Le chapeau-pion', 'Se gagne avec un haut fait : Suis en classe des cours-quiz de trois thèmes différents du programme.', 'haut_fait', null, 25),
  ('tete:bob_fanion', 'tete', 'applis', 'Le bob à fanion', 'Se gagne avec un haut fait : Valide une case au niveau « Costaud ».', 'haut_fait', null, 26),
  ('tete:casque_carapace', 'tete', 'applis', 'Le casque-carapace', 'Se gagne avec un haut fait : Écris une tortue qui pond sur la plage pendant un match.', 'haut_fait', null, 27),
  ('visage:lunettes_rayons', 'visage', 'clin', 'Les lunettes à rayons… de soleil', '', 'credits', 40, 1),
  ('visage:loup', 'visage', 'heros', 'Loup de justicier·e', '', 'credits', 40, 2),
  ('visage:monocle_pixels', 'visage', 'heros', 'Le monocle à pixels', '', 'credits', 40, 3),
  ('visage:cache_oeil', 'visage', 'pirate', 'Cache-œil', '', 'credits', 40, 4),
  ('visage:ski_yeux', 'visage', 'lycee', 'Lunettes de ski sur les yeux', '', 'credits', 40, 5),
  ('visage:epingles', 'visage', 'punk', 'Épingles à nourrice', '', 'credits', 40, 6),
  ('visage:implant', 'visage', 'cyber', 'Implant neural', '', 'credits', 40, 7),
  ('visage:visiere', 'visage', 'cyber', 'Visière holo', '', 'credits', 40, 8),
  ('visage:lunettes_ecran', 'visage', 'cyber', 'Lunettes-écran', '', 'credits', 40, 9),
  ('visage:fleur_oreille', 'visage', 'nature', 'Fleur de frangipanier à l’oreille', '', 'credits', 40, 10),
  ('visage:lunettes', 'visage', 'classique', 'Lunettes de vue', '', 'credits', 40, 11),
  ('visage:pansement', 'visage', 'classique', 'Pansement', '', 'credits', 40, 12),
  ('visage:peinture', 'visage', 'classique', 'Peinture néon', '', 'credits', 40, 13),
  ('visage:monocle_hublot', 'visage', 'applis', 'Le monocle-hublot', 'Se gagne avec un haut fait : Fais avancer la Luciole avec ton premier programme juste.', 'haut_fait', null, 14),
  ('cou:coeur_capsule', 'cou', 'clin', 'Le cœur en capsule', '', 'credits', 40, 1),
  ('cou:ceinture_tout_ranger', 'cou', 'clin', 'La ceinture à tout ranger', '', 'credits', 40, 2),
  ('cou:baladeur_galaxie', 'cou', 'clin', 'Le baladeur intergalactique', '', 'credits', 40, 3),
  ('cou:calculette_9000', 'cou', 'clin', 'La calculette de puissance (plus de 9 000)', '', 'credits', 40, 4),
  ('cou:grenouille_porte_monnaie', 'cou', 'clin', 'La grenouille porte-monnaie', '', 'credits', 40, 5),
  ('cou:boussole_gouter', 'cou', 'clin', 'La boussole qui montre le goûter', '', 'credits', 40, 6),
  ('cou:perle_noire', 'cou', 'clin', 'La perle noire du lagon', '', 'credits', 40, 7),
  ('cou:multiprise', 'cou', 'classe', 'La multiprise en sautoir', '', 'haut_fait', null, 8),
  ('cou:cle_usb', 'cou', 'classe', 'La clé USB retrouvée', '', 'haut_fait', null, 9),
  ('cou:ceinture_boucle', 'cou', 'heros', 'Ceinture à grosse boucle', '', 'credits', 40, 10),
  ('cou:boussole', 'cou', 'pirate', 'Boussole en pendentif', '', 'credits', 40, 11),
  ('cou:badges', 'cou', 'punk', 'Badges', '', 'credits', 40, 12),
  ('cou:cable_prise', 'cou', 'cyber', 'Câble à prise', '', 'credits', 40, 13),
  ('cou:collier_coquillages', 'cou', 'nature', 'Collier de coquillages', '', 'credits', 40, 14),
  ('cou:noeud_chrono', 'cou', 'applis', 'Le nœud pap’ à chrono', 'Se gagne avec un haut fait : Construis un plan qui tient en dix minutes (30 à 50 points).', 'haut_fait', null, 15),
  ('cou:collier_sonar', 'cou', 'applis', 'Le collier-sonar', 'Se gagne avec un haut fait : Atteins les grottes, à 250 m : tu as fini l’expédition.', 'haut_fait', null, 16),
  ('dos:cape_serviette', 'dos', 'clin', 'La cape-serviette de plage', '', 'credits', 100, 1),
  ('dos:doukabe_dos', 'dos', 'clin', 'Le doukabé à dos', '', 'credits', 100, 2),
  ('dos:chaise_accoudoirs', 'dos', 'classe', 'La chaise à accoudoirs (trône de la salle)', '', 'haut_fait', null, 3),
  ('dos:cape', 'dos', 'heros', 'Cape au vent', '', 'credits', 100, 4),
  ('dos:drapeau', 'dos', 'pirate', 'Drapeau noir au margouillat', '', 'credits', 100, 5),
  ('dos:guitare', 'dos', 'punk', 'Guitare bricolée', '', 'credits', 100, 6),
  ('dos:turbine_dos', 'dos', 'cyber', 'Turbine dorsale', '', 'credits', 100, 7),
  ('dos:sac_recup', 'dos', 'cyber', 'Sac à dos de récupération', '', 'credits', 100, 8),
  ('dos:sac_antenne', 'dos', 'cyber', 'Sac-antenne', '', 'credits', 100, 9),
  ('dos:jetpack', 'dos', 'cyber', 'Réacteurs à vapeur', '', 'credits', 100, 10),
  ('dos:ailes_fee', 'dos', 'nature', 'Ailes de fée', '', 'credits', 100, 11),
  ('dos:ailes_libellule', 'dos', 'nature', 'Ailes de libellule', '', 'credits', 100, 12),
  ('dos:ailes_roussette', 'dos', 'nature', 'Ailes de roussette', '', 'credits', 100, 13),
  ('dos:ailes_circuit', 'dos', 'fidelite', 'Ailes de circuit imprimé', '', 'haut_fait', null, 14),
  ('main:manique_infini', 'main', 'clin', 'La manique de l’infini', '', 'credits', 40, 1),
  ('main:louche_tonnerre', 'main', 'clin', 'La louche du tonnerre', '', 'credits', 40, 2),
  ('main:couvercle_liberte', 'main', 'clin', 'Le couvercle de la liberté', '', 'credits', 40, 3),
  ('main:pelote_voisinage', 'main', 'clin', 'La pelote du gentil voisinage', '', 'credits', 40, 4),
  ('main:corde_franchise', 'main', 'clin', 'La corde à sauter de la franchise', '', 'credits', 40, 5),
  ('main:mangue_etoiles', 'main', 'clin', 'La mangue de cristal à quatre étoiles', '', 'credits', 40, 6),
  ('main:style_trois_baguettes', 'main', 'clin', 'Le style à trois baguettes', '', 'credits', 40, 7),
  ('main:bateau_mouton', 'main', 'clin', 'Le bateau-mouton', '', 'credits', 40, 8),
  ('main:tresor_une_piece', 'main', 'clin', 'Le trésor en une seule pièce', '', 'credits', 40, 9),
  ('main:crochet_tricot', 'main', 'clin', 'Le crochet… à tricoter', '', 'credits', 40, 10),
  ('main:maki_sushi', 'main', 'clin', 'Le maki… sushi', '', 'credits', 40, 11),
  ('main:ventilateur', 'main', 'classe', 'Le ventilateur qui marche encore', '', 'haut_fait', null, 12),
  ('main:feutre', 'main', 'classe', 'Le feutre qui écrit encore', '', 'haut_fait', null, 13),
  ('main:telecommande', 'main', 'classe', 'La télécommande du projecteur', '', 'haut_fait', null, 14),
  ('main:dessin_karim', 'main', 'classe', 'Le dessin de Karim', '', 'haut_fait', null, 15),
  ('main:bouteille_percee', 'main', 'classe', 'La bouteille d’eau percée', '', 'haut_fait', null, 16),
  ('main:gants_geants', 'main', 'heros', 'Gants géants', '', 'credits', 40, 17),
  ('main:longue_vue', 'main', 'pirate', 'Longue-vue', '', 'credits', 40, 18),
  ('main:carte_tresor', 'main', 'pirate', 'Carte au trésor', '', 'credits', 40, 19),
  ('main:bouteille_message', 'main', 'pirate', 'Bouteille à la mer', '', 'credits', 40, 20),
  ('main:megaphone', 'main', 'punk', 'Mégaphone', '', 'credits', 40, 21),
  ('main:bombe', 'main', 'punk', 'Bombe de peinture', '', 'credits', 40, 22),
  ('main:enceinte', 'main', 'punk', 'Enceinte bricolée', '', 'credits', 40, 23),
  ('main:bras_meca', 'main', 'cyber', 'Bras mécanique à pince', '', 'credits', 40, 24),
  ('main:cle', 'main', 'cyber', 'Clé à molette', '', 'credits', 40, 25),
  ('main:baton_lumineux', 'main', 'cyber', 'Bâton lumineux', '', 'credits', 40, 26),
  ('main:baton_bourgeon', 'main', 'nature', 'Bâton qui bourgeonne', '', 'credits', 40, 27),
  ('main:lanterne', 'main', 'nature', 'Lanterne', '', 'credits', 40, 28),
  ('main:parapluie', 'main', 'classique', 'Parapluie de la saison des pluies', '', 'credits', 40, 29),
  ('main:de_flottille', 'main', 'applis', 'Le dé de la Flottille', 'Se gagne avec un haut fait : Suis ton premier cours-quiz jusqu’au bout, en classe.', 'haut_fait', null, 30),
  ('main:micro_paillettes', 'main', 'applis', 'Le micro à paillettes', 'Se gagne avec un haut fait : Évalue-toi après ton premier oral blanc.', 'haut_fait', null, 31),
  ('main:case_surprise', 'main', 'applis', 'La case-surprise', 'Se gagne avec un haut fait : Ouvre et valide ta première case du calendrier.', 'haut_fait', null, 32),
  ('epaule:kraken_peluche', 'epaule', 'clin', 'Le kraken en peluche', '', 'credits', 40, 1),
  ('epaule:pinces_linge', 'epaule', 'clin', 'Les pinces à linge rebelles', '', 'credits', 40, 2),
  ('epaule:souris_marche', 'epaule', 'classe', 'La souris qui marche', '', 'haut_fait', null, 3),
  ('epaule:perroquet_robot', 'epaule', 'pirate', 'Perroquet-robot', '', 'credits', 40, 4),
  ('epaule:coelacanthe', 'epaule', 'lycee', 'Cœlacanthe en peluche', '', 'credits', 40, 5),
  ('epaule:veste_ecussons', 'epaule', 'punk', 'Veste à écussons', '', 'credits', 40, 6),
  ('epaule:drone', 'epaule', 'cyber', 'Drone de poche', '', 'credits', 40, 7),
  ('epaule:souimanga', 'epaule', 'nature', 'Souimanga sur l’épaule', '', 'credits', 40, 8),
  ('epaule:echarpe', 'epaule', 'classique', 'Écharpe', '', 'credits', 40, 9),
  ('epaule:kishali', 'epaule', 'classique', 'Kishali sur les épaules', '', 'libre', null, 10),
  ('epaule:bulle_luci', 'epaule', 'applis', 'La bulle de LUCI', 'Se gagne avec un haut fait : Corrige un programme après une erreur, jusqu’à ce qu’il marche.', 'haut_fait', null, 11),
  ('epaule:bebe_tortue', 'epaule', 'applis', 'Le bébé tortue', 'Se gagne avec un haut fait : Corrige ta tortue après un match, puis relance-la.', 'haut_fait', null, 12),
  ('pieds:eclairs_chocolat', 'pieds', 'clin', 'Les éclairs au chocolat', '', 'credits', 40, 1),
  ('pieds:nuage_taxi', 'pieds', 'clin', 'Le nuage-taxi', '', 'credits', 40, 2),
  ('pieds:barges_pieds', 'pieds', 'clin', 'Les barges aux pieds', '', 'credits', 40, 3),
  ('pieds:bottes_conserve', 'pieds', 'clin', 'Les bottes en conserve', '', 'credits', 40, 4),
  ('pieds:bottes_heros', 'pieds', 'heros', 'Bottes à revers', '', 'credits', 40, 5),
  ('pieds:bottes_pirate', 'pieds', 'pirate', 'Bottes à boucle', '', 'credits', 40, 6),
  ('pieds:rangers', 'pieds', 'punk', 'Grosses chaussures', '', 'credits', 40, 7),
  ('pieds:skate', 'pieds', 'punk', 'Skate', '', 'credits', 40, 8),
  ('pieds:ressorts', 'pieds', 'cyber', 'Ressorts sous les pieds', '', 'credits', 40, 9),
  ('pieds:ballon_foot', 'pieds', 'classique', 'Ballon de foot', '', 'credits', 40, 10),
  ('pieds:palmes_lagon', 'pieds', 'applis', 'Les palmes du lagon', 'Se gagne avec un haut fait : Finis le parcours des quatre missions.', 'haut_fait', null, 11),
  ('autour:aura_energie', 'autour', 'heros', 'Aura d’énergie', '', 'credits', 100, 1),
  ('autour:eclairs', 'autour', 'heros', 'Éclairs', '', 'credits', 100, 2),
  ('autour:onomatopee', 'autour', 'heros', 'Étoile « ! » de BD', '', 'credits', 100, 3),
  ('autour:pieces_or', 'autour', 'pirate', 'Pièces d’or qui tournent', '', 'credits', 100, 4),
  ('autour:notes', 'autour', 'punk', 'Notes de musique', '', 'credits', 100, 5),
  ('autour:aura', 'autour', 'cyber', 'Aura néon', '', 'credits', 100, 6),
  ('autour:pixels', 'autour', 'cyber', 'Pluie de pixels', '', 'credits', 100, 7),
  ('autour:lucioles', 'autour', 'nature', 'Lucioles', '', 'credits', 100, 8),
  ('autour:papillons', 'autour', 'nature', 'Papillons', '', 'credits', 100, 9),
  ('autour:bulles', 'autour', 'nature', 'Bulles du lagon', '', 'credits', 100, 10),
  ('autour:flamme_apprivoisee', 'autour', 'applis', 'La flamme apprivoisée', 'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.', 'haut_fait', null, 11),
  ('autour:projecteur_poursuite', 'autour', 'applis', 'Le projecteur de poursuite', 'Se gagne avec un haut fait : Fais valider ta question par ton enseignant·e.', 'haut_fait', null, 12),
  ('autour:guirlande_cases', 'autour', 'applis', 'La guirlande de cases', 'Se gagne avec un haut fait : Valide des cases de trois thèmes différents.', 'haut_fait', null, 13),
  ('autour:aura_etincelle', 'autour', 'fidelite', 'Aura étincelle', '', 'haut_fait', null, 14),
  ('autour:aura_halo', 'autour', 'fidelite', 'Aura halo', '', 'haut_fait', null, 15),
  ('autour:aura_supernova', 'autour', 'fidelite', 'Aura supernova', '', 'haut_fait', null, 16),
  ('compagnon:maki', 'compagnon', null, 'Maki', '', 'haut_fait', null, 0),
  ('compagnon:robot', 'compagnon', null, 'Petit robot', '', 'haut_fait', null, 0),
  ('compagnon:tortue', 'compagnon', null, 'Tortue serveur', '', 'haut_fait', null, 0),
  ('compagnon:roussette', 'compagnon', null, 'Roussette', '', 'haut_fait', null, 0);

-- -----------------------------------------------------------------------------
-- G3. Les hauts faits. Noms et phrases au tutoiement ; aucun rang, aucune série
--    de jours, aucune comparaison. Genre d'accord : qui l'accorde (serveur :
--    une fonction de la base, jamais la page ; seance : la page projetée de
--    l'enseignant·e, migration 0011 ; page : la page d'une feuille de TD ;
--    enseignant : l'enseignant·e).
-- -----------------------------------------------------------------------------
insert into commun.hauts_faits (application, id, nom, description, categorie, secret, indice, accord, xp, ordre, actif) values
  ('commun', 'coup-de-main', 'Coup de main', 'Aide un·e camarade à comprendre, sans faire à sa place.', 'entraide', false, null, 'enseignant', 20, 1, true),
  ('commun', 'explication-claire', 'Explication claire', 'Explique une notion à toute la classe.', 'entraide', false, null, 'enseignant', 20, 2, true),
  ('td', 'premiere-feuille', 'Première feuille', 'Valide en ligne ta première feuille de TD.', 'premiers_pas', false, null, 'page', 20, 1, true),
  ('td', 'erreur-surmontee', 'Erreur surmontée', 'Valide un exercice après au moins un essai raté.', 'perseverance', false, null, 'page', 20, 2, true),
  ('td', 'message-decode', 'Message décodé', 'Ouvre l’explication en français d’un message d’erreur de Python, puis corrige ton programme.', 'maitrise', true, 'Il paraît que certains messages d’erreur cachent un indice.', 'page', 20, 3, true),
  ('quizz_nsi', 'jusqu-au-bout', 'Jusqu’au bout', 'Suis ton premier cours-quiz jusqu’au bout, en classe.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('quizz_nsi', 'tour-du-plateau', 'Tour du plateau', 'Suis en classe des cours-quiz de trois thèmes différents du programme.', 'exploration', false, null, 'serveur', 20, 2, true),
  ('quizz_nsi', 'rebond', 'Rebond', 'Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.', 'perseverance', false, null, 'seance', 20, 3, true),
  ('grand_oral', 'premier-passage', 'Premier passage', 'Évalue-toi après ton premier oral blanc.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('grand_oral', 'ni-trop-ni-trop-peu', 'Ni trop ni trop peu', 'Construis un plan qui tient en dix minutes (30 à 50 points).', 'maitrise', false, null, 'serveur', 20, 2, true),
  ('grand_oral', 'vous-avez-un-sujet', 'Tu as un sujet !', 'Fais valider ta question par ton enseignant·e.', 'creation', false, null, 'serveur', 20, 3, true),
  ('vacances', 'premiere-case', 'Première case', 'Ouvre et valide ta première case du calendrier.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('vacances', 'cinq-jours', 'Cinq jours, à ton rythme', 'Valide des cases cinq jours différents, dans l’ordre que tu veux.', 'perseverance', false, null, 'serveur', 20, 2, true),
  ('vacances', 'dix-cases', 'Dix cases', 'Valide dix cases du calendrier, à ton rythme.', 'perseverance', false, null, 'serveur', 20, 3, true),
  ('vacances', 'calendrier-complet', 'Calendrier complet', 'Valide toutes les cases d’un calendrier, rattrapages compris.', 'perseverance', false, null, 'serveur', 30, 4, true),
  ('vacances', 'costaud', 'Costaud', 'Valide une case au niveau « Costaud ».', 'maitrise', false, null, 'serveur', 20, 5, true),
  ('vacances', 'cinq-fois-costaud', 'Cinq fois costaud', 'Valide cinq cases au niveau « Costaud ».', 'maitrise', false, null, 'serveur', 20, 6, true),
  ('vacances', 'jamais-trop-tard', 'Jamais trop tard', 'Rattrape trois cases après l’ouverture de leur corrigé.', 'perseverance', false, null, 'serveur', 20, 7, true),
  ('vacances', 'tous-les-themes', 'Trois thèmes explorés', 'Valide des cases de trois thèmes différents.', 'exploration', false, null, 'serveur', 20, 8, true),
  ('vacances', 'toutes-les-sortes', 'Toutes les sortes de mini-jeux', 'Joue à chacune des sortes de mini-jeux du calendrier.', 'exploration', false, null, 'serveur', 20, 9, false),
  ('gombessa', 'premiere-plongee', 'Première plongée', 'Fais avancer la Luciole avec ton premier programme juste.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('gombessa', 'les-grottes-du-gombessa', 'Les grottes du gombessa', 'Atteins les grottes, à 250 m : tu as fini l’expédition.', 'exploration', false, null, 'serveur', 30, 2, true),
  ('gombessa', 'debogage', 'Débogage', 'Corrige un programme après une erreur, jusqu’à ce qu’il marche.', 'perseverance', false, null, 'serveur', 20, 3, true),
  ('lagon', 'premiere-manche', 'Première manche', 'Joue une manche jusqu’au bout.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('lagon', 'ponte-reussie', 'Ponte réussie', 'Écris une tortue qui pond sur la plage pendant un match.', 'creation', false, null, 'serveur', 20, 2, true),
  ('lagon', 'rematch', 'Rematch', 'Corrige ta tortue après un match, puis relance-la.', 'perseverance', false, null, 'serveur', 20, 3, true),
  ('lagon', 'le-parcours', 'Le parcours', 'Finis le parcours des quatre missions.', 'exploration', false, null, 'serveur', 30, 4, true),
  ('court_circuit', 'premier-circuit', 'Premier circuit', 'Fais avancer ton robot jusqu’au bout d’un circuit.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('court_circuit', 'sortie-de-la-grotte', 'Sortie de la grotte', 'Trouve la sortie de la grotte avec une boucle.', 'exploration', false, null, 'serveur', 20, 2, true),
  ('alien', 'sur-la-piste', 'Sur la piste', 'Réussis cinq programmes en suivant l’alien.', 'exploration', false, null, 'serveur', 20, 1, true),
  ('commun', 'premiere-planque', 'Première planque', 'Entre dans ta planque avec ton code.', 'premiers_pas', false, null, 'serveur', 10, 0, false),
  ('td', 'lecteur-de-traces', 'Lecture de traces', 'Lis jusqu’au bout le message d’erreur de Python.', 'maitrise', false, null, 'page', 20, 9, false),
  ('grand_oral', 'ma-question', 'Ma question', 'Écris la question de ton Grand oral.', 'creation', false, null, 'serveur', 20, 9, false);
-- Les trois derniers viennent de la démonstration du site (assets/compte-commun.js) :
-- inscrits inactifs (rien ne les accorde : premiere-planque, ou doublon de
-- message-decode et vous-avez-un-sujet), pour qu'aucun identifiant de la
-- démonstration ne soit repris plus tard avec un autre sens.

insert into commun.recompenses (application, haut_fait, element_id) values
  ('commun', 'coup-de-main', 'cou:cle_usb'),
  ('commun', 'explication-claire', 'main:telecommande'),
  ('td', 'erreur-surmontee', 'compagnon:robot'),
  ('quizz_nsi', 'jusqu-au-bout', 'main:de_flottille'),
  ('quizz_nsi', 'tour-du-plateau', 'tete:chapeau_pion'),
  ('quizz_nsi', 'rebond', 'autour:flamme_apprivoisee'),
  ('grand_oral', 'premier-passage', 'main:micro_paillettes'),
  ('grand_oral', 'ni-trop-ni-trop-peu', 'cou:noeud_chrono'),
  ('grand_oral', 'vous-avez-un-sujet', 'autour:projecteur_poursuite'),
  ('vacances', 'premiere-case', 'main:case_surprise'),
  ('vacances', 'costaud', 'tete:bob_fanion'),
  ('vacances', 'tous-les-themes', 'autour:guirlande_cases'),
  ('gombessa', 'premiere-plongee', 'visage:monocle_hublot'),
  ('gombessa', 'premiere-plongee', 'compagnon:tortue'),
  ('gombessa', 'les-grottes-du-gombessa', 'cou:collier_sonar'),
  ('gombessa', 'debogage', 'epaule:bulle_luci'),
  ('lagon', 'premiere-manche', 'compagnon:maki'),
  ('lagon', 'ponte-reussie', 'tete:casque_carapace'),
  ('lagon', 'rematch', 'epaule:bebe_tortue'),
  ('lagon', 'le-parcours', 'pieds:palmes_lagon'),
  ('court_circuit', 'sortie-de-la-grotte', 'compagnon:roussette');

-- -----------------------------------------------------------------------------
-- G4. Les activités reconnues (générées depuis la bibliothèque)
-- -----------------------------------------------------------------------------
insert into commun.activites (application, evenement, cle, nom, theme) values
  ('td', 'feuille_validee', 'td:nsi1-activites-logique', 'Activités logiques : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-for', 'Boucle fermée : for : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-for-2', 'Boucle fermée : for : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-for-3', 'Boucle fermée : for : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-while', 'Boucle ouverte : while : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-while-2', 'Boucle ouverte : while : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-while-3', 'Boucle ouverte : while : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-casse-du-siecle', 'Le Casse du Siècle : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-commandes-linux', 'Commandes Linux : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-conditions', 'Les conditions : if : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-conditions-2', 'Les conditions : if : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-conditions-3', 'Les conditions : if : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-defi-conversions', 'Défi de conversions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-boucles-imbriquees', 'Boucles imbriquées : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-cryptographie', 'La science du secret : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-cryptographie-2', 'La science du secret : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-noel', 'DM de Noël : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-premiers-pas', 'Premiers pas en Python : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-while-pyramide', 'Boucle while : pyramide : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-boucles', 'Exercices : les boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conditions', 'Exercices : les conditions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conditions-2', 'Exercices : les conditions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conditions-3', 'Exercices : les conditions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conversions', 'Conversions de bases : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-csv-listes-de-listes', 'CSV et listes de listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-csv-listes-de-listes-2', 'CSV et listes de listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-csv-listes-de-listes-3', 'CSV et listes de listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-fonctions', 'Les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-fonctions-2', 'Les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-fonctions-3', 'Les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-listes', 'Les listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-listes-fonctions', 'Fonctions sur les listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-parcours-listes', 'Parcourir des listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-variables', 'Les variables : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-golden-sac', 'Opération Golden Sac : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-golden-sac-2', 'Golden Sac (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-liste-ou-dictionnaire', 'Liste ou dictionnaire ? : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-2', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-3', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-4', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-5', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-odyssee-du-livreur', 'L’Odyssée du Livreur : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-odyssee-du-livreur-2', 'L’Odyssée (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-operation-ghost', 'Opération GHOST : TP Linux en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-recapitulatif-boucles', 'Conditions et boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-recapitulatif-boucles-2', 'Conditions et boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-recapitulatif-boucles-3', 'Conditions et boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-seance-revision-atelier', 'Séance de révision : Séance en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-seance-revision-mini', 'Séance de révision : Séance en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-seance-revision-route', 'Séance de révision : Séance en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-tp-boucles', 'TP : les boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-tp-pygame-attrape-objets', 'Attrape les objets : TP en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-tp-pygame-attrape-objets-2', 'Attrape les objets (feuille 2) : TP en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-cartes-avance', 'Un jeu de cartes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-fraction', 'La classe Fraction : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-itineraire', 'La classe Chemin : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-liste', 'La classe Recette : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-pile', 'La classe Pile : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-poo-bataille', 'La classe CarteBataille : TD en ligne', null),
  ('td', 'feuille_validee', 'td:snt-activite-conversion-binaire', 'Décimal et binaire : TD en ligne', null),
  ('td', 'feuille_validee', 'td:snt-alien-python', 'Alien-Python (feuille 1) : activité en ligne', null),
  ('td', 'feuille_validee', 'td:snt-alien-python-2', 'Alien-Python (feuille 2) : activité en ligne', null),
  ('td', 'feuille_validee', 'td:snt-alien-python-3', 'Alien-Python (feuille 3) : activité en ligne', null),
  ('td', 'feuille_validee', 'td:snt-mission-reboucheur', 'Mission Reboucheur : carnet de bord en ligne', null),
  ('td', 'feuille_validee', 'td:tle-commandes-linux', 'Commandes et système Linux : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-commandes-linux-2', 'Commandes et système Linux, exercices : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-conversion-binaire-liste', 'Binaire et listes : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-pile', 'Piles et files : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-recherche-dict', 'Recherche linéaire : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-recursivite', 'La récursivité en famille : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-structures-imbriquees', 'Structures imbriquées : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-tri-fusion', 'Le tri fusion : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-tri-insertion', 'Le tri par insertion : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-trouver-max', 'Trouver le maximum : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-ordonnancement-td', 'Ordonnancement : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-poo-td1', 'La POO : penser en objets : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-poo-td2', 'La POO : penser en objets : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-fonctions', 'Rappel, les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-fonctions-2', 'Rappel, les fonctions (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-fonctions-3', 'Rappel, les fonctions (feuille 3) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-morpion', 'Rappel de 1re NSI, le morpion : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-morpion-2', 'Rappel de 1re NSI, le morpion (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-abr', 'Arbres de recherche : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-dictionnaires-1', 'Dictionnaires · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-dictionnaires-2', 'Dictionnaires · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-graphes-1', 'Graphes · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-graphes-2', 'Graphes · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-piles-files-1', 'Piles et files · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-piles-files-2', 'Piles et files · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-processus-1', 'Processus · TD type bac (1/3)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-processus-2', 'Processus · TD type bac (2/3)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-processus-3', 'Processus · TD type bac (3/3)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-routage-1', 'Routage · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-routage-2', 'Routage · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-1-1', 'SQL : interroger · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-1-2', 'SQL : interroger · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-2-1', 'SQL : joindre, modifier · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-2-2', 'SQL : joindre, modifier · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-conversions-ospf', 'Débits et coût OSPF : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-os-processus', 'OS, fichiers et processus : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-parcours-arbres', 'Parcours d’arbres : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-parcours-arbres-2', 'Parcours d’arbres (2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-recherche-dichotomique', 'Mission haute fréquence : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-recherche-dichotomique-2', 'Haute fréquence (2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tp-poo-cartes', 'TP de POO, les cartes : TP en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tp-representations-graphe', 'Représenter un graphe : TP en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tri-bal-des-tris', 'Le bal des tris : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tri-bal-des-tris-2', 'Le bal des tris : TD en ligne', null),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:abr', 'Cours-quiz : Arbres binaires de recherche', 'nsi-tle-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:arbres-binaires', 'Cours-quiz : Arbres binaires', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:binaire', 'Cours-quiz : Binaire et hexadécimal', 'nsi-1re-2019.types-de-base'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:chaines', 'Cours-quiz : Chaînes de caractères', 'nsi-1re-2019.types-de-base'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:conditions-boucles', 'Cours-quiz : Conditions et boucles', 'nsi-1re-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:dichotomie', 'Cours-quiz : Recherche dichotomique', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:dictionnaires', 'Cours-quiz : Dictionnaires', 'nsi-1re-2019.types-construits'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:fonctions', 'Cours-quiz : Fonctions', 'nsi-1re-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:gloutons', 'Cours-quiz : Algorithmes gloutons', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:graphes', 'Cours-quiz : Graphes', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:listes', 'Cours-quiz : Tableaux (listes)', 'nsi-1re-2019.types-construits'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:parcours-tableau', 'Cours-quiz : Parcours d’un tableau', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:piles-files', 'Cours-quiz : Piles et files', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:poo', 'Cours-quiz : Programmation objet', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:processus', 'Cours-quiz : Processus et ordonnancement', 'nsi-tle-2019.architecture-os-reseaux'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:recursivite', 'Cours-quiz : Récursivité', 'nsi-tle-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:revision-conditions-boucles', 'Cours-quiz : Séance de révision : conditions, boucles, fonctions', 'nsi-1re-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:revision-piles-files', 'Cours-quiz : Piles et files', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:revision-poo-piles-files', 'Cours-quiz : POO, piles, files et rappels', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:routage', 'Cours-quiz : Routage : RIP et OSPF', 'nsi-tle-2019.architecture-os-reseaux'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:sql', 'Cours-quiz : Bases de données et SQL', 'nsi-tle-2019.bases-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:tri-fusion', 'Cours-quiz : Tri fusion', 'nsi-tle-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:tris', 'Cours-quiz : Tris par sélection et insertion', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:tuples', 'Cours-quiz : P-uplets (tuples)', 'nsi-1re-2019.types-construits'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:variables', 'Cours-quiz : Variables et opérateurs', 'nsi-1re-2019.langages')
on conflict (application, cle) do nothing;

-- -----------------------------------------------------------------------------
-- G5. Les trophées offerts : la fiche et la page de la classe montrent le motif
--    (même signature : create or replace)
-- -----------------------------------------------------------------------------
-- La fiche (0007), et pour chaque trophée offert son motif.
create or replace function commun.fiche(p_compte uuid)
returns jsonb language plpgsql stable set search_path = '' as $$
declare c commun.comptes; codes jsonb := '[]'::jsonb; l record; v_code text;
begin
  select * into c from commun.comptes x where x.id = p_compte;
  if c.id is null then return null; end if;
  select coalesce(jsonb_agg(jsonb_build_object('application', x.application, 'code_affiche', x.code_affiche, 'principal', x.principal)
                            order by x.principal desc, x.cree_le), '[]'::jsonb)
    into codes from commun.codes x where x.compte_id = p_compte;
  for l in select li.application, li.eleve_app_id, a.fn_par_id
             from commun.liens li join commun.applications a on a.id = li.application
            where li.compte_id = p_compte and a.fn_par_id is not null order by li.depuis loop
    v_code := null;
    begin
      execute format('select t.code_affiche from %s($1) t limit 1', l.fn_par_id::oid::regproc) into v_code using l.eleve_app_id;
    exception when others then
      raise warning 'commun.fiche : le connecteur de % a échoué (%)', l.application, sqlerrm;
    end;
    if v_code is not null then
      codes := codes || jsonb_build_array(jsonb_build_object('application', l.application, 'code_affiche', v_code, 'principal', false));
    end if;
  end loop;
  return jsonb_build_object(
    'pseudo', c.pseudo,
    'pseudo_provisoire', c.pseudo_provisoire,
    'avatar', c.avatar,
    'credits', c.credits,
    'codes', codes,
    'applications', coalesce((select jsonb_agg(distinct li.application) from commun.liens li where li.compte_id = p_compte), '[]'::jsonb),
    'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'nom', h.nom,
                                                                 'description', h.description, 'gagne_le', g.gagne_le)
                                              order by g.gagne_le)
                               from commun.hauts_faits_gagnes g
                               join commun.hauts_faits h on h.application = g.application and h.id = g.haut_fait
                              where g.compte_id = p_compte), '[]'::jsonb),
    'elements', coalesce((select jsonb_agg(d.element_id order by d.depuis) from commun.elements_debloques d where d.compte_id = p_compte), '[]'::jsonb),
    'trophees', coalesce((select jsonb_agg(jsonb_build_object('element', d.element_id, 'origine', d.origine, 'motif', d.motif, 'depuis', d.depuis) order by d.depuis)
                            from commun.elements_debloques d where d.compte_id = p_compte and d.origine <> 'achat'), '[]'::jsonb),
    'journal', coalesce((select jsonb_agg(jsonb_build_object('le', j.cree_le, 'application', j.application, 'evenement', j.evenement,
                                                            'nom', coalesce(t.nom, b.nom), 'credits', j.xp, 'motif', j.motif) order by j.cree_le desc)
                           from (select * from commun.xp_journal x where x.compte_id = p_compte order by x.cree_le desc limit 100) j
                           left join commun.baremes b on b.application = j.application and b.evenement = j.evenement
                           left join commun.activites t on t.application = j.application and t.cle = j.cle), '[]'::jsonb),
    'cree_le', c.cree_le);
end $$;

-- La fusion (0007), qui garde aussi le motif d'un trophée offert et les classes
-- communes du compte absorbé (0007 les perdait : la ligne partait avec le compte).
create or replace function commun.fusionner(p_garder uuid, p_absorber uuid)
returns void language plpgsql volatile set search_path = '' as $$
declare a record;
begin
  if p_garder is null or p_absorber is null or p_garder = p_absorber then return; end if;
  for a in select x.fn_fusion from commun.applications x where x.mode = 'native' and x.fn_fusion is not null loop
    execute format('select %s($1, $2)', a.fn_fusion::oid::regproc) using p_garder, p_absorber;
  end loop;
  update commun.liens set compte_id = p_garder where compte_id = p_absorber;
  update commun.codes set compte_id = p_garder, principal = false where compte_id = p_absorber;
  insert into commun.hauts_faits_gagnes (compte_id, application, haut_fait, gagne_le, par)
  select p_garder, g.application, g.haut_fait, g.gagne_le, g.par from commun.hauts_faits_gagnes g where g.compte_id = p_absorber
  on conflict (compte_id, application, haut_fait) do update set gagne_le = least(commun.hauts_faits_gagnes.gagne_le, excluded.gagne_le);
  insert into commun.elements_debloques (compte_id, element_id, origine, depuis, motif, enseignant_id)
  select p_garder, d.element_id, d.origine, d.depuis, d.motif, d.enseignant_id from commun.elements_debloques d where d.compte_id = p_absorber
  on conflict (compte_id, element_id) do update set depuis = least(commun.elements_debloques.depuis, excluded.depuis);
  update commun.xp_journal j set compte_id = p_garder
   where j.compte_id = p_absorber
     and (j.cle is null or not exists (select 1 from commun.xp_journal k where k.compte_id = p_garder
                                         and k.application = j.application and k.cle = j.cle));
  -- Les classes communes (0008) suivent aussi le compte gardé.
  insert into commun.inscriptions (classe_id, compte_id, depuis)
  select i.classe_id, p_garder, i.depuis from commun.inscriptions i where i.compte_id = p_absorber
  on conflict (classe_id, compte_id) do nothing;
  delete from commun.comptes where id = p_absorber;
  update commun.comptes c set
    xp = coalesce((select sum(j.xp) from commun.xp_journal j where j.compte_id = p_garder and j.xp > 0), 0),
    credits = greatest(0, coalesce((select sum(j.xp) from commun.xp_journal j where j.compte_id = p_garder), 0)),
    vu_le = now()
  where c.id = p_garder;
end $$;

-- La page d'une classe (0008), avec les trophées de chaque élève et leur motif.
create or replace function public.commun_prof_classe(p_code text, p_classe uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; c commun.classes;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into c from commun.classes x where x.id = p_classe and x.enseignant_id = v.prof;
  if c.id is null then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  return jsonb_build_object('ok', true,
    'classe', jsonb_build_object('id', c.id, 'nom', c.nom, 'code', c.code, 'ouverte', c.ouverte, 'applications', to_jsonb(c.applications),
      'lien', 'https://babash.github.io/Babash-NSI-SNT/eleve/?classe=' || c.code,
      'tableaux', coalesce((select jsonb_agg(jsonb_build_object('application', a.id, 'nom', a.nom, 'reference', l.reference,
                                     'adresse', case when a.adresse_prof is not null then a.adresse_prof || '#classe=' || l.reference end)
                                     order by a.nom, l.reference)
                              from commun.classes_liens l join commun.applications a on a.id = l.application where l.classe_id = c.id), '[]'::jsonb)),
    'eleves', coalesce((select jsonb_agg(jsonb_build_object(
                 'compte', k.id, 'pseudo', k.pseudo, 'avatar', k.avatar, 'xp', k.xp, 'credits', k.credits, 'vu_le', k.vu_le,
                 'codes', coalesce((select jsonb_agg(x.code_affiche order by x.principal desc) from commun.codes x where x.compte_id = k.id), '[]'::jsonb),
                 'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'gagne_le', g.gagne_le)
                                                           order by g.gagne_le) from commun.hauts_faits_gagnes g where g.compte_id = k.id), '[]'::jsonb),
                 'trophees', coalesce((select jsonb_agg(jsonb_build_object('element', d.element_id, 'nom', e.nom, 'origine', d.origine, 'motif', d.motif,
                                                                           'par', (select x.nom from commun.enseignants x where x.id = d.enseignant_id), 'depuis', d.depuis)
                                                        order by d.depuis)
                                         from commun.elements_debloques d join commun.elements e on e.id = d.element_id
                                        where d.compte_id = k.id and d.origine <> 'achat'), '[]'::jsonb))
               order by lower(k.pseudo))
             from commun.inscriptions i join commun.comptes k on k.id = i.compte_id where i.classe_id = c.id), '[]'::jsonb));
end $$;

-- Le gain (0007), avec un verrou sur le compte pour que le plafond du jour tienne en parallèle.
create or replace function commun.crediter(p_compte uuid, p_app text, p_evenement text, p_cle text, p_xp integer,
                                p_par text, p_motif text default null, p_enseignant uuid default null)
returns integer language plpgsql volatile set search_path = '' as $$
declare v integer := p_xp; deja integer;
begin
  if p_compte is null or v is null or v <= 0 then return 0; end if;
  -- Un verrou sur le compte : deux gains en même temps attendent l'un l'autre,
  -- et le plafond du jour tient (0007 le laissait dépasser en parallèle).
  perform 1 from commun.comptes c where c.id = p_compte for update;
  if p_par in ('application', 'page', 'seance') then
    -- Le plafond du jour, par application (hors hauts faits et attributions).
    select coalesce(sum(j.xp), 0) into deja from commun.xp_journal j
     where j.compte_id = p_compte and j.application = p_app and j.par in ('application', 'page', 'seance')
       and j.cree_le >= date_trunc('day', now(), 'Indian/Mayotte');
    v := least(v, greatest(0, (select a.plafond_xp_jour from commun.applications a where a.id = p_app) - deja));
    if v <= 0 then return 0; end if;
  end if;
  insert into commun.xp_journal (compte_id, application, evenement, cle, xp, motif, enseignant_id, par)
  values (p_compte, p_app, p_evenement, p_cle, v, p_motif, p_enseignant, p_par)
  on conflict (compte_id, application, cle) where cle is not null do nothing;
  if not found then return 0; end if;
  update commun.comptes c set xp = c.xp + v, credits = c.credits + v, vu_le = now() where c.id = p_compte;
  return v;
end $$;

-- Ouvrir son espace (0008), avec l'état « archivée » de chaque classe.
create or replace function public.commun_prof_ouvrir(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; e commun.enseignants;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into e from commun.enseignants x where x.id = v.prof;
  return jsonb_build_object('ok', true, 'nom', e.nom, 'etablissement', e.etablissement,
    'classes', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'nom', c.nom, 'code', c.code, 'ouverte', c.ouverte, 'archivee', c.archivee,
                                 'applications', to_jsonb(c.applications),
                                 'eleves', (select count(*) from commun.inscriptions i where i.classe_id = c.id)) order by c.nom)
                           from commun.classes c where c.enseignant_id = e.id), '[]'::jsonb),
    'applications', coalesce((select jsonb_agg(jsonb_build_object('id', a.id, 'nom', a.nom, 'adresse_prof', a.adresse_prof) order by a.nom)
                                from commun.applications a
                               where exists (select 1 from commun.enseignants_liens l where l.enseignant_id = e.id and l.application = a.id)), '[]'::jsonb),
    'alarme', commun.echecs_heure('commun') > 200);
end $$;

-- Archiver une classe (ou la rouvrir) : archivée, elle est fermée aux
-- inscriptions et rangée à part ; rien n'est effacé.
create function public.commun_prof_archiver_classe(p_code text, p_classe uuid, p_archivee boolean)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  update commun.classes c set archivee = coalesce(p_archivee, true),
         ouverte = case when coalesce(p_archivee, true) then false else c.ouverte end
   where c.id = p_classe;
  return jsonb_build_object('ok', true, 'archivee', coalesce(p_archivee, true));
end $$;
revoke all on function public.commun_prof_archiver_classe(text, uuid, boolean) from public, anon, authenticated;
grant execute on function public.commun_prof_archiver_classe(text, uuid, boolean) to anon;
comment on function public.commun_prof_archiver_classe(text, uuid, boolean) is 'Compte commun, entrée enseignant·e. Archive une classe commune (inscriptions fermées, rangée à part) ou la désarchive ; rien n''est effacé.';

-- Offrir un trophée de la classe (« Les gimmicks de la classe », jamais un
-- compagnon ni un objet d'application, qui se gagnent) à un·e élève de ses
-- classes, avec un motif court, que l'élève lit dans sa planque.
create function public.commun_prof_offrir(p_code text, p_compte uuid, p_element text, p_motif text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; e commun.elements; m text := commun.nettoyer_texte(p_motif, 3, 80);
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into e from commun.elements x where x.id = left(p_element, 62) and x.acces = 'haut_fait' and x.famille = 'classe' and x.actif;
  if e.id is null then
    return jsonb_build_object('ok', false, 'message', 'Seul un trophée de la classe s''offre ; les compagnons et les objets des applications se gagnent.');
  end if;
  -- Les caractères de remplissage invisibles et la marque bidirectionnelle arabe,
  -- que commun.nettoyer_texte laisse passer (relecture du Gardien 36), sont refusés.
  if m is null or m ~ ('[' || chr(1564) || chr(4447) || chr(4448) || chr(6158) || chr(10240) || chr(12644) || chr(65440) || ']') then
    return jsonb_build_object('ok', false, 'message', 'Donne un motif de 3 à 80 caractères, lisible.');
  end if;
  if not commun.eleve_visible(v.prof, p_compte) then
    return jsonb_build_object('ok', false, 'message', 'Cet·te élève n''est dans aucune de tes classes.');
  end if;
  insert into commun.elements_debloques (compte_id, element_id, origine, motif, enseignant_id)
  values (p_compte, e.id, 'enseignant', m, v.prof) on conflict do nothing;
  if not found then return jsonb_build_object('ok', false, 'message', 'Cet·te élève l''a déjà.'); end if;
  return jsonb_build_object('ok', true, 'element', e.id, 'nom', e.nom);
end $$;
revoke all on function public.commun_prof_offrir(text, uuid, text, text) from public, anon, authenticated;
grant execute on function public.commun_prof_offrir(text, uuid, text, text) to anon;
comment on function public.commun_prof_offrir(text, uuid, text, text) is 'Compte commun, entrée enseignant·e. Offre un trophée de la classe (famille classe) à un·e élève de ses classes, avec un motif de 3 à 80 caractères, vu par l''élève et ses enseignant·e·s.';

-- -----------------------------------------------------------------------------
-- G6. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
declare n integer;
begin
  select count(*) into n from commun.elements;
  if n <> 147 then raise exception 'Le catalogue doit avoir 147 éléments (146 et le margouillat), il en a % : arrêt.', n; end if;
  if (select count(*) from commun.elements where acces = 'libre') <> 4
     or (select count(*) from commun.elements where famille = 'classe') <> 9
     or (select count(*) from commun.elements where famille = 'fidelite' and acces = 'haut_fait') <> 4 then
    raise exception 'Les pièces libres (4 avec le margouillat), les 9 trophées de la classe ou les 4 objets de saison manquent : arrêt.';
  end if;
  if exists (select 1 from commun.elements where id in ('tete:bouchon_mamoudzou', 'main:perche_extensible')) then
    raise exception 'Un objet retiré par l''enseignant est au catalogue : arrêt.';
  end if;
  if exists (select 1 from commun.elements where acces = 'credits'
             and prix <> case when emplacement in ('dos', 'autour') then 100 else 40 end) then
    raise exception 'Un prix n''est pas 40 (100 pour le dos et autour) : arrêt.';
  end if;
  if (select count(*) from commun.elements where famille = 'applis' and acces = 'haut_fait') <> 15
     or exists (select 1 from commun.elements e where e.famille = 'applis'
                and (select count(*) from commun.recompenses r where r.element_id = e.id) <> 1) then
    raise exception 'Les 15 objets des applications doivent être débloqués chacun par un haut fait : arrêt.';
  end if;
  if exists (select 1 from commun.elements e where e.acces = 'haut_fait' and coalesce(e.famille, '') not in ('classe', 'fidelite')
             and not exists (select 1 from commun.recompenses r where r.element_id = e.id)) then
    raise exception 'Un objet à gagner n''est la récompense d''aucun haut fait : arrêt.';
  end if;
  if exists (select 1 from commun.hauts_faits h where h.nom ~* '(classement|rang|meilleur|record|affil|de suite|série|top|plus que)'
             or h.description ~* '(classement|rang |meilleur|record|affil|de suite|série|top |plus que)') then
    raise exception 'Un haut fait parle de rang, de série ou de comparaison : arrêt.';
  end if;
  if (select count(*) from commun.activites where application = 'td') < 100
     or (select count(*) from commun.activites where application = 'quizz_nsi') < 20
     or exists (select 1 from commun.activites where application = 'quizz_nsi' and theme is null) then
    raise exception 'Les activités reconnues sont incomplètes : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'commun'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction de commun est appelable par anon ou par authenticated : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%'
             and (has_function_privilege('authenticated', p.oid, 'execute') or not has_function_privilege('anon', p.oid, 'execute')
                  or not p.prosecdef or p.proconfig is null)) then
    raise exception 'Une fonction commun_ n''a pas les bons droits : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r'
             and (not c.relrowsecurity or has_table_privilege('anon', c.oid, 'select, insert, update, delete'))) then
    raise exception 'Une table de commun est ouverte ou sans RLS : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_constraint c where c.contype = 'f' and c.connamespace = 'commun'::regnamespace
             and not exists (select 1 from pg_catalog.pg_index i where i.indrelid = c.conrelid
                             and (i.indkey::int2[])[0:cardinality(c.conkey) - 1] @> c.conkey
                             and (i.indkey::int2[])[0:cardinality(c.conkey) - 1] <@ c.conkey)) then
    raise exception 'Une clé étrangère de commun n''a pas d''index : arrêt.';
  end if;
end $$;

-- =============================================================================
-- H. Le haut à gagner (migration 0014)
-- =============================================================================
do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.elements') is null or not exists (select 1 from commun.elements where id = 'tete:bandana') then
    raise exception 'Le catalogue (0010) manque : l''appliquer d''abord. Arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.emplacements where id = 'haut') or exists (select 1 from commun.elements where emplacement = 'haut') then
    raise exception 'La migration 0014 (le haut à gagner) est déjà là : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- H1. Un emplacement de genre « tenue » : le haut
-- -----------------------------------------------------------------------------
alter table commun.emplacements drop constraint emplacements_genre_check;
alter table commun.emplacements add constraint emplacements_genre_check check (genre in ('objet', 'compagnon', 'tenue'));

insert into commun.emplacements (id, nom, genre, ordre) values
  ('haut', 'Le haut', 'tenue', 10);

comment on table commun.emplacements is
  'Commun. Les emplacements des objets de l''avatar (sur la tête, dans la main…), celui du compagnon, et celui du haut pour les hauts à gagner, ceux du moteur d''avatars du site. L''identité et les tenues (lignée, teint, corps, coiffure, haut, bas, chaussures, couleurs) sont gratuites pour tout avatar, sauf un haut inscrit au catalogue (emplacement haut, genre tenue) : un trophée, porté seulement par qui l''a. Le dessin n''est pas ici : la page le fait avec le moteur. Données d''élèves : non.';
comment on column commun.emplacements.genre is 'objet : un objet porté, un seul par emplacement ; compagnon : l''animal ou le robot qui accompagne l''avatar ; tenue : une pièce de la tenue (le haut) qui se gagne, alors que les autres pièces de la tenue sont libres.';
comment on table commun.elements is
  'Commun. Le catalogue des objets, des compagnons et des hauts à gagner de l''avatar : un identifiant, un nom, une famille et la façon de l''obtenir (libre, gagné par un haut fait, ou acheté avec des crédits). Aucun n''est réservé à une lignée ni à un genre. Le dessin n''est pas ici : le moteur d''avatars le trouve par l''identifiant. Un élément n''est jamais supprimé : retiré du catalogue, il reste à qui l''a. Rempli par la migration du catalogue (0010), sauf le margouillat, et par 0014 pour le haut à gagner. Données d''élèves : non.';

-- -----------------------------------------------------------------------------
-- H2. L'élément : le tee-shirt noir à tête de mort, trophée de la classe
-- -----------------------------------------------------------------------------
insert into commun.elements (id, emplacement, famille, nom, description, acces, prix, ordre) values
  ('haut:tshirt_tete_de_mort', 'haut', 'classe', 'Tee-shirt noir à tête de mort',
   'Un tee-shirt noir, la tête de mort blanche du pavillon de la Flottille : un trophée de la classe.', 'haut_fait', null, 1);

-- -----------------------------------------------------------------------------
-- H3. La vérification de l'avatar : un haut du catalogue doit être à soi
-- -----------------------------------------------------------------------------
-- Vérifie un avatar (la description du moteur d'avatars) pour un compte.
-- Renvoie l'avatar propre, ou null. L'identité et les tenues sont libres pour
-- tout avatar : seule leur forme est vérifiée (un identifiant court, une
-- couleur), et une valeur que le moteur ne connaît pas n'est pas dessinée.
-- Sauf un haut inscrit au catalogue (emplacement haut) : il doit être libre,
-- gagné ou offert à ce compte (0014).
-- Un objet ou un compagnon doit être libre, gagné ou acheté par ce compte.
create or replace function commun.verifier_avatar(p_compte uuid, p_avatar jsonb)
returns jsonb language plpgsql stable set search_path = '' as $$
declare k text; v jsonb;
begin
  if p_avatar is null or jsonb_typeof(p_avatar) <> 'object' or octet_length(p_avatar::text) > 600
     or (p_avatar ->> 'v') is distinct from '1'
     or exists (select 1 from jsonb_object_keys(p_avatar) x
                where x not in ('v', 'lignee', 'teint', 'corps', 'coiffure', 'cheveux', 'haut', 'bas', 'chaussures',
                                'objets', 'fauteuil', 'compagnon', 'couleurs')) then
    return null;
  end if;
  -- L'identité et les tenues : un identifiant court (ou, pour les cheveux, une couleur).
  for k, v in select * from jsonb_each(p_avatar - array['v', 'teint', 'objets', 'fauteuil', 'couleurs']) loop
    if jsonb_typeof(v) <> 'string' or (v #>> '{}') !~ '^([a-z0-9_]{1,30}|#[0-9a-fA-F]{6})$' then return null; end if;
  end loop;
  -- Un haut à gagner (0014) : inscrit au catalogue, il doit être libre, gagné ou offert à ce compte.
  -- Un haut absent du catalogue reste gratuit.
  if p_avatar ? 'haut'
     and exists (select 1 from commun.elements x where x.id = 'haut:' || (p_avatar ->> 'haut'))
     and not exists (select 1 from commun.elements x
                      where x.id = 'haut:' || (p_avatar ->> 'haut')
                        and ((x.acces = 'libre' and x.actif)
                             or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
    return null;
  end if;
  if p_avatar ? 'teint' and ((p_avatar ->> 'teint') !~ '^[1-8]$' or jsonb_typeof(p_avatar -> 'teint') <> 'number') then
    return null;
  end if;
  if p_avatar ? 'fauteuil' and jsonb_typeof(p_avatar -> 'fauteuil') <> 'boolean' then return null; end if;
  if p_avatar ? 'couleurs' then
    if jsonb_typeof(p_avatar -> 'couleurs') <> 'object' then return null; end if;
    for k, v in select * from jsonb_each(p_avatar -> 'couleurs') loop
      if k !~ '^[a-z_]{1,20}$' or jsonb_typeof(v) <> 'string'
         or (v #>> '{}') !~ '^([a-z0-9_]{1,30}|#[0-9a-fA-F]{6})$' then
        return null;
      end if;
    end loop;
  end if;
  -- Les objets : un par emplacement, aucun, ou un objet libre, gagné ou acheté.
  if p_avatar ? 'objets' then
    if jsonb_typeof(p_avatar -> 'objets') <> 'object' then return null; end if;
    for k, v in select * from jsonb_each(p_avatar -> 'objets') loop
      if jsonb_typeof(v) <> 'string'
         or not exists (select 1 from commun.emplacements m where m.id = k and m.genre = 'objet') then
        return null;
      end if;
      continue when (v #>> '{}') = 'aucun';
      if not exists (select 1 from commun.elements x
                      where x.id = k || ':' || (v #>> '{}')
                        and ((x.acces = 'libre' and x.actif)
                             or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
        return null;
      end if;
    end loop;
  end if;
  -- Le compagnon : aucun, ou un compagnon libre (le margouillat), gagné ou offert.
  if p_avatar ? 'compagnon' and (p_avatar ->> 'compagnon') is distinct from 'aucun' then
    if jsonb_typeof(p_avatar -> 'compagnon') <> 'string'
       or not exists (select 1 from commun.elements x
                       where x.id = 'compagnon:' || (p_avatar ->> 'compagnon')
                         and ((x.acces = 'libre' and x.actif)
                              or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
      return null;
    end if;
  end if;
  return p_avatar;
end $$;
revoke all on function commun.verifier_avatar(uuid, jsonb) from public, anon, authenticated;
comment on function commun.verifier_avatar(uuid, jsonb) is 'Commun, interne. L''avatar (description du moteur d''avatars, 600 octets au plus) si ses clés sont connues, ses valeurs bien formées, chaque objet et le compagnon libres ou débloqués pour ce compte, et le haut libre ou débloqué s''il est inscrit au catalogue (0014) ; sinon null. Aucune vérification de lignée ni de genre.';
comment on column commun.comptes.avatar is 'L''avatar porté : la description du moteur d''avatars du site (assets/equipage.js, version 1) : lignée, teint, corps, coiffure, cheveux, haut, bas, chaussures, fauteuil, couleurs (gratuits, pour tout avatar, sauf un haut inscrit au catalogue, qui se gagne), objets (8 emplacements) et compagnon (libres, gagnés ou achetés). Que des identifiants, jamais de texte libre. Vérifié par commun.verifier_avatar. 600 octets au plus.';

-- -----------------------------------------------------------------------------
-- H4. Un compte qui porterait déjà ce haut sans l'avoir reçu : le haut par défaut
-- -----------------------------------------------------------------------------
-- Avant 0014, rien ne vérifiait le haut : il ne pouvait être porté qu'en écrivant la requête à la main.
-- Le haut est retiré de la description (le moteur dessine alors son haut par défaut) ; rien d'autre ne change.
do $$
declare n integer;
begin
  update commun.comptes c set avatar = c.avatar - 'haut'
   where c.avatar ->> 'haut' = 'tshirt_tete_de_mort'
     and not exists (select 1 from commun.elements_debloques d where d.compte_id = c.id and d.element_id = 'haut:tshirt_tete_de_mort');
  get diagnostics n = row_count;
  raise notice 'Comptes qui portaient le tee-shirt à tête de mort sans l''avoir reçu, remis au haut par défaut : %', n;
end $$;

-- -----------------------------------------------------------------------------
-- H5. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
declare src text;
begin
  if (select pg_get_constraintdef(c.oid) from pg_constraint c
       where c.conrelid = 'commun.emplacements'::regclass and c.conname = 'emplacements_genre_check')
     not like '%tenue%' then
    raise exception 'Contrôle final : le genre « tenue » manque. Tout est annulé.';
  end if;
  if (select count(*) from commun.emplacements where genre = 'tenue') <> 1
     or not exists (select 1 from commun.emplacements where id = 'haut' and genre = 'tenue') then
    raise exception 'Contrôle final : l''emplacement du haut est faux. Tout est annulé.';
  end if;
  if not exists (select 1 from commun.elements where id = 'haut:tshirt_tete_de_mort' and emplacement = 'haut'
                   and famille = 'classe' and acces = 'haut_fait' and prix is null and actif)
     or (select count(*) from commun.elements where emplacement = 'haut') <> 1 then
    raise exception 'Contrôle final : le tee-shirt à tête de mort est mal inscrit. Tout est annulé.';
  end if;
  select pg_get_functiondef('commun.verifier_avatar(uuid, jsonb)'::regprocedure) into src;
  if position('''haut:'' ||' in src) = 0 then
    raise exception 'Contrôle final : la vérification du haut manque. Tout est annulé.';
  end if;
  if has_function_privilege('anon', 'commun.verifier_avatar(uuid, jsonb)', 'execute')
     or has_function_privilege('authenticated', 'commun.verifier_avatar(uuid, jsonb)', 'execute') then
    raise exception 'Contrôle final : commun.verifier_avatar est ouverte à l''API. Tout est annulé.';
  end if;
  if exists (select 1 from commun.comptes c where c.avatar ->> 'haut' = 'tshirt_tete_de_mort'
               and not exists (select 1 from commun.elements_debloques d where d.compte_id = c.id and d.element_id = 'haut:tshirt_tete_de_mort')) then
    raise exception 'Contrôle final : un compte porte encore le haut sans l''avoir. Tout est annulé.';
  end if;
end $$;

-- =============================================================================
-- I. « Quizz » avec deux z dans les textes affichés (migration 0015)
-- =============================================================================
do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.activites') is null or not exists (select 1 from commun.elements where id = 'tete:bandana') then
    raise exception 'Le catalogue (0010) manque : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- I1. Les 32 textes : la table, la clé, le texte avant, le texte après
-- -----------------------------------------------------------------------------
-- Une table de travail, effacée à la fin de la transaction.
create temporary table textes_0015 (
  texte  text not null check (texte in ('elements.description', 'hauts_faits.description', 'baremes.nom', 'activites.nom')),
  cle1   text not null,
  cle2   text not null,
  avant  text not null,
  apres  text not null,
  primary key (texte, cle1, cle2)
) on commit drop;

insert into textes_0015 (texte, cle1, cle2, avant, apres) values
  ('elements.description', 'autour:flamme_apprivoisee', '',
   'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.',
   'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.'),
  ('elements.description', 'main:de_flottille', '',
   'Se gagne avec un haut fait : Suis ton premier cours-quiz jusqu’au bout, en classe.',
   'Se gagne avec un haut fait : Suis ton premier cours-quizz jusqu’au bout, en classe.'),
  ('elements.description', 'tete:chapeau_pion', '',
   'Se gagne avec un haut fait : Suis en classe des cours-quiz de trois thèmes différents du programme.',
   'Se gagne avec un haut fait : Suis en classe des cours-quizz de trois thèmes différents du programme.'),
  ('hauts_faits.description', 'quizz_nsi', 'jusqu-au-bout',
   'Suis ton premier cours-quiz jusqu’au bout, en classe.',
   'Suis ton premier cours-quizz jusqu’au bout, en classe.'),
  ('hauts_faits.description', 'quizz_nsi', 'rebond',
   'Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.',
   'Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.'),
  ('hauts_faits.description', 'quizz_nsi', 'tour-du-plateau',
   'Suis en classe des cours-quiz de trois thèmes différents du programme.',
   'Suis en classe des cours-quizz de trois thèmes différents du programme.'),
  ('baremes.nom', 'quizz_nsi', 'cours_quiz_suivi',
   'Cours-quiz suivi jusqu''au bout',
   'Cours-quizz suivi jusqu''au bout'),
  ('activites.nom', 'quizz_nsi', 'quiz:abr',
   'Cours-quiz : Arbres binaires de recherche',
   'Cours-quizz : Arbres binaires de recherche'),
  ('activites.nom', 'quizz_nsi', 'quiz:arbres-binaires',
   'Cours-quiz : Arbres binaires',
   'Cours-quizz : Arbres binaires'),
  ('activites.nom', 'quizz_nsi', 'quiz:binaire',
   'Cours-quiz : Binaire et hexadécimal',
   'Cours-quizz : Binaire et hexadécimal'),
  ('activites.nom', 'quizz_nsi', 'quiz:chaines',
   'Cours-quiz : Chaînes de caractères',
   'Cours-quizz : Chaînes de caractères'),
  ('activites.nom', 'quizz_nsi', 'quiz:conditions-boucles',
   'Cours-quiz : Conditions et boucles',
   'Cours-quizz : Conditions et boucles'),
  ('activites.nom', 'quizz_nsi', 'quiz:dichotomie',
   'Cours-quiz : Recherche dichotomique',
   'Cours-quizz : Recherche dichotomique'),
  ('activites.nom', 'quizz_nsi', 'quiz:dictionnaires',
   'Cours-quiz : Dictionnaires',
   'Cours-quizz : Dictionnaires'),
  ('activites.nom', 'quizz_nsi', 'quiz:fonctions',
   'Cours-quiz : Fonctions',
   'Cours-quizz : Fonctions'),
  ('activites.nom', 'quizz_nsi', 'quiz:gloutons',
   'Cours-quiz : Algorithmes gloutons',
   'Cours-quizz : Algorithmes gloutons'),
  ('activites.nom', 'quizz_nsi', 'quiz:graphes',
   'Cours-quiz : Graphes',
   'Cours-quizz : Graphes'),
  ('activites.nom', 'quizz_nsi', 'quiz:listes',
   'Cours-quiz : Tableaux (listes)',
   'Cours-quizz : Tableaux (listes)'),
  ('activites.nom', 'quizz_nsi', 'quiz:parcours-tableau',
   'Cours-quiz : Parcours d’un tableau',
   'Cours-quizz : Parcours d’un tableau'),
  ('activites.nom', 'quizz_nsi', 'quiz:piles-files',
   'Cours-quiz : Piles et files',
   'Cours-quizz : Piles et files'),
  ('activites.nom', 'quizz_nsi', 'quiz:poo',
   'Cours-quiz : Programmation objet',
   'Cours-quizz : Programmation objet'),
  ('activites.nom', 'quizz_nsi', 'quiz:processus',
   'Cours-quiz : Processus et ordonnancement',
   'Cours-quizz : Processus et ordonnancement'),
  ('activites.nom', 'quizz_nsi', 'quiz:recursivite',
   'Cours-quiz : Récursivité',
   'Cours-quizz : Récursivité'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-conditions-boucles',
   'Cours-quiz : Séance de révision : conditions, boucles, fonctions',
   'Cours-quizz : Séance de révision : conditions, boucles, fonctions'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-piles-files',
   'Cours-quiz : Piles et files',
   'Cours-quizz : Piles et files'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-poo-piles-files',
   'Cours-quiz : POO, piles, files et rappels',
   'Cours-quizz : POO, piles, files et rappels'),
  ('activites.nom', 'quizz_nsi', 'quiz:routage',
   'Cours-quiz : Routage : RIP et OSPF',
   'Cours-quizz : Routage : RIP et OSPF'),
  ('activites.nom', 'quizz_nsi', 'quiz:sql',
   'Cours-quiz : Bases de données et SQL',
   'Cours-quizz : Bases de données et SQL'),
  ('activites.nom', 'quizz_nsi', 'quiz:tri-fusion',
   'Cours-quiz : Tri fusion',
   'Cours-quizz : Tri fusion'),
  ('activites.nom', 'quizz_nsi', 'quiz:tris',
   'Cours-quiz : Tris par sélection et insertion',
   'Cours-quizz : Tris par sélection et insertion'),
  ('activites.nom', 'quizz_nsi', 'quiz:tuples',
   'Cours-quiz : P-uplets (tuples)',
   'Cours-quizz : P-uplets (tuples)'),
  ('activites.nom', 'quizz_nsi', 'quiz:variables',
   'Cours-quiz : Variables et opérateurs',
   'Cours-quizz : Variables et opérateurs');

-- -----------------------------------------------------------------------------
-- I2. Garde-fou : chaque ligne est là, avec exactement le texte attendu
-- -----------------------------------------------------------------------------
do $$
declare n_attendu integer; n_autre integer; ecart text;
begin
  if (select count(*) from textes_0015) <> 32 then
    raise exception 'La liste des textes n''a pas 32 lignes : arrêt, rien n''a été modifié.';
  end if;
  select count(*) filter (where x.courant = x.avant), count(*) filter (where x.courant = x.apres),
         min(case when x.courant is distinct from x.avant then x.texte || ' ' || x.cle1 || ' ' || x.cle2 end)
    into n_attendu, n_autre, ecart
    from (select t.*, case t.texte
             when 'elements.description' then (select e.description from commun.elements e where e.id = t.cle1)
             when 'hauts_faits.description' then (select h.description from commun.hauts_faits h where h.application = t.cle1 and h.id = t.cle2)
             when 'baremes.nom' then (select b.nom from commun.baremes b where b.application = t.cle1 and b.evenement = t.cle2)
             when 'activites.nom' then (select a.nom from commun.activites a where a.application = t.cle1 and a.cle = t.cle2)
           end as courant
            from textes_0015 t) x;
  if n_autre = 32 then
    raise exception 'La migration 0015 (quizz avec deux z) est déjà là : arrêt, rien n''a été modifié.';
  end if;
  if n_attendu <> 32 then
    raise exception 'Une ligne manque ou un texte n''est pas celui attendu (%) : arrêt, rien n''a été modifié.', ecart;
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- I3. Les textes, un par un, par leur clé (seulement s'ils sont exactement ceux attendus)
-- -----------------------------------------------------------------------------
update commun.elements e set description = t.apres from textes_0015 t
 where t.texte = 'elements.description' and e.id = t.cle1 and e.description = t.avant;
update commun.hauts_faits h set description = t.apres from textes_0015 t
 where t.texte = 'hauts_faits.description' and h.application = t.cle1 and h.id = t.cle2 and h.description = t.avant;
update commun.baremes b set nom = t.apres from textes_0015 t
 where t.texte = 'baremes.nom' and b.application = t.cle1 and b.evenement = t.cle2 and b.nom = t.avant;
update commun.activites a set nom = t.apres from textes_0015 t
 where t.texte = 'activites.nom' and a.application = t.cle1 and a.cle = t.cle2 and a.nom = t.avant;

-- -----------------------------------------------------------------------------
-- I4. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
declare n_fait integer; n_reste integer;
begin
  select count(*) filter (where x.courant = x.apres) into n_fait
    from (select t.*, case t.texte
             when 'elements.description' then (select e.description from commun.elements e where e.id = t.cle1)
             when 'hauts_faits.description' then (select h.description from commun.hauts_faits h where h.application = t.cle1 and h.id = t.cle2)
             when 'baremes.nom' then (select b.nom from commun.baremes b where b.application = t.cle1 and b.evenement = t.cle2)
             when 'activites.nom' then (select a.nom from commun.activites a where a.application = t.cle1 and a.cle = t.cle2)
           end as courant
            from textes_0015 t) x;
  n_reste := (select count(*) from commun.elements where nom ~* 'quiz(?!z)' or description ~* 'quiz(?!z)')
          + (select count(*) from commun.hauts_faits where nom ~* 'quiz(?!z)' or description ~* 'quiz(?!z)' or coalesce(indice, '') ~* 'quiz(?!z)')
          + (select count(*) from commun.baremes where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.activites where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.emplacements where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.applications where nom ~* 'quiz(?!z)');
  if n_fait <> 32 or n_reste <> 0 then
    raise exception 'Contrôle final : % texte(s) sur 32 à deux z, % texte(s) encore à un z. Tout est annulé.', n_fait, n_reste;
  end if;
end $$;

commit;
