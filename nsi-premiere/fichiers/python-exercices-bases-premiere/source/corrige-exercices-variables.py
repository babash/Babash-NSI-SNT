#!/usr/bin/env python3
"""Corrigé de la feuille « Les variables » : chaque réponse de la page est recalculée par exécution.

Lancer : python3 -I corrige-exercices-variables.py [page.html]   (Python 3.13 ; sans argument : la page de la feuille)
Le script lit les programmes DANS LA PAGE, les exécute ligne par ligne (les saisies sont celles de la consigne) et compare :
1. la réponse modèle de chaque case à la valeur rangée par la ligne (Q2, Q5, Q8 et les quatre traces) ;
2. les identifiants à cocher (Q1, Q4, Q7) et le nombre de variables (Q11, Q13, Q15, Q18) à ceux du programme ;
3. les types (Q16, Q19), les sorties citées, le « À la fin : … » de chaque correction, les exemples d'« À retenir » ;
4. C23 (un exemple où l'erreur courante se voit) : pour les traces du tronc et le rayon de Q2, aucune erreur courante
   (opérateur voisin, ancienne valeur gardée, « = » lu comme une équation, aire au lieu du périmètre) ne redonne la
   bonne valeur, sauf les cas admis écrits dans ADMIS avec leur raison.
Code de sortie : 0 si tout est juste, 1 sinon."""
import ast, contextlib, html, io, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
PAGE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', 'exercices-variables', 'index.html')
texte = open(PAGE, encoding='utf-8').read()
erreurs = []
# question à cases, question à cocher, question « Combien », saisies, ce que la consigne doit dire de ces saisies
SAISIES = {'q2': ('q1', ['3'], ['un rayon de 3 m']),
           'q5': ('q4', ['Doe', 'John', '35'], ["s'appelle John Doe", 'a 35 ans']),
           'q8': ('q7', ['2', '24'], ['les nombres 2 et 24'])}
TRACES = {'q10': 'q11', 'q12': 'q13', 'q14': 'q15', 'q17': 'q18'}
TYPES = {'q16': ('q14', 'b'), 'q19': ('q17', 'a')}
ADMIS = {('q14', 5, 'ancienne valeur gardée'): "b vaut déjà True à la ligne 4 ; un False demanderait un a impair, et c'est "
                                               "alors « // » pris pour « % » qui ne se verrait plus"}


def verifie(quoi, bon):
    if not bon:
        erreurs.append(quoi)


def section(q):
    return re.search(rf'<section class="td-q"[^>]*\bid="{q}".*?</section>', texte, re.S).group(0)


def brut(fragment):
    return html.unescape(re.sub(r'<[^>]+>', '', fragment))


def correction(q):
    return ' '.join(brut(section(q).split('<div class="td-correction">')[1]).split())


def cases(q):
    """Le programme de la question (sans ses cases) et la liste des réponses permises, case par case."""
    pre = html.unescape(re.search(r'<pre class="td-code"[^>]*>\n?(.*?)</pre>', section(q), re.S).group(1))
    code = [re.sub(r'\s+# \w+ = \[\[.*', '', l) for l in pre.split('\n')]
    return code, [m.split('|') for m in re.findall(r'\[\[(.*?)\]\]', pre)]


def execute(lignes, saisies=()):
    """[(nom rangé, valeur), …] ligne par ligne, et ce que le programme affiche."""
    reste, pas, sortie = list(saisies), [], io.StringIO()
    g = {'input': lambda invite='': reste.pop(0)}
    with contextlib.redirect_stdout(sortie):
        for l in lignes:
            exec(l, g)
            if l.strip() and isinstance(ast.parse(l).body[0], ast.Assign):
                nom = ast.parse(l).body[0].targets[0].id
                pas.append((nom, g[nom]))
    verifie(f'saisies non lues : {reste}', not reste)
    return pas, sortie.getvalue().strip()


def lu(reponse):
    return {'True': True, 'False': False}.get(reponse, ast.literal_eval(reponse))


def compare(q, pas, reps):
    verifie(f'{q} : {len(reps)} cases pour {len(pas)} affectations', len(reps) == len(pas))
    for n, ((nom, v), rep) in enumerate(zip(pas, reps), 1):
        modele = lu(rep[0])
        ok = modele == v and type(modele) is type(v)
        print(f'  {q} ligne {n} : {nom} = {v!r} ({type(v).__name__}) ; réponse modèle {rep[0]}' + ('' if ok else '   <<< FAUX'))
        verifie(f'{q} ligne {n} : modèle {rep[0]}, exécution {v!r}', ok)


# --- les trois programmes avec saisies
programmes = [html.unescape(p).strip('\n').split('\n') for p in re.findall(r'<pre class="td-code" data-compact>(.*?)</pre>', texte, re.S)]
for (q, (qc, saisies, dits)), prog in zip(SAISIES.items(), programmes, strict=True):
    print('==', q, saisies)
    pas, sortie = execute(prog, saisies)
    compare(q, pas, cases(q)[1])
    consignes = re.search(r'<p class="td-consigne" data-consigne-papier="([^"]*)">(.*?)</p>', section(q)).groups()
    for d in dits:
        verifie(f'{q} : « {d} » absent de la consigne (écran ou papier)', all(d in c for c in consignes))
    verifie(f'{q} : sortie « {sortie} » absente de la correction', sortie in correction(q))
    print('  affiche :', sortie)
    coches = {brut(c) for c in re.findall(r'<li data-juste>(.*?)</li>', section(qc))}
    verifie(f'{qc} : à cocher {coches}', coches == {n for n, _ in pas})
rayon = float(SAISIES['q2'][1][0])
perimetre, aire = 2 * 3.1415 * rayon, 3.1415 * rayon ** 2
print(f'  C23, rayon {rayon} : périmètre {perimetre}, aire {aire}')
verifie("q2 : l'aire donne la même valeur que le périmètre", abs(perimetre - aire) > .01)

# --- les quatre traces
VOISINS = [('**', '*'), ('//', '/'), ('//', '%'), ('%', '//'), ('%', '/'), ('<=', '<'), ('>=', '>')]


def pareil(x, y):
    return x == y and isinstance(x, bool) == isinstance(y, bool)


for q, qn in TRACES.items():
    code, reps = cases(q)
    print('==', q)
    pas, _ = execute(code)
    compare(q, pas, reps)
    fin = dict(pas)
    attendu = 'À la fin : ' + ', '.join(f'{k} = {fin[k]!r}' for k in sorted(fin)) + '.'
    verifie(f'{q} : « {attendu} » absent de la correction', attendu in correction(q))
    nombre = re.search(r'data-reponse="(\d+)', section(qn)).group(1)
    verifie(f'{qn} : {nombre} variables, exécution {len(fin)}', int(nombre) == len(fin) and correction(qn).startswith(nombre))
    # la question est dans le tronc : aucune erreur courante ne redonne la bonne valeur
    etat, tronc = {}, 'data-bonus' not in section(q).split('>')[0]
    for n, (l, (nom, bon)) in enumerate(zip(code, pas), 1):
        expr = l.split('=', 1)[1].strip()
        faux = {f'{a} pris pour {b}': re.sub(r'(?<![*/<>])' + re.escape(a) + r'(?![*/])', b, expr) for a, b in VOISINS}
        faux = {k: eval(e, {}, dict(etat)) for k, e in faux.items() if e != expr}
        if nom in etat:
            faux['ancienne valeur gardée'] = etat[nom]
            if re.search(rf'\b{nom}\b', expr) and pareil(eval(expr, {}, {**etat, nom: bon}), bon):
                faux['« = » lu comme une équation'] = bon
        aveugles = [k for k, v in faux.items() if pareil(v, bon)]
        for k in aveugles:
            raison = ADMIS.get((q, n, k)) or (None if tronc else 'bonus')
            print(f'  C23 {q} ligne {n} : « {k} » redonne {bon!r}' + (f' (admis : {raison})' if raison else '   <<< À CHANGER'))
            verifie(f'C23 {q} ligne {n} : « {k} » redonne {bon!r}', raison)
        etat[nom] = bon

# --- les types, « À retenir »
for q, (trace, nom) in TYPES.items():
    t = type(dict(execute(cases(trace)[0])[0])[nom]).__name__
    juste = re.search(r'<li data-juste>(.*?)</li>', section(q)).group(1)
    print(f'== {q} : {nom} est de type {t}')
    verifie(f'{q} : {t} absent de « {juste} »', f'<code>{t}</code>' in juste)
retenir = brut(re.search(r'data-genre="retenir">(.*?)</div>', texte, re.S).group(1))
for phrase, vrai in (('après n = 5, puis n = n + 2, n vaut 7', dict(execute(['n = 5', 'n = n + 2'])[0])['n'] == 7),
                     ('2**3 donne 8', 2**3 == 8), ('/ donne un float', type(6 / 2) is float),
                     ('(7 <= 5) vaut True ou False', type(7 <= 5) is bool)):
    verifie(f'« À retenir » : « {phrase} »', vrai and phrase in retenir)

print('\n'.join(['', 'À CORRIGER :'] + ['  - ' + e for e in erreurs]) if erreurs else '\nTout est juste.')
sys.exit(1 if erreurs else 0)
