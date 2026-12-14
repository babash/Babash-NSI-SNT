#!/usr/bin/env python3
"""Temps du tronc des cinq feuilles des arbres (T349 ; C24, 8/12 : « Finir en 30 min pour de vrai »).

Un seul barème pour les cinq feuilles. Il réunit les deux barèmes de T347 (feuilles 1 à 3, écrit dans son rapport) et de
T348 (`temps-tronc-abr.py`, ABR 1 et 2), en gardant pour chaque type la valeur la plus prudente (la plus longue).
Minutes d'un·e élève moyen·ne, lecture de la consigne comprise :

  type          minutes  T347          T348           exemples
  auto            0,5    0,5           0,5            un nombre, une valeur dans « Automatismes »
  auto-liste      1      0,5           1              une liste (feuilles, parcours) ou un enfant dans « Automatismes »
  nombre          0,75   0,75 à 1      0,5            une valeur, une taille, une hauteur, un nombre d'appels, hors « Automatismes »
  liste           1      0,75 à 1      1              une liste de clés, une expression, une clé, « de quel nœud devient-il l'enfant »
  choix           1      0,75 à 1      1              un choix unique (ou « où va-t-elle ? » écrit sur papier)
  raisonner       1,5    -             1,5            une valeur qui demande un dessin ou un calcul de tête (une hauteur après 9 insertions)
  cocher          2      -             2              cocher parmi trois arbres
  phrase          2      2             1,5            justifier ou expliquer en une phrase
  trace           3      3             2,5            une trace à compléter
  fonction        3      3             3              une fonction à trous à compléter
  erreur          3      3             2,5            « Trouve l'erreur »
  instruction     3      3             -              écrire un nœud ou un arbre en une instruction Python
  dessin          4      3             4              dessiner un arbre de 7 à 9 nœuds
  inserer-dessin  5,5    -             -              insérer plus de 7 clés puis dessiner l'ABR (dessin + raisonner ; T355,
                                                      règle de la Critique T352)
  retenir         1,5    -             1,5            lire « À retenir »
  exemple         1      1             0,5 à 1        lire un exemple résolu court (moins de 200 caractères, sans trace)
  exemple-long    1,5    1,5           1              lire un exemple résolu long, une trace ou plusieurs dessins

Un exemple résolu n'est compté que si une question du tronc en a besoin ; « À retenir » est toujours compté.
Le tronc d'une feuille qui annonce « 30 minutes » ne dépasse pas 20 minutes à ce barème (× 1,5 = 30 : les élèves de
l'enseignant sont 1,5 fois plus lents que l'élève moyen·ne du barème).
Le script lit chaque page : une question est dans le tronc si elle n'a pas data-bonus et n'est pas dans
« Pour aller plus loin ». Il compte les questions du papier (une question à deux formes, papier et écran, une seule fois)
et vérifie que l'en-tête (« N questions, puis M en plus ») dit le même nombre.
Usage : python3 -I source/temps-tronc.py
"""
import os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
BAREME = {'auto': .5, 'auto-liste': 1, 'nombre': .75, 'liste': 1, 'choix': 1, 'raisonner': 1.5, 'cocher': 2,
          'phrase': 2, 'trace': 3, 'fonction': 3, 'erreur': 3, 'instruction': 3, 'dessin': 4, 'inserer-dessin': 5.5,
          'retenir': 1.5, 'exemple': 1, 'exemple-long': 1.5}

# Pour chaque feuille : le type de chaque question imprimée (id de sa forme papier) et les lectures, avec les
# questions qui en ont besoin.
FEUILLES = [
    ('Feuille 1', 'arbre/index.html', {
        'q1': 'auto-liste', 'q2': 'auto', 'q3': 'auto', 'q4': 'auto', 'q5': 'auto', 'q5b': 'auto',
        'qt1': 'nombre', 'qt3': 'nombre', 'qt2': 'nombre', 'qt4': 'raisonner',
        'q6-papier': 'dessin', 'q11b-papier': 'dessin', 'q7': 'nombre', 'q8': 'liste', 'q9': 'nombre',
        'q10': 'nombre', 'q11': 'liste', 'q12a': 'instruction', 'q12d': 'instruction', 'q12': 'instruction',
        'q13': 'nombre', 'q14': 'nombre', 'q18': 'nombre', 'q18b': 'nombre'},
     [('À retenir', 'retenir', None),
      ('exemple : la classe et le code de l\'arbre des lettres', 'exemple-long',
       ['q6-papier', 'q11b-papier', 'q7', 'q8', 'q9', 'q10', 'q11']),
      ('exemple : l\'arbre ci-contre s\'écrit', 'exemple', ['q12a', 'q12d', 'q12']),
      ('exemple : avec 3 nœuds, le plus bas, le plus haut', 'exemple', ['q13', 'q14', 'q18', 'q18b']),
      ('exemple : un sujet qui compte les nœuds', 'exemple-long', ['q18', 'q18b'])]),
    ('Feuille 2', 'arbre/feuille-2.html', {
        'q1': 'auto-liste', 'q2': 'auto', 'q3': 'auto', 'q4': 'auto', 'q5': 'auto', 'q6': 'auto',
        'q7': 'trace', 'q10': 'raisonner', 'q10b': 'nombre', 'q11-papier': 'phrase', 'q12b': 'fonction',
        'q12': 'erreur', 'q13t': 'fonction'},
     [('À retenir', 'retenir', None),
      ('exemple : le déroulé de taille, avec ses arbres vides', 'exemple-long', ['q7']),
      ('le code de mystere', 'exemple', ['q10', 'q10b', 'q11-papier'])]),
    ('Feuille 3', 'arbre/feuille-3.html', {
        'q1': 'auto-liste', 'q2': 'auto', 'q3': 'auto', 'q4': 'auto', 'q4c': 'auto', 'q4d': 'auto',
        'q6': 'liste', 'q7': 'liste', 'q8': 'liste', 'q9': 'liste', 'q10a': 'trace', 'q10': 'fonction',
        'q10p': 'liste', 'q10r': 'liste', 'q11w': 'nombre', 'q13': 'fonction', 'q15': 'liste',
        'q16-papier': 'phrase'},
     [('À retenir', 'retenir', None),
      ('exemple : le préfixe à la main', 'exemple', ['q6', 'q7', 'q8', 'q9']),
      ('exemple : prefixe et ses appels', 'exemple-long', ['q10a', 'q10', 'q10p', 'q10r']),
      ('exemple : la file du parcours en largeur', 'exemple-long', ['q11w', 'q13'])]),
    ('ABR 1', 'abr/index.html', {
        'q0': 'auto-liste', 'q1': 'auto', 'q2': 'auto', 'q4': 'auto-liste', 'q4b': 'auto-liste',
        'q5b': 'auto-liste', 'q6': 'cocher', 'q7': 'liste', 'q8': 'liste', 'q8b-papier': 'phrase',
        'q9c': 'liste', 'q9d': 'liste', 'q9-papier': 'inserer-dessin', 'q10': 'liste', 'q11': 'nombre', 'q12': 'liste',
        'q13': 'liste', 'q14': 'choix', 'q15': 'raisonner', 'q17': 'nombre', 'q17b': 'nombre', 'q17c': 'liste'},
     [('À retenir', 'retenir', None),
      ('exemple : est-ce un ABR', 'exemple-long', ['q6', 'q7', 'q8', 'q8b-papier']),
      ('exemple : chercher', 'exemple-long', ['q9c', 'q12', 'q13']),
      ('exemple : insérer, cinq dessins', 'exemple-long', ['q9d', 'q9-papier', 'q10', 'q11', 'q14']),
      ('exemple : le coût', 'exemple-long', ['q15', 'q17', 'q17b', 'q17c'])]),
    ('ABR 2', 'abr/feuille-2.html', {
        'q1': 'auto-liste', 'q2': 'auto', 'q3': 'auto', 'q4': 'auto-liste', 'q5-papier': 'choix',
        'q5b': 'nombre', 'q5c': 'nombre', 'q6': 'trace', 'q7': 'nombre', 'q8': 'erreur', 'q8d': 'trace',
        'q8e': 'nombre', 'q9': 'fonction', 'q12t': 'fonction'},
     [('À retenir (code)', 'retenir', None),
      ('exemple : la trace de rechercher', 'exemple-long', ['q5c', 'q6', 'q7', 'q8']),
      ('exemple : la trace d\'inserer', 'exemple-long', ['q8d', 'q8e', 'q9']),
      ('« Seul l\'appel sur l\'arbre vide crée un nœud… »', 'exemple', ['q8d', 'q8e', 'q9']),
      ('exemple : la plus petite clé', 'exemple', ['q12t'])]),
]


def questions(page):
    """(id, papier, tronc) de chaque question, dans l'ordre de la page."""
    t = open(page, encoding='utf-8').read()
    apl = t.find('class="td-aller-plus-loin"')
    out = []
    for m in re.finditer(r'<section class="td-q"([^>]*)>', t):
        a = m.group(1)
        qid = re.search(r'\bid="([^"]+)"', a).group(1)
        papier = 'data-support="ecran"' not in a
        tronc = 'data-bonus' not in a and not (0 < apl < m.start())
        out.append((qid, papier, tronc))
    return t, out


ok = True
for nom, chemin, types, lectures in FEUILLES:
    page = os.path.join(ICI, '..', chemin)
    texte, qs = questions(page)
    tronc = [q for q, papier, tr in qs if papier and tr]
    autres = [q for q, papier, tr in qs if papier and not tr]
    manque = [q for q in tronc if q not in types]
    if manque:
        print(f'{nom} : type inconnu pour {manque}')
        ok = False
        continue
    detail = [(q, types[q], BAREME[types[q]]) for q in tronc]
    lu = [(l, BAREME[ty]) for l, ty, besoin in lectures if besoin is None or set(besoin) & set(tronc)]
    total = sum(m for *_, m in detail) + sum(m for _, m in lu)
    entete = re.search(r'(\d+) questions, puis (\d+) en plus', texte)
    bon_entete = entete and (int(entete.group(1)), int(entete.group(2))) == (len(tronc), len(autres))
    print(f'{nom} : tronc de {len(tronc)} questions, {total:g} min au barème ({total * 1.5:g} min × 1,5) ; '
          f'{len(autres)} en plus' + ('' if bon_entete else ' ; EN-TÊTE À REVOIR'))
    print('   questions : ' + ', '.join(f'{q} {ty} {m:g}' for q, ty, m in detail))
    print('   lectures  : ' + ', '.join(f'{l} {m:g}' for l, m in lu))
    ok = ok and total <= 20 and bon_entete
sys.exit(0 if ok else 1)
