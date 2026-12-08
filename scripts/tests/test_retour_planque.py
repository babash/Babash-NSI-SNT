#!/usr/bin/env python3
"""Essais du retour vers une application depuis « Ma planque » (T281), en démonstration (aucune base).

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_retour_planque.py [--avant DOSSIER_DU_DEPOT_AVANT] [--captures DOSSIER]

Le test sert le dépôt en local, avec reglages.js servi en démonstration (COMPTE_COMMUN_EN_LIGNE: false) ;
tout appel à Supabase est coupé, et les pages de QuizzNSI (https://babash.github.io/quizz-nsi/…) sont imitées
par une page vide, pour voir où mène le bouton. Il joue :
1. la vérification de l'adresse (CompteCommun.adresseDeRetour) : adresses permises, et valeurs hostiles
   (javascript:, autre site, autre dépôt, http, port, identifiant, « .. », barre encodée, espace, code ou
   jeton dans l'adresse, adresse relative, trop longue…), toutes ignorées ; CompteCommun.lienPlanque ;
2. la planque arrivée avec une valeur hostile : pas de bandeau, aucune erreur, ?retour= retiré de l'adresse ;
3. la planque sans paramètre : aucun bandeau ; avec --avant, le texte de l'accueil est identique à celui
   de la version d'avant (un autre dossier du dépôt, servi de la même façon) ;
4. l'arrivée depuis une séance de QuizzNSI : le bandeau et « Revenir à la séance » ; la création du code
   (bandeau caché pendant que le code est montré, de retour ensuite) ; ?retour= gardé après « C'est noté »,
   après le lien de classe (?classe=TEST) et après un rechargement ; l'avatar changé puis porté (« Revenir à
   la séance » sous « C'est porté. ») ; l'avatar changé sans être porté (« Le porter et revenir »,
   « Revenir sans le porter ») ; le bouton mène à l'adresse de retour exacte ;
5. aucun code ni jeton dans une adresse, aucune requête vers un autre hôte, aucune erreur JavaScript ;
6. les rendus à 320, 768 et 1440 px, en clair et en obscur (avec --captures), sans débordement.
Il faut Playwright et Chromium. Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import asyncio
import functools
import http.server
import os
import sys
import threading
import urllib.parse

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE_DEFAUT = os.path.dirname(os.path.dirname(ICI))
ECHECS = []
Q = "https://babash.github.io/quizz-nsi/"
SEANCE = Q + "rejoindre.html?s=WXYZ"   # un code de séance inventé

PERMISES = [
    (Q, "Revenir à QuizzNSI", False),
    (Q + "rejoindre.html", "Revenir à la séance", True),
    (SEANCE, "Revenir à la séance", True),
    (Q + "revision.html?cours=piles-files", "Revenir à QuizzNSI", False),
    (Q + "rejoindre.html#lobby", "Revenir à la séance", True),
]
HOSTILES = [
    "", " ", "javascript:alert(1)", "JaVaScRiPt:alert(1)", "javascript://babash.github.io/quizz-nsi/%0aalert(1)",
    "data:text/html,<script>alert(1)</script>", "vbscript:msgbox(1)",
    "https://evil.example/quizz-nsi/", "https://babash.github.io.evil.example/quizz-nsi/",
    "https://babash.github.io@evil.example/quizz-nsi/", "https://eleve@babash.github.io/quizz-nsi/",
    "http://babash.github.io/quizz-nsi/", "https://babash.github.io:8443/quizz-nsi/",
    "https://babash.github.io/quizz-nsi/../Babash-NSI-SNT/admin/", "https://babash.github.io/quizz-nsi/%2e%2e/admin/",
    "https://babash.github.io/quizz-nsi/..%2fadmin", "https://babash.github.io/quizz-nsi/%2fevil.example",
    "https://babash.github.io/quizz-nsi//evil.example/", "https://babash.github.io/quizz-nsi/\\evil.example",
    "https://babash.github.io/quizz-nsi", "https://babash.github.io/quizz-nsi-faux/", "https://babash.github.io/QUIZZ-NSI/",
    "https://BABASH.github.io/quizz-nsi/", "https://babash.github.io/Babash-NSI-SNT/eleve/", "https://babash.github.io/gombessa/",
    "https://babash.github.io/", "//evil.example/", "//babash.github.io/quizz-nsi/", "/quizz-nsi/", "quizz-nsi/", "../admin/",
    Q + "rejoindre.html?code=MOT-MOT-123", Q + "rejoindre.html?s=WXYZ&jeton=abc", Q + "#jeton=abc", Q + "?token=abc",
    Q + "?pseudo=Ixo", Q + "?retour=https://evil.example/", Q + " ", Q + "\n", Q + "\t", " " + Q,
    Q + "<script>", Q + "\"onmouseover=\"alert(1)", Q + "a" * 400,
]


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


class Discret(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def servir(dossier):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Discret, directory=dossier))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


async def nouvelle_page(nav, dossier, base, largeur=390, theme="light"):
    pg = await nav.new_page(viewport={"width": largeur, "height": 900}, color_scheme=theme)
    with open(os.path.join(dossier, "reglages.js"), encoding="utf-8") as f:
        demo = f.read().replace("COMPTE_COMMUN_EN_LIGNE: true", "COMPTE_COMMUN_EN_LIGNE: false")
    await pg.route("**/reglages.js", lambda r: r.fulfill(status=200, body=demo, headers={"Content-Type": "application/javascript"}))
    await pg.route("https://*.supabase.co/**", lambda r: r.abort())
    await pg.route("https://babash.github.io/**", lambda r: r.fulfill(
        status=200, body="<!doctype html><title>QuizzNSI (imitation)</title><p id=imitation>QuizzNSI</p>",
        headers={"Content-Type": "text/html"}))
    pg.erreurs, pg.adresses, pg.hotes = [], [], set()
    pg.on("pageerror", lambda e: pg.erreurs.append(str(e)))
    pg.on("framenavigated", lambda fr: pg.adresses.append(fr.url) if fr == pg.main_frame else None)
    pg.on("request", lambda r: pg.hotes.add(urllib.parse.urlsplit(r.url).netloc))
    return pg


def planque(base, retour=None, classe=None):
    q = []
    if classe:
        q.append("classe=" + classe)
    if retour is not None:
        q.append("retour=" + urllib.parse.quote(retour, safe=""))
    return base + "/eleve/" + ("?" + "&".join(q) if q else "")


async def pret(pg):
    await pg.wait_for_selector("#titre-creer, .cc-salut", timeout=15000)


async def creer_code(pg, pseudo):
    await pg.fill("#titre-creer ~ form input[type=text], section[aria-labelledby=titre-creer] input.cc-saisie", pseudo)
    await pg.click("text=Créer mon code")
    await pg.wait_for_selector(".cc-code-grand")
    code = (await pg.inner_text(".cc-code-grand")).strip()
    return code


async def deborde(pg):
    return await pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")


async def principal(dossier, avant, captures):
    from playwright.async_api import async_playwright
    srv, base = servir(dossier)
    srv_avant, base_avant = servir(avant) if avant else (None, None)
    async with async_playwright() as p:
        nav = await p.chromium.launch()

        # ── 1. La vérification de l'adresse ──
        pg = await nouvelle_page(nav, dossier, base)
        await pg.goto(base + "/eleve/")
        await pret(pg)
        for adr, libelle, seance in PERMISES:
            r = await pg.evaluate("a => CompteCommun.adresseDeRetour(a)", adr)
            verifier(bool(r) and r["adresse"] == adr and r["libelle"] == libelle and r["seance"] == seance and r["application"] == "quizz_nsi",
                     f"permise : {adr!r} → {r and r['libelle']!r}")
        for adr in HOSTILES:
            r = await pg.evaluate("a => CompteCommun.adresseDeRetour(a)", adr)
            verifier(r is None, f"ignorée : {adr[:70]!r}")
        for v in (None, 42, {"toString": 1}, ["https://babash.github.io/quizz-nsi/"]):
            r = await pg.evaluate("a => CompteCommun.adresseDeRetour(a)", v)
            verifier(r is None, f"ignorée (pas un texte) : {v!r}")
        lien = await pg.evaluate("a => CompteCommun.lienPlanque(a)", SEANCE)
        verifier(lien == base + "/eleve/?retour=" + urllib.parse.quote(SEANCE, safe=""), f"lienPlanque(séance) : {lien}")
        lien = await pg.evaluate("a => CompteCommun.lienPlanque(a)", "https://evil.example/")
        verifier(lien == base + "/eleve/", f"lienPlanque(autre site) : sans retour ({lien})")
        verifier(not pg.erreurs, f"aucune erreur JavaScript ({pg.erreurs})")
        await pg.close()

        # ── 2. Les valeurs hostiles dans l'adresse de la planque ──
        pg = await nouvelle_page(nav, dossier, base)
        for adr in HOSTILES:
            await pg.goto(planque(base, adr))
            await pret(pg)
            n = await pg.locator(".cc-retour").count()
            reste = "retour=" in pg.url
            verifier(n == 0 and not reste, f"planque ?retour={adr[:50]!r} : pas de bandeau, paramètre retiré")
        # un lien de classe gardé quand ?retour= est retiré
        await pg.goto(planque(base, "javascript:alert(1)", classe="TEST"))
        await pret(pg)
        verifier("classe=TEST" in pg.url and "retour=" not in pg.url, f"?classe= gardé, ?retour= hostile retiré ({pg.url})")
        verifier(not pg.erreurs, f"valeurs hostiles : aucune erreur JavaScript ({pg.erreurs})")
        verifier(all(u.startswith(base) for u in pg.adresses), "valeurs hostiles : jamais quitté la planque")
        await pg.close()

        # ── 3. Sans paramètre : comme avant ──
        pg = await nouvelle_page(nav, dossier, base)
        await pg.goto(base + "/eleve/")
        await pret(pg)
        verifier(await pg.locator(".cc-retour, .cc-retour-lien").count() == 0, "sans paramètre : aucun bandeau ni bouton de retour")
        texte = await pg.inner_text(".cc-page")
        if avant:
            pa = await nouvelle_page(nav, avant, base_avant)
            await pa.goto(base_avant + "/eleve/")
            await pret(pa)
            texte_avant = await pa.inner_text(".cc-page")
            verifier(texte == texte_avant, "sans paramètre : l'accueil est identique à la version d'avant")
            if texte != texte_avant:
                import difflib
                print("\n".join(difflib.unified_diff(texte_avant.splitlines(), texte.splitlines(), lineterm="")))
            await pa.close()
        await pg.close()

        # ── 4. Depuis une séance de QuizzNSI ──
        pg = await nouvelle_page(nav, dossier, base)
        await pg.goto(planque(base, SEANCE))
        await pret(pg)
        b = pg.locator(".cc-retour")
        verifier(await b.is_visible(), "séance : le bandeau est là dès l'arrivée")
        t = await b.inner_text()
        verifier("Tu viens d'une séance de QuizzNSI." in t and "QuizzNSI te reconnaîtra" in t, f"séance : le texte du bandeau ({t!r})")
        a = b.locator("a.cc-retour-lien")
        verifier((await a.inner_text()).strip().endswith("Revenir à la séance") and await a.get_attribute("href") == SEANCE,
                 "séance : « Revenir à la séance » vers l'adresse exacte")
        verifier("cc-discret" in (await a.get_attribute("class")), "accueil : le bouton reste discret (créer son code d'abord)")
        code = await creer_code(pg, "Ixo")
        verifier(not await b.is_visible(), "code montré : le bandeau est caché, le temps de noter le code")
        await pg.fill(".cc-chiffres", code[-3:])
        await pg.click("text=C'est noté")
        await pg.wait_for_selector(".cc-salut")
        verifier(await b.is_visible() and "Ton compte est ouvert sur cet appareil" in await b.inner_text(), "après « C'est noté » : le bandeau revient")
        verifier("cc-principal" in (await b.locator("a.cc-retour-lien").get_attribute("class")), "planque : le bouton de retour est principal")
        verifier(urllib.parse.parse_qs(urllib.parse.urlsplit(pg.url).query).get("retour") == [SEANCE], f"?retour= gardé ({pg.url})")
        # l'avatar changé puis porté
        await pg.click("#onglet-loge")
        sel = pg.locator(".cc-loge-choix select").nth(1)
        opts = await sel.locator("option").evaluate_all("os => os.map(o => o.value)")
        actuel = await sel.input_value()
        await sel.select_option([o for o in opts if o != actuel][0])
        await pg.click("text=Porter cet avatar")
        await pg.wait_for_selector(".cc-retour-loge a.cc-retour-lien")
        verifier("C'est porté." in await pg.inner_text(".cc-loge-apercu"), "loge : « C'est porté. » et « Revenir à la séance » dessous")
        # l'avatar changé sans être porté : la page le dit avant de partir
        actuel = await sel.input_value()
        await sel.select_option([o for o in opts if o != actuel][0])
        await b.locator("a.cc-retour-lien").click()
        await pg.wait_for_selector(".cc-retour .cc-retour-confirmer .cc-info")
        verifier("pas encore porté" in await pg.inner_text(".cc-retour .cc-retour-confirmer") and pg.url.startswith(base),
                 "avatar non porté : la page reste et propose « Le porter et revenir »")
        if captures:
            await pg.screenshot(path=os.path.join(captures, "retour-non-porte-390.png"), full_page=False)
        # un rechargement (en démonstration, rien n'est gardé : on revient à l'accueil, avec le bandeau)
        await pg.reload()
        await pret(pg)
        verifier(await pg.locator(".cc-retour a.cc-retour-lien").count() == 1, "rechargement : le bandeau et le bouton sont toujours là")
        # « Le porter et revenir » : de nouveau un compte, un avatar changé, puis le départ
        code = await creer_code(pg, "Nami")
        await pg.fill(".cc-chiffres", code[-3:])
        await pg.click("text=C'est noté")
        await pg.wait_for_selector(".cc-salut")
        await pg.click("#onglet-loge")
        sel = pg.locator(".cc-loge-choix select").nth(1)
        actuel = await sel.input_value()
        await sel.select_option([o for o in opts if o != actuel][0])
        await pg.locator(".cc-retour a.cc-retour-lien").click()
        await pg.click("text=Le porter et revenir")
        await pg.wait_for_selector("#imitation")
        verifier(pg.url == SEANCE, f"« Le porter et revenir » mène à l'adresse de retour ({pg.url})")
        verifier(not pg.erreurs, f"séance : aucune erreur JavaScript ({pg.erreurs})")
        verifier(not any(k in u for u in pg.adresses for k in ("code=", "jeton=", "token=", "pseudo=")),
                 "aucun code, jeton ni pseudo dans une adresse")
        verifier(pg.hotes <= {urllib.parse.urlsplit(base).netloc, "babash.github.io"}, f"aucune requête vers un autre hôte ({pg.hotes})")
        await pg.close()

        # lien de classe et retour ensemble, puis le bouton simple de la planque
        pg = await nouvelle_page(nav, dossier, base)
        await pg.goto(planque(base, Q, classe="TEST"))
        await pret(pg)
        a = pg.locator(".cc-retour a.cc-retour-lien")
        verifier((await a.inner_text()).strip().endswith("Revenir à QuizzNSI"), "depuis l'accueil de QuizzNSI : « Revenir à QuizzNSI »")
        code = await creer_code(pg, "Ixo")
        await pg.fill(".cc-chiffres", code[-3:])
        await pg.click("text=C'est noté")
        await pg.wait_for_selector(".cc-salut")
        await pg.wait_for_timeout(300)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(pg.url).query)
        verifier(q.get("retour") == [Q] and "classe" not in q, f"classe rejointe : ?classe= retiré, ?retour= gardé ({pg.url})")
        await pg.locator(".cc-retour a.cc-retour-lien").click()
        await pg.wait_for_selector("#imitation")
        verifier(pg.url == Q, f"le bouton mène à QuizzNSI ({pg.url})")
        verifier(not pg.erreurs, f"classe et retour : aucune erreur JavaScript ({pg.erreurs})")
        await pg.close()

        # ── Suites du Gardien T273 : qui voit les crédits ; la couleur d'un haut fixe ──
        pg = await nouvelle_page(nav, dossier, base)
        await pg.goto(base + "/eleve/")
        await pret(pg)
        code = await pg.evaluate("""async () => {
          await CompteCommun.prof.ouvrir('DEMO-ESSAI-PROF-2046');
          const c = await CompteCommun.prof.classe('demo-classe-a');
          const nour = c.eleves.find(e => e.pseudo === 'Nour');
          const r = await CompteCommun.prof.offrir(nour.compte, 'haut:tshirt_tete_de_mort', 'A rangé les câbles');
          return r.ok ? CompteCommun.demo().eleves.find(e => e.pseudo === 'Nour').code : null;
        }""")
        verifier(bool(code), "démonstration : le tee-shirt à tête de mort offert à Nour")
        await pg.fill(".cc-code-saisie", code or "")
        await pg.click("text=Entrer")
        await pg.wait_for_selector(".cc-salut")
        await pg.click("#onglet-classe")
        t = await pg.inner_text("#panneau-classe .cc-intro")
        verifier("Tes camarades ne voient pas tes crédits ; ton enseignant·e les voit." in t and "Personne" not in t, f"Ma classe : qui voit les crédits ({t!r})")
        await pg.click("#onglet-credits")
        t = await pg.inner_text("#panneau-credits .cc-intro")
        verifier("Tes camarades ne le voient pas ; ton enseignant·e le voit." in t and "seul·e" not in t, f"Crédits : qui voit le solde ({t!r})")
        await pg.click("#onglet-loge")
        tenue = pg.locator("fieldset", has=pg.locator("legend", has_text="Ta tenue"))
        for haut, fixe in (("tshirt_tete_de_mort", True), ("maillot_comores", True), ("maillot_mada", True), ("tshirt", False), ("veste", False)):
            await tenue.locator("select").first.select_option(haut)
            liste = await tenue.get_by_label("Couleur du haut", exact=True).is_visible()
            mot = await tenue.get_by_text("Fixe pour ce haut").is_visible()
            verifier(liste != fixe and mot == fixe, f"loge, haut {haut} : {'« Fixe pour ce haut »' if fixe else 'la liste des couleurs'}")
        verifier(not pg.erreurs, f"suites T273 : aucune erreur JavaScript ({pg.erreurs})")
        await pg.close()

        # ── 6. Les rendus ──
        for largeur in (320, 768, 1440):
            for theme in ("light", "dark"):
                pg = await nouvelle_page(nav, dossier, base, largeur, theme)
                await pg.goto(planque(base, SEANCE))
                await pret(pg)
                verifier(not await deborde(pg), f"{largeur} {theme} accueil : pas de débordement")
                if captures:
                    await pg.screenshot(path=os.path.join(captures, f"retour-accueil-{largeur}-{theme}.png"), full_page=True)
                code = await creer_code(pg, "Ixo")
                if captures:
                    await pg.screenshot(path=os.path.join(captures, f"retour-code-{largeur}-{theme}.png"), full_page=False)
                await pg.fill(".cc-chiffres", code[-3:])
                await pg.click("text=C'est noté")
                await pg.wait_for_selector(".cc-salut")
                verifier(not await deborde(pg), f"{largeur} {theme} planque : pas de débordement")
                if captures:
                    await pg.screenshot(path=os.path.join(captures, f"retour-planque-{largeur}-{theme}.png"), full_page=False)
                await pg.click("#onglet-loge")
                await pg.click("text=Porter cet avatar")
                await pg.wait_for_selector(".cc-retour-loge a.cc-retour-lien")
                verifier(not await deborde(pg), f"{largeur} {theme} loge : pas de débordement")
                if captures:
                    await pg.locator(".cc-loge-apercu").scroll_into_view_if_needed()
                    await pg.screenshot(path=os.path.join(captures, f"retour-loge-{largeur}-{theme}.png"), full_page=False)
                verifier(not pg.erreurs, f"{largeur} {theme} : aucune erreur JavaScript")
                await pg.close()
        await nav.close()
    srv.shutdown()
    if srv_avant:
        srv_avant.shutdown()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--racine", default=RACINE_DEFAUT)
    ap.add_argument("--avant", help="un autre dossier du dépôt (la version d'avant), pour comparer l'accueil sans paramètre")
    ap.add_argument("--captures", help="dossier des captures")
    a = ap.parse_args()
    if a.captures:
        os.makedirs(a.captures, exist_ok=True)
    asyncio.run(principal(os.path.abspath(a.racine), a.avant and os.path.abspath(a.avant), a.captures))
    print(f"\n{len(ECHECS)} échec(s)." if ECHECS else "\nTout passe.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
