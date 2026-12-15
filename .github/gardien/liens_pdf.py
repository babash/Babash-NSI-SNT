#!/usr/bin/env python3
"""Les liens des PDF de TD : cliquables, publics, et vers ce qui existe (Gardien T373, 15 décembre 2026).

Décision de l'enseignant du 15/12 (« Rétablir les liens ») : dans un PDF de TD, la licence et « Code source sur
GitHub » sont des liens cliquables, à une adresse complète et publique (règle N1 : un lien relatif deviendrait une
adresse locale). imprimer-td.py les pose ; cet outil les relit dans le PDF, sans navigateur.

Usage (à la racine du dépôt) :
  python3 -I .github/gardien/liens_pdf.py fichier.pdf [autre.pdf …]
  python3 -I .github/gardien/liens_pdf.py --diff origin/main...origin/<branche>   (les PDF que la branche ajoute ou change)
  --depot DOSSIER : le dépôt où chercher les fichiers visés (défaut : le dossier courant)
  --tout          : liste aussi les autres adresses (non vérifiées)

Pour chaque PDF : chaque annotation de lien (pikepdf) et le texte imprimé sous elle (pdftotext -bbox).
- licence : un lien vers https://creativecommons.org/licenses/by-sa/4.0/… posé sur « CC BY-SA 4.0 », sur CHAQUE page ;
- code source : au moins un lien https://github.com/babash/Babash-NSI-SNT/(tree|blob)/main/<chemin>, <chemin> existe
  dans le dépôt, et l'adresse imprimée (github.com/…, lue dans le texte du PDF) est celle du lien ;
- site : un lien https://babash.github.io/Babash-NSI-SNT/<chemin> vise un fichier du dépôt ;
- aucun lien local (localhost, 127.x, 0.0.0.0, [::1], file:) ni relatif, aucune ancienne adresse de dépôt
  (scripts/depots-renommes/, casse comprise).
Les autres adresses (quizz-nsi, sujets du bac…) ne sont pas vérifiées : babash.github.io est injoignable depuis les
sessions, et « Vérifier le site » contrôle les liens en ligne.
Code de sortie : 0 sans défaut, 1 sinon.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

LICENCE = re.compile(r'^https://creativecommons\.org/licenses/by-sa/4\.0/?(?:deed\.fr/?)?$')
LOCAL = re.compile(r'^(?:https?://(?:localhost|127\.\d+\.\d+\.\d+|0\.0\.0\.0|\[::1\])(?::\d+)?(?:/|$)|file:)', re.I)
GITHUB = re.compile(r'^https://github\.com/babash/Babash-NSI-SNT/(?:tree|blob)/main/(.+)$')
SITE = 'https://babash.github.io/Babash-NSI-SNT/'


def mots(pdf):
    """Les mots de chaque page : (hauteur de la page, [(x0, y0, x1, y1, mot)]), origine en haut."""
    x = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    pages = []
    for l in x.splitlines():
        m = re.search(r'<page width="[\d.]+" height="([\d.]+)"', l)
        if m:
            pages.append((float(m.group(1)), []))
            continue
        m = re.search(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', l)
        if m and pages:
            pages[-1][1].append(tuple(float(m.group(i)) for i in range(1, 5)) + (m.group(5).replace('&amp;', '&'),))
    return pages


def sous(rect, h, liste):
    """Le texte imprimé sous un rectangle de lien (coordonnées du PDF, origine en bas)."""
    x0, y0, x1, y1 = rect
    return ' '.join(w[4] for w in liste
                    if x0 - 1 <= (w[0] + w[2]) / 2 <= x1 + 1 and h - y1 - 1 <= (w[1] + w[3]) / 2 <= h - y0 + 1)


def existe(depot, chemin):
    chemin = unquote(chemin).split('#')[0].split('?')[0].strip('/')
    return os.path.exists(os.path.join(depot, chemin or 'index.html'))


def anciens(depot):
    noms = []
    for f in glob.glob(os.path.join(depot, 'scripts', 'depots-renommes', '*.json')):
        try:
            noms.append(json.load(open(f, encoding='utf-8'))['ancien'])
        except (ValueError, KeyError):
            pass
    return noms


def controler(pdf, depot, vieux):
    import pikepdf
    liens, defauts = [], []
    pages = mots(pdf)
    with pikepdf.open(pdf) as d:
        n = len(d.pages)
        for k, page in enumerate(d.pages):
            for a in page.obj.get('/Annots', None) or []:
                if a.get('/Subtype') != pikepdf.Name.Link:
                    continue
                act = a.get('/A')
                if act is None or act.get('/URI') is None:
                    continue                                   # lien interne au PDF : rien à vérifier
                h, liste = pages[k] if k < len(pages) else (0, [])
                liens.append((k + 1, str(act.get('/URI')), sous([float(v) for v in a.get('/Rect')], h, liste)))
    for p, u, texte in liens:
        if LOCAL.match(u) or not re.match(r'^(?:https?|mailto):', u):
            defauts.append(f'p. {p} : lien local ou relatif : {u}')
        elif any(re.search(r'(?:github\.io|github\.com/babash)/' + re.escape(v) + r'(?:[/?#]|$)', u) for v in vieux):
            defauts.append(f'p. {p} : ancienne adresse de dépôt : {u}')
        elif 'creativecommons.org' in u:
            if not LICENCE.match(u):
                defauts.append(f'p. {p} : licence inattendue : {u}')
            elif 'CC BY-SA 4.0' not in texte:
                defauts.append(f'p. {p} : lien de la licence hors de « CC BY-SA 4.0 » (« {texte} »)')
        elif u.startswith('https://github.com/babash/Babash-NSI-SNT/'):
            m = GITHUB.match(u)
            if not m:
                defauts.append(f'p. {p} : adresse GitHub inattendue : {u}')
            elif not existe(depot, m.group(1)):
                defauts.append(f'p. {p} : code source absent du dépôt : {m.group(1)}')
        elif u.startswith(SITE):
            chemin = urlsplit(u).path[len(urlsplit(SITE).path):]
            if not existe(depot, chemin + ('index.html' if chemin.endswith('/') else '')):
                defauts.append(f'p. {p} : fichier du site absent du dépôt : {chemin}')
    lic = sorted({p for p, u, _ in liens if LICENCE.match(u)})
    if lic != list(range(1, n + 1)):
        manque = sorted(set(range(1, n + 1)) - set(lic))
        defauts.append(f'licence non liée p. {", ".join(map(str, manque))}')
    gh = sorted({u for _, u, _ in liens if GITHUB.match(u)})
    if not gh:
        defauts.append('aucun lien « Code source sur GitHub »')
    plat = re.sub(r'\s+', '', subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout)
    for u in gh:
        if u.replace('https://', '').rstrip('/') not in plat:
            defauts.append(f'adresse du code source non imprimée telle quelle : {u}')
    autres = sorted({u for _, u, _ in liens if not LICENCE.match(u) and not GITHUB.match(u)})
    return n, liens, lic, gh, autres, defauts


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('pdf', nargs='*')
    a.add_argument('--diff', help='BASE...TETE : les PDF que la branche ajoute ou change')
    a.add_argument('--depot', default='.')
    a.add_argument('--tout', action='store_true')
    o = a.parse_args()
    depot = os.path.abspath(o.depot)
    pdfs = list(o.pdf)
    if o.diff:
        x = subprocess.run(['git', '-C', depot, 'diff', '--name-only', '--diff-filter=AM', o.diff],
                           capture_output=True, text=True, check=True).stdout.split('\n')
        pdfs += [p for p in x if p.endswith('.pdf')]
    if not pdfs:
        a.error('aucun PDF')
    vieux = anciens(depot)
    total = pages = liees = 0
    for pdf in pdfs:
        chemin = pdf if os.path.isabs(pdf) else os.path.join(depot, pdf)
        n, liens, lic, gh, autres, defauts = controler(chemin, depot, vieux)
        pages += n
        liees += len(lic)
        total += len(defauts)
        print(f'{pdf} : {n} page(s), {len(liens)} lien(s), licence liée sur {len(lic)} page(s), '
              f'code source : {", ".join(gh) or "aucun"}' + (f' ; {len(defauts)} défaut(s)' if defauts else ''))
        for d in defauts:
            print('  - ' + d)
        if o.tout:
            for u in autres:
                print('    autre adresse (non vérifiée) : ' + u)
    print(f'Bilan : {len(pdfs)} PDF, {pages} page(s), licence liée sur {liees} ; {total} défaut(s).')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
