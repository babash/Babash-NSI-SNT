begin;
-- =============================================================================
--  Calendrier des vacances : retour en arrière de vacances_0004 (35 jours)
--  Fichier : calendrier/supabase/0004-duree-35-jours-inverse.sql (T298)
-- =============================================================================
--  NE PAS COLLER sans décision de l'enseignant : c'est le retour en arrière.
--  Remet la durée de vacances_0001 : 30 jours au plus, cases numérotées de 1 à
--  600, les deux fonctions et les commentaires mot pour mot.
--  Refusé, sans rien modifier, dès qu'un calendrier dure plus de 30 jours ou
--  qu'une case a un numéro au-delà de 600 : il n'efface ni ne raccourcit rien.
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('vacances.calendriers') is null
     or (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
          where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check') not like '%<= 34%' then
    raise exception 'vacances_0004 n''est pas là : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from vacances.calendriers x where x.fin - x.debut > 29)
     or exists (select 1 from vacances.cases x where x.numero > 600) then
    raise exception 'Un calendrier dure plus de 30 jours (ou a plus de 600 cases) : le retour en arrière le refuserait. Le raccourcir d''abord. Arrêt, rien n''a été modifié.';
  end if;
end $$;

-- Les deux contraintes de durée de vacances_0001.
alter table vacances.calendriers drop constraint calendriers_check;
alter table vacances.calendriers add constraint calendriers_check check (fin >= debut and fin - debut <= 29);
alter table vacances.cases drop constraint cases_numero_check;
alter table vacances.cases add constraint cases_numero_check check (numero between 1 and 600);

-- Créer un calendrier (vacances_0001, mot pour mot).
create or replace function public.cv_prof_creer_calendrier(p_code text, p_nom text, p_debut date, p_fin date,
  p_themes text[], p_mode text default 'alternance', p_affichage_classe text default 'jauge')
returns json language plpgsql volatile security definer set search_path = '' as $$
declare p record; nm text := vacances.nettoyer(p_nom, 2, 60); cal uuid; ch text;
begin
  select * into p from vacances.verifier_enseignant(p_code);
  if p.prof is null then return json_build_object('ok', false, 'message', p.message); end if;
  if nm is null then return json_build_object('ok', false, 'message', 'Donne au calendrier un nom de 2 à 60 caractères.'); end if;
  if p_debut is null or p_fin is null or p_fin < p_debut or p_fin - p_debut > 29 then
    return json_build_object('ok', false, 'message', 'Les dates ne vont pas : la fin suit le début, et le calendrier dure 30 jours au plus.');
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

-- Modifier un calendrier (vacances_0001, mot pour mot).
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
  if p_debut is null or p_fin is null or p_fin < p_debut or p_fin - p_debut > 29 then
    return json_build_object('ok', false, 'message', 'Les dates ne vont pas : la fin suit le début, et le calendrier dure 30 jours au plus.');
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
  'Calendrier des vacances. Les calendriers des enseignant·e·s : nom, dates (30 jours au plus), thèmes, réglages et code public du lien d''inscription. Effacé, avec ses cases et ses résultats, 12 mois après sa date de fin. Données d''élèves : non.';
comment on column vacances.calendriers.fin is 'Le dernier jour, à l''heure de Mayotte : 30 jours au plus, début compris.';
comment on column vacances.cases.numero is 'Le numéro de la case dans le calendrier ; il ne change jamais.';
comment on function public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text) is 'Calendrier des vacances, entrée. Avec le code enseignant·e : crée un calendrier (30 jours au plus) et ses cases.';

-- Le contrôle final : sinon, tout est annulé.
do $$
begin
  if (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
       where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check')
     is distinct from 'CHECK (((fin >= debut) AND ((fin - debut) <= 29)))'
     or (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
          where c.conrelid = 'vacances.cases'::regclass and c.conname = 'cases_numero_check')
     is distinct from 'CHECK (((numero >= 1) AND (numero <= 600)))' then
    raise exception 'Les contraintes ne sont pas celles attendues : tout est annulé, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p
              where p.oid in ('public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure,
                              'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure)
                and (not p.prosecdef or not has_function_privilege('anon', p.oid, 'execute')
                     or has_function_privilege('authenticated', p.oid, 'execute')
                     or p.prosrc not like '%p_fin - p_debut > 29 then%')) then
    raise exception 'Les deux fonctions du calendrier ne sont pas celles attendues (droits ou texte) : tout est annulé, rien n''a été modifié.';
  end if;
end $$;
commit;
