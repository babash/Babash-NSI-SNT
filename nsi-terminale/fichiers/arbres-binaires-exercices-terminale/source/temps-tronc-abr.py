#!/usr/bin/env python3
"""Temps du tronc des feuilles ABR 1 et ABR 2 (T348, C24 : « Finir en 30 min pour de vrai », 8/12).

Barème (minutes d'un·e élève moyen·ne, lecture de la consigne comprise ; celui des TD des arbres depuis le 1/12) :
  lecture d'un « À retenir » 1,5 ; d'un exemple résolu 0,5 à 1 (selon sa longueur) ;
  question de lecture d'un nombre (taille, hauteur, oui/non, appels) 0,5 ; une liste de clés (parcours, clés comparées),
  une clé à trouver, « de quel nœud devient-il l'enfant » 1 ; cocher parmi trois arbres 2 ; justifier en une phrase 1,5 ;
  dessiner un ABR de 9 clés 4 ; un choix unique 1 ; une trace à 4 cases 2,5 ; « Trouve l'erreur » 2,5 ;
  une fonction à 3 cases 3.
Le tronc d'une feuille qui annonce « 30 minutes » ne dépasse pas 20 minutes à ce barème (× 1,5 = 30).
La liste dit, pour chaque feuille, chaque question (numéro papier), son temps, et si elle est dans le tronc AVANT et APRÈS
T348 ; les lectures sont comptées dans le tronc. Le script vérifie aussi que les pages portent bien data-bonus sur les
questions sorties du tronc.
Usage : python3 -I source/temps-tronc-abr.py
"""
import os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
# (numéro, id, minutes, dans le tronc avant T348, dans le tronc après T348)
ABR1 = [(1, 'q0', .5, 1, 1), (2, 'q1', .5, 1, 0), (3, 'q2', .5, 1, 1), (4, 'q4', 1, 1, 1), (5, 'q4b', 1, 1, 0),
        (6, 'q5b', 1, 1, 1), (7, 'q6', 2, 1, 1), (8, 'q7', 1, 1, 0), (9, 'q8', 1, 1, 1), (10, 'q8b-papier', 1.5, 1, 1),
        (11, 'q9c', 1, 0, 0), (12, 'q9d', 1, 0, 0), (13, 'q9-papier', 4, 1, 1), (14, 'q10', 1, 1, 0), (15, 'q11', .5, 1, 0),
        (16, 'q12', 1, 1, 0), (17, 'q13', 1, 1, 1), (18, 'q14', 1, 1, 1), (19, 'q15', 1.5, 1, 1), (20, 'q17', 1, 1, 1),
        (21, 'q17b', .5, 0, 0), (22, 'q17c', 1, 0, 0)]
LECTURES1 = [('À retenir', 1.5), ('exemple : est-ce un ABR', .5), ('exemple : chercher', .75),
             ('exemple : insérer, cinq dessins', .75), ('exemple : le coût', .5)]
ABR2 = [(47, 'q1', 1, 1, 1), (48, 'q2', .5, 1, 0), (49, 'q3', .5, 1, 1), (50, 'q4', 1, 1, 0), (51, 'q5-papier', 1, 1, 1),
        (52, 'q5b', .5, 1, 1), (53, 'q5c', .5, 0, 0), (54, 'q6', 2.5, 1, 1), (55, 'q7', .5, 1, 1), (56, 'q8', 2.5, 1, 1),
        (57, 'q8d', 2.5, 1, 0), (58, 'q8e', .5, 1, 0), (59, 'q9', 3, 1, 1), (60, 'q12t', 3, 1, 1)]
LECTURES2 = [('À retenir (code)', 1.5), ('exemple : trace de rechercher', 1), ('exemple : trace d\'inserer', 1),
             ('« seul l\'appel sur l\'arbre vide… »', .5), ('exemple : minimum', 1)]


def total(qs, lect, col):
    return sum(m for (_, _, m, *t) in qs if t[col]) + sum(m for _, m in lect)


def bonus_dans_la_page(page, qs):
    t = open(os.path.join(ICI, '..', 'abr', page), encoding='utf-8').read()
    faux = []
    for n, qid, m, avant, apres in qs:
        b = re.search(r'<section class="td-q"[^>]*\bid="' + re.escape(qid) + r'"[^>]*>', t).group(0)
        if (' data-bonus' in b) == bool(apres):
            faux.append(n)
    return faux


ok = True
for nom, page, qs, lect in (('ABR 1', 'index.html', ABR1, LECTURES1), ('ABR 2', 'feuille-2.html', ABR2, LECTURES2)):
    av, ap = total(qs, lect, 0), total(qs, lect, 1)
    n_av, n_ap = sum(q[3] for q in qs), sum(q[4] for q in qs)
    sortis = [q[0] for q in qs if q[3] and not q[4]]
    faux = bonus_dans_la_page(page, qs)
    print(f'{nom} : tronc avant {n_av} questions, {av:g} min au barème ({av * 1.5:g} × 1,5) ; '
          f'après {n_ap} questions, {ap:g} min ({ap * 1.5:g} × 1,5) ; passées en bonus : {sortis}'
          + (f' ; data-bonus à revoir : {faux}' if faux else ''))
    ok = ok and ap <= 20 and not faux
sys.exit(0 if ok else 1)
