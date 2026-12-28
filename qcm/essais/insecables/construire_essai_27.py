#!/usr/bin/env python3
"""Essai 27 : une espace insécable dans un retour (T468, Critique T385, S1 ; 28/12/2026).

Usage, depuis la racine du dépôt :  python3 -I qcm/essais/insecables/construire_essai_27.py
Sur un petit écran, « 29 + 1 ? » se coupe dans un retour. Aucun QCM importé n'a d'espace insécable dans un retour (du
texte simple, format plain_text). Deux fichiers, un par forme essayée ; tout le reste a la forme des QCM publiés :
  - essai-27a : le code &nbsp; (la forme déjà importée dans l'énoncé de la question 1) ;
  - essai-27b : le caractère lui-même, U+00A0.
À regarder, après une réponse fausse : le retour montre-t-il « &nbsp; » en toutes lettres ? « 29 + 1 ? » reste-t-il sur
une seule ligne quand on rétrécit la fenêtre ? Babash - NSI Tani Malandi · MIT (ce script).
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(ICI), 'arbres'))
import construire_essais as E  # noqa: E402

E.ICI = ICI
RETOUR = ("G n'est pas un chiffre hexadécimal. Pense à la base 10, où il n'y a pas de chiffre après 9 : comment s'écrit "
          "29~+~1~? Les espaces de ce calcul sont insécables.")
for num, titre, espace in (('27a', 'retour avec le code nbsp', '&nbsp;'), ('27b', 'retour avec le caractère U+00A0', chr(0xA0))):
    options = [('AF', RETOUR.replace("G n'est pas un chiffre hexadécimal", 'Le F de droite doit changer')), ('9G', RETOUR),
               ('A0', 'Oui : 9F~+~1~= A0.'), ('910', RETOUR.replace("G n'est pas un chiffre hexadécimal", '910 a un chiffre de trop'))]
    q = E.qcu('[Essai] Insécables dans un retour', E.corps('Compter en base 16.', 'Quel nombre hexadécimal suit 9F ?'),
              [(t, r.replace('~', espace)) for t, r in options], 2)
    chemin = E.fichier(num, titre, [q])
    print(chemin, os.path.getsize(chemin))
