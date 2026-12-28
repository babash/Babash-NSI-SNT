#!/usr/bin/env python3
"""Script de calcul du QCM « Bases 2 et 16 », version condensée (T375, 15/12/2026 ; corrigée en T379).

T383 (21/12, suites du Gardien T381) : retours de « 910 » et « 9G » réécrits ; options de q14 et q07 tirées d'erreurs
programmées (65 536 ; 3243, 111012, 1212) ; chaque phrase d'un retour qui renseigne sur la bonne option est déclarée
à ne_designe_pas, et la recherche de la bonne réponse dans un retour faux ignore les majuscules.
T388 (21/12, Critique T385, I1) : un retour faux est aussi refusé s'il contient une forme courte de la bonne réponse
(FORMES_JUSTES, sans tenir compte des majuscules ni du reste de l'option : « ce sont les puissances de 16 »), un segment
du retour juste, avec ou sans « = » (« on écrit 0 et on retient 1 »), ou une égalité du retour juste réduite à ses deux
membres (« F + 1 = 10 », sans « en base 16 »).
T468 (28/12, Gardien T395) : un retour faux est aussi refusé d'après la VALEUR de ce qu'il écrit : un calcul qui donne la
bonne réponse ou une étape du calcul juste (« 16 × 16 », « 16² », « 256 × 11 », « 2816 + 160 + 12 », « 16 fois 16 »), ou
un nombre seul qui vaut la bonne réponse ou une étape, en chiffres (« 160 » pour A0) ou en lettres.

Pour chacune des 12 questions gardées, recalcule par exécution :
- la bonne réponse, et la valeur de chaque option fausse quand elle vient d'une erreur programmée ;
- chaque nombre écrit dans un énoncé, une option ou un retour (AFFIRMATIONS : le fragment de texte, mot pour mot,
  et le calcul qui le prouve) ;
puis vérifie que chaque nombre écrit dans les retours et les options est couvert par une affirmation (aucun nombre
de retour n'échappe au calcul) et qu'aucun retour d'option fausse ne contient la bonne réponse (règle N7) ;
T379 (Critique T376) : le nom et l'objectif affichés ne contiennent ni la réponse ni le mot qui la distingue (N6,
DISTINCTIFS) ; un retour qui dit ce qui est juste (ou faux) laisse au moins deux autres options possibles
(ne_designe_pas, comme le script du QCM des arbres).

Lancé par verifier_qcm.py (`--source <fichier json>`) ; seul : python3 -I qcm/sources/nsi-premiere/nsi1-bases-2-et-16-calculs.py
Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import json
import os
import re
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nsi1-bases-2-et-16.json')
if '--source' in sys.argv:
    SOURCE = sys.argv[sys.argv.index('--source') + 1]


def h(s):
    """Valeur d'une écriture hexadécimale (sans préfixe)."""
    return int(s, 16)


def b(n):
    return bin(n)[2:]


# Les bonnes réponses, recalculées
JUSTES = {
    'q01': [('Numération binaire', str(len('01'))), ('Numération décimale', str(len('0123456789'))),
            ('Numération hexadécimale', str(len('0123456789ABCDEF')))],
    'q04': ['Base 16'],                     # seule base dont les chiffres contiennent A (voir BASES_POSSIBLES)
    'q03': ['Base 10', 'Base 16'],
    'q05': ['a en base 2, b en base 16'],
    'q06': ['hex()'],
    'q10': len(b(0xF)),
    'q11': [f'les puissances de 16 ({", ".join(str(16 ** k) for k in range(4))}…)'],
    'q12': [hex(h('9F') + 1)[2:].upper()],
    'q14': [str(16 * 16)],
    'q07': [str(h('BAC'))],
    'q15': [f'(0, {hex(86)[2:].upper()}, {hex(27)[2:].upper()})'],
    'q13': [f'{b(h("F16"))} (en binaire)', f'{h("F16")} (en décimal)'],
}


def bases_possibles(ecriture):
    return [f'Base {n}' for n in (2, 8, 10, 16) if all(int(c, 16) < n for c in ecriture)]


# Chaque affirmation : (question, fragment écrit mot pour mot dans un texte de la question, calcul qui le prouve)
AFFIRMATIONS = [
    ('q01', '2 en binaire (0 et 1), 10 en décimal (0 à 9), 16 en hexadécimal (0 à 9, puis A à F)',
     len('01') == 2 and len('0123456789') == 10 and len('0123456789ABCDEF') == 16),
    ('q04', 'A (qui vaut 10) à F (qui vaut 15)', h('A') == 10 and h('F') == 15),
    ('q04', 'La base 8 a les chiffres 0 à 7', max(int(c, 8) for c in '01234567') == 7),
    ('q04', "C'est la seule base possible ici", bases_possibles('10A11') == ['Base 16']),
    ('q03', 'tous les chiffres (0, 1, 3) existent en base 10', bases_possibles('10113') == ['Base 8', 'Base 10', 'Base 16']),
    ('q04', "La base 2 n'a que les chiffres 0 et 1", max(int(c, 2) for c in '01') == 1),
    ('q04', "La base 10 n'a que les chiffres 0 à 9", max(int(c) for c in '0123456789') == 9),
    ('q04', 'en base 16, les chiffres vont de 0 à 9, puis de A', h('9') + 1 == h('A')),
    ('q05', '0b (pour binary) annonce la base 2, 0x (pour hexadecimal) la base 16', bin(5)[:2] == '0b' and hex(5)[:2] == '0x'),
    ('q06', "oct() donne l'écriture en base 8 (octale)", oct(8) == '0o10'),
    ('q12', 'on écrit 0 et on retient 1', hex(h('F') + 1) == '0x10'),
    ('q12', "Ici, 1 a été ajouté au 9, et le F n'a pas changé", hex(h('9F') + 16)[2:].upper() == 'AF'),
    ('q12', 'que donne F + 1 en base 16', True),
    ('q12', "les seize chiffres vont de 0 à F, et il n'y en a pas après F", len('0123456789ABCDEF') == 16 and h('F') == 15),
    ('q12', "il n'y a pas de chiffre après 9 : comment s'écrit 29 + 1", 29 + 1 == 30 and max(range(10)) == 9),
    ('q12', "910 a un chiffre de trop : comme 9F, le nombre suivant s'écrit avec deux chiffres",
     len('910') == 3 and len(hex(h('9F') + 1)[2:]) == len('9F') == 2),
    ('q12', "19 + 1 s'écrit-il 110", 19 + 1 == 20 != 110 and '1' + str(9 + 1) == '110'),
    ('q05', 'a vaut 11 et b vaut 4113', 0b1011 == 11 and 0x1011 == 4113),
    ('q06', "int('ff', 16) lit un texte hexadécimal et donne l'entier 255", int('ff', 16) == 255),
    ('q06', "bin(255) vaut '0b11111111'", bin(255) == '0b11111111'),
    ('q06', "oct(255) vaut '0o377'", oct(255) == '0o377'),
    ('q06', "hex(255) renvoie la chaîne '0xff'", hex(255) == '0xff'),
    ('q10', '4 bits donnent 2⁴ = 16 combinaisons : de 0000 (0) à 1111 (F)',
     2 ** 4 == 16 and b(0).zfill(4) == '0000' and b(h('F')) == '1111'),
    ('q10', '1 chiffre hexadécimal = 4 bits', len(b(0xF)) == 4),
    ('q11', '1, 10, 100 y valent 1, 2, 4', [int(s, 2) for s in ('1', '10', '100')] == [1, 2, 4]),
    ('q11', 'multiplie par 2', int('10', 2) == 2 * int('1', 2)),
    ('q11', 'où 10 vaut 8', int('10', 8) == 8),
    ('q11', '10 fois la précédente', int('10', 10) == 10),
    ('q11', 'les puissances de 2 (1, 2, 4, 8…)', [2 ** k for k in range(4)] == [1, 2, 4, 8]),
    ('q11', 'les puissances de 8 (1, 8, 64, 512…)', [8 ** k for k in range(4)] == [1, 8, 64, 512]),
    ('q11', 'les puissances de 10 (1, 10, 100, 1000…)', [10 ** k for k in range(4)] == [1, 10, 100, 1000]),
    ('q11', 'les puissances de 16 (1, 16, 256, 4096…)', [h(s) for s in ('1', '10', '100', '1000')] == [16 ** k for k in range(4)]),
    ('q11', '1 = 16⁰, 10 = 16¹ = 16, 100 = 16² = 256, 1000 = 16³ = 4096',
     [h(s) for s in ('1', '10', '100', '1000')] == [16 ** 0, 16, 256, 4096] == [1, 16, 16 ** 2, 16 ** 3]),
    ('q12', 'F + 1 = 10 en base 16', hex(h('F') + 1) == '0x10'),
    ('q12', '9 + 1 = A', hex(9 + 1) == '0xa'),
    ('q12', 'Donc 9F + 1 = A0 (de 159 à 160)', h('9F') + 1 == h('A0') and h('9F') == 159 and h('A0') == 160),
    ('q14', '32 = 16 + 16', 16 + 16 == 32),
    ('q14', 'chacune des 16 valeurs du second', len('0123456789ABCDEF') == 16),
    ('q14', "65 536 = 2¹⁶ : c'est le nombre de valeurs qu'on écrit avec 16 bits",
     2 ** 16 == 65536 == len(range(2 ** 16))),
    ('q14', 'combien de valeurs a un seul chiffre, de 0 à F', len('0123456789ABCDEF') == 16),
    ('q14', '16 × 16 = 256 nombres, de 00 à FF (0 à 255)', 16 * 16 == 256 and h('FF') == 255 and h('00') == 0),
    ('q14', "16, c'est avec un seul chiffre", len('0123456789ABCDEF') == 16),
    ('q07', "Pour 3243, les poids ont été lus à l'envers : le plus grand poids est allé au chiffre de droite",
     h('C') * 256 + h('A') * 16 + h('B') == 3243),
    ('q07', 'quel chiffre a le poids 1', 16 ** 0 == 1),
    ('q07', "111012, ce sont les valeurs 11, 10 et 12 écrites l'une après l'autre",
     ''.join(str(h(c)) for c in 'BAC') == '111012' and (h('B'), h('A'), h('C')) == (11, 10, 12)),
    ('q07', "1212, c'est B × 100 + A × 10 + C : ce sont les poids de la base 10",
     h('B') * 100 + h('A') * 10 + h('C') == 1212 and [10 ** k for k in (2, 1, 0)] == [100, 10, 1]),
    ('q07', 'En base 16, par combien multiplie-t-on le poids', True),
    ('q07', 'B × 16² + A × 16 + C = 11 × 256 + 10 × 16 + 12 = 2816 + 160 + 12 = 2988',
     11 * 256 == 2816 and 10 * 16 == 160 and 2816 + 160 + 12 == 2988 == h('BAC')),
    ('q15', 'codé (0, 86, 27) en décimal', True),
    ('q15', "Le rouge (0) est juste. Mais 134 est l'écriture décimale de 0x86", hex(0)[2:] == '0' and h('86') == 134 != 86),
    ('q15', "Le rouge (0) est juste. Mais 39 est l'écriture décimale de 0x27", hex(0)[2:] == '0' and h('27') == 39 != 27),
    ('q15', 'en partant de 86 et de 27, en décimal', hex(86) == '0x56' and hex(27) == '0x1b'),
    ('q15', '86 = 5 × 16 + 6, donc 56 ; 27 = 1 × 16 + 11, donc 1B',
     divmod(86, 16) == (5, 6) and divmod(27, 16) == (1, 11) and hex(86) == '0x56' and hex(27) == '0x1b'),
    ('q15', 'on écrirait #00561B', '#' + ''.join(f'{v:02X}' for v in (0, 86, 27)) == '#00561B'),
    ('q13', '3937 vaut F61 en hexadécimal', hex(3937) == '0xf61'),
    ('q13', 'quel est le poids de 6 ? de 1 ? de F ?', True),
    ('q13', "C'est l'écriture binaire de F61", b(h('F61')) == '111101100001'),
    ('q13', "C'est l'écriture binaire de F61, pas de F16", b(h('F61')) != b(h('F16'))),
    ('q13', 'Écris les 4 bits de chaque chiffre de F16', all(len(b(h(c)).zfill(4)) == 4 for c in 'F16') and h('F') < 2 ** 4),
    ('q13', '160 vaut A0 en hexadécimal', hex(160) == '0xa0'),
    ('q13', 'F, le plus grand chiffre hexadécimal, a le poids 256', h('F') == 15 and 16 ** 2 == 256),
    ('q13', 'F16 est bien plus grand que 160', h('F16') > 160),
    ('q13', 'F = 1111, 1 = 0001, 6 = 0110. Mis bout à bout : 1111 0001 0110',
     [b(h(c)).zfill(4) for c in 'F16'] == ['1111', '0001', '0110'] and b(h('F16')) == '111100010110'),
    ('q13', 'F × 256 + 1 × 16 + 6 = 3840 + 16 + 6 = 3862', h('F') * 256 == 3840 and 3840 + 16 + 6 == 3862 == h('F16')),
]

# Les nombres d'une option fausse qui viennent d'une erreur programmée
ERREURS = {
    'q15': {'(0, 134, 1B)': f'(0, {h("86")}, {hex(27)[2:].upper()})',   # vert converti dans le mauvais sens
            '(0, 134, 39)': f'(0, {h("86")}, {h("27")})',               # les deux à l'envers
            '(0, 56, 39)': f'(0, {hex(86)[2:]}, {h("27")})'},           # bleu à l'envers
    'q13': {'3937 (en décimal)': f'{h("F61")} (en décimal)', '111101100001 (en binaire)': f'{b(h("F61"))} (en binaire)',
            '160 (en décimal)': f'{h("A0")} (en décimal)'},
    'q14': {'32': str(16 + 16), '65 536': f'{2 ** (2 * 8):,}'.replace(',', ' '),   # 2¹⁶ : 2 et 16 échangés, ou un chiffre sur 8 bits
            '16': str(16)},
    'q07': {'3243': str(h('C') * 256 + h('A') * 16 + h('B')),                 # poids lus à l'envers
            '111012': ''.join(str(h(c)) for c in 'BAC'),                        # valeurs des chiffres à la suite
            '1212': str(h('B') * 100 + h('A') * 10 + h('C'))},                  # poids de la base 10
    'q12': {'AF': hex(h('9F') + 16)[2:].upper(),        # le 1 ajouté au chiffre de gauche (T379, à la place de 9F1)
            '9G': '9' + chr(ord('F') + 1),               # F + 1 écrit comme une lettre de plus
            '910': '9' + hex(h('F') + 1)[2:]},           # la retenue écrite à part
    'q11': {f'les puissances de {n} ({", ".join(str(n ** k) for k in range(4))}…)':
            f'les puissances de {n} ({", ".join(str(n ** k) for k in range(4))}…)' for n in (2, 8, 10)},
}

# N6 (T379) : le nom et l'objectif affichés ne contiennent ni la bonne réponse, ni le mot qui la distingue
DISTINCTIFS = {
    'q01': [], 'q04': ['Base 16', 'lettre'], 'q03': ['Base 10', 'Base 16'], 'q05': ['base 2', 'base 16', 'binaire'],
    'q06': ['hex', 'hex()'], 'q10': ['4', 'quatre'], 'q11': ['puissance', 'puissances', '4096', '256'],
    'q12': ['A0', 'retenue'], 'q14': ['256', 'octet'], 'q07': ['2988'], 'q15': ['56', '1B', '00561B'],
    'q13': ['3862', '111100010110'],
}

# T388 (Critique T385, I1, a) : les formes courtes de chaque bonne réponse, cherchées sans tenir compte des majuscules
# dans le retour de chaque option fausse (règle N7, résumé `quizz.md` règle 3). Ce sont la bonne réponse sans le reste
# de l'option, et le mot qui la distingue (DISTINCTIFS) quand il ne figure pas dans toutes les options ; « lettre »
# (q04) n'y est pas : « la lettre A n'y existe pas » nomme l'erreur, sans désigner une option.
FORMES_JUSTES = {
    'q01': [], 'q04': ['base 16'], 'q03': ['base 10', 'base 16'], 'q05': ['a en base 2', 'b en base 16'],
    'q06': ['hex', 'hex()'], 'q10': [], 'q11': ['puissances de 16', 'puissance de 16', '256', '4096'],
    'q12': ['A0', 'retenue'], 'q14': ['256', 'octet'], 'q07': ['2988'], 'q15': ['56', '1B', '00561B'],
    'q13': ['3862', '111100010110', '1111 0001 0110'],
}
SEGMENT_MOTS_MIN = 4   # T388 (I1, b) : un segment du retour juste de 4 mots ou plus, repris dans un retour faux ;
# en dessous, ce sont les données de la question (« en base 16 », dans les quatre retours de q11), pas un pas du calcul
MATH = '0-9A-F×+\\-−*/^²³⁰¹⁴⁵⁶⁷⁸⁹ '


def segments_du_retour_juste(retour):
    """Les segments du retour de la bonne option (séparés par ; : . , ( ) et « donc »), sans « Oui »."""
    return [e.strip() for e in re.split(r'[;:.,()]|\bdonc\b', retour, flags=re.I)
            if e.strip() and e.strip().lower() != 'oui']


def egalites_reduites(segment):
    """Chaque égalité d'un segment, réduite à ses deux membres : « F + 1 = 10 en base 16 » donne « F + 1 = 10 » ;
    une chaîne « a = b = c » donne « a = b » et « b = c »."""
    membres = segment.split('=')
    paires = []
    for gauche, droite in zip(membres, membres[1:]):
        g = re.search('[' + MATH + ']+$', gauche)
        d = re.match('[' + MATH + ']+', droite)
        if g and d and g.group().strip() and d.group().strip():
            paires.append(g.group().strip() + ' = ' + d.group().strip())
    return paires


def compact(t):
    return re.sub(r'\s+', '', t).lower()


def normal(t):
    return re.sub(r'\s+', ' ', t).strip().lower()


# T468 (Gardien T395) : les calculs d'un retour, lus par leur valeur. Le contrôle de T388 comparait des égalités
# entières : un membre seul (« Calcule 16 × 16 ») passait. Ici, chaque calcul écrit dans un retour faux est évalué.
EXPOSANTS = {chr(0x2070): 0, chr(0xB9): 1, chr(0xB2): 2, chr(0xB3): 3, **{chr(0x2070 + n): n for n in range(4, 10)}}
SUP = ''.join(EXPOSANTS)
ATOME = r'(?:(?<![\w,])(?:[0-9]{1,3}(?: [0-9]{3})+|[0-9]+|[A-F])(?![0-9A-Za-zÀ-ÿ_]))(?:[' + SUP + r']+)?'
CALCUL = re.compile(ATOME + r'(?: ?[×+−] ?' + ATOME + r')*')
# la valeur décimale de la bonne réponse, quand elle est un nombre
VALEURS_JUSTES = {'q12': [h('9F') + 1], 'q14': [16 * 16], 'q07': [h('BAC')], 'q13': [h('F16')]}
# un calcul que le retour pose en question, sans son résultat : la phrase entière, mot pour mot
CALCULS_POSES = {('q12', 'AF'): ['que donne F + 1 en base 16 ?']}


def signes(t):
    """Les écritures d'un même calcul ramenées à une seule : « 16*16 », « 16 x 16 », « 16 fois 16 », « 16^2 »."""
    t = re.sub('[' + chr(0xA0) + chr(0x202F) + ']', ' ', t)
    t = re.sub(r' ?(?:\*\*|\^) ?([0-9])(?![0-9])', lambda m: next(k for k, v in EXPOSANTS.items() if v == int(m.group(1))), t)
    t = re.sub(r' au carré\b', chr(0xB2), t)
    t = re.sub(r'(?<=[\w' + SUP + r']) ?(?:[*·x]|\bfois\b|\bmultipliée?s? par\b) ?(?=[0-9A-F])', ' × ', t)
    t = re.sub(r'(?<=[\w' + SUP + r']) plus (?=[0-9A-F])', ' + ', t)
    return re.sub(r'(?<=[0-9A-F' + SUP + r']) ?- ?(?=[0-9A-F])', ' − ', t)


def valeur_atome(a):
    base = a.rstrip(SUP)
    n = int(base, 16) if base in 'ABCDEF' else int(base.replace(' ', ''))
    exposant = ''.join(str(EXPOSANTS[c]) for c in a[len(base):])
    return n ** int(exposant) if exposant and int(exposant) < 100 else n


def valeurs_des_calculs(texte):
    """[(calcul, valeur)] : chaque calcul d'un texte, et chacun de ses morceaux (une puissance, des facteurs voisins,
    des termes voisins) ; puis {nombres seuls}, ceux qui ne sont pas dans un calcul."""
    calculs, seuls = [], set()
    for m in CALCUL.finditer(signes(texte)):
        brut = m.group()
        if not re.search('[×+−' + SUP + ']', brut):
            if brut not in 'ABCDEF':
                seuls.add(valeur_atome(brut))
            continue
        termes = []
        for signe, terme in re.findall(r'(^|[+−])([^+−]+)', brut):
            facteurs = [f.strip() for f in terme.split('×')]
            vals = [valeur_atome(f) for f in facteurs]
            calculs += [(f, v) for f, v in zip(facteurs, vals) if f[-1] in SUP]
            for i in range(len(vals)):
                for j in range(i + 2, len(vals) + 1):
                    p = 1
                    for v in vals[i:j]:
                        p *= v
                    calculs.append((' × '.join(facteurs[i:j]), p))
            p = 1
            for v in vals:
                p *= v
            termes.append((signe, terme.strip(), p))
        for i in range(len(termes)):
            for j in range(i + 2, len(termes) + 1):
                calculs.append((' '.join((s + ' ' if k else '') + t for k, (s, t, _) in enumerate(termes[i:j])),
                                termes[i][2] + sum(-v if s == '−' else v for s, _, v in termes[i + 1:j])))
    return calculs, seuls


def en_lettres(n):
    """Un entier de 0 à 9999 en lettres, sans trait d'union, sans « et », sans « s » (voir lettres_normales)."""
    u = ('zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize '
         'dix_sept dix_huit dix_neuf').replace('_', ' ')
    u = u.split(' ')[:17] + ['dix sept', 'dix huit', 'dix neuf']
    if n < 20:
        return u[n]
    if n < 100:
        d, r = divmod(n, 10)
        if d in (7, 9):
            d, r = d - 1, r + 10
        nom = {2: 'vingt', 3: 'trente', 4: 'quarante', 5: 'cinquante', 6: 'soixante', 8: 'quatre vingt'}[d]
        return nom + (' ' + u[r] if r else '')
    for k, nom in ((1000, 'mille'), (100, 'cent')):
        if n >= k:
            q, r = divmod(n, k)
            return (en_lettres(q) + ' ' if q > 1 else '') + nom + (' ' + en_lettres(r) if r else '')


def lettres_normales(t):
    t = re.sub(r'[-\s]+', ' ', t.lower())
    return re.sub(r'\b(cent|vingt)s\b', r'\1', re.sub(r' et (?=une?\b|onze\b)', ' ', t))


def erreurs_de_valeur(q):
    """Les retours faux d'une question qui écrivent la bonne réponse, ou une étape de son calcul, par leur valeur."""
    retour_juste = ' ; '.join(o['feedback'] for o in q['options'] if o.get('juste'))
    justes = set(VALEURS_JUSTES.get(q['id'], []))
    etapes = {v for _, v in valeurs_des_calculs(retour_juste)[0]} | justes
    # un nombre seul : ni une donnée de la question ou de ses options, ni une base ou un chiffre (0 à 16)
    donnees = set()
    for t in q.get('enonce', []) + q['question'] + [o['texte'] for o in q['options'] if not o.get('juste')]:
        donnees |= {int(n) for n in re.findall(r'[0-9]+', t)}
    seuls_interdits = {v for v in etapes if v > 16 and v not in donnees} | justes
    ecritures = {e: v for v in justes for e in (b(v), bin(v), oct(v), hex(v))
                 if e.lower()[2:] not in ' '.join(q['question']).lower()}
    sortie = []
    for o in q['options']:
        if o.get('juste'):
            continue
        texte = o['feedback']
        for phrase in CALCULS_POSES.get((q['id'], o['texte']), []):
            if phrase not in texte:
                sortie.append(f'{q["id"]} : « {phrase} », calcul posé, absent du retour de « {o["texte"]} »')
            texte = texte.replace(phrase, '', 1)
        calculs, seuls = valeurs_des_calculs(texte)
        sortie += [f'{q["id"]} : le retour de « {o["texte"]} » écrit « {c} », qui vaut {v} : la bonne réponse ou une étape '
                   f'de son calcul (fin du raisonnement)' for c, v in calculs if v in etapes]
        sortie += [f'{q["id"]} : le retour de « {o["texte"]} » écrit {v}, la valeur de la bonne réponse ou d\'une étape '
                   f'de son calcul (N7)' for v in sorted(seuls & seuls_interdits)]
        sortie += [f'{q["id"]} : le retour de « {o["texte"]} » écrit {v} en lettres (N7)' for v in sorted(seuls_interdits)
                   if re.search(r'\b' + en_lettres(v) + r'\b', lettres_normales(texte))]
        sortie += [f'{q["id"]} : le retour de « {o["texte"]} » écrit « {e} », la bonne réponse dans une autre base (N7)'
                   for e in ecritures if re.search(r'(?<!\w)' + e + r'(?!\w)', texte, re.I)]
    return sortie


# ne_designe_pas (T379) : pour chaque retour qui dit ce qui est juste ou faux, la phrase qui le dit (mot pour mot) et
# ce qu'elle permet d'en déduire ; en plus de l'option de l'élève, au moins deux options doivent rester possibles.
INDICES = ['proche', 'presque', 'sur trois sont justes', 'dans le mauvais ordre']


def composantes(o):
    return [c.strip() for c in o.strip('()').split(',')]


PRESQUE = [
    ('q15', '(0, 134, 1B)', ['Le rouge (0) est juste', 'pour le vert, tu as converti dans le mauvais sens'],
     lambda o: composantes(o)[0] == '0' and composantes(o)[1] != '134'),
    ('q15', '(0, 134, 39)', ['Le rouge (0) est juste', 'pour le vert, tu as converti dans le mauvais sens'],
     lambda o: composantes(o)[0] == '0' and composantes(o)[1] != '134'),
    ('q15', '(0, 56, 39)', ['Le rouge (0) est juste', 'pour le bleu, tu as converti dans le mauvais sens'],
     lambda o: composantes(o)[0] == '0' and composantes(o)[2] != '39'),
    ('q12', 'AF', ["le F n'a pas changé", "c'est le chiffre de droite qui augmente"], lambda o: o[-1] != 'F'),
    # T383 : toute phrase qui renseigne sur la bonne option est déclarée (Gardien T381, suite 1)
    ('q12', '9G', ["G n'est pas un chiffre hexadécimal", "il n'y en a pas après F"],
     lambda o: all(c in '0123456789ABCDEF' for c in o)),
    ('q12', '910', ['910 a un chiffre de trop', "comme 9F, le nombre suivant s'écrit avec deux chiffres"],
     lambda o: len(o) == 2),
    # T388 (Critique T385, D1) : 65 536 a deux causes (2 et 16 échangés ; un chiffre compté sur 8 bits) : le retour
    # n'en nomme aucune (QCM-7), il dit ce qu'est 65 536
    ('q14', '65 536', ["c'est le nombre de valeurs qu'on écrit avec 16 bits"], lambda o: o != '65 536'),
    ('q07', '3243', ["les poids ont été lus à l'envers"], lambda o: o != '3243'),
    ('q07', '111012', ["aucun chiffre n'a été multiplié par son poids"], lambda o: o != '111012'),
    ('q07', '1212', ['ce sont les poids de la base 10'], lambda o: o != '1212'),
]

NOMBRE = re.compile(r'(?<![\w])(?:0[box][0-9a-fA-F]+|[0-9][0-9A-Fa-f]*|[A-F][0-9A-F]+)(?![\w])')


def main():
    quiz = json.load(open(SOURCE, encoding='utf-8'))
    retirees = set(quiz.get('reglages', {}).get('questions_retirees', []))
    gardees = [q for q in quiz['questions'] if q['id'] not in retirees]
    erreurs = []
    assert [q['id'] for q in gardees] == list(JUSTES), [q['id'] for q in gardees]
    for qid, frag, ok in AFFIRMATIONS:
        if not ok:
            erreurs.append(f'{qid} : calcul faux pour « {frag} »')
    for q in gardees:
        qid = q['id']
        textes = q.get('enonce', []) + q.get('question', []) + [q.get('feedback', '')] + q.get('code', [])
        for o in q.get('options', []):
            textes += [o['texte'], o['feedback']]
        tout = '\n'.join(textes)
        # 1. la bonne réponse
        if q.get('type') == 'appariement':
            if [list(p) for p in q['paires']] != [list(p) for p in JUSTES[qid]]:
                erreurs.append(f'{qid} : paires ≠ calcul')
        elif q.get('type') == 'numerique':
            if q['reponse'] != JUSTES[qid]:
                erreurs.append(f'{qid} : réponse {q["reponse"]} ≠ calcul {JUSTES[qid]}')
        else:
            justes = sorted(o['texte'] for o in q['options'] if o.get('juste'))
            for t in ERREURS.get(qid, {}):
                if t not in [o['texte'] for o in q['options']]:
                    erreurs.append(f'{qid} : option programmée « {t} » absente des options')
            if justes != sorted(JUSTES[qid]):
                erreurs.append(f'{qid} : bonnes options {justes} ≠ calcul {JUSTES[qid]}')
            for o in q['options']:
                if o['texte'] in ERREURS.get(qid, {}) and ERREURS[qid][o['texte']] != o['texte']:
                    erreurs.append(f'{qid} : option « {o["texte"]} » ≠ erreur programmée {ERREURS[qid][o["texte"]]}')
                # 3. règle N7 : le retour d'une option fausse ne contient aucune bonne réponse
                if not o.get('juste'):
                    for j in JUSTES[qid]:
                        if re.search(r'(?<![\w])' + re.escape(j) + r'(?![\w])', o['feedback'], re.I):
                            erreurs.append(f'{qid} : le retour de « {o["texte"]} » donne la bonne réponse « {j} »')
        # 2. chaque affirmation est écrite mot pour mot, et chaque nombre écrit est couvert
        frags = [f for x, f, _ in AFFIRMATIONS if x == qid]
        for f in frags:
            if f not in tout:
                erreurs.append(f'{qid} : affirmation introuvable dans le texte : « {f} »')
        couverts = set()
        for f in frags + [o['texte'] for o in q.get('options', [])] + list(ERREURS.get(qid, {}).values()) \
                + q.get('enonce', []) + q.get('question', []) + q.get('code', []):
            couverts |= set(NOMBRE.findall(f))
        for o in q.get('options', []):
            for n in NOMBRE.findall(o['feedback']):
                if n not in couverts:
                    erreurs.append(f'{qid} : nombre « {n} » du retour de « {o["texte"]} » non couvert par un calcul')
        for n in NOMBRE.findall(q.get('feedback', '')):
            if n not in couverts:
                erreurs.append(f'{qid} : nombre « {n} » du retour non couvert par un calcul')
    par_id = {q['id']: q for q in gardees}
    for q in gardees:   # N6
        affiche = q['nom'] + ' ' + q.get('objectif', '')
        for mot in DISTINCTIFS[q['id']] + ([str(JUSTES[q['id']])] if q.get('type') == 'numerique' else []):
            if re.search(r'(?<![\w])' + re.escape(mot) + r'(?![\w])', affiche, re.I):
                erreurs.append(f'{q["id"]} : le nom ou l\'objectif affiché contient « {mot} » (N6)')
    for qid, eleve, phrases, compatible in PRESQUE:   # ne_designe_pas
        q = par_id[qid]
        textes = [o['texte'] for o in q['options']]
        retour_eleve = next(o['feedback'] for o in q['options'] if o['texte'] == eleve)
        for ph in phrases:
            if ph not in retour_eleve:
                erreurs.append(f'{qid} : « {ph} » absent du retour de « {eleve} »')
        autres = [o for o in textes if o != eleve and compatible(o)]
        if len(autres) < 2 or not any(o in JUSTES[qid] for o in autres):
            erreurs.append(f'{qid} : le retour de « {eleve} » ne laisse que {autres} (ne_designe_pas)')
    for o_q in gardees:   # un retour d'option fausse ne situe pas l'option par rapport à la bonne (Critique T376, I1)
        for o in o_q.get('options', []):
            for mot in INDICES:
                if not o.get('juste') and mot in o['feedback'].lower():
                    erreurs.append(f'{o_q["id"]} : le retour de « {o["texte"]} » dit « {mot} » (désigne la bonne case)')
    declarees = {}
    for x, e, phrases, _ in PRESQUE:
        declarees.setdefault((x, e), []).extend(phrases)
    for o_q in gardees:   # chaque phrase d'un retour d'option fausse qui dit « juste », « faux » ou « bien » est déclarée
        if o_q.get('type', 'qcu') == 'qcu':   # dans PRESQUE (T383 : phrase par phrase, et plus seulement le retour)
            for o in o_q['options']:
                if o.get('juste'):
                    continue
                for phrase in re.split(r'(?<=[.?!])\s+', o['feedback']):
                    if re.search(r'\bjustes?\b|\bbien\b|\bfau(?:x|sses?)\b', phrase, re.I) and \
                            not any(p in phrase for p in declarees.get((o_q['id'], o['texte']), [])):
                        erreurs.append(f'{o_q["id"]} : le retour de « {o["texte"]} » dit ce qui est juste ou faux '
                                       f'sans être déclaré à ne_designe_pas : « {phrase} »')
    for o_q in gardees:   # T383, puis T388 (Critique T385, I1) : un retour faux ne reprend rien du retour juste
        for o in o_q.get('options', []):
            if o.get('juste'):
                continue
            for forme in FORMES_JUSTES[o_q['id']]:   # (a) une forme courte de la bonne réponse, majuscules ignorées
                if re.search(r'(?<![\w])' + re.escape(forme) + r'(?![\w])', o['feedback'], re.I):
                    erreurs.append(f'{o_q["id"]} : le retour de « {o["texte"]} » contient « {forme} », '
                                   f'une forme de la bonne réponse (N7)')
            for juste in [x['feedback'] for x in o_q['options'] if x.get('juste')]:
                for seg in segments_du_retour_juste(juste):   # (b) un segment, avec ou sans « = »
                    if len(seg.split()) >= SEGMENT_MOTS_MIN and \
                            re.search(r'(?<![\w])' + re.escape(normal(seg)) + r'(?![\w])', normal(o['feedback'])):
                        erreurs.append(f'{o_q["id"]} : le retour de « {o["texte"]} » reprend « {seg} », '
                                       f'un segment du retour de la bonne option (fin du raisonnement)')
                    for e in egalites_reduites(seg):   # (b) une égalité réduite à ses deux membres, espaces ignorées
                        if re.search(r'(?<![0-9a-z])' + re.escape(compact(e)) + r'(?![0-9a-z])', compact(o['feedback'])):
                            erreurs.append(f'{o_q["id"]} : le retour de « {o["texte"]} » reprend « {e} », '
                                           f'un calcul du retour de la bonne option (fin du raisonnement)')
    for o_q in gardees:   # T468 (Gardien T395) : un calcul ou un nombre d'un retour faux, jugé sur sa valeur
        if o_q.get('options'):
            erreurs += erreurs_de_valeur(o_q)
    for e in erreurs:
        print('ERREUR', e)
    print(f'{len(gardees)} questions, {len(AFFIRMATIONS)} affirmations recalculées, {len(PRESQUE)} retours essayés '
          f'contre les options (ne_designe_pas), noms et objectifs relus (N6) : {len(erreurs)} erreur(s)')
    sys.exit(1 if erreurs else 0)


if __name__ == '__main__':
    main()
