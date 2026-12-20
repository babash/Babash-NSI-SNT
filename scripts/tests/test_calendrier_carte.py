#!/usr/bin/env python3
"""La carte « Le relais des balises » de la page élève du Calendrier (T426), dans Chromium.

Partie A, sur une base SIMULÉE (scripts/tests/calendrier_simule.py : ni base réelle, ni réseau ; données inventées) :
- A1. le dessin, d'après l'état que rendrait la base : une case par jour sur 1, 7, 30 et 35 jours, au début, au milieu,
  à la fin des vacances et la veille du début ; plusieurs thèmes par jour (3, 5 et 8 thèmes) ; cases faites,
  rattrapées, à faire, après, à rallumer, à venir, et un résultat qui attend sur l'appareil ; à 320, 375, 768, 1024 et
  1440 px : une balise par case, dans l'ordre des jours ; l'état de chaque balise (sa classe, son mot, son nom lu) ;
  aucune route sur un titre ni sur une étiquette, aucune balise sur une autre, rien hors de la carte, aucun défilement
  de côté ; l'avatar à sa place (la balise rallumée la plus loin ; le chemin du jour : la première branche réussie) ;
- A2. sans compte commun (un code du Calendrier, sans le réglage « vacances ») : l'Esprit en capuche et le
  margouillat ; avec le réglage et la planque : l'avatar de la planque (commun_reprise, déjà lu par la page d'avant) ;
- A3. la marche : une balise rallumée de plus au dessin suivant, l'avatar passe par l'état « marche » du moteur et va
  de son ancienne place à la nouvelle ; avec le mouvement réduit, il est posé à sa nouvelle place, sans marcher ;
- A4. le clavier et le lecteur d'écran : Tab va de jour en jour, Entrée ouvre la case, Échap la referme ; chaque
  balise a un nom (jour, thème, état en mots) ; la vue « Voir les cases » est celle d'avant, et revient ;
- A5. la capacité : pour dessiner la carte, la page ne demande rien de plus à la base que la page d'avant (les mêmes
  appels, dans le même ordre) ;
- A6. les autres écrans (l'accueil du lien, « J'ai déjà un code », « Je suis nouveau ou nouvelle », la fenêtre d'une
  case ouverte depuis la grille, « Mon compte ») sont ceux de la page d'avant (6b78d2c), au caractère près, avec et
  sans le réglage ;
- partout : aucune erreur JavaScript, aucune demande vers un autre hôte que le serveur local.
Partie B (--psql), sur une base Postgres LOCALE construite comme la réelle (scripts/tests/test_calendrier_compte_commun.py,
données inventées) : avant vacances_0003, après 0003, après 0004, après les deux : un·e élève entre (code du
Calendrier, ou planque après 0003 avec le réglage), joue la case du jour avec le vrai moteur, revient : sa balise est
rallumée et son avatar y a marché depuis le départ.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_carte.py [--captures DOSSIER] [--psql "psql -h /chemin/socket -p 5432 -U postgres"]
Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import json
import os
import subprocess
import sys

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, ICI)
import calendrier_simule as S  # noqa: E402

ECHECS = []
CAP = None
LARGEURS = (320, 375, 768, 1024, 1440)


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def capture(pg, nom, plein=False):
    if CAP:
        pg.screenshot(path=os.path.join(CAP, nom + ".png"), full_page=plein)


# la géométrie, lue sur le rendu (repris de charte/essais/carte-calendrier/essai-carte.py, du Designer)
GEOMETRIE = """() => {
  const ol = document.getElementById('carte'), b0 = ol.getBoundingClientRect();
  const rel = r => ({l: r.left - b0.left, t: r.top - b0.top, r: r.right - b0.left, b: r.bottom - b0.top});
  const zones = [];
  ol.querySelectorAll('.route-troncon h3 span, .route-troncon h3 small, .route-paysage, .route-etiq b, .route-etiq span, .route-date b, .route-date span').forEach(e => { const r = e.getBoundingClientRect(); if (r.width) zones.push([e.className.baseVal !== undefined ? 'paysage' : (e.closest('.route-troncon') ? 'titre' : 'étiquette'), rel(r), e.textContent.trim().slice(0, 14)]); });
  const pb = [];
  // (T426) chaque tracé est mesuré par morceaux (un par « M ») et les zones rangées par bandes de 40 px : la même
  // vérification que celle du Designer, en quelques dizaines de millisecondes au lieu de plusieurs secondes
  const bandes = {}; zones.forEach(z => { for (let k = Math.floor(z[1].t / 40); k <= Math.floor(z[1].b / 40); k++) (bandes[k] = bandes[k] || []).push(z); });
  const ns = 'http://www.w3.org/2000/svg', bac = document.createElementNS(ns, 'svg'); bac.setAttribute('style', 'position:absolute;width:0;height:0'); document.body.appendChild(bac);
  ol.querySelectorAll('.route-trace path:not(#route-mesure)').forEach(p => { const d = p.getAttribute('d'); if (!d) return;
    d.split(/(?=M)/).forEach(m => { const q0 = document.createElementNS(ns, 'path'); q0.setAttribute('d', m); bac.appendChild(q0); const L = q0.getTotalLength();
      for (let s = 0; s <= L; s += 3) { const q = q0.getPointAtLength(s); for (const z of (bandes[Math.floor(q.y / 40)] || [])) { const r = z[1]; if (q.x > r.l + 1 && q.x < r.r - 1 && q.y > r.t + 1 && q.y < r.b - 1) { pb.push('route sur ' + z[0] + ' « ' + z[2] + ' »'); } } }
      q0.remove(); }); });
  bac.remove();
  const bal = [...ol.querySelectorAll('.route-balise')].map(e => rel(e.getBoundingClientRect()));
  for (let i = 0; i < bal.length; i++) for (let j = i + 1; j < bal.length; j++) { const a = bal[i], c = bal[j]; if (a.l < c.r && c.l < a.r && a.t < c.b && c.t < a.b) pb.push('balises ' + i + ' et ' + j); }
  for (const z of zones) { const r = z[1]; if (r.l < -1 || r.r > b0.width + 1) pb.push('hors de la carte : ' + z[2]); }
  for (const r of bal) if (r.l < -1 || r.r > b0.width + 1) pb.push('balise hors de la carte');
  if (document.documentElement.scrollWidth > innerWidth + 1) pb.push('la page défile de côté');
  return [...new Set(pb)];
}"""

# ce que la page montre de chaque balise : son numéro de case, sa classe d'état, son mot, son nom lu ; et l'avatar
LECTURE = """() => {
  const ol = document.getElementById('carte');
  const b = [...ol.querySelectorAll('button.route-balise')].map(x => {
    const li = x.closest('li'), cl = (li.classList.contains('route-branche') ? x : li).className;
    const etat = ['allumee', 'ouverte', 'attente', 'rallumer', 'avenir', 'libre'].filter(e => cl.split(/\\s+/).includes(e))[0] || null;
    const et = li.querySelector('.route-etiq b');
    return { n: +x.dataset.n, act: x.dataset.act, etat, auj: li.classList.contains('aujourdhui') || li.classList.contains('du-jour'), mot: et ? et.textContent : '', nom: x.getAttribute('aria-label') || '', texte: x.textContent.trim() };
  });
  const av = ol.querySelector('.route-avatar'), r = av ? av.getBoundingClientRect() : null, o = ol.getBoundingClientRect();
  return { balises: b, avatar: av ? { dessin: !!av.querySelector('svg'), x: r.left - o.left, y: r.top - o.top, w: r.width, h: r.height } : null,
           ici: [...ol.querySelectorAll('button.route-balise, .sr')].filter(x => /(Tu es ici|tu es ici)/.test(x.getAttribute('aria-label') || x.textContent)).map(x => x.dataset.n || x.textContent) };
}"""

# le moteur d'avatars observé : chaque état demandé à un avatar de la carte (Equipage.creer, poignee.etat)
ESPION = """(() => { let eq; window.__etats = []; window.__creations = [];
  Object.defineProperty(window, 'Equipage', { configurable: true, get() { return eq; }, set(v) {
    const creer = v.creer; v.creer = function (el, d, o) { const p = creer.apply(this, arguments);
      if (el && el.closest && el.closest('.route-avatar')) { window.__creations.push({ lignee: (d || {}).lignee, etat: o && o.etat, taille: o && o.taille });
        const e0 = p.etat; p.etat = function (x) { window.__etats.push(x); return e0.apply(this, arguments); }; }
      return p; }; eq = v; } }); })();"""


def reussites_alternance(jours, auj, rattrapes=(), manques=(), attente=None):
    """Réussies : chaque jour passé, sauf les manqués ; rattrapés : réussis après leur corrigé (jour + 3)."""
    r = {}
    for n in range(1, min(jours, auj - 1) + 1):
        if n in manques:
            continue
        r[n] = [(1 + n % 3, n + 3 if n in rattrapes else n)]
    return r


def attendu(etat, c, sans_compte=False):
    """L'état vu d'une case, d'après la note du Designer (§ 5), calculé ici sans la page."""
    if not sans_compte and any(x["reussi"] for x in c["resultats"]):
        return "allumee"
    if c["etat"] == "a_venir":
        return "avenir"
    if sans_compte:
        return "ouverte" if c["jour"] == etat["aujourdhui"] else "libre"
    return {"corrigee": "rallumer", "en_attente": "attente", "ouverte": "ouverte"}.get(c["etat"], "ouverte")


def simulation_code(etat, attente=None, code_dans=("quizz_nsi",), rempl=None):
    cal = etat["calendrier"]["id"]
    sim = S.Simulation(code_dans=code_dans, remplacements=rempl)
    ref = {"etat": etat}
    sim.ref = ref
    sim.reponses = {
        "cv_reprise": lambda p: {"ok": True, "pseudo": "Lou", "relie": False, "calendriers": [{"id": cal, "nom": etat["calendrier"]["nom"], "debut": etat["calendrier"]["debut"], "fin": etat["calendrier"]["fin"]}]},
        "cv_calendrier": lambda p: {"ok": True, "etat": ref["etat"]},
        "cv_classe": lambda p: {"ok": True, "classe": ref["etat"]["classe"]},
        "cv_resultat": lambda p: (503, "<html>indisponible</html>", "text/html"),
    }
    init = S.init_session(S.session_code(), cal, attente, "vacances" in code_dans)
    return sim, init


def ouvrir(nav, sim, init, largeur=390, theme="light", mouvement="no-preference", hauteur=860):
    ctx = sim.contexte(nav, largeur=largeur, hauteur=hauteur, theme=theme, mouvement=mouvement, init=ESPION + init)
    pg = sim.page(ctx)
    pg.locator("#carte button.route-balise").first.wait_for(timeout=15000)
    pg.wait_for_function("() => { const a = document.querySelector('#carte .route-avatar svg'); return !!a || !window.Equipage; }", timeout=15000)
    pg.wait_for_timeout(150)
    return ctx, pg


# ──────────────────────────────────────────────────────────── A1 : le dessin
def a1_dessin(nav):
    print("\n── A1. Le dessin (une case par jour, puis plusieurs thèmes)")
    cas = []
    for jours in (1, 7, 30, 35):
        for auj in sorted({0, 1, max(1, jours // 2), jours, jours + 1}):
            cas.append(("alternance", jours, auj, 3))
    for nt in (3, 5, 8):
        for auj in (1, 7, 17):
            cas.append(("chaque_theme", 16, auj, nt))
    vus, defauts = 0, 0
    for mode, jours, auj, nt in cas:
        themes = (S.THEMES_ESSAI + ["nsi1-listes-dictionnaires", "nsi2-sql", "snt-internet-web"])[:nt]
        if mode == "alternance":
            rea = reussites_alternance(jours, auj, rattrapes=(2,), manques=(3, 5))
            att = [{"cle": "a1", "calendrier": None, "numero": min(jours, max(1, auj)), "niveau": 2, "reussi": True, "etoiles": 2, "essais": 1, "coups": 0, "duree": 60}] if 1 <= auj <= jours else None
        else:
            rea = {}
            for j in range(1, min(16, auj - 1) + 1):
                for k in range(nt):
                    n = (j - 1) * nt + k + 1
                    if (j + k) % 3 == 0 and j != 4:
                        rea.setdefault(n, []).append((1, j))
                    if j % 5 == 0 and k == nt - 1:   # une seconde branche réussie le même jour : un détour (plus tard)
                        rea.setdefault(n, []).append((2, j + 1))
            att = None
        etat = S.etat_invente(jours=jours, aujourdhui=auj, mode=mode, themes=themes, reussites=rea)
        if att:
            att[0]["calendrier"] = etat["calendrier"]["id"]
        sim, init = simulation_code(etat, att)
        for w in LARGEURS:
            ctx, pg = ouvrir(nav, sim, init, largeur=w, mouvement="reduce")
            vus += 1
            pbs = pg.evaluate(GEOMETRIE)
            lu = pg.evaluate(LECTURE)
            nom_cas = f"{mode} {jours} j., jour {auj}" + (f", {nt} thèmes" if mode != "alternance" else "") + f", {w} px"
            # une balise par case, dans l'ordre, chacune un bouton qui ouvre sa case
            nums = [b["n"] for b in lu["balises"]]
            if nums != [c["numero"] for c in etat["cases"]]:
                pbs.append(f"balises {nums[:8]}… au lieu de l'ordre des cases")
            if any(b["act"] != "case" for b in lu["balises"]):
                pbs.append("une balise sans data-act=case")
            # l'état de chaque balise : la classe, et le nom lu en mots
            att_n = att[0]["numero"] if att else None
            for b, c in zip(lu["balises"], etat["cases"]):
                e = attendu(etat, c)
                if mode == "chaque_theme" and e not in ("allumee", "avenir"):
                    pass  # une branche laissée d'un jour qui a son chemin est « libre » : vérifié plus bas
                elif b["etat"] != e:
                    pbs.append(f"case {c['numero']} : {b['etat']} au lieu de {e}")
                if not b["nom"] or not b["nom"][0].isupper() or not b["nom"].endswith("."):
                    pbs.append(f"case {c['numero']} : nom lu « {b['nom']} »")
                mots = {"allumee": "rallumée", "avenir": "à venir", "ouverte": "à faire", "attente": "après les 3 plus anciennes", "rallumer": "à rallumer", "libre": "ouverte"}
                if b["etat"] and mots[b["etat"]] not in b["nom"]:
                    pbs.append(f"case {c['numero']} ({b['etat']}) : « {mots[b['etat']]} » absent du nom lu « {b['nom']} »")
                if c["etat"] == "a_venir" and c["theme"] is None and any(t in b["nom"] for t in ("boucles", "conditions", "binaire")):
                    pbs.append(f"case {c['numero']} à venir : le nom lu donne un thème")
                if mode == "alternance":
                    mot_att = "Envoi…" if c["numero"] == att_n else ("Aujourd'hui" if c["jour"] == etat["aujourdhui"] and e == "ouverte" else {"ouverte": "À faire", "attente": "Après", "rallumer": "À rallumer"}.get(e, ""))
                    if b["mot"] != mot_att:
                        pbs.append(f"case {c['numero']} : mot « {b['mot']} » au lieu de « {mot_att} »")
                if c["numero"] == att_n and "attend d'être envoyé" not in b["nom"]:
                    pbs.append(f"case {c['numero']} en attente d'envoi : le nom lu ne le dit pas")
            # l'avatar : dessiné (l'Esprit en capuche, sans compte commun), et « Tu es ici » une fois
            if not lu["avatar"] or not lu["avatar"]["dessin"]:
                pbs.append("pas d'avatar dessiné")
            if len(lu["ici"]) != 1:
                pbs.append(f"« Tu es ici » {len(lu['ici'])} fois")
            cr = pg.evaluate("window.__creations")
            if not cr or cr[-1]["lignee"] != "esprit":
                pbs.append(f"l'avatar sans compte commun n'est pas l'Esprit en capuche ({cr[-1:] if cr else None})")
            # où il se tient : la balise rallumée la plus loin (une case par jour), ou celle du dernier chemin
            if mode == "alternance":
                lit = [c["numero"] for c in etat["cases"] if any(r["reussi"] for r in c["resultats"])]
                ici = lu["ici"][0] if lu["ici"] else None
                voulu = ("Arrivée de la route : tu es ici." if lit and lit[-1] == len(etat["cases"]) else str(lit[-1])) if lit else "Départ de la route : tu es ici."
                if str(ici) != voulu:
                    pbs.append(f"l'avatar est sur {ici}, au lieu de {voulu}")
            else:
                # le chemin de chaque jour : la première branche réussie (le fait_le le plus ancien)
                chemins = {}
                for c in etat["cases"]:
                    rr = [r["fait_le"] for r in c["resultats"] if r["reussi"]]
                    if rr and (c["jour"] not in chemins or min(rr) < chemins[c["jour"]][0]):
                        chemins[c["jour"]] = (min(rr), c["numero"])
                for b, c in zip(lu["balises"], etat["cases"]):
                    ch = chemins.get(c["jour"])
                    if ch and ch[1] == c["numero"] and "ton chemin" not in b["nom"]:
                        pbs.append(f"case {c['numero']} : le chemin du jour n'est pas dit « ton chemin »")
                    if ch and ch[1] != c["numero"] and any(r["reussi"] for r in c["resultats"]) and "détour" not in b["nom"]:
                        pbs.append(f"case {c['numero']} : un détour n'est pas dit « détour »")
                    if ch and ch[1] != c["numero"] and not c["resultats"] and c["etat"] != "a_venir" and b["etat"] != "libre":
                        pbs.append(f"case {c['numero']} : une branche laissée n'est pas « libre » ({b['etat']})")
                dernier = max(chemins.values(), key=lambda x: x[1])[1] if chemins else None
                ici = lu["ici"][0] if lu["ici"] else None
                if dernier is not None and str(ici) != str(dernier):
                    pbs.append(f"l'avatar est sur {ici}, au lieu de la branche {dernier}")
            pbs += sim.erreurs
            del sim.erreurs[:]
            if pbs:
                defauts += 1
                print("       DÉFAUT", nom_cas, ":", "; ".join(pbs[:5]))
            if (w in (320, 1440)) and ((mode == "alternance" and jours == 35 and auj in (1, 17, 36)) or (mode == "chaque_theme" and nt == 5 and auj == 7)):
                capture(pg, f"a1-{mode}-{jours}j-jour{auj}-{nt}t-{w}")
            ctx.close()
        ok, autres = sim.hotes_permis()
        if not ok or sim.echouees:
            defauts += 1
            print("       DÉFAUT hôtes", autres, sim.echouees[:3])
        sim.fermer()
    verifier(defauts == 0, f"A1 : {vus} cartes dessinées (1, 7, 30, 35 jours ; 3, 5, 8 thèmes ; 5 largeurs), {defauts} avec un défaut")


# ──────────────────────────────────────────────────────────── A2 : l'avatar, sans et avec la planque
AVATAR_ESSAI = {"lignee": "humain", "teint": 6, "coiffure": "tresses", "cheveux": "noirs", "haut": "sweat", "bas": "cargo", "chaussures": "baskets",
                "objets": {"epaule": "kishali"}, "couleurs": {"haut": "canard", "bas": "anthracite", "accent": "rose"}}
JETON_PLANQUE = "22222222-2222-4222-8222-222222222222"


def simulation_planque(etat):
    cal = etat["calendrier"]["id"]
    sim = S.Simulation(code_dans=("quizz_nsi", "vacances"))
    ref = {"etat": etat}
    sim.ref = ref
    sim.reponses = {
        "cv_entrer_commun": lambda p: {"ok": True, "jeton_calendrier": "33333333-3333-4333-8333-333333333333", "pseudo": "Naïa", "proprio": "c0ffee",
                                       "calendrier": cal, "calendriers": [{"id": cal, "nom": etat["calendrier"]["nom"], "debut": etat["calendrier"]["debut"], "fin": etat["calendrier"]["fin"]}]},
        "commun_reprise": lambda p: {"ok": True, "fiche": {"pseudo": "Naïa", "avatar": AVATAR_ESSAI}},
        "cv_calendrier": lambda p: {"ok": True, "etat": ref["etat"]},
        "cv_classe": lambda p: {"ok": True, "classe": ref["etat"]["classe"]},
        "cv_reprise": lambda p: {"ok": True, "pseudo": "Naïa", "relie": True, "calendriers": []},
    }
    init = ("(() => { if (sessionStorage.getItem('essai:planque')) return; sessionStorage.setItem('essai:planque', '1');"
            " sessionStorage.setItem('compte-commun:session', JSON.stringify({ jeton: %s, jusqu: new Date(Date.now() + 864e5).toISOString(), pseudo: 'Naïa', appareil: false })); })();") % json.dumps(JETON_PLANQUE)
    return sim, init


def entrer_planque(nav, sim, init, largeur=390, theme="light", mouvement="no-preference"):
    ctx = sim.contexte(nav, largeur=largeur, theme=theme, mouvement=mouvement, init=ESPION + init)
    pg = sim.page(ctx)
    pg.get_by_role("button", name="Oui, c'est moi").click(timeout=15000)
    pg.locator("#carte button.route-balise").first.wait_for(timeout=15000)
    pg.wait_for_function("() => !!document.querySelector('#carte .route-avatar svg')", timeout=15000)
    pg.wait_for_timeout(200)
    return ctx, pg


def a2_avatar(nav):
    print("\n── A2. L'avatar : sans compte commun, avec la planque")
    etat = S.etat_invente(jours=32, aujourdhui=15, reussites=reussites_alternance(32, 15, manques=(4,)))
    sim, init = simulation_code(etat)
    ctx, pg = ouvrir(nav, sim, init, largeur=320)
    cr = pg.evaluate("window.__creations")
    t = pg.locator("body").inner_text()
    verifier(cr and cr[-1]["lignee"] == "esprit" and cr[-1]["taille"] == 56, f"sans le réglage : l'Esprit en capuche (et le margouillat), 56 px à 320 px ({cr[-1:]})")
    verifier("planque" not in t.lower() and "crédit" not in t.lower(), "sans le réglage : la page ne dit pas un mot de la planque ni des crédits (la base ne les donne pas encore)")
    n_lit = sum(1 for c in etat["cases"] if c["resultats"])
    ligne = f"{n_lit} balises rallumées · {etat['score']['jours_differents']} jours différents"
    verifier(ligne in t and "étoiles" not in t, f"la ligne de l'élève : « {ligne} » (aucun total d'étoiles, aucun rang)")
    capture(pg, "a2-sans-compte-commun-320")
    ctx.close()
    sim.fermer()
    # avec le réglage et la planque : l'avatar de la planque
    sim, init = simulation_planque(etat)
    for w, theme in ((320, "light"), (1440, "dark")):
        ctx, pg = entrer_planque(nav, sim, init, largeur=w, theme=theme)
        cr = pg.evaluate("window.__creations")
        t = pg.locator("body").inner_text()
        verifier(cr and cr[-1]["lignee"] == "humain" and cr[-1]["taille"] == (112 if w >= 1024 else 56), f"avec la planque ({w} px) : l'avatar de la planque, {112 if w >= 1024 else 56} px ({cr[-1:]})")
        verifier("Mon avatar et ma planque" in t and "Naïa" in t, f"avec la planque ({w} px) : la ligne de l'élève, avec le lien de sa planque")
        verifier(len(sim.appels_de("commun_reprise")) >= 1, "avec la planque : l'avatar vient de commun_reprise")
        capture(pg, f"a2-planque-{w}-{theme}")
        ok = not pg.evaluate(GEOMETRIE)
        verifier(ok, f"avec la planque ({w} px) : aucun chevauchement")
        ctx.close()
    verifier(not sim.erreurs and sim.hotes_permis()[0] and not sim.echouees, f"A2 : aucune erreur JavaScript ({sim.erreurs[:2]}), aucun autre hôte ({sim.hotes_permis()[1]})")
    sim.fermer()


# ──────────────────────────────────────────────────────────── A3 : la marche
def a3_marche(nav):
    print("\n── A3. La marche de l'avatar")
    for mode in ("alternance", "chaque_theme"):
        themes = S.THEMES_ESSAI[:3]
        if mode == "alternance":
            r1 = reussites_alternance(30, 10)
            r2 = dict(r1)
            r2[10] = [(1, 10)]
        else:
            r1 = {1: [(1, 1)], 5: [(1, 2)], 9: [(1, 3)]}
            r2 = dict(r1)
            r2[11] = [(1, 4)]   # le jour 4, sa deuxième branche : le chemin du jour
        e1 = S.etat_invente(jours=30 if mode == "alternance" else 16, aujourdhui=10 if mode == "alternance" else 4, mode=mode, themes=themes, reussites=r1)
        e2 = S.etat_invente(jours=30 if mode == "alternance" else 16, aujourdhui=10 if mode == "alternance" else 4, mode=mode, themes=themes, reussites=r2)
        for mouvement in ("no-preference", "reduce"):
            sim, init = simulation_code(e1)
            ctx, pg = ouvrir(nav, sim, init, largeur=320 if mouvement == "reduce" else 768, mouvement=mouvement)
            avant = pg.evaluate(LECTURE)
            sim.ref["etat"] = e2
            pg.evaluate("window.__etats = []")
            # le calendrier redemandé à la base (comme au retour d'une case jouée) : le retour du réseau le fait
            pg.evaluate("window.dispatchEvent(new Event('online'))")
            pg.wait_for_function("() => [...document.querySelectorAll('#carte button.route-balise')].some(b => /Tu es ici/.test(b.getAttribute('aria-label')) && b.dataset.n === '%d')" % (10 if mode == "alternance" else 11), timeout=15000)
            positions = []
            for i in range(8):
                l = pg.evaluate(LECTURE)
                positions.append((round(l["avatar"]["x"]), round(l["avatar"]["y"])))
                if mouvement != "reduce" and i in (1, 3, 5) and mode == "alternance":
                    capture(pg, f"a3-marche-{mode}-{i}")
                if mouvement != "reduce" and i in (1, 3, 5) and mode == "chaque_theme":
                    capture(pg, f"a3-marche-{mode}-{i}")
                pg.wait_for_timeout(180)
            pg.wait_for_timeout(1500)
            fin = pg.evaluate(LECTURE)
            etats = pg.evaluate("window.__etats")
            pos_fin = (round(fin["avatar"]["x"]), round(fin["avatar"]["y"]))
            pos_avant = (round(avant["avatar"]["x"]), round(avant["avatar"]["y"]))
            if mouvement == "reduce":
                verifier("marche" not in etats and positions[0] == pos_fin and pos_fin != pos_avant,
                         f"{mode}, mouvement réduit : l'avatar est posé à sa nouvelle place, sans marcher (états {etats}, {positions[0]} = {pos_fin})")
            else:
                distincts = len(set(positions))
                verifier("marche" in etats and etats[-1] in ("repos", "tres_content") and distincts >= 3 and pos_fin != pos_avant,
                         f"{mode} : l'avatar passe par « marche », va de {pos_avant} à {pos_fin} en {distincts} places vues, puis se repose ({etats})")
            verifier(not pg.evaluate(GEOMETRIE), f"{mode}, {mouvement} : après la marche, aucun chevauchement")
            if mouvement != "reduce":
                capture(pg, f"a3-arrivee-{mode}")
            ctx.close()
            verifier(not sim.erreurs and sim.hotes_permis()[0] and not sim.echouees, f"{mode}, {mouvement} : aucune erreur JavaScript, aucun autre hôte ({sim.erreurs[:2]})")
            sim.fermer()


# ──────────────────────────────────────────────────────────── A4 : le clavier, les vues
def a4_clavier(nav):
    print("\n── A4. Le clavier, le lecteur d'écran, les deux vues")
    etat = S.etat_invente(jours=12, aujourdhui=6, reussites=reussites_alternance(12, 6, manques=(2,)))
    sim, init = simulation_code(etat)
    ctx, pg = ouvrir(nav, sim, init, largeur=375)
    pg.get_by_role("button", name="Voir les cases").focus()
    vus = []
    for _ in range(len(etat["cases"])):
        pg.keyboard.press("Tab")
        vus.append(pg.evaluate("document.activeElement.dataset.n ? +document.activeElement.dataset.n : document.activeElement.textContent.trim()"))
    verifier(vus == [c["numero"] for c in etat["cases"]], f"Tab va de balise en balise, dans l'ordre des jours ({vus})")
    nom = pg.evaluate("document.querySelector('#carte button[data-n=\"6\"]').getAttribute('aria-label')")
    verifier(nom.startswith(("Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche", "Lundi", "Mardi")) and "la case du jour, à faire" in nom,
             f"le nom lu de la case du jour : « {nom} »")
    pg.locator('#carte button[data-n="6"]').focus()
    pg.keyboard.press("Enter")
    pg.locator(".voile .feuille[role=dialog]").wait_for(timeout=5000)
    verifier(pg.locator(".voile .niveau").count() == 3, "Entrée ouvre la fenêtre de la case (trois niveaux)")
    z = pg.evaluate("[getComputedStyle(document.querySelector('.voile')).zIndex, getComputedStyle(document.querySelector('.route-barre')).zIndex]")
    verifier(int(z[0]) > int(z[1]), f"la fenêtre passe devant la barre du bas ({z})")
    capture(pg, "a4-fenetre-375")
    pg.keyboard.press("Escape")
    verifier(pg.locator(".voile").count() == 0, "Échap referme la fenêtre")
    # la vue « Voir les cases » : celle d'avant (tuiles, « À faire maintenant », la grille), sans rien redemander
    n0 = len(sim.appels)
    pg.get_by_role("button", name="Voir les cases").click()
    pg.locator(".grille").wait_for(timeout=5000)
    t = pg.locator("body").inner_text()
    verifier("À faire maintenant" in t and "cases faites" in t and pg.locator(".grille .jour").count() == 12 and len(sim.appels) == n0,
             "« Voir les cases » : les tuiles, « À faire maintenant » et la grille d'avant, sans demande de plus à la base")
    verifier(pg.evaluate("document.activeElement.dataset.act") == "vue-route", "le focus va sur « Voir ma route »")
    capture(pg, "a4-vue-cases-375")
    pg.get_by_role("button", name="Voir ma route").click()
    pg.locator("#carte button.route-balise").first.wait_for(timeout=5000)
    verifier(len(sim.appels) == n0, "« Voir ma route » : la carte revient, sans demande de plus")
    # le clair et l'obscur, 320 px
    ctx.close()
    for theme in ("light", "dark"):
        ctx, pg = ouvrir(nav, sim, init, largeur=320, theme=theme)
        verifier(not pg.evaluate(GEOMETRIE), f"320 px, {theme} : rien ne déborde ni ne se recouvre")
        capture(pg, f"a4-320-{theme}", plein=True)
        ctx.close()
    verifier(not sim.erreurs and sim.hotes_permis()[0] and not sim.echouees, f"A4 : aucune erreur JavaScript ({sim.erreurs[:2]}), aucun autre hôte")
    sim.fermer()


# ──────────────────────────────────────────────────────────── A5 : la capacité
def a5_capacite(nav):
    print("\n── A5. La capacité : aucune demande de plus à la base")
    main_js = subprocess.run(["git", "-C", RACINE, "show", "6b78d2c:calendrier/eleve.js"], capture_output=True).stdout
    main_html = subprocess.run(["git", "-C", RACINE, "show", "6b78d2c:calendrier/index.html"], capture_output=True).stdout
    etat = S.etat_invente(jours=30, aujourdhui=12, reussites=reussites_alternance(30, 12))
    suites = {}
    for nom, rempl in (("avant", {"calendrier/eleve.js": main_js, "calendrier/index.html": main_html}), ("carte", {})):
        if nom == "avant" and not main_js:
            verifier(False, "A5 : la page d'avant (6b78d2c) n'a pas pu être lue dans Git")
            return
        sim, init = simulation_code(etat, rempl=rempl)
        ctx = sim.contexte(nav, largeur=390, init=init)
        pg = sim.page(ctx)
        pg.locator("#carte button.route-balise, .grille").first.wait_for(timeout=15000)
        pg.wait_for_timeout(1500)
        suites[nom] = [f for f, _ in sim.appels]
        ctx.close()
        sim.fermer()
    verifier(suites["avant"] == suites["carte"], f"la carte : les mêmes appels à la base que la page d'avant, dans le même ordre ({suites['carte']})")


# ──────────────────────────────────────────────────────────── A6 : les autres écrans, ceux d'avant
def a6_autres_ecrans(nav):
    print("\n── A6. Les écrans autres que le calendrier : ceux de la page d'avant (6b78d2c), au caractère près")
    main_js = subprocess.run(["git", "-C", RACINE, "show", "6b78d2c:calendrier/eleve.js"], capture_output=True).stdout
    main_html = subprocess.run(["git", "-C", RACINE, "show", "6b78d2c:calendrier/index.html"], capture_output=True).stdout
    if not main_js:
        return verifier(False, "A6 : la page d'avant (6b78d2c) n'a pas pu être lue dans Git")
    etat = S.etat_invente(jours=12, aujourdhui=6, reussites=reussites_alternance(12, 6))
    lien = {"ok": True, "nom": "Noël en essai", "enseignant": "Mme Essai", "debut": etat["calendrier"]["debut"], "fin": etat["calendrier"]["fin"], "inscriptions_ouvertes": True}
    for code_dans in (["quizz_nsi"], ["quizz_nsi", "vacances"]):
        regle = "avec le réglage" if "vacances" in code_dans else "sans le réglage"
        vus = {}
        for nom, rempl in (("avant", {"calendrier/eleve.js": main_js, "calendrier/index.html": main_html}), ("carte", {})):
            ecrans = {}
            # le lien d'un calendrier, sans session : l'accueil, puis « J'ai déjà un code » ou l'entrée du Calendrier
            sim = S.Simulation(code_dans=code_dans, remplacements=rempl)
            sim.reponses = {"cv_calendrier_par_code": lambda p: lien}
            ctx = sim.contexte(nav, largeur=390)
            pg = sim.page(ctx, "calendrier/?c=ABCD")
            pg.locator("#app .carte h2").first.wait_for(timeout=15000)
            # (l'adresse du serveur local, dont le port change d'un essai à l'autre, est remplacée par « @BASE@ »)
            ecrans["accueil"] = pg.evaluate("document.getElementById('app').innerHTML").replace(sim.base, "@BASE@")
            pg.locator("[data-act=connexion]").first.click()
            pg.locator("#code").wait_for(timeout=5000)
            ecrans["connexion"] = pg.evaluate("document.getElementById('app').innerHTML").replace(sim.base, "@BASE@")
            if "vacances" not in code_dans:
                pg.locator("[data-act=demarrer]").first.click()
                pg.locator("[data-act=nouveau]").first.click()
                pg.locator("#pseudo").wait_for(timeout=5000)
                ecrans["nouveau"] = pg.evaluate("document.getElementById('app').innerHTML").replace(sim.base, "@BASE@")
            ctx.close()
            sim.fermer()
            # une session : « Mon compte » (la fenêtre), et la fenêtre d'une case, ouverte depuis la grille des cases
            sim, init = simulation_code(etat, code_dans=code_dans, rempl=rempl)
            ctx = sim.contexte(nav, largeur=390, init=init)
            pg = sim.page(ctx)
            pg.locator("#carte button.route-balise, .grille").first.wait_for(timeout=15000)
            if pg.locator("[data-act=vue-cases]").count():
                pg.locator("[data-act=vue-cases]").click()
            pg.locator(".grille").wait_for(timeout=5000)
            pg.locator('.grille [data-act=case][data-n="6"]').click()
            pg.locator(".voile").wait_for(timeout=5000)
            ecrans["fenetre d'une case"] = pg.evaluate("document.querySelector('.voile').outerHTML").replace(sim.base, "@BASE@")
            pg.keyboard.press("Escape")
            pg.locator("[data-act=compte]").click()
            pg.locator(".voile").wait_for(timeout=5000)
            pg.wait_for_timeout(300)
            ecrans["mon compte"] = pg.evaluate("document.querySelector('.voile').outerHTML").replace(sim.base, "@BASE@")
            ctx.close()
            sim.fermer()
            vus[nom] = ecrans
        for e in vus["avant"]:
            verifier(vus["avant"][e] == vus["carte"][e], f"{regle} : l'écran « {e} » est celui d'avant, au caractère près")


def main():
    global CAP
    ap = argparse.ArgumentParser()
    ap.add_argument("--captures")
    ap.add_argument("--psql")
    ap.add_argument("--seulement", help="A1, A2, A3, A4, A5, A6 ou B")
    a = ap.parse_args()
    CAP = a.captures
    if CAP:
        os.makedirs(CAP, exist_ok=True)
    with sync_playwright() as pw:
        nav = pw.chromium.launch(args=S.ARGS_CHROMIUM)
        for nom, f in (("A1", a1_dessin), ("A2", a2_avatar), ("A3", a3_marche), ("A4", a4_clavier), ("A5", a5_capacite), ("A6", a6_autres_ecrans)):
            if not a.seulement or a.seulement == nom:
                f(nav)
        if a.psql and (not a.seulement or a.seulement == "B"):
            import test_calendrier_carte_base as B
            B.partie_b(nav, a.psql, verifier, CAP)
        nav.close()
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
