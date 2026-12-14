"""Feuille 2, « Pour aller plus loin » (questions 21 et 22) : le script de fuite lancé avec un sac de 20 kg.
Chaque valeur est calculée (Python 3.13), et le meilleur butin possible est cherché par force brute.
Lancer : python3 -I bonus-sac-20kg.py"""
from itertools import combinations

musee = {"Statue d'or": [15, 200], "Tableau de maître": [5, 150],
         "Vase Ming": [2, 50], "Armure de samouraï": [25, 100],
         "Diadème": [1, 40]}


def choisir_meilleur(inventaire, deja_pris, place_restante):
    elu = None
    max_prix = -1
    for nom, infos in inventaire.items():
        poids_obj = infos[0]
        prix_obj = infos[1]
        if nom not in deja_pris and poids_obj <= place_restante:
            if prix_obj > max_prix:
                max_prix = prix_obj
                elu = nom
    return elu


def braquage_glouton(dico_musee, limite_sac):
    butin = []
    poids_actuel = 0
    fini = False
    while not fini:
        place_libre = limite_sac - poids_actuel
        cible = choisir_meilleur(dico_musee, butin, place_libre)
        if cible == None:
            fini = True
        else:
            butin.append(cible)
            poids_actuel = poids_actuel + dico_musee[cible][0]
    return butin, poids_actuel


objets, kg = braquage_glouton(musee, 20)
print("q21-q22 : objets", objets, "| poids", kg, "kg | valeur", sum(musee[o][1] for o in objets), "k€")
meilleur = max((sum(musee[o][1] for o in c), c) for r in range(len(musee) + 1)
               for c in combinations(musee, r) if sum(musee[o][0] for o in c) <= 20)
print("meilleur butin possible pour 20 kg (force brute) :", meilleur)
