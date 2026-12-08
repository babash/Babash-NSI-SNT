begin;
-- =============================================================================
--  Calendrier des vacances, migration 0004 : un calendrier dure 35 jours au plus
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Nom de migration : vacances_0004_duree_35_jours
--  Fichier : calendrier/supabase/0004-duree-35-jours.sql du dépôt du site (T298)
-- =============================================================================
--  PROPOSITION : rien n'est appliqué. Écrit le 8/12 (T298) ; à relire par un
--  Gardien, puis à montrer à l'enseignant, qui le colle lui-même.
--  Décision de l'enseignant (8/12 au soir) : les vacances de Noël à Mayotte
--  vont du 11 décembre au 11 janvier (32 jours) ; « 35 jours pour le moment,
--  infini dans le futur ».
--  Indépendante de vacances_0003 : elle se colle avant ou après, seule.
--  Suppose vacances_0001 (et 0002) en base.
--
--  Ce qu'elle change (tous les endroits où la durée est écrite) :
--   - la contrainte vacances.calendriers.calendriers_check : fin - debut <= 29
--     devient <= 34 (35 jours, début compris) ;
--   - la contrainte vacances.cases.cases_numero_check : numero de 1 à 600
--     devient de 1 à 700. Elle découle de la durée : 20 thèmes au plus, une
--     case par thème et par jour (mode chaque_theme), soit 20 × 30 = 600 hier,
--     20 × 35 = 700 maintenant ;
--   - les fonctions public.cv_prof_creer_calendrier et
--     public.cv_prof_modifier_calendrier : le contrôle des dates (> 29 devient
--     > 34) et leur message (« 35 jours au plus ») ; le reste de leur texte est
--     celui de vacances_0001, mot pour mot ; même nom, mêmes paramètres, mêmes
--     droits ;
--   - les commentaires qui disaient « 30 jours au plus ».
--  Les autres « 30 » du schéma vacances ne sont pas liés à la durée d'un
--  calendrier, et ne changent pas : sessions effacées après 30 jours sans
--  usage, 30 échecs par heure et par réseau (liens de calendrier), jauge
--  rafraîchie toutes les 30 s (page). Ni le rang d'un exercice (1 à 99 : 35
--  au plus par thème), ni le reste ne dépendent de la durée.
--  Ce qu'elle ne touche pas : aucune ligne (les calendriers et les cases
--  existants restent tels quels ; un calendrier existant peut ensuite être
--  allongé jusqu'à 35 jours par « Modifier ») ; aucune table nouvelle ;
--  aucune donnée d'élève ; aucune autre fonction ; le compte commun.
--  Retour en arrière : 0004-duree-35-jours-inverse.sql (refusé dès qu'un
--  calendrier dure plus de 30 jours ou qu'une case a un numéro au-delà de
--  600). Vérification en lecture : 0004-duree-35-jours-verification.sql.
-- =============================================================================

do $$
declare d text; n text;
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('vacances.calendriers') is null or to_regclass('vacances.cases') is null
     or to_regprocedure('public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)') is null
     or to_regprocedure('public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)') is null then
    raise exception 'Ce n''est pas la bonne base (le Calendrier des vacances n''y est pas) : arrêt, rien n''a été modifié.';
  end if;
  select pg_catalog.pg_get_constraintdef(c.oid) into d from pg_catalog.pg_constraint c
   where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check';
  select pg_catalog.pg_get_constraintdef(c.oid) into n from pg_catalog.pg_constraint c
   where c.conrelid = 'vacances.cases'::regclass and c.conname = 'cases_numero_check';
  if d like '%<= 34%' then
    raise exception 'vacances_0004 est déjà collée (un calendrier dure déjà 35 jours au plus) : arrêt, rien n''a été modifié.';
  end if;
  if d is distinct from 'CHECK (((fin >= debut) AND ((fin - debut) <= 29)))'
     or n is distinct from 'CHECK (((numero >= 1) AND (numero <= 600)))' then
    raise exception 'Les contraintes de durée ne sont pas celles de vacances_0001 (%, %) : arrêt, rien n''a été modifié.', d, n;
  end if;
end $$;

-- Les deux contraintes de durée.
alter table vacances.calendriers drop constraint calendriers_check;
alter table vacances.calendriers add constraint calendriers_check check (fin >= debut and fin - debut <= 34);
alter table vacances.cases drop constraint cases_numero_check;
alter table vacances.cases add constraint cases_numero_check check (numero between 1 and 700);

-- Créer un calendrier : 35 jours au plus (vacances_0001, mot pour mot, sauf la durée).
create or replace function public.cv_prof_creer_calendrier(p_code text, p_nom text, p_debut date, p_fin date,
  p_themes text[], p_mode text default 'alternance', p_affichage_classe text default 'jauge')
returns json language plpgsql volatile security definer set search_path = '' as $$
declare p record; nm text := vacances.nettoyer(p_nom, 2, 60); cal uuid; ch text;
begin
  select * into p from vacances.verifier_enseignant(p_code);
  if p.prof is null then return json_build_object('ok', false, 'message', p.message); end if;
  if nm is null then return json_build_object('ok', false, 'message', 'Donne au calendrier un nom de 2 à 60 caractères.'); end if;
  if p_debut is null or p_fin is null or p_fin < p_debut or p_fin - p_debut > 34 then
    return json_build_object('ok', false, 'message', 'Les dates ne vont pas : la fin suit le début, et le calendrier dure 35 jours au plus.');
  end if;
  if p_debut < vacances.jour() or p_debut > vacances.jour() + 366 then
    return json_build_object('ok', false, 'message', 'Le premier jour est aujourd''hui au plus tôt, et dans un an au plus tard.');
  end if;
  if p_themes is null or cardinality(p_themes) not between 1 and 20 then
    return json_build_object('ok', false, 'message', 'Choisis de 1 à 20 thèmes.');
  end if;
  foreach ch in array p_themes loop
    if ch is null or ch !~ '^[a-z0-9]+(-[a-z0-9]+)*$' or char_length(ch) > 60 then
      return json_build_object('ok', false, 'message', 'Un identifiant de thème est illisible.');
    end if;
  end loop;
  if (select count(distinct x) from unnest(p_themes) x) <> cardinality(p_themes) then
    return json_build_object('ok', false, 'message', 'Un thème est choisi deux fois.');
  end if;
  if coalesce(p_mode, '') not in ('alternance', 'chaque_theme') or coalesce(p_affichage_classe, '') not in ('jauge', 'aucun') then
    return json_build_object('ok', false, 'message', 'Réglage illisible.');
  end if;
  insert into vacances.calendriers (enseignant_id, nom, code, debut, fin, themes, mode, affichage_classe)
  values (p.prof, nm, vacances.nouveau_code_calendrier(), p_debut, p_fin, p_themes, p_mode, p_affichage_classe)
  returning id into cal;
  perform vacances.generer_cases(cal, p_debut);
  return json_build_object('ok', true, 'id', cal, 'code', (select c.code from vacances.calendriers c where c.id = cal),
    'cases', (select count(*) from vacances.cases x where x.calendrier_id = cal));
end $$;

-- Modifier un calendrier : 35 jours au plus (vacances_0001, mot pour mot, sauf la durée).
create or replace function public.cv_prof_modifier_calendrier(p_code text, p_calendrier uuid, p_nom text, p_debut date, p_fin date,
  p_themes text[], p_mode text, p_affichage_classe text)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare p record; c vacances.calendriers; nm text := vacances.nettoyer(p_nom, 2, 60); ch text; commence boolean;
begin
  select * into p from vacances.verifier_enseignant(p_code);
  if p.prof is null then return json_build_object('ok', false, 'message', p.message); end if;
  select * into c from vacances.calendriers x where x.id = p_calendrier and x.enseignant_id = p.prof;
  if c.id is null then return json_build_object('ok', false, 'message', 'Ce calendrier n''est pas dans ton espace.'); end if;
  if nm is null then return json_build_object('ok', false, 'message', 'Donne au calendrier un nom de 2 à 60 caractères.'); end if;
  commence := vacances.jour() >= c.debut;
  if commence and p_debut is distinct from c.debut then
    return json_build_object('ok', false, 'message', 'Le calendrier a commencé : son premier jour ne change plus.');
  end if;
  if p_debut is null or p_fin is null or p_fin < p_debut or p_fin - p_debut > 34 then
    return json_build_object('ok', false, 'message', 'Les dates ne vont pas : la fin suit le début, et le calendrier dure 35 jours au plus.');
  end if;
  if not commence and p_debut < vacances.jour() then
    return json_build_object('ok', false, 'message', 'Le premier jour est aujourd''hui au plus tôt.');
  end if;
  if commence and p_fin < vacances.jour() and p_fin <> c.fin then
    return json_build_object('ok', false, 'message', 'La fin ne peut pas être avant aujourd''hui : les cases déjà ouvertes restent.');
  end if;
  if p_themes is null or cardinality(p_themes) not between 1 and 20
     or (select count(distinct x) from unnest(p_themes) x) <> cardinality(p_themes) then
    return json_build_object('ok', false, 'message', 'Choisis de 1 à 20 thèmes, chacun une fois.');
  end if;
  foreach ch in array p_themes loop
    if ch is null or ch !~ '^[a-z0-9]+(-[a-z0-9]+)*$' or char_length(ch) > 60 then
      return json_build_object('ok', false, 'message', 'Un identifiant de thème est illisible.');
    end if;
  end loop;
  if coalesce(p_mode, '') not in ('alternance', 'chaque_theme') or coalesce(p_affichage_classe, '') not in ('jauge', 'aucun') then
    return json_build_object('ok', false, 'message', 'Réglage illisible.');
  end if;
  update vacances.calendriers x set nom = nm, debut = p_debut, fin = p_fin, themes = p_themes,
    mode = p_mode, affichage_classe = p_affichage_classe where x.id = c.id;
  perform vacances.generer_cases(c.id, case when commence then vacances.jour() + 1 else least(c.debut, p_debut) end);
  return json_build_object('ok', true, 'cases', (select count(*) from vacances.cases x where x.calendrier_id = c.id));
end $$;

comment on table vacances.calendriers is
  'Calendrier des vacances. Les calendriers des enseignant·e·s : nom, dates (35 jours au plus), thèmes, réglages et code public du lien d''inscription. Effacé, avec ses cases et ses résultats, 12 mois après sa date de fin. Données d''élèves : non.';
comment on column vacances.calendriers.fin is 'Le dernier jour, à l''heure de Mayotte : 35 jours au plus, début compris.';
comment on column vacances.cases.numero is 'Le numéro de la case dans le calendrier (1 à 700 : 20 thèmes, une case par thème et par jour, 35 jours) ; il ne change jamais.';
comment on function public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text) is 'Calendrier des vacances, entrée. Avec le code enseignant·e : crée un calendrier (35 jours au plus) et ses cases.';

-- Le contrôle final : sinon, tout est annulé.
do $$
begin
  if (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
       where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check')
     is distinct from 'CHECK (((fin >= debut) AND ((fin - debut) <= 34)))'
     or (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
          where c.conrelid = 'vacances.cases'::regclass and c.conname = 'cases_numero_check')
     is distinct from 'CHECK (((numero >= 1) AND (numero <= 700)))' then
    raise exception 'Les contraintes ne sont pas celles attendues : tout est annulé, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p
              where p.oid in ('public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure,
                              'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure)
                and (not p.prosecdef or not has_function_privilege('anon', p.oid, 'execute')
                     or has_function_privilege('authenticated', p.oid, 'execute')
                     or p.prosrc not like '%p_fin - p_debut > 34 then%')) then
    raise exception 'Les deux fonctions du calendrier ne sont pas celles attendues (droits ou texte) : tout est annulé, rien n''a été modifié.';
  end if;
end $$;
commit;
