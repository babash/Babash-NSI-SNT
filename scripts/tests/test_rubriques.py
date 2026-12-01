#!/usr/bin/env python3
"""Tests des rubriques et de l'accueil, qui lisent la vitrine et les fiches (T51b), dans Chromium.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_rubriques.py [--racine DOSSIER_DU_DEPOT] [--travail DOSSIER]

Chaque cas prépare une copie de travail (donnees/ copié, le reste relié par des liens symboliques), la modifie,
y construit la bibliothèque (scripts/construire_bibliotheque.py) et la sert en local :
  - telle quelle : chaque rubrique montre les ressources de la vitrine visibles de l'extérieur, dans l'ordre,
    avec les ancres des sections ; l'accueil a une carte par rubrique ; aucune erreur JavaScript ;
  - la vitrine modifiée (deux ressources inversées, une section libre renommée, une section déplacée) : la page suit ;
  - une ressource placée dont tous les documents sont cachés de l'extérieur : elle n'apparaît pas ;
  - donnees/bibliotheque.json absent : un message clair, le pied de page et ses mentions restent ;
  - sans JavaScript : le message de chaque page et ses mentions (licences, « Code source sur GitHub »).
Il faut Playwright et Chromium. Code de retour : 0 si tous les cas passent, 1 sinon.
"""
import argparse
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE_DEFAUT = os.path.dirname(os.path.dirname(ICI))
CONSTRUITS = {"bibliotheque.json", "bibliotheque-complete.json", "bibliotheque-textes.json"}
echecs = []
cas = [0]


def verifier(titre, ok, detail=""):
    cas[0] += 1
    print(("  ok     " if ok else "  ÉCHEC  ") + titre)
    if not ok:
        echecs.append(titre)
        if detail:
            print("         " + str(detail)[:1200])


class Discret(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def copie(racine, travail, modifier=None, construire=True):
    d = tempfile.mkdtemp(prefix="test-rubriques-", dir=travail)
    for nom in os.listdir(racine):
        if nom not in (".git", "donnees"):
            os.symlink(os.path.join(racine, nom), os.path.join(d, nom))
    source = os.path.join(racine, "donnees")
    shutil.copytree(source, os.path.join(d, "donnees"), ignore=lambda dos, noms: [x for x in noms if dos == source and x in CONSTRUITS])
    if modifier:
        modifier(d)
    if construire:
        r = subprocess.run([sys.executable, "-B", os.path.join(racine, "scripts", "construire_bibliotheque.py"), "--racine", d, "--sans-textes"],
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit("construction impossible :\n" + r.stdout + r.stderr)
    return d


class Serveur:
    def __init__(self, dossier):
        self.s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Discret, directory=dossier))
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.s.server_address[1]}"

    def fermer(self):
        self.s.shutdown()


def lire(d, *p):
    with open(os.path.join(d, *p), encoding="utf-8") as f:
        return json.load(f)


def ecrire(d, obj, *p):
    with open(os.path.join(d, *p), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def attendu(d, rub):
    """Les titres attendus d'une rubrique, dans l'ordre : ressources de la vitrine visibles de l'extérieur."""
    out = []
    for s in rub["sections"]:
        for rid in s["ressources"] + [x for ss in s.get("sous_sections", []) for x in ss["ressources"]]:
            f = lire(d, "donnees", "ressources", rid + ".json")
            if any(doc.get("visible", {}).get("exterieur") for doc in f["documents"]):
                out.append(f["titre"])
    return out


def ids_distincts(d, rub, section=None):
    """Les identifiants distincts des ressources visibles d'une rubrique (ou d'une de ses sections) : ce que comptent
    les nombres affichés (T211 : une ressource citée deux fois ne compte qu'une fois)."""
    out = []
    for s in ([section] if section else rub["sections"]):
        for rid in s["ressources"] + [x for ss in s.get("sous_sections", []) for x in ss["ressources"]]:
            f = lire(d, "donnees", "ressources", rid + ".json")
            if any(doc.get("visible", {}).get("exterieur") for doc in f["documents"]) and rid not in out:
                out.append(rid)
    return out


def nombres_affiches(nav, base, d, v, verifier_, quoi):
    """T211 : chaque nombre de ressources affiché (accueil, en-tête de rubrique, sommaire des thèmes) égale le nombre
    d'identifiants distincts."""
    ctx, page, _ = ouvrir(nav, f"{base}/")
    cartes = page.evaluate("[...document.querySelectorAll('.noeuds .noeud')].map(c => [c.querySelector('.noeud-nom').getAttribute('href'), c.querySelector('.noeud-meta').innerText])")
    ctx.close()
    for rub in v["rubriques"]:
        n = len(ids_distincts(d, rub))
        carte = [m for h, m in cartes if re.sub(r"/(index\.html)?$", "", h).endswith("/" + rub["id"])]
        txt = carte[0] if carte else ""
        m = re.search(r"(\d+) ressources?", txt, re.I)
        verifier_(f"{quoi} accueil, {rub['id']} : {n} ressources distinctes", (int(m.group(1)) if m else 0) == n, txt)
        ctx, page, _ = ouvrir(nav, f"{base}/{rub['id']}/")
        tete = page.inner_text(".bandeau")
        m = re.search(r"(\d+) ressources?", tete, re.I)
        verifier_(f"{quoi} en-tête de {rub['id']} : {n} ressources distinctes", (int(m.group(1)) if m else 0) == n, tete)
        som = page.evaluate("Object.fromEntries([...document.querySelectorAll('.sommaire a[data-theme-id]')].map(a => [a.dataset.themeId, +a.querySelector('.nb').textContent]))")
        ids_sec = page.evaluate("[...document.querySelectorAll('section.theme')].map(s => s.id)")
        ecarts = []
        for s, sid in zip(rub["sections"], ids_sec):
            if sid in som and som[sid] != len(ids_distincts(d, rub, s)):
                ecarts.append((sid, som[sid], len(ids_distincts(d, rub, s))))
        verifier_(f"{quoi} sommaire de {rub['id']} : chaque thème compte ses ressources distinctes", not ecarts, ecarts)
        ctx.close()


# Les étiquettes des onglets, comme ETIQUETTES dans assets/site.js (T51b, T85)
ETIQUETTES = [("usages", "en-ligne", "En ligne"), ("usages", "a-imprimer", "À imprimer"), ("usages", "debranche", "Débranché"),
              ("usages", "compte-ent", "Connexion ENT"), ("types", "cours", "Cours"), ("types", "jeu", "Jeu"),
              ("langages", "python", "Python"), ("langages", "sql", "SQL"), ("formats", "notebook", "Notebook"),
              ("usages", "sans-installation", "Rien à installer"),
              ("usages", "pour-aller-plus-loin", "Pour aller plus loin"), ("usages", "a-adapter", "À adapter")]


def etiquettes_attendues(f):
    """Les étiquettes d'une fiche vue de l'extérieur (bibliotheque.json, formats des documents déduits)."""
    out = []
    for champ, valeur, nom in ETIQUETTES:
        vals = [doc.get("format") for doc in f.get("documents", [])] if champ == "formats" else f.get(champ, [])
        if valeur in vals:
            out.append(nom)
    return out


def ouvrir(nav, url, js=True):
    ctx = nav.new_context(java_script_enabled=js)
    ctx.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/.*"), lambda r: r.fulfill(status=200, body=""))
    page = ctx.new_page()
    erreurs = []
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.goto(url, wait_until="networkidle")
    page.wait_for_timeout(200)
    return ctx, page, erreurs


def titres(page):
    return [t.strip() for t in page.locator("li.res .titre").all_inner_texts()]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--racine", default=RACINE_DEFAUT)
    p.add_argument("--travail")
    a = p.parse_args()
    racine = os.path.abspath(a.racine)
    travail = a.travail or tempfile.mkdtemp(prefix="test-rubriques-")
    os.makedirs(travail, exist_ok=True)

    with sync_playwright() as pw:
        nav = pw.chromium.launch()

        print("Telle quelle")
        d = copie(racine, travail)
        srv = Serveur(d)
        v = lire(d, "donnees", "vitrine.json")
        for rub in v["rubriques"]:
            ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{rub['id']}/")
            vus, voulus = titres(page), attendu(d, rub)
            verifier(f"{rub['id']} : {len(vus)} ressources, celles de la vitrine dans l'ordre", vus == voulus, (vus, voulus))
            ancres = [s.get("id") for s in rub["sections"] if s.get("id")]
            ids = page.evaluate("[...document.querySelectorAll('section.theme')].map(s => s.id)")
            verifier(f"{rub['id']} : une section par section de la vitrine, ancres des sections libres gardées",
                     len(ids) == len(rub["sections"]) and all(x in ids for x in ancres), ids)
            verifier(f"{rub['id']} : ni erreur affichée ni erreur JavaScript", page.locator(".alerte").count() == 0 and not erreurs, erreurs)
            ctx.close()
        print("Nombres affichés (T211)")
        nombres_affiches(nav, srv.base, d, v, verifier, "")
        print("Vue « Par séquence » : les nombres comptent les ressources distinctes (T224)")
        seqs = [lire(d, "donnees", "sequences", n) for n in sorted(os.listdir(os.path.join(d, "donnees", "sequences")))
                if n.endswith(".json")] if os.path.isdir(os.path.join(d, "donnees", "sequences")) else []
        par_niveau = {"seconde": "snt", "premiere": "nsi-premiere", "terminale": "nsi-terminale"}
        doublons_vus = 0
        for rid in sorted({par_niveau.get(q.get("niveau")) for q in seqs} - {None}):
            ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{rid}/?brouillons&vue=sequences")
            # le sommaire : chaque séquence compte les identifiants distincts de ses étapes (ressources et compléments)
            som = page.evaluate("Object.fromEntries([...document.querySelectorAll('.sommaire a[data-theme-id]')].map(a => [a.dataset.themeId, +a.querySelector('.nb').textContent]))")
            ecarts = []
            for q in seqs:
                if par_niveau.get(q.get("niveau")) != rid or "seq-" + q["id"] not in som:
                    continue
                ids = {(x if isinstance(x, str) else x["ressource"]) for e in q["etapes"]
                       for x in e.get("ressources", []) + e.get("complements", [])}
                if som["seq-" + q["id"]] != len(ids):
                    ecarts.append((q["id"], som["seq-" + q["id"]], len(ids)))
            verifier(f"{rid}, par séquence : le sommaire compte les ressources distinctes de chaque séquence", not ecarts, ecarts)
            # la recherche : le nombre annoncé égale les identifiants distincts montrés (une ressource à deux étapes : une fois)
            ids_montres = """[...document.querySelectorAll('.zone .etape-res a.en-savoir-plus')].map(a => /[?&]r=([^&#]+)/.exec(a.getAttribute('href'))[1])"""
            for mot in ("objet", "pile", "glouton"):
                page.fill("#recherche", mot)
                page.wait_for_timeout(400)
                montres = page.evaluate(ids_montres)
                st = page.text_content(".cote .statut") or ""
                m = re.search(r"(\d+)", st)
                if not montres:
                    continue
                verifier(f"{rid}, par séquence, « {mot} » : {len(set(montres))} ressources distinctes annoncées "
                         f"({len(montres)} places)", m and int(m.group(1)) == len(set(montres)), (st, len(montres)))
                doublons_vus += len(montres) > len(set(montres))
            verifier(f"{rid}, par séquence : aucune erreur JavaScript", not erreurs, erreurs)
            ctx.close()
        if seqs:
            verifier("par séquence : au moins une recherche montre une ressource à deux étapes (le cas compté une fois)", doublons_vus > 0, doublons_vus)
        print("« En savoir plus »")
        CONTRASTE = r"""(a) => {
          const rgb = c => (c.match(/[\d.]+/g) || []).slice(0, 3).map(Number);
          const lum = c => { const v = rgb(c).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); });
                             return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
          let n = a, fond = 'rgba(0, 0, 0, 0)';
          while (n && /rgba\(0, 0, 0, 0\)|transparent/.test(fond)) { fond = getComputedStyle(n).backgroundColor; n = n.parentElement; }
          const l1 = lum(getComputedStyle(a).color), l2 = lum(fond);
          return (Math.max(l1, l2) + .05) / (Math.min(l1, l2) + .05);
        }"""
        rub = v["rubriques"][0]
        for schema in ("light", "dark"):
            ctx = nav.new_context(color_scheme=schema)
            ctx.route(re.compile(r"^https://fonts\.(googleapis|gstatic)\.com/.*"), lambda r: r.fulfill(status=200, body=""))
            page = ctx.new_page()
            page.goto(f"{srv.base}/{rub['id']}/", wait_until="networkidle")
            liens = page.locator("li.res a.en-savoir-plus")
            verifier(f"{schema} : un lien « En savoir plus » par ressource", liens.count() == page.locator("li.res").count() > 0)
            mini = min(liens.nth(i).evaluate(CONTRASTE) for i in range(liens.count()))
            verifier(f"{schema} : contraste du lien au moins 4,5:1 ({mini:.2f}:1)", mini >= 4.5)
            if schema == "light":
                premier = page.locator("li.res").first
                titre = premier.locator(".titre").inner_text().strip()
                nom = page.get_by_role("link", name=f"En savoir plus sur « {titre} »")
                verifier("nom accessible : « En savoir plus sur « titre » »", nom.count() >= 1)
                lien = premier.locator("a.en-savoir-plus")
                lien.focus()
                verifier("atteint au clavier, avec un indicateur de focus",
                         page.evaluate("document.activeElement.classList.contains('en-savoir-plus')")
                         and lien.evaluate("a => getComputedStyle(a).outlineStyle") != "none")
                page.keyboard.press("Enter")
                page.wait_for_selector(".fiche-titre", timeout=10000)
                verifier("Entrée ouvre la fiche complète de la bibliothèque (?r=…)",
                         "/bibliotheque/?r=" in page.url and titre in page.locator(".fiche-titre").text_content())
            ctx.close()

        print("Étiquettes (T85 : Cours, Notebook, Rien à installer)")
        biblio = lire(d, "donnees", "bibliotheque.json")
        publiques = {f["id"]: f for f in biblio["ressources"]}
        une = {}   # « À la une » et son étiquette sont retirées (25/11) : aucune étiquette de plus
        for rub in v["rubriques"]:
            ids = [x for s_ in rub["sections"] for x in s_["ressources"] + [y for ss in s_.get("sous_sections", []) for y in ss["ressources"]]]
            ids = [x for x in ids if x in publiques]
            attendues = [([une[x]] if x in une else []) + etiquettes_attendues(publiques[x]) for x in ids]
            ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{rub['id']}/")
            vues = [[t.strip() for t in li.locator(".tags span:not(.site)").all_inner_texts()] for li in page.locator("li.res").all()]
            ecarts = [(ids[k], vues[k], attendues[k]) for k in range(min(len(ids), len(vues))) if vues[k] != attendues[k]]
            verifier(f"{rub['id']} : les étiquettes de chaque ressource suivent sa fiche", not ecarts and len(vues) == len(ids), ecarts[:3])
            ctx.close()

        print("Sections libres ; « À la une » retirée")
        for rub in v["rubriques"]:
            ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{rub['id']}/")
            for s in rub["sections"]:
                if s.get("programme"):
                    continue
                sec = page.locator(f"section.theme#{s['id']}")
                vides = [ss["titre"] for ss in s.get("sous_sections", []) if not ss.get("programme") and not ss["ressources"]]
                ligne = [x.strip() for x in sec.locator(".programme li").all_inner_texts()]
                verifier(f"{rub['id']} #{s['id']} : « Au programme » = les sous-sections sans ressource", ligne == vides, (ligne, vides))
                nb = len(s["ressources"]) + sum(len(ss["ressources"]) for ss in s.get("sous_sections", []))
                if nb:
                    verifier(f"{rub['id']} #{s['id']} : des ressources, jamais « Rien ici »", sec.locator("p.vide").count() == 0)
            ctx.close()
        # « À la une » est retirée (décision du 25/11) : même si la vitrine en garde une, aucune étiquette ne s'affiche
        for u in [u for u in v["a_la_une"] if u.get("etiquette")]:
            ctx, page, erreurs = ouvrir(nav, f"{srv.base}/")
            page.fill(".intro .recherche", u["ressource"].split("-")[0])
            page.wait_for_timeout(200)
            tags = [x.strip() for x in page.locator("li.res .tags span:not(.site)").all_inner_texts()]
            verifier(f"accueil : plus d'étiquette « {u['etiquette']} »", u["etiquette"] not in tags, tags[:5])
            ctx.close()

        ctx, page, erreurs = ouvrir(nav, f"{srv.base}/")
        cartes = [t.strip() for t in page.locator(".noeud-nom").all_text_contents()]  # le texte, pas la casse affichée (T126b)
        verifier("accueil : une carte par rubrique de la vitrine, dans l'ordre", cartes == [r["titre"] for r in v["rubriques"]], cartes)
        nav_ = [t.strip() for t in page.locator(".nav a").all_text_contents()]
        verifier("accueil : le menu suit la vitrine, puis Bibliothèque",
                 [x.strip() for x in nav_] == [r.get("court") or r["titre"] for r in v["rubriques"]] + ["Bibliothèque"], nav_)
        page.fill(".intro .recherche", "cybercase")
        page.wait_for_timeout(200)
        verifier("accueil : la recherche trouve dans les rubriques, avec « En savoir plus »",
                 page.locator("li.res").count() >= 1 and page.locator("li.res a.en-savoir-plus").count() == page.locator("li.res").count())
        verifier("accueil : aucune erreur JavaScript", not erreurs, erreurs)
        ctx.close()
        srv.fermer()

        print("Vitrine modifiée")
        def modifier(dd):
            vv = lire(dd, "donnees", "vitrine.json")
            r = vv["rubriques"][0]
            s = next(x for x in r["sections"] if len(x["ressources"]) >= 2)
            s["ressources"][0], s["ressources"][1] = s["ressources"][1], s["ressources"][0]
            libre = next(x for x in r["sections"] if x.get("titre"))
            libre["titre"] = "Section renommée dans l'admin"
            r["sections"].append(r["sections"].pop(0))
            ecrire(dd, vv, "donnees", "vitrine.json")
        d = copie(racine, travail, modifier)
        srv = Serveur(d)
        vv = lire(d, "donnees", "vitrine.json")
        r = vv["rubriques"][0]
        ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{r['id']}/")
        verifier("deux ressources inversées et une section déplacée : la page suit", titres(page) == attendu(d, r))
        h2 = [t.strip() for t in page.locator("section.theme h2").all_text_contents()]
        verifier("section libre renommée : nouveau titre", any("Section renommée dans l'admin" in x for x in h2), h2)
        ctx.close()
        srv.fermer()

        print("Une ressource citée deux fois (T211)")

        def doubler(dd):
            vv = lire(dd, "donnees", "vitrine.json")
            rub = next(r for r in vv["rubriques"] if len([s for s in r["sections"] if s["ressources"]]) >= 2)
            pleines = [s for s in rub["sections"] if s["ressources"]]
            pleines[1]["ressources"].append(pleines[0]["ressources"][0])
            ecrire(dd, vv, "donnees", "vitrine.json")
        d3 = copie(racine, travail, doubler)
        srv3 = Serveur(d3)
        v3 = lire(d3, "donnees", "vitrine.json")
        nombres_affiches(nav, srv3.base, d3, v3, verifier, "doublon :")
        rub3 = next(r for r in v3["rubriques"] if len([s for s in r["sections"] if s["ressources"]]) >= 2)
        ctx, page, _ = ouvrir(nav, f"{srv3.base}/{rub3['id']}/")
        vus = titres(page)
        verifier("doublon : la ressource reste affichée dans ses deux groupes", vus == attendu(d3, rub3), (len(vus), len(attendu(d3, rub3))))
        ctx.close()
        # La recherche de l'accueil liste chaque ressource une fois, autant de cartes que le nombre annoncé
        pleines = [s for s in rub3["sections"] if s["ressources"]]
        f_double = lire(d3, "donnees", "ressources", pleines[0]["ressources"][0] + ".json")
        mot = max(re.findall(r"[^\W\d_]{5,}", f_double["titre"]) or [f_double["titre"]], key=len)
        ctx, page, _ = ouvrir(nav, f"{srv3.base}/")
        page.fill("#recherche", mot)
        page.wait_for_timeout(500)
        cartes = page.locator(".resultats li.res").count()
        st = page.text_content(".cherche .statut") or ""
        m = re.search(r"(\d+)", st)
        annonce = int(m.group(1)) if m else 0
        meme = page.evaluate("t => [...document.querySelectorAll('.resultats li.res .titre')].filter(a => a.textContent.trim() === t).length", f_double["titre"])
        verifier(f"doublon : la recherche « {mot} » de l'accueil annonce autant que ses cartes ({annonce})", annonce == cartes and annonce > 0, (annonce, cartes, st))
        verifier("doublon : la ressource citée deux fois n'a qu'une carte dans la recherche de l'accueil", meme == 1, meme)
        ctx.close()
        srv3.fermer()

        print("Rien à installer")
        cible_rai = {}
        def rien_a_installer(dd):
            vv = lire(dd, "donnees", "vitrine.json")
            for s_ in vv["rubriques"][0]["sections"]:
                for rid in s_["ressources"]:
                    f = lire(dd, "donnees", "ressources", rid + ".json")
                    if "en-ligne" in f["usages"] and "installation" not in f["usages"]:
                        f["usages"].append("sans-installation")
                        ecrire(dd, f, "donnees", "ressources", rid + ".json")
                        cible_rai.update(titre=f["titre"], rubrique=vv["rubriques"][0]["id"])
                        return
        d = copie(racine, travail, rien_a_installer)
        srv = Serveur(d)
        ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{cible_rai['rubrique']}/")
        li = page.locator("li.res", has=page.locator(".titre", has_text=cible_rai["titre"])).first
        tags = [t.strip() for t in li.locator(".tags span:not(.site)").all_inner_texts()]
        verifier(f"usage sans-installation : « Rien à installer » sous « {cible_rai['titre']} »", "Rien à installer" in tags, tags)
        ctx.close()
        ctx, page, erreurs = ouvrir(nav, f"{srv.base}/bibliotheque/?q=" + "rien à installer")
        verifier("bibliothèque : la recherche « rien à installer » trouve la ressource",
                 page.locator(".fiche-titre, .resultat, li", has_text=cible_rai["titre"]).count() >= 1)
        ctx.close()
        srv.fermer()

        print("Ressource cachée de l'extérieur")
        cible = {}
        def cacher(dd):
            vv = lire(dd, "donnees", "vitrine.json")
            rid = next(x for x in vv["rubriques"][0]["sections"][0]["ressources"])
            f = lire(dd, "donnees", "ressources", rid + ".json")
            for doc in f["documents"]:
                doc["visible"]["exterieur"] = False
            ecrire(dd, f, "donnees", "ressources", rid + ".json")
            cible["titre"] = f["titre"]
        d = copie(racine, travail, cacher)
        srv = Serveur(d)
        r = lire(d, "donnees", "vitrine.json")["rubriques"][0]
        ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{r['id']}/")
        verifier("tous ses documents cachés de l'extérieur : la ressource n'apparaît pas",
                 cible["titre"] not in titres(page) and titres(page) == attendu(d, r))
        ctx.close()
        srv.fermer()

        print("Bibliothèque absente")
        d = copie(racine, travail, construire=False)
        srv = Serveur(d)
        for chemin in ("snt/", ""):
            ctx, page, erreurs = ouvrir(nav, f"{srv.base}/{chemin}")
            alerte = page.locator(".alerte").inner_text() if page.locator(".alerte").count() else ""
            verifier(f"{chemin or 'accueil'} : message clair (« Les ressources n'ont pas pu s'afficher »)",
                     "Les ressources n'ont pas pu s'afficher" in alerte and "donnees/bibliotheque.json" in alerte, alerte)
            verifier(f"{chemin or 'accueil'} : le pied de page et le lien « Code source sur GitHub » restent",
                     page.locator(".pied a", has_text="Code source sur GitHub").count() == 1 and not erreurs, erreurs)
            ctx.close()
        srv.fermer()

        print("Sans JavaScript")
        d = copie(racine, travail)
        srv = Serveur(d)
        for chemin in ("", "snt/", "nsi-premiere/", "nsi-terminale/", "pp/", "autres/"):
            ctx, page, _ = ouvrir(nav, f"{srv.base}/{chemin}", js=False)
            texte = page.locator("body").inner_text()
            verifier(f"{chemin or 'accueil'} sans JavaScript : le message, les licences et « Code source sur GitHub »",
                     "JavaScript" in texte and "CC BY-SA 4.0" in texte and page.locator("a", has_text="Code source sur GitHub").count() >= 1, texte[:300])
            ctx.close()
        srv.fermer()
        nav.close()

    if not a.travail:
        shutil.rmtree(travail, ignore_errors=True)
    print(f"\n{cas[0]} cas, {len(echecs)} échec(s)")
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
