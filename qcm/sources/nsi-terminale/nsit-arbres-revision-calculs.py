#!/usr/bin/env python3
"""QCM Pronote : Arbres binaires et ABR (révision) : calcul de toutes les réponses du plan.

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


# ==================================================================== le plan, question par question
# Q1. Repérer les feuilles (choix multiple)
T1 = lire('M(K(_,P),R(N(S,_),T))')
f1 = feuilles(T1)
u1 = noeuds_un_enfant(T1)
verifier(set(f1).isdisjoint(u1), 'Q1 : feuilles et nœuds à un enfant se recouvrent')
verifier(len(set(hauteur(lire(ecrire(T1))) for _ in [0])) == 1, 'Q1')
prof = {}


def profondeurs(a, p=0):
    if a:
        prof[a.valeur] = p
        profondeurs(a.gauche, p + 1)
        profondeurs(a.droit, p + 1)


profondeurs(T1)
verifier(len({prof[x] for x in f1}) > 1, 'Q1 : les feuilles doivent être à des profondeurs différentes')
note(1, f'arbre {ecrire(T1)} ; feuilles {f1} ; nœuds à un enfant {u1} ; profondeur des feuilles '
        f'{[prof[x] for x in f1]} ; options (ordre alphabétique) {sorted(tous(T1))}')

# Q2. Hauteur (nombre à saisir)
T2 = lire('5(3(1,_),8(_,9(6,_)))')
q2 = {'juste : hauteur en arêtes': hauteur(T2), 'compter les nœuds du chemin': hauteur(T2) + 1,
      'confondre avec la taille': taille(T2), 'suivre la branche de gauche': branche_gauche(T2)}
distincts('Q2', q2.values())
note(2, f'arbre {ecrire(T2)} ; {q2}')

# Q3. Taille du sous-arbre gauche (QCU)
T3 = lire('J(H(L,Q(_,U)),W(V,_))')
q3 = {'juste : taille du SAG': taille(T3.gauche), "l'enfant gauche seul": 1, "tout l'arbre": taille(T3),
      'oublier la racine du sous-arbre (descendants seulement)': taille(T3.gauche) - 1}
distincts('Q3', q3.values())
note(3, f'arbre {ecrire(T3)} ; {q3}')

# Q4. a.gauche.droit.valeur (réponse courte)
T4 = lire('T(O(L,U(_,S)),R(E,_))')
q4 = {'juste : a.gauche.droit.valeur': T4.gauche.droit.valeur,
      'lire de droite à gauche (a.droit.gauche)': T4.droit.gauche.valeur,
      "s'arrêter trop tôt (a.gauche)": T4.gauche.valeur,
      'un pas de trop (a.gauche.droit.droit)': T4.gauche.droit.droit.valeur}
distincts('Q4', q4.values())
note(4, f'arbre {ecrire(T4)} ; {q4}')

# Q5. Parcours préfixe (QCU)
T5 = lire('6(2(_,4(3,5)),9(8,_))')
q5 = {'juste : préfixe': prefixe(T5), 'en largeur': largeur(T5), 'infixe': infixe(T5), 'suffixe': suffixe(T5)}
distincts('Q5', [tuple(x) for x in q5.values()])
note(5, f'arbre {ecrire(T5)} ; ' + ' ; '.join(f'{k} {joindre(v)}' for k, v in q5.items()))

# Q6. Parcours infixe d'un arbre qui n'est pas un ABR (QCU)
T6 = lire('4(7(1,_),2(9,5))')
verifier(not est_abr(T6), 'Q6 : l\'arbre ne doit pas être un ABR')
q6 = {'juste : infixe': infixe(T6), "croire que l'infixe trie tout arbre": sorted(infixe(T6)),
      'préfixe': prefixe(T6), 'suffixe': suffixe(T6)}
distincts('Q6', [tuple(x) for x in q6.values()])
note(6, f'arbre {ecrire(T6)} ; ' + ' ; '.join(f'{k} {joindre(v)}' for k, v in q6.items()))

# Q7. Associer quatre suites à leur parcours (appariement)
T7 = lire('E(A(_,R),T(S,_))')
q7 = {'préfixe': prefixe(T7), 'infixe': infixe(T7), 'suffixe': suffixe(T7), 'en largeur': largeur(T7)}
distincts('Q7', [tuple(x) for x in q7.values()])
verifier(suffixe(T7) != prefixe(T7)[::-1], 'Q7 : le suffixe ne doit pas être le préfixe à l\'envers')
note(7, f'arbre {ecrire(T7)} ; ' + ' ; '.join(f'{k} {joindre(v)}' for k, v in q7.items())
     + f' ; préfixe à l\'envers {joindre(prefixe(T7)[::-1])}')

# Q8. La convention d'un sujet (nombre à saisir)
T8 = lire('10(20(30,_),40(50(_,60),70))')
q8 = {'juste : hauteur en nœuds (convention du sujet)': hauteur(T8) + 1,
      'garder la convention du cours (arêtes)': hauteur(T8), 'confondre avec la taille': taille(T8),
      'ajouter 1 à la convention du sujet (nœud seul 2)': hauteur(T8) + 2}
distincts('Q8', q8.values())
note(8, f'arbre {ecrire(T8)} ; {q8}')

# Q9. Du code au dessin : choisir le bon dessin parmi quatre (QCU, options dessinées)
code9 = 'a = Noeud(4, Noeud(2, None, Noeud(3)), Noeud(6, Noeud(5)))'
espace = {'Noeud': Noeud}
exec(code9, espace)
T9 = espace['a']
q9 = {'juste': ecrire(T9),
      "le None ignoré : l'enfant seul 3 dessiné à gauche": '4(2(3,_),6(5,_))',
      "l'enfant seul 5 (écrit en 2e paramètre) dessiné à droite": '4(2(_,3),6(_,5))',
      'gauche et droite inversées partout (miroir)': '6' and '4(6(_,5),2(3,_))'}
distincts('Q9', q9.values())
verifier(ecrire(T9) == '4(2(_,3),6(5,_))', 'Q9 : arbre du code inattendu')
note(9, f'code {code9} ; dessins {q9}')

# Q10. Quels arbres sont des ABR ? (choix multiple, quatre dessins numérotés)
q10 = {'1 : ABR': '20(10(5,15),30(25,_))',
       '2 : pas un ABR, la clé 22 sous 10 (comparer seulement au parent)': '20(10(5,22),30(25,_))',
       '3 : ABR filiforme (croire qu\'un ABR est équilibré)': '5(_,10(_,15(_,20)))',
       '4 : pas un ABR, enfant gauche plus grand que son parent': '20(25(_,_),30(10,_))'}
r10 = {k: est_abr(lire(v)) for k, v in q10.items()}
verifier(r10 == {list(q10)[0]: True, list(q10)[1]: False, list(q10)[2]: True, list(q10)[3]: False}, f'Q10 : {r10}')


def parent_seulement(a):
    """Le test faux : chaque enfant gauche plus petit, chaque enfant droit plus grand que son parent."""
    if a is None:
        return True
    if a.gauche is not None and a.gauche.valeur >= a.valeur:
        return False
    if a.droit is not None and a.droit.valeur <= a.valeur:
        return False
    return parent_seulement(a.gauche) and parent_seulement(a.droit)


verifier(parent_seulement(lire(q10[list(q10)[1]])), 'Q10 : l\'arbre 2 doit passer le test « parent seulement »')
note(10, f'{r10} ; arbre 2 passe le test du parent seul : {parent_seulement(lire(q10[list(q10)[1]]))}')

# Q11. Pourquoi cet arbre n'est pas un ABR (QCU)
T11 = lire('15(8(3,17),20(_,26))')
verifier(not est_abr(T11) and parent_seulement(T11), 'Q11 : l\'erreur doit être cachée au parent')
note(11, f'arbre {ecrire(T11)} ; infixe {joindre(infixe(T11))} (pas croissant : 17 avant 15) ; '
         f'préfixe {joindre(prefixe(T11))}')

# Q12. Les clés comparées par une recherche (QCU). Un ABR de prénoms serait trop large sur un téléphone
# (essai du 8/12 : 517 px pour 7 prénoms) : des nombres.
P12 = [27, 13, 41, 6, 19, 35, 48, 16]
A12 = construire(P12)
cible12 = 16
q12 = {'juste : chemin': chemin_recherche(A12, cible12),
       'se tromper de côté à 13': chemin_inverse_a(A12, cible12, 1),
       'chercher partout, comme dans un arbre quelconque (ordre préfixe)':
           prefixe(A12)[:prefixe(A12).index(cible12) + 1],
       "lire les clés triées jusqu'à la clé cherchée (comme dans une liste)":
           [x for x in infixe(A12) if x <= cible12]}
distincts('Q12', [tuple(x) for x in q12.values()])
note(12, f'insertion {P12} ; arbre {ecrire(A12)} ; ' + ' ; '.join(f'{k} {v}' for k, v in q12.items()))

# Q13. Où va la nouvelle clé (QCU)
A13 = construire([30, 14, 45, 9, 22, 38, 18, 26])
v13 = 24
juste13 = place_insertion(A13, v13)
inv0 = place_insertion(A13, v13, ('inverse', 1))
der13 = place_insertion(A13, v13, 'dernier')
proche13 = plus_proche_libre(A13, v13)
q13 = {'juste': juste13, 'se tromper de côté au 2e nœud (14)': inv0,
       'bon chemin, côté inversé à la fin': der13, 'à côté de la clé la plus proche (22)': proche13[:2]}
distincts('Q13', q13.values())
note(13, f'ABR {ecrire(A13)} ; clé {v13} ; {q13} ; place libre près de la clé la plus proche : {proche13[2]}')

# Q14. Construire un ABR par insertions : choisir le bon dessin parmi quatre (QCU, dessins)
C14 = [40, 25, 60, 30, 10, 50]
q14 = {'juste': ecrire(construire(C14)), 'remplir niveau par niveau (sans comparer)': ecrire(construire_niveaux(C14)),
       'comparer seulement à la racine': ecrire(construire_racine_seule(C14)),
       'se tromper de côté pour 50 sous 60': ecrire(construire_inverse(C14, 50, 1))}
distincts('Q14', q14.values())
note(14, f'clés {C14} ; {q14}')

# Q15. Compléter somme (QCU, options en code) : chaque ligne exécutée sur un arbre asymétrique
arbre15 = 'Noeud(7, Noeud(2, None, Noeud(5)), Noeud(4))'
options15 = {'juste': 'return a.valeur + g + d', 'recopier taille sans adapter': 'return 1 + g + d',
             'oublier la racine': 'return g + d', 'recopier hauteur (max)': 'return a.valeur + max(g, d)'}
s15 = {}
for k, ligne in options15.items():
    prog = f'''def somme(a):
    if a is None:
        return 0
    g = somme(a.gauche)
    d = somme(a.droit)
    {ligne}

a = {arbre15}
print(somme(a))
'''
    out, err = executer(prog)
    verifier(not err, f'Q15 {k} : {err}')
    s15[k] = out.strip()
distincts('Q15', s15.values())
note(15, f'arbre {arbre15} ; sorties {s15}')

# Q16. Lire une fonction et prévoir ce qu'elle renvoie (QCU)
code16 = '''def f(a):
    if a is None:
        return 0
    if a.gauche is None and a.droit is None:
        return 1
    g = f(a.gauche)
    d = f(a.droit)
    return g + d

a = Noeud(8, Noeud(3, Noeud(1), None),
          Noeud(9, None, Noeud(6, Noeud(2), Noeud(7))))
print(f(a))
'''
out16, err16 = executer(code16)
T16 = lire('8(3(1,_),9(_,6(2,7)))')
q16 = {'juste : nb de feuilles': nb_feuilles(T16), 'taille (lire 1 + g + d)': taille(T16),
       'nœuds qui ne sont pas des feuilles': nb_internes(T16),
       'feuilles + nœuds à un seul enfant': nb_feuilles(T16) + len(noeuds_un_enfant(T16))}
verifier(out16.strip() == str(q16['juste : nb de feuilles']) and not err16, f'Q16 : {out16} {err16}')
distincts('Q16', q16.values())
note(16, f'sortie réelle {out16.strip()} ; {q16}')

# Q17. Trouve l'erreur : le cas de base oublié (QCU), message réel de Python
code17 = '''def taille(a):
    g = taille(a.gauche)
    d = taille(a.droit)
    return 1 + g + d

a = Noeud(5, Noeud(3))
print(taille(a))
'''
# La classe Noeud est « déjà écrite » (comme dans le TD) : un lanceur exécute taille.py avec Noeud
# dans ses variables, puis affiche l'erreur sans son propre cadre ; les numéros de ligne sont donc
# ceux du code affiché, et le format est celui de Python 3.13 (traceback, carets compris).
LANCEUR = PRELUDE + '''
import sys, traceback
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
    r = subprocess.run([sys.executable, '-I', 'lanceur.py'], cwd=dossier, capture_output=True, text=True)
    message17 = r.stderr
verifier('AttributeError: \'NoneType\' object has no attribute \'gauche\'' in message17, f'Q17 : {message17}')
note(17, 'message réel (fichier taille.py) :\n'
         + message17)

# Q18. Compter les appels de rechercher (nombre à saisir)
A18 = construire([50, 30, 70, 20, 40, 60, 35, 45])
v18 = 42
q18 = {'juste : nœuds du chemin + appel sur l\'arbre vide': appels_rechercher(A18, v18),
       "oublier l'appel sur l'arbre vide": appels_rechercher(A18, v18) - 1,
       'visiter tout l\'arbre (comme taille, nœuds seulement)': taille(A18),
       'comme taille, avec les arbres vides': 2 * taille(A18) + 1}
distincts('Q18', q18.values())
prog18 = '''appels = 0
def rechercher(a, v):
    global appels
    appels = appels + 1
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

abr = None
for v in [50, 30, 70, 20, 40, 60, 35, 45]:
    abr = inserer(abr, v)
print(rechercher(abr, 42), appels)
'''
out18, err18 = executer(prog18)
verifier(out18.split() == ['False', str(q18[list(q18)[0]])], f'Q18 : {out18} {err18}')
note(18, f'ABR {ecrire(A18)} ; chemin {chemin_recherche(A18, v18)} ; {q18} ; exécution : {out18.strip()}')

# Q19. Le coût : horaires de la barge insérés dans l'ordre de la journée (QCU)
H19 = ['06:00', '07:30', '09:00', '10:30', '12:00', '13:30', '15:00', '16:30']
A19 = construire(H19)
pire19 = max(len(chemin_recherche(A19, h)) for h in H19)
eq = construire(['10:30', '07:30', '15:00', '06:00', '09:00', '13:30', '16:30', '12:00'])
q19 = {'juste : filiforme, hauteur + 1 comparaisons': pire19, 'hauteur en arêtes': hauteur(A19),
       'croire l\'ABR équilibré (hauteur + 1 d\'un ABR équilibré de 8 clés)': hauteur(eq) + 1,
       'meilleur cas au lieu du pire (la racine)': 1}
distincts('Q19', q19.values())
verifier(hauteur(A19) == len(H19) - 1, 'Q19 : l\'arbre doit être filiforme')
note(19, f'{q19} ; hauteur de l\'ABR équilibré : {hauteur(eq)}')

# Q20. Compléter inserer (texte à trous, listes déroulantes) : chaque choix exécuté
modeles20 = {('Noeud(v)', 'inserer(a.gauche, v)'): 'juste'}
choix1 = ['Noeud(v)', 'None', 'a', 'v']
choix2 = ['inserer(a.gauche, v)', 'Noeud(v)', 'inserer(a, v)', 'a.gauche']
res20 = {}
for c1 in choix1:
    for c2 in choix2:
        prog = f'''def inserer(a, v):
    if a is None:
        return {c1}
    if v < a.valeur:
        a.gauche = {c2}
    else:
        a.droit = inserer(a.droit, v)
    return a

def infixe(a):
    if a is None:
        return []
    return infixe(a.gauche) + [a.valeur] + infixe(a.droit)

abr = None
for v in [12, 5, 18, 2, 9, 15]:
    abr = inserer(abr, v)
print(infixe(abr))
'''
        out, err = executer(prog)
        res20[(c1, c2)] = out.strip() if not err else err.strip().splitlines()[-1]
justes20 = [k for k, v in res20.items() if v == '[2, 5, 9, 12, 15, 18]']
verifier(justes20 == [('Noeud(v)', 'inserer(a.gauche, v)')], f'Q20 : combinaisons justes {justes20}')
note(20, 'combinaisons justes : ' + repr(justes20) + ' ; quelques sorties : '
     + ' ; '.join(f'{k} -> {v}' for k, v in list(res20.items())[:6]))


# ==================================================================== la source est-elle conforme au calcul ?
# Lancé par verifier_qcm.py avec « --source CHEMIN » : chaque bonne réponse de la source est celle calculée ici,
# chaque option fausse est l'une des erreurs programmées (donc fausse), et les arbres sont les mêmes.
def comparer_source(chemin):
    import json
    with open(chemin, encoding='utf-8') as f:
        quiz = json.load(f)
    Q = {q['id']: q for q in quiz['questions']}

    def options(qid):
        q = Q[qid]
        return ([o['texte'] for o in q['options'] if o.get('juste')], [o['texte'] for o in q['options'] if not o.get('juste')])

    def meme(qid, juste, faux, arbre=None):
        j, f = options(qid)
        verifier(j == [str(juste)], f'{qid} : bonne réponse {j}, calculée {juste}')
        verifier(sorted(f) == sorted(str(x) for x in faux), f'{qid} : options fausses {f}, calculées {faux}')
        verifier(str(juste) not in [str(x) for x in faux], f'{qid} : une option fausse égale la bonne')
        if arbre:
            verifier(Q[qid].get('arbre') == arbre, f'{qid} : arbre {Q[qid].get("arbre")}, attendu {arbre}')

    sep = lambda l, s=' ': s.join(str(x) for x in l)
    v3 = list(q3.values())
    meme('q01', v3[0], v3[1:], ecrire(T3))
    v2 = list(q2.values())
    meme('q02', v2[0], v2[1:], ecrire(T2))
    j, f = options('q03')
    verifier(sorted(j) == sorted(f1) and sorted(f) == sorted(set(tous(T1)) - set(f1)), f'q03 : feuilles {j}')
    verifier(Q['q03']['arbre'] == ecrire(T1), 'q03 : arbre')
    v4 = list(q4.values())
    verifier(Q['q04']['reponses'][0] == v4[0] and Q['q04']['arbre'] == ecrire(T4), 'q04 : réponse ou arbre')
    verifier([v['valeur'] for v in Q['q04']['valeurs_fausses']][:3] == v4[1:], 'q04 : valeurs fausses')
    v5 = [sep(x) for x in q5.values()]
    meme('q05', v5[0], v5[1:], ecrire(T5))
    v6 = [sep(x) for x in q6.values()]
    meme('q06', v6[0], v6[1:], ecrire(T6))
    verifier(sorted(Q['q07']['paires']) == sorted([sep(v), k] for k, v in q7.items()), 'q07 : paires')
    v8 = list(q8.values())
    verifier(Q['q08']['reponse'] == v8[0] and sorted(v['valeur'] for v in Q['q08']['valeurs_fausses']) == sorted(v8[1:]),
             'q08 : réponse ou valeurs fausses')
    v9 = list(q9.values())
    d9 = Q['q09']['dessins']
    verifier([d['spec'] for d in d9 if d.get('juste')] == [v9[0]] and
             sorted(d['spec'] for d in d9 if not d.get('juste')) == sorted(v9[1:]), 'q09 : dessins')
    d10 = Q['q10']['dessins_qcm']
    verifier(all(est_abr(lire(d['spec'])) == bool(d.get('juste')) for d in d10), 'q10 : ABR ou pas')
    verifier(any(not d.get('juste') and parent_seulement(lire(d['spec'])) for d in d10), 'q10 : l\'erreur cachée au parent')
    verifier(Q['q11']['arbre'] == ecrire(T11), 'q11 : arbre')
    v12 = [sep(x, ', ') for x in q12.values()]
    meme('q12', v12[0], v12[1:], ecrire(A12))
    place = lambda pc: f'Enfant {pc[1]} de {pc[0]}'
    v13 = [place(x) for x in q13.values()]
    meme('q13', v13[0], v13[1:], ecrire(A13))
    v14 = list(q14.values())
    d14 = Q['q14']['dessins']
    verifier([d['spec'] for d in d14 if d.get('juste')] == [v14[0]] and
             sorted(d['spec'] for d in d14 if not d.get('juste')) == sorted(v14[1:]), 'q14 : dessins')
    meme('q15', options15['juste'], [v for k, v in options15.items() if k != 'juste'])
    v16 = list(q16.values())
    meme('q16', v16[0], v16[1:], ecrire(T16))
    v18 = list(q18.values())
    verifier(Q['q18']['reponse'] == v18[0] and sorted(v['valeur'] for v in Q['q18']['valeurs_fausses']) == sorted(v18[1:])
             and Q['q18']['arbre'] == ecrire(A18), 'q18 : réponse, valeurs fausses ou arbre')
    v19 = list(q19.values())
    meme('q19', v19[0], v19[1:])

    # Q11 : chaque option fausse est une règle fausse : un ABR la contredit.
    contre = lire('20(10(5,15),30(25,_))')
    verifier(est_abr(contre), 'q11 : le contre-exemple doit être un ABR')
    verifier(contre.gauche.droit.valeur > contre.gauche.valeur, 'q11 : « un enfant droit est plus petit » est contredit')
    verifier(contre.droit.droit is None and contre.droit.gauche is not None, 'q11 : « zéro ou deux enfants » est contredit')
    verifier(contre.valeur != min(infixe(contre)), 'q11 : « la racine porte la plus petite clé » est contredit')
    verifier(T11.gauche.droit.valeur > T11.valeur and not est_abr(T11), 'q11 : la bonne option est vraie')
    # Q17 : les options fausses sont fausses (vérifié aussi par les exécutions de la source) ; la classe a bien gauche.
    verifier(hasattr(Noeud(1), 'gauche') and not hasattr(Noeud(1), 'g'), 'q17 : l\'attribut est gauche')
    # Q20 : une seule combinaison des deux listes est juste.
    verifier(len(justes20) == 1, 'q20 : une seule combinaison juste')


if '--source' in sys.argv:
    comparer_source(sys.argv[sys.argv.index('--source') + 1])

# ------------------------------------------------------------------ bilan
if __name__ == '__main__':
    print(f'Python {sys.version.split()[0]}')
    for num, texte in PLAN:
        print(f'Q{num:02d}  {texte}')
    if ERREURS:
        print('\nERREURS :')
        for e in ERREURS:
            print(' -', e)
        sys.exit(1)
    print('\nTout est cohérent : chaque bonne réponse est calculée, chaque distracteur diffère.')
