#!/usr/bin/env python3
"""Partie B de scripts/tests/test_calendrier_carte.py (T426) : la carte sur une base Postgres LOCALE, construite comme
la réelle (scripts/tests/test_calendrier_compte_commun.py), avec des données inventées. Jamais la base réelle.

Quatre états de la base : avant vacances_0003 (aujourd'hui), après 0003, après 0004, après les deux. Dans chacun, un·e
élève inventé·e (un code du Calendrier ; après 0003 et avec le réglage « vacances », sa planque) ouvre un calendrier
inventé, voit la carte (l'Esprit en capuche, ou l'avatar de sa planque), joue la case du jour avec le vrai moteur des
mini-jeux, revient : la balise du jour est rallumée, l'avatar y a marché (état « marche »), et la page n'a demandé à la
base rien de plus que la page d'avant pour dessiner la carte. Lancé par test_calendrier_carte.py --psql "…".
"""
import json
import os
import shlex
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calendrier_simule as S  # noqa: E402
import test_calendrier_compte_commun as T  # noqa: E402
import test_calendrier_planque as W  # noqa: E402
from test_calendrier_carte import ESPION, LECTURE, GEOMETRIE  # noqa: E402

BASE = "essai_t426_carte"


def preparer_base(etape):
    """La base de l'essai, à l'image de la réelle, puis 0003 et/ou 0004 ; un espace et un calendrier inventés."""
    T.BASE = BASE
    T.construire(BASE)
    if "0003" in etape:
        T.fichier("calendrier/supabase/0003-compte-commun.sql")
    if "0004" in etape:
        T.fichier("calendrier/supabase/0004-duree-35-jours.sql")
    jours = 35 if "0004" in etape else 30
    p = T.anon("cv_prof_creer_espace", p_nom="Mme Essai")
    jour = T.sql("select vacances.jour();")
    r = T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{p['code_affiche']}', 'Essai carte', '{jour}', ('{jour}'::date + {jours - 1}), "
              "'{py-boucles,binaire,py-conditions}', 'alternance', 'jauge')::text;")
    rep = json.loads(r.splitlines()[-1])
    assert rep.get("ok"), rep
    # la base locale seulement : le calendrier avancé de 4 jours (il a commencé il y a 4 jours ; la cinquième case est
    # celle du jour), ce que la page de l'enseignant·e ne permet pas (« aujourd'hui au plus tôt »)
    T.sql("update vacances.cases set jour = jour - 4 where calendrier_id = (select id from vacances.calendriers where nom = 'Essai carte');"
          "update vacances.calendriers set debut = debut - 4, fin = fin - 4 where nom = 'Essai carte';")
    code_cal = T.sql("select code from vacances.calendriers where nom = 'Essai carte';")
    return code_cal, jours


def partie_b(nav, psql, verifier, cap):
    psql = shlex.split(psql)
    T.PSQL = psql
    for etape in ("avant", "0003", "0004", "0003+0004"):
        print(f"\n── B. Base locale : {etape}")
        code_cal, jours = preparer_base(etape)
        api = W.serveur_api(psql, BASE)
        planque = "0003" in etape
        sim = S.Simulation(code_dans=("quizz_nsi", "vacances") if planque else ("quizz_nsi",))
        sim.relai = api
        T.sql("delete from commun.essais;")
        if planque:
            c = T.anon("commun_creer", p_pseudo="Ilyan", p_garde_jours=1)
            init = ESPION + ("(() => { if (sessionStorage.getItem('essai:b')) return; sessionStorage.setItem('essai:b', '1');"
                             " sessionStorage.setItem('compte-commun:session', JSON.stringify({ jeton: %s, jusqu: new Date(Date.now() + 864e5).toISOString(), pseudo: 'Ilyan', appareil: false })); })();") % json.dumps(c["jeton"])
        else:
            init = ESPION
        largeur = 320 if etape in ("avant", "0003+0004") else 768   # de vraies données à 320 px, et sur tablette
        ctx = sim.contexte(nav, largeur=largeur, init=init)
        pg = sim.page(ctx, "calendrier/?c=" + code_cal)
        if planque:
            pg.get_by_role("button", name="Oui, c'est moi").click(timeout=15000)
        else:
            r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Sacha")
            pg.get_by_role("button", name="J'ai déjà un code").click(timeout=15000)
            pg.locator("#code").fill(r["code_affiche"])
            pg.get_by_role("button", name="Entrer").click()
        pg.locator("#carte button.route-balise").first.wait_for(timeout=20000)
        pg.wait_for_function("() => !!document.querySelector('#carte .route-avatar svg')", timeout=15000)
        n_cases = pg.locator("#carte button.route-balise").count()
        verifier(n_cases == jours, f"{etape} : la carte a {n_cases} balises, une par jour ({jours} jours)")
        lignee = pg.evaluate("window.__creations.slice(-1)[0].lignee")
        verifier(lignee == ("humain" if planque else "esprit") or (planque and lignee != "esprit"),
                 f"{etape} : l'avatar est {'celui de la planque' if planque else 'l’Esprit en capuche'} ({lignee})")
        lu = pg.evaluate(LECTURE)
        verifier(lu["ici"] == ["Départ de la route : tu es ici."], f"{etape} : au départ, l'avatar est sur le départ ({lu['ici']})")
        verifier(not pg.evaluate(GEOMETRIE), f"{etape} ({largeur} px) : rien ne se recouvre, rien ne déborde")
        t = pg.locator("body").inner_text()
        verifier(("planque" in t.lower()) == planque, f"{etape} : la page {'parle' if planque else 'ne parle pas'} de la planque")
        appels_avant = [f for f, _ in sim.appels]
        # la case du jour (la cinquième), jouée avec le vrai moteur
        n = 5
        pg.locator(f'#carte button.route-balise[data-n="{n}"]').click()
        pg.locator("[data-act=jouer][data-niv='1']").click()
        verifier(W.jouer_case(pg), f"{etape} : la case du jour se joue jusqu'au bout")
        pg.get_by_text("Résultat enregistré.").wait_for(timeout=15000)
        if planque:
            verifier("+5 crédits pour ta case." in pg.locator("body").inner_text(), f"{etape} : « +5 crédits pour ta case. » (la base les donne)")
        pg.evaluate("window.__etats = []")
        pg.get_by_role("button", name="Retour au calendrier").click()
        pg.locator("#carte button.route-balise").first.wait_for(timeout=15000)
        pg.wait_for_function("() => window.__etats.includes('marche')", timeout=10000)
        if cap:
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(cap, f"b-{etape}-marche.png"))
        pg.wait_for_function("() => window.__etats.slice(-1)[0] === 'repos'", timeout=10000)
        lu = pg.evaluate(LECTURE)
        b5 = [b for b in lu["balises"] if b["n"] == n][0]
        verifier(b5["etat"] == "allumee" and "Tu es ici." in b5["nom"], f"{etape} : au retour, la case du jour est rallumée et l'avatar y a marché ({b5['etat']}, « {b5['nom']} »)")
        if cap:
            pg.screenshot(path=os.path.join(cap, f"b-{etape}-arrivee.png"))
        ok, autres = sim.hotes_permis()
        verifier(ok and not sim.echouees and not sim.erreurs, f"{etape} : aucune erreur JavaScript ({sim.erreurs[:2]}), aucun autre hôte ({autres}), aucune demande échouée")
        verifier(all(f.startswith(("cv_", "commun_")) for f in appels_avant), f"{etape} : la carte n'appelle que les fonctions d'avant ({sorted(set(appels_avant))})")
        ctx.close()
        sim.fermer()
