#!/usr/bin/env python3
"""Calcule la durée d'un QCM Pronote, question par question (T313).

Méthode du QCM des arbres (note de cadrage T282, décision de l'enseignant du 8/12 : « mes élèves sont 1,5 fois
plus lents ») : le temps d'un·e élève moyen·ne pour chaque question, lecture comprise, selon sa nature ; puis
× 1,5 ; puis 15 secondes par question pour lire le retour ; puis 30 secondes pour le texte d'ouverture ; arrondi
aux 5 minutes supérieures.

Le temps d'une question (en minutes) est un barème écrit une fois pour toutes, et non une estimation à la main :
- lecture : les mots de l'objectif, de l'énoncé, de la question et des options, à 130 mots par minute (lecture
  d'un·e élève moyen·ne ; le × 1,5 la ramène à 87 mots par minute) ;
- code et console : 0,04 minute par ligne lue (on suit le code ligne à ligne) ;
- réflexion, selon le type : choix unique 0,3 ; choix multiple 0,5 ; nombre à saisir 0,5 ; réponse courte 0,4 ;
  association 0,15 par paire ; texte à trous 0,25 par trou ; un arbre dessiné 0,2 (option dessinée : 0,1) ;
- calcul (T317, après la Critique T314) : 0,25 minute par étape de calcul que l'élève fait au brouillon, pour une
  question à calcul en plusieurs étapes. Le nombre d'étapes est écrit dans la source (champ « calcul » de la
  question) : une étape = un produit, une division, une somme ou une conversion d'un chiffre, ou un état à noter
  dans une trace longue. Une question de souvenir ou de lecture n'en a pas. Sans ce terme, « 0xBAC en décimal »
  recevait moins de temps que « Que signifient les lettres RVB ? ». Le QCM des arbres n'a pas de champ « calcul » :
  son barème a été calé question par question (T282), ses 35 minutes ne changent pas.
Calé sur le QCM des arbres : ce barème donne 17,8 minutes pour ses 18 questions, contre 17,6 dans la note de
cadrage (table question par question de T282, moins les deux questions retirées), soit 35 minutes annoncées.

Usage : python3 -I qcm/outils/duree_qcm.py            # le tableau des 17 QCM
        python3 -I qcm/outils/duree_qcm.py --detail ID # le détail question par question

Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcm_commun as C  # noqa: E402

MOTS_PAR_MINUTE = 130
PAR_LIGNE_DE_CODE = 0.04
REFLEXION = {'qcu': 0.3, 'qcm': 0.5, 'numerique': 0.5, 'reponse_courte': 0.4}
PAR_PAIRE = 0.15
PAR_TROU = 0.25
PAR_ARBRE = 0.2
PAR_OPTION_DESSINEE = 0.1
PAR_ETAPE_DE_CALCUL = 0.25  # T317 : 15 s par étape de calcul (champ « calcul » de la question)
LENTEUR = 1.5            # décision de l'enseignant (8/12)
RETOUR = 0.25            # 15 s par question pour lire le retour
OUVERTURE = 0.5


def nb_mots(t):
    return len([m for m in re.split(r'\s+', C.texte_brut(t)) if re.search(r'\w', m)])


def minutes_question(q):
    t = q.get('type', 'qcu')
    textes = [q.get('objectif', '')] + q.get('enonce', []) + q.get('question', [])
    textes += [o.get('texte', '') for o in q.get('options', []) if not o.get('spec')]
    textes += [g + ' ' + d for g, d in q.get('paires', [])]
    textes += [re.sub(r'\[\[(.+?)\]\]', lambda m: m.group(1).replace('|', ' '), l) for l in q.get('lignes', [])]
    lecture = sum(nb_mots(x) for x in textes) / MOTS_PAR_MINUTE
    code = PAR_LIGNE_DE_CODE * (len(q.get('code', [])) + len(q.get('console', [])))
    if t == 'appariement':
        reflexion = PAR_PAIRE * len(q['paires'])
    elif t == 'trous':
        reflexion = PAR_TROU * sum(len(re.findall(r'\[\[', l)) for l in q['lignes'])
    else:
        reflexion = REFLEXION[t]
    dessins = (PAR_ARBRE if q.get('arbre') else 0) + PAR_OPTION_DESSINEE * sum(
        1 for o in q.get('options', []) if o.get('spec'))
    calcul = PAR_ETAPE_DE_CALCUL * q.get('calcul', 0)
    return lecture + code + reflexion + dessins + calcul


def duree(quiz):
    """(base en minutes, total annoncé en minutes, détail par question)."""
    detail = [(q['id'], minutes_question(q)) for q in quiz['questions']]
    base = sum(m for _, m in detail)
    total = base * LENTEUR + RETOUR * len(detail) + OUVERTURE
    return base, 5 * math.ceil(total / 5), detail


def main():
    tous = C.lire_sources()
    if len(sys.argv) > 2 and sys.argv[1] == '--detail':
        quiz = next(q for q in tous if q['id'] == sys.argv[2])
        base, annonce, detail = duree(quiz)
        for qid, m in detail:
            print(f'{qid} : {m:.2f} min, × 1,5 : {m * LENTEUR:.2f}')
        print(f'base {base:.1f} min ; × 1,5 = {base * LENTEUR:.1f} ; + retours {RETOUR * len(detail):.1f} ; '
              f'+ ouverture {OUVERTURE} ; annoncé : {annonce} minutes')
        return
    for quiz in tous:
        base, annonce, detail = duree(quiz)
        dit = quiz.get('ouverture', {}).get('duree_minutes')
        print(f'{quiz["id"]:36} {len(detail):2} questions, base {base:5.1f} min, calcul '
              f'{base * LENTEUR + RETOUR * len(detail) + OUVERTURE:5.1f} -> {annonce} min'
              + (f' (source : {dit})' if dit else ''))


if __name__ == '__main__':
    main()
