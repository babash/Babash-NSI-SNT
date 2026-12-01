#!/usr/bin/env python3
"""Dessine les arbres du TP « Arbre phylogénétique » (SVG originaux) et les range dans la page.

Usage, depuis la racine du dépôt :
  python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/dessiner.py

Dans la page, un dessin est entre deux repères :
  <!--arbre:nom-->…<!--/arbre-->
Le script remplace ce qu'il y a entre eux par le dessin `nom` de FIGURES (plus bas).

Règles de dessin (style « Signal pirate », lisible en noir et blanc) :
- l'arbre de haut en bas, la racine en haut, l'enfant gauche à gauche (comme dans le cours) ;
- une espèce (une feuille) : un rectangle à angles droits, son nom en gras ;
- un ancêtre commun (un nœud interne) : une étiquette arrondie, le nom de son groupe en italique ;
- tout en currentColor (l'encre du thème : claire en obscur, noire sur papier) ; texte de 14 px (10,5 pt à l'échelle 1) ;
- placement « bien rangé » (Reingold et Tilford) : chaque sous-arbre aussi près que possible de son voisin,
  le parent au milieu de ses enfants ; les largeurs viennent de la police du site (Atkinson Hyperlegible).
Aucun animal n'est dessiné : des noms dans des étiquettes.
Babash - NSI Tani Malandi · CC BY-SA 4.0 (dessins) · MIT (ce script).
"""
import html
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, '..', '..', '..', '..'))
PAGES = [os.path.join(ICI, '..', 'index.html')]

FONTE = 14          # px
H = 22              # hauteur d'une étiquette
PAD = 5             # marge intérieure d'une étiquette
DY = 34             # écart vertical entre deux profondeurs
ECART = 6           # écart horizontal minimal entre deux étiquettes d'une même profondeur
BORD = 3            # marge autour du dessin

try:
    from fontTools.ttLib import TTFont

    def _chasse(fichier):
        t = TTFont(os.path.join(RACINE, 'assets', 'fonts', fichier))
        cmap, hm, upm = t.getBestCmap(), t['hmtx'], t['head'].unitsPerEm
        return lambda s: sum(hm[cmap[ord(c)]][0] for c in s) / upm * FONTE
    LARGEUR_GRAS = _chasse('atkinson-hyperlegible-latin-700-normal.woff2')
    LARGEUR_ITAL = _chasse('atkinson-hyperlegible-latin-400-italic.woff2')
except Exception:                       # sans fontTools : une estimation large
    LARGEUR_GRAS = lambda s: len(s) * FONTE * 0.62
    LARGEUR_ITAL = lambda s: len(s) * FONTE * 0.58


def lire(s):
    """« Vertébrés(requin, Ostéichthyens(thon, …)) » -> (valeur, [enfants]) ; une feuille : (valeur, [])."""
    pos = 0

    def arbre():
        nonlocal pos
        m = re.match(r'\s*([^(),]+?)\s*(?=[(),]|$)', s[pos:])
        val = m.group(1)
        pos += m.end()
        enfants = []
        if pos < len(s) and s[pos] == '(':
            pos += 1
            while True:
                enfants.append(arbre())
                while s[pos] == ' ':
                    pos += 1
                if s[pos] == ',':
                    pos += 1
                    continue
                pos += 1        # ')'
                break
        return (val, enfants)

    a = arbre()
    assert pos == len(s), (s, pos)
    return a


# Sur le dessin, un ancêtre commun porte un caractère que partagent les espèces placées sous lui, et elles seules
# parmi les neuf, sauf perte, dite sur la page (la baleine : 4 membres, double poulie) ; sources : source/LISEZMOI.md.
# Le nom du groupe est dans la légende de la page.
CARACTERES = {
    'Vertébrés': 'vertèbres', 'Ostéichthyens': 'os', 'Tétrapodes': '4 membres', 'Amniotes': 'amnios',
    'Sauropsidés': 'écailles soudées', 'Mammifères': 'mamelles', 'Primates': 'ongles plats',
    'Cétartiodactyles': 'double poulie',
}


def mesurer(n, p=0):
    v, enfants = n
    feuille = not enfants
    texte = v if feuille else CARACTERES.get(v, v)
    largeur = (LARGEUR_GRAS(texte) if feuille else LARGEUR_ITAL(texte)) + 2 * PAD
    return {'v': v, 't': texte, 'feuille': feuille, 'w': largeur, 'p': p, 'enf': [mesurer(e, p + 1) for e in enfants]}


def placer(n):
    """Placement de Reingold et Tilford, largeurs variables. Renvoie le contour {profondeur: (gauche, droite)}
    du sous-arbre, en coordonnées relatives au centre de sa racine ; pose n['dx'] (décalage des enfants)."""
    if not n['enf']:
        return {n['p']: (-n['w'] / 2, n['w'] / 2)}
    contours, positions = [], []
    for e in n['enf']:
        c = placer(e)
        if not contours:
            x = 0.0
        else:
            # le plus petit décalage qui sépare ce sous-arbre de tous ceux déjà posés, à chaque profondeur
            gauche = fusion(contours, positions)
            x = max(gauche[p][1] + ECART - c[p][0] for p in c if p in gauche)
        contours.append(c)
        positions.append(x)
    milieu = (positions[0] + positions[-1]) / 2
    for e, x in zip(n['enf'], positions):
        e['x'] = x - milieu
    tout = fusion(contours, [x - milieu for x in positions])
    tout[n['p']] = (-n['w'] / 2, n['w'] / 2)
    return tout


def fusion(contours, positions):
    t = {}
    for c, x in zip(contours, positions):
        for p, (g, d) in c.items():
            if p in t:
                t[p] = (min(t[p][0], g + x), max(t[p][1], d + x))
            else:
                t[p] = (g + x, d + x)
    return t


def absolu(n, x0=0.0):
    n['X'] = x0
    for e in n['enf']:
        absolu(e, x0 + e['x'])


def tous(n):
    yield n
    for e in n['enf']:
        yield from tous(e)


def decrire(n):
    """Texte d'accessibilité : « Vertébrés a pour enfants requin (à gauche) et Ostéichthyens (à droite) ; … »."""
    phrases = []

    def visite(m):
        if not m['enf']:
            return
        nom = lambda x: x['v'] if x['feuille'] else f"{x['v']} ({x['t']})"
        if len(m['enf']) == 2:
            g, d = m['enf']
            phrases.append(f"{nom(m)} a pour enfant gauche {nom(g)} et pour enfant droit {nom(d)}")
        else:
            phrases.append(f"{nom(m)} a {len(m['enf'])} enfants : " + ', '.join(nom(e) for e in m['enf']))
        for e in m['enf']:
            visite(e)

    visite(n)
    feuilles = [m['v'] for m in tous(n) if m['feuille']]
    return ('Arbre phylogénétique de racine ' + n['v'] + ' : ' + ' ; '.join(phrases) +
            '. Espèces (feuilles) : ' + ', '.join(feuilles) + '.')


def svg(spec, ident, gras=(), titre=None, dy=DY, legende=False, coin=(), dy_coin=0, echelle=1.0):
    """Un arbre en SVG. gras : valeurs des nœuds dont l'étiquette et l'arête qui y mène sont en trait épais ;
    legende : en haut à droite (la place que laisse un arbre en peigne), un rectangle « une espèce » et une
    étiquette arrondie « un ancêtre commun » ; coin : des lignes de texte au même endroit, sous la légende."""
    racine = mesurer(lire(spec))
    contour = placer(racine)
    absolu(racine)
    gauche = min(g for g, d in contour.values())
    droite = max(d for g, d in contour.values())
    hmax = max(contour)
    ox = BORD - gauche
    W = droite - gauche + 2 * BORD
    Hs = hmax * dy + H + 2 * BORD
    X = lambda n: n['X'] + ox
    Y = lambda n: BORD + n['p'] * dy          # haut de l'étiquette
    aria = titre or decrire(racine)
    out = [f'<svg class="td-arbre" id="{ident}" viewBox="0 0 {W:.0f} {Hs:.0f}" width="{W * echelle:.0f}" height="{Hs * echelle:.0f}" '
           f'role="img" aria-label="{html.escape(aria, quote=True)}">']
    fins, epais = [], []
    for n in tous(racine):
        for e in n['enf']:
            d = f'M{X(n):.1f} {Y(n) + H:.1f}L{X(e):.1f} {Y(e):.1f}'
            (epais if (e['v'] in gras and n['v'] in gras) else fins).append(d)
    out.append('<g fill="none" stroke="currentColor" stroke-width="1.4">' + ''.join(f'<path d="{d}"/>' for d in fins) + '</g>')
    if epais:
        out.append('<g fill="none" stroke="currentColor" stroke-width="3.6">' + ''.join(f'<path d="{d}"/>' for d in epais) + '</g>')
    cadres, textes = [], []
    for n in tous(racine):
        x, y, w = X(n), Y(n), n['w']
        sw = 3 if n['v'] in gras else (1.6 if n['feuille'] else 1.2)
        if n['feuille']:
            cadres.append(f'<rect x="{x - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{H}" stroke-width="{sw}"/>')
            textes.append(f'<text x="{x:.1f}" y="{y + 16:.1f}" font-weight="700">{html.escape(n["v"])}</text>')
        else:
            cadres.append(f'<rect x="{x - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{H}" rx="{H / 2}" stroke-width="{sw}"/>')
            textes.append(f'<text x="{x:.1f}" y="{y + 16:.1f}" font-style="italic">{html.escape(n["t"])}</text>')
    out.append('<g fill="none" stroke="currentColor">' + ''.join(cadres) + '</g>')
    out.append(f'<g fill="currentColor" font-family="inherit" font-size="{FONTE}" text-anchor="middle">' + ''.join(textes) + '</g>')
    # la légende et le texte du coin, en haut à droite : jamais sur un nœud
    lignes = []
    if legende:
        lignes += [('feuille', 'une espèce'), ('interne', 'un ancêtre commun,'), ('texte', 'avec un caractère')]
    lignes += [('texte', t) for t in coin]
    if lignes:
        larg = max((24 + 8 + LARGEUR_ITAL(t)) if k != 'texte' else LARGEUR_ITAL(t) for k, t in lignes)
        x0, y0 = W - BORD - larg, BORD + dy_coin
        boite = (x0, y0, x0 + larg, y0 + len(lignes) * (H + 4))
        for n in tous(racine):
            bx0, bx1, by0, by1 = X(n) - n['w'] / 2, X(n) + n['w'] / 2, Y(n), Y(n) + H
            if bx1 > boite[0] - 4 and bx0 < boite[2] and by1 > boite[1] and by0 < boite[3] + 4:
                sys.exit(f'{ident} : la légende touche le nœud {n["v"]}')
        g = []
        for k, (genre, t) in enumerate(lignes):
            y = y0 + k * (H + 4)
            if genre == 'feuille':
                g.append(f'<rect x="{x0:.1f}" y="{y + 4:.1f}" width="24" height="{H - 8}" fill="none" stroke="currentColor" stroke-width="1.6"/>')
            elif genre == 'interne':
                g.append(f'<rect x="{x0:.1f}" y="{y + 4:.1f}" width="24" height="{H - 8}" rx="{(H - 8) / 2}" fill="none" stroke="currentColor" stroke-width="1.2"/>')
            tx = x0 if genre == 'texte' else x0 + 32
            g.append(f'<text x="{tx:.1f}" y="{y + 16:.1f}" font-style="italic">{html.escape(t)}</text>')
        out.append(f'<g fill="currentColor" font-family="inherit" font-size="{FONTE}">' + ''.join(g) + '</g>')
    out.append('</svg>')
    return ''.join(out)


ARBRE = ('Vertébrés(requin, Ostéichthyens(thon, Tétrapodes(grenouille, Amniotes('
         'Sauropsidés(margouillat, poule), Mammifères(Primates(humain, maki), Cétartiodactyles(zébu, baleine))))))')
MAMMIFERES = 'Mammifères(Primates(humain, maki), Cétartiodactyles(zébu, baleine))'
AMNIOTES = 'Amniotes(Sauropsidés(margouillat, poule), Mammifères(Primates(humain, maki), Cétartiodactyles(zébu, baleine)))'
POLYTOMIE = 'Amniotes(Sauropsidés(margouillat, tortue, poule), humain)'

FIGURES = {
    'arbre': lambda: svg(ARBRE, 'arbre-vertebres', legende=True, echelle=1.4),
    'arbre-descente': lambda: svg(ARBRE, 'arbre-descente', gras={'Vertébrés', 'Ostéichthyens', 'Tétrapodes', 'Amniotes', 'Mammifères'},
                                  coin=('En trait épais :', 'la descente pour', 'le maki et le zébu.'), dy_coin=DY // 2, echelle=1.4,
                                  titre="Le même arbre. En trait épais, le chemin de la racine au nœud mamelles (Mammifères) : "
                                        "vertèbres, os, 4 membres, amnios, mamelles. C'est la descente pour le maki et le zébu."),
    'mammiferes': lambda: svg(MAMMIFERES, 'arbre-mammiferes'),
    'amniotes': lambda: svg(AMNIOTES, 'arbre-amniotes'),
    'polytomie': lambda: svg(POLYTOMIE, 'arbre-polytomie',
                             titre="Amniotes a pour enfants Sauropsidés et humain ; Sauropsidés a trois enfants : "
                                   "margouillat, tortue et poule. Ce n'est plus un arbre binaire."),
}


def remplacer(texte):
    def rep(m):
        nom = m.group(1)
        if nom not in FIGURES:
            sys.exit(f'Dessin inconnu : {nom}')
        return f'<!--arbre:{nom}-->' + FIGURES[nom]() + '<!--/arbre-->'
    return re.sub(r'<!--arbre:([\w-]+)-->.*?<!--/arbre-->', rep, texte, flags=re.S)


def principal():
    for page in PAGES:
        with open(page, encoding='utf-8') as f:
            avant = f.read()
        apres = remplacer(avant)
        if apres != avant:
            with open(page, 'w', encoding='utf-8') as f:
                f.write(apres)
        n = len(re.findall(r'<!--arbre:', apres))
        print(f'{os.path.relpath(page, RACINE)} : {n} dessin(s)' + (' (mis à jour)' if apres != avant else ' (inchangés)'))
    if '--tailles' in sys.argv:
        for nom, f in FIGURES.items():
            m = re.search(r'viewBox="0 0 (\d+) (\d+)"', f())
            print(f'{nom:16} {m.group(1)} × {m.group(2)} px = {int(m.group(1)) * 0.2646:.0f} × {int(m.group(2)) * 0.2646:.0f} mm')


if __name__ == '__main__':
    principal()
