#!/usr/bin/env python3
"""Essai automatique des mini-jeux du Calendrier des vacances, un par type (T135), dans Chromium.

Usage (depuis la racine du dépôt) :
  python3 -I -B scripts/tests/test_calendrier_jeux.py [--captures DOSSIER]

Le test sert le dépôt en local et joue, avec le vrai moteur (calendrier/commun.js et jeux.js),
chaque niveau de chaque exercice des deux banques d'exemple :
  scripts/tests/calendrier/exemple-boucles.json        (les six premiers types)
  scripts/tests/calendrier/exemple-nouveaux-types.json (trace, combien, paniers, intrus, memo, bits)
Pour chaque type : une erreur volontaire d'abord (le retour doit être annoncé dans la zone aria-live et, T425,
entier à l'écran à 320 × 568 : défilement doux, ou dans la carte pour les paniers), puis la bonne réponse (son
retour aussi entier à l'écran), au doigt (clic) et au clavier (Entrée, flèches, Espace) ; la partie doit se
terminer avec son résultat. Puis le corrigé de chaque exercice, la reprise d'une partie gardée,
l'absence de défilement horizontal à 320 px (clair et obscur), et l'animation coupée quand
l'appareil demande moins de mouvement. Aucune requête ne sort de la machine.
L'échelle d'aide (T165) : pour chaque type où la réponse peut être montrée, trois essais faux ; pas de
coup de pouce avant le deuxième, « Voir la réponse » au troisième, la question revient une fois à la fin.
Enfin, les ligatures (T165) : chaque question des vraies banques (calendrier/exercices/) qui contient
`==`, `>=`, `!=`, `//`, `--`, `</`… est affichée (et sa seconde étape pour « erreur » et « compléter »,
puis le corrigé) ; chaque style de texte qui montre l'une de ces suites est dessiné avec et sans
ligatures (scripts/tests/ligatures.py) : le test échoue si l'élève voit un autre signe que celui à taper.
Il faut Playwright et Chromium. Code de retour : 0 si tout passe, 1 sinon.
"""
import argparse
import functools
import http.server
import json
import os
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ligatures import _STYLES, SEQUENCES, controler, ligature_active  # noqa: E402
import calendrier_reseau as R  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BANQUES = [os.path.join(RACINE, "scripts", "tests", "calendrier", f) for f in ("exemple-boucles.json", "exemple-nouveaux-types.json")]
HARNAIS = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Essai des mini-jeux</title><link rel="stylesheet" href="../assets/signal-commun.css"><link rel="stylesheet" href="calendrier.css"></head>
<body><main class="page"><div id="jeu"></div></main><script src="config.js"></script><script src="commun.js"></script><script src="jeux.js"></script>
<script>
window.FIN = null; window.SAUVE = null;
window.lancer = function (ex, niveau, sauvegarde, langage, tables) {
  window.FIN = null;
  if (window.PARTIE) window.PARTIE.arreter();
  var vieux = document.getElementById("jeu"), neuf = document.createElement("div"); neuf.id = "jeu"; vieux.replaceWith(neuf);
  window.PARTIE = CV.jouer(document.getElementById("jeu"), { exercice: ex, niveau: niveau, langage: langage || "python", tables: tables || null, titreCase: "essai",
    sauvegarde: sauvegarde || null, surSauver: function (g) { window.SAUVE = g; }, surFin: function (r) { window.FIN = r; }, surQuitter: function () {} });
};
</script></body></html>"""

ECHECS = []
DEJA_LIG = {}  # les styles de texte déjà dessinés avec et sans ligatures


def verifier(cond, quoi):
    if not cond:
        ECHECS.append(quoi)
    return cond


def servir():
    class Silencieux(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    gestion = functools.partial(Silencieux, directory=RACINE)
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), gestion)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d" % s.server_address[1]


def etat(page):
    return page.evaluate("document.getElementById('jeu').cvEtat()")


ZONE_ANNONCE = "#jeu > [role=status][aria-live]"
# T425 (H1, règle R-C7 de la Critique T422) : le retour qu'on doit lire est entier à l'écran (ou, s'il est plus haut
# que l'écran, son début est en haut), après le défilement doux de la page ; aux paniers, dans la carte touchée
RETOUR_VU = """() => { const c = document.querySelector('#jeu .retour-carte') || document.querySelector('#jeu .retour-jeu');
  if (!c || !c.textContent.trim()) return null;
  const r = c.getBoundingClientRect(), h = window.innerHeight;
  return { haut: Math.round(r.top), bas: Math.round(r.bottom), h: h, entier: r.top >= -0.5 && (r.bottom <= h + 0.5 || r.top <= 0.5) }; }"""


def annonce(page):
    """Ce que le lecteur d'écran entend : la zone d'annonce du jeu (T425 : elle ne se redessine pas ; vidée au geste,
    remplie 60 ms après)."""
    try:
        page.wait_for_function(f"() => {{ const z = document.querySelector('{ZONE_ANNONCE}'); return !!z && z.textContent.trim() !== ''; }}", timeout=2000)
    except Exception:  # noqa: BLE001 (la vérification qui suit le dit)
        pass
    return page.text_content(ZONE_ANNONCE) or ""


def retour_vu(page):
    """Où est le retour, une fois le défilement fini (1,5 s au plus)."""
    try:
        page.wait_for_function(f"() => {{ const v = ({RETOUR_VU})(); return !!v && v.entier; }}", timeout=1500)
    except Exception:  # noqa: BLE001
        pass
    return page.evaluate(f"({RETOUR_VU})()")


def faute(page, t, it, s):
    """Une erreur volontaire ; renvoie False si le type n'en permet pas ici."""
    if t == "vraifaux":
        page.click("[data-j=vf][data-v='%d']" % (0 if it["reponse"] else 1))
    elif t == "sortie" and "options" in it:
        page.click("[data-j=opt][data-k='%d']" % ((it["bonne"] + 1) % 4))
    elif t == "sortie":
        page.fill("#rep", "pas ça")
        page.press("#rep", "Enter")
    elif t == "erreur":
        page.click("[data-j=ligne][data-i='%d']" % ((it["ligne"] + 1) % len(it["lignes"])))
    elif t == "associer":
        page.click("[data-j=ag][data-i='0']")
        page.click("[data-j=ad][data-i='1']")
    elif t == "trace":
        champs = page.locator("input.cellule")
        for k in range(champs.count()):
            champs.nth(k).fill("999")
        champs.nth(0).press("Enter")
    elif t == "combien":
        page.click("[data-j=verifier]")
    elif t == "paniers":
        i = s["ordre"][0]
        page.click("[data-j=panier][data-i='%d'][data-p='%d']" % (i, 1 - it["cartes"][i]["panier"]))
    elif t == "intrus":
        page.click("[data-j=intrus][data-k='%d']" % ((it["intrus"] + 1) % len(it["elements"])))
    elif t == "bits":
        page.click("[data-j=verifier]")
    else:
        return False
    return True


def juste(page, t, it, s):
    """Un geste juste (au doigt ou au clavier)."""
    if t == "vraifaux":
        page.click("[data-j=vf][data-v='%d']" % (1 if it["reponse"] else 0))
    elif t == "sortie" and "options" in it:
        page.click("[data-j=opt][data-k='%d']" % it["bonne"])
    elif t == "sortie":
        page.fill("#rep", it["reponse"])
        page.press("#rep", "Enter")
    elif t == "associer":
        for i in range(len(it["paires"])):
            if str(i) not in (s.get("trouves") or {}):
                page.click("[data-j=ag][data-i='%d']" % i)
                page.click("[data-j=ad][data-i='%d']" % i)
                return
    elif t == "erreur":
        if s["phase"] == 1:
            page.click("[data-j=ligne][data-i='%d']" % it["ligne"])
        else:
            page.click("[data-j=corr][data-k='%d']" % it["bonne"])
    elif t == "ordre":
        k = len(s["ordre"])
        if k < len(it["lignes"]):
            page.click("[data-j=placer][data-i='%d']" % s["reserve"].index(k))
        else:
            page.click("[data-j=verifier]")
    elif t == "completer":
        for d, tr in enumerate(it["trous"]):
            page.click("[data-j=trou][data-d='%d']" % d)
            page.click("[data-j=jeton][data-k='%d']" % tr["bonne"])
        page.click("[data-j=verifier]")
    elif t == "trace":
        for r, ligne in enumerate(it["tours"]):
            for c, v in enumerate(ligne):
                champ = page.locator("input.cellule[data-cle='%d-%d']" % (r, c))
                if champ.count():
                    signe = page.locator("[data-j=signe][data-cle='%d-%d']" % (r, c))
                    if v.startswith("-") and signe.count():
                        # un nombre négatif sans signe moins au clavier : la valeur, puis le bouton ±
                        champ.fill(v[1:])
                        signe.click()
                        verifier(page.input_value("input.cellule[data-cle='%d-%d']" % (r, c)) == v, "trace : le bouton ± change le signe")
                    else:
                        champ.fill(("'%s'" % v) if not v.lstrip("-").isdigit() and r == 0 else v)  # des guillemets acceptés
        page.locator("input.cellule").last.press("Enter")
    elif t == "combien":
        page.focus("#valeur")
        n = s["n"]
        while n != it["reponse"]:
            if abs(it["reponse"] - n) >= 10:
                page.keyboard.press("PageUp" if it["reponse"] > n else "PageDown")
                n += 10 if it["reponse"] > n else -10
            else:
                page.keyboard.press("ArrowUp" if it["reponse"] > n else "ArrowDown")
                n += 1 if it["reponse"] > n else -1
        verifier(page.get_attribute("#valeur", "aria-valuenow") == str(it["reponse"]), "combien : aria-valuenow suit le compteur")
        page.click("[data-j=verifier]")
    elif t == "paniers":
        i = [k for k in s["ordre"] if str(k) not in {str(x) for x in (s.get("places") or {})}][0]
        page.click("[data-j=panier][data-i='%d'][data-p='%d']" % (i, it["cartes"][i]["panier"]))
    elif t == "intrus":
        if s["phase"] == 1:
            page.click("[data-j=intrus][data-k='%d']" % it["intrus"])
        else:
            page.click("[data-j=pourquoi][data-k='%d']" % it["pourquoi"]["bonne"])
    elif t == "memo":
        cartes, trouves = s["cartes"], s.get("trouves") or {}
        if len(s["ouvertes"]) == 1:
            p0 = cartes[s["ouvertes"][0]][0]
            k = [j for j, c in enumerate(cartes) if c[0] == p0 and j != s["ouvertes"][0]][0]
            page.click("[data-j=memo][data-k='%d']" % k)
            return
        libres = [j for j, c in enumerate(cartes) if str(c[0]) not in trouves]
        if not trouves and s["coups"] == 0:
            # un premier coup raté, volontaire : deux cartes de paires différentes
            a = libres[0]
            b = [j for j in libres if cartes[j][0] != cartes[a][0]][0]
            page.click("[data-j=memo][data-k='%d']" % a)
            page.click("[data-j=memo][data-k='%d']" % b)
            verifier("pas une paire" in annonce(page), "memo : le coup raté est annoncé")
            return
        page.click("[data-j=memo][data-k='%d']" % libres[0])
    elif t == "bits":
        for i, b in enumerate(it["reponse"]):
            on = s["bits"][i] == "1"
            if (b == "1") != on:
                bouton = page.locator("[data-j=bit][data-i='%d']" % i)
                if i % 2:
                    bouton.focus()
                    page.keyboard.press("Space")  # au clavier
                else:
                    bouton.click()
                verifier(page.get_attribute("[data-j=bit][data-i='%d']" % i, "aria-pressed") == ("true" if b == "1" else "false"), "bits : aria-pressed suit l'ampoule")
                return
        page.click("[data-j=verifier]")


def jouer(page, ex, niveau, nom):
    page.evaluate("([ex, n]) => lancer(ex, n)", [ex, niveau])
    erreur_faite = False
    for _ in range(400):
        fin = page.evaluate("window.FIN")
        if fin:
            verifier(fin["reussi"] and fin["etoiles"] == niveau, f"{nom} : résultat de fin {fin}")
            return fin
        e = etat(page)
        t, it, s = e["type"], e["item"], e["s"]
        if e["fini"]:
            page.click("[data-j=suivant]")
            continue
        if not erreur_faite:
            erreur_faite = True
            if faute(page, t, it, s):
                verifier(annonce(page).strip() != "", f"{nom} : l'erreur volontaire n'est pas annoncée (aria-live)")
                v = retour_vu(page)
                verifier(bool(v and v["entier"]), f"{nom} : le retour de l'erreur volontaire n'est pas entier à l'écran à 320 × 568 ({v})")
                continue
        juste(page, t, it, s)
        if page.evaluate("!window.FIN && document.getElementById('jeu').cvEtat().fini"):
            v = retour_vu(page)
            verifier(bool(v and v["entier"]), f"{nom} : le retour de la bonne réponse n'est pas entier à l'écran à 320 × 568 ({v})")
        if not page.evaluate("window.FIN"):
            # le focus reste dans le jeu après un geste (jamais renvoyé au début de la page)
            verifier(page.evaluate("!!document.activeElement && document.getElementById('jeu').contains(document.activeElement)"), f"{nom} : focus perdu après un geste ({t})")
    verifier(False, f"{nom} : la partie ne se termine pas")
    return None


def ligatures_banques(page):
    """Chaque question des vraies banques qui contient une suite à ligature, à chaque étape où du code se
    montre (relevé des styles dans la page, en une fois), puis chaque style distinct dessiné avec et sans ligatures."""
    dossier = os.path.join(RACINE, "calendrier", "exercices")
    a_voir = []
    for nom in sorted(os.listdir(dossier)):
        if not nom.endswith(".json") or nom.count(".") > 1 or nom in ("catalogue.json", "exercice.schema.json"):
            continue
        banque = json.load(open(os.path.join(dossier, nom), encoding="utf-8"))
        langage = banque.get("theme", {}).get("langage", "python")
        ft = os.path.join(dossier, nom[:-5] + ".tables.json")
        tables = json.load(open(ft, encoding="utf-8"))["tables"] if os.path.exists(ft) else None
        for ex in banque["exercices"]:
            questions = []
            for n, nv in enumerate(ex["niveaux"], 1):
                for k, it in enumerate(nv["items"], 1):
                    if any(sq in json.dumps(it, ensure_ascii=False) for sq in SEQUENCES):
                        questions.append([n, k])
            if questions:
                a_voir.append({"ex": ex, "langage": langage, "tables": tables, "questions": questions})
    releves = page.evaluate("""([lots, styles, sequences]) => {
      const relever = eval(styles), out = [];
      const garder = (quoi) => relever(["#jeu", sequences]).forEach(st => out.push(Object.assign(st, { quoi })));
      const clic = (sel) => { const b = document.querySelector(sel); if (b) b.click(); };
      for (const lot of lots) {
        const ex = lot.ex;
        for (const [n, k] of lot.questions) {
          const it = ex.niveaux[n - 1].items[k - 1], seul = JSON.parse(JSON.stringify(ex)), quoi = ex.id + " N" + n + " Q" + k;
          seul.niveaux[n - 1].items = [it];
          lancer(seul, n, null, lot.langage, lot.tables);
          garder(quoi);
          if (ex.type === "erreur") { clic("[data-j=ligne][data-i='" + it.ligne + "']"); garder(quoi + " (corrections)"); }
          if (ex.type === "completer") for (let d = 1; d < it.trous.length; d++) { clic("[data-j=trou][data-d='" + d + "']"); garder(quoi + " (pièces)"); }
        }
        document.getElementById("jeu").innerHTML = CV.corrige(ex, lot.langage, lot.tables);
        garder(ex.id + " (corrigé)");
      }
      return out;
    }""", [a_voir, _STYLES, SEQUENCES])
    defauts = {}
    for st in releves:
        if st["cle"] not in DEJA_LIG:
            DEJA_LIG[st["cle"]] = ligature_active(page, st["props"], st["suites"])[0]
        if DEJA_LIG[st["cle"]]:
            police = st["props"]["fontFamily"].split(",")[0]
            defauts.setdefault((st["ou"], police), (st["quoi"], st["exemple"], set()))[2].update(st["suites"])
    for (ou, police), (quoi, exemple, suites) in sorted(defauts.items()):
        verifier(False, f"ligatures : {police} dessine {' '.join(sorted(suites))} en un seul signe dans « {ou} » (par exemple {quoi} : {exemple!r})")
    return sum(len(lot["questions"]) for lot in a_voir)


def faute_echelle(page, t, it, s):
    """Un essai faux qui compte, répétable (pour l'échelle d'aide)."""
    if t == "ordre":
        if s["reserve"]:
            for k in sorted(range(len(s["reserve"])), reverse=True):
                page.click("[data-j=placer][data-i='%d']" % k)
            if etat(page)["s"]["ordre"] == list(range(len(it["lignes"]))):  # par malchance dans l'ordre : on échange
                page.click("[data-j=retirer][data-i='0']")
                page.click("[data-j=placer][data-i='0']")
        page.click("[data-j=verifier]")
    elif t == "completer":
        for d, tr in enumerate(it["trous"]):
            page.click("[data-j=trou][data-d='%d']" % d)
            page.click("[data-j=jeton][data-k='%d']" % ((tr["bonne"] + 1) % len(tr["options"])))
        page.click("[data-j=verifier]")
    elif t == "bits":
        page.click("[data-j=bit][data-i='0']")  # une ampoule allumée : jamais la bonne réponse seule
        if etat(page)["s"]["bits"] == it["reponse"]:
            page.click("[data-j=bit][data-i='1']")
        page.click("[data-j=verifier]")
    elif t == "combien" and s["n"] == it["reponse"]:
        page.click("[data-j=plus][data-v='1']" if it["reponse"] < it["max"] else "[data-j=plus][data-v='-1']")
        page.click("[data-j=verifier]")
    else:
        return faute(page, t, it, s)
    return True


def echelle(page, exercices, mode):
    """L'échelle d'aide (T165) : pas de coup de pouce avant 2 essais faux ; « Voir la réponse » après 3, pour
    les types où la réponse ne se trouve pas seule par élimination ; la question revient une fois à la fin."""
    vus = set()
    for ex in exercices:
        t = ex["type"]
        if t not in ("sortie", "erreur", "completer", "ordre", "associer", "trace", "combien", "bits") or t in vus:
            continue
        for n, nv in enumerate(ex["niveaux"], 1):
            k = next((k for k, it in enumerate(nv["items"]) if t != "sortie" or "options" not in it), None)
            if k is None:
                continue
            vus.add(t)
            nom = f"{mode} échelle d'aide {ex['id']} ({t}) niveau {n}"
            seul = json.loads(json.dumps(ex))
            seul["niveaux"][n - 1]["items"] = [nv["items"][k], nv["items"][(k + 1) % len(nv["items"])]]
            page.evaluate("([ex, n]) => lancer(ex, n)", [seul, n])
            it = nv["items"][k]
            for essai in (1, 2, 3):
                e = etat(page)
                faute_echelle(page, t, e["item"], e["s"])
                aide = page.locator("[data-j=aide]").count()
                voir = page.locator("[data-j=devoiler]").count()
                if essai == 1:
                    verifier(aide == 0 and voir == 0, f"{nom} : une aide dès le premier essai faux")
                if essai == 2:
                    verifier(aide == (1 if it.get("aides") else 0) and voir == 0, f"{nom} : après 2 essais faux, coup de pouce {aide}, réponse {voir}")
                if essai == 3:
                    verifier(voir == 1, f"{nom} : pas de « Voir la réponse » après 3 essais faux")
            if not page.locator("[data-j=devoiler]").count():
                break
            page.click("[data-j=devoiler]")
            e = etat(page)
            verifier(e["fini"] and "Voici la réponse" in annonce(page), f"{nom} : la réponse n'est pas montrée")
            if t == "sortie":
                verifier(page.input_value("#rep") == str(it["reponse"]), f"{nom} : la réponse tapée n'est pas montrée")
            file = page.evaluate("window.SAUVE.file")
            verifier(len(file) == 3 and file[-1] == 0, f"{nom} : la question ne revient pas à la fin ({file})")
            fin = None
            for _ in range(200):
                fin = page.evaluate("window.FIN")
                if fin:
                    break
                e = etat(page)
                if e["fini"]:
                    page.click("[data-j=suivant]")
                    continue
                juste(page, e["type"], e["item"], e["s"])
            verifier(fin and fin["reussi"] and fin["coups"] >= 1 and fin["ratees"] >= 3, f"{nom} : fin de partie {fin}")
            break
    verifier(len(vus) == 8, f"échelle d'aide : types essayés {sorted(vus)}")


def preambule(page):
    """T408 : le préambule replié (la classe Noeud), la numérotation qui continue, les retours propres, les en-têtes
    d'« associer », le code d'un « mémo » sans executer. Questions de scripts/tests/test_calendrier_exercices.py."""
    from test_calendrier_exercices import banque_preambule
    b = banque_preambule()
    par_type = {ex["type"]: ex for ex in b["exercices"]}
    for t, ex in par_type.items():
        page.evaluate("([ex, n]) => lancer(ex, n)", [ex, 1])
        nom = f"préambule ({t})"
        verifier(page.locator("details.preambule:not([open])").count() == 1, f"{nom} : un préambule, replié")
        titre = page.inner_text("details.preambule summary").strip()
        attendu = {"associer": "Au début de chaque programme", "memo": "Au début de chaque programme", "intrus": "Au début de chaque programme",
                   "ordre": "Lignes 1 à 5, déjà en place : la classe Noeud"}.get(t, "Lignes 1 à 5 : la classe Noeud")
        verifier(titre.startswith(attendu), f"{nom} : titre {titre!r}")
        if t in ("sortie", "erreur", "completer", "trace", "combien", "vraifaux"):
            premier = page.evaluate("[...document.querySelectorAll('#zone .code')].filter(c => !c.closest('details'))[0].querySelector('.num').textContent")
            verifier(premier == "6", f"{nom} : le code commence à la ligne {premier}, et non 6")
        # au clavier : Tab jusqu'au résumé, puis Entrée ; il reste ouvert après un geste dans le jeu
        page.focus("details.preambule summary")
        page.keyboard.press("Enter")
        verifier(page.locator("details.preambule[open]").count() == 1, f"{nom} : Entrée n'ouvre pas le préambule")
        verifier(page.locator("details.preambule[open] .code .num").first.inner_text() == "1", f"{nom} : le préambule ouvert commence à 1")
        page.wait_for_timeout(50)
    # erreur : les numéros dits par la page sont ceux de l'écran
    page.evaluate("([ex, n]) => lancer(ex, n)", [par_type["erreur"], 1])
    page.click("[data-j=ligne][data-i='0']")
    verifier("La ligne 6 est correcte" in annonce(page), f"préambule (erreur) : {annonce(page)!r}")
    page.click("details.preambule summary")
    page.wait_for_timeout(50)
    page.click("[data-j=ligne][data-i='1']")
    verifier("ligne 7" in annonce(page) and page.locator("details.preambule[open]").count() == 1, "préambule (erreur) : ligne 7, préambule resté ouvert après le geste")
    verifier("Choisis la bonne correction de la ligne 7" in page.inner_text("#zone"), "préambule (erreur) : la consigne de correction cite la ligne 7")
    # combien : retour par réponse, puis retour de la question
    page.evaluate("([ex, n]) => lancer(ex, n)", [par_type["combien"], 1])
    for _ in range(3):
        page.click("[data-j=plus][data-v='1']")
    page.click("[data-j=verifier]")
    verifier(annonce(page).startswith("À revoir : Ce n'est pas 3. As-tu compté la racine ?"), f"combien, retour par réponse : {annonce(page)!r}")
    page.click("[data-j=plus][data-v='1']")
    page.click("[data-j=plus][data-v='1']")
    page.click("[data-j=verifier]")
    verifier(annonce(page).startswith("À revoir : Ce n'est pas 5. Compte chaque Noeud( du code."), f"combien, retour de la question : {annonce(page)!r}")
    # combien sans code, avec un arbre : plus jamais « à chaque tour »
    sans = json.loads(json.dumps(par_type["combien"]))
    sans.pop("preambule")
    for nv in sans["niveaux"]:
        q = nv["items"][0]
        for k in ("code", "verifier", "retour", "retours_par_reponse"):
            q.pop(k)
        q["arbre"] = {"v": "A", "g": {"v": "B"}, "d": {"v": "C", "g": {"v": "D"}}}
    page.evaluate("([ex, n]) => lancer(ex, n)", [sans, 1])
    page.click("[data-j=verifier]")
    verifier(annonce(page).startswith("À revoir : Ce n'est pas 0. Recompte sur le dessin, pas à pas."), f"combien sur un dessin : {annonce(page)!r}")
    # sortie à taper : retour par réponse (écrit autrement), puis retour de la question
    page.evaluate("([ex, n]) => lancer(ex, n)", [par_type["sortie"], 1])
    page.fill("#rep", " 5   1 ")
    page.press("#rep", "Enter")
    verifier("Lequel des deux s'affiche en premier ?" in annonce(page), f"sortie, retour par réponse : {annonce(page)!r}")
    page.fill("#rep", "1, 5")
    page.press("#rep", "Enter")
    # T425 (M9) : la réponse tapée est citée entre guillemets, avec ses espaces insécables
    o, f = chr(0xAB) + chr(0xA0), chr(0xA0) + chr(0xBB)
    verifier(f"Ce n'est pas {o}1, 5{f}. Suis chaque flèche depuis la racine." in annonce(page), f"sortie, retour de la question : {annonce(page)!r}")
    # T425 : une écriture juste autrement (« formes ») : son retour seul, sans « Ce n'est pas » ; clés sans la casse
    # ni les espaces autour de « = » ; une longue réponse sans espace se replie dans le retour, sans défilement
    ex = json.loads(json.dumps(par_type["sortie"]))
    q = ex["niveaux"][0]["items"][0]
    q["retours_par_reponse"] = {"1 et 5": "Tes deux valeurs sont les bonnes. Mais print écrit-il le mot et ?", "g = 1, d = 5": "Que fait print des noms des variables ?"}
    q["formes"] = ["1 et 5", "g = 1, d = 5"]
    page.evaluate("([ex, n]) => lancer(ex, n)", [ex, 1])
    for tape in ("1 ET 5", "G=1,d=5"):
        page.fill("#rep", tape)
        page.press("#rep", "Enter")
        a = annonce(page)
        verifier(a.startswith("À revoir : ") and "Ce n'est pas" not in a and ("le mot et" in a or "noms des variables" in a), f"sortie, forme « {tape} » : {a!r}")
    page.fill("#rep", "x" * 60)
    page.press("#rep", "Enter")
    verifier(o + "x" * 60 + f in annonce(page) and page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "sortie : une longue réponse citée, sans défilement horizontal")
    # associer : les en-têtes de la question, dans la consigne et au-dessus des listes
    page.evaluate("([ex, n]) => lancer(ex, n)", [par_type["associer"], 1])
    verifier(page.locator(".colonnes h3").all_text_contents() == ["Les programmes", "Ce qu'ils affichent"] and "Touche un élément de « Les programmes »" in page.inner_text("#zone"),
             "associer : en-têtes propres à la question")
    # mémo : code_gauche montre du code sans l'exécuter
    memo = json.loads(json.dumps(par_type["memo"]))
    for nv in memo["niveaux"]:
        nv["items"][0].pop("executer")
        nv["items"][0]["code_gauche"] = True
    page.evaluate("([ex, n]) => lancer(ex, n)", [memo, 1])
    s = etat(page)["s"]
    k = [j for j, c in enumerate(s["cartes"]) if c[1] == 0][0]
    page.click("[data-j=memo][data-k='%d']" % k)
    verifier(page.locator(".memo-carte.ouverte code.mono .lc").count() >= 1, "mémo : code_gauche montre la carte en code")
    # le corrigé : le préambule replié, une fois par question, et le code qui continue à 6
    page.evaluate("ex => { document.getElementById('jeu').innerHTML = CV.corrige(ex, 'python'); }", par_type["erreur"])
    verifier(page.locator(".corrige-item details.preambule").count() == 3, "corrigé : un préambule replié par question (« Avec l'erreur » et « Corrigé » le partagent)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--captures")
    a = ap.parse_args()
    url = servir()
    exercices = [ex for f in BANQUES for ex in json.load(open(f, encoding="utf-8"))["exercices"]]
    types_vus = set()
    with sync_playwright() as p:
        nav = R.lancer(p)  # derrière le mandataire témoin : rien ne sort (T425)
        for mode in ("light", "dark"):
            # T425 : 320 × 568, le plus petit téléphone (avant : 760 de haut), pour que le retour sous l'écran se voie
            ctx = R.surveiller(nav.new_context(viewport={"width": 320, "height": 568}, color_scheme=mode, reduced_motion="reduce" if mode == "dark" else "no-preference"))
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
            ctx.route(url + "/calendrier/__essai__.html", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=HARNAIS))
            page = ctx.new_page()
            erreurs = []
            page.on("pageerror", lambda e: erreurs.append(str(e)))
            page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
            page.goto(url + "/calendrier/__essai__.html")
            for ex in exercices:
                for niveau in (1, 2, 3):
                    nom = f"{mode} {ex['id']} ({ex['type']}) niveau {niveau}"
                    page.evaluate("([ex, n]) => lancer(ex, n)", [ex, niveau])
                    largeur = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                    verifier(largeur <= 0, f"{nom} : défilement horizontal de {largeur} px à 320 px")
                    petits = page.evaluate("""[...document.querySelectorAll('#jeu button:not(.trou):not(.ligne), #jeu input')].filter(b => {
                        const r = b.getBoundingClientRect(); return r.width > 0 && (r.height < 43.5 || r.width < 43.5); }).map(b => b.outerHTML.slice(0, 60))""")
                    verifier(not petits, f"{nom} : cibles de moins de 44 px : {petits[:2]}")
                    for d in controler(page, "#jeu", DEJA_LIG):
                        verifier(False, f"{nom} : ligatures de {d['police']} ({' '.join(d['suites'])}) dans « {d['ou']} »")
                    if a.captures and niveau == 1:
                        page.screenshot(path=os.path.join(a.captures, f"jeu-{ex['type']}-{mode}.png"), full_page=True)
                    jouer(page, ex, niveau, nom)
                    types_vus.add(ex["type"])
                # le corrigé de l'exercice
                page.evaluate("ex => { document.getElementById('jeu').innerHTML = CV.corrige(ex, 'python'); }", ex)
                verifier(page.locator(".corrige-item").count() >= 3, f"{mode} {ex['id']} : corrigé incomplet")
                if a.captures:
                    page.screenshot(path=os.path.join(a.captures, f"corrige-{ex['type']}-{mode}.png"), full_page=True)
            echelle(page, exercices, mode)
            preambule(page)
            # la reprise d'une partie gardée (un « memo » à moitié joué)
            memo = [ex for ex in exercices if ex["type"] == "memo"][0]
            page.evaluate("([ex, n]) => lancer(ex, n)", [memo, 1])
            s = etat(page)["s"]
            k = [j for j, c in enumerate(s["cartes"]) if c[0] == s["cartes"][0][0] and j != 0][0]
            page.click("[data-j=memo][data-k='0']")
            page.click("[data-j=memo][data-k='%d']" % k)
            sauve = page.evaluate("window.SAUVE")
            page.evaluate("([ex, n, g]) => lancer(ex, n, g)", [memo, 1, sauve])
            verifier(page.locator(".memo-carte.ok").count() == 2, f"{mode} : la paire trouvée est gardée à la reprise")
            # le mouvement : « secoue » coupé quand l'appareil le demande
            so = [ex for ex in exercices if ex["type"] == "sortie"][0]
            page.evaluate("([ex, n]) => lancer(ex, n)", [so, 1])
            it = etat(page)["item"]
            page.click("[data-j=opt][data-k='%d']" % ((it["bonne"] + 1) % 4))
            anim = page.evaluate("getComputedStyle(document.querySelector('#zone')).animationName")
            verifier(anim == ("none" if mode == "dark" else "secoue"), f"{mode} : animation « secoue » attendue {'coupée' if mode == 'dark' else 'jouée'} ({anim})")
            if mode == "light":
                vues = ligatures_banques(page)
                verifier(vues > 100, f"ligatures : seulement {vues} questions avec un opérateur dans les banques")
            verifier(not erreurs, f"{mode} : erreurs dans la console : {erreurs[:3]}")
            ctx.close()
        nav.close()
    R.bilan(verifier)
    manquants = {"associer", "erreur", "vraifaux", "sortie", "ordre", "completer", "trace", "combien", "paniers", "intrus", "memo", "bits"} - types_vus
    verifier(not manquants, f"types jamais joués : {sorted(manquants)}")
    for e in ECHECS:
        print("ÉCHEC", e)
    print(f"{len(types_vus)} types joués, {len(exercices) * 3 * 2} parties, {len(ECHECS)} échec(s)")
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
