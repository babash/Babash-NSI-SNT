#!/usr/bin/env python3
"""Le QCM des arbres complet, sous un nom d'essai, pour le voir dans Pronote avant la publication.

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/arbres-complet/construire_essai_20.py [NUMERO NOM_DE_FICHIER TITRE]
Par défaut : essai-22-qcm-arbres-corrige.xml, « Essai 22 : QCM des arbres corrigé (à supprimer) » (après la
Critique T287 ; l'essai 20 était la version d'avant). Le fichier est qcm/nsi-terminale/nsit-arbres-revision.xml,
dont seul le nom du QCM change. Babash - NSI Tani Malandi · MIT (ce script).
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
nom_fichier, titre = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (
    'essai-22-qcm-arbres-corrige.xml', 'Essai 22 : QCM des arbres corrigé (à supprimer)')
quiz['titre'] = titre
essai = B.construire_xml(quiz, pos)
# seules différences : le nom du QCM (catégorie) et le commentaire en tête
diff = [(a, b) for a, b in zip(officiel.splitlines(), essai.splitlines()) if a != b]
assert len(diff) <= 3 and len(officiel.splitlines()) == len(essai.splitlines()), diff
chemin = os.path.join(ICI, nom_fichier)
with open(chemin, 'w', encoding='utf-8') as f:
    f.write(essai)
print(chemin, os.path.getsize(chemin), f'{len(diff)} ligne(s) différente(s) du fichier officiel')
