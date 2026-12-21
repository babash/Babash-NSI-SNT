#!/usr/bin/env python3
"""Mesure le blanc de chaque page d'un PDF de TD : le bas de page (T177, règle C14 de l'enseignant, 30/11 :
« Toutes les feuilles produites doivent être des pleines feuilles A4, pas d'espaces vacants laissés ») et les TROUS
à l'intérieur de la page (T250, règle C20, 2/12 : « […] la version papier, quand on l'imprime, il y a des trous
partout : c'est vraiment quelque chose à vérifier. On avait dit que tout devait être tassé, et là ce n'est pas du tout
le cas. »). Mode d'emploi, seuils et calibrage : charte/gabarit-td/LISEZMOI.md, « Nouveautés du 02/12 ».

Usage (à la racine du dépôt) :
    python3 -I charte/mesurer-blancs.py feuille.pdf [autre.pdf…] [--bas 15] [--cible 2] [--dense 80]
                                        [--image dossier/] [--tableau]

LA MESURE DE RÉFÉRENCE EST CELLE D'imprimer-td.py (sa ligne « blancs : » et ses alertes) : il appelle cet outil sur un
PDF de contrôle où la place pour répondre, la boîte des dessins et les cadres de code à leur largeur sont grisés.
Lancé seul sur un PDF (publié ou non), cet outil ne voit rien de grisé : il reconnaît la place pour écrire à son trait,
mais compte comme vide le blanc entre les branches d'un dessin à traits droits et à droite des lignes courtes d'un
cadre de code à sa largeur ; il donne donc une densité plus basse et des trous de plus (chiffres :
charte/essais/essai-cadre-occupe.py). Seul, il sert à un premier regard sur un PDF publié, jamais à juger une feuille.

La page est lue en grille de 1 mm (encre : gris < 250), dans la zone imprimée (du bord gauche au bord droit de
l'encre du document, de la première encre de la page à 10 mm du bord du bas, juste au-dessus du pied ; T459 : l'encre
du pied, sa police et sa hauteur ne changent aucune mesure). Pour chaque page :
- « bas » : la hauteur blanche sous la dernière encre de la page, en mm (alerte au-delà de 15 mm, --bas) ;
- « densité » : la part de la zone imprimée qui est occupée, en %. Est occupé : l'encre et ce qui l'entoure de près
  (un blanc plus étroit que 10 mm dans un sens : interligne, fin de paragraphe, gouttière, marge entre deux blocs),
  LA PLACE POUR ÉCRIRE (l'intérieur d'un cadre vide : cadre de dessin, case de tableau, cadre de code à écrire ;
  l'espace entre deux lignes d'écriture) et la boîte d'un dessin (arbre, graphe : le blanc entre ses branches).
  Est vide : tout carré blanc de 10 mm au moins, bas de page compris. Repère (calibré en regardant les pages, voir
  le LISEZMOI) : les pages denses du dépôt font 88 à 92 % ; les pages des arbres, 61 à 89 % ; alerte sous 80 % (--dense) ;
- « trous » : les rectangles blancs à l'intérieur de la page qui ne sont ni une marge normale ni une place pour
  écrire. Une marge normale est étroite dans un sens : gouttière entre colonnes (moins de 15 mm de large),
  interligne et espace entre deux blocs (moins de 8 mm de haut). Un trou :
    · à côté d'un bloc (dessin, tableau, code, texte), ou sous une colonne plus courte que sa voisine, ou à côté
      d'un bloc étroit laissé seul sur la largeur : au moins 15 mm de large et 13 mm de haut (plus haut que la dernière
      ligne d'un paragraphe et l'espace qui la suit) ;
    · entre deux blocs, sur presque toute la largeur (au moins 60 % de la zone) : au moins 8 mm de haut, que le bloc
      du dessous soit du texte, un encadré ou un tableau ;
    · dans un cadre plus large que son contenu (code court dans un cadre pleine largeur, quand même sa plus longue
      ligne s'arrête à 40 mm ou plus du bord) : au moins 40 mm de large ou 1000 mm² (en dessous, c'est une
      « Remarque », qui ne fait pas de la page une page trouée).
    · dans un encadré, sous (ou sur) un dessin qui couvre la moitié du blanc au moins (T265 : « À retenir », le texte à
      gauche, la figure à droite, rien sous la figure) : un trou, comme à côté d'un bloc ; un dessin est reconnu à ses
      traits obliques ou courbes, ou à sa boîte grisée dans le PDF de contrôle d'imprimer-td.py.
  N'est pas un trou : la ligne d'un titre de partie posé sur son filet (seul compte le blanc au-dessus du titre) ;
  les 7 mm au-dessus d'une ligne d'écriture (un trait seul, sans montant à ses bouts) ; la fin de lignes courtes d'un
  paragraphe contre la marge droite (de la prose) ; un petit écart à l'intérieur d'un cadre (un commentaire aligné).
  Chaque trou a son alerte : la page, la position (x, y en mm depuis le coin haut gauche de la feuille), la taille,
  et ce qui le borde (« à droite de « L'arbre 7… » », « sous un dessin »…), pour le retrouver sur la feuille.
La place pour répondre n'est jamais un trou : imprimer-td.py mesure un PDF de contrôle où les lignes, les cases et les
cadres à remplir sont grisés ; sur un PDF publié (appelé seul), les cadres vides et les lignes d'écriture sont
reconnus à leur trait.

--image dossier/ : écrit, pour chaque page, l'image de la page avec les trous surlignés en rouge et numérotés comme
les alertes, les petits blancs dans un cadre en tirets orange (PNG, 75 ppp).
--tableau : une ligne par PDF (pages, pages trouées, trous, remarques, densité la plus basse, densité
moyenne), pour un état des lieux.
Avec --cible N (ou data-pages-cible="N" sur <main>, lu par imprimer-td.py) : alerte pour un nombre de pages ≠ N.

Code de sortie : 0 (les alertes ne bloquent pas).
"""
import os
import re
import subprocess
import sys

SEUIL_ENCRE = 250                  # gris 0-255 : en dessous, c'est de l'encre (un gris très clair compte)
PIED_MM = 12                       # @page margin-bottom des TD : le pied de page A4 est dessous
ZONE_BAS_MM = 10                   # T459 : la zone mesurée s'arrête à 10 mm du bord du bas, quel que soit le pied
CARRE_MM = 10                      # densité : un blanc plus étroit que 10 mm dans un sens n'est pas compté vide
TROU_L, TROU_H = 15, 13            # un trou à côté d'un bloc : 15 mm de large et 13 mm de haut au moins
BANDE_H, BANDE_PART = 8, 0.6       # un trou entre deux blocs : 8 mm de haut, sur 60 % de la largeur au moins
DENSE = 80                         # en dessous (en %), la page est signalée peu dense (calibré : LISEZMOI, 02/12)
CADRE_TROU_L, CADRE_TROU_A = 40, 1000   # dans un cadre (code plus étroit que son cadre) : un trou à 40 mm de large ou 1000 mm²
TROUS_MAX = 12                     # au plus 12 trous par page (les plus grands d'abord)


def pages_pdf(pdf):
    sortie = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    return int(next(l for l in sortie.splitlines() if l.startswith('Pages:')).split()[1])


def grille(pdf, page):
    """La page en grille de 1 mm : 1 = encre, 0 = blanc (bytearray par rangée). Renvoie (grille, largeur, hauteur)."""
    img = subprocess.run(['pdftoppm', '-r', '50.8', '-gray', '-f', str(page), '-l', str(page), pdf], capture_output=True).stdout
    entete, _, donnees = img.partition(b'\n255\n')
    larg, haut = (int(v) for v in entete.split()[1:3])
    W, H = larg // 2, haut // 2
    g, gris = [], []
    for y in range(H):
        r1, r2 = donnees[(2 * y) * larg:(2 * y + 1) * larg], donnees[(2 * y + 1) * larg:(2 * y + 2) * larg]
        g.append(bytearray(1 if min(r1[2 * x], r1[2 * x + 1], r2[2 * x], r2[2 * x + 1]) < SEUIL_ENCRE else 0 for x in range(W)))
        # T265 : le gris uni du PDF de contrôle d'imprimer-td.py (#ddd : la boîte d'un dessin, un cadre de code à sa largeur)
        gris.append(bytearray(1 if all(GRIS_MIN <= v <= GRIS_MAX for v in (r1[2 * x], r1[2 * x + 1], r2[2 * x], r2[2 * x + 1])) else 0 for x in range(W)))
    GRIS[(pdf, page)] = gris
    return g, W, H


GRIS = {}
GRIS_MIN, GRIS_MAX = 205, 235


def boites_grises(gris, x0, x1, y0, y1):
    """Les boîtes grisées par imprimer-td.py (dessins, cadres de code à leur largeur) : les rectangles englobants des
    plages de gris uni d'au moins 8 × 8 mm (T265)."""
    vu = set()
    out = []
    for sy in range(y0, y1):
        for sx in range(x0, x1):
            if not gris[sy][sx] or (sx, sy) in vu:
                continue
            pile, xs, ys = [(sx, sy)], [], []
            vu.add((sx, sy))
            while pile:
                x, y = pile.pop()
                xs.append(x)
                ys.append(y)
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if x0 <= nx < x1 and y0 <= ny < y1 and gris[ny][nx] and (nx, ny) not in vu:
                        vu.add((nx, ny))
                        pile.append((nx, ny))
            if max(xs) - min(xs) >= 7 and max(ys) - min(ys) >= 7:
                out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


def lignes_de_texte(pdf):
    """{page: [(x0, y0, x1, y1, texte)]} en mm, lu par pdftotext -bbox-layout (pour nommer ce qui borde un trou)."""
    x = subprocess.run(['pdftotext', '-bbox-layout', pdf, '-'], capture_output=True, text=True).stdout
    pt = 25.4 / 72
    out, page, ligne = {}, 0, None
    for l in x.splitlines():
        if '<page ' in l:
            page += 1
            out[page] = []
        elif '<line ' in l:
            m = re.search(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)"', l)
            ligne = [float(v) * pt for v in m.groups()] + [[]]
        elif '<word ' in l and ligne is not None:
            ligne[4].append(re.sub(r'<[^>]+>', '', l).strip())
        elif '</line>' in l and ligne is not None:
            # (les repères invisibles du PDF de contrôle d'imprimer-td.py, « QXM12Q », ne sont pas du texte)
            mots = ' '.join(x for x in (re.sub(r'QXM\d+Q', '', w) for w in ligne[4]) if x).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'").replace('&apos;', "'")
            out[page].append((ligne[0], ligne[1], ligne[2], ligne[3], mots))
            ligne = None
    return out


def plus_grand_vide(g, x0, x1, y0, y1, lmin, hmin):
    """Le plus grand rectangle blanc (aire) d'au moins lmin × hmin dans [x0, x1[ × [y0, y1[ : (x, y, l, h) ou None.
    (0 = blanc ; toute autre valeur est occupée)"""
    n = x1 - x0
    if n <= 0:
        return None
    hauteurs = [0] * n
    meilleur, aire = None, 0
    for y in range(y0, y1):
        ligne = g[y]
        for i in range(n):
            hauteurs[i] = hauteurs[i] + 1 if not ligne[x0 + i] else 0
        pile = []
        for i in range(n + 1):
            h = hauteurs[i] if i < n else 0
            debut = i
            while pile and pile[-1][1] >= h:
                d, hh = pile.pop()
                larg = i - d
                if hh >= hmin and larg >= lmin and hh * larg > aire:
                    meilleur, aire = (x0 + d, y - hh + 1, larg, hh), hh * larg
                debut = d
            pile.append((debut, h))
    return meilleur


def bornes(g, W, H):
    """(haut, bas, derniere) de la page : première encre, bas de la zone mesurée, dernière encre au-dessus.
    T459 : le bas de la zone ne dépend pas de l'encre du pied de page. Pour un TD, la zone s'arrête à 10 mm du bord :
    c'est là qu'elle s'arrêtait avec le pied en police du code (son encre commence à 288 mm du haut), quand les seuils
    ont été calibrés (30/11, 2/12). Avant T459, elle s'arrêtait au haut de l'encre du pied : le pied de deux noms en
    police du texte (T393), qui commence 0,17 mm plus bas (une rangée de la grille de 1 mm), donnait 1 mm de blanc en
    plus sans que la page change. Un pied plus haut que la marge (LaTeX) : s'il descend dans la marge (un sujet), la zone
    s'arrête au-dessus de lui ; tout entier au-dessus (un cours), il n'est pas reconnu et il est mesuré avec la page."""
    lignes = [y for y in range(H) if any(g[y])]
    bas = H - ZONE_BAS_MM
    if not lignes:
        return 0, bas, 0
    # le pied : la dernière bande d'encre, fine, dans les 25 mm du bas, avec du blanc au-dessus. Dans la marge du bas
    # (celui des TD), il n'est pas mesuré : ses rangées sont effacées de la grille, quelle que soit sa hauteur. Plus
    # HAUT que la marge (un autre document : LaTeX…), la zone mesurée s'arrête au-dessus de lui.
    der = lignes[-1]
    if der >= H - PIED_MM:
        debut = der
        while debut - 1 in lignes and der - debut < 8:
            debut -= 1
        if der - debut < 8 and debut >= H - 25 and not any(any(g[y]) for y in range(debut - 3, debut)):
            if debut >= H - PIED_MM:
                for y in range(debut, der + 1):
                    g[y] = bytearray(len(g[y]))
                lignes = [y for y in lignes if y < debut]
            else:
                bas = debut - 1
        if not lignes:
            return 0, bas, 0
    haut = lignes[0]
    derniere = max([y for y in lignes if y < bas] or [haut])
    return haut, bas, derniere


def remplir_cadres(g, x0, x1, y0, y1):
    """La place pour écrire : l'intérieur d'un cadre vide (blanc entouré d'un trait sur ses quatre côtés) et l'espace
    entre deux lignes d'écriture (bande blanche bordée dessus ET dessous par un trait continu) deviennent occupés (2).
    Renvoie le nombre de cadres et de bandes d'écriture trouvés."""
    vu = [bytearray(x1 - x0) for _ in range(y1 - y0)]
    n = 0
    for sy in range(y0, y1):
        for sx in range(x0, x1):
            if g[sy][sx] or vu[sy - y0][sx - x0]:
                continue
            # composante connexe du blanc (4-voisins), limitée à la zone
            pile, cases = [(sx, sy)], []
            vu[sy - y0][sx - x0] = 1
            ax, bx, ay, by = sx, sx, sy, sy
            bord = False
            while pile:
                x, y = pile.pop()
                cases.append((x, y))
                ax, bx, ay, by = min(ax, x), max(bx, x), min(ay, y), max(by, y)
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if nx < x0 or nx >= x1 or ny < y0 or ny >= y1:
                        bord = True
                        continue
                    if not g[ny][nx] and not vu[ny - y0][nx - x0]:
                        vu[ny - y0][nx - x0] = 1
                        pile.append((nx, ny))
            l, h = bx - ax + 1, by - ay + 1
            if bord or l < 5 or h < 4 or len(cases) < 0.97 * l * h:
                continue
            # entouré : un cadre (trait sur les quatre côtés, la composante est presque un rectangle)
            for x, y in cases:
                g[y][x] = 2
            n += 1
    # lignes d'écriture : une bande blanche de 4 à 9 mm de haut, sous un trait continu et au-dessus d'un trait continu
    # (au moins 20 mm), sur toute sa largeur
    for y in range(y0 + 1, y1 - 4):
        ligne = g[y]
        x = x0
        while x < x1:
            if ligne[x] or not g[y - 1][x]:
                x += 1
                continue
            # début d'un segment blanc sous de l'encre : sa longueur sous un trait continu
            d = x
            while x < x1 and not ligne[x] and g[y - 1][x]:
                x += 1
            if x - d < 20:
                continue
            for h in range(4, 10):
                yy = y + h
                if yy >= y1:
                    break
                if all(g[yy][xx] for xx in range(d, x)) and all(not g[y + k][xx] or g[y + k][xx] == 2 for k in range(h) for xx in range(d, x)):
                    for k in range(h):
                        for xx in range(d, x):
                            g[y + k][xx] = 2
                    n += 1
                    break
    return n


def remplir_figures(g, texte, x0, x1, y0, y1, boites=None):
    """Un dessin (arbre, graphe, schéma) occupe toute sa boîte : le blanc entre ses branches ou entre ses
    nœuds n'est pas un trou. On regroupe l'encre qui n'est pas du texte (pdftotext) en blocs de traits qui se touchent ;
    un bloc d'au moins 8 × 8 mm qui a des traits obliques ou courbes (un dessin, pas un cadre de code, un encadré ou
    un tableau, tout en traits droits) remplit sa boîte, légende comprise. Renvoie le nombre de figures."""
    H = len(g)
    W = len(g[0])
    texte_m = [bytearray(W) for _ in range(H)]
    for a, b, c, d, t in texte:
        for y in range(max(0, int(b)), min(H, int(d + 1))):
            for x in range(max(0, int(a)), min(W, int(c + 1))):
                texte_m[y][x] = 1
    vu = [bytearray(W) for _ in range(H)]
    n = 0
    for sy in range(y0, y1):
        for sx in range(x0, x1):
            if g[sy][sx] != 1 or texte_m[sy][sx] or vu[sy][sx]:
                continue
            pile, cases = [(sx, sy)], []
            vu[sy][sx] = 1
            while pile:
                x, y = pile.pop()
                cases.append((x, y))
                for ny in range(max(y0, y - 1), min(y1, y + 2)):
                    rg, rt, rv = g[ny], texte_m[ny], vu[ny]
                    for nx in range(max(x0, x - 1), min(x1, x + 2)):
                        if rg[nx] == 1 and not rt[nx] and not rv[nx]:
                            rv[nx] = 1
                            pile.append((nx, ny))
            xs = [c[0] for c in cases]
            ys = [c[1] for c in cases]
            ax, bx, ay, by = min(xs), max(xs), min(ys), max(ys)
            if bx - ax < 7 or by - ay < 7:
                continue
            # un dessin a des traits obliques ou courbes (branches, ronds) ; un cadre de code, un encadré ou un tableau
            # n'a que des traits droits : il n'est pas rempli (ses cases vides le sont déjà, comme cadres)
            ens = set(cases)

            def course(x, y, dx, dy):
                n = 1
                for sens in (1, -1):
                    i = 1
                    while (x + sens * i * dx, y + sens * i * dy) in ens:
                        n, i = n + 1, i + 1
                return n
            # part de l'encre hors de tout trait droit (horizontal ou vertical d'au moins 4 mm) : 12 à 31 % pour un
            # arbre ou un tournoi dessinés, 0 à 2 % pour un cadre de code, un encadré, un tableau (mesuré, T250)
            obliques = sum(1 for x, y in cases if course(x, y, 1, 0) < 4 and course(x, y, 0, 1) < 4)
            if obliques < 15 or obliques < 0.06 * len(cases):
                continue
            # sa légende (une ligne de texte centrée sous la figure ou au-dessus, à moins de 4 mm) en fait partie
            for a, b, c, d, t in texte:
                if ax <= (a + c) / 2 <= bx and (0 <= b - by <= 4 or 0 <= ay - d <= 4):
                    ay, by = min(ay, int(b)), max(by, min(y1 - 1, int(d)))
            for y in range(ay, by + 1):
                r = g[y]
                for x in range(ax, bx + 1):
                    if not r[x]:
                        r[x] = 2
            if boites is not None:
                boites.append((ax, ay, bx, by))
            n += 1
    return n


def blanc_ouvert(g, x0, x1, y0, y1, s=CARRE_MM):
    """Le nombre de cases blanches couvertes par un carré blanc de s × s mm (le « vide » de la page)."""
    W, H = x1 - x0, y1 - y0
    if W < s or H < s:
        return 0
    # somme cumulée de l'occupation
    S = [[0] * (W + 1) for _ in range(H + 1)]
    for y in range(H):
        ligne, acc, Sy, Sy1 = g[y0 + y], 0, S[y], S[y + 1]
        for x in range(W):
            acc += 1 if ligne[x0 + x] else 0
            Sy1[x + 1] = Sy[x + 1] + acc
    # coins des carrés entièrement blancs, puis leur étendue (différences cumulées)
    D = [[0] * (W + 1) for _ in range(H + 1)]
    for y in range(H - s + 1):
        Sa, Sb, Dy, Ds = S[y], S[y + s], D[y], D[y + s]
        for x in range(W - s + 1):
            if Sb[x + s] - Sa[x + s] - Sb[x] + Sa[x] == 0:
                Dy[x] += 1
                Dy[x + s] -= 1
                Ds[x] -= 1
                Ds[x + s] += 1
    n = 0
    col = [0] * (W + 1)
    for y in range(H):
        acc = 0
        Dy = D[y]
        for x in range(W):
            col[x] += Dy[x]
            acc += col[x]
            if acc > 0:
                n += 1
    return n


def encre_a_cote(g, x, y, l, h, cote, d=4):
    """Part des rangées (ou colonnes) du trou qui ont de l'encre (ou une place pour écrire) à moins de d mm du côté."""
    if cote in ('gauche', 'droite'):
        xs = range(max(0, x - d), x) if cote == 'gauche' else range(x + l, min(len(g[0]), x + l + d))
        return sum(1 for yy in range(y, y + h) if any(g[yy][xx] for xx in xs)) / h
    ys = range(max(0, y - d), y) if cote == 'haut' else range(y + h, min(len(g), y + h + d))
    return sum(1 for xx in range(x, x + l) if any(g[yy][xx] for yy in ys)) / l


def voisin(texte, x, y, l, h, cote):
    """Le texte le plus proche du trou, du côté donné (à moins de 25 mm), ou None."""
    meilleur, dist = None, 25
    for a, b, c, d, t in texte:
        if not t.strip():
            continue
        if cote == 'gauche' and c <= x + 1 and b < y + h and d > y:
            e = x - c
        elif cote == 'droite' and a >= x + l - 1 and b < y + h and d > y:
            e = a - (x + l)
        elif cote == 'haut' and d <= y + 1 and a < x + l and c > x:
            e = y - d
        else:
            continue
        if e < dist:
            meilleur, dist = t, e
    if meilleur is None:
        return None
    meilleur = ' '.join(meilleur.split())
    return '« ' + (meilleur[:38] + '…' if len(meilleur) > 39 else meilleur) + ' »'


def dans_un_cadre(g, x, y, l, h):
    """Le blanc est-il à l'intérieur d'un cadre (cadre de code, encadré, case d'un tableau) : un trait vertical continu
    sur toute sa hauteur à sa gauche et à sa droite (les bords du cadre), un trait horizontal continu au-dessus et
    au-dessous (à moins de 80 mm) ? Renvoie False (pas dans un cadre) ; True (le blanc va jusqu'au bord droit : le cadre
    est plus large que son contenu) ; 'fin de lignes' (une autre ligne du cadre couvre plus de la moitié du blanc : la
    fin courte de lignes de code ou de texte) ; 'interne' (un blanc entre deux contenus du cadre : un commentaire aligné,
    une figure à côté d'un texte)."""
    H, W = len(g), len(g[0])
    def plein(xx):
        return all(g[yy][xx] == 1 for yy in range(y, y + h))
    droite, contre = None, True
    for xx in range(x + l, W):
        if plein(xx):
            droite = xx
            break
        if any(g[yy][xx] in (1, 2) for yy in range(y, y + h)):
            contre = False
    gauche = next((xx for xx in range(x - 1, -1, -1) if plein(xx)), None)
    if droite is None or gauche is None:
        return False
    def trait(yy):
        return all(g[yy][xx] == 1 for xx in range(x, x + l))
    dessus = next((yy for yy in range(y - 1, max(0, y - 80) - 1, -1) if trait(yy)), None)
    dessous = next((yy for yy in range(y + h, min(H, y + h + 80)) if trait(yy)), None)
    if dessus is None or dessous is None:
        return False
    if not contre:
        return 'interne'
    # une autre ligne du cadre couvre plus de la moitié du blanc : c'est la fin courte de lignes de code ou de texte (un
    # code dont la ligne la plus longue fixe la largeur), pas un cadre trop large
    pleine = any(g[yy][xx] == 1 for yy in range(dessus + 2, dessous - 1) if not y - 1 <= yy <= y + h
                 for xx in range(x + l // 2, x + l - 2))
    if not pleine:
        return True
    # … sauf si même la plus longue ligne du cadre s'arrête à 40 mm ou plus de son bord droit : le cadre est trop large
    plus_a_droite = max((xx for yy in range(dessus + 1, dessous) for xx in range(gauche + 1, droite) if g[yy][xx] == 1), default=droite)
    return 'fin de lignes' if droite - plus_a_droite < CADRE_TROU_L else True


def fin_de_prose(g, texte, x, y, l, h, x0, x1, boites=()):
    """Le blanc touche la marge droite, et chacune de ses rangées (ou presque) est soit à droite de la fin d'une ligne de
    texte, soit l'espace entre deux paragraphes (une rangée sans encre sur toute la largeur) ; aucun trait (bord de
    tableau ou de cadre, dessin) ne le borde à gauche : c'est la fin de lignes courtes de paragraphes (de la prose),
    pas un trou."""
    if x + l < x1 - 2:
        return False
    if any(sum(1 for yy in range(y, y + h) if g[yy][xx] == 1) >= .6 * h for xx in range(max(x0, x - 3), x)):
        return False
    rangs = set()
    for a, b, c, d, t in texte:
        # une ligne de texte, sauf une étiquette située dans la boîte d'un dessin (l'étiquette d'un nœud n'est pas de la prose)
        cx, cy = (a + c) / 2, (b + d) / 2
        dans_dessin = any(ax <= cx <= bx and ay <= cy <= by for ax, ay, bx, by in boites)
        if c <= x + 1 and t.strip() and not dans_dessin:
            rangs.update(range(max(y, int(b)), min(y + h, int(d) + 1)))
    bons = sum(1 for yy in range(y, y + h) if yy in rangs or not any(g[yy][x0:x]))
    # (des lignes de texte sur au moins un tiers de sa hauteur : un blanc sans rien à sa gauche est un vide, pas de la prose)
    return bons >= .9 * h and len(rangs) >= h / 3


def ligne_d_ecriture(g, x, y, l, h):
    """Le blanc est-il posé sur une ligne d'écriture : un trait continu sous lui, qui n'est ni le haut ni le bas d'un cadre
    ou d'un tableau (aucun montant ne part de ses deux bouts) ?"""
    H, W = len(g), len(g[0])
    yl = y + h
    if yl + 3 >= H or sum(1 for xx in range(x, x + l) if g[yl][xx] == 1) < .9 * l:
        return False
    a, b = x, x + l - 1
    while a > 0 and g[yl][a - 1] == 1:
        a -= 1
    while b < W - 1 and g[yl][b + 1] == 1:
        b += 1
    def montant(xx, dedans):
        # un trait vertical FIN qui part de ce bout, vers le bas (haut d'un cadre) ou vers le haut (bas d'un cadre) ;
        # l'étiquette pleine « QUESTION 7 », accrochée sous le filet d'une question, n'en est pas un
        for c in range(max(0, xx - 1), min(W, xx + 2)):
            for sens in (1, -1):
                if all(0 <= yl + sens * k < H and g[yl + sens * k][c] == 1 for k in (1, 2, 3)):
                    # fin : sur l'une des trois rangées, l'encre ne s'étend pas à plus de 2 mm vers l'intérieur
                    def largeur(r):
                        n = 0
                        while 0 <= c + dedans * (n + 1) < W and g[r][c + dedans * (n + 1)] == 1 and n < 8:
                            n += 1
                        return n
                    if min(largeur(yl + sens * k) for k in (1, 2, 3)) <= 2:
                        return True
        return False
    return not montant(a, 1) and not montant(b, -1)


def titre_de_partie(g, texte, x, y, l, h, x0):
    """Le blanc est-il la ligne d'un titre de partie (h2 : texte de 14 pt, 7,4 mm de haut, contre la marge gauche, posé
    sur son filet continu sous le blanc) ? Renvoie le haut du titre (mm), ou None."""
    if y + h >= len(g) or sum(1 for xx in range(x, x + l) if g[y + h][xx] == 1) < .9 * l:
        return None
    for a, b, c, d, t in texte:
        if d - b >= 6.8 and a <= x0 + 3 and c <= x + 2 and y + h - 4 <= d <= y + h + 1.5 and b < y + h:
            return max(y, int(b))
    return None


def decrire(g, texte, x, y, l, h, Z, x0=None, x1=None, boites=()):
    """Ce qui borde le trou, en mots : le genre et le voisin."""
    # d'abord le cadre (un code court dans un cadre pleine largeur touche aussi la marge droite), puis la prose
    cadre = dans_un_cadre(g, x, y, l, h)
    if not cadre and x1 is not None and fin_de_prose(g, texte, x, y, l, h, x0, x1, boites):
        return 'fin de lignes', 'à droite de lignes de texte courtes (la fin d\'un paragraphe)'
    if cadre == 'fin de lignes':
        # T265 : un blanc sous (ou sur) un dessin, dans un encadré (« À retenir » : texte à gauche, figure à droite, rien
        # sous la figure) n'est pas la fin de lignes courtes : le dessin, juste au-dessus ou au-dessous, couvre le blanc
        # sur la moitié de sa largeur au moins. Un cadre de code n'a pas de dessin : il n'est pas touché.
        for ax, ay, bx, by in boites:
            recouvre = min(bx, x + l - 1) - max(ax, x) + 1
            # (12 mm : la légende du dessin peut être entre lui et le blanc)
            if recouvre >= l / 2 and (0 <= y - by <= 12 or 0 <= ay - (y + h) <= 12):
                return 'sous un bloc', ('dans un encadré, ' + ('sous un dessin' if 0 <= y - by <= 12 else 'au-dessus d\'un dessin')
                                        + ' : une colonne plus courte que sa voisine ? (un bloc de plus à côté du texte, ou le dessin plus grand)')
        return 'fin de lignes', 'à droite de lignes courtes, dans un cadre que sa plus longue ligne remplit'
    if cadre == 'interne':
        if l < CADRE_TROU_L and l * h < CADRE_TROU_A:
            return 'fin de lignes', 'entre deux contenus d\'un cadre (un commentaire aligné, un petit écart)'
        gauche = voisin(texte, x, y, l, h, 'gauche')
        return 'à côté', 'dans un cadre' + (f', à droite de {gauche}' if gauche else '') + ' : un bloc de plus, ou un cadre plus étroit ?'
    if cadre:
        gauche = voisin(texte, x, y, l, h, 'gauche')
        return 'dans un cadre', ('dans un cadre plus large que son contenu' + (f', à droite de {gauche}' if gauche else '')
                                 + ' : un cadre à la taille du code ou du tableau, et un autre bloc à côté ?')
    if l >= BANDE_PART * Z:
        haut = voisin(texte, x, y, l, h, 'haut')
        return 'entre deux blocs', 'vide entre deux blocs' + (f', sous {haut}' if haut else '')
    g_ = encre_a_cote(g, x, y, l, h, 'gauche') >= .3
    d_ = encre_a_cote(g, x, y, l, h, 'droite') >= .3
    def nom(cote):
        return voisin(texte, x, y, l, h, cote) or 'un dessin, un cadre ou un tableau'

    def de(cote):
        v = voisin(texte, x, y, l, h, cote)
        return f'de {v}' if v else "d'un dessin, d'un cadre ou d'un tableau"
    if g_ and d_:
        return 'entre deux colonnes', f'entre {nom("gauche")} et {nom("droite")} : une colonne plus courte que sa voisine ?'
    if g_:
        return 'à côté', f'à droite {de("gauche")}'
    if d_:
        return 'à côté', f'à gauche {de("droite")}'
    haut = voisin(texte, x, y, l, h, 'haut')
    return 'sous un bloc', f'sous {haut or "un dessin, un cadre ou un tableau"} : une colonne plus courte, un bloc étroit seul sur la largeur ?'


def pleine_largeur(r, W):
    """Une rangée dont l'encre touche un bord de la feuille (un bandeau à fond perdu)."""
    return any(r[:3]) or any(r[W - 3:])


def zone_x(grilles):
    """Les bords gauche et droit de l'encre du document (hors pied de page et hors bandeau à fond perdu)."""
    x0s, x1s = [], []
    for g, W, H, (haut, bas, der) in grilles:
        for y in range(haut, bas):
            r = g[y]
            if any(r) and not pleine_largeur(r, W):
                x0s.append(next(i for i in range(W) if r[i]))
                x1s.append(W - next(i for i in range(W) if r[W - 1 - i]))
    if not x0s:
        return 12, 198
    x0s.sort()
    x1s.sort()
    # pas de valeur extrême isolée : le 1er et le 99e centile
    return x0s[len(x0s) // 100], x1s[-1 - len(x1s) // 100]


def mesurer(pdf, rect=None, maxi=TROUS_MAX, image=None):
    """Pour chaque page : {'page', 'bas' (mm), 'derniere' (mm), 'densite' (%), 'trous' [dict], 'vides' [(x, y, l, h)],
    'cadres'}. (rect : ancien paramètre, ignoré.)"""
    n = pages_pdf(pdf)
    texte = lignes_de_texte(pdf)
    grilles = []
    for k in range(1, n + 1):
        g, W, H = grille(pdf, k)
        grilles.append((g, W, H, bornes(g, W, H)))
    x0, x1 = zone_x(grilles)
    Z = x1 - x0
    out = []
    for k, (g, W, H, (haut, bas, derniere)) in enumerate(grilles, 1):
        x1k = min(x1, W)
        # (les cadres sont cherchés un peu au-delà de la zone : le bord d'un tableau pleine largeur est sur sa limite)
        cadres = remplir_cadres(g, max(0, x0 - 3), min(W, x1k + 3), haut, bas)
        boites = []
        figures = remplir_figures(g, texte.get(k, []), x0, x1k, haut, bas, boites)
        boites += boites_grises(GRIS.pop((pdf, k)), x0, x1k, haut, bas)
        surface = max(1, (x1k - x0) * (bas - haut))
        vide = blanc_ouvert(g, x0, x1k, haut, bas)
        densite = round(100 * (1 - vide / surface))
        # le bandeau (dessin à fond perdu, en haut de la page) n'est pas fouillé : ses ciels ne sont pas des trous
        dessous = haut
        for y in range(haut, min(bas, haut + 45)):
            if pleine_largeur(g[y], W):
                dessous = y + 1
        trous = []
        for lmin, hmin in ((TROU_L, TROU_H), (int(BANDE_PART * Z + .999), BANDE_H)):
            while len(trous) < maxi:
                r = plus_grand_vide(g, x0, x1k, dessous, derniere + 1, lmin, hmin)
                if not r:
                    break
                x, y, l, h = r
                # la ligne d'un titre de partie (texte de 14 pt, posé sur son filet continu) n'est pas un vide : seul compte
                # le blanc au-dessus du titre ; de même, les 7 mm au-dessus d'une ligne d'écriture sont la place pour écrire
                titre = titre_de_partie(g, texte.get(k, []), x, y, l, h, x0)
                if titre is None and ligne_d_ecriture(g, x, y, l, h):
                    titre = max(y, y + h - 7)
                if titre is not None:
                    hh = titre - y
                    if hh >= hmin and (lmin == TROU_L or l >= BANDE_PART * Z):
                        for yy in range(titre, y + h):
                            for xx in range(x, x + l):
                                g[yy][xx] = 4
                        h = hh
                    else:
                        for yy in range(y, y + h):
                            for xx in range(x, x + l):
                                g[yy][xx] = 4
                        continue
                genre, ou = decrire(g, texte.get(k, []), x, y, l, h, Z, x0, x1k, boites)
                trous.append({'x': x, 'y': y, 'l': l, 'h': h, 'genre': genre, 'ou': ou})
                for yy in range(y, y + h):
                    for xx in range(x, x + l):
                        g[yy][xx] = 3
        trous.sort(key=lambda t: (t['y'], t['x']))
        vides = [(t['x'], t['y'], t['l'], t['h']) for t in trous if vrai_trou(t)]
        out.append({'page': k, 'bas': bas - 1 - derniere, 'derniere': derniere, 'densite': densite, 'trous': trous,
                    'vides': vides, 'cadres': cadres, 'figures': figures})
    if image:
        surligner(pdf, out, image)
    return out


def police_image(taille):
    """Une police qui a les lettres accentuées (DejaVu, si elle est installée), sinon celle de Pillow."""
    from PIL import ImageFont
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, taille)
        except OSError:
            pass
    return ImageFont.load_default()


def surligner(pdf, mesures, dossier):
    """Une image par page (75 ppp), les trous surlignés (cadre rouge épais et hachures), leur numéro dans un coin."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print('  (--image : Pillow manque, aucune image écrite)')
        return
    os.makedirs(dossier, exist_ok=True)
    police = police_image(14)
    base = os.path.join(dossier, os.path.splitext(os.path.basename(pdf))[0])
    subprocess.run(['pdftoppm', '-r', '75', '-png', pdf, base], check=True)
    mm = 75 / 25.4
    fichiers = sorted(f for f in os.listdir(dossier) if f.startswith(os.path.basename(base) + '-') and f.endswith('.png'))
    for m in mesures:
        f = next((x for x in fichiers if re.search(r'-0*%d\.png$' % m['page'], x)), None)
        if not f:
            continue
        im = Image.open(os.path.join(dossier, f)).convert('RGB')
        calque = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(calque)
        # les trous en rouge, numérotés comme les alertes ; les remarques (petit blanc dans un cadre) en orange, en tirets
        for i, t in enumerate(vrais_trous(m), 1):
            a, b = t['x'] * mm, t['y'] * mm
            c, e = (t['x'] + t['l']) * mm, (t['y'] + t['h']) * mm
            d.rectangle([a, b, c, e], fill=(230, 0, 60, 60), outline=(200, 0, 40, 255), width=3)
            d.rectangle([a, b, a + 26, b + 16], fill=(200, 0, 40, 255))
            d.text((a + 4, b + 1), str(i), fill=(255, 255, 255, 255), font=police)
        for t in m['trous']:
            if vrai_trou(t) or t['genre'] == 'fin de lignes':
                continue
            a, b = t['x'] * mm, t['y'] * mm
            c, e = (t['x'] + t['l']) * mm, (t['y'] + t['h']) * mm
            for k in range(int(a), int(c), 12):
                d.line([k, b, min(k + 6, c), b], fill=(230, 120, 0, 255), width=2)
                d.line([k, e, min(k + 6, c), e], fill=(230, 120, 0, 255), width=2)
            for k in range(int(b), int(e), 12):
                d.line([a, k, a, min(k + 6, e)], fill=(230, 120, 0, 255), width=2)
                d.line([c, k, c, min(k + 6, e)], fill=(230, 120, 0, 255), width=2)
        d.text((10, im.size[1] - 18), f"page {m['page']} : densité {m['densite']} % ; {len(vrais_trous(m))} trou(s) ; bas {m['bas']} mm", fill=(200, 0, 40, 255), font=police)
        Image.alpha_composite(im.convert('RGBA'), calque).convert('RGB').save(os.path.join(dossier, f))


def alertes(mesures, bas_max=15, cible=None, dense=DENSE):
    att = []
    for m in mesures:
        if m['bas'] > bas_max:
            att.append(f"page {m['page']} : {m['bas']} mm de blanc en bas (C14 : une page pleine ; au plus {bas_max} mm)")
        for i, t in enumerate(vrais_trous(m), 1):
            att.append(f"page {m['page']} : trou {i}, {t['l']} × {t['h']} mm (à {t['x']} mm du bord gauche, {t['y']} mm du haut), "
                       f"{t['ou']} (C20 : une page dense partout)")
        if m.get('densite') is not None and m['densite'] < dense:
            att.append(f"page {m['page']} : densité {m['densite']} % (moins de {dense} % : la page est trouée ou finit tôt)")
    if cible and len(mesures) != cible:
        att.append(f'{len(mesures)} pages pour {cible} visées (data-pages-cible)')
    return att


def remarques(mesures):
    """Les petits blancs dans un cadre un peu plus large que son contenu : à regarder, sans faire de la page une page
    trouée."""
    return [f"page {m['page']} : {t['l']} × {t['h']} mm (à {t['x']} mm du bord gauche, {t['y']} mm du haut), {t['ou']}"
            for m in mesures for t in m['trous'] if not vrai_trou(t) and t['genre'] != 'fin de lignes']


def resume(mesures):
    def liste(ts):
        return ', '.join(f"{t['l']}×{t['h']}" for t in ts)
    out = []
    for m in mesures:
        tr = vrais_trous(m)
        bl = [t for t in m['trous'] if not vrai_trou(t) and t['genre'] != 'fin de lignes']
        out.append(f"p. {m['page']} : bas {m['bas']} mm, densité {m.get('densite', '?')} %"
                   + (', trous ' + liste(tr) if tr else '') + (', blancs dans un cadre ' + liste(bl) if bl else ''))
    return ' ; '.join(out)


def vrai_trou(t):
    """Un trou, ou seulement un blanc dans un cadre plus large que son contenu (moins de 40 mm de large et de 1000 mm²) ?"""
    if t['genre'] == 'fin de lignes':
        return False
    return t['genre'] != 'dans un cadre' or t['l'] >= CADRE_TROU_L or t['l'] * t['h'] >= CADRE_TROU_A


def vrais_trous(m):
    """Les trous de la page, hors petits blancs à l'intérieur d'un cadre (un cadre un peu plus large que son contenu)."""
    return [t for t in m['trous'] if vrai_trou(t)]


def troue(m, dense=DENSE):
    """Une page « trouée » : au moins un trou (hors cadre), ou une densité sous le seuil."""
    return bool(vrais_trous(m)) or m['densite'] < dense


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    bas, cible, dense, image = 15, None, DENSE, None
    tableau = '--tableau' in args
    args = [a for a in args if a != '--tableau']
    for opt in ('--bas', '--cible', '--dense', '--image', '--rect'):
        if opt in args:
            i = args.index(opt)
            v = args[i + 1]
            del args[i:i + 2]
            if opt == '--bas':
                bas = float(v)
            elif opt == '--cible':
                cible = int(v)
            elif opt == '--dense':
                dense = float(v)
            elif opt == '--image':
                image = v
    for pdf in args:
        m = mesurer(pdf, image=image)
        if tableau:
            tr = [x for x in m if troue(x, dense)]
            print(f"{pdf}\t{len(m)}\t{len(tr)}\t{sum(len(vrais_trous(x)) for x in m)}\t{len(remarques([x for x in m]))}\t"
                  f"{min((x['densite'] for x in m), default=100)}\t{round(sum(x['densite'] for x in m) / max(1, len(m)))}")
            continue
        print(f'{pdf} : {len(m)} page(s) ; {resume(m)}')
        print("  (mesure seule, sur le PDF : la référence est celle d'imprimer-td.py, ligne « blancs : », voir l'usage)")
        for a in alertes(m, bas, cible, dense):
            print('  Attention : blanc, ' + a)
        for a in remarques(m):
            print('  Remarque : blanc dans un cadre, ' + a)
    return 0


if __name__ == '__main__':
    sys.exit(main())
