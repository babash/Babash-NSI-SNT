#!/usr/bin/env python3
"""Essai 20 : le QCM des arbres complet, sous un nom d'essai, pour le voir dans Pronote avant la publication.

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/arbres-complet/construire_essai_20.py
Écrit essai-20-qcm-arbres-complet.xml : le fichier qcm/nsi-terminale/nsit-arbres-revision.xml, dont seul le nom
du QCM change (« Essai 20 : QCM des arbres complet (à supprimer) »). Babash - NSI Tani Malandi · MIT (ce script).
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ICI)), 'outils'))
import qcm_commun as C  # noqa: E402
import construire_qcm as B  # noqa: E402

quiz = [q for q in C.lire_sources() if q['id'] == 'nsit-arbres-revision'][0]
pos = B.positions_du_quiz(quiz)
officiel = B.construire_xml(quiz, pos)
quiz['titre'] = 'Essai 20 : QCM des arbres complet (à supprimer)'
essai = B.construire_xml(quiz, pos)
# seules différences : le nom du QCM (catégorie) et le commentaire en tête
diff = [(a, b) for a, b in zip(officiel.splitlines(), essai.splitlines()) if a != b]
assert len(diff) <= 3 and len(officiel.splitlines()) == len(essai.splitlines()), diff
chemin = os.path.join(ICI, 'essai-20-qcm-arbres-complet.xml')
with open(chemin, 'w', encoding='utf-8') as f:
    f.write(essai)
print(chemin, os.path.getsize(chemin), f'{len(diff)} ligne(s) différente(s) du fichier officiel')
