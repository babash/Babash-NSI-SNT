begin;
-- =============================================================================
--  Calendrier des vacances, migration 0003 : le Calendrier relié au compte
--  commun (un code, un compte et un avatar pour toutes les applications)
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Nom de migration : vacances_0003_compte_commun
--  Fichier : calendrier/supabase/0003-compte-commun.sql du dépôt du site (T294)
-- =============================================================================
--  PROPOSITION : rien n'est appliqué. Relu par un Gardien (T296, 8/12 : code
--  jugé bon ; en-tête corrigé par T298, commentaires seulement, même empreinte
--  sans commentaires), puis montré à l'enseignant, qui le colle lui-même
--  (règle M4 ; la délégation du 20/11 pour le Calendrier ne couvre pas ce qui
--  le relie au compte commun). L'état du jour : calendrier/supabase/LISEZMOI.md.
--  Suppose 0007, 0008 et 0010 (collés), et vacances_0001 et 0002 (appliqués).
--  Ne dépend ni de 0011, ni de 0012, ni de 0014.
--
--  En bref, pour l'enseignant :
--   1. Un·e élève entre dans le Calendrier avec le code de sa planque
--      (cv_entrer_commun) : le Calendrier lui crée, une fois, un compte relié
--      à son compte commun, sans code propre au Calendrier. Le code de
--      l'élève ne se crée donc plus qu'à un seul endroit, la planque.
--   2. Les codes du Calendrier déjà donnés continuent de marcher. Ils se
--      relient à la planque de deux façons : dans le Calendrier, « Relier à
--      ma planque » (cv_relier_planque, avec les deux comptes ouverts sur
--      l'appareil), ou en entrant le code du Calendrier dans la planque
--      (le connecteur fn_par_code, prévu par 0007).
--   3. Un·e élève relié·e gagne, par la base et jamais par son téléphone :
--      5 crédits par case validée, une seule fois par case (barème
--      mini_jeu_fait de 0007), dans le plafond de 150 crédits par jour de
--      l'application (0007) ; et les 8 hauts faits actifs du Calendrier
--      inscrits par 0010, avec leurs objets (case-surprise, bob à fanion,
--      guirlande de cases). Aucun haut fait nouveau.
--   4. Le résultat d'une case est celui que la page déclare (décision de
--      l'enseignant du 8/12 : la revérification des réponses par la base
--      est un « todo très peu prioritaire »). La base vérifie seulement ce
--      qu'elle vérifiait déjà : l'élève est inscrit·e au calendrier, la case
--      est ouverte (son jour est arrivé, à l'heure de Mayotte).
--      RISQUE ACCEPTÉ (borne chiffrée dans LISEZMOI.md) : un téléphone
--      trafiqué obtient, par planque, au plus 5 crédits par case ouverte du
--      calendrier de son enseignant·e et 170 crédits de hauts faits, une
--      fois : pour 30 cases, une par jour, 150 + 170 = 320, le maximum d'un·e
--      élève honnête ; un calendrier à une case par thème et par jour en a
--      plus (5 thèmes sur 30 jours : 150 cases, donc jusqu'à 750 + 170, à
--      150 par jour au plus). Avec un espace du Calendrier créé exprès
--      (ouvert à tous, risque accepté le 24/11) : au plus 150 crédits par
--      jour, plus les 170 une fois (4 670 sur 30 jours).
--      DEUX AUTRES RISQUES ACCEPTÉS (décisions de l'enseignant du 8/12,
--      « accepter et le dire ») :
--      - plusieurs planques trichées puis réunies (« Ajouter un autre de mes
--        codes ») gardent tous leurs achats : c'est la fusion du compte
--        commun (0007, 0010), que ce fichier ne change pas ; chaque pseudo
--        de plus se voit dans le tableau de l'enseignant·e du calendrier ;
--      - le code du Calendrier d'un·e élève relié·e ouvre aussi sa planque
--        (connecteur fn_par_code) : qui crée un calendrier (ouvert à tous)
--        voit ce code dans son tableau et peut en donner un nouveau
--        (« Nouveau code »), qui ouvre la planque (avatar, crédits, classes,
--        « Effacer »). La page de l'enseignant·e le dit dans cette fenêtre.
--   5. Le jeu sans compte (cv_calendrier_sans_compte) : les cases ouvertes
--      d'un calendrier, à partir de son lien ; aucune donnée d'élève, rien
--      n'est enregistré.
--   6. Données d'élèves nouvelles : le lien entre le compte du Calendrier et
--      le compte commun (commun.liens) ; les crédits et hauts faits gagnés
--      (journal du compte commun) ; le pseudo du compte commun recopié dans
--      le compte du Calendrier ; et la planque (compte commun) créée, avec
--      son lien, quand un ancien code du Calendrier est tapé dans la planque
--      (commun.compte_par_eleve_app de 0007, par le connecteur fn_par_code
--      que ce fichier remplit). Rien d'autre.
--
--  Ce que ce fichier crée :
--   - 7 fonctions internes (aucun droit pour personne) : vacances.lien_commun,
--     vacances.eleves_du_meme_compte, vacances.hauts_faits_de, vacances.accorder,
--     et les 4 connecteurs vacances.cc_par_code, cc_par_id, cc_effacer (le 4e,
--     fn_hauts_faits, est vacances.hauts_faits_de) ;
--   - 3 fonctions d'entrée dans public, pour anon seul : cv_entrer_commun,
--     cv_relier_planque, cv_calendrier_sans_compte.
--  Ce qu'il modifie :
--   - vacances.eleves : code et code_affiche deviennent facultatifs (un
--     compte né de la planque n'a pas de code du Calendrier), avec une
--     contrainte : les deux ensemble ou aucun ; les commentaires ;
--   - 5 fonctions de 0001, même signature : cv_connexion et cv_reprise
--     (disent si le compte est relié ; cv_reprise accorde ce qui attend),
--     cv_resultat (accorde les gains, s'il est relié), cv_effacer_moi (retire
--     aussi le lien), vacances.menage_si_besoin (retire les liens orphelins) ;
--   - la ligne 'vacances' de commun.applications : ses 4 connecteurs.
--  Ce qu'il ne touche pas : aucune ligne d'élève, aucune table nouvelle,
--  aucun autre schéma d'application, le catalogue de 0010 (ni haut fait, ni
--  barème, ni plafond), les fonctions commun_, le compteur d'essais.
--  Remise à zéro B : aucune table nouvelle, son plan reste juste.
--
--  Retour en arrière : 0003-compte-commun-inverse.sql (refusé dès qu'un
--  compte est relié ou qu'un gain du Calendrier a été accordé).
--  Vérifier : 0003-compte-commun-verification.sql (lecture seule).
-- =============================================================================

-- Garde-fou : le bon rôle, la bonne base, 0001 et 0010 présents, et pas déjà
-- collé. Sinon, arrêt avant toute modification.
do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres (éditeur SQL de Supabase), pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('vacances.eleves') is null
     or to_regprocedure('public.cv_resultat(uuid, uuid, integer, integer, boolean, integer, integer, integer, integer)') is null then
    raise exception 'Le Calendrier des vacances (vacances_0001) manque : ce n''est pas la bonne base. Arrêt, rien n''a été modifié.';
  end if;
  if to_regclass('commun.liens') is null or to_regprocedure('commun.accorder_app(text, uuid, text[], jsonb)') is null
     or not exists (select 1 from commun.applications a where a.id = 'vacances' and a.mode = 'rattachee') then
    raise exception 'Le compte commun (0007) manque, ou le Calendrier n''y est pas inscrit : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.hauts_faits h where h.application = 'vacances' and h.actif and h.accord = 'serveur') <> 8
     or not exists (select 1 from commun.baremes b where b.application = 'vacances' and b.evenement = 'mini_jeu_fait' and b.xp = 5 and not b.activite_connue) then
    raise exception 'Le catalogue (0010) n''est pas celui attendu : 8 hauts faits actifs du Calendrier et le barème mini_jeu_fait de 5. Arrêt, rien n''a été modifié.';
  end if;
  if to_regprocedure('public.cv_entrer_commun(uuid, text)') is not null
     or exists (select 1 from commun.applications a where a.id = 'vacances'
                and (a.fn_par_code is not null or a.fn_par_id is not null or a.fn_hauts_faits is not null or a.fn_effacer is not null)) then
    raise exception 'Cette migration est déjà collée (cv_entrer_commun ou les connecteurs du Calendrier existent) : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'vacances'::regnamespace
             and p.proname in ('lien_commun', 'eleves_du_meme_compte', 'hauts_faits_de', 'accorder', 'cc_par_code', 'cc_par_id', 'cc_effacer')) then
    raise exception 'Une fonction interne de cette migration existe déjà : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 1. Le compte du Calendrier : un code propre devient facultatif
-- -----------------------------------------------------------------------------
alter table vacances.eleves alter column code drop not null, alter column code_affiche drop not null;
alter table vacances.eleves add constraint eleves_code_complet check ((code is null) = (code_affiche is null));
comment on table vacances.eleves is
  'Calendrier des vacances. Un compte par élève : son prénom ou son pseudo, et son code du Calendrier (2 mots et 3 chiffres) s''il en a un. Un compte né de la planque n''a pas de code du Calendrier : il est relié au compte commun (commun.liens, application vacances) et l''élève entre avec le code de sa planque. Effacé 12 mois après la dernière visite. Données d''élèves : oui.';
comment on column vacances.eleves.pseudo is 'Le prénom ou le pseudo choisi par l''élève, de 2 à 24 caractères. Jamais le nom de famille. Pour un compte relié, recopié du compte commun à chaque entrée par la planque.';
comment on column vacances.eleves.code is 'Le code du Calendrier sous sa forme canonique (DOMINOJOKER482), ou vide pour un compte né de la planque. Secret : seules la fonction de l''élève et celles de ses enseignant·e·s le renvoient.';
comment on column vacances.eleves.code_affiche is 'Le même code tel qu''on l''affiche (DOMINO-JOKER-482), ou vide.';
comment on column vacances.eleves.compte_commun is 'Inutilisée : le lien avec le compte commun est dans commun.liens (application vacances), depuis vacances_0003. Toujours vide ; à retirer plus tard, en deux temps.';

-- -----------------------------------------------------------------------------
-- 2. Les fonctions internes : aucun droit pour personne
-- -----------------------------------------------------------------------------

-- Le compte commun relié à ce compte du Calendrier, ou null.
create function vacances.lien_commun(p_eleve uuid)
returns uuid language sql stable set search_path = '' as $$
  select l.compte_id from commun.liens l where l.application = 'vacances' and l.eleve_app_id = p_eleve
$$;

-- Les comptes du Calendrier de la même personne : ceux qui sont reliés au même
-- compte commun (un ancien code et le compte né de la planque), ou ce compte seul.
create function vacances.eleves_du_meme_compte(p_eleve uuid)
returns uuid[] language sql stable set search_path = '' as $$
  select coalesce((select array_agg(l2.eleve_app_id) from commun.liens l1
                     join commun.liens l2 on l2.compte_id = l1.compte_id and l2.application = 'vacances'
                    where l1.application = 'vacances' and l1.eleve_app_id = p_eleve), array[p_eleve])
$$;

-- Les hauts faits du Calendrier (catalogue 0010) que les résultats enregistrés
-- permettent d'accorder. Une case validée : un résultat réussi (rattrapage
-- compris). C'est aussi le connecteur fn_hauts_faits (reprise au premier lien).
create function vacances.hauts_faits_de(p_eleve uuid)
returns text[] language sql stable set search_path = '' as $$
  with e as (select unnest(vacances.eleves_du_meme_compte(p_eleve)) as id),
  r as (select x.* from vacances.resultats x join e on e.id = x.eleve_id where x.reussi),
  c as (select r.calendrier_id, r.numero,
               bool_or(r.niveau = 3) as costaud,
               bool_or(r.dans_les_temps) as a_temps
          from r group by r.calendrier_id, r.numero),
  t as (select count(*) as cases,
               count(*) filter (where c.costaud) as costaudes,
               count(*) filter (where not c.a_temps) as rattrapees,
               (select count(distinct s.theme) from c join vacances.cases s on s.calendrier_id = c.calendrier_id and s.numero = c.numero) as themes,
               (select count(distinct (r.fait_le at time zone 'Indian/Mayotte')::date) from r) as jours,
               exists (select 1 from (select distinct c.calendrier_id from c) k
                        where (select count(*) from vacances.cases s where s.calendrier_id = k.calendrier_id)
                              = (select count(*) from c c2 where c2.calendrier_id = k.calendrier_id)) as complet
          from c)
  select array_remove(array[
    case when t.cases >= 1 then 'premiere-case' end,
    case when t.jours >= 5 then 'cinq-jours' end,
    case when t.cases >= 10 then 'dix-cases' end,
    case when t.complet then 'calendrier-complet' end,
    case when t.costaudes >= 1 then 'costaud' end,
    case when t.costaudes >= 5 then 'cinq-fois-costaud' end,
    case when t.rattrapees >= 3 then 'jamais-trop-tard' end,
    case when t.themes >= 3 then 'tous-les-themes' end], null)
  from t
$$;

-- Accorde à un compte relié ce que ses résultats lui valent et qu'il n'a pas
-- encore : 5 crédits par case validée (clé cal:<calendrier>:<case>, une fois
-- par compte commun), dans le plafond du jour, et les hauts faits. Les cases
-- coupées par le plafond attendent le prochain appel. Null si le compte n'est
-- pas relié. Renvoie les nouveautés : {"credits", "hauts_faits", "elements"}.
create function vacances.accorder(p_eleve uuid)
returns jsonb language plpgsql volatile set search_path = '' as $$
declare v uuid := vacances.lien_commun(p_eleve); ev jsonb;
begin
  if v is null then return null; end if;
  select coalesce(jsonb_agg(jsonb_build_object('evenement', 'mini_jeu_fait', 'cle', a.cle) order by a.le), '[]'::jsonb) into ev
    from (select k.cle, k.le
            from (select 'cal:' || r.calendrier_id::text || ':' || r.numero::text as cle, min(r.fait_le) as le
                    from vacances.resultats r
                   where r.eleve_id = any(vacances.eleves_du_meme_compte(p_eleve)) and r.reussi
                   group by r.calendrier_id, r.numero) k
           where not exists (select 1 from commun.xp_journal j where j.compte_id = v and j.application = 'vacances' and j.cle = k.cle)
           order by k.le limit 50) a;
  return commun.accorder_app('vacances', p_eleve, vacances.hauts_faits_de(p_eleve), ev);
end $$;

-- Les connecteurs que le compte commun appelle (commun.applications, 0007).
create function vacances.cc_par_code(p_code text)
returns table (eleve_id uuid, pseudo text, code_affiche text) language sql stable set search_path = '' as $$
  select e.id, e.pseudo, e.code_affiche from vacances.eleves e
   where e.code is not null and e.code = vacances.normaliser_code(left(coalesce(p_code, ''), 60))
$$;
create function vacances.cc_par_id(p_eleve uuid)
returns table (eleve_id uuid, pseudo text, code_affiche text) language sql stable set search_path = '' as $$
  select e.id, e.pseudo, e.code_affiche from vacances.eleves e where e.id = p_eleve
$$;
create function vacances.cc_effacer(p_eleve uuid)
returns void language sql volatile set search_path = '' as $$
  delete from vacances.eleves e where e.id = p_eleve
$$;

-- Le ménage (0001), qui retire aussi les liens vers un compte du Calendrier effacé.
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
    -- vacances_0003 : un lien vers un compte du Calendrier qui n'existe plus
    delete from commun.liens l where l.application = 'vacances'
       and not exists (select 1 from vacances.eleves e where e.id = l.eleve_app_id);
  end if;
  return n;
end $$;

revoke all on function vacances.lien_commun(uuid), vacances.eleves_du_meme_compte(uuid), vacances.hauts_faits_de(uuid),
  vacances.accorder(uuid), vacances.cc_par_code(text), vacances.cc_par_id(uuid), vacances.cc_effacer(uuid),
  vacances.menage_si_besoin()
  from public, anon, authenticated;
comment on function vacances.lien_commun(uuid) is 'Calendrier des vacances, interne (vacances_0003). Le compte commun relié à ce compte du Calendrier, ou null.';
comment on function vacances.eleves_du_meme_compte(uuid) is 'Calendrier des vacances, interne (vacances_0003). Les comptes du Calendrier reliés au même compte commun que celui-ci, ou ce compte seul.';
comment on function vacances.hauts_faits_de(uuid) is 'Calendrier des vacances, interne (vacances_0003), et connecteur fn_hauts_faits. Les hauts faits du catalogue que les résultats réussis enregistrés permettent d''accorder : première case, 5 jours différents, 10 cases, un calendrier complet, une case Costaud, 5 cases Costaud, 3 cases rattrapées, 3 thèmes.';
comment on function vacances.accorder(uuid) is 'Calendrier des vacances, interne (vacances_0003). Pour un compte relié : 5 crédits par case validée pas encore créditée (une fois par case et par compte commun, dans le plafond du jour) et les hauts faits mérités ; renvoie les nouveautés, ou null si le compte n''est pas relié.';
comment on function vacances.cc_par_code(text) is 'Calendrier des vacances, connecteur fn_par_code du compte commun (vacances_0003). Le compte du Calendrier qui a ce code.';
comment on function vacances.cc_par_id(uuid) is 'Calendrier des vacances, connecteur fn_par_id du compte commun (vacances_0003). Le pseudo et le code d''un compte du Calendrier.';
comment on function vacances.cc_effacer(uuid) is 'Calendrier des vacances, connecteur fn_effacer du compte commun (vacances_0003). Efface le compte du Calendrier, ses inscriptions, ses sessions et ses résultats (« Effacer partout »).';
comment on function vacances.menage_si_besoin() is 'Calendrier des vacances, interne. Le ménage, au premier usage après l''échéance : comptes (12 mois), calendriers (12 mois après la fin), espaces enseignant·e·s (24 mois), sessions (30 jours), et les liens vers un compte du Calendrier effacé (vacances_0003).';

update commun.applications set
  fn_par_code    = 'vacances.cc_par_code(text)'::regprocedure,
  fn_par_id      = 'vacances.cc_par_id(uuid)'::regprocedure,
  fn_hauts_faits = 'vacances.hauts_faits_de(uuid)'::regprocedure,
  fn_effacer     = 'vacances.cc_effacer(uuid)'::regprocedure
where id = 'vacances';

-- -----------------------------------------------------------------------------
-- 3. Les fonctions d'entrée de 0001 qui changent (même signature)
-- -----------------------------------------------------------------------------

-- Entrer avec son code du Calendrier (0001) ; dit aussi si le compte est relié.
create or replace function public.cv_connexion(p_code text)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare k text := vacances.normaliser_code(left(coalesce(p_code, ''), 60)); e vacances.eleves;
begin
  if not commun.essai_permis('vacances', 'eleve', 20) then
    return json_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu, ou demande ton code à ton enseignant·e.');
  end if;
  select * into e from vacances.eleves x where x.code is not null and x.code = k;
  if e.id is null then
    perform commun.noter_echec('vacances', 'eleve');
    perform pg_sleep(0.3);
    return json_build_object('ok', false, 'message', 'Ce code n''existe pas. Vérifie-le dans ton cahier.');
  end if;
  perform vacances.menage_si_besoin();
  perform commun.visite_app('vacances', e.id);
  return json_build_object('ok', true, 'pseudo', e.pseudo, 'code_affiche', e.code_affiche, 'jeton', vacances.ouvrir_session(e.id),
    'relie', vacances.lien_commun(e.id) is not null,
    'calendriers', coalesce((select json_agg(json_build_object('id', c.id, 'nom', c.nom, 'debut', c.debut, 'fin', c.fin) order by c.debut desc)
                             from vacances.inscriptions i join vacances.calendriers c on c.id = i.calendrier_id
                            where i.eleve_id = e.id), '[]'::json));
end $$;

-- Reprendre sa session (0001) ; dit si le compte est relié, et accorde ce qui
-- attend (une case créditée plus tard à cause du plafond, ou un lien fait dans la planque).
create or replace function public.cv_reprise(p_jeton uuid)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := vacances.eleve_par_jeton(p_jeton); e vacances.eleves; g jsonb;
begin
  if v is null then
    return json_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  select * into e from vacances.eleves x where x.id = v;
  perform commun.visite_app('vacances', v);
  g := vacances.accorder(v);
  return json_build_object('ok', true, 'pseudo', e.pseudo, 'code_affiche', e.code_affiche,
    'relie', g is not null, 'gains', g,
    'calendriers', coalesce((select json_agg(json_build_object('id', c.id, 'nom', c.nom, 'debut', c.debut, 'fin', c.fin) order by c.debut desc)
                             from vacances.inscriptions i join vacances.calendriers c on c.id = i.calendrier_id
                            where i.eleve_id = v), '[]'::json));
end $$;

-- Garder le résultat d'une partie (0001 : le meilleur reste ; la case doit être
-- ouverte, jamais à venir ; « dans les temps » se décide ici). Puis, pour un
-- compte relié, accorde ses gains (vacances.accorder). Renvoie l'état à jour.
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
  return json_build_object('ok', true, 'etat', vacances.etat(v, p_calendrier), 'gains', vacances.accorder(v));
end $$;

-- Effacer son compte du Calendrier (0001), et son lien avec le compte commun.
-- Le compte commun (avatar, crédits, hauts faits) reste : il s'efface dans la planque.
create or replace function public.cv_effacer_moi(p_jeton uuid)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := vacances.eleve_par_jeton(p_jeton);
begin
  if v is null then
    return json_build_object('ok', false, 'message', 'Ta session a expiré : entre de nouveau ton code.');
  end if;
  delete from commun.liens l where l.application = 'vacances' and l.eleve_app_id = v;
  delete from vacances.eleves e where e.id = v;
  return json_build_object('ok', true);
end $$;

-- -----------------------------------------------------------------------------
-- 4. Les fonctions d'entrée nouvelles : public, security definer, anon seul
-- -----------------------------------------------------------------------------

-- Entrer avec le compte commun ouvert sur l'appareil (le jeton de la planque) :
-- le compte du Calendrier relié est retrouvé, ou créé une fois (sans code du
-- Calendrier) ; son pseudo suit celui du compte commun. Avec un code de
-- calendrier, l'élève le rejoint (mêmes règles que cv_rejoindre, et un pseudo
-- déjà pris dans ce calendrier est refusé). Renvoie une session du Calendrier :
-- toutes les autres fonctions cv_ restent les mêmes.
create function public.cv_entrer_commun(p_jeton uuid, p_code_calendrier text default null)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); ps text; e uuid; c vacances.calendriers; msg text; rejoint uuid;
        k text := vacances.normaliser_code(left(coalesce(p_code_calendrier, ''), 20));
begin
  if v is null then
    return json_build_object('ok', false, 'sans_session', true, 'message', 'Ta session a expiré : entre de nouveau ton code dans ta planque.');
  end if;
  select vacances.nettoyer(x.pseudo, 2, 24) into ps from commun.comptes x where x.id = v;
  select l.eleve_app_id into e from commun.liens l join vacances.eleves x on x.id = l.eleve_app_id
   where l.application = 'vacances' and l.compte_id = v order by x.vu_le desc limit 1;
  if e is null then
    perform vacances.menage_si_besoin();
    insert into vacances.eleves (pseudo, code, code_affiche) values (coalesce(ps, 'Élève'), null, null) returning id into e;
    insert into commun.liens (application, eleve_app_id, compte_id) values ('vacances', e, v);
  elsif ps is not null then
    update vacances.eleves x set pseudo = ps where x.id = e and x.pseudo is distinct from ps;
  end if;
  if k <> '' then
    if not commun.essai_permis('vacances', 'classe', 30) then
      msg := 'Trop d''essais depuis ce réseau. Attends un peu, ou demande le lien à ton enseignant·e.';
    else
      select * into c from vacances.calendriers x where x.code = k;
      if c.id is null then
        perform commun.noter_echec('vacances', 'classe');
        msg := 'Ce lien ne mène à aucun calendrier. Vérifie-le avec ton enseignant·e.';
      elsif exists (select 1 from vacances.inscriptions i where i.eleve_id = e and i.calendrier_id = c.id) then
        rejoint := c.id;
      elsif not c.inscriptions_ouvertes then
        msg := 'Les inscriptions à ce calendrier sont fermées. Demande à ton enseignant·e.';
      elsif exists (select 1 from vacances.inscriptions i join vacances.eleves x on x.id = i.eleve_id
                     where i.calendrier_id = c.id and x.id <> e and lower(x.pseudo) = lower((select y.pseudo from vacances.eleves y where y.id = e))) then
        perform commun.noter_echec('vacances', 'classe');
        msg := 'Ce prénom est déjà pris dans ce calendrier. Change ton pseudo dans ta planque (ajoute une initiale), puis reviens.';
      else
        insert into vacances.inscriptions (eleve_id, calendrier_id) values (e, c.id);
        rejoint := c.id;
      end if;
    end if;
  end if;
  return json_build_object('ok', true, 'pseudo', (select x.pseudo from vacances.eleves x where x.id = e),
    'jeton_calendrier', vacances.ouvrir_session(e), 'relie', true,
    -- une empreinte stable du compte du Calendrier : la page y rattache ce qu'elle garde sur l'appareil (jamais un code)
    'proprio', left(encode(extensions.digest('vacances:' || e::text, 'sha256'), 'hex'), 16),
    'calendrier', rejoint, 'message_calendrier', msg, 'gains', vacances.accorder(e),
    'calendriers', coalesce((select json_agg(json_build_object('id', x.id, 'nom', x.nom, 'debut', x.debut, 'fin', x.fin) order by x.debut desc)
                             from vacances.inscriptions i join vacances.calendriers x on x.id = i.calendrier_id
                            where i.eleve_id = e), '[]'::json));
end $$;

-- « Relier à ma planque » : un compte du Calendrier (sa session, venue de son
-- code) et le compte commun (sa session) ouverts sur le même appareil
-- appartiennent à la même personne. Le compte du Calendrier est relié ; s'il
-- l'était déjà à un autre compte commun, les deux comptes communs fusionnent
-- (comme « Ajouter un autre de mes codes », commun_lier_code). Puis les gains
-- déjà mérités sont accordés.
create function public.cv_relier_planque(p_jeton uuid, p_jeton_calendrier uuid)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare v uuid := commun.compte_par_jeton(p_jeton); e uuid := vacances.eleve_par_jeton(p_jeton_calendrier); autre uuid;
begin
  if v is null then
    return json_build_object('ok', false, 'sans_session', true, 'message', 'Ta session a expiré : entre de nouveau ton code dans ta planque.');
  end if;
  if e is null then
    return json_build_object('ok', false, 'message', 'Ton code du Calendrier n''est plus ouvert sur cet appareil : entre-le de nouveau, puis relie-le.');
  end if;
  autre := vacances.lien_commun(e);
  if autre is null then
    insert into commun.liens (application, eleve_app_id, compte_id) values ('vacances', e, v);
  elsif autre <> v then
    perform commun.fusionner(v, autre);
  end if;
  return json_build_object('ok', true, 'relie', true, 'gains', vacances.accorder(e),
    'message', case when autre = v then 'Ton code du Calendrier est déjà relié à ta planque.'
                    else 'Ton code du Calendrier est relié à ta planque : tes cases comptent maintenant pour ton avatar.' end);
end $$;

-- Jouer sans compte : le calendrier derrière un lien et ses cases. Pour une
-- case ouverte : jour, thème, rang de l'exercice et jour du corrigé ; pour une
-- case à venir : son jour seulement. Aucune donnée d'élève, rien n'est gardé.
-- 30 liens faux au plus par heure et par réseau (le même compteur que cv_calendrier_par_code).
create function public.cv_calendrier_sans_compte(p_code_calendrier text)
returns json language plpgsql volatile security definer set search_path = '' as $$
declare c vacances.calendriers; k text := vacances.normaliser_code(left(coalesce(p_code_calendrier, ''), 20));
begin
  if not commun.essai_permis('vacances', 'classe', 30) then
    return json_build_object('ok', false, 'message', 'Trop d''essais depuis ce réseau. Attends un peu, ou demande le lien à ton enseignant·e.');
  end if;
  select * into c from vacances.calendriers x where x.code = k;
  if c.id is null then
    perform commun.noter_echec('vacances', 'classe');
    return json_build_object('ok', false, 'message', 'Ce lien ne mène à aucun calendrier. Vérifie-le avec ton enseignant·e.');
  end if;
  return json_build_object('ok', true, 'aujourdhui', vacances.jour(),
    'calendrier', json_build_object('nom', c.nom, 'debut', c.debut, 'fin', c.fin, 'themes', c.themes, 'mode', c.mode,
                                    'delai_correction', c.delai_correction,
                                    'enseignant', (select e.nom from vacances.enseignants e where e.id = c.enseignant_id)),
    'cases', coalesce((select json_agg(json_build_object(
                 'numero', s.numero, 'jour', s.jour,
                 'theme', case when s.jour <= vacances.jour() then s.theme end,
                 'rang', case when s.jour <= vacances.jour() then s.rang end,
                 'corrige_le', s.jour + c.delai_correction) order by s.jour, s.numero)
               from vacances.cases s where s.calendrier_id = c.id), '[]'::json));
end $$;

revoke all on function public.cv_entrer_commun(uuid, text), public.cv_relier_planque(uuid, uuid),
  public.cv_calendrier_sans_compte(text) from public, anon, authenticated;
grant execute on function public.cv_entrer_commun(uuid, text), public.cv_relier_planque(uuid, uuid),
  public.cv_calendrier_sans_compte(text) to anon;
comment on function public.cv_entrer_commun(uuid, text) is 'Calendrier des vacances, entrée (vacances_0003). Avec le jeton du compte commun : retrouve ou crée le compte du Calendrier relié, rejoint au besoin un calendrier, accorde ce qui attend ; renvoie une session du Calendrier.';
comment on function public.cv_relier_planque(uuid, uuid) is 'Calendrier des vacances, entrée (vacances_0003). Avec le jeton du compte commun et celui du Calendrier : relie le compte du Calendrier à la planque (fusion si besoin) et accorde ce qui est mérité.';
comment on function public.cv_calendrier_sans_compte(text) is 'Calendrier des vacances, entrée (vacances_0003). Jouer sans compte : le calendrier derrière un lien et ses cases ouvertes ; aucune donnée d''élève. 30 échecs au plus par heure et par réseau.';
comment on function public.cv_connexion(text) is 'Calendrier des vacances, entrée. Entre avec son code du Calendrier ; renvoie un jeton, ses calendriers, et si le compte est relié à la planque. 20 échecs au plus par heure et par réseau.';
comment on function public.cv_reprise(uuid) is 'Calendrier des vacances, entrée. Avec le jeton : pseudo, code, calendriers, si le compte est relié à la planque, et les gains accordés à cet appel.';
comment on function public.cv_resultat(uuid, uuid, integer, integer, boolean, integer, integer, integer, integer) is 'Calendrier des vacances, entrée. Avec le jeton : garde le résultat d''une partie (le meilleur reste), accorde les gains d''un compte relié, et renvoie l''état à jour.';
comment on function public.cv_effacer_moi(uuid) is 'Calendrier des vacances, entrée. Avec le jeton : efface le compte du Calendrier, ses inscriptions, ses résultats et son lien avec la planque (le compte commun reste).';

-- -----------------------------------------------------------------------------
-- 5. Contrôle : rien d'ouvert à l'API, sauf les 25 fonctions d'entrée ; les
--    connecteurs en place. Sinon, arrêt : rien n'est appliqué.
-- -----------------------------------------------------------------------------
do $$
begin
  if has_schema_privilege('anon', 'vacances', 'usage') or has_schema_privilege('authenticated', 'vacances', 'usage')
     or has_schema_privilege('anon', 'commun', 'usage') or has_schema_privilege('authenticated', 'commun', 'usage') then
    raise exception 'Le schéma vacances ou commun est ouvert à l''API : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'vacances'::regnamespace and c.relkind = 'r'
             and (not c.relrowsecurity
                  or has_table_privilege('anon', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain')
                  or has_table_privilege('authenticated', c.oid, 'select, insert, update, delete, truncate, references, trigger, maintain'))) then
    raise exception 'Une table de vacances est ouverte, ou sans RLS : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'vacances'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction interne de vacances est appelable par l''API : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%'
      and p.prosecdef and p.proconfig is not null and has_function_privilege('anon', p.oid, 'execute')
      and not has_function_privilege('authenticated', p.oid, 'execute')) <> 25
     or (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\_%') <> 25 then
    raise exception 'Les 25 fonctions d''entrée cv_… ne sont pas appelables par anon seul : arrêt, rien n''a été modifié.';
  end if;
  if not exists (select 1 from commun.applications a where a.id = 'vacances' and a.mode = 'rattachee'
                 and a.fn_par_code = 'vacances.cc_par_code(text)'::regprocedure and a.fn_par_id = 'vacances.cc_par_id(uuid)'::regprocedure
                 and a.fn_hauts_faits = 'vacances.hauts_faits_de(uuid)'::regprocedure and a.fn_effacer = 'vacances.cc_effacer(uuid)'::regprocedure) then
    raise exception 'Les connecteurs du Calendrier ne sont pas en place : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from vacances.eleves e where (e.code is null) <> (e.code_affiche is null)) then
    raise exception 'Un compte du Calendrier a un code incomplet : arrêt, rien n''a été modifié.';
  end if;
end $$;

commit;
