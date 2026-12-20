#!/usr/bin/env python3
"""L'envoi différé d'un résultat (calendrier/eleve.js, envoyer()), dans Chromium, sur une base SIMULÉE
(scripts/tests/calendrier_simule.py : ni base réelle, ni réseau ; données inventées). T426.

Un résultat gardé sur l'appareil (pas encore reçu par la base) part à l'ouverture du calendrier. Selon la réponse :
- E1. erreur du service au corps non JSON (503, page d'erreur HTML : commun.js dit « Réponse illisible (503). » et la
  marque panne) : le résultat RESTE sur l'appareil, la page dit qu'il attend, et il repart à la demande suivante ;
  quand la base revient, il part et quitte l'appareil. Avant T426, il était retiré (le motif /illisible/ le prenait
  pour le refus définitif de la base) : perdu ;
- E2. erreur du service au corps JSON (503) : il reste (comme avant) ;
- E3. pas de réseau (la demande échoue) : il reste (comme avant) ;
- E4. la base refuse pour de bon (« Résultat illisible : il n'a pas été gardé. », réponse de la fonction elle-même) :
  il est retiré, pour ne pas le renvoyer sans fin (comme avant) ;
- E5. la base le reçoit (ok) : il est retiré (comme avant).
Sans le réglage « vacances » (la page d'aujourd'hui) et avec (le même envoyer()).

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_envoi.py [--eleve FICHIER]
--eleve : servir un autre calendrier/eleve.js (par exemple celui d'avant T426, `git show 6b78d2c:calendrier/eleve.js`) ;
sur celui-là, l'essai échoue en E1 (il sait échouer).
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calendrier_simule as S  # noqa: E402

ECHECS = []


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


ATTENTE = [{"cle": "essai1", "calendrier": None, "numero": 3, "niveau": 1, "reussi": True, "etoiles": 1, "essais": 1, "coups": 0, "duree": 95}]


def scenario(nav, sim, nom, reponse_resultat, garde_attendue, onglet):
    etat = S.etat_invente(jours=10, aujourdhui=4)
    cal = etat["calendrier"]["id"]
    att = [dict(ATTENTE[0], calendrier=cal)]
    sim.appels.clear()
    sim.reponses = {
        "cv_reprise": lambda p: {"ok": True, "pseudo": "Lou", "relie": False, "calendriers": [{"id": cal, "nom": etat["calendrier"]["nom"],
                                                                                             "debut": etat["calendrier"]["debut"], "fin": etat["calendrier"]["fin"]}]},
        "cv_calendrier": lambda p: {"ok": True, "etat": etat},
        "cv_classe": lambda p: {"ok": True, "classe": etat["classe"]},
        "cv_resultat": reponse_resultat,
    }
    ctx = sim.contexte(nav, init=S.init_session(S.session_code(), cal, att, onglet))
    pg = sim.page(ctx)
    pg.locator("#carte, .grille").first.wait_for(timeout=15000)
    pg.wait_for_timeout(300)
    garde = pg.evaluate("JSON.parse(localStorage.getItem('cv:attente') || '[]').length")
    envois = len(sim.appels_de("cv_resultat"))
    verifier(envois >= 1, f"{nom} : le résultat en attente est envoyé à l'ouverture ({envois} envoi(s))")
    verifier(garde == (1 if garde_attendue else 0), f"{nom} : le résultat {'reste sur' if garde_attendue else 'quitte'} l'appareil ({garde} en attente)")
    t = pg.locator("body").inner_text()
    dit = "1 résultat attend sur ce téléphone" in t
    verifier(dit == garde_attendue, f"{nom} : la page {'dit' if garde_attendue else 'ne dit pas'} qu'un résultat attend")
    if garde_attendue and nom.startswith("E1") and garde == 1:  # (sur une page d'avant T426, il est déjà perdu : rien à renvoyer)
        # la base revient : « Réessayer maintenant » le renvoie, il part
        sim.reponses["cv_resultat"] = lambda p: {"ok": True, "etat": etat}
        pg.get_by_role("button", name="Réessayer maintenant").click()
        pg.wait_for_function("JSON.parse(localStorage.getItem('cv:attente') || '[]').length === 0", timeout=15000)
        verifier(True, "E1 : la base revenue, « Réessayer maintenant » l'envoie et il quitte l'appareil")
        p = sim.appels_de("cv_resultat")[-1]
        verifier(p.get("p_numero") == 3 and p.get("p_niveau") == 1 and p.get("p_calendrier") == cal, "E1 : c'est bien le même résultat qui part (case 3, niveau 1)")
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eleve", help="un autre calendrier/eleve.js à servir (une version d'avant)")
    a = ap.parse_args()
    rempl = {}
    if a.eleve:
        rempl["calendrier/eleve.js"] = open(a.eleve, "rb").read()
    html_503 = (503, "<html><body><h1>503 Service Temporarily Unavailable</h1></body></html>", "text/html")
    with sync_playwright() as pw:
        nav = pw.chromium.launch(args=S.ARGS_CHROMIUM)
        for code_dans in (["quizz_nsi"], ["quizz_nsi", "vacances"]):
            # avec le réglage : un ancien code du Calendrier, non relié, sans planque ouverte ; sans « C'est mon
            # téléphone », sa session vit dans l'onglet (I5)
            sim = S.Simulation(code_dans=code_dans, remplacements=rempl)
            onglet = "vacances" in code_dans
            regle = "avec le réglage" if onglet else "sans le réglage"
            print(f"\n── {regle}")
            scenario(nav, sim, f"E1 ({regle}) 503 au corps HTML", lambda p: html_503, True, onglet)
            scenario(nav, sim, f"E2 ({regle}) 503 au corps JSON", lambda p: (503, json.dumps({"message": "upstream"}), "application/json"), True, onglet)
            scenario(nav, sim, f"E4 ({regle}) refus de la base", lambda p: {"ok": False, "message": "Résultat illisible : il n'a pas été gardé."}, False, onglet)
            scenario(nav, sim, f"E5 ({regle}) reçu", lambda p: {"ok": True}, False, onglet)
            ok, autres = sim.hotes_permis()
            verifier(ok and not sim.echouees, f"{regle} : aucune demande vers un autre hôte ({autres}), aucune demande échouée ({sim.echouees[:3]})")
            verifier(not sim.erreurs, f"{regle} : aucune erreur JavaScript ({sim.erreurs[:3]})")
            sim.fermer()
        # E3 : pas de réseau, par une route qui coupe la demande (sans réglage)
        sim = S.Simulation(remplacements=rempl)
        etat = S.etat_invente(jours=10, aujourdhui=4)
        cal = etat["calendrier"]["id"]
        sim.reponses = {"cv_reprise": lambda p: {"ok": True, "pseudo": "Lou", "relie": False, "calendriers": [{"id": cal, "nom": "x", "debut": etat["calendrier"]["debut"], "fin": etat["calendrier"]["fin"]}]},
                        "cv_calendrier": lambda p: {"ok": True, "etat": etat}, "cv_classe": lambda p: {"ok": True, "classe": etat["classe"]}}
        ctx = sim.contexte(nav, init=S.init_session(S.session_code(), cal, [dict(ATTENTE[0], calendrier=cal)]))
        ctx.route("**/rest/v1/rpc/cv_resultat", lambda r: r.abort("internetdisconnected"))
        pg = sim.page(ctx)
        pg.locator("#carte, .grille").first.wait_for(timeout=15000)
        pg.wait_for_timeout(300)
        verifier(pg.evaluate("JSON.parse(localStorage.getItem('cv:attente') || '[]').length") == 1, "E3 (sans le réglage) pas de réseau : le résultat reste sur l'appareil")
        ctx.close()
        ok, autres = sim.hotes_permis()
        verifier(ok, f"E3 : aucune demande vers un autre hôte ({autres})")
        sim.fermer()
        nav.close()
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
