#!/usr/bin/env python3
"""Le QCM des arbres complet, sous un nom d'essai, pour le voir dans Pronote avant la publication.

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/arbres-complet/construire_essai_complet.py [NOM_DE_FICHIER TITRE]
Par défaut : essai-23-qcm-arbres-18-questions.xml, « Essai 23 : QCM des arbres, 18 questions (à supprimer) »
(T290 : la version publiée de 18 questions ; l'essai 22 était la version de 20 questions corrigée après la
Critique T287, l'essai 20 celle d'avant). Le fichier est qcm/nsi-terminale/nsit-arbres-revision.xml, tel qu'il est
sur le disque, dont seul le nom du QCM (balise <name> de la catégorie) change : le script le vérifie octet par octet.
Babash - NSI Tani Malandi · MIT (ce script).
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE_QCM = os.path.dirname(os.path.dirname(ICI))
OFFICIEL = os.path.join(RACINE_QCM, 'nsi-terminale', 'nsit-arbres-revision.xml')
NOM = 'QCM Pronote : Arbres binaires et ABR (révision)'

nom_fichier, titre = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (
    'essai-23-qcm-arbres-18-questions.xml', 'Essai 23 : QCM des arbres, 18 questions (à supprimer)')
with open(OFFICIEL, encoding='utf-8') as f:
    officiel = f.read()
avant, apres = f'<infos><name>{NOM}</name>', f'<infos><name>{titre}</name>'
assert officiel.count(avant) == 1, 'nom du QCM introuvable dans la catégorie'
essai = officiel.replace(avant, apres)
# la seule différence : le nom du QCM dans la catégorie
i = officiel.index(avant)
assert essai[:i] == officiel[:i] and essai[i + len(apres):] == officiel[i + len(avant):]
chemin = os.path.join(ICI, nom_fichier)
with open(chemin, 'w', encoding='utf-8') as f:
    f.write(essai)
print(chemin, os.path.getsize(chemin), 'octets ; seule différence avec le fichier officiel : le nom du QCM')
