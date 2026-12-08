#!/usr/bin/env python3
"""Essais de vacances_0003 (le Calendrier relié au compte commun, T294), sur une base Postgres LOCALE.
Jamais la base réelle. Données inventées.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_compte_commun.py --psql "psql -h /chemin/socket -p 54394 -U postgres"

Le test reconstruit la base « essai_t294_sql » comme la base réelle (socle 0001, 0003, 0005 ; Calendrier 0001
et 0002 ; 0009, 0007, 0008, 0010, 0014), puis :
- colle vacances_0003, refuse un second collage et la mauvaise base ;
- joue, en anon comme les pages, les parcours : entrée par la planque, gains d'une case (une fois),
  case pas encore ouverte, autre calendrier, résultat fabriqué, plafond du jour, chaque haut fait,
  jeu sans compte, ancien code relié (dans le Calendrier, puis dans la planque), fusion, pseudo déjà pris,
  effacement (Calendrier seul, puis « partout »), ménage des liens ;
- vérifie qu'anon ne lit aucune table, et la vérification en lecture ;
- l'inverse : refusé une fois utilisé ; sur une base propre, il rend exactement l'empreinte d'avant,
  puis 0003 se recolle.
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import json
import os
import shlex
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
BASE = "essai_t294_sql"
ECHECS = []
PSQL = []


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def texte_pg16(t):
    v = subprocess.run(["psql", "--version"], capture_output=True, text=True).stdout.split()[-1]
    return t.replace(", maintain", "") if v.startswith("16") else t


def sql(requete, base=None, attendre_erreur=False):
    r = subprocess.run(PSQL + ["-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-d", base or BASE],
                       input=requete, capture_output=True, text=True)
    if attendre_erreur:
        return r.returncode != 0, r.stderr
    if r.returncode:
        sys.exit("SQL en échec : " + r.stderr[-800:] + "\n" + requete[:300])
    return r.stdout.strip()


def fichier(chemin, base=None, attendre_erreur=False):
    return sql(texte_pg16(open(os.path.join(RACINE, chemin), encoding="utf-8").read()), base, attendre_erreur)


def anon(fonction, **args):
    """Appelle une fonction d'entrée comme la page : en anon, avec des paramètres nommés."""
    return anon_base(None, fonction, **args)


def anon_base(base, fonction, **args):
    """La même chose, dans une base donnée (None : la base de l'essai)."""
    def lit(v):
        if v is None:
            return "null"
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, int):
            return str(v)
        return "'" + str(v).replace("'", "''") + "'"
    params = ", ".join(f"{k} => {lit(v)}" for k, v in args.items())
    sortie = sql(f"set role anon; select public.{fonction}({params})::text;", base)
    return json.loads(sortie.splitlines()[-1])


def construire(base):
    sql(f"drop database if exists {base};", "postgres")
    sql(f"create database {base};", "postgres")
    sql("do $$ begin if not exists (select 1 from pg_roles where rolname = 'anon') then "
        "create role anon nologin; create role authenticated nologin; create role service_role nologin bypassrls; end if; end $$;", "postgres")
    sql("create schema extensions; create extension pgcrypto with schema extensions; create table public.snt_responses (id int); "
        "create schema court_circuit; create schema grand_oral; create schema lagon; create schema gombessa;", base)
    for f in ("supabase/0001-droits-par-defaut.sql", "supabase/0003-schema-commun.sql", "supabase/0005-registre-court-circuit.sql",
              "calendrier/supabase/0001-calendrier.sql", "calendrier/supabase/0002-index-resultats.sql",
              "supabase/0009-registre-vacances.sql", "supabase/0007-compte-commun.sql", "supabase/0008-enseignants-communs.sql",
              "supabase/0010-catalogue.sql", "supabase/0014-haut-a-gagner.sql"):
        fichier(f, base)


EMPREINTE = """
select string_agg(k || ' ' || h, E'\\n' order by k) from (
select 'fonctions' k, md5(string_agg(p.oid::regprocedure::text || md5(pg_get_functiondef(p.oid)) || coalesce(obj_description(p.oid, 'pg_proc'), '')
       || coalesce(p.proacl::text, ''), ',' order by p.oid::regprocedure::text collate "C")) h
  from pg_proc p where p.pronamespace in ('vacances'::regnamespace, 'commun'::regnamespace)
     or (p.pronamespace = 'public'::regnamespace and (p.proname like 'cv\\_%' or p.proname like 'commun\\_%'))
union all select 'colonnes', md5(string_agg(x, ',' order by x collate "C")) from (select c.table_schema || c.table_name || c.column_name || c.data_type || c.is_nullable || coalesce(c.column_default, '')
       || coalesce(col_description((c.table_schema || '.' || c.table_name)::regclass, c.ordinal_position), '') as x
  from information_schema.columns c where c.table_schema in ('vacances', 'commun')) c
union all select 'contraintes', md5(string_agg(conrelid::regclass::text || conname || pg_get_constraintdef(oid), ',' order by conrelid::regclass::text || conname collate "C"))
  from pg_constraint where connamespace in ('vacances'::regnamespace, 'commun'::regnamespace)
union all select 'tables', md5(string_agg(c.oid::regclass::text || coalesce(obj_description(c.oid, 'pg_class'), '') || c.relrowsecurity
       || coalesce(c.relacl::text, ''), ',' order by c.oid::regclass::text collate "C")) from pg_class c where c.relnamespace in ('vacances'::regnamespace, 'commun'::regnamespace)
union all select 'index', md5(string_agg(indexdef, ',' order by indexdef collate "C")) from pg_indexes where schemaname in ('vacances', 'commun')
union all select 'applications', md5(string_agg((to_jsonb(a) - 'cree_le')::text, ',' order by a.id)) from commun.applications a
) x;
"""


def main():
    global PSQL
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    PSQL = shlex.split(ap.parse_args().psql)

    construire(BASE)
    avant = sql(EMPREINTE)

    # --- collage, second collage, mauvaise base -------------------------------------------------
    fichier("calendrier/supabase/0003-compte-commun.sql")
    verifier(True, "vacances_0003 se colle sur la base à l'image de la réelle")
    refus, err = fichier("calendrier/supabase/0003-compte-commun.sql", attendre_erreur=True)
    verifier(refus and "déjà collée" in err, "un second collage est refusé, sans rien modifier")
    sql("drop database if exists essai_t294_vide;", "postgres")
    sql("create database essai_t294_vide;", "postgres")
    refus, err = fichier("calendrier/supabase/0003-compte-commun.sql", "essai_t294_vide", attendre_erreur=True)
    verifier(refus and "pas la bonne base" in err, "sur une base sans le Calendrier : refusé")
    sql("drop database essai_t294_vide;", "postgres")
    verif = sql(texte_pg16(open(os.path.join(RACINE, "calendrier/supabase/0003-compte-commun-verification.sql"), encoding="utf-8").read()))
    lignes = [l for l in verif.splitlines() if l.split("|")[-1] in ("ok", "ÉCART")]
    verifier(lignes and all(l.split("|")[-1] == "ok" for l in lignes), f"vérification en lecture : {sum(l.endswith('|ok') for l in lignes)} « ok » sur {len(lignes)}")

    # --- anon ne lit rien -------------------------------------------------------------------------
    refus, _ = sql("set role anon; select count(*) from vacances.eleves;", attendre_erreur=True)
    verifier(refus, "anon ne lit pas vacances.eleves")
    refus, _ = sql("set role anon; select vacances.hauts_faits_de(gen_random_uuid());", attendre_erreur=True)
    verifier(refus, "anon n'appelle pas une fonction interne")

    # --- l'enseignant·e (inventé) et deux calendriers ---------------------------------------------
    p = anon("cv_prof_creer_espace", p_nom="Mme T.")
    code_prof = p["code_affiche"]
    jour = sql("select vacances.jour();")
    themes = "{py-boucles,binaire,py-conditions}"
    sql(f"set role anon; select public.cv_prof_creer_calendrier('{code_prof}', 'Essai Noël', '{jour}', ('{jour}'::date + 29), '{themes}', 'alternance', 'jauge');")
    sql(f"set role anon; select public.cv_prof_creer_calendrier('{code_prof}', 'Autre classe', '{jour}', ('{jour}'::date + 9), '{{binaire}}', 'alternance', 'jauge');")
    cal, cal_code = sql("select id || '|' || code from vacances.calendriers where nom = 'Essai Noël';").split("|")
    autre, autre_code = sql("select id || '|' || code from vacances.calendriers where nom = 'Autre classe';").split("|")

    # --- sans compte --------------------------------------------------------------------------------
    s = anon("cv_calendrier_sans_compte", p_code_calendrier=cal_code.lower())
    ouvertes = [c for c in s.get("cases", []) if c.get("theme")]
    verifier(s.get("ok") and len(s["cases"]) == 30 and len(ouvertes) == 1 and ouvertes[0]["numero"] == 1,
             "sans compte : 30 cases, seule la case du jour donne son thème et son exercice")
    verifier(not any(k in json.dumps(s) for k in ("eleve", "pseudo", "code_affiche", '"id"')), "sans compte : aucune donnée d'élève ni identifiant dans la réponse")
    verifier(sql("select count(*) from vacances.eleves;") == "0", "sans compte : rien n'est enregistré")
    s2 = anon("cv_calendrier_sans_compte", p_code_calendrier="ZZZZ")
    verifier(not s2["ok"] and "aucun calendrier" in s2["message"], "sans compte : un lien faux est refusé (et compté)")

    # --- Zoé : planque, puis Calendrier --------------------------------------------------------------
    z = anon("commun_creer", p_pseudo="Zoé", p_garde_jours=1)
    zj = z["jeton"]
    e = anon("cv_entrer_commun", p_jeton=zj, p_code_calendrier=cal_code)
    verifier(e["ok"] and e["calendrier"] == cal and e["relie"] and e["pseudo"] == "Zoé" and e["jeton_calendrier"],
             "entrée par la planque : compte du Calendrier créé, relié, calendrier rejoint, session rendue")
    verifier(sql("select count(*) from vacances.eleves where code is null;") == "1", "le compte né de la planque n'a pas de code du Calendrier")
    e2 = anon("cv_entrer_commun", p_jeton=zj, p_code_calendrier=cal_code)
    verifier(sql("select count(*) from vacances.eleves;") == "1" and e2["calendrier"] == cal, "une seconde entrée retrouve le même compte (pas de doublon)")
    zc = e["jeton_calendrier"]

    def credits(jeton_commun):
        return anon("commun_reprise", p_jeton=jeton_commun)["fiche"]["credits"]

    r = anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=4, p_coups_de_pouce=1, p_duree_s=120)
    g = r.get("gains") or {}
    verifier(r["ok"] and g.get("credits") == 25 and [h["id"] for h in g.get("hauts_faits", [])] == ["premiere-case"]
             and [x["id"] for x in g.get("elements", [])] == ["main:case_surprise"],
             f"case 1 validée : 5 crédits + « Première case » (20) et la case-surprise (gains : {g.get('credits')})")
    verifier(credits(zj) == 25, "le solde de la planque est de 25")
    r = anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=50)
    verifier(r["gains"]["credits"] == 0 and not r["gains"]["hauts_faits"], "rejouer la même case : rien de plus")
    r = anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=1, p_niveau=2, p_reussi=True, p_etoiles=2, p_essais=3, p_coups_de_pouce=0, p_duree_s=200)
    verifier(r["gains"]["credits"] == 0, "un autre niveau de la même case : pas de crédit de plus")
    r = anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=1, p_niveau=3, p_reussi=True, p_etoiles=3, p_essais=3, p_coups_de_pouce=0, p_duree_s=300)
    verifier(r["gains"]["credits"] == 20 and [h["id"] for h in r["gains"]["hauts_faits"]] == ["costaud"],
             "niveau Costaud : le haut fait « Costaud » (20) et le bob à fanion, sans crédit de case en plus")
    r = anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=2, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    verifier(not r["ok"] and "pas encore ouverte" in r["message"], "une case pas encore ouverte : refusée, rien")
    r = anon("cv_resultat", p_jeton=zc, p_calendrier=autre, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    verifier(not r["ok"] and "pas dans ce calendrier" in r["message"], "un calendrier où l'élève n'est pas inscrit·e : refusé, rien")
    r = anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=1, p_niveau=1, p_reussi=False, p_etoiles=0, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    verifier(credits(zj) == 45, "le solde est de 45 (5 + 20 + 20) ; un échec déclaré n'enlève rien")
    # le résultat fabriqué à la main : un appel direct avec niveau 3, 0 essai, 0 seconde, est accepté comme la page
    fab = anon("commun_creer", p_pseudo="Sam", p_garde_jours=1)
    fe = anon("cv_entrer_commun", p_jeton=fab["jeton"], p_code_calendrier=cal_code)
    r = anon("cv_resultat", p_jeton=fe["jeton_calendrier"], p_calendrier=cal, p_numero=1, p_niveau=3, p_reussi=True, p_etoiles=3, p_essais=0, p_coups_de_pouce=0, p_duree_s=0)
    verifier(r["ok"] and r["gains"]["credits"] == 45, "résultat fabriqué (niveau 3, 0 essai, 0 s) : 45 crédits, comme une vraie partie (risque accepté)")
    r = anon("cv_resultat", p_jeton=fe["jeton_calendrier"], p_calendrier=cal, p_numero=1, p_niveau=3, p_reussi=True, p_etoiles=4, p_essais=0, p_coups_de_pouce=0, p_duree_s=0)
    verifier(not r["ok"], "étoiles impossibles (4 au niveau 3) : refusé")

    # --- les autres hauts faits : on avance l'horloge des cases (postgres, données inventées) -------
    # Zoé : toutes les cases du calendrier ouvertes depuis 0 à 29 jours ; les 20 premières jouées
    sql(f"update vacances.cases set jour = vacances.jour() - (30 - numero) where calendrier_id = '{cal}';")
    for n in range(2, 21):
        anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=n, p_niveau=(3 if n <= 5 else 1), p_reussi=True,
             p_etoiles=(3 if n <= 5 else 1), p_essais=2, p_coups_de_pouce=0, p_duree_s=90)
    journal = int(sql("select count(*) from commun.xp_journal j join commun.comptes c on c.id = j.compte_id where c.pseudo = 'Zoé' and j.evenement = 'mini_jeu_fait';"))
    gain_jour = int(sql("select coalesce(sum(j.xp), 0) from commun.xp_journal j join commun.comptes c on c.id = j.compte_id where c.pseudo = 'Zoé' and j.par = 'application';"))
    verifier(journal == 20 and gain_jour == 100, f"20 cases validées : 20 lignes de 5 crédits ({gain_jour} crédits de cases)")
    hf = sql("select string_agg(haut_fait, ',' order by haut_fait) from commun.hauts_faits_gagnes g join commun.comptes c on c.id = g.compte_id where c.pseudo = 'Zoé';")
    verifier(hf == "cinq-fois-costaud,costaud,dix-cases,jamais-trop-tard,premiere-case,tous-les-themes",
             f"hauts faits de Zoé : {hf} (pas encore 5 jours ni calendrier complet)")
    # cinq jours différents : on date ses résultats sur 5 jours (comme si elle avait joué ces jours-là)
    sql("update vacances.resultats r set fait_le = now() - ((r.numero % 5) || ' days')::interval "
        "from vacances.eleves e where e.id = r.eleve_id and e.pseudo = 'Zoé';")
    for n in range(21, 31):
        anon("cv_resultat", p_jeton=zc, p_calendrier=cal, p_numero=n, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    hf = sql("select string_agg(haut_fait, ',' order by haut_fait) from commun.hauts_faits_gagnes g join commun.comptes c on c.id = g.compte_id where c.pseudo = 'Zoé';")
    verifier("cinq-jours" in hf and "calendrier-complet" in hf and len(hf.split(",")) == 8, f"les 8 hauts faits : {hf}")
    verifier(sql("select count(*) from commun.hauts_faits_gagnes g join commun.comptes c on c.id = g.compte_id where c.pseudo = 'Zoé' and g.haut_fait = 'toutes-les-sortes';") == "0",
             "« Toutes les sortes » (inactif) n'est jamais accordé")
    total = credits(zj)
    verifier(total == 150 + 170, f"Zoé, calendrier de 30 cases fini : {total} crédits (150 de cases + 170 de hauts faits) : la borne d'un calendrier")

    # --- plafond du jour : un calendrier « Autre classe » de 10 cases ouvertes, puis 25 autres ----------
    sql(f"update vacances.cases set jour = vacances.jour() - 5 where calendrier_id = '{autre}';")
    anon("cv_entrer_commun", p_jeton=zj, p_code_calendrier=autre_code)
    for n in range(1, 11):
        anon("cv_resultat", p_jeton=zc, p_calendrier=autre, p_numero=n, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    du_jour = int(sql("select coalesce(sum(j.xp), 0) from commun.xp_journal j join commun.comptes c on c.id = j.compte_id where c.pseudo = 'Zoé' and j.par = 'application' and j.cree_le >= date_trunc('day', now(), 'Indian/Mayotte');"))
    attente = int(sql(f"select count(*) from vacances.resultats r join vacances.eleves e on e.id = r.eleve_id where e.pseudo = 'Zoé' and r.calendrier_id = '{autre}';"))
    verifier(du_jour == 150, f"plafond : {du_jour} crédits de cases aujourd'hui, pas plus de 150 (40 cases jouées)")
    # le lendemain (on recule les lignes du journal d'un jour), les cases en attente sont créditées à la reprise
    sql("update commun.xp_journal set cree_le = cree_le - interval '1 day';")
    rep = anon("cv_reprise", p_jeton=zc)
    verifier(rep["ok"] and rep["relie"] and rep["gains"]["credits"] == 50, f"le lendemain, cv_reprise crédite les 10 cases en attente ({rep['gains']['credits']})")

    # --- ancien code du Calendrier : Ibrahim, puis relié dans le Calendrier ---------------------------
    i = anon("cv_inscription", p_code_calendrier=cal_code, p_pseudo="Ibrahim")
    ij = i["jeton"]
    r = anon("cv_resultat", p_jeton=ij, p_calendrier=cal, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    verifier(r["ok"] and r["gains"] is None, "ancien code, pas relié : la case est gardée, aucun gain")
    co = anon("cv_connexion", p_code=i["code_affiche"].lower().replace("-", " "))
    verifier(co["ok"] and co["relie"] is False, "cv_connexion dit « pas relié »")
    ib = anon("commun_creer", p_pseudo="Ibrahim B", p_garde_jours=30)
    l = anon("cv_relier_planque", p_jeton=ib["jeton"], p_jeton_calendrier=ij)
    verifier(l["ok"] and l["gains"]["credits"] == 25, "« Relier à ma planque » : la case déjà faite rapporte 5 et « Première case » 20")
    l2 = anon("cv_relier_planque", p_jeton=ib["jeton"], p_jeton_calendrier=ij)
    verifier(l2["ok"] and l2["gains"]["credits"] == 0 and "déjà relié" in l2["message"], "relier deux fois : rien de plus")
    fiche = anon("commun_reprise", p_jeton=ib["jeton"])["fiche"]
    verifier(any(c["application"] == "vacances" and c["code_affiche"] == i["code_affiche"] for c in fiche["codes"]),
             "la planque montre le code du Calendrier parmi les codes de l'élève")

    # --- ancien code du Calendrier tapé dans la planque : Naïma --------------------------------------
    n = anon("cv_inscription", p_code_calendrier=cal_code, p_pseudo="Naïma")
    anon("cv_resultat", p_jeton=n["jeton"], p_calendrier=cal, p_numero=1, p_niveau=3, p_reussi=True, p_etoiles=3, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    ne = anon("commun_entrer", p_code=n["code_affiche"], p_garde_jours=1)
    hfn = sorted(h["id"] for h in ne["fiche"]["hauts_faits"])
    verifier(ne["ok"] and hfn == ["costaud", "premiere-case"], f"code du Calendrier dans la planque : compte commun créé et relié, hauts faits repris ({hfn})")
    rn = anon("cv_reprise", p_jeton=n["jeton"])
    verifier(rn["relie"] and rn["gains"]["credits"] == 5, "à son retour dans le Calendrier, la case faite rapporte ses 5 crédits")

    # --- fusion : Lou a un ancien code relié (compte A, par la planque) et un code de planque (B) -------
    lou = anon("cv_inscription", p_code_calendrier=cal_code, p_pseudo="Lou")
    anon("cv_resultat", p_jeton=lou["jeton"], p_calendrier=cal, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    a = anon("commun_entrer", p_code=lou["code_affiche"], p_garde_jours=1)       # compte A (né du code du Calendrier)
    b = anon("commun_creer", p_pseudo="Lou K", p_garde_jours=1)                   # compte B (la planque)
    f = anon("cv_relier_planque", p_jeton=b["jeton"], p_jeton_calendrier=lou["jeton"])
    nb = sql("select count(*) from commun.comptes where pseudo in ('Lou', 'Lou K');")
    verifier(f["ok"] and nb == "1" and credits(b["jeton"]) == 25, "fusion : le compte né du code du Calendrier rejoint la planque, 25 crédits, rien en double")

    # --- pseudo déjà pris dans un calendrier ---------------------------------------------------------
    k1 = anon("commun_creer", p_pseudo="Kenza", p_garde_jours=1)
    anon("cv_entrer_commun", p_jeton=k1["jeton"], p_code_calendrier=cal_code)
    k2 = anon("commun_creer", p_pseudo="kenza", p_garde_jours=1)
    ek = anon("cv_entrer_commun", p_jeton=k2["jeton"], p_code_calendrier=cal_code)
    verifier(ek["ok"] and ek["calendrier"] is None and "déjà pris" in (ek["message_calendrier"] or ""),
             "un pseudo déjà pris dans le calendrier : l'entrée marche, le calendrier n'est pas rejoint, la phrase le dit")
    ex = anon("cv_entrer_commun", p_jeton="00000000-0000-4000-8000-000000000000", p_code_calendrier=cal_code)
    verifier(not ex["ok"] and ex["sans_session"], "jeton de planque inconnu : refusé")

    # --- effacer --------------------------------------------------------------------------------------
    ef = anon("cv_effacer_moi", p_jeton=fe["jeton_calendrier"])
    reste = anon("commun_reprise", p_jeton=fab["jeton"])
    verifier(ef["ok"] and reste["ok"] and reste["fiche"]["credits"] == 45 and sql("select count(*) from commun.liens l join commun.comptes c on c.id = l.compte_id where c.pseudo = 'Sam';") == "0",
             "« Effacer mes données » du Calendrier : compte du Calendrier et lien effacés ; la planque garde ses crédits")
    ep = anon("commun_effacer_moi", p_jeton=k1["jeton"], p_confirmation="EFFACER", p_partout=True)
    verifier(ep["ok"] and sql("select count(*) from vacances.eleves where pseudo = 'Kenza';") == "0", "« Effacer partout » dans la planque : le compte du Calendrier part aussi")
    # ménage : un lien orphelin (compte du Calendrier effacé à la main) disparaît
    sql("insert into commun.liens (application, eleve_app_id, compte_id) select 'vacances', gen_random_uuid(), id from commun.comptes where pseudo = 'Zoé';"
        "update vacances.menage set fait_le = now() - interval '2 hours';")
    anon("cv_connexion", p_code=i["code_affiche"])
    verifier(sql("select count(*) from commun.liens l where l.application = 'vacances' and not exists (select 1 from vacances.eleves e where e.id = l.eleve_app_id);") == "0",
             "le ménage retire un lien vers un compte du Calendrier effacé")

    # --- la vérification, après usage ------------------------------------------------------------------
    verif = sql(texte_pg16(open(os.path.join(RACINE, "calendrier/supabase/0003-compte-commun-verification.sql"), encoding="utf-8").read()))
    lignes = [x for x in verif.splitlines() if x.split("|")[-1] in ("ok", "ÉCART")]
    verifier(all(x.split("|")[-1] == "ok" for x in lignes), "vérification en lecture, après usage : tout « ok »")

    # --- l'inverse --------------------------------------------------------------------------------------
    refus, err = fichier("calendrier/supabase/0003-compte-commun-inverse.sql", attendre_erreur=True)
    verifier(refus and "refusé" in err, "l'inverse est refusé une fois des comptes reliés (rien n'est retiré à un·e élève)")
    construire(BASE)
    avant = sql(EMPREINTE)
    fichier("calendrier/supabase/0003-compte-commun.sql")
    fichier("calendrier/supabase/0003-compte-commun-inverse.sql")
    apres = sql(EMPREINTE)
    verifier(apres == avant, "l'inverse, sur une base propre : empreinte identique à celle d'avant 0003 (fonctions, droits, commentaires, colonnes, contraintes, index, connecteurs)")
    if apres != avant:
        for x, y in zip(avant.splitlines(), apres.splitlines()):
            if x != y:
                print("   avant", x, "\n   après", y)
    fichier("calendrier/supabase/0003-compte-commun.sql")
    verifier(True, "0003 se recolle après l'inverse")
    # --- T298 : les inverses du socle ne passent pas sous vacances_0003 (base propre, 0003 collé, aucun usage) ---
    av = sql(EMPREINTE)
    refus, err = fichier("supabase/0014-haut-a-gagner-inverse.sql", attendre_erreur=True)
    verifier(not refus, "inverse de 0014 avec vacances_0003 : passe (0003 ne dépend pas de 0014 ; le haut à gagner n'est pas au Calendrier)")
    av14 = sql(EMPREINTE)
    refus, err = fichier("supabase/0010-catalogue-inverse.sql", attendre_erreur=True)
    verifier(refus and "défaire d'abord vacances_0003" in err and sql(EMPREINTE) == av14,
             "inverse de 0010 avec vacances_0003 : refusé (« défaire d'abord vacances_0003 »), rien n'est modifié")
    fichier("supabase/0014-haut-a-gagner.sql")
    verifier(sql(EMPREINTE) == av, "0014 se recolle : la base est celle d'avant ces essais")
    construire("essai_t298_sans0003")
    av = sql(EMPREINTE, "essai_t298_sans0003")
    fichier("supabase/0014-haut-a-gagner-inverse.sql", "essai_t298_sans0003")
    refus, err = fichier("supabase/0010-catalogue-inverse.sql", "essai_t298_sans0003", attendre_erreur=True)
    verifier(not refus, "sans vacances_0003 : l'inverse de 0014 puis celui de 0010 passent, comme avant")
    fichier("supabase/0010-catalogue.sql", "essai_t298_sans0003")
    fichier("supabase/0014-haut-a-gagner.sql", "essai_t298_sans0003")
    verifier(sql(EMPREINTE, "essai_t298_sans0003") == av, "puis 0010 et 0014 se recollent : même empreinte qu'avant")
    sql("drop database essai_t298_sans0003;", "postgres")
    # --- le script complet : socle puis Calendrier (0001, 0002, 0003 et, depuis T298, 0004), dans une base neuve ---
    fichier("calendrier/supabase/0004-duree-35-jours.sql")
    migrations = sql(EMPREINTE)
    sql("drop database if exists essai_t294_schema;", "postgres")
    sql("create database essai_t294_schema;", "postgres")
    sql("create schema extensions; create extension pgcrypto with schema extensions; create table public.snt_responses (id int); "
        "create schema court_circuit; create schema grand_oral; create schema lagon; create schema gombessa;", "essai_t294_schema")
    fichier("supabase/schema.sql", "essai_t294_schema")
    fichier("calendrier/supabase/schema.sql", "essai_t294_schema")
    complet = sql(EMPREINTE, "essai_t294_schema")
    ecarts = [x.split()[0] for x, y in zip(migrations.splitlines(), complet.splitlines()) if x != y]
    verifier(not ecarts, f"schema.sql (socle puis Calendrier) : même empreinte que les migrations (écarts : {ecarts or 'aucun'})")
    sql("drop database essai_t294_schema;", "postgres")
    sql(f"drop database {BASE};", "postgres")

    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
