#!/usr/bin/env python3
"""Les contrôles des règles des QCM, essayés à l'envers (règle R2 de la Critique T291) : chaque essai enfreint une
règle sous une forme précise ; le contrôle doit le refuser. Le QCM des arbres, lui, doit passer.

Usage, depuis la racine du dépôt :  python3 -I qcm/outils/essais_a_l_envers.py
Code de sortie : 0 si chaque essai est refusé (et le témoin accepté), 1 sinon.
Babash - NSI Tani Malandi · MIT (ce script).
"""
import copy
import json
import os
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import qcm_commun as C  # noqa: E402
import verifier_qcm as V  # noqa: E402

RATES = []


def qcu(qid, options, question='Où se place la clé 24 ?', **kw):
    d = {'id': qid, 'question': [question], 'options': [{'texte': t, 'juste': bool(j), 'feedback': '…'} for t, j in options]}
    d.update(kw)
    return d


def essai(nom, quiz, controle, refuse=True):
    V.ERREURS.clear()
    controle(quiz)
    ok = bool(V.ERREURS) == refuse
    print(f'{"ok " if ok else "RATÉ"}  {nom:72s} {"refusé" if V.ERREURS else "accepté"}')
    if not ok:
        RATES.append(nom)


F = V.verifier_forme_options
# Règle 1 : la bonne option n'est jamais l'option à part
essai('R1 : la seule « gauche » (ancienne Q13)', {'id': 't', 'questions': [qcu('a', [
    ('Enfant droit de 26', 0), ('Enfant droit de 22', 0), ('Enfant droit de 9', 0), ('Enfant gauche de 26', 1)])]}, F)
essai('R1 : la seule avec une virgule et un mot de plus', {'id': 't', 'questions': [qcu('a', [
    ('À droite de 26', 0), ('À droite de 9', 0), ('À gauche de 38', 0), ('À gauche de 26, en feuille', 1)])]}, F)
essai('R1 : la seule en code, parmi des phrases', {'id': 't', 'questions': [qcu('a', [
    ('On renvoie zéro', 0), ('Rien ne change', 0), ('La fonction boucle', 0), ('return a.valeur + g + d', 1)])]}, F)
essai('R1 : le seul dessin de 5 nœuds', {'id': 't', 'questions': [{'id': 'a', 'dessins': [
    {'spec': '4(2,6)'}, {'spec': '4(_,6(5,_))'}, {'spec': '4(2(1,_),_)'}, {'spec': '4(2(_,3),6(5,_))', 'juste': True}]}]}, F)
# Règle 2 : pas l'extrême dans une question « au plus »…
for mots in ('au plus', 'au maximum', 'dans le pire des cas', 'la hauteur minimale'):
    essai(f'R2 : « {mots} », bonne valeur extrême', {'id': 't', 'questions': [qcu('b', [
        ('8', 1), ('7', 0), ('4', 0), ('5', 0)], question=f'Combien de comparaisons, {mots} ?')]}, F)
# Règle 5 : deux fois la même forme
G = V.verifier_formes_arbres
essai('R5 : même forme, valeurs changées', {'id': 't', 'questions': [
    {'id': 'x', 'arbre': 'J(H(L,Q(_,U)),W(V,_))'}, {'id': 'y', 'arbre': 'T(O(L,U(_,S)),R(E,_))'}]}, G)
essai('R5 : même forme, une feuille écrite « L(_,_) »', {'id': 't', 'questions': [
    {'id': 'x', 'arbre': 'J(H(L,Q(_,U)),W(V,_))'}, {'id': 'y', 'arbre': 'T(O(L(_,_),U(_,S)),R(E,_))'}]}, G)
# Règle 4 : la fiche dit ce que contient le fichier
racine = os.path.dirname(os.path.dirname(ICI))
arbres = [q for q in C.lire_sources() if q['id'] == 'nsit-arbres-revision'][0]
corrige = os.path.join(C.RACINE_QCM, 'nsi-terminale', 'nsit-arbres-revision-corrige.html')
fiche = json.load(open(os.path.join(racine, 'donnees', 'ressources', 'qcm-nsit-arbres-revision.json'), encoding='utf-8'))
with tempfile.TemporaryDirectory() as d:
    for nom, avant, apres in (('R4 : « N questions sur M portent » faux', '13 questions sur 18 portent', '16 questions sur 18 portent'),
                              ('R4 : une durée fausse', 'Durée : 35 minutes', 'Durée : 50 minutes'),
                              ('R4 : un nombre de questions faux', '18 questions à importer', '20 questions à importer')):
        f = copy.deepcopy(fiche)
        for k in ('accroche', 'resume', 'presentation'):
            f[k] = f[k].replace(avant, apres)
        assert f != fiche, nom
        chemin = os.path.join(d, 'fiche.json')
        json.dump(f, open(chemin, 'w', encoding='utf-8'), ensure_ascii=False)
        essai(nom, arbres, lambda q: V.verifier_fiche_et_corrige(q, corrige, chemin))
essai('témoin : la vraie fiche', arbres, lambda q: V.verifier_fiche_et_corrige(q, corrige), refuse=False)

# T313 : l'ouverture de tous les QCM (règle de l'enseignant du 8/12), essayée sur un QCM de 2026-11 (les listes)
import xml.etree.ElementTree as ET  # noqa: E402
import construire_qcm as B  # noqa: E402
listes = [q for q in C.lire_sources() if q['id'] == 'nsi1-listes'][0]


def questions_du_xml(quiz, retouche=lambda x: x):
    x = retouche(B.construire_xml(quiz, B.positions_du_quiz(quiz)))
    return ET.fromstring(x).findall('question')[1:]


def sans(quiz, *cles):
    q = copy.deepcopy(quiz)
    for k in cles:
        q.pop(k, None)
    return q


def regle(quiz, **kw):
    q = copy.deepcopy(quiz)
    q['reglages'] = dict(q['reglages'], **kw)
    return q


def long(quiz):
    q = copy.deepcopy(quiz)
    q['ouverture']['revise'] = ' '.join(['mot'] * 40) + '.'
    return q


essai('T313 : QCM sans texte d\'ouverture', sans(listes, 'ouverture'), V.verifier_ouverture)
essai('T313 : ouverture en écran « description » (retiré par Pronote)', regle(listes, ouverture_forme='description'),
      V.verifier_ouverture)
essai('T313 : ouverture dans la seule consigne, pas en tête de la question 1', regle(listes, ouverture_forme='consigne'),
      V.verifier_ouverture)
essai('T313 : QCM sans bloc pour l\'enseignant·e', sans(listes, 'enseignant'), V.verifier_ouverture)
essai('T313 : nom sans « QCM Pronote : »', dict(listes, titre='NSI 1re · Les listes Python'), V.verifier_ouverture)
essai('T313 : ouverture absente du fichier (question 1 d\'avant)', listes,
      lambda q: V.verifier_ouverture_q1(q, questions_du_xml(q, lambda x: x.replace(B.ecran_ouverture(q, court=True) + '<hr>', ''))))
essai('T313 : ouverture après l\'objectif', listes,
      lambda q: V.verifier_ouverture_q1(q, questions_du_xml(q, lambda x: x.replace(
          B.ecran_ouverture(q, court=True) + '<hr>', '', 1).replace('</p><div style="background', '</p>' + B.ecran_ouverture(q, court=True) + '<hr><div style="background', 1))))
essai('T313 : ouverture de plus de 60 mots en tête de la question 1', long(listes),
      lambda q: V.verifier_ouverture_q1(q, questions_du_xml(q)))
essai('témoin : le QCM des listes', listes,
      lambda q: (V.verifier_ouverture(q), V.verifier_ouverture_q1(q, questions_du_xml(q))), refuse=False)
essai('témoin : le QCM des arbres', arbres,
      lambda q: (V.verifier_ouverture(q), V.verifier_ouverture_q1(q, questions_du_xml(q))), refuse=False)

# T317 (Critique T314) : 40 mots en tête de la question 1, 60 dans la consigne ; le bloc pour l'enseignant·e lu dans
# le fichier produit (B1 : trous à taper ou à listes ; I2 : « la difficulté monte » ; I3 : intitulés du référentiel)
def mots_en_plus(quiz, cle, n):
    q = copy.deepcopy(quiz)
    q['ouverture'][cle] = q['ouverture'][cle].rstrip('.') + ' ' + ' '.join(['mot'] * n) + '.'
    return q


essai('T317 : tête de la question 1 de plus de 40 mots (et moins de 60)', mots_en_plus(listes, 'revise', 8),
      lambda q: V.verifier_ouverture_q1(q, questions_du_xml(q)))
essai('T317 : consigne du devoir de plus de 60 mots (tête de 40 au plus)', mots_en_plus(listes, 'a_la_fin', 12),
      lambda q: V.verifier_ouverture_q1(q, questions_du_xml(q)))
# T375 : le QCM des bases condensé n'a plus de texte à trous ; la règle B1 s'essaie sur sa version complète de
# 21 questions (la même source, sans le réglage « questions_retirees »), qui a trois textes à trous à taper.
bases = json.load(open([q for q in C.lire_sources() if q['id'] == 'nsi1-bases-2-et-16'][0]['_chemin'], encoding='utf-8'))
bases['reglages']['questions_retirees'] = []
bases['reglages']['positions'] = ''   # les lettres tirées de l'identifiant, comme avant T375
C.appliquer_replis(bases)
C.appliquer_variante(bases)
assert len(bases['questions']) == 21
xml_bases = B.construire_xml(bases, B.positions_du_quiz(bases))
qs_bases = ET.fromstring(xml_bases).findall('question')[1:]
for nom, avant, apres in (
        ('T317 : trous à taper annoncés « à listes » (B1)', 'textes à trous à compléter au clavier', 'textes à trous à listes'),
        ('T317 : « et la difficulté monte » (I2)', "porte le texte d'ouverture.", "porte le texte d'ouverture, et la difficulté monte."),
        ('T317 : ligne du programme reformulée (I3)', "dans une base b", "en base b")):
    assert xml_bases.count(avant) >= 1, avant
    essai(nom, bases, lambda q, a=avant, b=apres: V.verifier_bloc_enseignant(q, xml_bases.replace(a, b, 1), qs_bases))
essai('T317 : trous à listes annoncés « à compléter au clavier » (B1)', listes,
      lambda q: V.verifier_bloc_enseignant(q, B.construire_xml(q, B.positions_du_quiz(q)).replace(
          '1 choix multiple)', '1 choix multiple, 1 texte à trous à compléter au clavier)'), questions_du_xml(q)))
essai('témoin : le bloc du QCM des bases', bases, lambda q: V.verifier_bloc_enseignant(q, xml_bases, qs_bases), refuse=False)
lc = [q for q in C.lire_sources() if q['id'] == 'nsi1-ligne-de-commande'][0]
essai('témoin : le bloc du QCM de la ligne de commande (trous à listes)', lc,
      lambda q: V.verifier_bloc_enseignant(q, B.construire_xml(q, B.positions_du_quiz(q)), questions_du_xml(q)), refuse=False)

# T375 : le QCM des bases condensé ; son bloc, et son script de calcul essayé à l'envers (QCM-8)
bases_c = [q for q in C.lire_sources() if q['id'] == 'nsi1-bases-2-et-16'][0]
essai('témoin : le bloc du QCM des bases condensé', bases_c,
      lambda q: V.verifier_bloc_enseignant(q, B.construire_xml(q, B.positions_du_quiz(q)), questions_du_xml(q)), refuse=False)
script_bases = os.path.join(racine, 'qcm', 'sources', 'nsi-premiere', 'nsi1-bases-2-et-16-calculs.py')
texte_bases = open(bases_c['_chemin'], encoding='utf-8').read()


def calcul_bases(avant, apres):
    """(code, sortie) du script de calcul sur la source modifiée. Le texte visé est souvent écrit deux fois (dans une
    question, puis dans « changements_… ») : le remplacement doit tomber dans les questions gardées (Gardien T395)."""
    assert texte_bases.count(avant) >= 1, avant
    if avant != apres:
        a, b = json.loads(texte_bases), json.loads(texte_bases.replace(avant, apres, 1))
        touchees = [x['id'] for x, y in zip(a['questions'], b['questions']) if x != y]
        assert len(touchees) == 1 and touchees[0] not in a['reglages']['questions_retirees'], (touchees, avant)
        assert all(a[k] == b[k] for k in a if k != 'questions'), avant
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, 's.json')
        open(chemin, 'w', encoding='utf-8').write(texte_bases.replace(avant, apres, 1))
        r = subprocess.run([sys.executable, '-I', script_bases, '--source', chemin], capture_output=True, text=True)
        return r.returncode, r.stdout


for nom, avant, apres in (
        ('T375 : un nombre faux dans un retour (2817)', '2816 + 160 + 12 = 2988', '2817 + 160 + 12 = 2988'),
        ('T375 : un nombre non calculé ajouté à un retour', 'quel est le poids de 6 ?', 'quel est le poids de 6 (il vaut 7) ?'),
        ('T375 : le retour d\'une option fausse donne la bonne réponse', '"feedback": "Pour 3243,',
         '"feedback": "Le bon résultat est 2988. Pour 3243,'),
        ('T375 : une bonne option fausse', '"texte": "(0, 56, 1B)"', '"texte": "(0, 57, 1B)"'),
        ('T375 : une option fausse qui n\'est plus l\'erreur programmée', '"texte": "(0, 134, 39)"', '"texte": "(0, 134, 38)"'),
        ('T379 : un objectif qui donne la réponse (N6, q10)', '"objectif": "Savoir combien de bits il faut pour écrire un chiffre hexadécimal."',
         '"objectif": "Savoir qu\'un chiffre hexadécimal s\'écrit sur 4 bits."'),
        ('T379 : un objectif qui isole la bonne option (N6, q12)', '"objectif": "Compter en base 16."',
         '"objectif": "Compter en base 16 avec une retenue."'),
        ('T379 : un retour qui désigne la case (q15, deux composantes justes)', 'Le rouge (0) est juste. Mais 134',
         'Le rouge (0) et le bleu (1B) sont justes. Mais 134'),
        ('T379 : un retour qui désigne la case (q07, « proche »)', '"feedback": "Pour 3243,',
         '"feedback": "3243 est proche. Pour 3243,'),
        ('T379 : l\'ancienne option 9F1, qui n\'est pas l\'erreur programmée', '"texte": "AF"', '"texte": "9F1"'),
        # T383 (Gardien T381, suites 1 et 10) : les formes acceptées à tort par le script de T379, et l'ancien retour de 910
        ('T383 : l\'ancien retour de « 910 » (dit ce qui est juste, fin du raisonnement)',
         '"feedback": "910 a un chiffre de trop : comme 9F, le nombre suivant s\'écrit avec deux chiffres. Pense à la base 10 : '
         '19 + 1 s\'écrit-il 110 ? Fais le même raisonnement en base 16."',
         '"feedback": "F + 1 donne bien « 10 », mais le 1 est une retenue : il s\'ajoute au 9, il ne s\'écrit pas à part."'),
        ('T383 : « 9 + 1 = A » ajouté au retour de 9G (un calcul du retour juste)', 'comment s\'écrit 29 + 1 ?"',
         'comment s\'écrit 29 + 1 ? Ici, 9 + 1 = A."'),
        ('T383 : « a0 » en minuscules dans un retour faux (q12)', 'Fais le même raisonnement en base 16."',
         'Fais le même raisonnement en base 16 : a0."'),
        ('T383 : « C\'est la base 16. » dans le retour de « Base 8 » (majuscules)', '"feedback": "La base 8 a les chiffres 0 à 7',
         '"feedback": "C\'est la base 16. La base 8 a les chiffres 0 à 7'),
        ('T383 : « Le bleu est faux aussi. », phrase non déclarée (q15)', 'Le rouge (0) est juste. Mais 39',
         'Le rouge (0) est juste. Le bleu est faux aussi. Mais 39'),
        ('T383 : l\'ancienne option 128, qui n\'est pas l\'erreur programmée', '"texte": "65 536"', '"texte": "128"'),
        ('T383 : une ancienne option de q07 (8829), qui ne vient d\'aucune erreur', '"texte": "3243"', '"texte": "8829"'),
        # T388 (Critique T385, I1) : la forme du Gardien T381 encore acceptée, puis les formes 2 à 4 de la Critique T385
        # (la bonne réponse sans le reste de l'option ; une égalité réduite à ses deux membres ; un segment sans « = »)
        ('T388 : « ce sont les puissances de 16 » dans un retour faux de q11 (Gardien T381)',
         'En base 16, combien vaut 10 ? Et 100 ?"', 'En base 16, ce sont les puissances de 16."'),
        ('T388 : « Ce sont les puissances de 16. » dans le retour des puissances de 10',
         'Et en base 16, combien de fois ?"', 'Et en base 16, combien de fois ? Ce sont les puissances de 16."'),
        ('T388 : « Ici, F + 1 = 10. » dans le retour de 9G (égalité sans « en base 16 »)',
         'comment s\'écrit 29 + 1 ?"', 'comment s\'écrit 29 + 1 ? Ici, F + 1 = 10."'),
        ('T388 : « F+1=10 », la même égalité sans espaces, dans le retour de 9G',
         'comment s\'écrit 29 + 1 ?"', 'comment s\'écrit 29 + 1 ? Ici, F+1=10."'),
        ('T388 : « Ici, F + 1 = 10 : le 1 est une retenue, il s\'ajoute au 9. » (retour de 910)',
         'Fais le même raisonnement en base 16."',
         'Fais le même raisonnement en base 16. Ici, F + 1 = 10 : le 1 est une retenue, il s\'ajoute au 9."'),
        ('T388 : « On écrit 0 et on retient 1. », segment sans « = » (retour de 910)',
         'Fais le même raisonnement en base 16."', 'Fais le même raisonnement en base 16. On écrit 0 et on retient 1."'),
        ('T388 : « un octet » dans le retour de 65 536 (le mot qui distingue 256)',
         'Et deux chiffres ensemble ?"', 'Et deux chiffres ensemble ? Pense à un octet."'),
        ('T388 : « 16 × 16 = 256 » écrit « 16×16=256 » dans le retour de 32',
         'combien de paires cela fait-il ?"', 'combien de paires cela fait-il ? 16×16=256."')):
    r = calcul_bases(avant, apres)[0]
    print(f'{"ok " if r else "RATÉ"}  {nom:72s} {"refusé" if r else "accepté"}')
    if not r:
        RATES.append(nom)
r = calcul_bases('"', '"')[0]
print(f'{"ok " if r == 0 else "RATÉ"}  {"témoin : la source des bases":72s} {"refusé" if r else "accepté"}')
if r:
    RATES.append('témoin des bases')

# T468 (Gardien T395) : les six formes acceptées à tort le 21/12 (un membre d'égalité seul, la valeur décimale d'une
# réponse hexadécimale, un nombre en lettres), puis leurs voisines. Chaque essai ajoute une phrase à la fin d'un retour
# faux et doit être refusé POUR LA RAISON VISÉE (un message du contrôle par la valeur) ; les derniers doivent passer.
FINS = {'AF': 'que donne F + 1 en base 16 ?"', '9G': 'comment s\'écrit 29 + 1 ?"', '3243': 'celui de gauche ou celui de droite ?"',
        '111012': 'Quel est le poids de chaque rang en base 16 ?"', '1212': 'à chaque rang vers la gauche ?"',
        '16': 'faut-il additionner ou multiplier ?"', '32': 'combien de paires cela fait-il ?"',
        '65 536': 'Et deux chiffres ensemble ?"', '3937': 'quel est le poids de 6 ? de 1 ? de F ?"',
        '(0, 134, 39)': 'en décimal : combien de fois 16, et quel reste ?"', 'base 8': 'En base 16, combien vaut 10 ? Et 100 ?"'}
for option, ajout, raison in (
        ('AF', 'Le résultat vaut 160.', 'écrit 160'), ('3243', 'Commence par 11 × 256.', 'écrit « 11 × 256 »'),
        ('65 536', 'Calcule 16 × 16.', 'écrit « 16 × 16 »'), ('16', 'Calcule 16².', 'écrit « 16² »'),
        ('111012', 'Calcule 2816 + 160 + 12.', 'écrit « 2816 + 160 + 12 »'),
        ('32', 'Il y en a deux cent cinquante-six.', 'écrit 256 en lettres'),
        # les voisines : l'ordre des facteurs, un autre signe, un morceau, une étape seule, une autre base
        ('3243', 'Commence par 256 × 11.', 'écrit « 256 × 11 »'), ('1212', 'Commence par B × 16².', 'écrit « B × 16² »'),
        ('16', 'Calcule 16*16.', 'écrit « 16 × 16 »'), ('16', 'Calcule 16x16.', 'écrit « 16 × 16 »'),
        ('32', 'Fais 16 fois 16.', 'écrit « 16 × 16 »'), ('32', 'Fais 16 multiplié par 16.', 'écrit « 16 × 16 »'),
        ('65 536', 'Pense à 2⁸.', 'écrit « 2⁸ »'), ('65 536', 'Pense à 2**8.', 'écrit « 2⁸ »'),
        ('1212', 'Ajoute 160 + 12.', 'écrit « 160 + 12 »'), ('111012', 'Le premier produit vaut 2816.', 'écrit 2816'),
        ('9G', 'Après 159 vient 159 + 1.', 'écrit « 159 + 1 »'), ('9G', 'En binaire : 10100000.', 'écrit « 10100000 »'),
        ('AF', 'Et F + 1, c\'est la suite.', 'écrit « F + 1 »'), ('3937', 'Le premier produit vaut 3840.', 'écrit 3840'),
        ('(0, 134, 39)', 'Pense à 5 × 16 + 6.', 'écrit « 5 × 16 + 6 »'), ('base 8', 'Pense à 16².', 'écrit « 16² »'),
        # des phrases sans défaut, qui doivent passer
        ('16', 'Fais un tableau de 16 lignes.', None), ('65 536', 'On a 16 + 16 = 32.', None),
        ('1212', 'En base 10, 10 × 10 = 100.', None), ('AF', 'En base 10, 9 + 10 = 19.', None)):
    r, sortie = calcul_bases(FINS[option], FINS[option][:-1] + ' ' + ajout + '"')
    ok = any(raison in l for l in sortie.splitlines()) if raison else r == 0
    nom = f'T468 : « {ajout} » (retour de {option})'
    print(f'{"ok " if ok else "RATÉ"}  {nom:72s} {"refusé" if r else "accepté"}')
    if not ok:
        RATES.append(nom)

# Règles 3 et R1 : le script de calcul du QCM des arbres
script = os.path.join(racine, 'qcm', 'sources', 'nsi-terminale', 'nsit-arbres-revision-calculs.py')
source = json.load(open(arbres['_chemin'], encoding='utf-8'))


def avec(source_modifiee):
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, 's.json')
        json.dump(source_modifiee, open(chemin, 'w', encoding='utf-8'), ensure_ascii=False)
        return subprocess.run([sys.executable, '-I', script, '--source', chemin], capture_output=True, text=True).returncode


def change(qid, valeur, texte, garder_marque=False):
    s = copy.deepcopy(source)
    q = [x for x in s['questions'] if x['id'] == qid][0]
    for o in q.get('options', []) + q.get('valeurs_fausses', []):
        if str(o.get('texte', o.get('valeur'))) == str(valeur):
            o['feedback'] = texte
            if not garder_marque:
                o.pop('retour_toutes_causes', None)
    return s


for nom, s in (('R3 : un côté faux dans un retour (« à droite de 75 »)',
                change('q16', 4, "Ton chemin est juste. Mais 72 est absente : arrivée sur 80, que fait la recherche ?")),
               ('R3 : une taille fausse (« 5, c\'est la taille »)', change('q02', 6, "5, c'est la taille : le nombre de tous les nœuds.")),
               ('R1 : « bien comptés » pour une valeur à deux causes (Q1, 3)',
                change('q01', 3, "Tu as presque tout compté : il manque un seul nœud. Les nœuds sous H sont bien comptés.")),
               ('R1 : « ton chemin est le bon » pour une valeur à trois causes (Q8, 3)',
                change('q08', 3, "Ton chemin est le bon, et 3 est juste avec la convention du cours ; 7, c'est la taille ?")),
               ('R1 : « Tu comptes bien un appel par nœud visité » (Q16, 4 : six causes)',
                change('q16', 4, "Tu comptes bien un appel par nœud visité. Mais 72 est absente : arrivée sur 75, la recherche "
                                 "s'arrête-t-elle, ou fait-elle encore un appel ? Relis le premier test de la fonction.")),
               ('R1 : texte changé sous une marque gardée (Q8, 3 : l\'empreinte ne correspond plus)',
                change('q08', 3, "Ton chemin est le bon : 3 est juste avec la convention du cours. Mais ce sujet donne 1 à un nœud "
                                 "seul : que compte-t-il ?", garder_marque=True))):
    r = avec(s)
    ok = r != 0
    print(f'{"ok " if ok else "RATÉ"}  {nom:72s} {"refusé" if r else "accepté"}')
    if not ok:
        RATES.append(nom)
r = avec(source)
print(f'{"ok " if r == 0 else "RATÉ"}  {"témoin : la vraie source":72s} {"refusé" if r else "accepté"}')
if r:
    RATES.append('témoin')

print(f'\n{len(RATES)} essai(s) raté(s)' + (' : ' + ' ; '.join(RATES) if RATES else ''))
sys.exit(1 if RATES else 0)
