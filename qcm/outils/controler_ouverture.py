#!/usr/bin/env python3
"""Prouve qu'un QCM n'a changé que par son ouverture et son bloc pour l'enseignant·e (T313).

Compare chaque fichier XML de qcm/ à sa version d'une référence Git (par défaut origin/main) :
- en-tête : seuls le commentaire (bloc pour l'enseignant·e) et le nom de la catégorie (« QCM Pronote : … »)
  peuvent changer ; le niveau, la matière et la numérotation restent identiques à l'octet ;
- question 1 : identique à l'octet une fois retiré le texte d'ouverture (de l'accroche au filet <hr> compris),
  et ce texte retiré est exactement celui de la source (ecran_ouverture, version courte) ;
- questions 2 à n : identiques à l'octet, dans le même ordre et en même nombre.

Usage : python3 -I qcm/outils/controler_ouverture.py [--ref origin/main] [ID …]
Code de sortie 1 au moindre écart. Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcm_commun as C  # noqa: E402
import construire_qcm as B  # noqa: E402

DEBUT_TEXTE = '<div style="font-family: Arial, Helvetica, sans-serif; font-size: 14px;">'


def blocs(xml):
    """L'en-tête (jusqu'à la fin de la catégorie), puis une chaîne par question, à l'octet près."""
    morceaux = re.split(r'(?=\t<question type=")', xml)
    entete = morceaux[0] + morceaux[1]          # <?xml…><quiz> + commentaire, puis la question « category »
    assert '<question type="category">' in morceaux[1]
    return entete, morceaux[2:]


def entete_sans_libres(entete):
    t = re.sub(r'\t<!--.*?-->\n', '', entete, flags=re.S)
    return re.sub(r'<name>.*?</name>', '<name>…</name>', t)


def controler(quiz, ref):
    chemin = f'qcm/{quiz["niveau"]}/{quiz["id"]}.xml'
    r = subprocess.run(['git', 'show', f'{ref}:{chemin}'], capture_output=True, text=True, cwd=os.path.join(C.RACINE_QCM, '..'))
    if r.returncode:
        return [f'{chemin} absent de {ref}']
    avant = r.stdout
    with open(os.path.join(C.RACINE_QCM, quiz['niveau'], quiz['id'] + '.xml'), encoding='utf-8') as f:
        apres = f.read()
    ea, qa = blocs(avant)
    eb, qb = blocs(apres)
    pb = []
    if entete_sans_libres(ea) != entete_sans_libres(eb):
        pb.append('en-tête : autre chose que le commentaire et le nom a changé')
    nom = re.search(r'<name>(.*?)</name>', eb).group(1)
    if not nom.startswith('QCM Pronote : '):
        pb.append(f'nom « {nom} » : pas de la forme « QCM Pronote : … »')
    if len(qa) != len(qb):
        return pb + [f'{len(qa)} questions avant, {len(qb)} après']
    attendu = B.ecran_ouverture(quiz, court=True) + '<hr>'
    q1 = qb[0]
    i = q1.find(DEBUT_TEXTE)
    if i < 0 or not q1.startswith(attendu, i + len(DEBUT_TEXTE)):
        pb.append('question 1 : le texte d\'ouverture de la source n\'est pas en tête de l\'énoncé')
    else:
        q1 = q1[:i + len(DEBUT_TEXTE)] + q1[i + len(DEBUT_TEXTE) + len(attendu):]
    if q1 != qa[0]:
        pb.append('question 1 : différente une fois l\'ouverture retirée')
    for n, (x, y) in enumerate(zip(qa[1:], qb[1:]), 2):
        if x != y:
            pb.append(f'question {n} : différente')
    return pb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('ids', nargs='*')
    a = ap.parse_args()
    erreurs = 0
    for quiz in C.lire_sources():
        if a.ids and quiz['id'] not in a.ids:
            continue
        if not a.ids and quiz['id'] == 'nsit-arbres-revision':
            continue        # le modèle, déjà publié avec son ouverture
        pb = controler(quiz, a.ref)
        n = len(quiz['questions'])
        if pb:
            erreurs += 1
            for p in pb:
                print(f'ERREUR {quiz["id"]} : {p}')
        else:
            print(f'{quiz["id"]} : en-tête (niveau, matière) identique, question 1 identique sans l\'ouverture, '
                  f'questions 2 à {n} identiques à l\'octet')
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main())
