#!/usr/bin/env python3
"""Chiffre la règle de mesure « un cadre de code à sa largeur compte comme occupé » (T265, gardée par le chef
d'orchestre le 7/12 ; T268). Écrit les chiffres cités dans charte/gabarit-td/LISEZMOI.md.

Usage (à la racine du dépôt) : python3 -I charte/essais/essai-cadre-occupe.py [feuille.html …]
(sans argument : les feuilles 2 et 3 des arbres et la feuille 2 des ABR, des pages de code)

Pour chaque feuille, trois mesures du même rendu (le moteur et les outils de la copie de travail) :
1. imprimer-td.py, la mesure de référence (PDF de contrôle : la place pour répondre, la boîte des dessins et les
   cadres de code à leur largeur grisés) ;
2. imprimer-td.py --cadres-non-occupes : la même, sans griser les cadres de code à leur largeur ;
3. mesurer-blancs.py lancé seul sur le PDF de la feuille (comme sur un PDF publié : il ne voit rien de grisé).
Il écrit, page par page, la densité et les trous de chacune. L'écart entre 1 et 2 est l'effet de la règle seule.
"""
import functools
import http.server
import os
import re
import subprocess
import sys
import tempfile
import threading

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
DEFAUT = ['nsi-terminale/fichiers/arbres-binaires-exercices-terminale/arbre/feuille-2.html',
          'nsi-terminale/fichiers/arbres-binaires-exercices-terminale/arbre/feuille-3.html',
          'nsi-terminale/fichiers/arbres-binaires-exercices-terminale/abr/feuille-2.html']


def serveur():
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=RACINE))
    threading.Thread(target=h.serve_forever, daemon=True).start()
    return h


def pages_de(ligne):
    """« p. 1 : bas 3 mm, densité 85 %, trous 20×56 ; p. 2 : … » → [(page, densité, trous)]"""
    out = []
    for m in re.finditer(r'p\. (\d+) : bas (\d+) mm, densité (\d+) %(?:, trous ([0-9×, ]+))?', ligne):
        out.append((int(m.group(1)), int(m.group(3)), (m.group(4) or '').strip(' ,') or 'aucun'))
    return out


def imprimer(url, pdf, *options):
    r = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte/imprimer-td.py'), *options, url, pdf],
                       capture_output=True, text=True, cwd=RACINE)
    ligne = next((l for l in r.stdout.splitlines() if 'blancs :' in l), '')
    return pages_de(ligne)


def seul(pdf):
    r = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte/mesurer-blancs.py'), pdf],
                       capture_output=True, text=True, cwd=RACINE)
    out = pages_de(next((l for l in r.stdout.splitlines() if 'page(s) ;' in l), ''))
    return out, r.stdout


def main():
    feuilles = [a for a in sys.argv[1:] if not a.startswith('--')] or DEFAUT
    h = serveur(); base = f'http://127.0.0.1:{h.server_address[1]}'
    tmp = tempfile.mkdtemp()
    print('Densité (%) et trous (mm) de chaque page : 1. imprimer-td.py (référence) · 2. sans griser les cadres de code à '
          'leur largeur · 3. mesurer-blancs.py seul')
    for f in feuilles:
        pdf = os.path.join(tmp, 'feuille.pdf')
        a = imprimer(f'{base}/{f}', pdf)
        b = imprimer(f'{base}/{f}', os.path.join(tmp, 'b.pdf'), '--cadres-non-occupes')
        c, brut = seul(pdf)
        print(f)
        if not c:
            print('  (mesurer-blancs.py seul : sortie non reconnue)\n' + brut[:400])
        for i, (pg, d1, t1) in enumerate(a):
            d2, t2 = (b[i][1], b[i][2]) if i < len(b) else ('?', '?')
            d3, t3 = (c[i][1], c[i][2]) if i < len(c) else ('?', '?')
            print(f'  p. {pg} : 1. {d1} %, trous {t1} · 2. {d2} %, trous {t2} · 3. {d3} %, trous {t3}')
    h.shutdown()


if __name__ == '__main__':
    main()
