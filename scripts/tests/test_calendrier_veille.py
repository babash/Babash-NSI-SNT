#!/usr/bin/env python3
"""La veille d'un code affiché (T402, la suite laissée le 9/12 par le Gardien T299, chemin F1), dans Chromium, sur une
base Postgres LOCALE (jamais la base réelle ; données inventées).

Tant qu'un code du Calendrier est à l'écran (« Mon compte », « Voici ton code »), la page redemande à la base, toutes
les 20 secondes environ (onglet au premier plan), si ce compte a été relié ailleurs (invariant I2) :
- relié : la session est abandonnée (I1), le code part avec elle ;
- pas relié : le code reste ;
- toute autre réponse (refus, réseau, ou rien en 10 secondes) : TOUS les codes à l'écran sont retirés ensemble (la
  page et la fenêtre), la session reste.
Sans code à l'écran, aucune demande ; sans le réglage « vacances », aucune demande de plus (la page de main).
T410 (renvoi du Gardien T407) : V11, deux codes à l'écran (« Voici ton code » et « Mon compte » par-dessus), relié
ailleurs, puis la base injoignable, muette ou qui refuse : tout part en une trentaine de secondes au plus, et la
fenêtre ne dit jamais « ne s'affiche pas » sous un code affiché ; V12, « Mon compte » ouvert sur « Voici ton code »,
base injoignable ; V13, de mauvais chiffres, base injoignable : le message « Pas de réseau », jamais « Voici ton code »
sans code, et aucune demande ensuite (la veille ne tourne pas sans code) ; V14, le compte relié à la planque depuis
« Voici ton code » : le calendrier, jamais « Voici ton code » sans code.
T419 (renvoi du Gardien T415, cas E) : V15 à V17, la base refuse par une erreur du service (503) quand un code s'ouvre
(« Mon compte » sur « Voici ton code », « Voici ton code », « Mon compte » depuis le calendrier) : aucun code, le message
avec « Réessayer », la session gardée sur l'appareil et en base (le rechargement pendant la panne aussi) ; V18, la base
répond que la session n'existe plus : fermée ici aussi, la page du lien (comme main) ; V19, la base muette quand un code
s'ouvre : le message en 10 secondes, au lieu d'attendre sans fin ; V20, le retour au premier plan, le compte relié
pendant que l'onglet était caché : la base répond, le code part tout de suite ; la base est muette, au tour suivant de
la veille (10 secondes au moins, une trentaine au plus).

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
import calendrier_reseau as R  # noqa: E402
import test_calendrier_compte_commun as T  # noqa: E402
import test_calendrier_planque as W  # noqa: E402

BASE = "essai_t402_veille"
ECHECS = []
PERIODE = 20  # secondes, comme la page
COUPE = "**/rest/v1/rpc/cv_reprise"
# T425 (suite 1 du Gardien T421) : la base « muette » tient les demandes sans y répondre ; avant de retirer la route,
# chaque demande tenue est coupée (la page la voit échouer, comme une panne de réseau) : rendue au réseau par unroute,
# elle partirait vers la vraie base
MUETTE = R.Muette(COUPE)


def retirer(pg):
    MUETTE.relacher(pg)


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def attendre(loc, ms=15000):
    """Attendre un élément sans arrêter l'essai : faux s'il ne vient pas (la vérification qui suit le dit, nommée)."""
    try:
        loc.wait_for(timeout=ms)
        return True
    except Exception:  # noqa: BLE001 (le délai de Playwright)
        return False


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

    def ou_est_le_code(self):
        """Où le code est dans la page (#app), dans la fenêtre, et si la fenêtre dit « ne s'affiche pas »."""
        return self.pg.evaluate("""(c) => ({
            app: (document.getElementById('app').textContent || '').indexOf(c) >= 0,
            fenetre: !!document.querySelector('.voile') && document.querySelector('.voile').textContent.indexOf(c) >= 0,
            pasAffiche: !!document.querySelector('.voile') && document.querySelector('.voile').textContent.indexOf("ne s'affiche pas") >= 0 })""", self.code)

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
        nav = R.lancer(pw)  # derrière le mandataire témoin : rien ne sort (T425)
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
        e.pg.route(COUPE, MUETTE)
        e.pg.wait_for_timeout((PERIODE + 10 + 6) * 1000)
        verifier(not e.code_visible() and e.session() is not None,
                 f"V4 : base muette : le code a quitté l'écran en {PERIODE + 10 + 6} s au plus (20 + 10 d'attente) ; la session reste")
        retirer(e.pg)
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
        retirer(e.pg)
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

        # V11 (T410, A1) : deux codes à l'écran, « Voici ton code » et « Mon compte » par-dessus ; le compte est relié
        # ailleurs, puis la base ne répond plus à cette page : injoignable (R), muette (M), ou qui refuse (S, 503)
        for mode in ("R", "M", "S"):
            e = Eleve(m, code_cal, "Veil" + mode.lower() + "2")
            e.voici_ton_code()
            e.mon_compte()
            o = e.ou_est_le_code()
            verifier(o["app"] and o["fenetre"], f"V11 {mode} préparation : le code est dans la page et dans la fenêtre ({o})")
            T.anon("commun_entrer", p_code=e.code, p_garde_jours=1)
            if mode == "R":
                e.pg.route(COUPE, lambda r: r.abort())
            elif mode == "M":
                e.pg.route(COUPE, MUETTE)
            else:
                e.pg.route(COUPE, lambda r: r.fulfill(status=503, body="Service Unavailable", headers={"Content-Type": "text/plain", "Access-Control-Allow-Origin": "*"}))
            fin, faux, t = None, [], 0
            while t <= 45:
                o = e.ou_est_le_code()
                if o["pasAffiche"] and (o["app"] or o["fenetre"]):
                    faux.append(t)
                if not o["app"] and not o["fenetre"]:
                    fin = t
                    break
                e.pg.wait_for_timeout(1000)
                t += 1
            if mode == "R":
                capture(e, "v11-deux-codes-reseau")
            verifier(fin is not None and fin <= PERIODE + 10 + 3,
                     f"V11 {mode} : les deux codes ont quitté l'écran ensemble, en {fin} s (I2 : une trentaine de secondes au plus)")
            verifier(not faux, f"V11 {mode} : la fenêtre ne dit jamais « ne s'affiche pas » sous un code affiché ({faux})")
            verifier(not e.pg.locator(".voile").count() and e.pg.get_by_role("button", name="Réessayer").count() == 1 and e.session() is not None,
                     f"V11 {mode} : la fenêtre est fermée, la page dit le message avec « Réessayer » (atteignable), la session reste")
            retirer(e.pg)
            e.fermer()

        # V12 (T410, A1) : « Voici ton code », la base injoignable, puis « Mon compte » : la page ne garde pas son code
        e = Eleve(m, code_cal, "Veili")
        e.voici_ton_code()
        e.pg.route(COUPE, lambda r: r.abort())
        e.pg.get_by_role("button", name="Mon code et mon compte").click()
        e.pg.locator(".voile").wait_for(timeout=15000)
        e.pg.wait_for_timeout(500)
        o = e.ou_est_le_code()
        capture(e, "v12-mon-compte-sans-reseau")
        verifier(not o["app"] and not o["fenetre"] and o["pasAffiche"] and "Pas de réseau pour l'instant" in e.pg.locator("#app").inner_text(),
                 f"V12 : « Mon compte » sans réseau sur « Voici ton code » : plus aucun code, ni dans la page ni dans la fenêtre ({o})")
        retirer(e.pg)
        e.fermer()

        # V13 (T410, A2 et A3) : « Voici ton code », la base injoignable, de mauvais chiffres
        e = Eleve(m, code_cal, "Veilj")
        e.voici_ton_code()
        e.pg.route(COUPE, lambda r: r.abort())
        e.pg.locator("#chiffres").fill("111" if not e.code.endswith("111") else "222")
        e.pg.get_by_role("button", name="Je l'ai noté").click()
        attendre(e.pg.get_by_text("Pas de réseau pour l'instant"))
        e.pg.wait_for_timeout(500)
        capture(e, "v13-mauvais-chiffres-sans-reseau")
        corps = W.texte(e.pg)
        verifier("Voici ton code" not in corps and "Ce ne sont pas les bons chiffres" not in corps and not e.pg.locator(".grand-code").count()
                 and e.pg.get_by_role("button", name="Réessayer").count() == 1,
                 "V13 : mauvais chiffres sans réseau : « Pas de réseau pour l'instant », avec « Réessayer » ; jamais « Voici ton code » sans code")
        retirer(e.pg)
        n = e.compter(2 * PERIODE + 5)
        verifier(n == 0, f"V13 : aucun code à l'écran, la base revenue : aucune demande en {2 * PERIODE + 5} s ({n})")
        if e.pg.get_by_role("button", name="Réessayer").count():
            e.pg.get_by_role("button", name="Réessayer").click()
            attendre(e.pg.get_by_text("Voici ton code"))
        verifier(e.code_visible(), "V13 : « Réessayer », la base répond « pas relié » : « Voici ton code » revient, avec le code")
        e.fermer()

        # V14 (T410, A3) : relier à sa planque depuis « Voici ton code » (« Mon compte », « Relier à ma planque », la
        # planque, le retour) : relié ici, le code ne se montre plus ; le calendrier, jamais « Voici ton code » vide
        e = Eleve(m, code_cal, "Veilk")
        e.voici_ton_code()
        A = T.anon("commun_creer", p_pseudo="Maya", p_garde_jours=1)
        e.pg.evaluate("""([j]) => {
            const s = JSON.parse(sessionStorage.getItem('cv:session') || localStorage.getItem('cv:session'));
            sessionStorage.setItem('cv:relier', JSON.stringify(CV.portier.intention(s, Date.now(), 15 * 60000)));
            sessionStorage.setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'Maya', appareil: false }));
        }""", [A["jeton"]])
        e.pg.reload()
        e.pg.locator("#code-relier").wait_for(timeout=15000)
        e.pg.locator("#code-relier").fill(e.code)
        e.pg.get_by_role("button", name="Relier les deux").click()
        attendre(e.pg.locator(".grille").first)
        e.pg.wait_for_timeout(500)
        capture(e, "v14-relie-depuis-voici-ton-code")
        corps = W.texte(e.pg)
        verifier("Voici ton code" not in corps and e.pg.locator("#app .grille").count() > 0 and not e.code_visible() and e.session()["relie"] is True,
                 "V14 : relié à sa planque depuis « Voici ton code » : le calendrier, sans code (I2), jamais « Voici ton code » vide")
        e.fermer()

        # T419 (Gardien T415, cas E) : la base REFUSE par une erreur du service (503) au moment où un code s'ouvre. Comme la
        # veille : aucun code à l'écran, le message avec « Réessayer », la session gardée (sur l'appareil et en base)
        def refus503(texte_seul=True):
            return lambda r: r.fulfill(status=503, body="Service Unavailable" if texte_seul else '{"message":"indisponible"}',
                                       headers={"Content-Type": "text/plain" if texte_seul else "application/json", "Access-Control-Allow-Origin": "*"})

        def apres_refus(e, nom, jeton, message):
            o = e.ou_est_le_code()
            corps = W.texte(e.pg)
            verifier(not o["app"] and not o["fenetre"] and not e.pg.locator(".voile").count() and not e.pg.locator(".grand-code").count(),
                     f"{nom} : aucun code à l'écran, aucune fenêtre ({o})")
            verifier(message in corps and e.pg.get_by_role("button", name="Réessayer").count() == 1 and "Voici ton code" not in corps,
                     f"{nom} : la page dit « {message} », avec « Réessayer » (jamais « Voici ton code » sans code)")
            verifier(e.session() is not None and e.session()["jeton"] == jeton and T.anon("cv_reprise", p_jeton=jeton)["ok"],
                     f"{nom} : la session reste, sur l'appareil et en base")

        # V15 : « Voici ton code », la base refuse (503, réponse illisible), puis « Mon compte » (le cas E du Gardien)
        e = Eleve(m, code_cal, "Veill")
        e.voici_ton_code()
        jeton = e.session()["jeton"]
        e.pg.route(COUPE, refus503())
        e.pg.get_by_role("button", name="Mon code et mon compte").click()
        attendre(e.pg.get_by_text("Réponse illisible (503)."))
        e.pg.wait_for_timeout(500)
        capture(e, "v15-refus-mon-compte-sur-voici")
        apres_refus(e, "V15 (E) « Mon compte » sur « Voici ton code », la base refuse", jeton, "Réponse illisible (503).")
        # le rechargement pendant la panne ne ferme pas la session non plus (sinon « Réessayer » perdrait le code)
        e.pg.reload()
        attendre(e.pg.get_by_text("Réponse illisible (503)."))
        e.pg.wait_for_timeout(500)
        apres_refus(e, "V15 rechargement pendant la panne", jeton, "Réponse illisible (503).")
        retirer(e.pg)
        if e.pg.get_by_role("button", name="Réessayer").count():  # (sur la page d'avant T419, il n'y en a pas : l'essai va au bout)
            e.pg.get_by_role("button", name="Réessayer").click()
            attendre(e.pg.get_by_text("Voici ton code"))
        verifier(e.code_visible(), "V15 : la base revenue, « Réessayer » : « Voici ton code » revient, avec le code (rien n'est perdu)")
        e.fermer()

        # V16 : « Voici ton code » qui s'ouvre de nouveau (de mauvais chiffres), la base refuse (503, réponse JSON)
        e = Eleve(m, code_cal, "Veilm")
        e.voici_ton_code()
        jeton = e.session()["jeton"]
        e.pg.route(COUPE, refus503(False))
        e.pg.locator("#chiffres").fill("111" if not e.code.endswith("111") else "222")
        e.pg.get_by_role("button", name="Je l'ai noté").click()
        attendre(e.pg.get_by_text("La base a refusé la demande (503)."))
        e.pg.wait_for_timeout(500)
        capture(e, "v16-refus-voici-ton-code")
        apres_refus(e, "V16 (E) « Voici ton code » s'ouvre, la base refuse", jeton, "La base a refusé la demande (503). Réessayer dans un moment.")
        retirer(e.pg)
        e.fermer()

        # V17 : « Mon compte » ouvert depuis le calendrier (aucun code à l'écran), la base refuse : pas de fenêtre qui dirait
        # « pas de réseau » (ce serait faux) ; le message de la base, avec « Réessayer » ; la session reste
        e = Eleve(m, code_cal, "Veiln")
        jeton = e.session()["jeton"]
        e.pg.route(COUPE, refus503())
        e.pg.get_by_role("button", name="Mon code et mon compte").click()
        attendre(e.pg.get_by_text("Réponse illisible (503)."))
        e.pg.wait_for_timeout(500)
        capture(e, "v17-refus-mon-compte")
        apres_refus(e, "V17 « Mon compte » depuis le calendrier, la base refuse", jeton, "Réponse illisible (503).")
        retirer(e.pg)
        e.fermer()

        # V18 : la base RÉPOND que la session n'existe plus (fermée ailleurs) à l'ouverture de « Mon compte » sur « Voici ton
        # code » : comme main, la session est fermée ici aussi, la page repart du début (la page du lien), sans code
        e = Eleve(m, code_cal, "Veilo")
        e.voici_ton_code()
        T.anon("cv_deconnexion", p_jeton=e.session()["jeton"])
        e.pg.get_by_role("button", name="Mon code et mon compte").click()
        attendre(e.pg.get_by_role("button", name="Entrer avec mon code du Calendrier"))
        e.pg.wait_for_timeout(500)
        verifier(not e.code_visible() and e.session() is None and W.stockage(e.pg) == [None, None]
                 and e.pg.get_by_role("button", name="Entrer avec mon code du Calendrier").count() == 1,
                 "V18 : la base dit que la session n'existe plus : fermée ici aussi, la page du lien, sans code (comme main)")
        e.fermer()

        # V19 : la base MUETTE à l'ouverture d'un code : on n'attend plus sans fin. « Mon compte » depuis le calendrier :
        # en 10 secondes, la fenêtre sans code (« pas de réseau ») ; « Voici ton code » (mauvais chiffres) : en 10 secondes,
        # « Pas de réseau pour l'instant », avec « Réessayer » ; la session reste
        e = Eleve(m, code_cal, "Veilp")
        e.pg.route(COUPE, MUETTE)
        e.pg.get_by_role("button", name="Mon code et mon compte").click()
        vu = attendre(e.pg.get_by_text("Ton code ne s'affiche pas pour l'instant (pas de réseau)"), 13000)
        verifier(vu and not e.code_visible() and e.session() is not None,
                 "V19 « Mon compte », base muette : en 13 s au plus, « Ton code ne s'affiche pas pour l'instant (pas de réseau) », la session reste")
        retirer(e.pg)
        e.fermer()
        e = Eleve(m, code_cal, "Veilq")
        e.voici_ton_code()
        e.pg.route(COUPE, MUETTE)
        e.pg.locator("#chiffres").fill("111" if not e.code.endswith("111") else "222")
        e.pg.get_by_role("button", name="Je l'ai noté").click()
        vu = attendre(e.pg.get_by_text("Pas de réseau pour l'instant"), 13000)
        verifier(vu and not e.code_visible() and e.pg.get_by_role("button", name="Réessayer").count() == 1 and e.session() is not None,
                 "V19 « Voici ton code », base muette : en 13 s au plus, « Pas de réseau pour l'instant », avec « Réessayer », la session reste")
        retirer(e.pg)
        e.fermer()

        # V20 : le retour au premier plan. « Mon compte » ouvert, onglet caché 30 s (aucune demande), le compte relié
        # ailleurs pendant ce temps ; au retour : (a) la base répond : le code part tout de suite (I1) ; (b) la base est
        # muette : la page ne le voit qu'au tour suivant de la veille, le code part en une trentaine de secondes au plus
        cacher = ("Object.defineProperty(document, 'visibilityState', { configurable: true, get: function () { return 'hidden'; } });"
                  "document.dispatchEvent(new Event('visibilitychange'));")
        montrer = ("Object.defineProperty(document, 'visibilityState', { configurable: true, get: function () { return 'visible'; } });"
                   "document.dispatchEvent(new Event('visibilitychange'));")
        for mode in ("a", "b"):
            e = Eleve(m, code_cal, "Veilr" + mode)
            e.mon_compte()
            e.pg.evaluate(cacher)
            T.anon("commun_entrer", p_code=e.code, p_garde_jours=1)
            n = e.compter(PERIODE + 10)
            verifier(n == 0 and e.code_visible(), f"V20 {mode} : onglet caché {PERIODE + 10} s : aucune demande ({n}), le code reste dans la page cachée")
            if mode == "b":
                e.pg.route(COUPE, MUETTE)
            e.pg.evaluate(montrer)
            fin, t = None, 0.0
            while t <= 45:
                o = e.ou_est_le_code()
                if not o["app"] and not o["fenetre"]:
                    fin = t
                    break
                e.pg.wait_for_timeout(500)
                t += 0.5
            if mode == "a":
                verifier(fin is not None and fin <= 3 and e.session() is None,
                         f"V20 a : au retour, la base dit « relié » : le code part tout de suite ({fin} s), la session est abandonnée (I1)")
            else:
                verifier(fin is not None and fin >= 9 and fin <= PERIODE + 10 + 3 and e.session() is not None,
                         f"V20 b : au retour, la base muette : le code ne part pas tout de suite, mais au tour suivant de la veille, en {fin} s (10 au moins, une trentaine au plus), la session reste")
                retirer(e.pg)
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
    R.bilan(verifier)  # T425 : aucune demande vers la vraie base ni le vrai site
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
