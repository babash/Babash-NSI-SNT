#!/usr/bin/env python3
"""L'essai de « Remplir la page » (T250, LISEZMOI, « Nouveautés du 02/12 ») sur la feuille 1 des arbres, sans la modifier.

Usage (à la racine du dépôt) : python3 -I charte/essais/essai-remplir.py [dossier de sortie]

Une copie de travail de nsi-terminale/fichiers/arbres-binaires-exercices-terminale/arbre/index.html (fichier caché, à
côté de la page, effacé à la fin) reçoit seulement des attributs :
- data-equilibre sur chacun des dix côte à côte de premier niveau (ceux de la feuille, hors de l'« À retenir ») et sur le bloc d'automatismes qui porte sa figure
  (partie 1) ;
- data-proportions-papier="1/3" sur le côte à côte du tournoi (partie 2 : la figure fait 58 mm, sa colonne 90 mm).
Le script passe verifier-td.py sur la copie, imprime la page et sa copie (imprimer-td.py), et écrit page par page les
trous, les remarques (petits blancs dans un cadre) et la densité, avant et après (la mesure d'imprimer-td.py : place
pour répondre grisée), puis le tableau du LISEZMOI.
"""
import functools
import http.server
import os
import re
import subprocess
import sys
import threading

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
PAGE = 'nsi-terminale/fichiers/arbres-binaires-exercices-terminale/arbre/index.html'
COPIE = 'nsi-terminale/fichiers/arbres-binaires-exercices-terminale/arbre/.essai-remplir.html'


class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def poser(source):
    n = 0
    def cote(m):
        nonlocal n
        n += 1
        attrs = m.group(1)
        if 'data-proportions="1/2">\n    <div class="td-col">\n      <figure class="td-schema"><!--arbre:tournoi' in source[m.start():m.start() + 200]:
            attrs += ' data-proportions-papier="1/3"'
        return f'\n  <div class="td-cote-a-cote"{attrs} data-equilibre>'
    # les côte à côte de premier niveau (deux espaces de retrait dans la source)
    s = re.sub(r'\n  <div class="td-cote-a-cote"([^>]*)>', cote, source)
    s = s.replace('<div class="td-automatismes" data-proportions="1/3">', '<div class="td-automatismes" data-proportions="1/3" data-equilibre>', 1)
    return s, n


def lire_page(texte):
    """« p. 1 : bas 13 mm, densité 81 %, trous 3×4, 5×6, blancs dans un cadre 7×8 » : trous, remarques, densité."""
    trous = re.search(r'trous ([\d×, ]+?)(?:, blancs|$)', texte)
    rem = re.search(r'blancs dans un cadre ([\d×, ]+)$', texte)
    return {'trous': len(trous.group(1).split(', ')) if trous else 0, 'remarques': len(rem.group(1).split(', ')) if rem else 0,
            'densite': int(re.search(r'densité (\d+) %', texte).group(1))}


def lignes_blancs(sortie):
    return [l.strip() for l in sortie.splitlines() if l.strip().startswith('blancs :')]


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, 'charte', 'essais', '.essai-remplir')
    os.makedirs(dossier, exist_ok=True)
    source = open(os.path.join(RACINE, PAGE), encoding='utf-8').read()
    copie, n = poser(source)
    print(f'attributs posés : data-equilibre sur {n} côte à côte et sur 1 bloc d\'automatismes ; '
          f'data-proportions-papier : {copie.count("data-proportions-papier")}')
    open(os.path.join(RACINE, COPIE), 'w', encoding='utf-8').write(copie)
    serveur = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencieux, directory=RACINE))
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{serveur.server_address[1]}/'
    try:
        v = subprocess.run([sys.executable, '-I', 'charte/verifier-td.py', COPIE], capture_output=True, text=True, cwd=RACINE)
        print('verifier-td.py (copie) : ' + (v.stdout.strip().splitlines() or ['?'])[-2 if v.stdout.strip().endswith('3.13.18') else -1]
              if v.stdout.strip() else 'verifier-td.py : rien')
        for e in [l for l in v.stdout.splitlines() if l.strip().startswith('-')][:5]:
            print('  ' + e.strip())
        res = {}
        for nom, page in (('avant', PAGE), ('apres', COPIE)):
            pdf = os.path.join(dossier, f'{nom}.pdf')
            r = subprocess.run([sys.executable, '-I', 'charte/imprimer-td.py', base + page, pdf], capture_output=True, text=True, cwd=RACINE)
            res[nom] = (lignes_blancs(r.stdout), 'PDF vierge : oui' in r.stdout, pdf)
        mesures = {}
        for nom in ('avant', 'apres'):
            b, vierge, pdf = res[nom]
            pages = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
            nb = re.search(r'Pages:\s+(\d+)', pages).group(1)
            print(f'{nom} : {nb} pages, PDF vierge : {"oui" if vierge else "NON"}')
            mesures[nom] = [lire_page(p) for l in b for p in l[len('blancs : '):].split(' ; ')]
        # le tableau du LISEZMOI : trous et remarques (petits blancs dans un cadre) comptés à part, à chaque ligne
        print('\n| Page | Trous | Remarques | Densité |\n|---|---|---|---|')
        tot = {'avant': [0, 0], 'apres': [0, 0]}
        for k, (a, z) in enumerate(zip(mesures['avant'], mesures['apres']), 1):
            print(f"| {k} | {a['trous']} → {z['trous']} | {a['remarques']} → {z['remarques']} | {a['densite']} → {z['densite']} % |")
            for nom, x in (('avant', a), ('apres', z)):
                tot[nom][0] += x['trous']
                tot[nom][1] += x['remarques']
        print(f"| en tout | {tot['avant'][0]} → {tot['apres'][0]} | {tot['avant'][1]} → {tot['apres'][1]} | |")
    finally:
        os.remove(os.path.join(RACINE, COPIE))
        serveur.shutdown()


if __name__ == '__main__':
    main()
