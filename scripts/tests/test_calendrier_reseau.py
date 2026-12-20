#!/usr/bin/env python3
"""L'essai à l'envers du garde-réseau des essais du Calendrier (scripts/tests/calendrier_reseau.py, T425).

Sans base ni site réels : une page locale (servie par un serveur 127.0.0.1) demande des adresses de la vraie base et du
vrai site, imitées ou non par des routes. Le garde-réseau doit :
- R1 : servir la page locale (le serveur local n'est jamais derrière le mandataire) ;
- R2 : voir une demande vers un hôte non imité (le vrai site) : le témoin la note, l'essai échouerait ;
- R3 : voir la demande tenue par une route muette, puis rendue au réseau par `unroute` (la fuite du T421) ;
- R4 : ne rien voir quand la demande tenue est coupée avant l'`unroute` (Muette.relacher) ;
- R5 : ne rien voir pour une demande imitée (route.fulfill) ni pour une demande coupée par l'essai (route.abort) ;
- R6 : faire échouer `bilan` dès qu'une sortie a été tentée, et le laisser passer sinon ;
- R7 : une page fermée avec une demande imitée encore en route : sans le calme de `surveiller`, la demande part vers le
  vrai hôte et le garde la voit ; avec lui, la route y répond avant la fermeture, rien ne sort.
Rien ne sort de la machine : le témoin refuse tout. Code de retour : 0 si tout passe, 1 sinon.
Usage : python3 -I -B scripts/tests/test_calendrier_reseau.py
"""
import http.server
import os
import sys
import threading
import time

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import calendrier_reseau as R  # noqa: E402

BASE = "https://cukahpyqkljiddmimpyi.supabase.co/rest/v1/rpc/cv_reprise"
SITE = "https://babash.github.io/Babash-NSI-SNT/calendrier/exercices/catalogue.json"
PAGE = "https://babash.github.io/Babash-NSI-SNT/calendrier/essai-reseau.html"
ECHECS = []


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        corps = b"<!doctype html><meta charset=utf-8><title>essai</title><p>local</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def log_message(self, *a):
        pass


def demander(pg, url):
    """Une demande de la page, sans l'attendre (elle peut rester tenue)."""
    pg.evaluate("u => { window.FINS = window.FINS || []; fetch(u, { method: 'POST', body: '{}' }).then(r => FINS.push('ok ' + r.status), e => FINS.push('ko')); }", url)


def attendre_fin(pg, n, ms=8000):
    try:
        pg.wait_for_function("n => (window.FINS || []).length >= n", arg=n, timeout=ms)
        return True
    except Exception:  # noqa: BLE001
        return False


def nombre():
    return len(R.sorties())


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    local = f"http://127.0.0.1:{srv.server_address[1]}/"
    with sync_playwright() as pw:
        nav = R.lancer(pw)
        ctx = R.surveiller(nav.new_context())
        pg = ctx.new_page()
        pg.goto(local)
        verifier("local" in pg.inner_text("body") and nombre() == 0, "R1 : la page locale est servie, sans passer par le mandataire")

        n0 = nombre()
        demander(pg, SITE)
        attendre_fin(pg, 1)
        pg.wait_for_timeout(500)
        verifier(nombre() > n0 and any(d.startswith("CONNECT babash.github.io:443 ") for d in R.TEMOIN.demandes),
                 f"R2 : une demande vers un hôte non imité est vue ({R.sorties()})")

        n0 = nombre()
        pg.route(BASE, lambda r: None)  # route muette, comme l'essai de la veille avant T425
        demander(pg, BASE)
        pg.wait_for_timeout(800)
        verifier(nombre() == n0, "R3 a : tenue, la demande ne sort pas")
        pg.unroute(BASE)
        attendre_fin(pg, 2)
        pg.wait_for_timeout(500)
        base = [s for s in R.sorties() if "supabase.co" in s]
        verifier(nombre() > n0 and any(s.startswith("CONNECT ") for s in base),
                 f"R3 b : rendue au réseau par unroute, la demande tenue part vers la vraie base, et le garde la voit ({base})")

        n0 = nombre()
        m = R.Muette(BASE)
        pg.route(BASE, m)
        demander(pg, BASE)
        pg.wait_for_timeout(800)
        verifier(len(m.tenues) == 1, "R4 a : la route muette tient la demande")
        m.relacher(pg)
        attendre_fin(pg, 3)
        pg.wait_for_timeout(500)
        verifier(nombre() == n0 and pg.evaluate("FINS[2]") == "ko", "R4 b : coupée avant l'unroute, la demande échoue dans la page et rien ne sort")

        n0 = nombre()
        pg.route(BASE, lambda r: r.fulfill(status=200, body="{}", headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}))
        demander(pg, BASE)
        attendre_fin(pg, 4)
        pg.unroute(BASE)
        pg.route(BASE, lambda r: r.abort())
        demander(pg, BASE)
        attendre_fin(pg, 5)
        pg.unroute(BASE)
        pg.wait_for_timeout(500)
        verifier(nombre() == n0 and pg.evaluate("FINS.slice(3)") == ["ok 200", "ko"], "R5 : une demande imitée ou coupée par l'essai ne sort pas")

        def fermee_en_route(ctx2):
            """Une page imitée demande six fois une adresse imitée ; l'essai, occupé ailleurs, la ferme avant d'y avoir répondu."""
            ctx2.route(PAGE, lambda r: r.fulfill(status=200, body="<!doctype html><meta charset=utf-8><title>essai</title><p>imitée</p>", headers={"Content-Type": "text/html; charset=utf-8"}))
            ctx2.route(SITE + "*", lambda r: r.fulfill(status=200, body="{}", headers={"Content-Type": "application/json"}))
            p2 = ctx2.new_page()
            p2.goto(PAGE)
            n1 = nombre()
            p2.evaluate("u => { for (let i = 0; i < 6; i++) fetch(u + '?' + i); }", SITE)
            time.sleep(0.8)  # l'essai fait autre chose (une demande à la base locale, par exemple)
            p2.close()
            pg.wait_for_timeout(1500)
            return nombre() - n1

        brut = nav.new_context()  # sans surveiller : la fermeture n'attend pas
        n = fermee_en_route(brut)
        brut.close()
        verifier(n > 0, f"R7 a : fermée sans calme, la page envoie au réseau la demande encore en route, et le garde la voit ({n})")
        calme = R.surveiller(nav.new_context())
        n = fermee_en_route(calme)
        calme.close()
        verifier(n == 0, f"R7 b : fermée par un contexte surveillé, la route répond d'abord : rien ne sort ({n})")

        vus = []
        R.bilan(lambda c, q: vus.append(c))
        verifier(vus == [False], "R6 a : après une sortie tentée, le bilan échoue")
        ctx.close()
        nav.close()
    # R6 b : un garde neuf, sans sortie, laisse passer
    R.TEMOIN.fermer()
    R.TEMOIN, R.ECHOUEES[:] = None, []
    with sync_playwright() as pw:
        nav = R.lancer(pw)
        ctx = R.surveiller(nav.new_context())
        pg = ctx.new_page()
        pg.goto(local)
        vus = []
        R.bilan(lambda c, q: vus.append(c))
        verifier(vus == [True], "R6 b : sans sortie tentée, le bilan passe")
        ctx.close()
        nav.close()
    srv.shutdown()
    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
