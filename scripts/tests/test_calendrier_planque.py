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
    def __init__(self, nav, api, code_dans):
        self.nav, self.api, self.erreurs, self.hotes, self.adresses = nav, api, [], set(), []
        r = open(os.path.join(RACINE, "reglages.js"), encoding="utf-8").read()
        self.reglages = re.sub(r"COMPTE_COMMUN_CODE_DANS:\s*\[[^\]]*\]", "COMPTE_COMMUN_CODE_DANS: " + json.dumps(code_dans), r)

    def contexte(self, largeur=390, theme="light"):
        ctx = self.nav.new_context(viewport={"width": largeur, "height": 860}, color_scheme=theme)

        def site(route):
            chemin = urllib.parse.urlsplit(route.request.url).path[len("/Babash-NSI-SNT/"):]
            if chemin.endswith("reglages.js"):
                return route.fulfill(status=200, body=self.reglages, headers={"Content-Type": "application/javascript"})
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
    pg.locator(".grille").first.wait_for(timeout=15000)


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
    pn.locator(".grille").first.wait_for(timeout=15000)
    pn.get_by_role("button", name="Mon code et mon compte").click()
    verifier("Tu es connecté·e dans cet onglet seulement." in texte(pn), "A. « Mon compte » : « Tu es connecté·e dans cet onglet seulement. » (vrai)")
    capture(pn, cap, "appareil-a-compte-onglet")
    pn.keyboard.press("Escape")
    # B. un autre onglet du même navigateur : rien de Nina
    p2 = m.page(ctx, "calendrier/?c=" + code)
    p2.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
    verifier("Nina" not in texte(p2) and not p2.locator(".grille").count(), "B. un autre onglet : ni la planque ni le calendrier de Nina")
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
    ps.locator(".grille").first.wait_for(timeout=15000)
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
    p2.locator(".grille").first.wait_for(timeout=15000)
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
    verifier("Ilyas" not in texte(pi) and not pi.locator(".grille").count() and stockage(pi) == [None, None],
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
    po.locator(".grille").first.wait_for(timeout=15000)
    po.goto(SITE + "calendrier/?c=" + code)
    po.locator(".grille").first.wait_for(timeout=15000)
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
    pg.locator(".grille").first.wait_for(timeout=15000)
    pg.get_by_role("button", name="Mon code et mon compte").click()
    pg.get_by_role("button", name="Me déconnecter (ce n'est pas moi)").click()
    pg.get_by_role("button", name="Jouer sans compte").wait_for(timeout=15000)
    verifier(stockage(pg) == [None, None] and pg.evaluate("localStorage.getItem('compte-commun:session')") is None,
             "G. « Me déconnecter » ferme le Calendrier et la planque de Rayan")
    avant = T.sql("select (select count(*) from vacances.resultats) || '|' || (select count(*) from commun.xp_journal);")
    pg.get_by_role("button", name="Jouer sans compte").click()
    pg.get_by_text("Tu joues sans compte").wait_for(timeout=15000)
    pg.locator(".a-faire [data-act=case]").first.click()
    pg.locator("[data-act=jouer][data-niv='1']").click()
    jouer_case(pg)
    apres = T.sql("select (select count(*) from vacances.resultats) || '|' || (select count(*) from commun.xp_journal);")
    verifier(avant == apres and credits(rayan) == "0", f"G. « Jouer sans compte » ensuite : rien en base ({avant} → {apres}), rien pour Rayan ({credits(rayan)})")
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
    pg.get_by_role("button", name="← Mes calendriers").click()
    pg.locator("[data-act=voir]").first.click()
    pg.locator("table.suivi").wait_for(timeout=15000)
    t = texte(pg)
    verifier("Anis" in t and (("sa planque" in t) == apres), f"{nom} : le tableau ({'« sa planque » pour un compte né de la planque' if apres else 'les codes'})")
    if apres:
        verifier("Deux lignes portent le même pseudo" in t and pg.locator("tbody tr", has_text="Léa").count() == 2,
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
    verifier(("Si ce code est relié à sa planque" in f) == regle, f"{nom} : « gérer » un ancien code {'dit' if regle else 'ne dit pas'} que le nouveau code ouvrira la planque s'il est relié")
    capture(pg, cap, f"prof-{nom}-gerer-ancien-code")
    pg.get_by_role("button", name="Nouveau code (code perdu ou divulgué)").click()
    pg.locator("#msg-eleve .message.ok").wait_for(timeout=15000)
    q = dialogues[-1]
    verifier(q.startswith("Donner un nouveau code à Anis ? L'ancien ne marchera plus ; les résultats restent.") and (("ouvrira aussi" in q) == regle),
             f"{nom} : la question de « Nouveau code » (ancien code) : {q[:140]}")
    nouveau = pg.locator("#msg-eleve .message.ok").inner_text().split(":")[-1].strip()
    verifier(T.anon_base(base, "cv_connexion", p_code=nouveau)["ok"] and not T.anon_base(base, "cv_connexion", p_code=anis["code_affiche"])["ok"],
             f"{nom} : le nouveau code marche, l'ancien ne marche plus")
    pg.keyboard.press("Escape")
    if apres:
        pg.locator("tbody tr", has_text="sa planque").first.locator("[data-act=eleve]").click()
        f = pg.locator(".feuille").inner_text()
        verifier("sans code du Calendrier" in f and "Ce code ouvrira aussi sa planque" in f, f"{nom} : « gérer » un compte né de la planque le dit : un code donné ouvrira aussi sa planque")
        capture(pg, cap, f"prof-{nom}-gerer-planque")
        pg.get_by_role("button", name="Nouveau code (code perdu ou divulgué)").click()
        pg.locator("#msg-eleve .message.ok").wait_for(timeout=15000)
        q = dialogues[-1]
        verifier("Ce code ouvrira aussi sa planque" in q and "Le code de sa planque marche toujours" in q, f"{nom} : la question le dit aussi : {q[:120]}")
        m_ok = pg.locator("#msg-eleve .message.ok").inner_text()
        nouveau = m_ok.split(":")[-1].split(".")[0].strip()
        r = T.anon("commun_entrer", p_code=nouveau, p_garde_jours=1)
        verifier("Il ouvre aussi sa planque." in m_ok and r.get("ok") and r.get("fiche", {}).get("pseudo") == "Léa",
                 f"{nom} : vrai : ce code ouvre la planque de Léa (risque accepté le 8/12, et dit)")
        capture(pg, cap, f"prof-{nom}-nouveau-code-planque")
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
        m0 = Monde(nav, api, [])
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
        m = Monde(nav, api, ["vacances"])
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
        pg.get_by_text("Relier à la planque de Ibrahim B").wait_for(timeout=15000)
        verifier(True, "ancien code : au retour de la planque, la proposition « Relier à la planque de … ? » s'ouvre seule (promis avant d'y aller)")
        pg.get_by_role("button", name="Oui, relier").click()
        pg.get_by_text("tes cases comptent maintenant pour ton avatar").wait_for(timeout=15000)
        t = texte(pg)
        verifier("+5 crédits pour ta case." in t and "Haut fait : Première case (+20 crédits)." in t, "relié : la case déjà faite et « Première case » sont accordées (+5, +20)")
        capture(pg, a.captures, "ancien-code-relie")
        ctx.close()

        # ── T298 : les cas de l'appareil (un second calendrier, des pseudos inventés) ──
        appareil(m, p["code_affiche"], a.captures)

        # ── T298 : toutes les pages du Calendrier, et la page de l'enseignant·e de bout en bout ──
        m_avant_base = Monde(nav, api_avant, [])
        m_avant_base_regle = Monde(nav, api_avant, ["vacances"])
        for monde, apres, regle, nom in ((m_avant_base, False, False, "avant-migration-sans-reglage"),
                                         (m_avant_base_regle, False, True, "avant-migration-avec-reglage"),
                                         (m0, True, False, "apres-migration-sans-reglage"),
                                         (m, True, True, "apres-migration-avec-reglage")):
            pages_vivantes(monde, nom, code_cal if apres else code_cal_avant)
            parcours_prof(monde, nom, apres, regle, a.captures, BASE if apres else BASE_AVANT)
        ERREURS_JS.extend(m_avant_base.erreurs + m_avant_base_regle.erreurs)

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
