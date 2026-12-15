#!/usr/bin/env python3
"""Banques du Calendrier : les aides qui citent un nom absent du code de leur question.

Usage : python3 -I calendrier/exercices/outils/aides_orphelines.py calendrier/exercices/py-boucles.json [...]

Quand le code d'une question change, son coup de pouce, son explication ou un retour peut
continuer de citer une variable ou une fonction qui n'y est plus (« Calcule f(i) » alors que
le code n'a plus de f). Ce script le signale, question par question :
- un nom suivi de « ( » (un appel : f(i), plus_grand(…)) qui n'est ni dans le code de la
  question ni une fonction de Python ;
- un nom de variable ou de fonction d'un autre programme de la même banque (s, total, prix…),
  absent du code de la question ; un mot français qui sert aussi de nom de variable (« le prix »)
  est signalé aussi : c'est voulu, c'est le défaut le plus courant ; on relit et, si le mot est
  pris dans son sens courant, on l'ajoute à la liste `PROSE` de la banque (ci-dessous).
Textes relus : aides, explication, retours, but, consigne, texte (vrai ou faux).
Code de la question : son préambule (T408), code, lignes (trous compris), corrections, pièces, paires, verifier,
et le texte d'un vrai ou faux sans code (il porte alors le code).
Les textes déjà relus un à un et jugés justes (« le produit », « 3 x 4 », « bus ») sont dans
`aides_orphelines.relus.json`, avec leur texte exact : un texte relu qui change redevient signalé.
Après relecture, `--relus` réécrit cette liste avec les signalements du moment.

Sortie : une ligne par texte signalé et pas encore relu ; code de retour 1 s'il y en a un.
"""
import builtins
import json
import os
import keyword
import re
import sys
import tokenize
import io

NOM = re.compile(r"(?<![\w.-])([A-Za-z_][A-Za-z0-9_]*)(?![\w'’-])")
FOIS = re.compile(r'(?<=[\d)]) x (?=[\w(])|(?<=\w) x (?=[\d(])')   # « 3 x 4 », « 2 x n » : le signe fois
# Les mots d'une construction, qui demandent la construction dans le code de la question.
CONSTRUCTIONS = (('boucle', r'\b(for|while)\b'), ('fonction', r'\bdef\b|\b[a-z_]\w*\('),
                 ('liste', r'\['), ('return', r'\breturn\b'), ('if', r'\bif\b'))
APPEL = re.compile(r'(?<![\w.])([A-Za-z_][A-Za-z0-9_]*)\(')
PYTHON = set(dir(builtins)) | set(keyword.kwlist) | {
    'append', 'pop', 'keys', 'values', 'items', 'upper', 'lower', 'split', 'join', 'replace',
    'count', 'index', 'sort', 'insert', 'remove', 'end', 'sep', 'self'}
# Mots de la langue qui servent aussi de noms dans un programme de la banque, mais que les
# aides emploient presque toujours dans leur sens courant (verbes, mots de la consigne) :
# on les laisse passer. Les noms qui désignent une quantité (prix, somme, total, compteur…)
# et les noms d'une lettre restent signalés : c'est là que l'aide devient fausse.
PROSE = {'fonction', 'tour', 'tours', 'renvoie', 'fois', 'code', 'ligne', 'lignes', 'plus', 'lettre',
         'fin', 'premier', 'nombre', 'mot', 'compte', 'nom', 'ajoute', 'ajouter', 'reste', 'entre',
         'contient', 'trouve', 'suite', 'envers', 'rebours', 'chiffres', 'a', 'y'}


def bouts_de_code(q, strict=False):
    """Le code de la question ; strict : seulement ce qui est sûrement du Python (pour le vocabulaire)."""
    out = []
    for k in ('_preambule', 'code', 'verifier'):
        if isinstance(q.get(k), str):
            out.append(q[k])
    for k in ('lignes', 'corrections'):
        out += [x for x in q.get(k, []) if isinstance(x, str)]
    for t in q.get('trous', []):
        out += t.get('options', [])
    if strict:
        return out
    for p in q.get('paires', []):
        out += [x for x in p if isinstance(x, str)]
    if 'options' in q and 'code' in q:
        out += q['options']
    if q.get('texte') and not q.get('code'):
        out.append(q['texte'])
    return out


def code_juste(q):
    """Le programme juste de la question : trous remplis, ligne fautive corrigée."""
    if isinstance(q.get('code'), str):
        return q['code']
    lignes = list(q.get('lignes', []))
    if 'corrections' in q and isinstance(q.get('ligne'), int):
        lignes[q['ligne']] = q['corrections'][q['bonne']]
    texte = '\n'.join(lignes)
    for i, t in enumerate(q.get('trous', [])):
        texte = texte.replace('{' + str(i) + '}', t['options'][t['bonne']])
    return texte


# Le sens d'un record : « le plus grand » demande une comparaison > (ou >=) dans le programme juste,
# « le plus petit » une comparaison < (ou <=).
SENS = ((r'plus grand|maximum', r'>'), (r'plus petit|minimum', r'<'))


def textes(q):
    out = []
    for k in ('explication', 'but', 'consigne'):
        if isinstance(q.get(k), str):
            out.append((k, q[k]))
    if q.get('texte') and q.get('code'):
        out.append(('texte', q['texte']))
    for i, a in enumerate(q.get('aides', [])):
        out.append((f'aide {i + 1}', a))
    for i, r in enumerate(q.get('retours', [])):
        out.append((f'retour {i + 1}', r))
    return out


def noms(s):
    return set(NOM.findall(s))


def noms_du_code(s):
    """Les noms d'un bout de code, hors chaînes et commentaires (un fragment suffit)."""
    out = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(s.replace('{', ' ').replace('}', ' ') + '\n').readline):
            if tok.type == tokenize.NAME:
                out.add(tok.string)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        out = {m for m in noms(re.sub(r'(["\']).*?\1', ' ', s))}
    return out


def avec_preambule(e, q):
    """La question, avec le code de son préambule (le sien, ou celui de l'exercice ; T408) sous la clé _preambule."""
    p = q['preambule'] if 'preambule' in q else e.get('preambule')
    return dict(q, _preambule=p['code']) if isinstance(p, dict) and isinstance(p.get('code'), str) else q


def relire(chemin, prose=PROSE, autres=()):
    banque = json.load(open(chemin, encoding='utf-8'))
    vocabulaire = set()
    for e in [e for c in (chemin, *autres) for e in json.load(open(c, encoding='utf-8'))['exercices']]:
        for niv in e['niveaux']:
            for q in niv['items']:
                q = avec_preambule(e, q)
                for b in bouts_de_code(q, strict=True):
                    vocabulaire |= noms_du_code(b)
                if q.get('executer') or e.get('executer'):
                    for p in q.get('paires', []):
                        vocabulaire |= noms_du_code(p[0])
    vocabulaire -= PYTHON
    signale = []
    for e in banque['exercices']:
        for ni, niv in enumerate(e['niveaux']):
            for qi, q in enumerate(niv['items']):
                q = avec_preambule(e, q)
                code = '\n'.join(bouts_de_code(q))
                presents = set().union(*[noms_du_code(b) for b in bouts_de_code(q)]) | noms(code)
                for champ, t in textes(q):
                    t_nu = FOIS.sub(' * ', t)
                    manques = set()
                    for f in APPEL.findall(t_nu):
                        if f not in presents and f not in PYTHON:
                            manques.add(f + '(')
                    for m in noms(t_nu):
                        if m in vocabulaire and m not in presents and m not in prose:
                            manques.add(m)
                    for mot, motif in CONSTRUCTIONS:
                        if champ != 'texte' and re.search(r'\b' + mot + r's?\b', t, re.I) \
                                and not re.search(motif, code):
                            manques.add('« ' + mot + ' » sans ' + mot + ' dans le code')
                    juste = code_juste(q)
                    if juste and re.search(r'\bif\b|\bwhile\b', juste):
                        for mots, signe in SENS:
                            if re.search(r'\b(' + mots + r')\b', t) and signe not in juste:
                                manques.add('« ' + re.search(mots, t).group(0) + ' » sans ' + signe + ' dans le code')
                    if manques:
                        signale.append(f"{e['id']} N{ni + 1} Q{qi + 1} ({e['type']}, {champ}) : "
                                       f"{', '.join(sorted(manques))} | {t}")
    return signale


RELUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aides_orphelines.relus.json')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tout = []
    for c in args:
        tout += relire(c, autres=[a for a in args if a != c])
    if '--relus' in sys.argv:
        relus = {}
        for ligne in tout:
            cle, texte = ligne.split(' | ', 1)
            relus[cle.split(' : ')[0]] = texte
        json.dump(relus, open(RELUS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        print(f'{len(relus)} texte(s) relu(s) écrits dans {os.path.basename(RELUS)}')
        sys.exit(0)
    relus = json.load(open(RELUS, encoding='utf-8')) if os.path.exists(RELUS) else {}
    nouveaux = [l for l in tout if relus.get(l.split(' | ', 1)[0].split(' : ')[0]) != l.split(' | ', 1)[1]]
    print('\n'.join(nouveaux))
    print(f'{len(tout)} texte(s) signalé(s), dont {len(tout) - len(nouveaux)} déjà relu(s) : '
          f'{len(nouveaux)} à relire', file=sys.stderr)
    sys.exit(1 if nouveaux else 0)
