#!/usr/bin/env python3
"""QCM Pronote : Arbres binaires et ABR (révision) : calcul de toutes les réponses, numérotées comme le QCM (q01 … q18).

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


def construire_niveaux_complets(n):
    """Un arbre de n nœuds rempli niveau par niveau (le plus bas possible)."""
    noeuds = [Noeud(i) for i in range(n)]
    for i, x in enumerate(noeuds):
        x.gauche = noeuds[2 * i + 1] if 2 * i + 1 < n else None
        x.droit = noeuds[2 * i + 2] if 2 * i + 2 < n else None
    return noeuds[0]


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



# ==================================================================== le plan, numéroté comme le QCM (q01 … q18)
# Pour chaque question : l'arbre, la bonne réponse et chaque distracteur (erreur programmée), calculés ;
# puis AFFIRMATIONS[qid] : les phrases des retours qui affirment un chemin, un côté, un compte ou une valeur,
# produites ici à partir du calcul. comparer_source() vérifie qu'elles sont, mot pour mot, dans les retours
# (règle 3 de la Critique T287 : un retour faux sur un côté, B1, avait passé tous les outils).
AFFIRMATIONS = {}


def affirme(qid, *phrases):
    AFFIRMATIONS.setdefault(qid, []).extend(phrases)


PRESQUE = []   # (qid, option de l'élève, options compatibles avec « ce qui est juste »)


def ne_designe_pas(qid, eleve, options, compatible):
    """Style du 8/12 : le retour d'une réponse presque juste dit ce qui est juste. Ce qui est dit juste ne doit pas
    suffire à cocher la bonne case : en plus de l'option de l'élève, au moins deux options restent compatibles."""
    autres = [o for o in options if o != eleve and compatible(o)]
    verifier(len(autres) >= 2, f'{qid} : « ce qui est juste » dans le retour de {eleve} ne laisse que {autres}')
    PRESQUE.append((qid, eleve, autres))


def parent_seulement(a):
    """Le test faux : chaque enfant gauche plus petit, chaque enfant droit plus grand que son parent."""
    if a is None:
        return True
    if a.gauche is not None and a.gauche.valeur >= a.valeur:
        return False
    if a.droit is not None and a.droit.valeur <= a.valeur:
        return False
    return parent_seulement(a.gauche) and parent_seulement(a.droit)


def tous_noeuds(a):
    return [] if a is None else [a] + tous_noeuds(a.gauche) + tous_noeuds(a.droit)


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
affirme('q01', f'H et tous ses descendants : {liste_fr(prefixe(T01.gauche))}',
        f'{taille(T01)}, c\'est la taille de tout l\'arbre', f'l\'enfant gauche, {T01.gauche.valeur}')
verifier(q01['oublier la racine du sous-arbre'] == len(prefixe(T01.gauche)[1:]), 'q01 : 3 = les nœuds sous H')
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


affirme('q02', f'{taille(T02)}, c\'est la taille')
affirme('q02', f'{" → ".join(map(str, plus_long_chemin(T02)))}, avec {hauteur(T02)} arêtes',
        f'{" → ".join(map(str, branche_gauche_noeuds(T02)))} a bien {len(branche_gauche_noeuds(T02)) - 1} arêtes')
verifier(plus_long_chemin(T02)[1] == T02.droit.valeur, 'q02 : le plus long chemin descend à droite')
affirme('q02', 'Il descend à droite')
verifier(q02['compter les nœuds du chemin'] == len(plus_long_chemin(T02)), 'q02 : 4 = les nœuds du plus long chemin')
verifier(q02['suivre la branche de gauche'] == len(branche_gauche_noeuds(T02)) - 1, 'q02 : 2 = les arêtes de la branche gauche')
note('q02', f'arbre {ecrire(T02)} ; {q02}')

# q03. Les feuilles (choix multiple)
T03 = lire('M(K(_,P),R(N(S,_),T))')
f03, u03 = feuilles(T03), noeuds_un_enfant(T03)
verifier(set(f03).isdisjoint(u03), 'q03 : feuilles et nœuds à un enfant se recouvrent')
affirme('q03', f'M est la racine : il a deux enfants', 'P n\'a aucun enfant', 'S n\'a aucun enfant', 'T n\'a aucun enfant')
verifier(T03.valeur == 'M' and len(enfants(T03, 'M')) == 2 and all(not enfants(T03, x) for x in 'PST'), 'q03 : M, P, S, T')
_prof = lambda a, v, p=0: None if a is None else (p if a.valeur == v else (_prof(a.gauche, v, p + 1) if _prof(a.gauche, v, p + 1) is not None else _prof(a.droit, v, p + 1)))
verifier(_prof(T03, 'T') < hauteur(T03), 'q03 : T n\'est pas tout en bas du dessin')
affirme('q03', 'même s\'il n\'est pas tout en bas du dessin')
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
affirme('q04', f'`a.gauche` mène bien au nœud {T04.gauche.valeur}', 'Tu as lu `a.droit.gauche`')
verifier(T04.droit.gauche.valeur == 'E', 'q04 : E, c\'est a.droit.gauche')
verifier(T04.gauche.droit.gauche.valeur == 'S', 'q04 : S, deux pas justes (.gauche, .droit) puis un de trop')
note('q04', f'arbre {ecrire(T04)} ; {q04}')

# q05. Préfixe (QCU)
T05 = lire('6(2(_,4(3,5)),9(8,_))')
q05 = {'juste': prefixe(T05), 'en largeur': largeur(T05), 'infixe': infixe(T05), 'suffixe': suffixe(T05)}
distincts('q05', [tuple(x) for x in q05.values()])
g05, d05 = prefixe(T05.gauche), prefixe(T05.droit)
_place = lambda suite, r: 'en premier' if suite[0] == r else ('en dernier' if suite[-1] == r else 'au milieu')
verifier(_place(infixe(T05), T05.valeur) == 'au milieu' and _place(suffixe(T05), T05.valeur) == 'en dernier', 'q05 : place de la racine')
affirme('q05', f'La racine {T05.valeur} est au milieu', f'La racine {T05.valeur} arrive en dernier')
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
verifier(_place(prefixe(T06), T06.valeur) == 'en premier' and _place(suffixe(T06), T06.valeur) == 'en dernier', 'q06 : place de la racine')
affirme('q06', f'La racine {T06.valeur} arrive en premier', f'La racine {T06.valeur} arrive en dernier')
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
        f'on trouverait {hauteur(T08)}', f'{hauteur(T08)} est juste avec la convention du cours',
        f'{taille(T08)}, c\'est la taille')
verifier(q08['convention du cours'] == len(plus_long_chemin(T08)) - 1, 'q08 : 3 = les arêtes du bon chemin')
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
affirme('q09', '3 est à droite de 2', '5 est à gauche de 6',
        f'{T09.gauche.valeur} à gauche de {T09.valeur}, {T09.droit.valeur} à droite')
racine_juste = lambda spec: (lire(spec).gauche.valeur, lire(spec).droit.valeur) == (T09.gauche.valeur, T09.droit.valeur)
for faux in ("le None ignoré : l'enfant seul 3 à gauche", "l'enfant écrit seul dessiné à droite"):
    verifier(racine_juste(q09[faux]), f'q09 : la racine et ses enfants sont bien placés dans « {faux} »')
    ne_designe_pas('q09', q09[faux], list(q09.values()), racine_juste)
note('q09', f'{code09} ; {q09}')

# q10. Quels arbres sont des ABR (choix multiple, options dessinées)
q10 = ['20(25,30(10,_))', '5(_,10(_,15(_,20)))', '20(10(5,22),30(25,_))', '20(10(5,15),30(25,_))']
r10 = [est_abr(lire(x)) for x in q10]
verifier(r10 == [False, True, False, True], f'q10 : {r10}')
verifier(parent_seulement(lire(q10[2])), 'q10 : l\'arbre 3 doit passer le test du parent seul')
verifier(lire(q10[0]).gauche.valeur == 25, 'q10 : 25 à gauche de 20')
a3 = lire(q10[2])
verifier(noeud(a3, 10).droit.valeur == 22 and noeud(a3, 22) in tous_noeuds(a3.gauche), 'q10 : 22 à droite de 10, sous 20 à gauche')
_b = lire(q10[1])
verifier(all(n.gauche is None for n in tous_noeuds(_b)), 'q10 : arbre 2, chaque clé rangée à droite')
affirme('q10', 'et rangée à droite')
affirme('q10', 'Regarde 25 : il est à gauche de 20', 'Chaque enfant y est bien placé par rapport à son parent',
        '22 est bien à droite de son parent 10')
note('q10', f'{dict(zip(q10, r10))}')

# q11. Encadrer la hauteur (nombre)
import math  # noqa: E402
n11 = 7
q11 = {'juste': math.ceil(math.log2(n11 + 1)) - 1, 'compter les niveaux (nœuds)': math.ceil(math.log2(n11 + 1)),
       'la plus grande hauteur (filiforme)': n11 - 1, 'le nombre de nœuds': n11, 'hauteur 1 (deux niveaux)': 1}
q11_juste = q11['juste']
distincts('q11', q11.values())
verifier(2 ** (q11_juste + 1) - 1 >= n11 > 2 ** q11_juste - 1, 'q11 : encadrement de la hauteur')
verifier(2 ** (1 + 1) - 1 < n11, 'q11 : avec une hauteur 1, 7 nœuds ne tiennent pas')
bas11 = construire_niveaux_complets(n11)
verifier(hauteur(bas11) == q11_juste and hauteur(bas11) + 1 == q11['compter les niveaux (nœuds)'],
         'q11 : l\'arbre rempli niveau par niveau est le plus bas, et 3 compte ses niveaux')
affirme('q11', '1 nœud à la profondeur 0, 2 à la profondeur 1, 4 à la profondeur 2', f'avec {q11_juste} arêtes',
        f'{n11 - 1}, c\'est la plus grande hauteur possible', f'{n11}, c\'est le nombre de nœuds')
note('q11', f'{n11} nœuds ; {q11}')

# q12. Place d'une clé insérée (QCU)
A12 = construire([30, 14, 45, 9, 22, 38, 18, 26])
v12 = 24
place = lambda pc: f'Enfant {pc[1]} de {pc[0]}'
q12 = {'juste': place(place_insertion(A12, v12)), 'bon chemin, dernier côté inversé': place(place_insertion(A12, v12, 'dernier')),
       'se tromper de côté à la racine': place(place_insertion(A12, v12, ('inverse', 0))),
       'se tromper de côté à 14': place(place_insertion(A12, v12, ('inverse', 1)))}
distincts('q12', q12.values())
pas12 = []
n = A12
while n is not None:
    cote = 'gauche' if v12 < n.valeur else 'droite'
    pas12.append(f'{compare_mots(v12, n.valeur)} {n.valeur}, à {cote}')
    n = n.gauche if v12 < n.valeur else n.droit
affirme('q12', f'{v12} est ' + ' ; '.join(pas12) + ' : la place est libre',
        f'Le premier pas est juste : {v12} est {pas12[0]}', f'compare {v12} et {A12.gauche.valeur}')
juste12, parent12 = place_insertion(A12, v12)[1], place_insertion(A12, v12)[0]
verifier(place_insertion(A12, v12, 'dernier')[0] == parent12 and v12 < parent12,
         'q12 : « droit de 26 » a le bon chemin jusqu\'au dernier nœud, et 24 y est la clé la plus petite')
verifier(v12 < A12.valeur and v12 > A12.gauche.valeur, 'q12 : 24 à gauche de 30, puis la clé la plus grande face à 14')
sous_gauche = {x.valeur for x in tous_noeuds(A12.gauche)}
ne_designe_pas('q12', q12['se tromper de côté à 14'], list(q12.values()),
               lambda o: int(o.split()[-1]) in sous_gauche)
note('q12', f'ABR {ecrire(A12)} ; clé {v12} ; {q12}')

# q13. Compléter somme (QCU, code exécuté)
arbre13 = 'Noeud(7, Noeud(2, None, Noeud(5)), Noeud(4))'
options13 = {'juste': 'return a.valeur + g + d', 'recopier taille': 'return 1 + g + d',
             'oublier la racine': 'return g + d', 'recopier hauteur': 'return a.valeur + max(g, d)'}
s13 = {}
for k, ligne in list(options13.items()) + [('une ligne', None)]:
    corps = (f'    g = somme(a.gauche)\n    d = somme(a.droit)\n    {ligne}' if ligne else
             '    return a.valeur + somme(a.gauche) + somme(a.droit)')
    out, err = executer(f'def somme(a):\n    if a is None:\n        return 0\n{corps}\n\na = {arbre13}\nprint(somme(a))\n')
    verifier(not err, f'q13 {k} : {err}')
    s13[k] = out.strip()
verifier(s13['une ligne'] == s13['juste'], 'q13 : l\'autre écriture, en une ligne, donne le même résultat')
distincts('q13', [v for k, v in s13.items() if k != 'une ligne'])
for faux in ('recopier taille', 'oublier la racine'):
    ne_designe_pas('q13', options13[faux], list(options13.values()), lambda o: o.endswith('g + d'))
out, err = executer('def somme(a):\n    if a is None:\n        return 0\n    g = somme(a.gauche)\n'
                    '    d = somme(a.droit)\n    return g + d\n\nprint(somme(Noeud(7)))\n')
verifier(out.strip() == '0' and not err, 'q13 : return g + d renvoie 0 pour un seul nœud de valeur 7')
note('q13', f'arbre {arbre13} ; sorties {s13}')

# q14. Prévoir ce que renvoie f (QCU)
T14 = lire('8(3(1,_),9(_,6(2,7)))')
code14 = ('def f(a):\n    if a is None:\n        return 0\n    if a.gauche is None and a.droit is None:\n'
          '        return 1\n    g = f(a.gauche)\n    d = f(a.droit)\n    return g + d\n\n'
          'a = Noeud(8, Noeud(3, Noeud(1)), Noeud(9, None, Noeud(6, Noeud(2), Noeud(7))))\nprint(f(a))\n')
out14, err14 = executer(code14)
q14 = {'juste': nb_feuilles(T14), 'la taille': taille(T14), 'les nœuds qui ne sont pas des feuilles': nb_internes(T14),
       'feuilles et nœuds à un seul enfant': nb_feuilles(T14) + len(noeuds_un_enfant(T14))}
verifier(out14.strip() == str(q14['juste']) and not err14, f'q14 : {out14} {err14}')
distincts('q14', q14.values())
verifier(sorted(noeuds_un_enfant(T14)) == [3, 9], 'q14 : 3 et 9 n\'ont qu\'un enfant')
verifier(q14['feuilles et nœuds à un seul enfant'] - len(noeuds_un_enfant(T14)) == q14['juste'],
         'q14 : dans 5, chaque feuille compte bien pour 1')
verifier(q14['les nœuds qui ne sont pas des feuilles'] == 4, 'q14 : 4 nœuds ont au moins un enfant')
affirme('q14', 'Tu as compté les nœuds qui ont au moins un enfant')
affirme('q14', f'ici {liste_fr(feuilles(T14))}', '3 et 9 n\'ont qu\'un enfant', f'{taille(T14)}, c\'est la taille')
note('q14', f'sortie {out14.strip()} ; {q14}')

# q15. Lire une AttributeError (QCU) : message réel, et chaque option fausse est fausse
code15 = 'def taille(a):\n    g = taille(a.gauche)\n    d = taille(a.droit)\n    return 1 + g + d\n\na = Noeud(5, Noeud(3))\nprint(taille(a))\n'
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
        f.write(code15)
    with open(os.path.join(dossier, 'lanceur.py'), 'w', encoding='utf-8') as f:
        f.write(LANCEUR)
    message15 = subprocess.run([sys.executable, '-I', 'lanceur.py'], cwd=dossier, capture_output=True, text=True).stderr
verifier(message15.strip().splitlines()[-1] == "AttributeError: 'NoneType' object has no attribute 'gauche'", 'q15 : message')
verifier('line 7, in <module>' in message15.splitlines()[1], 'q15 : la ligne 7 est le premier appel, en haut du message')
out, err = executer(code15.replace('Noeud(5, Noeud(3))', 'Noeud(5, Noeud(3), None)'))
verifier('AttributeError' in err, 'q15 : avec None écrit, l\'erreur reste (l\'option est fausse)')
out, err = executer(code15.replace('def taille(a):\n', 'def taille(a):\n    if a is None:\n        return 0\n'))
verifier(out.strip() == '2' and not err, 'q15 : avec le test de l\'arbre vide, le programme marche (l\'option juste)')
verifier('RecursionError' not in message15, 'q15 : ce n\'est pas une RecursionError')
affirme('q15', 'La ligne 7 est le premier appel, en haut du message')
note('q15', 'message réel (taille.py) :\n' + message15)

# q16. Compter les appels de rechercher (nombre) : un autre ABR que q12, clé absente cherchée à droite
C16 = [50, 30, 70, 20, 60, 80, 75, 90]
A16 = construire(C16)
v16 = 72
q16 = {'juste': appels_rechercher(A16, v16), "oublier l'appel sur l'arbre vide": appels_rechercher(A16, v16) - 1,
       'le nombre de nœuds': taille(A16), 'comme taille, arbres vides compris': 2 * taille(A16) + 1}
distincts('q16', q16.values())
ch16 = chemin_recherche(A16, v16)
dernier = noeud(A16, ch16[-1])
cote16 = 'gauche' if v16 < dernier.valeur else 'droite'
verifier((dernier.gauche if cote16 == 'gauche' else dernier.droit) is None, 'q16 : l\'arbre vide de la fin')
affirme('q16', 'le dernier appel porte sur None')
affirme('q16', f'{", ".join(map(str, ch16))}, puis l\'arbre vide à {cote16} de {dernier.valeur} '
               f'({v16} est {compare_mots(v16, dernier.valeur)} {dernier.valeur})',
        f'{taille(A16)}, c\'est le nombre de nœuds', f'arrivée sur {dernier.valeur}', 'C\'est le nombre d\'appels de taille')
_prog = ('appels = 0\n'
         'def taille(a):\n    global appels\n    appels = appels + 1\n    if a is None:\n        return 0\n'
         '    return 1 + taille(a.gauche) + taille(a.droit)\n\n'
         'def inserer(a, v):\n    if a is None:\n        return Noeud(v)\n    if v < a.valeur:\n'
         '        a.gauche = inserer(a.gauche, v)\n    else:\n        a.droit = inserer(a.droit, v)\n    return a\n\n'
         f'abr = None\nfor v in {C16}:\n    abr = inserer(abr, v)\ntaille(abr)\nprint(appels)\n')
_out, _err = executer(_prog)
verifier(not _err and _out.strip() == str(q16['comme taille, arbres vides compris']), f'q16 : appels de taille {_out} {_err}')
verifier(q16["oublier l'appel sur l'arbre vide"] == len(ch16), 'q16 : 4 = un appel par nœud visité')
verifier(ecrire(A16) != ecrire(A12) and ecrire(A16).replace('_', '') != '', 'q16 : un autre arbre que q12')
note('q16', f'ABR {ecrire(A16)} ; chemin {ch16} ; {q16}')

# q17. Les horaires de la barge (nombre) : 8 horaires d'un matin, de 06:00 à 09:30, toutes les 30 minutes
H17 = [f'{h:02d}:{m:02d}' for h in range(6, 10) for m in (0, 30)]
verifier(len(H17) == 8 and H17[0] == '06:00' and H17[-1] == '09:30', 'q17 : 8 horaires de 06:00 à 09:30')
A17 = construire(H17)
pire17 = max(len(chemin_recherche(A17, h)) for h in H17 + ['05:00', '10:00'])
eq17 = construire(['07:30', '06:30', '08:30', '06:00', '07:00', '08:00', '09:00', '09:30'])
q17 = {'juste': pire17, 'la hauteur en arêtes': hauteur(A17), "croire l'ABR équilibré": hauteur(eq17) + 1,
       'le meilleur cas': 1, "compter l'appel sur l'arbre vide": appels_rechercher(A17, '10:00')}
distincts('q17', q17.values())
verifier(hauteur(A17) == 7 and pire17 == 8 and q17["compter l'appel sur l'arbre vide"] == 9, 'q17 : 8 clés, hauteur 7, 9 appels')
verifier(all(n.gauche is None for n in tous_noeuds(A17)), 'q17 : chaque horaire va à droite')
affirme('q17', 'il va toujours à droite', f'{q17["compter l\'appel sur l\'arbre vide"]}, c\'est le nombre d\'appels dans le pire cas')
affirme('q17', 'une branche de 8 nœuds', f'{hauteur(A17)}, c\'est la hauteur de cet arbre, en arêtes',
        f'{hauteur(eq17) + 1}, ce serait vrai pour un ABR bien équilibré', '1 comparaison, c\'est le meilleur cas')
verifier(hauteur(eq17) == 3 and est_abr(eq17) and max(len(chemin_recherche(eq17, h)) for h in H17) == 4,
         'q17 : dans l\'ABR équilibré des 8 horaires, 4 clés comparées au plus')
verifier(q17["compter l'appel sur l'arbre vide"] == pire17 + 1, 'q17 : 9 = le pire chemin, plus l\'appel sur l\'arbre vide')
note('q17', f'{q17}')

# q18. Compléter inserer (texte à trous) : les 16 combinaisons exécutées
choix1 = ['Noeud(v)', 'None', 'a', 'v']
choix2 = ['inserer(a.gauche, v)', 'Noeud(v)', 'inserer(a, v)', 'a.gauche']
res18 = {}
for c1 in choix1:
    for c2 in choix2:
        prog = (f'def inserer(a, v):\n    if a is None:\n        return {c1}\n    if v < a.valeur:\n        a.gauche = {c2}\n'
                '    else:\n        a.droit = inserer(a.droit, v)\n    return a\n\ndef infixe(a):\n    if a is None:\n'
                '        return []\n    return infixe(a.gauche) + [a.valeur] + infixe(a.droit)\n\nabr = None\n'
                'for v in [12, 5, 18, 2, 9, 15]:\n    abr = inserer(abr, v)\nprint(infixe(abr))\n')
        out, err = executer(prog)
        res18[(c1, c2)] = out.strip() if not err else err.strip().splitlines()[-1]
justes18 = [k for k, v in res18.items() if v == '[2, 5, 9, 12, 15, 18]']
verifier(justes18 == [('Noeud(v)', 'inserer(a.gauche, v)')], f'q18 : combinaisons justes {justes18}')
verifier('RecursionError' in res18[('Noeud(v)', 'inserer(a, v)')], 'q18 : inserer(a, v) ne s\'arrête pas')
note('q18', 'combinaison juste : ' + repr(justes18))


# ==================================================================== règle R1 (T291) : les causes de chaque valeur fausse
# Pour chaque question, les erreurs programmées (oubli d'un nœud, autre chemin, autre convention, côté inversé à
# chaque pas…) et la valeur qu'elles donnent. Une valeur fausse produite par plusieurs erreurs a plusieurs causes :
# son retour ne peut dire « c'est juste », « bien », « le bon »… que s'il est vrai pour toutes, et la source le
# marque alors (« retour_toutes_causes »). Décision du chef d'orchestre, par délégation (8/12).
def chemins(a):
    if a is None:
        return []
    if a.gauche is None and a.droit is None:
        return [[a.valeur]]
    return [[a.valeur] + c for c in chemins(a.gauche) + chemins(a.droit)]


def causes_hauteur(a, convention_noeuds):
    """Chaque chemin de la racine à une feuille, compté en arêtes ou en nœuds, et la taille."""
    c = {'la taille': taille(a)}
    for ch in chemins(a):
        nom = '→'.join(map(str, ch))
        c[f'chemin {nom}, en arêtes'] = len(ch) - 1
        c[f'chemin {nom}, en nœuds'] = len(ch)
    if convention_noeuds:
        c['ajouter 1 de trop (l\'arbre vide compté)'] = hauteur(a) + 2
    return c


def enfants_seuls(a):
    if a is None:
        return []
    seuls = [x for x in (a.gauche, a.droit) if x is not None] if (a.gauche is None) != (a.droit is None) else []
    return [x.valeur for x in seuls] + enfants_seuls(a.gauche) + enfants_seuls(a.droit)


def appels_inverse(a, v, k, avec_vide=True):
    """Les appels d'une recherche qui se trompe de côté au pas k (None : jamais)."""
    n, i, appels = a, 0, 0
    while True:
        appels += 1
        if n is None:
            return appels if avec_vide else appels - 1
        if v == n.valeur:
            return appels
        g = v < n.valeur
        if i == k:
            g = not g
        n, i = (n.gauche if g else n.droit), i + 1


H01 = T01.gauche
CAUSES = {
    'q01': {"l'enfant gauche seul": 1, "tout l'arbre": taille(T01), 'oublier la racine du sous-arbre': taille(H01) - 1,
            'oublier un enfant seul (' + ', '.join(enfants_seuls(H01)) + ')': taille(H01) - len(enfants_seuls(H01)),
            'le sous-arbre droit': taille(T01.droit), 'les feuilles du sous-arbre': len(feuilles(H01)),
            'compter les arêtes du sous-arbre': taille(H01) - 1, 'la hauteur du sous-arbre, en nœuds': hauteur(H01) + 1,
            'la hauteur de tout l\'arbre': hauteur(T01)},
    'q02': causes_hauteur(T02, False) | {'oublier la première arête (compter sous la racine)': hauteur(T02) - 1,
                                         'les nœuds qui ne sont pas des feuilles': nb_internes(T02)},
    'q08': causes_hauteur(T08, True),
    'q11': {k: v for k, v in q11.items() if k != 'juste'} | {'un arbre de 7 nœuds non rempli, de hauteur 3': 3},
    'q14': {k: v for k, v in q14.items() if k != 'juste'} | {'la hauteur en arêtes': hauteur(T14)},
    'q16': {'le nombre de nœuds': taille(A16), 'comme taille, arbres vides compris': 2 * taille(A16) + 1,
            'oublier le premier appel, sur la racine': appels_rechercher(A16, v16) - 1,
            'compter les descentes (les traits suivis)': len(ch16)}
           | {f'{"bon chemin" if k is None else f"côté inversé au pas {k}"}{", sans l'appel sur l'arbre vide" if not vide else ""}': appels_inverse(A16, v16, k, vide)
              for k in [None] + list(range(len(ch16))) for vide in (True, False)},
    'q17': {k: v for k, v in q17.items() if k != 'juste'} | {'oublier la dernière comparaison': pire17 - 1},
    'q12': {f'côté inversé au pas {k}': place(place_insertion(A12, v12, ('inverse', k))) for k in range(len(pas12))},
}
CAUSES['q04'] = {}
for chemin_attr in [('gauche',), ('droit',)] + [(x, y) for x in ('gauche', 'droit') for y in ('gauche', 'droit')] + \
        [(x, y, z) for x in ('gauche', 'droit') for y in ('gauche', 'droit') for z in ('gauche', 'droit')]:
    n = T04
    for at in chemin_attr:
        n = getattr(n, at) if n is not None else None
    if n is not None:
        CAUSES['q04']['a.' + '.'.join(chemin_attr)] = n.valeur
MARQUES_JUSTE = re.compile(r"\b(juste|justes|bien|le bon|la bonne|presque|correct|correcte|exact|exacte|raison)\b", re.I)


def empreinte(texte):
    """La marque « retour_toutes_causes » est l'empreinte du texte relu : changer le texte annule la marque (T293)."""
    import hashlib
    return hashlib.sha256(texte.encode('utf-8')).hexdigest()[:12]
PLUSIEURS = []   # (qid, valeur, causes)


def verifier_r1(Q):
    for qid, causes in CAUSES.items():
        if qid not in Q:
            continue
        q = Q[qid]
        faux = ([(o['texte'], o) for o in q.get('options', []) if not o.get('juste')]
                + [(str(v['valeur']), v) for v in q.get('valeurs_fausses', [])])
        for valeur, o in faux:
            noms = [k for k, v in causes.items() if str(v) == valeur]
            verifier(noms, f'{qid} : la valeur fausse {valeur} ne vient d\'aucune erreur programmée')
            if len(noms) > 1:
                PLUSIEURS.append((qid, valeur, noms))
                if MARQUES_JUSTE.search(o['feedback']) and o.get('retour_toutes_causes') != empreinte(o['feedback']):
                    verifier(False, f'{qid} : le retour de {valeur} dit ce qui est juste, mais {valeur} a {len(noms)} causes '
                                    f'({" ; ".join(noms)}) : le dire vrai pour toutes, et marquer « retour_toutes_causes » de l\'empreinte {empreinte(o["feedback"])}')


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
    nombre('q11', list(q11.values()))
    meme('q12', list(q12.values()), ecrire(A12))
    if 'q13' in Q:
        meme('q13', list(options13.values()))
    meme('q14', list(q14.values()), ecrire(T14))
    nombre('q16', list(q16.values()), ecrire(A16))
    nombre('q17', list(q17.values()))
    # Règle 5 (T287) : deux questions ne réutilisent pas la même forme d'arbre.
    formes = {}
    for q in quiz['questions']:
        if q.get('arbre'):
            forme = re.sub(r'[^(),_]+', 'x', q['arbre'])
            verifier(forme not in formes, f'{q["id"]} : même forme d\'arbre que {formes.get(forme)}')
            formes[forme] = q['id']
    verifier_r1(Q)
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
    if PRESQUE:
        print('\nRetours presque justes : options encore compatibles avec « ce qui est juste » (2 au moins) :')
        for qid, eleve, autres in PRESQUE:
            print(f'  {qid} : {eleve} -> {autres}')
    if PLUSIEURS:
        print('\nRègle R1 : valeurs fausses à plusieurs causes (leur retour doit être vrai pour toutes) :')
        for qid, valeur, noms in PLUSIEURS:
            print(f'  {qid} : {valeur} <- ' + ' ; '.join(noms))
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
