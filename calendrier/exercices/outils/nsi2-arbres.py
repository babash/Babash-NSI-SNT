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
  - un retour par réponse (« retours_par_reponse ») n'est jamais la bonne réponse ;
  - T423 (Critique T422) : R-C8, aucune règle fausse du type « tout en bas à gauche » (regles_vraies) ; R-C9, un nom
    n'est pas à la fois une variable de la fonction et du programme (noms_ok, par ast) ; R-C10, aucun numéro de
    ligne cité (et, en « erreur », aucun numéro du programme) n'est une valeur de nœud ou la réponse ; R-C11, chaque
    place fausse du « pourquoi » d'un intrus laisse l'élément intrus (intrus_abr) ; R-C12, la durée compte 3 s par
    appel récursif à suivre, sans plafond ; R-C13, un Costaud n'est pas plus court que son Moyen ; R-C15, les
    lignes de « compléter » mesurées pièce posée (28 caractères ; 12 lignes au plus, 10 en « compléter ») ; D16,
    des secrets tirés de la réponse (secrets_calcules) ; D13, aucune reprise d'un programme ou d'une erreur de la
    banque publiée « Structures de données » (reprises).
  - T427 (Critique T424) : R-C17, aucune erreur « trouve l'erreur » déjà corrigée dans le TD des arbres (ses pages
    HTML, lues à chaque passage) ni dans « Structures de données », comparée par le sens : fonction oubliée,
    variables locales remplacées par leur appel, gauche et droite échangées (reprises_td) ; R-C19, deux vrai ou faux
    d'un même niveau ne portent pas la même suite ; R-C20, les secrets cherchés aussi en lettres (« trois arêtes »)
    et sous la forme « est de 3 ». R-C18 (un retour par réponse vrai pour toutes les causes de cette réponse, relu
    précédé de « Ce n'est pas … ») se relit à la main.
  - T432 (Critique T430), des contrôles qui lisent la banque écrite, et se rejouent sur une autre version avec
    « --controler fichier.json » : R-C21, deux options ne font jamais la même chose (sortie, message, arbre laissé, et
    la fonction essayée sur deux arbres d'essai), et la bonne pièce n'est pas la seule de sa sorte (options_equivalentes) ;
    R-C23, toute écriture « d'un sujet » est celle d'un sujet réel du site, relue dans la page de son TD type bac, nommée
    par sa référence, et deux exercices n'emploient pas les fonctions du même sujet (sujets_reels) ; R-C24, une
    affirmation sur un ABR a la même réponse quelle que soit la place des clés égales (conventions_abr) ; R-C25, une
    forme de 4 nœuds au plus jamais deux fois dans un exercice, au plus dans deux exercices (formes_reprises) ; R-C26,
    les clés « 3 nœuds », « 3 noeuds », « hauteur 3 » d'une sortie à taper (cles_unites) ; R-C27, les phrases déjà
    refusées par une critique (phrases_refusees). R-C22 est dans le barème : les appels récursifs d'une sortie, et toute
    écriture d'un côté (fg, sag, filsgauche(…)…).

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


def chemin_long(t):
    """Un plus long chemin depuis la racine (le premier trouvé à gauche), en étiquettes."""
    if t is None:
        return []
    g, d = chemin_long(t.g), chemin_long(t.d)
    return [str(t.v)] + (g if len(g) >= len(d) else d)


def suite(lst):
    return " ".join(map(str, lst))


# T432 (Critique T430, I5, R-C24) : la place des clés égales. Le cours dit « clés toutes différentes » ; le sujet du TD
# type bac des ABR (22-NSIJ2LR1) met les clés égales à droite (« supérieures ou égales »), d'autres sujets à gauche.
# Une affirmation sur un ABR doit avoir la même réponse dans les trois conventions : CONVENTION les fait changer.
CONVENTIONS = ("toutes différentes", "égales à droite", "égales à gauche")
CONVENTION = {"c": CONVENTIONS[0]}


def _hors(v, lo, hi):
    """La clé v sort-elle de l'encadrement donné par ses ancêtres (lo : un ancêtre dont elle est à droite ; hi : à gauche) ?"""
    c = CONVENTION["c"]
    trop_bas = lo is not None and (v < lo if c == "égales à droite" else v <= lo)
    trop_haut = hi is not None and (v > hi if c == "égales à gauche" else v >= hi)
    return trop_bas or trop_haut


def est_abr(t, lo=None, hi=None):
    if t is None:
        return True
    if _hors(t.v, lo, hi):
        return False
    return est_abr(t.g, lo, t.v) and est_abr(t.d, t.v, hi)


def mal_placees(t, lo=None, hi=None):
    """T428 : les clés qui ne respectent pas l'encadrement donné par TOUS leurs ancêtres (pas seulement le parent)."""
    if t is None:
        return []
    faute = _hors(t.v, lo, hi)
    return ([t.v] if faute else []) + mal_placees(t.g, lo, t.v) + mal_placees(t.d, t.v, hi)


def localement_ordonne(t):
    """Chaque enfant gauche est plus petit que son parent, chaque enfant droit plus grand (la vérification fausse)."""
    return all((n.g is None or n.g.v < n.v) and (n.d is None or n.d.v > n.v) for n in t.noeuds())


def remplace(t, x, v):
    """Une copie de t où l'étiquette x devient v."""
    return None if t is None else T(v if t.v == x else t.v, remplace(t.g, x, v), remplace(t.d, x, v))


def possibles(t, x="?", haut=100):
    """Les entiers de 1 à haut − 1 que peut valoir la clé x pour que t soit un ABR (clés toutes différentes) :
    calculés par essai de chaque valeur, pas par la règle."""
    cles = {n.v for n in t.noeuds() if n.v != x}
    distinctes = CONVENTION["c"] == CONVENTIONS[0]
    return [v for v in range(1, haut) if (v not in cles or not distinctes) and est_abr(remplace(t, x, v))]


def hauteurs_possibles(nmax=64):
    """T428 : les hauteurs possibles d'un arbre binaire de n nœuds, pour n de 0 à nmax, par énumération : un arbre est
    vide (hauteur −1) ou une racine et deux sous-arbres de tailles k et n − 1 − k, eux-mêmes possibles. Aucune formule :
    le contrôle des cartes de l'ex. 13 en dépend, et ce calcul sert à vérifier la règle de l'explication."""
    h = {0: {-1}}
    for n in range(1, nmax + 1):
        h[n] = {1 + max(a, b) for k in range(n) for a in h[k] for b in h[n - 1 - k]}
    return h


HAUTEURS = hauteurs_possibles()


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
# T432 (Critique T430, I4, R-C23) : « l'écriture du sujet » est celle d'un sujet RÉEL, présent sur le site (ses TD type
# bac), reprise à la lettre et nommée avec sa référence ; jamais une écriture inventée (T428 avait écrit une classe
# Arbre(e, fg, fd) et des fonctions fils_gauche, fils_droit qu'aucun sujet du site n'emploie). Chaque sujet employé est
# décrit dans SUJETS : la page du TD type bac qui en reprend l'énoncé, et les écritures qu'on en prend ; le contrôle
# sujets_reels() relit ces pages à chaque passage. Deux exercices n'emploient pas la même interface (l'ex. 18 Costaud ne
# redemande pas celle de l'ex. 15).
TD_BAC = os.path.join(RACINE, "nsi-terminale", "fichiers")
SUJETS = {
    # bac 2022, Métropole, jour 2, exercice 1 (TD type bac des ABR, feuille 2) : la hauteur en nœuds, la classe Noeud(g, v, d)
    "22-NSIJ2ME1": {"page": "td-bac-abr/feuille-2.html", "lieu": "bac 2022, Métropole",
                    "ecritures": ["def __init__(self, g, v, d):", "On convient que la hauteur d’un arbre ne contenant qu’un "
                                  "nœud vaut 1 et la hauteur de l’arbre vide vaut 0"],
                    "fonctions": []},
    # bac 2022, La Réunion et Mayotte, jour 2, exercice 4 (TD type bac des ABR, feuille 1) : billet, filsgauche, filsdroit
    "22-NSIJ2LR1": {"page": "td-bac-abr/index.html", "lieu": "bac 2022, La Réunion et Mayotte",
                    "ecritures": ["billet(a)", "filsgauche(a)", "filsdroit(a)", "si a est null"],
                    "fonctions": ["billet", "filsgauche", "filsdroit"]},
    # bac 2022, Métropole, jour 1, exercice 4 (TD type bac des arbres, feuille 1) : est_vide, valeur_racine, arbre_gauche…
    "22-NSIJ1ME1": {"page": "td-bac-arbres/index.html", "lieu": "bac 2022, Métropole",
                    "ecritures": ["est_vide(arbre)", "valeur_racine(arbre)", "arbre_gauche(arbre)", "arbre_droit(arbre)"],
                    "fonctions": ["est_vide", "valeur_racine", "arbre_gauche", "arbre_droit"]},
}
# La classe du sujet 22-NSIJ2ME1, à la lettre (« def __init__(self, g, v, d): ») : la valeur est le DEUXIÈME paramètre.
PRE_ME1 = {"titre": "la classe Noeud du sujet 22-NSIJ2ME1",
           "code": "\n".join(["class Noeud:", "    def __init__(self, g, v, d):", "        self.gauche = g",
                              "        self.valeur = v", "        self.droit = d"])}
# Les fonctions du sujet 22-NSIJ1ME1 (« valeur_racine(arbre) : renvoie la valeur numérique de la racine de arbre ;
# arbre_gauche(arbre) : renvoie le sous arbre gauche de arbre ; arbre_droit(arbre)… »), écrites comme le TD type bac
# des arbres les écrit pour la machine (la classe du cours, l'arbre vide None) : ex. 15 Moyen 1.
PRE_NSIJ1ME1 = {"titre": "la classe Noeud et l'interface du sujet",
                "code": NOEUD + "\n" + "\n".join(["def valeur_racine(arbre):", "    return arbre.valeur",
                                                   "def arbre_gauche(arbre):", "    return arbre.gauche",
                                                   "def arbre_droit(arbre):", "    return arbre.droit"])}
# Les fonctions du sujet 22-NSIJ2LR1 (« La fonction filsgauche(a) retourne le sous arbre gauche du nœud a et null si le
# nœud a n'a pas de fils gauche… billet(a) retourne la première valeur du nœud a (c'est-à-dire le numéro du billet) ») :
# un nœud n'a ici qu'une valeur, le numéro du billet ; null s'écrit None. Pour vérifier les paires du mémo de l'ex. 18
# par exécution (pas un préambule affiché). Ses noms sont courts : une carte de mémo fait le tiers de 320 px, et
# « valeur_racine(a) » s'y coupait au milieu du mot (vu à l'écran, T432).
ESSAI_LR1 = ("def billet(a):\n    return a.valeur\ndef filsgauche(a):\n    return a.gauche\n"
             "def filsdroit(a):\n    return a.droit\n")


def ref_sujet(ref):
    """« le sujet 22-NSIJ2LR1 (bac 2022, La Réunion et Mayotte) »."""
    return f"le sujet {ref} ({SUJETS[ref]['lieu']})"


def code_de(pre):
    return pre["code"] if pre else None


def num(pre, i):
    """Le numéro affiché de la ligne d'indice i du code (le préambule est numéroté avant lui)."""
    return CE.lignes_pre(code_de(pre)) + i + 1


def executer(code, pre=None):
    return CE.executer_python(CE.programme(code_de(pre), code))


SUITE_LISTE = ("\ndef _s(n):\n    return None if n is None else [n.{v}, _s(n.{g}), _s(n.{d})]\n"
               "import json as _j\nprint(_j.dumps(_s({var})))")


def construit(code, t, var="a", pre=PRE_NOEUD):
    """Le code construit-il bien l'arbre t dans la variable var ? (La classe du sujet 22-NSIJ2ME1 a les mêmes noms
    d'attributs que celle du cours : valeur, gauche, droit ; seul l'ordre des paramètres change.)"""
    out, err = CE.executer_python(CE.programme(code_de(pre), code), SUITE_LISTE.format(var=var, v="valeur", g="gauche", d="droit"))
    if err:
        return exiger(False, f"le code ne s'exécute pas : {err}\n{code}")
    derniere = out.splitlines()[-1]
    return exiger(json.loads(derniere) == t.liste(), f"le code ne construit pas l'arbre dessiné : {derniere} au lieu de {t.liste()}\n{code}")


# les formes déjà prises : forme -> nom de l'arbre (un même arbre peut servir plusieurs fois dans un niveau)
FORMES = {}


def arbre(nom, t):
    f = t.forme()
    # T428 : un arbre de 4 nœuds au plus peut reprendre une forme déjà dessinée (il n'y en a que 14), avec d'autres
    # étiquettes : c'est le cas des « compléter », dont les 10 lignes ne laissent que deux lignes pour construire l'arbre.
    petit_autre = taille(t) <= 4 and f in FORMES and sorted(map(str, (n.v for n in t.noeuds()))) != \
        sorted(map(str, (n.v for n in FORMES[f][1].noeuds())))
    if f in FORMES and FORMES[f][0] != nom and not petit_autre:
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

def lignes_ok(code, ou, maxi=12):
    """28 caractères au plus par ligne (une ligne plus longue passe sur 2 lignes à 320 px : T423, R-C15, refusée),
    et 12 lignes au plus (10 en « compléter »), sans compter le préambule (LISEZMOI des banques, règle 9)."""
    lignes = code.split("\n")
    exiger(len(lignes) <= maxi, f"{ou} : {len(lignes)} lignes de code ({maxi} au plus)")
    for l in lignes:
        if len(l) > 28:
            exiger(False, f"{ou} : ligne de {len(l)} caractères (28 au plus, elle passerait sur 2 lignes à 320 px) : {l}")


# ------------------------------------------------------------------ R-C9 : un nom, un seul sens (Critique T422, I2)

def noms_ok(code, ou):
    """Dans un programme, une variable du programme principal ne porte pas le nom d'une variable locale d'une
    fonction (g et d de hauteur, qui sont des nombres, ne désignent pas aussi des nœuds). Le paramètre a, un arbre
    dans la fonction comme dehors, garde un seul sens : il n'est pas compté."""
    import ast
    try:
        arbre_ast = ast.parse(code)
    except SyntaxError:
        return
    dehors, dedans = set(), set()
    for n in arbre_ast.body:
        if isinstance(n, ast.FunctionDef):
            params = {x.arg for x in n.args.args}
            for m in ast.walk(n):
                if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store) and m.id not in params:
                    dedans.add(m.id)
        else:
            for m in ast.walk(n):
                if isinstance(m, ast.Name) and isinstance(m.ctx, ast.Store):
                    dehors.add(m.id)
    commun = dehors & dedans
    exiger(not commun, f"{ou} : {', '.join(sorted(commun))} désigne à la fois une variable de la fonction et une variable du programme (R-C9)")


# ------------------------------------------------------------------ fabriques de questions

def item(q, pre, secrets=(), appels=()):
    """Marque une question : son préambule effectif (pour l'exercice), ses « secrets » (R-C1 : écrits à la main, en
    plus de ceux que le script tire de la réponse, voir secrets_calcules) et les appels récursifs qu'il faut suivre
    pour y répondre (R-C12, pour la durée)."""
    q["_pre"] = pre
    q["_secrets"] = list(secrets)
    q["_appels"] = list(appels)
    code = q.get("code") or ("\n".join(q["lignes"]) if "lignes" in q else None)
    if code:
        noms_ok(code, str(q.get("texte") or q.get("but") or code[:30]))
    return q


APPELS = """
import sys as _sys, json as _j
def _s(n):
    return None if n is None else [n.valeur, _s(n.gauche), _s(n.droit)]
_vus = []
def _t(f, e, x):
    if e == "call" and f.f_code.co_name in {noms!r}:
        _vus.append([f.f_code.co_name, _s(f.f_locals.get("a"))])
_sys.settrace(_t)
_r = {expr}
_sys.settrace(None)
print(_j.dumps(_vus))"""


def appels_suivis(code, pre, expr):
    """Les appels des fonctions du programme que fait l'expression : [nom, sous-arbre en liste] dans l'ordre."""
    import ast
    noms = {n.name for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)}
    if not noms:
        return []
    out, err = CE.executer_python(CE.programme(code_de(pre), code), APPELS.format(noms=noms, expr=expr))
    exiger(err is None, f"appels de {expr} : {err}")
    return [json.dumps(x) for x in json.loads(out.splitlines()[-1])] if err is None else []


# T432 (Critique T430, I1, R-C22) : R-C12 vaut aussi pour une sortie dont la réponse est ce que renvoie une fonction
# récursive : les appels que fait le programme entier (toutes ses lignes après les fonctions), relevés en l'exécutant.
APPELS_PROGRAMME = """import sys as _sys, json as _j
def _s(n):
    if n is None:
        return None
    v = getattr(n, "valeur", getattr(n, "etiquette", None))
    g = getattr(n, "gauche", getattr(n, "fg", getattr(n, "sag", None)))
    return [v, _s(g), _s(getattr(n, "droit", getattr(n, "fd", getattr(n, "sad", None))))]
_vus = []
def _t(f, e, x):
    if e == "call" and f.f_code.co_name in {noms!r}:
        _vus.append([f.f_code.co_name, _s(f.f_locals.get("a"))])
_sys.settrace(_t)
"""


def appels_programme(code, pre):
    """Les appels des fonctions du programme pendant toute son exécution : [nom, sous-arbre en liste] (vide sans fonction)."""
    import ast
    noms = {n.name for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)}
    if not noms:
        return []
    prog = CE.programme(code_de(pre), APPELS_PROGRAMME.format(noms=noms) + code)
    out, err = CE.executer_python(prog, "\n_sys.settrace(None)\nprint(_j.dumps(_vus))")
    exiger(err is None, f"appels du programme : {err}")
    return [json.dumps(x) for x in json.loads(out.splitlines()[-1])] if err is None else []


# T432 (R-C22) : toute écriture d'un côté compte comme .gauche et .droit (attributs d'une autre classe, fonctions ou méthodes
# d'un sujet) dans le barème de la sortie à choix (+ 6 s par côté de la dernière ligne).
COTES = re.compile(r"\.(?:gauche|droit|fg|fd|sag|sad)\b|\b(?:filsgauche|filsdroit|fils_gauche|fils_droit|arbre_gauche|"
                   r"arbre_droit)\(|\.(?:sg|sd)\(\)")


VF_ABR = []  # T432 (R-C24) : les affirmations de l'ex. 12, recalculées dans les trois conventions des clés égales


def vf(t, texte, test, attendu, explication, secrets=()):
    r = bool(test(t))
    VF_ABR.append((t, texte, test))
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
    return item(q, pre, secrets, appels_suivis(code, pre, verifier) if code is not None else ())


def sortie(code, juste, fausses, aides, t=None, var="a", pre=PRE_NOEUD, consigne=None, ou=""):
    """fausses : [(option, retour)] ; juste : (option, retour). La sortie réelle doit être l'option juste."""
    lignes_ok(code, ou)
    exiger(consigne is None or len(consigne) <= 120, f"{ou} : consigne de {len(consigne or '')} caractères (120 au plus)")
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
    return item(q, pre, appels=appels_programme(code, pre))


def sortie_tapee(code, reponse, explication, aides, retour, par_reponse=None, pre=PRE_NOEUD, consigne=None, ou="", t=None):
    lignes_ok(code, ou)
    exiger(consigne is None or len(consigne) <= 120, f"{ou} : consigne de {len(consigne or '')} caractères (120 au plus)")
    if t is not None:
        construit(code, t, "a", pre)
    out, err = executer(code, pre)
    exiger(err is None and out == reponse, f"{ou} : le programme affiche {out!r} ({err}), réponse prévue {reponse!r}")
    q = {"code": code, "reponse": reponse, "explication": explication, "aides": aides, "retour": retour}
    if par_reponse:
        for k in par_reponse:
            exiger(CE.norm_reponse(k) != CE.norm_reponse(reponse), f"{ou} : retour par réponse « {k} » = la réponse")
        q["retours_par_reponse"] = par_reponse
    if consigne:
        q = {"consigne": consigne, **q}
    if t is not None:
        q["arbre"] = t.dessin()
    return item(q, pre, appels=appels_programme(code, pre))


def variantes(l, prog=()):
    """T428 (R-C5 renforcé, proposé en T427) : les corrections plausibles d'une ligne, essayées systématiquement sur toutes
    les AUTRES lignes d'une « trouve l'erreur » : gauche et droit échangés (un à un, puis tous) ; un maillon .gauche ou
    .droit retiré, ou ajouté après un autre ou avant .valeur ; un None retiré, ou ajouté après la valeur d'un Noeud ; un
    cas de base changé (0, 1, −1) ; max et min échangés ; une somme et un max échangés ; dans une fonction, une variable
    locale passée à la fonction (« g » devient « taille(g) », le cas manqué en T427)."""
    out = set()
    fonctions = re.findall(r"^def (\w+)\(", "\n".join(prog), re.M)
    locales = set(re.findall(r"^\s+(\w+) = ", "\n".join(prog), re.M))
    if fonctions and l.startswith(" "):
        for v in locales:
            for m in re.finditer(rf"(?<![\w.])\b{v}\b(?!\s*=[^=])", l):
                out.add(l[:m.start()] + f"{fonctions[0]}({v})" + l[m.end():])
    occ = list(re.finditer(r"\b(gauche|droit)\b", l))
    for m in occ:
        out.add(l[:m.start()] + ("droit" if m.group(1) == "gauche" else "gauche") + l[m.end():])
    if len(occ) > 1:
        out.add(l.replace("gauche", "\0").replace("droit", "gauche").replace("\0", "droit"))
    for m in re.finditer(r"\.(gauche|droit)\b", l):
        out.add(l[:m.start()] + l[m.end():])
        for c in ("gauche", "droit"):
            out.add(l[:m.end()] + "." + c + l[m.end():])
    for m in re.finditer(r"\b([A-Za-z_]\w*)(?=\.(?:valeur|etiquette|gauche|droit)\b)", l):
        if m.group(1) not in ("self",):
            for c in ("gauche", "droit"):
                out.add(l[:m.end()] + "." + c + l[m.end():])
    for m in re.finditer(r"None, ", l):
        out.add(l[:m.start()] + l[m.end():])
    for m in re.finditer(r"\b(?:Noeud|ArbreBinaire|Arbre)\((?:-?\w+|\"\w+\"), ", l):
        out.add(l[:m.end()] + "None, " + l[m.end():])
    for x, y in (("return 0", "return 1"), ("return 0", "return -1"), ("return -1", "return 0"), ("return 1", "return 0"),
                 ("max(", "min("), ("min(", "max(")):
        if x in l:
            out.add(l.replace(x, y))
    m = re.search(r"\b(\w+) \+ (\w+)$", l)
    if m:
        out.add(l[:m.start()] + f"max({m.group(1)}, {m.group(2)})")
    m = re.search(r"max\((\w+), (\w+)\)$", l)
    if m:
        out.add(l[:m.start()] + f"{m.group(1)} + {m.group(2)}")
    out.discard(l)
    return sorted(out)


VARIANTES_ESSAYEES = [0]


def erreur(but, lignes, ligne, juste, fausses, explication, aides, t=None, var="a", pre=PRE_NOEUD, ou="",
           autres_lignes=()):
    """lignes : le programme fautif ; juste : la bonne correction de la ligne d'indice « ligne ».
    autres_lignes : [(indice, correction)] des corrections d'une AUTRE ligne qu'un·e élève pourrait tenter :
    le script vérifie qu'aucune ne donne le résultat attendu (une seule ligne à corriger, R-C5)."""
    lignes_ok("\n".join(lignes), ou)
    lignes_ok("\n".join([juste] + list(fausses)), ou + " (corrections)")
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
    # R-C5 renforcé : chaque autre ligne, remplacée par chacune de ses variantes plausibles
    for i, l in enumerate(lignes):
        if i == ligne:
            continue
        for alt in variantes(l, lignes):
            c = list(lignes)
            c[i] = alt
            o, e = executer("\n".join(c), pre)
            VARIANTES_ESSAYEES[0] += 1
            exiger(e is not None or o != affiche, f"{ou} : corriger la ligne {num(pre, i)} en « {alt.strip()} » suffit aussi (R-C5)")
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
    lignes_ok("\n".join(lignes), ou, maxi=10)
    # R-C15 : chaque ligne se mesure pièce posée, pour chaque pièce proposée (28 caractères dans le jeu)
    for i, x in enumerate(tr):
        for o in x["options"]:
            pieces = [y["options"][y["bonne"]] for y in tr]
            pieces[i] = o
            for l, l0 in zip("\n".join(lignes).format(*pieces).split("\n"), lignes):
                if "{%d}" % i in l0:
                    exiger(len(l) <= 28, f"{ou} : pièce « {o} » posée, ligne de {len(l)} caractères (28 au plus) : {l}")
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


def trace(code, colonnes, visibles, explication, aides, t, construction, var="a", pre=PRE_NOEUD, consigne=None, ou="",
          depart=True):
    """construction : le début du code, qui construit l'arbre dessiné (vérifié par exécution).
    depart=False (T428) : pas de ligne « Avant la boucle » (une variable qui n'existe pas encore avant la boucle)."""
    lignes_ok(code, ou)
    it = {"code": code, "colonnes": colonnes, "depart": depart}
    vus, err = CE.tracer(it, code_de(pre))
    exiger(err is None, f"{ou} : traceur : {err}")
    exiger(all("?" not in l for l in (vus or [])), f"{ou} : une case vaut « ? » (variable pas encore définie)")
    q = {"code": code, "colonnes": colonnes, "depart": depart, "tours": vus or [], "visibles": visibles,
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


def arbre_de(expr, pre=PRE_NOEUD):
    """T428 : l'arbre (classe T) que construit une expression Python (une carte de code), par exécution réelle."""
    out, err = CE.executer_python(CE.programme(code_de(pre), "_x = " + expr), SUITE_LISTE.format(var="_x", v="valeur", g="gauche", d="droit"))
    exiger(err is None, f"carte « {expr} » : {err}")
    def t(l):
        return None if l is None else T(l[0], t(l[1]), t(l[2]))
    return t(json.loads(out.splitlines()[-1])) if err is None else None


def alignement_ok(code, ou):
    """T428 : une expression coupée sur plusieurs lignes reprend sous le premier argument de l'appel qu'elle continue
    (la colonne qui suit la dernière parenthèse encore ouverte) : un alignement faux ferait lire un autre arbre."""
    lignes = code.split("\n")
    for avant, apres in zip(lignes, lignes[1:]):
        pile = []
        for i, ch in enumerate(avant):
            if ch == "(":
                pile.append(i)
            elif ch == ")":
                pile.pop()
        attendu = pile[-1] + 1 if pile else 0
        retrait = len(apres) - len(apres.lstrip(" "))
        exiger(retrait == attendu, f"{ou} : « {apres.strip()} » commence colonne {retrait}, sous un autre appel que le sien (colonne {attendu})")


def associer(consigne, paires, entetes, explication, calcul, pre=PRE_NOEUD, ou=""):
    """T428 : un « associer » dont la gauche est du code qu'on ne fait pas tourner (code_gauche) : un arbre écrit en Python.
    calcul(arbre) -> le texte de droite : chaque paire est vérifiée en reconstruisant l'arbre de la carte (exécution)."""
    exiger(3 <= len(paires) <= 6, f"{ou} : {len(paires)} paires")
    exiger(len({g for g, _ in paires}) == len(paires) and len({d for _, d in paires}) == len(paires), f"{ou} : deux cartes pareilles")
    for g, d in paires:
        lignes_ok(g, ou, maxi=3)
        alignement_ok(g, ou)
        t = arbre_de(g, pre)
        exiger(t is not None and calcul(t) == d, f"{ou} : « {g} » donne « {calcul(t) if t else '?'} », pas « {d} »")
    exiger(all(2 <= len(e) <= 30 for e in entetes), f"{ou} : en-têtes de 2 à 30 caractères")
    return item({"consigne": consigne, "code_gauche": True, "entetes": entetes, "paires": [list(p) for p in paires],
                 "explication": explication}, pre)


def memo(consigne, paires, explication, pre=PRE_NOEUD, ou="", equivalentes=False):
    """T428 : un mémo dont la première carte de chaque paire est du code (code_gauche), 4 ou 6 paires (aucune carte seule
    sur sa ligne à 320 px : Critique T405, D12). equivalentes : la seconde carte est aussi une expression (l'écriture
    d'un sujet) ; le script vérifie alors, sur un arbre d'essai de 7 nœuds, que chaque paire désigne le même objet, et
    qu'aucune carte de gauche ne désigne le même objet qu'une autre carte de droite (une seule façon de tout apparier)."""
    exiger(len(paires) in (4, 6), f"{ou} : {len(paires)} paires (4 ou 6)")
    textes = [x for p in paires for x in p]
    exiger(len(set(textes)) == len(textes), f"{ou} : deux cartes pareilles")
    if equivalentes:
        codes = [p for p in paires if re.match(r"^\w+\(.*\)$", p[1])]
        essai = (ESSAI_LR1 +
                 "a = Noeud(1, Noeud(2, Noeud(4), Noeud(5)), Noeud(3, Noeud(6), Noeud(7)))\n"
                 "g = [" + ", ".join(p[0] for p in codes) + "]\nd = [" + ", ".join(p[1] for p in codes) + "]\n"
                 "print([[x is y or (type(x) is bool and x == y) for y in d] for x in g])")
        out, err = executer(essai, PRE_NOEUD)
        exiger(err is None, f"{ou} : {err}")
        if err is None:
            m = json.loads(out.lower())
            exiger(all(m[i][i] for i in range(len(codes))), f"{ou} : une paire ne désigne pas le même objet : {m}")
            exiger(sum(map(sum, m)) == len(codes), f"{ou} : une carte va avec deux autres : {m}")
    # une carte fait le tiers de 320 px : au-delà de 9 caractères, le code se coupe au milieu d'un mot (vu en T428)
    for g, _ in paires:
        exiger(len(g) <= 9, f"{ou} : carte de code de {len(g)} caractères (9 au plus dans un mémo) : {g}")
    return item({"consigne": consigne, "code_gauche": True, "paires": [list(p) for p in paires], "explication": explication}, pre)


def carte(texte, panier, retour):
    return {"texte": texte, "panier": panier, "retour": retour}


def paniers(consigne, noms, cartes, aides, explication, reflexion=0):
    """reflexion (T428) : les secondes de calcul que demande chaque carte, en plus du barème (voir « la durée »)."""
    exiger(4 <= len(cartes) <= 8 and len({c["texte"] for c in cartes}) == len(cartes), f"paniers « {consigne} » : cartes")
    exiger({c["panier"] for c in cartes} == {0, 1}, f"paniers « {consigne} » : un panier vide")
    for c in cartes:
        exiger(c["retour"].rstrip().endswith("?"), f"paniers : le retour de « {c['texte']} » n'est pas une question")
    q = item({"consigne": consigne, "paniers": noms, "cartes": cartes, "aides": aides, "explication": explication}, None)
    if reflexion:
        q["_reflexion"] = reflexion * len(cartes)
    return q


# ------------------------------------------------------------------ la durée (R-C2), le barème écrit

# Barème repris de la Critique T405 (outils/duree.py), pour un·e élève moyen·ne de terminale au téléphone :
#  - lecture : 2,5 mots par seconde ; l'explication, montrée après chaque réponse, est lue aussi ;
#  - code : 4 s par ligne (le préambule replié ne compte pas : la classe est connue) ; 1 s par ligne quand la
#    question reprend exactement le code de la précédente (il est relu, pas lu) ;
#  - suivre une fonction récursive (R-C12, Critique T422) : 3 s par appel à suivre pour trouver ce que renvoie
#    l'expression demandée, un appel étant une fonction et le sous-arbre qu'elle reçoit (l'arbre vide compris) ;
#    un appel déjà suivi dans le niveau (le même sous-arbre, même dans une autre question) n'est pas recompté.
#    Compté pour « combien » quand la réponse est ce que renvoie une fonction du programme, et (T432, R-C22) pour
#    toute sortie, à choix ou à taper, dont le programme appelle une fonction ; pas pour « erreur »,
#    où l'on cherche la ligne fausse sans dérouler tous les appels ;
#  - un arbre dessiné : 2 s par nœud la première fois, 0,5 s quand le même arbre revient ;
#  - le geste et la réflexion, par type : vrai ou faux 6 s ; combien 1,5 s par nœud compté (6 sans arbre)
#    + 0,6 s par appui ; panier 5 s par carte ; intrus 12 s + pourquoi 10 s ; sortie à choix 12 s
#    (+ 6 s par .gauche ou .droit de la dernière ligne, et, T432, par toute autre écriture d'un côté : .fg, .sag,
#    filsgauche(…), arbre_droit(…), .sg()… ; dans une sortie, une ligne reprise telle quelle, à la même place, de la
#    question précédente compte 1 s, pas 4) ; sortie à taper 25 s ; compléter 12 s par trou ;
#    erreur 15 s (la ligne) + 12 s (la correction) ; trace 8 s par case à remplir ;
#  - une erreur sur trois questions, comptée 15 s ; 8 s pour l'objectif et l'écran ;
#  - T428 : quand une carte de paniers demande un calcul (ex. 13 : la taille la plus grande d'une hauteur), le temps de
#    ce calcul, écrit dans l'exercice (« reflexion », en secondes par carte) ; associer : 6 s par paire (le geste et la
#    comparaison), et 4 s par ligne d'une carte de code, comme tout code lu ; mémo : 10 s par paire (retourner, retenir, retrouver), plus la lecture des cartes.
# Puis × 1,5 (C24 : les élèves sont 1,5 fois plus lent·e·s que le calcul), arrondi à la minute la plus proche :
# c'est la durée affichée, même sous la fourchette du niveau (1 minute au moins, le schéma l'exige).
FOURCHETTE = {0: (2, 3), 1: (3, 5), 2: (4, 8)}


def mots(t):
    return len(re.findall(r"[A-Za-zÀ-ÿœ0-9_]+", t or ""))


def secondes(typ, items, appels=None):
    t, vu, deja, suivis = 0.0, None, None, set()
    for i, q in enumerate(items):
        nouveaux = [x for x in (appels[i] if appels else []) if x not in suivis]
        suivis.update(nouveaux)
        t += 3 * len(set(nouveaux))
        t += mots(" ".join(str(q.get(k, "")) for k in ("texte", "consigne", "but"))) / 2.5
        t += mots(q.get("explication", "")) / 2.5
        if "arbre" in q:
            n = CE.noeuds(q["arbre"])
            t += (0.5 if json.dumps(q["arbre"]) == vu else 2) * n
            vu = json.dumps(q["arbre"])
        code = q.get("code") or q.get("lignes")
        if code:
            # T432 : dans une sortie, une ligne reprise telle quelle, à la même place, de la question précédente est relue
            # (1 s), pas lue (4 s) : le travail de suivre la fonction est compté à part (R-C12, R-C22). Pas en « erreur »,
            # où relire chaque ligne est le travail demandé. Les durées des ex. 1 à 10 n'en changent pas (essayé).
            lignes = code.split("\n") if isinstance(code, str) else list(code)
            avant = (deja.split("\n") if isinstance(deja, str) else list(deja)) if deja else []
            if typ == "sortie":
                t += sum(1 if k < len(avant) and avant[k] == l else 4 for k, l in enumerate(lignes))
            else:
                t += (1 if code == deja else 4) * len(lignes)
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
                t += 12 + 6 * len(COTES.findall(q["code"].split("\n")[-1]))
            else:
                t += 25
        elif typ == "completer":
            t += 12 * len(q["trous"]) + sum(mots(o) for tr in q["trous"] for o in tr["options"]) / 2.5
        elif typ == "erreur":
            t += 27 + sum(mots(c) for c in q["corrections"]) / 2.5 + mots(q.get("message", "")) / 2.5
        elif typ == "trace":
            t += 8 * (sum(len(l) for l in q["tours"]) - len(q.get("visibles", [])))
        elif typ == "associer":
            t += 6 * len(q["paires"]) + sum(mots(x) for p in q["paires"] for x in p) / 2.5
            if q.get("code_gauche") or q.get("executer"):
                t += 4 * sum(len(p[0].split("\n")) for p in q["paires"])
        elif typ == "memo":
            t += 10 * len(q["paires"]) + sum(mots(x) for p in q["paires"] for x in p) / 2.5
        t += q.get("_reflexion", 0)
    return t + 15 * len(items) / 3 + 8


DUREES = []
MINUTES = {}


def duree(typ, items, niveau, ou, appels=None):
    """La durée affichée : le barème × 1,5, arrondi à la minute la plus proche ; refusée si elle dépasse le haut de
    la fourchette du niveau de plus d'une demi-minute (la tolérance de la Critique T405). Pas de plafond (D16)."""
    m = 1.5 * secondes(typ, items, appels) / 60
    lo, hi = FOURCHETTE[niveau]
    exiger(m <= hi + 0.5, f"{ou} : {m:.1f} min au barème × 1,5, plus que {hi} (couper une question)")
    affiche = max(1, math.floor(m + 0.5))
    MINUTES[ou] = m
    if m < lo - 0.5:
        AVIS.append(f"{ou} : {m:.1f} min au barème × 1,5, sous la fourchette du niveau ({lo} à {hi}) : affiché {affiche}")
    DUREES.append(f"{ou} : {m:.1f} min au barème × 1,5 ; affiché {affiche}")
    return affiche


# ------------------------------------------------------------------ R-C1 : rien n'annonce la réponse d'une question suivante

def dits_par(q):
    """Tout ce qu'une question écrit à l'élève, en dehors de son énoncé : explication, aides, retours."""
    d = [q.get("explication", ""), q.get("retour", "")] + list(q.get("aides", [])) + list(q.get("retours", []))
    d += list((q.get("retours_par_reponse") or {}).values())
    if "pourquoi" in q:
        d += list(q["pourquoi"]["retours"])
    if "cartes" in q:
        d += [c["retour"] for c in q["cartes"]]
    return [x for x in d if x]


def textes_de(q):
    """Tous les textes d'une question : son énoncé et ce qu'elle dit."""
    t = [q.get(k, "") for k in ("texte", "consigne", "but")] + dits_par(q)
    if "pourquoi" in q:
        t += list(q["pourquoi"]["options"])
    return [x for x in t if x]


LETTRES = {0: "zéro", 1: "(?:un|une)", 2: "deux", 3: "trois", 4: "quatre", 5: "cinq", 6: "six", 7: "sept", 8: "huit",
           9: "neuf", 10: "dix", 11: "onze", 12: "douze", 13: "treize", 14: "quatorze", 15: "quinze", 16: "seize"}


def secrets_calcules(typ, q):
    """D16 (Critique T422) : les « secrets » tirés du calcul, en plus de ceux écrits à la main : la réponse, avec ce qui
    l'annonce dans une phrase (« renvoie 3 », « 6 vides », « affiche None »…). Ce sont des expressions régulières."""
    out = []
    def nombre(r, unite):
        # D9 (Critique T424, R-C20) : aussi les nombres en lettres (« trois arêtes ») et « est de 3 », « hauteur est 3 »
        formes = [re.escape(str(r))] + ([LETTRES[r]] if isinstance(r, int) and r in LETTRES else [])
        out = []
        for f in formes:
            out += [rf"renvoie {f}\b", rf"\bvaut {f}\b", rf"(?<![\d.,−-])\b{f} {unite}", rf"\best de {f}\b",
                    rf"\b(?:hauteur|taille|profondeur|somme)(?: \w+)? est {f}\b"]
        return out + [rf"= {formes[0]}(?![\d,])"]
    if typ == "combien":
        t = q["texte"].lower()
        unite = ("arêtes?" if "hauteur" in t or "profondeur" in t else "feuilles?" if "feuilles" in t
                 else "(sous-arbres |arbres )?vides?" if "vides" in t else "nœuds?" if "taille" in t or "nœuds" in t
                 else r"(nœuds?|feuilles?|arêtes?|vides?|arbres? vides?)\b")
        out += nombre(q["reponse"], unite)
    elif typ == "sortie":
        r = q["options"][q["bonne"]] if "options" in q else q["reponse"]
        out += [rf"\baffiche {re.escape(r)}(?![\w])", rf"\bvaut {re.escape(r)}(?![\w])"]
        if " " in r.strip() or len(r) >= 4:
            out.append(re.escape(r))
    elif typ == "erreur":
        out.append(re.escape(q["corrections"][q["bonne"]].strip()))
    elif typ == "completer":
        out += [re.escape(t["options"][t["bonne"]]) for t in q["trous"] if len(t["options"][t["bonne"]]) >= 6]
    elif typ == "intrus":
        out.append(rf"(?<![\d.,]){re.escape(q['elements'][q['intrus']])}(?![\d,])(?! est)")
        out.append(re.escape(q["pourquoi"]["options"][q["pourquoi"]["bonne"]].rstrip(".")))
    return out


def fuites(items, typ, ou, entete=()):
    """R-C1 : aucun secret d'une question (sa réponse) dans ce qui est dit avant elle (explications, aides, retours
    des questions précédentes du niveau, titre et objectif de l'exercice), ni dans ses propres aides et retours."""
    for i, q in enumerate(items):
        motifs = [re.escape(x) for x in q.get("_secrets", [])] + secrets_calcules(typ, q)
        avant = [(f"question {k + 1}", d) for k, p in enumerate(items[:i]) for d in dits_par(p)]
        avant += [("l'exercice", d) for d in entete]
        propres = [d for d in dits_par(q) if d != q.get("explication")]
        if typ == "intrus":  # le retour de l'élément intrus et du bon « pourquoi » sont dits après la réponse
            propres = [d for k, d in enumerate(q.get("retours", [])) if k != q["intrus"] and d]
        if typ == "sortie" and "options" in q:  # le retour de la bonne option est dit après la réponse
            propres = [d for k, d in enumerate(q["retours"]) if k != q["bonne"]] + list(q.get("aides", []))
        avant += [("elle-même", d) for d in propres]
        for m in motifs:
            for qui, d in avant:
                if re.search(m, d, re.I):
                    exiger(False, f"{ou} : la réponse de la question {i + 1} ({m}) est déjà dite ({qui}) : {d}")


def entiers(*textes):
    return {int(x) for t in textes for x in re.findall(r"(?<![\w.])-?\d+(?![\w.])", str(t))}


def lignes_citees(q, pre):
    """R-C10 : les numéros de ligne que la question cite (ses textes), et, en « erreur », tous ceux de son programme :
    la page dit « La ligne N est correcte » et « Choisis la bonne correction de la ligne N »."""
    n = {int(x) for t in textes_de(q) for x in re.findall(r"\blignes? (\d+)", t)}
    if "corrections" in q:
        n |= {num(pre, i) for i in range(len(q["lignes"]))}
    return n


def valeurs_et_reponses(q):
    """Les valeurs des nœuds (dessin et code) et la réponse de la question."""
    v = set()
    def dessin(a):
        if a:
            v.update(entiers(a["v"]))
            dessin(a.get("g"))
            dessin(a.get("d"))
    dessin(q.get("arbre"))
    code = q.get("code") or "\n".join(q.get("lignes", []))
    v |= {int(x) for x in re.findall(r"(?:Noeud|ArbreBinaire)\((-?\d+)", code)}
    for k in ("reponse", "affiche"):
        if k in q and not isinstance(q[k], bool):
            v |= entiers(q[k])
    if "options" in q and "bonne" in q:
        v |= entiers(q["options"][q["bonne"]])
    for tour in q.get("tours", []):
        v |= entiers(*tour)
    return v


def exercice(rang, typ, titre, objectif, notions, niveaux, pre=None):
    ex = {"id": f"nsi2-arbres-{rang:03d}", "type": typ, "titre": titre, "objectif": objectif, "notions": notions,
          "relu": False}
    if pre:
        ex["preambule"] = pre
    ex["niveaux"] = []
    for n, items in enumerate(niveaux):
        ou = f"{ex['id']} {['Facile', 'Moyen', 'Costaud'][n]}"
        fuites(items, typ, ou, (titre, objectif))
        if typ == "vraifaux":  # R-C19 (Critique T424, D4) : deux affirmations d'un niveau ne portent pas la même suite
            suites = [m.group(0) for q in items for m in re.finditer(r"\b(?:\w{1,2} ){3,}\w{1,2}\b(?=\.)", q["texte"])]
            exiger(len(suites) == len(set(suites)), f"{ou} : la même suite dans deux affirmations (R-C19) : {suites}")
        propres, appels = [], []
        for k, q in enumerate(items):
            p = q.pop("_pre")
            q.pop("_secrets")
            appels.append(q.pop("_appels"))
            commun = lignes_citees(q, p) & valeurs_et_reponses(q)
            exiger(not commun, f"{ou} Q{k + 1} : la ligne {', '.join(map(str, sorted(commun)))} est aussi une valeur de nœud ou la réponse (R-C10)")
            if p != pre:
                exiger(p is None or p["titre"] != (pre or {}).get("titre"), f"{ou} : préambule")
                q = {"preambule": p, **q}
            propres.append(q)
        ex["niveaux"].append({"duree": duree(typ, propres, n, ou, appels), "items": propres})
        for q in propres:
            q.pop("_reflexion", None)
    mo, co = MINUTES[f"{ex['id']} Moyen"], MINUTES[f"{ex['id']} Costaud"]
    exiger(co >= mo - 0.05, f"{ex['id']} : le Costaud ({co:.1f} min) est plus court que le Moyen ({mo:.1f} min) (R-C13)")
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
                "Recompte sur le dessin, nœud par nœud, sans en oublier ni en compter deux fois.",
                {"6": "As-tu compté chaque nœud, la racine du haut comprise ?"}),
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
                f"Le plus long chemin, {' '.join(chemin_long(b1))}, a {hauteur(b1)} arêtes : la hauteur compte les arêtes, pas les nœuds.",
                "Cherche le nœud le plus bas, puis compte les traits jusqu'à la racine.",
                {"5": noeuds_ou_aretes}),
        combien(b2, "Quelle est la taille du sous-arbre gauche de la racine ?", taille(b2.g), 5, 0, 10,
                ["Le sous-arbre gauche commence à l'enfant gauche de la racine et garde tous ses descendants."],
                "Il commence à 20 : 20, 10, 15, 30 et 25, soit 5 nœuds.",
                "Entoure le sous-arbre gauche sur le dessin, puis compte ses nœuds.",
                {"6": "As-tu compté un nœud qui n'est pas sous 20, comme la racine 50 ?",
                 "4": "As-tu compté chaque nœud sous 20, et 20 lui-même ?"}),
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
                {"5": "As-tu compté un nœud qui a deux enfants, ou une feuille, qui n'en a aucun ?"}),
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
                  carte("Les chansons d'une playlist", 1, "Une chanson contient-elle d'autres chansons, ou vient-elle seulement après une autre ?"),
                  carte("Le menu d'une appli : rubriques et sous-rubriques", 0, "Une rubrique peut-elle s'ouvrir sur d'autres rubriques ?"),
                  carte("Ce qu'on achète au marché, noté sur un papier", 1, "Un article contient-il d'autres articles ?"),
                  carte("Le sommaire d'un manuel : parties, chapitres, paragraphes", 0, "Une partie contient-elle des chapitres, qui contiennent des paragraphes ?"),
                  carte("Les arrêts d'une ligne de bus", 1, "Après un arrêt, combien d'arrêts suivants y a-t-il ?")],
                 ["Demande-toi : un élément peut-il en contenir plusieurs autres, qui en contiennent d'autres à leur tour ?"],
                 "Une hiérarchie, où un élément en contient d'autres qui en contiennent d'autres, se range en arbre. Des éléments rangés les uns après les autres se rangent en liste.")]
    M = [paniers("Dans chacun de ces arbres, un nœud a-t-il toujours au plus deux enfants ?",
                 ["Binaire", "Pas binaire"],
                 [carte("L'arbre du calcul (2 + 3) × 4", 0, "Combien de nombres (ou de calculs) chaque signe + ou × relie-t-il ?"),
                  carte("Les messages d'un groupe de discussion et leurs réponses", 1, "Un message peut-il recevoir plus de deux réponses ?"),
                  carte("Un jeu de questions à répondre par oui ou non, pour deviner un animal", 0, "Après une question, combien de suites possibles y a-t-il ?"),
                  carte("Le menu d'une appli, avec ses rubriques", 1, "Un menu peut-il avoir plus de deux rubriques ?"),
                  carte("Les salles du lycée, rangées par bâtiment puis par étage", 1, "Le lycée a-t-il plus de deux bâtiments ? Un étage, plus de deux salles ?"),
                  carte("Le jeu « plus grand ou plus petit » pour deviner un nombre", 0, "Après chaque réponse, de combien de côtés peut-on continuer ?"),
                  carte("L'arbre du calcul 7 − 2 × 5", 0, "Chaque signe relie-t-il plus de deux nombres ou calculs ?"),
                  carte("Les rayons d'une boutique en ligne et leurs sous-rayons", 1, "Un rayon peut-il avoir plus de deux sous-rayons ?")],
                 ["Pour chaque situation, demande-toi : combien de suites un élément peut-il avoir au plus ?"],
                 "Un arbre binaire a au plus deux enfants par nœud : deux nombres ou calculs sous un signe, deux suites après une question. Un message, un menu, un lycée (ses bâtiments) ou un étage (ses salles) peut en avoir beaucoup plus.")]
    # Costaud (I3, Critique T422) : des nœuds du milieu, et des signes des deux côtés : la priorité des opérations
    # (7 − 2 × 5, 2 × 3 + 4 × 5) et les parenthèses ((2 + 3) × 4) décident de la racine ; aucune règle de surface.
    C = [paniers("Dans l'arbre de chaque situation, cet élément est-il la racine ?",
                 ["La racine", "Pas la racine"],
                 [carte("Le calcul 7 − 2 × 5 : le signe −", 0, "Quel calcul fait-on en dernier : la soustraction ou la multiplication ?"),
                  carte("Le calcul 7 − 2 × 5 : le signe ×", 1, "Dans 7 − 2 × 5, la multiplication se fait-elle en premier ou en dernier ?"),
                  carte("Le calcul (2 + 3) × 4 : le signe +", 1, "Les parenthèses font-elles faire l'addition en premier ou en dernier ?"),
                  carte("Le calcul (2 + 3) × 4 : le signe ×", 0, "Quel calcul fait-on en dernier, une fois la parenthèse calculée ?"),
                  carte("Le calcul 2 × 3 + 4 × 5 : le signe +", 0, "Peut-on faire l'addition avant d'avoir calculé les deux multiplications ?"),
                  # D6 (Critique T424) : plus aucune carte qui se range au mot (« la première », « posée après »,
                  # « rangé dans ») : la finale est la racine du tableau, comme dans le TD (le tournoi inter-classes),
                  # bien qu'elle se joue en dernier ; le premier × de 2 × 3 + 4 × 5 demande la priorité.
                  carte("Le calcul 2 × 3 + 4 × 5 : le premier signe ×", 1, "Dans 2 × 3 + 4 × 5, ce × se fait-il avant ou après l'addition ?"),
                  carte("Le tableau du tournoi inter-classes : la finale", 0, "Tous les matchs du tableau mènent-ils à un même match ?"),
                  carte("Le tableau du tournoi inter-classes : une demi-finale", 1, "Une demi-finale mène-t-elle encore à un autre match ?")],
                 ["Quel élément a tout le reste sous lui ? Dans un calcul, quelle opération fait-on en dernier ?"],
                 "La racine est en haut de l'arbre : tout le reste est sous elle. C'est la finale d'un tournoi ; dans un calcul, l'opération faite en dernier. "
                 "Dans 7 − 2 × 5, × se fait d'abord : il est sous −, la racine. Dans (2 + 3) × 4, l'addition se fait d'abord : "
                 "la racine est ×.")]
    return exercice(3, "paniers", "Arbre, binaire, racine",
                    "Reconnaître une situation qui se range en arbre, un arbre binaire, et sa racine.",
                    ["donnees.arbre"], [F, M, C])


BONNES_VALEURS = "Tes deux valeurs sont les bonnes, dans le bon ordre. Mais"
BON_VIDE = "C'est bien l'arbre vide."


def ex04():
    s1 = arbre("s1", T(7, T(2), T(9, T(5))))
    s2 = arbre("s2", T(6, None, T(4, None, T(3))))
    c1 = "d = Noeud(9, Noeud(5))\na = Noeud(7, Noeud(2), d)\nn = a.droit.gauche\nprint(n.valeur)"
    c2 = "d = Noeud(4, None, Noeud(3))\na = Noeud(6, None, d)\nprint(a.gauche)\nprint(a.droit.valeur)"
    F = [
        sortie(c1, ("5", "a.droit est 9, et l'enfant gauche de 9 est 5."),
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
    k2 = ("a = Noeud(5, Noeud(2))\na.droit = Noeud(9, Noeud(6))\na.gauche.droit = Noeud(3)\nx = a.gauche.droit.valeur\n"
          "y = a.droit.gauche.valeur\nprint(x, y)")
    k3 = "g = Noeud(2, None, Noeud(3))\na = Noeud(1, g)\nx = a.gauche.droit\nprint(x.droit)"
    C = [
        sortie_tapee(k1, "3", f"g est le nœud 2, avec 3 à sa droite ; la ligne {num(PRE_AB, 4)} en fait l'enfant gauche de 5. a.gauche.droit est donc 3.",
                     [f"Dessine l'arbre ligne après ligne : à la ligne {num(PRE_AB, 4)}, que devient a.gauche ?"],
                     f"Dessine l'arbre ligne après ligne, puis suis le chemin de la ligne {num(PRE_AB, 5)}.",
                     {"2": f"a.gauche est le nœud 2 : que vaut son enfant droit, après la ligne {num(PRE_AB, 3)} ?",
                      "8": f"8 est a.droit. Par quel côté la ligne {num(PRE_AB, 5)} commence-t-elle ?"},
                     pre=PRE_AB, consigne="Qu'affiche ce programme ? " + AUTRE_NOM, ou="ex04 C1"),
        sortie_tapee(k2, "3 6", f"La ligne {num(PRE_NOEUD, 2)} donne à 2 un enfant droit, 3 : x vaut 3. L'enfant gauche de 9 est 6 : y vaut 6.",
                     [f"La ligne {num(PRE_NOEUD, 2)} change l'arbre : dessine-le après elle."],
                     "Dessine l'arbre après chaque ligne, puis calcule x et y. Écris-les comme print(x, y) : séparés par une espace.",
                     # I4 (Critique T422) : une réponse juste écrite autrement reçoit un retour qui dit que les valeurs
                     # sont justes et quelle écriture est attendue ; « 6 3 » seul est une vraie erreur
                     {"3 et 6": f"{BONNES_VALEURS} print écrit-il le mot « et » entre elles ?",
                      "3, 6": f"{BONNES_VALEURS} print(x, y) les sépare-t-il par une virgule, ou par une espace ?",
                      "x = 3, y = 6": f"{BONNES_VALEURS} print(x, y) écrit-il aussi les noms des variables ?",
                      "(3, 6)": f"{BONNES_VALEURS} print(x, y) écrit-il des parenthèses ?",
                      "[3, 6]": f"{BONNES_VALEURS} print(x, y) écrit-il des crochets ?",
                      "6 3": "Quel nœud est x, quel nœud est y ? Dans quel ordre print les écrit-il ?"}, ou="ex04 C2"),
        sortie_tapee(k3, "None", "a.gauche est 2, et x = a.gauche.droit est 3, une feuille : son enfant droit est l'arbre vide, que print écrit None.",
                     ["Quel nœud est x ? A-t-il un enfant droit ?"],
                     "Suis le chemin nœud par nœud : quel nœud est x, puis où mène x.droit ? Écris ce que print affiche, tel quel.",
                     {"3": f"Quel nœud est x après la ligne {num(PRE_NOEUD, 2)} ? La dernière ligne lit-elle x, ou x.droit ?",
                      "vide": f"{BON_VIDE} Comment print écrit-il l'arbre vide ?",
                      "l'arbre vide": f"{BON_VIDE} Comment print écrit-il l'arbre vide ?",
                      "rien": "print écrit-il vraiment rien ? Comment écrit-il l'arbre vide ?",
                      "0": "L'arbre vide s'écrit-il 0 en Python ? Comment print l'écrit-il ?",
                      "erreur": "x est un nœud : x.droit existe-t-il, même quand il est vide ?"}, ou="ex04 C3"),
    ]
    return exercice(4, "sortie", "Descendre avec .gauche et .droit",
                    "Lire un arbre écrit avec la classe Noeud : avancer avec .gauche et .droit, lire .valeur.",
                    ["donnees.arbre", "prog.poo.attribut"], [F, M, C], pre=PRE_NOEUD)


def ex05():
    p1 = arbre("p1", T(6, None, T(9, T(4), T(11))))
    p2 = arbre("p2", T("D", T("B", T("C")), T("E")))
    p3 = arbre("p3", T(20, T(12, None, T(15, T(14))), T(25, None, T(30))))
    p4 = arbre("p4", T("K", T("F", T("C"), T("H"))))
    p5 = arbre("p5", T(30, T(10, T(5), T(20, T(15), T(25))), T(40, None, T(50, T(45)))))
    p6 = arbre("p6", T("V", T("O", None, T("S")), T("Y", T("W"))))
    but = "Construire l'arbre dessiné."
    # D9 (Critique T422) : une pièce longue est rangée dans une variable (b = {0}), pour qu'aucune ligne ne dépasse
    # 28 caractères une fois la pièce posée (le script le mesure pour chaque pièce proposée, R-C15).
    F = [
        completer(but, ["e = Noeud(11)", "d = Noeud(9, {0}, e)", "a = Noeud(6, {1}, d)", "print(d.gauche.valeur)", "print(a.gauche)"],
                  [("Noeud(4)", ["4", "None", "Noeud(9)"]), ("None", ["0", "Noeud(4)"])],
                  "4 est l'enfant gauche de 9 : Noeud(4), un nœud, pas le nombre 4. 6 n'a pas d'enfant gauche : None, l'arbre vide.",
                  ["L'arbre vide ne s'écrit pas 0 : comment s'écrit-il en Python ?"], t=p1, ou="ex05 F1"),
        completer(but, ['c = Noeud("C")', "b = {0}", 'e = Noeud("E")', 'a = Noeud("D", b, e)', "print(b.gauche.valeur)"],
                  [('Noeud("B", c, None)', ['Noeud("B", None, c)', 'Noeud("C", Noeud("B"))'])],
                  "B a un seul enfant, C, à gauche : son côté droit est vide, None.",
                  ["Dans Noeud(valeur, gauche, droit), quel argument est l'enfant gauche ?"], t=p2, ou="ex05 F2"),
    ]
    M = [
        completer(but, ["q = Noeud(15, {0})", "g = Noeud(12, {1}, q)", "t = Noeud(30)", "d = {2}", "a = Noeud(20, g, d)",
                        "print(a.gauche.gauche)", "x = a.gauche.droit.gauche", "print(x.valeur)", "print(d.droit.valeur)"],
                  [("Noeud(14)", ["None", "14", "Noeud(15)"]), ("None", ["Noeud(14)", "14"]),
                   ("Noeud(25, None, t)", ["Noeud(25, t, None)", "Noeud(25, None, 30)"])],
                  "14 est l'enfant gauche de 15 : Noeud(14), un nœud. 12 n'a rien à gauche : None. 25 n'a qu'un enfant, 30, à droite : "
                  "None vient d'abord, à gauche, puis le nœud t, pas le nombre 30.",
                  ["Construis de bas en haut : q, puis g, puis d. Où sont 14 et 30 sur le dessin ?"], t=p3, ou="ex05 M1"),
        completer(but, ['c = Noeud("C")', 'h = Noeud("H")', "f = {0}", 'a = Noeud("K", f, {1})', "print(f.gauche.valeur)",
                        "print(f.droit.valeur)", "print(a.droit)"],
                  [('Noeud("F", c, h)', ['Noeud("F", h, c)', 'Noeud("F", c)']), ("None", ["h", "Noeud()"])],
                  "K n'a qu'un enfant, à gauche : F, qui a C à gauche et H à droite. Le côté droit de K est vide : None.",
                  ["Que met-on en troisième argument quand le côté droit est vide ?"], t=p4, ou="ex05 M2"),
    ]
    C = [
        completer(but, ["z = Noeud(25)", "x = Noeud(20, {0}, z)", "y = Noeud(50, Noeud(45))", "g = Noeud(10, {1}, x)",
                        "d = {2}", "a = Noeud(30, g, d)", "print(x.gauche.valeur)", "print(g.gauche.valeur)", "print(d.droit.valeur)"],
                  [("Noeud(15)", ["Noeud(25)", "None"]), ("Noeud(5)", ["Noeud(15)", "None"]),
                   ("Noeud(40, None, y)", ["Noeud(40, y, None)", "Noeud(40, None, 50)"])],
                  "x est le sous-arbre de 20 (15 à gauche, 25 à droite), y celui de 50. 40 n'a rien à gauche et y à droite. Un enfant est un nœud : y, pas le nombre 50.",
                  ["Repère sur le dessin les nœuds de x, de y et de g.", "40 a un seul enfant : de quel côté ?"], t=p5, ou="ex05 C1"),
        completer(but, ['s = Noeud("S")', 'w = Noeud("W")', "o = {0}", "y = {1}", 'a = Noeud("V", o, y)', "print(o.droit.valeur)",
                        "print(y.gauche.valeur)"],
                  [('Noeud("O", None, s)', ['Noeud("O", s, None)', 'Noeud("O", None, "S")']),
                   ('Noeud("Y", w, None)', ['Noeud("Y", None, w)', 'Noeud("W", Noeud("Y"))'])],
                  "O a un seul enfant, S, à droite : None à gauche, puis le nœud s. Y a un seul enfant, W, à gauche : le nœud w, puis None à droite.",
                  ["Sur le dessin, de quel côté de O est S ? Et de quel côté de Y est W ?"], t=p6, ou="ex05 C2"),
    ]
    return exercice(5, "completer", "Écrire l'arbre en Python",
                    "Écrire en Python, avec Noeud et None, l'arbre binaire d'un dessin.",
                    ["donnees.arbre", "prog.poo"], [F, M, C], pre=PRE_NOEUD)


# Le mot du parcours en largeur, à un seul endroit (T423) : « niveau par niveau », comme le TD (feuille 3 des arbres),
# choix provisoire du chef d'orchestre ; la question est posée à l'enseignant (Q1 de la Critique T422). Pour passer
# à « étage par étage », changer ces trois mots, puis relancer le script. Aucune phrase qui les emploie ne parle
# des niveaux Facile, Moyen et Costaud.
NIVEAU, NIVEAUX = "niveau", "niveaux"
PAR_NIVEAU = f"{NIVEAU} par {NIVEAU}"


def ex06():
    f = arbre("f6", T("J", T("G", None, T("K", T("D"))), T("P", T("L"))))
    m = arbre("m6", T("S", T("C", T("A"), T("F", None, T("H"))), T("V", None, T("T"))))
    c = arbre("c6", T("N", T("E", T("B"), T("H", None, T("K"))), T("R", T("P"), T("W", T("T")))))
    # D7 (Critique T422) : le parcours complet qui est vrai change d'un niveau à l'autre : l'infixe au Facile (le
    # préfixe y est faux), le préfixe au Moyen, le suffixe au Costaud (le préfixe et l'infixe y sont faux).
    # Les erreurs des suites fausses sont typiques : la largeur prise pour le préfixe ; l'enfant seul lu du mauvais côté.
    pre_m, suf_c = prefixe(m), suffixe(c)
    faux_inf_m = inf_m = infixe(m)
    faux_inf_m = inf_m[:-2] + inf_m[-1:] + inf_m[-2:-1]  # T, enfant seul à droite de V, lu à sa gauche
    exiger(faux_inf_m == infixe(T("S", T("C", T("A"), T("F", None, T("H"))), T("V", T("T")))), "ex06 M : infixe faux")
    faux_inf_c = infixe(T("N", T("E", T("B"), T("H", T("K"))), T("R", T("P"), T("W", T("T")))))  # K lu à gauche de H
    exiger(largeur(f) != prefixe(f) and largeur(c) != prefixe(c), "ex06 : largeur et préfixe confondus")
    larg_m_faux = [largeur(m)[0], largeur(m)[2], largeur(m)[1]] + largeur(m)[3:]  # le 2e niveau lu de droite à gauche
    exiger(larg_m_faux != largeur(m) and larg_m_faux[3:] == largeur(m)[3:], "ex06 M : largeur presque juste")
    F = [
        vf(f, "Le parcours préfixe de cet arbre commence par J.", lambda t: prefixe(t)[0] == "J", True,
           "En préfixe, la racine s'écrit d'abord, puis le sous-arbre gauche, puis le droit."),
        vf(f, f"Le parcours préfixe de cet arbre est {suite(largeur(f))}.", lambda t: prefixe(t) == largeur(f), False,
           f"C'est la largeur, {PAR_NIVEAU}. En préfixe, tout le sous-arbre gauche de J passe avant le droit."),
        vf(f, f"Le parcours infixe de cet arbre est {suite(infixe(f))}.", lambda t: infixe(t) == infixe(f), True,
           f"G n'a pas d'enfant gauche : il vient en premier, puis {suite(infixe(f.g.d))}, J, {suite(infixe(f.d))}."),
        vf(f, "Le parcours suffixe de cet arbre se termine par J.", lambda t: suffixe(t)[-1] == "J", True,
           "En suffixe, la racine s'écrit après ses sous-arbres : en dernier."),
        vf(f, "Le parcours suffixe de cet arbre commence par G.", lambda t: suffixe(t)[0] == "G", False,
           "En suffixe, les nœuds sous G s'écrivent avant lui.",
           secrets=["suffixe commence", "viennent avant G"]),
    ]
    M = [
        vf(m, "Le parcours infixe de cet arbre commence par A.", lambda t: infixe(t)[0] == "A", True,
           "En infixe, on écrit le sous-arbre gauche avant la racine : on descend à gauche depuis la racine tant qu'on peut. "
           "A n'a pas d'enfant gauche : on commence par lui."),
        vf(m, f"Le parcours préfixe de cet arbre est {suite(pre_m)}.", lambda t: prefixe(t) == pre_m, True,
           f"S, puis tout le sous-arbre gauche en préfixe ({suite(prefixe(m.g))}), puis tout le droit ({suite(prefixe(m.d))})."),
        # D4 (Critique T424, R-C19) : une autre suite que celle de la question 2 (le préfixe) : la largeur, avec le
        # deuxième niveau lu de droite à gauche (V avant C), une erreur typique.
        vf(m, f"Le parcours en largeur de cet arbre est {suite(larg_m_faux)}.", lambda t: largeur(t) == larg_m_faux, False,
           f"Chaque {NIVEAU} se lit de gauche à droite : C, l'enfant gauche de S, vient avant V.",
           secrets=["V vient après C", "après C vient V"]),
        vf(m, "Dans le parcours suffixe, H vient avant F.", lambda t: suffixe(t).index("H") < suffixe(t).index("F"), True,
           "H est dans le sous-arbre droit de F : en suffixe, F s'écrit après ses deux sous-arbres."),
        vf(m, f"Le parcours infixe de cet arbre est {suite(faux_inf_m)}.", lambda t: infixe(t) == faux_inf_m, False,
           "T est l'enfant droit de V : en infixe, V s'écrit avant T."),
        vf(m, f"Le parcours en largeur de cet arbre se termine par {largeur(m)[-1]}.", lambda t: largeur(t)[-1] == "H", True,
           f"En largeur, le dernier {NIVEAU} vient en dernier, et {largeur(m)[-1]} y est seul : c'est le nœud le plus profond.",
           secrets=["se termine par H", "H est seul"]),
    ]
    exiger(largeur(c)[:3] == ["N", "E", "R"], "ex06 C : largeur")
    C = [
        vf(c, "Le parcours en largeur de cet arbre commence par N E R.", lambda t: largeur(t)[:3] == ["N", "E", "R"], True,
           f"En largeur, on lit {PAR_NIVEAU} : la racine, puis les deux nœuds du {NIVEAU} suivant, de gauche à droite."),
        vf(c, "Dans le parcours en largeur, K vient avant P.", lambda t: largeur(t).index("K") < largeur(t).index("P"), False,
           f"P est à la profondeur {profondeur(c, 'P')}, K à la profondeur {profondeur(c, 'K')} : en largeur, le {NIVEAU} de P passe avant.",
           secrets=["K vient après P", "P passe avant"]),
        vf(c, f"Le parcours préfixe de cet arbre est {suite(largeur(c))}.", lambda t: prefixe(t) == largeur(c), False,
           f"Cette suite lit l'arbre {PAR_NIVEAU} : c'est le parcours en largeur. En préfixe, on finit tout le sous-arbre "
           f"gauche de N ({suite(prefixe(c.g))}) avant de passer à R."),
        vf(c, "Le parcours suffixe de cet arbre commence par B.", lambda t: suf_c[0] == "B", True,
           "En suffixe, on commence par le sous-arbre gauche de chaque nœud : B, la feuille la plus à gauche du dessin, s'écrit la première.",
           secrets=[suite(suf_c[:3])]),
        vf(c, f"Le parcours suffixe de cet arbre est {suite(suf_c)}.", lambda t: suffixe(t) == suf_c, True,
           f"Le sous-arbre gauche de N ({suite(suffixe(c.g))}), puis le droit ({suite(suffixe(c.d))}), et N en dernier."),
        vf(c, f"Le parcours infixe de cet arbre est {suite(faux_inf_c)}.", lambda t: infixe(t) == faux_inf_c, False,
           "K est l'enfant droit de H : en infixe, H s'écrit avant K."),
    ]
    return exercice(6, "vraifaux", "Les parcours d'un arbre",
                    "Parcourir un arbre dessiné à la main : préfixe, infixe, suffixe et en largeur.",
                    ["donnees.arbre", "algo.arbre"], [F, M, C])


def ex07():
    # D10 (Critique T422) : la boucle déplace n, qui part de la racine a ; a reste la racine, comme dans le TD (feuille 2
    # des ABR). « n, k = a, a.valeur » tient en une ligne : le programme garde 12 lignes au plus (LISEZMOI, règle 9).
    contexte = "Les dossards du cross du lycée sont rangés dans cet arbre binaire de recherche (ABR), de racine a."
    f = arbre("f7", T(20, T(12, T(5, None, T(8))), T(30)))
    exiger(est_abr(f), "ex07 F : pas un ABR")
    cf = "c = Noeud(5, None, Noeud(8))\ng = Noeud(12, c)\na = Noeud(20, g, Noeud(30))"
    codef = cf + "\nn, k = a, a.valeur\nwhile n.gauche is not None:\n    n = n.gauche\n    k = n.valeur"
    m = arbre("m7", T(20, T(12), T(30, T(24, None, T(27)), T(41))))
    exiger(est_abr(m), "ex07 M : pas un ABR")
    cm = "f = Noeud(24)\nf.droit = Noeud(27)\nd = Noeud(30, f, Noeud(41))\na = Noeud(20, Noeud(12), d)"
    codem = cm + "\nv = 27\nn, k = a, a.valeur\nwhile k != v:\n    if v < k:\n        n = n.gauche\n    else:\n        n = n.droit\n    k = n.valeur"
    c = arbre("c7", T(20, T(10, T(4), T(17, T(16))), T(31)))
    exiger(est_abr(c), "ex07 C : pas un ABR")
    cc = "h = Noeud(17, Noeud(16))\ng = Noeud(10, Noeud(4), h)\na = Noeud(20, g, Noeud(31))"
    codec = cc + "\nv, c = 16, 1\nn, k = a, a.valeur\nwhile k != v:\n    if v < k:\n        n = n.gauche\n    else:\n        n = n.droit\n    k = n.valeur\n    c = c + 1"
    chem_m, chem_c = chemin_abr(m, 27), chemin_abr(c, 16)
    F = [trace(codef, ["k"], [[0, 0]],
               f"La boucle descend à gauche tant qu'il y a un enfant gauche : {suite(infixe(f)[:1])} n'en a pas, la boucle s'arrête, même si 8 est sous lui. "
               "Dans un ABR, la plus petite clé est au bout de la branche de gauche : on descend à gauche tant qu'on peut.",
               ["À chaque tour, n devient son enfant gauche : quel est l'enfant gauche de 20 ?"], f, cf,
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


def intrus_abr(t, consigne, elements, critere, fausses, retour_bon, explication, retours, ou):
    """L'intrus d'une insertion dans l'ABR t, et son « pourquoi » : la place exacte où il va.
    critere(chemin, cote) : la propriété d'une place, à partir des clés comparées jusqu'au parent (chemin, racine
    comprise) et du côté ; trois éléments la partagent, l'intrus non (calculé).
    fausses : [((parent, côté), retour)] : des places fausses, chacune une erreur de comparaison plausible.
    R-C11 (Critique T422, I1) : chaque place fausse, supposée vraie, laisse l'élément intrus ; aucune n'est sa vraie place."""
    def prop(e):
        p, cote, _ = place_abr(t, e)
        return critere(chemin_abr(t, p), cote)
    vals = [prop(int(e)) for e in elements]
    k = [i for i, v in enumerate(vals) if vals.count(v) == 1]
    exiger(len(k) == 1 and len(set(vals)) == 2, f"{ou} : l'intrus n'est pas le seul à part ({vals})")
    k = k[0]
    v = int(elements[k])
    p, cote, _ = place_abr(t, v)
    for (pf, cf), _r in fausses:
        exiger((pf, cf) != (p, cote), f"{ou} : la place fausse {cf} de {pf} est la vraie")
        exiger(critere(chemin_abr(t, pf), cf) == vals[k],
               f"{ou} : la place fausse « enfant {cf} de {pf} », supposée vraie, ne laisse pas {v} intrus (R-C11)")
    lieu = lambda pp, cc: f"Il devient l'enfant {cc} de {pp}."
    return intrus(consigne, elements, k, lambda e: prop(int(e)),
                  ((lieu(p, cote), retour_bon), [(lieu(pf, cf), r) for (pf, cf), r in fausses]),
                  explication, retours=retours, t=t, ou=ou)


def ex08():
    ctx = "Le club de foot range les numéros de maillot de ses joueur·se·s dans cet ABR. "
    f = arbre("f8", T(30, T(18, T(9), T(25)), T(42, None, T(51))))
    m = arbre("m8", T(40, T(18, T(9), T(25)), T(52, T(46))))
    c = arbre("c8", T(35, T(16, T(8), T(24, T(20), T(29))), T(60, T(47))))
    for x in (f, m, c):
        exiger(est_abr(x), "ex08 : pas un ABR")
    ch = lambda t, v: ", ".join(map(str, chemin_abr(t, v)))
    # D15 (Critique T422) : le retour du bon « pourquoi » donne les comparaisons de l'intrus ; l'explication (le corrigé)
    # dit ce que font les trois autres, sans répéter ces comparaisons. Le moteur colle l'un après l'autre.
    F = [intrus_abr(f, ctx + "Trois de ces numéros, insérés (un seul à la fois), iraient dans le sous-arbre gauche de la racine. Lequel est l'intrus ?",
                    ["12", "21", "37", "27"],
                    lambda chemin, cote: (chemin[1] == f.g.v) if len(chemin) > 1 else cote == "gauche",
                    [((30, "droit"), "La place à droite de 30 est-elle libre ?"),
                     ((42, "droit"), "Compare 37 et 42 : de quel côté de 42 va-t-on ?"),
                     ((51, "gauche"), "Après 42, va-t-on vers 51, ou de l'autre côté ?")],
                    "37 > 30, puis 37 < 42 : la place à gauche de 42 est libre.",
                    "12, 21 et 27 sont plus petits que la racine 30 : ils vont dans son sous-arbre gauche. 37 est le seul plus grand que 30.",
                    ["12 < 30 : il part à gauche de la racine.", "21 < 30 : il part à gauche de la racine.", "",
                     "27 < 30 : il part à gauche de la racine."], "ex08 F")]
    M = [intrus_abr(m, ctx + "Trois de ces numéros, insérés (un seul à la fois), deviendraient un enfant de 25. Lequel est l'intrus ?",
                    ["21", "15", "27", "33"],
                    lambda chemin, cote: chemin[-1] == 25,
                    [((18, "gauche"), "La place à gauche de 18 est-elle libre ?"),
                     ((9, "gauche"), "Compare 15 et 9 : de quel côté de 9 va-t-on ?"),
                     ((46, "gauche"), "Compare 15 et 40 : de quel côté de la racine va-t-on ?")],
                    "15 < 40, 15 < 18, puis 15 > 9 : la place à droite de 9 est libre.",
                    "21, 27 et 33 sont entre 18 et 40 : ils descendent jusqu'à 25. 15 est le seul plus petit que 18.",
                    [f"21 : {ch(m, 21)}, puis une place libre sous 25.", "",
                     f"27 : {ch(m, 27)}, puis une place libre sous 25.",
                     f"33 : {ch(m, 33)}, puis une place libre sous 25."], "ex08 M1"),
         intrus_abr(m, ctx + "Trois de ces numéros, insérés (un seul à la fois), deviendraient un enfant de 52. Lequel est l'intrus ?",
                    ["55", "70", "48", "60"],
                    lambda chemin, cote: chemin[-1] == 52,
                    [((40, "droit"), "La place à droite de 40 est-elle libre ?"),
                     ((46, "gauche"), "Compare 48 et 46 : de quel côté de 46 va-t-on ?"),
                     ((25, "droit"), "Compare 48 et 40 : de quel côté de la racine va-t-on ?")],
                    "48 > 40, 48 < 52, puis 48 > 46 : la place à droite de 46 est libre.",
                    "55, 70 et 60 sont plus grands que 52 : ils prennent la place libre à droite de 52. 48 est le seul plus petit que 52.",
                    ["55 > 40, puis 55 > 52 : la place à droite de 52 est libre.", "70 > 40, puis 70 > 52 : la place à droite de 52 est libre.", "",
                     "60 > 40, puis 60 > 52 : la place à droite de 52 est libre."], "ex08 M2")]
    C = [intrus_abr(c, ctx + "Trois de ces numéros, insérés (un seul à la fois), deviendraient une feuille à la profondeur 3. Lequel est l'intrus ?",
                    ["5", "26", "50", "43"],
                    lambda chemin, cote: len(chemin) == 3,
                    [((29, "droit"), "Compare 26 et 29 : de quel côté de 29 va-t-on ?"),
                     ((20, "droit"), "Compare 26 et 24 : de quel côté de 24 va-t-on ?"),
                     ((16, "droit"), "La place à droite de 16 est-elle libre ?")],
                    f"26 > 24, puis 26 < 29 : il va à gauche de 29, à la profondeur {place_abr(c, 26)[2]}.",
                    "5, 43 et 50 deviennent des feuilles à 3 arêtes de la racine. 26 est le seul à passer par 24 et 29 : il descend plus profond.",
                    [f"5 : {ch(c, 5)}, puis une place libre, à 3 arêtes de la racine.", "",
                     f"50 : {ch(c, 50)}, puis une place libre, à 3 arêtes de la racine.",
                     f"43 : {ch(c, 43)}, puis une place libre, à 3 arêtes de la racine."], "ex08 C1"),
         intrus_abr(c, ctx + "Trois de ces numéros, insérés (un seul à la fois), passeraient par le nœud 24. Lequel est l'intrus ?",
                    ["22", "30", "14", "27"],
                    lambda chemin, cote: 24 in chemin,
                    [((16, "gauche"), "La place à gauche de 16 est-elle libre ?"),
                     ((8, "gauche"), "Compare 14 et 8 : de quel côté de 8 va-t-on ?"),
                     ((47, "gauche"), "Compare 14 et 35 : de quel côté de la racine va-t-on ?")],
                    "14 < 35, 14 < 16, puis 14 > 8 : la place à droite de 8 est libre.",
                    "22, 30 et 27 sont entre 16 et 35 : ils passent par 24. 14 est le seul plus petit que 16.",
                    [f"22 : {ch(c, 22)}, puis la place libre à droite de 20.",
                     f"30 : {ch(c, 30)}, puis la place libre à droite de 29.", "",
                     f"27 : {ch(c, 27)}, puis la place libre à gauche de 29."], "ex08 C2")]
    return exercice(8, "intrus", "Insérer dans un ABR",
                    "Trouver la place d'une nouvelle clé dans un arbre binaire de recherche, en la comparant de la racine jusqu'à une place libre.",
                    ["donnees.arbre.abr", "algo.arbre"], [F, M, C])


def ex09():
    # I2 (Critique T422) : g et d sont les variables locales de hauteur (des nombres, comme dans le TD) ; les nœuds du
    # programme s'appellent n2, n8… (R-C9, contrôlé). D1 : aucune ligne citée n'est la valeur d'un nœud (R-C10).
    fonc_f = "def f(a):\n    if a is None:\n        return 0\n    return 1 + f(a.gauche)"
    tf = arbre("f9", T(4, T(1), T(15, T(13, T(14)))))
    code_f = fonc_f + "\nn13 = Noeud(13, Noeud(14))\nn15 = Noeud(15, n13)\na = Noeud(4, Noeud(1), n15)"
    lr, l0 = num(PRE_NOEUD, 3), num(PRE_NOEUD, 2)
    ch_g = [tf.v, tf.g.v]
    F = [
        combien(tf, "Que renvoie f(a), pour l'arbre a dessiné ?", None, 2, 0, 8,
                [f"La ligne {lr} n'appelle f que sur un seul côté : lequel ?"],
                f"f(a) = 1 + f(a.gauche) : on compte {ch_g[0]}, puis {ch_g[1]}, puis l'arbre vide sous {ch_g[1]} renvoie 0. 1 + 1 + 0 = 2.",
                f"Écris les appels l'un sous l'autre : f(nœud {tf.v}), puis f sur son enfant gauche…",
                {str(taille(tf)): "f s'appelle-t-elle aussi sur a.droit ?",
                 "3": f"Que renvoie f sur l'arbre vide, à la ligne {l0} ?"},
                code=code_f, verifier="f(a)", pre=PRE_NOEUD, secrets=["renvoie 3"]),
        combien(tf, "Que renvoie f(a.droit), pour l'arbre a dessiné ?", None, 3, 0, 8,
                [f"a.droit est le nœud {tf.d.v} : que vaut son enfant gauche ?"],
                f"f compte les nœuds en descendant toujours à gauche : {et(chemin_gauche(tf.d))}. Le sous-arbre droit donne plus que l'arbre entier.",
                f"Écris les appels l'un sous l'autre, en partant du nœud {tf.d.v}.",
                {"1": f"Le nœud {tf.d.v} a-t-il un enfant gauche ?", "2": f"Le nœud {tf.d.g.v} a-t-il un enfant gauche ?"},
                code=code_f, verifier="f(a.droit)", pre=PRE_NOEUD),
    ]
    fonc_h = ("def hauteur(a):\n    if a is None:\n        return -1\n    g = hauteur(a.gauche)\n"
              "    d = hauteur(a.droit)\n    return 1 + max(g, d)")
    tm = arbre("m9", T(5, T(2, T(1), T(4)), T(8, None, T(9, T(7)))))
    code_m = fonc_h + "\nu, w = Noeud(1), Noeud(4)\nn2 = Noeud(2, u, w)\nn9 = Noeud(9, Noeud(7))\nn8 = Noeud(8, None, n9)\na = Noeud(5, n2, n8)"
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
                {"3": f"Pars-tu bien de a.droit, le nœud {tm.d.v} ? Que renvoie hauteur sur une feuille ?"}, code=code_m, verifier="hauteur(a.droit)", pre=PRE_NOEUD),
        combien(tm, "Que renvoie hauteur(a), pour l'arbre a dessiné ?", None, 3, 0, 8,
                ["max garde le plus grand des deux côtés : lequel est le plus haut ?"],
                "La racine renvoie 1 + max(hauteur à gauche, hauteur à droite). Le côté le plus large n'est pas forcément le plus haut.",
                "Calcule ce que renvoient les deux sous-arbres de la racine, puis la dernière ligne.",
                {"4": plus_un, "2": "As-tu gardé le plus grand des deux côtés, puis ajouté 1 ?"},
                code=code_m, verifier="hauteur(a)", pre=PRE_NOEUD),
    ]
    fonc_c = "def f(a):\n    if a is None:\n        return 1\n    g = f(a.gauche)\n    d = f(a.droit)\n    return g + d"
    tc = arbre("c9", T(4, T(2, None, T(3)), T(7, T(6, T(5)), T(9))))
    code_c = fonc_c + "\nn3 = Noeud(3)\nn2 = Noeud(2, None, n3)\nn6 = Noeud(6, Noeud(5))\nn7 = Noeud(7, n6, Noeud(9))\na = Noeud(4, n2, n7)"
    n = taille(tc)
    C = [
        # D12 (Critique T422) : la feuille est dans l'arbre dessiné, et la phrase dit d'abord que c'est une feuille
        combien(tc, f"a.gauche.droit est la feuille {tc.g.d.v}. Que renvoie f(a.gauche.droit) ?", None, 2, 0, 6,
                ["Une feuille a deux sous-arbres vides : que renvoie f pour chacun ?"],
                "f(None) renvoie 1 : sur une feuille, g et d valent 1, et f renvoie 1 + 1 = 2.",
                "Écris les deux appels sur les sous-arbres vides, puis la dernière ligne.",
                {"1": "Une feuille a-t-elle un seul sous-arbre vide, ou deux ?", "0": "Que renvoie f(None) ?"},
                code=code_c, verifier="f(a.gauche.droit)", pre=PRE_NOEUD),
        combien(tc, "Que renvoie f(a.gauche), pour l'arbre a dessiné ?", None, 3, 0, 10,
                [f"a.gauche est le nœud {tc.g.v} : combien d'arbres vides y a-t-il sous lui, en tout ?"],
                f"{tc.g.v} a un côté vide (1) et une feuille {tc.g.d.v} (2) : 1 + 2 = 3.",
                "Remonte depuis les arbres vides : chacun renvoie 1.",
                {"2": f"Le côté gauche de {tc.g.v} est vide : que renvoie f sur lui ?"},
                code=code_c, verifier="f(a.gauche)", pre=PRE_NOEUD),
        combien(tc, "Que renvoie f(a), pour l'arbre a dessiné ?", None, n + 1, 0, 14,
                ["Pour un nœud, f ajoute-t-elle quelque chose à ce que renvoient ses sous-arbres ?"],
                f"f compte les arbres vides : {n + 1} pour un arbre de {n} nœuds. Un arbre binaire a toujours un vide de plus que de nœuds.",
                "Compte les arbres vides sur le dessin : deux sous une feuille, un sous un nœud qui n'a qu'un enfant.",
                {str(n): "f compte-t-elle les nœuds, ou ajoute-t-elle seulement ce que renvoient les arbres vides ?"},
                code=code_c, verifier="f(a)", pre=PRE_NOEUD),
    ]
    return exercice(9, "combien", "Que renvoie la fonction ?",
                    "Lire une fonction récursive sur un arbre : son cas de base, ses appels sur les sous-arbres, ce qu'elle renvoie.",
                    ["donnees.arbre", "algo.arbre", "prog.recursivite"], [F, M, C], pre=PRE_NOEUD)


def chemin_gauche(t):
    """Les étiquettes en descendant toujours à gauche depuis t."""
    out = []
    while t is not None:
        out.append(t.v)
        t = t.g
    return out


def ex10():
    # I2 (Critique T422) : g et d restent les variables locales des fonctions, comme dans le TD ; les nœuds du programme
    # s'appellent b, c, e… (R-C9, contrôlé). R-C10 : la page cite tous les numéros de ligne d'une « erreur » (« La ligne
    # N est correcte ») ; les valeurs des nœuds et la réponse sont donc hors des numéros du programme (6 à 17).
    taille_ok = ["def taille(a):", "    if a is None:", "        return 0", "    g = taille(a.gauche)",
                 "    d = taille(a.droit)", "    return 1 + g + d"]
    haut_ok = ["def hauteur(a):", "    if a is None:", "        return -1", "    g = hauteur(a.gauche)",
               "    d = hauteur(a.droit)", "    return 1 + max(g, d)"]
    somme_ok = ["def somme(a):", "    if a is None:", "        return 0", "    g = somme(a.gauche)",
                "    d = somme(a.droit)", "    return a.valeur + g + d"]

    def avec(l, i, x):
        l = list(l)
        l[i] = x
        return l
    # B1 (Critique T424, décision du 15/12) : ni « return 1 » au cas de base, ni l'appel sur a, déjà corrigés dans la
    # feuille 2 du TD. F1 : la dernière ligne additionne g deux fois et oublie d, bien visible sur un arbre dont le côté
    # droit est le plus gros (3 au lieu de 5). Pas « d = taille(a.gauche) » : « g = taille(a.droit) » le corrigerait aussi
    # (deux lignes corrigeables, R-C5). Contrôlé par R-C17 (reprises_td).
    tf = arbre("f10", T(2, T(1), T(4, T(3), T(5))))
    bf = ["u, w = Noeud(3), Noeud(5)", "c = Noeud(4, u, w)", "a = Noeud(2, Noeud(1), c)", "print(taille(a))"]
    F = [
        erreur(f"La fonction taille doit renvoyer le nombre de nœuds. Afficher la taille de l'arbre dessiné : {taille(tf)}.",
               avec(taille_ok, 5, "    return 1 + g + g") + bf, 5, "    return 1 + g + d",
               ["    return g + d", "    return 1 + d + d"],
               f"La dernière ligne ajoutait deux fois g, la taille du sous-arbre gauche (la feuille {tf.g.v}), et jamais d, "
               f"celle du sous-arbre droit. Elle doit compter le nœud, puis ses deux sous-arbres.",
               ["Quels nœuds le programme a-t-il comptés pour trouver ce résultat ? Lesquels a-t-il oubliés ?"],
               t=tf, ou="ex10 F1", autres_lignes=[(3, "    g = taille(a.droit)"), (4, "    d = taille(a.gauche)")]),
    ]
    tm1 = arbre("m10", T(4, T(1, None, T(5, None, T(2))), T(16)))
    tm2 = arbre("n10", T(4, T(2, T(1)), T(5, None, T(3))))
    bm1 = ["e = Noeud(5, None, Noeud(2))", "b = Noeud(1, None, e)", "a = Noeud(4, b, Noeud(16))", "print(hauteur(a))"]
    bm2 = ["b = Noeud(2, Noeud(1))", "c = Noeud(5, None, Noeud(3))", "a = Noeud(4, b, c)", "print(taille(a))"]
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
    tc1 = arbre("p10", T(4, T(2), T(5, T(1, None, T(3)))))
    tc2 = arbre("q10", T(1, T(2), T(5, None, T(4, None, T(3)))))
    tc3 = arbre("r10", T(3, T(1), T(5, T(4, T(2)), T(16))))
    bc1 = ["e = Noeud(1, None, Noeud(3))", "c = Noeud(5, e)", "a = Noeud(4, Noeud(2), c)", "print(taille(a))"]
    bc2 = ["c = ArbreBinaire(4)", "c.droit = ArbreBinaire(3)", "b = ArbreBinaire(5, None, c)",
           "a = ArbreBinaire(1, None, b)", "a.gauche = ArbreBinaire(2)", "print(hauteur(a))"]
    bc3 = ["e = Noeud(4, Noeud(2))", "c = Noeud(5, e, Noeud(16))", "a = Noeud(3, Noeud(1), c)", "print(somme(a))"]
    som = sum(n.v for n in tc3.noeuds())
    C = [
        # B1 (Critique T424) : une autre erreur d'appel que celle du TD (l'appel sur a) : l'appel reçoit la valeur du nœud,
        # un nombre, au lieu d'un sous-arbre. Le message vient de l'appel suivant, où a est ce nombre : il faut lire la
        # trace d'une récursion. Pas « g = a.gauche » : « return 1 + taille(g) + d » le corrigerait aussi (R-C5).
        erreur(f"Afficher la taille de l'arbre dessiné : {taille(tc1)}.",
               avec(taille_ok, 3, "    g = taille(a.valeur)") + bc1, 3, "    g = taille(a.gauche)",
               ["    g = taille(a.droit)", "    g = a.gauche"],
               "L'appel recevait a.valeur, un nombre : dans l'appel suivant, a est ce nombre, qui n'a pas d'attribut valeur. "
               "Chaque appel récursif doit recevoir un sous-arbre.",
               ["Le message dit qu'un int n'a pas d'attribut valeur. Dans quel appel a est-il un nombre ? D'où vient ce nombre ?"],
               t=tc1, ou="ex10 C1", autres_lignes=[(1, "    if a is None or a == 0:"), (5, "    return 1 + d")]),
        erreur(f"Afficher la hauteur de l'arbre dessiné : {hauteur(tc2)}. " + AUTRE_NOM,
               avec(haut_ok, 5, "    return 1 + g + d") + bc2, 5, "    return 1 + max(g, d)", ["    return max(g, d)", "    return 1 + min(g, d)"],
               "La hauteur suit le plus long chemin : elle garde le plus haut des deux côtés, max(g, d). Additionner g et d mélange les deux côtés, comme pour la taille.",
               ["La hauteur additionne-t-elle les deux côtés, ou garde-t-elle le plus long chemin ?"], t=tc2, pre=PRE_AB, ou="ex10 C2",
               autres_lignes=[(3, "    g = hauteur(a.droit)"), (4, "    d = hauteur(a.gauche)")]),
        # D13 (Critique T422) : une erreur de cas de base nouvelle (celle de nsi2-structures-donnees-016 est retirée) :
        # le cas de base teste bien l'arbre vide, mais renvoie sa valeur, comme si l'on s'arrêtait sur une feuille.
        erreur(f"La fonction somme doit renvoyer la somme des valeurs des nœuds. Afficher la somme de l'arbre dessiné : {som}.",
               avec(somme_ok, 2, "        return a.valeur") + bc3, 2, "        return 0", ["        return None", "        return 1"],
               "Au cas de base, a est l'arbre vide, None : il n'a pas de valeur. La somme d'un arbre vide vaut 0 ; "
               "la dernière ligne ajoute les valeurs des nœuds.",
               ["Au cas de base, que vaut a ? A-t-il une valeur ?"], t=tc3, ou="ex10 C3",
               autres_lignes=[(1, "    if a.gauche is None:"), (5, "    return g + d")]),
    ]
    return exercice(10, "erreur", "La fonction récursive qui se trompe",
                    "Trouver et corriger l'erreur d'une fonction récursive sur un arbre : cas de base, appels, valeur renvoyée.",
                    ["donnees.arbre", "algo.arbre", "prog.recursivite", "prog.debogage"], [F, M, C], pre=PRE_NOEUD)


# ================================================================== les exercices 11 à 18 (T428)
# Décision de l'enseignant du 15/12 : les exercices 11 à 15 sont « le cœur du bac » (avec deux thèmes cochés, ce sont les
# derniers qu'une classe voit ; chacun tient seul) : compléter une fonction récursive (11), est-ce un ABR (12), encadrer la
# hauteur (13), la largeur avec une file (14), la convention d'un sujet (15). Les exercices 16 à 18 reprennent trois
# exercices du premier pilote (T403), corrigés : associer (16), erreur de construction (17), mémo (18).
# Rien n'est repris du TD des arbres (arbre/, abr/), des TD type bac (td-bac-arbres/, td-bac-abr/) ni de la banque
# « Structures de données » (lus avant d'écrire : voir le rapport T428).

def ex11():
    # Trois fonctions que ni le TD, ni les TD type bac, ni « Structures de données » ne font écrire. Le TD fait compléter
    # taille, hauteur, somme, nb_feuilles ; le TD type bac, la plus grande somme racine-feuille : on garde la forme
    # (cas de base, deux appels, une ligne qui combine) avec d'autres combinaisons. 10 lignes au plus, 28 caractères :
    # d'où « v = a.valeur » (la ligne « return max(a.valeur, g, d) » en aurait 30).
    # Les arbres : la valeur cherchée est dans le sous-arbre que l'erreur typique oublie (C23).
    # T432 (Critique T430) :
    #  - I2, R-C21 : deux pièces d'un trou ne font jamais la même chose (au Facile, « a » et « None » renvoyaient tous deux
    #    None) et la bonne n'est pas la seule de sa sorte (0 était le seul nombre) : « 20 », le cas de base du minimum
    #    (l'erreur : confondre ce que renvoie l'arbre vide pour max et pour min), et « a.valeur » (une vraie erreur de cas
    #    de base, AttributeError) ;
    #  - I6 : « positives » se lit « 0 compris » en mathématiques, alors que le code teste v > 0 : « plus grandes que 0 ».
    #    Au Moyen, des températures et le gel (au-dessus de 0 : pas de gel), un exemple d'ailleurs, qui donne son sens au
    #    « > 0 » ;
    #  - D8 : au Costaud, un coup de pouce par trou (le troisième portait sur aucun).
    tf = arbre("f11", T(6, T(3, None, T(9)), T(4)))
    mx = max(n.v for n in tf.noeuds())
    exiger(mx == tf.g.d.v and min(n.v for n in tf.noeuds()) > 0, "ex11 F : le maximum doit être dans le sous-arbre gauche")
    F = [completer(f"La fonction maxi doit renvoyer la plus grande valeur d'un arbre (ici, toutes les valeurs sont plus "
                   f"grandes que 0). Afficher celle de l'arbre dessiné : {mx}.",
                   ["def maxi(a):", "    if a is None:", "        return {0}", "    v = a.valeur", "    g = maxi(a.gauche)",
                    "    d = maxi(a.droit)", "    return max(v, {1})", "b = Noeud(3, None, Noeud(9))", "a = Noeud(6, b, Noeud(4))",
                    "print(maxi(a))"],
                   [("0", ["20", "a.valeur"]), ("g, d", ["d", "g + d"])],
                   "L'arbre vide renvoie 0, plus petit que toutes les valeurs de l'arbre : max ne le garde jamais à la place "
                   "d'une vraie valeur. Puis max compare la valeur du nœud et les plus grandes valeurs de ses deux sous-arbres : "
                   "la plus grande peut être n'importe où, ici sous le nœud 3.",
                   ["Que doit renvoyer l'arbre vide pour que max ne le choisisse jamais à la place d'une vraie valeur ?",
                    "Où est la plus grande valeur du dessin ? La dernière ligne regarde-t-elle ce côté ?"],
                   t=tf, ou="ex11 F")]
    # Moyen : un « et » de trois conditions ; la température sous 0 est dans le sous-arbre droit, que les deux erreurs
    # proposées oublient (l'appel sur a.gauche, le « and » sans d). Le cas de base (True) est donné, et expliqué.
    tm = arbre("m11", T(5, T(2), T(8, T(-3))))
    exiger(min(n.v for n in tm.noeuds()) == tm.d.g.v < 0, "ex11 M : la seule valeur sous 0 est à droite")
    M = [completer("Des températures (en °C) sont rangées dans un arbre. La fonction sans_gel doit renvoyer True si toutes "
                   "sont plus grandes que 0, et False sinon. Afficher le résultat pour l'arbre dessiné : False.",
                   ["def sans_gel(a):", "    if a is None:", "        return True", "    v = a.valeur", "    g = sans_gel(a.gauche)",
                    "    d = sans_gel({0})", "    return {1}", "c = Noeud(8, Noeud(-3))", "a = Noeud(5, Noeud(2), c)",
                    "print(sans_gel(a))"],
                   [("a.droit", ["a.gauche", "a"]), ("v > 0 and g and d", ["v > 0 or g or d", "v > 0 and g"])],
                   f"Pas de gel : chaque température est plus grande que 0, celle du nœud et celles de ses deux sous-arbres. "
                   f"D'où and, et un appel sur chaque sous-arbre : ici, {nb(-3)} est sous le nœud 8, à droite de la racine. "
                   f"L'arbre vide n'a aucune température à 0 ou en dessous : il renvoie True.",
                   [f"Où est la température sous 0 du dessin ? L'appel de la ligne {num(PRE_NOEUD, 5)} descend-il de ce côté ?",
                    "Pour qu'il n'y ait aucun gel, faut-il qu'une seule des trois conditions soit vraie, ou les trois ?"],
                   t=tm, ou="ex11 M")]
    # Costaud : le cas de base n'est plus 0. Des notes sur 20 : l'arbre vide renvoie 20, qui ne gagne jamais contre une
    # vraie note plus petite. La plus petite note est dans le sous-arbre droit, sous un nœud qui n'a qu'un enfant.
    tc = arbre("c11", T(12, T(15), T(9, None, T(4))))
    mn = min(n.v for n in tc.noeuds())
    exiger(mn == tc.d.d.v, "ex11 C : le minimum doit être au bout du sous-arbre droit")
    C = [completer(f"Les notes sur 20 d'un devoir sont rangées dans un arbre. La fonction mini doit renvoyer la plus petite note. "
                   f"Afficher celle de l'arbre dessiné : {mn}.",
                   ["def mini(a):", "    if a is None:", "        return {0}", "    v = a.valeur", "    g = mini({1})",
                    "    d = mini(a.droit)", "    return min(v, {2})", "c = Noeud(9, None, Noeud(4))", "a = Noeud(12, Noeud(15), c)",
                    "print(mini(a))"],
                   [("20", ["0", "None"]), ("a.gauche", ["a", "a.valeur"]), ("g, d", ["g", "g + d"])],
                   "Une note ne dépasse jamais 20 : l'arbre vide renvoie 20, que min ne garde jamais à la place d'une note plus "
                   "petite. 0 serait toujours la plus petite. Chaque appel reçoit un sous-arbre, a.gauche puis a.droit, et min "
                   "compare la note du nœud aux plus petites notes de ses deux sous-arbres.",
                   # D8 : trois trous, deux coups de pouce au plus (le schéma) ; le second porte sur les trous 2 et 3
                   ["Que doit renvoyer l'arbre vide pour que min ne le choisisse jamais à la place d'une vraie note ?",
                    f"Quel arbre l'appel de la ligne {num(PRE_NOEUD, 4)} reçoit-il : est-il plus petit que a ? "
                    "Et la dernière ligne, quelles notes compare-t-elle : où est la plus petite note du dessin ?"],
                   t=tc, ou="ex11 C")]
    return exercice(11, "completer", "La fonction récursive à compléter",
                    "Compléter une fonction récursive sur un arbre : ce que renvoie l'arbre vide, les appels, ce qu'on en fait.",
                    ["donnees.arbre", "algo.arbre", "prog.recursivite"], [F, M, C], pre=PRE_NOEUD)


def ex12():
    # « Est-ce un ABR ? » sur des arbres DESSINÉS (la banque voisine, 019 Moyen, le demande sur un arbre écrit en code, et
    # le TD le fait cocher sur trois arbres de même forme). L'erreur visée : comparer une clé à son parent seulement
    # (TD : « Il faut comparer chaque clé à tous ses ancêtres »). Chaque affirmation a son arbre ; tout est calculé :
    # est_abr (bornes de tous les ancêtres), mal_placees, localement_ordonne, possibles (chaque valeur essayée).
    VF_ABR.clear()
    ABR = "Cet arbre est un arbre binaire de recherche (ABR)."
    def exp_abr(t):
        return f"Pour chaque nœud, toutes les clés de son sous-arbre gauche sont plus petites, celles de son sous-arbre droit plus grandes. Son parcours infixe, {suite(infixe(t))}, est croissant."
    fa = arbre("f12a", T(20, T(11), T(32, None, T(40, T(36)))))
    fb = arbre("f12b", T(18, T(25, T(9)), T(30, T(22))))
    fd = arbre("f12d", T(30, T(14, T(9), T(35)), T(41)))
    exiger(est_abr(fa) and not est_abr(fb) and not est_abr(fd), "ex12 F : ABR")
    exiger(mal_placees(fb) == [25] and mal_placees(fd) == [35] and localement_ordonne(fd), "ex12 F : clés mal placées")
    F = [
        vf(fa, ABR, est_abr, True, f"Chaque clé est plus grande que tout son sous-arbre gauche et plus petite que tout le droit : l'infixe {suite(infixe(fa))} est croissant."),
        vf(fb, ABR, est_abr, False, "25 est à gauche de 18, mais il est plus grand que 18 : il devrait être à sa droite."),
        # la vérification fausse, vraie ici, juste avant l'affirmation sur le même arbre
        vf(fd, "Dans cet arbre, chaque enfant gauche est plus petit que son parent, et chaque enfant droit plus grand.",
           localement_ordonne, True, "C'est vrai nœud par nœud : 9 < 14 < 35 et 14 < 30 < 41.", secrets=["n'est pas un ABR"]),
        vf(fd, ABR, est_abr, False,
           "35 est bien à droite de 14, mais dans le sous-arbre gauche de 30 : il devrait être plus petit que 30. "
           "On compare chaque clé à tous ses ancêtres."),
    ]
    ma = arbre("m12a", T(25, T(12, T(7), T(18)), T(40, T(22), T(47))))
    mb = arbre("m12b", T(50, T(30, T(20), T(45, None, T(55))), T(70)))
    mc = arbre("m12c", T(33, T(15, T(8, None, T(11)), T(21)), T(60, T(47, T(39)))))
    md = arbre("m12d", T(40, T(28, T(21, None, T(44))), T(52, T(47))))
    mf = arbre("m12f", T(50, T(20, None, T(35, T(28)))))
    exiger(mal_placees(ma) == [22] and mal_placees(mb) == [55] and est_abr(mc) and mal_placees(md) == [44]
           and est_abr(mf), "ex12 M : clés mal placées")
    M = [
        vf(ma, ABR, est_abr, False,
           "22 est bien à gauche de 40, mais il est dans le sous-arbre droit de 25 : il devrait être plus grand que 25."),
        vf(mb, "Dans cet arbre, la clé 55 est mal placée.", lambda t: mal_placees(t) == [55], True,
           "55 est à droite de 45 (juste), mais dans le sous-arbre gauche de 50 : il devrait être plus petit que 50."),
        vf(mc, ABR, est_abr, True, exp_abr(mc) + " Un ABR n'a pas besoin d'être équilibré."),
        vf(md, "Dans cet arbre, la clé 47 est mal placée.", lambda t: 47 in mal_placees(t), False,
           "47 est à gauche de 52 et à droite de 40 : il est bien placé. C'est 44 qui l'est mal : il est dans le sous-arbre gauche de 40 et de 28."),
        vf(mf, ABR, est_abr, True,
           "35 est à droite de 20 et dans le sous-arbre gauche de 50 : entre les deux. 28 est entre 20 et 35. Un ABR peut avoir une seule branche, qui tourne."),
    ]
    # Costaud : une clé « ? » à placer. Les valeurs possibles sont calculées en essayant chaque entier de 1 à 99.
    ca = arbre("c12a", T(20, T(12, T(7, None, T(9)), T("?")), T(31)))
    cb = arbre("c12b", T(8, T(3, T(1), T(6, None, T("?"))), T(13, T(11))))
    cc = arbre("c12c", T(40, T(25, T(18)), T(50, T("?"), T(62, T(57)))))
    cd = arbre("c12d", T(30, T(12, T(5, None, T(33))), T(45, None, T("?"))))
    ce = arbre("c12e", T(60, T(27, T(15), T(41, T("?"))), T(72, None, T(80))))
    cf = arbre("c12f", T(14, T(6), T(22, T("?", T(16)), T(29, None, T(35)))))
    pa, pb, pc, pd, pe, pf = (possibles(x) for x in (ca, cb, cc, cd, ce, cf))
    exiger(pa == list(range(13, 20)) and pb == [7] and pc == list(range(41, 50)) and pd == [] and
           pe == list(range(28, 41)) and pf == list(range(17, 22)), f"ex12 C : valeurs possibles {pa} {pb} {pc} {pd} {pe} {pf}")
    PEUT = "Pour que cet arbre soit un ABR, la clé « ? » peut valoir {}."
    C = [
        vf(ca, PEUT.format(17), lambda t: 17 in possibles(t), True,
           "La clé « ? » est à droite de 12 et dans le sous-arbre gauche de 20 : elle doit être plus grande que 12 et plus petite que 20. 17 convient."),
        vf(cb, PEUT.format(9), lambda t: 9 in possibles(t), False,
           "La clé « ? » est à droite de 6 : plus grande que 6. Mais elle est aussi dans le sous-arbre gauche de 8 : plus petite que 8. 9 ne convient pas."),
        # T432 (I5, R-C24) : « doit être plus grande que 40 » dépendait de la place des clés égales (vrai si elles sont
        # toutes différentes, faux si les égales vont à droite, comme dans le sujet du TD type bac) : une valeur hors de
        # l'encadrement, fausse dans les trois conventions.
        vf(cc, PEUT.format(38), lambda t: 38 in possibles(t), False,
           "La clé « ? » est dans le sous-arbre droit de la racine 40 : elle doit être plus grande que 40. 38 ne convient pas."),
        # T432 (D9) : l'explication la plus longue de la banque (36 mots), coupée en deux phrases
        vf(cd, "Aucune valeur de la clé « ? » ne fait de cet arbre un ABR.", lambda t: possibles(t) == [], True,
           "33 est à droite de 5, mais dans le sous-arbre gauche de 12 et de 30. Il est plus grand qu'eux : l'arbre n'est pas un ABR, quelle que soit la valeur de « ? »."),
        vf(ce, PEUT.format(26), lambda t: 26 in possibles(t), False,
           "La clé « ? » est dans le sous-arbre droit de 27 : elle doit être plus grande que 27. Elle est aussi à gauche de 41 : plus petite que 41."),
        vf(cf, "Pour que cet arbre soit un ABR, la clé « ? » doit être plus petite que la racine 14.", lambda t: all(v < 14 for v in possibles(t)), False,
           "La clé « ? » est dans le sous-arbre droit de 14 : elle doit être plus grande que 14. Elle doit aussi dépasser 16, son enfant gauche, et rester sous 22."),
    ]
    # T432 (R-C24) : chaque affirmation a la même réponse quelle que soit la place des clés égales (toutes différentes,
    # égales à droite comme dans le sujet du TD type bac, égales à gauche) : recalculée dans les trois conventions.
    for t, texte, test in VF_ABR:
        reponses = set()
        for c in CONVENTIONS:
            CONVENTION["c"] = c
            reponses.add(bool(test(t)))
        CONVENTION["c"] = CONVENTIONS[0]
        exiger(len(reponses) == 1, f"ex12 : « {texte} » dépend de la place des clés égales (R-C24)")
    VF_ABR.clear()
    # L'objectif dit la convention du cours, que suivent les explications (« plus grande que 40 »).
    return exercice(12, "vraifaux", "Est-ce un ABR ?",
                    "Dire si un arbre binaire est un arbre binaire de recherche (clés toutes différentes), en comparant chaque "
                    "clé à tous ses ancêtres.",
                    ["donnees.arbre.abr"], [F, M, C])



def possible(n, h):
    return h in HAUTEURS[n]


def ex13():
    # Encadrer la hauteur d'un arbre de taille donnée, et la taille pour une hauteur donnée (décision du 15/12), en
    # paniers « Possible » / « Impossible ». Chaque carte est vérifiée par l'énumération HAUTEURS (aucune formule).
    # Le TD fait calculer la plus grande et la plus petite hauteur pour 7 et 10 nœuds, et l'encadrement pour la hauteur
    # 3 (de 4 à 15 nœuds) : aucune de ces valeurs ne revient ici. Le Costaud relie la hauteur au coût d'une recherche
    # dans un ABR (au plus hauteur + 1 comparaisons, le cours) : chaque carte demande le calcul, aucune ne se range au mot.
    def c(texte, juste, retour):
        return carte(texte, 0 if juste else 1, retour)
    noms = ["Possible", "Impossible"]
    # T432 (R-C27 : D5 de T405, « Peut-on dessiner… » devient « Peux-tu dessiner… », revenu ici)
    consigne = ("Peux-tu dessiner un arbre binaire de cette taille (nombre de nœuds) et de cette hauteur ? "
                "La hauteur compte les arêtes du plus long chemin : un nœud seul a une hauteur 0.")
    F = [paniers(consigne, noms, [
        c("5 nœuds, hauteur 4", possible(5, 4), "Placés les uns sous les autres, 5 nœuds sont reliés par combien d'arêtes ?"),
        c("5 nœuds, hauteur 5", possible(5, 5), "Un chemin de 5 arêtes passe par combien de nœuds ?"),
        c("2 nœuds, hauteur 1", possible(2, 1), "Une racine et un enfant : combien d'arêtes entre eux ?"),
        # T432 (D6) : « 1 nœud, hauteur 1 » avait sa réponse dans la consigne (« un nœud seul a une hauteur 0 »)
        c("3 nœuds, hauteur 3", possible(3, 3), "Une hauteur 3 demande un chemin de 3 arêtes : combien de nœuds au moins ?"),
        c("6 nœuds, hauteur 0", possible(6, 0), "Avec une hauteur 0, combien de nœuds l'arbre peut-il avoir ?"),
        c("4 nœuds, hauteur 2", possible(4, 2), "Peux-tu ranger 4 nœuds aux profondeurs 0, 1 et 2, sans aller plus bas ?")],
        ["Dessine au brouillon l'arbre le plus haut possible : une seule branche. Combien d'arêtes a-t-il ?"],
        "Avec n nœuds, la hauteur va au plus jusqu'à n − 1 : l'arbre filiforme, une seule branche. "
        "Dans l'autre sens, une hauteur h demande au moins h + 1 nœuds.", reflexion=5)]
    M = [paniers(consigne, noms, [
        c("6 nœuds, hauteur 2", possible(6, 2), "Combien de nœuds tiennent au plus aux profondeurs 0, 1 et 2 ?"),
        c("8 nœuds, hauteur 2", possible(8, 2), "Remplis les profondeurs 0, 1 et 2 : combien de nœuds au plus ?"),
        c("4 nœuds, hauteur 1", possible(4, 1), "Une racine et ses enfants : combien de nœuds au plus ?"),
        c("12 nœuds, hauteur 3", possible(12, 3), "Combien de nœuds tiennent au plus jusqu'à la profondeur 3 ? Et au moins ?"),
        c("32 nœuds, hauteur 4", possible(32, 4), "Combien de nœuds tiennent au plus aux profondeurs 0 à 4 ?"),
        c("20 nœuds, hauteur 4", possible(20, 4), "Jusqu'à la profondeur 3, combien de nœuds tiennent au plus ? Et jusqu'à 4 ?")],
        ["Pour être le plus bas possible, un arbre remplit chaque niveau avant de descendre : combien de nœuds par niveau ?"],
        "Pour l'arbre le plus bas, on remplit chaque niveau avant de descendre : 1 nœud, puis 2, puis 4, puis 8, puis 16. "
        "Une hauteur 2 tient au plus 7 nœuds, une hauteur 3 au plus 15, une hauteur 4 au plus 31.", reflexion=10)]
    # le coût d'une recherche : au plus hauteur + 1 comparaisons ; « toute recherche » : la hauteur la plus petite
    # possible ; « peut demander » : une hauteur possible assez grande
    def toute(n, k):
        return any(h + 1 <= k for h in HAUTEURS[n])
    def peut(n, k):
        return any(h + 1 >= k for h in HAUTEURS[n])
    consigne_c = ("Peux-tu construire cet arbre ? La hauteur compte les arêtes ; dans un ABR, une recherche fait au plus "
                  "hauteur + 1 comparaisons.")
    C = [paniers(consigne_c, noms, [
        c("Un ABR de 20 clés, où toute recherche fait au plus 4 comparaisons", toute(20, 4),
          "Avec au plus 4 comparaisons, quelle hauteur au plus ? Combien de clés tiennent alors ?"),
        c("Un ABR de 20 clés, où toute recherche fait au plus 5 comparaisons", toute(20, 5),
          "Avec au plus 5 comparaisons, quelle hauteur au plus ? Combien de clés tiennent alors ?"),
        c("Un ABR de 20 clés, où chercher une clé peut demander 20 comparaisons", peut(20, 20),
          "Insérées dans l'ordre croissant, 20 clés donnent quelle hauteur ?"),
        c("Un ABR de 20 clés, où chercher une clé peut demander 21 comparaisons", peut(20, 21),
          "Une recherche compare des clés de l'arbre : combien de clés au plus sur un seul chemin ?"),
        # T432 (D5, règle de T424 § 6.9) : chaque carte du Costaud demande le raisonnement du niveau, en deux étapes. Les
        # cartes « hauteur 3, avec 3 nœuds », « hauteur 6, avec 7 nœuds » (le Facile) et « hauteur 2, avec 9 nœuds » (le
        # Moyen) sont remplacées : deux ABR près de la borne (7 clés tiennent en hauteur 2, pas 8), et la hauteur 5 de
        # part et d'autre de sa borne (63 nœuds au plus).
        c("Un ABR de 7 clés, où toute recherche fait au plus 3 comparaisons", toute(7, 3),
          "Avec au plus 3 comparaisons, quelle hauteur au plus ? Combien de clés tiennent alors ?"),
        c("Un ABR de 8 clés, où toute recherche fait au plus 3 comparaisons", toute(8, 3),
          "Avec au plus 3 comparaisons, quelle hauteur au plus ? Combien de clés tiennent alors ?"),
        c("Un arbre de hauteur 5, avec 40 nœuds", possible(40, 5), "Jusqu'à la profondeur 5, combien de nœuds tiennent au plus ? Et au moins ?"),
        c("Un arbre de hauteur 5, avec 64 nœuds", possible(64, 5), "Jusqu'à la profondeur 5, combien de nœuds tiennent au plus ?")],
        ["Pour chaque carte, cherche l'arbre le plus bas et le plus haut de cette taille. La valeur demandée est-elle entre les deux ?"],
        "Un arbre de hauteur h a entre h + 1 nœuds (une seule branche) et 1 + 2 + 4 + … nœuds jusqu'à la profondeur h "
        "(chaque niveau rempli). Une recherche dans un ABR suit un seul chemin : au plus hauteur + 1 comparaisons.", reflexion=12)]
    return exercice(13, "paniers", "Taille et hauteur possibles",
                    "Encadrer la hauteur d'un arbre binaire de taille donnée, et sa taille pour une hauteur donnée.",
                    ["donnees.arbre", "donnees.arbre.abr"], [F, M, C])


BOUCLE_LARGEUR = ["f = [a]", "while len(f) > 0:", "    n = f.pop(0)", "    v = n.valeur",
                  "    if n.gauche is not None:", "        f.append(n.gauche)", "    if n.droit is not None:", "        f.append(n.droit)"]


def niveaux_de(t, inverse=False):
    """Les niveaux d'un arbre, chacun de gauche à droite (ou de droite à gauche) : « 7 ; puis 3 et 9 ; puis … »."""
    out, niv = [], [t]
    while niv:
        out.append([n.v for n in (niv[::-1] if inverse else niv)])
        niv = [x for n in niv for x in (n.g, n.d) if x]
    return "".join((" ; puis " if i else "") + et(l) for i, l in enumerate(out))


def ex14():
    # Le parcours en largeur avec une file, « niveau par niveau » (mot choisi par l'enseignant le 15/12). Une trace :
    # la valeur v du nœud qui sort de la file, à chaque tour (pas de ligne « Avant la boucle » : v n'existe pas encore).
    # Le TD fait compléter les deux append et compter les tours (avec les None dans la file) ; « Structures de
    # données » fait remettre la boucle en ordre et afficher len(f) : ici, on suit la file, sans len(f).
    # Les arbres : un nœud peu profond à droite sort avant un nœud plus profond à gauche, et le préfixe diffère de la
    # largeur dès le troisième nœud (l'erreur typique : lire en profondeur).
    tf = arbre("f14", T(7, T(3, T(1)), T(9, T(8), T(12))))
    cf = "b = Noeud(3, Noeud(1))\ne = Noeud(12)\nc = Noeud(9, Noeud(8), e)\na = Noeud(7, b, c)"
    tm = arbre("m14", T(7, T(4, T(2), T(6, T(5))), T(9, T(8))))
    cm = "x = Noeud(6, Noeud(5))\ny = Noeud(9, Noeud(8))\nb = Noeud(4, Noeud(2), x)\na = Noeud(7, b, y)"
    tc = arbre("c14", T(2, T(5, T(3, None, T(1)), T(4)), T(8, T(6))))
    cc = "x = Noeud(3, None, Noeud(1))\ny = Noeud(8, Noeud(6))\nb = Noeud(5, x, Noeud(4))\na = Noeud(2, b, y)"
    boucle_c = BOUCLE_LARGEUR[:4] + BOUCLE_LARGEUR[6:] + BOUCLE_LARGEUR[4:6]  # l'enfant droit entre le premier
    for t, code, inv in ((tf, cf + "\n" + "\n".join(BOUCLE_LARGEUR), False), (tm, cm + "\n" + "\n".join(BOUCLE_LARGEUR), False),
                         (tc, cc + "\n" + "\n".join(boucle_c), True)):
        vus, _ = CE.tracer({"code": code, "colonnes": ["v"], "depart": False}, NOEUD)
        attendu = [str(x) for niv in niveaux_de(t, inv).split(" ; puis ") for x in re.split(r", | et ", niv)]
        exiger([l[0] for l in (vus or [])] == attendu, f"ex14 : la trace {vus} n'est pas la largeur {attendu}")
        exiger(largeur(t)[:3] != prefixe(t)[:3], "ex14 : la largeur et le préfixe se distinguent dès le 3e nœud")
    consigne = "Remplis le tableau : la valeur de v à la fin de chaque tour de boucle."
    F = [trace(cf + "\n" + "\n".join(BOUCLE_LARGEUR), ["v"], [[0, 0]],
               f"La file fait sortir les nœuds dans l'ordre où ils sont entrés : la racine, puis ses enfants de gauche à droite, "
               f"puis les leurs. v lit l'arbre {PAR_NIVEAU} : {niveaux_de(tf)}.",
               ["Au premier tour, la racine sort, et ses deux enfants entrent dans la file : lequel entre le premier ?"],
               tf, cf, consigne=consigne, ou="ex14 F", depart=False)]
    M = [trace(cm + "\n" + "\n".join(BOUCLE_LARGEUR), ["v"], [[0, 0]],
               f"v lit l'arbre {PAR_NIVEAU} : {niveaux_de(tm)}. 8 sort avant 5 : il est moins profond, même s'il est à droite.",
               ["Quand 9 sort de la file, quels nœuds y attendent déjà ? Dans quel ordre y sont-ils entrés ?"],
               tm, cm, consigne=consigne, ou="ex14 M", depart=False)]
    C = [trace(cc + "\n" + "\n".join(boucle_c), ["v"], [[0, 0]],
               f"L'enfant droit entre dans la file avant le gauche : chaque {NIVEAU} sort de droite à gauche. {niveaux_de(tc, True)}.",
               ["Au premier tour, quel enfant de la racine entre le premier dans la file ? Lequel sort donc au tour suivant ?"],
               tc, cc, consigne=consigne + " Ici, l'enfant droit entre dans la file avant l'enfant gauche.", ou="ex14 C", depart=False)]
    return exercice(14, "trace", "La file, niveau par niveau",
                    "Suivre le parcours en largeur d'un arbre avec une file : quel nœud sort, à chaque tour.",
                    ["donnees.arbre", "algo.arbre", "donnees.file"], [F, M, C], pre=PRE_NOEUD)


def h_noeuds(t):
    """La hauteur comptée en nœuds (arbre vide : 0, un nœud seul : 1), la convention de certains sujets."""
    return 0 if t is None else 1 + max(h_noeuds(t.g), h_noeuds(t.d))


def ex15():
    # Ce qu'un sujet de bac change (décision du 15/12 : « la convention du sujet »), toujours pris dans un sujet réel du
    # site (R-C23, Critique T430, I4), nommé avec sa référence dans le retour juste ou l'explication :
    #  - la hauteur comptée en nœuds (22-NSIJ2ME1 : « On convient que la hauteur d'un arbre ne contenant qu'un nœud vaut 1
    #    et la hauteur de l'arbre vide vaut 0 »), dite comme le TD des arbres la dit (« Un sujet dit : « un arbre réduit à un
    #    nœud a une hauteur 1, l'arbre vide 0 » ») : F1, M2, C1 ;
    #  - l'ordre des paramètres de la classe du même sujet, Noeud(g, v, d), écrit dans la consigne (D2 : le TD apprend à ne
    #    pas le supposer) : F2, et C2 avec sa convention de hauteur, lue dans le code ;
    #  - des fonctions à la place des attributs, celles du sujet 22-NSIJ1ME1 (le TD type bac des arbres) : valeur_racine,
    #    arbre_gauche, arbre_droit (M1). L'ex. 18 prend celles d'un autre sujet (22-NSIJ2LR1).
    # T432 : « Dans ce sujet » sans sujet à l'écran (D1) devient « Un sujet dit » ; le Facile est allégé (I1 : 4 nœuds en F1,
    # durée recalculée avec les appels de hauteur et toute écriture d'un côté) ; les écritures justes autrement ont leur
    # clé (I3, D11, R-C26). Chaque arbre a son plus long chemin d'un seul côté (C23) : les distracteurs viennent de la
    # convention du cours (arêtes) et de la taille.
    SUJET = "Un sujet dit : « un arbre réduit à un nœud a une hauteur 1, l'arbre vide 0 »."
    CLASSE = "Un sujet écrit la classe Noeud(g, v, d) : la valeur est au milieu."
    ME1, J1ME1 = ref_sujet("22-NSIJ2ME1"), ref_sujet("22-NSIJ1ME1")
    fonc = "def hauteur(a):\n    if a is None:\n        return 0\n    g = hauteur(a.gauche)\n    d = hauteur(a.droit)\n    return 1 + max(g, d)"
    l0 = num(PRE_NOEUD, 2)
    t1 = arbre("f15a", T(6, T(5), T(7, None, T(9))))
    exiger((h_noeuds(t1), hauteur(t1), taille(t1), h_noeuds(t1.d), hauteur(t1.d)) == (3, 2, 4, 2, 1), "ex15 F : mesures")
    code_f = fonc + "\nb = Noeud(7, None, Noeud(9))\na = Noeud(6, Noeud(5), b)\nprint(hauteur(a))"
    # Au Facile, la convention seule : la seconde question reprend le même programme et le même arbre (relus, pas lus) et
    # mesure un sous-arbre, dont la racine 4 est aussi un distracteur (la valeur du nœud au lieu de sa hauteur).
    F = [
        sortie(code_f,
               # le retour juste ne cite pas le chemin (6, 4 et 9) : il donnerait la réponse de la question suivante (R-C1)
               ("3", "Une feuille renvoie 1 + max(0, 0) = 1, et chaque nœud ajoute 1 en remontant : on compte les nœuds du "
                     f"plus long chemin depuis la racine. C'est la convention du {ME1[3:]}."),
               # R28 : « 2 » vient des arêtes (le cours), ou du chemin le plus court (6 et 5) : une question
               [("2", f"As-tu compté les arêtes, comme dans le cours ? Que renvoie ici l'arbre vide, à la ligne {l0} ? Et quel chemin la hauteur suit-elle ?"),
                ("4", "4 est le nombre de nœuds de l'arbre. La hauteur les compte-t-elle tous, ou seulement ceux du plus long chemin ?"),
                ("1", "Que renvoie une feuille avec ce programme ? Remonte ensuite, nœud par nœud, jusqu'à la racine.")],
               ["Que renvoie hauteur sur une feuille, avec ce cas de base ?"], t=t1, consigne=SUJET + " Qu'affiche ce programme ?",
               ou="ex15 F1"),
        sortie(code_f.replace("print(hauteur(a))", "print(hauteur(b))"),
               ("2", f"b est le nœud 7 : son plus long chemin, {et(chemin_long(t1.d))}, a 2 nœuds."),
               [("1", f"As-tu compté les arêtes, comme dans le cours ? Que renvoie ici l'arbre vide, à la ligne {l0} ?"),
                ("3", "3 est la hauteur de tout l'arbre. Depuis quel nœud la dernière ligne compte-t-elle ?"),
                ("7", "7 est la valeur du nœud b. Que renvoie hauteur : une valeur de l'arbre, ou une hauteur ?")],
               # une consigne plus courte (même convention, dite autrement) : le Facile tient aussi au barème de T405 seul
               ["b est le nœud 7 : quel est le plus long chemin qui part de lui ?"], t=t1,
               consigne="Un sujet compte la hauteur en nœuds : une feuille a une hauteur 1. Qu'affiche ce programme ?",
               ou="ex15 F2"),
    ]
    t2 = arbre("m15b", T(5, T(8, None, T(1)), T(3)))
    t3 = arbre("m15a", T(40, T(25), T(61, T(52), T(70, None, T(83)))))
    M = [
        sortie("n = Noeud(83)\ne = Noeud(70, None, n)\nc = Noeud(61, Noeud(52), e)\na = Noeud(40, Noeud(25), c)"
               "\nx = arbre_droit(a)\ny = arbre_gauche(x)\nprint(valeur_racine(y))",
               ("52", f"x est le sous-arbre droit de 40, de racine 61 ; y est son sous-arbre gauche, de racine 52 ; "
                      f"valeur_racine(y) donne sa valeur. Ce sont les fonctions du {J1ME1[3:]}."),
               [("61", "61 est la racine de x : y descend encore d'un côté. Lequel ?"),
                ("25", "25 est la racine du sous-arbre gauche de a. x part-il de ce côté ?"),
                ("70", f"70 est un enfant de 61. Relis la ligne {num(PRE_NSIJ1ME1, 5)} : quelle fonction donne y ?")],
               ["arbre_droit(a) donne a.droit, et valeur_racine(a) donne a.valeur : que désignent x, puis y ?"], t=t3,
               pre=PRE_NSIJ1ME1, consigne="Un sujet donne valeur_racine(a), arbre_gauche(a) et arbre_droit(a) : valeur et "
               "sous-arbres. Qu'affiche ce programme ?", ou="ex15 M1"),
        sortie("f = Noeud(None, 1, None)\nb = Noeud(None, 8, f)\nc = Noeud(None, 3, None)\na = Noeud(b, 5, c)"
               "\nprint(a.gauche.droit.valeur)",
               ("1", f"Noeud(g, v, d) : le premier paramètre est le sous-arbre gauche. a.gauche est le nœud 8 ; son fils droit "
                     f"est 1. C'est la classe du {ME1[3:]}."),
               [("8", "8 est a.gauche. Il reste .droit à suivre : quel est le fils droit de 8 ?"),
                ("3", "3 est a.droit, le fils droit de la racine. Par quel côté le programme part-il de a ?"),
                ("5", "5 est la valeur de a. Dans Noeud(b, 5, c), quel paramètre est le sous-arbre gauche ?")],
               ["Dans Noeud(g, v, d), lequel des trois paramètres est la valeur ? Lesquels sont les sous-arbres ?"], t=t2,
               pre=PRE_ME1, consigne=CLASSE + " Qu'affiche ce programme ?", ou="ex15 M2"),
    ]
    t5 = arbre("c15a", T(9, T(5, T(6, T(7)), T(1)), T(12)))
    r5 = f"{h_noeuds(t5)} {h_noeuds(t5.g)}"
    exiger(r5 == "4 3" and (hauteur(t5), hauteur(t5.g), taille(t5), taille(t5.g)) == (3, 2, 6, 4), "ex15 C1 : mesures")
    t6 = arbre("c15b", T(7, None, T(5, T(2), T(6, None, T(9)))))
    exiger((h_noeuds(t6.d), hauteur(t6.d), h_noeuds(t6), taille(t6.d)) == (3, 2, 4, 4), "ex15 C2 : mesures")
    LETTRES_OK = "Le nombre est le bon. Mais print écrit-il un nombre en chiffres, ou en lettres ?"
    C = [
        sortie_tapee(fonc + "\nx = Noeud(6, Noeud(7))\nb = Noeud(5, x, Noeud(1))\na = Noeud(9, b, Noeud(12))"
                     "\nh = hauteur(a.gauche)\nprint(hauteur(a), h)", r5,
                     f"Avec ce cas de base, une feuille renvoie 1 : on compte les nœuds. Le plus long chemin est {et(chemin_long(t5))} ; "
                     f"depuis a.gauche, c'est {et(chemin_long(t5.g))}. C'est la convention du {ME1[3:]}.",
                     ["Que renvoie hauteur sur une feuille, avec ce cas de base ?"],
                     "Calcule d'abord ce que renvoie une feuille, puis remonte. Écris les deux nombres comme print les écrit : séparés par une espace.",
                     {"3 2": f"As-tu compté les arêtes, comme dans le cours ? Que renvoie ici l'arbre vide, à la ligne {l0} ?",
                      "6 4": "As-tu compté tous les nœuds ? La hauteur ne suit qu'un seul chemin, le plus long.",
                      "4, 3": f"{BONNES_VALEURS} print sépare-t-il deux nombres par une virgule, ou par une espace ?",
                      "4 et 3": f"{BONNES_VALEURS} print écrit-il le mot « et » entre elles ?",
                      "(4, 3)": f"{BONNES_VALEURS} print écrit-il des parenthèses autour ?",
                      "3 4": "Quel nombre la dernière ligne écrit-elle en premier : hauteur(a), ou h ?"},
                     consigne=SUJET + " Qu'affiche ce programme ?", ou="ex15 C1", t=t5),
        sortie_tapee(fonc + "\nf = Noeud(None, 9, None)\nx = Noeud(None, 6, f)\nc = Noeud(None, 2, None)\ny = Noeud(c, 5, x)"
                     "\na = Noeud(None, 7, y)\nprint(hauteur(a.droit))", "3",
                     f"Avec Noeud(g, v, d), a.droit est le nœud 5. Le cas de base renvoie 0 : on compte les nœuds du plus long "
                     f"chemin qui part de 5 : {et(chemin_long(t6.d))}. C'est la classe et la convention du {ME1[3:]}.",
                     ["Dans Noeud(g, v, d), où est le sous-arbre droit ? Depuis quel nœud compte-t-on ? Que renvoie une feuille ?"],
                     "Repère d'abord a.droit sur le dessin, puis lis le cas de base : que renvoie une feuille ?",
                     {"2": f"As-tu compté les arêtes, comme dans le cours ? Que renvoie ici l'arbre vide, à la ligne {l0} ? Et quel chemin la hauteur suit-elle ?",
                      "4": "As-tu compté depuis la racine, ou compté tous les nœuds du sous-arbre de 5 ? Que mesure hauteur, depuis quel nœud ?",
                      "trois": LETTRES_OK,
                      "3 noeuds": "Le nombre est le bon. Mais print écrit-il aussi le mot « nœuds » ?",
                      "3 nœuds": "Le nombre est le bon. Mais print écrit-il aussi le mot « nœuds » ?",
                      "hauteur 3": "Le nombre est le bon. Mais print écrit-il aussi le mot « hauteur » ?"},
                     pre=PRE_ME1, consigne=CLASSE + " Qu'affiche ce programme ?", ou="ex15 C2", t=t6),
    ]
    return exercice(15, "sortie", "Lire ce que change un sujet",
                    "Lire ce qu'un sujet de bac change : la hauteur en nœuds, l'ordre des paramètres de la classe, des "
                    "fonctions à la place des attributs.",
                    ["donnees.arbre", "prog.poo.attribut", "prog.recursivite"], [F, M, C], pre=PRE_NOEUD)


def decrit(t):
    """« 8, et 3 à sa gauche »… (une racine et au plus un enfant, une feuille)."""
    if t.g is None and t.d is None:
        return f"{t.v} seul : une feuille"
    exiger((t.g is None) != (t.d is None) and taille(t) == 2, "decrit : une racine et un seul enfant")
    return f"{t.v}, et {t.g.v} à sa gauche" if t.g else f"{t.v}, et {t.d.v} à sa droite"


def chemin_vers(t, v):
    """« gauche, puis droite » : les côtés pris de la racine jusqu'au nœud v."""
    def ch(n):
        if n is None:
            return None
        if n.v == v:
            return []
        for cote, s in (("gauche", n.g), ("droite", n.d)):
            r = ch(s)
            if r is not None:
                return [cote] + r
        return None
    r = ch(t)
    return ", puis ".join(r)


def ex16():
    # Repris du premier pilote (T403, ex. 8 « Phrase et code »), corrigé : des en-têtes propres (entetes, T408) au lieu de
    # « À gauche » et « À droite », trompeurs quand on parle de côtés (Critique T405, H2) ; le code en police de code
    # (code_gauche) ; 28 caractères par ligne (une carte longue passe à la ligne après une virgule, comme dans le TD).
    # Chaque texte est recalculé en reconstruisant l'arbre de sa carte. Les mêmes valeurs dans toutes les cartes d'un
    # niveau : on ne trouve la paire qu'en lisant les arguments, pas en reconnaissant un nombre.
    F = [associer("Relie chaque arbre écrit en Python à ce qu'il dessine.",
                  [("Noeud(8)", "8 seul : une feuille"), ("Noeud(8, Noeud(3))", "8, et 3 à sa gauche"),
                   ("Noeud(8, None, Noeud(3))", "8, et 3 à sa droite"), ("Noeud(3, Noeud(8))", "3, et 8 à sa gauche")],
                  ["L'arbre en Python", "Ce qu'il dessine"],
                  "Le premier argument de Noeud est la valeur, le deuxième le sous-arbre gauche, le troisième le droit. None garde "
                  "la place d'un côté vide ; un côté droit vide peut s'omettre.", decrit, ou="ex16 F")]
    M = [associer("Relie chaque arbre écrit en Python au chemin qui mène de sa racine jusqu'au nœud 3.",
                  [("Noeud(1, Noeud(2), Noeud(3))", "droite"), ("Noeud(1,\n      Noeud(2, Noeud(3)))", "gauche, puis gauche"),
                   ("Noeud(1, None,\n      Noeud(2, Noeud(3)))", "droite, puis gauche"),
                   ("Noeud(1, Noeud(2, None,\n               Noeud(3)))", "gauche, puis droite")],
                  ["L'arbre en Python", "Le chemin vers 3"],
                  "L'appel le plus extérieur crée la racine. Dans chaque Noeud, le deuxième argument part à gauche, le troisième à "
                  "droite : on suit les parenthèses de l'extérieur vers l'intérieur jusqu'à Noeud(3).",
                  lambda t: chemin_vers(t, 3), ou="ex16 M")]
    C = [associer("Relie chaque arbre écrit en Python à ses feuilles, de gauche à droite.",
                  [("Noeud(5, Noeud(2),\n      Noeud(9, Noeud(4)))", "2 et 4"), ("Noeud(5, Noeud(2, Noeud(4)),\n      Noeud(9))", "4 et 9"),
                   ("Noeud(9, Noeud(4, Noeud(2),\n               Noeud(5)))", "2 et 5"),
                   ("Noeud(4, Noeud(2, Noeud(9)))", "9 seulement"),
                   ("Noeud(9, None,\n      Noeud(2, Noeud(4),\n            Noeud(5)))", "4 et 5")],
                  ["L'arbre en Python", "Ses feuilles"],
                  "Une feuille peut s'écrire Noeud(v), sans sous-arbre. Noeud(2, Noeud(9)) n'est pas une feuille : 2 a un enfant gauche, 9.",
                  lambda t: et(feuilles(t)) if len(feuilles(t)) > 1 else f"{feuilles(t)[0]} seulement", ou="ex16 C")]
    # T432 (D3, déjà D4 de T405) : « Du Python au dessin » promettait un dessin, et il n'y en a aucun (à droite, des mots).
    return exercice(16, "associer", "Lire un arbre écrit en Python",
                    "Lire un arbre écrit avec Noeud : la racine, les côtés, le chemin vers un nœud, les feuilles.",
                    ["donnees.arbre", "prog.poo"], [F, M, C], pre=PRE_NOEUD)


def ex17():
    # Repris du premier pilote (T403, ex. 9 « Le nœud qui manque »), corrigé : plus d'erreur reprise de « Structures de
    # données » (le chemin faux à l'affichage, Noeud() sans valeur, .valeur()) ni du TD (I.gauche.droit.valeur) ; plus de
    # message qui compte self (Critique T405, D6) ; la ligne fausse n'est plus toujours au milieu (la première au Moyen 1).
    # Une seule famille : l'arbre construit ou modifié du mauvais côté, ou au mauvais étage. Le message vient souvent
    # d'une ligne juste, plus bas : il faut remonter jusqu'à la ligne qui a mal construit l'arbre. Les valeurs des nœuds
    # sont hors des numéros de lignes du programme (R-C10 : la page dit « La ligne N est correcte »).
    tf = arbre("f17", T(5, T(3, T(1))))
    F = [erreur("Ajouter 1 comme enfant gauche de 3 (l'arbre dessiné), puis afficher 3, puis 1.",
                ["a = Noeud(5, Noeud(3))", "a.gauche = Noeud(1)", "n = a.gauche", "print(n.valeur)", "print(n.gauche.valeur)"], 1,
                "a.gauche.gauche = Noeud(1)", ["a.gauche.droit = Noeud(1)", "a.gauche.valeur = 1"],
                "a.gauche = Noeud(1) remplaçait le nœud 3 par 1 : 3 était perdu. Pour ajouter 1 sous 3, on descend d'abord "
                "jusqu'à 3, puis à sa gauche : a.gauche.gauche.",
                ["À la fin du programme, quel nœud est l'enfant gauche de 5 ? Où est passé 3 ?"], t=tf, ou="ex17 F")]
    tm1 = arbre("m17a", T(4, T(5, None, T(3, None, T(12))), T(2, T(1))))
    tm2 = arbre("m17b", T(20, T(13, T(11)), T(25)))
    M = [erreur("Construire l'arbre dessiné, puis afficher 12.",
                ["c = Noeud(5, Noeud(3))", "b = Noeud(2, Noeud(1))", "a = Noeud(4, c, b)", "c.droit.droit = Noeud(12)",
                 "print(c.droit.droit.valeur)"], 0,
                "c = Noeud(5, None, Noeud(3))", ["c = Noeud(5, Noeud(3), None)", "c = Noeud(5, None, 3)"],
                f"Noeud(5, Noeud(3)) mettait 3 à gauche de 5 : le deuxième argument est le sous-arbre gauche. Pour un enfant "
                f"droit seul, None garde la place de gauche. Le message venait de la ligne {num(PRE_NOEUD, 3)}, mais l'erreur était plus haut. "
                f"Sa fin dit qu'on ne peut pas donner d'attribut à None.",
                ["Sur le dessin, de quel côté de 5 est 3 ? Et dans le programme ?",
                 "Le message dit que c.droit vaut None : quelle ligne a donné ses enfants au nœud 5 ?"], t=tm1, ou="ex17 M1"),
         erreur("Ajouter 25 dans l'arbre, pour obtenir l'arbre dessiné, puis afficher 13, puis 25.",
                ["x = Noeud(13, Noeud(11))", "a = Noeud(20, x)", "a.gauche = Noeud(25)", "print(a.gauche.valeur)",
                 "print(a.droit.valeur)"], 2,
                # T432 (I2, R-C21) : « a.gauche.droit = … » était la même affectation que « x.droit = … » (x est a.gauche)
                "a.droit = Noeud(25)", ["x.droit = Noeud(25)", "a.droit = 25"],
                "a.gauche = Noeud(25) remplaçait 13, et tout son sous-arbre : le côté gauche de 20 était déjà pris. "
                "Sur le dessin, 25 est du côté libre, à droite : a.droit.",
                ["Sur le dessin, de quel côté de 20 est 25 ? Et 13 ?"], t=tm2, ou="ex17 M2")]
    # T432 (D7) : le Costaud 1 avait la forme et la correction du Moyen 2 (a.droit = Noeud(…)). Ici, l'enfant GAUCHE de 4
    # est remplacé, et un distracteur reprend l'erreur de la ligne fausse sur une autre variable (b = …, qui ne change pas
    # l'arbre non plus).
    tc1 = arbre("c17a", T(4, T(15), T(5)))
    tc2 = arbre("c17b", T(12, None, T(20, None, T(30, None, T(40)))))
    C = [erreur("Remplacer l'enfant gauche de 4 par une feuille 15 (l'arbre dessiné), puis afficher 4, puis 15.",
                ["b = Noeud(2, Noeud(1))", "a = Noeud(4, b, Noeud(5))", "a = Noeud(15)", "print(a.valeur)", "print(a.gauche.valeur)"], 2,
                "a.gauche = Noeud(15)", ["b = Noeud(15)", "b.gauche = Noeud(15)"],
                "a = Noeud(15) faisait de a un nouvel arbre, réduit à 15 : la racine 4 et ses enfants étaient perdus. "
                "Pour changer un enfant, on modifie l'attribut du parent : a.gauche. Donner un autre arbre à b ne change pas a.",
                ["Que fait a = … : modifier l'arbre, ou donner à a un autre arbre ?",
                 "Après la ligne qui crée 15, que désigne a ? Que sont devenus 4 et 2 ?"], t=tc1, ou="ex17 C1"),
         erreur("Construire la branche 12, 20, 30, 40, chaque clé à droite de la précédente (l'arbre dessiné), puis afficher 30.",
                ["a = Noeud(12)", "fin = a", "for v in [20, 30, 40]:", "    fin.droit = Noeud(v)", "    fin = fin.gauche",
                 "print(a.droit.droit.valeur)"], 4,
                "    fin = fin.droit", ["    fin = a.droit", "    fin = Noeud(v)"],
                "fin, le bout de la branche, doit avancer sur le nœud qu'on vient d'ajouter, à droite : fin = fin.droit. Avec "
                "fin.gauche, fin valait None dès le premier tour, et le tour suivant plantait : on ne peut pas donner d'attribut à None.",
                ["Le message dit qu'un None n'a pas d'attribut droit. Au deuxième tour, que vaut fin ?",
                 "Quel nœud fin doit-il désigner au début de chaque tour ?"], t=tc2, ou="ex17 C2")]
    return exercice(17, "erreur", "L'arbre mal construit",
                    "Trouver la ligne qui construit ou modifie mal un arbre, même quand le message vient d'une ligne plus bas.",
                    ["donnees.arbre", "prog.poo.attribut", "prog.debogage"], [F, M, C], pre=PRE_NOEUD)


def ex18():
    # Repris du premier pilote (T403, ex. 6 « Du Python au dessin »), corrigé : le code en police de code (code_gauche,
    # Critique T405, H5), 4 ou 6 paires (D12), des cartes de code de 9 caractères au plus (une carte fait le tiers de
    # 320 px). Il porte maintenant sur les écritures des sujets de bac (le TD les cite dans son rappel, « fils », « SAG »,
    # « étiquette », sans les faire travailler) : le mot du sujet et l'écriture Python du cours. Au Costaud, l'interface
    # d'un sujet réel (T432 : celle de 22-NSIJ2LR1, billet, filsgauche, filsdroit, « a est null ») : les paires de
    # fonctions sont vérifiées par exécution.
    F = [memo("Retrouve les paires : une écriture Python, et le mot qu'emploient les sujets de bac (a est un arbre non vide).",
              [("None", "l'arbre vide"), ("a.valeur", "l'étiquette"), ("a.gauche", "le fils gauche"), ("a.droit", "le fils droit")],
              "Les sujets disent « fils » pour enfant et « étiquette » pour valeur. En Python, l'arbre vide est None.", ou="ex18 F")]
    # T432 (D10) : plus de « (a est un arbre non vide) » au Moyen, qui a la paire « a is None ↔ a est vide » ; (D4, déjà
    # D15 de T405) une feuille PEUT s'écrire Noeud(7) (Noeud(7, None, None) aussi).
    M = [memo("Retrouve les paires : une écriture Python, et ce qu'elle veut dire dans un sujet.",
              [("a is None", "a est vide"), ("Noeud(7)", "une feuille"), ("a.gauche", "le SAG"), ("a.droit", "le SAD")],
              "SAG et SAD veulent dire sous-arbre gauche et sous-arbre droit. Tester « is None », c'est demander si un arbre est "
              "vide ; une feuille peut s'écrire Noeud(7) : une étiquette, sans fils.", ou="ex18 M")]
    # T432 (I4, R-C23, D10) : l'interface d'un sujet réel, 22-NSIJ2LR1 (le TD type bac des ABR), à la lettre, et la
    # correspondance que donne déjà la feuille 2 des ABR (« a est null se dit a is None ; billet(a) se dit a.valeur ;
    # filsgauche(a) et filsdroit(a) se disent a.gauche et a.droit ») ; une autre que celle de l'ex. 15 (22-NSIJ1ME1).
    # Quatre paires, toutes « cours ↔ sujet », comme le promet la consigne (les deux paires de mots, « None ↔ l'arbre
    # vide » et « Noeud(5) ↔ une feuille », sont retirées).
    C = [memo("Un sujet cache les attributs derrière des fonctions. Retrouve les paires : l'écriture du cours et celle du sujet.",
              [("a.valeur", "billet(a)"), ("a.gauche", "filsgauche(a)"), ("a.droit", "filsdroit(a)"),
               ("a is None", "a est null")],
              f"Dans {ref_sujet('22-NSIJ2LR1')}, chaque nœud est un billet : billet(a) donne son numéro, filsgauche(a) et "
              "filsdroit(a) ses deux fils, et « a est null » veut dire que a est vide. Un sujet qui les donne n'a pas besoin "
              "de montrer sa classe.", ou="ex18 C", equivalentes=True)]
    return exercice(18, "memo", "Les mots et les fonctions des sujets",
                    "Passer de l'écriture Python du cours aux mots et aux fonctions d'un sujet de bac.",
                    ["donnees.arbre", "prog.poo.attribut"], [F, M, C], pre=PRE_NOEUD)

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


VOISINE = os.path.join(RACINE, "calendrier", "exercices", "nsi2-structures-donnees.json")


def normal(ligne):
    """Une ligne de code sans ses espaces : « if a is None: » et « if a is None : » se valent."""
    return re.sub(r"\s+", "", ligne)


def corps(lignes):
    """Les lignes d'un programme, normalisées, sans la classe Noeud (écrite dans le programme dans la banque voisine)."""
    out, dans_classe = [], False
    for l in lignes:
        if re.match(r"class (Noeud|ArbreBinaire)\b", l):
            dans_classe = True
            continue
        if dans_classe and (l.startswith(" ") or not l.strip()):
            continue
        dans_classe = False
        if l.strip():
            out.append(normal(l))
    return tuple(out)


def reprises(b):
    """Reprise d'un exercice de la banque voisine « Structures de données » (publiée), refusée (Critique T422, D13) :
    - un programme identique, une fois normalisé (espaces, classe Noeud retirés) ;
    - en « erreur », la même correction juste, avec une ligne fautive qui était la ligne fautive ou une correction
      proposée là-bas (l'erreur « retournée » : la ligne fautive et un distracteur échangés)."""
    voisine = json.load(open(VOISINE, encoding="utf-8"))
    progs, erreurs = set(), []
    for ex in voisine["exercices"]:
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                if q.get("code"):
                    progs.add(corps(q["code"].split("\n")))
                if q.get("lignes"):
                    progs.add(corps(q["lignes"]))
                if "corrections" in q:
                    erreurs.append((normal(q["corrections"][q["bonne"]]),
                                    {normal(q["lignes"][q["ligne"]])} | {normal(c) for c in q["corrections"]}, ex["id"]))
    for ex in b["exercices"]:
        for n, nv in enumerate(ex["niveaux"]):
            for k, q in enumerate(nv["items"]):
                ou = f"{ex['id']} {['Facile', 'Moyen', 'Costaud'][n]} Q{k + 1}"
                for l in ([q["code"].split("\n")] if q.get("code") else []) + ([q["lignes"]] if q.get("lignes") else []):
                    exiger(corps(l) not in progs, f"{ou} : programme identique à un programme de la banque voisine")
                if "corrections" in q:
                    bonne, fautive = normal(q["corrections"][q["bonne"]]), normal(q["lignes"][q["ligne"]])
                    for bv, lignes_v, idv in erreurs:
                        exiger(not (bonne == bv and fautive in lignes_v),
                               f"{ou} : même erreur que {idv} (correction « {q['corrections'][q['bonne']].strip()} »)")


# ------------------------------------------------------------------ R-C17 : aucune erreur déjà corrigée ailleurs
# Décision de l'enseignant du 15/12 : dans « trouve l'erreur », on ne reprend pas une erreur déjà corrigée dans le TD
# des arbres (ni dans la banque « Structures de données ») : « une autre, de la même famille ». Le contrôle compare
# par le sens : le nom de la fonction est oublié (l'erreur passée de hauteur à taille reste la même), les variables
# locales sont remplacées par l'appel qu'elles reçoivent (« return 1 + g + d » = « return 1 + taille(a.gauche) +
# taille(a.droit) »), et la même erreur du côté droit vaut celle du côté gauche.

TD_ARBRES = [os.path.join(RACINE, "nsi-terminale", "fichiers", "arbres-binaires-exercices-terminale", p, f)
             for p in ("arbre", "abr") for f in ("index.html", "feuille-2.html", "feuille-3.html")] + \
            [os.path.join(RACINE, "nsi-terminale", "fichiers", "td-bac-abr", f) for f in ("index.html", "feuille-2.html")]


def _code_td(bloc):
    """Le texte d'un bloc <pre class="td-code"> du TD : balises retirées, entités décodées, trous [[a|b]] remplis."""
    import html
    t = html.unescape(re.sub(r"<[^>]+>", "", bloc))
    t = re.sub(r"\[\[([^|\]]*)[^\]]*\]\]", r"\1", t)
    return t.strip("\n").split("\n")


def erreurs_du_td():
    """Les « trouve l'erreur » des pages du TD des arbres : [(page#question, programme, indice de la ligne fausse,
    correction juste)]. Deux formes : une question « erreur » (data-ligne, data-reponse) ; une question « Écris la
    ligne N corrigée » (data-reponse), qui porte sur le programme écrit juste avant elle dans la page."""
    import html
    out = []
    for page in TD_ARBRES:
        if not os.path.exists(page):
            continue
        s = open(page, encoding="utf-8").read()
        nom = os.path.relpath(page, RACINE)
        for m in re.finditer(r'<section class="td-q" data-type="erreur"([^>]*)>(.*?)</section>', s, re.S):
            attrs, corps_q = m.group(1), m.group(2)
            ligne = re.search(r'data-ligne="(\d+)"', attrs)
            rep = re.search(r'data-reponse="([^"]*)"', attrs)
            code = re.search(r'<pre class="td-code"[^>]*>(.*?)</pre>', corps_q, re.S)
            ident = re.search(r'id="([^"]+)"', attrs).group(1)
            if ligne and rep and code:
                out.append((f"{nom}#{ident}", _code_td(code.group(1)), int(ligne.group(1)) - 1,
                            html.unescape(rep.group(1)).split("|")[0]))
        for m in re.finditer(r'<section class="td-q"([^>]*)>\s*<p class="td-consigne">\s*Écris la ligne (\d+) corrigée', s):
            rep = re.search(r'data-reponse="([^"]*)"', m.group(1))
            codes = list(re.finditer(r'<pre class="td-code"[^>]*>(.*?)</pre>', s[:m.start()], re.S))
            ident = re.search(r'id="([^"]+)"', m.group(1)).group(1)
            if rep and codes:
                out.append((f"{nom}#{ident}", _code_td(codes[-1].group(1)), int(m.group(2)) - 1,
                            html.unescape(rep.group(1)).split("|")[0]))
    return out


def _miroir(s):
    s = s.replace("gauche", "\0").replace("droit", "gauche").replace("\0", "droit")
    return re.sub(r"^([gd])=", lambda m: ("d" if m.group(1) == "g" else "g") + "=", s)


def sens_erreur(lignes, i, juste):
    """La signature d'une erreur, par le sens : (ligne fausse, ligne juste), chacune normalisée (fonction F, variables
    locales remplacées par leur appel, espaces retirés), et son miroir (gauche et droite échangés)."""
    noms = set(re.findall(r"^\s*def (\w+)\(", "\n".join(lignes), re.M))
    def f_(l):
        for n in noms:
            l = re.sub(rf"\b{n}\b", "F", l)
        return l
    juste_prog = list(lignes)
    juste_prog[i] = juste
    locales = {}
    for l in juste_prog:
        m = re.match(r"^\s+(\w+)\s*=\s*(.*\bF\(.*)$", f_(l))
        if m:
            locales[m.group(1)] = m.group(2).strip()
    def norm(l):
        l = f_(l.strip())
        m = re.match(r"^(\w+\s*=\s*)(.*)$", l)
        tete, rhs = (m.group(1), m.group(2)) if m and not l.startswith(("return", "if", "while")) else ("", l)
        for v, e in locales.items():
            rhs = re.sub(rf"\b{v}\b(?!\s*=[^=])", e, rhs)
        return re.sub(r"\s+", "", tete + rhs)
    paire = (norm(lignes[i]), norm(juste))
    return {paire, (_miroir(paire[0]), _miroir(paire[1]))}


def erreurs_deja_vues():
    """Les erreurs déjà corrigées : celles du TD des arbres et celles de la banque publiée « Structures de données »."""
    vues = [(ou, sens_erreur(l, i, j)) for ou, l, i, j in erreurs_du_td()]
    voisine = json.load(open(VOISINE, encoding="utf-8"))
    for ex in voisine["exercices"]:
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                if "corrections" in q:
                    vues.append((ex["id"], sens_erreur(q["lignes"], q["ligne"], q["corrections"][q["bonne"]])))
    return vues


def reprises_td(b, vues=None):
    """R-C17 : refuse un « trouve l'erreur » dont l'erreur, comparée par le sens, est déjà corrigée dans le TD des
    arbres ou dans « Structures de données » (même ligne fausse et même correction, à la fonction et au côté près).
    Renvoie la liste des constats (vide si tout va bien)."""
    vues = erreurs_deja_vues() if vues is None else vues
    constats = []
    for ex in b["exercices"]:
        for n, nv in enumerate(ex["niveaux"]):
            for k, q in enumerate(nv["items"]):
                if "corrections" not in q:
                    continue
                sig = sens_erreur(q["lignes"], q["ligne"], q["corrections"][q["bonne"]])
                for ou_v, sig_v in vues:
                    if sig & sig_v:
                        constats.append(f"{ex['id']} {['Facile', 'Moyen', 'Costaud'][n]} Q{k + 1} : erreur déjà corrigée "
                                        f"dans {ou_v} (« {q['lignes'][q['ligne']].strip()} » → "
                                        f"« {q['corrections'][q['bonne']].strip()} »)")
    return constats


# ------------------------------------------------------------------ T428 : les cartes « taille et hauteur », relues dans la banque

CARTES_HAUTEUR = [
    (re.compile(r"^(\d+) nœuds?, hauteur (\d+)$"), lambda n, h: possible(n, h)),
    (re.compile(r"^Un arbre de hauteur (\d+), avec (\d+) nœuds?$"), lambda h, n: possible(n, h)),
    (re.compile(r"^Un ABR de (\d+) clés, où toute recherche fait au plus (\d+) comparaisons$"),
     lambda n, k: any(h + 1 <= k for h in HAUTEURS[n])),
    (re.compile(r"^Un ABR de (\d+) clés, où chercher une clé peut demander (\d+) comparaisons$"),
     lambda n, k: any(h + 1 >= k for h in HAUTEURS[n])),
]


def cartes_hauteur(b):
    """Relit chaque carte de paniers « Possible / Impossible » dans la banque écrite, retrouve ses nombres dans son texte
    et refait le calcul (énumération HAUTEURS) : le panier doit être celui du calcul. Une carte qu'aucun motif ne lit
    est refusée. Renvoie les constats."""
    constats = []
    for ex in b["exercices"]:
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                if q.get("paniers") != ["Possible", "Impossible"]:
                    continue
                for c in q["cartes"]:
                    t = c["texte"].replace(NBSP, " ")
                    lus = [(m, f) for r, f in CARTES_HAUTEUR for m in [r.match(t)] if m]
                    if len(lus) != 1:
                        constats.append(f"{ex['id']} : carte illisible « {t} »")
                        continue
                    m, f = lus[0]
                    juste = 0 if f(*map(int, m.groups())) else 1
                    if c["panier"] != juste:
                        constats.append(f"{ex['id']} : carte « {t} » dans le panier {c['panier']}, le calcul dit {juste}")
    return constats


FAUX_MINIMUM = re.compile(r"tout en bas|en bas à gauche|plus bas à gauche|le plus loin de la racine", re.I)


def regles_vraies(o, ou="banque"):
    """R-C8 (Critique T422, B1) : aucune phrase ne place le minimum d'un ABR, ni le début d'un parcours, « tout en bas » :
    c'est le nœud le plus à gauche (on descend à gauche tant qu'on peut), pas le plus bas."""
    if isinstance(o, str):
        exiger(not FAUX_MINIMUM.search(o), f"{ou} : règle fausse (« tout en bas ») : {o}")
    elif isinstance(o, list):
        for x in o:
            regles_vraies(x, ou)
    elif isinstance(o, dict):
        for k, v in o.items():
            regles_vraies(v, o.get("id", ou))


# ================================================================== T432 : les contrôles nouveaux de la Critique T430
# Ils lisent une banque écrite (le JSON), pas le script : on peut donc les rejouer sur une version publiée ou ancienne
# (« --controler fichier.json », sans rien écrire), et vérifier qu'ils trouvent ce que la Critique a trouvé (à l'envers).

def _pre_item(ex, q):
    """Le code du préambule qui précède une question (celui de la question, sinon celui de l'exercice)."""
    if "preambule" in q:
        return (q["preambule"] or {}).get("code")
    return (ex.get("preambule") or {}).get("code")


EFFET = """import json as _j
def _s(n):
    if n is None or not hasattr(n, "valeur"):
        return repr(n)
    return [n.valeur, _s(n.gauche), _s(n.droit)]
try:
    exec({code!r}, globals())
except Exception as _e:
    print(type(_e).__name__ + ": " + str(_e))
print("arbre a :", _j.dumps(_s(globals().get("a"))))
for _t in {essais}:
    try:
        print("{f} :", {f}(eval(_t)))
    except Exception as _e:
        print("{f} :", type(_e).__name__ + ": " + str(_e))
"""
# deux arbres d'essai, en plus de celui de la question : des valeurs négatives, nulles et positives, des côtés vides
ARBRES_ESSAI = ["Noeud(2, Noeud(7, Noeud(-1)), Noeud(0, None, Noeud(5)))", "Noeud(-4, None, Noeud(9, Noeud(3)))"]


def _effet(pre, code):
    """Ce que fait un programme, « partout » (R-C21) : sa sortie, son message d'erreur, l'arbre a qu'il laisse, et, s'il
    définit une fonction d'un arbre a (avec la classe du cours), ce qu'elle renvoie sur deux arbres d'essai."""
    f = re.findall(r"^def (\w+)\(a\):", code, re.M)
    cours = pre is not None and SIGNATURE_COURS in pre
    essais = ARBRES_ESSAI if f and cours else []
    out, err = CE.executer_python(CE.programme(pre, EFFET.format(code=code, essais=essais, f=f[0] if f else "_")))
    return (out, err)


def _sorte(o):
    """Un nombre écrit tel quel, ou du code (nom, attribut, appel, expression, None)."""
    return "nombre" if re.fullmatch(r"-?\d+(?:\.\d+)?", o.strip()) else "code"


def options_equivalentes(b):
    """R-C21 (Critique T430, I2) : deux pièces d'un même trou, ou deux corrections d'une même « erreur », ne font jamais
    la même chose (même sortie et même message), sinon on trouve la bonne en éliminant les deux autres ; et la bonne pièce
    n'est pas la seule de sa sorte (le seul nombre parmi du code, ou l'inverse). Renvoie les constats."""
    constats = []
    for ex in b["exercices"]:
        for n, nv in enumerate(ex["niveaux"]):
            for k, q in enumerate(nv["items"]):
                ou = f"{ex['id']} {['Facile', 'Moyen', 'Costaud'][n]} Q{k + 1}"
                pre = _pre_item(ex, q)
                if ex["type"] == "completer" and "trous" in q:
                    bonnes = [t["options"][t["bonne"]] for t in q["trous"]]
                    for i, tr in enumerate(q["trous"]):
                        effets = {}
                        for o in tr["options"]:
                            pieces = list(bonnes)
                            pieces[i] = o
                            effets.setdefault(_effet(pre, "\n".join(q["lignes"]).format(*pieces)), []).append(o)
                        for e, os_ in effets.items():
                            if len(os_) > 1:
                                constats.append(f"{ou} trou {i + 1} : les pièces {' et '.join(map(repr, os_))} font la même chose ({e[1] or e[0]!r})")
                        sortes = [_sorte(o) for o in tr["options"]]
                        sb = sortes[tr["bonne"]]
                        if len(set(sortes)) > 1 and sortes.count(sb) == 1:
                            constats.append(f"{ou} trou {i + 1} : la bonne pièce {tr['options'][tr['bonne']]!r} est la seule de sa sorte ({sb})")
                if ex["type"] == "erreur" and "corrections" in q:
                    effets = {}
                    for c in q["corrections"]:
                        lignes = list(q["lignes"])
                        lignes[q["ligne"]] = c
                        effets.setdefault(_effet(pre, "\n".join(lignes)), []).append(c.strip())
                    for e, cs in effets.items():
                        if len(cs) > 1:
                            constats.append(f"{ou} : les corrections {' et '.join(map(repr, cs))} font la même chose ({e[1] or e[0]!r})")
    return constats


def _texte_page(rel):
    import html
    s = open(os.path.join(TD_BAC, rel), encoding="utf-8").read()
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


SIGNATURE_COURS = "def __init__(self, valeur, g=None, d=None):"
NOMS_LIBRES = {"print", "max", "min", "len", "range", "Noeud", "ArbreBinaire", "str", "int", "abs", "sum"}


def sujets_reels(b):
    """R-C23 (Critique T430, I4) : toute écriture « d'un sujet » est celle d'un sujet réel du site.
    - Chaque sujet de SUJETS : ses écritures sont bien dans la page du TD type bac qui reprend son énoncé (relue ici).
    - Dans la banque : toute fonction écrite dans un préambule, toute classe d'une autre signature que celle du cours,
      toute carte de mémo écrite comme un appel, toute fonction appelée sans être définie, appartient à un sujet de
      SUJETS ; l'exercice nomme ce sujet par sa référence ; deux exercices n'emploient pas les fonctions du même sujet.
    Renvoie les constats."""
    constats = []
    for ref, s in SUJETS.items():
        page = os.path.join(TD_BAC, s["page"])
        if not os.path.exists(page):
            constats.append(f"{ref} : page introuvable ({s['page']})")
            continue
        texte = _texte_page(s["page"])
        if ref not in texte:
            constats.append(f"{ref} : la page {s['page']} ne cite pas ce sujet")
        for e in s["ecritures"]:
            if re.sub(r"\s+", " ", e) not in texte:
                constats.append(f"{ref} : « {e} » n'est pas dans la page {s['page']}")
    fonctions = {f: ref for ref, s in SUJETS.items() for f in s["fonctions"]}
    signatures = {e: ref for ref, s in SUJETS.items() for e in s["ecritures"] if e.startswith("def __init__")}
    par_ref = {}
    for ex in b["exercices"]:
        refs, codes = set(), []
        pres = [ex.get("preambule")] + [q.get("preambule") for nv in ex["niveaux"] for q in nv["items"]]
        for p in pres:
            if not p:
                continue
            for sig in re.findall(r"def __init__\(.*?\):", p["code"]):
                if sig == SIGNATURE_COURS:
                    continue
                if sig in signatures:
                    refs.add(signatures[sig])
                else:
                    constats.append(f"{ex['id']} : la classe « {sig} » (préambule « {p['titre']} ») n'est celle d'aucun sujet du site")
            for f in re.findall(r"^def (\w+)\(", p["code"], re.M):
                if f in fonctions:
                    refs.add(fonctions[f])
                else:
                    constats.append(f"{ex['id']} : la fonction {f} (préambule « {p['titre']} ») n'est celle d'aucun sujet du site")
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                code = q.get("code") or "\n".join(q.get("lignes", []))
                definies = set(re.findall(r"^def (\w+)\(", code, re.M))
                pre = _pre_item(ex, q) or ""
                definies |= set(re.findall(r"^def (\w+)\(", pre, re.M))
                for f in re.findall(r"(?<![\w.])([A-Za-z_]\w*)\(", code):
                    if f not in definies and f not in NOMS_LIBRES and f != "def":
                        if f in fonctions:
                            refs.add(fonctions[f])
                        else:
                            constats.append(f"{ex['id']} : {f}(…) n'est définie nulle part et n'est la fonction d'aucun sujet du site")
                for p in q.get("paires", []) if ex["type"] == "memo" else []:
                    for carte in p:
                        m = re.match(r"^(\w+)\(.*\)$", carte)
                        if m and m.group(1) not in NOMS_LIBRES:
                            if m.group(1) in fonctions:
                                refs.add(fonctions[m.group(1)])
                            else:
                                constats.append(f"{ex['id']} : la carte « {carte} » n'est l'écriture d'aucun sujet du site")
        textes = json.dumps(ex, ensure_ascii=False)
        for ref in refs:
            if ref not in textes:
                constats.append(f"{ex['id']} : il emploie une écriture du sujet {ref} sans le nommer")
            if any(f in fonctions and fonctions[f] == ref for f in SUJETS[ref]["fonctions"]) and SUJETS[ref]["fonctions"]:
                par_ref.setdefault(ref, []).append(ex["id"])
    for ref, exs in par_ref.items():
        if len(exs) > 1:
            constats.append(f"les exercices {', '.join(exs)} emploient tous les fonctions du sujet {ref}")
    return constats


def _t_de(d):
    return None if not d else T(d["v"], _t_de(d.get("g")), _t_de(d.get("d")))


AFFIRMATIONS_ABR = [
    (re.compile(r"^Cet arbre est un arbre binaire de recherche \(ABR\)\.$"), lambda t: est_abr(t)),
    (re.compile(r"^Dans cet arbre, la clé (\d+) est mal placée\.$"), lambda t, v: int(v) in mal_placees(t)),
    (re.compile(r"^Dans cet arbre, chaque enfant gauche est plus petit que son parent, et chaque enfant droit plus grand\.$"),
     lambda t: localement_ordonne(t)),
    (re.compile(r"^Pour que cet arbre soit un ABR, la clé « \? » peut valoir (\d+)\.$"), lambda t, v: int(v) in possibles(t)),
    (re.compile(r"^Pour que cet arbre soit un ABR, la clé « \? » doit être plus grande que (\d+)\.$"),
     lambda t, v: all(x > int(v) for x in possibles(t))),
    (re.compile(r"^Pour que cet arbre soit un ABR, la clé « \? » doit être plus petite que la racine (\d+)\.$"),
     lambda t, v: all(x < int(v) for x in possibles(t))),
    (re.compile(r"^Aucune valeur de la clé « \? » ne fait de cet arbre un ABR\.$"), lambda t: possibles(t) == []),
]


def conventions_abr(b):
    """R-C24 (Critique T430, I5) : chaque affirmation de l'ex. 12 (« Est-ce un ABR ? »), relue dans la banque écrite, a la
    même réponse quelle que soit la place des clés égales ; et c'est la réponse écrite. Une affirmation qu'aucun motif ne
    lit est refusée. Renvoie les constats."""
    constats = []
    for ex in b["exercices"]:
        if ex["id"] != "nsi2-arbres-012":
            continue
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                texte = q["texte"].replace(NBSP, " ")
                lus = [(m, f) for r, f in AFFIRMATIONS_ABR for m in [r.match(texte)] if m]
                if len(lus) != 1:
                    constats.append(f"affirmation illisible : « {texte} »")
                    continue
                m, f = lus[0]
                t = _t_de(q["arbre"])
                reponses = {}
                for c in CONVENTIONS:
                    CONVENTION["c"] = c
                    reponses[c] = bool(f(t, *m.groups()))
                CONVENTION["c"] = CONVENTIONS[0]
                if len(set(reponses.values())) > 1:
                    constats.append(f"« {texte} » dépend de la place des clés égales : {reponses}")
                if reponses[CONVENTIONS[0]] != q["reponse"]:
                    constats.append(f"« {texte} » : la banque dit {q['reponse']}, le calcul {reponses[CONVENTIONS[0]]}")
    return constats


def _forme_dessin(d):
    return "(" + (_forme_dessin(d["g"]) if d.get("g") else ".") + (_forme_dessin(d["d"]) if d.get("d") else ".") + ")"


def formes_reprises(b):
    """R-C25 (Critique T430, D7, D12) : une forme d'arbre dessiné de 4 nœuds au plus ne revient jamais dans un même
    exercice (avec d'autres étiquettes), et au plus deux fois dans la banque (deux exercices). Le même arbre repris d'une
    question à l'autre d'un exercice compte une fois. Renvoie les constats."""
    constats, par_forme = [], {}
    for ex in b["exercices"]:
        vus = {}
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                d = q.get("arbre")
                if not d or CE.noeuds(d) > 4:
                    continue
                f = _forme_dessin(d)
                vus.setdefault(f, set()).add(json.dumps(d, sort_keys=True))
        for f, ds in vus.items():
            if len(ds) > 1:
                constats.append(f"{ex['id']} : la forme {f} est dessinée {len(ds)} fois, avec d'autres étiquettes")
            par_forme.setdefault(f, []).append(ex["id"])
    for f, exs in par_forme.items():
        if len(exs) > 2:
            constats.append(f"la forme {f} revient dans {len(exs)} exercices : {', '.join(exs)}")
    return constats


def cles_unites(b):
    """R-C26 (Critique T430, I3) : une sortie à taper dont la réponse est un nombre que renvoie hauteur (ou taille) a ses
    clés pour le nombre suivi de son unité (« 3 nœuds » et « 3 noeuds ») et pour le mot de la consigne devant lui
    (« hauteur 3 »). Renvoie les constats."""
    constats = []
    for ex in b["exercices"]:
        for n, nv in enumerate(ex["niveaux"]):
            for k, q in enumerate(nv["items"]):
                if ex["type"] != "sortie" or "reponse" not in q or not re.fullmatch(r"-?\d+", q["reponse"]):
                    continue
                m = re.search(r"\b(hauteur|taille)\(", q["code"].split("\n")[-1])
                if not m:
                    continue
                r, cles = q["reponse"], set(q.get("retours_par_reponse") or {})
                for c in (f"{r} nœuds", f"{r} noeuds", f"{m.group(1)} {r}"):
                    if c not in cles:
                        constats.append(f"{ex['id']} {['Facile', 'Moyen', 'Costaud'][n]} Q{k + 1} : pas de clé « {c} »")
    return constats


# R-C27 (Critique T430, D3, D4) : ce qu'une critique a relevé ne revient pas quand l'exercice est repris. Les phrases
# refusées partout (avec la critique qui les a relevées) ; les autres défauts déjà relevés sont repris à la main dans le
# rapport T432 (tableau R-C27).
PHRASES_REFUSEES = [
    (re.compile(r"(?<!peut )(?<!peuvent )s'écri(?:t|vent) (?:Noeud|ArbreBinaire)\("),
     "une feuille « s'écrit » Noeud(v) : elle PEUT s'écrire ainsi (Noeud(v, None, None) aussi) (T405 D15, T430 D4)"),
    (re.compile(r"\b(?:dans|de|du|avec) ce sujet\b", re.I), "« ce sujet » sans sujet à l'écran (T430 D1)"),
    (re.compile(r"\bpositi(?:f|ve|fs|ves)\b", re.I), "« positif » : 0 compris en mathématiques (T430 I6)"),
    (re.compile(r"étage par étage|l'étage (?:\d|de\b)", re.I), "« étage » pour le parcours en largeur : le TD dit « niveau » (T422 D8)"),
    (re.compile(r"^À (?:gauche|droite)$"), "en-tête « À gauche » ou « À droite » (T405 H2)"),
    (re.compile(r"\bPeut-on (?:dessiner|construire|écrire)\b"), "« Peut-on… » : le Calendrier tutoie, « Peux-tu… » (T405 D5)"),
]


def phrases_refusees(b):
    """R-C27 : les phrases déjà refusées par une critique ; un titre qui promet un dessin dans un exercice sans arbre
    dessiné (T405 D4, T430 D3) ; une consigne qui suppose « a non vide » quand une carte teste « a is None » (T430 D10).
    Renvoie les constats."""
    constats = []
    def tous(o, ou):
        if isinstance(o, str):
            for r, pourquoi in PHRASES_REFUSEES:
                if r.search(o.replace(NBSP, " ")):
                    constats.append(f"{ou} : {pourquoi} : « {o} »")
        elif isinstance(o, list):
            for x in o:
                tous(x, ou)
        elif isinstance(o, dict):
            for kk, v in o.items():
                if kk not in ("code", "lignes", "preambule", "corrections"):  # le code n'est pas une phrase
                    tous(v, ou)
    for ex in b["exercices"]:
        tous({k: v for k, v in ex.items() if k != "id"}, ex["id"])
        a_dessin = any("arbre" in q for nv in ex["niveaux"] for q in nv["items"])
        if re.search(r"\bdessin", ex["titre"], re.I) and not a_dessin:
            constats.append(f"{ex['id']} : le titre « {ex['titre']} » promet un dessin, et l'exercice n'en a aucun")
        for nv in ex["niveaux"]:
            for q in nv["items"]:
                if "non vide" in q.get("consigne", "") and any("is None" in c for p in q.get("paires", []) for c in p):
                    constats.append(f"{ex['id']} : la consigne suppose « a non vide », et une carte teste « is None »")
    return constats


CONTROLES_T432 = [("R-C21", options_equivalentes), ("R-C23", sujets_reels), ("R-C24", conventions_abr),
                  ("R-C25", formes_reprises), ("R-C26", cles_unites), ("R-C27", phrases_refusees)]


def controler(fichier):
    """Rejoue les contrôles T432 sur une banque écrite (sans rien fabriquer ni écrire) : « --controler fichier.json »."""
    b = json.load(open(fichier, encoding="utf-8"))
    total = 0
    for nom, f in CONTROLES_T432:
        cs = list(dict.fromkeys(f(b)))  # un même constat, vu sur plusieurs lignes, n'est dit qu'une fois
        total += len(cs)
        print(f"{nom} ({f.__name__}) : {len(cs)} constat(s)")
        for c in cs:
            print("   ", c)
    return total


def banque():
    return {
        "$schema": "./exercice.schema.json",
        "theme": {"id": "nsi2-arbres", "titre": "Arbres", "nature": "chapitre", "niveaux": ["nsi-tle"], "langage": "python",
                  "programme": ["nsi-tle-2019.structures-de-donnees.arbres", "nsi-tle-2019.algorithmique.arbres-binaires"],
                  "notions": ["donnees.arbre", "donnees.arbre.abr", "algo.arbre"]},
        "exercices": [insecables(e) for e in (ex01(), ex02(), ex03(), ex04(), ex05(), ex06(), ex07(), ex08(), ex09(), ex10(),
                                              ex11(), ex12(), ex13(), ex14(), ex15(), ex16(), ex17(), ex18())],
    }


def main():
    if "--controler" in sys.argv:
        return 1 if controler(sys.argv[sys.argv.index("--controler") + 1]) else 0
    b = banque()
    for nom, f in CONTROLES_T432:
        for c in dict.fromkeys(f(b)):
            exiger(False, f"{nom} : {c}")
    regles_vraies(b)
    reprises(b)
    vues = erreurs_deja_vues()
    exiger(len([v for v in vues if v[0].startswith("nsi-terminale")]) >= 5,
           f"R-C17 : {len(vues)} erreurs lues ; le TD des arbres en a 5 (pages introuvables ?)")
    for c in reprises_td(b, vues):
        exiger(False, c)
    for c in cartes_hauteur(b):
        exiger(False, c)
    for a in AVIS:
        print("avis :", a)
    if "--durees" in sys.argv:
        print("\n".join(DUREES))
    for e in ECHECS:
        print("ÉCHEC", e)
    n = sum(len(nv["items"]) for ex in b["exercices"] for nv in ex["niveaux"])
    print(f"{len(b['exercices'])} exercices, {n} questions, {len(FORMES)} formes d'arbres différentes, "
          f"{VARIANTES_ESSAYEES[0]} variantes d'autres lignes essayées (R-C5), {len(ECHECS)} échec(s)")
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
