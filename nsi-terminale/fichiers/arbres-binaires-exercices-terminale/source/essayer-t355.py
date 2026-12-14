#!/usr/bin/env python3
"""Essais réels dans Chromium (Playwright) des questions touchées par T355 (suites de la Critique T352).

Reprend la mécanique de essayer-ecritures.py : chaque bonne réponse (et ses écritures dans une phrase courte, R2)
est acceptée ; chaque valeur fausse ciblée est refusée, et le retour qu'elle affiche est imprimé (« lu : »), pour
être relu : il ne dit que ce qui est vrai pour toutes les causes de la valeur fausse, sans donner la réponse.
Usage : python3 -I source/essayer-t355.py      (un serveur local est lancé ; code de retour 1 si un essai échoue)
Babash - NSI Tani Malandi · MIT.
"""
import importlib.util, os

ICI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('essais', os.path.join(ICI, 'essayer-ecritures.py'))
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

F2 = 'arbre/feuille-2.html'
F3 = 'arbre/feuille-3.html'
A1 = 'abr/index.html'
E.CAS = [
    # feuille 2, automatismes (42 à 47), sur 6(4(_, 5(2, _)), 9(8, _))
    (F2, 'q1', 'courte', ['2 8', '2 et 8'], ['4 9', '5 8', '8 2'], ['2 8']),
    (F2, 'q2', 'courte', ['6', '6 nœuds', 'taille 6', 'sa taille est 6'], ['2', '5', 'sa taille est 5'], []),
    (F2, 'q3', 'courte', ['3', '3 arêtes', 'sa hauteur est 3'], ['4', '2', 'sa hauteur est 2'], []),
    (F2, 'q4', 'courte', ['8', 'nœud 8'], ['5', '9'], []),
    (F2, 'q5', 'courte', ['0'], ['1'], []),
    (F2, 'q6', 'courte', ['-1', '−1'], ['0'], []),
    # feuille 2, questions 49 et 50 (mystere), sur 6(4, 9(8(_, 7), _))
    (F2, 'q10', 'courte', ['3', '3 arêtes', 'a.mystere() = 3', 'renvoie 3', 'elle renvoie 3'],
     ['5', '4', '1', '2', 'renvoie 4'], []),
    (F2, 'q10b', 'courte', ['5', '5 appels'], ['11', '4'], []),
    # feuille 2, questions 55 à 58, sur l'arbre 7
    (F2, 'q8a', 'courte', ['7', '7 arbres vides', 'il y en a 7', 'il y a 7 arbres vides'], ['6', '8', 'il y en a 6'], []),
    (F2, 'q8', 'courte', ['13', '13 appels'], ['6', '7'], []),
    (F2, 'q8c', 'courte', ['7', '7 appels'], ['13', '6'], []),
    (F2, 'q8b', 'courte', ['201'], ['100', '200'], []),
    # feuille 3, question 75 revenue dans le tronc
    (F3, 'q9', 'courte', ['I D E B K Z C', 'I, D, E, B, K, Z, C'], ['I D B E K C Z', 'I E D Z K B C'], []),
    # ABR 1, question 6 (automatismes) et les questions de l'exemple de l'insertion
    (A1, 'q5b', 'courte', ['25', "22 devient l'enfant gauche de 25"], ['27', '10', "enfant droit de 25"], ['gauche de 25']),
    (A1, 'q9c', 'courte', ['12 18 15'], ['12 18', '12 5 9'], ['15']),
    (A1, 'q9d', 'courte', ['15', "16 devient l'enfant droit de 15"], ['18', "enfant gauche de 15"], ['droit de 15']),
    (A1, 'q8b', 'qcu', ["C'est un ABR : pour chaque nœud, les clés de tout le sous-arbre gauche"],
     ["Ce n'est pas un ABR : son parcours préfixe"], []),
]

if __name__ == '__main__':
    E.main()
