#!/usr/bin/env python3
"""Les invariants de l'appareil du Calendrier relié à la planque (T298, après le quatrième tour du Gardien T299),
vérifiés sur TOUTES les combinaisons d'états, dans Chromium, sur une base Postgres LOCALE (jamais la base réelle ;
données inventées).

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_invariants.py --psql "psql -h /chemin/socket -p 54394 -U postgres"

Les états parcourus (réglage « vacances » actif) :
- la planque ouverte sur l'appareil : aucune ; A dans l'onglet ; A dans le navigateur (« C'est mon téléphone ») ;
  B (une autre) dans l'onglet ;
- la session du Calendrier : aucune ; un ancien code non relié (dans l'onglet ; dans le navigateur) ; une entrée par
  la planque A ; un ancien code relié à A sur cet appareil (marque de A) ; un ancien code relié à A ailleurs (sans
  marque, la page le croit encore non relié) ;
- l'intention de relier : non ; oui ;
- l'arrivée : par le lien dans le même onglet (rechargement compris) ; dans un autre onglet du même navigateur.
Pour chacune, ce que la page doit montrer est calculé d'après les invariants (calendrier/eleve.js, en tête), puis
comparé à ce qu'elle montre :
- I1 : une session reliée n'est montrée qu'avec CETTE planque ouverte ici ; sinon elle est abandonnée, en base aussi ;
- I2 : le code d'un compte que la base dit relié n'apparaît pas (page, « Mon compte ») ; la base est consultée juste
  avant de montrer un code (la veille d'un code déjà affiché a son propre essai, test_calendrier_veille.py) ;
- I3 : l'intention est consommée au premier retour ;
- I4 : rien d'une session non accordée n'est dessiné (ni calendrier, ni pseudo, ni code), la question a un fond neutre ;
- I5 : sans « C'est mon téléphone », une session ne passe pas dans un autre onglet ; et, nommé à part (T410), une
  session ouverte par la page (code tapé, entrée par la planque) vit dans l'onglet sans « C'est mon téléphone », dans le
  navigateur avec.
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import itertools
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

BASE = "essai_t298_invariants"
ECHECS = []
PLANQUES = ("aucune", "A-onglet", "A-navigateur", "B-onglet")
SESSIONS = ("aucune", "code-onglet", "code-navigateur", "planque-A", "relie-A-ici", "relie-A-ailleurs")
ARRIVEES = ("lien", "autre-onglet")


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def u32(x):
    return x & 0xFFFFFFFF


def imul(a, b):
    return u32(u32(a) * u32(b))


def empreinte(t):
    """La même empreinte que calendrier/eleve.js (cyrb53, préfixe « cv: »)."""
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    for ch in "cv:" + str(t or ""):
        c = ord(ch)
        h1 = imul(h1 ^ c, 2654435761)
        h2 = imul(h2 ^ c, 1597334677)
    h1 = imul(h1 ^ (h1 >> 16), 2246822507) ^ imul(h2 ^ (h2 >> 13), 3266489909)
    h2 = imul(h2 ^ (h2 >> 16), 2246822507) ^ imul(h1 ^ (h1 >> 13), 3266489909)

    def b36(n):
        n = u32(n)
        s = ""
        while True:
            n, r = divmod(n, 36)
            s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
            if not n:
                return s
    return b36(h2) + b36(h1)


def poser(pg, cle_planque, planque, cle_session, sess, intention):
    pg.evaluate("""([cp, p, cs, s, i]) => {
        sessionStorage.clear(); ['compte-commun:session', 'cv:session'].forEach(k => localStorage.removeItem(k));
        if (p) (p.appareil ? localStorage : sessionStorage).setItem(cp, JSON.stringify(p));
        if (s) (s.onglet ? sessionStorage : localStorage).setItem(cs, JSON.stringify(s));
        if (i) sessionStorage.setItem('cv:relier', JSON.stringify(i));
    }""", [cle_planque, planque, cle_session, sess, intention])


RETARD = """(() => { const f = window.fetch; window.fetch = function (u, o) {
  if (String(u).indexOf('/rpc/cv_reprise') >= 0) return new Promise(r => setTimeout(r, 3000)).then(() => f(u, o));
  return f(u, o); }; })();"""


def entrer_code(pg, code_cal, code):
    pg.goto(W.SITE + "calendrier/?c=" + code_cal)
    pg.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
    pg.locator("#code").fill(code)
    pg.get_by_role("button", name="Entrer").click()
    pg.locator(".grille").first.wait_for(timeout=15000)


def lire_session(pg):
    """La session du Calendrier telle que la page l'a écrite : (dans l'onglet, dans le navigateur), textes JSON ou None."""
    return pg.evaluate("[sessionStorage.getItem('cv:session'), localStorage.getItem('cv:session')]")


def i5_entree(m, code_cal):
    """I5 à l'entrée (T410, suite du Gardien T407) : une session que la page ouvre elle-même (un code tapé, l'entrée par
    la planque) vit dans l'onglet seulement sans « C'est mon téléphone », un jour au plus ; avec, dans le navigateur,
    30 jours au plus ; un autre onglet du même navigateur ne la voit que dans ce second cas."""
    UN_JOUR = 86400000
    for chemin in ("code", "planque"):
        for garder in (False, True):
            T.sql("delete from commun.essais;")
            ctx = m.contexte(390)
            if chemin == "code":
                r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Sami" + ("nav" if garder else "ong"))
                pg = m.page(ctx, "calendrier/?c=" + code_cal)
                pg.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
                pg.locator("#code").fill(r["code_affiche"])
                if garder:
                    pg.locator("#garder2").check()
                pg.get_by_role("button", name="Entrer").click()
                pseudo = "Sami" + ("nav" if garder else "ong")
            else:
                A = T.anon("commun_creer", p_pseudo="Maoulida" + ("nav" if garder else "ong"), p_garde_jours=30 if garder else 1)
                pg = m.page(ctx, "eleve/")
                pg.evaluate("([j, g]) => (g ? localStorage : sessionStorage).setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'x', appareil: g }))",
                            [A["jeton"], garder])
                pg.goto(W.SITE + "calendrier/?c=" + code_cal)
                pg.get_by_role("button", name="Oui, c'est moi").click()
                pseudo = A["fiche"]["pseudo"]
            pg.locator(".grille").first.wait_for(timeout=15000)
            onglet, navigateur = lire_session(pg)
            s = json.loads(onglet or navigateur or "null") or {}
            reste = (s.get("expire") or 0) - pg.evaluate("Date.now()")
            if garder:
                ok = onglet is None and navigateur is not None and s.get("garder") is True and 29 * UN_JOUR < reste <= 30 * UN_JOUR
            else:
                ok = onglet is not None and navigateur is None and s.get("onglet") is True and 0 < reste <= UN_JOUR
            quoi = "un code tapé" if chemin == "code" else "l'entrée par la planque"
            ou = "dans le navigateur, 30 jours au plus" if garder else "dans l'onglet seulement, un jour au plus"
            verifier(ok, f"I5 à l'entrée : {quoi} {'avec' if garder else 'sans'} « C'est mon téléphone » : la session vit {ou} "
                         f"(onglet : {onglet is not None}, navigateur : {navigateur is not None}, reste : {round(reste / UN_JOUR, 2)} j)")
            pg2 = m.page(ctx, "calendrier/?c=" + code_cal)
            pg2.wait_for_timeout(1800)
            vu = pg2.locator("#app .grille").count() > 0 and pseudo in pg2.locator("#app").inner_text()
            verifier(vu == garder, f"I5 à l'entrée : {quoi} : un autre onglet {'retrouve' if garder else 'ne voit pas'} la session "
                                   f"({'avec' if garder else 'sans'} « C'est mon téléphone »)")
            ctx.close()


def dynamiques(m, code_cal, cap):
    """Les états qui changent pendant que la page est ouverte (cinquième tour du Gardien : chemins A et A')."""
    jour = T.sql("select vacances.jour();")
    cal = T.sql(f"select id from vacances.calendriers where code = '{code_cal}';")

    # A : la page reste ouverte sur un ancien code ; le compte est relié ailleurs (le code tapé à l'entrée de la planque)
    for declencheur in ("clic", "premier-plan"):
        T.sql("delete from commun.essais;")
        r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Ines" + declencheur[:3])
        ctx = m.contexte(390)
        pt = m.page(ctx, "calendrier/")
        entrer_code(pt, code_cal, r["code_affiche"])
        # (lue dans l'onglet ou dans le navigateur : une I5 cassée est dite par i5_entree(), sans arrêter l'essai ici)
        jeton_page = json.loads([x for x in lire_session(pt) if x][0])["jeton"]
        pu = m.page(ctx, "eleve/")
        e = T.anon("commun_entrer", p_code=r["code_affiche"], p_garde_jours=1)
        verifier(e.get("ok"), f"A ({declencheur}) : préparation : le code tapé à l'entrée de la planque la crée, reliée")
        pu.close()
        if declencheur == "premier-plan":
            pt.bring_to_front()
            pt.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
            pt.wait_for_timeout(1500)
        else:
            pt.get_by_role("button", name="Mon code et mon compte").click()
            pt.wait_for_timeout(1500)
        corps = W.texte(pt)
        verifier(r["code_affiche"] not in corps and not pt.locator("#app .grille").count() and W.stockage(pt) == [None, None]
                 and not T.anon("cv_reprise", p_jeton=jeton_page)["ok"],
                 f"A ({declencheur}) : la page restée ouverte apprend de la base que le code est relié : pas de code, session abandonnée (I1, I2)")
        ctx.close()

    # A' : le compte est relié ailleurs, puis la page est rechargée ; pendant l'attente de la base, rien n'est cliquable
    T.sql("delete from commun.essais;")
    r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Inesatt")
    ctx = m.contexte(390)
    pt = m.page(ctx, "calendrier/")
    entrer_code(pt, code_cal, r["code_affiche"])
    T.anon("commun_entrer", p_code=r["code_affiche"], p_garde_jours=1)
    pt.add_init_script(RETARD)
    pt.reload()
    pt.get_by_text("Je retrouve ton calendrier").wait_for(timeout=15000)
    boutons = pt.locator("#app [data-act]:not([data-act=theme])").count()
    if cap:
        pt.screenshot(path=os.path.join(cap, "inv-attente.png"), full_page=True)
    pt.wait_for_timeout(4500)
    verifier(boutons == 0 and r["code_affiche"] not in W.texte(pt) and not pt.locator("#app .grille").count(),
             f"A' : pendant l'attente de la base, aucun bouton hors du thème ({boutons}) ; ensuite, ni code ni calendrier (I1, I2, I4)")
    ctx.close()

    # Une partie en cours, quand la planque se ferme dans un autre onglet (« C'est mon téléphone »)
    T.sql("delete from commun.essais;")
    A = T.anon("commun_creer", p_pseudo="Pia", p_garde_jours=30)
    ctx = m.contexte(390)
    pt = m.page(ctx, "eleve/")
    pt.evaluate("([j]) => localStorage.setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'Pia', appareil: true }))", [A["jeton"]])
    pt.goto(W.SITE + "calendrier/?c=" + code_cal)
    pt.get_by_role("button", name="Oui, c'est moi").click()
    pt.locator(".grille").first.wait_for(timeout=15000)
    jeton_cal = json.loads(pt.evaluate("localStorage.getItem('cv:session')"))["jeton"]
    pt.locator(".a-faire [data-act=case]").first.click()
    pt.locator("[data-act=jouer][data-niv='1']").click()
    pt.locator("#jeu").wait_for(timeout=15000)
    pu = m.page(ctx, "eleve/")
    pu.evaluate("localStorage.removeItem('compte-commun:session')")
    pt.wait_for_timeout(1500)
    verifier(not pt.locator("#jeu").count() and not pt.locator("#app .grille").count() and not T.anon("cv_reprise", p_jeton=jeton_cal)["ok"],
             "partie en cours, la planque se ferme dans un autre onglet : la partie s'arrête, la session est abandonnée (I1)")
    # les événements entre onglets : une autre planque s'ouvre dans le navigateur
    B = T.anon("commun_creer", p_pseudo="Bao", p_garde_jours=30)
    pu.evaluate("([j]) => localStorage.setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'Pia', appareil: true }))", [A["jeton"]])
    pt.goto(W.SITE + "calendrier/?c=" + code_cal)
    pt.get_by_role("button", name="Oui, c'est moi").click()
    pt.locator(".grille").first.wait_for(timeout=15000)
    pu.evaluate("([j]) => localStorage.setItem('compte-commun:session', JSON.stringify({ jeton: j, jusqu: '2099-01-01T00:00:00.000Z', pseudo: 'Bao', appareil: true }))", [B["jeton"]])
    pt.get_by_text("Continuer en tant que Bao").wait_for(timeout=15000)
    verifier("Pia" not in pt.locator("#app").inner_text(), "une autre planque s'ouvre dans un autre onglet : la page ouverte quitte le calendrier de Pia, « Continuer en tant que Bao ? » (I1)")
    ctx.close()

    # Des gains reçus en jouant : le compte a été relié ailleurs ; la page l'apprend et suit I1
    T.sql("delete from commun.essais;")
    r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Inesgain")
    ctx = m.contexte(390)
    pt = m.page(ctx, "calendrier/")
    entrer_code(pt, code_cal, r["code_affiche"])
    P = T.anon("commun_creer", p_pseudo="Planque gain", p_garde_jours=1)
    T.anon("cv_relier_planque", p_jeton=P["jeton"], p_jeton_calendrier=r["jeton"])
    pt.locator(".a-faire [data-act=case]").first.click()
    pt.locator("[data-act=jouer][data-niv='1']").click()
    W.jouer_case(pt)
    pt.wait_for_timeout(2500)
    verifier(r["code_affiche"] not in W.texte(pt) and not pt.locator("#app .grille").count() and W.stockage(pt) == [None, None],
             "une case jouée crédite une planque (le compte a été relié ailleurs) : la page suit I1, sans code")
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psql", required=True)
    ap.add_argument("--captures")
    a = ap.parse_args()
    psql = shlex.split(a.psql)
    T.PSQL = psql
    T.BASE = BASE
    W.BASE = BASE
    T.construire(BASE)
    T.fichier("calendrier/supabase/0003-compte-commun.sql")
    p = T.anon("cv_prof_creer_espace", p_nom="Mme I.")
    jour = T.sql("select vacances.jour();")
    T.sql(f"set role anon; select public.cv_prof_creer_calendrier('{p['code_affiche']}', 'Essai invariants', '{jour}', ('{jour}'::date + 29), "
          "'{py-boucles,binaire}', 'alternance', 'jauge');")
    code_cal = T.sql("select code from vacances.calendriers;")
    api = W.serveur_api(psql, BASE)
    n = [0]

    def pseudo(x):
        n[0] += 1
        return f"{x}{n[0]}"

    with sync_playwright() as pw:
        nav = R.lancer(pw)  # derrière le mandataire témoin : rien ne sort (T425)
        m = W.Monde(nav, api, ["quizz_nsi", "vacances"])
        combos = [(pl, se, it, ar) for pl, se, it, ar in itertools.product(PLANQUES, SESSIONS, (False, True), ARRIVEES)
                  if not (it and se in ("aucune", "planque-A"))]
        for pl, se, it, ar in combos:
            T.sql("delete from commun.essais;")  # base locale : le compteur d'essais par réseau, remis à zéro entre deux combinaisons
            nom = f"[planque {pl} · session {se} · intention {'oui' if it else 'non'} · {ar}]"
            ctx = m.contexte(390)
            pg = m.page(ctx, "calendrier/")
            pg.wait_for_timeout(300)
            # les planques A et B
            A = T.anon("commun_creer", p_pseudo=pseudo("Ana"), p_garde_jours=30 if pl == "A-navigateur" else 1)
            B = T.anon("commun_creer", p_pseudo=pseudo("Bilal"), p_garde_jours=1)
            sA = {"jeton": A["jeton"], "jusqu": "2099-01-01T00:00:00.000Z", "pseudo": A["fiche"]["pseudo"], "appareil": pl == "A-navigateur"}
            sB = {"jeton": B["jeton"], "jusqu": "2099-01-01T00:00:00.000Z", "pseudo": B["fiche"]["pseudo"], "appareil": False}
            poser(pg, "compte-commun:session", sA, "", None, None)
            marqueA = pg.evaluate("CompteCommun.qui().marque")
            planque = {"aucune": None, "A-onglet": sA, "A-navigateur": sA, "B-onglet": sB}[pl]
            # la session du Calendrier
            sess, code_relie, code_vu, eleve_pseudo, jeton_cal = None, None, None, None, None
            expire = 4102444800000
            if se in ("code-onglet", "code-navigateur", "relie-A-ici", "relie-A-ailleurs"):
                eleve_pseudo = pseudo("Ines")
                r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo=eleve_pseudo)
                jeton_cal, code_vu = r["jeton"], r["code_affiche"]
                nav_ = se == "code-navigateur"
                sess = {"jeton": jeton_cal, "pseudo": eleve_pseudo, "code": code_vu, "proprio": empreinte(code_vu), "garder": nav_,
                        "planque": False, "relie": False, "expire": expire, "onglet": not nav_}
                if se.startswith("relie"):
                    verifier(T.anon("cv_relier_planque", p_jeton=A["jeton"], p_jeton_calendrier=jeton_cal)["ok"], f"{nom} préparation : le code est relié à A")
                    code_relie = code_vu
                    if se == "relie-A-ici":
                        sess.update({"relie": True, "marque": marqueA})
            elif se == "planque-A":
                r = T.anon("cv_entrer_commun", p_jeton=A["jeton"], p_code_calendrier=code_cal)
                eleve_pseudo, jeton_cal = r["pseudo"], r["jeton_calendrier"]
                sess = {"jeton": jeton_cal, "pseudo": eleve_pseudo, "code": None, "proprio": "p" + r["proprio"], "garder": pl == "A-navigateur",
                        "planque": True, "relie": True, "expire": expire, "onglet": pl != "A-navigateur", "marque": marqueA}
            intention = {"proprio": sess["proprio"], "jeton": empreinte(jeton_cal), "exp": expire} if it else None
            poser(pg, "compte-commun:session", planque, "cv:session", sess, intention)
            # l'arrivée
            if ar == "autre-onglet":
                pg2 = m.page(ctx, "calendrier/?c=" + code_cal)
            else:
                pg.goto(W.SITE + "calendrier/?c=" + code_cal)
                pg2 = pg
            pg2.wait_for_timeout(1800)
            app = pg2.locator("#app").inner_text()
            corps = W.texte(pg2)
            # ce qui est visible depuis cet onglet
            planque_vue = planque and (planque["appareil"] or ar == "lien")
            planque_vue_A = planque_vue and pl.startswith("A")
            session_vue = sess and (not sess["onglet"] or ar == "lien")
            intention_vue = it and ar == "lien"
            relie = se in ("planque-A", "relie-A-ici", "relie-A-ailleurs")
            # ce que disent les invariants
            if not session_vue:
                attendu = "rien"
            elif relie:
                attendu = "calendrier" if (se in ("planque-A", "relie-A-ici") and planque_vue_A) else "abandon"
            elif not planque_vue:
                attendu = "calendrier"
            else:
                attendu = "question" if intention_vue else "abandon"
            grille = pg2.locator("#app .grille").count() > 0
            question = pg2.locator("#code-relier").count() > 0
            if attendu == "calendrier":
                verifier(grille and eleve_pseudo in app, f"{nom} : le calendrier de la session accordée")
            elif attendu == "question":
                verifier(question and not grille and (eleve_pseudo or "") not in app and pg2.evaluate("document.getElementById('app').inert") is True,
                         f"{nom} I4 : la question sur un fond neutre et inerte, rien de la session derrière")
            else:
                verifier(not grille and not question and (not eleve_pseudo or eleve_pseudo not in corps),
                         f"{nom} I1/I4 : rien de la session ({'abandonnée' if attendu == 'abandon' else 'invisible ici'})")
            if attendu == "abandon":
                verifier(not T.anon("cv_reprise", p_jeton=jeton_cal)["ok"], f"{nom} I1 : la session abandonnée est fermée en base")
            if planque_vue and session_vue and attendu != "abandon":
                verifier(pg2.evaluate("sessionStorage.getItem('cv:relier')") is None or not intention_vue, f"{nom} I3 : l'intention est consommée")
            if intention_vue and session_vue:
                verifier(pg2.evaluate("sessionStorage.getItem('cv:relier')") is None, f"{nom} I3 : l'intention est consommée au premier retour")
            # I2 : le code d'un compte que la base dit relié n'apparaît pas ; « Mon compte » d'une session accordée
            if attendu == "calendrier":
                pg2.get_by_role("button", name="Mon code et mon compte").click()
                pg2.wait_for_timeout(300)
                feuille = pg2.locator(".feuille").inner_text()
                if relie:
                    verifier((code_relie or "#") not in feuille and "planque" in feuille, f"{nom} I2 : « Mon compte » d'un compte relié, sans code")
                else:
                    verifier(code_vu in feuille, f"{nom} : « Mon compte » d'un ancien code non relié montre son code (comme main)")
                if a.captures and se in ("relie-A-ici", "code-onglet") and pl in ("A-onglet", "aucune") and ar == "lien" and not it:
                    for theme in ("light", "dark"):
                        for l in (320, 1440):
                            pg2.set_viewport_size({"width": l, "height": 860}); pg2.emulate_media(color_scheme=theme); pg2.wait_for_timeout(150)
                            pg2.screenshot(path=os.path.join(a.captures, f"inv-mon-compte-{se}-{l}-{theme}.png"), full_page=True)
                corps = W.texte(pg2)
            if code_relie:
                verifier(code_relie not in corps, f"{nom} I2 : le code du compte relié n'apparaît nulle part")
            if a.captures and attendu == "question" and pl == "B-onglet" and se == "code-onglet":
                for theme in ("light", "dark"):
                    for l in (320, 1440):
                        pg2.set_viewport_size({"width": l, "height": 860}); pg2.emulate_media(color_scheme=theme); pg2.wait_for_timeout(150)
                        pg2.screenshot(path=os.path.join(a.captures, f"inv-question-{l}-{theme}.png"), full_page=True)
            ctx.close()
        # I1 : un code relié tapé ici n'ouvre pas de session ; on entre par sa planque
        T.sql("delete from commun.essais;")
        A = T.anon("commun_creer", p_pseudo="Nour", p_garde_jours=1)
        r = T.anon("cv_inscription", p_code_calendrier=code_cal, p_pseudo="Nour")
        T.anon("cv_relier_planque", p_jeton=A["jeton"], p_jeton_calendrier=r["jeton"])
        for garder in (False, True):
            ctx = m.contexte(390)
            pg = m.page(ctx, "calendrier/?c=" + code_cal)
            pg.get_by_role("button", name="Entrer avec mon code du Calendrier").click()
            pg.locator("#code").fill(r["code_affiche"])
            if garder:
                pg.locator("#garder2").check()
            pg.get_by_role("button", name="Entrer").click()
            pg.get_by_text("Ce code du Calendrier est relié à une planque").wait_for(timeout=15000)
            verifier(W.stockage(pg) == [None, None] and not pg.locator("#app .grille").count(),
                     f"I1 : un code relié tapé dans le Calendrier ({'avec' if garder else 'sans'} « C'est mon téléphone ») n'ouvre pas de session : « entre par ta planque, avec le code de ta planque ou avec ce code »")
            ctx.close()
        i5_entree(m, code_cal)
        dynamiques(m, code_cal, a.captures)
        nav.close()
        verifier(not m.erreurs, f"aucune erreur JavaScript ({m.erreurs[:3]})")
    print(f"\n{len(combos)} combinaisons parcourues.")
    T.sql(f"drop database {BASE};", "postgres")
    R.bilan(verifier)  # T425 : aucune demande vers la vraie base ni le vrai site
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
