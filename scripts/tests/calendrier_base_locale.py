#!/usr/bin/env python3
"""Outils des essais du Calendrier sur une base Postgres LOCALE (jamais la base réelle) : construire la base comme
la réelle, appeler une fonction d'entrée en anon, coller un fichier, l'empreinte des schémas vacances et commun.
Repris de scripts/tests/test_calendrier_compte_commun.py (branche du Calendrier relié à la planque), pour le
repli « durée seule » (T298)."""
import json
import os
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


