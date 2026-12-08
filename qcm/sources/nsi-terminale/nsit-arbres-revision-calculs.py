#!/usr/bin/env python3
"""QCM Pronote : Arbres binaires et ABR (révision) : calcul de toutes les réponses, numérotées comme le QCM (q01 … q20).

Usage, depuis la racine du dépôt :
  python3 -I qcm/sources/nsi-terminale/nsit-arbres-revision-calculs.py

Chaque bonne réponse est calculée par exécution (Python 3.13). Chaque distracteur aussi : l'erreur
typique d'élève est programmée (une fonction par erreur), puis on vérifie que les quatre réponses
sont toutes différentes. Les extraits de code des questions sont exécutés réellement, et le message
d'erreur de la question « trouve l'erreur » est relevé tel que Python 3.13 l'affiche.
Code de sortie : 0 si tout est cohérent, 1 sinon.

Conventions du chapitre : classe Noeud(valeur, g=None, d=None), attributs valeur, gauche, droit ;
arbre vide None ; hauteur en arêtes (un nœud seul : 0, l'arbre vide : -1).
Babash - NSI Tani Malandi · MIT (ce script).
"""
import os
import re
import subprocess
import sys
import tempfile

ERREURS = []


def verifier(cond, message):
    if not cond:
        ERREURS.append(message)


# ------------------------------------------------------------------ la classe du cours
class Noeud:
    def __init__(self, valeur, g=None, d=None):
        self.valeur = valeur
        self.gauche = g   # sous-arbre gauche
        self.droit = d    # sous-arbre droit


def lire(s):
    """'7(3(1,5(4,_)),9)' -> Noeud ; '_' = arbre vide (même écriture que dessiner-arbres.py)."""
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

    a = arbre()
    assert pos == len(s), s
    return a


def ecrire(a):
    if a is None:
        return '_'
    if a.gauche is None and a.droit is None:
        return str(a.valeur)
    return f'{a.valeur}({ecrire(a.gauche)},{ecrire(a.droit)})'


# ------------------------------------------------------------------ les fonctions du cours (TD, fiche)
def taille(a):
    if a is None:
        return 0
    g = taille(a.gauche)
    d = taille(a.droit)
    return 1 + g + d


def hauteur(a):
    if a is None:
        return -1
    g = hauteur(a.gauche)
    d = hauteur(a.droit)
    return 1 + max(g, d)


def nb_feuilles(a):
    if a is None:
        return 0
    if a.gauche is None and a.droit is None:
        return 1
    g = nb_feuilles(a.gauche)
    d = nb_feuilles(a.droit)
    return g + d


def prefixe(a):
    if a is None:
        return []
    g = prefixe(a.gauche)
    d = prefixe(a.droit)
    return [a.valeur] + g + d


def infixe(a):
    if a is None:
        return []
    g = infixe(a.gauche)
    d = infixe(a.droit)
    return g + [a.valeur] + d


def suffixe(a):
    if a is None:
        return []
    g = suffixe(a.gauche)
    d = suffixe(a.droit)
    return g + d + [a.valeur]


def largeur(a):
    resultat = []
    file = [a]
    while len(file) > 0:
        n = file.pop(0)
        if n is not None:
            resultat.append(n.valeur)
            file.append(n.gauche)
            file.append(n.droit)
    return resultat


def rechercher(a, v):
    if a is None:
        return False
    if v == a.valeur:
        return True
    if v < a.valeur:
        return rechercher(a.gauche, v)
    return rechercher(a.droit, v)


def inserer(a, v):
    if a is None:
        return Noeud(v)
    if v < a.valeur:
        a.gauche = inserer(a.gauche, v)
    else:
        a.droit = inserer(a.droit, v)
    return a


def construire(cles):
    abr = None
    for v in cles:
        abr = inserer(abr, v)
    return abr


def est_abr(a, bas=None, haut=None):
    if a is None:
        return True
    if (bas is not None and a.valeur <= bas) or (haut is not None and a.valeur >= haut):
        return False
    return est_abr(a.gauche, bas, a.valeur) and est_abr(a.droit, a.valeur, haut)


# ------------------------------------------------------------------ les erreurs typiques, programmées
def feuilles(a):
    """Les feuilles, de gauche à droite (la bonne réponse)."""
    if a is None:
        return []
    if a.gauche is None and a.droit is None:
        return [a.valeur]
    return feuilles(a.gauche) + feuilles(a.droit)


def noeuds_un_enfant(a):
    """Les nœuds qui ont exactement un enfant (pris pour des feuilles : « feuille = nœud à un seul enfant »)."""
    if a is None:
        return []
    un = (a.gauche is None) != (a.droit is None)
    return ([a.valeur] if un else []) + noeuds_un_enfant(a.gauche) + noeuds_un_enfant(a.droit)


def tous(a):
    return prefixe(a)


def branche_gauche(a):
    """Longueur (en arêtes) de la branche tout à gauche : « la hauteur se lit sur la branche de gauche »."""
    h = -1
    while a is not None:
        h += 1
        a = a.gauche
    return h


def prefixe_miroir(a):
    if a is None:
        return []
    return [a.valeur] + prefixe_miroir(a.droit) + prefixe_miroir(a.gauche)


def largeur_droite_gauche(a):
    """La file remplie avec n.droit avant n.gauche : chaque niveau lu de droite à gauche."""
    res, file = [], [a]
    while file:
        n = file.pop(0)
        if n is not None:
            res.append(n.valeur)
            file.append(n.droit)
            file.append(n.gauche)
    return res


def nb_internes(a):
    if a is None or (a.gauche is None and a.droit is None):
        return 0
    return 1 + nb_internes(a.gauche) + nb_internes(a.droit)


def chemin_recherche(a, v):
    """Les clés comparées par la recherche de v (la bonne réponse)."""
    res = []
    while a is not None:
        res.append(a.valeur)
        if v == a.valeur:
            break
        a = a.gauche if v < a.valeur else a.droit
    return res


def chemin_inverse_a(a, v, k):
    """Se tromper de côté à la k-ième comparaison (k = 0 : à la racine)."""
    res, i = [], 0
    while a is not None:
        res.append(a.valeur)
        if v == a.valeur:
            break
        aller_gauche = v < a.valeur
        if i == k:
            aller_gauche = not aller_gauche
        a = a.gauche if aller_gauche else a.droit
        i += 1
    return res


def place_insertion(a, v, erreur=None):
    """Renvoie (clé du parent, 'gauche' | 'droit') de la nouvelle feuille v.
    erreur = ('inverse', k) : se tromper de côté à la k-ième comparaison ;
    erreur = 'dernier' : descente juste, mais le côté de la dernière comparaison est inversé."""
    parent, cote, i = None, None, 0
    n = a
    while n is not None:
        aller_gauche = v < n.valeur
        if isinstance(erreur, tuple) and erreur[0] == 'inverse' and i == erreur[1]:
            aller_gauche = not aller_gauche
        parent, cote = n.valeur, ('gauche' if aller_gauche else 'droit')
        n = n.gauche if aller_gauche else n.droit
        i += 1
    if erreur == 'dernier':
        cote = 'droit' if cote == 'gauche' else 'gauche'
    return parent, cote


def plus_proche_libre(a, v):
    """« La clé va à côté de la clé la plus proche » : le nœud de clé la plus proche de v, côté libre."""
    cles = infixe(a)
    proche = min(cles, key=lambda c: (abs(c - v), c))
    n = a
    while n.valeur != proche:
        n = n.gauche if proche < n.valeur else n.droit
    cote = 'gauche' if v < proche else 'droit'
    return proche, cote, (n.gauche if cote == 'gauche' else n.droit) is None


def construire_niveaux(cles):
    """« On remplit niveau par niveau, dans l'ordre d'insertion » (sans comparer) : arbre complet en largeur."""
    noeuds = [Noeud(c) for c in cles]
    for i, n in enumerate(noeuds):
        if 2 * i + 1 < len(noeuds):
            n.gauche = noeuds[2 * i + 1]
        if 2 * i + 2 < len(noeuds):
            n.droit = noeuds[2 * i + 2]
    return noeuds[0]


def construire_racine_seule(cles):
    """« On compare seulement à la racine » : chaque clé devient l'enfant de la dernière clé posée de son côté."""
    racine = Noeud(cles[0])
    dernier = {'g': racine, 'd': racine}
    for c in cles[1:]:
        cote = 'g' if c < racine.valeur else 'd'
        n = Noeud(c)
        p = dernier[cote]
        if cote == 'g':
            p.gauche = n
        else:
            p.droit = n
        dernier[cote] = n
    return racine


def construire_inverse(cles, cle_fautive, niveau):
    """Comme inserer, mais pour cle_fautive, la comparaison au niveau donné est inversée (erreur d'Inès)."""
    abr = None
    for c in cles:
        if c != cle_fautive or abr is None:
            abr = inserer(abr, c)
            continue
        n, i = abr, 0
        while True:
            gauche = c < n.valeur
            if i == niveau:
                gauche = not gauche
            suivant = n.gauche if gauche else n.droit
            if suivant is None:
                if gauche:
                    n.gauche = Noeud(c)
                else:
                    n.droit = Noeud(c)
                break
            n, i = suivant, i + 1
    return abr


def appels_rechercher(a, v):
    if a is None:
        return 1
    if v == a.valeur:
        return 1
    return 1 + appels_rechercher(a.gauche if v < a.valeur else a.droit, v)


def distincts(nom, valeurs):
    vus = [repr(v) for v in valeurs]
    verifier(len(set(vus)) == len(vus), f'{nom} : deux réponses égales : {vus}')


def joindre(l):
    return ' '.join(str(x) for x in l)


# ------------------------------------------------------------------ exécution réelle d'un programme
PRELUDE = '''class Noeud:
    def __init__(self, valeur, g=None, d=None):
        self.valeur = valeur
        self.gauche = g    # sous-arbre gauche
        self.droit = d     # sous-arbre droit
'''


def executer(code, nom_fichier='programme.py', prelude=True):
    """Exécute le programme dans un python3 -I neuf, dans un dossier temporaire. Renvoie (sortie, erreur)."""
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, nom_fichier)
        with open(chemin, 'w', encoding='utf-8') as f:
            f.write((PRELUDE if prelude else '') + code)
        r = subprocess.run([sys.executable, '-I', nom_fichier], cwd=dossier, capture_output=True, text=True,
                           timeout=20)
        return r.stdout, r.stderr


PLAN = []   # (numéro, résumé) pour l'affichage final


def note(num, texte):
    PLAN.append((num, texte))



# ==================================================================== le plan, numéroté comme le QCM (q01 … q20)
# Pour chaque question : l'arbre, la bonne réponse et chaque distracteur (erreur programmée), calculés ;
# puis AFFIRMATIONS[qid] : les phrases des retours qui affirment un chemin, un côté, un compte ou une valeur,
# produites ici à partir du calcul. comparer_source() vérifie qu'elles sont, mot pour mot, dans les retours
# (règle 3 de la Critique T287 : un retour faux sur un côté, B1, avait passé tous les outils).
AFFIRMATIONS = {}


def affirme(qid, *phrases):
    AFFIRMATIONS.setdefault(qid, []).extend(phrases)


def parent_seulement(a):
    """Le test faux : chaque enfant gauche plus petit, chaque enfant droit plus grand que son parent."""
    if a is None:
        return True
    if a.gauche is not None and a.gauche.valeur >= a.valeur:
        return False
    if a.droit is not None and a.droit.valeur <= a.valeur:
        return False
    return parent_seulement(a.gauche) and parent_seulement(a.droit)


def noeud(a, v):
    if a is None:
        return None
    if a.valeur == v:
        return a
    return noeud(a.gauche, v) or noeud(a.droit, v)


def enfants(a, v):
    n = noeud(a, v)
    return [x.valeur for x in (n.gauche, n.droit) if x is not None]


def liste_fr(l):
    l = [str(x) for x in l]
    return l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' et ' + l[-1]


def compare_mots(v, c):
    return 'plus petit que' if v < c else 'plus grand que'


# q01. La taille d'un sous-arbre (QCU)
T01 = lire('J(H(L,Q(_,U)),W(V,_))')
q01 = {'juste': taille(T01.gauche), "l'enfant gauche seul": 1, "tout l'arbre": taille(T01),
       'oublier la racine du sous-arbre': taille(T01.gauche) - 1}
distincts('q01', q01.values())
affirme('q01', f'H et tous ses descendants : {liste_fr(prefixe(T01.gauche))}')
note('q01', f'arbre {ecrire(T01)} ; {q01}')

# q02. La hauteur (QCU)
T02 = lire('5(3(1,_),8(_,9(6,_)))')
q02 = {'juste': hauteur(T02), 'compter les nœuds du chemin': hauteur(T02) + 1, 'la taille': taille(T02),
       'suivre la branche de gauche': branche_gauche(T02)}
distincts('q02', q02.values())


def plus_long_chemin(a):
    if a is None:
        return []
    g, d = plus_long_chemin(a.gauche), plus_long_chemin(a.droit)
    return [a.valeur] + (g if len(g) >= len(d) else d)


def branche_gauche_noeuds(a):
    res = []
    while a is not None:
        res.append(a.valeur)
        a = a.gauche
    return res


affirme('q02', f'{" → ".join(map(str, plus_long_chemin(T02)))}, avec {hauteur(T02)} arêtes',
        f'{" → ".join(map(str, branche_gauche_noeuds(T02)))}')
note('q02', f'arbre {ecrire(T02)} ; {q02}')

# q03. Les feuilles (choix multiple)
T03 = lire('M(K(_,P),R(N(S,_),T))')
f03, u03 = feuilles(T03), noeuds_un_enfant(T03)
verifier(set(f03).isdisjoint(u03), 'q03 : feuilles et nœuds à un enfant se recouvrent')
affirme('q03', f'K a un enfant, {liste_fr(enfants(T03, "K"))}', f'N a un enfant, {liste_fr(enfants(T03, "N"))}, à sa gauche',
        f'R a deux enfants, {liste_fr(enfants(T03, "R"))}')
verifier(noeud(T03, 'N').gauche.valeur == 'S' and len(enfants(T03, 'M')) == 2, 'q03 : enfants de N ou de M')
note('q03', f'arbre {ecrire(T03)} ; feuilles {f03} ; nœuds à un enfant {u03}')

# q04. a.gauche.droit.valeur (réponse courte) : une autre forme que q01
T04 = lire('T(O(_,U(S,_)),R(E,L))')
q04 = {'juste': T04.gauche.droit.valeur, 'lire de droite à gauche (a.droit.gauche)': T04.droit.gauche.valeur,
       "s'arrêter trop tôt (a.gauche)": T04.gauche.valeur, 'un pas de trop (a.gauche.droit.gauche)': T04.gauche.droit.gauche.valeur,
       'aller à droite de la racine (a.droit.droit)': T04.droit.droit.valeur}
distincts('q04', q04.values())
affirme('q04', f'`a.gauche` est le nœud {T04.gauche.valeur}, et l\'enfant droit de {T04.gauche.valeur} est {T04.gauche.droit.valeur}',
        f'L est l\'enfant droit de {T04.valeur if False else T04.droit.valeur}')
verifier(T04.droit.droit.valeur == 'L', 'q04 : L enfant droit de R')
note('q04', f'arbre {ecrire(T04)} ; {q04}')

# q05. Préfixe (QCU)
T05 = lire('6(2(_,4(3,5)),9(8,_))')
q05 = {'juste': prefixe(T05), 'en largeur': largeur(T05), 'infixe': infixe(T05), 'suffixe': suffixe(T05)}
distincts('q05', [tuple(x) for x in q05.values()])
g05, d05 = prefixe(T05.gauche), prefixe(T05.droit)
affirme('q05', f'la racine {T05.valeur}, puis tout le sous-arbre gauche ({g05[0]}, puis {", ".join(map(str, g05[1:]))}), '
               f'puis tout le droit ({", ".join(map(str, d05))})')
note('q05', f'arbre {ecrire(T05)} ; ' + ' ; '.join(f'{k} {joindre(v)}' for k, v in q05.items()))

# q06. Infixe d'un arbre qui n'est pas un ABR (QCU)
T06 = lire('4(7(1,_),2(9,5))')
verifier(not est_abr(T06), 'q06 : l\'arbre ne doit pas être un ABR')
q06 = {'juste': infixe(T06), "croire que l'infixe trie tout arbre": sorted(infixe(T06)), 'préfixe': prefixe(T06),
       'suffixe': suffixe(T06)}
distincts('q06', [tuple(x) for x in q06.values()])
gi, di = infixe(T06.gauche), infixe(T06.droit)
affirme('q06', f'le sous-arbre gauche ({gi[0]}, puis {gi[1]}), la racine {T06.valeur}, puis le sous-arbre droit '
               f'({", ".join(map(str, di))})')
note('q06', f'arbre {ecrire(T06)} ; ' + ' ; '.join(f'{k} {joindre(v)}' for k, v in q06.items()))

# q07. Associer (appariement)
T07 = lire('E(A(_,R),T(S,_))')
q07 = {'préfixe': prefixe(T07), 'infixe': infixe(T07), 'suffixe': suffixe(T07), 'en largeur': largeur(T07)}
distincts('q07', [tuple(x) for x in q07.values()])
verifier(suffixe(T07) != prefixe(T07)[::-1], 'q07 : le suffixe ne doit pas être le préfixe à l\'envers')
L7 = largeur(T07)
affirme('q07', f'{L7[0]}, puis {L7[1]} et {L7[2]}, puis {L7[3]} et {L7[4]}')
note('q07', f'arbre {ecrire(T07)} ; ' + ' ; '.join(f'{k} {joindre(v)}' for k, v in q07.items()))

# q08. Convention d'un sujet (nombre)
T08 = lire('10(20(30,_),40(50(_,60),70))')
q08 = {'juste': hauteur(T08) + 1, 'convention du cours': hauteur(T08), 'la taille': taille(T08),
       'ajouter 1 de trop': hauteur(T08) + 2}
distincts('q08', q08.values())
affirme('q08', f'{" → ".join(map(str, plus_long_chemin(T08)))}, a {hauteur(T08) + 1} nœuds',
        f'on trouverait {hauteur(T08)}')
note('q08', f'arbre {ecrire(T08)} ; {q08}')

# q09. Du code au dessin (QCU, options dessinées)
code09 = 'a = Noeud(4, Noeud(2, None, Noeud(3)), Noeud(6, Noeud(5)))'
espace = {'Noeud': Noeud}
exec(code09, espace)
T09 = espace['a']
q09 = {'juste': ecrire(T09), "le None ignoré : l'enfant seul 3 à gauche": '4(2(3,_),6(5,_))',
       'gauche et droite inversées partout': '4(6(_,5),2(3,_))', "l'enfant écrit seul dessiné à droite": '4(2(_,3),6(_,5))'}
distincts('q09', q09.values())
verifier(T09.gauche.droit.valeur == 3 and T09.droit.gauche.valeur == 5, 'q09 : 3 à droite de 2, 5 à gauche de 6')
affirme('q09', '3 est à droite de 2', '5 est à gauche de 6')
note('q09', f'{code09} ; {q09}')

# q10. Quels arbres sont des ABR (choix multiple, options dessinées)
q10 = ['20(25,30(10,_))', '5(_,10(_,15(_,20)))', '20(10(5,22),30(25,_))', '20(10(5,15),30(25,_))']
r10 = [est_abr(lire(x)) for x in q10]
verifier(r10 == [False, True, False, True], f'q10 : {r10}')
verifier(parent_seulement(lire(q10[2])), 'q10 : l\'arbre 3 doit passer le test du parent seul')
verifier(lire(q10[0]).gauche.valeur == 25, 'q10 : 25 à gauche de 20')
affirme('q10', 'Regarde 25 : il est à gauche de 20', '22 est bien à droite de son parent 10, mais il est dans le sous-arbre gauche de 20')
note('q10', f'{dict(zip(q10, r10))}')

# q11. Est-ce un ABR, et pourquoi (QCU) : énoncé neutre
T11 = lire('15(8(3,17),20(_,26))')
verifier(not est_abr(T11) and parent_seulement(T11), 'q11 : l\'erreur doit être cachée au parent')
verifier(17 in infixe(T11.gauche) and 17 > T11.valeur, 'q11 : 17 dans le sous-arbre gauche de 15 et plus grand')
contre = lire('20(10(5,15),30(25,_))')   # un ABR qui contredit chacune des règles fausses
verifier(est_abr(contre), 'q11 : le contre-exemple doit être un ABR')
verifier(contre.droit.droit is None and contre.droit.gauche is not None, 'q11 : « zéro ou deux enfants » est contredit')
verifier(contre.valeur != min(infixe(contre)), 'q11 : « la racine porte la plus petite clé » est contredite')
verifier(len(enfants(T11, 20)) == 1, 'q11 : 20 n\'a qu\'un enfant')
affirme('q11', '17 est mal placé par rapport à son ancêtre 15')
note('q11', f'arbre {ecrire(T11)} ; infixe {joindre(infixe(T11))} ; passe le test du parent seul : {parent_seulement(T11)}')

# q12. Encadrer la hauteur (nombre)
import math  # noqa: E402
n12 = 7
q12 = {'juste': math.ceil(math.log2(n12 + 1)) - 1, 'compter les niveaux (nœuds)': math.ceil(math.log2(n12 + 1)),
       'la plus grande hauteur (filiforme)': n12 - 1, 'le nombre de nœuds': n12, 'hauteur 1 (deux niveaux)': 1}
q12_juste = q12['juste']
distincts('q12', q12.values())
verifier(2 ** (q12_juste + 1) - 1 >= n12 > 2 ** q12_juste - 1, 'q12 : encadrement de la hauteur')
verifier(2 ** (1 + 1) - 1 < n12, 'q12 : avec une hauteur 1, 7 nœuds ne tiennent pas')
affirme('q12', '1 nœud à la profondeur 0, 2 à la profondeur 1, 4 à la profondeur 2', f'avec {q12_juste} arêtes')
note('q12', f'{n12} nœuds ; {q12}')

# q13. Place d'une clé insérée (QCU)
A13 = construire([30, 14, 45, 9, 22, 38, 18, 26])
v13 = 24
place = lambda pc: f'Enfant {pc[1]} de {pc[0]}'
q13 = {'juste': place(place_insertion(A13, v13)), 'bon chemin, dernier côté inversé': place(place_insertion(A13, v13, 'dernier')),
       'se tromper de côté à la racine': place(place_insertion(A13, v13, ('inverse', 0))),
       'se tromper de côté à 14': place(place_insertion(A13, v13, ('inverse', 1)))}
distincts('q13', q13.values())
pas13 = []
n = A13
while n is not None:
    cote = 'gauche' if v13 < n.valeur else 'droite'
    pas13.append(f'{compare_mots(v13, n.valeur)} {n.valeur}, à {cote}')
    n = n.gauche if v13 < n.valeur else n.droit
affirme('q13', f'{v13} est ' + ' ; '.join(pas13) + ' : la place est libre')
note('q13', f'ABR {ecrire(A13)} ; clé {v13} ; {q13}')

# q14. Construire un ABR par insertions (QCU, options dessinées)
C14 = [40, 25, 60, 30, 10, 50]
q14 = {'juste': ecrire(construire(C14)), 'comparer seulement à la racine': ecrire(construire_racine_seule(C14)),
       'se tromper de côté pour 50 sous 60': ecrire(construire_inverse(C14, 50, 1)),
       'remplir niveau par niveau, sans comparer': ecrire(construire_niveaux(C14))}
distincts('q14', q14.values())
A14 = construire(C14)
verifier(noeud(A14, 25).droit.valeur == 30 and noeud(A14, 25).gauche.valeur == 10 and noeud(A14, 60).gauche.valeur == 50,
         'q14 : places de 30, 10, 50')
mal = lire(q14['comparer seulement à la racine'])
verifier(noeud(mal, 25).gauche.valeur == 30, 'q14 : dans l\'arbre « racine seule », 30 est à gauche de 25')
affirme('q14', '30 est plus grand que 25, à droite de 25', '10 est plus petit que 25, à gauche',
        '50 est plus petit que 60, à gauche de 60', 'Où va 30 en passant par 25')
note('q14', f'clés {C14} ; {q14}')

# q15. Compléter somme (QCU, code exécuté)
arbre15 = 'Noeud(7, Noeud(2, None, Noeud(5)), Noeud(4))'
options15 = {'juste': 'return a.valeur + g + d', 'recopier taille': 'return 1 + g + d',
             'oublier la racine': 'return g + d', 'recopier hauteur': 'return a.valeur + max(g, d)'}
s15 = {}
for k, ligne in list(options15.items()) + [('une ligne', None)]:
    corps = (f'    g = somme(a.gauche)\n    d = somme(a.droit)\n    {ligne}' if ligne else
             '    return a.valeur + somme(a.gauche) + somme(a.droit)')
    out, err = executer(f'def somme(a):\n    if a is None:\n        return 0\n{corps}\n\na = {arbre15}\nprint(somme(a))\n')
    verifier(not err, f'q15 {k} : {err}')
    s15[k] = out.strip()
verifier(s15['une ligne'] == s15['juste'], 'q15 : l\'autre écriture, en une ligne, donne le même résultat')
distincts('q15', [v for k, v in s15.items() if k != 'une ligne'])
note('q15', f'arbre {arbre15} ; sorties {s15}')

# q16. Prévoir ce que renvoie f (QCU)
T16 = lire('8(3(1,_),9(_,6(2,7)))')
code16 = ('def f(a):\n    if a is None:\n        return 0\n    if a.gauche is None and a.droit is None:\n'
          '        return 1\n    g = f(a.gauche)\n    d = f(a.droit)\n    return g + d\n\n'
          'a = Noeud(8, Noeud(3, Noeud(1)), Noeud(9, None, Noeud(6, Noeud(2), Noeud(7))))\nprint(f(a))\n')
out16, err16 = executer(code16)
q16 = {'juste': nb_feuilles(T16), 'la taille': taille(T16), 'les nœuds qui ne sont pas des feuilles': nb_internes(T16),
       'feuilles et nœuds à un seul enfant': nb_feuilles(T16) + len(noeuds_un_enfant(T16))}
verifier(out16.strip() == str(q16['juste']) and not err16, f'q16 : {out16} {err16}')
distincts('q16', q16.values())
verifier(sorted(noeuds_un_enfant(T16)) == [3, 9], 'q16 : 3 et 9 n\'ont qu\'un enfant')
affirme('q16', f'ici {liste_fr(feuilles(T16))}', '3 et 9 n\'ont qu\'un enfant')
note('q16', f'sortie {out16.strip()} ; {q16}')

# q17. Lire une AttributeError (QCU) : message réel, et chaque option fausse est fausse
code17 = 'def taille(a):\n    g = taille(a.gauche)\n    d = taille(a.droit)\n    return 1 + g + d\n\na = Noeud(5, Noeud(3))\nprint(taille(a))\n'
LANCEUR = PRELUDE + '''
import traceback
source = open('taille.py', encoding='utf-8').read()
try:
    exec(compile(source, 'taille.py', 'exec'), {'Noeud': Noeud, '__name__': '__main__'})
except Exception as e:
    traceback.print_exception(type(e), e, e.__traceback__.tb_next)
'''
with tempfile.TemporaryDirectory() as dossier:
    with open(os.path.join(dossier, 'taille.py'), 'w', encoding='utf-8') as f:
        f.write(code17)
    with open(os.path.join(dossier, 'lanceur.py'), 'w', encoding='utf-8') as f:
        f.write(LANCEUR)
    message17 = subprocess.run([sys.executable, '-I', 'lanceur.py'], cwd=dossier, capture_output=True, text=True).stderr
verifier(message17.strip().splitlines()[-1] == "AttributeError: 'NoneType' object has no attribute 'gauche'", 'q17 : message')
verifier('line 7, in <module>' in message17.splitlines()[1], 'q17 : la ligne 7 est le premier appel, en haut du message')
out, err = executer(code17.replace('Noeud(5, Noeud(3))', 'Noeud(5, Noeud(3), None)'))
verifier('AttributeError' in err, 'q17 : avec None écrit, l\'erreur reste (l\'option est fausse)')
out, err = executer(code17.replace('def taille(a):\n', 'def taille(a):\n    if a is None:\n        return 0\n'))
verifier(out.strip() == '2' and not err, 'q17 : avec le test de l\'arbre vide, le programme marche (l\'option juste)')
verifier('RecursionError' not in message17, 'q17 : ce n\'est pas une RecursionError')
affirme('q17', 'La ligne 7 est le premier appel, en haut du message')
note('q17', 'message réel (taille.py) :\n' + message17)

# q18. Compter les appels de rechercher (nombre) : un autre ABR que q13, clé absente cherchée à droite
C18 = [50, 30, 70, 20, 60, 80, 75, 90]
A18 = construire(C18)
v18 = 72
q18 = {'juste': appels_rechercher(A18, v18), "oublier l'appel sur l'arbre vide": appels_rechercher(A18, v18) - 1,
       'le nombre de nœuds': taille(A18), 'comme taille, arbres vides compris': 2 * taille(A18) + 1}
distincts('q18', q18.values())
ch18 = chemin_recherche(A18, v18)
dernier = noeud(A18, ch18[-1])
cote18 = 'gauche' if v18 < dernier.valeur else 'droite'
verifier((dernier.gauche if cote18 == 'gauche' else dernier.droit) is None, 'q18 : l\'arbre vide de la fin')
affirme('q18', f'{", ".join(map(str, ch18))}, puis l\'arbre vide à {cote18} de {dernier.valeur} '
               f'({v18} est {compare_mots(v18, dernier.valeur)} {dernier.valeur})',
        f'{taille(A18)}, c\'est le nombre de nœuds', f'la recherche s\'arrête-t-elle sur {dernier.valeur}')
verifier(ecrire(A18) != ecrire(A13) and ecrire(A18).replace('_', '') != '', 'q18 : un autre arbre que q13')
note('q18', f'ABR {ecrire(A18)} ; chemin {ch18} ; {q18}')

# q19. Les horaires de la barge (nombre) : 8 horaires d'un matin, de 06:00 à 09:30, toutes les 30 minutes
H19 = [f'{h:02d}:{m:02d}' for h in range(6, 10) for m in (0, 30)]
verifier(len(H19) == 8 and H19[0] == '06:00' and H19[-1] == '09:30', 'q19 : 8 horaires de 06:00 à 09:30')
A19 = construire(H19)
pire19 = max(len(chemin_recherche(A19, h)) for h in H19 + ['05:00', '10:00'])
eq19 = construire(['07:30', '06:30', '08:30', '06:00', '07:00', '08:00', '09:00', '09:30'])
q19 = {'juste': pire19, 'la hauteur en arêtes': hauteur(A19), "croire l'ABR équilibré": hauteur(eq19) + 1,
       'le meilleur cas': 1, "compter l'appel sur l'arbre vide": appels_rechercher(A19, '10:00')}
distincts('q19', q19.values())
verifier(hauteur(A19) == 7 and pire19 == 8 and q19["compter l'appel sur l'arbre vide"] == 9, 'q19 : 8 clés, hauteur 7, 9 appels')
affirme('q19', 'une branche de 8 nœuds', '7, c\'est la hauteur de cet arbre')
note('q19', f'{q19}')

# q20. Compléter inserer (texte à trous) : les 16 combinaisons exécutées
choix1 = ['Noeud(v)', 'None', 'a', 'v']
choix2 = ['inserer(a.gauche, v)', 'Noeud(v)', 'inserer(a, v)', 'a.gauche']
res20 = {}
for c1 in choix1:
    for c2 in choix2:
        prog = (f'def inserer(a, v):\n    if a is None:\n        return {c1}\n    if v < a.valeur:\n        a.gauche = {c2}\n'
                '    else:\n        a.droit = inserer(a.droit, v)\n    return a\n\ndef infixe(a):\n    if a is None:\n'
                '        return []\n    return infixe(a.gauche) + [a.valeur] + infixe(a.droit)\n\nabr = None\n'
                'for v in [12, 5, 18, 2, 9, 15]:\n    abr = inserer(abr, v)\nprint(infixe(abr))\n')
        out, err = executer(prog)
        res20[(c1, c2)] = out.strip() if not err else err.strip().splitlines()[-1]
justes20 = [k for k, v in res20.items() if v == '[2, 5, 9, 12, 15, 18]']
verifier(justes20 == [('Noeud(v)', 'inserer(a.gauche, v)')], f'q20 : combinaisons justes {justes20}')
verifier('RecursionError' in res20[('Noeud(v)', 'inserer(a, v)')], 'q20 : inserer(a, v) ne s\'arrête pas')
note('q20', 'combinaison juste : ' + repr(justes20))


# ==================================================================== la source est-elle conforme au calcul ?
def comparer_source(chemin):
    """Lancé par verifier_qcm.py avec « --source CHEMIN » : arbres, bonne option, options fausses, valeurs fausses,
    et chaque affirmation des retours (AFFIRMATIONS), comparés à la source. Une question absente de la source
    (version courte du quiz) est sautée."""
    import json
    with open(chemin, encoding='utf-8') as f:
        quiz = json.load(f)
    Q = {q['id']: q for q in quiz['questions']}

    def options(qid):
        q = Q[qid]
        return ([o['texte'] for o in q['options'] if o.get('juste')], [o['texte'] for o in q['options'] if not o.get('juste')])

    def meme(qid, valeurs, arbre=None):
        if qid not in Q:
            return
        juste, faux = valeurs[0], valeurs[1:]
        j, f = options(qid)
        verifier(j == [str(juste)], f'{qid} : bonne réponse {j}, calculée {juste}')
        verifier(sorted(f) == sorted(str(x) for x in faux), f'{qid} : options fausses {f}, calculées {faux}')
        if arbre:
            verifier(Q[qid].get('arbre') == arbre, f'{qid} : arbre {Q[qid].get("arbre")}, attendu {arbre}')

    def nombre(qid, valeurs, arbre=None):
        if qid not in Q:
            return
        q = Q[qid]
        verifier(q['reponse'] == valeurs[0], f'{qid} : réponse {q["reponse"]}, calculée {valeurs[0]}')
        verifier(sorted(v['valeur'] for v in q.get('valeurs_fausses', [])) == sorted(valeurs[1:]),
                 f'{qid} : valeurs fausses {[v["valeur"] for v in q.get("valeurs_fausses", [])]}, calculées {valeurs[1:]}')
        if arbre:
            verifier(q.get('arbre') == arbre, f'{qid} : arbre')

    def dessins(qid, valeurs, cle='dessins'):
        if qid not in Q:
            return
        d = Q[qid][cle]
        verifier([x['spec'] for x in d if x.get('juste')] == [valeurs[0]], f'{qid} : bon dessin')
        verifier(sorted(x['spec'] for x in d if not x.get('juste')) == sorted(valeurs[1:]), f'{qid} : dessins faux')

    sep = lambda l, s=' ': s.join(str(x) for x in l)
    meme('q01', list(q01.values()), ecrire(T01))
    meme('q02', list(q02.values()), ecrire(T02))
    if 'q03' in Q:
        j, f = options('q03')
        verifier(sorted(j) == sorted(f03) and sorted(f) == sorted(set(tous(T03)) - set(f03)), f'q03 : feuilles {j}')
        verifier(Q['q03']['arbre'] == ecrire(T03), 'q03 : arbre')
    if 'q04' in Q:
        v = list(q04.values())
        verifier({r.strip('\'"').upper() for r in Q['q04']['reponses']} == {v[0]} and Q['q04']['arbre'] == ecrire(T04),
                 'q04 : réponses ou arbre')
        verifier(sorted(x['valeur'] for x in Q['q04']['valeurs_fausses']) == sorted(v[1:]), 'q04 : valeurs fausses')
        verifier(all(r in Q['q04']['reponses'] for r in ('U', 'u', '"u"', "'u'")), 'q04 : majuscules et minuscules')
    meme('q05', [sep(x) for x in q05.values()], ecrire(T05))
    meme('q06', [sep(x) for x in q06.values()], ecrire(T06))
    if 'q07' in Q:
        verifier(sorted(Q['q07']['paires']) == sorted([sep(v), k] for k, v in q07.items()), 'q07 : paires')
    nombre('q08', list(q08.values()), ecrire(T08))
    dessins('q09', list(q09.values()))
    if 'q10' in Q:
        d = Q['q10']['dessins_qcm']
        verifier([x['spec'] for x in d] == q10 and [bool(x.get('juste')) for x in d] == r10, 'q10 : dessins ou justes')
    if 'q11' in Q:
        verifier(Q['q11']['arbre'] == ecrire(T11), 'q11 : arbre')
    nombre('q12', list(q12.values()))
    meme('q13', list(q13.values()), ecrire(A13))
    dessins('q14', list(q14.values()))
    if 'q15' in Q:
        meme('q15', list(options15.values()))
    meme('q16', list(q16.values()), ecrire(T16))
    nombre('q18', list(q18.values()), ecrire(A18))
    nombre('q19', list(q19.values()))
    # Règle 5 (T287) : deux questions ne réutilisent pas la même forme d'arbre.
    formes = {}
    for q in quiz['questions']:
        if q.get('arbre'):
            forme = re.sub(r'[^(),_]+', 'x', q['arbre'])
            verifier(forme not in formes, f'{q["id"]} : même forme d\'arbre que {formes.get(forme)}')
            formes[forme] = q['id']
    # Règle 3 (T287) : chaque affirmation calculée est mot pour mot dans les retours de sa question.
    for qid, phrases in AFFIRMATIONS.items():
        if qid not in Q:
            continue
        q = Q[qid]
        retours = ' '.join([o.get('feedback', '') for o in q.get('options', []) + q.get('dessins', []) + q.get('dessins_qcm', [])]
                           + [q.get('feedback', ''), q.get('feedback_autre', '')]
                           + [v['feedback'] for v in q.get('valeurs_fausses', [])]
                           + list(q.get('retours', {}).values()))
        for p in phrases:
            verifier(p in retours, f'{qid} : affirmation calculée absente des retours : « {p} »')
            VERIFIEES.append((qid, p))
    return quiz


VERIFIEES = []

if '--source' in sys.argv:
    i = sys.argv.index('--source')
    if i + 1 >= len(sys.argv):
        sys.exit('usage : … --source CHEMIN_DE_LA_SOURCE_JSON')
    comparer_source(sys.argv[i + 1])

# ------------------------------------------------------------------ bilan
if __name__ == '__main__':
    print(f'Python {sys.version.split()[0]}')
    for num, texte in PLAN:
        print(f'{num}  {texte}')
    if VERIFIEES:
        print('\nAffirmations des retours vérifiées (règle 3) :')
        for qid, p in VERIFIEES:
            print(f'  {qid} : {p}')
    if ERREURS:
        print('\nERREURS :')
        for e in ERREURS:
            print(' -', e)
        sys.exit(1)
    print('\nTout est cohérent : chaque bonne réponse est calculée, chaque distracteur diffère, chaque affirmation est vérifiée.')
