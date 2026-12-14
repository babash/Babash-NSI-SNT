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


PAS_VERTICAUX = []   # T264 : les pas verticaux des dessins faits pour la page en cours


def svg(spec, vides=False, niveaux=False, boites=(), notes=(), gras=(), marge_g=0, marge_d=0, titre=None, ox=0, nom=None, dx=None, dy=None):
    """Un arbre en SVG.
    vides : dessine les arbres vides (petits carrés en tirets) sous les nœuds ;
    niveaux : écrit « prof. 0 », « prof. 1 »… à gauche ;
    boites : [(valeur_racine_du_sous_arbre, étiquette, 'haut'|'bas')] : cadre en tirets autour d'un sous-arbre ;
    notes : [(valeur, texte, 'g'|'d'|'h'|'b')] : une étiquette reliée au nœud par un trait fin ;
    gras : valeurs des nœuds à cercle épais (un chemin de recherche, par exemple)."""
    DX_, DY_ = dx or DX, dy or DY
    PAS_VUS.append(DY_)
    PAS_VERTICAUX.append(DY_)   # T264 : contrôlé pour les feuilles ABR (pas vertical de 40 au moins)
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
    """Le tournoi de foot inter-classes (4 équipes) : un arbre binaire dont les feuilles sont les équipes
    et les autres nœuds les matchs (on y écrit l'équipe gagnante)."""
    feuilles = ['2de 1', '2de 2', '1re 1', 'Tle 1']
    tours = [feuilles, ['2de 2', '1re 1'], ['1re 1']]
    L, H, PX, PY = 50, 24, 54, 40
    largeur = PX * 4 + 4
    hauteur = PY * 2 + H + 6
    out, traits, cases, textes = [], [], [], []
    pos = {}
    for t, tour in enumerate(tours):
        n = len(tour)
        for k, nom in enumerate(tour):
            cx = 2 + PX * (2 ** t) * (k + 0.5)
            cy = 3 + (2 - t) * PY + H / 2
            pos[(t, k)] = (cx, cy)
            epais = ' stroke-width="2.6"' if t == 2 else ''
            cases.append(f'<rect x="{cx - L / 2:.1f}" y="{cy - H / 2:.1f}" width="{L}" height="{H}" rx="5"{epais}/>')
            textes.append(f'<text x="{cx:.1f}" y="{cy + 5:.1f}">{nom}</text>')
            if t:
                for e in (2 * k, 2 * k + 1):
                    ex, ey = pos[(t - 1, e)]
                    traits.append(f'<path d="M{cx:.1f} {cy + H / 2:.1f}L{ex:.1f} {ey - H / 2:.1f}"/>')
    desc = ("Tournoi de foot entre quatre classes, dessiné comme un arbre binaire. En bas, les quatre équipes : 2de 1, 2de 2, "
            "1re 1, Tle 1. Au-dessus, les demi-finales, gagnées par 2de 2 et 1re 1 ; en haut, la finale, gagnée par 1re 1.")
    out.append(f'<svg class="td-arbre" viewBox="0 0 {largeur} {hauteur:.0f}" width="{largeur}" height="{hauteur:.0f}" role="img" aria-label="{desc}"><title>{desc}</title>')
    out.append('<g fill="none" stroke="currentColor" stroke-width="1.6">' + ''.join(traits) + ''.join(cases) + '</g>')
    out.append('<g fill="currentColor" font-family="inherit" font-size="15" font-weight="700" text-anchor="middle">' + ''.join(textes) + '</g></svg>')
    return ''.join(out)


def prenoms(spec, titre, L=66, PX=56, PY=46):
    """Un ABR de prénoms (ordre alphabétique) : des cases arrondies au lieu des cercles, rangées en colonnes dans
    l'ordre infixe comme les autres arbres."""
    H = 24
    PAS_VUS.append(PY)
    racine, noeuds = placer(lire(spec))
    X = lambda n: L / 2 + 2 + n['col'] * PX
    Y = lambda n: H / 2 + 3 + n['p'] * PY
    largeur = L + 4 + (len(noeuds) - 1) * PX
    hauteur = H + 6 + max(n['p'] for n in noeuds) * PY
    traits, cases, textes = [], [], []
    for n in noeuds:
        for c in ('g', 'd'):
            e = n[c]
            if e:
                traits.append(f'<path d="M{X(n):.1f} {Y(n) + H / 2:.1f}L{X(e):.1f} {Y(e) - H / 2:.1f}"/>')
        cases.append(f'<rect x="{X(n) - L / 2:.1f}" y="{Y(n) - H / 2:.1f}" width="{L}" height="{H}" rx="8"/>')
        textes.append(f'<text x="{X(n):.1f}" y="{Y(n) + 5:.1f}">{html.escape(n["v"])}</text>')
    return (f'<svg class="td-arbre" viewBox="0 0 {largeur:.0f} {hauteur:.0f}" width="{largeur:.0f}" height="{hauteur:.0f}" role="img" aria-label="{html.escape(titre)}"><title>{html.escape(titre)}</title>'
            '<g stroke="currentColor" stroke-width="1.6">' + ''.join(traits) + '</g>'
            '<g style="fill: var(--td-fond, #fff)" stroke="currentColor" stroke-width="1.6">' + ''.join(cases) + '</g>'
            '<g fill="currentColor" font-size="14" font-weight="700" text-anchor="middle">' + ''.join(textes) + '</g></svg>')


# Les arbres de référence du chantier (voir CONVENTIONS) et ceux des feuilles
R1 = 'A(B(D,E(G,_)),C(_,F))'                  # l'arbre des lettres, 7 nœuds (quiz, fiche)
R2 = '7(3(1,5(4,_)),9)'                       # l'arbre 7 (quiz)
R3 = '12(5(2,9),18(15,_))'                    # l'ABR 12 (quiz, fiche)
I = 'I(D(B,_),E(K(_,C),Z))'                   # l'arbre I de l'enseignant
A8 = '8(3(1,6(4,7)),10(_,14(13,_)))'          # l'ABR 8 de l'enseignant, avec ses clés d'origine

FIGURES = {
    'tournoi': tournoi,
    # F1
    'f1-retenir': lambda: svg(R1, dx=30, dy=40, boites=[('B', 'sous-arbre gauche', 'bas')],
                              notes=[('A', 'racine', 'd')],
                              titre="Arbre des lettres, annoté : racine A ; B et C à la profondeur 1 ; D, E et F à la profondeur 2 ; G, enfant gauche de E, à la profondeur 3. Feuilles : D, G et F. Le sous-arbre gauche de A est encadré : B, D, E et G. C a seulement un enfant droit, F."),
    'r1': lambda: svg(R1),
    'f1-lettres-p': lambda: svg(R1, dx=24, dy=40),    # T249 : l'arbre des lettres, petit, à côté de l'exemple « du code au dessin »
    'f1-r2-pp': lambda: svg(R2, dx=20, dy=40),        # T249 : l'arbre 7, petit, à côté de la question sur la convention
    'f1-conv-p': lambda: svg(R1, dx=24, dy=20, gras=['A', 'B', 'E', 'G'], titre="L'arbre des lettres ; le plus long chemin, A, B, E, G, est en trait épais."),
    'f1-conv': lambda: svg(R1, dy=42, gras=['A', 'B', 'E', 'G'], titre="L'arbre des lettres ; le plus long chemin, A, B, E, G, est en trait épais."),
    'r2': lambda: svg(R2),
    'f1-r2-p': lambda: svg(R2, dx=24, dy=40),
    'i': lambda: svg(I, dx=28, dy=40),            # T256 : corrections seulement ; plus petit, pour le corrigé
    'f1-sad-i': lambda: svg('E(K(_,C),Z)', dx=28, dy=40),
    'f1-auto': lambda: svg(R2, dy=42),
    'f1-calcul': lambda: svg('×(+(2,3),4)', dy=40, titre="L'arbre du calcul (2 + 3) × 4 : la racine est ×, son enfant gauche +, son enfant droit 4 ; les enfants de + sont 2 et 3."),
    'f1-calcul-b': lambda: svg('+(2,×(3,4))', dx=28, dy=40, titre="L'arbre du calcul 2 + 3 × 4 : la racine est +, son enfant gauche 2, son enfant droit × ; les enfants de × sont 3 et 4."),
    'f1-dessin': lambda: svg('5(3(1,_),8)'),
    'f1-cinq': lambda: ''.join(svg(x, dx=24, dy=34, titre=f"Arbre de 3 nœuds, forme {k + 1} sur 5.") for k, x in enumerate(['•(•,•)', '•(•(•,_),_)', '•(•(_,•),_)', '•(_,•(•,_))', '•(_,•(_,•))'])),
    'f1-trois-a': lambda: svg('1(2,3)', dx=30, dy=40, titre="Trois nœuds : une racine et ses deux enfants. Hauteur 1."),
    'f1-trois-b': lambda: svg('1(2(3,_),_)', dy=40, titre="Trois nœuds en une seule branche : 1, son enfant gauche 2, et l'enfant gauche de 2, 3. Hauteur 2."),
    # F2
    'f2-retenir': lambda: svg('5(3,8)', vides=True, notes=[('5', 'racine', 'd')],
                              titre="Arbre de trois nœuds : 5, avec 3 à gauche et 8 à droite. Sous 3 et sous 8, deux arbres vides chacun, dessinés en petits carrés : quatre arbres vides en tout."),
    'f2-auto': lambda: svg('6(4(_,5(2,_)),9(8,_))', dy=40),   # T347 (C23) : asymétrique, la hauteur ne se lit pas d'un seul côté
    'f2-trace': lambda: svg('5(3,8)'),
    'f2-trace-p': lambda: svg('5(3,8)', dy=40),
    'f2-trace-g': lambda: svg('5(3,8)', dy=40),
    'f2-trace-m': lambda: svg('5(3,8)', vides=True, dx=40, dy=72),
    'f2-nf': lambda: svg('6(5(4,_),8)', dx=44, dy=40),   # T249c : la trace de nb_feuilles (bonus)
    'f2-trace-q': lambda: svg('5(3,8)', vides=True, dx=30, dy=40),   # T249c : à côté des questions 63 et 64 (bonus)
    'f2-trace-v': lambda: svg('5(3,8(_,9))', vides=True, dx=30, dy=40),   # T347 (C23) : asymétrique, avec ses 5 arbres vides, dont un sous 8 qui n'a qu'un enfant
    'f2-auto-m': lambda: svg('6(4,9(8(_,7),_))', dx=30, dy=46),   # T347 (C23) : asymétrique ; un seul côté ou une erreur de côté donne une autre valeur
    'f2-r2': lambda: svg(R2, vides=True, dy=52),   # T347 (C23) : les arbres vides de la question 55 se voient et se comptent
    # F3
    'f3-retenir': lambda: svg(R1, dy=40),
    'f3-auto': lambda: svg('M(L,R(N(_,P),S))', dy=46),
    'f3-r2': lambda: svg(R2, dy=36),
    'f3-r2-p': lambda: svg(R2, dx=24, dy=40),        # T249c : l'arbre 7, petit, à côté des questions du bonus
    'f3-auto-p': lambda: svg('M(L,R(N(_,P),S))', dx=26, dy=40),   # T249c : l'arbre des automatismes, rappelé dans le bonus
    'f3-i': lambda: svg(I, dy=40),
    'f3-sortie': lambda: svg('2(1,3)'),
    'f3-sortie-p': lambda: svg('2(1,3)', dx=22, dy=40),   # T249c : à côté de l'exemple de la file
    'f3-r2-l': lambda: svg(R2, dx=30, dy=40),
    'f3-calcul-b': lambda: svg('+(2,×(3,4))', dx=30, dy=34, titre="L'arbre du calcul 2 + 3 × 4 : la racine est +, son enfant gauche 2, son enfant droit × ; les enfants de × sont 3 et 4."),
    'f3-tolurs': lambda: svg('T(O(L,_),U(R,S))'),
    'f3-calcul': lambda: svg('×(+(2,3),4)', dy=40, titre="L'arbre du calcul (2 + 3) × 4 : la racine est ×, son enfant gauche +, son enfant droit 4 ; les enfants de + sont 2 et 3."),
    # F4
    'f4-retenir': lambda: svg(R3, dy=66, boites=[('5', 'clés < 12', 'bas'), ('18', 'clés > 12', 'bas')], notes=[('12', 'racine', 'h')],
                              titre="L'ABR 12 : racine 12 ; à gauche 5, avec 2 et 9 ; à droite 18, avec 15 à gauche. Le sous-arbre gauche (2, 5, 9) est encadré : clés plus petites que 12 ; le sous-arbre droit (15, 18) aussi : clés plus grandes que 12."),
    'f4-auto': lambda: svg('20(10(5,_),30(25(_,27),40))', dx=30, dy=42),
    'f4-pas-abr': lambda: svg('12(5(2,14),18)', nom='Pas un ABR'),
    'f4-pas-abr-p': lambda: svg('12(5(2,14),18)', dy=56, titre="Arbre qui n'est pas un ABR : racine 12 ; à gauche 5, avec 2 à gauche et 14 à droite ; à droite 18."),
    'f4-r3-chemin': lambda: svg(R3, gras=['12', '5', '9'], titre="L'ABR 12 ; le chemin de la recherche de 9 est en trait épais : 12, puis 5, puis 9."),
    'f4-a8': lambda: svg(A8),
    'f4-bac': lambda: svg('15(6(4(_,5),7),23(_,71(50,_)))', dx=30),   # T264 : à la taille du cadre de la question
    'f4-complet': lambda: svg('40(20(10,30),60(50,70))', dx=30),   # T264 : à la taille du cadre de la question
    'f4-etapes': lambda: ''.join(svg(x, dx=36, dy=40, titre=t) for x, t in [
        ('50', "Étape 1 : 50 seul, la racine."),
        ('50(30,_)', "Étape 2 : 30 à gauche de 50."),
        ('50(30,70)', "Étape 3 : 70 à droite de 50."),
        ('50(30(20,_),70)', "Étape 4 : 20 à gauche de 30."),
        ('50(30(20,40),70)', "Étape 5 : 40 à droite de 30.")]),
    'f1-dossiers': lambda: prenoms('Téléphone(Photos(Plage,Lycée),Documents(_,Cours(NSI,Maths)))', "Dossiers d'un téléphone : Téléphone contient Photos et Documents ; Photos contient Plage et Lycée ; Documents contient seulement Cours ; Cours contient NSI et Maths.", L=80, PX=42, PY=36),
    'f4-prenoms': lambda: prenoms('Mariam(Faïza(Anli,Ibrahim),Soilihi(Nathan,Zaïnaba))',
        "ABR de prénoms, rangés par ordre alphabétique : racine Mariam ; à gauche Faïza, avec Anli à gauche et Ibrahim à droite ; à droite Soilihi, avec Nathan à gauche et Zaïnaba à droite."),
    # F5
    'f5-retenir': lambda: svg(R3, gras=['12', '5', '9'], titre="L'ABR 12 ; le chemin de la recherche de 9 est en trait épais : 12, puis 5, puis 9."),
    'f5-auto': lambda: svg('40(20(10,30),50(_,60))', dx=40, dy=60),
    'f5-filiforme': lambda: svg('2(_,5(_,9(_,12)))', titre="Arbre filiforme : 2, puis 5 à sa droite, puis 9 à droite de 5, puis 12 à droite de 9. Une seule branche."),
    'f5-r3': lambda: svg(R3),
    'f5-r3-plus': lambda: svg('12(5(2(1,_),9),18(15(13,_),20))'),
    'f5-abr3': lambda: svg('12(5,18)', dx=30, dy=40),
    'f5-r3-p': lambda: svg(R3, dx=28, dy=40),
    'f5-r3-g': lambda: svg(R3, dx=36, dy=84),
}


# T259 (N14) : un arbre placé dans une page a un pas vertical d'au moins 40, pour que ses arêtes penchent (N1).
# Exceptions : les dessins d'autres feuilles qui n'ont pas encore été repris (ABR, Atelier T257), et ceux de la
# feuille 1, publiée, laissés tels quels ici ; un nouveau dessin sous 40 arrête le script.
PAS_MIN = 40
PAS_VUS = []
PAS_EXCEPTIONS = {'f1-dossiers', 'f4-qa', 'f4-qb', 'f4-qc', 'f4-filiforme', 'f5-pas-abr', 'f5-r3-s', 'f5-r3-7'}
TROP_PLATS = []


# T257 (feuilles ABR, C20 et C21) : les arbres redessinés en petit à côté des questions qui les lisent,
# et les dessins resserrés pour remplir la page.
A3 = '20(10(5,_),30(25(_,27),40))'            # l'arbre des automatismes d'ABR 1


def note_racine(dessin, x, y):
    """Ajoute « — racine » à droite de la case de la racine (x : son bord droit, y : son milieu)."""
    ajout = (f'<g fill="none" stroke="currentColor" stroke-width="1"><path d="M{x + 2} {y}H{x + 14}"/></g>'
             f'<text x="{x + 17}" y="{y + 5}" text-anchor="start" font-size="14" font-style="italic" fill="currentColor">racine</text>')
    return dessin.replace('</svg>', ajout + '</svg>')


def rangee(dessins, titre, ecart=16):
    """Plusieurs arbres dans UN seul SVG, côte à côte, alignés en haut (une figure à plusieurs SVG s'empile dans une colonne)."""
    morceaux = re.findall(r'<svg class="td-arbre" viewBox="0 0 (\d+) (\d+)"[^>]*>(.*?)</svg>', dessins, re.S)
    x, h, dedans = 0, 0, []
    for w, hh, corps in morceaux:
        corps = re.sub(r'<title>.*?</title>', '', corps, flags=re.S)
        dedans.append(f'<g transform="translate({x} 0)">{corps}</g>')
        x += int(w) + ecart
        h = max(h, int(hh))
    x -= ecart
    t = html.escape(titre)
    return f'<svg class="td-arbre" viewBox="0 0 {x} {h}" width="{x}" height="{h}" role="img" aria-label="{t}"><title>{t}</title>' + ''.join(dedans) + '</svg>'


FIGURES.update({
    'f4-auto-p': lambda: svg(A3, dx=30, dy=50),
    'f4-auto-g': lambda: svg(A3, dx=30, dy=50),
    'f4-abr-ou-pas': lambda: rangee(svg('12(5(2,9),18)', nom='Un ABR', dx=30, dy=46) + svg('12(5(2,14),18)', nom='Pas un ABR', dx=30, dy=46),
        "Deux arbres de même forme. À gauche, un ABR : racine 12 ; à gauche 5, avec 2 et 9 ; à droite 18. À droite, pas un ABR : racine 12 ; à gauche 5, avec 2 et 14 ; à droite 18.", ecart=28),
    'f4-r3-chemin-p': lambda: svg(R3, gras=['12', '5', '9'], dx=32, dy=64, titre="L'ABR 12 ; le chemin de la recherche de 9 est en trait épais : 12, puis 5, puis 9."),
    'f4-r3-p': lambda: svg(R3, dx=40, dy=40, titre="L'ABR 12 : racine 12 ; à gauche 5, avec 2 et 9 ; à droite 18, avec 15 à gauche."),
    'f5-r3-g2': lambda: svg(R3, dx=40, dy=80),
    'f4-erreur': lambda: svg('30(20(22,25),40(35,_))', dx=34, dy=40, titre="L'arbre d'Inès : racine 30 ; à gauche 20, avec 22 à gauche et 25 à droite ; à droite 40, avec 35 à gauche."),
    'f5-r3-q': lambda: svg(R3, dx=34, dy=48),
    'f5-r3-n': lambda: svg(R3, dx=25, dy=40),
    'f5-r3-m': lambda: svg(R3, dx=40, dy=40),
    'f5-r3-w': lambda: svg(R3, dx=52, dy=42),
    'f5-r3-7g': lambda: svg('12(5(2,9(7,_)),18(15,_))', dx=30, dy=40, gras=['7'], titre="L'ABR 12 après l'insertion de 7 : 7 est l'enfant gauche de 9, une nouvelle feuille (cercle épais)."),
    'f5-auto-g': lambda: svg('40(20(10,30),50(_,60))', dx=40, dy=64),
    'f5-pas-abr-p': lambda: svg('6(4(2,5),9(10,12))', dx=30, dy=40),
    'f4-qa-p': lambda: svg('6(4(2,5),9(7,_))', nom='Arbre A', dx=30, dy=40, marge_d=30),
    'f4-qb-p': lambda: svg('6(4(2,5),9(10,12))', nom='Arbre B', dx=30, dy=40, marge_d=30),
    'f4-qc-p': lambda: svg('8(4(2,9),10(_,12))', nom='Arbre C', dx=30, dy=40),
    'f4-etapes-rangs': lambda: svg('50(30(20,40),70)', dx=29, dy=40, marge_g=34, notes=[('50', '1er', 'g'), ('30', '2e', 'g'), ('70', '3e', 'd'), ('20', '4e', 'g'), ('40', '5e', 'd')],
        titre="L'ABR obtenu en insérant 50, 30, 70, 20, 40 : racine 50 (insérée en 1er) ; à gauche 30 (2e), avec 20 (4e) à gauche et 40 (5e) à droite ; à droite 70 (3e)."),
    'f4-prenoms-p': lambda: note_racine(prenoms('Mariam(Faïza(Anli,Ibrahim),Soilihi(Nathan,Zaïnaba))',
        "ABR de prénoms, rangés par ordre alphabétique : racine Mariam ; à gauche Faïza, avec Anli à gauche et Ibrahim à droite ; à droite Soilihi, avec Nathan à gauche et Zaïnaba à droite.", PX=36, PY=52), 33 + 2 + 3 * 36 + 33, 3 + 12),
})


# T348 (C3 bis, décision de l'enseignant du 8/12 : « cinq petits dessins ») : l'exemple résolu de l'insertion
# d'ABR 1 montre l'arbre après chaque clé ; la clé insérée est en cercle épais, ses comparaisons sous le dessin.
# Clés 50, 30, 70, 60, 65 (C23) : un arbre asymétrique, et la dernière descente va à droite, à gauche, puis à droite.
def etapes_insertion(cles, montrer=None, ecart=22, dx=32, dy=40):
    import itertools
    arbre, morceaux = None, []

    def inserer(a, v):
        if a is None:
            return [v, None, None]
        if v < a[0]:
            a[1] = inserer(a[1], v)
        else:
            a[2] = inserer(a[2], v)
        return a

    def ecrire(a):
        if a is None:
            return '_'
        if a[1] is None and a[2] is None:
            return str(a[0])
        return f'{a[0]}({ecrire(a[1])},{ecrire(a[2])})'

    def chemin(a, v):
        out = []
        while a is not None and a[0] != v:
            out.append(('<' if v < a[0] else '>', a[0]))
            a = a[1] if v < a[0] else a[2]
        return out

    for v in cles:
        arbre = inserer(arbre, v)
        dessin = svg(ecrire(arbre), gras=[str(v)], dx=dx, dy=dy, titre='')
        cmp = chemin(arbre, v)
        if not cmp:
            leg = [f'{v} : racine']
        else:
            leg = [f'{v} : ' + ', '.join(f'{s} {k}' for s, k in cmp)]
        morceaux.append((dessin, leg))
    if montrer:
        morceaux = morceaux[montrer[0]:montrer[1]]
    x, h, dedans, legendes = 0, 0, [], []
    LIGNE = 17
    for dessin, leg in morceaux:
        w, hh, corps = re.search(r'viewBox="0 0 (\d+) (\d+)"[^>]*>(.*)</svg>', dessin, re.S).groups()
        corps = re.sub(r'<title>.*?</title>', '', corps, flags=re.S)
        lt = max(len(s) for s in leg) * FONTE * 0.52
        slot = max(int(w), lt)
        dedans.append(f'<g transform="translate({x + (slot - int(w)) / 2:.1f} 0)">{corps}</g>')
        legendes.append((x + slot / 2, leg))
        x += slot + ecart
        h = max(h, int(hh))
    x -= ecart
    nl = max(len(l) for _, l in legendes)
    textes = ''.join(f'<text x="{cx:.1f}" y="{h + 14 + i * LIGNE}">{html.escape(s)}</text>'
                     for cx, l in legendes for i, s in enumerate(l))
    H = h + 18 + (nl - 1) * LIGNE
    titre = {(0, 3): "Insertion de 50, 30, 70 dans un ABR vide, l'arbre après chaque clé (la clé insérée en cercle épais) : "
                     '50 devient la racine ; 30 < 50, à gauche de 50 ; 70 > 50, à droite de 50.',
             (3, 5): "Suite : l'arbre après l'insertion de 60, puis de 65 (la clé insérée en cercle épais) : "
                     '60 > 50 puis 60 < 70 : enfant gauche de 70 ; 65 > 50, 65 < 70, 65 > 60 : enfant droit de 60.'}[tuple(montrer)]
    t = html.escape(titre)
    return (f'<svg class="td-arbre" viewBox="0 0 {round(x)} {H}" width="{round(x)}" height="{H}" role="img" aria-label="{t}"><title>{t}</title>'
            + ''.join(dedans)
            + f'<g fill="currentColor" font-family="inherit" font-size="{FONTE}" font-weight="400" text-anchor="middle">{textes}</g></svg>')


FIGURES.update({
    'f4-etapes5a': lambda: etapes_insertion([50, 30, 70, 60, 65], montrer=(0, 3)),
    'f4-etapes5b': lambda: etapes_insertion([50, 30, 70, 60, 65], montrer=(3, 5)),
})


def ranger(page):
    texte = open(page, encoding='utf-8').read()
    vus = []

    def remplacer(m):
        nom = m.group(1)
        vus.append(nom)
        del PAS_VUS[:]
        PAS_VERTICAUX.clear()
        dessin = FIGURES[nom]()
        if PAS_VUS and min(PAS_VUS) < PAS_MIN and nom not in PAS_EXCEPTIONS:
            TROP_PLATS.append(f'{nom} (pas vertical {min(PAS_VUS)})')
        # T264 (décision du chef d'orchestre, 2/12) : sur les feuilles ABR, aucun arbre écrasé (pas vertical sous 40)
        if '/abr/' in page.replace(os.sep, '/') and PAS_VERTICAUX and min(PAS_VERTICAUX) < 40:
            sys.exit(f'{page} : le dessin {nom} a un pas vertical de {min(PAS_VERTICAUX)} (40 au moins : agrandi oui, déformé non)')
        return f'<!--arbre:{nom}-->' + dessin + '<!--/arbre-->'

    neuf = re.sub(r'<!--arbre:([\w-]+)-->.*?<!--/arbre-->', remplacer, texte, flags=re.S)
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
    if TROP_PLATS:
        sys.exit('Arbres écrasés (pas vertical sous ' + str(PAS_MIN) + ', N1) : ' + ', '.join(sorted(set(TROP_PLATS))))
