#!/usr/bin/env python3
"""L'essai de data-largeur-papier="contenu" (T265, LISEZMOI, « Nouveautés du 07/12 ») sur des pages de code, sans les modifier.

Usage (à la racine du dépôt) : python3 -I charte/essais/essai-contenu.py chemin/feuille.html [autre.html…]

Pour chaque page : une copie de travail (fichier caché, à côté de la page, effacée à la fin) reçoit seulement
data-largeur-papier="contenu" sur la colonne « code » de chaque côte à côte dont UNE seule colonne a un cadre de code ou
de console imprimé (ni correction, ni sortie attendue, ni bloc d'écran) ; rien d'autre ne change. La copie passe
verifier-td.py ; la page et sa copie sont imprimées par imprimer-td.py (le moteur et les outils de ce dépôt) ; le script
écrit, page par page, la densité et les trous (la mesure d'imprimer-td.py, ligne « blancs : »), avant et après, puis le
nombre de pages. C'est un essai À L'AVEUGLE : l'attribut est posé partout où il s'applique, sans recomposer la page ;
il montre ce que l'attribut fait seul, pas ce qu'une page recomposée peut atteindre.
"""
import functools
import http.server
import os
import re
import subprocess
import sys
import threading

from bs4 import BeautifulSoup

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
CADRES = {'td-code', 'td-console', 'td-sortie-exemple'}
HORS = {'td-correction', 'td-attendu', 'td-aide'}


class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def a_un_cadre(col):
    for p in col.find_all('pre'):
        if not CADRES & set(p.get('class') or []):
            continue
        if any(HORS & set(a.get('class') or []) or a.get('data-support') == 'ecran' for a in p.parents if a is not col and a.name):
            continue
        return True
    return False


def poser(source):
    soup = BeautifulSoup(source, 'html.parser')
    n = 0
    for c in soup.select('div.td-cote-a-cote'):
        cols = [x for x in c.find_all('div', recursive=False) if 'td-col' in (x.get('class') or [])]
        if len(cols) != 2 or c.get('data-proportions-papier'):
            continue
        k = [a_un_cadre(x) for x in cols]
        if k[0] != k[1]:
            cols[0 if k[0] else 1]['data-largeur-papier'] = 'contenu'
            n += 1
    return str(soup), n


def blancs(sortie):
    """{page: (densité, [trous])} lus dans la ligne « blancs : » d'imprimer-td.py ; et le nombre de pages."""
    ligne = next((l for l in sortie.splitlines() if l.strip().startswith('blancs :')), '')
    out = {}
    for m in re.finditer(r'p\. (\d+) : [^;]*?densité (\d+) %(?:, trous ([\d×, ]+?))?(?:, blancs dans un cadre [\d×, ]+)?(?= ;|$)', ligne):
        out[int(m.group(1))] = (int(m.group(2)), [t.strip() for t in (m.group(3) or '').split(',') if t.strip()])
    return out


def imprimer(base, chemin):
    pdf = os.path.join(RACINE, os.path.dirname(chemin), '.essai-contenu.pdf')
    r = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte', 'imprimer-td.py'), base + chemin, pdf],
                       capture_output=True, text=True, cwd=RACINE)
    if os.path.exists(pdf):
        os.remove(pdf)
    return r.stdout + r.stderr


def main():
    pages = [a for a in sys.argv[1:] if a.endswith('.html')]
    if not pages:
        sys.exit(__doc__)
    serveur = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencieux, directory=RACINE))
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{serveur.server_port}/'
    for chemin in pages:
        chemin = os.path.relpath(os.path.abspath(chemin), RACINE)
        copie = os.path.join(os.path.dirname(chemin), '.essai-contenu.html')
        texte, n = poser(open(os.path.join(RACINE, chemin), encoding='utf-8').read())
        open(os.path.join(RACINE, copie), 'w', encoding='utf-8').write(texte)
        try:
            v = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte', 'verifier-td.py'), copie],
                               capture_output=True, text=True, cwd=RACINE).stdout
            avant, apres = imprimer(base, chemin), imprimer(base, copie)
        finally:
            os.remove(os.path.join(RACINE, copie))
        a, b = blancs(avant), blancs(apres)
        print(f'\n{chemin} : {n} colonne(s) à la largeur de leur code ; verifier-td.py : '
              + ('tout est juste' if 'tout est juste' in v else 'NON'))
        print('\n| Page | Densité | Trous |\n|---|---|---|')
        for k in sorted(set(a) | set(b)):
            da, ta = a.get(k, (None, []))
            db, tb = b.get(k, (None, []))
            f = lambda d: '—' if d is None else f'{d} %'
            print(f'| {k} | {f(da)} → {f(db)} | {", ".join(ta) or "aucun"} → {", ".join(tb) or "aucun"} |')
        print(f'| pages | {len(a)} → {len(b)} | |')
    serveur.shutdown()


if __name__ == '__main__':
    main()
