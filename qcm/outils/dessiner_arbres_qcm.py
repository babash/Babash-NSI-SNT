#!/usr/bin/env python3
"""Dessine les arbres des QCM Pronote : un SVG original par arbre, puis son image PNG.

Usage (depuis la racine du dépôt) :
  python3 -I qcm/outils/dessiner_arbres_qcm.py DOSSIER_DE_SORTIE NOM=SPEC [NOM=SPEC …]
  SPEC : l'écriture des TD, par exemple '7(3(1,5(4,_)),9)' ('_' = arbre vide).
  Préfixes de NOM : « Arbre 1|… » écrit l'étiquette « Arbre 1 » en haut à gauche du dessin ;
  « prenoms:… » dessine des cases à la largeur des prénoms (ABR de prénoms).

La géométrie est celle de l'outil des TD (nsi-terminale/fichiers/arbres-binaires-exercices-terminale/
source/dessiner-arbres.py, importé sans être modifié : une colonne par nœud dans l'ordre infixe, une
ligne par profondeur, l'enfant seul toujours de son côté), agrandie d'un facteur ECHELLE identique en
largeur et en hauteur (pas vertical 50 × 1,15 = 57,5 : au moins 40 ; jamais déformé).
Style « Signal pirate » du site : fond blanc, encre #121016, cercles au trait accent #00566E, un néon
cyan décalé en débordement (décor, rien d'essentiel ne passe par la couleur), texte en gras.
Chaque dessin a un texte de remplacement qui décrit l'arbre nœud par nœud (decrire() de l'outil des TD),
sans aucune réponse.

Le PNG est rendu par Chromium (Playwright), à 2 pixels par pixel CSS, avec la police Atkinson
Hyperlegible du site (assets/fonts), pour rester net sur téléphone et à l'impression.
Babash - NSI Tani Malandi · MIT (ce script) · CC BY-SA 4.0 (les dessins).
"""
import base64
import html
import importlib.util
import os
import shutil
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTIL_TD = os.path.join(RACINE, 'nsi-terminale', 'fichiers', 'arbres-binaires-exercices-terminale', 'source',
                        'dessiner-arbres.py')


def _outil_td():
    spec = importlib.util.spec_from_file_location('dessiner_arbres_td', OUTIL_TD)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TD = _outil_td()
ECHELLE = 1.15
R = TD.R * ECHELLE            # 16,1
DX = TD.DX * ECHELLE          # 41,4
DY = TD.DY * ECHELLE          # 57,5 (au moins 40)
assert DY >= 40
ENCRE = '#121016'
ENCRE_DOUCE = '#45414D'
ACCENT = '#00566E'
NEON = '#00D8F5'
POLICE = "'Atkinson Hyperlegible', Arial, Helvetica, sans-serif"
POLICE_SYSTEME = "Arial, Helvetica, sans-serif"   # dans Pronote (SVG en ligne, HTML) : aucune police embarquée
TEXTE = 16                    # px : 12 pt à l'impression, net sur téléphone


def largeur_texte(t, taille=TEXTE):
    return len(t) * taille * 0.58


def svg_arbre(spec, etiquette=None, prenoms=False, police=POLICE):
    """Renvoie (svg, description, largeur, hauteur). police=POLICE_SYSTEME pour un SVG mis tel quel dans Pronote."""
    POLICE_ = police
    racine, noeuds = TD.placer(TD.lire(spec))
    description = TD.decrire(racine)
    if prenoms:
        demi = {n['v']: max(R, largeur_texte(n['v'], TEXTE - 1) / 2 + 9) for n in noeuds}
        dx = None   # colonnes de largeur variable : chaque case à la largeur de son prénom
    else:
        demi = {n['v']: R for n in noeuds}
        dx = DX
    hmax = max(n['p'] for n in noeuds)
    haut_etiquette = 26 if etiquette else 0
    gauche = max(demi.values()) + 8
    haut = R + 8 + haut_etiquette
    if dx is None:
        abscisse, x = {}, 8
        for n in sorted(noeuds, key=lambda m: m['col']):
            x += demi[n['v']]
            abscisse[n['col']] = x
            x += demi[n['v']] + 6
        X = lambda n: abscisse[n['col']]
        largeur = round(x + 4)
    else:
        X = lambda n: gauche + n['col'] * dx
        largeur = round(gauche + (len(noeuds) - 1) * dx + max(demi.values()) + 10)
    Y = lambda n: haut + n['p'] * DY
    if etiquette:
        largeur = max(largeur, round(largeur_texte(etiquette, 14) + 16))
    hauteur = round(haut + hmax * DY + R + 10)
    traits, neons, formes, textes = [], [], [], []
    for n in noeuds:
        for c in ('g', 'd'):
            e = n[c]
            if e:
                traits.append(f'<path d="M{X(n):.1f} {Y(n) + R:.1f}L{X(e):.1f} {Y(e) - R:.1f}"/>')
        w = demi[n['v']]
        if prenoms:
            neons.append(f'<rect x="{X(n) - w + 2.5:.1f}" y="{Y(n) - R + 2.5:.1f}" width="{2 * w:.1f}" '
                         f'height="{2 * R:.1f}" rx="{R:.1f}"/>')
            formes.append(f'<rect x="{X(n) - w:.1f}" y="{Y(n) - R:.1f}" width="{2 * w:.1f}" height="{2 * R:.1f}" '
                          f'rx="{R:.1f}"/>')
        else:
            neons.append(f'<circle cx="{X(n) + 2.5:.1f}" cy="{Y(n) + 2.5:.1f}" r="{R:.1f}"/>')
            formes.append(f'<circle cx="{X(n):.1f}" cy="{Y(n):.1f}" r="{R:.1f}"/>')
        taille = TEXTE - 1 if prenoms else (TEXTE if len(n['v']) < 3 else TEXTE - 2)
        textes.append(f'<text x="{X(n):.1f}" y="{Y(n) + taille * 0.36:.1f}" font-size="{taille}">'
                      f'{html.escape(n["v"])}</text>')
    titre = (etiquette + ' : ' if etiquette else '') + description
    morceaux = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" width="{largeur}" '
        f'height="{hauteur}" role="img" aria-label="{html.escape(titre)}">',
        f'<title>{html.escape(titre)}</title>',
        f'<rect width="{largeur}" height="{hauteur}" fill="#FFFFFF"/>',
    ]
    if etiquette:
        morceaux.append(f'<text x="8" y="19" font-family="{html.escape(POLICE_)}" font-size="14" font-weight="700" '
                        f'fill="{ENCRE_DOUCE}">{html.escape(etiquette)}</text>')
    morceaux += [
        f'<g fill="none" stroke="{ENCRE}" stroke-width="1.8" stroke-linecap="round">{"".join(traits)}</g>',
        f'<g fill="none" stroke="{NEON}" stroke-width="2.2" opacity="0.75">{"".join(neons)}</g>',
        f'<g fill="#FFFFFF" stroke="{ACCENT}" stroke-width="2.2">{"".join(formes)}</g>',
        f'<g fill="{ENCRE}" font-family="{html.escape(POLICE_)}" font-weight="700" text-anchor="middle">'
        f'{"".join(textes)}</g>',
        '</svg>',
    ]
    return ''.join(morceaux), titre, largeur, hauteur


def svg_grille(arbres, colonnes=2, ecart=14, police=POLICE):
    """Plusieurs arbres étiquetés dans une seule image (Pronote n'accepte qu'une image par question) :
    arbres = [(spec, étiquette)], rangés en grille de `colonnes` colonnes, chaque case à la taille du plus grand.
    Renvoie (svg, description, largeur, hauteur)."""
    import re
    dessins = [svg_arbre(spec, etiq, police=police) for spec, etiq in arbres]
    lc = max(d[2] for d in dessins)
    hc = max(d[3] for d in dessins)
    lignes = -(-len(dessins) // colonnes)
    largeur = colonnes * lc + (colonnes - 1) * ecart
    hauteur = lignes * hc + (lignes - 1) * ecart
    morceaux = []
    for i, (svg, alt, l, h) in enumerate(dessins):
        x = (i % colonnes) * (lc + ecart) + (lc - l) / 2
        y = (i // colonnes) * (hc + ecart)
        interieur = re.sub(r'^<svg[^>]*>', '', svg).replace('</svg>', '')
        interieur = re.sub(r'<title>.*?</title>', '', interieur)
        morceaux.append(f'<g transform="translate({x:.1f} {y:.1f})">{interieur}</g>')
    for i in range(1, colonnes):
        xs = i * lc + (i - 0.5) * ecart
        morceaux.append(f'<path d="M{xs:.1f} 4V{hauteur - 4}" stroke="{ENCRE_DOUCE}" stroke-width="1" stroke-dasharray="3 4"/>')
    for j in range(1, lignes):
        ys = j * hc + (j - 0.5) * ecart
        morceaux.append(f'<path d="M4 {ys:.1f}H{largeur - 4}" stroke="{ENCRE_DOUCE}" stroke-width="1" stroke-dasharray="3 4"/>')
    description = ' '.join(d[1] for d in dessins)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" width="{largeur}" '
           f'height="{hauteur}" role="img" aria-label="{html.escape(description)}"><title>{html.escape(description)}</title>'
           f'<rect width="{largeur}" height="{hauteur}" fill="#FFFFFF"/>' + ''.join(morceaux) + '</svg>')
    return svg, description, largeur, hauteur


def html_arbre(spec, etiquette=None):
    """L'arbre en HTML et CSS en ligne seulement (aucune image, aucun SVG, aucune classe) : un bloc
    position:relative de taille fixe ; chaque nœud est un <span> rond ; chaque arête un <span> fin, tourné
    (transform: rotate). Même géométrie que svg_arbre. Renvoie (html, description, largeur, hauteur)."""
    import math
    racine, noeuds = TD.placer(TD.lire(spec))
    description = (etiquette + ' : ' if etiquette else '') + TD.decrire(racine)
    hmax = max(n['p'] for n in noeuds)
    haut_etiquette = 26 if etiquette else 0
    gauche = R + 8
    haut = R + 8 + haut_etiquette
    X = lambda n: gauche + n['col'] * DX
    Y = lambda n: haut + n['p'] * DY
    largeur = round(gauche + (len(noeuds) - 1) * DX + R + 10)
    hauteur = round(haut + hmax * DY + R + 10)
    m = [f'<div role="img" aria-label="{html.escape(description)}" style="position: relative; display: inline-block; '
         f'width: {largeur}px; height: {hauteur}px; background-color: #FFFFFF; vertical-align: top; '
         f'margin: 4px 10px 4px 0; font-family: {POLICE_SYSTEME};">']
    if etiquette:
        m.append(f'<span aria-hidden="true" style="position: absolute; left: 8px; top: 4px; font-size: 14px; '
                 f'font-weight: bold; color: {ENCRE_DOUCE};">{html.escape(etiquette)}</span>')
    for n in noeuds:
        for c in ('g', 'd'):
            e = n[c]
            if e:
                x1, y1, x2, y2 = X(n), Y(n), X(e), Y(e)
                longueur = math.hypot(x2 - x1, y2 - y1)
                angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
                m.append(f'<span aria-hidden="true" style="position: absolute; left: {x1:.1f}px; top: {y1 - 0.9:.1f}px; '
                         f'width: {longueur:.1f}px; height: 0; border-top: 1.8px solid {ENCRE}; '
                         f'transform-origin: 0 0; transform: rotate({angle:.2f}deg);"></span>')
    for n in noeuds:
        taille = TEXTE if len(n['v']) < 3 else TEXTE - 2
        m.append(f'<span aria-hidden="true" style="position: absolute; left: {X(n) - R:.1f}px; top: {Y(n) - R:.1f}px; '
                 f'width: {2 * R:.1f}px; height: {2 * R:.1f}px; box-sizing: border-box; border: 2.2px solid {ACCENT}; '
                 f'border-radius: 50%; background-color: #FFFFFF; box-shadow: 2.5px 2.5px 0 0 {NEON}; '
                 f'color: {ENCRE}; font-size: {taille}px; font-weight: bold; line-height: {2 * R - 4.4:.1f}px; '
                 f'text-align: center;">{html.escape(n["v"])}</span>')
    m.append('</div>')
    return ''.join(m), description, largeur, hauteur


def _police_css():
    regles = []
    for graisse, fichier in ((400, 'atkinson-hyperlegible-latin-400-normal.woff2'),
                             (700, 'atkinson-hyperlegible-latin-700-normal.woff2'),
                             (400, 'atkinson-hyperlegible-latin-ext-400-normal.woff2'),
                             (700, 'atkinson-hyperlegible-latin-ext-700-normal.woff2')):
        with open(os.path.join(RACINE, 'assets', 'fonts', fichier), 'rb') as f:
            donnees = base64.b64encode(f.read()).decode('ascii')
        regles.append(f"@font-face{{font-family:'Atkinson Hyperlegible';font-weight:{graisse};"
                      f"src:url(data:font/woff2;base64,{donnees}) format('woff2');}}")
    return ''.join(regles)


def rendre_png(dessins, dossier, echelle=2):
    """dessins : {nom_de_fichier: svg}. Écrit dossier/<nom>.svg et dossier/<nom>.png (echelle px par px CSS)."""
    from playwright.sync_api import sync_playwright
    os.makedirs(dossier, exist_ok=True)
    css = _police_css()
    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        page = navigateur.new_page(device_scale_factor=echelle)
        for nom, svg in dessins.items():
            with open(os.path.join(dossier, nom + '.svg'), 'w', encoding='utf-8') as f:
                f.write(svg)
            page.set_content(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}'
                             f'body{{margin:0;background:#fff}}svg{{display:block}}</style></head>'
                             f'<body>{svg}</body></html>')
            page.evaluate('document.fonts.ready')
            png = os.path.join(dossier, nom + '.png')
            page.locator('svg').first.screenshot(path=png, omit_background=False)
            # palette de 24 couleurs : 5 fois plus léger, sans différence visible (le XML reste petit)
            if shutil.which('convert'):
                subprocess.run(['convert', png, '-colors', '24', '-strip', 'PNG8:' + png], check=True)
        navigateur.close()


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sortie = sys.argv[1]
    dessins = {}
    for arg in sys.argv[2:]:
        nom, spec = arg.split('=', 1)
        prenoms = nom.startswith('prenoms:')
        nom = nom.split(':', 1)[1] if prenoms else nom
        etiquette = None
        if '|' in nom:
            etiquette, nom = nom.split('|', 1)
        svg, titre, l, h = svg_arbre(spec, etiquette, prenoms)
        dessins[nom] = svg
        print(f'{nom} : {l} × {h} px ; {titre}')
    rendre_png(dessins, sortie)
