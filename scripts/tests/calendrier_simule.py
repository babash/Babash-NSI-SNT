#!/usr/bin/env python3
"""Outils des essais de la page élève du Calendrier sur une base SIMULÉE (T426) : ni base réelle, ni base locale,
ni réseau. Les données sont inventées.

- Un serveur local (127.0.0.1, port libre) sert les fichiers du dépôt, avec des remplacements (reglages.js réglé pour
  l'essai, un autre eleve.js pour rejouer un essai sur une version d'avant) et répond aux fonctions de la base
  (POST /rest/v1/rpc/<fonction>) par ce que l'essai lui dit de répondre (Simulation.reponses).
- La page s'ouvre à http://127.0.0.1:<port>/calendrier/?api=http://127.0.0.1:<port> (commun.js n'accepte ?api= que
  sur localhost) ; le compte commun (assets/compte-commun.js), qui n'accepte qu'une adresse https://….supabase.co, est
  configuré sur une adresse d'essai, interceptée par Playwright et servie par le même serveur local : elle ne sort
  jamais du navigateur.
- Chromium est lancé avec une règle de résolution qui ne connaît aucun nom (« MAP * ~NOTFOUND »), sauf 127.0.0.1 :
  une demande qui échapperait aux routes échoue sur place. Chaque essai vérifie à la fin qu'aucune demande n'est
  partie vers un autre hôte que le serveur local (et l'adresse d'essai interceptée), et qu'aucune n'a échoué.
"""
import http.server
import json
import os
import re
import threading
import urllib.error
import urllib.request
import urllib.parse

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
FAUX_PROJET = "https://essaicarte.supabase.co"   # jamais résolu : intercepté par Playwright, servi par le serveur local
ARGS_CHROMIUM = ["--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"]


class Simulation:
    """Le serveur local et ce qu'il répond. reponses : {fonction: f(params) -> objet JSON | (statut, corps, type)}."""

    def __init__(self, code_dans=("quizz_nsi",), remplacements=None):
        self.reponses = {}
        self.relai = None         # l'adresse d'un serveur d'essai sur une base locale, pour ce que reponses ne dit pas
        self.appels = []          # (fonction, params), dans l'ordre
        self.remplacements = dict(remplacements or {})
        r = open(os.path.join(RACINE, "reglages.js"), encoding="utf-8").read()
        r = re.sub(r"COMPTE_COMMUN_CODE_DANS:\s*\[[^\]]*\]", "COMPTE_COMMUN_CODE_DANS: " + json.dumps(list(code_dans)), r)
        r = re.sub(r'url:\s*"https://[a-z0-9]+\.supabase\.co"', 'url: "' + FAUX_PROJET + '"', r)
        self.remplacements.setdefault("reglages.js", r.encode("utf-8"))
        sim = self

        class Gestion(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def envoyer(self, statut, corps, typ):
                self.send_response(statut)
                self.send_header("Content-Type", typ)
                self.send_header("Content-Length", str(len(corps)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Headers", "*")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(corps)

            def do_OPTIONS(self):
                self.envoyer(204, b"", "text/plain")

            def do_GET(self):
                chemin = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).lstrip("/")
                if chemin == "" or chemin.endswith("/"):
                    chemin += "index.html"
                if chemin in sim.remplacements:
                    corps = sim.remplacements[chemin]
                else:
                    f = os.path.normpath(os.path.join(RACINE, chemin))
                    if not f.startswith(RACINE + os.sep) or not os.path.isfile(f):
                        return self.envoyer(404, b"absent", "text/plain")
                    corps = open(f, "rb").read()
                ext = os.path.splitext(chemin)[1]
                typ = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
                       ".json": "application/json", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".png": "image/png"}.get(ext, "application/octet-stream")
                self.envoyer(200, corps, typ)

            def do_POST(self):
                m = re.fullmatch(r"/rest/v1/rpc/([a-z_]+)", urllib.parse.urlsplit(self.path).path)
                n = int(self.headers.get("Content-Length") or 0)
                params = json.loads(self.rfile.read(n) or b"{}") if n else {}
                if not m:
                    return self.envoyer(404, b"absent", "text/plain")
                fn = m.group(1)
                sim.appels.append((fn, params))
                f = sim.reponses.get(fn)
                if f is None and sim.relai:
                    # une base Postgres LOCALE derrière (scripts/calendrier_serveur_essai.py) : la demande lui est passée
                    req = urllib.request.Request(sim.relai + self.path, data=json.dumps(params).encode(), headers={"Content-Type": "application/json"}, method="POST")
                    try:
                        with urllib.request.urlopen(req, timeout=30) as rep:
                            return self.envoyer(rep.status, rep.read(), "application/json")
                    except urllib.error.HTTPError as e:
                        return self.envoyer(e.code, e.read(), "application/json")
                if f is None:
                    return self.envoyer(404, json.dumps({"message": "fonction absente de la simulation : " + fn}).encode(), "application/json")
                r = f(params)
                if isinstance(r, tuple):
                    statut, corps, typ = r
                    return self.envoyer(statut, corps if isinstance(corps, bytes) else corps.encode("utf-8"), typ)
                self.envoyer(200, json.dumps(r, ensure_ascii=False).encode("utf-8"), "application/json")

        self.serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Gestion)
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.serveur.server_address[1]}"
        self.hotes, self.echouees, self.erreurs = set(), [], []

    def appels_de(self, fn):
        return [p for f, p in self.appels if f == fn]

    def contexte(self, nav, largeur=390, hauteur=860, theme="light", mouvement="no-preference", init=None):
        ctx = nav.new_context(viewport={"width": largeur, "height": hauteur}, color_scheme=theme, reduced_motion=mouvement)
        base = self.base

        def projet(route):
            # l'adresse d'essai du compte commun : servie par le serveur local, sans sortir du navigateur
            q = route.request
            chemin = urllib.parse.urlsplit(q.url).path
            if q.method == "OPTIONS":
                return route.fulfill(status=204, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"})
            req = urllib.request.Request(base + chemin, data=(q.post_data or "{}").encode(), headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=20) as rep:
                    statut, corps = rep.status, rep.read()
            except urllib.error.HTTPError as e:
                statut, corps = e.code, e.read()
            route.fulfill(status=statut, body=corps, headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"})

        ctx.route(FAUX_PROJET + "/**", projet)
        ctx.on("request", lambda q: self.hotes.add(urllib.parse.urlsplit(q.url).netloc))
        ctx.on("requestfailed", lambda q: self.echouees.append(q.url))
        if init:
            ctx.add_init_script(init)
        return ctx

    def page(self, ctx, chemin="calendrier/"):
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: self.erreurs.append(str(e)))
        sep = "&" if "?" in chemin else "?"
        pg.goto(self.base + "/" + chemin + sep + "api=" + self.base)
        return pg

    def hotes_permis(self):
        """Faux si une demande est partie vers un autre hôte que le serveur local (l'adresse d'essai est interceptée)."""
        permis = {urllib.parse.urlsplit(self.base).netloc, urllib.parse.urlsplit(FAUX_PROJET).netloc}
        return self.hotes <= permis, sorted(self.hotes - permis)

    def fermer(self):
        self.serveur.shutdown()
        self.serveur.server_close()


# ─────────────────────────────────────────── des données inventées, calculées comme vacances.etat (0001)
import datetime  # noqa: E402

THEMES_ESSAI = ["py-variables-types", "py-conditions", "py-boucles", "py-fonctions", "binaire"]


def jour_de(debut, i):
    """Le i-ème jour (à partir de 1) d'un calendrier qui commence le debut (AAAA-MM-JJ)."""
    return (datetime.date.fromisoformat(debut) + datetime.timedelta(days=i - 1)).isoformat()


def etat_invente(jours=30, debut="2026-12-11", aujourdhui=15, themes=None, mode="alternance", reussites=None,
                 ouvertes_max=3, delai=3, nom="Noël en essai", cal_id="00000000-0000-4000-8000-00000000c0de", classe=True):
    """L'état d'un calendrier pour un·e élève, comme le rend vacances.etat : les cases (a_venir, ouverte, en_attente,
    faite, corrigee), leurs résultats et le score. aujourdhui : le numéro du jour (1 : le premier ; 0 : la veille du
    début ; jours + 1 : le lendemain de la fin). reussites : {numéro de case: [(niveau, jour du résultat)]}, un
    résultat réussi, dans les temps s'il est fait avant le corrigé (jour < jour de la case + délai)."""
    themes = list(themes or THEMES_ESSAI[:3])
    reussites = reussites or {}
    auj = jour_de(debut, aujourdhui)
    cases, num, k = [], 0, 0
    for j in range(1, jours + 1):
        for t in ([themes[k % len(themes)]] if mode == "alternance" else themes):
            num += 1
            k += 1
            cases.append({"numero": num, "j": j, "jour": jour_de(debut, j), "theme": t})
    rangs = {}
    for c in cases:
        rangs[c["theme"]] = rangs.get(c["theme"], 0) + 1
        c["rang"] = rangs[c["theme"]]
    sortie, ouvertes = [], 0
    for c in cases:
        res = []
        for niveau, jr in reussites.get(c["numero"], []):
            dlt = jr < c["j"] + delai
            res.append({"niveau": niveau, "reussi": True, "etoiles": niveau if dlt else 0, "dans_les_temps": dlt,
                        "fait_le": jour_de(debut, jr) + "T08:%02d:00+00:00" % (c["numero"] % 60)})
        res.sort(key=lambda r: r["niveau"])
        faite = any(r["dans_les_temps"] for r in res)
        if aujourdhui < c["j"]:
            base = "a_venir"
        elif aujourdhui >= c["j"] + delai:
            base = "corrigee"
        elif faite:
            base = "faite"
        else:
            base = "ouverte"
        etat = base
        if base == "ouverte":
            ouvertes += 1
            if ouvertes > ouvertes_max:
                etat = "en_attente"
        cache = base == "a_venir"
        sortie.append({"numero": c["numero"], "jour": c["jour"], "theme": None if cache else c["theme"], "rang": None if cache else c["rang"],
                       "etat": etat, "corrige_le": jour_de(debut, c["j"] + delai), "resultats": res})
    tous = [r for c in sortie for r in c["resultats"]]
    return {
        "aujourdhui": auj,
        "calendrier": {"id": cal_id, "nom": nom, "debut": debut, "fin": jour_de(debut, jours), "themes": themes, "mode": mode,
                       "ouvertes_max": ouvertes_max, "delai_correction": delai, "enseignant": "Mme Essai"},
        "cases": sortie,
        "score": {"etoiles": sum(max([r["etoiles"] for r in c["resultats"] if r["dans_les_temps"]] or [0]) for c in sortie),
                  "faites": sum(1 for c in sortie if any(r["dans_les_temps"] for r in c["resultats"])),
                  "rattrapees": sum(1 for c in sortie if c["resultats"] and not any(r["dans_les_temps"] for r in c["resultats"])),
                  "jours_differents": len({r["fait_le"][:10] for r in tous})},
        "classe": {"affichage": "jauge", "eleves": 24, "cases_du_calendrier": len(sortie), "cases_faites": 120, "cases_faites_aujourdhui": 7,
                   "etoiles": 200, "derniere_reussite": None} if classe else {"affichage": "aucun"},
    }


def session_code(proprio="pessai0001", pseudo="Lou", code="DOMINO-JOKER-111", jeton="11111111-1111-4111-8111-111111111111"):
    """Une session d'un code du Calendrier (sans le réglage « vacances » : dans le navigateur, un jour)."""
    return {"jeton": jeton, "pseudo": pseudo, "code": code, "proprio": proprio, "garder": False, "planque": False, "relie": False}


def init_session(session, cal_id, attente=None, onglet=False):
    """Le script qui pose, avant la page, une session du Calendrier, le calendrier choisi et des résultats en attente."""
    return ("(() => { const s = %s, cal = %s, att = %s, ong = %s; s.expire = Date.now() + 864e5;"
            " if (sessionStorage.getItem('essai:pose')) return; sessionStorage.setItem('essai:pose', '1');"
            " (ong ? sessionStorage : localStorage).setItem('cv:session', JSON.stringify(s));"
            " localStorage.setItem('cv:calendrier:' + s.proprio, JSON.stringify({ v: cal, exp: Date.now() + 864e5 }));"
            " if (att) localStorage.setItem('cv:attente', JSON.stringify(att.map(a => Object.assign({ proprio: s.proprio, exp: Date.now() + 864e5 }, a)))); })();"
            ) % (json.dumps(session), json.dumps(cal_id), json.dumps(attente), "true" if onglet else "false")
