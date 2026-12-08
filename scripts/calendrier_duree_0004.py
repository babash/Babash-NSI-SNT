#!/usr/bin/env python3
"""Fabrique vacances_0004 (un calendrier dure 35 jours au plus, T298), son inverse et sa vérification en lecture, à
partir des deux fonctions de calendrier/supabase/0001-calendrier.sql, recopiées mot pour mot (seuls le contrôle des
dates et son message changent).

Usage (depuis la racine du dépôt) : python3 -I scripts/calendrier_duree_0004.py [--verifier]
  sans option : récrit les trois fichiers calendrier/supabase/0004-duree-35-jours*.sql ;
  --verifier   : dit seulement s'ils sont à jour (code de retour 1 sinon).
"""
import sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFIER = "--verifier" in sys.argv[1:]
src = open(os.path.join(R, "calendrier/supabase/0001-calendrier.sql"), encoding="utf-8").read()

def fonction(nom):
    i = src.index("create or replace function public." + nom + "(")
    j = src.index("end $$;", i) + len("end $$;")
    return src[i:j]

creer0, modif0 = fonction("cv_prof_creer_calendrier"), fonction("cv_prof_modifier_calendrier")
VIEUX_TEST = "p_fin - p_debut > 29 then"
VIEUX_MSG = "le calendrier dure 30 jours au plus."
for f in (creer0, modif0):
    assert f.count(VIEUX_TEST) == 1 and f.count(VIEUX_MSG) == 1
def a35(f):
    return f.replace(VIEUX_TEST, "p_fin - p_debut > 34 then").replace(VIEUX_MSG, "le calendrier dure 35 jours au plus.")
creer35, modif35 = a35(creer0), a35(modif0)
creer35 = creer35  # le commentaire de tête de la fonction est hors du texte copié
C_TABLE_30 = "'Calendrier des vacances. Les calendriers des enseignant·e·s : nom, dates (30 jours au plus), thèmes, réglages et code public du lien d''inscription. Effacé, avec ses cases et ses résultats, 12 mois après sa date de fin. Données d''élèves : non.'"
C_FIN_30 = "'Le dernier jour, à l''heure de Mayotte : 30 jours au plus, début compris.'"
C_CREER_30 = "'Calendrier des vacances, entrée. Avec le code enseignant·e : crée un calendrier (30 jours au plus) et ses cases.'"
C_NUM = "'Le numéro de la case dans le calendrier ; il ne change jamais.'"
for c in (C_TABLE_30, C_FIN_30, C_CREER_30, C_NUM):
    assert c in src, c
C_TABLE_35, C_FIN_35, C_CREER_35 = (c.replace("30 jours au plus", "35 jours au plus") for c in (C_TABLE_30, C_FIN_30, C_CREER_30))
C_NUM_35 = "'Le numéro de la case dans le calendrier (1 à 700 : 20 thèmes, une case par thème et par jour, 35 jours) ; il ne change jamais.'"

ENTETE = """-- =============================================================================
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
-- ============================================================================="""

garde = """do $$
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
end $$;"""

controle_final = """-- Le contrôle final : sinon, tout est annulé.
do $$
begin
  if (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
       where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check')
     is distinct from 'CHECK (((fin >= debut) AND ((fin - debut) <= %s)))'
     or (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
          where c.conrelid = 'vacances.cases'::regclass and c.conname = 'cases_numero_check')
     is distinct from 'CHECK (((numero >= 1) AND (numero <= %s)))' then
    raise exception 'Les contraintes ne sont pas celles attendues : tout est annulé, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p
              where p.oid in ('public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure,
                              'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure)
                and (not p.prosecdef or not has_function_privilege('anon', p.oid, 'execute')
                     or has_function_privilege('authenticated', p.oid, 'execute')
                     or p.prosrc not like '%%p_fin - p_debut > %s then%%')) then
    raise exception 'Les deux fonctions du calendrier ne sont pas celles attendues (droits ou texte) : tout est annulé, rien n''a été modifié.';
  end if;
end $$;"""

def corps(lim_jours, lim_num, creer, modif, ctable, cfin, ccreer, cnum):
    return f"""alter table vacances.calendriers drop constraint calendriers_check;
alter table vacances.calendriers add constraint calendriers_check check (fin >= debut and fin - debut <= {lim_jours - 1});
alter table vacances.cases drop constraint cases_numero_check;
alter table vacances.cases add constraint cases_numero_check check (numero between 1 and {lim_num});

{creer}

{modif}

comment on table vacances.calendriers is
  {ctable};
comment on column vacances.calendriers.fin is {cfin};
comment on column vacances.cases.numero is {cnum};
comment on function public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text) is {ccreer};
"""

migration = ("begin;\n" + ENTETE + "\n\n" + garde + "\n\n"
  + "-- Les deux contraintes de durée.\n"
  + corps(35, 700, "-- Créer un calendrier : 35 jours au plus (vacances_0001, mot pour mot, sauf la durée).\n" + creer35, "-- Modifier un calendrier : 35 jours au plus (vacances_0001, mot pour mot, sauf la durée).\n" + modif35,
          C_TABLE_35, C_FIN_35, C_CREER_35, C_NUM_35)
  + "\n" + controle_final % (34, 700, 34) + "\ncommit;\n")

ENTETE_INV = """-- =============================================================================
--  Calendrier des vacances : retour en arrière de vacances_0004 (35 jours)
--  Fichier : calendrier/supabase/0004-duree-35-jours-inverse.sql (T298)
-- =============================================================================
--  NE PAS COLLER sans décision de l'enseignant : c'est le retour en arrière.
--  Remet la durée de vacances_0001 : 30 jours au plus, cases numérotées de 1 à
--  600, les deux fonctions et les commentaires mot pour mot.
--  Refusé, sans rien modifier, dès qu'un calendrier dure plus de 30 jours ou
--  qu'une case a un numéro au-delà de 600 : il n'efface ni ne raccourcit rien.
-- ============================================================================="""
garde_inv = """do $$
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
end $$;"""
inverse = ("begin;\n" + ENTETE_INV + "\n\n" + garde_inv + "\n\n"
  + "-- Les deux contraintes de durée de vacances_0001.\n"
  + corps(30, 600, "-- Créer un calendrier (vacances_0001, mot pour mot).\n" + creer0, "-- Modifier un calendrier (vacances_0001, mot pour mot).\n" + modif0, C_TABLE_30, C_FIN_30, C_CREER_30, C_NUM)
  + "\n" + controle_final % (29, 600, 29) + "\ncommit;\n")

verif = """-- =============================================================================
--  Calendrier des vacances : vérification de vacances_0004_duree_35_jours (T298)
--  LECTURE SEULE : aucune écriture. Une ligne par contrôle, « ok » ou « ÉCART ».
--  Attendu après le collage : 6 lignes, toutes « ok ».
-- =============================================================================
select controle, case when vrai then 'ok' else 'ÉCART' end as etat from (values
  ('1. un calendrier dure 35 jours au plus (contrainte)',
   (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
     where c.conrelid = 'vacances.calendriers'::regclass and c.conname = 'calendriers_check')
   = 'CHECK (((fin >= debut) AND ((fin - debut) <= 34)))'),
  ('2. cases numérotées de 1 à 700 (contrainte)',
   (select pg_catalog.pg_get_constraintdef(c.oid) from pg_catalog.pg_constraint c
     where c.conrelid = 'vacances.cases'::regclass and c.conname = 'cases_numero_check')
   = 'CHECK (((numero >= 1) AND (numero <= 700)))'),
  ('3. créer un calendrier : contrôle à 35 jours',
   (select p.prosrc like '%p_fin - p_debut > 34 then%' and p.prosrc like '%dure 35 jours au plus%'
     from pg_catalog.pg_proc p where p.oid = 'public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure)),
  ('4. modifier un calendrier : contrôle à 35 jours',
   (select p.prosrc like '%p_fin - p_debut > 34 then%' and p.prosrc like '%dure 35 jours au plus%'
     from pg_catalog.pg_proc p where p.oid = 'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure)),
  ('5. les deux fonctions : security definer, anon seul',
   (select bool_and(p.prosecdef and has_function_privilege('anon', p.oid, 'execute') and not has_function_privilege('authenticated', p.oid, 'execute'))
     from pg_catalog.pg_proc p where p.oid in ('public.cv_prof_creer_calendrier(text, text, date, date, text[], text, text)'::regprocedure,
                                               'public.cv_prof_modifier_calendrier(text, uuid, text, date, date, text[], text, text)'::regprocedure))),
  ('6. commentaires à 35 jours',
   obj_description('vacances.calendriers'::regclass, 'pg_class') like '%35 jours au plus%'
   and col_description('vacances.calendriers'::regclass, (select a.attnum from pg_catalog.pg_attribute a where a.attrelid = 'vacances.calendriers'::regclass and a.attname = 'fin')) like '%35 jours au plus%')
) as t(controle, vrai) order by controle;
"""
D = os.path.join(R, "calendrier/supabase")
ecarts = []
for nom, texte in (("0004-duree-35-jours.sql", migration), ("0004-duree-35-jours-inverse.sql", inverse),
                   ("0004-duree-35-jours-verification.sql", verif)):
    f = os.path.join(D, nom)
    if VERIFIER:
        if not os.path.isfile(f) or open(f, encoding="utf-8").read() != texte:
            ecarts.append(nom)
    else:
        open(f, "w", encoding="utf-8").write(texte)
if VERIFIER:
    print("À jour." if not ecarts else "Pas à jour : " + ", ".join(ecarts))
    sys.exit(1 if ecarts else 0)
print("Écrits : calendrier/supabase/0004-duree-35-jours.sql, son inverse et sa vérification.")
