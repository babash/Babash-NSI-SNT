#!/usr/bin/env python3
"""Essais de vacances_0004 (un calendrier dure 35 jours au plus, T298), sur une base Postgres LOCALE.
Jamais la base réelle. Données inventées.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_duree.py --psql "psql -h /chemin/socket -p 54394 -U postgres"

La base est reconstruite comme la réelle (scripts/tests/test_calendrier_compte_commun.py, construire), puis :
- sûreté : refus sur une base sans le Calendrier, refus au second collage, refus par un autre rôle que postgres ;
  aucune ligne existante modifiée ;
- la durée : un calendrier de 31 à 35 jours accepté (créer et modifier), 36 refusé (message de la base) ; un
  calendrier de 20 thèmes, une case par thème et par jour, sur 35 jours : 700 cases ;
- la vérification en lecture : 6 « ok » après le collage, des « ÉCART » avant ;
- l'inverse : refusé tant qu'un calendrier dure plus de 30 jours ; sur une base propre, il rend exactement
  l'empreinte d'avant 0004 ; puis 0004 se recolle ;
- l'indépendance avec vacances_0003 : 0003 puis 0004, et 0004 puis 0003, donnent la même empreinte ; la
  vérification de 0003 reste « ok » ; l'inverse de 0003 passe avec 0004 en base.
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import os
import shlex
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import test_calendrier_compte_commun as T  # noqa: E402

ECHECS = []
M4 = "calendrier/supabase/0004-duree-35-jours.sql"
M4I = "calendrier/supabase/0004-duree-35-jours-inverse.sql"
M4V = "calendrier/supabase/0004-duree-35-jours-verification.sql"
M3 = "calendrier/supabase/0003-compte-commun.sql"
M3V = "calendrier/supabase/0003-compte-commun-verification.sql"
M3I = "calendrier/supabase/0003-compte-commun-inverse.sql"


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def verif(fichier, base=None):
    sortie = T.fichier(fichier, base)
    return [x for x in sortie.splitlines() if x.split("|")[-1] in ("ok", "ÉCART")]


def creer(prof, jours, themes="{py-boucles}", mode="alternance", base=None):
    jour = T.sql("select vacances.jour();", base)
    return T.anon_base(base, "cv_prof_creer_calendrier", p_code=prof, p_nom=f"Essai {jours} j", p_debut=jour,
                       p_fin=T.sql(f"select ('{jour}'::date + {jours - 1})::text;", base), p_themes=themes,
                       p_mode=mode, p_affichage_classe="jauge")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    T.PSQL = shlex.split(ap.parse_args().psql)
    T.BASE = "essai_t298_duree"
    T.construire(T.BASE)
    p = T.anon("cv_prof_creer_espace", p_nom="Mme D.")["code_affiche"]
    ancien = creer(p, 30)
    verifier(ancien["ok"], "avant 0004 : un calendrier de 30 jours est créé")
    r = creer(p, 31)
    verifier(not r["ok"] and "30 jours au plus" in r["message"], f"avant 0004 : 31 jours refusés ({r['message']})")
    v0 = verif(M4V)
    verifier(len(v0) == 6 and all(x.endswith("ÉCART") != x.startswith("5.") for x in v0),
             "avant 0004 : la vérification en lecture dit « ÉCART » pour la durée (1 à 4, 6) ; les droits (5) sont déjà bons")
    lignes_avant = T.sql("select md5(string_agg(x::text, ',' order by x::text)) from vacances.calendriers x;")
    cases_avant = T.sql("select md5(string_agg(x::text, ',' order by x::text)) from vacances.cases x;")
    avant = T.sql(T.EMPREINTE)

    # --- sûreté ---------------------------------------------------------------------------------------
    T.sql("drop database if exists essai_t298_vide;", "postgres")
    T.sql("create database essai_t298_vide;", "postgres")
    refus, err = T.fichier(M4, "essai_t298_vide", attendre_erreur=True)
    verifier(refus and "pas la bonne base" in err, "sur une base sans le Calendrier : refusé")
    T.sql("drop database essai_t298_vide;", "postgres")
    T.sql("do $$ begin if not exists (select 1 from pg_roles where rolname = 'essai_autre') then create role essai_autre login; end if; end $$;", "postgres")
    T.sql(f"grant usage on schema vacances to essai_autre;", T.BASE)
    texte = T.texte_pg16(open(os.path.join(T.RACINE, M4), encoding="utf-8").read())
    import subprocess
    psql_autre = [x if x != "postgres" else "essai_autre" for x in T.PSQL]
    r = subprocess.run(psql_autre + ["-X", "-q", "-v", "ON_ERROR_STOP=1", "-d", T.BASE], input=texte, capture_output=True, text=True)
    verifier(r.returncode != 0 and "À lancer en postgres" in r.stderr, "par un autre rôle que postgres : refusé")
    T.sql("revoke usage on schema vacances from essai_autre;", T.BASE)
    verifier(T.sql(T.EMPREINTE) == avant, "… et rien n'est modifié")

    T.fichier(M4)
    verifier(True, "vacances_0004 se colle sur la base à l'image de la réelle")
    refus, err = T.fichier(M4, attendre_erreur=True)
    verifier(refus and "déjà collée" in err, "un second collage est refusé, sans rien modifier")
    verifier(T.sql("select md5(string_agg(x::text, ',' order by x::text)) from vacances.cases x;") == cases_avant
             and T.sql("select md5(string_agg(x::text, ',' order by x::text)) from vacances.calendriers x;") == lignes_avant,
             "aucune ligne existante n'est modifiée (calendriers et cases)")
    lignes = verif(M4V)
    verifier(len(lignes) == 6 and all(x.endswith("|ok") for x in lignes), f"vérification en lecture : {len(lignes)} lignes, toutes « ok »")

    # --- la durée -------------------------------------------------------------------------------------
    for j in (31, 32, 35):
        r = creer(p, j)
        verifier(r["ok"] and r["cases"] == j, f"un calendrier de {j} jours est créé ({r.get('cases')} cases)")
    r = creer(p, 36)
    verifier(not r["ok"] and "35 jours au plus" in r["message"], f"36 jours refusés ({r['message']})")
    jour = T.sql("select vacances.jour();")
    for j, ok in ((35, True), (36, False)):
        m = T.anon("cv_prof_modifier_calendrier", p_code=p, p_calendrier=ancien["id"], p_nom="Essai allongé", p_debut=jour,
                   p_fin=T.sql(f"select ('{jour}'::date + {j - 1})::text;"), p_themes="{py-boucles}", p_mode="alternance", p_affichage_classe="jauge")
        verifier(m["ok"] == ok and (not ok or m["cases"] == 35), f"modifier le calendrier de 30 jours en {j} jours : {'accepté' if ok else 'refusé'} ({m.get('cases', m.get('message'))})")
    themes = "{" + ",".join(f"t{i}" for i in range(1, 21)) + "}"
    r = creer(p, 35, themes=themes, mode="chaque_theme")
    verifier(r["ok"] and r["cases"] == 700, f"20 thèmes, une case par thème et par jour, 35 jours : {r.get('cases')} cases (700)")

    # --- l'inverse ------------------------------------------------------------------------------------
    av = T.sql(T.EMPREINTE)
    refus, err = T.fichier(M4I, attendre_erreur=True)
    verifier(refus and "plus de 30 jours" in err and T.sql(T.EMPREINTE) == av, "l'inverse est refusé tant qu'un calendrier dure plus de 30 jours, sans rien modifier")
    T.construire(T.BASE)
    avant = T.sql(T.EMPREINTE)
    T.fichier(M4)
    T.fichier(M4I)
    verifier(T.sql(T.EMPREINTE) == avant, "l'inverse, sur une base propre : empreinte identique à celle d'avant 0004")
    refus, err = T.fichier(M4I, attendre_erreur=True)
    verifier(refus and "n'est pas là" in err, "l'inverse sans 0004 : refusé")
    T.fichier(M4)
    verifier(True, "0004 se recolle après l'inverse")

    # --- indépendance avec vacances_0003 --------------------------------------------------------------
    T.construire(T.BASE)
    T.fichier(M3)
    T.fichier(M4)
    e34 = T.sql(T.EMPREINTE)
    l3 = verif(M3V)
    verifier(l3 and all(x.endswith("|ok") for x in l3), "0003 puis 0004 : la vérification de 0003 reste « ok »")
    T.construire(T.BASE)
    T.fichier(M4)
    T.fichier(M3)
    verifier(T.sql(T.EMPREINTE) == e34, "0004 puis 0003 : même empreinte que 0003 puis 0004")
    T.fichier(M3I)
    l4 = verif(M4V)
    verifier(all(x.endswith("|ok") for x in l4), "l'inverse de 0003 passe avec 0004 en base, et 0004 reste « ok »")
    T.sql(f"drop database {T.BASE};", "postgres")

    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
