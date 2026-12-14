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
A1, A2, A3 = lire('6(4(_,5(2,_)),9(8,_))'), lire('M(L,R(N(_,P),S))'), lire('20(10(5,_),30(25(_,27),40))')
A5 = lire('40(20(10,30),50(_,60))')
A8 = construire([8, 3, 6, 10, 1, 14, 7, 4, 13])
assert structure(A8) == structure(lire('8(3(1,6(4,7)),10(_,14(13,_)))')), "l'ordre d'insertion de la feuille ABR 1 ne donne pas l'ABR dessiné"
assert suite(largeur(A8)) != '8 3 6 10 1 14 7 4 13'  # la réponse n'est pas l'ordre donné
TROIS = lire('5(3,8)')
assert structure(construire([12, 5, 18, 2, 9, 15])) == structure(R3)
assert structure(construire([12, 18, 15, 5, 9, 2])) == structure(R3)
assert structure(construire([5, 12, 18, 2, 9, 15])) != structure(R3)
assert structure(construire([12, 5, 15, 18, 2, 9])) != structure(R3)
ABC = [lire('6(4(2,5),9(7,_))'), lire('6(4(2,5),9(10,12))'), lire('8(4(2,9),10(_,12))')]
assert [est_abr(t) for t in ABC] == [True, False, False]
assert not est_abr(lire('12(5(2,14),18)'))
assert all(est_abr(t) for t in (R3, A3, A5, A8, R2)) and est_abr(A3.droit)
assert [hauteur(construire(o)) for o in ([1, 2, 3, 4, 5, 6, 7],)] == [6]
assert hauteur(construire([4, 2, 6, 1, 3, 5, 7])) == 2
assert [hauteur(construire(o)) for o in ([1, 2, 3, 4, 5, 6, 7], [4, 1, 2, 3, 5, 6, 7], [2, 4, 6, 1, 3, 5, 7])] == [6, 3, 3]


# phase 2 : les questions ajoutées
def nb_vides(a):
    return 1 if a is None else nb_vides(a.gauche) + nb_vides(a.droit)


def somme(a):
    return 0 if a is None else a.valeur + somme(a.gauche) + somme(a.droit)


def positifs(a):
    if a is None:
        return True
    if a.valeur <= 0:
        return False
    return positifs(a.gauche) and positifs(a.droit)


def rechercher(a, v):
    if a is None:
        return False
    if v == a.valeur:
        return True
    return rechercher(a.gauche, v) if v < a.valeur else rechercher(a.droit, v)


def evaluer(a):
    if a.gauche is None:
        return a.valeur
    g, d = evaluer(a.gauche), evaluer(a.droit)
    return g + d if a.valeur == '+' else g * d


def reconstruire(pre, inf):
    """L'arbre dont le préfixe et l'infixe sont donnés."""
    if not pre:
        return None
    r = pre[0]
    k = inf.index(r)
    return Noeud(r, reconstruire(pre[1:k + 1], inf[:k]), reconstruire(pre[k + 1:], inf[k + 1:]))


def ordre_pile(a):
    r, pile = [], [a]
    while pile:
        n = pile.pop()
        if n is not None:
            r.append(n.valeur)
            pile.append(n.gauche)
            pile.append(n.droit)
    return r


def parent_insertion(a, v):
    p = None
    while a is not None:
        p = a
        a = a.gauche if v < a.valeur else a.droit
    return p.valeur


def hauteur_mini(n):
    h = 0
    while 2 ** (h + 1) - 1 < n:
        h += 1
    return h


TOURNOI = lire('1re 1(2de 2(2de 1,2de 2),1re 1(1re 1,Tle 1))')
TOURNOI_8 = lire('m(m(m(A,B),m(C,D)),m(m(E,F),m(G,H)))')     # T249 : un tournoi de 8 équipes


def matchs_de(a, equipe):
    """Le nombre de matchs joués par une équipe : les nœuds internes où elle est inscrite (T249)."""
    if a is None or (a.gauche is None and a.droit is None):
        return 0
    return (a.valeur == equipe) + matchs_de(a.gauche, equipe) + matchs_de(a.droit, equipe)
DOSSIERS = lire('Téléphone(Photos(Plage,Lycée),Documents(_,Cours(NSI,Maths)))')
CALCUL, CALCUL_B = lire('×(+(2,3),4)'), lire('+(2,×(3,4))')
T = reconstruire('T O L U R S'.split(), 'L O T R U S'.split())
assert suite(prefixe(T)) == 'T O L U R S' and suite(infixe(T)) == 'L O T R U S'
PRENOMS = construire(['Mariam', 'Faïza', 'Soilihi', 'Anli', 'Ibrahim', 'Nathan', 'Zaïnaba'])
assert structure(PRENOMS) == structure(lire('Mariam(Faïza(Anli,Ibrahim),Soilihi(Nathan,Zaïnaba))'))
BAC = construire([15, 6, 23, 4, 7, 71, 5, 50])
assert structure(BAC) == structure(lire('15(6(4(_,5),7),23(_,71(50,_)))'))
R3P = construire([12, 5, 18, 2, 9, 15, 13, 1, 20])
assert structure(R3P) == structure(lire('12(5(2(1,_),9),18(15(13,_),20))'))
assert evaluer(CALCUL) == 20 and chemin(R3, 16) == [12, 18, 15]

def appels_nb_feuilles(a):
    """Le nombre d'appels de nb_feuilles (feuille 2) : une feuille renvoie 1 sans appeler ses arbres vides."""
    if a is None or (a.gauche is None and a.droit is None):
        return 1
    return 1 + appels_nb_feuilles(a.gauche) + appels_nb_feuilles(a.droit)


def tours_largeur(a):
    """Le nombre de tours de la boucle while de largeur (feuille 3) : un par élément sorti de la file."""
    file, n = [a], 0
    while len(file) > 0:
        x = file.pop(0)
        n += 1
        if x is not None:
            file.append(x.gauche)
            file.append(x.droit)
    return n


F1, F2, F3 = 'arbre/index.html', 'arbre/feuille-2.html', 'arbre/feuille-3.html'
F4, F5 = 'abr/index.html', 'abr/feuille-2.html'
REPONSES = {
    F1: {'q1': suite(feuilles(R2)), 'q2': taille(R2), 'q3': hauteur(R2), 'q4': profondeur(R2, 5),
         'q5': R2.gauche.droit.valeur, 'q7': I.droit.gauche.valeur, 'q9': taille(I), 'q10': hauteur(I), 'q11': suite(feuilles(I)),
         'q13': 7 - 1, 'q14': 2, 'q15': 2 ** 4 - 1, 'q18': hauteur(R2) + 1, 'q19': hauteur(I) + 1,
         'qt1': taille(TOURNOI) - len(feuilles(TOURNOI)), 'qt2': hauteur(TOURNOI),
         'q18b': hauteur(lire('1(2,3)')) + 1, 'qe3': len(feuilles(CALCUL_B)),
         'qt3': matchs_de(TOURNOI, TOURNOI.valeur), 'qt4': taille(TOURNOI_8) - len(feuilles(TOURNOI_8)), 'q5b': taille(R2.gauche),
         'qd1': taille(DOSSIERS), 'qd2': hauteur(DOSSIERS), 'qd3': len(feuilles(DOSSIERS)),
         'q9b': I.droit.droit.valeur, 'q11b': suite(largeur(I.droit)), 'q11c': hauteur(I.droit), 'q11d': taille(I.droit),
         'q11e': I.droit.gauche.valeur, 'q11g': suite(feuilles(I.droit)), 'qe2': hauteur(CALCUL_B),
         'q15a': hauteur(lire('1(2(3(4,_),_),_)')) + 1, 'q15e': 2 ** 5 - 1, 'q15b': hauteur_mini(10), 'q15c': 10 - 1,
         'q19b': hauteur(construire(range(7))) + 1, 'q19d': hauteur(CALCUL) + 1},
    F2: {'q1': suite(feuilles(A1)), 'q2': taille(A1), 'q3': hauteur(A1), 'q4': A1.droit.gauche.valeur, 'q5': taille(None),
         'q6': hauteur(None), 'q8': appels_taille(R2), 'q10': mystere(lire('6(4,9(8(_,7),_))')),
         'q8a': nb_vides(R2), 'q8b': 2 * 100 + 1, 'q8c': appels_nb_feuilles(R2), 'q10b': taille(lire('6(4,9(8(_,7),_))')), 'q12a2': nb_vides(TROIS), 'q12c': somme(R2),
         'q13b': positifs(Noeud(4, Noeud(-2)))},
    F3: {'q11w': tours_largeur(lire('5(3(1,4),8(7(6,_),9(_,10(_,11))))')) if taille(lire('5(3(1,4),8(7(6,_),9(_,10(_,11))))')) == 10 else 'arbre de 10 nœuds faux', 'q10p': suite(infixe(lire('2(_,3)'))), 'q10r': suite(infixe(lire('2(1,_)'))), 'q4c': profondeur(A2, 'P'), 'q4d': taille(A2.droit.gauche), 'q1': suite(feuilles(A2)), 'q2': taille(A2), 'q3': hauteur(A2), 'q4': A2.droit.gauche.valeur, 'q5': appels_taille(A2),
         'q6': suite(prefixe(I)), 'q7': suite(infixe(I)), 'q8': suite(suffixe(I)), 'q9': suite(largeur(I)),
         'q14': suite(largeur(R2)), 'q15': suite(infixe(R2)), 'q15b': suite(suffixe(R2)),
         'q4b': suite(largeur(A2)), 'q9b': suite(largeur(T)), 'q9c': hauteur(T), 'q9d': suite(suffixe(T)),
         'q9h': T.droit.valeur, 'q9m': T.gauche.valeur, 'q9i': suite(feuilles(T)),
         'q9e': suite(infixe(CALCUL)), 'q9f': suite(prefixe(CALCUL)), 'q9g': suite(suffixe(CALCUL)),
         'q9k': evaluer(CALCUL_B), 'q9l': taille(CALCUL), 'q13c': suite(ordre_pile(R2)), 'q15a': suite(prefixe(R2)),
         'q13d': suite(ordre_pile(I))},
    F4: {'q0': suite(feuilles(A3)), 'q1': taille(A3), 'q2': hauteur(A3), 'q4': suite(infixe(A3)),
         'q5': 'oui' if est_abr(A3.droit) else 'non',
         'q7': 10, 'q8': 9,
         'q9': suite(largeur(A8)), 'q10': suite(infixe(A8)), 'q11': hauteur(A8),
         'q12': suite(chemin(A8, 7)), 'q13': suite(chemin(A8, 5)),
         'q15': hauteur(construire(sorted(infixe(A8)))), 'q17': hauteur(A8) + 1,
         'q20': hauteur(construire([8, 4, 12, 2, 6, 10, 14, 1, 3, 5, 7, 9, 11, 13, 15])),
         'q22': hauteur(construire(range(1, 16))) + 1,
         'q5b': parent_insertion(A3, 22), 'qp1': suite(chemin(PRENOMS, 'Nathan')), 'qp2': parent_insertion(PRENOMS, 'Kamal'),
         'qp3': suite(infixe(PRENOMS)), 'q16b': suite(largeur(construire([40, 20, 60, 10, 30, 50, 70]))),
         'q16c': hauteur(construire([40, 20, 60, 10, 30, 50, 70])), 'q16d': hauteur(construire([40, 20, 60, 10, 30, 50, 70])) + 1,
         'q22c': hauteur_mini(1023) + 1, 'q22d': 1023,
         'q30': suite(largeur(BAC)), 'q31': hauteur(BAC), 'q32': suite(chemin(BAC, 50)), 'q32b': parent_insertion(BAC, 60), 'q33': suite(feuilles(BAC))},
    F5: {'q1': suite(infixe(A5)), 'q3': hauteur(A5), 'q4': suite(chemin(A5, 30)), 'q7': appels_recherche(R3, 16),
         'q10b': appels_recherche(construire([2, 5, 9, 12, 15, 18]), 20), 'q10c': appels_recherche(R3, 20),
         'q7b': len(chemin(R3, 2)), 'q7c': rechercher(R3, 15), 'q8e': appels_recherche(R3, 16), 'q10d': appels_taille(R3),
         'q10f': rechercher(lire('6(4(2,5),9(10,12))'), 10), 'q10h': suite(largeur(R3P)), 'q10i': hauteur(R3P),
         'q10j': parent_insertion(R3, 13), 'q10k': suite(infixe(R3P)),
         'q10l': suite(chemin(R3P, 14)), 'q10n': min(infixe(R3P))},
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


# T257 (feuilles ABR, C20 et C21) : les réponses des questions ajoutées ou changées, recalculées
def plus_profonde(a, p=0):
    """(profondeur, clé) du nœud le plus profond."""
    if a is None:
        return (-1, None)
    return max((p, a.valeur), plus_profonde(a.gauche, p + 1), plus_profonde(a.droit, p + 1), key=lambda x: x[0])


COMPLET = construire([40, 20, 60, 10, 30, 50, 70])
INES = lire('30(20(22,25),40(35,_))')                      # l'arbre faux d'Inès
assert not est_abr(INES) and structure(construire([30, 20, 40, 25, 35])) == structure(lire('30(20(_,25),40(35,_))'))
REPONSES[F4].update({
    'q4b': suite(prefixe(A3)), 'q4c': suite(largeur(A3)),
    'q5': 'oui' if est_abr(R3.gauche) else 'non',          # q5 : le sous-arbre de racine 5 de l'ABR 12, dessiné à côté
    'q9c': suite(chemin(R3, 16)), 'q9d': parent_insertion(R3, 16),
    'q16g': suite(chemin(COMPLET, 35)),
    'q17': hauteur(A3) + 1, 'q17b': len(chemin(A3, 40)), 'q17c': plus_profonde(A3)[1],
    'qi1': 22, 'qi2': parent_insertion(construire([30, 20, 40, 25, 35]), 22),
    'qp4': suite(chemin(PRENOMS, 'Zoé')),
})
REPONSES[F5].update({'q5c': rechercher(R3, 7)})
assert 'Zoé' not in infixe(PRENOMS) and len(chemin(A3, 27)) == hauteur(A3) + 1
assert structure(construire([50, 30, 70, 20, 40])) == structure(lire('50(30(20,40),70)'))


# T264 (suites de la Critique T260) : à l'écran, les arbres à dessiner se rendent par leur préfixe (une suite qui ne
# recopie pas l'ordre d'insertion donné) ; la question 19 porte sur d'autres clés que celles de la 13 (son infixe est
# la réponse de la 14).
NEUF = [2, 4, 5, 9, 11, 16, 17, 20, 23]
REPONSES[F4].update({
    'q9': suite(prefixe(A8)), 'q16b': suite(prefixe(COMPLET)), 'q30': suite(prefixe(BAC)),
    'q15': hauteur(construire(NEUF)),
})
for ordre, arbre in (([8, 3, 6, 10, 1, 14, 7, 4, 13], A8), ([40, 20, 60, 10, 30, 50, 70], COMPLET), ([15, 6, 23, 4, 7, 71, 5, 50], BAC)):
    assert suite(prefixe(arbre)) != suite(ordre) and suite(prefixe(arbre)) != suite(infixe(arbre))
assert NEUF == sorted(NEUF) and suite(NEUF) != suite(infixe(A8)) and len(NEUF) == taille(A8)
assert sorted([11, 5, 17, 2, 9, 16, 20, 4, 23]) == NEUF and hauteur(construire([11, 5, 17, 2, 9, 16, 20, 4, 23])) == 3
assert suite(infixe(BAC)) == '4 5 6 7 15 23 50 71'                        # la consigne de la question 46
assert parent_insertion(construire([30, 20, 40, 25, 35]), 22) == 25 and 22 > 20   # la correction de la question 30
PAS_ABR = lire('6(4(2,5),9(10,12))')
assert chemin(PAS_ABR, 10) == [6, 9, 12] and PAS_ABR.droit.gauche.valeur == 10    # la correction de la question 64
assert appels_recherche(construire([2, 5, 9, 12, 15, 18]), 20) == 7 and chemin(R3, 20) == [12, 18]  # question 69

# T269 : les données ajoutées aux consignes et aux exemples résolus (feuille 3, question 90 ; ABR 1, partie 4)
DEUX = Noeud(2, Noeud(1), Noeud(3))
assert ordre_pile(DEUX) == [2, 3, 1]                           # « l'arbre de racine 2, d'enfants 1 et 3, se lit 2, 3, 1 »
assert ordre_pile(R2) == [7, 9, 3, 5, 4, 1]                    # la correction de la question 90
TRENTE_ET_UN = list(range(1, 32))
assert hauteur_mini(31) == 4 and 1 + 2 + 4 + 8 + 16 == 31      # « complet (1 + 2 + 4 + 8 + 16 nœuds, hauteur 4) »
assert hauteur(construire(TRENTE_ET_UN)) == 30                 # « une seule branche (hauteur 30) »
assert len(chemin(construire(TRENTE_ET_UN), 31)) == 31         # « jusqu'à 31 comparaisons »
def _complet(cles):                                            # l'ABR complet de ces clés : la médiane d'abord
    if not cles:
        return []
    m = len(cles) // 2
    return [cles[m]] + _complet(cles[:m]) + _complet(cles[m + 1:])
assert hauteur(construire(_complet(TRENTE_ET_UN))) == 4 and max(len(chemin(construire(_complet(TRENTE_ET_UN)), v)) for v in TRENTE_ET_UN) == 5
# l'exemple ne donne plus les réponses des questions 33, 34 et 37 (7 clés : hauteur 2, 3 comparaisons, hauteur 6)
assert hauteur_mini(7) == 2 and hauteur(construire([10, 20, 30, 40, 50, 60, 70])) == 6


# T347 (C23) : la partie 2 de la feuille 2 sur un arbre asymétrique, 5(3, 8(_, 9)) ; la partie 3 sur 6(4, 9(8(_, 7), _))
TRACE = lire('5(3,8(_,9))')
assert hauteur(A1.droit) + 1 == 2 and len([6, 4, 5, 2]) == hauteur(A1) + 1 and A1.gauche.droit.valeur == 5   # retours des questions 44 et 45
METH = lire('6(4,9(8(_,7),_))')
assert mystere(METH) == hauteur(METH) == 3
assert mystere(METH.gauche) + 1 == 1 and taille(METH) == 5          # retour « un seul côté » (1), « nœuds comptés » (5)
assert len([6, 9, 8, 7]) == hauteur(METH) + 1       # retour « nœuds du plus long chemin » (4)
assert appels_taille(METH) == 11                                    # le retour de la question 50
def _trace(f, base, combine, a, niv=0):
    """Les lignes d'une trace de f, comme dans la page (un retrait de 4 espaces par appel)."""
    if a is None:
        return ['    ' * niv + f'{f}(None) → {base}'], base
    lignes = ['    ' * niv + f'{f}(nœud {a.valeur})']
    lg, g = _trace(f, base, combine, a.gauche, niv + 1)
    ld, d = _trace(f, base, combine, a.droit, niv + 1)
    texte, r = combine(g, d)
    return lignes + lg + ld + ['    ' * (niv + 1) + f'renvoie {texte} = {r}'], r
lignes, r = _trace('taille', 0, lambda g, d: (f'1 + {g} + {d}', 1 + g + d), TRACE)
assert r == taille(TRACE) == 4 and appels_taille(TRACE) == 9 and nb_vides(TRACE) == 5
_t2 = open(os.path.join(RACINE, F2), encoding='utf-8').read()
_ex = re.search(r'<pre class="td-code" data-langage="texte" data-numeros="non">\n(taille\(nœud 5\).*?)</pre>', _t2, re.S).group(1)
assert _ex.split('\n') == lignes, ('exemple résolu de la partie 2', _ex.split('\n'), lignes)
# la trace de hauteur (question 48) : les cases, dans l'ordre de la page
_h = [hauteur(None), hauteur(None), hauteur(TRACE.gauche), hauteur(None), hauteur(TRACE.droit.droit),
      hauteur(TRACE.droit), hauteur(TRACE)]
_bloc = re.search(r'id="q7".*?</pre>', _t2, re.S).group(0)
_cases = [c.split('|')[0] for c in re.findall(r'\[\[(.*?)\]\]', _bloc)]
assert _cases == [str(x) for x in _h], ('question 48', _cases, _h)
assert hauteur(TRACE.droit) != hauteur(TRACE.gauche)                # asymétrique : max ne compare pas deux valeurs égales

def ordres_acceptes(page, qid):
    t = open(os.path.join(RACINE, page), encoding='utf-8').read()
    tag = re.search(r'<section class="td-q"[^>]*\bid="%s"[^>]*>' % re.escape(qid), t).group(0)
    return {tuple(int(x) for x in o.split()) for o in html.unescape(re.search(r'data-reponse="([^"]*)"', tag).group(1)).split('|')}


def _permutations(l):
    if len(l) <= 1:
        yield tuple(l)
        return
    for i, x in enumerate(l):
        for p in _permutations(l[:i] + l[i + 1:]):
            yield (x,) + p


ORDRES = list(_permutations([40, 20, 60, 10, 30, 50, 70]))
ATTENDUS = {
    'q16e': {o for o in ORDRES if structure(construire(o)) == structure(COMPLET)} - {(40, 20, 60, 10, 30, 50, 70)},   # 79 ordres
    'q16f': {o for o in ORDRES if hauteur(construire(o)) == 6},                                                        # 64 ordres
}


def premiere(page, qid):
    t = open(os.path.join(RACINE, page), encoding='utf-8').read()
    if not re.search(r'id="%s"' % re.escape(qid), t):
        return None   # question retirée de la page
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
# T249 : les écritures en code acceptées pour un nœud, chacune exécutée : elle doit construire l'arbre demandé
CODES = {F1: {'q12a': '3(_,1)', 'q12d': '8(7,_)'}}
for page, qs in CODES.items():
    t = open(os.path.join(RACINE, page), encoding='utf-8').read()
    for qid, spec in qs.items():
        tag = re.search(r'<section class="td-q"[^>]*\bid="%s"[^>]*>' % re.escape(qid), t).group(0)
        for alt in html.unescape(re.search(r'data-reponse="([^"]*)"', tag).group(1)).split('|'):
            n += 1
            env = {'Noeud': Noeud}
            exec(alt if '=' in alt.split('(')[0] else '_r = ' + alt, env)
            val = [v for k, v in env.items() if isinstance(v, Noeud)]
            if not val or structure(val[-1]) != structure(lire(spec)):
                erreurs += 1
                print(f'ÉCART {page} {qid} : « {alt} » ne construit pas {spec}')
# T249c : la ligne 3 corrigée de la feuille 2 (q12f), posée dans la fonction fausse : taille doit donner 3
t = open(os.path.join(RACINE, F2), encoding='utf-8').read()
tag = re.search(r'<section class="td-q"[^>]*\bid="q12f"[^>]*>', t).group(0)
for alt in html.unescape(re.search(r'data-reponse="([^"]*)"', tag).group(1)).split('|'):
    n += 1
    env = {'Noeud': Noeud}
    exec("def taille(a):\n    if a is None:\n        " + alt + "\n    g = taille(a.gauche)\n    d = taille(a.droit)\n    return 1 + g + d\n", env)
    if env['taille'](Noeud(5, Noeud(3), Noeud(8))) != 3:
        erreurs += 1
        print(f'ÉCART {F2} q12f : « {alt} » ne corrige pas taille')

# T249c : la trace de nb_feuilles (feuille 2, q13x), cases dans l'ordre de la page, recalculées
NF = lire('6(5(4,_),8)')
cinq = NF.gauche
attendu = [nb_feuilles(cinq.gauche), nb_feuilles(None), nb_feuilles(cinq.gauche), nb_feuilles(None), nb_feuilles(cinq),
           nb_feuilles(NF.droit), nb_feuilles(cinq), nb_feuilles(NF.droit), nb_feuilles(NF)]
t = open(os.path.join(RACINE, F2), encoding='utf-8').read()
bloc = re.search(r'id="q13x".*?</pre>', t, re.S).group(0)
cases = [c.split('|')[0] for c in re.findall(r'\[\[(.*?)\]\]', bloc)]
n += 1
if cases != [str(x) for x in attendu]:
    erreurs += 1
    print(f'ÉCART {F2} q13x : page {cases}, calcul {attendu}')

# T259 : le tableau de la file (feuille 3, exemple résolu du parcours en largeur), recalculé avec la vraie file du code
t = open(os.path.join(RACINE, F3), encoding='utf-8').read()
bloc = re.search(r'<pre class="td-code"[^>]*>\nfile +sort\n(.*?)</pre>', t, re.S).group(1)
lignes = [re.split(r'\s{2,}|(?<=\]) (?=\S)', l.strip()) for l in bloc.strip().split('\n')]
file, calc = [lire('2(1,3)')], []
while len(file) > 0:
    montre = '[' + ', '.join('None' if x is None else str(x.valeur) for x in file) + ']'
    x = file.pop(0)
    calc.append([montre, 'None' if x is None else str(x.valeur)])
    if x is not None:
        file.append(x.gauche)
        file.append(x.droit)
calc.append(['[]', 'fin'])
n += 1
page_l = [[c.strip() for c in l] for l in lignes]
if page_l != calc:
    erreurs += 1
    print(f'ÉCART {F3} tableau de la file : page {page_l}, calcul {calc}')
if len(calc) - 1 != tours_largeur(lire('2(1,3)')):
    erreurs += 1
    print(f'ÉCART {F3} tableau de la file : {len(calc) - 1} tours, la boucle en fait {tours_largeur(lire("2(1,3)"))}')

# T259 : la dernière ligne de suffixe (feuille 3, q12), chaque écriture acceptée posée dans la fonction
tag = re.search(r'<section class="td-q"[^>]*\bid="q12"[^>]*>', t).group(0)
for alt in html.unescape(re.search(r'data-reponse="([^"]*)"', tag).group(1)).split('|'):
    n += 1
    env = {'Noeud': Noeud}
    exec("def suffixe(a):\n    if a is None:\n        return []\n    g = suffixe(a.gauche)\n    d = suffixe(a.droit)\n    " + alt + "\n", env)
    if env['suffixe'](I) != suffixe(I):
        erreurs += 1
        print(f'ÉCART {F3} q12 : « {alt} » ne donne pas le suffixe')

# T259 : taille dans le style du bac (feuille 2, q11b), chaque case remplie de ses réponses acceptées, exécutée
t2 = open(os.path.join(RACINE, F2), encoding='utf-8').read()
code = html.unescape(re.search(r'id="q11b".*?<pre class="td-code">\n(.*?)</pre>', t2, re.S).group(1))
cases = re.findall(r'\[\[(.*?)\]\]', code)
import itertools
for choix in itertools.product(*[c.split('|') for c in cases]):
    src = code
    for c, v in zip(cases, choix):
        src = src.replace('[[' + c + ']]', v, 1)
    env = {'est_vide': lambda a: a is None, 'valeur_racine': lambda a: a.valeur,
           'arbre_gauche': lambda a: a.gauche, 'arbre_droit': lambda a: a.droit}
    exec(src, env)
    n += 1
    if env['taille'](I) != taille(I):
        erreurs += 1
        print(f'ÉCART {F2} q11b : {choix} ne donne pas la taille')

for page, qs in REPONSES.items():
    for qid, calcul in qs.items():
        ecrit = premiere(page, qid)
        if ecrit is None:
            continue
        n += 1
        if str(calcul) != ecrit:
            erreurs += 1
            print(f'ÉCART {page} {qid} : page « {ecrit} », calcul « {calcul} »')
for qid, attendus in ATTENDUS.items():                    # T257 : toutes les réponses justes acceptées, aucune fausse
    n += 1
    if ordres_acceptes(F4, qid) != attendus:
        erreurs += 1
        print(f'ÉCART {F4} {qid} : les ordres acceptés ne sont pas exactement les {len(attendus)} ordres justes')
print(f'{n} réponses recalculées, {erreurs} écart(s).')
sys.exit(1 if erreurs else 0)
