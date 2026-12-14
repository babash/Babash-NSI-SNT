#!/usr/bin/env python3
"""Banque du Calendrier « Arbres » (nsi2-arbres) : le script qui la fabrique et calcule ses réponses (T403).

Usage (depuis la racine du dépôt) :
  python3 -I calendrier/exercices/outils/nsi2-arbres.py            contrôle seulement
  python3 -I calendrier/exercices/outils/nsi2-arbres.py --ecrire   écrit calendrier/exercices/nsi2-arbres.json

Pourquoi un script, et pas seulement le JSON : le contrôle commun (scripts/calendrier_exercices.py)
exécute les programmes, mais il ne sait pas qu'un arbre est dessiné (champ « arbre ») ni ce que
disent les phrases sur ce dessin. Ici, chaque arbre est écrit UNE fois (classe T) ; on en tire :
  - le dessin de la page (champ « arbre ») ;
  - le code Python qui le construit : le script exécute ce code et vérifie qu'il donne bien l'arbre dessiné ;
  - toute réponse qui se calcule : taille, hauteur (en arêtes, arbre vide : -1), profondeur, feuilles,
    sous-arbres, vrai ou faux d'une affirmation, nombre à trouver, place d'une carte dans un panier,
    intrus, sortie d'un programme, message d'erreur réel (Python 3.13), tableau de trace.
Chaque réponse attendue écrite à la main est comparée au calcul : un écart arrête le script.
Le script vérifie aussi : pas deux fois la même forme d'arbre dans la banque (sauf le même arbre
repris dans un même niveau) ; la bonne proposition jamais la plus longue de loin, ni seule avec ou sans
point final ; la bonne place qui varie (les pages mélangent, le corrigé imprimé lit dans l'ordre).
Les distracteurs, les retours, les coups de pouce et les explications sont écrits à la main.

Convention (CLAUDE.md, « Arbres ») : classe Noeud(valeur, gauche, droit), arbre vide None, hauteur en
arêtes (arbre vide : -1, un nœud seul : 0) ; ArbreBinaire, l'autre nom de la classe, alterne avec Noeud.
"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
import calendrier_exercices as CE  # noqa: E402  (le contrôle commun : mêmes exécutions, même traceur)

SORTIE = os.path.join(RACINE, "calendrier", "exercices", "nsi2-arbres.json")
ECHECS = []


def exiger(cond, quoi):
    if not cond:
        ECHECS.append(quoi)
    return cond


# ------------------------------------------------------------------ les arbres

class T:
    """Un arbre binaire non vide : v, g, d (None : arbre vide)."""

    def __init__(self, v, g=None, d=None):
        self.v, self.g, self.d = v, g, d

    def noeuds(self):
        return [self] + (self.g.noeuds() if self.g else []) + (self.d.noeuds() if self.d else [])

    def liste(self):
        return [self.v, self.g.liste() if self.g else None, self.d.liste() if self.d else None]

    def dessin(self):
        o = {"v": self.v}
        if self.g:
            o["g"] = self.g.dessin()
        if self.d:
            o["d"] = self.d.dessin()
        return o

    def forme(self):
        return "(" + (self.g.forme() if self.g else ".") + (self.d.forme() if self.d else ".") + ")"

    def noeud(self, v):
        for n in self.noeuds():
            if n.v == v:
                return n
        raise KeyError(v)


def taille(t):
    return 0 if t is None else 1 + taille(t.g) + taille(t.d)


def hauteur(t):
    return -1 if t is None else 1 + max(hauteur(t.g), hauteur(t.d))


def feuilles(t):
    if t is None:
        return []
    if t.g is None and t.d is None:
        return [t.v]
    return feuilles(t.g) + feuilles(t.d)


def profondeur(t, v, p=0):
    if t is None:
        return None
    if t.v == v:
        return p
    a = profondeur(t.g, v, p + 1)
    return a if a is not None else profondeur(t.d, v, p + 1)


def vides(t):
    return 1 if t is None else vides(t.g) + vides(t.d)


def un_enfant(t):
    return [n.v for n in t.noeuds() if (n.g is None) != (n.d is None)]


def chemin(t, v):
    """Le chemin de la racine au nœud v : la liste des côtés (« gauche », « droite »)."""
    if t is None:
        return None
    if t.v == v:
        return []
    for cote, s in (("gauche", t.g), ("droite", t.d)):
        c = chemin(s, v)
        if c is not None:
            return [cote] + c
    return None


def depuis_liste(l):
    return None if l is None else T(l[0], depuis_liste(l[1]), depuis_liste(l[2]))


def ecrire(t, cls="Noeud"):
    """L'expression Python qui construit t (arguments par défaut omis, None explicite à gauche)."""
    if t is None:
        return "None"
    v = json.dumps(t.v, ensure_ascii=False) if isinstance(t.v, str) else str(t.v)
    if t.g is None and t.d is None:
        return f"{cls}({v})"
    if t.d is None:
        return f"{cls}({v}, {ecrire(t.g, cls)})"
    return f"{cls}({v}, {ecrire(t.g, cls)}, {ecrire(t.d, cls)})"


def classe(nom="Noeud"):
    return [f"class {nom}:", "    def __init__(self, valeur, g=None, d=None):",
            "        self.valeur = valeur", "        self.gauche = g", "        self.droit = d"]


NOEUD = "\n".join(classe())
ARBRE_BINAIRE = "\n".join(classe("ArbreBinaire"))

# les formes déjà prises : forme -> nom de l'arbre (un même arbre peut servir plusieurs fois dans un niveau)
FORMES = {}


def arbre(nom, t):
    f = t.forme()
    if f in FORMES and FORMES[f][0] != nom:
        exiger(False, f"forme d'arbre déjà prise : {nom} a la forme de {FORMES[f][0]} ({f})")
    FORMES.setdefault(f, (nom, t))
    return t


def construit(code, t, var="a"):
    """Le code construit-il bien l'arbre t dans la variable var ?"""
    suite = ("\ndef _s(n):\n    return None if n is None else [n.valeur, _s(n.gauche), _s(n.droit)]\n"
             f"import json as _j\nprint(_j.dumps(_s({var})))")
    out, err = CE.executer_python(code, suite)
    if err:
        return exiger(False, f"le code ne s'exécute pas : {err}\n{code}")
    derniere = out.splitlines()[-1]
    return exiger(json.loads(derniere) == t.liste(), f"le code ne construit pas l'arbre dessiné : {derniere} au lieu de {t.liste()}\n{code}")


def executer(code):
    out, err = CE.executer_python(code)
    return out, err


# ------------------------------------------------------------------ places et formes des propositions

ROTATION = {"n": 0}


def place():
    """Une place pour la bonne proposition, qui tourne (0, 2, 1, 3, 1, 0, 3, 2…)."""
    suite = [0, 2, 1, 3, 1, 0, 3, 2, 2, 1, 0, 3]
    k = suite[ROTATION["n"] % len(suite)]
    ROTATION["n"] += 1
    return k


def ranger(bonne, autres, k):
    """La liste avec « bonne » à la place k (k borné à la longueur)."""
    k = min(k, len(autres))
    return autres[:k] + [bonne] + autres[k:], k


def forme_ok(options, bonne, ou):
    """La bonne option ne se repère pas à sa forme (règle 22) : ni nettement la plus longue (10 %),
    ni seule avec (ou sans) un point final."""
    lb = len(options[bonne])
    autres = [len(o) for i, o in enumerate(options) if i != bonne]
    if autres and lb >= 1.10 * max(autres) and lb - max(autres) >= 3:
        exiger(False, f"{ou} : la bonne option est nettement la plus longue ({lb} contre {max(autres)})")
    points = [o.rstrip().endswith(".") for o in options]
    if len(set(points)) > 1 and sum(points[i] == points[bonne] for i in range(len(options))) == 1:
        exiger(False, f"{ou} : la bonne option est seule {'avec' if points[bonne] else 'sans'} point final")


# ------------------------------------------------------------------ fabriques de questions

def vf(t, texte, test, attendu, explication):
    r = bool(test(t))
    exiger(r == attendu, f"vrai ou faux « {texte} » : le calcul donne {r}, le texte prévoit {attendu}")
    return {"texte": texte, "reponse": r, "explication": explication, "arbre": t.dessin()}


def combien(t, texte, calcul, attendu, mini, maxi, aides, explication):
    r = calcul(t)
    exiger(r == attendu, f"combien « {texte} » : le calcul donne {r}, le texte prévoit {attendu}")
    exiger(mini <= r <= maxi and mini != r, f"combien « {texte} » : bornes {mini}-{maxi} pour {r}")
    return {"texte": texte, "reponse": r, "min": mini, "max": maxi, "depart": mini, "aides": aides,
            "explication": explication, "arbre": t.dessin()}


def sortie(code, juste, fausses, aides, t=None, var="a", consigne=None, ou=""):
    """fausses : [(option, retour)] ; juste : (option, retour). La sortie réelle doit être l'option juste."""
    out, err = executer(code)
    exiger(err is None, f"{ou} : le programme plante : {err}")
    exiger(out.replace("\n", " / ") == juste[0], f"{ou} : le programme affiche {out!r}, l'option juste est {juste[0]!r}")
    for o, _ in fausses:
        exiger(o != juste[0], f"{ou} : option fausse égale à la juste")
    if t is not None:
        construit(code, t, var)
    opts, k = ranger(juste, list(fausses), place())
    q = {"code": code, "options": [o for o, _ in opts], "bonne": k, "retours": [r for _, r in opts], "aides": aides}
    forme_ok(q["options"], k, ou)
    if consigne:
        q["consigne"] = consigne
    if t is not None:
        q["arbre"] = t.dessin()
    return q


def sortie_tapee(code, reponse, explication, aides, consigne=None, ou=""):
    out, err = executer(code)
    exiger(err is None and out == reponse, f"{ou} : le programme affiche {out!r} ({err}), réponse prévue {reponse!r}")
    q = {"code": code, "reponse": reponse, "explication": explication, "aides": aides}
    if consigne:
        q["consigne"] = consigne
    return q


def erreur(but, lignes, ligne, juste, fausses, explication, aides, t=None, var="a", ou=""):
    """lignes : le programme fautif ; juste : la bonne correction de la ligne « ligne »."""
    corrige = list(lignes)
    corrige[ligne] = juste
    code_juste = "\n".join(corrige)
    affiche, err = executer(code_juste)
    exiger(err is None, f"{ou} : le programme corrigé plante : {err}")
    fautif, err_f = executer("\n".join(lignes))
    for f in fausses:
        c = list(lignes)
        c[ligne] = f
        o, e = executer("\n".join(c))
        exiger(e is not None or o != affiche, f"{ou} : la correction fausse « {f} » donne aussi {affiche!r}")
    exiger(err_f is not None or fautif != affiche, f"{ou} : le programme fautif donne déjà le bon résultat")
    if t is not None:
        construit(code_juste, t, var)
    corrs, k = ranger(juste, list(fausses), place() % 3)
    q = {"but": but, "lignes": lignes, "ligne": ligne, "corrections": corrs, "bonne": k, "affiche": affiche,
         "explication": explication, "aides": aides}
    if err_f is not None:
        q["message"] = err_f
    else:
        q["affiche_fautif"] = fautif
    if t is not None:
        q["arbre"] = t.dessin()
    return q


def completer(but, lignes, trous, explication, aides, t=None, var="a", ou=""):
    """trous : [(bonne, [fausses])] ; la place de la bonne pièce tourne."""
    tr = []
    for bonne, fausses in trous:
        opts, k = ranger(bonne, list(fausses), place())
        tr.append({"options": opts, "bonne": k})
    code = "\n".join(lignes).format(*[x["options"][x["bonne"]] for x in tr])
    affiche, err = executer(code)
    exiger(err is None, f"{ou} : le programme complété plante : {err}")
    for i, x in enumerate(tr):
        for j, o in enumerate(x["options"]):
            if j == x["bonne"]:
                continue
            pieces = [y["options"][y["bonne"]] for y in tr]
            pieces[i] = o
            out, e = executer("\n".join(lignes).format(*pieces))
            exiger(e is not None or out != affiche, f"{ou} : la pièce fausse « {o} » du trou {i + 1} donne aussi {affiche!r}")
    if t is not None:
        construit(code, t, var)
    q = {"but": but, "lignes": lignes, "trous": tr, "affiche": affiche, "explication": explication, "aides": aides}
    if t is not None:
        q["arbre"] = t.dessin()
    return q


def trace(code, colonnes, visibles, explication, aides, t=None, var="a", consigne=None, ou=""):
    it = {"code": code, "colonnes": colonnes, "depart": True}
    vus, err = CE.tracer(it)
    exiger(err is None, f"{ou} : traceur : {err}")
    q = {"code": code, "colonnes": colonnes, "depart": True, "tours": vus or [], "visibles": visibles,
         "explication": explication, "aides": aides}
    if consigne:
        q["consigne"] = consigne
    if t is not None:
        q["arbre"] = t.dessin()
        # l'arbre dessiné est celui que construit le début du code (avant la boucle)
        debut = code.split("\nwhile")[0].split("\nfor")[0]
        construit(debut, t, var)
    return q


def intrus(consigne, elements, k_intrus, calcul, pourquoi, explication, retours=None, t=None, ou=""):
    """calcul(élément) -> une valeur ; l'intrus est le seul dont la valeur diffère des autres.
    pourquoi : (bonne, [fausses]) avec, pour chacune, (option, retour)."""
    vals = [calcul(e) for e in elements]
    autres = [v for i, v in enumerate(vals) if i != k_intrus]
    exiger(len(set(map(str, autres))) == 1 and str(vals[k_intrus]) != str(autres[0]),
           f"{ou} : l'intrus n'est pas le seul à part ({vals})")
    # l'intrus change de place d'une question à l'autre (le corrigé imprimé lit dans l'ordre du fichier)
    ki = [1, 3, 0, 2, 3, 1][ROTATION["n"] % 6] % len(elements)
    ordre = [i for i in range(len(elements)) if i != k_intrus]
    ordre.insert(ki, k_intrus)
    elements = [elements[i] for i in ordre]
    if retours:
        retours = [retours[i] for i in ordre]
    k_intrus = ki
    bonne, fausses = pourquoi
    opts, kb = ranger(bonne, list(fausses), place() % (len(fausses) + 1))
    q = {"consigne": consigne, "elements": elements, "intrus": k_intrus,
         "pourquoi": {"options": [o for o, _ in opts], "bonne": kb, "retours": [r for _, r in opts]},
         "explication": explication}
    forme_ok(q["pourquoi"]["options"], kb, ou + " (pourquoi)")
    if retours:
        q["retours"] = retours
    if t is not None:
        q["arbre"] = t.dessin()
    return q


def evaluer(expr):
    """Un arbre écrit en Python (Noeud ou ArbreBinaire) -> T, par exécution réelle."""
    code = NOEUD + "\n" + ARBRE_BINAIRE + "\na = " + expr
    suite = ("\ndef _s(n):\n    return None if n is None else [n.valeur, _s(n.gauche), _s(n.droit)]\n"
             "import json as _j\nprint(_j.dumps(_s(a)))")
    out, err = CE.executer_python(code, suite)
    exiger(err is None, f"« {expr} » ne s'exécute pas : {err}")
    return depuis_liste(json.loads(out)) if err is None else None


def exercice(rang, typ, titre, objectif, notions, niveaux):
    return {"id": f"nsi2-arbres-{rang:03d}", "type": typ, "titre": titre, "objectif": objectif, "notions": notions,
            "relu": False, "niveaux": [{"duree": d, "items": items} for d, items in niveaux]}


# ================================================================== les exercices
# Palier 1 (1 à 4) : lire un arbre dessiné. Palier 2 (5 à 10) : l'arbre en Python.

def ex01():
    t1 = arbre("t1", T("K", T("B", None, T("E")), T("R", T("P"), T("V"))))
    t2 = arbre("t2", T(15, T(4, None, T(8, T(6), T(11))), T(20, T(17))))
    t3 = arbre("t3", T("M", T("D", T("A"), T("H", T("F"))), T("S", None, T("W", T("T")))))
    F = [
        vf(t1, "K est la racine de cet arbre.", lambda t: t.v == "K", True,
           "La racine est le nœud du haut : tout l'arbre part de K."),
        vf(t1, "E est une feuille.", lambda t: "E" in feuilles(t), True,
           "E n'a aucun enfant : c'est une feuille."),
        vf(t1, "B est une feuille.", lambda t: "B" in feuilles(t), False,
           "B a un enfant, E : ce n'est pas une feuille, même s'il n'a qu'un enfant."),
        vf(t1, "P est l'enfant gauche de R.", lambda t: t.noeud("R").g is not None and t.noeud("R").g.v == "P", True,
           "P part de R vers la gauche : c'est son enfant gauche. V est son enfant droit."),
        vf(t1, "E est l'enfant gauche de B.", lambda t: t.noeud("B").g is not None and t.noeud("B").g.v == "E", False,
           "E part de B vers la droite : c'est son enfant droit. Le côté compte, même pour un enfant seul."),
    ]
    M = [
        vf(t2, "Le sous-arbre gauche de 15 a 4 nœuds.", lambda t: taille(t.g) == 4, True,
           "Il commence à 4 et contient tous ses descendants : 4, 8, 6 et 11."),
        vf(t2, "11 est un enfant de 4.", lambda t: 11 in [x.v for x in (t.noeud(4).g, t.noeud(4).d) if x], False,
           "11 est un enfant de 8. Il est sous 4, deux étages plus bas : c'est un descendant de 4, pas un enfant."),
        vf(t2, "17 est dans le sous-arbre droit de 15.", lambda t: 17 in [n.v for n in t.d.noeuds()], True,
           "Le sous-arbre droit de 15 commence à 20, et 17 est sous 20."),
        vf(t2, "Cet arbre a 4 feuilles.", lambda t: len(feuilles(t)) == 4, False,
           "Les feuilles sont 6, 11 et 17. 4 et 20 ont chacun un enfant : ce ne sont pas des feuilles."),
        vf(t2, "Le sous-arbre gauche de 4 est vide.", lambda t: t.noeud(4).g is None, True,
           "4 n'a pas d'enfant gauche : son sous-arbre gauche est vide. En Python, c'est None."),
    ]
    C = [
        vf(t3, "La hauteur de cet arbre est 3 (on compte les arêtes).", lambda t: hauteur(t) == 3, True,
           "Les plus longs chemins, M D H F et M S W T, ont 3 arêtes chacun."),
        vf(t3, "F et T sont à la même profondeur.", lambda t: profondeur(t, "F") == profondeur(t, "T"), True,
           "Tous les deux sont à 3 arêtes de la racine."),
        vf(t3, "A est à la profondeur 1.", lambda t: profondeur(t, "A") == 1, False,
           "De M à A, il y a 2 arêtes : M D, puis D A. La profondeur compte les arêtes depuis la racine."),
        vf(t3, "Le sous-arbre droit de M a une taille de 3.", lambda t: taille(t.d) == 3, True,
           "Il commence à S : S, W et T, soit 3 nœuds."),
        vf(t3, "S est une feuille.", lambda t: "S" in feuilles(t), False,
           "S a un enfant droit, W : ce n'est pas une feuille."),
        vf(t3, "Toutes les feuilles sont à la même profondeur.", lambda t: len({profondeur(t, f) for f in feuilles(t)}) == 1, False,
           "A est à la profondeur 2, F et T à la profondeur 3. Les feuilles d'un arbre peuvent être à des étages différents."),
    ]
    return exercice(1, "vraifaux", "Premier regard",
                    "Reconnaître la racine, les feuilles, les enfants et les sous-arbres d'un arbre binaire dessiné.",
                    ["donnees.arbre"], [(3, F), (4, M), (6, C)])


def ex02():
    a1 = arbre("a1", T(9, T(5, T(2)), T(12, T(10), T(14, None, T(16)))))
    a2 = arbre("a2", T("G", T("C", None, T("F", T("E"))), T("N")))
    a3 = arbre("a3", T(30, T(18, None, T(25, T(21), T(27))), T(40)))
    b1 = arbre("b1", T("Q", T("J"), T("X", T("R", None, T("U", T("S"))))))
    b2 = arbre("b2", T(50, T(20, T(10, None, T(15)), T(30, T(25))), T(70, T(60), T(80))))
    b3 = arbre("b3", T("H", T("C", None, T("E", T("D"))), T("P", T("K"), T("T"))))
    c1 = arbre("c1", T(6, T(2, None, T(4)), T(9, None, T(11))))
    c2 = arbre("c2", T(40, T(22, None, T(31, T(27))), T(55, None, T(63, None, T(70)))))
    c3 = arbre("c3", T("F", T("B", T("A"), T("D", None, T("E"))), T("K", None, T("M", T("L"), T("N")))))
    F = [
        combien(a1, "Quelle est la taille de cet arbre, c'est-à-dire son nombre de nœuds ?", taille, 7, 0, 12,
                ["Pointe chaque nœud du doigt en comptant, la racine aussi."],
                "7 nœuds : 9, 5, 2, 12, 10, 14 et 16."),
        combien(a2, "Combien cet arbre a-t-il de feuilles ?", lambda t: len(feuilles(t)), 2, 0, 8,
                ["Une feuille n'a aucun enfant, ni à gauche ni à droite."],
                "2 feuilles : E et N. C et F ont chacun un enfant : ce ne sont pas des feuilles."),
        combien(a3, "À quelle profondeur est le nœud 21 ? La racine est à la profondeur 0.", lambda t: profondeur(t, 21), 3, 0, 6,
                ["Compte les arêtes, pas les nœuds, en descendant depuis la racine."],
                "30, puis 18, puis 25, puis 21 : 3 arêtes."),
    ]
    M = [
        combien(b1, "Quelle est la hauteur de cet arbre ? On compte les arêtes du plus long chemin depuis la racine.", hauteur, 4, 0, 8,
                ["Cherche le nœud le plus bas, puis compte les arêtes jusqu'à la racine."],
                "Le plus long chemin, Q X R U S, a 4 arêtes (et 5 nœuds : la hauteur compte les arêtes)."),
        combien(b2, "Quelle est la taille du sous-arbre gauche de la racine ?", lambda t: taille(t.g), 5, 0, 10,
                ["Le sous-arbre gauche commence à l'enfant gauche de la racine et garde tous ses descendants."],
                "Il commence à 20 : 20, 10, 15, 30 et 25, soit 5 nœuds."),
        combien(b3, "Quelle est la hauteur de cet arbre ? On compte les arêtes.", hauteur, 3, 0, 8,
                ["Le côté qui paraît le plus large n'est pas forcément celui du plus long chemin."],
                "Le plus long chemin descend à gauche : H C E D, 3 arêtes. À droite, P a deux enfants, mais le chemin s'arrête après 2 arêtes."),
    ]
    C = [
        combien(c1, "Combien cet arbre a-t-il de sous-arbres vides (les None sous les nœuds) ?", vides, 6, 0, 12,
                ["Une feuille a deux sous-arbres vides ; un nœud qui n'a qu'un enfant en a un."],
                "4 et 11 sont des feuilles (2 vides chacune), 2 et 9 n'ont qu'un enfant (1 vide chacun) : 6. C'est toujours la taille plus 1."),
        combien(c2, "Combien de nœuds de cet arbre ont exactement un enfant ?", lambda t: len(un_enfant(t)), 4, 0, 10,
                ["Pour chaque nœud, compte ses enfants : 0, 1 ou 2."],
                "22, 31, 55 et 63 ont un seul enfant. 40 en a deux ; 27 et 70 sont des feuilles."),
        combien(c3, "Quelle est la hauteur du sous-arbre droit de la racine ? On compte les arêtes.", lambda t: hauteur(t.d), 2, 0, 6,
                ["Le sous-arbre droit a pour racine l'enfant droit de F : compte depuis lui."],
                "Le sous-arbre droit part de K : K M L (ou K M N), 2 arêtes. L'arbre entier a une hauteur 3, mais la question porte sur le sous-arbre."),
    ]
    return exercice(2, "combien", "Compter sur le dessin",
                    "Mesurer un arbre dessiné : sa taille, ses feuilles, sa hauteur et la profondeur d'un nœud.",
                    ["donnees.arbre"], [(3, F), (5, M), (6, C)])


def formes_possibles(n):
    """Toutes les formes d'arbres binaires de n nœuds (pour savoir ce qui est possible)."""
    if n == 0:
        return [None]
    out = []
    for k in range(n):
        for g in formes_possibles(k):
            for d in formes_possibles(n - 1 - k):
                out.append(T(0, g, d))
    return out


def possible(n, h):
    return any(hauteur(t) == h for t in formes_possibles(n))


def ex03():
    def carte(texte, panier, retour, attendu=None):
        if attendu is not None:
            exiger(panier == attendu, f"panier « {texte} » : calcul {panier}, prévu {attendu}")
        return {"texte": texte, "panier": panier, "retour": retour}
    # Facile : ce que compte chaque mesure (convention du cours). Un nœud seul : taille 1, hauteur 0,
    # profondeur de la racine 0, une feuille : on lit le panier sur ce cas.
    seul = T("x")
    nœuds_ou_aretes = {"taille": 0 if taille(seul) == 1 else 1, "hauteur": 0 if hauteur(seul) == 1 else 1,
                       "profondeur": 0 if profondeur(seul, "x") == 1 else 1, "feuilles": 0 if len(feuilles(seul)) == 1 else 1}
    F = [{"consigne": "Que compte chaque mesure, avec la convention du cours ?", "paniers": ["Des nœuds", "Des arêtes"],
          "cartes": [
              carte("La taille d'un arbre", nœuds_ou_aretes["taille"], "Un arbre réduit à un seul nœud a une taille 1 : qu'a-t-on compté ?", 0),
              carte("La hauteur d'un arbre", nœuds_ou_aretes["hauteur"], "Dans le cours, un nœud seul a une hauteur 0 : qu'a-t-on compté ?", 1),
              carte("La profondeur d'un nœud", nœuds_ou_aretes["profondeur"], "La racine est à la profondeur 0 : que compte-t-on entre la racine et un nœud ?", 1),
              carte("Le nombre de feuilles", nœuds_ou_aretes["feuilles"], "Une feuille est un nœud sans enfant."),
              carte("La taille du sous-arbre gauche", 0, "Un sous-arbre est un arbre : sa taille se mesure comme celle de tout arbre."),
          ],
          "aides": ["Pense à un arbre réduit à un seul nœud : que vaut chaque mesure ?"],
          "explication": "La taille et les feuilles comptent des nœuds ; la hauteur et la profondeur comptent des arêtes (un nœud seul : hauteur 0)."}]
    # Moyen : toujours vrai, ou seulement pour certaines formes. Vérifié sur toutes les formes de 1 à 6 nœuds.
    tous = [t for n in range(1, 7) for t in formes_possibles(n)]

    def toujours(p):
        return 0 if all(p(t) for t in tous) else 1
    M = [{"consigne": "Pour un arbre binaire non vide, ces phrases sont-elles toujours vraies ?", "paniers": ["Toujours vrai", "Pas toujours vrai"],
          "cartes": [
              carte("Une feuille n'a aucun enfant.", 0, "C'est la définition d'une feuille."),
              carte("Un nœud a au plus deux enfants.", toujours(lambda t: True), "Binaire veut dire deux : un enfant gauche, un enfant droit, ou moins.", 0),
              carte("Toutes les feuilles sont à la même profondeur.", toujours(lambda t: len({profondeur_n(t, f) for f in feuilles_n(t)}) == 1),
                    "Imagine une racine avec, à gauche, une feuille, et à droite, un nœud qui a lui-même un enfant.", 1),
              carte("Un arbre de taille 3 a une hauteur 1.", toujours(lambda t: taille(t) != 3 or hauteur(t) == 1),
                    "Dessine 3 nœuds les uns sous les autres : quelle hauteur ?", 1),
              carte("La hauteur est la profondeur du nœud le plus profond.", toujours(lambda t: hauteur(t) == max(profondeur_n(t, n) for n in t.noeuds())),
                    "Le plus long chemin depuis la racine finit sur le nœud le plus bas.", 0),
              carte("La racine a deux enfants.", toujours(lambda t: t.g is not None and t.d is not None),
                    "Un arbre peut-il n'avoir rien à droite de la racine ?", 1),
          ],
          "aides": ["Pour « pas toujours vrai », un seul arbre où la phrase est fausse suffit : essaie d'en dessiner un."],
          "explication": "Toujours : une feuille n'a pas d'enfant, un nœud en a au plus deux, la hauteur est la plus grande profondeur. Le reste dépend de la forme de l'arbre."}]
    C = [{"consigne": "Peut-on dessiner un arbre binaire qui a cette taille et cette hauteur (en arêtes) ?", "paniers": ["Possible", "Impossible"],
          "cartes": [
              carte("Taille 4, hauteur 3", 0 if possible(4, 3) else 1, "Place 4 nœuds les uns sous les autres : combien d'arêtes ?", 0),
              carte("Taille 3, hauteur 3", 0 if possible(3, 3) else 1, "Un chemin de 3 arêtes passe par combien de nœuds ?", 1),
              carte("Taille 7, hauteur 2", 0 if possible(7, 2) else 1, "Remplis complètement les étages 0, 1 et 2 : combien de nœuds ?", 0),
              carte("Taille 8, hauteur 2", 0 if possible(8, 2) else 1, "Combien de nœuds tiennent au plus sur les étages 0, 1 et 2 ?", 1),
              carte("Taille 5, hauteur 1", 0 if possible(5, 1) else 1, "Avec une hauteur 1, il y a la racine et au plus combien d'enfants ?", 1),
              carte("Taille 1, hauteur 0", 0 if possible(1, 0) else 1, "Un nœud seul : quelle hauteur, avec la convention du cours ?", 0),
          ],
          "aides": ["Avec une hauteur donnée, le plus petit arbre est un chemin ; le plus grand a tous ses étages pleins."],
          "explication": "Une hauteur h demande au moins h + 1 nœuds (un chemin). Les étages pleins en contiennent au plus 1 + 2 + 4… : 3 pour h = 1, 7 pour h = 2."}]
    return exercice(3, "paniers", "Ce que l'on compte",
                    "Savoir ce que compte chaque mesure d'un arbre binaire, et ce qui est vrai pour tous les arbres.",
                    ["donnees.arbre"], [(2, F), (4, M), (6, C)])


def feuilles_n(t):
    return [n for n in t.noeuds() if n.g is None and n.d is None]


def profondeur_n(t, cible, p=0):
    if t is None:
        return None
    if t is cible:
        return p
    a = profondeur_n(t.g, cible, p + 1)
    return a if a is not None else profondeur_n(t.d, cible, p + 1)


def ex04():
    i1 = arbre("i1", T(7, T(3, T(1)), T(12, T(9, None, T(10)), T(15))))
    i2 = arbre("i2", T("N", T("E", T("B"), T("H", T("G"))), T("T", T("P"))))
    i3 = arbre("i3", T(20, T(10, T(5), T(15, T(12))), T(30, None, T(40, T(35), T(45)))))
    i4 = arbre("i4", T("K", T("D", None, T("F", T("E"))), T("S", T("Q"), T("V", None, T("Y")))))
    i5 = arbre("i5", T(50, T(10, T(5)), T(75, T(60, None, T(65)), T(90, None, T(95, T(93))))))
    F = [
        intrus("Trois de ces nœuds sont des feuilles. Lequel est l'intrus ?", ["1", "10", "9", "15"], 2,
               lambda e: int(e) in feuilles(i1),
               (("Il a un enfant : ce n'est pas une feuille.", "Juste : 9 a un enfant droit, 10."),
                [("Il est à une autre profondeur que les autres.", "9 est à la profondeur 2, comme 1 et 15."),
                 ("Il est dans le sous-arbre gauche de la racine.", "9 est sous 12, à droite de la racine 7.")]),
               "9 a un enfant droit, 10. Les feuilles 1, 10 et 15 n'ont aucun enfant.",
               retours=["1 n'a aucun enfant : c'est bien une feuille.", "10 n'a aucun enfant : c'est bien une feuille.", "",
                        "15 n'a aucun enfant : c'est bien une feuille."], t=i1, ou="ex04 F1"),
        intrus("Trois de ces nœuds sont dans le sous-arbre gauche de la racine. Lequel est l'intrus ?", ["B", "G", "P", "H"], 2,
               lambda e: e in [n.v for n in i2.g.noeuds()],
               (("Il est dans le sous-arbre droit de la racine.", "Juste : P est sous T, l'enfant droit de N."),
                [("C'est une feuille, sans aucun enfant sous lui.", "B et G sont aussi des feuilles : ce n'est pas ce qui le distingue."),
                 ("Il est plus profond que les trois autres nœuds.", "P est à la profondeur 2, comme B et H.")]),
               "Le sous-arbre gauche de N part de E : E, B, H et G. P est sous T, à droite de N.",
               retours=["B est sous E, l'enfant gauche de N.", "G est sous H, lui-même sous E.", "", "H est un enfant de E, l'enfant gauche de N."],
               t=i2, ou="ex04 F2"),
    ]
    M = [
        intrus("Trois de ces nœuds sont à la même profondeur. Lequel est l'intrus ?", ["5", "40", "12", "15"], 2,
               lambda e: profondeur(i3, int(e)),
               (("Il est à la profondeur 3, les autres à la profondeur 2.", "Juste : 20, 10, 15, 12 font 3 arêtes."),
                [("Il est à la profondeur 2, les autres à la profondeur 3.", "Compte les arêtes depuis la racine 20 : 20 est à la profondeur 0."),
                 ("Il est à la profondeur 4, les autres à la profondeur 3.", "Compte les arêtes, pas les nœuds : la racine est à la profondeur 0."),
                 ("Il est à la profondeur 3, les autres à la profondeur 1.", "Les enfants de la racine, 10 et 30, sont à la profondeur 1 : les autres sont plus bas.")]),
               "5, 15 et 40 sont à 2 arêtes de la racine ; 12 est à 3 arêtes : 20, 10, 15, 12.",
               retours=["20, 10, 5 : 2 arêtes.", "20, 30, 40 : 2 arêtes.", "", "20, 10, 15 : 2 arêtes."], t=i3, ou="ex04 M1"),
        intrus("Trois de ces nœuds ont un seul enfant. Lequel est l'intrus ?", ["D", "F", "S", "V"], 2,
               lambda e: (i4.noeud(e).g is None) != (i4.noeud(e).d is None),
               (("Il a deux enfants.", "Juste : S a Q à gauche et V à droite."),
                [("Il n'a aucun enfant.", "S a des nœuds sous lui : ce n'est pas une feuille."),
                 ("C'est la racine.", "La racine est K, en haut.")]),
               "D (à droite F), F (à gauche E) et V (à droite Y) ont un seul enfant ; S en a deux, Q et V.",
               retours=["D a un seul enfant, F, à droite.", "F a un seul enfant, E, à gauche.", "", "V a un seul enfant, Y, à droite."],
               t=i4, ou="ex04 M2"),
    ]

    def taille_depuis(e):
        return taille(i5.noeud(int(e)))
    C = [
        intrus("Pour trois de ces nœuds, le sous-arbre qui part d'eux a 2 nœuds. Lequel est l'intrus ?", ["10", "60", "90", "95"], 2,
               taille_depuis,
               (("Le sous-arbre qui part de lui a 3 nœuds.", "Juste : 90, puis 95, puis 93 sous 95."),
                [("Le sous-arbre qui part de lui a 4 nœuds.", "Compte 90 lui-même, puis tous ses descendants, sans en oublier ni en ajouter."),
                 ("Il est le seul à n'avoir qu'un enfant.", "10, 60 et 95 n'ont aussi qu'un enfant : ce n'est pas la différence.")]),
               "Les sous-arbres de 10 (10, 5), de 60 (60, 65) et de 95 (95, 93) ont 2 nœuds ; celui de 90 en a 3 : son enfant 95 a lui-même un enfant.",
               retours=["10 et 5 : 2 nœuds.", "60 et 65 : 2 nœuds.", "", "95 et 93 : 2 nœuds."], t=i5, ou="ex04 C1"),
        intrus("Trois de ces arbres ont une hauteur 2. Lequel est l'intrus ?",
               ["Noeud(8, Noeud(4, Noeud(1)))", "Noeud(8, None, Noeud(4, Noeud(6)))", "Noeud(8, Noeud(4), Noeud(9))",
                "Noeud(8, Noeud(4), Noeud(9, None, Noeud(12)))"], 2,
               lambda e: hauteur(evaluer(e)),
               (("Sa hauteur est 1 : ses trois nœuds tiennent sur deux étages.", "Juste : 4 et 9 sont sur le même étage, sous 8."),
                [("Sa hauteur est 3 : il a un étage de plus que les autres.", "Dessine-le, puis compte les étages sous 8."),
                 ("Il a trois nœuds, quand les autres en ont quatre.", "Deux des autres arbres ont aussi trois nœuds : la taille ne fait pas la hauteur.")]),
               "Deux arbres sont des chemins de 3 nœuds (2 arêtes) ; un autre descend de 8 à 9, puis à 12. L'intrus a 4 et 9 sur le même étage : hauteur 1.",
               retours=["8, puis 4, puis 1 : 2 arêtes.", "8, puis 4 à droite, puis 6 à gauche de 4 : 2 arêtes.", "",
                        "8, puis 9, puis 12 : 2 arêtes."], ou="ex04 C2"),
    ]
    return exercice(4, "intrus", "L'intrus de l'arbre",
                    "Repérer les feuilles, la profondeur des nœuds et la taille ou la hauteur des sous-arbres.",
                    ["donnees.arbre"], [(3, F), (4, M), (5, C)])


def ex05():
    s1 = arbre("s1", T(7, T(2), T(9, T(8))))
    s2 = arbre("s2", T(6, None, T(4, None, T(3))))
    s3 = arbre("s3", T(10, T(4, None, T(6)), T(15)))
    c1 = NOEUD + "\na = Noeud(7, Noeud(2), Noeud(9, Noeud(8)))\nprint(a.droit.gauche.valeur)"
    c2 = NOEUD + "\nb = Noeud(6, None, Noeud(4, None, Noeud(3)))\nprint(b.gauche, b.droit.valeur)"
    c3 = NOEUD + "\nc = Noeud(10, Noeud(4, None, Noeud(6)), Noeud(15))\nprint(c.gauche.droit.valeur + c.valeur)"
    F = [
        sortie(c1, ("8", "Juste : a.droit est 9, et l'enfant gauche de 9 est 8."),
               [("2", "2 est l'enfant gauche de la racine. On part d'abord à droite."),
                ("9", "9 est a.droit : as-tu lu .gauche, après .droit ?"),
                ("7", "7 est la racine a ; on descend deux fois.")],
               ["Lis de gauche à droite : d'abord a, puis .droit, puis .gauche."], t=s1, ou="ex05 F1"),
        sortie(c2, ("None 4", "Juste : 6 n'a pas d'enfant gauche (None) ; son enfant droit est 4."),
               [("4 3", "Dans Noeud(6, None, …), quel argument est l'enfant gauche ?"),
                ("4 None", "print affiche dans l'ordre : d'abord b.gauche, puis b.droit.valeur."),
                ("0 4", "L'arbre vide s'écrit None, et print l'affiche tel quel : ce n'est pas 0.")],
               ["Dans Noeud(6, None, …), que vaut le deuxième argument ?"], t=s2, var="b", ou="ex05 F2"),
        sortie(c3, ("16", "Juste : 6 + 10."),
               [("14", "4 est c.gauche.valeur : l'expression descend plus loin."),
                ("25", "15 est c.droit.valeur ; on commence par c.gauche."),
                ("21", "c.valeur est la valeur de la racine c, pas celle de son enfant droit.")],
               ["Calcule d'abord c.gauche.droit.valeur, puis c.valeur."], t=s3, var="c", ou="ex05 F3"),
    ]
    m1 = NOEUD + '\ng = Noeud("B", None, Noeud("E", Noeud("H")))\na = Noeud("A", g, Noeud("C"))\nprint(a.gauche.droit.gauche.valeur)'
    m2 = NOEUD + "\nd = Noeud(12, Noeud(11))\na = Noeud(8, Noeud(3), d)\nprint(a.droit.valeur, a.droit.gauche.valeur)"
    m3 = NOEUD + "\na = Noeud(4, Noeud(9, Noeud(1)), Noeud(7))\nx = a.gauche\nprint(x.gauche.valeur, x.valeur)"
    M = [
        sortie(m1, ("H", "Juste : a.gauche est B, son enfant droit est E, et l'enfant gauche de E est H."),
               [("E", "E est a.gauche.droit : as-tu lu toute l'expression ?"),
                ("C", "C est l'enfant droit de A ; on part d'abord à gauche, vers g."),
                ("B", "B est a.gauche ; il reste deux étages à descendre.")],
               ["Dessine l'arbre : g est l'enfant gauche de A."], ou="ex05 M1"),
        sortie(m2, ("12 11", "Juste : a.droit est d, de valeur 12, et son enfant gauche est 11."),
               [("11 12", "print affiche dans l'ordre des arguments : d'abord a.droit.valeur."),
                ("3 12", "3 est l'enfant gauche de 8 ; on commence par a.droit."),
                ("12 None", "Dans Noeud(12, Noeud(11)), quelle place a Noeud(11) : gauche ou droite ?")],
               ["Que vaut a.droit ? Regarde la ligne qui crée a."], ou="ex05 M2"),
        sortie(m3, ("1 9", "Juste : x est le nœud 9 ; x.gauche est 1."),
               [("9 4", "x n'est pas a : x = a.gauche. Quel nœud est-ce ?"),
                ("1 4", "x.valeur est la valeur de x, c'est-à-dire de a.gauche."),
                ("7 9", "7 est a.droit ; x part de a.gauche.")],
               ["Après x = a.gauche, x désigne le nœud 9."], ou="ex05 M3"),
    ]
    cons = "Qu'affiche ce programme ? ArbreBinaire est l'autre nom de la classe Noeud."
    k1 = ARBRE_BINAIRE + '\na = ArbreBinaire("M", ArbreBinaire("D"))\na.droit = ArbreBinaire("S", ArbreBinaire("P"))\nprint(a.droit.gauche.valeur)'
    k2 = NOEUD + "\na = Noeud(5, Noeud(2), Noeud(8, Noeud(6)))\na.gauche.droit = Noeud(3)\nprint([a.gauche.droit.valeur, a.droit.gauche.valeur])"
    k3 = NOEUD + "\na = Noeud(1, Noeud(2, None, Noeud(3)))\nprint(a.gauche.droit.droit)"
    C = [
        sortie_tapee(k1, "P", "La ligne 7 donne à M un enfant droit, S, qui a lui-même un enfant gauche, P.",
                     ["Avant la ligne 7, M n'a pas d'enfant droit. Que lui donne cette ligne ?"], consigne=cons, ou="ex05 C1"),
        sortie_tapee(k2, "[3, 6]", "La ligne 7 donne à 2 un enfant droit, 3. L'enfant gauche de 8 est 6. La liste affichée est donc [3, 6].",
                     ["La ligne 7 change l'arbre : dessine-le après elle."], ou="ex05 C2"),
        sortie_tapee(k3, "None", "a.gauche est 2, a.gauche.droit est 3, une feuille : son enfant droit est l'arbre vide, None.",
                     ["3 est une feuille. Que vaut son enfant droit ?"], ou="ex05 C3"),
    ]
    return exercice(5, "sortie", "Suivre les flèches",
                    "Lire un arbre écrit avec la classe Noeud : avancer avec .gauche et .droit, lire .valeur.",
                    ["donnees.arbre", "prog.poo.attribut"], [(3, F), (5, M), (6, C)])


def ex06():
    F = [{"consigne": "Retrouve les paires : une écriture Python et ce qu'elle désigne (a est un arbre non vide).",
          "paires": [["None", "l'arbre vide"], ["Noeud(4)", "une feuille"], ["a.valeur", "la valeur de la racine"],
                     ["a.gauche", "le sous-arbre gauche"]],
          "explication": "None est l'arbre vide ; Noeud(4) est un nœud sans enfant, une feuille ; a.valeur est la valeur de la racine de a ; a.gauche, son sous-arbre gauche."}]
    M = [{"consigne": "Retrouve les paires : une expression sur un arbre a, et ce qu'elle donne.",
          "paires": [["a.gauche is None", "vrai s'il n'y a pas d'enfant gauche"], ["a.droit is None", "vrai s'il n'y a pas d'enfant droit"],
                     ["a.gauche.valeur", "la valeur de l'enfant gauche"], ["a.droit.valeur", "la valeur de l'enfant droit"],
                     ["a is None", "vrai si l'arbre est vide"]],
          "explication": "On compare à None avec is. On ne lit a.gauche.valeur que si a.gauche n'est pas None : sinon, Python s'arrête sur une erreur."}]
    paires_c = [["Noeud(1)", None], ["None", None], ["Noeud(1, Noeud(2), Noeud(3))", None], ["Noeud(1, Noeud(2, Noeud(3)))", None],
                ["Noeud(1, None, Noeud(2))", None]]
    for p in paires_c:
        t = evaluer(p[0]) if p[0] != "None" else None
        p[1] = f"taille {taille(t)}, hauteur {str(hauteur(t)).replace('-', chr(0x2212))}"
    exiger(len({p[1] for p in paires_c}) == len(paires_c), "ex06 C : deux cartes identiques")
    C = [{"consigne": "Retrouve les paires : un arbre écrit en Python, et sa taille et sa hauteur (en arêtes).",
          "paires": paires_c,
          "explication": "Un nœud seul : taille 1, hauteur 0 ; l'arbre vide : taille 0, hauteur " + chr(0x2212) + "1. Trois nœuds en chemin font 2 arêtes, mais côte à côte sous la racine, 1 seule."}]
    return exercice(6, "memo", "Du Python au dessin",
                    "Relier une écriture Python d'un arbre à ce qu'elle désigne : arbre vide, feuille, sous-arbre, test, mesures.",
                    ["donnees.arbre", "prog.poo.attribut"], [(3, F), (4, M), (5, C)])


def ex07():
    p1 = arbre("p1", T(6, None, T(9, T(4), T(11))))
    p2 = arbre("p2", T("D", T("B", T("A")), T("E")))
    p3 = arbre("p3", T(20, T(12, None, T(15, T(14))), T(25, None, T(30))))
    p4 = arbre("p4", T("K", T("F", T("C"), T("H"))))
    p5 = arbre("p5", T(30, T(10, T(5), T(20, T(15), T(25))), T(40, None, T(50, T(45)))))
    p6 = arbre("p6", T("V", T("O", None, T("S")), T("Y", T("W"))))
    but = "Construire l'arbre dessiné."
    F = [
        completer(but, classe() + ["a = Noeud(6, {0}, Noeud(9, {1}, Noeud(11)))", "print(a.droit.gauche.valeur, a.gauche)"],
                  [("None", ["0", "Noeud(4)"]), ("Noeud(4)", ["None", "4"])],
                  "6 n'a pas d'enfant gauche : None. 4 est l'enfant gauche de 9 : Noeud(4), un nœud, pas le nombre 4.",
                  ["L'arbre vide ne s'écrit pas 0 : comment s'écrit-il en Python ?"], t=p1, ou="ex07 F1"),
        completer(but, classe() + ['a = Noeud("D", {0}, Noeud("E"))', "print(a.gauche.gauche.valeur)"],
                  [('Noeud("B", Noeud("A"))', ['Noeud("B", None, Noeud("A"))', 'Noeud("A", Noeud("B"))'])],
                  "Le sous-arbre gauche de D part de B, qui a un seul enfant, à gauche : A. On l'écrit Noeud(\"B\", Noeud(\"A\")).",
                  ["Dans Noeud(valeur, gauche, droit), le deuxième argument est l'enfant gauche."], t=p2, ou="ex07 F2"),
    ]
    M = [
        completer(but, classe() + ["g = Noeud(12, {0}, Noeud(15, {1}))", "a = Noeud(20, g, {2})",
                                   "print(a.gauche.droit.gauche.valeur)", "print(a.droit.droit.valeur, a.gauche.gauche)"],
                  [("None", ["Noeud(14)", "Noeud(15)"]), ("Noeud(14)", ["None", "14"]),
                   ("Noeud(25, None, Noeud(30))", ["Noeud(25, Noeud(30))", "Noeud(30, Noeud(25))"])],
                  "12 n'a rien à gauche (None) ; 14 est l'enfant gauche de 15 ; 25 n'a qu'un enfant, 30, à droite. Un enfant est toujours un nœud : Noeud(14), pas 14.",
                  ["Construis de bas en haut : g est le sous-arbre gauche de 20."], t=p3, ou="ex07 M1"),
        completer(but, classe() + ['a = Noeud("K", {0}, {1})', "print(a.gauche.gauche.valeur, a.gauche.droit.valeur)", "print(a.droit)"],
                  [('Noeud("F", Noeud("C"), Noeud("H"))', ['Noeud("F", Noeud("H"), Noeud("C"))', 'Noeud("F", Noeud("C", Noeud("H")))']),
                   ("None", ['Noeud("F")'])],
                  "K n'a qu'un enfant, à gauche : F, qui a C à gauche et H à droite. Rien à droite de K : None.",
                  ["Le côté droit de K est vide : que met-on en troisième argument ?"], t=p4, ou="ex07 M2"),
    ]
    cons_ab = "Construire l'arbre dessiné avec ArbreBinaire, l'autre nom de la classe Noeud."
    C = [
        completer(cons_ab, classe("ArbreBinaire") + ["x = ArbreBinaire(20, {0}, ArbreBinaire(25))", "y = ArbreBinaire(50, ArbreBinaire(45))",
                                                     "a = ArbreBinaire(30, ArbreBinaire(10, {1}, x), {2})",
                                                     "print(a.gauche.gauche.valeur, x.gauche.valeur)", "print(a.droit.droit.valeur)"],
                  [("ArbreBinaire(15)", ["None", "15"]), ("ArbreBinaire(5)", ["None", "ArbreBinaire(10)"]),
                   ("ArbreBinaire(40, None, y)", ["y", "ArbreBinaire(40, y)"])],
                  "x est le sous-arbre de 20 (15 et 25), y celui de 50. 40 n'a rien à gauche et y à droite : ArbreBinaire(40, None, y).",
                  ["Repère sur le dessin quels nœuds sont x et y.", "40 a un seul enfant : de quel côté ?"], t=p5, ou="ex07 C1"),
        completer(but, classe() + ['a = Noeud("V", {0}, {1})', "print(a.gauche.droit.valeur, a.droit.gauche.valeur)"],
                  [('Noeud("O", None, Noeud("S"))', ['Noeud("O", Noeud("S"))', 'Noeud("S", Noeud("O"))']),
                   ('Noeud("Y", Noeud("W"))', ['Noeud("Y", None, Noeud("W"))', 'Noeud("W", None, Noeud("Y"))'])],
                  "O a un seul enfant, à droite : il faut None avant. Y a un seul enfant, à gauche : il suffit de le donner.",
                  ["Un enfant seul à droite demande None à sa gauche."], t=p6, ou="ex07 C2"),
    ]
    return exercice(7, "completer", "Le code du dessin",
                    "Écrire en Python, avec Noeud et None, l'arbre binaire d'un dessin.",
                    ["donnees.arbre", "prog.poo"], [(3, F), (5, M), (6, C)])


def ex08():
    def paires_chemin(exprs, cible):
        out = []
        for e in exprs:
            t = evaluer(e)
            c = chemin(t, cible)
            out.append([e, f"vers {cible} : " + ", ".join(c)])
        exiger(len({p[1] for p in out}) == len(out), "ex08 : deux descriptions identiques")
        return out

    def paires_feuilles(exprs):
        out = []
        for e in exprs:
            f = feuilles(evaluer(e))
            out.append([e, "une seule feuille : " + str(f[0]) if len(f) == 1 else "feuilles : " + " et ".join(map(str, f))])
        exiger(len({p[1] for p in out}) == len(out), "ex08 : deux descriptions identiques")
        return out
    F_paires = [["Noeud(8)", "une feuille, de valeur 8"], ["Noeud(8, Noeud(3))", "8 et, à gauche, 3"],
                ["Noeud(8, None, Noeud(3))", "8 et, à droite, 3"], ["Noeud(3, Noeud(8))", "3 et, à gauche, 8"]]
    for e, d in F_paires:  # contrôle par exécution
        t = evaluer(e)
        attendu = ("une feuille, de valeur 8" if t.g is None and t.d is None else
                   f"{t.v} et, à {'gauche' if t.g else 'droite'}, {(t.g or t.d).v}")
        exiger(attendu == d, f"ex08 F : {e} -> {attendu}, écrit {d}")
    F = [{"consigne": "Relie chaque arbre écrit en Python à sa description.", "code_gauche": True, "paires": F_paires,
          "aides": ["Noeud(valeur, gauche, droit) : la valeur, puis l'enfant gauche, puis l'enfant droit."],
          "explication": "Le deuxième argument est l'enfant gauche, le troisième l'enfant droit. Pour un enfant seul à droite, on écrit None à gauche."}]
    M = [{"consigne": "Relie chaque arbre au chemin qui mène de la racine au nœud 3.", "code_gauche": True,
          "paires": paires_chemin(["Noeud(1, Noeud(2), Noeud(3))", "Noeud(1, Noeud(2, Noeud(3)))",
                                   "Noeud(1, None, Noeud(2, Noeud(3)))", "Noeud(1, Noeud(2, None, Noeud(3)))"], 3),
          "aides": ["Écris chaque arbre en dessin : où se trouve 3 ?"],
          "explication": "On lit chaque Noeud de l'extérieur vers l'intérieur : la place d'un argument dit le côté, gauche ou droite."}]
    C = [{"consigne": "Relie chaque arbre à ses feuilles, de gauche à droite.", "code_gauche": True,
          "paires": paires_feuilles(["Noeud(5, Noeud(2), Noeud(9, Noeud(4)))", "Noeud(5, Noeud(2, Noeud(4)), Noeud(9))",
                                     "Noeud(9, Noeud(4, Noeud(2), Noeud(5)))", "Noeud(4, None, Noeud(2, Noeud(5, None, Noeud(9))))"]),
          "aides": ["Une feuille s'écrit avec sa valeur seule, comme Noeud(2) : cherche-les dans chaque écriture."],
          "explication": "Une feuille s'écrit avec sa valeur seule, comme Noeud(2). Un nœud qui a un enfant, même un seul, n'est pas une feuille."}]
    return exercice(8, "associer", "Phrase et code",
                    "Passer d'un arbre écrit avec Noeud à sa description : côtés, chemins, feuilles.",
                    ["donnees.arbre", "prog.poo"], [(3, F), (4, M), (6, C)])


def ex09():
    e1 = arbre("e1", T(4, None, T(6, T(5), T(8, T(7)))))
    e2 = arbre("e2", T(3, T(1), T(4)))
    e4 = arbre("e4", T(10, None, T(14, T(12))))
    e6 = arbre("e6", T(6, T(2, T(1), T(4, T(3))), T(9)))
    cl = classe()
    F = [
        erreur("Afficher la valeur de l'enfant droit de la racine : 6.",
               cl + ["d = Noeud(6, Noeud(5), Noeud(8, Noeud(7)))", "a = Noeud(4, None, d)", "print(a.gauche.valeur)"], 7,
               "print(a.droit.valeur)", ["print(a.droit)", "print(a.valeur.droit)"],
               "4 n'a pas d'enfant gauche : a.gauche vaut None, et None n'a pas de valeur. L'enfant droit se lit avec a.droit.valeur.",
               ["NoneType est le type de None : quel sous-arbre est vide ?"], t=e1, ou="ex09 F1"),
        erreur("Créer 3 avec deux enfants, 1 à gauche et 4 à droite, puis afficher l'enfant droit : 4.",
               cl + ["a = Noeud(3, Noeud(1), Noeud(4), None)", "print(a.droit.valeur)"], 5,
               "a = Noeud(3, Noeud(1), Noeud(4))", ["a = Noeud(3, Noeud(1, Noeud(4)))", "a = Noeud(3, Noeud(4), Noeud(1))"],
               "Noeud prend au plus trois arguments : la valeur, l'enfant gauche, l'enfant droit. Il n'y a rien à ajouter pour dire « fini ».",
               ["Le message compte self en plus. À la ligne 6, combien d'arguments reçoit Noeud(…) ?"], t=e2, ou="ex09 F2"),
    ]
    M = [
        erreur("Construire l'arbre dessiné, puis afficher 12.",
               cl + ["a = Noeud(10, Noeud(14, Noeud(12)))", "print(a.droit.gauche.valeur)"], 5,
               "a = Noeud(10, None, Noeud(14, Noeud(12)))", ["a = Noeud(10, Noeud(12), Noeud(14))", "a = Noeud(10, None, Noeud(14, None, Noeud(12)))"],
               "Sans None, 14 devient l'enfant gauche de 10. Pour un enfant seul à droite, on écrit None à sa gauche.",
               ["Sur le dessin, de quel côté de 10 est 14 ? Et dans le code ?"], t=e4, ou="ex09 M1"),
        erreur("Ajouter 1 comme enfant gauche de 3, puis afficher 3 et 1.",
               cl + ["a = Noeud(5, Noeud(3), Noeud(8))", "a.gauche = Noeud(1)", "print(a.gauche.valeur, a.gauche.gauche.valeur)"], 6,
               "a.gauche.gauche = Noeud(1)", ["a.gauche.droit = Noeud(1)", "a.gauche = Noeud(1, Noeud(3))"],
               "a.gauche est le nœud 3 : son enfant gauche s'écrit a.gauche.gauche. Écrire a.gauche = … remplace 3 par 1.",
               ["Après la ligne 7, que vaut a.gauche ?"], ou="ex09 M2"),
        erreur("Afficher les valeurs des deux enfants de la racine : 2 9.",
               cl + ["g = Noeud(2, Noeud(1), Noeud(4, Noeud(3)))", "a = Noeud(6, g, Noeud(9))", "print(a.gauche.valeur, a.gauche.droit.valeur)"], 7,
               "print(a.gauche.valeur, a.droit.valeur)", ["print(a.gauche.valeur, a.droit.droit.valeur)", "print(a.valeur, a.droit.valeur)"],
               "a.gauche.droit est un petit-enfant, 4 ; l'enfant droit de la racine est a.droit.",
               ["Le programme affiche 2 4 : quel chemin mène à 4 ?"], t=e6, ou="ex09 M3"),
    ]
    ab = classe("ArbreBinaire")
    C = [
        erreur("Donner à R un enfant droit S, qui a un enfant gauche X, puis afficher X. (ArbreBinaire : l'autre nom de Noeud.)",
               ab + ['a = ArbreBinaire("R", ArbreBinaire("L"))', 'a.droit.gauche = ArbreBinaire("X")', "print(a.droit.gauche.valeur)"], 6,
               'a.droit = ArbreBinaire("S", ArbreBinaire("X"))', ['a.droit = ArbreBinaire("X", ArbreBinaire("S"))', 'a.gauche.gauche = ArbreBinaire("X")'],
               "R n'a pas encore d'enfant droit : a.droit vaut None. Il faut d'abord créer S, avec X à sa gauche.",
               ["Avant la ligne 7, que vaut a.droit ?"], ou="ex09 C1"),
        erreur("Afficher vide si la racine n'a pas d'enfant droit, sinon la valeur de cet enfant.",
               ab + ["a = ArbreBinaire(3, ArbreBinaire(1))", "if a.droit.valeur is None:", '    print("vide")', "else:", "    print(a.droit.valeur)"], 6,
               "if a.droit is None:", ["if a.droit.valeur == 0:", "if a.gauche is None:"],
               "On teste le sous-arbre lui-même : a.droit is None. Lire a.droit.valeur sur un arbre vide arrête le programme.",
               ["Peut-on lire la valeur d'un arbre vide ?"], ou="ex09 C2"),
        erreur("Remplacer l'enfant droit de 7 par une feuille 6, puis afficher 7 et 6.",
               ab + ["a = ArbreBinaire(7, ArbreBinaire(5), ArbreBinaire(9))", "a = ArbreBinaire(6)", "print(a.valeur, a.droit.valeur)"], 6,
               "a.droit = ArbreBinaire(6)", ["a.valeur = 6", "a.droit.valeur = ArbreBinaire(6)"],
               "a = ArbreBinaire(6) remplace tout l'arbre par une feuille. On change seulement le sous-arbre droit : a.droit = ….",
               ["Après la ligne 7, que reste-t-il de l'arbre de racine 7 ?"], ou="ex09 C3"),
    ]
    return exercice(9, "erreur", "Le nœud qui manque",
                    "Lire le message d'erreur d'un programme sur un arbre, trouver la ligne fausse et la corriger.",
                    ["donnees.arbre", "prog.poo", "prog.debogage"], [(3, F), (4, M), (6, C)])


def ex10():
    r1 = arbre("r1", T(9, T(5, T(3, None, T(4)), T(7)), T(12)))
    r2 = arbre("r2", T(2, T(1), T(6, T(4), T(8, T(7), T(11, T(10))))))
    r3 = arbre("r3", T(10, T(6, T(2, T(1), T(3)), T(7)), T(15)))
    cl = NOEUD
    f = (cl + "\ng = Noeud(5, Noeud(3, None, Noeud(4)), Noeud(7))\na = Noeud(9, g, Noeud(12))\nv = a.valeur\n"
         "while a.gauche is not None:\n    a = a.gauche\n    v = a.valeur")
    m = (cl + "\ne = Noeud(8, Noeud(7), Noeud(11, Noeud(10)))\na = Noeud(2, Noeud(1), Noeud(6, Noeud(4), e))\nv, p = a.valeur, 0\n"
         "while a.droit is not None:\n    a = a.droit\n    v = a.valeur\n    p = p + 1")
    c = (cl + "\ng = Noeud(6, Noeud(2, Noeud(1), Noeud(3)), Noeud(7))\na = Noeud(10, g, Noeud(15))\ns, n = 0, 0\n"
         "while a is not None:\n    s = s + a.valeur\n    n = n + 1\n    a = a.gauche")
    F = [trace(f, ["v"], [[0, 0]], "La boucle descend toujours à gauche : 9, 5, puis 3. 3 n'a pas d'enfant gauche, la boucle s'arrête, même si 4 est sous 3.",
               ["À chaque tour, a devient son enfant gauche : quel est l'enfant gauche de 9 ?"], t=r1, ou="ex10 F")]
    M = [trace(m, ["v", "p"], [[0, 0], [0, 1]], "La boucle descend à droite tant qu'il y a un enfant droit : 6, 8, 11. 11 n'a pas d'enfant droit : p vaut 3, la profondeur de 11.",
               ["p augmente de 1 à chaque étage descendu."], t=r2, ou="ex10 M")]
    C = [trace(c, ["s", "n"], [[0, 0], [0, 1]], "La boucle s'arrête quand a vaut None, un étage sous la dernière feuille : 4 nœuds additionnés (10, 6, 2, 1), alors que 1 est à la profondeur 3.",
               ["La condition est a is not None : la boucle traite aussi le dernier nœud, 1."], t=r3, ou="ex10 C",
               consigne="Remplis le tableau : la valeur de s et de n avant la boucle, puis à la fin de chaque tour.")]
    return exercice(10, "trace", "Toujours plus bas",
                    "Suivre une boucle qui descend dans un arbre, nœud après nœud, jusqu'en bas.",
                    ["donnees.arbre", "algo.arbre", "prog.boucle.non-bornee"], [(3, F), (4, M), (5, C)])


TEXTES = {"titre", "objectif", "texte", "consigne", "explication", "aides", "retours", "but", "retour", "pourquoi"}
NBSP = chr(0xA0)


def insecables(o, cle=None, code=False):
    """Typographie : une espace insécable avant « ? », « : », « ! » et « ; » dans les textes lus (jamais dans le code)."""
    if isinstance(o, str):
        if code:
            return o
        for signe in "?:!;":
            o = o.replace(" " + signe, NBSP + signe)
        return o
    if isinstance(o, list):
        if cle == "paires":  # à gauche du code (ou un mot), à droite un texte
            return [[p[0], insecables(p[1])] for p in o]
        return [insecables(x, cle, code) for x in o]
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k == "cartes":
                out[k] = [dict(c, texte=c["texte"] if o.get("code_cartes") else insecables(c["texte"]),
                               **({"retour": insecables(c["retour"])} if "retour" in c else {})) for c in v]
            elif k == "paires":
                out[k] = insecables(v, "paires")
            elif k in TEXTES or k in ("niveaux", "items", "exercices", "options") and cle == "pourquoi":
                out[k] = insecables(v, k)
            elif k in ("niveaux", "items", "exercices"):
                out[k] = insecables(v, k, code)
            else:
                out[k] = v if k not in ("pourquoi",) else insecables(v, "pourquoi")
        return out
    return o


def banque():
    return {
        "$schema": "./exercice.schema.json",
        "theme": {"id": "nsi2-arbres", "titre": "Arbres", "nature": "chapitre", "niveaux": ["nsi-tle"], "langage": "python",
                  "programme": ["nsi-tle-2019.structures-de-donnees.arbres", "nsi-tle-2019.algorithmique.arbres-binaires"],
                  "notions": ["donnees.arbre", "donnees.arbre.abr", "algo.arbre"]},
        "exercices": [insecables(e) for e in (ex01(), ex02(), ex03(), ex04(), ex05(), ex06(), ex07(), ex08(), ex09(), ex10())],
    }


def main():
    b = banque()
    for e in ECHECS:
        print("ÉCHEC", e)
    n = sum(len(nv["items"]) for ex in b["exercices"] for nv in ex["niveaux"])
    for ex in b["exercices"]:
        for nv in ex["niveaux"]:
            for it in nv["items"]:
                for cle in ("code", "lignes", "elements", "paires", "corrections"):
                    v = it.get(cle)
                    txt = v if isinstance(v, str) else "\n".join(x if isinstance(x, str) else "\n".join(x) for x in (v or []))
                    for l in txt.split("\n"):
                        if len(l) > 50:
                            print(f"  ligne de {len(l)} caractères ({ex['id']}, {cle}) : {l}")
    print(f"{len(b['exercices'])} exercices, {n} questions, {len(FORMES)} formes d'arbres différentes, {len(ECHECS)} échec(s)")
    if "--ecrire" in sys.argv and not ECHECS:
        with open(SORTIE, "w", encoding="utf-8") as fh:
            json.dump(b, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("écrit :", os.path.relpath(SORTIE, RACINE))
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
