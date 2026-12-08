#!/usr/bin/env python3
"""Fabrique calendrier/supabase/0003-compte-commun-inverse.sql (T294).

L'inverse remet mot pour mot les 5 fonctions de 0001 que vacances_0003 remplace
(cv_connexion, cv_reprise, cv_resultat, cv_effacer_moi, vacances.menage_si_besoin)
et les commentaires de vacances.eleves : leur texte est recopié de
calendrier/supabase/0001-calendrier.sql par ce script, jamais à la main.

Usage : python3 -I -B scripts/calendrier_inverse_0003.py [--verifier]
"""
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "calendrier", "supabase")
SORTIE = os.path.join(DOSSIER, "0003-compte-commun-inverse.sql")


def main():
    t = open(os.path.join(DOSSIER, "0001-calendrier.sql"), encoding="utf-8").read()

    def fonction(sig):
        i = t.index("create or replace function " + sig)
        j = t.index("end $$;\n", i) + len("end $$;\n")
        return t[i:j]

    def commentaire(debut):
        m = re.search(r"comment on " + re.escape(debut) + r".*?';\n", t, re.S)
        if not m:
            sys.exit("commentaire introuvable dans 0001 : " + debut)
        return m.group(0)

    fonctions = "\n".join(fonction(s) for s in (
        "public.cv_connexion(", "public.cv_reprise(", "public.cv_resultat(", "public.cv_effacer_moi(",
        "vacances.menage_si_besoin("))
    commentaires = "".join(commentaire(s) for s in (
        "table vacances.eleves is", "column vacances.eleves.pseudo is", "column vacances.eleves.code is",
        "column vacances.eleves.code_affiche is", "column vacances.eleves.compte_commun is",
        "function vacances.menage_si_besoin() is", "function public.cv_connexion(text) is",
        "function public.cv_reprise(uuid) is", "function public.cv_resultat(", "function public.cv_effacer_moi(uuid) is"))

    texte = ENTETE + fonctions + "\n" + commentaires + PIED
    if "--verifier" in sys.argv:
        ok = os.path.exists(SORTIE) and open(SORTIE, encoding="utf-8").read() == texte
        print("à jour" if ok else "PAS À JOUR : relancer sans --verifier")
        sys.exit(0 if ok else 1)
    open(SORTIE, "w", encoding="utf-8").write(texte)
    print("écrit :", os.path.relpath(SORTIE, RACINE))


ENTETE = """begin;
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

"""

PIED = """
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
  if (select count(*) from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'cv\\_%'
      and p.prosecdef and has_function_privilege('anon', p.oid, 'execute') and not has_function_privilege('authenticated', p.oid, 'execute')) <> 22 then
    raise exception 'Les 22 fonctions d''entrée de 0001 ne sont pas retrouvées : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'vacances'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction interne de vacances est appelable par l''API : arrêt, rien n''a été modifié.';
  end if;
end $$;

commit;
"""

if __name__ == "__main__":
    main()
