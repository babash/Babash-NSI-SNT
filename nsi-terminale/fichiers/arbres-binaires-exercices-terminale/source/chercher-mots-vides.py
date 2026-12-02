#!/usr/bin/env python3
"""Cherche, dans toutes les pages de TD en ligne, les questions dont la consigne dit quel mot écrire quand il n'y a
rien (« écris rien », « aucun », « vide », « None »…) ou dit de laisser une case vide, et contrôle que la correction
du moteur accepte ce mot (mêmes comparaisons que assets/td-en-ligne.js : texte, code, casse).

Usage (à la racine du dépôt) :
    python3 -I nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/chercher-mots-vides.py . [chemins…]
"""
import re, sys, unicodedata, pathlib
from bs4 import BeautifulSoup

MOTS_VIDES = ['rien', 'aucun', 'aucune', 'vide', 'néant', 'neant', 'none', 'personne', '-', '∅', 'pas de']
RE_CONSIGNE = re.compile(
    r"(?:écri[st]|ecri[st]|écrire|tape|note|mets|réponds|indique)\s+(?:le mot\s+|alors\s+)?"
    r"(?:<code>\s*([^<]{1,12}?)\s*</code>|«\s*([^»]{1,12}?)\s*»|\"([^\"]{1,12})\"|(rien|aucun|aucune|vide|néant|None|personne))",
    re.I)
RE_LAISSE_VIDE = re.compile(r"laisse[rz]?\s+(?:la\s+|les\s+|cette\s+)?(?:case|cases|ligne)?\s*vides?", re.I)


def sans_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def norm_texte(s):
    s = sans_accents(s).lower()
    s = re.sub(r"[‘’“”«»\"]", "'", s)
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"[.!]$", "", s).strip()


def norm_code(s):
    s = re.sub(r"[‘’“”]", "'", s).replace('"', "'").strip()
    out, dans = '', False
    for c in s:
        if c == "'":
            dans = not dans
        if not dans and c.isspace():
            continue
        out += c
    return out


def egal(rep, att, mode, tol):
    if mode == 'code':
        x, y = norm_code(rep), norm_code(att)
        if 'casse' in tol:
            x, y = x.lower(), y.lower()
        return x == y
    if mode in ('liste', 'ensemble', 'commande', 'exact'):
        return rep.strip().lower() == att.strip().lower() if mode != 'exact' else rep.strip() == att.strip()
    return norm_texte(rep) == norm_texte(att)


def attribut_herite(n, nom):
    while n is not None and hasattr(n, 'get'):
        v = n.get(nom)
        if v is not None:
            return v
        n = n.parent
    return None


def est_vide(alt):
    return norm_texte(alt) in [norm_texte(m) for m in MOTS_VIDES] or alt.strip() in ('None', '_', '0', '')


def cases_trous(q):
    pre = q.select_one('pre.td-code')
    if not pre:
        return []
    return [m.split('|') for m in re.findall(r"\[\[(.*?)\]\](?!\])", pre.get_text())]


def analyser(chemin, racine):
    soup = BeautifulSoup(chemin.read_text(encoding='utf-8'), 'html.parser')
    trouves = []
    for q in soup.select('section.td-q'):
        typ = q.get('data-type')
        if typ not in ('courte', 'trous'):
            continue
        consigne = ' '.join(str(c) for c in q.select('.td-consigne'))
        # le paragraphe juste avant la question (consigne commune d'un groupe)
        prec = q.find_previous_sibling('p')
        contexte = consigne + (' ' + str(prec) if prec is not None else '')
        mots = []
        for m in RE_CONSIGNE.finditer(contexte):
            w = next(g for g in m.groups() if g)
            if est_vide(w) or norm_texte(w) in [norm_texte(x) for x in MOTS_VIDES]:
                mots.append(w)
        laisse_vide = bool(RE_LAISSE_VIDE.search(BeautifulSoup(contexte, 'html.parser').get_text()))
        if not mots and not laisse_vide:
            continue
        mode = (attribut_herite(q, 'data-comparer') or ('code' if typ == 'trous' else 'texte'))
        tol = (attribut_herite(q, 'data-tolerer') or '').split()
        if typ == 'courte':
            groupes = [q.get('data-reponse', '').split('|')]
        else:
            groupes = [c for c in cases_trous(q) if any(est_vide(a) for a in c)]
        if not groupes:
            continue   # la consigne prévoit le cas « rien », mais aucune réponse attendue n'est vide : rien à contrôler
        for alts in groupes:
            if typ == 'courte' and not any(est_vide(a) for a in alts):
                continue
            for w in mots:
                for essai in (w, w.capitalize(), w.upper()):
                    if not any(egal(essai, a, mode, tol) for a in alts):
                        trouves.append((q.get('id'), typ, mode, '+'.join(tol), f'« {essai} » refusé', alts))
            if laisse_vide and not any(a == '' for a in alts):
                trouves.append((q.get('id'), typ, mode, '+'.join(tol), 'case vide refusée, la consigne dit de laisser vide', alts))
    return [(str(chemin.relative_to(racine)),) + t for t in trouves]


def main():
    racine = pathlib.Path(sys.argv[1]).resolve()
    chemins = [pathlib.Path(p).resolve() for p in sys.argv[2:]] or sorted(
        p for p in racine.rglob('*.html') if '.git' not in p.parts and 'class="td-q' in p.read_text(encoding='utf-8', errors='ignore'))
    total = 0
    for c in chemins:
        for t in analyser(c, racine):
            total += 1
            print(' | '.join(str(x) for x in t[:6]), '| réponses permises :', '|'.join(t[6]))
    print(f'{len(chemins)} pages lues ; {total} défaut(s).')


if __name__ == '__main__':
    main()
