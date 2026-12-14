#!/usr/bin/env python3
"""Les types « Quizz », « QCM Pronote » et « Escape game » dans Chromium (T307) : bibliothèque et rubriques.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_types_quizz.py [--racine DOSSIER_DU_DEPOT] [--travail DOSSIER] [--captures DOSSIER]

Deux copies de travail, construites comme celle de test_bibliotheque.py :
  - « fiches du dépôt » : les fiches telles qu'elles sont ;
  - « état d'arrivée » : les mêmes, mises par scripts/types_quizz.py --simuler dans l'état que le Bibliothécaire
    leur donnera (QCM Pronote seul, Cours + Quizz, Quizz seul, Escape game).
Dans chacune : le filtre « Type » de la bibliothèque a la valeur d'un nouveau type si et seulement si une fiche la
porte, avec le bon nombre ; un filtre donné par l'adresse donne ce nombre (zéro : le message « aucune ressource »,
sans erreur) ; « quiz », « quizz » et « QCM » trouvent les quizz et les QCM Pronote ; l'étiquette « Cours-quizz »
(deux z) est sur les cours-quizz et seulement sur eux ; les rubriques gardent leurs cours-quizz. Aucune erreur de
JavaScript. Avec --captures : la bibliothèque filtrée sur « Quizz » (état d'arrivée) à 320, 768 et 1440 px, en clair
et en obscur. Il faut Playwright et Chromium. Code de retour : 0 si tous les cas passent, 1 sinon.
"""
import argparse
import functools
import http.server
import json
import os
import re
import subprocess
import sys
import threading

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE_DEFAUT = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, ICI)
from test_bibliotheque import Discret, preparer  # noqa: E402

NOUVEAUX = {"quizz": "Quizz", "qcm-pronote": "QCM Pronote", "escape-game": "Escape game"}


def est_cours_quizz(f):
    t = f.get("types") or []
    return ("cours" in t and "quizz" in t) or "cours-quiz" in t or any(
        isinstance(m, str) and m.strip().lower() == "cours-quiz" for m in f.get("mots_cles") or [])


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--racine", default=RACINE_DEFAUT)
    p.add_argument("--travail")
    p.add_argument("--captures")
    args = p.parse_args()
    racine = os.path.abspath(args.racine)
    if args.travail:
        os.makedirs(args.travail, exist_ok=True)

    etats = []
    d1 = preparer(racine, args.travail)
    etats.append(("fiches du dépôt", d1))
    d2 = preparer(racine, args.travail)
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(racine, "scripts", "types_quizz.py"), "--simuler", d2],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("simulation impossible :\n" + r.stdout + r.stderr)
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(racine, "scripts", "construire_bibliotheque.py"), "--racine", d2],
                       capture_output=True, text=True, timeout=300)
    if r.returncode:
        sys.exit("construction impossible (état d'arrivée) :\n" + r.stdout + r.stderr)
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(racine, "scripts", "types_quizz.py"), "--racine", d2],
                       capture_output=True, text=True)
    etats.append(("état d'arrivée", d2))

    from playwright.sync_api import sync_playwright
    n, echecs = 0, 0

    def cas(titre, ok, detail=""):
        nonlocal n, echecs
        n += 1
        if ok:
            print("  ok     " + titre)
        else:
            echecs += 1
            print("  ÉCHEC  " + titre + ("\n         " + str(detail) if detail else ""))

    cas("état d'arrivée : scripts/types_quizz.py ne trouve aucun écart", r.returncode == 0, r.stdout[-600:])

    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        rubriques = {}
        for nom, d in etats:
            print(f"Bibliothèque ({nom})")
            fiches = json.load(open(os.path.join(d, "donnees", "bibliotheque.json"), encoding="utf-8"))["ressources"]
            serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Discret, directory=d))
            threading.Thread(target=serveur.serve_forever, daemon=True).start()
            site = "http://127.0.0.1:%d/" % serveur.server_address[1]
            erreurs = []
            ctx = nav.new_context(viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)

            def ouvrir(suite=""):
                page.goto(site + "bibliotheque/" + suite, wait_until="networkidle")
                page.wait_for_selector(".compte, .fiche-titre, .alerte, .retour", timeout=15000)

            def compte():
                m = re.match(r"(\d+)", page.text_content(".compte") or "")
                return int(m.group(1)) if m else None

            ouvrir()
            for t, lib in NOUVEAUX.items():
                nb = sum(1 for f in fiches if t in (f.get("types") or []))
                bouton = page.locator(f"#f-type-{t}")
                if nb:
                    cas(f"filtre « {lib} » présent, {nb} ressource(s)", bouton.count() == 1
                        and (page.text_content(f"#f-type-{t} .nb") or "") == str(nb)
                        and lib in (page.text_content(f"#f-type-{t}") or ""),
                        page.text_content(f"#f-type-{t}") if bouton.count() else "absent")
                    bouton.click()
                    page.wait_for_timeout(300)
                    cas(f"un appui sur « {lib} » : {nb} ressource(s)", compte() == nb, compte())
                    bouton.click()
                    page.wait_for_timeout(200)
                    bouton.click()
                    page.wait_for_timeout(300)
                else:
                    cas(f"aucune fiche « {lib} » : pas de valeur à zéro dans le filtre", bouton.count() == 0)
                ouvrir(f"?type={t}")
                if nb:
                    cas(f"?type={t} dans l'adresse : {nb} ressource(s), puce « Type : {lib} »", compte() == nb
                        and lib in (page.text_content(".puces") or ""), f"{compte()} ; {page.text_content('.puces')}")
                else:
                    cas(f"?type={t} dans l'adresse : aucune ressource, un message", "Aucune ressource" in page.inner_text("main"),
                        page.inner_text("main")[:200])
                ouvrir()

            # La recherche : chaque quizz et chaque QCM Pronote est trouvé
            quizz = {f["id"] for f in fiches if "quizz" in (f.get("types") or [])}
            pronote = {f["id"] for f in fiches if "qcm-pronote" in (f.get("types") or [])}
            # avant la mise à jour des fiches, la recherche les trouve par leurs titres et leurs mots-clés
            q_att = quizz or {f["id"] for f in fiches if f["id"].startswith("quizznsi-")}
            p_att = pronote or {f["id"] for f in fiches if re.match(r"qcm-(nsi1|nsit|snt)-", f["id"])}
            for q, att in (("quizz", q_att), ("quiz", q_att), ("QCM", p_att | quizz)):
                ouvrir("?q=" + q + "&vue=liste")
                trouves = set(page.evaluate("[...document.querySelectorAll('.res .lien-fiche')].map(a => new URL(a.href).searchParams.get('r'))"))
                tout = compte() or 0
                # au plus 30 affichées d'abord : on compare au nombre annoncé
                cas(f"« {q} » : au moins {len(att)} ressource(s) annoncée(s), les premières en font partie",
                    tout >= len(att) and (not att or trouves & att), f"annoncées {tout}, affichées {sorted(trouves)[:6]}")
            ouvrir("?q=escape")
            esc = {f["id"] for f in fiches if "escape-game" in (f.get("types") or [])} or {"escape-margouillat-a-parle"}
            trouves = set(page.evaluate("[...document.querySelectorAll('.res .lien-fiche')].map(a => new URL(a.href).searchParams.get('r'))"))
            cas("« escape » trouve l'escape game du binaire", esc <= trouves, sorted(trouves))

            # L'étiquette « Cours-quizz » : sur les cours-quizz, deux z, et seulement sur eux
            ouvrir("?type=" + ("quizz" if quizz else "exerciseur") + "&vue=liste")
            etiquettes = page.evaluate("[...document.querySelectorAll('.res-cours-quiz .etiquette-signal')].map(e => e.textContent)")
            attendus = {f["id"] for f in fiches if est_cours_quizz(f) and ("quizz" in (f.get("types") or []) if quizz else "exerciseur" in (f.get("types") or []))}
            cas("l'étiquette dit « Cours-quizz » (deux z)", etiquettes and all(e == "Cours-quizz" for e in etiquettes), etiquettes[:3])
            marques = set(page.evaluate("[...document.querySelectorAll('.res.res-cours-quiz .lien-fiche')].map(a => new URL(a.href).searchParams.get('r'))"))
            vues = set(page.evaluate("[...document.querySelectorAll('.res .lien-fiche')].map(a => new URL(a.href).searchParams.get('r'))"))
            cas("l'étiquette est sur les cours-quizz affichés, et seulement eux", marques == (attendus & vues),
                f"en trop {sorted(marques - attendus)} ; manquent {sorted((attendus & vues) - marques)}")
            if nom == "état d'arrivée":
                rev = {f["id"] for f in fiches if f["id"].startswith("quizznsi-revision-")}
                cas("un quizz de révision n'a pas l'étiquette", not (marques & rev), sorted(marques & rev))
            if args.captures and nom == "état d'arrivée":
                os.makedirs(args.captures, exist_ok=True)
                for largeur in (320, 768, 1440):
                    for mode in ("light", "dark"):
                        c2 = nav.new_context(viewport={"width": largeur, "height": 900}, color_scheme=mode)
                        p2 = c2.new_page()
                        p2.on("pageerror", lambda e: erreurs.append(str(e)))
                        p2.goto(site + "bibliotheque/?type=quizz", wait_until="networkidle")
                        p2.wait_for_selector(".compte", timeout=15000)
                        deb = p2.evaluate("document.documentElement.scrollWidth - innerWidth")
                        cas(f"{largeur} px, {'clair' if mode == 'light' else 'obscur'} : filtre « Quizz », sans débordement", deb <= 0, deb)
                        p2.screenshot(path=os.path.join(args.captures, f"quizz-{largeur}-{mode}.png"), full_page=largeur == 320)
                        c2.close()

            # Les rubriques : les ressources marquées « Cours-quizz »
            marquees = {}
            for rub in ("nsi-premiere", "nsi-terminale", "snt"):
                page.goto(site + rub + "/", wait_until="networkidle")
                page.wait_for_timeout(800)
                marquees[rub] = sorted(set(page.evaluate(
                    "[...document.querySelectorAll('.res.res-cours-quiz a')].map(a => a.textContent.trim()).filter(Boolean)")))
                txt = set(page.evaluate("[...document.querySelectorAll('.res-cours-quiz .etiquette-signal')].map(e => e.textContent)"))
                cas(f"{rub}/ : {len(marquees[rub])} lien(s) marqué(s), étiquette « Cours-quizz »", not txt or txt == {"Cours-quizz"}, txt)
            rubriques[nom] = marquees
            cas(f"aucune erreur de JavaScript ({nom})", not erreurs, erreurs[:3])
            ctx.close()
            serveur.shutdown()
        nav.close()

    print("Rubriques : les cours-quizz restent marqués")
    avant, apres = rubriques["fiches du dépôt"], rubriques["état d'arrivée"]
    for rub in avant:
        perdus = set(avant[rub]) - set(apres[rub])
        gagnes = set(apres[rub]) - set(avant[rub])
        cas(f"{rub}/ : aucun cours-quizz ne perd son étiquette", not perdus, sorted(perdus))
        if gagnes:
            print(f"         {rub}/ : marqués en plus dans l'état d'arrivée : {sorted(gagnes)}")

    print(f"\n{n} cas, {echecs} échec(s)")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
