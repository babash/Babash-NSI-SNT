#!/usr/bin/env python3
"""Fabrique supabase/0010-catalogue-inverse.sql : les 5 fonctions remplacées par 0010 reprises mot pour mot de 0007 et 0008.

Usage : python3 -I scripts/supabase_inverse_0010.py supabase supabase/0010-catalogue-inverse.sql
"""
import re, sys
S = sys.argv[1]
t7 = open(f"{S}/0007-compte-commun.sql", encoding="utf-8").read()
t8 = open(f"{S}/0008-enseignants-communs.sql", encoding="utf-8").read()

def fonction(texte, debut):
    i = texte.index(debut)
    fins = [texte.find(m, i) + len(m) for m in ("\n$$;\n", "\nend $$;\n") if texte.find(m, i) >= 0]
    j = min(fins)
    corps = texte[i:j]
    assert corps.count("create function") == 1, debut
    return corps.replace("create function", "create or replace function", 1)

f_crediter = fonction(t7, "create function commun.crediter(")
f_fiche = fonction(t7, "create function commun.fiche(")
f_fusion = fonction(t7, "create function commun.fusionner(")
f_ouvrir = fonction(t8, "create function public.commun_prof_ouvrir(")
f_classe = fonction(t8, "create function public.commun_prof_classe(")
m = re.search(r"comment on column commun\.elements_debloques\.origine is '[^\n]*';\n", t7)
c_origine = m.group(0)

TETE = r"""begin;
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
--   - si une autre migration a ajouté au catalogue (0011, 0012, vacances_0003
--     ou une suivante) : le catalogue doit être exactement celui de 0010.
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
"""

PIED = r"""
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
""" + c_origine + r"""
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
"""
corps = "\n".join([f_crediter, f_fiche, f_fusion, f_ouvrir, f_classe])
open(sys.argv[2], "w", encoding="utf-8").write(TETE + corps + PIED)
