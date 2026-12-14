#!/usr/bin/env python3
"""Essai 26 (T317) : le QCM « base 2 et base 16 », tel qu'il sera publié, sous un nom d'essai, pour le voir dans
Pronote avant la publication.

Pourquoi ce QCM : c'est le seul des 17 qui a des textes à trous à compléter au clavier ({:SHORTANSWER:}, questions
16, 20 et 21), forme qui n'a pas été essayée seule le 8/12 (essais 00 et 04 : trous à listes seulement), et il porte
la nouvelle ouverture (espaces insécables écrites &nbsp;, durée de 45 minutes). À regarder : l'import, l'ouverture en
tête de la question 1, les cases à taper dans le code des questions 16, 20 et 21, leur notation, et le moment où
s'affichent les retours.

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/ouvertures/construire_essai_ouverture.py
Le fichier est qcm/nsi-premiere/nsi1-bases-2-et-16.xml, tel qu'il est sur le disque, dont seul le nom du QCM (balise
<name> de la catégorie) change : le script le vérifie octet par octet.
Babash - NSI Tani Malandi · MIT (ce script).
"""
import hashlib
import os

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE_QCM = os.path.dirname(os.path.dirname(ICI))
OFFICIEL = os.path.join(RACINE_QCM, 'nsi-premiere', 'nsi1-bases-2-et-16.xml')
NOM = 'QCM Pronote : NSI 1re · Écrire un entier en base 2 et en base 16'
TITRE = 'Essai 26 : QCM base 2 et 16, ouverture et trous à taper (à supprimer)'
FICHIER = 'essai-26-bases-ouverture-et-trous-a-taper.xml'

with open(OFFICIEL, encoding='utf-8') as f:
    officiel = f.read()
avant, apres = f'<infos><name>{NOM}</name>', f'<infos><name>{TITRE}</name>'
assert officiel.count(avant) == 1, 'nom du QCM introuvable dans la catégorie'
essai = officiel.replace(avant, apres)
i = officiel.index(avant)
assert essai[:i] == officiel[:i] and essai[i + len(apres):] == officiel[i + len(avant):]
chemin = os.path.join(ICI, FICHIER)
with open(chemin, 'w', encoding='utf-8') as f:
    f.write(essai)
print(chemin, os.path.getsize(chemin), 'octets, sha256', hashlib.sha256(essai.encode('utf-8')).hexdigest(),
      '; seule différence avec le fichier officiel : le nom du QCM')
