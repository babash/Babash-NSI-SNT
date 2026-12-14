#!/usr/bin/env python3
"""La veille d'un code affiché (T402, la suite laissée le 9/12 par le Gardien T299, chemin F1), dans Chromium, sur une
base Postgres LOCALE (jamais la base réelle ; données inventées).

Tant qu'un code du Calendrier est à l'écran (« Mon compte », « Voici ton code »), la page redemande à la base, toutes
les 20 secondes environ (onglet au premier plan), si ce compte a été relié ailleurs (invariant I2) :
- relié : la session est abandonnée (I1), le code part avec elle ;
- pas relié : le code reste ;
- toute autre réponse (refus, réseau, ou rien en 10 secondes) : le code est retiré de l'écran, la session reste.
Sans le réglage « vacances », aucune demande de plus (la page de main).

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_veille.py --psql "psql -h /chemin/socket -p 54394 -U postgres" [--captures DOSSIER]
Code de retour : 0 si tout passe, 1 sinon. Rejoué sur la page d'avant T402, il échoue (le code reste à l'écran).
"""
import argparse
import json
import os
import shlex
import sys

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import test_calendrier_compte_commun as T  # noqa: E402
import test_calendrier_planque as W  # noqa: E402

BASE = "essai_t402_veille"
ECHECS = []
PERIODE = 20  # secondes, comme la page
COUPE = "**/rest/v1/rpc/cv_reprise"


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


class Eleve:
    """Un·e élève inventé·e, entré·e avec un ancien code du Calendrier non relié, dans un contexte neuf."""

    def __init__(self, m, code_cal, pseudo, branche=True):
        T.sql("delete from commun.essais;")  # base locale : le compteur d'essais par réseau
        r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo=pseudo)
        self.code, self.jeton_inscription = r["code_affiche"], r["jeton"]
        self.ctx = m.contexte(390)
        self.pg = m.page(self.ctx, "calendrier/?c=" + code_cal)
        self.reprises = []
        self.pg.on("request", lambda q: self.reprises.append(q.url) if "/rpc/cv_reprise" in q.url else None)
        self.pg.get_by_role("button", name="Entrer avec mon code du Calendrier" if branche else "J'ai déjà un code").click()
        self.pg.locator("#code").fill(self.code)
        self.pg.get_by_role("button", name="Entrer").click()
        self.pg.locator(".grille").first.wait_for(timeout=15000)
        self.branche = branche

    def session(self):
        s = self.pg.evaluate("sessionStorage.getItem('cv:session') || localStorage.getItem('cv:session')")
        return json.loads(s) if s else None

    def mon_compte(self):
        self.pg.get_by_role("button", name="Mon code et mon compte").click()
        self.pg.locator(".voile .grand-code").wait_for(timeout=15000)
        self.pg.wait_for_timeout(300)

    def voici_ton_code(self):
        """« Je l'ai noté » pas encore touché : au rechargement, la page montre « Voici ton code »."""
        p = self.session()["proprio"]
        self.pg.evaluate("([p]) => localStorage.setItem('cv:note:' + p, JSON.stringify({ v: false, exp: Date.now() + 86400000 }))", [p])
        self.pg.reload()
        self.pg.get_by_text("Voici ton code").wait_for(timeout=15000)
        self.pg.wait_for_timeout(300)

    def code_visible(self):
        return self.code in W.texte(self.pg)

    def compter(self, secondes):
        n0 = len(self.reprises)
        self.pg.wait_for_timeout(secondes * 1000)
        return len(self.reprises) - n0

    def fermer(self):
        self.ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    ap.add_argument("--captures")
    a = ap.parse_args()
    psql = shlex.split(a.psql)
    T.PSQL, T.BASE, W.BASE = psql, BASE, BASE
    T.construire(BASE)
    T.fichier("calendrier/supabase/0003-compte-commun.sql")
    p = T.anon("cv_prof_creer_espace", p_nom="Mme V.")
    jour = T.sql("select vacances.jour();")
    T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{p['code_affiche']}', 'Essai veille', '{jour}', ('{jour}'::date + 29), "
          "'{py-boucles,binaire}', 'alternance', 'jauge');")
    code_cal = T.sql("select code from vacances.calendriers;")
    api = W.serveur_api(psql, BASE)

    def capture(e, nom):
        if a.captures:
            e.pg.screenshot(path=os.path.join(a.captures, f"veille-{nom}.png"), full_page=True)

    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        m = W.Monde(nav, api, ["quizz_nsi", "vacances"])
        msans = W.Monde(nav, api, ["quizz_nsi"])

        # V1 : « Mon compte » ouvert, le compte se relie ailleurs (son code tapé à l'entrée de la planque), sans geste
        e = Eleve(m, code_cal, "Veila")
        e.mon_compte()
        jeton = e.session()["jeton"]
        verifier(e.code_visible(), "V1 préparation : « Mon compte » montre le code d'un ancien compte non relié")
        verifier(T.anon("commun_entrer", p_code=e.code, p_garde_jours=1).get("ok"), "V1 préparation : le code est relié ailleurs")
        e.pg.wait_for_timeout((PERIODE + 6) * 1000)
        capture(e, "v1-apres")
        verifier(not e.code_visible() and not e.pg.locator(".grand-code").count(),
                 f"V1 : relié ailleurs, « Mon compte » ouvert sans geste : le code a quitté l'écran en {PERIODE + 6} s au plus")
        verifier(W.stockage(e.pg) == [None, None] and not T.anon("cv_reprise", p_jeton=jeton)["ok"] and not e.pg.locator("#app .grille").count(),
                 "V1 : la session est abandonnée, en base et sur l'appareil (I1)")
        e.fermer()

        # V2 : « Voici ton code » à l'écran, le compte se relie ailleurs
        e = Eleve(m, code_cal, "Veilb")
        e.voici_ton_code()
        jeton = e.session()["jeton"]
        verifier(e.code_visible(), "V2 préparation : « Voici ton code » montre le code")
        T.anon("commun_entrer", p_code=e.code, p_garde_jours=1)
        e.pg.wait_for_timeout((PERIODE + 6) * 1000)
        verifier(not e.code_visible() and W.stockage(e.pg) == [None, None] and not T.anon("cv_reprise", p_jeton=jeton)["ok"],
                 "V2 : relié ailleurs, « Voici ton code » sans geste : le code a quitté l'écran, la session est abandonnée")
        e.fermer()

        # V3 : « Mon compte » ouvert, puis la base injoignable
        e = Eleve(m, code_cal, "Veilc")
        e.mon_compte()
        e.pg.route(COUPE, lambda r: r.abort())
        e.pg.wait_for_timeout((PERIODE + 6) * 1000)
        capture(e, "v3-reseau")
        feuille = e.pg.locator(".voile .feuille").inner_text() if e.pg.locator(".voile .feuille").count() else ""
        verifier(not e.code_visible() and "Ton code ne s'affiche pas pour l'instant (pas de réseau)" in feuille,
                 "V3 : base injoignable : le code a quitté l'écran ; « Mon compte » dit « pas de réseau »")
        verifier(e.session() is not None, "V3 : la session reste (rien n'est fermé sur une panne de réseau)")
        n = e.compter(PERIODE + 5)
        verifier(n == 0, f"V3 : le code parti, la veille s'arrête ({n} demande(s) de plus)")
        e.fermer()

        # V4 : « Mon compte » ouvert, puis la base muette (aucune réponse)
        e = Eleve(m, code_cal, "Veild")
        e.mon_compte()
        e.pg.route(COUPE, lambda r: None)
        e.pg.wait_for_timeout((PERIODE + 10 + 6) * 1000)
        verifier(not e.code_visible() and e.session() is not None,
                 f"V4 : base muette : le code a quitté l'écran en {PERIODE + 10 + 6} s au plus (20 + 10 d'attente) ; la session reste")
        e.pg.unroute(COUPE)  # les demandes restées sans réponse sont abandonnées proprement
        e.fermer()

        # V5 : « Voici ton code », puis la base injoignable
        e = Eleve(m, code_cal, "Veile")
        e.voici_ton_code()
        e.pg.route(COUPE, lambda r: r.abort())
        e.pg.wait_for_timeout((PERIODE + 6) * 1000)
        capture(e, "v5-reseau")
        corps = W.texte(e.pg)
        verifier(not e.code_visible() and "Pas de réseau pour l'instant" in corps and e.pg.get_by_role("button", name="Réessayer").count() == 1,
                 "V5 : base injoignable : « Voici ton code » laisse la place à « Pas de réseau pour l'instant », avec « Réessayer »")
        verifier(e.session() is not None, "V5 : la session reste")
        e.pg.unroute(COUPE)
        if e.pg.get_by_role("button", name="Réessayer").count():  # (sur une page sans veille, il n'y a rien à réessayer)
            e.pg.get_by_role("button", name="Réessayer").click()
            e.pg.get_by_text("Voici ton code").wait_for(timeout=15000)
        verifier(e.code_visible(), "V5 : « Réessayer », la base répond « pas relié » : le code revient")
        e.fermer()

        # V6 : « Mon compte » ouvert, puis la base refuse la session (fermée ailleurs)
        e = Eleve(m, code_cal, "Veilf")
        e.mon_compte()
        T.anon("cv_deconnexion", p_jeton=e.session()["jeton"])
        e.pg.wait_for_timeout((PERIODE + 6) * 1000)
        verifier(not e.code_visible() and not e.pg.locator(".voile").count() and e.session() is not None,
                 "V6 : la base refuse la session : « Mon compte » se ferme, le code a quitté l'écran, rien d'autre ne change ici")
        e.fermer()

        # V7 : « Mon compte » ouvert, pas relié : le code reste ; une demande toutes les 20 secondes environ
        e = Eleve(m, code_cal, "Veilg")
        e.mon_compte()
        n = e.compter(2 * PERIODE + 5)
        verifier(e.code_visible() and e.session() is not None, "V7 : pas relié : le code reste à l'écran")
        verifier(n == 2, f"V7 : {n} demande(s) en {2 * PERIODE + 5} s (2 attendues)")
        # V8 : la fenêtre fermée, plus aucune demande
        e.pg.get_by_role("button", name="Fermer").click()
        n = e.compter(PERIODE + 5)
        verifier(n == 0, f"V8 : « Mon compte » fermé : plus aucune demande ({n})")
        # V9 : onglet caché (le code n'est vu de personne) : aucune demande
        e.mon_compte()
        e.pg.evaluate("Object.defineProperty(document, 'visibilityState', { configurable: true, get: function () { return 'hidden'; } })")
        n = e.compter(PERIODE + 5)
        verifier(n == 0, f"V9 : onglet caché : aucune demande ({n})")
        e.fermer()

        # V10 : sans le réglage, la page de main : aucune demande, le code reste
        e = Eleve(msans, code_cal, "Veilh", branche=False)
        e.pg.get_by_role("button", name="Mon code et mon compte").click()
        e.pg.locator(".voile .grand-code").wait_for(timeout=15000)
        n = e.compter(2 * PERIODE + 5)
        verifier(n == 0 and e.code_visible(), f"V10 : sans le réglage, aucune demande de plus ({n}), le code reste (comme main)")
        e.fermer()

        nav.close()
        verifier(not m.erreurs and not msans.erreurs, f"aucune erreur JavaScript ({(m.erreurs + msans.erreurs)[:3]})")
    T.sql(f"drop database {BASE};", "postgres")
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
