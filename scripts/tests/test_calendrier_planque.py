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
ECHECS = []
LARGEURS = (320, 768, 1440)


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def serveur_api(psql):
    spec = importlib.util.spec_from_file_location("serveur_essai", os.path.join(RACINE, "scripts", "calendrier_serveur_essai.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.PSQL = psql + ["-d", BASE]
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
        verifier("+25 crédits pour ton avatar." in t and "Haut fait : Première case." in t and "La case-surprise : à toi" in t,
                 "fin de partie : « +25 crédits » (5 pour la case, 20 pour le haut fait), le haut fait et l'objet, annoncés par la base")
        capture(pg, a.captures, "apres-fin-gains")
        # rejouer la même case : rien de plus
        pg.get_by_role("button", name="Retour au calendrier").click()
        pg.locator(".grille [data-act=case]").first.click()
        pg.locator("[data-act=jouer][data-niv='1']").click()
        jouer_case(pg)
        pg.get_by_text("Résultat enregistré.").wait_for(timeout=15000)
        verifier("crédits pour ton avatar" not in texte(pg), "rejouer la même case : rien de plus annoncé")
        solde = T.anon("cv_reprise", p_jeton=json.loads(pg.evaluate("localStorage.getItem('cv:session')"))["jeton"])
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
        verifier("Tu es entré·e avec le code de ta planque." in t and "Me déconnecter" in t and "Ta planque (avatar, crédits, hauts faits) reste" in t,
                 "« Mon compte » : la planque, « Me déconnecter », et ce qu'efface « Effacer mes données du Calendrier »")
        capture(pg, a.captures, "apres-compte")
        pg.get_by_role("button", name="Me déconnecter (ce n'est pas moi)").click()
        pg.get_by_text("Aller à ma planque").first.wait_for(timeout=15000)
        verifier(pg.evaluate("localStorage.getItem('cv:session')") is None and pg.evaluate("sessionStorage.getItem('compte-commun:session')") is None,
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
        pg.get_by_text("n'est pas relié à ta planque").wait_for(timeout=15000)
        pg.get_by_role("button", name="Relier à ma planque").click()
        pg.get_by_text("Relier à la planque de Ibrahim B").wait_for(timeout=15000)
        pg.get_by_role("button", name="Oui, relier").click()
        pg.get_by_text("tes cases comptent maintenant pour ton avatar").wait_for(timeout=15000)
        t = texte(pg)
        verifier("+25 crédits pour ton avatar." in t and "Haut fait : Première case." in t, "relié : la case déjà faite et « Première case » sont accordées (+25)")
        capture(pg, a.captures, "ancien-code-relie")
        ctx.close()

        nav.close()

    verifier(not m.erreurs and not m0.erreurs, f"aucune erreur JavaScript ({(m.erreurs + m0.erreurs)[:3]})")
    verifier(m.hotes | m0.hotes <= {"babash.github.io", "cukahpyqkljiddmimpyi.supabase.co"}, f"aucune requête vers un autre hôte ({m.hotes | m0.hotes})")
    sales = [u for u in m.adresses if re.search(r"[?&#](code|jeton|token|pseudo)=", u, re.I)]
    verifier(not sales, f"aucun code, jeton ni pseudo dans une adresse ({sales[:2]})")
    T.sql(f"drop database {BASE};", "postgres")
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
