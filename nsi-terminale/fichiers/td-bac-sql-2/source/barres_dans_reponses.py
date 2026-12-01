"""Cherche, dans toutes les pages de TD en ligne du dépôt, une réponse acceptée qui contiendrait
une barre « | » voulue comme texte (T232).

Le moteur (assets/td-en-ligne.js, fonction alternatives) coupe à chaque « | » : data-reponse,
data-si, data-avant, data-unite et le contenu des trous [[...]]. Une barre voulue comme texte
(« Crog | Daniel | 07-07-1968 ») devient alors plusieurs réponses acceptées, dont chaque morceau
seul. Signes cherchés, pour chaque attribut ou trou coupé :
  - un morceau vide (« || », barre au début ou à la fin) ;
  - un morceau qui commence ou finit par une espace (« a | b ») ;
  - des morceaux voisins qui, remis bout à bout, redonnent un autre morceau (« Crog|Daniel|07-07-1968 »
    à côté de « Crog, Daniel, 07-07-1968 ») ;
  - une question en mode « commande » dont la réponse contient une barre (tube du shell coupé).
Chaque signe est un soupçon, à relire ; le script ne juge pas.

Usage, depuis la racine du dépôt : python3 -I nsi-terminale/fichiers/td-bac-sql-2/source/barres_dans_reponses.py
"""
import html
import pathlib
import re
import sys

RACINE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
ATTRS = ('data-reponse', 'data-si', 'data-avant', 'data-unite')
SECTION = re.compile(r'<[a-z]+\b[^>]*\bdata-(?:reponse|si|avant|unite)="[^>]*>', re.S)
ATTR = re.compile(r'\b(data-[a-z-]+)="([^"]*)"')
TROU = re.compile(r'\[\[([^\n]*?)\]\]')   # une case tient sur une ligne


def soupcons(valeur, mode_ligne_erreur=False):
    morceaux = valeur.split('|')
    if len(morceaux) < 2:
        return []
    out = []
    for i, m in enumerate(morceaux):
        if m == '':
            out.append('morceau vide')
        elif (m != m.strip()) and not mode_ligne_erreur:
            out.append('espace autour de « %s »' % m)
    jetons = [tuple(re.split(r"[\s,;'\"]+", x.strip().lower())) for x in morceaux]
    jetons = [tuple(t for t in j if t) for j in jetons]
    for i in range(len(morceaux)):
        for k in range(i + 2, len(morceaux) + 1):
            bout = sum(jetons[i:k], ())
            if bout and any(bout == jetons[j] for j in range(len(morceaux)) if not i <= j < k):
                out.append('« %s » remis bout à bout redonnent une autre réponse' % '|'.join(morceaux[i:k]))
    return out


pages = 0
trouves = []
for f in sorted(RACINE.rglob('*.html')):
    if any(p in f.parts for p in ('.git', 'node_modules')):
        continue
    texte = f.read_text(encoding='utf-8', errors='replace')
    if 'td-en-ligne.js' not in texte:
        continue
    pages += 1
    for balise in SECTION.finditer(texte):
        attrs = dict(ATTR.findall(balise.group(0)))
        erreur = attrs.get('data-type') == 'erreur'
        for a in ATTRS:
            if a in attrs:
                v = html.unescape(attrs[a])
                for s in soupcons(v, mode_ligne_erreur=erreur and a == 'data-reponse'):
                    trouves.append((f, a, v, s))
                if attrs.get('data-comparer', '').startswith('commande') and a == 'data-reponse' and '|' in v:
                    trouves.append((f, a, v, 'mode commande : la barre coupe un tube'))
    for t in TROU.finditer(texte):
        for s in soupcons(html.unescape(t.group(1)), mode_ligne_erreur=True):
            trouves.append((f, 'trou', t.group(1), s))

for f, a, v, s in trouves:
    print('%s  %s  %s\n    %s' % (f.relative_to(RACINE), a, s, v[:160]))
print('%d pages de TD lues, %d soupçon(s).' % (pages, len(trouves)))
