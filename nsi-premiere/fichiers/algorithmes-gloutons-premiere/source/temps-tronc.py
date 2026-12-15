#!/usr/bin/env python3
"""Temps du tronc des deux feuilles de « Golden Sac » (T367 ; C24 : temps au barème × 1,5 ≤ durée annoncée).

Le barème est celui des TD des arbres (nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/temps-tronc.py,
T349), en minutes d'un·e élève moyen·ne, lecture de la consigne comprise ; seuls les types utiles ici sont repris.
Les élèves de l'enseignant sont 1,5 fois plus lents : le temps au barème × 1,5 est comparé à la durée annoncée
dans l'en-tête de chaque feuille (« 40 minutes », « 30 minutes »). Feuille 1 : « Garder (une séance) » (enseignant,
15/12) : le tronc n'est pas raccourci ; un bloc « Automatismes » (4 questions au moins, 0,5 min chacune) le ferait
dépasser 40 minutes réelles : il n'est pas ajouté.
Le script lit chaque page : une question est dans le tronc si elle n'a pas data-bonus et n'est pas dans
« Pour aller plus loin » ; il compte les questions du papier (une question à deux formes, une seule fois) et vérifie
que l'en-tête dit le même nombre.
Usage : python3 -I source/temps-tronc.py"""
import os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
BAREME = {'auto': .5, 'nombre': .75, 'liste': 1, 'choix': 1, 'phrase': 2, 'trace': 3, 'fonction': 3,
          'instruction': 3, 'retenir': 1.5, 'exemple': 1, 'exemple-long': 1.5}
FEUILLES = [
    ('Feuille 1', 'golden-sac/index.html', 40, {
        'q1': 'choix', 'q2': 'choix', 'q3': 'instruction', 'q4-papier': 'phrase', 'q5': 'instruction',
        'q6': 'nombre', 'q7': 'choix', 'q8': 'nombre', 'q9': 'nombre', 'q10-papier': 'phrase', 'q11': 'choix',
        'q12-papier': 'trace', 'q13-papier': 'trace', 'q14': 'choix'},
     [('À retenir', 'retenir', None),
      ('exemple : le panier du marché (ajouter, modifier)', 'exemple', ['q3', 'q5'])]),
    ('Feuille 2', 'golden-sac/feuille-2.html', 30, {
        'q1-papier': 'phrase', 'q2-papier': 'phrase', 'q3-papier': 'liste', 'q4': 'liste', 'q5-papier': 'phrase',
        'q6': 'fonction'},
     [('À retenir', 'retenir', None),
      ('le code de choisir_meilleur', 'exemple-long', ['q1-papier', 'q2-papier', 'q3-papier', 'q4', 'q5-papier']),
      ('exemple : les mangues et la boucle while', 'exemple', ['q6'])]),
]


def questions(page):
    t = open(page, encoding='utf-8').read()
    apl = t.find('class="td-aller-plus-loin"')
    out = []
    for m in re.finditer(r'<section class="td-q"([^>]*)>', t):
        a = m.group(1)
        qid = re.search(r'\bid="([^"]+)"', a).group(1)
        out.append((qid, 'data-support="ecran"' not in a, 'data-bonus' not in a and not (0 < apl < m.start())))
    return t, out


ok = True
for nom, chemin, annonce, types, lectures in FEUILLES:
    texte, qs = questions(os.path.join(ICI, '..', chemin))
    tronc = [q for q, papier, tr in qs if papier and tr]
    autres = [q for q, papier, tr in qs if papier and not tr]
    manque = [q for q in tronc if q not in types]
    if manque:
        print(f'{nom} : type inconnu pour {manque}')
        ok = False
        continue
    total = sum(BAREME[types[q]] for q in tronc) + sum(BAREME[ty] for _, ty, b in lectures if b is None or set(b) & set(tronc))
    duree = re.search(r'(\d+) minutes · (\d+) questions(?: et (\d+) bonus)?', texte)
    bon = duree and int(duree.group(1)) == annonce and int(duree.group(2)) == len(tronc) and int(duree.group(3) or 0) == len(autres)
    print(f'{nom} : tronc de {len(tronc)} questions, {total:g} min au barème, {total * 1.5:g} min réelles '
          f'pour {annonce} annoncées ; {len(autres)} en plus' + ('' if bon else ' ; EN-TÊTE À REVOIR'))
    print('   questions : ' + ', '.join(f'{q} {types[q]} {BAREME[types[q]]:g}' for q in tronc))
    print('   lectures  : ' + ', '.join(f'{l} {BAREME[ty]:g}' for l, ty, b in lectures if b is None or set(b) & set(tronc)))
    ok = ok and bon and total * 1.5 <= annonce
sys.exit(0 if ok else 1)
