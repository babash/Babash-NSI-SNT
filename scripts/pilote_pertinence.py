#!/usr/bin/env python3
"""Pilote du tri par pertinence de la bibliothèque (T218) : les premiers résultats de requêtes réalistes.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/pilote_pertinence.py [--racine DOSSIER_DU_DEPOT] [--travail DOSSIER] [--nombre 8] [--json FICHIER]

Le pilote construit la bibliothèque dans une copie de travail (comme scripts/tests/test_bibliotheque.py), la sert en
local, ouvre chaque requête dans Chromium et lit les ressources affichées, dans l'ordre de la page, sans tri imposé
dans l'adresse (le tri par défaut). Lancé sur une copie de main puis sur la branche, il donne l'avant et l'après.
Il faut Playwright et Chromium.
"""
import argparse
import functools
import http.server
import importlib.util
import json
import os
import sys
import threading
import urllib.parse

ICI = os.path.dirname(os.path.abspath(__file__))

# Six requêtes d'un·e prof : (nom, adresse de la bibliothèque sans « ? »)
REQUETES = [
    ("« arbres »", "q=arbres"),
    ("Terminale + notion ABR", "niv=terminale&notion=donnees.arbre.abr"),
    ("« récursivité TD »", "q=r%C3%A9cursivit%C3%A9%20TD"),
    ("Seconde + type Exerciseur (exercices autocorrigés ; les quizz ont leur type depuis T307)", "niv=seconde&type=exerciseur"),
    ("« sql bac »", "q=sql%20bac"),
    ("modalités en autonomie (147 fiches) ou débranché (10)", "usage=en-autonomie,debranche"),
]


def charger_test(racine):
    spec = importlib.util.spec_from_file_location("test_bibliotheque", os.path.join(racine, "scripts", "tests", "test_bibliotheque.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lire(racine, travail, nombre, requetes=REQUETES):
    """Rend [(nom, adresse, nombre total, [(id, titre, origine)])] pour chaque requête."""
    from playwright.sync_api import sync_playwright
    t = charger_test(racine)
    d = t.preparer(racine, travail)
    bib = json.load(open(os.path.join(d, "donnees", "bibliotheque.json"), encoding="utf-8"))
    origine = {f["id"]: f.get("origine") for f in bib["ressources"]}
    titres = {f["id"]: f.get("titre") for f in bib["ressources"]}
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(t.Discret, directory=d))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/bibliotheque/"
    out = []
    try:
        with sync_playwright() as p:
            nav = p.chromium.launch()
            pg = nav.new_page()
            for nom, adresse in requetes:
                pg.goto(base + "?" + adresse)
                pg.wait_for_selector("ul.resultats li, .vide, .compte", timeout=20000)
                pg.wait_for_timeout(600)   # le texte des documents arrive après : la page se refait
                total = pg.locator(".compte").first.inner_text()
                ids = pg.eval_on_selector_all("ul.resultats > li", """els => els.map(li => {
                    const a = li.querySelector('a[href*="r="]');
                    const m = a && /[?&]r=([^&#]+)/.exec(a.getAttribute('href'));
                    return m ? decodeURIComponent(m[1]) : '';
                })""")[:nombre]
                out.append((nom, adresse, total, [(i, titres.get(i), origine.get(i)) for i in ids]))
            nav.close()
    finally:
        srv.shutdown()
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--racine", default=os.path.dirname(ICI))
    a.add_argument("--travail", default=None)
    a.add_argument("--nombre", type=int, default=8)
    a.add_argument("--json", default=None, help="enregistrer le résultat en JSON")
    args = a.parse_args()
    res = lire(os.path.abspath(args.racine), args.travail, args.nombre)
    for nom, adresse, total, lignes in res:
        print(f"\n{nom}  (?{urllib.parse.unquote(adresse)}) : {total}")
        for k, (i, titre, orig) in enumerate(lignes, 1):
            print(f"  {k}. {titre}  [{i}, {orig}]")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
