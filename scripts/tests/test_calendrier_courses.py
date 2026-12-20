#!/usr/bin/env python3
"""Deux défauts de la page élève du Calendrier trouvés par le diagnostic de T402 (réglage « vacances »), dans Chromium,
sur une base Postgres LOCALE (jamais la base réelle ; données inventées).

C1. La question « Relier … ? » est ouverte (intention de relier, une planque ouverte) ; l'onglet revient au premier plan :
    la page abandonne la session du code (I1) et propose « Continuer en tant que … ? ». Le premier clic sur « Oui, c'est
    moi » doit ouvrir le calendrier (avant T402, il était perdu : la question restait marquée ouverte).
C2. L'avatar de la planque se lit après le dessin du calendrier ; si la planque change pendant cette lecture, l'avatar de
    l'ancienne ne doit être ni dessiné ni gardé pour la nouvelle (I1).

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_courses.py --psql "psql -h /chemin/socket -p 54394 -U postgres"
Code de retour : 0 si tout passe, 1 sinon. Rejoué sur la page d'avant T402, il échoue (C1 et C2).
"""
import argparse
import os
import shlex
import sys

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calendrier_reseau as R  # noqa: E402
import test_calendrier_compte_commun as T  # noqa: E402
import test_calendrier_planque as W  # noqa: E402
import test_calendrier_invariants as I  # noqa: E402

BASE = "essai_t402_courses"
ECHECS = []
RETARD = """(() => { const f = window.fetch; window.fetch = function (u, o) {
  if (String(u).indexOf('/rpc/commun_reprise') >= 0 && window.__retarder) {
    window.__retarder = false;
    return new Promise(r => setTimeout(r, 5000)).then(() => f(u, o)).then(rep => rep.clone().json().then(j => {
      if (j && j.fiche && j.fiche.avatar) j.fiche.avatar.__essai = 'ancienne';
      return new Response(JSON.stringify(j), { status: rep.status, headers: { 'Content-Type': 'application/json' } });
    }));
  }
  return f(u, o); }; })();"""
ESPION = """() => { const d = CompteCommun.dessinerAvatar; window.__dessins = [];
  CompteCommun.dessinerAvatar = function (z, av) { window.__dessins.push((av && av.__essai) || 'autre'); return d.apply(this, arguments); }; }"""


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    a = ap.parse_args()
    psql = shlex.split(a.psql)
    T.PSQL, T.BASE, W.BASE = psql, BASE, BASE
    T.construire(BASE)
    T.fichier("calendrier/supabase/0003-compte-commun.sql")
    p = T.anon("cv_prof_creer_espace", p_nom="Mme C.")
    jour = T.sql("select vacances.jour();")
    T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{p['code_affiche']}', 'Essai courses', '{jour}', ('{jour}'::date + 29), "
          "'{py-boucles,binaire}', 'alternance', 'jauge');")
    code_cal = T.sql("select code from vacances.calendriers;")
    api = W.serveur_api(psql, BASE)

    with sync_playwright() as pw:
        nav = R.lancer(pw)  # derrière le mandataire témoin : rien ne sort (T425)
        m = W.Monde(nav, api, ["quizz_nsi", "vacances"])

        # C1 : la question ouverte, puis le retour au premier plan, puis « Oui, c'est moi »
        T.sql("delete from commun.essais;")
        B = T.anon("commun_creer", p_pseudo="Bao", p_garde_jours=1)
        r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Ines")
        sB = {"jeton": B["jeton"], "jusqu": "2099-01-01T00:00:00.000Z", "pseudo": "Bao", "appareil": False}
        sess = {"jeton": r["jeton"], "pseudo": "Ines", "code": r["code_affiche"], "proprio": I.empreinte(r["code_affiche"]), "garder": False,
                "planque": False, "relie": False, "expire": 4102444800000, "onglet": True}
        intention = {"proprio": sess["proprio"], "jeton": I.empreinte(r["jeton"]), "exp": 4102444800000}
        ctx = m.contexte(390)
        pg = m.page(ctx, "calendrier/")
        pg.wait_for_timeout(300)
        I.poser(pg, "compte-commun:session", sB, "cv:session", sess, intention)
        pg.goto(W.SITE + "calendrier/?c=" + code_cal)
        pg.locator("#code-relier").wait_for(timeout=15000)
        verifier(True, "C1 préparation : la question « Relier … ? » est ouverte")
        pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        pg.get_by_text("Continuer en tant que Bao").wait_for(timeout=15000)
        pg.get_by_role("button", name="Oui, c'est moi").click()
        try:
            pg.locator(".grille").first.wait_for(timeout=10000)
            ouvert = True
        except Exception:
            ouvert = False
        verifier(ouvert and "Ines" not in pg.locator("#app").inner_text(),
                 "C1 : après l'abandon au retour au premier plan, le premier « Oui, c'est moi » ouvre le calendrier de Bao")
        ctx.close()

        # C2 : la planque change pendant la lecture de l'avatar
        T.sql("delete from commun.essais;")
        A = T.anon("commun_creer", p_pseudo="Pia", p_garde_jours=30)
        B = T.anon("commun_creer", p_pseudo="Bilal", p_garde_jours=30)
        ctx = m.contexte(390)
        ctx.add_init_script(RETARD)
        pu = m.page(ctx, "eleve/")
        pu.evaluate("([j]) => localStorage.setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'Pia', appareil: true }))", [A["jeton"]])
        pt = m.page(ctx, "calendrier/?c=" + code_cal)
        pt.get_by_text("Continuer en tant que Pia").wait_for(timeout=15000)
        pt.evaluate(ESPION)
        pt.evaluate("window.__retarder = true")
        pt.get_by_role("button", name="Oui, c'est moi").click()
        pt.locator(".grille").first.wait_for(timeout=15000)
        # pendant que l'avatar de Pia se lit (5 secondes), la planque de Bilal s'ouvre dans l'autre onglet
        pu.evaluate("([j]) => localStorage.setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'Bilal', appareil: true }))", [B["jeton"]])
        pt.get_by_text("Continuer en tant que Bilal").wait_for(timeout=15000)
        pt.get_by_role("button", name="Oui, c'est moi").click()
        pt.locator(".grille").first.wait_for(timeout=15000)
        pt.wait_for_timeout(7000)
        dessins = pt.evaluate("window.__dessins")
        verifier("ancienne" not in dessins and dessins[-1:] == ["autre"],
                 f"C2 : la planque change pendant la lecture de l'avatar : celui de l'ancienne n'est pas dessiné sur la nouvelle ({dessins})")
        ctx.close()

        nav.close()
        verifier(not m.erreurs, f"aucune erreur JavaScript ({m.erreurs[:3]})")
    T.sql(f"drop database {BASE};", "postgres")
    R.bilan(verifier)  # T425 : aucune demande vers la vraie base ni le vrai site
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
