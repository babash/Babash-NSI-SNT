#!/usr/bin/env python3
"""Recalcule, par exécution, toutes les réponses du TP « Arbre phylogénétique ».

Usage, depuis la racine du dépôt :
  python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/reponses.py
  python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/reponses.py --verifier

Sans option : affiche chaque réponse, question par question.
Avec --verifier : compare aussi chaque réponse à celle écrite dans la page
(data-reponse, pre.td-attendu, corrections) et sort en erreur au moindre écart.

L'arbre et les fonctions sont ceux de la page (même classe Noeud que le cours-quiz,
les fiches et les TD du chapitre : Noeud(valeur, g=None, d=None), arbre vide None).
Babash - NSI Tani Malandi · MIT (ce script).
"""
import html
import io
import os
import re
import sys
from contextlib import redirect_stdout

ICI = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(ICI, '..', 'index.html')


class Noeud:
    def __init__(self, valeur, g=None, d=None):
        self.valeur = valeur
        self.gauche = g
        self.droit = d


# ---- l'arbre du TP (le même code que dans la page) ----
sauro = Noeud("Sauropsidés", Noeud("margouillat"), Noeud("poule"))
primates = Noeud("Primates", Noeud("humain"), Noeud("maki"))
cetartio = Noeud("Cétartiodactyles", Noeud("zébu"), Noeud("baleine"))
mammiferes = Noeud("Mammifères", primates, cetartio)
amniotes = Noeud("Amniotes", sauro, mammiferes)
tetrapodes = Noeud("Tétrapodes", Noeud("grenouille"), amniotes)
osteich = Noeud("Ostéichthyens", Noeud("thon"), tetrapodes)
arbre = Noeud("Vertébrés", Noeud("requin"), osteich)


class NoeudN:
    def __init__(self, valeur, enfants):
        self.valeur = valeur
        self.enfants = enfants


def nb_feuilles_n(a):
    if a.enfants == []:
        return 1
    total = 0
    for e in a.enfants:
        total = total + nb_feuilles_n(e)
    return total


sauro_n = NoeudN("Sauropsidés", [NoeudN("margouillat", []), NoeudN("tortue", []), NoeudN("poule", [])])


# ---- les fonctions de référence (celles des corrections) ----
def taille(a):
    if a is None:
        return 0
    return 1 + taille(a.gauche) + taille(a.droit)


def hauteur(a):
    if a is None:
        return -1
    return 1 + max(hauteur(a.gauche), hauteur(a.droit))


def nb_feuilles(a):
    if a is None:
        return 0
    if a.gauche is None and a.droit is None:
        return 1
    return nb_feuilles(a.gauche) + nb_feuilles(a.droit)


def especes(a):
    if a is None:
        return []
    if a.gauche is None and a.droit is None:
        return [a.valeur]
    return especes(a.gauche) + especes(a.droit)


def contient(a, nom):
    if a is None:
        return False
    if a.valeur == nom:
        return True
    return contient(a.gauche, nom) or contient(a.droit, nom)


def ancetre_commun(a, e1, e2):
    if contient(a.gauche, e1) and contient(a.gauche, e2):
        return ancetre_commun(a.gauche, e1, e2)
    if contient(a.droit, e1) and contient(a.droit, e2):
        return ancetre_commun(a.droit, e1, e2)
    return a.valeur


def descente(a, e1, e2):
    """Les nœuds visités par ancetre_commun, de la racine au résultat."""
    vus = [a.valeur]
    while True:
        if contient(a.gauche, e1) and contient(a.gauche, e2):
            a = a.gauche
        elif contient(a.droit, e1) and contient(a.droit, e2):
            a = a.droit
        else:
            return vus
        vus.append(a.valeur)


def profondeur(a, nom, p=0):
    if a is None:
        return None
    if a.valeur == nom:
        return p
    g = profondeur(a.gauche, nom, p + 1)
    return g if g is not None else profondeur(a.droit, nom, p + 1)


def afficher(a, prof=0):
    if a is None:
        return
    print("    " * prof + a.valeur)
    afficher(a.gauche, prof + 1)
    afficher(a.droit, prof + 1)


def chemin(a, nom):
    if a is None:
        return None
    if a.valeur == nom:
        return [a.valeur]
    for sous in (a.gauche, a.droit):
        c = chemin(sous, nom)
        if c is not None:
            return [a.valeur] + c
    return None


def nb_appels_contient(a, nom):
    """Nombre d'appels de contient(a, nom), premier appel compris."""
    n = 0

    def c(b):
        nonlocal n
        n += 1
        if b is None:
            return False
        if b.valeur == nom:
            return True
        return c(b.gauche) or c(b.droit)

    c(a)
    return n


def internes(a):
    if a is None or (a.gauche is None and a.droit is None):
        return []
    return [a.valeur] + internes(a.gauche) + internes(a.droit)


def sortie(f, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        f(*args)
    return buf.getvalue().rstrip('\n')


# ---- les réponses, dans l'ordre de la page ----
R = {}
R['nb_especes'] = nb_feuilles(arbre)
R['nb_ancetres'] = len(internes(arbre))
R['taille'] = taille(arbre)
R['hauteur'] = hauteur(arbre)
R['prof_thon'] = profondeur(arbre, 'thon')
R['enfant_droit_amniotes'] = amniotes.droit.valeur
R['ex_margouillat_poule'] = ancetre_commun(arbre, 'margouillat', 'poule')
R['ex_margouillat_humain'] = ancetre_commun(arbre, 'margouillat', 'humain')
R['thon_humain'] = ancetre_commun(arbre, 'thon', 'humain')
R['thon_requin'] = ancetre_commun(arbre, 'thon', 'requin')
R['prof_thon_humain'] = profondeur(arbre, R['thon_humain'])
R['prof_thon_requin'] = profondeur(arbre, R['thon_requin'])
R['droit_gauche'] = arbre.droit.gauche.valeur
R['droit_droit_gauche'] = arbre.droit.droit.gauche.valeur
R['nb_feuilles_mammiferes'] = nb_feuilles(mammiferes)
R['nb_feuilles_amniotes'] = nb_feuilles(amniotes)
R['especes_amniotes'] = especes(amniotes)
R['especes_tetrapodes'] = especes(tetrapodes)


def especes_dg(a):
    """especes avec « return d + g » (question 18, pour aller plus loin)."""
    if a is None:
        return []
    if a.gauche is None and a.droit is None:
        return [a.valeur]
    return especes_dg(a.droit) + especes_dg(a.gauche)


R['especes_dg_primates'] = especes_dg(primates)
R['acces_primates'] = f"{primates.gauche.valeur} {primates.droit.valeur}"
R['descente_humain_maki'] = descente(arbre, 'humain', 'maki')
R['appels_contient_ancetre_maki_zebu'] = None  # calculé plus bas
R['contient_arbre_maki'] = contient(arbre, 'maki')
R['contient_sauro_maki'] = contient(sauro, 'maki')
R['appels_contient_baleine'] = nb_appels_contient(arbre, 'baleine')
R['appels_contient_dugong'] = nb_appels_contient(arbre, 'dugong')
R['descente_maki_zebu'] = descente(arbre, 'maki', 'zébu')
R['ancetre_maki_zebu'] = ancetre_commun(arbre, 'maki', 'zébu')
R['descente_poule_baleine'] = descente(arbre, 'poule', 'baleine')
R['ancetre_poule_baleine'] = ancetre_commun(arbre, 'poule', 'baleine')
R['ancetre_humain_maki'] = ancetre_commun(arbre, 'humain', 'maki')
R['ancetre_grenouille_zebu'] = ancetre_commun(arbre, 'grenouille', 'zébu')
R['afficher_mammiferes'] = sortie(afficher, mammiferes)
R['chemin_humain'] = chemin(arbre, 'humain')
R['chemin_baleine'] = chemin(arbre, 'baleine')
R['chemin_dugong'] = chemin(arbre, 'dugong')
R['prof_baleine'] = profondeur(arbre, 'baleine')
R['len_chemin_baleine'] = len(chemin(arbre, 'baleine'))
R['abr_h6_max_noeuds'] = R['hauteur'] + 1
R['polytomie_feuilles'] = nb_feuilles_n(sauro_n)
R['polytomie_appels_sauro'] = len(sauro_n.enfants)


def compter_contient_dans_ancetre(e1, e2):
    """Appels de contient faits par ancetre_commun(arbre, e1, e2) (correction de la question 13)."""
    n = 0
    global contient
    vraie = contient

    def c(a, nom):
        nonlocal n
        n += 1
        if a is None:
            return False
        if a.valeur == nom:
            return True
        return c(a.gauche, nom) or c(a.droit, nom)

    contient = c
    try:
        ancetre_commun(arbre, e1, e2)
    finally:
        contient = vraie
    return n


R['appels_contient_ancetre_maki_zebu'] = compter_contient_dans_ancetre('maki', 'zébu')
R['appels_contient_baleine_sur_vide'] = R['appels_contient_baleine'] - R['taille']


def principal():
    for k, v in R.items():
        print(f'{k:28} {v!r}')
    if '--verifier' in sys.argv:
        sys.exit(verifier())


def verifier():
    """Compare les réponses calculées à celles écrites dans la page (par identifiant de question)."""
    with open(PAGE, encoding='utf-8') as f:
        page = f.read()
    attendus = {
        # id de la question : réponse calculée (telle qu'elle est écrite en premier dans data-reponse)
        'q1': str(R['nb_especes']),
        'q2': str(R['nb_ancetres']),
        'q3': str(R['taille']),
        'q4': str(R['hauteur']),
        'q5': str(R['prof_thon']),
        'q6': R['enfant_droit_amniotes'],
        'q7': R['thon_humain'],
        'q8': R['thon_requin'],
        'q12': ' '.join(R['descente_humain_maki']),
        'q14': R['droit_droit_gauche'],
        'q15': str(R['nb_feuilles_mammiferes']),
        'q17': ' '.join(R['especes_amniotes']),
        'q18': ' '.join(R['especes_dg_primates']),
        'q24': str(R['polytomie_appels_sauro']),
    }
    ecarts = 0
    for qid, rep in attendus.items():
        m = re.search(r'<section[^>]*\bid="%s"[^>]*>' % re.escape(qid), page)
        if not m:
            print(f'ÉCART {qid} : question absente de la page')
            ecarts += 1
            continue
        r = re.search(r'data-reponse="([^"]*)"', m.group(0))
        ecrit = html.unescape(r.group(1)).split('|')[0] if r else None
        if ecrit != rep:
            print(f'ÉCART {qid} : page {ecrit!r}, calcul {rep!r}')
            ecarts += 1
    # sorties attendues (pre.td-attendu) des questions de code et de sortie
    sorties = {
        'q11': f"{R['contient_arbre_maki']} {R['contient_sauro_maki']}",
        'q13': f"{R['ancetre_maki_zebu']}\n{R['ancetre_poule_baleine']}",
        'q16': repr(especes(mammiferes)),
        'q19': f"{R['contient_arbre_maki']} {R['contient_sauro_maki']}",
        'q20': R['afficher_mammiferes'],
        'q25': f"{R['chemin_humain']}\n{R['chemin_dugong']}",
    }
    for qid, att in sorties.items():
        if att is None:
            continue
        m = re.search(r'<section[^>]*\bid="%s".*?</section>' % re.escape(qid), page, re.S)
        if not m:
            print(f'ÉCART {qid} : question absente de la page')
            ecarts += 1
            continue
        a = re.search(r'<pre class="td-attendu"[^>]*>\n?(.*?)</pre>', m.group(0), re.S)
        ecrit = html.unescape(a.group(1)).rstrip('\n') if a else None
        if ecrit != att:
            print(f'ÉCART {qid} (sortie) : page {ecrit!r}, calcul {att!r}')
            ecarts += 1
    print('Réponses de la page : ' + ('à jour, aucun écart.' if not ecarts else f'{ecarts} écart(s).'))
    return 1 if ecarts else 0


if __name__ == '__main__':
    principal()
