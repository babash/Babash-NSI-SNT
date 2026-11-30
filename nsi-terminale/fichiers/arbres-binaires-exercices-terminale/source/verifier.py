#!/usr/bin/env python3
"""Recalcule par exécution les réponses des cinq feuilles et les compare à celles écrites dans les pages.

Usage, depuis la racine du dépôt :
  python3 -I nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/verifier.py
Pour chaque question de la table REPONSES, la réponse calculée ici doit être la première réponse
acceptée de la page (data-parcours pour une suite de valeurs, sinon data-reponse).
Les programmes des questions « code », « trous », « sortie » et « erreur » sont exécutés par charte/verifier-td.py.
Babash - NSI Tani Malandi · MIT.
"""
import html
import os
import re
import sys
from collections import deque

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)


class Noeud:
    def __init__(self, valeur, g=None, d=None):
        self.valeur = valeur
        self.gauche = g
        self.droit = d


def lire(s):
    """'7(3(1,5(4,_)),9)' -> Noeud (même écriture que dessiner-arbres.py)."""
    s = s.replace(' ', '')
    pos = 0

    def arbre():
        nonlocal pos
        if s[pos] == '_':
            pos += 1
            return None
        m = re.match(r'[^(),]+', s[pos:])
        v = m.group(0)
        pos += len(v)
        g = d = None
        if pos < len(s) and s[pos] == '(':
            pos += 1
            g = arbre()
            if s[pos] == ',':
                pos += 1
                d = arbre()
            pos += 1
        return Noeud(int(v) if v.isdigit() else v, g, d)
    return arbre()


def taille(a):
    return 0 if a is None else 1 + taille(a.gauche) + taille(a.droit)


def hauteur(a):
    return -1 if a is None else 1 + max(hauteur(a.gauche), hauteur(a.droit))


def prefixe(a):
    return [] if a is None else [a.valeur] + prefixe(a.gauche) + prefixe(a.droit)


def infixe(a):
    return [] if a is None else infixe(a.gauche) + [a.valeur] + infixe(a.droit)


def suffixe(a):
    return [] if a is None else suffixe(a.gauche) + suffixe(a.droit) + [a.valeur]


def largeur(a):
    f, r = deque([a]), []
    while f:
        n = f.popleft()
        if n is not None:
            r.append(n.valeur)
            f.append(n.gauche)
            f.append(n.droit)
    return r


def feuilles(a):
    if a is None:
        return []
    if a.gauche is None and a.droit is None:
        return [a.valeur]
    return feuilles(a.gauche) + feuilles(a.droit)


def profondeur(a, v, p=0):
    if a is None:
        return None
    if a.valeur == v:
        return p
    g = profondeur(a.gauche, v, p + 1)
    return g if g is not None else profondeur(a.droit, v, p + 1)


def appels_taille(a):
    return 1 if a is None else 1 + appels_taille(a.gauche) + appels_taille(a.droit)


def chemin(a, v):
    """Clés comparées par la recherche de v dans l'ABR a."""
    out = []
    while a is not None:
        out.append(a.valeur)
        if v == a.valeur:
            break
        a = a.gauche if v < a.valeur else a.droit
    return out


def appels_recherche(a, v):
    n = 1
    while a is not None and a.valeur != v:
        a = a.gauche if v < a.valeur else a.droit
        n += 1
    return n


def inserer(a, v):
    if a is None:
        return Noeud(v)
    if v < a.valeur:
        a.gauche = inserer(a.gauche, v)
    else:
        a.droit = inserer(a.droit, v)
    return a


def construire(cles):
    a = None
    for v in cles:
        a = inserer(a, v)
    return a


def est_abr(a, mini=None, maxi=None):
    if a is None:
        return True
    if (mini is not None and a.valeur <= mini) or (maxi is not None and a.valeur >= maxi):
        return False
    return est_abr(a.gauche, mini, a.valeur) and est_abr(a.droit, a.valeur, maxi)


def mystere(a):        # la méthode « mystere » de l'enseignant, écrite pour un nœud non vide
    if a.gauche is None and a.droit is None:
        return 0
    if a.gauche is None:
        return 1 + mystere(a.droit)
    if a.droit is None:
        return 1 + mystere(a.gauche)
    return 1 + max(mystere(a.droit), mystere(a.gauche))


def structure(a):
    return None if a is None else (a.valeur, structure(a.gauche), structure(a.droit))


def nb_feuilles(a):
    return len(feuilles(a))


def suite(l):
    return ' '.join(str(x) for x in l)


R1, R2, R3 = lire('A(B(D,E(G,_)),C(_,F))'), lire('7(3(1,5(4,_)),9)'), lire('12(5(2,9),18(15,_))')
I = lire('I(D(B,_),E(K(_,C),Z))')
A1, A2, A3 = lire('6(4(_,5),9(8,_))'), lire('M(L(_,P),R(N,_))'), lire('20(10(_,15),30(25,_))')
A5 = lire('40(20(10,30),50(_,60))')
A8 = construire([8, 3, 6, 10, 2, 14, 7, 4, 13])
assert structure(A8) == structure(lire('8(3(2,6(4,7)),10(_,14(13,_)))')), "l'ordre d'insertion de la feuille ABR 1 ne donne pas l'ABR dessiné"
assert structure(construire([8, 3, 10, 2, 6, 14, 4, 7, 13])) == structure(A8)
TROIS = lire('5(3,8)')
assert structure(construire([12, 5, 18, 2, 9, 15])) == structure(R3)
assert structure(construire([12, 18, 15, 5, 9, 2])) == structure(R3)
assert structure(construire([5, 12, 18, 2, 9, 15])) != structure(R3)
assert structure(construire([12, 5, 15, 18, 2, 9])) != structure(R3)
ABC = [lire('6(4(2,5),9(7,_))'), lire('6(4(2,5),9(10,12))'), lire('8(4(2,9),10(_,12))')]
assert [est_abr(t) for t in ABC] == [True, False, False]
assert not est_abr(lire('12(5(2,14),18)'))
assert all(est_abr(t) for t in (R3, A3, A5, A8, R2))
assert hauteur(construire([4, 2, 6, 1, 3, 5, 7])) == 2
assert [hauteur(construire(o)) for o in ([1, 2, 3, 4, 5, 6, 7], [4, 1, 2, 3, 5, 6, 7], [2, 4, 6, 1, 3, 5, 7])] == [6, 3, 3]

F1, F2, F3 = 'arbre/index.html', 'arbre/feuille-2.html', 'arbre/feuille-3.html'
F4, F5 = 'abr/index.html', 'abr/feuille-2.html'
REPONSES = {
    F1: {'q1': suite(feuilles(R2)), 'q2': taille(R2), 'q3': hauteur(R2), 'q4': profondeur(R2, 5),
         'q5': R2.gauche.droit.valeur, 'q7': I.droit.gauche.valeur, 'q9': taille(I), 'q10': hauteur(I), 'q11': suite(feuilles(I)),
         'q13': 7 - 1, 'q14': 2, 'q15': 2 ** 4 - 1, 'q18': hauteur(R2) + 1, 'q19': 0 + 1},
    F2: {'q1': suite(feuilles(A1)), 'q2': taille(A1), 'q3': hauteur(A1), 'q4': A1.droit.gauche.valeur, 'q5': taille(None),
         'q6': hauteur(None), 'q8': appels_taille(R2), 'q10': mystere(A1), 'q12b': 5 + 3 + 8},
    F3: {'q1': suite(feuilles(A2)), 'q2': taille(A2), 'q3': hauteur(A2), 'q4': A2.droit.gauche.valeur, 'q5': appels_taille(A2),
         'q6': suite(prefixe(I)), 'q7': suite(infixe(I)), 'q8': suite(suffixe(I)), 'q9': suite(largeur(I)),
         'q14': suite(largeur(R2)), 'q15': suite(infixe(R2)), 'q15b': suite(suffixe(R2))},
    F4: {'q0': suite(feuilles(A3)), 'q1': taille(A3), 'q2': hauteur(A3), 'q3': suite(prefixe(A3)), 'q4': suite(infixe(A3)),
         'q5': suite(largeur(A3)), 'q9': suite(largeur(A8)), 'q10': suite(infixe(A8)), 'q11': hauteur(A8),
         'q12': suite(chemin(A8, 7)), 'q13': suite(chemin(A8, 5)), 'q13b': suite(chemin(A8, 13)),
         'q15': hauteur(construire(sorted(infixe(A8)))), 'q17': hauteur(A8) + 1,
         'q20': hauteur(construire([8, 4, 12, 2, 6, 10, 14, 1, 3, 5, 7, 9, 11, 13, 15])),
         'q21': hauteur(construire([8, 4, 12, 2, 6, 10, 14, 1, 3, 5, 7, 9, 11, 13, 15])) + 1,
         'q22': hauteur(construire(range(1, 16))) + 1, 'q23a': hauteur(construire([16, 8, 24, 4, 12, 20, 28, 2, 6, 10, 14, 18, 22, 26, 30, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31])) + 1, 'q23': 9 + 1, 'q23b': 19 + 1},
    F5: {'q1': suite(infixe(A5)), 'q3': hauteur(A5), 'q4': suite(chemin(A5, 30)), 'q7': appels_recherche(R3, 16), 'q7b': appels_recherche(R3, 15),
         'q10b': appels_recherche(construire([2, 5, 9, 12, 15, 18]), 20), 'q10c': appels_recherche(R3, 20)},
}
# contrôles de valeurs écrites dans le texte des pages
assert appels_taille(TROIS) == 7 and appels_taille(lire('1(2(3,4),5)')) == 11
assert 2 ** 10 - 1 == 1023 and 2 ** 20 > 1_000_000 > 2 ** 19
assert chemin(R3, 9) == [12, 5, 9] and chemin(R3, 7) == [12, 5, 9]
assert mystere(R2) == hauteur(R2) == 3
assert suite(prefixe(R1)) == 'A B D E G C F' and suite(infixe(R1)) == 'D B G E A C F'
assert suite(suffixe(R1)) == 'D G E B F C A' and suite(largeur(R1)) == 'A B C D E F G'
assert taille(R1) == 7 and hauteur(R1) == 3 and feuilles(R1) == ['D', 'G', 'F']
assert nb_feuilles(R2) == 3 and nb_feuilles(I) == 3


def premiere(page, qid):
    t = open(os.path.join(RACINE, page), encoding='utf-8').read()
    m = re.search(r'<section class="td-q"[^>]*\bid="%s"[^>]*>' % re.escape(qid), t)
    assert m, f'{page} {qid} : question introuvable'
    tag = m.group(0)
    p = re.search(r'data-parcours="([^"]*)"', tag)
    if p:
        return html.unescape(p.group(1))
    r = re.search(r'data-reponse="([^"]*)"', tag)
    return html.unescape(r.group(1)).split('|')[0]


erreurs = 0
n = 0
for page, qs in REPONSES.items():
    for qid, calcul in qs.items():
        n += 1
        ecrit = premiere(page, qid)
        if str(calcul) != ecrit:
            erreurs += 1
            print(f'ÉCART {page} {qid} : page « {ecrit} », calcul « {calcul} »')
print(f'{n} réponses recalculées, {erreurs} écart(s).')
sys.exit(1 if erreurs else 0)
