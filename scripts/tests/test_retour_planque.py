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
6. les rendus à 320, 768 et 1440 px, en clair et en obscur (avec --captures), sans débordement ;
7. (T288, suites S1, S2 et S6 de T285) tous les états de la planque avec ?retour=, en démonstration et « en
   ligne » (l'API imitée par des réponses inventées, jamais la base) : chargement, catalogue illisible, base
   injoignable, base en panne, hors connexion, apparences illisibles, un fichier de la page qui manque, réglage
   incomplet, sans compte, code montré, connecté·e, chaque onglet, connexion perdue, session refusée. Dans
   chacun : jamais de cadre vide, et le bouton de retour présent et vers l'adresse exacte, sauf pendant que le
   code est montré ; la phrase des crédits ; les clés interdites une fois décodées (?%63ode=…).
Il faut Playwright et Chromium. Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import asyncio
import functools
import http.server
import json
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
    # T288 (S6) : des clés qui ressemblent aux interdites sans l'être restent permises
    (Q + "?xcode=1", "Revenir à QuizzNSI", False),
    (Q + "rejoindre.html?s=WXYZ&pseudocode=1", "Revenir à la séance", True),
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
    # T288 (S6) : les clés interdites, encodées ou sans valeur, refusées une fois décodées
    Q + "?%63ode=MOT-MOT-123", Q + "?%43ODE=MOT-MOT-123", Q + "?%63%6F%64%65=x", Q + "rejoindre.html?s=WXYZ&%6Aeton=abc",
    Q + "#%63ode=x", Q + "#s=WXYZ&%70seudo=Ixo", Q + "?%20code=1", Q + "?code+=1", Q + "?code", Q + "#jeton",
    Q + "?code%5B%5D=1", Q + "?ret%6Fur=x", Q + "?%74oken=1", Q + "?access%5Ftoken=1", Q + "?Cl%65=1",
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


async def nouvelle_page(nav, dossier, base, largeur=390, theme="light", en_ligne=False, api=None, bloquer=(), avance=None,
                        reglages=None):
    """en_ligne : reglages.js tel quel (COMPTE_COMMUN_EN_LIGNE: true) ; api : {fonction: (statut, corps, délai en ms)},
    les réponses inventées de l'API imitée (toute autre fonction : connexion coupée) ; bloquer : des fichiers du site
    servis en 404 ; avance : un script lancé avant ceux de la page ; reglages : une fonction qui réécrit reglages.js."""
    pg = await nav.new_page(viewport={"width": largeur, "height": 900}, color_scheme=theme)
    with open(os.path.join(dossier, "reglages.js"), encoding="utf-8") as f:
        texte = f.read()
    if not en_ligne:
        texte = texte.replace("COMPTE_COMMUN_EN_LIGNE: true", "COMPTE_COMMUN_EN_LIGNE: false")
    if reglages:
        texte = reglages(texte)
    await pg.route("**/reglages.js", lambda r: r.fulfill(status=200, body=texte, headers={"Content-Type": "application/javascript"}))

    async def imitation(route):
        nom = route.request.url.rsplit("/", 1)[1]
        if not api or nom not in api:
            await route.abort()
            return
        statut, corps, delai = api[nom]
        if delai:
            await asyncio.sleep(delai / 1000)
        await route.fulfill(status=statut, body=corps if isinstance(corps, str) else json.dumps(corps),
                            headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"})
    await pg.route("https://*.supabase.co/**", imitation)
    for f in bloquer:
        await pg.route("**/" + f, lambda r: r.fulfill(status=404, body="absent"))
    if avance:
        await pg.add_init_script(avance)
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
        # en démonstration, rien n'est gardé en quittant la page : le bandeau ne promet pas que QuizzNSI reconnaîtra l'élève
        verifier("Tu viens d'une séance de QuizzNSI." in t and "Quand tu as fini ici, reviens-y avec ce bouton." in t and "reconnaîtra" not in t,
                 f"séance : le texte du bandeau ({t!r})")
        a = b.locator("a.cc-retour-lien")
        verifier((await a.inner_text()).strip().endswith("Revenir à la séance") and await a.get_attribute("href") == SEANCE,
                 "séance : « Revenir à la séance » vers l'adresse exacte")
        verifier("cc-discret" in (await a.get_attribute("class")), "accueil : le bouton reste discret (créer son code d'abord)")
        code = await creer_code(pg, "Ixo")
        verifier(not await b.is_visible(), "code montré : le bandeau est caché, le temps de noter le code")
        await pg.fill(".cc-chiffres", code[-3:])
        await pg.click("text=C'est noté")
        await pg.wait_for_selector(".cc-salut")
        t = await b.inner_text()
        verifier(await b.is_visible() and "Quand tu as fini ici" in t and "reconnaîtra" not in t, f"après « C'est noté » : le bandeau revient ({t!r})")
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
        t = (await pg.inner_text("#panneau-credits .cc-intro")).replace("\xa0", " ")
        verifier("tes camarades ne le voient pas ; ton enseignant·e le voit." in t.lower() and "seul·e" not in t, f"Crédits : qui voit le solde ({t!r})")
        verifier("Ce n'est pas un score" in t and "seul nombre" not in t, f"Crédits (S2) : plus de « seul nombre de ta planque » ({t!r})")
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

        # ── 7. Tous les états de la planque avec ?retour= (T288) ──
        await etats(nav, dossier, base, captures)
        await nav.close()
    srv.shutdown()
    if srv_avant:
        srv_avant.shutdown()


# ── 7. Les états de la planque avec ?retour= (T288 : suites S1, S2 et S6 de T285) ──

# Lancé avant les scripts de chaque page : à chaque image affichée, note si le bandeau est visible et vide
# (le « cadre vide » de la suite S1), pour le voir même s'il ne dure qu'un instant.
GUET_CADRE_VIDE = """(() => {
  window.__cadresVides = 0;
  const guetter = () => {
    const b = document.querySelector('.cc-retour');
    if (b && !b.hidden && getComputedStyle(b).display !== 'none' && b.getBoundingClientRect().height > 0 && !b.innerText.trim()) window.__cadresVides++;
    requestAnimationFrame(guetter);
  };
  requestAnimationFrame(guetter);
})();"""
HORS_CONNEXION = "Object.defineProperty(Navigator.prototype, 'onLine', { get: () => false });"
# Une session inventée, gardée dans l'onglet (comme sans « C'est mon téléphone ») ; le jeton est un texte d'essai
SESSION = ("if (!sessionStorage.getItem('compte-commun:session')) sessionStorage.setItem('compte-commun:session', JSON.stringify("
           "{ jeton: 'jeton-essai-invente', jusqu: new Date(Date.now() + 864e5).toISOString(), pseudo: 'Ixo', appareil: false }));")
# La même, gardée dans le navigateur (comme avec « C'est mon téléphone »)
SESSION_APPAREIL = ("if (!localStorage.getItem('compte-commun:session')) localStorage.setItem('compte-commun:session', JSON.stringify("
                    "{ jeton: 'jeton-essai-invente', jusqu: new Date(Date.now() + 30 * 864e5).toISOString(), pseudo: 'Ixo', appareil: true }));")


def code_dans(liste):
    """Réécrit COMPTE_COMMUN_CODE_DANS dans reglages.js (les deux états du réglage, quelle que soit la branche)."""
    import re
    return lambda t: re.sub(r"COMPTE_COMMUN_CODE_DANS:\s*\[[^\]]*\]", "COMPTE_COMMUN_CODE_DANS: " + json.dumps(liste), t)


# Le texte du bandeau, en ligne, selon le réglage et l'étape (le tableau réglage → phrase du rapport)
def phrase_attendue(lit, etat, appareil):
    if not lit:
        return "Quand tu as fini ici, reviens-y avec ce bouton."
    if etat == "accueil":
        return "Crée ton code ou entre avec, puis reviens avec ce bouton : QuizzNSI te reconnaîtra."
    if appareil:
        return "Tu restes connecté·e dans ce navigateur : QuizzNSI te reconnaîtra."
    return "Tu es connecté·e dans cet onglet seulement : reviens avec ce bouton, et QuizzNSI te reconnaîtra."


async def bandeau(pg):
    return await pg.evaluate("""() => {
      const b = document.querySelector('.cc-retour');
      if (!b) return null;
      const r = b.getBoundingClientRect();
      const vis = !b.hidden && getComputedStyle(b).display !== 'none' && r.height > 0;
      const l = [...b.querySelectorAll('a.cc-retour-lien')];
      return { vis, texte: b.innerText.trim(), n: l.length, href: l[0] ? l[0].getAttribute('href') : null,
               classe: l[0] ? l[0].className : '', lienVu: l[0] ? l[0].getBoundingClientRect().height > 0 : false,
               vides: window.__cadresVides || 0 };
    }""")


async def bandeau_sain(pg, quoi, present=True, principal=None, adresse=SEANCE):
    """present : le bandeau visible, rempli, avec un seul bouton de retour vers l'adresse exacte ;
    sinon, caché (ou absent). Toujours : aucun cadre vide, à aucun moment depuis l'arrivée."""
    b = await bandeau(pg)
    vides = await pg.evaluate("window.__cadresVides || 0")
    if present:
        ok = bool(b and b["vis"] and b["texte"] and b["n"] == 1 and b["href"] == adresse and b["lienVu"])
        if ok and principal is not None:
            ok = ("cc-principal" in b["classe"]) == principal
        dit = "bouton de retour " + ("principal" if principal else "discret" if principal is False else "") + " présent"
    else:
        ok = not b or not b["vis"]
        dit = "pas de bandeau visible"
    verifier(ok and vides == 0, f"{quoi} : {dit}, aucun cadre vide ({b and {k: b[k] for k in ('vis', 'n', 'href')}}, cadres vides : {vides})")
    return b


async def revenir(pg, quoi, adresse=SEANCE):
    await pg.locator(".cc-retour a.cc-retour-lien").click()
    await pg.wait_for_selector("#imitation", timeout=10000)
    verifier(pg.url == adresse, f"{quoi} : le bouton mène à l'adresse de retour exacte ({pg.url})")


async def donnees_demo(nav, dossier, base):
    """Le catalogue, une fiche et « ma classe » de la démonstration, pour imiter l'API en ligne (données inventées)."""
    pg = await nouvelle_page(nav, dossier, base)
    await pg.goto(base + "/eleve/")
    await pret(pg)
    d = await pg.evaluate("""async () => {
      const c = await CompteCommun.catalogue(); delete c.apparences;
      await CompteCommun.creer('Ixo', {});
      const f = await CompteCommun.reprendre();
      const m = await CompteCommun.maClasse();
      return { catalogue: c, reprise: f, classe: m };
    }""")
    await pg.close()
    return d


async def etats(nav, dossier, base, captures):
    d = await donnees_demo(nav, dossier, base)
    cat_ok = (200, d["catalogue"], 0)
    page = functools.partial(nouvelle_page, nav, dossier, base)

    # a. Chargement lent, puis la base en panne : le bandeau rempli pendant « Chargement… », puis l'erreur et le bouton
    pg = await page(en_ligne=True, api={"commun_catalogue": (503, "{}", 2500)}, avance=GUET_CADRE_VIDE)
    await pg.goto(planque(base, SEANCE))
    await pg.wait_for_selector("text=Chargement…")
    await pg.wait_for_timeout(300)
    await bandeau_sain(pg, "chargement", principal=False)
    t = (await bandeau(pg))["texte"]
    verifier("Tu viens d'une séance de QuizzNSI." in t and "Quand tu as fini ici, reviens-y avec ce bouton." in t, f"chargement : le texte du bandeau ({t!r})")
    await pg.wait_for_selector(".alerte", timeout=10000)
    await bandeau_sain(pg, "base en panne (503)", principal=True)
    t = await pg.inner_text("main")
    verifier("Le catalogue n'a pas pu se charger" in t and "ne répond pas" in t, f"base en panne : le message ({t[:90]!r})")
    t = (await bandeau(pg))["texte"]
    verifier("Ta planque ne s'ouvre pas pour l'instant : tu peux y retourner sans attendre." in t, f"erreur : le texte du bandeau ({t!r})")
    await revenir(pg, "base en panne")
    verifier(not pg.erreurs, f"chargement et panne : aucune erreur JavaScript ({pg.erreurs})")
    await pg.close()

    # b. Les autres échecs du catalogue
    cas = [
        ("base injoignable (connexion coupée)", dict(en_ligne=True), "Pas de connexion"),
        ("hors connexion (navigator.onLine faux)", dict(en_ligne=True, avance=GUET_CADRE_VIDE + HORS_CONNEXION), "Pas de connexion"),
        ("clé refusée (401)", dict(en_ligne=True, api={"commun_catalogue": (401, "{}", 0)}), "refuse la clé"),
        ("fonction absente (404)", dict(en_ligne=True, api={"commun_catalogue": (404, "{}", 0)}), "pas encore installée"),
        ("réponse illisible (tableau)", dict(en_ligne=True, api={"commun_catalogue": (200, "[]", 0)}), "Le catalogue n'a pas pu se charger"),
        ("réponse sans objets", dict(en_ligne=True, api={"commun_catalogue": (200, {"ok": True}, 0)}), "Le catalogue n'a pas pu se charger"),
        ("apparences illisibles (démonstration)", dict(bloquer=["donnees/compte-commun/apparences.json"]), "apparences"),
        ("apparences illisibles (en ligne)", dict(en_ligne=True, api={"commun_catalogue": cat_ok}, bloquer=["donnees/compte-commun/apparences.json"]), "apparences"),
    ]
    for quoi, options, attendu in cas:
        options.setdefault("avance", GUET_CADRE_VIDE)
        pg = await page(**options)
        await pg.goto(planque(base, SEANCE))
        await pg.wait_for_selector(".alerte", timeout=15000)
        t = await pg.inner_text("main")
        verifier(attendu in t, f"{quoi} : le message ({t[:100]!r})")
        await bandeau_sain(pg, quoi, principal=True)
        await revenir(pg, quoi)
        verifier(not pg.erreurs, f"{quoi} : aucune erreur JavaScript ({pg.erreurs})")
        await pg.close()

    # c. Un fichier de la page manque
    pg = await page(bloquer=["assets/compte-commun-pages.js"], avance=GUET_CADRE_VIDE)
    await pg.goto(planque(base, SEANCE))
    await pg.wait_for_selector(".alerte", timeout=15000)
    t = await pg.inner_text("#site")
    verifier("compte-commun-pages.js manque" in t, f"morceaux de page absents : le message ({t[:200]!r})")
    await bandeau_sain(pg, "morceaux de page absents", principal=True)
    await revenir(pg, "morceaux de page absents")
    await pg.close()
    pg = await page(bloquer=["assets/compte-commun.js"], avance=GUET_CADRE_VIDE)
    await pg.goto(planque(base, SEANCE))
    await pg.wait_for_selector(".alerte", timeout=15000)
    t = await pg.inner_text("#site")
    verifier("compte-commun.js manque" in t, f"module absent : le message ({t[:200]!r})")
    # sans le module, l'adresse ne peut pas être vérifiée : aucun bouton (jamais de redirection ouverte)
    await bandeau_sain(pg, "module absent (adresse invérifiable)", present=False)
    hostile = await page(bloquer=["assets/compte-commun-pages.js"], avance=GUET_CADRE_VIDE)
    await hostile.goto(planque(base, "https://evil.example/"))
    await hostile.wait_for_selector(".alerte", timeout=15000)
    await bandeau_sain(hostile, "morceaux de page absents, adresse hostile", present=False)
    verifier("retour=" not in hostile.url, f"morceaux de page absents, adresse hostile : paramètre retiré ({hostile.url})")
    await hostile.close()
    await pg.close()

    # d. Réglage incomplet (en ligne demandé, adresse du projet absente) : démonstration, avec le retour
    pg = await page(en_ligne=True, reglages=lambda t: t.replace('url: "https://cukahpyqkljiddmimpyi.supabase.co"', 'url: ""'),
                    avance=GUET_CADRE_VIDE)
    await pg.goto(planque(base, SEANCE))
    await pret(pg)
    verifier(await pg.locator(".cc-demo").count() == 1, "réglage incomplet : la page le dit (démonstration)")
    await bandeau_sain(pg, "réglage incomplet, accueil", principal=False)
    await pg.close()

    # e. Démonstration : sans compte, code montré, connecté·e, chaque onglet, puis la connexion perdue
    pg = await page(avance=GUET_CADRE_VIDE)
    await pg.goto(planque(base, SEANCE))
    await pret(pg)
    await bandeau_sain(pg, "sans compte (accueil)", principal=False)
    code = await creer_code(pg, "Ixo")
    await bandeau_sain(pg, "code montré", present=False)
    await pg.fill(".cc-chiffres", "000" if not code.endswith("000") else "111")
    await pg.click("text=C'est noté")
    await pg.wait_for_selector("text=Ce ne sont pas les bons chiffres")
    await bandeau_sain(pg, "code montré, chiffres faux", present=False)
    await pg.fill(".cc-chiffres", code[-3:])
    await pg.click("text=C'est noté")
    await pg.wait_for_selector(".cc-salut")
    onglets = await pg.locator("[role=tab]").evaluate_all("l => l.map(x => x.id)")
    verifier(len(onglets) == 7, f"connecté·e : les 7 onglets ({onglets})")
    for hors in (False, True):
        if hors:
            await pg.context.set_offline(True)
        for o in onglets:
            await pg.click("#" + o)
            await bandeau_sain(pg, f"connecté·e{', hors connexion' if hors else ''}, onglet {o[7:]}", principal=True)
    await pg.context.set_offline(False)
    await pg.click("text=Ce n'est pas moi")
    await pg.wait_for_selector("#titre-creer")
    await bandeau_sain(pg, "après « Ce n'est pas moi »", principal=False)
    verifier(not pg.erreurs, f"démonstration : aucune erreur JavaScript ({pg.erreurs})")
    await pg.close()

    # f. En ligne, connecté·e (API imitée : la fiche inventée de la démonstration) : planque, onglets ;
    #    puis la session refusée, et la base injoignable à la reprise
    api = {"commun_catalogue": cat_ok, "commun_reprise": (200, d["reprise"], 0), "commun_ma_classe": (200, d["classe"], 0)}
    # le texte du bandeau dans les deux états de COMPTE_COMMUN_CODE_DANS, sans compte et connecté·e (onglet ou appareil)
    for liste in ([], ["quizz_nsi"]):
        lit = bool(liste)
        for etat, session, appareil in (("accueil", "", False), ("planque", SESSION, False), ("planque", SESSION_APPAREIL, True)):
            pg = await page(en_ligne=True, api=api, avance=GUET_CADRE_VIDE + session, reglages=code_dans(liste))
            await pg.goto(planque(base, SEANCE))
            await pg.wait_for_selector(".cc-salut" if session else "#titre-creer", timeout=15000)
            quoi = f"en ligne, CODE_DANS={liste}, {etat}{' (C\'est mon téléphone)' if appareil else ' (onglet)' if session else ''}"
            await bandeau_sain(pg, quoi, principal=etat == "planque")
            t = (await bandeau(pg))["texte"]
            attendu = phrase_attendue(lit, etat, appareil)
            verifier(attendu in t and ("reconnaîtra" in t) == lit, f"{quoi} : « {attendu} » ({t!r})")
            await pg.close()
    pg = await page(en_ligne=True, api=api, avance=GUET_CADRE_VIDE + SESSION)
    await pg.goto(planque(base, SEANCE))
    await pg.wait_for_selector(".cc-salut", timeout=15000)
    await bandeau_sain(pg, "en ligne, connecté·e", principal=True)
    for o in await pg.locator("[role=tab]").evaluate_all("l => l.map(x => x.id)"):
        await pg.click("#" + o)
        await bandeau_sain(pg, f"en ligne, onglet {o[7:]}", principal=True)
    t = (await pg.inner_text("#panneau-credits .cc-intro")).replace("\xa0", " ")
    verifier("Ce n'est pas un score : tes camarades ne le voient pas ; ton enseignant·e le voit." in t, f"en ligne, crédits (S2) : {t!r}")
    await revenir(pg, "en ligne, connecté·e")
    verifier(not pg.erreurs, f"en ligne, connecté·e : aucune erreur JavaScript ({pg.erreurs})")
    await pg.close()
    for quoi, reprise, attendu in (
            ("session refusée", (200, {"ok": False, "message": "Ton accès a expiré : entre de nouveau ton code."}, 0), "a expiré"),
            ("base injoignable à la reprise", None, "Pas de connexion"),
            ("base en panne à la reprise", (500, "{}", 0), "ne répond pas")):
        a = dict(api)
        if reprise:
            a["commun_reprise"] = reprise
        else:
            del a["commun_reprise"]
        pg = await page(en_ligne=True, api=a, avance=GUET_CADRE_VIDE + SESSION)
        await pg.goto(planque(base, SEANCE))
        await pg.wait_for_selector("#titre-creer", timeout=15000)
        verifier(attendu in await pg.inner_text("main"), f"{quoi} : l'accueil, avec le message")
        await bandeau_sain(pg, quoi, principal=False)
        await revenir(pg, quoi)
        await pg.close()

    # g. Les rendus des états touchés (avec --captures)
    if captures:
        for largeur in (320, 768, 1440):
            for theme in ("light", "dark"):
                n = f"{largeur}-{theme}"
                pg = await page(largeur=largeur, theme=theme, en_ligne=True, api={"commun_catalogue": (503, "{}", 2500)})
                await pg.goto(planque(base, SEANCE))
                await pg.wait_for_selector("text=Chargement…")
                await pg.wait_for_timeout(400)
                await pg.screenshot(path=os.path.join(captures, f"etat-chargement-{n}.png"), full_page=True)
                await pg.wait_for_selector(".alerte", timeout=10000)
                await pg.screenshot(path=os.path.join(captures, f"etat-erreur-{n}.png"), full_page=True)
                verifier(not await deborde(pg), f"{n} erreur : pas de débordement")
                await pg.close()
                pg = await page(largeur=largeur, theme=theme, bloquer=["assets/compte-commun-pages.js"])
                await pg.goto(planque(base, SEANCE))
                await pg.wait_for_selector(".alerte", timeout=10000)
                await pg.screenshot(path=os.path.join(captures, f"etat-fichier-absent-{n}.png"), full_page=True)
                await pg.close()
                pg = await page(largeur=largeur, theme=theme)
                await pg.goto(planque(base, SEANCE))
                await pret(pg)
                code = await creer_code(pg, "Ixo")
                await pg.screenshot(path=os.path.join(captures, f"etat-code-{n}.png"), full_page=False)
                await pg.fill(".cc-chiffres", code[-3:])
                await pg.click("text=C'est noté")
                await pg.wait_for_selector(".cc-salut")
                await pg.click("#onglet-credits")
                await pg.screenshot(path=os.path.join(captures, f"etat-credits-{n}.png"), full_page=False)
                verifier(not await deborde(pg), f"{n} crédits : pas de débordement")
                await pg.close()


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
