#!/usr/bin/env python3
"""Essais de 0015 (« quizz » avec deux z dans 32 textes du catalogue, dont 3 seulement s'affichent aujourd'hui, T333), sur une base Postgres
LOCALE. Jamais la base réelle. Données inventées.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_supabase_0015.py --psql "psql -h /chemin/socket -p 55433 -U postgres"

La base est reconstruite comme la réelle (calendrier_base_locale.construire : socle, Calendrier, 0007, 0008,
0010, 0014), puis :
- l'empreinte du schéma commun (scripts/supabase_empreinte_commun.sql, avec en plus le détail des activités)
  est affichée, pour la comparer à celle de la base réelle, lue en lecture ;
- la vérification en lecture : des « ÉCART » avant (textes à un z), 8 « ok » sur 8 après ;
- 0015 change exactement 32 textes (4 tables) et rien d'autre : seules les données des référentiels changent
  dans l'empreinte ; aucune clé ne change ; un compte inventé voit le nouveau nom dans le journal de ses crédits ;
- sûreté : refus au second collage, refus si un texte attendu a changé, refus si une ligne manque, refus par
  un autre rôle que postgres ; chaque refus ne modifie rien (empreinte identique) ;
- l'inverse rend exactement l'empreinte d'avant 0015, se refuse s'il est relancé ; 0015 se recolle ;
- schema.sql, lancé dans une base neuve, donne la même empreinte que les migrations après 0015.
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import os
import shlex
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, ICI)
import calendrier_base_locale as T  # noqa: E402

ECHECS = []
M = "supabase/0015-quizz-deux-z.sql"
MI = "supabase/0015-quizz-deux-z-inverse.sql"
MV = "supabase/0015-quizz-deux-z-verification.sql"


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def empreinte_requete():
    s = open(os.path.join(RACINE, "scripts/supabase_empreinte_commun.sql"), encoding="utf-8").read()
    ajout = ("  union all select 'donnees', 'activites_detail', md5((select string_agg((to_jsonb(t))::text, ';' "
             "order by application collate \"C\", cle collate \"C\") from commun.activites t))\n")
    s = s.replace("  union all select 'donnees', 'menage',", ajout + "  union all select 'donnees', 'menage',")
    return s


EMP = None


def empreinte(base=None):
    return dict(tuple(x.split("|", 1)) for x in T.sql(EMP, base).splitlines())


def lignes_donnees(base=None):
    """Les lignes « donnees » de l'empreinte, une par table de référence."""
    q = EMP.replace("select genre, count(*) as n, md5(string_agg(nom||' '||valeur, chr(10) order by (nom||' '||valeur) collate \"C\")) as empreinte from lignes group by genre order by genre;",
                    "select nom || '=' || valeur from lignes where genre = 'donnees' order by nom;")
    return dict(x.split("=", 1) for x in T.sql(q, base).splitlines())


def verif(base=None):
    sortie = T.fichier(MV, base)
    return [x for x in sortie.splitlines() if x.split("|")[-1] in ("ok", "ÉCART")]


def main():
    global EMP
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    T.PSQL = shlex.split(ap.parse_args().psql)
    EMP = empreinte_requete()
    T.BASE = "essai_t333"
    T.construire(T.BASE)

    e0 = empreinte()
    print("Empreinte locale avant 0015 (à comparer à la base réelle) :")
    for k, v in sorted(e0.items()):
        print("   ", k, v)
    d0 = lignes_donnees()
    v0 = verif()
    verifier(len(v0) == 8 and [x.endswith("ÉCART") for x in v0] == [True, True] + [False] * 6,
             "avant 0015 : la vérification dit « ÉCART » pour les textes (0/0/0/0 et 32 à un z), « ok » pour le reste : "
             + " ; ".join(x.split("|")[2] for x in v0[:2]))

    # Un compte inventé, avec un cours-quizz suivi : le journal de ses crédits montre le nom de l'activité.
    jeton = T.anon("commun_creer", p_pseudo="Essai Lune", p_garde_jours=1)["jeton"]
    r = T.anon("commun_evenement_page", p_jeton=jeton, p_application="quizz_nsi", p_evenement="cours_quiz_suivi", p_cle="quiz:graphes")
    if not r.get("ok"):
        # quizz_nsi ne donne pas de crédits par la page : le gain passe par la séance, comme en classe (essai local).
        T.sql(f"select commun.gagner_xp(commun.compte_par_jeton('{jeton}'), 'quizz_nsi', 'cours_quiz_suivi', 'quiz:graphes', 'seance');")
    def journal():
        f = T.anon("commun_reprise", p_jeton=jeton)["fiche"]
        return [x.get("nom") for x in f.get("journal", f.get("credits_journal", []))] if isinstance(f, dict) else []
    j0 = journal()
    print("    journal avant :", j0)
    d0 = lignes_donnees()
    e0 = empreinte()

    # --- sûreté avant le collage ----------------------------------------------------------------------
    T.sql("do $$ begin if not exists (select 1 from pg_roles where rolname = 'essai_autre') then create role essai_autre login; end if; end $$;", "postgres")
    T.sql("grant usage on schema commun to essai_autre; grant select on all tables in schema commun to essai_autre;")
    psql_autre = T.PSQL[:]
    i = psql_autre.index("-U") + 1 if "-U" in psql_autre else None
    if i:
        psql_autre[i] = "essai_autre"
        sauve = T.PSQL
        T.PSQL = psql_autre
        refus, err = T.fichier(M, attendre_erreur=True)
        T.PSQL = sauve
        verifier(refus and ("postgres" in err or "permission" in err), "un autre rôle que postgres : refusé")
    T.sql("revoke all on all tables in schema commun from essai_autre; revoke usage on schema commun from essai_autre;")
    verifier(empreinte() == e0, "  … et rien n'a changé")

    T.sql("update commun.activites set nom = 'Cours-quiz : Graphes (modifié)' where application = 'quizz_nsi' and cle = 'quiz:graphes';")
    e_mod = empreinte()
    refus, err = T.fichier(M, attendre_erreur=True)
    verifier(refus and "Une ligne manque ou un texte" in err and "quiz:graphes" in err, "un texte qui n'est pas celui attendu : refusé, et nommé")
    verifier(empreinte() == e_mod, "  … et rien n'a changé")
    T.sql("update commun.activites set nom = 'Cours-quiz : Graphes' where application = 'quizz_nsi' and cle = 'quiz:graphes';")

    T.sql("drop database if exists essai_t333_manque;", "postgres")
    T.sql("create database essai_t333_manque template essai_t333;", "postgres")
    T.sql("delete from commun.recompenses where haut_fait = 'rebond' and application = 'quizz_nsi'; "
          "delete from commun.hauts_faits where application = 'quizz_nsi' and id = 'rebond';", "essai_t333_manque")
    e_m = empreinte("essai_t333_manque")
    refus, err = T.fichier(M, "essai_t333_manque", attendre_erreur=True)
    verifier(refus and "Une ligne manque ou un texte" in err and "rebond" in err, "une ligne attendue qui manque (le haut fait Rebond) : refusé, et nommée")
    verifier(empreinte("essai_t333_manque") == e_m, "  … et rien n'a changé")
    T.sql("drop database essai_t333_manque;", "postgres")
    verifier(empreinte() == e0, "la base d'essai est revenue à l'état de départ")

    # --- le collage --------------------------------------------------------------------------------------
    T.fichier(M)
    e1 = empreinte()
    d1 = lignes_donnees()
    change = sorted(k for k in e0 if e0[k] != e1[k])
    verifier(change == ["donnees"], f"0015 : seules les données des référentiels changent ({change})")
    dchange = sorted(k for k in d0 if d0[k] != d1[k])
    verifier(dchange == ["activites_detail", "baremes", "elements", "hauts_faits"],
             f"0015 : exactement 4 tables touchées ({dchange})")
    v1 = verif()
    verifier(len(v1) == 8 and all(x.endswith("|ok") for x in v1), f"après 0015 : la vérification donne {sum(x.endswith('|ok') for x in v1)} « ok » sur 8")
    n = T.sql("select (select count(*) from commun.elements where description ~ 'cours-quizz') + (select count(*) from commun.hauts_faits where description ~ 'cours-quizz') "
              "+ (select count(*) from commun.baremes where nom ~ 'Cours-quizz') + (select count(*) from commun.activites where nom ~ '^Cours-quizz : ');")
    verifier(n == "32", f"32 textes à deux z ({n})")
    cles = T.sql("select (select count(*) from commun.activites where cle like 'quiz:%') || '/' || (select count(*) from commun.baremes where evenement = 'cours_quiz_suivi') "
                 "|| '/' || (select count(*) from commun.applications where id = 'quizz_nsi');")
    verifier(cles == "25/1/1", f"les clés sont gardées : quiz:…, cours_quiz_suivi, quizz_nsi ({cles})")
    j1 = journal()
    print("    journal après :", j1)
    verifier(j0 != j1 and any("Cours-quizz : Graphes" == x for x in j1), "le compte inventé voit « Cours-quizz : Graphes » dans le journal de ses crédits")

    # --- seconde application -----------------------------------------------------------------------------
    refus, err = T.fichier(M, attendre_erreur=True)
    verifier(refus and "déjà là" in err, "une seconde application s'arrête (« déjà là »), sans rien modifier")
    verifier(empreinte() == e1, "  … empreinte identique")

    # --- l'inverse -----------------------------------------------------------------------------------------
    T.fichier(MI)
    verifier(empreinte() == e0, "l'inverse rend exactement l'empreinte d'avant 0015")
    verifier(lignes_donnees() == d0, "  … y compris le détail des 4 tables")
    refus, err = T.fichier(MI, attendre_erreur=True)
    verifier(refus and "n'est pas là" in err, "l'inverse relancé s'arrête (« pas là »), sans rien modifier")
    verifier(empreinte() == e0, "  … empreinte identique")
    T.fichier(M)
    verifier(empreinte() == e1, "0015 se recolle : même empreinte qu'au premier collage")

    # --- schema.sql dans une base neuve ---------------------------------------------------------------------
    T.sql("drop database if exists essai_t333_schema;", "postgres")
    T.sql("create database essai_t333_schema;", "postgres")
    T.sql("create schema extensions; create extension pgcrypto with schema extensions;", "essai_t333_schema")
    T.fichier("supabase/schema.sql", "essai_t333_schema")
    es = empreinte("essai_t333_schema")
    ecart = sorted(k for k in es if es[k] != e1.get(k))
    # Le registre (vue) lit les schémas des applications : la base d'essai les a (Calendrier…), la base neuve non.
    verifier(not [k for k in ecart if k not in ("vue",)], f"schema.sql dans une base neuve : même empreinte qu'après 0015 (écarts : {ecart or 'aucun'})")
    T.sql("drop database essai_t333_schema;", "postgres")

    print()
    print("Tout passe." if not ECHECS else f"{len(ECHECS)} échec(s).")
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
