#!/usr/bin/env python3
"""Contrôle (T234) : l'en-tête d'une page de TD en ligne annonce-t-il le nombre de questions que compte le moteur ?

L'en-tête (`p.td-duree`, imprimé aussi sur la feuille) dit « 9 questions et 3 bonus ★ » ; le moteur
(assets/td-en-ligne.js) compte, dans la jauge « Avancement : 0 sur N · bonus 0 sur M », les questions
corrigées en ligne : ni `data-support="papier"`, ni `data-type="libre"` ; bonus = `data-bonus`, partie
« Pour aller plus loin », ou question de code sans `data-code="obligatoire"`.

Le script ouvre chaque page dans Chromium (Playwright), sert le dépôt en local, lit la jauge (le vrai
moteur) et l'en-tête, et liste les écarts. Pour chaque écart, il donne aussi les questions rédigées
(`libre`, non corrigées en ligne) et celles du papier seul, qu'un en-tête peut avoir voulu compter.
Lu dans l'en-tête : voir nombres_entete. Un en-tête sans nombre (« feuille 2 sur 2 ») est listé « non lu ».

Usage, depuis la racine du dépôt :
    python3 nsi-premiere/fichiers/bases-python/source/entetes_td.py [chemin ou dossier ...]
Sortie : une ligne par page en écart ou non lue ; code de retour 1 s'il y a un écart.
"""
import functools
import http.server
import pathlib
import re
import sys
import threading

from playwright.sync_api import sync_playwright

RACINE = pathlib.Path('.').resolve()
IGNORES = ('charte/essais', 'charte/gabarit-td', 'charte/exemples-mise-en-page', 'node_modules', '.git')


def pages(args):
    cibles = [pathlib.Path(a) for a in args] or [RACINE]
    for c in cibles:
        for f in ([c] if c.is_file() else sorted(c.rglob('*.html'))):
            rel = f.resolve().relative_to(RACINE).as_posix()
            if any(rel.startswith(i) or ('/' + i + '/') in rel for i in IGNORES):
                continue
            if 'td-en-ligne.js' in f.read_text(encoding='utf-8', errors='replace'):
                yield rel


def nombres_entete(t):
    """(requises, bonus) lus dans l'en-tête, ou (None, 0) s'il n'annonce aucun nombre.
    Requises : « N questions » (ou M dans « N questions (M corrigées en ligne) »), « N programmes à écrire »,
    « N fonctions à écrire », additionnés ; « N défis » seulement si l'en-tête n'annonce pas de questions
    (« 20 défis sur l'ordinateur · 13 questions » : les défis ne sont pas dans la page).
    Bonus : « N bonus », « puis N pour aller plus loin », « puis N en plus », « puis N en plus (M corrigées
    en ligne) » (M)."""
    # « 9 questions (8 corrigées en ligne) » : la page en a 9, dont une rédigée ; le moteur en compte 8
    t = re.sub(r'\d+\s+(questions?|en plus)\s*\((\d+)\s+corrigées en ligne\)', r'\2 \1', t)
    b = 0
    m = re.search(r'puis\s+(\d+)\s+(?:pour aller plus loin|en plus)', t)
    if m:
        b, t = int(m.group(1)), t[:m.start()]
    m = re.search(r'(\d+)\s+bonus', t)
    if m:
        b, t = b + int(m.group(1)), t[:m.start()] + t[m.end():]
    n = [int(x) for x in re.findall(r'(\d+)\s+(?:questions?|programmes?|fonctions?)\b', t)]
    if not n:
        n = [int(x) for x in re.findall(r'(\d+)\s+défis?\b', t)]
    return (sum(n) if n else None, b)


LIRE = """() => {
  const j = document.querySelector('.td-jauge');
  const t = (document.querySelector('.td-barre') || {}).textContent || '';
  const m = t.match(/bonus\\s+\\d+\\s+sur\\s+(\\d+)|(\\d+)\\s+sur\\s+(\\d+)\\s+pour aller plus loin/);
  const ids = s => Array.from(document.querySelectorAll(s)).map(e => e.id || '?');
  return {
    entete: Array.from(document.querySelectorAll('.td-duree')).map(e => e.textContent.trim()).join(' | '),
    requises: j ? +j.getAttribute('aria-valuemax') : null,
    bonus: m ? +(m[1] || m[3]) : 0,
    libres: ids('.td-q[data-type="libre"]:not([data-support="papier"])'),
    papier: ids('.td-q[data-support="papier"]'),
  };
}"""


def main():
    liste = list(pages(sys.argv[1:]))
    gestion = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RACINE))
    gestion.log_message = lambda *a: None
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    serveur = http.server.ThreadingHTTPServer(('127.0.0.1', 0), gestion)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % serveur.server_port
    ecarts = nonlus = 0
    with sync_playwright() as p:
        nav = p.chromium.launch()
        page = nav.new_page()
        # rien ne sort du poste : Pyodide et les polices externes ne servent pas au comptage
        page.route(re.compile(r'^https?://(?!127\.0\.0\.1)'), lambda r: r.abort())
        for rel in liste:
            page.goto(base + rel, wait_until='load')
            page.wait_for_selector('.td-jauge', state='attached', timeout=5000)
            d = page.evaluate(LIRE)
            q, b = nombres_entete(d['entete'])
            if q is None:
                nonlus += 1
                print('NON LU  %s  « %s »  moteur %s + %s bonus' % (rel, d['entete'], d['requises'], d['bonus']))
            elif (q, b) != (d['requises'], d['bonus']):
                ecarts += 1
                extra = ''
                if d['libres']:
                    extra += ' ; rédigées non corrigées : ' + ', '.join(d['libres'])
                if d['papier']:
                    extra += ' ; papier seul : ' + ', '.join(d['papier'])
                print('ÉCART   %s  en-tête %d + %d bonus, moteur %d + %d bonus%s' % (rel, q, b, d['requises'], d['bonus'], extra))
        nav.close()
    serveur.shutdown()
    print('%d pages de TD, %d écart(s), %d en-tête(s) non lu(s).' % (len(liste), ecarts, nonlus))
    return 1 if ecarts else 0


if __name__ == '__main__':
    sys.exit(main())
