#!/usr/bin/env python3
"""« De quel nœud devient-il l'enfant ? » : les écritures justes d'un·e élève (T269, suite T2 du Gardien T267).

La réponse est un nœud (25, Ibrahim…). Le moteur accepte en plus, sans élargir la case (sa largeur ne dépend que de
data-reponse) :
- devant la valeur (data-avant) : « nœud 25 », « l'enfant gauche de 25 », « fils gauche du nœud 25 », « à gauche de 25 »,
  « sous 25 », « c'est l'enfant gauche de 25 », « il devient le fils gauche de 25 »… ;
- après la valeur (data-unite) : « 25, à gauche », « 25 (enfant gauche) », « 25 à gauche », « 25, fils gauche »… ;
- un article seul devant la valeur (« le 25 ») : le moteur l'accepte dès que data-avant est posé.
Le côté écrit doit être le bon : « enfant droit de 25 » reste refusé quand la clé va à gauche de 25.
Depuis le moteur du 14/12 (T326), l'élision passe par data-avant (« l'enfant droit d'Ibrahim » avec « l'enfant droit
de ») : la question 40 n'a plus que « Ibrahim » et « d'Ibrahim » dans data-reponse (T348). T348 ajoute les phrases avec
la clé insérée ou un pronom : « 22 devient l'enfant gauche de 25 », « 22 est… », « il sera… », « elle aurait dû être… ».

Usage : python3 -I source/ecritures-enfant.py [--verifier]   (écrit les attributs ; --verifier : rien n'est écrit,
et le script sort en erreur si une page est à refaire)
"""
import os, re, sys

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
# (page, question, côté) : la valeur est dans data-reponse
QUESTIONS = [('abr/index.html', 'q5b', 'gauche'), ('abr/index.html', 'q9d', 'droit'), ('abr/index.html', 'qi2', 'gauche'),
             ('abr/index.html', 'qp2', 'droit'), ('abr/index.html', 'q32b', 'droit')]
# T348 : la clé insérée de chaque question, pour « 22 devient l'enfant gauche de 25 », « 22 est… », « 22 sera… »
CLES = {'q5b': '22', 'q9d': '16', 'qi2': '22', 'qp2': 'Kamal', 'q32b': '60'}
# Kamal devient l'enfant droit d'Ibrahim : les écritures élidées, dans data-reponse (24 caractères au plus, comme avant)
IBRAHIM = ["Ibrahim", "d'Ibrahim", "enfant droit d'Ibrahim", "l'enfant droit d'Ibrahim", "à droite d'Ibrahim",
           "a droite d'Ibrahim", "droite d'Ibrahim", "enfant d'Ibrahim", "l'enfant d'Ibrahim", "fils d'Ibrahim",
           "le fils d'Ibrahim", "fils droit d'Ibrahim", "le fils droit d'Ibrahim", "fille droite d'Ibrahim"]


def avant(s, cle=None):
    a = 'gauche' if s == 'gauche' else 'droite'
    noms = []
    for nom, art in (('enfant', "l'"), ('fils', 'le '), ('fille', 'la ')):
        for cote in ('', ' ' + s, ' ' + a if a != s else None):
            if cote is None:
                continue
            for de in (' de', ' du', ' du nœud', ' du noeud'):
                noms += [nom + cote + de, art + nom + cote + de]
    lieux = []
    for x in [f'à {a}', f'a {a}', a] + ([s] if s != a else []):
        lieux += [x + ' de', x + ' du', x + ' du nœud', x + ' du noeud']
    lieux += ['sous', 'sous le nœud', 'sous le noeud', 'juste sous']
    base = ['nœud', 'noeud', 'clé', 'cle', 'de', 'du', 'du nœud', 'du noeud', 'de la clé', 'de la cle', 'parent',
            'le parent', 'son parent', 'parent :']
    tout = base + noms + lieux
    # T348 : « 22 devient l'enfant gauche de 25 », « il sera l'enfant gauche de 25 », « 22 est l'enfant gauche de 25 »,
    # « elle aurait dû être l'enfant gauche de 25 » (question 29) ; le nœud et le côté écrits restent contrôlés.
    tetes = ["c'est", 'il devient', 'elle devient', 'il est', 'elle est', 'il sera', 'elle sera', 'il va',
             'elle va', 'il aurait dû être', 'elle aurait dû être']
    if cle:
        tetes += [cle + ' devient', cle + ' est', cle + ' sera', cle + ' va', cle + ' aurait dû être']
    for tete in tetes:
        tout += [tete + ' ' + x for x in noms + lieux]
    vus, out = set(), []
    for x in tout:
        if x not in vus:
            vus.add(x)
            out.append(x)
    return '|'.join(out)


def unite(s):
    a = 'gauche' if s == 'gauche' else 'droite'
    fins = []
    for x in (f'à {a}', f'a {a}', a, s, f'enfant {s}', f'fils {s}', f'côté {a}', f'cote {a}', f'comme enfant {s}',
              f'en enfant {s}'):
        fins += [x, ', ' + x, '(' + x + ')', ', (' + x + ')']
    fins = list(dict.fromkeys(fins))
    return '|'.join(fins)


def main():
    verifier = '--verifier' in sys.argv
    a_refaire = 0
    for page in sorted({q[0] for q in QUESTIONS}):
        chemin = os.path.join(RACINE, page)
        t = open(chemin, encoding='utf-8').read()
        neuf = t
        for p, qid, s in QUESTIONS:
            if p != page:
                continue
            m = re.search(r'<section class="td-q"[^>]*\bid="' + qid + r'"[^>]*>', neuf)
            balise = m.group(0)
            b = re.sub(r' data-avant="[^"]*"', '', balise)
            b = re.sub(r' data-unite="[^"]*"', '', b)
            if qid == 'qp2':
                # T348 : le moteur du 14/12 essaie l'élision (« l'enfant droit d'Ibrahim » avec « l'enfant droit de ») :
                # la réponse modèle seule suffit, avec « d'Ibrahim » écrit seul.
                b = re.sub(r' data-reponse="[^"]*"', ' data-reponse="Ibrahim|d\'Ibrahim"', b)
            b = b[:-1] + f' data-avant="{avant(s, CLES[qid])}" data-unite="{unite(s)}">'
            neuf = neuf.replace(balise, b)
        if neuf != t:
            a_refaire += 1
            print(('à refaire : ' if verifier else 'écrit : ') + page)
            if not verifier:
                open(chemin, 'w', encoding='utf-8').write(neuf)
    print(f'{len(QUESTIONS)} questions « enfant de quel nœud » ; ' + ('à jour.' if not a_refaire else f'{a_refaire} page(s).'))
    sys.exit(1 if verifier and a_refaire else 0)


if __name__ == '__main__':
    main()
