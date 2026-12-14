"""Feuille 1, exemple résolu avant les questions 3 et 5 (ajouter, modifier) : chaque valeur affichée est calculée
(Python 3.13). Lancer : python3 -I exemple-panier.py"""
# "Nom du produit": [poids_en_kg, prix_en_euros]
panier = {"Mangues": [3, 6]}
panier["Ananas"] = [2, 5]          # la clé n'existe pas : la paire est ajoutée
print(panier)
panier["Mangues"][1] = 7           # on ne change que le prix (indice 1)
print(panier["Mangues"])
