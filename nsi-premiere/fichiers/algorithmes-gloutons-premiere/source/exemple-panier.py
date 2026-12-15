"""Feuille 1, exemple résolu avant les questions 3 et 5 (ajouter, modifier), et la phrase de « À retenir » sur
KeyError : chaque valeur affichée est calculée (Python 3.13). Lancer : python3 -I exemple-panier.py"""
import traceback

# l'exemple, tel qu'il est imprimé : [poids en kg, prix en euros]
panier = {"Mangues": [3, 6]}
panier["Ananas"] = [2, 5]          # la clé n'existe pas : la paire est ajoutée
panier["Mangues"][1] = 7           # on ne change que le prix (indice 1)
print(panier)                      # la console de l'exemple

# « À retenir » : lire une clé absente donne KeyError ; dico[cle] = valeur avec une clé absente ajoute la paire
d = {"Mangues": [3, 6]}
try:
    d["Papayes"]
except KeyError as e:
    print("lire une clé absente :", traceback.format_exception_only(e)[-1].strip())
d["Papayes"] = [1, 3]
print("affecter une clé absente :", d)
