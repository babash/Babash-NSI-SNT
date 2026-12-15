"""Feuille 2, exemple résolu avant la question 20 (la boucle while avec le drapeau fini) : le programme imprimé est
exécuté tel quel, et la valeur annoncée (poids vaut 4 à la fin, deux mangues) est calculée (Python 3.13).
Lancer : python3 -I exemple-while.py"""
poids = 0
fini = False
while not fini:
    if poids + 2 <= 5:       # la mangue suivante rentre-t-elle ?
        poids = poids + 2
    else:
        fini = True
print("poids à la fin :", poids, "kg ; mangues :", poids // 2)
