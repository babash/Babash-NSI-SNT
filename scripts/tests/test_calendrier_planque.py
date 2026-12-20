#!/usr/bin/env python3
"""Essai dans le navigateur du Calendrier relié à la planque (T294), sur une base Postgres LOCALE. Jamais la base réelle.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_planque.py --psql "psql -h /chemin/socket -p 54394 -U postgres" [--captures DOSSIER]

- La base « essai_t294_web » est construite comme la réelle (scripts/tests/test_calendrier_compte_commun.py), puis
  vacances_0003 ; un·e enseignant·e et un calendrier inventés (3 thèmes, depuis aujourd'hui).
- Le site est servi sous sa vraie adresse (https://babash.github.io/Babash-NSI-SNT/…, imitée par Playwright à partir
  des fichiers du dépôt), pour que le retour de la planque (?retour=) soit celui d'en ligne ; l'API de Supabase est
  imitée par scripts/calendrier_serveur_essai.py (rôle anon, comme l'API).
- Avant (COMPTE_COMMUN_CODE_DANS vide) : la page du lien est celle d'avant (« Je suis nouveau ou nouvelle »), sans un
  mot de la planque. Après (["vacances"]) : venir du lien, créer son code dans la planque, revenir par « Revenir au
  Calendrier des vacances », « Continuer en tant que… », jouer la case du jour avec le vrai moteur, voir « +5 crédits »
  et le haut fait, la rejouer (rien de plus), le solde de la planque ; « Jouer sans compte » (rien n'est envoyé) ;
  un ancien code du Calendrier relié ; « Me déconnecter ».
- Les rendus à 320, 768 et 1440 px, en clair et en obscur, sans débordement ; aucune erreur JavaScript ; aucune
  requête vers un autre hôte ; aucun code ni jeton dans une adresse.
- T298 : toutes les pages du Calendrier (élèves, enseignant·e) s'ouvrent, non vides et sans erreur JavaScript, avec et
  sans le réglage, avant et après la migration (une seconde base sans vacances_0003) ; la page de l'enseignant·e de bout
  en bout (créer un espace, un calendrier, le tableau, « Nouveau code », la colonne du code d'un compte né de la planque,
  le message pour Pronote, deux pseudos identiques) ; les cas de l'appareil (poste partagé, autre onglet, « C'est mon
  téléphone », planque fermée ou changée, ancien code, retour arrière, « Jouer sans compte » après quelqu'un d'autre).
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import datetime
import http.server
import importlib.util
import json
import mimetypes
import os
import re
import shlex
import sys
import threading
import urllib.parse

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, ICI)
import test_calendrier_compte_commun as T  # noqa: E402
from test_calendrier_jeux import juste, etat  # noqa: E402

SITE = "https://babash.github.io/Babash-NSI-SNT/"
API = "https://cukahpyqkljiddmimpyi.supabase.co"
BASE = "essai_t294_web"
BASE_AVANT = "essai_t298_avant"
ERREURS_JS = []
ECHECS = []
LARGEURS = (320, 768, 1440)


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def serveur_api(psql, base=BASE):
    spec = importlib.util.spec_from_file_location("serveur_essai", os.path.join(RACINE, "scripts", "calendrier_serveur_essai.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.PSQL = psql + ["-d", base]
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), m.Gestion)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_address[1]}"


class Monde:
    def __init__(self, nav, api, code_dans, duree=None):
        self.nav, self.api, self.erreurs, self.hotes, self.adresses = nav, api, [], set(), []
        c = open(os.path.join(RACINE, "calendrier", "config.js"), encoding="utf-8").read()
        self.config = re.sub(r"DUREE_MAX:\s*\d+", "DUREE_MAX: " + str(duree), c) if duree else None
        r = open(os.path.join(RACINE, "reglages.js"), encoding="utf-8").read()
        self.reglages = re.sub(r"COMPTE_COMMUN_CODE_DANS:\s*\[[^\]]*\]", "COMPTE_COMMUN_CODE_DANS: " + json.dumps(code_dans), r)

    def contexte(self, largeur=390, theme="light"):
        ctx = self.nav.new_context(viewport={"width": largeur, "height": 860}, color_scheme=theme)

        def site(route):
            chemin = urllib.parse.urlsplit(route.request.url).path[len("/Babash-NSI-SNT/"):]
            if chemin.endswith("reglages.js"):
                return route.fulfill(status=200, body=self.reglages, headers={"Content-Type": "application/javascript"})
            if chemin == "calendrier/config.js" and self.config:
                return route.fulfill(status=200, body=self.config, headers={"Content-Type": "application/javascript"})
            if chemin == "" or chemin.endswith("/"):
                chemin += "index.html"
            f = os.path.normpath(os.path.join(RACINE, chemin))
            if not f.startswith(RACINE) or not os.path.isfile(f):
                return route.fulfill(status=404, body="absent")
            route.fulfill(status=200, body=open(f, "rb").read(), headers={"Content-Type": mimetypes.guess_type(f)[0] or "application/octet-stream"})

        def api(route):
            import urllib.request
            req = route.request
            r = urllib.request.Request(self.api + urllib.parse.urlsplit(req.url).path, data=(req.post_data or "{}").encode(),
                                       headers={"Content-Type": "application/json", "X-Forwarded-For": "10.1.2.3"}, method="POST")
            try:
                with urllib.request.urlopen(r, timeout=30) as rep:
                    statut, corps = rep.status, rep.read()
            except urllib.error.HTTPError as e:
                statut, corps = e.code, e.read()
            route.fulfill(status=statut, body=corps, headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"})

        ctx.route("https://babash.github.io/Babash-NSI-SNT/**", site)
        ctx.route(API + "/**", api)
        ctx.on("request", lambda q: (self.hotes.add(urllib.parse.urlsplit(q.url).netloc), self.adresses.append(q.url)))
        return ctx

    def page(self, ctx, chemin):
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: self.erreurs.append(str(e)))
        pg.goto(SITE + chemin)
        return pg


def calendrier_vu(pg, delai=15000):
    """T426 : le calendrier à l'écran, dans l'une ou l'autre vue (la carte « Ta route », par défaut, ou les cases), puis
    la vue des cases (tuiles, « À faire maintenant », la grille), que ces essais lisent ; « Voir les cases » n'appelle
    pas la base. La carte elle-même : scripts/tests/test_calendrier_carte.py."""
    pg.locator("#app .grille, #app #carte button.route-balise").first.wait_for(timeout=delai)
    if not pg.locator("#app .grille").count():
        pg.locator("#app [data-act=vue-cases]").click()
        pg.locator("#app .grille").first.wait_for(timeout=delai)


def deborde(pg):
    return pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")


def texte(pg):
    return pg.locator("body").inner_text()


def jouer_case(pg, niveau=1):
    """Joue au doigt le niveau ouvert, avec le vrai moteur, jusqu'à la fin."""
    for _ in range(300):
        if pg.locator("h2", has_text="Case réussie").count():
            return True
        e = etat(pg)
        if e["fini"]:
            pg.click("[data-j=suivant]")
            continue
        juste(pg, e["type"], e["item"], e["s"])
    return False


def capture(pg, dossier, nom):
    if dossier:
        pg.screenshot(path=os.path.join(dossier, nom + ".png"), full_page=True)


def stockage(pg):
    return pg.evaluate("[sessionStorage.getItem('cv:session'), localStorage.getItem('cv:session')]")


def ouvrir_planque(m, ctx, pseudo, appareil=False, page=None):
    """Une planque ouverte sur l'appareil, comme après « Créer mon code » : dans l'onglet (sessionStorage) ou, avec
    « C'est mon téléphone », dans le navigateur (localStorage). Le module écrit l'un et efface l'autre."""
    r = T.anon("commun_creer", p_pseudo=pseudo, p_garde_jours=30 if appareil else 1)
    pg = page or m.page(ctx, "eleve/")
    if page:
        pg.goto(SITE + "eleve/")
    pg.evaluate("""([j, p, a]) => { sessionStorage.removeItem('compte-commun:session'); localStorage.removeItem('compte-commun:session');
        (a ? localStorage : sessionStorage).setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: new Date(Date.now() + (a ? 30 : 1) * 864e5).toISOString(), pseudo: p, appareil: a })); }""",
                [r["jeton"], pseudo, appareil])
    return pg, T.sql(f"select compte_id from commun.sessions where jeton = '{r['jeton']}';")


def credits(compte):
    return T.sql(f"select credits from commun.comptes where id = '{compte}';")


def entrer_calendrier(pg, code, pseudo):
    pg.goto(SITE + "calendrier/?c=" + code)
    pg.get_by_text("Continuer en tant que " + pseudo).wait_for(timeout=15000)
    pg.get_by_role("button", name="Oui, c'est moi").click()
    calendrier_vu(pg, 15000)


def jouer_premiere(pg):
    pg.locator(".a-faire [data-act=case]").first.click()
    pg.locator("[data-act=jouer][data-niv='1']").click()
    ok = jouer_case(pg)
    pg.get_by_text("Résultat enregistré.").wait_for(timeout=15000)
    return ok


def appareil(m, code_prof, cap):
    """Les cas de l'appareil (T298) : la session du Calendrier suit la planque, et ne passe jamais avant elle."""
    jour = T.sql("select vacances.jour();")
    T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{code_prof}', 'Essai appareil', '{jour}', ('{jour}'::date + 29), "
          "'{py-boucles,binaire}', 'alternance', 'jauge');")
    code = T.sql("select code from vacances.calendriers where nom = 'Essai appareil';")

    # A. Nina, sa planque dans cet onglet seulement : la session du Calendrier aussi
    ctx = m.contexte(390)
    pn, nina = ouvrir_planque(m, ctx, "Nina")
    entrer_calendrier(pn, code, "Nina")
    s, l = stockage(pn)
    verifier(s and not l and json.loads(s).get("onglet") is True, "A. planque dans l'onglet : la session du Calendrier est dans l'onglet seulement (sessionStorage)")
    verifier(jouer_premiere(pn) and credits(nina) == "25", f"A. Nina joue sa case : sa planque reçoit 25 ({credits(nina)})")
    pn.get_by_role("button", name="Retour au calendrier").click()
    calendrier_vu(pn, 15000)
    pn.get_by_role("button", name="Mon code et mon compte").click()
    verifier("Tu es connecté·e dans cet onglet seulement." in texte(pn), "A. « Mon compte » : « Tu es connecté·e dans cet onglet seulement. » (vrai)")
    capture(pn, cap, "appareil-a-compte-onglet")
    pn.keyboard.press("Escape")
    # B. un autre onglet du même navigateur : rien de Nina
    p2 = m.page(ctx, "calendrier/?c=" + code)
    p2.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
    verifier("Nina" not in texte(p2) and not p2.locator("#app .grille, #app #carte").count(), "B. un autre onglet : ni la planque ni le calendrier de Nina")
    capture(p2, cap, "appareil-b-autre-onglet")
    p2.close()
    # C. Nina ferme son onglet ; Sami, ensuite, ouvre sa planque puis le Calendrier (poste partagé)
    pn.close()
    ps, sami = ouvrir_planque(m, ctx, "Sami")
    ps.goto(SITE + "calendrier/?c=" + code)
    ps.get_by_text("Continuer en tant que Sami").wait_for(timeout=15000)
    verifier("Nina" not in texte(ps), "C. poste partagé : Sami, sa planque ouverte, arrive à « Continuer en tant que Sami ? », jamais chez Nina")
    capture(ps, cap, "appareil-c-sami-ouvre-le-calendrier")
    ps.get_by_role("button", name="Oui, c'est moi").click()
    calendrier_vu(ps, 15000)
    jouer_premiere(ps)
    verifier(credits(nina) == "25" and credits(sami) == "25", f"C. la case de Sami crédite Sami ({credits(sami)}), pas Nina ({credits(nina)})")
    ctx.close()

    # D. Yanis, « C'est mon téléphone » : dans le navigateur ; puis Maëlle ouvre sa planque dans ce navigateur
    ctx = m.contexte(390)
    py, yanis = ouvrir_planque(m, ctx, "Yanis", appareil=True)
    entrer_calendrier(py, code, "Yanis")
    s, l = stockage(py)
    verifier(l and not s and json.loads(l).get("onglet") is False, "D. « C'est mon téléphone » : la session du Calendrier est dans le navigateur (localStorage)")
    py.get_by_role("button", name="Mon code et mon compte").click()
    verifier("Tu restes connecté·e dans ce navigateur." in texte(py), "D. « Mon compte » : « Tu restes connecté·e dans ce navigateur. » (vrai)")
    capture(py, cap, "appareil-d-compte-navigateur")
    jeton_yanis = json.loads(l)["jeton"]
    p2 = m.page(ctx, "calendrier/?c=" + code)
    calendrier_vu(p2, 15000)
    verifier("Yanis" in texte(p2), "D. un autre onglet : Yanis y est aussi (comme sa planque, « dans ce navigateur »)")
    p2.close()
    pm, maelle = ouvrir_planque(m, ctx, "Maëlle")
    pm.goto(SITE + "calendrier/?c=" + code)
    pm.get_by_text("Continuer en tant que Maëlle").wait_for(timeout=15000)
    verifier("Yanis" not in texte(pm) and stockage(pm) == [None, None], "D. Maëlle ouvre sa planque : la session du Calendrier de Yanis est abandonnée, « Continuer en tant que Maëlle ? »")
    pm.wait_for_timeout(500)
    verifier(not T.anon("cv_reprise", p_jeton=jeton_yanis)["ok"], "D. … et fermée en base aussi (son jeton ne marche plus)")
    capture(pm, cap, "appareil-d-maelle-apres-yanis")
    py.bring_to_front()
    py.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    py.wait_for_timeout(800)
    verifier("Yanis" not in texte(py) or py.get_by_text("Continuer en tant que Maëlle").count() > 0,
             "D. l'onglet de Yanis resté ouvert, remis au premier plan : il quitte le calendrier de Yanis")
    ctx.close()

    # E. Ilyas (« C'est mon téléphone ») : « Me déconnecter » dans la planque, puis retour arrière au Calendrier
    ctx = m.contexte(390)
    pi, ilyas = ouvrir_planque(m, ctx, "Ilyas", appareil=True)
    entrer_calendrier(pi, code, "Ilyas")
    pi.get_by_role("link", name="Mon avatar et ma planque").click()
    pi.get_by_role("button", name="Me déconnecter").first.click()
    pi.wait_for_timeout(800)
    pi.go_back()
    pi.wait_for_timeout(1500)
    verifier("Ilyas" not in texte(pi) and not pi.locator("#app .grille, #app #carte").count() and stockage(pi) == [None, None],
             "E. « Me déconnecter » dans la planque, puis retour arrière : le calendrier d'Ilyas ne s'affiche plus, sa session est abandonnée")
    capture(pi, cap, "appareil-e-retour-apres-deconnexion")
    ctx.close()

    # F. un ancien code du Calendrier (Omar, pas relié) : gardé sans planque ouverte, abandonné quand une autre planque s'ouvre
    o = T.anon("cv_inscription", p_code_calendrier=code, p_pseudo="Omar")
    ctx = m.contexte(390)
    po = m.page(ctx, "calendrier/?c=" + code)
    po.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
    po.locator("#code").fill(o["code_affiche"])
    po.get_by_role("button", name="Entrer").click()
    calendrier_vu(po, 15000)
    po.goto(SITE + "calendrier/?c=" + code)
    calendrier_vu(po, 15000)
    verifier("Omar" in texte(po), "F. ancien code, aucune planque ouverte : la session du Calendrier reste (comme avant)")
    ouvrir_planque(m, ctx, "Lina", page=po)
    po.goto(SITE + "calendrier/?c=" + code)
    po.get_by_text("Continuer en tant que Lina").wait_for(timeout=15000)
    verifier("Omar" not in texte(po) and stockage(po) == [None, None], "F. une planque (Lina) s'ouvre : la session du code de Omar est abandonnée, « Continuer en tant que Lina ? »")
    capture(po, cap, "appareil-f-ancien-code-puis-planque")
    ctx.close()

    # G. « Jouer sans compte » après quelqu'un d'autre (Rayan, « C'est mon téléphone », sur un poste partagé)
    ctx = m.contexte(390)
    pr, rayan = ouvrir_planque(m, ctx, "Rayan", appareil=True)
    entrer_calendrier(pr, code, "Rayan")
    pr.close()
    pg = m.page(ctx, "calendrier/?c=" + code)
    calendrier_vu(pg, 15000)
    pg.get_by_role("button", name="Mon code et mon compte").click()
    pg.get_by_role("button", name="Me déconnecter (ce n'est pas moi)").click()
    pg.get_by_role("button", name="Jouer sans compte").wait_for(timeout=15000)
    verifier(stockage(pg) == [None, None] and pg.evaluate("localStorage.getItem('compte-commun:session')") is None,
             "G. « Me déconnecter » ferme le Calendrier et la planque de Rayan")
    avant = T.sql("select (select count(*) from vacances.resultats) || '|' || (select count(*) from commun.xp_journal);")
    pg.get_by_role("button", name="Jouer sans compte").click()
    pg.get_by_text("Tu joues sans compte").wait_for(timeout=15000)
    calendrier_vu(pg)
    pg.locator(".a-faire [data-act=case]").first.click()
    pg.locator("[data-act=jouer][data-niv='1']").click()
    jouer_case(pg)
    apres = T.sql("select (select count(*) from vacances.resultats) || '|' || (select count(*) from commun.xp_journal);")
    verifier(avant == apres and credits(rayan) == "0", f"G. « Jouer sans compte » ensuite : rien en base ({avant} → {apres}), rien pour Rayan ({credits(rayan)})")
    ctx.close()

    # H. (S11 du Gardien T299) Inès, ancien code, touche « Relier à ma planque » et s'en va ; Tom ouvre sa planque dans le même onglet
    ines = T.anon("cv_inscription", p_code_calendrier=code, p_pseudo="Inès")
    cal2 = T.sql(f"select id from vacances.calendriers where code = '{code}';")
    T.anon("cv_resultat", p_jeton=ines["jeton"], p_calendrier=cal2, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
    lie_ines = "select count(*) from commun.liens l join vacances.eleves e on e.id = l.eleve_app_id where e.pseudo = 'Inès';"
    ctx = m.contexte(390)
    ph = m.page(ctx, "calendrier/?c=" + code)
    def entrer_ines():
        ph.goto(SITE + "calendrier/?c=" + code)
        ph.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
        ph.locator("#code").fill(ines["code_affiche"])
        ph.get_by_role("button", name="Entrer").click()
        calendrier_vu(ph, 15000)
        ph.get_by_role("button", name="Relier à ma planque").first.click()
        ph.get_by_text("Ouvre d'abord ta planque").wait_for(timeout=15000)
    entrer_ines()
    _, tom = ouvrir_planque(m, ctx, "Tom", page=ph)             # Inès s'en va sans « Aller à ma planque »
    ph.goto(SITE + "calendrier/?c=" + code)
    ph.get_by_text("Continuer en tant que Tom").wait_for(timeout=15000)
    verifier("Inès" not in texte(ph) and stockage(ph) == [None, None] and T.sql(lie_ines) == "0",
             "H1. « Relier » laissé en plan, puis Tom ouvre sa planque dans le même onglet : « Continuer en tant que Tom ? », la session d'Inès est abandonnée, rien n'est relié")
    ph.evaluate("sessionStorage.clear(); localStorage.removeItem('compte-commun:session')")
    entrer_ines()
    ph.get_by_role("link", name="Aller à ma planque").last.click()  # Inès va à la planque, puis s'en va
    ph.wait_for_timeout(800)
    _, tom = ouvrir_planque(m, ctx, "Tom", page=ph)
    ph.goto(SITE + "calendrier/?c=" + code)
    ph.get_by_text("Relier le compte du Calendrier de Inès à la planque de Tom").wait_for(timeout=15000)
    foc = ph.evaluate("document.activeElement && document.activeElement.textContent")
    capture(ph, cap, "appareil-h-question-deux-comptes")
    ph.get_by_role("button", name="Relier les deux").click()
    ph.wait_for_timeout(500)
    verifier(foc == "Ne pas relier" and T.sql(lie_ines) == "0",
             f"H2. après « Aller à ma planque », Tom revient : la question nomme Inès et Tom, focus sur « {foc} », « Relier les deux » sans le code d'Inès ne relie rien")
    ph.get_by_role("button", name="Ce n'est pas moi").click()
    ph.get_by_text("Continuer en tant que Tom").wait_for(timeout=15000)
    verifier(stockage(ph) == [None, None] and T.sql(lie_ines) == "0" and credits(tom) == "0",
             "H2. « Ce n'est pas moi » : la session d'Inès est abandonnée, « Continuer en tant que Tom ? » ; Tom n'a rien reçu")
    ctx.close()

    # H2b. (T299, quatrième tour) la question s'ouvre sur un fond neutre : rien d'Inès derrière, rien au clavier
    ctx = m.contexte(390)
    ph = m.page(ctx, "calendrier/?c=" + code)
    entrer_ines()
    ph.get_by_role("link", name="Aller à ma planque").last.click()
    ph.wait_for_timeout(800)
    _, tom2 = ouvrir_planque(m, ctx, "Tom B", page=ph)
    ph.goto(SITE + "calendrier/?c=" + code)
    ph.get_by_text("Relier le compte du Calendrier de Inès à la planque de Tom B").wait_for(timeout=15000)
    derriere = ph.locator("#app").inner_text()
    verifier("Inès" not in derriere and not ph.locator("#app .grille, #app #carte, #app [data-act=compte]").count() and ph.evaluate("document.getElementById('app').inert") is True,
             f"H2b. derrière la question : ni le calendrier, ni le nom, ni « Mon code et mon compte » d'Inès ; la page est inerte ({derriere[:80]!r})")
    for theme in ("light", "dark"):
        for l in (320, 1440):
            ph.set_viewport_size({"width": l, "height": 860}); ph.emulate_media(color_scheme=theme); ph.wait_for_timeout(120)
            capture(ph, cap, f"appareil-h2b-question-{l}-{theme}")
    ph.set_viewport_size({"width": 390, "height": 860}); ph.emulate_media(color_scheme="light")
    vus = []
    for _ in range(12):
        ph.keyboard.press("Tab")
        vus.append(ph.evaluate("document.activeElement ? (document.activeElement.textContent || document.activeElement.id || document.activeElement.tagName).trim().slice(0, 40) : ''"))
    verifier(not any("Mon code" in x for x in vus) and ines["code_affiche"] not in texte(ph),
             f"H2b. au clavier (Tab ×12), on n'atteint que la question ; le code d'Inès n'est nulle part ({sorted(set(vus))})")
    ph.keyboard.press("Escape")
    ph.get_by_text("Continuer en tant que Tom B").wait_for(timeout=15000)
    verifier(stockage(ph) == [None, None] and T.sql(lie_ines) == "0" and ines["code_affiche"] not in texte(ph),
             "H2b. Échap : la session d'Inès est abandonnée ; « Continuer en tant que Tom B ? » ; rien n'est relié")
    ctx.close()

    # H3. (T299, quatrième tour) un ancien code PAS relié, sans « C'est mon téléphone » : dans l'onglet seulement
    yara = T.anon("cv_inscription", p_code_calendrier=code, p_pseudo="Yara")
    ctx = m.contexte(390)
    py1 = m.page(ctx, "calendrier/?c=" + code)
    py1.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
    py1.locator("#code").fill(yara["code_affiche"])
    py1.get_by_role("button", name="Entrer").click()
    calendrier_vu(py1, 15000)
    s3, l3 = stockage(py1)
    py2 = m.page(ctx, "calendrier/?c=" + code)
    py2.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
    verifier(s3 and not l3 and "Yara" not in texte(py2) and yara["code_affiche"] not in texte(py2),
             "H3. un ancien code pas relié, sans « C'est mon téléphone » : dans l'onglet seulement ; un autre onglet n'a ni son calendrier ni son code")
    capture(py2, cap, "appareil-h3-autre-onglet")
    ctx.close()

    # I. un ancien code relié à une planque, sans « C'est mon téléphone » : dans l'onglet seulement
    pk = T.anon("commun_creer", p_pseudo="Karim", p_garde_jours=1)
    k = T.anon("cv_inscription", p_code_calendrier=code, p_pseudo="Karim")
    verifier(T.anon("cv_relier_planque", p_jeton=pk["jeton"], p_jeton_calendrier=k["jeton"])["ok"], "I. le code du Calendrier de Karim est relié à sa planque")
    ctx = m.contexte(390)
    pk1 = m.page(ctx, "calendrier/?c=" + code)
    pk1.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
    pk1.locator("#code").fill(k["code_affiche"])
    pk1.get_by_role("button", name="Entrer").click()
    pk1.get_by_text("Ce code du Calendrier est relié à une planque").wait_for(timeout=15000)
    verifier(stockage(pk1) == [None, None] and k["code_affiche"] not in texte(pk1) and not pk1.locator("#app .grille, #app #carte").count(),
             "I. (invariant I1) un ancien code relié tapé dans le Calendrier n'ouvre pas de session : « entre par ta planque, avec le code de ta planque ou avec ce code »")
    pk2 = m.page(ctx, "calendrier/?c=" + code)
    pk2.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
    verifier("Karim" not in texte(pk2), "I. un autre onglet : rien de Karim")
    ctx.close()


def pages_vivantes(m, nom, code):
    """Toutes les pages du Calendrier : non vides, sans erreur JavaScript."""
    for chemin in ("calendrier/", "calendrier/?c=" + code, "calendrier/prof.html"):
        ctx = m.contexte(768)
        pg = ctx.new_page()
        err = []
        pg.on("pageerror", lambda e: err.append(str(e)))
        pg.goto(SITE + chemin)
        pg.wait_for_timeout(1200)
        t = pg.locator("#app").inner_text().strip()
        verifier(len(t) > 60 and not err, f"{nom} : {chemin} s'affiche ({len(t)} caractères) sans erreur JavaScript {err[:1]}")
        ERREURS_JS.extend(err)
        ctx.close()


def parcours_prof(m, nom, apres, regle, cap, base):
    """La page de l'enseignant·e, de bout en bout."""
    ctx = m.contexte(768)
    pg = m.page(ctx, "calendrier/prof.html")
    dialogues = []
    pg.on("dialog", lambda d: (dialogues.append(d.message + (" " + d.default_value if d.default_value else "")), d.accept()))
    pg.get_by_role("button", name="Créer mon espace").wait_for(timeout=15000)
    pg.locator("#nom").fill("M. Essai")
    pg.get_by_role("button", name="Créer mon espace").click()
    code = pg.locator(".grand-code").inner_text(timeout=15000).strip()
    pg.locator("#verif").fill(code[-4:])
    pg.get_by_role("button", name="Je l'ai noté").click()
    pg.get_by_role("button", name="Nouveau calendrier").click()
    pg.locator("#nomc").fill("Essai prof")
    pg.locator("input[data-theme]").first.wait_for(timeout=15000)
    if datetime.date.today() < datetime.date(2026, 12, 11):
        # T298 : les vacances de Noël proposées (11/12 au 11/01, 32 jours) ; la durée permise est de 30 jours (DUREE_MAX)
        coupe, fin = pg.locator("#coupee").inner_text(), pg.locator("#fin").input_value()
        verifier("Ces vacances durent 32 jours ; un calendrier en dure 30 au plus" in coupe and fin == "2027-01-09" and pg.locator("#debut").input_value() == "2026-12-11",
                 f"{nom} : les vacances de Noël proposées (11/12 au 11/01) sont avancées au 9 janvier, et la page le dit ({coupe})")
        capture(pg, cap, f"prof-{nom}-nouveau-calendrier")
    # T299 : un calendrier trop long n'est pas envoyé (DUREE_MAX 30) ; la page dit vrai
    pg.locator("input[data-theme]").first.check()
    d0 = pg.locator("#debut").input_value()
    pg.locator("#fin").fill(T.sql(f"select ('{d0}'::date + 30)::text;", base))
    pg.locator("#fin").dispatch_event("change")
    n0 = T.sql("select count(*) from vacances.calendriers;", base)
    pg.get_by_role("button", name="Créer le calendrier").click()
    pg.wait_for_timeout(600)
    verifier("Le calendrier dure 31 jours ; il en dure 30 au plus" in pg.locator("#msg-cal").inner_text() and T.sql("select count(*) from vacances.calendriers;", base) == n0
             and "31 jours sur 30 au plus : trop long." in pg.locator("#duree").inner_text(),
             f"{nom} : 31 jours avec DUREE_MAX 30 : « trop long », et rien n'est envoyé")
    pg.locator("#fin").fill(T.sql(f"select ('{d0}'::date + 13)::text;", base))
    pg.locator("#fin").dispatch_event("change")
    pg.locator("input[data-theme]").first.uncheck()
    for i in range(2):
        pg.locator("input[data-theme]").nth(i).check()
    pg.get_by_role("button", name="Créer le calendrier").click()
    pg.get_by_text("Inviter les élèves").wait_for(timeout=15000)
    code_cal = pg.locator(".invite .grand-code").inner_text().strip()
    verifier(True, f"{nom} : enseignant·e, créer un espace puis un calendrier")
    pg.get_by_role("button", name="Message pour Pronote").click()
    msg = dialogues[-1] if dialogues else ""
    verifier(("code de ta planque" in msg) == regle and ("note ton code dans ton cahier" in msg) == (not regle),
             f"{nom} : le message pour Pronote dit {'le code de la planque' if regle else 'le code du Calendrier'}")
    # des élèves : un ancien code ; après la migration, deux venu·e·s de leur planque, sous le même pseudo
    anis = T.anon_base(base, "cv_inscription", p_code_calendrier=code_cal, p_pseudo="Anis")
    if apres:
        la = T.anon("commun_creer", p_pseudo="Léa", p_garde_jours=1)
        T.anon("cv_entrer_commun", p_jeton=la["jeton"], p_code_calendrier=code_cal)
        lo = T.anon("commun_creer", p_pseudo="Léo", p_garde_jours=1)
        T.anon("cv_entrer_commun", p_jeton=lo["jeton"], p_code_calendrier=code_cal)
        T.anon("commun_renommer", p_jeton=lo["jeton"], p_pseudo="Léa")
        T.anon("cv_entrer_commun", p_jeton=lo["jeton"], p_code_calendrier=code_cal)
        lou = T.anon("commun_creer", p_pseudo="Lou", p_garde_jours=1)
        T.anon("cv_entrer_commun", p_jeton=lou["jeton"], p_code_calendrier=code_cal)
        compte_lou = T.sql(f"select compte_id from commun.sessions where jeton = '{lou['jeton']}';")
        verifier(T.anon("commun_effacer_moi", p_jeton=lou["jeton"], p_confirmation="EFFACER", p_partout=False)["ok"], f"{nom} : Lou efface sa planque (sans « partout »)")
    pg.get_by_role("button", name="← Mes calendriers").click()
    pg.locator("[data-act=voir]").first.click()
    pg.locator("table.suivi").wait_for(timeout=15000)
    t = texte(pg)
    verifier("Anis" in t and (("sans code" in t) == apres) and "sa planque" not in t, f"{nom} : le tableau ({'« sans code » pour un compte né de la planque' if apres else 'les codes'})")
    if apres:
        verifier("Deux lignes portent le même pseudo : ce sont deux comptes différents" in t and pg.locator("tbody tr", has_text="Léa").count() == 2,
                 f"{nom} : deux « Léa » : deux lignes, et le tableau le dit")
    capture(pg, cap, f"prof-{nom}-tableau")
    for theme in ("light", "dark"):
        for l in LARGEURS:
            pg.set_viewport_size({"width": l, "height": 860})
            pg.emulate_media(color_scheme=theme)
            pg.wait_for_timeout(120)
            verifier(not deborde(pg), f"{nom} : la page de l'enseignant·e ne déborde pas ({l} px, {theme})")
            if apres and regle:
                capture(pg, cap, f"prof-tableau-{l}-{theme}")
    pg.set_viewport_size({"width": 768, "height": 860})
    pg.emulate_media(color_scheme="light")
    # « Nouveau code » pour l'ancien code
    pg.locator("tbody tr", has_text="Anis").locator("[data-act=eleve]").click()
    f = pg.locator(".feuille").inner_text()
    verifier(("Si son code est relié à sa planque, le nouveau s'entre à l'entrée de sa planque" in f) == regle, f"{nom} : « gérer » un ancien code {'dit' if regle else 'ne dit pas'} que le nouveau code ouvrira la planque s'il est relié")
    capture(pg, cap, f"prof-{nom}-gerer-ancien-code")
    pg.get_by_role("button", name="Nouveau code (code perdu ou divulgué)").click()
    pg.locator("#msg-eleve .message.ok").wait_for(timeout=15000)
    q = dialogues[-1]
    verifier(q.startswith("Donner un nouveau code à Anis ? L'ancien ne marchera plus ; les résultats restent.") and (("s'entrera à l'entrée de sa planque" in q) == regle),
             f"{nom} : la question de « Nouveau code » (ancien code) : {q[:140]}")
    nouveau = pg.locator("#msg-eleve .message.ok").inner_text().split(":")[-1].strip()
    verifier(T.anon_base(base, "cv_connexion", p_code=nouveau)["ok"] and not T.anon_base(base, "cv_connexion", p_code=anis["code_affiche"])["ok"],
             f"{nom} : le nouveau code marche, l'ancien ne marche plus")
    pg.keyboard.press("Escape")
    if apres:
        pg.locator("tbody tr", has_text="Léa").first.locator("[data-act=eleve]").click()
        f = pg.locator(".feuille").inner_text()
        verifier("est entré·e avec le code de sa planque ; ce compte n'a pas de code du Calendrier" in f and "Ce code s'entre à l'entrée de sa planque : il ouvre sa planque" in f,
                 f"{nom} : « gérer » un compte né de la planque le dit : si sa planque existe encore, un code donné l'ouvrira aussi")
        capture(pg, cap, f"prof-{nom}-gerer-planque")
        pg.get_by_role("button", name="Nouveau code (code perdu ou divulgué)").click()
        pg.locator("#msg-eleve .message.ok").wait_for(timeout=15000)
        q = dialogues[-1]
        verifier("Ce code s'entrera à l'entrée de sa planque : il ouvrira sa planque" in q and "marche toujours" not in q, f"{nom} : la question le dit aussi : {q[:120]}")
        m_ok = pg.locator("#msg-eleve .message.ok").inner_text()
        nouveau = m_ok.split(":")[-1].split(".")[0].strip()
        r = T.anon("commun_entrer", p_code=nouveau, p_garde_jours=1)
        compte_lea = T.sql(f"select compte_id from commun.sessions where jeton = '{la['jeton']}';")
        verifier("Il s'entre à l'entrée de sa planque." in m_ok and r.get("ok")
                 and T.sql(f"select compte_id from commun.sessions where jeton = '{r['jeton']}';") == compte_lea,
                 f"{nom} : vrai : ce code ouvre la planque de Léa, ce compte-là (risque accepté le 8/12, et dit)")
        capture(pg, cap, f"prof-{nom}-nouveau-code-planque")
        pg.keyboard.press("Escape")
        # Lou (T299) : née de la planque, puis sa planque effacée (sans « partout ») : la page dit vrai aussi
        pg.locator("tbody tr", has_text="Lou").first.locator("[data-act=eleve]").click()
        f = pg.locator(".feuille").inner_text()
        verifier("une nouvelle, si la sienne a été effacée" in f and "entre avec le code de sa planque" not in f,
                 f"{nom} : Lou, planque effacée : « gérer » dit vrai (au conditionnel)")
        pg.get_by_role("button", name="Nouveau code (code perdu ou divulgué)").click()
        pg.locator("#msg-eleve .message.ok").wait_for(timeout=15000)
        q = dialogues[-1]; m_ok = pg.locator("#msg-eleve .message.ok").inner_text()
        nouveau = m_ok.split(":")[-1].split(".")[0].strip()
        r = T.anon("commun_entrer", p_code=nouveau, p_garde_jours=1)
        verifier("une nouvelle, si la sienne a été effacée" in q and "Il s'entre à l'entrée de sa planque." in m_ok and r.get("ok")
                 and T.sql(f"select compte_id from commun.sessions where jeton = '{r['jeton']}';") != compte_lou,
                 f"{nom} : Lou : le nouveau code ouvre une planque nouvelle, et la page ne dit pas le contraire")
        capture(pg, cap, f"prof-{nom}-gerer-lou")
    ctx.close()


def duree_35(m35, cap):
    """La page avec DUREE_MAX 35 (branche du jour du collage de vacances_0004), sur une base avec 0004."""
    ctx = m35.contexte(768)
    pg = m35.page(ctx, "calendrier/prof.html")
    pg.on("dialog", lambda d: d.accept())
    pg.get_by_role("button", name="Créer mon espace").wait_for(timeout=15000)
    pg.locator("#nom").fill("M. Trente-cinq")
    pg.get_by_role("button", name="Créer mon espace").click()
    code = pg.locator(".grand-code").inner_text(timeout=15000).strip()
    pg.locator("#verif").fill(code[-4:])
    pg.get_by_role("button", name="Je l'ai noté").click()
    pg.get_by_role("button", name="Nouveau calendrier").click()
    pg.locator("#nomc").fill("Noël 35")
    pg.locator("input[data-theme]").first.wait_for(timeout=15000)
    pg.locator("input[data-theme]").first.check()
    if datetime.date.today() < datetime.date(2026, 12, 11):
        verifier(pg.locator("#coupee").inner_text() == "" and pg.locator("#fin").input_value() == "2027-01-11"
                 and "32 jours sur 35 au plus." in pg.locator("#duree").inner_text(),
                 "DUREE_MAX 35 : les vacances de Noël proposées entières (11/12 au 11/01), « 32 jours sur 35 au plus. »")
    for theme in ("light", "dark"):
        for l in LARGEURS:
            pg.set_viewport_size({"width": l, "height": 860})
            pg.emulate_media(color_scheme=theme)
            pg.wait_for_timeout(120)
            verifier(not deborde(pg), f"DUREE_MAX 35 : le formulaire ne déborde pas ({l} px, {theme})")
            capture(pg, cap, f"prof-35-nouveau-calendrier-{l}-{theme}")
    pg.set_viewport_size({"width": 768, "height": 860})
    pg.emulate_media(color_scheme="light")
    d0, f0 = pg.locator("#debut").input_value(), pg.locator("#fin").input_value()
    pg.locator("#fin").fill(T.sql(f"select ('{d0}'::date + 35)::text;"))
    pg.locator("#fin").dispatch_event("change")
    pg.get_by_role("button", name="Créer le calendrier").click()
    pg.wait_for_timeout(600)
    verifier("Le calendrier dure 36 jours ; il en dure 35 au plus" in pg.locator("#msg-cal").inner_text(), "DUREE_MAX 35 : 36 jours ne sont pas envoyés, et la page le dit")
    pg.locator("#fin").fill(f0)
    pg.locator("#fin").dispatch_event("change")
    pg.get_by_role("button", name="Créer le calendrier").click()
    pg.get_by_text("Inviter les élèves").wait_for(timeout=15000)
    n = T.sql("select count(*) from vacances.cases x join vacances.calendriers c on c.id = x.calendrier_id where c.nom = 'Noël 35';")
    verifier(n == ("32" if datetime.date.today() < datetime.date(2026, 12, 11) else n), f"DUREE_MAX 35 avec vacances_0004 : le calendrier de Noël est créé ({n} cases)")
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    ap.add_argument("--captures")
    a = ap.parse_args()
    psql = shlex.split(a.psql)
    T.PSQL = psql
    T.BASE = BASE
    if a.captures:
        os.makedirs(a.captures, exist_ok=True)
    T.construire(BASE)
    T.fichier("calendrier/supabase/0003-compte-commun.sql")
    p = T.anon("cv_prof_creer_espace", p_nom="Mme T.")
    jour = T.sql("select vacances.jour();")
    T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{p['code_affiche']}', 'Essai Noël', '{jour}', ('{jour}'::date + 29), "
          "'{py-boucles,binaire,py-conditions}', 'alternance', 'jauge');")
    cal, code_cal = T.sql("select id || '|' || code from vacances.calendriers;").split("|")
    api = serveur_api(psql)
    # T298 : une seconde base, sans vacances_0003 (l'état d'aujourd'hui), avec un calendrier inventé
    T.construire(BASE_AVANT)
    pa = T.anon_base(BASE_AVANT, "cv_prof_creer_espace", p_nom="Mme A.")
    T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{pa['code_affiche']}', 'Essai avant', '{jour}', ('{jour}'::date + 29), "
          "'{py-boucles,binaire}', 'alternance', 'jauge');", BASE_AVANT)
    code_cal_avant = T.sql("select code from vacances.calendriers;", BASE_AVANT)
    api_avant = serveur_api(psql, BASE_AVANT)

    with sync_playwright() as pw:
        nav = pw.chromium.launch()

        # ── Avant le collage (réglage vide) : la page d'avant ──
        m0 = Monde(nav, api, ["quizz_nsi"])
        for theme in ("light", "dark"):
            for l in LARGEURS:
                ctx = m0.contexte(l, theme)
                pg = m0.page(ctx, "calendrier/?c=" + code_cal)
                pg.get_by_text("Je suis nouveau ou nouvelle").wait_for(timeout=15000)
                t = texte(pg)
                if l == 320 and theme == "light":
                    verifier("planque" not in t.lower() and "sans compte" not in t.lower() and "J'ai déjà un code" in t,
                             "avant : la page du lien est celle d'avant (« Je suis nouveau ou nouvelle », « J'ai déjà un code »), sans un mot de la planque")
                verifier(not deborde(pg), f"avant : rien ne déborde ({l} px, {theme})")
                capture(pg, a.captures, f"avant-accueil-{l}-{theme}")
                ctx.close()

        # ── Après le collage (["vacances"]) ──
        m = Monde(nav, api, ["quizz_nsi", "vacances"])
        ctx = m.contexte(390)
        pg = m.page(ctx, "calendrier/?c=" + code_cal)
        pg.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
        t = texte(pg)
        verifier("Je suis nouveau ou nouvelle" not in t and "Entrer avec mon code du Calendrier" in t and "Jouer sans compte" in t,
                 "après : le lien propose la planque, l'ancien code du Calendrier, et « Jouer sans compte » (discret)")
        for theme in ("light", "dark"):
            for l in LARGEURS:
                pg.set_viewport_size({"width": l, "height": 860})
                pg.emulate_media(color_scheme=theme)
                pg.wait_for_timeout(150)
                verifier(not deborde(pg), f"après : la page du lien ne déborde pas ({l} px, {theme})")
                capture(pg, a.captures, f"apres-accueil-{l}-{theme}")
        pg.set_viewport_size({"width": 390, "height": 860})
        pg.emulate_media(color_scheme="light")
        href = pg.get_by_role("link", name="Aller à ma planque").first.get_attribute("href")
        verifier(href == SITE + "eleve/?retour=" + urllib.parse.quote(SITE + "calendrier/?c=" + code_cal, safe=""),
                 "le lien de la planque porte ?retour= vers le Calendrier, sans code ni jeton")
        pg.get_by_role("link", name="Aller à ma planque").first.click()
        pg.get_by_text("Tu viens du Calendrier des vacances.").wait_for(timeout=15000)
        verifier(True, "la planque dit « Tu viens du Calendrier des vacances. »")
        capture(pg, a.captures, "planque-retour-accueil")
        pg.get_by_label("Ton prénom ou un pseudo").first.fill("Zoé")
        pg.get_by_role("button", name="Créer mon code").click()
        code = pg.locator(".cc-code-grand").inner_text(timeout=15000).strip()
        pg.get_by_label("Retape les 3 chiffres de ton code").fill(code[-3:])
        pg.get_by_role("button", name="C'est noté").click()
        pg.get_by_text("le Calendrier des vacances te reconnaîtra").first.wait_for(timeout=15000)
        verifier(True, "planque ouverte : « … le Calendrier des vacances te reconnaîtra. »")
        capture(pg, a.captures, "planque-retour-planque")
        pg.get_by_role("link", name="Revenir au Calendrier des vacances").first.click()
        pg.get_by_text("Continuer en tant que Zoé").wait_for(timeout=15000)
        verifier("Tu es connecté·e dans cet onglet seulement." in texte(pg), "de retour : « Continuer en tant que Zoé ? » et ce qui reste ouvert (« dans cet onglet seulement »)")
        capture(pg, a.captures, "apres-continuer")
        pg.get_by_role("button", name="Oui, c'est moi").click()
        calendrier_vu(pg)
        pg.get_by_text("Chaque case validée rapporte 5 crédits").wait_for(timeout=15000)
        pg.locator("#mon-avatar svg, #mon-avatar .avatar-dessin").first.wait_for(timeout=15000)
        verifier(True, "le calendrier s'ouvre, avec l'avatar de la planque")
        # jouer la case du jour
        pg.locator(".a-faire [data-act=case]").first.click()
        pg.locator("[data-act=jouer][data-niv='1']").click()
        verifier(jouer_case(pg), "la case du jour se joue jusqu'au bout avec le vrai moteur")
        pg.get_by_text("Résultat enregistré.").wait_for(timeout=15000)
        t = texte(pg)
        verifier("+5 crédits pour ta case." in t and "Haut fait : Première case (+20 crédits)." in t and "La case-surprise : à toi" in t and "+25" not in t,
                 "fin de partie : « +5 crédits pour ta case. », « Haut fait : Première case (+20 crédits). » et l'objet, annoncés par la base (aucun total)")
        capture(pg, a.captures, "apres-fin-gains")
        # rejouer la même case : rien de plus
        pg.get_by_role("button", name="Retour au calendrier").click()
        pg.locator(".grille [data-act=case]").first.click()
        pg.locator("[data-act=jouer][data-niv='1']").click()
        jouer_case(pg)
        pg.get_by_text("Résultat enregistré.").wait_for(timeout=15000)
        verifier("crédits pour ton avatar" not in texte(pg), "rejouer la même case : rien de plus annoncé")
        verifier(pg.evaluate("localStorage.getItem('cv:session')") is None and pg.evaluate("sessionStorage.getItem('cv:session')") is not None,
                 "entrée par la planque sans « C'est mon téléphone » : la session du Calendrier est dans l'onglet seulement")
        solde = T.anon("cv_reprise", p_jeton=json.loads(pg.evaluate("sessionStorage.getItem('cv:session')"))["jeton"])
        verifier(solde["relie"], "le compte du Calendrier est relié")
        credits = T.sql("select credits from commun.comptes where pseudo = 'Zoé';")
        verifier(credits == "25", f"le solde de la planque : {credits} (5 + 20)")
        pg.get_by_role("button", name="Retour au calendrier").click()
        pg.get_by_text("Chaque case validée rapporte 5 crédits").wait_for(timeout=15000)
        for theme in ("light", "dark"):
            for l in LARGEURS:
                pg.set_viewport_size({"width": l, "height": 860})
                pg.emulate_media(color_scheme=theme)
                pg.wait_for_timeout(150)
                verifier(not deborde(pg), f"le calendrier relié : rien ne déborde ({l} px, {theme})")
                capture(pg, a.captures, f"apres-calendrier-{l}-{theme}")
        pg.set_viewport_size({"width": 390, "height": 860})
        pg.emulate_media(color_scheme="light")
        pg.get_by_role("button", name="Mon code et mon compte").click()
        t = texte(pg)
        verifier("Tu es entré·e avec le code de ta planque. Tu es connecté·e dans cet onglet seulement." in t and "Me déconnecter" in t and "Ta planque (avatar, crédits, hauts faits) reste" in t,
                 "« Mon compte » : la planque, « Me déconnecter », et ce qu'efface « Effacer mes données du Calendrier »")
        capture(pg, a.captures, "apres-compte")
        pg.get_by_role("button", name="Me déconnecter (ce n'est pas moi)").click()
        pg.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
        verifier(pg.evaluate("localStorage.getItem('cv:session')") is None and pg.evaluate("sessionStorage.getItem('cv:session')") is None
                 and pg.evaluate("sessionStorage.getItem('compte-commun:session')") is None,
                 "« Me déconnecter » ferme le Calendrier et la planque sur cet appareil")
        ctx.close()

        # ── Jouer sans compte ──
        ctx = m.contexte(390)
        pg = m.page(ctx, "calendrier/?c=" + code_cal)
        pg.get_by_role("button", name="Jouer sans compte").click()
        pg.get_by_text("Tu joues sans compte").wait_for(timeout=15000)
        calendrier_vu(pg)
        avant = T.sql("select (select count(*) from vacances.resultats) || '|' || (select count(*) from vacances.eleves);")
        pg.locator(".a-faire [data-act=case]").first.click()
        pg.locator("[data-act=jouer][data-niv='1']").click()
        verifier(jouer_case(pg), "sans compte : la case se joue")
        verifier("Sans compte, rien n'est gardé" in texte(pg), "sans compte : la fin le dit")
        capture(pg, a.captures, "sans-compte-fin")
        apres = T.sql("select (select count(*) from vacances.resultats) || '|' || (select count(*) from vacances.eleves);")
        cles = pg.evaluate("Object.keys(localStorage).filter(k => k.indexOf('cv:') === 0 && k !== 'cv:theme')")
        verifier(avant == apres and not cles, f"sans compte : rien en base ({avant} → {apres}), rien sur l'appareil ({cles})")
        pg.get_by_role("button", name="Retour au calendrier").click()
        pg.get_by_text("Tu joues sans compte").wait_for(timeout=15000)
        for theme in ("light", "dark"):
            for l in LARGEURS:
                pg.set_viewport_size({"width": l, "height": 860})
                pg.emulate_media(color_scheme=theme)
                pg.wait_for_timeout(150)
                verifier(not deborde(pg), f"sans compte : rien ne déborde ({l} px, {theme})")
                capture(pg, a.captures, f"sans-compte-{l}-{theme}")
        ctx.close()

        # ── Un ancien code du Calendrier, relié ──
        i = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Ibrahim")
        T.anon("cv_resultat", p_jeton=i["jeton"], p_calendrier=cal, p_numero=1, p_niveau=1, p_reussi=True, p_etoiles=1, p_essais=1, p_coups_de_pouce=0, p_duree_s=60)
        ctx = m.contexte(390)
        pg = m.page(ctx, "calendrier/?c=" + code_cal)
        pg.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
        pg.locator("#code").fill(i["code_affiche"].lower())
        pg.get_by_role("button", name="Entrer").click()
        pg.get_by_text("n'est pas relié à ta planque").wait_for(timeout=15000)
        verifier(True, "ancien code : le calendrier propose « Relier à ma planque »")
        capture(pg, a.captures, "ancien-code-relier")
        pg.get_by_role("button", name="Relier à ma planque").click()
        pg.get_by_role("link", name="Aller à ma planque").last.click()
        pg.get_by_label("Ton prénom ou un pseudo").first.fill("Ibrahim B")
        pg.get_by_role("button", name="Créer mon code").click()
        code = pg.locator(".cc-code-grand").inner_text(timeout=15000).strip()
        pg.get_by_label("Retape les 3 chiffres de ton code").fill(code[-3:])
        pg.get_by_role("button", name="C'est noté").click()
        pg.get_by_role("link", name="Revenir au Calendrier des vacances").first.click()
        pg.get_by_text("Relier le compte du Calendrier de Ibrahim à la planque de Ibrahim B").wait_for(timeout=15000)
        verifier(pg.evaluate("document.activeElement && document.activeElement.textContent") == "Ne pas relier",
                 "ancien code : au retour, la question nomme les deux comptes, et le focus est sur « Ne pas relier »")
        capture(pg, a.captures, "ancien-code-question")
        pg.locator("#code-relier").fill("DOMINO-JOKER-482")
        pg.get_by_role("button", name="Relier les deux").click()
        pg.wait_for_timeout(600)
        verifier("rien n'est relié" in pg.locator(".voile .message.ko").inner_text() and T.sql("select count(*) from commun.liens l join vacances.eleves e on e.id = l.eleve_app_id where e.pseudo = 'Ibrahim';") == "0",
                 "ancien code : un autre code retapé ne relie rien")
        pg.locator("#code-relier").fill(i["code_affiche"].lower().replace("-", " "))
        pg.get_by_role("button", name="Relier les deux").click()
        pg.get_by_text("tes cases comptent maintenant pour ton avatar").wait_for(timeout=15000)
        t = texte(pg)
        verifier("+5 crédits pour ta case." in t and "Haut fait : Première case (+20 crédits)." in t, "relié : la case déjà faite et « Première case » sont accordées (+5, +20)")
        capture(pg, a.captures, "ancien-code-relie")
        ctx.close()

        # ── T298 : les cas de l'appareil (un second calendrier, des pseudos inventés) ──
        appareil(m, p["code_affiche"], a.captures)

        # ── T298 : toutes les pages du Calendrier, et la page de l'enseignant·e de bout en bout ──
        m_avant_base = Monde(nav, api_avant, ["quizz_nsi"])
        m_avant_base_regle = Monde(nav, api_avant, ["quizz_nsi", "vacances"])
        for monde, apres, regle, nom in ((m_avant_base, False, False, "avant-migration-sans-reglage"),
                                         (m_avant_base_regle, False, True, "avant-migration-avec-reglage"),
                                         (m0, True, False, "apres-migration-sans-reglage"),
                                         (m, True, True, "apres-migration-avec-reglage")):
            pages_vivantes(monde, nom, code_cal if apres else code_cal_avant)
            parcours_prof(monde, nom, apres, regle, a.captures, BASE if apres else BASE_AVANT)
        ERREURS_JS.extend(m_avant_base.erreurs + m_avant_base_regle.erreurs)

        # ── T298 : vacances_0004 collé, et la page avec DUREE_MAX 35 ──
        T.fichier("calendrier/supabase/0004-duree-35-jours.sql")
        m35 = Monde(nav, api, ["quizz_nsi", "vacances"], duree=35)
        duree_35(m35, a.captures)
        pages_vivantes(m35, "apres-0004-duree-35", code_cal)
        ERREURS_JS.extend(m35.erreurs)

        nav.close()

    verifier(not m.erreurs and not m0.erreurs and not ERREURS_JS, f"aucune erreur JavaScript ({(m.erreurs + m0.erreurs + ERREURS_JS)[:3]})")
    verifier(m.hotes | m0.hotes <= {"babash.github.io", "cukahpyqkljiddmimpyi.supabase.co"}, f"aucune requête vers un autre hôte ({m.hotes | m0.hotes})")
    sales = [u for u in m.adresses if re.search(r"[?&#](code|jeton|token|pseudo)=", u, re.I)]
    verifier(not sales, f"aucun code, jeton ni pseudo dans une adresse ({sales[:2]})")
    T.sql(f"drop database {BASE};", "postgres")
    T.sql(f"drop database {BASE_AVANT};", "postgres")
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
