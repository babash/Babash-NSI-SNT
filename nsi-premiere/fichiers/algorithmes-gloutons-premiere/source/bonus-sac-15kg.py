"""Feuille 2, « Pour aller plus loin » (questions 21 et 22) : le script de fuite lancé avec un sac de 15 kg.
Le glouton (le plus cher d'abord) prend moins que le meilleur butin possible, cherché par force brute : c'est ce que
les deux questions font voir (C23). Le tableau compare aussi les autres tailles de sac (pourquoi 15 kg).
Chaque valeur est calculée (Python 3.13). Lancer : python3 -I bonus-sac-15kg.py"""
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


def meilleur_butin(limite):
    """Force brute : toutes les combinaisons d'objets qui tiennent dans le sac."""
    return max((sum(musee[o][1] for o in c), sorted(c)) for r in range(len(musee) + 1)
               for c in combinations(musee, r) if sum(musee[o][0] for o in c) <= limite)


objets, kg = braquage_glouton(musee, 15)
print("q21 : le script prend", objets, "| poids", kg, "kg | valeur", sum(musee[o][1] for o in objets), "k€")
valeur, choix = meilleur_butin(15)
print("q22 : meilleur butin pour 15 kg au plus (force brute) :", valeur, "k€ :", choix,
      "|", sum(musee[o][0] for o in choix), "kg")
print("q22 : butins qui rapportent plus que le script, 15 kg au plus :",
      sorted({sum(musee[o][1] for o in c) for r in range(len(musee) + 1) for c in combinations(musee, r)
              if sum(musee[o][0] for o in c) <= 15 and sum(musee[o][1] for o in c) > 200}))
for v in (350, 240, 200):   # les retours de la question 22 : tous les butins de cette valeur, et leur poids
    print(f"q22 (retour de {v}) :", [(sorted(c), sum(musee[o][0] for o in c)) for r in range(len(musee) + 1)
                                     for c in combinations(musee, r) if sum(musee[o][1] for o in c) == v])
print()
print("taille du sac : glouton / meilleur butin")
for limite in range(5, 31):
    o, _ = braquage_glouton(musee, limite)
    g = sum(musee[x][1] for x in o)
    m = meilleur_butin(limite)[0]
    print(f"  {limite:2} kg : {g:3} / {m:3}" + ("   <- le glouton prend moins" if g < m else ""))
