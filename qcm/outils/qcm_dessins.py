"""Les dessins d'arbres des QCM Pronote : quelles images une source demande, où elles sont rangées,
et comment elles entrent dans le XML et dans les aperçus.

Une question peut demander :
  - "arbre": "SPEC" : un arbre dessiné ;
  - "dessins": [{"spec": …, "juste": true|false, "feedback": …, "erreur": …}, …] (4 dessins) : un QCU dont
    les options sont « Arbre 1 » à « Arbre 4 », toujours dans cet ordre ; les quatre arbres sont dans une seule
    image (2 × 2), chacun avec son étiquette « Arbre k » dessinée ; le bon dessin prend le numéro de la lettre
    juste (C = Arbre 3) ;
  - "dessins_qcm" : même forme, pour un choix multiple (plusieurs dessins justes, numéros fixés par la source).
Une question a au plus une image (forme de Pronote : une seule balise <image_base64> par question).

Formes d'image (champ « forme_image » du quiz) :
  - "pronote" (par défaut) : la forme des exports de Pronote (export cité sur le forum de WIMS, « WIMS, QCM,
    Pronote et XML ») : <image_base64><text><![CDATA[…]]></text></image_base64> juste après <questiontext>,
    PNG en base64 coupé en lignes de 76 caractères, la suite indentée de 3 espaces ; aucune balise <img> ;
  - "svg" : le SVG écrit dans le texte de l'énoncé (police du système, aucune police embarquée) ;
  - "html" : l'arbre en HTML et CSS en ligne seulement (ronds et traits tournés ; quatre arbres : quatre blocs
    qui passent à la ligne sur un téléphone) ;
  - "fichier" (<file> + @@PLUGINFILE@@, forme de Moodle) et "data" (<img src="data:…">) : essayés, non retenus.
Les images sont dans qcm/<niveau>/<id>-dessins/ : <nom>.svg (recalculé à chaque construction, doit être
identique), <nom>.png (rendu par Chromium : `construire_qcm.py --dessins`) et dessins.json (empreinte du SVG
et de l'échelle d'où vient chaque PNG). Babash - NSI Tani Malandi. Licence MIT."""
import base64
import hashlib
import html
import json
import os

import qcm_commun as C

STYLE_IMG = 'max-width: 100%; height: auto; display: inline-block; margin: 4px 0; vertical-align: top;'
NUMEROS = {'A': 1, 'B': 2, 'C': 3, 'D': 4}
SIGNATURE_PNG = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])


def _outil():
    import dessiner_arbres_qcm as D   # importe l'outil des TD (il lit les fichiers de nsi-terminale/)
    return D


def forme(quiz):
    return quiz.get('reglages', {}).get('forme_image', 'pronote')


def echelle(quiz):
    return quiz.get('echelle_png', 2)


def dossier(quiz):
    return os.path.join(C.RACINE_QCM, quiz['niveau'], quiz['id'] + '-dessins')


def ordre_dessins(q, lettre):
    """Les 4 dessins d'un QCU à dessins, dans l'ordre des étiquettes Arbre 1 … Arbre 4 : le juste à la
    place de la lettre, les autres dans l'ordre de la source."""
    juste = [d for d in q['dessins'] if d.get('juste')]
    autres = [d for d in q['dessins'] if not d.get('juste')]
    assert len(juste) == 1 and len(autres) == 3, q['id']
    k = NUMEROS[lettre] - 1
    return autres[:k] + juste + autres[k:]


def options_dessins(q, lettre):
    """Les options d'un QCU à dessins, au format des options ordinaires (texte « Arbre k »)."""
    return [{'texte': f'Arbre {i}', 'juste': bool(d.get('juste')), 'feedback': d['feedback'], 'spec': d['spec'],
             **{k: d[k] for k in ('erreur', 'erreur_si_non_coche') if d.get(k)}}
            for i, d in enumerate(ordre_dessins(q, lettre), 1)]


def dessins_en_options(quiz):
    """Les quatre dessins à comparer sont les options elles-mêmes (un SVG par option, sans étiquette) : possible
    seulement en SVG en ligne (essai 17 du 8/12 : des SVG à la place du texte des options s'affichent)."""
    return bool(quiz) and forme(quiz) == 'svg' and quiz.get('reglages', {}).get('dessins_en_options', False)


def svg_option(spec):
    """Le dessin d'une option : l'arbre seul, sans étiquette, en police du système, à 85 % (quatre dessins se
    suivent : ils restent lisibles, et une option ne remplit pas tout l'écran)."""
    svg, alt, l, h = svg_de([(spec, None)], _outil().POLICE_SYSTEME)
    l2, h2 = round(l * 0.85), round(h * 0.85)
    svg = svg.replace(f'width="{l}" height="{h}"', f'width="{l2}" height="{h2}"', 1)
    return svg.replace('<svg ', f'<svg style="{STYLE_IMG}" ', 1), alt, l2, h2


def image_de_la_question(q, lettre, quiz=None):
    """(nom, [(spec, étiquette)]) ou None."""
    n = sum(1 for k in ('arbre', 'dessins', 'dessins_qcm') if q.get(k))
    assert n <= 1, f'{q["id"]} : une seule image par question'
    if (q.get('dessins') or q.get('dessins_qcm')) and dessins_en_options(quiz):
        return None
    if q.get('arbre'):
        return q['id'], [(q['arbre'], None)]
    if q.get('dessins'):
        return q['id'], [(d['spec'], f'Arbre {i}') for i, d in enumerate(ordre_dessins(q, lettre), 1)]
    if q.get('dessins_qcm'):
        return q['id'], [(d['spec'], f'Arbre {i}') for i, d in enumerate(q['dessins_qcm'], 1)]
    return None


def tous_les_dessins(quiz, positions):
    it = iter(positions)
    res = []
    for q in quiz['questions']:
        lettre = next(it) if C.est_qcu(q) else None
        im = image_de_la_question(q, lettre, quiz)
        if im:
            res.append(im)
    return res


def a_des_pngs(quiz):
    """Les PNG ne servent qu'aux formes à image (et aux aperçus, qui les montrent toujours)."""
    return a_des_dessins(quiz)


def a_des_dessins(quiz):
    return any(q.get('arbre') or q.get('dessins') or q.get('dessins_qcm') for q in quiz['questions'])


def svg_de(arbres, police=None):
    """(svg, texte de remplacement, largeur, hauteur) d'une image : un arbre seul, ou une grille 2 × 2."""
    D = _outil()
    police = police or D.POLICE
    if len(arbres) == 1:
        return D.svg_arbre(*arbres[0], police=police)
    # 2 × 2 si la grille tient en 460 px (lisible à 320 px de large : texte réduit de 35 % au plus) ;
    # sinon une colonne, chaque arbre à sa taille (regardé à 320 px le 8/12 : à 528 px, illisible)
    grille = D.svg_grille(arbres, police=police)
    if grille[2] <= 460:
        return grille
    return D.svg_grille(arbres, colonnes=1, police=police)


def empreinte(svg, ech):
    return hashlib.sha256(f'{ech}|{svg}'.encode('utf-8')).hexdigest()


def manifeste(quiz):
    p = os.path.join(dossier(quiz), 'dessins.json')
    if not os.path.exists(p):
        return {}
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def problemes(quiz, positions):
    """Ce qui manque ou n'est plus à jour (liste de textes ; vide si tout va bien)."""
    m = manifeste(quiz)
    p = []
    for nom, arbres in tous_les_dessins(quiz, positions):
        svg = svg_de(arbres)[0]
        chemin_svg = os.path.join(dossier(quiz), nom + '.svg')
        if not os.path.exists(chemin_svg) or open(chemin_svg, encoding='utf-8').read() != svg:
            p.append(f'{nom}.svg absent ou pas à jour')
        chemin_png = os.path.join(dossier(quiz), nom + '.png')
        if not os.path.exists(chemin_png) or m.get(nom) != empreinte(svg, echelle(quiz)):
            p.append(f'{nom}.png absent ou rendu d\'un autre SVG')
        elif open(chemin_png, 'rb').read(8) != SIGNATURE_PNG:
            p.append(f'{nom}.png n\'est pas un PNG')
    return p


def rendre(quiz, positions):
    """Écrit les SVG, rend les PNG qui manquent ou ont changé, et met à jour dessins.json."""
    D = _outil()
    m = manifeste(quiz)
    a_rendre = {}
    os.makedirs(dossier(quiz), exist_ok=True)
    noms = set()
    for nom, arbres in tous_les_dessins(quiz, positions):
        noms.add(nom)
        svg = svg_de(arbres)[0]
        with open(os.path.join(dossier(quiz), nom + '.svg'), 'w', encoding='utf-8') as f:
            f.write(svg)
        e = empreinte(svg, echelle(quiz))
        if m.get(nom) != e or not os.path.exists(os.path.join(dossier(quiz), nom + '.png')):
            a_rendre[nom] = svg
            m[nom] = e
    for f in os.listdir(dossier(quiz)):   # les dessins qui ne servent plus sont retirés
        if f != 'dessins.json' and f.rsplit('.', 1)[0] not in noms:
            os.remove(os.path.join(dossier(quiz), f))
    m = {k: v for k, v in m.items() if k in noms}
    if a_rendre:
        D.rendre_png(a_rendre, dossier(quiz), echelle(quiz))
    with open(os.path.join(dossier(quiz), 'dessins.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(sorted(m.items())), f, ensure_ascii=False, indent=1)
        f.write('\n')
    return sorted(a_rendre)


def png(quiz, nom):
    with open(os.path.join(dossier(quiz), nom + '.png'), 'rb') as f:
        return f.read()


def png64(quiz, nom):
    return base64.b64encode(png(quiz, nom)).decode('ascii')


def balise(quiz, nom, arbres, pour_apercu=False):
    """La balise d'une image dans le texte (formes 'fichier', 'data', 'svg', et tous les aperçus)."""
    svg, alt, l, h = svg_de(arbres)
    a = html.escape(alt)
    if pour_apercu and forme(quiz) not in ('svg', 'html'):   # en SVG ou en HTML, l'aperçu montre ce que montre Pronote
        return (f'<img src="{quiz["id"]}-dessins/{nom}.png" alt="{a}" width="{l}" height="{h}" '
                f'style="{STYLE_IMG}">')
    f = forme(quiz)
    if f == 'html':
        D = _outil()
        return ''.join(D.html_arbre(spec, etiq)[0] for spec, etiq in arbres)
    if f == 'svg':
        svg = svg_de(arbres, _outil().POLICE_SYSTEME)[0]
        return svg.replace('<svg ', f'<svg style="{STYLE_IMG}" ', 1)
    if f == 'fichier':
        return f'<img src="@@PLUGINFILE@@/{nom}.png" alt="{a}" width="{l}" height="{h}" style="{STYLE_IMG}">'
    if f == 'data':
        return (f'<img src="data:image/png;base64,{png64(quiz, nom)}" alt="{a}" width="{l}" height="{h}" '
                f'style="{STYLE_IMG}">')
    raise ValueError(f'forme d\'image inconnue : {f}')


def fichier_xml(quiz, nom):
    return f'\n\t\t\t<file name="{nom}.png" path="/" encoding="base64">{png64(quiz, nom)}</file>'


def image_base64_xml(quiz, nom):
    """La forme des exports de Pronote : lignes de 76 caractères, suite indentée de 3 espaces."""
    b = png64(quiz, nom)
    texte = '\n   '.join(b[i:i + 76] for i in range(0, len(b), 76))
    return ['\t\t<image_base64>', f'\t\t\t<text><![CDATA[{texte}]]>\n</text>', '\t\t</image_base64>']
