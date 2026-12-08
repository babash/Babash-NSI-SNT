begin;
-- =============================================================================
--  Base unique : retour en arrière de 0010 (le catalogue)
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Fichier : supabase/0010-catalogue-inverse.sql du dépôt du site (T276)
-- =============================================================================
--  NE PAS COLLER sans décision de l'enseignant : c'est le retour en arrière.
--  Rend le schéma commun tel qu'avant 0010 (0007 v2.3 et 0008) :
--   - retire les 2 fonctions d'entrée de 0010 (commun_prof_offrir,
--     commun_prof_archiver_classe) ;
--   - remet mot pour mot les 5 fonctions que 0010 avait remplacées
--     (commun.crediter, commun.fiche, commun.fusionner : 0007 ;
--     public.commun_prof_ouvrir, public.commun_prof_classe : 0008) ;
--     leurs droits et leurs commentaires n'avaient pas changé ;
--   - vide le catalogue (sauf le margouillat de 0007), les hauts faits, les
--     récompenses et les activités reconnues ;
--   - retire les colonnes motif, enseignant_id (elements_debloques), archivee
--     (classes) et theme (activites), et les 10 index de 0010 ;
--   - remet le contrôle de l'origine d'un déblocage et son commentaire de 0007.
--  Refusé, sans rien modifier :
--   - si 0014 est là (passer d'abord 0014-haut-a-gagner-inverse.sql) ;
--   - dès qu'un élément a été débloqué, acheté ou offert, qu'un haut fait a
--     été gagné, ou qu'une classe est archivée : rien n'est jamais retiré à
--     un·e élève ni à un·e enseignant·e ;
--   - si le Calendrier des vacances est relié au compte commun
--     (vacances_0003 : public.cv_entrer_commun existe) : ses fonctions
--     accordent les hauts faits et les crédits de 0010, avec le verrou de
--     commun.crediter ; défaire d'abord vacances_0003
--     (calendrier/supabase/0003-compte-commun-inverse.sql). Garde ajoutée
--     par T298 : vacances_0003 n'ajoute rien au catalogue, la garde suivante
--     ne le voyait donc pas ;
--   - si une autre migration a ajouté au catalogue (0011, 0012 ou une
--     suivante) : le catalogue doit être exactement celui de 0010.
--  Données d'élèves : aucune n'est lue ni effacée (les refus le garantissent).
--  Essayé en local (T276) : après 0007, 0008, 0010 puis cet inverse,
--  l'empreinte du schéma commun (scripts/supabase_empreinte_commun.sql) est
--  identique à celle d'avant 0010 ; 0010 se recolle ensuite.
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regprocedure('public.commun_prof_offrir(text, uuid, text, text)') is null
     or to_regprocedure('public.commun_prof_archiver_classe(text, uuid, boolean)') is null then
    raise exception 'La migration 0010 n''est pas là : arrêt, rien n''a été modifié.';
  end if;
  if to_regprocedure('public.cv_entrer_commun(uuid, text)') is not null then
    raise exception 'Le Calendrier des vacances est relié au compte commun (vacances_0003) : défaire d''abord vacances_0003 (calendrier/supabase/0003-compte-commun-inverse.sql). Arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.emplacements where id = 'haut') then
    raise exception 'La migration 0014 est là : passer d''abord 0014-haut-a-gagner-inverse.sql. Arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.elements_debloques) or exists (select 1 from commun.hauts_faits_gagnes) then
    raise exception 'Des éléments ont été débloqués, achetés ou offerts, ou des hauts faits gagnés : le retour en arrière les retirerait. Arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.classes where archivee) then
    raise exception 'Une classe est archivée : la désarchiver d''abord. Arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.elements) <> 147 or (select count(*) from commun.hauts_faits) <> 33
     or (select count(*) from commun.recompenses) <> 21 or (select count(*) from commun.activites) <> 134
     or (select count(*) from commun.emplacements) <> 9 then
    raise exception 'Le catalogue n''est pas exactement celui de 0010 (une autre migration y a ajouté) : défaire d''abord cette migration. Arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%') <> 35 then
    raise exception 'Les fonctions commun_ ne sont pas exactement celles de 0007, 0008 et 0010 : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 1. Les deux fonctions d'entrée de 0010
-- -----------------------------------------------------------------------------
drop function public.commun_prof_offrir(text, uuid, text, text);
drop function public.commun_prof_archiver_classe(text, uuid, boolean);

-- -----------------------------------------------------------------------------
-- 2. Les cinq fonctions remplacées par 0010, mot pour mot (0007 v2.3 et 0008)
-- -----------------------------------------------------------------------------
create or replace function commun.crediter(p_compte uuid, p_app text, p_evenement text, p_cle text, p_xp integer,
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
    'trophees', coalesce((select jsonb_agg(jsonb_build_object('element', d.element_id, 'origine', d.origine, 'depuis', d.depuis) order by d.depuis)
                            from commun.elements_debloques d where d.compte_id = p_compte and d.origine <> 'achat'), '[]'::jsonb),
    'journal', coalesce((select jsonb_agg(jsonb_build_object('le', j.cree_le, 'application', j.application, 'evenement', j.evenement,
                                                            'nom', coalesce(t.nom, b.nom), 'credits', j.xp, 'motif', j.motif) order by j.cree_le desc)
                           from (select * from commun.xp_journal x where x.compte_id = p_compte order by x.cree_le desc limit 100) j
                           left join commun.baremes b on b.application = j.application and b.evenement = j.evenement
                           left join commun.activites t on t.application = j.application and t.cle = j.cle), '[]'::jsonb),
    'cree_le', c.cree_le);
end $$;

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

create or replace function public.commun_prof_ouvrir(p_code text)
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
                                                           order by g.gagne_le) from commun.hauts_faits_gagnes g where g.compte_id = k.id), '[]'::jsonb))
               order by lower(k.pseudo))
             from commun.inscriptions i join commun.comptes k on k.id = i.compte_id where i.classe_id = c.id), '[]'::jsonb));
end $$;

-- -----------------------------------------------------------------------------
-- 3. Le catalogue d'avant : le margouillat seul
-- -----------------------------------------------------------------------------
delete from commun.recompenses;
delete from commun.hauts_faits;
delete from commun.activites;
delete from commun.elements where id <> 'compagnon:margouillat';

-- -----------------------------------------------------------------------------
-- 4. Les colonnes, les index et le contrôle de 0010
-- -----------------------------------------------------------------------------
drop index commun.comptes_origine;
drop index commun.codes_application;
drop index commun.elements_emplacement;
drop index commun.hauts_faits_gagnes_haut_fait;
drop index commun.elements_debloques_element;
drop index commun.activites_evenement;
drop index commun.xp_journal_application;
drop index commun.xp_journal_enseignant;
drop index commun.classes_liens_application;
drop index commun.elements_debloques_enseignant;
alter table commun.activites drop column theme;
alter table commun.classes drop column archivee;
alter table commun.elements_debloques
  drop constraint elements_debloques_motif_offert,
  drop column motif,
  drop column enseignant_id,
  drop constraint elements_debloques_origine_check,
  add constraint elements_debloques_origine_check check (origine in ('haut_fait', 'achat'));
comment on column commun.elements_debloques.origine is 'haut_fait : une récompense ; achat : acheté avec des crédits.';

-- -----------------------------------------------------------------------------
-- 5. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
begin
  if (select count(*) from commun.elements) <> 1 or exists (select 1 from commun.hauts_faits)
     or exists (select 1 from commun.recompenses) or exists (select 1 from commun.activites) then
    raise exception 'Le catalogue n''est pas revenu au margouillat seul : arrêt.';
  end if;
  if (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%') <> 33 then
    raise exception 'Il ne reste pas exactement les 33 fonctions commun_ de 0007 et 0008 : arrêt.';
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
end $$;

commit;
