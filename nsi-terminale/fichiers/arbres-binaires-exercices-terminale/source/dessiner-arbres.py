#!/usr/bin/env python3
"""Dessine les arbres des feuilles (SVG originaux) et les range dans les pages.

Usage, depuis la racine du dépôt :
  python3 -I nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/dessiner-arbres.py

Dans une page, un dessin est entre deux repères :
  <!--arbre:nom-->…<!--/arbre-->
Le script remplace ce qu'il y a entre eux par le dessin `nom` de FIGURES (ci-dessous).

Règles de dessin (les mêmes pour toutes les feuilles du chantier « arbres ») :
- une colonne par nœud, dans l'ordre infixe : l'enfant seul est toujours du côté où il est,
  et les clés d'un ABR se lisent triées de gauche à droite ;
- une ligne par profondeur ; cercles de 14 px de rayon, valeur au centre, en gras, 14 px (10,5 pt imprimé) ;
- tout en currentColor (encre du thème : clair, obscur, papier noir et blanc) ; tirets pour les annotations.
Babash - NSI Tani Malandi · CC BY-SA 4.0 (dessins) · MIT (ce script).
"""
import html
import os
import re
import sys

R = 14          # rayon d'un nœud
DX = 36         # écart horizontal entre deux colonnes
DY = 50         # écart vertical entre deux profondeurs
FONTE = 14      # taille du texte (px = unités du viewBox, dessin à l'échelle 1)


def lire(s):
    """'7(3(1,5(4,_)),9)' -> (valeur, gauche, droit) ; '_' = arbre vide."""
    s = s.replace(' ', '')
    pos = 0

    def arbre():
        nonlocal pos
        if s[pos] == '_':
            pos += 1
            return None
        m = re.match(r'[^(),]+', s[pos:])
        val = m.group(0)
        pos += len(val)
        g = d = None
        if pos < len(s) and s[pos] == '(':
            pos += 1
            g = arbre()
            if s[pos] == ',':
                pos += 1
                d = arbre()
            pos += 1  # ')'
        return (val, g, d)

    a = arbre()
    assert pos == len(s), s
    return a


def placer(a):
    """Positions : colonne = rang infixe, ligne = profondeur. Renvoie la liste des nœuds placés."""
    noeuds = []
    rang = [0]

    def visite(n, p, parent, cote):
        if n is None:
            return None
        v, g, d = n
        moi = {'v': v, 'p': p, 'parent': parent, 'cote': cote}
        moi['g'] = visite(g, p + 1, moi, 'g')
        moi['col'] = rang[0]
        rang[0] += 1
        moi['d'] = visite(d, p + 1, moi, 'd')
        noeuds.append(moi)
        return moi

    racine = visite(a, 0, None, None)
    return racine, noeuds


def decrire(n):
    """Texte d'accessibilité : « 7 a pour enfant gauche 3 et pour enfant droit 9 ; … »."""
    phrases = []

    def visite(m):
        if m is None:
            return
        g, d = m['g'], m['d']
        if g and d:
            phrases.append(f"{m['v']} a pour enfant gauche {g['v']} et pour enfant droit {d['v']}")
        elif g:
            phrases.append(f"{m['v']} a seulement un enfant gauche, {g['v']}")
        elif d:
            phrases.append(f"{m['v']} a seulement un enfant droit, {d['v']}")
        visite(g)
        visite(d)

    visite(n)
    return f"Arbre binaire de racine {n['v']} : " + ' ; '.join(phrases) + '.' if phrases else f"Arbre réduit à un nœud, {n['v']}."


def svg(spec, vides=False, niveaux=False, boites=(), notes=(), gras=(), marge_g=0, marge_d=0, titre=None, ox=0, nom=None, dx=None, dy=None):
    """Un arbre en SVG.
    vides : dessine les arbres vides (petits carrés en tirets) sous les nœuds ;
    niveaux : écrit « prof. 0 », « prof. 1 »… à gauche ;
    boites : [(valeur_racine_du_sous_arbre, étiquette, 'haut'|'bas')] : cadre en tirets autour d'un sous-arbre ;
    notes : [(valeur, texte, 'g'|'d'|'h'|'b')] : une étiquette reliée au nœud par un trait fin ;
    gras : valeurs des nœuds à cercle épais (un chemin de recherche, par exemple)."""
    DX_, DY_ = dx or DX, dy or DY
    racine, noeuds = placer(lire(spec))
    par_val = {n['v']: n for n in noeuds}
    hmax = max(n['p'] for n in noeuds)
    gauche = R + 4 + marge_g + (78 if niveaux else 0) + ox
    haut = R + 4 + (22 if any(b[2] == 'haut' for b in boites) else 0) + (20 if nom else 0)
    X = lambda n: gauche + n['col'] * DX_
    Y = lambda n: haut + n['p'] * DY_
    largeur = gauche + (len(noeuds) - 1) * DX_ + R + 4 + marge_d
    hauteur = haut + hmax * DY_ + R + 4 + (DY_ * 0.62 if vides else 0) + (24 if any(b[2] == 'bas' for b in boites) else 0)
    out = []
    traits, cercles, textes, tirets, fins = [], [], [], [], []
    for n in noeuds:
        for c in ('g', 'd'):
            e = n[c]
            if e:
                traits.append(f'<path d="M{X(n):.1f} {Y(n) + R:.1f}L{X(e):.1f} {Y(e) - R:.1f}"/>')
            elif vides:
                # l'arbre vide : un petit carré en tirets, en bas à gauche ou à droite du nœud
                cx = X(n) + (-DX_ * 0.42 if c == 'g' else DX_ * 0.42)
                cy = Y(n) + DY_ * 0.62
                tirets.append(f'<path d="M{X(n) + (-6 if c == "g" else 6):.1f} {Y(n) + R - 1:.1f}L{cx:.1f} {cy - 6:.1f}"/>')
                tirets.append(f'<rect x="{cx - 6:.1f}" y="{cy - 6:.1f}" width="12" height="12"/>')
        epais = ' stroke-width="3.2"' if n['v'] in gras else ''
        cercles.append(f'<circle cx="{X(n):.1f}" cy="{Y(n):.1f}" r="{R}"{epais}/>')
        t = html.escape(n['v'])
        taille = FONTE if len(n['v']) < 3 else FONTE - 2
        textes.append(f'<text x="{X(n):.1f}" y="{Y(n) + 5:.1f}" font-size="{taille}">{t}</text>')
    notes_txt = []
    if nom:
        notes_txt.append(f'<text x="2" y="15" text-anchor="start">{html.escape(nom)}</text>')
    if niveaux:
        for p in range(hmax + 1):
            notes_txt.append(f'<text x="{ox + 2}" y="{haut + p * DY_ + 5:.1f}" text-anchor="start" font-weight="400">prof. {p}</text>')
    for (v, lab, ou) in boites:
        # le sous-arbre de racine v : tous ses descendants
        sous = []

        def desc(m):
            if m:
                sous.append(m)
                desc(m['g'])
                desc(m['d'])
        desc(par_val[v])
        x1 = min(X(m) for m in sous) - R - 5
        x2 = max(X(m) for m in sous) + R + 5
        y1 = min(Y(m) for m in sous) - R - 5
        y2 = max(Y(m) for m in sous) + R + 5
        tirets.append(f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{x2 - x1:.1f}" height="{y2 - y1:.1f}" rx="10"/>')
        ty = y1 - 6 if ou == 'haut' else y2 + 16
        notes_txt.append(f'<text x="{(x1 + x2) / 2:.1f}" y="{ty:.1f}" font-weight="400">{html.escape(lab)}</text>')
    for (v, lab, ou) in notes:
        n = par_val[v]
        if ou == 'd':
            x0, y0, xt, yt, anc = X(n) + R + 2, Y(n), X(n) + R + 16, Y(n) + 5, 'start'
            fins.append(f'<path d="M{x0:.1f} {y0:.1f}H{xt - 3:.1f}"/>')
        elif ou == 'g':
            x0, y0, xt, yt, anc = X(n) - R - 2, Y(n), X(n) - R - 16, Y(n) + 5, 'end'
            fins.append(f'<path d="M{x0:.1f} {y0:.1f}H{xt + 3:.1f}"/>')
        elif ou == 'b':
            xt, yt, anc = X(n), Y(n) + R + 17, 'middle'
        else:
            xt, yt, anc = X(n), Y(n) - R - 6, 'middle'
        notes_txt.append(f'<text x="{xt:.1f}" y="{yt:.1f}" text-anchor="{anc}" font-weight="400" font-style="italic">{html.escape(lab)}</text>')
    # bornes réelles des étiquettes (largeur approchée : 0,55 em par caractère)
    for (v, lab, ou) in notes:
        n = par_val[v]
        w = len(lab) * FONTE * 0.55
        if ou == 'd':
            largeur = max(largeur, X(n) + R + 16 + w + 4)
        if ou == 'b':
            hauteur = max(hauteur, Y(n) + R + 22)
    largeur = round(largeur)
    hauteur = round(hauteur)
    desc = titre or ((nom + ' : ') if nom else '') + decrire(racine)
    out.append(f'<svg class="td-arbre" viewBox="0 0 {largeur} {hauteur}" width="{largeur}" height="{hauteur}" role="img" aria-label="{html.escape(desc)}">')
    out.append(f'<title>{html.escape(desc)}</title>')
    out.append('<g fill="none" stroke="currentColor" stroke-width="1.6">' + ''.join(traits) + '</g>')
    if tirets:
        out.append('<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-dasharray="4 3">' + ''.join(tirets) + '</g>')
    if fins:
        out.append('<g fill="none" stroke="currentColor" stroke-width="1">' + ''.join(fins) + '</g>')
    out.append('<g fill="none" stroke="currentColor" stroke-width="1.6">' + ''.join(cercles) + '</g>')
    out.append(f'<g fill="currentColor" font-family="inherit" font-size="{FONTE}" font-weight="700" text-anchor="middle">' + ''.join(textes) + ''.join(notes_txt) + '</g>')
    out.append('</svg>')
    return ''.join(out)


def tournoi():
    """Le tournoi de foot inter-classes (8 équipes) : un arbre binaire dont les feuilles sont les équipes
    et les autres nœuds les matchs (on y écrit l'équipe gagnante)."""
    feuilles = ['2de 1', '2de 2', '2de 3', '2de 4', '1re 1', '1re 2', 'Tle 1', 'Tle 2']
    tours = [feuilles, ['2de 2', '2de 4', '1re 1', 'Tle 2'], ['2de 4', '1re 1'], ['1re 1']]
    L, H, PX, PY = 54, 24, 60, 50
    largeur = PX * 8 + 4
    hauteur = PY * 3 + H + 6
    out, traits, cases, textes = [], [], [], []
    pos = {}
    for t, tour in enumerate(tours):
        n = len(tour)
        for k, nom in enumerate(tour):
            cx = 2 + PX * (2 ** t) * (k + 0.5)
            cy = 3 + (3 - t) * PY + H / 2
            pos[(t, k)] = (cx, cy)
            epais = ' stroke-width="2.6"' if t == 3 else ''
            cases.append(f'<rect x="{cx - L / 2:.1f}" y="{cy - H / 2:.1f}" width="{L}" height="{H}" rx="5"{epais}/>')
            textes.append(f'<text x="{cx:.1f}" y="{cy + 5:.1f}">{nom}</text>')
            if t:
                for e in (2 * k, 2 * k + 1):
                    ex, ey = pos[(t - 1, e)]
                    traits.append(f'<path d="M{cx:.1f} {cy + H / 2:.1f}L{ex:.1f} {ey - H / 2:.1f}"/>')
    desc = ("Tournoi de foot entre huit classes, dessiné comme un arbre binaire. En bas, les huit équipes : 2de 1, 2de 2, "
            "2de 3, 2de 4, 1re 1, 1re 2, Tle 1, Tle 2. Au-dessus, les quarts de finale, gagnés par 2de 2, 2de 4, 1re 1 et Tle 2 ; "
            "puis les demi-finales, gagnées par 2de 4 et 1re 1 ; en haut, la finale, gagnée par 1re 1.")
    out.append(f'<svg class="td-arbre" viewBox="0 0 {largeur} {hauteur:.0f}" width="{largeur}" height="{hauteur:.0f}" role="img" aria-label="{desc}"><title>{desc}</title>')
    out.append('<g fill="none" stroke="currentColor" stroke-width="1.6">' + ''.join(traits) + ''.join(cases) + '</g>')
    out.append('<g fill="currentColor" font-family="inherit" font-size="14" font-weight="700" text-anchor="middle">' + ''.join(textes) + '</g></svg>')
    return ''.join(out)


# Les arbres de référence du chantier (voir CONVENTIONS) et ceux des feuilles
R1 = 'A(B(D,E(G,_)),C(_,F))'                  # l'arbre des lettres, 7 nœuds (quiz, fiche)
R2 = '7(3(1,5(4,_)),9)'                       # l'arbre 7 (quiz)
R3 = '12(5(2,9),18(15,_))'                    # l'ABR 12 (quiz, fiche)
I = 'I(D(B,_),E(K(_,C),Z))'                   # l'arbre I de l'enseignant
A8 = '8(3(2,6(4,7)),10(_,14(13,_)))'          # l'ABR 8 de l'enseignant (sa clé 1 devient 2 : voir LISEZMOI)

FIGURES = {
    'tournoi': tournoi,
    # F1
    'f1-retenir': lambda: svg(R1, niveaux=True, dy=42, boites=[('B', 'sous-arbre gauche', 'bas')],
                              notes=[('A', 'racine', 'd'), ('F', 'feuille', 'd')],
                              titre="Arbre des lettres, annoté : racine A, à la profondeur 0 ; B et C à la profondeur 1 ; D, E et F à la profondeur 2 ; G, enfant gauche de E, à la profondeur 3. Feuilles : D, G et F. Le sous-arbre gauche de A est encadré : B, D, E et G. C a seulement un enfant droit, F."),
    'r1': lambda: svg(R1),
    'r2': lambda: svg(R2),
    'i': lambda: svg(I),
    'f1-auto': lambda: svg(R2, dy=42),
    'f1-dessin': lambda: svg('5(3(1,_),8)'),
    'f1-trois-a': lambda: svg('1(2,3)', dy=40, titre="Trois nœuds : une racine et ses deux enfants. Hauteur 1."),
    'f1-trois-b': lambda: svg('1(2(3,_),_)', dy=40, titre="Trois nœuds en une seule branche : 1, son enfant gauche 2, et l'enfant gauche de 2, 3. Hauteur 2."),
    # F2
    'f2-retenir': lambda: svg('5(3,8)', vides=True, notes=[('5', 'racine', 'd')],
                              titre="Arbre de trois nœuds : 5, avec 3 à gauche et 8 à droite. Sous 3 et sous 8, deux arbres vides chacun, dessinés en petits carrés : quatre arbres vides en tout."),
    'f2-auto': lambda: svg('6(4(_,5),9(8,_))', dy=42),
    'f2-trace': lambda: svg('5(3,8)'),
    'f2-r2': lambda: svg(R2),
    # F3
    'f3-retenir': lambda: svg(R1, dy=40),
    'f3-auto': lambda: svg('M(L,R(N(_,P),S))', dy=42),
    'f3-r2': lambda: svg(R2),
    'f3-i': lambda: svg(I),
    'f3-sortie': lambda: svg('2(1,3)'),
    # F4
    'f4-retenir': lambda: svg(R3, boites=[('5', 'clés < 12', 'bas'), ('18', 'clés > 12', 'bas')], notes=[('12', 'racine', 'h')],
                              titre="L'ABR 12 : racine 12 ; à gauche 5, avec 2 et 9 ; à droite 18, avec 15 à gauche. Le sous-arbre gauche (2, 5, 9) est encadré : clés plus petites que 12 ; le sous-arbre droit (15, 18) aussi : clés plus grandes que 12."),
    'f4-auto': lambda: svg('20(10(5,_),30(25(_,27),40))', dy=42),
    'f4-pas-abr': lambda: svg('12(5(2,14),18)', nom='Pas un ABR'),
    'f4-qa': lambda: svg('6(4(2,5),9(7,_))', nom='Arbre A', dx=30, dy=36, marge_d=30),
    'f4-qb': lambda: svg('6(4(2,5),9(10,12))', nom='Arbre B', dx=30, dy=36, marge_d=30),
    'f4-qc': lambda: svg('8(4(2,9),10(_,12))', nom='Arbre C', dx=30, dy=36),
    'f4-r3-chemin': lambda: svg(R3, gras=['12', '5', '9'], titre="L'ABR 12 ; le chemin de la recherche de 9 est en trait épais : 12, puis 5, puis 9."),
    'f4-a8': lambda: svg(A8),
    # F5
    'f5-retenir': lambda: svg(R3, gras=['12', '5', '9'], titre="L'ABR 12 ; le chemin de la recherche de 9 est en trait épais : 12, puis 5, puis 9."),
    'f5-auto': lambda: svg('40(20(10,30),50(_,60))', dy=42),
    'f5-filiforme': lambda: svg('2(_,5(_,9(_,12)))', titre="Arbre filiforme : 2, puis 5 à sa droite, puis 9 à droite de 5, puis 12 à droite de 9. Une seule branche."),
    'f5-r3': lambda: svg(R3),
}


def norm_code(t):
    """Comme normCode du moteur (assets/td-en-ligne.js) : guillemets équivalents, espaces ignorés hors des chaînes."""
    t = t.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', "'").replace('\u201d', "'").replace('"', "'").strip()
    out, dans = '', False
    for c in t:
        if c == "'":
            dans = not dans
        if not dans and c.isspace():
            continue
        out += c
    return out


def norm_texte(t):
    """Comme normTexte du moteur : accents retirés, minuscules, espaces réduits, point final retiré."""
    import unicodedata
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn').lower()
    t = re.sub(r'[\u2018\u2019\u201c\u201d\u00ab\u00bb"]', "'", t)
    t = re.sub(r'\s+', ' ', t.replace('\u00a0', ' ').replace('\u202f', ' ')).strip()
    return re.sub(r'[.!]$', '', t).strip()


def est_nombres(v):
    return all(re.fullmatch(r'-?\d+', x) for x in v)


def variantes(suite, niveaux=None):
    """Les écritures acceptées d'une suite de valeurs (un parcours, un chemin, des feuilles).
    Des lettres (comparées en mode « code », espaces ignorés) : avec ou sans espaces, virgules, tirets, points-virgules,
    flèches, barres, « et » avant la dernière, en liste Python, en minuscules.
    Des nombres (comparés en mode « texte ») : les mêmes séparateurs, mais jamais collés (« 2010 » n'est pas « 20 10 »).
    niveaux : « 8 / 3 10 / 2 6 14 » (un parcours en largeur écrit niveau par niveau) ajoute ces écritures."""
    v = suite.split()
    formes = []
    if est_nombres(v):
        seps = (' ', ', ', ',', ' - ', '-', ' ; ', '; ', ';', ' / ', '/', ' → ', '→')
        for sep in seps:
            formes.append(sep.join(v))
        if len(v) >= 2:
            for sep in (', ', ' ', ','):
                formes.append(sep.join(v[:-1]) + ' et ' + v[-1])
        formes += ['[' + ', '.join(v) + ']', '[' + ','.join(v) + ']']
        if niveaux:
            lv = [x.split() for x in niveaux.split('/')]
            for sn in (' / ', '/', ' ; ', '; '):
                for sv in (' ', ', ', ','):
                    formes.append(sn.join(sv.join(n) for n in lv))
        # le moteur lit « 1 3 13 » comme le nombre 1313 (il retire les espaces d'un nombre) : une suite qu'un
        # autre ordre des mêmes valeurs écrirait pareil sans espace serait acceptée à tort ; on la refuse ici
        import itertools
        if len(v) <= 9:
            for perm in itertools.permutations(v):
                if list(perm) != v and ''.join(perm) == ''.join(v):
                    raise SystemExit(f'Suite ambiguë sans espaces (le moteur colle les chiffres) : {suite} et {" ".join(perm)}')
        vues, res = set(), []
        for f in formes:
            k = norm_texte(f)
            if k not in vues:
                vues.add(k)
                res.append(f)
        return '|'.join(html.escape(x, quote=True) for x in res)
    for jeu in ([v, [x.lower() for x in v]] if any(x.isalpha() for x in v) else [v]):
        for sep in ('', ',', '-', ';', '→', '/'):
            formes.append(sep.join(jeu))
        formes.append(','.join(jeu) + ',')
        formes.append(''.join(jeu) + '.')
        formes.append('-'.join(jeu) + '-')
        if len(jeu) >= 2:
            formes.append(','.join(jeu[:-1]) + 'et' + jeu[-1])
            formes.append(''.join(jeu[:-1]) + 'et' + jeu[-1])
        formes.append('[' + ','.join("'" + x + "'" for x in jeu) + ']')
        formes.append('[' + ','.join(jeu) + ']')
        if niveaux:
            lv = [x.split() for x in niveaux.split('/')]
            formes.append('/'.join(''.join(n) for n in lv))
            formes.append('/'.join(','.join(n) for n in lv))
    vues, res = set(), []
    for f in formes:
        k = norm_code(f)
        if k not in vues:
            vues.add(k)
            res.append(f)
    return '|'.join(html.escape(x, quote=True) for x in res)


UNITES = {'nœuds': ['nœuds', 'noeuds', 'nœud', 'noeud'], 'arêtes': ['arêtes', 'aretes', 'arête', 'arete'],
          'appels': ['appels', 'appel'], 'comparaisons': ['comparaisons', 'comparaison'], 'feuilles': ['feuilles', 'feuille']}


def dedoublonner(formes, norm):
    vues, res = set(), []
    for f in formes:
        k = norm(html.unescape(f))
        if f and k not in vues:
            vues.add(k)
            res.append(f)
    return res


def poser_section(m):
    """Une balise <section class="td-q" …> : calcule data-reponse (et data-si des retours) à partir de
    data-parcours (une suite), ou de la première réponse avec data-unite (« 6 nœuds »), data-mot (« hauteur 3 »)
    et data-plus (d'autres écritures justes). Idempotent : relancé, il redonne la même balise."""
    tag = m.group(0)
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
    if 'data-parcours' in attrs:
        val = html.unescape(attrs['data-parcours'])
        niv = html.unescape(attrs['data-niveaux']) if 'data-niveaux' in attrs else None
        rep = variantes(val, niv)
        if 'data-plus' in attrs:
            rep += '|' + attrs['data-plus']
        mode = 'texte' if est_nombres(val.split()) else 'code'
        tag = re.sub(r' data-comparer="[^"]*"', '', tag)
        tag = re.sub(r' data-reponse="[^"]*"', '', tag)
        tag = tag.replace(' data-parcours=', f' data-comparer="{mode}" data-reponse="{rep}" data-parcours=', 1)
        return tag
    if any(k in attrs for k in ('data-unite', 'data-mot', 'data-plus')) and 'data-reponse' in attrs:
        base = attrs['data-reponse'].split('|')[0]
        formes = [base]
        if 'data-unite' in attrs:
            formes += [f'{base} {x}' for x in UNITES[attrs['data-unite']]]
        if 'data-mot' in attrs:
            for mot in attrs['data-mot'].split('|'):
                formes += [f'{mot} {base}', f'{mot} = {base}', f'{mot}={base}', f'{mot} : {base}', f'{mot}: {base}']
        if 'data-plus' in attrs:
            formes += attrs['data-plus'].split('|')
        norm = norm_code if attrs.get('data-comparer') == 'code' else norm_texte
        rep = '|'.join(dedoublonner(formes, norm))
        return re.sub(r' data-reponse="[^"]*"', f' data-reponse="{rep}"', tag, count=1)
    return tag


def poser_variantes(texte):
    texte = re.sub(r'<section class="td-q"[^>]*>', poser_section, texte)

    def si(m):
        val = html.unescape(m.group(1))
        return f'data-si-parcours="{m.group(1)}" data-si="{variantes(val)}"'
    return re.sub(r'data-si-parcours="([^"]*)"(?:\s+data-si="[^"]*")?', si, texte)


def ranger(page):
    texte = open(page, encoding='utf-8').read()
    vus = []

    def remplacer(m):
        nom = m.group(1)
        vus.append(nom)
        return f'<!--arbre:{nom}-->' + FIGURES[nom]() + '<!--/arbre-->'

    neuf = re.sub(r'<!--arbre:([\w-]+)-->.*?<!--/arbre-->', remplacer, texte, flags=re.S)
    neuf = poser_variantes(neuf)
    if neuf != texte:
        open(page, 'w', encoding='utf-8').write(neuf)
    return vus


if __name__ == '__main__':
    ici = os.path.dirname(os.path.abspath(__file__))
    racine = os.path.dirname(ici)
    pages = sys.argv[1:] or [os.path.join(racine, p) for p in
                             ('arbre/index.html', 'arbre/feuille-2.html', 'arbre/feuille-3.html', 'abr/index.html', 'abr/feuille-2.html')]
    for p in pages:
        if os.path.exists(p):
            print(os.path.relpath(p, racine), ':', ', '.join(ranger(p)) or 'aucun dessin')
