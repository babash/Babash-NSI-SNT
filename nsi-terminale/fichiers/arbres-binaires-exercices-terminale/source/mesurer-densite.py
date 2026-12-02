#!/usr/bin/env python3
"""Mesure la densité de chaque page imprimée d'une feuille de TD (critique C20 de l'enseignant, 2/12 : « il y a des
trous partout »), à l'intérieur de la page et pas seulement en bas.

Usage (à la racine du dépôt, un serveur sur le port donné) :
    python3 -I <ce script> http://localhost:8000/…/arbre/index.html [--png dossier] [--marge 3] [--rect 20x10]
    python3 -I <ce script> --pdf feuille.pdf [...]          (un PDF déjà fait : les zones de réponse comptent comme vides)

1. La page est imprimée comme le fait charte/imprimer-td.py (Chromium, média « print », A4), mais dans un PDF de
   contrôle où **la place pour répondre est grisée** (lignes, cases, cadres de dessin, tableaux à remplir, cadre de
   l'éditeur) : une zone de réponse voulue compte comme remplie, pas comme un trou.
2. Chaque page est rendue à 1 pixel par millimètre. Est « couvert » tout point à moins de --marge mm (3 par défaut)
   d'une encre : les blancs entre deux lettres, deux lignes d'un paragraphe ou deux traits d'un dessin ne comptent pas ;
   un blanc de plus de 2 × 3 = 6 mm de large compte pour ce qui dépasse.
3. Dans la zone imprimable (12 à 198 mm de large ; de la marge du haut au pied de page), le script donne :
   - **vide %** : la part de la zone qui n'est pas couverte (le blanc « perdu ») ;
   - **bas** : le blanc sous la dernière encre (mm) ;
   - **les trous** : les rectangles vides d'au moins --rect (20 × 10 mm par défaut), pris du plus grand au plus
     petit (12 au plus par page), leur nombre et leur surface totale (cm²), et les cinq plus grands avec leur taille
     réelle (marge rendue) et leur place (x, y en mm depuis le coin haut gauche).
   La première page est mesurée sous le bandeau (33 mm). Le blanc à l'intérieur d'un dessin (entre les nœuds d'un
   arbre) compte dans « vide % » : comparer deux versions d'une même feuille, pas deux feuilles différentes.
   Avec --png, une image de chaque page où le vide est teinté (pour regarder ce qui est mesuré).
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import pymupdf

GAUCHE, DROITE = 12, 198
HAUT, BAS = 8, 297 - 12
HAUT_PREMIERE = 5 + 28          # la première page : sous le bandeau (28 mm), qui n'est pas mesuré
GRIS = (' :is(textarea, input.td-champ, .td-trou, .td-editeur, td.td-vide, .td-cadre, .td-depart-papier):not(#x-densite)'
        ' { background: #999 !important; }')


def imprimer_controle(url, sortie):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page(viewport={'width': 1440, 'height': 900})
        p.goto(url)
        p.wait_for_selector('.td-barre')
        p.evaluate('document.fonts.ready')
        p.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        p.emulate_media(media='print')
        p.set_viewport_size({'width': 794, 'height': 1123})
        p.evaluate('document.fonts.ready')
        p.add_style_tag(content=GRIS)
        p.wait_for_timeout(300)
        p.pdf(path=sortie, format='A4', print_background=True, prefer_css_page_size=True)
        b.close()


def boite(m, r):
    """Dilatation carrée de rayon r (en pixels) d'un masque booléen, par sommes cumulées."""
    h, w = m.shape
    c = np.zeros((h + 1, w + 1), dtype=np.int32)
    c[1:, 1:] = np.cumsum(np.cumsum(m.astype(np.int32), 0), 1)
    y0 = np.clip(np.arange(h) - r, 0, h); y1 = np.clip(np.arange(h) + r + 1, 0, h)
    x0 = np.clip(np.arange(w) - r, 0, w); x1 = np.clip(np.arange(w) + r + 1, 0, w)
    s = c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    return s > 0


def plus_grand_rectangle(vide):
    """Le plus grand rectangle (aire) de True : (x, y, l, h) ou None."""
    h, w = vide.shape
    haut = np.zeros(w, dtype=np.int32)
    best = None
    for y in range(h):
        haut = np.where(vide[y], haut + 1, 0)
        pile = []
        for i in range(w + 1):
            hh = haut[i] if i < w else 0
            debut = i
            while pile and pile[-1][1] >= hh:
                d, ph = pile.pop()
                if best is None or ph * (i - d) > best[2] * best[3]:
                    best = (d, y - ph + 1, i - d, ph)
                debut = d
            pile.append((debut, hh))
    return best


def mesurer(pdf, marge=3, rect=(20, 10), maxi=12, png=None):
    out = []
    doc = pymupdf.open(pdf)
    for k, page in enumerate(doc):
        # rendu à 4 pixels par mm, puis lu par blocs de 4 × 4 (le plus foncé du bloc) : 1 pixel = 1 mm
        pix = page.get_pixmap(matrix=pymupdf.Matrix(4 * 25.4 / 72, 4 * 25.4 / 72), colorspace=pymupdf.csGRAY)
        g4 = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.stride)[:, :pix.width]
        H, W = g4.shape[0] // 4, g4.shape[1] // 4
        g = g4[:H * 4, :W * 4].reshape(H, 4, W, 4).min(axis=(1, 3))
        encre = g < 250
        y0 = HAUT_PREMIERE if k == 0 else HAUT
        zone = encre[y0:BAS, GAUCHE:DROITE]
        lignes = np.where(zone.any(1))[0]
        derniere = int(lignes.max()) if len(lignes) else 0
        bas = zone.shape[0] - 1 - derniere
        couvert = boite(zone, marge)
        vide = ~couvert
        # le bas de la dernière page, sous la ligne « Code source », est mesuré à part (« bas »)
        interieur = vide[:derniere + 1]
        part = interieur.sum() / zone[:derniere + 1].size
        rects = []
        v = interieur.copy()
        for _ in range(maxi):
            r = plus_grand_rectangle(v)
            if not r:
                break
            x, y, l, h = r
            LL, HH = l + 2 * marge, h + 2 * marge     # la taille réelle du blanc (la marge rendue)
            if LL < rect[0] or HH < rect[1]:
                break
            rects.append((GAUCHE + x - marge, y0 + y - marge, LL, HH))
            v[y:y + h, x:x + l] = False
        trous = sum(l * h for _, _, l, h in rects) / 100          # cm²
        out.append({'page': k + 1, 'vide': part, 'bas': bas, 'rects': rects, 'trous': trous})
        if png:
            from PIL import Image
            rgb = np.stack([g, g, g], -1).copy()
            t = np.zeros_like(encre)
            t[y0:y0 + derniere + 1, GAUCHE:DROITE] = interieur
            rgb[t] = (rgb[t] * 0.45 + np.array([255, 60, 60]) * 0.55).astype(np.uint8)
            Image.fromarray(rgb).resize((W * 4, H * 4), Image.NEAREST).save(os.path.join(png, f'densite-p{k + 1}.png'))
    return out


def resume(m):
    lignes = []
    tot = 0
    for x in m:
        tot += x['vide']
        r = ', '.join(f"{l}×{h} à ({x0}, {y})" for x0, y, l, h in x['rects'][:5]) or 'aucun'
        lignes.append(f"p. {x['page']} : vide {x['vide'] * 100:.1f} % ; bas {x['bas']} mm ; trous {len(x['rects'])}, {x['trous']:.0f} cm² ; les plus grands : {r}")
    lignes.append(f"moyenne : vide {tot / len(m) * 100:.1f} % ; trous en tout : {sum(len(x['rects']) for x in m)}, {sum(x['trous'] for x in m):.0f} cm²")
    return '\n'.join(lignes)


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    png = marge = None
    rect = (20, 10)
    if '--png' in a:
        i = a.index('--png'); png = a[i + 1]; del a[i:i + 2]; os.makedirs(png, exist_ok=True)
    if '--marge' in a:
        i = a.index('--marge'); marge = int(a[i + 1]); del a[i:i + 2]
    if '--rect' in a:
        i = a.index('--rect'); l, h = a[i + 1].split('x'); rect = (int(l), int(h)); del a[i:i + 2]
    if a[0] == '--pdf':
        pdf = a[1]
    else:
        pdf = os.path.join(tempfile.mkdtemp(), 'controle.pdf')
        imprimer_controle(a[0], pdf)
    print(resume(mesurer(pdf, marge or 3, rect, png=png)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
