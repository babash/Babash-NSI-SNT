#!/usr/bin/env python3
"""Mesure le blanc de chaque page d'un PDF de TD (T177, règle C14 de l'enseignant, 30/11 : « Toutes les feuilles
produites doivent être des pleines feuilles A4, pas d'espaces vacants laissés »).

Usage (à la racine du dépôt) :
    python3 -I charte/mesurer-blancs.py feuille.pdf [--bas 15] [--rect 50x20] [--cible 2]

Pour chaque page, dans la zone du texte (12 à 198 mm en largeur ; sous la marge du haut, au-dessus du pied de page) :
- « bas » : la hauteur blanche sous la dernière encre de la page, en mm ;
- « vides » : les rectangles blancs d'au moins 50 × 20 mm (réglable : --rect LxH) À L'INTÉRIEUR de la page (à côté
  d'une figure étroite, sous un code court…), du plus grand au plus petit, avec leur position (x, y en mm depuis le
  coin haut gauche de la feuille).
Une alerte (« Attention ») est écrite pour un bas de plus de 15 mm (--bas), pour chaque rectangle vide, et, avec
--cible N (ou data-pages-cible="N" sur <main>, lu par imprimer-td.py), pour un nombre de pages différent de N.

La place pour répondre à la main n'est pas un blanc : imprimer-td.py mesure un PDF de contrôle où les lignes, les
cases et les cadres à remplir sont grisés (même mise en page que le PDF vierge). Appelé seul, ce script mesure le
PDF tel qu'il est : un cadre de dessin vide y compte comme un blanc.

Code de sortie : 0 (les alertes ne bloquent pas).
"""
import subprocess
import sys

MM_PAR_PX = 0.5                    # rendu à 2 pixels par millimètre (50,8 ppp), puis lu par blocs de 2 × 2
GAUCHE_MM, DROITE_MM = 12, 198     # zone du texte (marges de 12 mm de td-en-ligne.css)
HAUT_MM, HAUT_PREMIERE_MM = 8, 5   # @page margin-top (la première page : 5 mm)
BAS_MM = 297 - 12                  # au-dessus du pied de page (@page margin-bottom : 12 mm)
SEUIL_ENCRE = 250                  # gris 0-255 : en dessous, c'est de l'encre (un gris très clair compte)


def pages_pdf(pdf):
    sortie = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    return int(next(l for l in sortie.splitlines() if l.startswith('Pages:')).split()[1])


def grille(pdf, page):
    """La page en grille de 1 mm : True = blanc. Renvoie (grille, largeur, hauteur) en mm."""
    img = subprocess.run(['pdftoppm', '-r', '50.8', '-gray', '-f', str(page), '-l', str(page), pdf], capture_output=True).stdout
    entete, _, donnees = img.partition(b'\n255\n')
    larg, haut = (int(v) for v in entete.split()[1:3])
    W, H = larg // 2, haut // 2
    g = []
    for y in range(H):
        r1, r2 = donnees[(2 * y) * larg:(2 * y + 1) * larg], donnees[(2 * y + 1) * larg:(2 * y + 2) * larg]
        g.append([min(r1[2 * x], r1[2 * x + 1], r2[2 * x], r2[2 * x + 1]) >= SEUIL_ENCRE for x in range(W)])
    return g, W, H


def plus_grand_vide(g, x0, x1, y0, y1, lmin, hmin):
    """Le plus grand rectangle blanc (aire) d'au moins lmin × hmin, dans [x0, x1[ × [y0, y1[ : (x, y, l, h) ou None."""
    n = x1 - x0
    hauteurs = [0] * n
    meilleur = None
    for y in range(y0, y1):
        ligne = g[y]
        for i in range(n):
            hauteurs[i] = hauteurs[i] + 1 if ligne[x0 + i] else 0
        pile = []
        for i in range(n + 1):
            h = hauteurs[i] if i < n else 0
            debut = i
            while pile and pile[-1][1] >= h:
                d, hh = pile.pop()
                larg = i - d
                if hh >= hmin and larg >= lmin and (meilleur is None or hh * larg > meilleur[2] * meilleur[3]):
                    meilleur = (x0 + d, y - hh + 1, larg, hh)
                debut = d
            pile.append((debut, h))
    return meilleur


def mesurer(pdf, rect=(50, 20), maxi=6):
    """Pour chaque page : {'page', 'bas' (mm), 'vides' [(x, y, l, h) en mm], 'derniere' (mm)}."""
    out = []
    lmin, hmin = rect
    for k in range(1, pages_pdf(pdf) + 1):
        g, W, H = grille(pdf, k)
        x0, x1 = GAUCHE_MM, min(DROITE_MM, W)
        y0, y1 = (HAUT_PREMIERE_MM if k == 1 else HAUT_MM), min(BAS_MM, H)
        derniere = y0
        for y in range(y0, y1):
            if not all(g[y][x0:x1]):
                derniere = y
        bas = y1 - 1 - derniere
        vides = []
        for _ in range(maxi):
            r = plus_grand_vide(g, x0, x1, y0, derniere + 1, lmin, hmin)
            if not r:
                break
            vides.append(r)
            x, y, l, h = r
            for yy in range(y, y + h):
                for xx in range(x, x + l):
                    g[yy][xx] = False
        out.append({'page': k, 'bas': bas, 'vides': vides, 'derniere': derniere})
    return out


def alertes(mesures, bas_max=15, cible=None):
    att = []
    for m in mesures:
        if m['bas'] > bas_max:
            att.append(f"page {m['page']} : {m['bas']} mm de blanc en bas (C14 : une page pleine ; au plus {bas_max} mm)")
        for x, y, l, h in m['vides']:
            att.append(f"page {m['page']} : rectangle vide de {l} × {h} mm (à {x} mm du bord gauche, {y} mm du haut) : "
                       "une colonne de plus, une figure à côté, une question remontée ?")
    if cible and len(mesures) != cible:
        att.append(f'{len(mesures)} pages pour {cible} visées (data-pages-cible)')
    return att


def resume(mesures):
    return ' ; '.join(f"p. {m['page']} : bas {m['bas']} mm" + (', vides ' + ', '.join(f'{l}×{h}' for _, _, l, h in m['vides']) if m['vides'] else '')
                      for m in mesures)


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    bas, rect, cible = 15, (50, 20), None
    if '--bas' in args:
        i = args.index('--bas'); bas = float(args[i + 1]); del args[i:i + 2]
    if '--rect' in args:
        i = args.index('--rect'); l, h = args[i + 1].lower().split('x'); rect = (int(l), int(h)); del args[i:i + 2]
    if '--cible' in args:
        i = args.index('--cible'); cible = int(args[i + 1]); del args[i:i + 2]
    for pdf in args:
        m = mesurer(pdf, rect)
        print(f'{pdf} : {len(m)} page(s) ; {resume(m)}')
        for a in alertes(m, bas, cible):
            print('  Attention : blanc, ' + a)
    return 0


if __name__ == '__main__':
    sys.exit(main())
