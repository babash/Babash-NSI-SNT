#!/usr/bin/env python3
"""Construit les réponses acceptées de la question 12 (la descente de l'humain et du maki) et les range dans la page.

Usage, depuis la racine du dépôt :
  python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/descentes.py

Un nœud se nomme par son caractère (le dessin) ou par son groupe (Python et la légende) : toute combinaison est
acceptée, nœud par nœud ; la racine peut aussi s'appeler « la racine » ; le dernier nœud peut s'écrire « caractère
(groupe) » ou « groupe (caractère) ». Le moteur compare des listes de mots (data-comparer="liste") : les parenthèses
et les virgules ne comptent pas. Babash - NSI Tani Malandi · MIT.
"""
import itertools
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(ICI, '..', 'index.html')
# la descente de l'humain et du maki, de la racine au résultat : (groupe, caractère)
DESCENTE = [('Vertébrés', 'vertèbres'), ('Ostéichthyens', 'os'), ('Tétrapodes', '4 membres'),
            ('Amniotes', 'amnios'), ('Mammifères', 'mamelles'), ('Primates', 'ongles plats')]


def noms(k, groupe, carac, dernier):
    n = [groupe, carac]
    if k == 0:
        n += ['racine', 'la racine']
    if dernier:
        n += [f'{carac} ({groupe})', f'{groupe} ({carac})']
    return n


def toutes(descente):
    choix = [noms(k, g, c, k == len(descente) - 1) for k, (g, c) in enumerate(descente)]
    return [' '.join(x) for x in itertools.product(*choix)]


def principal():
    justes = toutes(DESCENTE)
    # le premier élément reste l'écriture en groupes (celle que calcule reponses.py)
    justes.remove(' '.join(g for g, _ in DESCENTE))
    justes.insert(0, ' '.join(g for g, _ in DESCENTE))
    arret_tot = [' '.join(x) for x in itertools.product(*[noms(k, g, c, False) for k, (g, c) in enumerate(DESCENTE[:5])])]
    with open(PAGE, encoding='utf-8') as f:
        s = f.read()
    s, n1 = re.subn(r'(<section class="td-q" data-type="courte" id="q12" data-comparer="liste" data-reponse=")[^"]*(")',
                    lambda m: m.group(1) + '|'.join(justes) + m.group(2), s)
    s, n2 = re.subn(r'(<p class="td-retour" data-si=")[^"]*(">Au nœud)', lambda m: m.group(1) + '|'.join(arret_tot) + m.group(2), s)
    assert n1 == 1 and n2 == 1, (n1, n2)
    with open(PAGE, 'w', encoding='utf-8') as f:
        f.write(s)
    print(f'question 12 : {len(justes)} réponses acceptées ; retour « arrêt trop tôt » : {len(arret_tot)} écritures')


if __name__ == '__main__':
    principal()
