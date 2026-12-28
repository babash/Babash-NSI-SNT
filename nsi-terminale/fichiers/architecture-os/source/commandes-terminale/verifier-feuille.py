#!/usr/bin/env python3
"""Contrôle le TD « Commandes Linux » (Tle NSI, deux feuilles) : une seule numérotation, aucune réponse donnée ailleurs.

Usage : python3 -I verifier-feuille.py [feuille1.html feuille2.html corrige.html]
1. Écran, papier et corrigé ont les mêmes numéros (1 à 26, puis 27 à 42) ; chaque ligne numérotée des tableaux papier porte la
   commande et l'exemple de la question d'écran de même numéro ; aucune commande des tableaux n'a d'espace qui permette de la couper.
2. Aucun texte ne cite un numéro de question.
3. Feuille 1 : le nom d'une commande demandée n'est écrit ni dans le cours, ni dans le mémo, ni dans une consigne, ni dans son propre
   coup de pouce ; un retour ne nomme pas une commande demandée plus loin.
4. Feuille 2 : une réponse (toutes les variantes acceptées) n'est écrite nulle part hors de sa question, ni dans son coup de pouce.
5. Chaque réponse à écrire est comparée comme une commande Linux, et a un retour sur les majuscules.
6. Feuille 1 : la page accepte l'exemple que donne sa propre correction, et la même réponse avec une majuscule a son retour (T505).
Code de sortie : 0 si tout est juste, 1 sinon.
"""
import html, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
f1, f2, corrige = sys.argv[1:4] if len(sys.argv) > 3 else [os.path.join(ICI, '..', '..', x) for x in (
    'commandes-terminale.html', 'commandes-terminale-2.html', 'commandes-terminale-corrige.html')]
erreurs = []
lire = lambda p: open(p, encoding='utf-8').read()


def texte(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


def feuille(p):
    s = re.sub(r'<!--.*?-->', '', lire(p).split('<main', 1)[1], flags=re.S)
    q = re.findall(r'<section class="td-q".*?</section>', s, re.S)
    return s, [x for x in q if 'data-support="papier"' not in x.split('>')[0]], [x for x in q if 'data-support="ecran"' not in x.split('>')[0]]


consigne = lambda q: texte(re.search(r'<p class="td-consigne">(.*?)</p>', q, re.S)[1])
sans_corr = lambda s: re.sub(r'<div class="td-correction">.*?</div>', '', s, flags=re.S)
aides = lambda q: ' '.join(texte(a) for a in re.findall(r'<p class="td-aide">(.*?)</p>', q, re.S))
s1, e1, p1 = feuille(f1)
s2, e2, p2 = feuille(f2)

# 1. numérotation
lignes = re.findall(r'<tr><th scope="row">(\d+)</th><td>(.*?)</td><td></td><td>(.*?)</td></tr>', s1)
if [int(x[0]) for x in lignes] != list(range(1, len(lignes) + 1)) or len(lignes) + len(p1) != len(e1):
    erreurs.append(f'feuille 1 : {len(e1)} questions à l\'écran ; sur papier, lignes {[x[0] for x in lignes]} et {len(p1)} questions')
if f'data-premiere-question-papier="{len(lignes) + 1}"' not in s1:
    erreurs.append('feuille 1 : data-premiere-question-papier ne suit pas les tableaux')
if f'data-premiere-question="{len(e1) + 1}"' not in s2 or 'data-premiere-question-papier' in s2 or len(e2) != len(p2):
    erreurs.append('feuille 2 : ses numéros ne suivent pas la feuille 1, ou diffèrent sur papier')
for (n, commande, exemple), q in zip(lignes, e1):
    corr = texte(re.search(r'<div class="td-correction">(.*?)</div>', q, re.S)[1])
    if not corr.startswith(texte(commande).split()[0]) or f'Exemple : {texte(exemple)}.' not in corr:
        erreurs.append(f'question {n} : papier « {texte(commande)} », « {texte(exemple)} » ; écran « {corr} »')
for x in re.findall(r'<code>(.*?)</code>', ''.join(re.findall(r'<tbody>.*?</tbody>', s1, re.S))):
    if ' ' in x:
        erreurs.append(f'« {x} » peut se couper en fin de ligne (espace insécable attendue)')
nums = [int(x) for x in re.findall(r'<strong>(\d+)\.</strong>', lire(corrige))]
if nums != list(range(1, len(e1) + len(e2) + 1)):
    erreurs.append(f'numéros du corrigé : {nums}')
for s, e in ((s1, e1), (s2, e2)):
    if f'{len(e)} questions' not in texte(s):
        erreurs.append('le nombre de questions annoncé est faux')
    # 2. renvois à un numéro
    visibles = texte(s) + ' ' + ' '.join(html.unescape(x) for x in re.findall(r'data-retour="([^"]*)"', s))
    for m in re.finditer(r'(?i)\b(question|exercice)\s*n?°?\s*\d+', visibles):
        erreurs.append('renvoi à un numéro : ' + visibles[max(0, m.start() - 30):m.end() + 20])

# 3. feuille 1
noms = [texte(x[1]).split()[0] for x in lignes]
hors = re.sub(r'<section class="td-q".*?</section>|<div class="td-table".*?</table></div>', ' ', s1, flags=re.S)
mot = lambda c, t: re.search(r'(?<![\w.-])' + re.escape(c) + r'(?![\w.-]*\w)', t)
for i, c in enumerate(noms):
    if c == 'ip':       # « adresses IP » se lit partout ; la commande est « ip addr »
        c = 'ip addr'
    for ou, t in [('le cours ou le mémo', texte(hors))] + [(f'l\'énoncé de la question {j + 1}', consigne(q)) for j, q in enumerate(e1)] + [('son coup de pouce', aides(e1[i]))]:
        if mot(c, t):
            erreurs.append(f'question {i + 1} : « {c} » est écrit dans {ou}')
    for j, q in enumerate(e1[:i]):
        for si, r in re.findall(r'data-si="([^"]*)">(.*?)</p>', q):
            if mot(c, texte(r)) and not mot(c, si):
                erreurs.append(f'question {j + 1} : un retour nomme « {c} », réponse de la {i + 1}')

# 4. feuille 2
tout = sans_corr(s2)
for i, q in enumerate(e2):
    m = re.search(r'data-reponse="([^"]*)"', q.split('\n')[0])
    if not m:
        continue
    dehors = tout.replace(sans_corr(q), ' ')
    dehors = texte(dehors) + ' ' + ' '.join(html.unescape(x) for x in re.findall(r'data-retour="([^"]*)"', dehors))
    for r in dict.fromkeys(html.unescape(m[1]).split('|')):
        if len(r) < 6:
            continue
        for ou, t in (('ailleurs sur la feuille', dehors), ('dans son coup de pouce', aides(q))):
            if r.rstrip('/') in t:
                erreurs.append(f'question {i + 27} : « {r} » est écrit {ou}')
    c = html.unescape(m[1]).split()[0]
    if 'data-etiquette="$"' in q and mot(c, aides(q)):
        erreurs.append(f'question {i + 27} : son coup de pouce nomme la commande « {c} »')
memo = texte(re.search(r'<section class="td-memo">.*?</section>', s2, re.S)[0])
for x in ('kill', 'chmod', 'o+x', '*'):
    if x in memo:
        erreurs.append(f'feuille 2 : le mémo donne « {x} »')

# 5. lues comme Linux
for q in e1 + e2:
    if 'data-etiquette="$"' in q:
        if 'data-comparer="commande"' not in q or 'Linux distingue les majuscules' not in q:
            erreurs.append('réponse lue sans la casse, ou sans retour qui le dit : ' + consigne(q))

# 6. ses propres exemples
for q in e1:
    m = re.search(r'data-reponse="([^"]*)"', q.split('\n')[0])
    ex = re.search(r'Exemple : <code>(.*?)</code>', q)
    if not m or not ex:
        continue
    acceptees = html.unescape(m[1]).split('|')
    if texte(ex[1]) not in acceptees:
        erreurs.append(f'la page refuse son propre exemple : « {texte(ex[1])} »')
    casse = html.unescape(re.search(r'data-si="([^"]*)">Linux distingue', q)[1]).split('|')
    for r in acceptees:
        if r[0].upper() + r[1:] not in casse:
            erreurs.append(f'« {r[0].upper() + r[1:]} » est refusée sans dire pourquoi')

for e in erreurs:
    print('FAUX  :', e)
print(f'{len(e1)} + {len(e2)} questions à l\'écran, {len(lignes) + len(p1)} + {len(p2)} sur papier, {len(nums)} au corrigé : ' + (f'{len(erreurs)} erreur(s)' if erreurs else 'tout est juste'))
sys.exit(1 if erreurs else 0)
