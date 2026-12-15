#!/usr/bin/env python3
"""Banque du Calendrier « Arbres » (nsi2-arbres) : le script qui la fabrique et calcule ses réponses (T403, T420).

Usage (depuis la racine du dépôt, avec Python 3.13, celui du contrôle) :
  python3 -I calendrier/exercices/outils/nsi2-arbres.py            contrôle seulement
  python3 -I calendrier/exercices/outils/nsi2-arbres.py --ecrire   écrit calendrier/exercices/nsi2-arbres.json

Pourquoi un script, et pas seulement le JSON : le contrôle commun (scripts/calendrier_exercices.py)
exécute les programmes, mais il ne sait pas qu'un arbre est dessiné (champ « arbre ») ni ce que
disent les phrases sur ce dessin. Ici, chaque arbre est écrit UNE fois (classe T) ; on en tire :
  - le dessin de la page (champ « arbre ») ;
  - la vérification que le code Python construit bien l'arbre dessiné (exécution réelle) ;
  - toute réponse qui se calcule : taille, hauteur (en arêtes, arbre vide : -1), profondeur, feuilles,
    parcours (préfixe, infixe, suffixe, en largeur), place d'une clé insérée dans un ABR, vrai ou faux
    d'une affirmation, nombre à trouver, sortie d'un programme, message d'erreur réel (Python 3.13,
    préambule + code, comme le contrôle et la page), tableau de trace (le traceur du contrôle).
Chaque réponse attendue écrite à la main est comparée au calcul : un écart arrête le script. Les nombres,
chemins et côtés écrits dans les explications sont, autant que possible, produits par le calcul (f-strings).

Le format T408 (calendrier/exercices/LISEZMOI.md, « Le préambule ») : la classe Noeud est le préambule de
l'exercice (replié au-dessus du code) ; une question en ArbreBinaire écrit le sien ; une question sans
programme n'en a pas. Le code et les lignes commencent après la classe ; un texte qui cite une ligne cite
le numéro affiché, préambule compris (fonction num).

Contrôles propres à cette banque, en plus du contrôle commun :
  - une forme d'arbre n'est dessinée qu'une fois dans la banque (sauf le même arbre repris dans un niveau) ;
  - 9 nœuds au plus et des étiquettes de 2 caractères au plus par arbre dessiné (lisible à 320 px) ;
  - les lignes de code : 28 caractères de préférence (signalé au-delà), jamais plus de 28 dans un bloc
    indenté (une coupure y gênerait la lecture), jamais plus de 32 ailleurs ;
  - la bonne option ne se repère pas à sa forme (longueur, point final) ; sa place tourne ;
  - R-C1 (Critique T405) : une explication, un coup de pouce ou un retour d'une question ne contient
    aucun des « secrets » d'une question suivante du même niveau (le moteur montre l'explication après
    chaque réponse) ;
  - R-C2 (Critique T405) : la durée affichée de chaque niveau est calculée par le barème ci-dessous,
    multipliée par 1,5 (C24) : elle ne dépasse pas le haut de la fourchette du niveau (LISEZMOI des banques)
    de plus d'une demi-minute, et c'est elle qui est affichée, même sous la fourchette (D13) ;
  - un retour par réponse (« retours_par_reponse ») n'est jamais la bonne réponse et toujours une question.

Convention (CLAUDE.md, « Arbres ») : classe Noeud(valeur, gauche, droit), arbre vide None, hauteur en
arêtes (arbre vide : -1, un nœud seul : 0) ; ArbreBinaire, l'autre nom de la classe, alterne avec Noeud.
Vocabulaire du TD des arbres : « enfant » (pas « fils »), « sous-arbre gauche », « clé » dans un ABR.
"""
import json
import math
import os
import re
import sys
from collections import deque

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
import calendrier_exercices as CE  # noqa: E402  (le contrôle commun : mêmes exécutions, même traceur)

SORTIE = os.path.join(RACINE, "calendrier", "exercices", "nsi2-arbres.json")
ECHECS = []
AVIS = []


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


def prefixe(t):
    return [] if t is None else [t.v] + prefixe(t.g) + prefixe(t.d)


def infixe(t):
    return [] if t is None else infixe(t.g) + [t.v] + infixe(t.d)


def suffixe(t):
    return [] if t is None else suffixe(t.g) + suffixe(t.d) + [t.v]


def largeur(t):
    out, f = [], deque([t])
    while f:
        n = f.popleft()
        out.append(n.v)
        f.extend(x for x in (n.g, n.d) if x)
    return out


def suite(lst):
    return " ".join(map(str, lst))


def est_abr(t, lo=None, hi=None):
    if t is None:
        return True
    if (lo is not None and t.v <= lo) or (hi is not None and t.v >= hi):
        return False
    return est_abr(t.g, lo, t.v) and est_abr(t.d, t.v, hi)


def chemin_abr(t, v):
    """Les clés comparées en cherchant v dans l'ABR t (jusqu'à v, ou jusqu'au dernier nœud avant le vide)."""
    out, n = [], t
    while n is not None:
        out.append(n.v)
        if v == n.v:
            break
        n = n.g if v < n.v else n.d
    return out


def place_abr(t, v):
    """Où l'insertion de v dans l'ABR t met la nouvelle feuille : (parent, côté, profondeur)."""
    n, p = t, 0
    while True:
        exiger(v != n.v, f"clé {v} déjà dans l'ABR")
        cote = "gauche" if v < n.v else "droit"
        s = n.g if v < n.v else n.d
        p += 1
        if s is None:
            return n.v, cote, p
        n = s


def et(lst):
    """« 6, 11 et 17 »."""
    lst = [str(x) for x in lst]
    return lst[0] if len(lst) == 1 else ", ".join(lst[:-1]) + " et " + lst[-1]


def nb(n):
    """Un nombre écrit comme dans le texte (le signe moins typographique)."""
    return str(n).replace("-", chr(0x2212))


# ------------------------------------------------------------------ le préambule et l'exécution (format T408)

NOEUD = "\n".join(["class Noeud:", "    def __init__(self, valeur, g=None, d=None):",
                   "        self.valeur = valeur", "        self.gauche = g", "        self.droit = d"])
ARBRE_BINAIRE = NOEUD.replace("class Noeud:", "class ArbreBinaire:")
PRE_NOEUD = {"titre": "la classe Noeud", "code": NOEUD}
PRE_AB = {"titre": "la classe ArbreBinaire", "code": ARBRE_BINAIRE}
AUTRE_NOM = "ArbreBinaire est l'autre nom de la classe Noeud."


def code_de(pre):
    return pre["code"] if pre else None


def num(pre, i):
    """Le numéro affiché de la ligne d'indice i du code (le préambule est numéroté avant lui)."""
    return CE.lignes_pre(code_de(pre)) + i + 1


def executer(code, pre=None):
    return CE.executer_python(CE.programme(code_de(pre), code))


SUITE_LISTE = ("\ndef _s(n):\n    return None if n is None else [n.valeur, _s(n.gauche), _s(n.droit)]\n"
               "import json as _j\nprint(_j.dumps(_s({var})))")


def construit(code, t, var="a", pre=PRE_NOEUD):
    """Le code construit-il bien l'arbre t dans la variable var ?"""
    out, err = CE.executer_python(CE.programme(code_de(pre), code), SUITE_LISTE.format(var=var))
    if err:
        return exiger(False, f"le code ne s'exécute pas : {err}\n{code}")
    derniere = out.splitlines()[-1]
    return exiger(json.loads(derniere) == t.liste(), f"le code ne construit pas l'arbre dessiné : {derniere} au lieu de {t.liste()}\n{code}")


# les formes déjà prises : forme -> nom de l'arbre (un même arbre peut servir plusieurs fois dans un niveau)
FORMES = {}


def arbre(nom, t):
    f = t.forme()
    if f in FORMES and FORMES[f][0] != nom:
        exiger(False, f"forme d'arbre déjà prise : {nom} a la forme de {FORMES[f][0]} ({f})")
    FORMES.setdefault(f, (nom, t))
    exiger(taille(t) <= 9, f"{nom} : {taille(t)} nœuds (9 au plus, lisible à 320 px)")
    exiger(all(len(str(n.v)) <= 2 for n in t.noeuds()), f"{nom} : une étiquette de plus de 2 caractères")
    return t


# ------------------------------------------------------------------ places et formes des propositions

ROTATION = {"n": 0}


def place():
    """Une place pour la bonne proposition, qui tourne (0, 2, 1, 3, 1, 0, 3, 2…)."""
    suite_ = [0, 2, 1, 3, 1, 0, 3, 2, 2, 1, 0, 3]
    k = suite_[ROTATION["n"] % len(suite_)]
    ROTATION["n"] += 1
    return k


def ranger(bonne, autres, k):
    """La liste avec « bonne » à la place k (k borné à la longueur)."""
    k = min(k, len(autres))
    return autres[:k] + [bonne] + autres[k:], k


def forme_ok(options, bonne, ou):
    """La bonne option ne se repère pas à sa forme (règle 22) : ni nettement la plus longue (10 %),
    ni nettement la plus courte, ni seule avec (ou sans) un point final, ni seule avec (ou sans) None ou Noeud(."""
    lb = len(options[bonne])
    autres = [len(o) for i, o in enumerate(options) if i != bonne]
    if autres and lb >= 1.10 * max(autres) and lb - max(autres) >= 3:
        exiger(False, f"{ou} : la bonne option est nettement la plus longue ({lb} contre {max(autres)})")
    if autres and len(options) >= 3 and lb <= 0.9 * min(autres) and min(autres) - lb >= 3:
        exiger(False, f"{ou} : la bonne option est nettement la plus courte ({lb} contre {min(autres)})")
    # l'option « à part » : les autres se ressemblent toutes (même signature) et la bonne seule diffère
    def signe(o):
        return (o.rstrip().endswith("."), "None" in o, "Noeud(" in o or "ArbreBinaire(" in o)
    autres_s = {signe(o) for i, o in enumerate(options) if i != bonne}
    if len(options) >= 3 and len(autres_s) == 1 and signe(options[bonne]) not in autres_s:
        exiger(False, f"{ou} : la bonne option est à part (point final, None ou Noeud) : {options[bonne]}")


# ------------------------------------------------------------------ la longueur des lignes de code

def lignes_ok(code, ou):
    for l in code.split("\n"):
        n = len(l)
        if n > 28 and l.startswith(" "):
            exiger(False, f"{ou} : ligne indentée de {n} caractères (28 au plus : sa coupure gênerait le bloc) : {l}")
        elif n > 32:
            exiger(False, f"{ou} : ligne de {n} caractères (32 au plus) : {l}")
        elif n > 28:
            AVIS.append(f"{ou} : ligne de {n} caractères (passe sur 2 lignes à 320 px) : {l}")


# ------------------------------------------------------------------ fabriques de questions

def item(q, pre, secrets=()):
    """Marque une question : son préambule effectif (pour l'exercice) et ses « secrets » (R-C1)."""
    q["_pre"] = pre
    q["_secrets"] = list(secrets)
    return q


def vf(t, texte, test, attendu, explication, secrets=()):
    r = bool(test(t))
    exiger(r == attendu, f"vrai ou faux « {texte} » : le calcul donne {r}, le texte prévoit {attendu}")
    return item({"texte": texte, "reponse": r, "explication": explication, "arbre": t.dessin()}, None, secrets)


def combien(t, texte, valeur, attendu, mini, maxi, aides, explication, retour, par_reponse=None,
            code=None, verifier=None, pre=None, secrets=()):
    """valeur : le calcul sur l'arbre (sans code), ou None si le code et « verifier » donnent la réponse."""
    if code is not None:
        lignes_ok(code, texte)
        out, err = CE.executer_python(CE.programme(code_de(pre), code), f"\nprint(repr({verifier}))")
        exiger(err is None, f"combien « {texte} » : {err}")
        r = int(out.splitlines()[-1]) if err is None else None
        if t is not None:
            construit(code, t, "a", pre)
    else:
        r = valeur
    exiger(r == attendu, f"combien « {texte} » : le calcul donne {r}, le texte prévoit {attendu}")
    exiger(mini <= r <= maxi and mini != r, f"combien « {texte} » : bornes {mini}-{maxi} pour {r}")
    q = {"texte": texte}
    if code is not None:
        q["code"] = code
    q.update({"reponse": r, "min": mini, "max": maxi, "depart": mini})
    if verifier:
        q["verifier"] = verifier
    q.update({"aides": aides, "explication": explication, "retour": retour})
    if par_reponse:
        for k, v in par_reponse.items():
            exiger(int(k) != r and mini <= int(k) <= maxi, f"combien « {texte} » : retour par réponse {k}")
            exiger(v.rstrip().endswith("?"), f"combien « {texte} » : le retour pour {k} n'est pas une question")
        q["retours_par_reponse"] = par_reponse
    if t is not None:
        q["arbre"] = t.dessin()
    return item(q, pre, secrets)


def sortie(code, juste, fausses, aides, t=None, var="a", pre=PRE_NOEUD, consigne=None, ou=""):
    """fausses : [(option, retour)] ; juste : (option, retour). La sortie réelle doit être l'option juste."""
    lignes_ok(code, ou)
    out, err = executer(code, pre)
    exiger(err is None, f"{ou} : le programme plante : {err}")
    exiger(out is not None and out.replace("\n", " / ") == juste[0], f"{ou} : le programme affiche {out!r}, l'option juste est {juste[0]!r}")
    for o, _ in fausses:
        exiger(o != juste[0], f"{ou} : option fausse égale à la juste")
    if t is not None:
        construit(code, t, var, pre)
    opts, k = ranger(juste, list(fausses), place())
    q = {"code": code, "options": [o for o, _ in opts], "bonne": k, "retours": [r for _, r in opts], "aides": aides}
    forme_ok(q["options"], k, ou)
    if consigne:
        q = {"consigne": consigne, **q}
    if t is not None:
        q["arbre"] = t.dessin()
    return item(q, pre)


def sortie_tapee(code, reponse, explication, aides, retour, par_reponse=None, pre=PRE_NOEUD, consigne=None, ou=""):
    lignes_ok(code, ou)
    out, err = executer(code, pre)
    exiger(err is None and out == reponse, f"{ou} : le programme affiche {out!r} ({err}), réponse prévue {reponse!r}")
    q = {"code": code, "reponse": reponse, "explication": explication, "aides": aides, "retour": retour}
    if par_reponse:
        for k in par_reponse:
            exiger(CE.norm_reponse(k) != CE.norm_reponse(reponse), f"{ou} : retour par réponse « {k} » = la réponse")
        q["retours_par_reponse"] = par_reponse
    if consigne:
        q = {"consigne": consigne, **q}
    return item(q, pre)


def erreur(but, lignes, ligne, juste, fausses, explication, aides, t=None, var="a", pre=PRE_NOEUD, ou="",
           autres_lignes=()):
    """lignes : le programme fautif ; juste : la bonne correction de la ligne d'indice « ligne ».
    autres_lignes : [(indice, correction)] des corrections d'une AUTRE ligne qu'un·e élève pourrait tenter :
    le script vérifie qu'aucune ne donne le résultat attendu (une seule ligne à corriger, R-C5)."""
    lignes_ok("\n".join(lignes + [juste] + list(fausses)), ou)
    corrige = list(lignes)
    corrige[ligne] = juste
    affiche, err = executer("\n".join(corrige), pre)
    exiger(err is None, f"{ou} : le programme corrigé plante : {err}")
    fautif, err_f = executer("\n".join(lignes), pre)
    for f in fausses:
        c = list(lignes)
        c[ligne] = f
        o, e = executer("\n".join(c), pre)
        exiger(e is not None or o != affiche, f"{ou} : la correction fausse « {f} » donne aussi {affiche!r}")
    for i, alt in autres_lignes:
        c = list(lignes)
        c[i] = alt
        o, e = executer("\n".join(c), pre)
        exiger(e is not None or o != affiche, f"{ou} : corriger la ligne {num(pre, i)} (« {alt} ») suffit aussi")
    exiger(err_f is not None or fautif != affiche, f"{ou} : le programme fautif donne déjà le bon résultat")
    if t is not None:
        construit("\n".join(corrige), t, var, pre)
    corrs, k = ranger(juste, list(fausses), place() % 3)
    forme_ok(corrs, k, ou)
    q = {"but": but, "lignes": lignes, "ligne": ligne, "corrections": corrs, "bonne": k, "affiche": affiche,
         "explication": explication, "aides": aides}
    if err_f is not None:
        q["message"] = err_f
    else:
        q["affiche_fautif"] = fautif
    if t is not None:
        q["arbre"] = t.dessin()
    return item(q, pre)


def completer(but, lignes, trous, explication, aides, t=None, var="a", pre=PRE_NOEUD, ou=""):
    """trous : [(bonne, [fausses])] ; la place de la bonne pièce tourne."""
    tr = []
    for i, (bonne, fausses) in enumerate(trous):
        opts, k = ranger(bonne, list(fausses), place())
        forme_ok(opts, k, f"{ou} trou {i + 1}")
        tr.append({"options": opts, "bonne": k})
    code = "\n".join(lignes).format(*[x["options"][x["bonne"]] for x in tr])
    lignes_ok("\n".join(lignes), ou)
    affiche, err = executer(code, pre)
    exiger(err is None, f"{ou} : le programme complété plante : {err}")
    for i, x in enumerate(tr):
        for j, o in enumerate(x["options"]):
            if j == x["bonne"]:
                continue
            pieces = [y["options"][y["bonne"]] for y in tr]
            pieces[i] = o
            out, e = executer("\n".join(lignes).format(*pieces), pre)
            exiger(e is not None or out != affiche, f"{ou} : la pièce fausse « {o} » du trou {i + 1} donne aussi {affiche!r}")
    if t is not None:
        construit(code, t, var, pre)
    q = {"but": but, "lignes": lignes, "trous": tr, "affiche": affiche, "explication": explication, "aides": aides}
    if t is not None:
        q["arbre"] = t.dessin()
    return item(q, pre)


def trace(code, colonnes, visibles, explication, aides, t, construction, var="a", pre=PRE_NOEUD, consigne=None, ou=""):
    """construction : le début du code, qui construit l'arbre dessiné (vérifié par exécution)."""
    lignes_ok(code, ou)
    it = {"code": code, "colonnes": colonnes, "depart": True}
    vus, err = CE.tracer(it, code_de(pre))
    exiger(err is None, f"{ou} : traceur : {err}")
    q = {"code": code, "colonnes": colonnes, "depart": True, "tours": vus or [], "visibles": visibles,
         "explication": explication, "aides": aides}
    if consigne:
        q = {"consigne": consigne, **q}
    q["arbre"] = t.dessin()
    exiger(code.startswith(construction), f"{ou} : la construction n'est pas le début du code")
    construit(construction, t, var, pre)
    return item(q, pre)


def intrus(consigne, elements, k_intrus, calcul, pourquoi, explication, retours=None, t=None, ou=""):
    """calcul(élément) -> une valeur ; l'intrus est le seul dont la valeur diffère des autres.
    pourquoi : (bonne, [fausses]) avec, pour chacune, (option, retour) ; une option fausse est fausse (QCM-6)."""
    vals = [calcul(e) for e in elements]
    autres = [v for i, v in enumerate(vals) if i != k_intrus]
    exiger(len(set(map(str, autres))) == 1 and str(vals[k_intrus]) != str(autres[0]),
           f"{ou} : l'intrus n'est pas le seul à part ({vals})")
    ki = [1, 3, 0, 2, 3, 1][ROTATION["n"] % 6] % len(elements)
    ordre = [i for i in range(len(elements)) if i != k_intrus]
    ordre.insert(ki, k_intrus)
    elements = [elements[i] for i in ordre]
    if retours:
        retours = [retours[i] for i in ordre]
    bonne, fausses = pourquoi
    opts, kb = ranger(bonne, list(fausses), place() % (len(fausses) + 1))
    q = {"consigne": consigne, "elements": elements, "intrus": ki,
         "pourquoi": {"options": [o for o, _ in opts], "bonne": kb, "retours": [r for _, r in opts]},
         "explication": explication}
    forme_ok(q["pourquoi"]["options"], kb, ou + " (pourquoi)")
    if retours:
        q["retours"] = retours
    if t is not None:
        q = {"consigne": consigne, "arbre": t.dessin(), **{k: v for k, v in q.items() if k != "consigne"}}
    return item(q, None)


def carte(texte, panier, retour):
    return {"texte": texte, "panier": panier, "retour": retour}


def paniers(consigne, noms, cartes, aides, explication):
    exiger(4 <= len(cartes) <= 8 and len({c["texte"] for c in cartes}) == len(cartes), f"paniers « {consigne} » : cartes")
    exiger({c["panier"] for c in cartes} == {0, 1}, f"paniers « {consigne} » : un panier vide")
    for c in cartes:
        exiger(c["retour"].rstrip().endswith("?"), f"paniers : le retour de « {c['texte']} » n'est pas une question")
    return item({"consigne": consigne, "paniers": noms, "cartes": cartes, "aides": aides, "explication": explication}, None)


# ------------------------------------------------------------------ la durée (R-C2), le barème écrit

# Barème repris de la Critique T405 (outils/duree.py), pour un·e élève moyen·ne de terminale au téléphone :
#  - lecture : 2,5 mots par seconde ; l'explication, montrée après chaque réponse, est lue aussi ;
#  - code : 4 s par ligne (le préambule replié ne compte pas : la classe est connue) ; 1 s par ligne quand la
#    question reprend exactement le code de la précédente (il est relu, pas lu) ;
#  - un arbre dessiné : 2 s par nœud la première fois, 0,5 s quand le même arbre revient ;
#  - le geste et la réflexion, par type : vrai ou faux 6 s ; combien 1,5 s par nœud compté (6 sans arbre)
#    + 0,6 s par appui ; panier 5 s par carte ; intrus 12 s + pourquoi 10 s ; sortie à choix 12 s
#    (+ 6 s par .gauche ou .droit de la dernière ligne) ; sortie à taper 25 s ; compléter 12 s par trou ;
#    erreur 15 s (la ligne) + 12 s (la correction) ; trace 8 s par case à remplir ;
#  - une erreur sur trois questions, comptée 15 s ; 8 s pour l'objectif et l'écran.
# Puis × 1,5 (C24 : les élèves sont 1,5 fois plus lent·e·s que le calcul), arrondi à la minute la plus proche.
FOURCHETTE = {0: (2, 3), 1: (3, 5), 2: (4, 8)}


def mots(t):
    return len(re.findall(r"[A-Za-zÀ-ÿœ0-9_]+", t or ""))


def secondes(typ, items):
    t, vu, deja = 0.0, None, None
    for q in items:
        t += mots(" ".join(str(q.get(k, "")) for k in ("texte", "consigne", "but"))) / 2.5
        t += mots(q.get("explication", "")) / 2.5
        if "arbre" in q:
            n = CE.noeuds(q["arbre"])
            t += (0.5 if json.dumps(q["arbre"]) == vu else 2) * n
            vu = json.dumps(q["arbre"])
        code = q.get("code") or q.get("lignes")
        if code:
            t += (1 if code == deja else 4) * len(code.split("\n") if isinstance(code, str) else code)
        deja = code
        if typ == "vraifaux":
            t += 6
        elif typ == "combien":
            t += 1.5 * (CE.noeuds(q.get("arbre")) or 6) + 0.6 * abs(q["reponse"] - q.get("depart", 0))
        elif typ == "paniers":
            t += 5 * len(q["cartes"]) + sum(mots(c["texte"]) for c in q["cartes"]) / 2.5
        elif typ == "intrus":
            t += 22 + sum(mots(o) for o in q["pourquoi"]["options"]) / 2.5 + sum(mots(x) for x in q["elements"]) / 2.5
        elif typ == "sortie":
            if "options" in q:
                t += 12 + 6 * len(re.findall(r"\.(gauche|droit)", q["code"].split("\n")[-1]))
            else:
                t += 25
        elif typ == "completer":
            t += 12 * len(q["trous"]) + sum(mots(o) for tr in q["trous"] for o in tr["options"]) / 2.5
        elif typ == "erreur":
            t += 27 + sum(mots(c) for c in q["corrections"]) / 2.5 + mots(q.get("message", "")) / 2.5
        elif typ == "trace":
            t += 8 * (sum(len(l) for l in q["tours"]) - len(q.get("visibles", [])))
    return t + 15 * len(items) / 3 + 8


DUREES = []


def duree(typ, items, niveau, ou):
    """La durée affichée : le barème × 1,5, arrondi à la minute la plus proche ; refusée si elle dépasse le haut de
    la fourchette du niveau de plus d'une demi-minute (la tolérance de la Critique T405)."""
    m = 1.5 * secondes(typ, items) / 60
    lo, hi = FOURCHETTE[niveau]
    exiger(m <= hi + 0.5, f"{ou} : {m:.1f} min au barème × 1,5, plus que {hi} (couper une question)")
    affiche = max(2, min(hi, math.floor(m + 0.5)))
    if m < lo - 0.5:
        AVIS.append(f"{ou} : {m:.1f} min au barème × 1,5, sous la fourchette du niveau ({lo} à {hi}) : affiché {affiche}")
    DUREES.append(f"{ou} : {m:.1f} min au barème × 1,5 ; affiché {affiche}")
    return affiche


# ------------------------------------------------------------------ R-C1 : rien n'annonce la réponse d'une question suivante

def fuites(items, ou):
    for i, q in enumerate(items):
        for s in q.get("_secrets", []):
            for p in items[:i]:
                dits = [p.get("explication", "")] + list(p.get("aides", [])) + list(p.get("retours", []))
                dits += [p.get("retour", "")] + list((p.get("retours_par_reponse") or {}).values())
                for d in dits:
                    if s.lower() in d.lower():
                        exiger(False, f"{ou} : « {s} », la réponse de la question {i + 1}, est déjà dit avant : {d}")


def exercice(rang, typ, titre, objectif, notions, niveaux, pre=None):
    ex = {"id": f"nsi2-arbres-{rang:03d}", "type": typ, "titre": titre, "objectif": objectif, "notions": notions,
          "relu": False}
    if pre:
        ex["preambule"] = pre
    ex["niveaux"] = []
    for n, items in enumerate(niveaux):
        ou = f"{ex['id']} {['Facile', 'Moyen', 'Costaud'][n]}"
        fuites(items, ou)
        propres = []
        for q in items:
            p = q.pop("_pre")
            q.pop("_secrets")
            if p != pre:
                exiger(p is None or p["titre"] != (pre or {}).get("titre"), f"{ou} : préambule")
                q = {"preambule": p, **q}
            propres.append(q)
        ex["niveaux"].append({"duree": duree(typ, propres, n, ou), "items": propres})
    return ex


# ================================================================== les exercices
# L'ordre « en spirale » (décision du chef d'orchestre, T420) : avec deux ou trois thèmes cochés, un·e élève
# ne voit que les 10 à 15 premiers exercices. Les 10 premiers couvrent donc tout le chapitre, simplement :
#   1 vocabulaire, 2 mesures, 3 situations arborescentes, 4 et 5 l'arbre en Python, 6 parcours,
#   7 et 8 ABR (chercher, insérer), 9 et 10 fonctions récursives (lire, corriger) ; les suivants approfondissent.

def ex01():
    t1 = arbre("t1", T("K", T("B", None, T("E")), T("R", T("P"), T("V"))))
    t2 = arbre("t2", T(15, T(5, None, T(8, T(6), T(11))), T(20, T(17))))
    t3 = arbre("t3", T("M", T("D", T("A"), T("H", T("F"))), T("S", None, T("W", T("T")))))
    F = [
        vf(t1, "K est la racine de cet arbre.", lambda t: t.v == "K", True,
           "La racine est le nœud du haut : tout l'arbre part de K."),
        vf(t1, "E est une feuille.", lambda t: "E" in feuilles(t), True,
           "E n'a aucun enfant : c'est une feuille."),
        vf(t1, "B est une feuille.", lambda t: "B" in feuilles(t), False,
           "B a un enfant sous lui : ce n'est pas une feuille, même s'il n'en a qu'un."),
        vf(t1, "P est l'enfant gauche de R.", lambda t: t.noeud("R").g is not None and t.noeud("R").g.v == "P", True,
           "P part de R vers la gauche : c'est son enfant gauche. V est son enfant droit."),
        vf(t1, "E est l'enfant gauche de B.", lambda t: t.noeud("B").g is not None and t.noeud("B").g.v == "E", False,
           "E part de B vers la droite : c'est son enfant droit. Le côté compte, même pour un enfant seul.",
           secrets=["enfant droit de B", "E part de B vers la droite"]),
    ]
    sg = taille(t2.g)
    M = [
        vf(t2, f"Le sous-arbre gauche de 15 a {sg} nœuds.", lambda t: taille(t.g) == sg, True,
           "Il commence à l'enfant gauche de 15, 5, et garde tous ses descendants : 5, 8, 6 et 11."),
        vf(t2, "11 est un enfant de 5.", lambda t: 11 in [x.v for x in (t.noeud(5).g, t.noeud(5).d) if x], False,
           "11 est un enfant de 8. Il est sous 5, deux étages plus bas : c'est un descendant de 5, pas un enfant."),
        vf(t2, "17 est dans le sous-arbre droit de 15.", lambda t: 17 in [n.v for n in t.d.noeuds()], True,
           "Le sous-arbre droit de 15 commence à 20, et 17 est sous 20."),
        vf(t2, "Cet arbre a 4 feuilles.", lambda t: len(feuilles(t)) == 4, False,
           f"Les feuilles sont {et(feuilles(t2))} : "
           f"{len(feuilles(t2))} feuilles. Un nœud qui a un enfant, même un seul, n'est pas une feuille."),
        vf(t2, "Le sous-arbre gauche de 5 est vide.", lambda t: t.noeud(5).g is None, True,
           "5 n'a pas d'enfant gauche : son sous-arbre gauche est vide. En Python, c'est None.",
           secrets=["5 n'a pas d'enfant gauche", "5 a un enfant", "5 et 20 ont"]),
    ]
    C = [
        vf(t3, "S est une feuille.", lambda t: "S" in feuilles(t), False,
           "S a un enfant : ce n'est pas une feuille."),
        vf(t3, f"Le sous-arbre droit de M a une taille de {taille(t3.d)}.", lambda t: taille(t.d) == 3, True,
           f"Il part de S, l'enfant droit de M, et garde tous ses descendants : {taille(t3.d)} nœuds en tout.",
           secrets=["3 nœuds"]),
        vf(t3, "A est à la profondeur 1.", lambda t: profondeur(t, "A") == 1, False,
           f"La profondeur compte les arêtes depuis la racine M : de M à A, il y en a {profondeur(t3, 'A')}.",
           secrets=["profondeur 2", "de M à A"]),
        vf(t3, "Toutes les feuilles sont à la même profondeur.", lambda t: len({profondeur(t, f) for f in feuilles(t)}) == 1, False,
           "Une feuille peut être plus haute qu'une autre : A est moins profond que F.",
           secrets=["même profondeur", "plus haute", "moins profond"]),
        vf(t3, f"La hauteur de cet arbre est {hauteur(t3)} (on compte les arêtes).", lambda t: hauteur(t) == 3, True,
           f"Le plus long chemin depuis la racine a {hauteur(t3)} arêtes : aucun nœud n'est plus bas.",
           secrets=["3 arêtes", "hauteur 3", "M D H F", "M S W T"]),
        vf(t3, "F et T sont à la même profondeur.", lambda t: profondeur(t, "F") == profondeur(t, "T"), True,
           f"F et T sont tous les deux à {profondeur(t3, 'F')} arêtes de la racine M.",
           secrets=["F et T", "T et F", "à 3 arêtes"]),
    ]
    return exercice(1, "vraifaux", "Racine, feuilles, enfants",
                    "Reconnaître la racine, les feuilles, les enfants et les sous-arbres d'un arbre binaire dessiné.",
                    ["donnees.arbre"], [F, M, C])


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
    noeuds_ou_aretes = "As-tu compté les nœuds au lieu des arêtes ?"
    F = [
        combien(a1, "Quelle est la taille de cet arbre, c'est-à-dire son nombre de nœuds ?", taille(a1), 7, 0, 12,
                ["Pointe chaque nœud du doigt en comptant, la racine aussi."],
                f"{taille(a1)} nœuds : {', '.join(map(str, prefixe(a1)[:-1]))} et {prefixe(a1)[-1]}.",
                "Recompte sur le dessin, nœud par nœud : la racine compte aussi.",
                {"6": "As-tu compté la racine, le nœud du haut ?"}),
        combien(a2, "Combien cet arbre a-t-il de feuilles ?", len(feuilles(a2)), 2, 0, 8,
                ["Une feuille n'a aucun enfant, ni à gauche ni à droite."],
                "2 feuilles : E et N. C et F ont chacun un enfant : ce ne sont pas des feuilles.",
                "Pour chaque nœud, regarde s'il a un enfant, même un seul.",
                {"4": "Un nœud qui n'a qu'un seul enfant est-il une feuille ?"}),
        combien(a3, "À quelle profondeur est le nœud 21 ? La racine est à la profondeur 0.", profondeur(a3, 21), 3, 0, 6,
                ["Compte les arêtes, pas les nœuds, en descendant depuis la racine."],
                "30, puis 18, puis 25, puis 21 : 3 arêtes.",
                "Suis le chemin de la racine jusqu'à 21, et compte les traits.",
                {"4": noeuds_ou_aretes}),
    ]
    M = [
        combien(b1, "Quelle est la hauteur de cet arbre ? On compte les arêtes du plus long chemin depuis la racine.", hauteur(b1), 4, 0, 8,
                ["Cherche le nœud le plus bas, puis compte les arêtes jusqu'à la racine."],
                "Le plus long chemin, Q X R U S, a 4 arêtes (et 5 nœuds : la hauteur compte les arêtes).",
                "Cherche le nœud le plus bas, puis compte les traits jusqu'à la racine.",
                {"5": noeuds_ou_aretes}),
        combien(b2, "Quelle est la taille du sous-arbre gauche de la racine ?", taille(b2.g), 5, 0, 10,
                ["Le sous-arbre gauche commence à l'enfant gauche de la racine et garde tous ses descendants."],
                "Il commence à 20 : 20, 10, 15, 30 et 25, soit 5 nœuds.",
                "Entoure le sous-arbre gauche sur le dessin, puis compte ses nœuds.",
                {"6": "As-tu compté la racine 50 ? Est-elle dans son propre sous-arbre gauche ?",
                 "4": "As-tu compté 20, le premier nœud du sous-arbre ?"}),
        combien(b3, "Quelle est la hauteur de cet arbre ? On compte les arêtes.", hauteur(b3), 3, 0, 8,
                ["Le côté qui paraît le plus large n'est pas forcément celui du plus long chemin."],
                "Le plus long chemin descend à gauche : H C E D, 3 arêtes. À droite, P a deux enfants, mais le chemin s'arrête après 2 arêtes.",
                "Compare les chemins des deux côtés : lequel descend le plus bas ?",
                {"4": noeuds_ou_aretes, "2": "As-tu regardé les deux côtés de la racine ?"}),
    ]
    C = [
        combien(c1, "Combien cet arbre a-t-il de sous-arbres vides (les None sous les nœuds) ?", vides(c1), 6, 0, 12,
                ["Une feuille a deux sous-arbres vides ; un nœud qui n'a qu'un enfant en a un."],
                "4 et 11 sont des feuilles (2 vides chacune), 2 et 9 n'ont qu'un enfant (1 vide chacun) : 6. C'est toujours la taille plus 1.",
                "Passe chaque nœud en revue : combien de côtés sans enfant a-t-il ?",
                {"4": "As-tu compté les vides sous les nœuds qui n'ont qu'un enfant ?"}),
        combien(c2, "Combien de nœuds de cet arbre ont exactement un enfant ?", len(un_enfant(c2)), 4, 0, 10,
                ["Pour chaque nœud, compte ses enfants : 0, 1 ou 2."],
                "22, 31, 55 et 63 ont un seul enfant. 40 en a deux ; 27 et 70 sont des feuilles.",
                "Pour chaque nœud, compte ses enfants : 0, 1 ou 2.",
                {"5": "La racine a-t-elle un seul enfant, ou deux ?"}),
        combien(c3, "Quelle est la hauteur du sous-arbre droit de la racine ? On compte les arêtes.", hauteur(c3.d), 2, 0, 6,
                ["Le sous-arbre droit a pour racine l'enfant droit de F : compte depuis lui."],
                "Le sous-arbre droit part de K : K M L (ou K M N), 2 arêtes. L'arbre entier a une hauteur 3, mais la question porte sur le sous-arbre.",
                "Compte depuis l'enfant droit de F, pas depuis F.",
                {"3": "As-tu compté depuis F, ou compté des nœuds au lieu des arêtes ?"}),
    ]
    return exercice(2, "combien", "Compter sur le dessin",
                    "Mesurer un arbre dessiné : sa taille, ses feuilles, sa hauteur et la profondeur d'un nœud.",
                    ["donnees.arbre"], [F, M, C])


def ex03():
    F = [paniers("Ces informations se rangent-elles en arbre (une hiérarchie : des éléments sous d'autres) ou en liste (les uns après les autres) ?",
                 ["En arbre", "En liste"],
                 [carte("Les dossiers et les fichiers d'un téléphone", 0, "Un dossier peut-il contenir d'autres dossiers, qui en contiennent d'autres ?"),
                  carte("La file d'attente à la station de taxis", 1, "Chaque personne a-t-elle des personnes « sous » elle, ou seulement une personne après elle ?"),
                  carte("Le menu d'une appli : rubriques et sous-rubriques", 0, "Une rubrique peut-elle s'ouvrir sur d'autres rubriques ?"),
                  carte("La liste des courses pour le marché", 1, "Un article contient-il d'autres articles ?"),
                  carte("Le sommaire d'un manuel : parties, sections, sous-sections", 0, "Une partie contient-elle des sections, qui contiennent des sous-sections ?"),
                  carte("Les arrêts d'une ligne de bus, dans l'ordre", 1, "Après un arrêt, combien d'arrêts suivants y a-t-il ?")],
                 ["Demande-toi : un élément peut-il en contenir plusieurs autres, qui en contiennent d'autres à leur tour ?"],
                 "Une hiérarchie, où un élément en contient d'autres qui en contiennent d'autres, se range en arbre. Des éléments rangés les uns après les autres se rangent en liste.")]
    M = [paniers("Dans chacun de ces arbres, un nœud a-t-il toujours au plus deux enfants ?",
                 ["Binaire", "Pas binaire"],
                 [carte("L'arbre du calcul (2 + 3) × 4", 0, "Combien de nombres (ou de calculs) chaque signe + ou × relie-t-il ?"),
                  carte("Les dossiers d'un téléphone", 1, "Un dossier peut-il contenir dix sous-dossiers ?"),
                  carte("Un jeu de questions à répondre par oui ou non, pour deviner un animal", 0, "Après une question, combien de suites possibles y a-t-il ?"),
                  carte("Le menu d'une appli, avec ses rubriques", 1, "Un menu peut-il avoir plus de deux rubriques ?"),
                  carte("Les salles du lycée, rangées par bâtiment puis par étage", 1, "Un bâtiment a-t-il au plus deux étages ?"),
                  carte("Le jeu « plus grand ou plus petit » pour deviner un nombre", 0, "Après chaque réponse, de combien de côtés peut-on continuer ?"),
                  carte("L'arbre du calcul 7 − 2 × 5", 0, "Chaque signe relie-t-il plus de deux nombres ou calculs ?"),
                  carte("Les rayons d'une boutique en ligne et leurs sous-rayons", 1, "Un rayon peut-il avoir plus de deux sous-rayons ?")],
                 ["Pour chaque situation, demande-toi : combien de suites un élément peut-il avoir au plus ?"],
                 "Un arbre binaire a au plus deux enfants par nœud : deux nombres sous un signe, deux suites après une question. Un dossier, un menu ou un bâtiment peut en avoir beaucoup plus.")]
    C = [paniers("Dans l'arbre de chaque situation, cet élément est-il la racine ou une feuille ?",
                 ["La racine", "Une feuille"],
                 [carte("Les dossiers d'un téléphone : le dossier qui contient tout", 0, "Est-il au départ de tout, ou au bout d'un chemin ?"),
                  carte("Les dossiers d'un téléphone : une photo", 1, "Une photo peut-elle contenir un dossier ?"),
                  carte("Le calcul (2 + 3) × 4 : le signe ×", 0, "Quel calcul fait-on en dernier ? Où est-il dans l'arbre ?"),
                  carte("Le calcul (2 + 3) × 4 : le nombre 3", 1, "Y a-t-il quelque chose sous un nombre ?"),
                  carte("Le jeu des questions par oui ou non : la première question", 0, "D'où partent toutes les autres questions ?"),
                  carte("Le jeu des questions par oui ou non : « C'est un maki ! »", 1, "Pose-t-on encore une question après cette réponse ?"),
                  carte("Le calcul 7 − 2 × 5 : le signe −", 0, "Quel calcul fait-on en dernier : la soustraction ou la multiplication ?"),
                  carte("Le calcul 7 − 2 × 5 : le nombre 7", 1, "Un nombre peut-il avoir un calcul sous lui ?")],
                 ["La racine est le point de départ ; une feuille n'a plus rien sous elle."],
                 "La racine est le départ de tout le reste : le dossier qui contient tout, le calcul fait en dernier, la première question. Une feuille n'a rien sous elle : un fichier, un nombre, une réponse finale.")]
    return exercice(3, "paniers", "Arbre ou pas ?",
                    "Reconnaître une situation qui se range en arbre, un arbre binaire, sa racine et ses feuilles.",
                    ["donnees.arbre"], [F, M, C])


def ex04():
    s1 = arbre("s1", T(7, T(2), T(9, T(8))))
    s2 = arbre("s2", T(6, None, T(4, None, T(3))))
    c1 = "d = Noeud(9, Noeud(8))\na = Noeud(7, Noeud(2), d)\nn = a.droit.gauche\nprint(n.valeur)"
    c2 = "d = Noeud(4, None, Noeud(3))\na = Noeud(6, None, d)\nprint(a.gauche)\nprint(a.droit.valeur)"
    F = [
        sortie(c1, ("8", "a.droit est 9, et l'enfant gauche de 9 est 8."),
               [("2", f"2 est l'enfant gauche de la racine. Par quel côté la ligne {num(PRE_NOEUD, 2)} commence-t-elle ?"),
                ("9", "9 est a.droit : as-tu lu .gauche, après .droit ?"),
                ("7", f"7 est la racine a. Combien de fois la ligne {num(PRE_NOEUD, 2)} descend-elle ?")],
               ["Lis de gauche à droite : d'abord a, puis .droit, puis .gauche."], t=s1, ou="ex04 F1"),
        sortie(c2, ("None / 4", "6 n'a pas d'enfant gauche (None) ; son enfant droit est 4."),
               [("4 / 3", "Dans Noeud(6, None, d), quel argument est l'enfant gauche ?"),
                ("None / 3", "a.droit est d : quelle est la valeur de d ?"),
                ("0 / 4", "Comment print écrit-il l'arbre vide ?")],
               [f"À la ligne {num(PRE_NOEUD, 1)}, que vaut le deuxième argument de Noeud ?"], t=s2, ou="ex04 F2"),
    ]
    m1 = 'e = Noeud("E", Noeud("H"))\nb = Noeud("B", None, e)\na = Noeud("A", b)\nx = a.gauche.droit\nprint(x.gauche.valeur)'
    m2 = "d = Noeud(12, Noeud(11))\na = Noeud(8, Noeud(3), d)\ny = a.droit.gauche\nprint(a.droit.valeur)\nprint(y.valeur)"
    m3 = "n = Noeud(9, Noeud(1))\na = Noeud(4, n, Noeud(7))\nx = a.gauche\nprint(x.gauche.valeur)\nprint(x.valeur)"
    M = [
        sortie(m1, ("H", "a.gauche est B, x est son enfant droit E, et l'enfant gauche de E est H."),
               [("E", "E est x lui-même : as-tu lu .gauche, à la dernière ligne ?"),
                ("A", "A est la racine a. Combien d'étages x descend-il, puis la dernière ligne ?"),
                ("B", "B est a.gauche. Combien d'étages x descend-il, puis la dernière ligne ?")],
               ["Dessine l'arbre au brouillon : b est l'enfant gauche de A."], ou="ex04 M1"),
        sortie(m2, ("12 / 11", "a.droit est d, de valeur 12, et y, son enfant gauche, est 11."),
               [("12 / None", "Dans Noeud(12, Noeud(11)), quelle place a Noeud(11) : gauche ou droite ?"),
                ("3 / 11", f"3 est l'enfant gauche de 8. Par quel côté la ligne {num(PRE_NOEUD, 3)} commence-t-elle ?"),
                ("8 / 12", "a.droit.valeur est la valeur de l'enfant droit de a : est-ce a lui-même ?")],
               [f"Que vaut a.droit ? Regarde la ligne {num(PRE_NOEUD, 1)}, qui crée a."], ou="ex04 M2"),
        sortie(m3, ("1 / 9", "x est le nœud 9 ; x.gauche est 1."),
               [("9 / 4", "x n'est pas a : quel nœud désigne x = a.gauche ?"),
                ("1 / 4", "x.valeur est la valeur de x : quel nœud est x ?"),
                ("7 / 9", "7 est a.droit. Par quel côté x part-il de a ?")],
               [f"Après la ligne {num(PRE_NOEUD, 2)}, quel nœud x désigne-t-il ?"], ou="ex04 M3"),
    ]
    k1 = ("a = ArbreBinaire(5)\na.droit = ArbreBinaire(8)\ng = ArbreBinaire(2)\ng.droit = ArbreBinaire(3)\n"
          "a.gauche = g\nx = a.gauche.droit\nprint(x.valeur)")
    k2 = ("a = Noeud(5, Noeud(2))\na.droit = Noeud(8, Noeud(6))\na.gauche.droit = Noeud(3)\nx = a.gauche.droit.valeur\n"
          "y = a.droit.gauche.valeur\nprint(x, y)")
    k3 = "g = Noeud(2, None, Noeud(3))\na = Noeud(1, g)\nx = a.gauche.droit\nprint(x.droit)"
    C = [
        sortie_tapee(k1, "3", f"g est le nœud 2, avec 3 à sa droite ; la ligne {num(PRE_AB, 4)} en fait l'enfant gauche de 5. a.gauche.droit est donc 3.",
                     [f"Dessine l'arbre ligne après ligne : à la ligne {num(PRE_AB, 4)}, que devient a.gauche ?"],
                     f"Dessine l'arbre ligne après ligne, puis suis le chemin de la ligne {num(PRE_AB, 5)}.",
                     {"2": f"a.gauche est le nœud 2 : que vaut son enfant droit, après la ligne {num(PRE_AB, 3)} ?",
                      "8": f"8 est a.droit. Par quel côté la ligne {num(PRE_AB, 5)} commence-t-elle ?"},
                     pre=PRE_AB, consigne="Qu'affiche ce programme ? " + AUTRE_NOM, ou="ex04 C1"),
        sortie_tapee(k2, "3 6", f"La ligne {num(PRE_NOEUD, 2)} donne à 2 un enfant droit, 3 : x vaut 3. L'enfant gauche de 8 est 6 : y vaut 6.",
                     [f"La ligne {num(PRE_NOEUD, 2)} change l'arbre : dessine-le après elle."],
                     "Dessine l'arbre après chaque ligne, puis calcule x et y.",
                     {"3, 6": "print sépare-t-il ses valeurs par une virgule, ou par une espace ?",
                      "[3, 6]": "print(x, y) écrit-il des crochets ?",
                      "6 3": "Dans quel ordre print écrit-il x et y ?"}, ou="ex04 C2"),
        sortie_tapee(k3, "None", "a.gauche est 2, et x = a.gauche.droit est 3, une feuille : son enfant droit est l'arbre vide, que print écrit None.",
                     ["x est une feuille. Que vaut son enfant droit ?"],
                     "Suis le chemin nœud par nœud : quel nœud est x, puis où mène x.droit ?",
                     {"3": "x est le nœud 3 : la dernière ligne lit-elle x, ou x.droit ?",
                      "rien": "Comment print écrit-il l'arbre vide ?", "0": "Comment print écrit-il l'arbre vide ?"}, ou="ex04 C3"),
    ]
    return exercice(4, "sortie", "Descendre avec .gauche et .droit",
                    "Lire un arbre écrit avec la classe Noeud : avancer avec .gauche et .droit, lire .valeur.",
                    ["donnees.arbre", "prog.poo.attribut"], [F, M, C], pre=PRE_NOEUD)


def ex05():
    p1 = arbre("p1", T(6, None, T(9, T(4), T(11))))
    p3 = arbre("p3", T(20, T(12, None, T(15, T(14))), T(25, None, T(30))))
    p4 = arbre("p4", T("K", T("F", T("C"), T("H"))))
    p5 = arbre("p5", T(30, T(10, T(5), T(20, T(15), T(25))), T(40, None, T(50, T(45)))))
    p6 = arbre("p6", T("V", T("O", None, T("S")), T("Y", T("W"))))
    but = "Construire l'arbre dessiné."
    F = [
        completer(but, ["e = Noeud(11)", "d = Noeud(9, {0}, e)", "a = Noeud(6, {1}, d)", "print(d.gauche.valeur)", "print(a.gauche)"],
                  [("Noeud(4)", ["4", "None", "Noeud(9)"]), ("None", ["0", "Noeud(4)"])],
                  "4 est l'enfant gauche de 9 : Noeud(4), un nœud, pas le nombre 4. 6 n'a pas d'enfant gauche : None, l'arbre vide.",
                  ["L'arbre vide ne s'écrit pas 0 : comment s'écrit-il en Python ?"], t=p1, ou="ex05 F1"),
        completer(but, ['e = Noeud("E")', 'a = Noeud("D", {0}, e)', "b = a.gauche", "print(b.gauche.valeur)"],
                  [('Noeud("B", Noeud("A"))', ['Noeud("B", None, Noeud("A"))', 'Noeud("A", Noeud("B"))'])],
                  "Le sous-arbre gauche de D part de B, qui a un seul enfant, à gauche : A.",
                  ["Dans Noeud(valeur, gauche, droit), quel argument est l'enfant gauche ?"], t=p2(), ou="ex05 F2"),
    ]
    M = [
        completer(but, ["q = Noeud(15, {0})", "g = Noeud(12, {1}, q)", "a = Noeud(20, g, {2})", "print(a.gauche.gauche)",
                        "x = a.gauche.droit.gauche", "print(x.valeur)", "w = a.droit.droit", "print(w.valeur)"],
                  [("Noeud(14)", ["None", "14", "Noeud(15)"]), ("None", ["Noeud(14)", "14"]),
                   ("Noeud(25, None, Noeud(30))", ["Noeud(25, Noeud(30), None)", "Noeud(30, None, Noeud(25))"])],
                  "14 est l'enfant gauche de 15 : Noeud(14), un nœud. 12 n'a rien à gauche : None. 25 n'a qu'un enfant, 30, à droite : None vient d'abord, à gauche.",
                  ["Construis de bas en haut : q, puis g, puis a. Où sont 14 et 30 sur le dessin ?"], t=p3, ou="ex05 M1"),
        completer(but, ['a = Noeud("K", {0}, {1})', "f = a.gauche", "print(f.gauche.valeur)", "print(f.droit.valeur)", "print(a.droit)"],
                  [('Noeud("F", Noeud("C"), Noeud("H"))', ['Noeud("F", Noeud("H"), Noeud("C"))', 'Noeud("F", Noeud("C", Noeud("H")))']),
                   ("None", ['Noeud("H")', '"H"'])],
                  "K n'a qu'un enfant, à gauche : F, qui a C à gauche et H à droite. Le côté droit de K est vide : None.",
                  ["Que met-on en troisième argument quand le côté droit est vide ?"], t=p4, ou="ex05 M2"),
    ]
    C = [
        completer(but, ["z = Noeud(25)", "x = Noeud(20, {0}, z)", "y = Noeud(50, Noeud(45))", "g = Noeud(10, {1}, x)",
                        "a = Noeud(30, g, {2})", "print(x.gauche.valeur)", "print(g.gauche.valeur)", "w = a.droit.droit", "print(w.valeur)"],
                  [("Noeud(15)", ["Noeud(25)", "None"]), ("Noeud(5)", ["Noeud(15)", "None"]),
                   ("Noeud(40, None, y)", ["Noeud(40, y, None)", "Noeud(40, None, 50)"])],
                  "x est le sous-arbre de 20 (15 à gauche, 25 à droite), y celui de 50. 40 n'a rien à gauche et y à droite. Un enfant est un nœud : y, pas le nombre 50.",
                  ["Repère sur le dessin les nœuds de x, de y et de g.", "40 a un seul enfant : de quel côté ?"], t=p5, ou="ex05 C1"),
        completer(but, ["o = {0}", "y = {1}", 'a = Noeud("V", o, y)', "print(o.droit.valeur)", "print(y.gauche.valeur)"],
                  [('Noeud("O", None, Noeud("S"))', ['Noeud("O", Noeud("S"), None)', 'Noeud("S", None, Noeud("O"))']),
                   ('Noeud("Y", Noeud("W"), None)', ['Noeud("Y", None, Noeud("W"))', 'Noeud("W", Noeud("Y"), None)'])],
                  "O a un seul enfant, S, à droite : None à gauche, puis Noeud(\"S\"). Y a un seul enfant, W, à gauche : Noeud(\"W\"), puis None à droite.",
                  ["Sur le dessin, de quel côté de O est S ? Et de quel côté de Y est W ?"], t=p6, ou="ex05 C2"),
    ]
    return exercice(5, "completer", "Écrire l'arbre en Python",
                    "Écrire en Python, avec Noeud et None, l'arbre binaire d'un dessin.",
                    ["donnees.arbre", "prog.poo"], [F, M, C], pre=PRE_NOEUD)


def p2():
    return arbre("p2", T("D", T("B", T("A")), T("E")))


def ex06():
    f = arbre("f6", T("J", T("G", None, T("K", T("D"))), T("P", T("L"))))
    m = arbre("m6", T("S", T("C", T("A"), T("F", None, T("H"))), T("V", None, T("T"))))
    c = arbre("c6", T("N", T("E", T("B"), T("H", None, T("K"))), T("R", T("P"), T("W", T("T")))))
    pre_f, inf_m, pre_m, suf_c = prefixe(f), infixe(m), prefixe(m), suffixe(c)
    # l'erreur typique : l'enfant seul à droite de G lu comme un enfant gauche
    faux_inf_f = infixe(T("J", T("G", T("K", T("D"))), T("P", T("L"))))
    faux_inf_m = inf_m[:-2] + inf_m[-1:] + inf_m[-2:-1]
    F = [
        vf(f, "Le parcours préfixe de cet arbre commence par J.", lambda t: prefixe(t)[0] == "J", True,
           "En préfixe, la racine s'écrit d'abord, puis le sous-arbre gauche, puis le droit."),
        vf(f, f"Le parcours préfixe de cet arbre est {suite(pre_f)}.", lambda t: prefixe(t) == pre_f, True,
           f"J, puis le sous-arbre gauche ({suite(prefixe(f.g))}), puis le droit ({suite(prefixe(f.d))})."),
        vf(f, f"Le parcours infixe de cet arbre est {suite(faux_inf_f)}.", lambda t: infixe(t) == faux_inf_f, False,
           "K est l'enfant droit de G : en infixe, G s'écrit avant D et K."),
        vf(f, "Le parcours suffixe de cet arbre se termine par J.", lambda t: suffixe(t)[-1] == "J", True,
           "En suffixe, un nœud s'écrit après ses sous-arbres : la racine vient en dernier."),
        vf(f, "Le parcours suffixe de cet arbre commence par G.", lambda t: suffixe(t)[0] == "G", False,
           "En suffixe, les nœuds sous G s'écrivent avant lui.",
           secrets=["suffixe commence", "viennent avant G"]),
    ]
    M = [
        vf(m, "Le parcours infixe de cet arbre commence par A.", lambda t: infixe(t)[0] == "A", True,
           "En infixe, on écrit le sous-arbre gauche avant la racine : on commence tout en bas à gauche."),
        vf(m, f"Le parcours préfixe de cet arbre est {suite(pre_m)}.", lambda t: prefixe(t) == pre_m, True,
           f"S, puis tout le sous-arbre gauche en préfixe ({suite(prefixe(m.g))}), puis tout le droit ({suite(prefixe(m.d))})."),
        vf(m, f"Le parcours en largeur de cet arbre est {suite(pre_m)}.", lambda t: largeur(t) == pre_m, False,
           "Ce serait le préfixe. En largeur, on lit étage par étage, de gauche à droite : après C vient V, qui est au même étage.",
           secrets=["largeur"]),
        vf(m, "Dans le parcours suffixe, H vient avant F.", lambda t: suffixe(t).index("H") < suffixe(t).index("F"), True,
           "H est dans le sous-arbre droit de F : en suffixe, F s'écrit après ses deux sous-arbres."),
        vf(m, f"Le parcours infixe de cet arbre est {suite(faux_inf_m)}.", lambda t: infixe(t) == faux_inf_m, False,
           "T est l'enfant droit de V : en infixe, V s'écrit avant T."),
        vf(m, f"Le parcours en largeur de cet arbre se termine par {largeur(m)[-1]}.", lambda t: largeur(t)[-1] == "H", True,
           f"En largeur, le dernier étage vient en dernier : {largeur(m)[-1]} est seul tout en bas.",
           secrets=["se termine par H", "H est seul"]),
    ]
    faux_inf_c = infixe(c)
    i, j = faux_inf_c.index("H"), faux_inf_c.index("K")
    faux_inf_c[i], faux_inf_c[j] = faux_inf_c[j], faux_inf_c[i]
    exiger(largeur(c)[:3] == ["N", "E", "R"], "ex06 C : largeur")
    C = [
        vf(c, f"Le parcours préfixe de cet arbre est {suite(prefixe(c))}.", lambda t: prefixe(t) == prefixe(c), True,
           f"N, puis le sous-arbre gauche en préfixe ({suite(prefixe(c.g))}), puis le droit ({suite(prefixe(c.d))})."),
        vf(c, f"Le parcours infixe de cet arbre est {suite(faux_inf_c)}.", lambda t: infixe(t) == faux_inf_c, False,
           "K est l'enfant droit de H : en infixe, H s'écrit avant K."),
        vf(c, "Le parcours suffixe de cet arbre commence par B.", lambda t: suf_c[0] == "B", True,
           "B est une feuille, tout en bas à gauche : en suffixe, rien ne s'écrit avant elle."),
        vf(c, "Le parcours suffixe de cet arbre se termine par R.", lambda t: suf_c[-1] == "R", False,
           "En suffixe, la racine s'écrit en dernier, après ses deux sous-arbres : R n'est pas la racine."),
        vf(c, "Le parcours en largeur de cet arbre commence par N E R.", lambda t: largeur(t)[:3] == ["N", "E", "R"], True,
           "En largeur, on lit étage par étage : la racine, puis les deux nœuds de l'étage 1, de gauche à droite."),
        vf(c, "Dans le parcours en largeur, K vient avant P.", lambda t: largeur(t).index("K") < largeur(t).index("P"), False,
           f"P est à la profondeur {profondeur(c, 'P')}, K à la profondeur {profondeur(c, 'K')} : en largeur, l'étage de P passe avant.",
           secrets=["K vient après P", "P passe avant"]),
    ]
    return exercice(6, "vraifaux", "Les parcours d'un arbre",
                    "Parcourir un arbre dessiné à la main : préfixe, infixe, suffixe et en largeur.",
                    ["donnees.arbre", "algo.arbre"], [F, M, C])


def ex07():
    contexte = "Les dossards du cross du lycée sont rangés dans cet arbre binaire de recherche (ABR), de racine a."
    f = arbre("f7", T(20, T(12, T(5, None, T(8))), T(30)))
    exiger(est_abr(f), "ex07 F : pas un ABR")
    cf = "c = Noeud(5, None, Noeud(8))\ng = Noeud(12, c)\na = Noeud(20, g, Noeud(30))"
    codef = cf + "\nk = a.valeur\nwhile a.gauche is not None:\n    a = a.gauche\n    k = a.valeur"
    m = arbre("m7", T(20, T(12), T(30, T(24, None, T(27)), T(41))))
    exiger(est_abr(m), "ex07 M : pas un ABR")
    cm = "f = Noeud(24)\nf.droit = Noeud(27)\nd = Noeud(30, f, Noeud(41))\na = Noeud(20, Noeud(12), d)"
    codem = cm + "\nv = 27\nk = a.valeur\nwhile k != v:\n    if v < k:\n        a = a.gauche\n    else:\n        a = a.droit\n    k = a.valeur"
    c = arbre("c7", T(20, T(10, T(4), T(17, T(16))), T(31)))
    exiger(est_abr(c), "ex07 C : pas un ABR")
    cc = "h = Noeud(17, Noeud(16))\ng = Noeud(10, Noeud(4), h)\na = Noeud(20, g, Noeud(31))"
    codec = cc + "\nv, c = 16, 1\nk = a.valeur\nwhile k != v:\n    if v < k:\n        a = a.gauche\n    else:\n        a = a.droit\n    k = a.valeur\n    c = c + 1"
    chem_m, chem_c = chemin_abr(m, 27), chemin_abr(c, 16)
    F = [trace(codef, ["k"], [[0, 0]],
               f"La boucle descend à gauche tant qu'il y a un enfant gauche : {suite(infixe(f)[:1])} n'en a pas, la boucle s'arrête, même si 8 est sous lui. "
               "Dans un ABR, la plus petite clé est tout en bas à gauche.",
               ["À chaque tour, a devient son enfant gauche : quel est l'enfant gauche de 20 ?"], f, cf,
               consigne=contexte + " Remplis le tableau : la valeur de k à la fin de chaque tour.", ou="ex07 F")]
    M = [trace(codem, ["k"], [[0, 0]],
               f"On compare v à la clé du nœud, puis on descend d'un seul côté : {', '.join(map(str, chem_m))}. "
               "On ne visite qu'un seul chemin, pas tout l'arbre.",
               ["27 est plus grand que 20 : de quel côté de 20 la boucle descend-elle ?"], m, cm,
               consigne=contexte + " On cherche le dossard 27. Remplis le tableau : la valeur de k à la fin de chaque tour.", ou="ex07 M")]
    C = [trace(codec, ["k", "c"], [[0, 0], [0, 1]],
               f"On passe par {', '.join(map(str, chem_c[:-1]))} puis {chem_c[-1]} : c compte les clés comparées à v, "
               f"soit {len(chem_c)}, la profondeur de 16 plus 1.",
               ["16 est plus petit que 20 : de quel côté descend-on ? Puis compare 16 à la clé suivante."], c, cc,
               consigne=contexte + " On cherche le dossard 16. Remplis le tableau : la valeur de k et de c à la fin de chaque tour.", ou="ex07 C")]
    return exercice(7, "trace", "Descendre dans un ABR",
                    "Suivre la descente dans un arbre binaire de recherche : le plus petit, puis une clé cherchée.",
                    ["donnees.arbre.abr", "algo.arbre", "prog.boucle.non-bornee"], [F, M, C], pre=PRE_NOEUD)


def ex08():
    ctx = "Le club de foot range les numéros de maillot de ses joueur·se·s dans cet ABR. "
    f = arbre("f8", T(30, T(18, T(9), T(25)), T(42, None, T(51))))
    m = arbre("m8", T(40, T(18, T(9), T(25)), T(52, T(46))))
    c = arbre("c8", T(35, T(16, T(8), T(24, None, T(29))), T(60, T(47))))
    for x in (f, m, c):
        exiger(est_abr(x), "ex08 : pas un ABR")

    def lieu(t, v):
        p, cote, _ = place_abr(t, v)
        return f"Il devient l'enfant {cote} de {p}."

    def faux_lieu(t, v, p, cote):
        exiger(lieu(t, v) != f"Il devient l'enfant {cote} de {p}.", f"ex08 : option fausse juste ({v} {cote} {p})")
        return f"Il devient l'enfant {cote} de {p}."
    F = [intrus(ctx + "Trois de ces numéros, insérés (un seul à la fois), iraient dans le sous-arbre gauche de la racine. Lequel est l'intrus ?",
                ["12", "21", "37", "27"], 2, lambda e: int(e) < f.v,
                ((lieu(f, 37), "37 > 30, à droite ; 37 < 42, à gauche, et la place est libre."),
                 [(faux_lieu(f, 37, 30, "droit"), "La place à droite de 30 est-elle libre ?"),
                  (faux_lieu(f, 37, 42, "droit"), "Compare 37 et 42 : de quel côté de 42 va-t-on ?"),
                  (faux_lieu(f, 37, 51, "gauche"), "Après 42, va-t-on vers 51, ou de l'autre côté ?")]),
                "On compare d'abord à la racine 30 : 12, 21 et 27 sont plus petits, ils vont à gauche. 37 va à droite, puis à gauche de 42.",
                retours=["12 < 30 : il part à gauche de la racine.", "21 < 30 : il part à gauche de la racine.", "",
                         "27 < 30 : il part à gauche de la racine."], t=f, ou="ex08 F")]
    M = [intrus(ctx + "Trois de ces numéros, insérés (un seul à la fois), deviendraient un enfant de 25. Lequel est l'intrus ?",
                ["21", "15", "27", "33"], 1, lambda e: place_abr(m, int(e))[0] == 25,
                ((lieu(m, 15), "15 < 40, 15 < 18, puis 15 > 9 : à droite de 9."),
                 [(faux_lieu(m, 15, 18, "gauche"), "La place à gauche de 18 est-elle libre ?"),
                  (faux_lieu(m, 15, 25, "gauche"), "Compare 15 et 18 : de quel côté de 18 va-t-on ?"),
                  (faux_lieu(m, 15, 9, "gauche"), "Compare 15 et 9 : de quel côté de 9 va-t-on ?")]),
                "21, 27 et 33 sont entre 18 et 40 : ils descendent jusqu'à 25. 15 est plus petit que 18 : il part vers 9, et va à sa droite.",
                retours=[f"21 : {', '.join(map(str, chemin_abr(m, 21)))}, puis une place libre sous 25.", "",
                         f"27 : {', '.join(map(str, chemin_abr(m, 27)))}, puis une place libre sous 25.",
                         f"33 : {', '.join(map(str, chemin_abr(m, 33)))}, puis une place libre sous 25."], t=m, ou="ex08 M1"),
         intrus(ctx + "Trois de ces numéros, insérés (un seul à la fois), deviendraient un enfant de 52. Lequel est l'intrus ?",
                ["55", "70", "48", "60"], 2, lambda e: place_abr(m, int(e))[0] == 52,
                ((lieu(m, 48), "48 > 40, 48 < 52, puis 48 > 46 : à droite de 46."),
                 [(faux_lieu(m, 48, 52, "gauche"), "La place à gauche de 52 est-elle libre ?"),
                  (faux_lieu(m, 48, 46, "gauche"), "Compare 48 et 46 : de quel côté de 46 va-t-on ?"),
                  (faux_lieu(m, 48, 52, "droit"), "Compare 48 et 52 : de quel côté de 52 va-t-on ?")]),
                "55, 70 et 60 sont plus grands que 52 : ils prennent la place libre à droite de 52. 48 est plus petit que 52 : il descend vers 46.",
                retours=["55 > 40, puis 55 > 52 : la place à droite de 52 est libre.", "70 > 40, puis 70 > 52 : la place à droite de 52 est libre.", "",
                         "60 > 40, puis 60 > 52 : la place à droite de 52 est libre."], t=m, ou="ex08 M2")]
    C = [intrus(ctx + "Trois de ces numéros, insérés (un seul à la fois), deviendraient une feuille à la profondeur 3. Lequel est l'intrus ?",
                ["10", "26", "50", "21"], 1, lambda e: place_abr(c, int(e))[2] == 3,
                ((lieu(c, 26), "26 < 35, 26 > 16, 26 > 24, puis 26 < 29 : à gauche de 29, à la profondeur 4."),
                 [(faux_lieu(c, 26, 24, "droit"), "La place à droite de 24 est-elle libre ?"),
                  (faux_lieu(c, 26, 24, "gauche"), "Compare 26 et 24 : de quel côté de 24 va-t-on ?"),
                  (faux_lieu(c, 26, 29, "droit"), "Compare 26 et 29 : de quel côté de 29 va-t-on ?")]),
                f"10, 21 et 50 deviennent des feuilles à 3 arêtes de la racine. 26 descend plus bas : {', '.join(map(str, chemin_abr(c, 26)))}, "
                f"puis à gauche de 29, à la profondeur {place_abr(c, 26)[2]}.",
                retours=[f"10 : {', '.join(map(str, chemin_abr(c, 10)))}, puis une place libre, à 3 arêtes de la racine.", "",
                         f"50 : {', '.join(map(str, chemin_abr(c, 50)))}, puis une place libre, à 3 arêtes de la racine.",
                         f"21 : {', '.join(map(str, chemin_abr(c, 21)))}, puis une place libre, à 3 arêtes de la racine."], t=c, ou="ex08 C1"),
         intrus(ctx + "Trois de ces numéros, insérés (un seul à la fois), passeraient par le nœud 24. Lequel est l'intrus ?",
                ["20", "30", "14", "27"], 2, lambda e: 24 in chemin_abr(c, int(e)),
                ((lieu(c, 14), "14 < 35, 14 < 16, puis 14 > 8 : à droite de 8."),
                 [(faux_lieu(c, 14, 16, "gauche"), "La place à gauche de 16 est-elle libre ?"),
                  (faux_lieu(c, 14, 8, "gauche"), "Compare 14 et 8 : de quel côté de 8 va-t-on ?"),
                  (faux_lieu(c, 14, 24, "gauche"), "Compare 14 et 16 : de quel côté de 16 va-t-on ?")]),
                "20, 30 et 27 sont entre 16 et 35 : ils passent par 24. 14 est plus petit que 16 : il part vers 8, et va à sa droite.",
                retours=[f"20 : {', '.join(map(str, chemin_abr(c, 20)))}, puis la place libre à gauche de 24.",
                         f"30 : {', '.join(map(str, chemin_abr(c, 30)))}, puis la place libre à droite de 29.", "",
                         f"27 : {', '.join(map(str, chemin_abr(c, 27)))}, puis la place libre à gauche de 29."], t=c, ou="ex08 C2")]
    return exercice(8, "intrus", "Insérer dans un ABR",
                    "Trouver la place d'une nouvelle clé dans un arbre binaire de recherche, en la comparant de la racine jusqu'à une place libre.",
                    ["donnees.arbre.abr", "algo.arbre"], [F, M, C])


def ex09():
    fonc_f = "def f(a):\n    if a is None:\n        return 0\n    return 1 + f(a.gauche)"
    tf = arbre("f9", T(6, T(3), T(9, T(7, T(8)))))
    code_f = fonc_f + "\ne = Noeud(7, Noeud(8))\nd = Noeud(9, e)\na = Noeud(6, Noeud(3), d)"
    lr = num(PRE_NOEUD, 3)
    F = [
        combien(tf, "Que renvoie f(a), pour l'arbre a dessiné ?", None, 2, 0, 8,
                [f"La ligne {lr} n'appelle f que sur un seul côté : lequel ?"],
                "f(a) = 1 + f(a.gauche) : on compte 6, puis 3, puis l'arbre vide sous 3 renvoie 0. 1 + 1 + 0 = 2.",
                "Écris les appels l'un sous l'autre : f(nœud 6), puis f sur son enfant gauche…",
                {"5": "f s'appelle-t-elle aussi sur a.droit ?", "3": f"À la ligne {lr}, f descend-elle à gauche ou à droite ?"},
                code=code_f, verifier="f(a)", pre=PRE_NOEUD, secrets=["renvoie 3"]),
        combien(tf, "Que renvoie f(a.droit), pour l'arbre a dessiné ?", None, 3, 0, 8,
                ["a.droit est le nœud 9 : que vaut son enfant gauche ?"],
                "f compte les nœuds en descendant toujours à gauche : 9, 7, puis 8. Le sous-arbre droit donne plus que l'arbre entier.",
                "Écris les appels l'un sous l'autre, en partant du nœud 9.",
                {"1": "Le nœud 9 a-t-il un enfant gauche ?", "2": "Le nœud 7 a-t-il un enfant gauche ?"},
                code=code_f, verifier="f(a.droit)", pre=PRE_NOEUD),
    ]
    fonc_h = ("def hauteur(a):\n    if a is None:\n        return -1\n    g = hauteur(a.gauche)\n"
              "    d = hauteur(a.droit)\n    return 1 + max(g, d)")
    tm = arbre("m9", T(5, T(2, T(1), T(4)), T(8, None, T(9, T(7)))))
    code_m = fonc_h + "\nu, w = Noeud(1), Noeud(4)\ng = Noeud(2, u, w)\ne = Noeud(9, Noeud(7))\nd = Noeud(8, None, e)\na = Noeud(5, g, d)"
    plus_un = "Que renvoie hauteur(None) ? Et donc une feuille ?"
    M = [
        combien(tm, "Que renvoie hauteur(a.gauche), pour l'arbre a dessiné ?", None, 1, 0, 8,
                ["Que renvoie hauteur sur une feuille ? Calcule-le avec le cas de base."],
                "Les feuilles 1 et 4 renvoient 1 + max(−1, −1) = 0 ; le nœud 2 renvoie 1 + max(0, 0) = 1.",
                "Commence par les feuilles : que renvoie hauteur sur une feuille ?",
                {"2": plus_un}, code=code_m, verifier="hauteur(a.gauche)", pre=PRE_NOEUD),
        combien(tm, "Que renvoie hauteur(a.droit), pour l'arbre a dessiné ?", None, 2, 0, 8,
                ["8 n'a pas d'enfant gauche : que renvoie l'appel sur ce côté vide ?"],
                "7 renvoie 0 ; 9 renvoie 1 + max(0, −1) = 1 ; 8 renvoie 1 + max(−1, 1) = 2.",
                "Remonte depuis la feuille 7 : que renvoie chaque appel ?",
                {"3": plus_un}, code=code_m, verifier="hauteur(a.droit)", pre=PRE_NOEUD),
        combien(tm, "Que renvoie hauteur(a), pour l'arbre a dessiné ?", None, 3, 0, 8,
                ["max garde le plus grand des deux côtés : lequel est le plus haut ?"],
                "La racine renvoie 1 + max(hauteur à gauche, hauteur à droite). Le côté qui a le plus de nœuds en largeur n'est pas forcément le plus haut.",
                "Calcule ce que renvoient les deux sous-arbres de la racine, puis la dernière ligne.",
                {"4": plus_un, "2": "max garde-t-il le côté gauche, ou le plus grand des deux ?"},
                code=code_m, verifier="hauteur(a)", pre=PRE_NOEUD),
    ]
    fonc_c = "def f(a):\n    if a is None:\n        return 1\n    g = f(a.gauche)\n    d = f(a.droit)\n    return g + d"
    tc = arbre("c9", T(4, T(2, None, T(3)), T(8, T(6, T(5)), T(9))))
    code_c = fonc_c + "\ng = Noeud(2, None, Noeud(3))\ne = Noeud(6, Noeud(5))\nd = Noeud(8, e, Noeud(9))\na = Noeud(4, g, d)"
    lb = num(PRE_NOEUD, 2)
    n = taille(tc)
    C = [
        combien(None, "Que renvoie f(Noeud(5)), une feuille ?", None, 2, 0, 6,
                [f"Une feuille a deux sous-arbres vides : que renvoie la ligne {lb} pour chacun ?"],
                "f(None) renvoie 1 : sur une feuille, g et d valent 1, et f renvoie 1 + 1 = 2.",
                "Écris les deux appels sur les sous-arbres vides, puis la dernière ligne.",
                {"1": "Une feuille a-t-elle un seul sous-arbre vide, ou deux ?", "0": f"Que renvoie la ligne {lb} ?"},
                code=code_c, verifier="f(Noeud(5))", pre=PRE_NOEUD),
        combien(tc, "Que renvoie f(a.gauche), pour l'arbre a dessiné ?", None, 3, 0, 10,
                ["a.gauche est le nœud 2 : combien d'arbres vides y a-t-il sous lui, en tout ?"],
                "2 a un côté vide (1) et une feuille 3 (2) : 1 + 2 = 3.",
                "Remonte depuis les arbres vides : chacun renvoie 1.",
                {"2": "Le côté gauche de 2 est vide : que renvoie f sur lui ?"},
                code=code_c, verifier="f(a.gauche)", pre=PRE_NOEUD),
        combien(tc, "Que renvoie f(a), pour l'arbre a dessiné ?", None, n + 1, 0, 14,
                ["f n'ajoute rien pour un nœud : seuls les arbres vides comptent. Combien y en a-t-il sous les feuilles et les nœuds à un enfant ?"],
                f"f compte les arbres vides : {n + 1} pour un arbre de {n} nœuds. Un arbre binaire a toujours un vide de plus que de nœuds.",
                "Compte les arbres vides sur le dessin : deux sous une feuille, un sous un nœud qui n'a qu'un enfant.",
                {str(n): "f compte-t-elle les nœuds, ou ajoute-t-elle seulement ce que renvoient les arbres vides ?"},
                code=code_c, verifier="f(a)", pre=PRE_NOEUD),
    ]
    return exercice(9, "combien", "Que renvoie la fonction ?",
                    "Lire une fonction récursive sur un arbre : son cas de base, ses appels sur les sous-arbres, ce qu'elle renvoie.",
                    ["donnees.arbre", "algo.arbre", "prog.recursivite"], [F, M, C], pre=PRE_NOEUD)


def ex10():
    taille_ok = ["def taille(a):", "    if a is None:", "        return 0", "    g = taille(a.gauche)",
                 "    d = taille(a.droit)", "    return 1 + g + d"]
    haut_ok = ["def hauteur(a):", "    if a is None:", "        return -1", "    g = hauteur(a.gauche)",
               "    d = hauteur(a.droit)", "    return 1 + max(g, d)"]

    def avec(l, i, x):
        l = list(l)
        l[i] = x
        return l
    tf = arbre("f10", T(8, T(3, T(1), T(5)), T(9)))
    bf = ["u, w = Noeud(1), Noeud(5)", "g = Noeud(3, u, w)", "a = Noeud(8, g, Noeud(9))", "print(taille(a))"]
    F = [
        erreur(f"La fonction taille doit renvoyer le nombre de nœuds. Afficher la taille de l'arbre dessiné : {taille(tf)}.",
               avec(taille_ok, 2, "        return 1") + bf, 2, "        return 0", ["        return -1", "        return None"],
               "L'arbre vide n'a aucun nœud : taille(None) renvoie 0. Avec 1, chaque arbre vide comptait pour un nœud de plus.",
               ["Combien de nœuds a l'arbre vide ? Que doit donc renvoyer taille(None) ?"], t=tf, ou="ex10 F1",
               autres_lignes=[(5, "    return g + d")]),
    ]
    tm1 = arbre("m10", T(6, T(4, None, T(5, None, T(2))), T(1)))
    tm2 = arbre("n10", T(7, T(2, T(1)), T(9, None, T(8))))
    bm1 = ["e = Noeud(5, None, Noeud(2))", "g = Noeud(4, None, e)", "a = Noeud(6, g, Noeud(1))", "print(hauteur(a))"]
    bm2 = ["g = Noeud(2, Noeud(1))", "d = Noeud(9, None, Noeud(8))", "a = Noeud(7, g, d)", "print(taille(a))"]
    M = [
        erreur(f"La fonction hauteur doit compter les arêtes, comme dans le cours : une feuille a une hauteur 0. "
               f"Afficher la hauteur de l'arbre dessiné : {hauteur(tm1)}.",
               avec(haut_ok, 2, "        return 0") + bm1, 2, "        return -1", ["        return 1", "        return None"],
               "Avec la convention du cours, l'arbre vide a une hauteur −1 : une feuille renvoie alors 1 + max(−1, −1) = 0. Avec 0, on comptait les nœuds au lieu des arêtes.",
               ["Que doit renvoyer hauteur sur une feuille ? Et donc sur l'arbre vide, un étage plus bas ?"], t=tm1, ou="ex10 M1",
               autres_lignes=[(5, "    return max(g, d)")]),
        erreur(f"Afficher la taille de l'arbre dessiné : {taille(tm2)}.",
               avec(taille_ok, 5, "    1 + g + d") + bm2, 5, "    return 1 + g + d", ["    print(1 + g + d)", "    return g + d"],
               "Sans return, la fonction calcule 1 + g + d puis le perd : elle renvoie None. L'appel au-dessus essaie alors d'ajouter None à un nombre.",
               ["Le message parle d'un None dans une addition : d'où vient ce None ? Que renvoie une fonction sans return ?"], t=tm2, ou="ex10 M2",
               autres_lignes=[(3, "    g = taille(a.gauche) or 0")]),
    ]
    tc1 = arbre("p10", T(4, T(2), T(7, T(6, None, T(5)))))
    tc2 = arbre("q10", T(6, T(5), T(9, None, T(8, None, T(7)))))
    tc3 = arbre("r10", T(2, T(1), T(5, T(4, T(3)), T(6))))
    bc1 = ["e = Noeud(6, None, Noeud(5))", "d = Noeud(7, e)", "a = Noeud(4, Noeud(2), d)", "print(taille(a))"]
    bc2 = ["c = ArbreBinaire(8)", "c.droit = ArbreBinaire(7)", "d = ArbreBinaire(9, None, c)",
           "a = ArbreBinaire(6, None, d)", "a.gauche = ArbreBinaire(5)", "print(hauteur(a))"]
    bc3 = ["e = Noeud(4, Noeud(3))", "d = Noeud(5, e, Noeud(6))", "a = Noeud(2, Noeud(1), d)", "print(taille(a))"]
    C = [
        erreur(f"Afficher la taille de l'arbre dessiné : {taille(tc1)}.",
               avec(taille_ok, 3, "    g = taille(a)") + bc1, 3, "    g = taille(a.gauche)", ["    g = taille(a.droit)", "    g = a.gauche"],
               "taille(a) s'appelait sur le même arbre, sans jamais descendre : les appels ne s'arrêtaient pas, jusqu'à ce que Python abandonne. Chaque appel doit recevoir un arbre plus petit.",
               ["Chaque appel récursif reçoit-il un arbre plus petit ? Lequel ne descend pas ?"], t=tc1, ou="ex10 C1",
               autres_lignes=[(4, "    d = taille(a.gauche)")]),
        erreur(f"Afficher la hauteur de l'arbre dessiné : {hauteur(tc2)}. " + AUTRE_NOM,
               avec(haut_ok, 5, "    return 1 + g + d") + bc2, 5, "    return 1 + max(g, d)", ["    return max(g, d)", "    return 1 + min(g, d)"],
               "La hauteur suit le plus long chemin : elle garde le plus haut des deux côtés, max(g, d). Additionner g et d mélange les deux côtés, comme pour la taille.",
               ["La hauteur additionne-t-elle les deux côtés, ou garde-t-elle le plus long chemin ?"], t=tc2, pre=PRE_AB, ou="ex10 C2",
               autres_lignes=[(3, "    g = hauteur(a.droit)"), (4, "    d = hauteur(a.gauche)")]),
        erreur(f"Afficher la taille de l'arbre dessiné : {taille(tc3)}.",
               avec(taille_ok, 1, "    if a.gauche is None:") + bc3, 1, "    if a is None:", ["    if a == 0:", "    if a.valeur is None:"],
               "Le cas de base est l'arbre vide : a is None. En testant a.gauche, la fonction finit par être appelée sur None, qui n'a pas d'attribut gauche.",
               ["Quel est le cas de base d'une fonction récursive sur un arbre ?"], t=tc3, ou="ex10 C3",
               autres_lignes=[(2, "        return 1")]),
    ]
    return exercice(10, "erreur", "La fonction récursive qui se trompe",
                    "Trouver et corriger l'erreur d'une fonction récursive sur un arbre : cas de base, appels, valeur renvoyée.",
                    ["donnees.arbre", "algo.arbre", "prog.recursivite", "prog.debogage"], [F, M, C], pre=PRE_NOEUD)


# ------------------------------------------------------------------ typographie

TEXTES = {"titre", "objectif", "texte", "consigne", "explication", "aides", "retours", "but", "retour", "options", "entetes"}
NBSP = chr(0xA0)


def ins(s):
    for signe in "?:!;":
        s = s.replace(" " + signe, NBSP + signe)
    return s


def insecables(o, cle=None):
    """Typographie : une espace insécable avant « ? », « : », « ! » et « ; » dans les textes lus (jamais dans le code)."""
    if isinstance(o, str):
        return ins(o) if cle in TEXTES else o
    if isinstance(o, list):
        if cle == "options":  # options d'une sortie : du code affiché, sauf dans un « pourquoi »
            return o
        return [insecables(x, cle) for x in o]
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k == "cartes":
                out[k] = [dict(c, texte=ins(c["texte"]), retour=ins(c["retour"])) for c in v]
            elif k == "pourquoi":
                out[k] = {"options": [ins(x) for x in v["options"]], "bonne": v["bonne"], "retours": [ins(x) for x in v["retours"]]}
            elif k == "retours_par_reponse":
                out[k] = {kk: ins(vv) for kk, vv in v.items()}
            elif k in ("niveaux", "items", "exercices"):
                out[k] = insecables(v, k)
            elif k in TEXTES and k != "options":
                out[k] = insecables(v, k)
            else:
                out[k] = v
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
    for a in AVIS:
        print("avis :", a)
    if "--durees" in sys.argv:
        print("\n".join(DUREES))
    for e in ECHECS:
        print("ÉCHEC", e)
    n = sum(len(nv["items"]) for ex in b["exercices"] for nv in ex["niveaux"])
    print(f"{len(b['exercices'])} exercices, {n} questions, {len(FORMES)} formes d'arbres différentes, {len(ECHECS)} échec(s)")
    for ex in b["exercices"]:
        print(f"  {ex['id']} {ex['type']:9s} {ex['titre']} : " + ", ".join(f"{len(nv['items'])} q. {nv['duree']} min" for nv in ex["niveaux"]))
    if "--ecrire" in sys.argv and not ECHECS:
        with open(SORTIE, "w", encoding="utf-8") as fh:
            json.dump(b, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("écrit :", os.path.relpath(SORTIE, RACINE))
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
