#!/usr/bin/env python3
"""Contrôle la feuille « Commandes Linux » (1re NSI) : une seule numérotation, aucune réponse donnée ailleurs.

Usage : python3 -I verifier-feuille.py [page.html [corrige.html]]
1. Écran, papier et corrigé ont les mêmes numéros ; chaque ligne des trois tableaux papier (1 à 14) porte la commande et
   l'exemple de la question d'écran de même numéro ; aucune commande n'y a d'espace qui permette de la couper.
2. Aucun texte ne cite un numéro de question.
3. La réponse d'une question à réponse courte (toutes les variantes acceptées) n'est écrite nulle part hors de sa
   propre question (corrections exclues : elles ne se voient qu'après la réponse), ni dans ses coups de pouce.
4. Un retour d'une question 1 à 14 ne nomme pas la commande d'une question suivante.
5. Un énoncé des questions 15 à 23 ne dit pas ce que fait une commande des tableaux tout en la citant (15 : « pwd » ;
   16 : « cp » ; 17 : « créer » avec « touch »).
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
lignes = re.findall(r'<tr><th scope="row">(\d+)</th><td>(.*?)</td><td></td><td>(.*?)</td></tr>', s)
depart = re.search(r'data-premiere-question-papier="(\d+)"', open(page, encoding='utf-8').read())
if [int(l[0]) for l in lignes] != list(range(1, 15)):
    erreurs.append(f'tableaux papier : lignes {[l[0] for l in lignes]}, attendu 1 à 14')
if not depart or int(depart[1]) != len(lignes) + 1:
    erreurs.append('data-premiere-question-papier ne suit pas les tableaux')
if len(ecran) != len(lignes) + len(papier):
    erreurs.append(f'{len(ecran)} questions à l\'écran, {len(lignes) + len(papier)} sur papier')
for (n, commande, exemple), e in zip(lignes, ecran):
    c = consigne(e)
    if f'Que fait la commande {texte(commande)} ?' not in c:
        erreurs.append(f'question {n} : le papier dit « {texte(commande)} », l\'écran « {c} »')
    for x in re.findall(r'<code>(.*?)</code>', exemple):
        if texte(x) not in c:
            erreurs.append(f'question {n} : exemple papier absent de l\'écran : {texte(x)}')
    for x in re.findall(r'<code>(.*?)</code>', commande + exemple):
        if ' ' in x:
            erreurs.append(f'question {n} : « {x} » peut se couper en fin de ligne (espace insécable attendue)')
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
            if len(x) < 6 or '(D)' in x:      # « nsi/ (D) » : le nom tel que l'arborescence le montre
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

# 5. les énoncés 15 à 17
for nom, interdit in (('q15', r'\bpwd\b'), ('q16', r'\$ cp|\bcp\b'), ('q17', r'(?i)\bcré')):
    q = next(x for x in ecran if f'id="{nom}"' in x.split('\n')[0])
    etiquette = re.search(r'data-etiquette="([^"]*)"', q)
    enonce = consigne(q) + ' ' + (etiquette[1] if etiquette else '') + ' ' + ' '.join(texte(a) for a in re.findall(r'<p class="td-aide">(.*?)</p>', q, re.S))
    if re.search(interdit, enonce):
        erreurs.append(f'{nom} : son énoncé donne la réponse d\'une question 1 à 14 : {enonce}')

for e in erreurs:
    print('FAUX  :', e)
print(f'{len(ecran)} questions à l\'écran, {len(lignes) + len(papier)} sur papier, {len(nums)} au corrigé : ' + (f'{len(erreurs)} erreur(s)' if erreurs else 'tout est juste'))
sys.exit(1 if erreurs else 0)
