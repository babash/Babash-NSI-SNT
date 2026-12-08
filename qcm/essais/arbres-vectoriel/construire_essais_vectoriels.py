#!/usr/bin/env python3
"""Seconde série d'essais d'import dans Pronote : des arbres vectoriels (T282, 8/12/2026).

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/arbres-vectoriel/construire_essais_vectoriels.py
Écrit essai-1N-….xml, un aperçu (apercu.html) et essais-pronote-arbres-vectoriel.zip dans ce dossier.

Même arbre que l'essai 01 (racine 5), même question en choix unique, à la forme des QCM publiés ; seule la forme
du dessin change d'un fichier à l'autre. Les dessins ont leur propre fond blanc (rectangle dans le SVG, fond du
bloc en HTML) : ils restent lisibles en mode sombre. Babash - NSI Tani Malandi · MIT (ce script).
"""
import base64
import html
import os
import sys
import urllib.parse
import zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
OUTILS = os.path.join(os.path.dirname(os.path.dirname(ICI)), 'outils')
sys.path.insert(0, OUTILS)
sys.path.insert(0, os.path.join(os.path.dirname(ICI), 'arbres'))
import dessiner_arbres_qcm as D  # noqa: E402
import construire_essais as E  # noqa: E402

ZIP = os.path.join(ICI, 'essais-pronote-arbres-vectoriel.zip')
ARBRE = '5(3(1,_),8(_,9(6,_)))'
STYLE = 'max-width: 100%; height: auto; display: inline-block; vertical-align: top;'
QUATRE = [('4(2(3,_),6(5,_))', 'Arbre 1'), ('4(6(_,5),2(3,_))', 'Arbre 2'),
          ('4(2(_,3),6(5,_))', 'Arbre 3'), ('4(2(_,3),6(_,5))', 'Arbre 4')]


def svg_en_ligne(svg):
    """Le SVG mis tel quel dans le texte : largeur en px, max-width 100 %, attributs de présentation seulement."""
    return svg.replace('<svg ', f'<svg style="{STYLE}" ', 1)


def fichier(num, titre, questions):
    E.ICI = ICI   # les fichiers vont dans ce dossier
    return E.fichier(num, titre, questions)


def construire():
    svg = D.svg_arbre(ARBRE, police=D.POLICE_SYSTEME)[0]
    alt = 'Un arbre binaire de 6 nœuds.'
    racine = E.RACINE
    sorties = []
    apercu = []

    def ajoute(num, titre, dessin, texte_question=None):
        corps = E.corps('Vérifier qu\'un dessin s\'affiche.', 'L\'arbre est dessiné ci-dessous (s\'il s\'affiche).',
                        f'<p>{dessin}</p>', texte_question or racine[0])
        sorties.append(fichier(num, titre, [E.qcu(f'[Essai] {titre}', corps, racine[1], racine[2])]))
        apercu.append((num, titre, corps))

    # 10 : SVG en ligne dans le texte
    ajoute(10, 'SVG en ligne', svg_en_ligne(svg))
    # 11 : SVG en data: base64 dans une balise <img>
    b64 = base64.b64encode(svg.encode('utf-8')).decode('ascii')
    ajoute(11, 'SVG en image data base64',
           f'<img src="data:image/svg+xml;base64,{b64}" alt="{alt}" width="257" height="223" style="{STYLE}">')
    # 12 : SVG en data: encodé en URL
    url = urllib.parse.quote(svg, safe=' ,.:;=/()"\'-')
    ajoute(12, 'SVG en image data encode en URL',
           f'<img src="data:image/svg+xml;utf8,{html.escape(url)}" alt="{alt}" width="257" height="223" style="{STYLE}">')
    # 13 : HTML et CSS en ligne seulement
    ajoute(13, 'arbre en HTML et CSS', D.html_arbre(ARBRE)[0])
    # (14 : tableau HTML sans transform ni position : laissé de côté, voir le LISEZMOI)
    # 15 : SVG en ligne à quatre arbres (2 × 2), question de l'essai 03
    grille = D.svg_grille(QUATRE, police=D.POLICE_SYSTEME)[0]
    corps = E.corps('Passer du code Python au dessin d\'un arbre.', 'La classe est `Noeud(valeur, gauche, droit)`.',
                    'Quel dessin représente l\'arbre `a` ?', f'<p>{svg_en_ligne(grille)}</p>',
                    code=['a = Noeud(4,', '    Noeud(2, None, Noeud(3)),', '    Noeud(6, Noeud(5)))'])
    sorties.append(fichier(15, 'quatre arbres en SVG en ligne', [E.qcu(
        '[Essai] Quatre arbres en SVG en ligne', corps,
        [('Arbre 1', 'Que veut dire le None en deuxième position ?'),
         ('Arbre 2', 'Quel paramètre vient juste après la valeur ?'),
         ('Arbre 3', 'Oui : 3 à droite de 2, 5 à gauche de 6.'),
         ('Arbre 4', 'Dans Noeud(6, Noeud(5)), quel sous-arbre est écrit ?')], 2)]))
    apercu.append((15, 'quatre arbres en SVG en ligne', corps))

    # 16 : un dessin dans le retour d'une réponse (feedback au format html)
    petit = svg_en_ligne(D.svg_arbre('2(1,3)', police=D.POLICE_SYSTEME)[0])
    texte16 = E.corps('Vérifier qu\'un dessin s\'affiche dans un retour.', 'On construit `a = Noeud(2, Noeud(1), Noeud(3))`.',
                      'Combien de nœuds a cet arbre ? Réponds, puis regarde le retour : il contient un dessin.')
    q16 = E.question('multichoice', '[Essai] Un dessin dans le retour', texte16, [
        E.reponse(0, '2', 'Regarde le dessin de cet arbre :'),
        E.reponse(100, '3', 'Oui. Le voici dessiné :'),
        E.reponse(0, '1', 'Regarde le dessin de cet arbre :'),
        E.reponse(0, '4', 'Regarde le dessin de cet arbre :')],
        entete=['\t\t<single>true</single>', '\t\t<shuffleanswers>false</shuffleanswers>'])
    q16 = [l.replace('\t\t\t<feedback>', '\t\t\t<feedback format="html">') for l in q16]
    q16 = [l.replace(':]]></text>', ' <br>' + petit + ']]></text>') if l.startswith('\t\t\t\t<text>') else l for l in q16]
    sorties.append(fichier(16, 'dessin dans un retour', [q16]))
    apercu.append((16, 'dessin dans un retour', texte16 + '<p>Retour : ' + petit + '</p>'))

    # 17 : des dessins dans les options (réponses au format html)
    texte17 = E.corps('Vérifier que des dessins s\'affichent dans les options.', 'On construit `a = Noeud(2, Noeud(1))`.',
                      'Quel dessin représente l\'arbre `a` ?')
    opts = [('2(_,1)', 'Le seul sous-arbre écrit est-il le gauche ou le droit ?'),
            ('2(1,_)', 'Oui : 1 est l\'enfant gauche de 2.'),
            ('1(_,2)', 'Quelle est la racine ?'), ('2(1,3)', 'Combien de nœuds ?')]
    q17 = E.question('multichoice', '[Essai] Des dessins dans les options', texte17, [
        [f'\t\t<answer fraction="{100 if i == 1 else 0}" format="html">',
         f'\t\t\t<text>{E.cdata(svg_en_ligne(D.svg_arbre(sp, police=D.POLICE_SYSTEME)[0]))}</text>',
         '\t\t\t<feedback>', f'\t\t\t\t<text>{E.cdata(fb)}</text>', '\t\t\t</feedback>', '\t\t</answer>']
        for i, (sp, fb) in enumerate(opts)],
        entete=['\t\t<single>true</single>', '\t\t<shuffleanswers>false</shuffleanswers>'])
    sorties.append(fichier(17, 'dessins dans les options', [q17]))
    apercu.append((17, 'dessins dans les options', texte17 + ''.join(
        f'<p>{chr(65 + i)}. {svg_en_ligne(D.svg_arbre(sp, police=D.POLICE_SYSTEME)[0])}</p>' for i, (sp, _) in enumerate(opts))))

    page = ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, '
            'initial-scale=1"><title>Essais vectoriels</title><style>:root{--fond:#fff;--texte:#121016}'
            '@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--fond:#14161a;--texte:#e8e8e8}}'
            ':root[data-theme="dark"]{--fond:#14161a;--texte:#e8e8e8}body{margin:0;background:var(--fond);color:var(--texte);'
            'font-family:Arial,sans-serif}main{max-width:860px;margin:0 auto;padding:16px}section{border:1px solid #8c8796;'
            'border-radius:8px;padding:8px 12px;margin:14px 0}</style></head><body><main><h1>Essais vectoriels : aperçu</h1>'
            '<p>Le texte de chaque question tel qu\'il est dans le fichier (sans fond blanc autour : comme dans un Pronote '
            'en mode sombre).</p>'
            + ''.join(f'<section><h2>Essai {n} : {html.escape(t)}</h2>{c}</section>' for n, t, c in apercu)
            + '</main></body></html>')
    with open(os.path.join(ICI, 'apercu.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for s in sorties:
            z.write(s, os.path.basename(s))
        z.write(os.path.join(ICI, 'LISEZMOI.md'), 'LISEZMOI.md')
    for s in sorties:
        print(os.path.basename(s), os.path.getsize(s))


if __name__ == '__main__':
    construire()
