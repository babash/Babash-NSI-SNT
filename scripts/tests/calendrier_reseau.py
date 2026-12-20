"""Le garde-réseau des essais du Calendrier dans Chromium (T425, suite 1 du Gardien T421).

Un essai du Calendrier imite le vrai site (https://babash.github.io/…) et la vraie base (https://….supabase.co) par des
routes de Playwright, servies par des fichiers du dépôt et par une base Postgres locale. Une demande que ces routes ne
servent pas partirait vers le vrai hôte : une adresse oubliée, ou une demande « tenue » sans réponse par une route
muette, que Playwright rend au réseau quand la route est retirée (`unroute` ; mesuré par le Gardien T421 : une
tentative vers l'hôte de la vraie base, à la seconde de l'`unroute`), ou une demande encore en route quand l'essai
ferme sa page ou son contexte (mesuré ici : la page de la planque fermée juste après son chargement envoie 7 demandes
vers le vrai site et 1 vers la vraie base ; c'étaient les 14 tentatives de l'essai des invariants vues par T421).

Remède, à trois étages :
1. `lancer(pw)` lance Chromium derrière un **mandataire témoin**, local, qui refuse tout et note chaque demande reçue :
   rien ne peut sortir de la machine, quel que soit le réseau. Les adresses locales (127.0.0.1, localhost) en sont
   exemptées : le serveur local d'un essai reste joignable.
2. `surveiller(ctx)` note, en plus, chaque demande qui échoue faute de mandataire (`requestfailed`), avec son adresse
   complète (le témoin ne voit que l'hôte d'une demande chiffrée) ; et, avant de fermer une page ou le contexte, il
   laisse les routes répondre aux demandes encore en route (5 secondes au plus) ; un contexte resté ouvert à la
   fermeture du navigateur est d'abord fermé ainsi.
3. `Muette` tient les demandes sans réponse et les **coupe** avant de retirer la route.

`bilan(verifier)` fait échouer l'essai dès qu'une demande a visé un autre hôte que le serveur local. L'essai à l'envers
est `scripts/tests/test_calendrier_reseau.py`.
"""
import socket
import threading
import time

# les erreurs de Chromium d'une demande partie vers le mandataire (et refusée par lui), jamais celles d'une demande
# coupée par l'essai (route.abort : net::ERR_FAILED, ou le code choisi) ou abandonnée par la page (net::ERR_ABORTED) ;
# une demande http:// en clair refusée par le témoin reçoit son 403 : seul le témoin la voit
ERREURS_MANDATAIRE = ("ERR_PROXY_CONNECTION_FAILED", "ERR_TUNNEL_CONNECTION_FAILED")
LOCAUX = ("http://127.0.0.1", "http://localhost", "http://[::1]", "data:", "blob:", "about:")


class Temoin:
    """Un mandataire HTTP local qui ne relaie rien : il note la première ligne de chaque demande (« CONNECT hôte:443 »,
    « GET http://… ») et répond 403."""

    def __init__(self):
        self.demandes, self._verrou = [], threading.Lock()
        self._s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._s.bind(("127.0.0.1", 0))
        self._s.listen(64)
        self.adresse = f"http://127.0.0.1:{self._s.getsockname()[1]}"
        threading.Thread(target=self._boucle, daemon=True).start()

    def _boucle(self):
        while True:
            try:
                c, _ = self._s.accept()
            except OSError:
                return
            threading.Thread(target=self._un, args=(c,), daemon=True).start()

    def _un(self, c):
        try:
            c.settimeout(5)
            d = b""
            while b"\r\n" not in d and len(d) < 8192:
                b = c.recv(4096)
                if not b:
                    break
                d += b
            ligne = d.split(b"\r\n", 1)[0].decode("latin-1").strip()
            if ligne:
                with self._verrou:
                    self.demandes.append(ligne + "  (à " + time.strftime("%H:%M:%S") + ")")
            c.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
        except OSError:
            pass
        finally:
            c.close()

    def fermer(self):
        try:
            self._s.close()
        except OSError:
            pass


TEMOIN = None
ECHOUEES = []


def lancer(pw, **options):
    """Chromium derrière le mandataire témoin (un seul par essai). Les options vont à pw.chromium.launch."""
    global TEMOIN
    if TEMOIN is None:
        TEMOIN = Temoin()
    # Playwright fait passer par le mandataire même les adresses locales (règle « <-loopback> ») : on les en exempte
    nav = pw.chromium.launch(proxy={"server": TEMOIN.adresse, "bypass": "127.0.0.1,localhost,[::1]"}, **options)
    fermer_nav = nav.close

    def fermer(*a, **k):
        # un contexte resté ouvert est fermé par le navigateur : on le ferme d'abord nous-mêmes, réseau calmé
        for ctx in list(nav.contexts):
            if getattr(ctx, "_cv_surveille", False):
                try:
                    ctx.close()
                except Exception:  # noqa: BLE001 (déjà fermé)
                    pass
        return fermer_nav(*a, **k)
    nav.close = fermer
    return nav


def _echec(q):
    if q.url.startswith(LOCAUX):
        return
    f = q.failure or ""
    if any(e in f for e in ERREURS_MANDATAIRE):
        ECHOUEES.append(f"{q.method} {q.url} ({f})")


def _calmer(ctx, en_vol, page=None, limite=5.0):
    """Laisser les routes répondre aux demandes encore en route (de la page, ou de tout le contexte), avant une fermeture :
    Playwright laisse sans réponse une demande arrivée après l'ordre de fermeture, et Chromium l'envoie alors au réseau."""
    fin, premier = time.monotonic() + limite, True
    while time.monotonic() < fin:
        ouvertes = [p for p in ctx.pages if not p.is_closed()]
        if not ouvertes:
            return
        reste = [q for q in en_vol if page is None or _page_de(q) is page]
        if not reste and not premier:
            return
        # le premier tour laisse d'abord arriver les événements en attente (une demande partie pendant que l'essai
        # faisait autre chose n'est connue qu'ici)
        premier = False
        (page if page is not None and not page.is_closed() else ouvertes[0]).wait_for_timeout(50)


def _page_de(q):
    try:
        return q.frame.page
    except Exception:  # noqa: BLE001 (une demande sans cadre : un service worker)
        return None


def surveiller(ctx):
    """Note chaque demande du contexte partie vers le mandataire (donc vers un autre hôte que le serveur local), et calme
    le réseau avant chaque fermeture d'une page ou du contexte."""
    en_vol = set()
    ctx.on("request", lambda q: en_vol.add(q))
    ctx.on("requestfinished", lambda q: en_vol.discard(q))
    ctx.on("requestfailed", lambda q: (en_vol.discard(q), _echec(q)))
    fermer_ctx = ctx.close

    def fermer_contexte(*a, **k):
        _calmer(ctx, en_vol)
        return fermer_ctx(*a, **k)

    def envelopper(pg):
        if getattr(pg, "_cv_calme", False):
            return pg
        fermer_pg = pg.close

        def fermer_page(*a, **k):
            if not pg.is_closed():
                _calmer(ctx, en_vol, pg)
            return fermer_pg(*a, **k)
        pg.close, pg._cv_calme = fermer_page, True
        return pg

    nouvelle = ctx.new_page
    ctx.new_page = lambda *a, **k: envelopper(nouvelle(*a, **k))
    ctx.on("page", envelopper)
    ctx.close = fermer_contexte
    ctx._cv_surveille = True
    return ctx


def sorties():
    """Ce qui a tenté de sortir : les lignes reçues par le témoin, puis les demandes échouées faute de mandataire."""
    return list(TEMOIN.demandes if TEMOIN else []) + list(ECHOUEES)


def bilan(verifier):
    """Fait échouer l'essai si une demande a visé un autre hôte que le serveur local (à appeler en fin d'essai)."""
    vu = TEMOIN.demandes if TEMOIN else None
    if vu is None:
        verifier(False, "garde-réseau : Chromium n'a pas été lancé par calendrier_reseau.lancer")
        return
    for ligne in sorties():
        print("       sortie tentée : " + ligne, flush=True)
    verifier(not vu and not ECHOUEES,
             f"aucune demande vers un autre hôte que le serveur local (mandataire témoin : {len(vu)} ; demandes échouées faute de mandataire : {len(ECHOUEES)})")


class Muette:
    """Une route qui tient les demandes sans y répondre (la base « muette »). `relacher(pg)` coupe chaque demande tenue,
    puis retire la route : rendue au réseau par `unroute`, une demande tenue partirait vers le vrai hôte (T421)."""

    def __init__(self, motif):
        self.motif, self.tenues = motif, []

    def __call__(self, route):
        self.tenues.append(route)

    def relacher(self, pg, gestion=None):
        while self.tenues:
            r = self.tenues.pop(0)
            try:
                r.abort()
            except Exception:  # noqa: BLE001 (la page a déjà fermé la demande)
                pass
        if gestion is None:
            pg.unroute(self.motif)
        else:
            pg.unroute(self.motif, gestion)
