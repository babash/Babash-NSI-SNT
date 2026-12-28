#!/usr/bin/env python3
"""Tests de la page bibliotheque/ dans Chromium (T50) : données, recherche, filtres, vues, fiche, adresse, clavier.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_bibliotheque.py [--racine DOSSIER_DU_DEPOT] [--travail DOSSIER] [--captures DOSSIER]

Le test prépare une copie de travail (donnees/ copié, le reste relié par des liens symboliques), y construit la
bibliothèque (scripts/construire_bibliotheque.py), la sert en local et joue des scénarios dans Chromium. Les attendus
viennent des données elles-mêmes (nombre de fiches visibles de l'extérieur, mots des titres, valeurs des filtres) :
le test marche avec les fiches d'exemple comme avec la bibliothèque complète.
Il faut Playwright et Chromium. Code de retour : 0 si tous les cas passent, 1 sinon.
"""
import argparse
import functools
import http.server
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE_DEFAUT = os.path.dirname(os.path.dirname(ICI))


class Discret(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def preparer(racine, travail):
    d = tempfile.mkdtemp(prefix="test-bibliotheque-", dir=travail)
    for nom in os.listdir(racine):
        if nom not in (".git", "donnees"):
            os.symlink(os.path.join(racine, nom), os.path.join(d, nom))
    construits = {"bibliotheque.json", "bibliotheque-complete.json", "bibliotheque-textes.json"}
    source = os.path.join(racine, "donnees")
    shutil.copytree(source, os.path.join(d, "donnees"),
                    ignore=lambda dossier, noms: [x for x in noms if dossier == source and x in construits])
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(racine, "scripts", "construire_bibliotheque.py"), "--racine", d],
                       capture_output=True, text=True, timeout=300)
    if r.returncode:
        sys.exit("construction impossible :\n" + r.stdout + r.stderr)
    return d


def mises_en_avant(racine):
    """MISES_EN_AVANT et BONUS d'assets/bibliotheque.js : ({niveau: [id]}, bonus)."""
    js = open(os.path.join(racine, "assets", "bibliotheque.js"), encoding="utf-8").read()
    bloc = re.search(r"var MISES_EN_AVANT = \{(.*?)\};", js, re.S).group(1)
    mises = {n: re.findall(r"'([^']+)'", ids) for n, ids in re.findall(r"(\w+): \[([^\]]*)\]", bloc)}
    return mises, float(re.search(r"var BONUS = ([\d.]+);", js).group(1))


def comparer_vitrine(racine, fiches):
    """Les exceptions par niveau de la bibliothèque comparées à la vitrine (.claude/consignes/site.md, règle 12) : rend la liste des écarts.
    Dans l'onglet d'un niveau, une ressource d'ailleurs est mise en avant quand elle est placée dans une section du
    programme (pas « Ailleurs sur le web », pas « Sites ressources » ni une autre section hors programme)."""
    mises, _ = mises_en_avant(racine)
    vitrine = json.load(open(os.path.join(racine, "donnees", "vitrine.json"), encoding="utf-8"))
    par_id = {f["id"]: f for f in fiches}
    niveau_de = {"snt": "seconde", "nsi-premiere": "premiere", "nsi-terminale": "terminale"}
    en_avant, places = {}, {}

    def parcourir(sections, niv):
        for s in sections:
            for r in s.get("ressources", []):
                places.setdefault((niv, r), True)
                if "programme" in s:
                    en_avant.setdefault(niv, set()).add(r)
            parcourir(s.get("sous_sections", []), niv)

    for rub in vitrine["rubriques"]:
        if rub["id"] in niveau_de:
            parcourir(rub["sections"], niveau_de[rub["id"]])
    ecarts = []
    for niv, ids in mises.items():
        for i in ids:
            f = par_id.get(i)
            if not f:
                ecarts.append(f"{i} : aucune fiche")
            elif f.get("origine") in ("ma-creation", "collegue"):
                ecarts.append(f"{i} : déjà une ressource de l'enseignant ou d'un collègue")
            elif niv not in (f.get("niveaux") or []):
                ecarts.append(f"{i} : sa fiche ne porte pas le niveau {niv}")
            elif (niv, i) in places and i not in en_avant.get(niv, set()):
                ecarts.append(f"{i} : au second plan dans l'onglet {niv} de la vitrine")
    for niv, ids in en_avant.items():
        for i in sorted(ids):
            f = par_id.get(i)
            if f and f.get("origine") not in ("ma-creation", "collegue") and i not in mises.get(niv, []):
                ecarts.append(f"{i} : mise en avant dans l'onglet {niv} de la vitrine, pas dans la bibliothèque")
    return ecarts


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--racine", default=RACINE_DEFAUT)
    p.add_argument("--travail", help="dossier des copies de travail (par défaut : le dossier temporaire du système)")
    p.add_argument("--captures", help="dossier où enregistrer des captures d'écran")
    args = p.parse_args()
    racine = os.path.abspath(args.racine)
    if args.travail:
        os.makedirs(args.travail, exist_ok=True)
    d = preparer(racine, args.travail)
    bib = json.load(open(os.path.join(d, "donnees", "bibliotheque.json"), encoding="utf-8"))
    fiches = bib["ressources"]
    serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Discret, directory=d))
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/bibliotheque/" % serveur.server_address[1]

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

    def compte(page):
        t = page.text_content(".compte") or ""
        m = re.match(r"(\d+)", t)
        return int(m.group(1)) if m else None

    def ouvrir(page, suite=""):
        page.goto(base + suite, wait_until="networkidle")
        page.wait_for_selector(".compte, .fiche-titre, .alerte, .retour", timeout=15000)

    print("Mise en avant (.claude/consignes/site.md, règle 12)")
    ecarts = comparer_vitrine(racine, fiches)
    cas("les exceptions par niveau de la bibliothèque (MISES_EN_AVANT) disent la même chose que la vitrine",
        not ecarts, "; ".join(ecarts))

    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        erreurs = []

        def nouvelle(largeur=1280, mode="light"):
            ctx = nav.new_context(viewport={"width": largeur, "height": 900}, color_scheme=mode)
            page = ctx.new_page()
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
            return ctx, page

        print("Affichage")
        for largeur in (320, 768, 1440):
            for mode in ("light", "dark"):
                ctx, page = nouvelle(largeur, mode)
                ouvrir(page)
                deb = page.evaluate("document.documentElement.scrollWidth - innerWidth")
                cas(f"{largeur} px, {'clair' if mode == 'light' else 'obscur'} : {len(fiches)} ressources, sans débordement",
                    compte(page) == len(fiches) and deb <= 0, f"compte {compte(page)}, débordement {deb} px")
                if args.captures:
                    os.makedirs(args.captures, exist_ok=True)
                    page.screenshot(path=os.path.join(args.captures, f"bibliotheque-{largeur}-{mode}.png"))
                ctx.close()

        ctx, page = nouvelle()
        ouvrir(page)
        cas("onglet « Bibliothèque » marqué comme page en cours",
            page.evaluate("[...document.querySelectorAll('.nav a[aria-current=page]')].map(a => a.textContent).join()") == "Bibliothèque")
        cas("lien « Code source sur GitHub » dans le pied", page.locator("footer.pied a", has_text="Code source sur GitHub").count() == 1)
        cas("aucun « Ajouter une ressource »", "Ajouter une ressource" not in page.inner_text("body"))
        cas("au plus 30 ressources affichées d'abord", page.locator(".res").count() == min(30, len(fiches)))

        print("Recherche")
        f0 = next(f for f in fiches if re.findall(r"[^\W\d_]{6,}", f["titre"]))
        mot = re.findall(r"[^\W\d_]{6,}", f0["titre"])[0]
        page.keyboard.press("/")
        cas("la touche « / » met le curseur dans la recherche", page.evaluate("document.activeElement.id") == "recherche")
        page.keyboard.type(mot)
        page.wait_for_timeout(500)
        cas(f"« {mot} » trouve « {f0['titre'][:50]} »", page.locator(f".lien-fiche[href*='r={f0['id']}']").count() >= 1)
        cas("les mots trouvés sont surlignés", page.locator(".res mark").count() >= 1)
        cas("l'adresse garde la recherche", "q=" in page.url, page.url)
        cas("le nombre de résultats est annoncé", "trouvée" in (page.text_content("#recherche-statut") or ""))
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        cas("Échap efface la recherche", compte(page) == len(fiches) and "q=" not in page.url)

        faute = mot[:2] + mot[3] + mot[2] + mot[4:] if len(mot) >= 6 else mot
        ouvrir(page, "?q=" + faute)
        cas(f"faute de frappe « {faute} » : la ressource est trouvée quand même",
            page.locator(f".lien-fiche[href*='r={f0['id']}']").count() >= 1)
        ouvrir(page, "?q=xqzwvk")
        cas("aucun résultat : un message, sans erreur", "Aucune ressource ne correspond" in page.inner_text("main"))

        # T390 : une valeur inconnue dans l'adresse (notion clé, notion du thésaurus) est dite, avec le lien vers tout
        for suite, quoi in (("?cle=terminale:zz-inconnue", "notion clé inconnue"), ("?notion=zz.inconnue", "notion inconnue")):
            ouvrir(page, suite)
            t = page.inner_text("main")
            cas(f"adresse {suite} : « {quoi} » dite, sans « Aucune ressource ne correspond »",
                quoi in t and "zz" in t and "Aucune ressource ne correspond" not in t, t[:300])
        # T466 : sans le lien, un échec compté (et non une exception qui arrête le test)
        lien = page.locator("main a", has_text="voir toute la bibliothèque")
        if lien.count():
            lien.first.click()
            page.wait_for_selector(".compte", timeout=15000)
        cas("le lien « voir toute la bibliothèque » rend toutes les ressources, sans filtre",
            lien.count() <= 1 and compte(page) == len(fiches) and "?" not in page.url, page.url)
        cle_connue = page.evaluate("(document.querySelector('.nc-rangee a[href*=\"cle=\"], a[href*=\"cle=\"]') || {}).href || ''")
        m = re.search(r"cle=([^&]+)", cle_connue)
        if m:
            ouvrir(page, "?cle=" + m.group(1) + ",terminale:zz-inconnue")
            cas("une notion clé connue et une inconnue : les résultats, et une note sur l'inconnue",
                (compte(page) or 0) >= 1 and page.locator(".note", has_text="notion clé inconnue").count() == 1)
        # T466 : de même pour les autres filtres de l'adresse (type, niveau, modalité, durée…), choisis ou exclus
        for suite, quoi in (("?type=zz-type", "un type inconnu"), ("?niv=zz-niveau", "un niveau inconnu"),
                            ("?usage=zz-modalite", "une modalité inconnue"), ("?sans-lang=zz-langage", "un langage inconnu"),
                            ("?duree=zz-duree", "une durée inconnue"), ("?type=zz1,zz2", "des types inconnus")):
            ouvrir(page, suite)
            t = page.inner_text("main")
            cas(f"adresse {suite} : « {quoi} » dite, avec le lien vers toute la bibliothèque",
                quoi in t and "zz" in t and page.locator("main a", has_text="voir toute la bibliothèque").count() == 1, t[:300])
        ouvrir(page, "?type=zz-type&niv=zz-niveau")
        t = page.inner_text("main")
        avis = [" ".join(l.split()) for l in t.splitlines() if "adresse que tu as suivie" in l]
        cas("deux filtres inconnus : les deux sont dits, dans l'ordre des filtres",
            len(avis) == 1 and "un niveau inconnu (« zz-niveau ») et un type inconnu (« zz-type ») : voir toute la bibliothèque." in avis[0], avis)
        # T473 : l'énumération « A », « A et B », « A, B et C », la phrase entière (espaces insécables ramenées à des espaces)
        debut, fin = "L'adresse que tu as suivie nomme ", " : voir toute la bibliothèque."
        for suite, quoi, liste in (
                ("?type=zz-type", "un seul filtre inconnu", "un type inconnu (« zz-type »)"),
                ("?type=zz1,zz2", "deux valeurs inconnues d'un même filtre", "des types inconnus (« zz1 », « zz2 »)"),
                ("?type=zz-type&niv=zz-niveau&duree=zz-duree", "trois filtres inconnus",
                 "un niveau inconnu (« zz-niveau »), un type inconnu (« zz-type ») et une durée inconnue (« zz-duree »)"),
                ("?type=zz-type&niv=zz-niveau&duree=zz-duree&lang=zz-lang", "quatre filtres inconnus",
                 "un niveau inconnu (« zz-niveau »), un type inconnu (« zz-type »), une durée inconnue (« zz-duree ») "
                 "et un langage inconnu (« zz-lang »)")):
            ouvrir(page, suite)
            avis = [" ".join(l.split()) for l in page.inner_text("main").splitlines() if "adresse que tu as suivie" in l]
            cas(f"{quoi} : l'énumération est « A », « A et B » ou « A, B et C »", avis == [debut + liste + fin], avis)
        # Aucune valeur connue d'un filtre n'est dite inconnue : chaque valeur des référentiels, passée dans l'adresse
        refs = json.load(open(os.path.join(racine, "donnees", "referentiels", "valeurs.json"), encoding="utf-8"))
        pix = json.load(open(os.path.join(racine, "donnees", "referentiels", "competences-pix.json"), encoding="utf-8"))
        ids = lambda liste, fam=None: [v["id"] for v in refs[liste] if fam is None or v.get("famille") == fam]
        connues = {"ens": ids("enseignements"), "niv": ids("niveaux"), "type": ids("types"), "usage": ids("usages", "modalite"),
                   "prerequis": ["aucun"] + ids("usages", "prerequis"), "doc": ids("roles"), "format": ids("formats"),
                   "lang": ids("langages"), "orig": ids("origines"), "statut": ids("statuts"),
                   "duree": ["courte", "seance", "longue", "plusieurs", "inconnue"],
                   "donnees": ["aucune", "facultative", "collecte"], "pix": [c["id"] for c in pix.get("competences", [])]}
        dites = page.evaluate("""(connues) => {
            const dites = [];
            for (const [filtre, valeurs] of Object.entries(connues)) for (const v of valeurs) for (const pre of ['', 'sans-']) {
                history.pushState(null, '', '?' + pre + filtre + '=' + encodeURIComponent(v));
                window.dispatchEvent(new PopStateEvent('popstate'));
                if (/adresse que tu as suivie/.test(document.querySelector('main').textContent)) dites.push(pre + filtre + '=' + v);
            }
            return dites;
        }""", connues)
        nb_connues = sum(len(v) for v in connues.values())
        cas(f"aucune des {nb_connues} valeurs connues des filtres en liste n'est dite inconnue (choisie ou exclue)", not dites, dites[:10])
        ouvrir(page, "?cle=terminale:securisation")
        entete = page.inner_text("main")
        m1 = re.search(r"(\d+) ressources?, rangée(s?) par étape", entete)
        cas("page d'une notion clé : « rangée » s'accorde avec le nombre de ressources",
            not m1 or (m1.group(1) == "1") == (m1.group(2) == ""), m1.group(0) if m1 else "")

        print("Filtres")
        ouvrir(page)
        ens = {}
        for f in fiches:
            for e in f["enseignements"]:
                ens[e] = ens.get(e, 0) + 1
        e, ne = min(ens.items(), key=lambda x: x[1])
        page.locator(f"#f-ens-{e}").click()
        page.wait_for_timeout(300)
        cas(f"filtre « {e} » : {ne} ressources", compte(page) == ne, compte(page))
        cas("l'adresse garde le filtre", f"ens={e}" in page.url, page.url)
        cas("une puce permet de retirer le filtre", page.locator(".puces .puce").count() == 1)
        txt = page.text_content(f"#f-ens-{e} .nb")
        cas("le nombre de ressources est indiqué sur le filtre", txt == str(ne), txt)
        page.locator(".puces .puce").click()
        page.wait_for_timeout(300)
        cas("retirer la puce rend toutes les ressources", compte(page) == len(fiches))

        # T192 : exclure une valeur (« − »), seule ou avec un « + », et l'adresse qui garde les deux
        types = {}
        for f in fiches:
            for x in f.get("types") or []:
                types[x] = types.get(x, 0) + 1
        if len(types) >= 2:
            par_nombre = sorted(types.items(), key=lambda x: -x[1])
            tx, ntx = par_nombre[0]
            ty = par_nombre[1][0]
            sans_tx = sum(1 for f in fiches if tx not in (f.get("types") or []))
            cas("une légende explique les trois états", "un appui" in (page.text_content("#filtres-aide") or ""))
            bouton = page.locator(f"#f-type-{tx}")
            bouton.click()
            page.wait_for_timeout(300)
            cas(f"un appui inclut « {tx} » : {ntx} ressources, coche « " + chr(0x2713) + " »", compte(page) == ntx
                and page.text_content(f"#f-type-{tx} .marque") == chr(0x2713), compte(page))
            cas("la légende dit la coche", chr(0x2713) in (page.text_content("#filtres-aide") or ""))
            aide = page.text_content("#filtres-aide") or ""
            cas("la légende dit sa portée : les arbres gardent leurs cases", "Programme officiel" in aide and "Toutes les notions (thésaurus)" in aide, aide)
            rond = page.evaluate(f"getComputedStyle(document.querySelector('#f-type-{tx} .marque')).borderRadius")
            cas("la marque d'un bouton à trois états est ronde", rond.startswith("50%") or rond.endswith("px") and float(rond[:-2]) >= 8, rond)
            if page.locator(".deplier").count():
                txt = page.text_content(".deplier") or ""
                cas("un arbre se déplie par un chevron, pas par « + » ou « − »", txt in (chr(0x25B8), chr(0x25BE)), txt)
            page.locator(f"#f-type-{tx}").click()
            page.wait_for_timeout(300)
            cas(f"deux appuis excluent « {tx} » : {sans_tx} ressources", compte(page) == sans_tx, compte(page))
            cas("l'exclusion est dans l'adresse", f"sans-type={tx}" in page.url and not re.search(r"[?&]type=", page.url), page.url)
            lab = page.get_attribute(f"#f-type-{tx}", "aria-label") or ""
            cas("le lecteur d'écran entend l'état et la prochaine action", "exclu" in lab and "Appuyer pour ne plus filtrer" in lab, lab)
            cas("la valeur exclue est écrite « sans … », pas seulement en couleur",
                "sans" in (page.text_content(f"#f-type-{tx} .filtre-nom") or ""))
            cas("la puce dit « sans »", page.locator(".puces .puce-sans").count() == 1
                and "sans" in page.text_content(".puces .puce-sans"))
            cas("le focus reste sur la valeur", page.evaluate("document.activeElement.id") == f"f-type-{tx}")
            avec_ty = sum(1 for f in fiches if ty in (f.get("types") or []) and tx not in (f.get("types") or []))
            page.locator(f"#f-type-{ty}").click()
            page.wait_for_timeout(300)
            cas(f"« {ty} » sans « {tx} » : {avec_ty} ressources", compte(page) == avec_ty, compte(page))
            url = page.url
            ouvrir(page, url[url.index("?"):])
            cas("l'adresse relue redonne la même vue", compte(page) == avec_ty
                and "etat-avec" in page.get_attribute(f"#f-type-{ty}", "class")
                and "etat-sans" in page.get_attribute(f"#f-type-{tx}", "class"), page.url)
            page.locator(f"#f-type-{tx}").click()
            page.wait_for_timeout(300)
            cas("trois appuis remettent à rien (plus de « sans »)", "sans-type" not in page.url
                and "etat-rien" in page.get_attribute(f"#f-type-{tx}", "class"), page.url)
            if any(f.get("programme") for f in fiches):
                cas("les arbres gardent leurs cases", page.locator(".facette:has(summary:has-text('Programme officiel')) .filtre-case input").count()
                    or page.locator(".facette summary", has_text="Programme officiel").count() == 1)
            ouvrir(page, f"?type={ty}")
            cas("un ancien lien (sans « sans-… ») marche toujours",
                compte(page) == types[ty], compte(page))
            ouvrir(page, f"?sans-type={tx}&sans-orig=externe")
            attendu = sum(1 for f in fiches if tx not in (f.get("types") or []) and f.get("origine") != "externe")
            cas("deux exclusions dans deux filtres", compte(page) == attendu, compte(page))
            page.locator(".puces .lien-bouton", has_text="Retirer tous les filtres").click()
            page.wait_for_timeout(300)
            cas("« Retirer tous les filtres » retire aussi les « sans »", compte(page) == len(fiches) and "sans-" not in page.url, page.url)

        if any(f.get("programme") for f in fiches):
            page.locator(".facette summary", has_text="Programme officiel").click()
            premier = page.locator(".facette:has(summary:has-text('Programme officiel')) .filtre-case input").first
            premier.check()
            page.wait_for_timeout(300)
            cas("arbre du programme : un programme se coche", compte(page) and compte(page) <= len(fiches) and "prog=" in page.url)
            premier = page.locator(".facette:has(summary:has-text('Programme officiel')) .filtre-case input").first
            premier.click()
            page.wait_for_timeout(300)
            cas("arbre du programme : un second appui décoche (une case, pas trois états)", "prog=" not in page.url and compte(page) == len(fiches), page.url)
            page.locator(".facette:has(summary:has-text('Programme officiel')) .filtre-case input").first.check()
            page.wait_for_timeout(300)
            b = page.locator(".facette:has(summary:has-text('Programme officiel')) .deplier").first
            if b.count():
                b.click()
                page.wait_for_timeout(200)
                cas("arbre du programme : une branche se déplie",
                    page.locator(".facette:has(summary:has-text('Programme officiel')) .filtre-sous").count() >= 1)
            page.goto(base, wait_until="networkidle")

        # Notions (décision du 13/11/2026) : une seule liste des notions travaillées, plus les prérequises
        thes = {x["id"]: x for x in bib["referentiels"]["notions"]["notions"]}
        larges = {q for x in thes.values() for q in x.get("plus_larges", [])}
        classees = [f for f in fiches if (f.get("notions") or {}).get("travaillees")]
        feuilles = sorted({nid for f in classees for nid in f["notions"]["travaillees"] if nid not in larges})
        if feuilles:
            nid = feuilles[0]
            attendues = [f for f in fiches if nid in (f.get("notions") or {}).get("travaillees", [])]
            ouvrir(page, "?notion=" + nid)
            cas(f"filtre « Toutes les notions (thésaurus) » sur « {thes[nid]['libelle']} » : {len(attendues)} ressource(s)",
                compte(page) == len(attendues), compte(page))
            ouvrir(page, "?r=" + attendues[0]["id"])
            synthese = page.text_content(".synthese")  # le texte, pas la casse affichée (T126b)
            cas("la fiche montre ses « Notions travaillées », sans les anciens rôles",
                "Notions travaillées" in synthese and thes[nid]["libelle"] in synthese
                and "Notions enseignées" not in synthese and "Notions évaluées" not in synthese, synthese[:300])
        else:
            print("  sans objet : aucune fiche n'a encore de notions travaillées (fiches à convertir, T64)")

        # T384 : « Quizz avec deux z partout » (7/12) : les mots-clés « quiz » et « cours-quiz » ne sont pas affichés
        avec_quiz = [f for f in fiches if any(m.strip().lower() in ("quiz", "cours-quiz") for m in f.get("mots_cles") or [])]
        if avec_quiz:
            f = avec_quiz[0]
            ouvrir(page, "?r=" + f["id"])
            mots = page.evaluate("[...document.querySelectorAll('article .tags span')].map(s => s.textContent.trim())")
            gardes = [m for m in f["mots_cles"] if m.strip().lower() not in ("quiz", "cours-quiz")]
            cas(f"fiche « {f['id']} » : mots-clés affichés sans « quiz » ni « cours-quiz », les autres gardés",
                mots == gardes, mots)

        print("Tri, vues, fiche")
        ouvrir(page, "?tri=titre")
        titres = page.evaluate("[...document.querySelectorAll('.res .titre')].map(a => a.textContent)")
        norm = [t.lower() for t in titres]
        cas("tri par titre", len(titres) < 2 or norm[0] <= norm[-1], titres[:3])
        cas("sans recherche ni filtre, pas de choix « Pertinence »",
            page.locator("#tri option[value=pertinence]").count() == 0)

        print("Pertinence (T218)")

        def ids(p):
            return p.evaluate("""[...document.querySelectorAll('.res')].map(li => {
                const a = li.querySelector('.lien-fiche[href*="r="]');
                const m = a && /[?&]r=([^&#]+)/.exec(a.getAttribute('href'));
                return m ? decodeURIComponent(m[1]) : ''; })""")

        par_id = {f["id"]: f for f in fiches}
        types = {}
        for f in fiches:
            for t in f.get("types") or []:
                types[t] = types.get(t, 0) + 1
        tri_types = sorted(types, key=lambda t: -types[t])
        if len(tri_types) >= 2:
            commun_, rare = tri_types[0], tri_types[-1]
            ouvrir(page, f"?type={commun_},{rare}")
            cas("un filtre choisi : « Pertinence » par défaut, sans « tri= » dans l'adresse",
                page.input_value("#tri") == "pertinence" and "tri=" not in page.url, page.url)
            vus = ids(page)
            nb = [len({commun_, rare} & set(par_id[i].get("types") or [])) for i in vus]
            deux = sum(1 for f in fiches if {commun_, rare} <= set(f.get("types") or []))
            cas(f"plus de critères satisfaits ne fait jamais descendre (types « {commun_} » ou « {rare} »)",
                nb == sorted(nb, reverse=True) and all(x == 2 for x in nb[:min(deux, len(nb))]), nb[:12])
            ouvrir(page, f"?type={commun_},{rare}")
            cas("stable : la même adresse donne le même ordre", ids(page) == vus)
            ouvrir(page, f"?type={commun_}&tri=titre")
            titres = [par_id[i]["titre"] for i in ids(page)]
            cas("un ancien lien avec « tri=titre » garde le tri par titre",
                page.input_value("#tri") == "titre" and len(titres) >= 1, titres[:3])
            niv = next((n for f in fiches for n in f.get("niveaux") or []), None)
            if niv:
                ouvrir(page, f"?type={commun_}&sans-niv={niv}")
                fautifs = [i for i in ids(page) if niv in (par_id[i].get("niveaux") or [])]
                cas(f"un critère exclu (sans « {niv} ») exclut : aucune ressource de ce niveau", not fautifs, fautifs[:3])
                ouvrir(page, f"?sans-niv={niv}")
                cas("une valeur seulement exclue ne classe pas : tri par titre, sans « Pertinence »",
                    page.locator("#tri option[value=pertinence]").count() == 0 and page.input_value("#tri") == "titre")
        # L'ordre attendu sur les requêtes du pilote (scripts/pilote_pertinence.py), avec les fiches réelles
        ATTENDUS = [
            ("?niv=terminale&notion=donnees.arbre.abr", "controle-notions-arbres", "calendrier-des-vacances",
             "une fiche de 2 notions passe devant une fiche de toutes les notions"),
            ("?niv=terminale&notion=donnees.arbre.abr", "fiche-abr", "calendrier-des-vacances", "idem pour la fiche « ABR »"),
            ("?niv=seconde&type=exerciseur", "alien-python", "court-circuit", "une fiche de seconde seule passe devant une fiche de trois niveaux"),
            ("?q=sql%20bac", "td-bac-sql-1", "operation-ghost", "« bac » ne trouve plus « backup » : le TD SQL passe devant le TP Linux"),
            ("?usage=en-autonomie,debranche", "fiche-python-compute-it", "alien-python", "le critère rare (débranché) pèse plus que le répandu"),
            # Le bonus (décisions de l'enseignant du 1/12)
            ("?niv=seconde&type=exerciseur", "snt-python-conditionnelles", "defis-python-lycee-en-foret",
             "une ressource d'un collègue a le bonus, comme celles de l'enseignant"),
            ("?niv=seconde&type=exerciseur", "compute-it-python", "defis-python-lycee-en-foret",
             "Compute-it, exception en seconde, a le bonus en seconde"),
            ("?niv=terminale&notion=donnees.arbre.abr", "visualisation-abr-usfca", "controle-notions-arbres",
             "le bonus est léger : une ressource d'ailleurs très ciblée passe encore devant"),
            ("?q=arbres", "fiche-abr", "passe-ton-hack-d-abord", "à score de texte voisin, la fiche de l'enseignant passe devant"),
        ]
        for adresse, a, b, pourquoi in ATTENDUS:
            if a not in par_id or b not in par_id:
                print(f"  sans objet : {a} ou {b} absent de la bibliothèque")
                continue
            ouvrir(page, adresse)
            page.wait_for_timeout(400)
            v = ids(page)
            ok = a in v and (b not in v or v.index(a) < v.index(b))
            cas(f"{adresse} : {a} avant {b} ({pourquoi})", ok, v[:10])

        print("Bonus et départage de la pertinence (T218, décisions du 1/12)")
        mises, bonus = mises_en_avant(racine)
        # Les clés recalculées ici, sur les vraies fiches, pour les filtres Niveau et Type (valeurs = valeurs propres) :
        # nombre de critères satisfaits, puis idf × tf ramené entre 0 et 1, multiplié par le bonus
        champ = {"niv": "niveaux", "type": "types"}
        df = {k: {} for k in champ}
        for f in fiches:
            for k, c in champ.items():
                for v in set(f.get(c) or []):
                    df[k][v] = df[k].get(v, 0) + 1

        def cle(f, choisis, avec_bonus=True):
            nombre, poids, maxi = 0, 0.0, 0.0
            for k, vals in choisis.items():
                propres = f.get(champ[k]) or []
                tf = 1 / max(1, len(propres)) ** 0.5
                for v in vals:
                    idf = math.log(1 + len(fiches) / df[k][v]) if df[k].get(v) else 0
                    maxi += idf
                    if v in propres:
                        nombre += 1
                        poids += idf * tf
            valeur = poids / maxi if maxi else 0
            return nombre, valeur * (bonus if avec_bonus and notre(f, choisis) else 1)

        def notre(f, choisis):
            return f.get("origine") in ("ma-creation", "collegue") or any(
                f["id"] in mises.get(n, []) for n in choisis.get("niv", []))

        inversions = 0
        for requete in ({"niv": ["terminale"], "type": ["jeu"]}, {"niv": ["premiere"], "type": ["jeu"]},
                        {"niv": ["seconde"], "type": ["exerciseur"]}, {"niv": ["seconde"], "type": ["jeu"]}):
            adresse = "?" + "&".join(f"{k}={','.join(v)}" for k, v in requete.items())
            ouvrir(page, adresse)
            v = [i for i in ids(page) if i in par_id]
            fautes = []
            for x, y in zip(v, v[1:]):
                cx, cy = cle(par_id[x], requete), cle(par_id[y], requete)
                if cx[0] < cy[0] or (cx[0] == cy[0] and cx[1] < cy[1] - 1e-9):
                    fautes.append(f"{x} avant {y} : clés {cx} < {cy}")
                elif cx[0] == cy[0] and abs(cx[1] - cy[1]) <= 1e-9 and notre(par_id[y], requete) and not notre(par_id[x], requete):
                    fautes.append(f"à égalité, {y} (enseignant·e, collègue ou exception) après {x}")
            # Les paires que le bonus retourne : la preuve qu'il agit sur ces données
            for x in v:
                for y in v:
                    a, b = cle(par_id[x], requete, False), cle(par_id[y], requete, False)
                    if v.index(x) < v.index(y) and (a[0], a[1]) < (b[0], b[1] - 1e-9):
                        inversions += 1
            cas(f"{adresse} : l'ordre suit critères satisfaits, poids avec le bonus ×{bonus}, puis les nôtres d'abord",
                len(v) >= 2 and not fautes, fautes[:3] or v[:10])
        cas("sur ces requêtes, le bonus change réellement l'ordre (au moins une paire retournée)", inversions > 0, inversions)

        ouvrir(page, "?tri=titre")
        page.locator(".mode-btn", has_text="Cartes").click()
        page.wait_for_timeout(200)
        cas("vue en cartes, gardée dans l'adresse", page.locator(".carte").count() >= 1 and "vue=cartes" in page.url)
        page.locator(".lien-fiche").first.click()
        page.wait_for_selector(".fiche-titre")
        cas("la fiche complète s'ouvre à ?r=", "r=" in page.url and page.locator(".synthese").count() == 1)
        cas("la fiche montre ses documents", page.locator(".documents li").count() >= 1)
        page.go_back()
        page.wait_for_selector(".compte")
        cas("le bouton Retour du navigateur revient aux résultats, en cartes", page.locator(".carte").count() >= 1)
        ouvrir(page, "?r=nexiste-pas")
        cas("ressource inconnue : un message clair", "Ressource introuvable" in page.inner_text("main"))
        ouvrir(page, "?vue=cartes&ens=" + e + "&q=" + mot)
        cas("une adresse partagée rétablit recherche, filtre et vue",
            page.input_value("#recherche") == mot and "etat-avec" in page.get_attribute(f"#f-ens-{e}", "class") and page.locator(".carte").count() >= 0)

        print("Clavier")
        ouvrir(page)
        page.focus("#recherche")
        trouve = False
        for _ in range(40):
            page.keyboard.press("Tab")
            if page.evaluate("document.activeElement.classList.contains('filtre-cycle')"):
                trouve = True
                break
        cas("les filtres s'atteignent à la touche Tab", trouve)
        if trouve:
            avant = compte(page)
            page.keyboard.press("Space")
            page.wait_for_timeout(300)
            cas("la barre d'espace inclut une valeur, et le focus reste sur elle",
                "etat-avec" in page.evaluate("document.activeElement.className") and "inclus" in page.evaluate("document.activeElement.getAttribute('aria-label')"))
            page.keyboard.press("Enter")
            page.wait_for_timeout(300)
            cas("Entrée la fait passer à « exclu »", "etat-sans" in page.evaluate("document.activeElement.className"))
            page.keyboard.press("Delete")
            page.wait_for_timeout(300)
            cas("Suppr la remet à rien, sans quitter le bouton", "etat-rien" in page.evaluate("document.activeElement.className")
                and compte(page) == avant)

        print("Visibilité (cahier des charges, § 3.2)")
        cachees = []
        for chemin in sorted(os.listdir(os.path.join(d, "donnees", "ressources"))):
            x = json.load(open(os.path.join(d, "donnees", "ressources", chemin), encoding="utf-8"))
            cachees += [(x["id"], doc.get("titre") or doc["role"]) for doc in x["documents"] if not doc["visible"]["exterieur"]]
        publics = {f["id"]: f for f in fiches}
        fuite = [c for c in cachees if c[0] in publics and any((doc.get("titre") or doc["role"]) == c[1] and
                                                              not doc.get("visible", {}).get("exterieur", True) for doc in publics[c[0]]["documents"])]
        cas(f"aucun document caché à l'extérieur dans la vue publique ({len(cachees)} caché(s) dans les fiches)", not fuite, fuite)
        cas("aucune note de l'enseignant dans la vue publique", not any("notes" in f for f in fiches))

        cas("aucune erreur JavaScript", not erreurs, erreurs[:3])
        ctx.close()
        nav.close()
    serveur.shutdown()
    print(f"\n{n} cas, {echecs} échec(s)")
    if not echecs:
        shutil.rmtree(d, ignore_errors=True)
    else:
        print("Copie gardée pour l'examen : " + d)
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
