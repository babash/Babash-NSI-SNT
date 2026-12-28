#!/usr/bin/env python3
"""Temps du tronc de la feuille « Les variables » (T476, T481 ; C24 : temps au barème × 1,5 ≤ durée annoncée).

Le barème est celui des TD des arbres (nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/temps-tronc.py,
T349), en minutes d'un·e élève moyen·ne, lecture de la consigne comprise ; seuls les types utiles ici sont repris.
« Cocher les identifiants » = une liste ; trois valeurs à donner = trois nombres, mais la troisième de Q2, une
multiplication à la main avec quatre décimales, compte pour un raisonnement (Critique T478) ; un programme de cinq lignes à dérouler = une trace.
Le tronc d'une feuille qui annonce « 30 minutes » ne dépasse pas 20 minutes (enseignant, 15/12 : « 30 min, 20 au
barème »). Le script lit la page : une question est dans le tronc si elle n'a pas data-bonus ; il compte les questions
du papier (une question à deux formes, une seule fois) et vérifie que l'en-tête, à l'écran et sur papier, dit le même
nombre. Usage : python3 -I source/temps-tronc-variables.py"""
import os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
BAREME = {'nombre': .75, 'liste': 1, 'choix': 1, 'raisonner': 1.5, 'phrase': 2, 'trace': 3, 'retenir': 1.5, 'exemple': 1}
COCHER, VALEURS = ['liste'], ['nombre'] * 3
TYPES = {'q1': COCHER, 'q2': ['nombre', 'nombre', 'raisonner'], 'q3-papier': ['phrase'], 'q4': COCHER, 'q5': VALEURS, 'q6-papier': ['phrase'],
         'q7': COCHER, 'q8': VALEURS, 'q9-papier': ['phrase'], 'q10': ['trace'], 'q11': ['nombre'], 'q12': ['trace'],
         'q13': ['nombre'], 'q14': ['trace'], 'q15': ['nombre'], 'q16': ['choix'], 'q17': ['trace'], 'q18': ['nombre'],
         'q19': ['choix']}
# lectures : le bloc, son type, les questions qui en ont besoin (None : toujours lu)
LECTURES = [('À retenir', 'retenir', None),
            ('le programme du périmètre', 'exemple', ['q1', 'q2', 'q3-papier']),
            ('le programme du formulaire', 'exemple', ['q4', 'q5', 'q6-papier']),
            ('le programme de la multiplication', 'exemple', ['q7', 'q8', 'q9-papier'])]

texte = open(os.path.join(ICI, '..', 'exercices-variables', 'index.html'), encoding='utf-8').read()
tronc, bonus = [], []
for attributs in re.findall(r'<section class="td-q"([^>]*)>', texte):
    if 'data-support="ecran"' not in attributs:
        (bonus if 'data-bonus' in attributs else tronc).append(re.search(r'\bid="([^"]+)"', attributs).group(1))


def temps(questions, toujours):
    lues = [(nom, BAREME[t]) for nom, t, q in LECTURES if (toujours if q is None else set(q) & set(questions))]
    return sum(BAREME[t] for q in questions for t in TYPES[q]) + sum(m for _, m in lues), lues


total, lues = temps(tronc, True)
plus, _ = temps(bonus, False)
entetes = re.findall(r'(\d+) minutes · (\d+) questions et (\d+) bonus', texte)
bon = len(entetes) == 2 and set(entetes) == {('30', str(len(tronc)), str(len(bonus)))}
print(f'Tronc de {len(tronc)} questions : {total:g} min au barème, {total * 1.5:g} min × 1,5, pour 30 annoncées ; '
      f'{len(bonus)} bonus : {plus:g} min au barème' + ('' if bon else ' ; EN-TÊTE À REVOIR'))
print('   questions : ' + ', '.join(f'{q} {sum(BAREME[t] for t in TYPES[q]):g}' for q in tronc))
print('   lectures  : ' + ', '.join(f'{nom} {m:g}' for nom, m in lues))
sys.exit(0 if bon and total <= 20 else 1)
