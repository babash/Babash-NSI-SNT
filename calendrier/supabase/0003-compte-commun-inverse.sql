begin;
-- =============================================================================
--  Calendrier des vacances : retour en arrière de vacances_0003_compte_commun
--  Fichier : calendrier/supabase/0003-compte-commun-inverse.sql (T294)
--  Fabriqué par scripts/calendrier_inverse_0003.py : ne pas modifier à la main.
-- =============================================================================
--  Remet le Calendrier tel que vacances_0001 et 0002 l'ont laissé : les 5
--  fonctions de 0001 mot pour mot, les commentaires de vacances.eleves, le code
--  du Calendrier obligatoire, les connecteurs de commun.applications vides ;
--  retire les 3 fonctions d'entrée et les 7 fonctions internes de 0003.
--
--  Il REFUSE, sans rien modifier, dès qu'un compte du Calendrier est relié au
--  compte commun, qu'un gain ou un haut fait du Calendrier a été accordé, ou
--  qu'un compte du Calendrier n'a pas de code (né de la planque) : il ne retire
--  jamais rien à un·e élève. Il n'efface aucune ligne.
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regprocedure('public.cv_entrer_commun(uuid, text)') is null then
    raise exception 'vacances_0003 n''est pas là (cv_entrer_commun manque) : rien à défaire, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.liens l where l.application = 'vacances') then
    raise exception 'Des comptes du Calendrier sont reliés au compte commun : retour refusé, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.hauts_faits_gagnes g where g.application = 'vacances')
     or exists (select 1 from commun.xp_journal j where j.application = 'vacances') then
    raise exception 'Des crédits ou des hauts faits du Calendrier ont été accordés : retour refusé, rien n''a été modifié.';
  end if;
  if exists (select 1 from vacances.eleves e where e.code is null) then
    raise exception 'Des comptes du Calendrier sont nés de la planque (sans code du Calendrier) : retour refusé, rien n''a été modifié.';
  end if;
end $$;

update commun.applications set fn_par_code = null, fn_par_id = null, fn_hauts_faits = null, fn_effacer = null where id = 'vacances';

drop function public.cv_entrer_commun(uuid, text);
drop function public.cv_relier_planque(uuid, uuid);
drop function public.cv_calendrier_sans_compte(text);

create or replace function public.cv_connexion(p_code text)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare k text := vacances.normaliser_code(left(coalesce(p_code, ''), 60)); e vacances.eleves;
begin
  if not commun.essai_permis('vacances', 'eleve', 20) then
    return json_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu, ou demande ton code à ton enseignant·e.');
  end if;
  select * into e from vacances.eleves x where x.code = k;
  if e.id is null then
    perform commun.noter_echec('vacances', 'eleve');
    perform pg_sleep(0.3);
    return json_build_object('ok', false, 'message', 'Ce code n''existe pas. Vérifie-le dans ton cahier.');
  end if;
  perform vacances.menage_si_besoin();
  return json_build_object('ok', true, 'pseudo', e.pseudo, 'code_affiche', e.code_affiche, 'jeton', vacances.ouvrir_session(e.id),
    'calendriers', coalesce((select json_agg(json_build_object('id', c.id, 'nom', c.nom, 'debut', c.debut, 'fin', c.fin) order by c.debut desc)
                             from vacances.inscriptions i join vacances.calendriers c on c.id = i.calendrier_id
                            where i.eleve_id = e.id), '[]'::json));
end $$;

create or replace function public.cv_reprise(p_jeton uuid)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := vacances.eleve_par_jeton(p_jeton); e vacances.eleves;
begin
  if v is null then
    return json_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  select * into e from vacances.eleves x where x.id = v;
  return json_build_object('ok', true, 'pseudo', e.pseudo, 'code_affiche', e.code_affiche,
    'calendriers', coalesce((select json_agg(json_build_object('id', c.id, 'nom', c.nom, 'debut', c.debut, 'fin', c.fin) order by c.debut desc)
                             from vacances.inscriptions i join vacances.calendriers c on c.id = i.calendrier_id
                            where i.eleve_id = v), '[]'::json));
end $$;

create or replace function public.cv_resultat(p_jeton uuid, p_calendrier uuid, p_numero integer, p_niveau integer,
  p_reussi boolean, p_etoiles integer, p_essais integer, p_coups_de_pouce integer, p_duree_s integer)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := vacances.eleve_par_jeton(p_jeton); s vacances.cases; dl smallint; t boolean;
begin
  if v is null then
    return json_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code. Ta partie est gardée sur ce téléphone.');
  end if;
  if p_niveau is null or p_niveau not between 1 and 3 or p_reussi is null
     or p_etoiles is null or p_etoiles not between 0 and p_niveau
     or p_essais is null or p_essais not between 0 and 500
     or p_coups_de_pouce is null or p_coups_de_pouce not between 0 and 100
     or p_duree_s is null or p_duree_s not between 0 and 86400 then
    return json_build_object('ok', false, 'message', 'Résultat illisible : il n''a pas été gardé.');
  end if;
  if not exists (select 1 from vacances.inscriptions i where i.eleve_id = v and i.calendrier_id = p_calendrier) then
    return json_build_object('ok', false, 'message', 'Tu n''es pas dans ce calendrier.');
  end if;
  select * into s from vacances.cases x where x.calendrier_id = p_calendrier and x.numero = p_numero;
  if s.numero is null or s.jour > vacances.jour() then
    return json_build_object('ok', false, 'message', 'Cette case n''est pas encore ouverte.');
  end if;
  select c.delai_correction into dl from vacances.calendriers c where c.id = p_calendrier;
  t := vacances.jour() < s.jour + dl;
  insert into vacances.resultats as r (eleve_id, calendrier_id, numero, niveau, reussi, etoiles, essais, coups_de_pouce, duree_s, dans_les_temps)
  values (v, p_calendrier, p_numero, p_niveau, p_reussi, case when p_reussi then p_etoiles else 0 end,
          p_essais, p_coups_de_pouce, p_duree_s, t)
  on conflict (eleve_id, calendrier_id, numero, niveau) do update set
    reussi = excluded.reussi, etoiles = excluded.etoiles, essais = excluded.essais,
    coups_de_pouce = excluded.coups_de_pouce, duree_s = excluded.duree_s,
    dans_les_temps = excluded.dans_les_temps, fait_le = now()
  -- on ne remplace un résultat que par un meilleur : rien ne se perd
  where (excluded.reussi and not r.reussi)
     or (excluded.reussi = r.reussi and excluded.dans_les_temps >= r.dans_les_temps and excluded.etoiles > r.etoiles)
     or (excluded.dans_les_temps and not r.dans_les_temps and excluded.reussi);
  return json_build_object('ok', true, 'etat', vacances.etat(v, p_calendrier));
end $$;

create or replace function public.cv_effacer_moi(p_jeton uuid)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := vacances.eleve_par_jeton(p_jeton);
begin
  if v is null then
    return json_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  delete from vacances.eleves e where e.id = v;
  return json_build_object('ok', true);
end $$;

create or replace function vacances.menage_si_besoin()
returns integer language plpgsql volatile set search_path = '' as $$
declare n integer := 0;
begin
  update vacances.menage set fait_le = now() where fait_le < now() - interval '1 hour';
  if found then
    delete from vacances.resultats r using vacances.calendriers c
     where r.calendrier_id = c.id and c.fin < vacances.jour() - interval '12 months';
    delete from vacances.calendriers c where c.fin < vacances.jour() - interval '12 months';
    -- les espaces sans ouverture depuis 24 mois, avec leurs calendriers et leurs résultats
    delete from vacances.resultats r using vacances.calendriers c, vacances.enseignants e
     where r.calendrier_id = c.id and c.enseignant_id = e.id and e.vu_le < now() - interval '24 months';
    delete from vacances.enseignants e where e.vu_le < now() - interval '24 months';
    with efface as (delete from vacances.eleves e where e.vu_le < now() - interval '12 months' returning 1)
    select count(*)::integer into n from efface;
    delete from vacances.sessions s where s.vu_le < now() - interval '30 days';
  end if;
  return n;
end $$;

comment on table vacances.eleves is
  'Calendrier des vacances. Un compte par élève : son prénom ou son pseudo et son code (2 mots et 3 chiffres). Effacé 12 mois après la dernière visite. Données d''élèves : oui.';
comment on column vacances.eleves.pseudo is 'Le prénom ou le pseudo choisi par l''élève, de 2 à 24 caractères. Jamais le nom de famille.';
comment on column vacances.eleves.code is 'Le code sous sa forme canonique (DOMINOJOKER482). Secret : seules la fonction de l''élève et celles de ses enseignant·e·s le renvoient.';
comment on column vacances.eleves.code_affiche is 'Le même code tel qu''on l''affiche (DOMINO-JOKER-482).';
comment on column vacances.eleves.compte_commun is 'Vide aujourd''hui : le compte commun à toutes les applications (T101), quand il existera.';
comment on function vacances.menage_si_besoin() is 'Calendrier des vacances, interne. Le ménage, au premier usage après l''échéance : comptes (12 mois), calendriers (12 mois après la fin), espaces enseignant·e·s (24 mois), sessions (30 jours).';
comment on function public.cv_connexion(text) is 'Calendrier des vacances, entrée. Entre avec son code ; renvoie un jeton et ses calendriers. 20 échecs au plus par heure et par réseau.';
comment on function public.cv_reprise(uuid) is 'Calendrier des vacances, entrée. Avec le jeton : pseudo, code et calendriers.';
comment on function public.cv_resultat(uuid, uuid, integer, integer, boolean, integer, integer, integer, integer) is 'Calendrier des vacances, entrée. Avec le jeton : garde le résultat d''une partie (le meilleur reste) et renvoie l''état à jour.';
comment on function public.cv_effacer_moi(uuid) is 'Calendrier des vacances, entrée. Avec le jeton : efface le compte, ses inscriptions et ses résultats.';

drop function vacances.accorder(uuid);
drop function vacances.hauts_faits_de(uuid);
drop function vacances.eleves_du_meme_compte(uuid);
drop function vacances.lien_commun(uuid);
drop function vacances.cc_par_code(text);
drop function vacances.cc_par_id(uuid);
drop function vacances.cc_effacer(uuid);

alter table vacances.eleves drop constraint eleves_code_complet;
alter table vacances.eleves alter column code set not null, alter column code_affiche set not null;

do $$
begin
  if (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%'
      and p.prosecdef and has_function_privilege('anon', p.oid, 'execute') and not has_function_privilege('authenticated', p.oid, 'execute')) <> 22 then
    raise exception 'Les 22 fonctions d''entrée de 0001 ne sont pas retrouvées : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'vacances'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction interne de vacances est appelable par l''API : arrêt, rien n''a été modifié.';
  end if;
end $$;

commit;
