#!/usr/bin/env python3
"""Essai 21 : les retours d'une association, et l'explication générale (T287, I1 et I13 ; 8/12/2026).

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/arbres-association/construire_essai_21.py
Trois fichiers, un par chose essayée, à la forme des QCM publiés pour tout le reste :
  - essai-21a : une association avec correctfeedback, partiallycorrectfeedback, incorrectfeedback (forme Moodle) ;
  - essai-21b : une association avec generalfeedback (explication générale, montrée après la réponse) ;
  - essai-21c : un choix multiple avec generalfeedback (ce que voit l'élève qui a oublié une case).
Moodle n'a pas de retour par paire dans une association : il n'est pas essayé. Babash - NSI Tani Malandi · MIT.
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ICI)), 'outils'))
sys.path.insert(0, os.path.join(os.path.dirname(ICI), 'arbres'))
import construire_essais as E  # noqa: E402

E.ICI = ICI
ENONCE = E.corps('Reconnaître les parcours d\'un arbre.', 'On construit `a = Noeud(2, Noeud(1), Noeud(3))`.',
                 'Associe chaque suite au parcours qui la donne.')
PAIRES = sum(([f'\t\t<subquestion>', f'\t\t\t<text>{E.cdata(g)}</text>', '\t\t\t<answer>',
               f'\t\t\t\t<text>{E.cdata(d)}</text>', '\t\t\t</answer>', '\t\t</subquestion>']
              for g, d in (('1 3 2', 'suffixe'), ('2 1 3', 'préfixe'), ('1 2 3', 'infixe'))), [])


def bloc(balise, texte):
    return [f'\t\t<{balise} format="html">', f'\t\t\t<text>{E.cdata(texte)}</text>', f'\t\t</{balise}>']


def general(texte):
    return bloc('generalfeedback', f'<p>{texte}</p>')


sorties = []
sorties.append(E.fichier('21a', 'retours d\'une association', [E.question(
    'matching', '[Essai] Association : retours tout juste, en partie, tout faux', ENONCE,
    fin=PAIRES + ['\t\t<shuffleanswers>true</shuffleanswers>']
    + bloc('correctfeedback', '<p>Retour « tout juste » : les trois sont justes.</p>')
    + bloc('partiallycorrectfeedback', '<p>Retour « en partie juste » : où est la racine 2 dans chaque suite ?</p>')
    + bloc('incorrectfeedback', '<p>Retour « tout faux » : repère d\'abord la racine 2 dans chaque suite.</p>'))]))
q = E.question('matching', '[Essai] Association : explication générale', ENONCE,
               fin=PAIRES + ['\t\t<shuffleanswers>true</shuffleanswers>'])
q[q.index('\t\t<externallink/>'):q.index('\t\t<externallink/>')] = general(
    'Explication générale : la place de la racine 2 dit le parcours (début, milieu, fin).')
sorties.append(E.fichier('21b', 'explication générale d\'une association', [q]))
q = E.question('multichoice', '[Essai] Choix multiple : explication générale',
               E.corps('Repérer les feuilles d\'un arbre binaire.', 'On construit `a = Noeud(5, Noeud(3, None, Noeud(4)), Noeud(8))`.',
                       'Quels nœuds sont des feuilles ? Plusieurs réponses possibles. Coche toutes les bonnes réponses, et seulement elles.'),
               [E.reponse(0, '5', 'C\'est la racine : elle a deux enfants.'), E.reponse(0, '3', '3 a un enfant, 4.'),
                E.reponse(50, '4', 'Oui : 4 n\'a aucun enfant.'), E.reponse(50, '8', 'Oui : 8 n\'a aucun enfant.')],
               entete=['\t\t<single>false</single>', '\t\t<shuffleanswers>false</shuffleanswers>'])
q[q.index('\t\t<externallink/>'):q.index('\t\t<externallink/>')] = general(
    'Explication générale : une feuille n\'a aucun enfant ; elle peut être à n\'importe quelle profondeur.')
sorties.append(E.fichier('21c', 'explication générale d\'un choix multiple', [q]))
for s in sorties:
    print(s, os.path.getsize(s))
