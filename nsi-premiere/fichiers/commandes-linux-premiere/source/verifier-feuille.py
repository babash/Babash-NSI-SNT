#!/usr/bin/env python3
"""Contrôle la feuille « Commandes Linux » (1re NSI) : une seule numérotation, aucune réponse donnée ailleurs.

Usage : python3 -I verifier-feuille.py [page.html [corrige.html]]
1. Écran, papier et corrigé ont les mêmes numéros, et deux jumelles la même consigne (1 à 14).
2. Aucun texte ne cite un numéro de question.
3. La réponse d'une question à réponse courte (toutes les variantes acceptées) n'est écrite nulle part hors de sa
   propre question (corrections exclues : elles ne se voient qu'après la réponse), ni dans ses coups de pouce.
4. Un retour d'une question 1 à 14 ne nomme pas la commande d'une question suivante.
Code de sortie : 0 si tout est juste, 1 sinon.
"""
import html, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
page = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', 'commandes-premiere-eleve.html')
corrige = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, '..', 'commandes-premiere-corrige.html')
erreurs = []


def texte(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


s = re.sub(r'<!--.*?-->', '', open(page, encoding='utf-8').read().split('<main', 1)[1], flags=re.S)
sans_corr = re.sub(r'<div class="td-correction">.*?</div>', '', s, flags=re.S)
sections = re.findall(r'<section class="td-q".*?</section>', s, re.S)
consigne = lambda q: texte(re.search(r'<p class="td-consigne">(.*?)</p>', q, re.S)[1])
ecran = [q for q in sections if 'data-support="papier"' not in q.split('>')[0]]
papier = [q for q in sections if 'data-support="ecran"' not in q.split('>')[0]]

# 1. numérotation
if len(ecran) != len(papier):
    erreurs.append(f'{len(ecran)} questions à l\'écran, {len(papier)} sur papier')
for n, (e, p) in enumerate(zip(ecran, papier), 1):
    if n <= 14 and consigne(e) != consigne(p):
        erreurs.append(f'question {n} : consignes différentes : {consigne(e)} / {consigne(p)}')
nums = [int(x) for x in re.findall(r'<strong>(\d+)\.</strong>', open(corrige, encoding='utf-8').read())]
if nums != list(range(1, len(ecran) + 1)):
    erreurs.append(f'numéros du corrigé : {nums}')
if f'{len(ecran)} questions' not in texte(s):
    erreurs.append('le nombre de questions annoncé est faux')

# 2. renvois à un numéro
visibles = texte(s) + ' ' + ' '.join(html.unescape(x) for x in re.findall(r'data-retour="([^"]*)"', s))
for m in re.finditer(r'(?i)(question|exercice|ex\.|q\.?)\s*n?°?\s*\d+|\b[1-3]\.[1-4]\b', visibles):
    erreurs.append('renvoi à un numéro : ' + visibles[max(0, m.start() - 30):m.end() + 20])

# 3. réponses écrites ailleurs (les réponses d'un ou deux mots courants, « nsi », ne se cherchent pas ainsi)
for q in ecran:
    m = re.search(r'data-reponse="([^"]*)"', q.split('\n')[0])
    if not m:
        continue
    nom = re.search(r'id="([^"]*)"', q)[1]
    q_sans = re.sub(r'<div class="td-correction">.*?</div>', '', q, flags=re.S)
    dehors = sans_corr.replace(q_sans, ' ')
    dehors = texte(dehors) + ' ' + ' '.join(html.unescape(x) for x in re.findall(r'data-retour="([^"]*)"', dehors))
    aides = ' '.join(texte(a) for a in re.findall(r'<p class="td-aide">(.*?)</p>', q, re.S))
    for r in dict.fromkeys(x.rstrip('/') for x in html.unescape(m[1]).split('|')):
        morceaux = [r] + ([x for x in r.split() if x.count('/') >= 3])      # une moitié de réponse (un chemin long)
        for x in dict.fromkeys(morceaux):
            if len(x) < 6:
                continue
            if x in dehors:
                erreurs.append(f'{nom} : « {x} » est écrit ailleurs sur la feuille')
            if x in aides:
                erreurs.append(f'{nom} : « {x} » est dans son coup de pouce')

# 4. un retour ne nomme pas la commande d'une question suivante
cmds = ['pwd', 'ls', None, r'cd \.\.', 'cd ~', 'cat', 'grep', 'man', 'touch', 'mkdir', 'cp', 'mv', 'rm', 'sudo']
for i, q in enumerate(ecran[:14]):
    for ret in re.findall(r'data-retour="([^"]*)"', q):
        for j in range(i + 1, 14):
            if cmds[j] and re.search(r"c'est " + cmds[j] + r'(?![\w-])|: ' + cmds[j] + r'\.', html.unescape(ret)):
                erreurs.append(f'q{i + 1} : son retour donne la réponse de q{j + 1} : {html.unescape(ret)}')
        if i < 2 and re.search(r"c'est cd\.", html.unescape(ret)):
            erreurs.append(f'q{i + 1} : son retour donne la réponse de q3 : {html.unescape(ret)}')

for e in erreurs:
    print('FAUX  :', e)
print(f'{len(ecran)} questions à l\'écran, {len(papier)} sur papier, {len(nums)} au corrigé : ' + (f'{len(erreurs)} erreur(s)' if erreurs else 'tout est juste'))
sys.exit(1 if erreurs else 0)
