#!/usr/bin/env python3
"""Prouve que les 17 QCM n'ont changé que par les consignes au tutoiement et la mention de notation (T342).

Compare chaque fichier XML de qcm/ à sa version d'une référence Git (par défaut origin/main) :
- les 19 questions de CONSIGNES : seule la consigne passe de l'infinitif à l'impératif au tutoiement
  (« Compléter… » → « Complète… ») ; le reste de la question est identique à l'octet ;
- le commentaire en tête du fichier : seul le barème des 4 QCM de BAREMES reçoit sa mention
  « (notation … : à essayer dans Pronote) » (règle QCM-11) ;
- tout le reste des 17 fichiers est identique à l'octet (en-tête, nom, autres questions, ordre, nombre).
Le contrôle applique les changements déclarés au fichier de la référence et exige l'égalité à l'octet
avec le fichier produit : un changement non déclaré, ou déclaré mais absent, est une erreur.

Usage : python3 -I qcm/outils/controler_tutoiement.py [--ref origin/main] [--liste]
Code de sortie 1 au moindre écart. Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import argparse
import html
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcm_commun as C  # noqa: E402

# (QCM, numéro de la question, consigne avant, consigne après) : la seule modification du texte des questions
CONSIGNES = [
    ('nsi1-bases-2-et-16', 1, 'Associer chaque numération à sa base.', 'Associe chaque numération à sa base.'),
    ('nsi1-bases-2-et-16', 2, 'Cocher toutes les bonnes réponses.', 'Coche toutes les bonnes réponses.'),
    ('nsi1-bases-2-et-16', 3, 'Cocher toutes les bonnes réponses.', 'Coche toutes les bonnes réponses.'),
    ('nsi1-bases-2-et-16', 9, 'Écrire en binaire le nombre hexadécimal A340. Écrire seulement des 0 et des 1',
     'Écris en binaire le nombre hexadécimal A340. Écris seulement des 0 et des 1'),
    ('nsi1-bases-2-et-16', 10, 'Répondre par un nombre.', 'Réponds par un nombre.'),
    ('nsi1-bases-2-et-16', 13, 'Cocher toutes les bonnes réponses.', 'Coche toutes les bonnes réponses.'),
    ('nsi1-bases-2-et-16', 16, 'Compléter les cases.', 'Complète les cases.'),
    ('nsi1-bases-2-et-16', 17, 'Associer chaque ligne à son numéro', 'Associe chaque ligne à son numéro'),
    ('nsi1-bases-2-et-16', 18, 'Écrire les trois nombres séparés par des virgules',
     'Écris les trois nombres séparés par des virgules'),
    ('nsi1-bases-2-et-16', 19, 'Écrire le nombre avec des chiffres, sans espace.',
     'Écris le nombre avec des chiffres, sans espace.'),
    ('nsi1-bases-2-et-16', 20, 'Compléter les divisions, puis le résultat.', 'Complète les divisions, puis le résultat.'),
    ('nsi1-bases-2-et-16', 21, "Compléter l'écriture de FAC03", "Complète l'écriture de FAC03"),
    ('nsi1-ligne-de-commande', 14, 'Associer chaque droit à sa valeur.', 'Associe chaque droit à sa valeur.'),
    ('nsi1-ligne-de-commande', 18, 'Compléter la ligne de commande, élément par élément.',
     'Complète la ligne de commande, élément par élément.'),
    ('nsi1-ligne-de-commande', 19, 'Compléter la ligne de commande, élément par élément.',
     'Complète la ligne de commande, élément par élément.'),
    ('nsi1-ligne-de-commande', 20, 'Compléter la ligne de commande.', 'Complète la ligne de commande.'),
    ('nsi1-types-expressions', 9, 'Répondre par un nombre.', 'Réponds par un nombre.'),
    ('nsi1-types-expressions', 12, "Associer chaque opérateur à ce qu'il calcule.",
     "Associe chaque opérateur à ce qu'il calcule."),
    ('nsi1-listes', 10, 'Cocher toutes les bonnes réponses.', 'Coche toutes les bonnes réponses.'),
]

# (QCM, barème avant, barème après) : dans le commentaire en tête du fichier (bloc pour l'enseignant·e)
BAREMES = [
    ('nsi1-bases-2-et-16', '1 point par question, 21 points ;',
     '1 point par question, 21 points (notation des textes à trous et des associations : à essayer dans Pronote) ;'),
    ('nsi1-ligne-de-commande', '1 point par question, 20 points.',
     "1 point par question, 20 points (notation des textes à trous et de l'association : à essayer dans Pronote)."),
    ('nsi1-types-expressions', '1 point par question, 20 points.',
     "1 point par question, 20 points (notation de l'association : à essayer dans Pronote)."),
    ('nsit-arbres-revision', '1 point par question, 18 points ;',
     "1 point par question, 18 points (notation de l'association et du texte à trous : à essayer dans Pronote) ;"),
]

VERBES = {'Associer': 'Associe', 'Cocher': 'Coche', 'Écrire': 'Écris', 'Répondre': 'Réponds', 'Compléter': 'Complète'}


def blocs(xml):
    morceaux = re.split(r'(?=\t<question type=")', xml)
    return morceaux[0] + morceaux[1], morceaux[2:]


def remplacer_une_fois(texte, avant, apres, ou):
    n = texte.count(avant)
    if n != 1:
        raise ValueError(f'{ou} : « {avant} » trouvé {n} fois dans la référence (1 attendue)')
    return texte.replace(avant, apres)


def controler(quiz, ref):
    qid = quiz['id']
    chemin = f'qcm/{quiz["niveau"]}/{qid}.xml'
    r = subprocess.run(['git', 'show', f'{ref}:{chemin}'], capture_output=True, text=True,
                       cwd=os.path.join(C.RACINE_QCM, '..'))
    if r.returncode:
        return [f'{chemin} absent de {ref}']
    with open(os.path.join(C.RACINE_QCM, quiz['niveau'], qid + '.xml'), encoding='utf-8') as f:
        apres = f.read()
    ea, qa = blocs(r.stdout)
    eb, qb = blocs(apres)
    pb = []
    try:
        for i, a, b in BAREMES:
            if i == qid:
                ea = remplacer_une_fois(ea, a, b, 'en-tête')
        for i, n, a, b in CONSIGNES:
            if i == qid:
                qa[n - 1] = remplacer_une_fois(qa[n - 1], html.escape(a, quote=False), html.escape(b, quote=False),
                                               f'question {n}')
    except (ValueError, IndexError) as e:
        return [str(e)]
    if ea != eb:
        pb.append('en-tête : autre chose que le barème déclaré a changé')
    if len(qa) != len(qb):
        return pb + [f'{len(qa)} questions avant, {len(qb)} après']
    for n, (x, y) in enumerate(zip(qa, qb), 1):
        if x != y:
            pb.append(f'question {n} : autre chose que la consigne déclarée a changé')
    return pb


def verifier_table():
    """Chaque ligne déclarée ne change que des verbes de VERBES, de l'infinitif à l'impératif."""
    pb = []
    for i, n, a, b in CONSIGNES:
        if re.sub(r'\b(' + '|'.join(VERBES) + r')\b', lambda m: VERBES[m.group(1)], a) != b:
            pb.append(f'{i} question {n} : la ligne déclarée change autre chose qu\'un verbe')
    return pb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('--liste', action='store_true', help='affiche les 19 consignes avant → après')
    a = ap.parse_args()
    if a.liste:
        for i, n, x, y in CONSIGNES:
            print(f'{i} Q{n} : {x} → {y}')
    pb = verifier_table()
    for p in pb:
        print('ERREUR', p)
    erreurs = len(pb)
    for quiz in C.lire_sources():
        p = controler(quiz, a.ref)
        n = sum(1 for c in CONSIGNES if c[0] == quiz['id'])
        if p:
            erreurs += 1
            for x in p:
                print(f'ERREUR {quiz["id"]} : {x}')
        else:
            print(f'{quiz["id"]} : identique à {a.ref} à l\'octet, hors {n} consigne(s) au tutoiement'
                  + (' et la mention de notation du barème' if any(b[0] == quiz['id'] for b in BAREMES) else ''))
    print(f'{len(CONSIGNES)} consignes déclarées ; {erreurs} erreur(s)')
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main())
