#!/usr/bin/env python3
"""Essai de la maquette de la carte du Calendrier (T401, Designer) : la mise en page tient pour toute longueur.

Usage (à la racine du dépôt) :  python3 -I -B charte/essais/carte-calendrier/essai-carte.py

Playwright (Chromium). Le script sert lui-même le dépôt sur un port libre, puis :
- une case par jour, de 4 à 35 cases (?jours=N), à 320, 375, 768, 1024 et 1440 px, et la scène du milieu des
  vacances ; plusieurs thèmes par jour (le choix, le chemin pris, le rattrapage, sans compte) :
  aucune route sur un titre de paysage ni sur une étiquette, aucune balise sur une autre, rien hors de la carte ;
- aucune erreur dans la console, et la page ne défile jamais de côté.
"""
import functools
import http.server
import os
import sys
import threading

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


JS = """() => {
  const ol = document.getElementById('carte'), b0 = ol.getBoundingClientRect();
  const rel = r => ({l: r.left - b0.left, t: r.top - b0.top, r: r.right - b0.left, b: r.bottom - b0.top});
  const zones = [];
  ol.querySelectorAll('.route-troncon h3 span, .route-troncon h3 small, .route-paysage, .route-etiq b, .route-etiq span, .route-date b, .route-date span').forEach(e => { const r = e.getBoundingClientRect(); if (r.width) zones.push([e.className.baseVal !== undefined ? 'paysage' : (e.closest('.route-troncon') ? 'titre' : 'étiquette'), rel(r), e.textContent.trim().slice(0, 14)]); });
  const pb = [];
  ol.querySelectorAll('.route-trace path').forEach(p => { if (!p.getAttribute('d')) return; const L = p.getTotalLength(); for (let s = 0; s <= L; s += 3) { const q = p.getPointAtLength(s); for (const z of zones) { const r = z[1]; if (q.x > r.l + 1 && q.x < r.r - 1 && q.y > r.t + 1 && q.y < r.b - 1) { pb.push(z[0] + ' « ' + z[2] + ' »'); } } } });
  const bal = [...ol.querySelectorAll('.route-balise')].map(e => rel(e.getBoundingClientRect()));
  for (let i = 0; i < bal.length; i++) for (let j = i + 1; j < bal.length; j++) { const a = bal[i], c = bal[j]; if (a.l < c.r && c.l < a.r && a.t < c.b && c.t < a.b) pb.push('balises ' + i + ' et ' + j); }
  for (const z of zones) { const r = z[1]; if (r.l < -1 || r.r > b0.width + 1) pb.push('hors de la carte : ' + z[2]); }
  return [...new Set(pb)];
}"""

def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Silencieux, directory=RACINE))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/charte/essais/carte-calendrier/index.html" % s.server_address[1]
    cas = [("fin", n) for n in range(4, 36)] + [("mi", 32)] + [(sc, 16) for sc in ("choix", "chemin", "rattrape", "sans5")]
    defauts, vus = 0, 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (320, 375, 768, 1024, 1440):
            pg = b.new_page(viewport={"width": w, "height": 900}, reduced_motion="reduce")
            erreurs = []
            pg.on("pageerror", lambda e: erreurs.append(str(e)))
            for sc, n in cas:
                pg.goto("%s?scene=%s&nu=1&ferme=1&vite=1&jours=%d" % (base, sc, n))
                pg.wait_for_function("window.CARTE_PRETE")
                if sc == "rattrape":
                    pg.wait_for_timeout(400)
                r = pg.evaluate(JS)
                if pg.evaluate("document.documentElement.scrollWidth") > w:
                    r.append("la page défile de côté")
                r += erreurs
                del erreurs[:]
                vus += 1
                if r:
                    defauts += 1
                    print("DÉFAUT", w, "px,", sc, n, "cases :", "; ".join(r[:6]))
            pg.close()
        b.close()
    s.shutdown()
    print("%d cartes regardées, %d avec un défaut." % (vus, defauts))
    sys.exit(1 if defauts else 0)


if __name__ == "__main__":
    main()
