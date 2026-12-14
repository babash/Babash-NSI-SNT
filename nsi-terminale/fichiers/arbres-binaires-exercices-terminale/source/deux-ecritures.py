#!/usr/bin/env python3
"""Les deux écritures d'une fonction récursive (décision de l'enseignant, 3/12, « les deux ») : partout où l'élève
complète ou écrit une fonction récursive des feuilles 2 et 3, l'écriture `g = f(a.gauche)`, `d = f(a.droit)`, puis
la combinaison, ET l'écriture du bac en une ligne (`return … f(a.gauche) … f(a.droit)`) sont acceptées.

Pour chaque question concernée, le contrôle :
1. lit dans la page les réponses acceptées (case `[[…]]` d'un code à trous, `data-reponse` d'une question courte
   ou d'un « Trouve l'erreur ») ;
2. vérifie que les deux écritures attendues y sont (espaces ignorés, comme le moteur en mode code) ;
3. pose chaque réponse acceptée dans la fonction et l'exécute (Python 3.13) : elle doit donner le bon résultat.
Les questions « Écris la fonction » (feuille 2 : nb_internes, appartient ; feuille 3 : feuilles) sont jugées par
leurs tests : le contrôle y fait passer les deux écritures.

Usage : python3 -I source/deux-ecritures.py   (depuis le dossier du TD ou d'ailleurs)
"""
import html, os, re, sys

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
F2, F3 = 'arbre/feuille-2.html', 'arbre/feuille-3.html'


class Noeud:
    def __init__(self, valeur, g=None, d=None):
        self.valeur, self.gauche, self.droit = valeur, g, d


def page(f):
    return open(os.path.join(RACINE, f), encoding='utf-8').read()


def section(t, qid):
    m = re.search(r'<section class="td-q"[^>]*\bid="' + qid + r'"[^>]*>.*?</section>', t, re.S)
    return m.group(0)


def cases(t, qid):
    code = html.unescape(re.search(r'<pre class="td-code"[^>]*>\n(.*?)</pre>', section(t, qid), re.S).group(1))
    return code, re.findall(r'\[\[(.*?)\]\]', code)


def reponses(t, qid):
    tag = re.search(r'<section class="td-q"[^>]*\bid="' + qid + r'"[^>]*>', t).group(0)
    return html.unescape(re.search(r'data-reponse="([^"]*)"', tag).group(1)).split('|')


def sans_espaces(s):
    return re.sub(r'\s+', '', s)


A = Noeud(5, Noeud(3, Noeud(1), Noeud(4)), Noeud(8, None, Noeud(9)))   # un arbre de six nœuds
CALCUL = Noeud('×', Noeud('+', Noeud(2), Noeud(3)), Noeud(4))

# (feuille, question, numéro de la case ou None pour data-reponse, écriture g/d, écriture en une ligne,
#  gabarit où la réponse est posée à la place de @, nom de la fonction, argument, résultat attendu)
CAS = [
    (F2, 'q12b', 3, 'a.valeur + g + d', 'a.valeur + somme(a.gauche) + somme(a.droit)',
     "def somme(a):\n    if a is None:\n        return 0\n    g = somme(a.gauche)\n    d = somme(a.droit)\n    return @\n",
     'somme', A, 30),
    (F2, 'q13t', 5, 'g + d', 'nb_feuilles(a.gauche) + nb_feuilles(a.droit)',
     "def nb_feuilles(a):\n    if a is None:\n        return 0\n    if a.gauche is None and a.droit is None:\n"
     "        return 1\n    g = nb_feuilles(a.gauche)\n    d = nb_feuilles(a.droit)\n    return @\n",
     'nb_feuilles', A, 3),
    (F3, 'q10', 3, 'g + [a.valeur] + d', 'infixe(a.gauche) + [a.valeur] + infixe(a.droit)',
     "def infixe(a):\n    if a is None:\n        return []\n    g = infixe(a.gauche)\n    d = infixe(a.droit)\n    return @\n",
     'infixe', A, [1, 3, 4, 5, 8, 9]),
    (F3, 'q12', None, 'return g + d + [a.valeur]', 'return suffixe(a.gauche) + suffixe(a.droit) + [a.valeur]',
     "def suffixe(a):\n    if a is None:\n        return []\n    g = suffixe(a.gauche)\n    d = suffixe(a.droit)\n    @\n",
     'suffixe', A, [1, 4, 3, 9, 8, 5]),
    (F3, 'q12e', None, 'return [a.valeur] + g + d', 'return [a.valeur] + prefixe(a.gauche) + prefixe(a.droit)',
     "def prefixe(a):\n    if a is None:\n        return []\n    g = prefixe(a.gauche)\n    d = prefixe(a.droit)\n    @\n",
     'prefixe', A, [5, 3, 1, 4, 8, 9]),
    (F3, 'q9j', 0, 'g + d', 'evaluer(a.gauche) + evaluer(a.droit)',
     "def evaluer(a):\n    if a.gauche is None:\n        return a.valeur\n    g = evaluer(a.gauche)\n    d = evaluer(a.droit)\n"
     "    if a.valeur == '+':\n        return @\n    return g * d\n",
     'evaluer', Noeud('+', Noeud(2), Noeud(3)), 5),
    (F3, 'q9j', 1, 'g * d', 'evaluer(a.gauche) * evaluer(a.droit)',
     "def evaluer(a):\n    if a.gauche is None:\n        return a.valeur\n    g = evaluer(a.gauche)\n    d = evaluer(a.droit)\n"
     "    if a.valeur == '+':\n        return g + d\n    return @\n",
     'evaluer', Noeud('×', Noeud(2), Noeud(3)), 6),
]

# Questions « Écris la fonction » : les deux écritures, passées à leurs tests (ceux de la page)
ECRIRE = [
    (F2, 'q13', 'nb_internes', [
        "def nb_internes(a):\n    if a is None:\n        return 0\n    if a.gauche is None and a.droit is None:\n        return 0\n"
        "    g = nb_internes(a.gauche)\n    d = nb_internes(a.droit)\n    return 1 + g + d\n",
        "def nb_internes(a):\n    if a is None:\n        return 0\n    if a.gauche is None and a.droit is None:\n        return 0\n"
        "    return 1 + nb_internes(a.gauche) + nb_internes(a.droit)\n"]),
    (F2, 'q14', 'appartient', [
        "def appartient(a, v):\n    if a is None:\n        return False\n    if a.valeur == v:\n        return True\n"
        "    g = appartient(a.gauche, v)\n    d = appartient(a.droit, v)\n    return g or d\n",
        "def appartient(a, v):\n    if a is None:\n        return False\n    if a.valeur == v:\n        return True\n"
        "    return appartient(a.gauche, v) or appartient(a.droit, v)\n"]),
    (F3, 'q17', 'feuilles', [
        "def feuilles(a):\n    if a is None:\n        return []\n    if a.gauche is None and a.droit is None:\n        return [a.valeur]\n"
        "    g = feuilles(a.gauche)\n    d = feuilles(a.droit)\n    return g + d\n",
        "def feuilles(a):\n    if a is None:\n        return []\n    if a.gauche is None and a.droit is None:\n        return [a.valeur]\n"
        "    return feuilles(a.gauche) + feuilles(a.droit)\n"]),
]

n = erreurs = 0
for f, qid, k, forme_gd, forme_ligne, gabarit, nom, arg, attendu in CAS:
    t = page(f)
    alts = cases(t, qid)[1][k].split('|') if k is not None else reponses(t, qid)
    acceptees = {sans_espaces(x) for x in alts}
    for forme in (forme_gd, forme_ligne):
        n += 1
        if sans_espaces(forme) not in acceptees:
            erreurs += 1
            print(f'ÉCART {f} {qid} : « {forme} » n\'est pas acceptée')
    for alt in alts:
        n += 1
        env = {'Noeud': Noeud}
        try:
            exec(gabarit.replace('@', alt), env)
            obtenu = env[nom](arg)
        except Exception as e:                          # une réponse acceptée qui ne s'exécute pas
            obtenu = f'{type(e).__name__}: {e}'
        if obtenu != attendu:
            erreurs += 1
            print(f'ÉCART {f} {qid} : « {alt} » donne {obtenu!r}, attendu {attendu!r}')

for f, qid, nom, programmes in ECRIRE:
    tests = html.unescape(re.search(r'<script type="text/x-python" class="td-tests">(.*?)</script>',
                                    section(page(f), qid), re.S).group(1))
    for prog in programmes:
        n += 1
        env = {'Noeud': Noeud}
        try:
            exec(prog, env)
            exec(tests, env)
        except Exception as e:
            erreurs += 1
            print(f'ÉCART {f} {qid} : une écriture juste échoue aux tests : {type(e).__name__}: {e}')
print(f'{n} contrôles des deux écritures, {erreurs} écart(s).')
sys.exit(1 if erreurs else 0)
