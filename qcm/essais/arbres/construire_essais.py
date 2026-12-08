#!/usr/bin/env python3
"""Essais d'import dans Pronote, un fichier par chose essayée (T282, 8/12/2026).

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/arbres/construire_essais.py
Écrit qcm/essais/arbres/essai-NN-….xml, leurs images (dessins/) et essais-pronote-arbres.zip.

Chaque fichier a un nom de QCM différent (« Essai 3 : quatre arbres en une image »…) : après l'import, on voit
d'un coup d'œil lesquels apparaissent dans la liste des QCM de Pronote. Tout ce qui n'est pas la chose
essayée reprend la forme exacte des 16 QCM publiés dans qcm/ (eux-mêmes repris des exports de Pronote).
La forme de l'image vient d'un export réel de Pronote cité sur le forum de WIMS (wimsedu.info, « WIMS, QCM,
Pronote et XML ») : <image_base64><text><![CDATA[…]]></text></image_base64> juste après <questiontext>,
PNG en base64 coupé en lignes de 76 caractères (suite indentée de 3 espaces), puis <editeur>0</editeur>
après <defaultgrade>. Babash - NSI Tani Malandi · MIT (ce script).
"""
import base64
import os
import sys
import zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ICI)), 'outils'))
import qcm_commun as C  # noqa: E402
import dessiner_arbres_qcm as D  # noqa: E402

DESSINS = os.path.join(ICI, 'dessins')
ZIP = os.path.join(ICI, 'essais-pronote-arbres.zip')


def cdata(t):
    assert ']]>' not in t
    return f'<![CDATA[{t}]]>'


def corps(objectif, *paragraphes, code=None):
    m = ['<div style="font-family: Arial, Helvetica, sans-serif; font-size: 14px;">',
         f'<p style="color: {C.TEXTE_OBJECTIF};"><strong>Objectif :</strong> {C.texte_html(objectif)}</p>']
    for p in paragraphes:
        m.append(f'<p>{C.texte_html(p)}</p>' if not p.startswith('<') else p)
    if code:
        m.insert(-1, C.bloc_code(code, 'python'))
    return ''.join(m) + '</div>'


def fichier_png(nom):
    with open(os.path.join(DESSINS, nom + '.png'), 'rb') as f:
        return f.read()


def image_pronote(nom, une_ligne=False):
    """La forme de l'export de Pronote : lignes de 76 caractères, la suite indentée de 3 espaces."""
    b = base64.b64encode(fichier_png(nom)).decode('ascii')
    if une_ligne:
        texte = b
    else:
        lignes = [b[i:i + 76] for i in range(0, len(b), 76)]
        texte = '\n   '.join(lignes)
    return ['\t\t<image_base64>', f'\t\t\t<text><![CDATA[{texte}]]>\n</text>', '\t\t</image_base64>']


def reponse(fraction, texte, fb, extra=''):
    return [f'\t\t<answer fraction="{fraction}" format="plain_text">', f'\t\t\t<text>{cdata(texte)}</text>{extra}',
            '\t\t\t<feedback>', f'\t\t\t\t<text>{cdata(fb)}</text>', '\t\t\t</feedback>', '\t\t</answer>']


def question(type_, nom, texte, reponses=(), image=None, une_ligne=False, editeur=False, usecase='1',
             entete=(), fin=()):
    x = [f'\t<question type="{type_}">', '\t\t<name>', f'\t\t\t<text>{cdata(nom)}</text>', '\t\t</name>',
         '\t\t<questiontext format="html">', f'\t\t\t<text>{cdata(texte)}</text>', '\t\t</questiontext>']
    if image:
        x += image_pronote(image, une_ligne)
    x += ['\t\t<externallink/>', f'\t\t<usecase>{usecase}</usecase>', '\t\t<defaultgrade>1</defaultgrade>']
    if editeur:
        x.append('\t\t<editeur>0</editeur>')
    x += list(entete)
    for r in reponses:
        x += r
    x += list(fin)
    x.append('\t</question>')
    return x


def qcu(nom, texte, options, juste, image=None, une_ligne=False, editeur=False):
    """options : [(texte, retour)] ; juste : l'indice de la bonne."""
    return question('multichoice', nom, texte,
                    [reponse(100 if i == juste else 0, t, fb) for i, (t, fb) in enumerate(options)],
                    image, une_ligne, editeur, entete=['\t\t<single>true</single>', '\t\t<shuffleanswers>false</shuffleanswers>'])


def fichier(num, titre, questions, avant_questions=(), categorie_en_plus=()):
    nom_qcm = f'Essai {num} : {titre}'
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<quiz>',
         f'\t<!--{nom_qcm} (QCM d\'essai, à supprimer après lecture) : Babash - NSI Tani Malandi, CC BY-SA 4.0-->',
         '\t<question type="category">', '\t\t<category>',
         '\t\t\t<text>' + cdata(f'<infos><name>{nom_qcm}</name><answernumbering>123</answernumbering>'
                               '<niveau>TERMINALE</niveau><matiere>NUMERIQUE SC.INFORM.</matiere></infos>') + '</text>',
         '\t\t</category>'] + list(categorie_en_plus) + ['\t</question>'] + list(avant_questions)
    for q in questions:
        x += q
    x.append('</quiz>')
    numero = f'{num:02d}' if isinstance(num, int) else str(num)
    chemin = os.path.join(ICI, f'essai-{numero}-{slug(titre)}.xml')
    with open(chemin, 'w', encoding='utf-8') as f:
        f.write('\n'.join(x) + '\n')
    return chemin


def slug(t):
    import unicodedata
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return '-'.join(''.join(c if c.isalnum() else ' ' for c in t).split())[:40]


RACINE = ('Quelle est la racine de cet arbre ?',
          [('3', 'La racine est le nœud du haut, sans parent : est-ce 3 ?'),
           ('5', 'Oui : la racine est le nœud du haut, sans parent.'),
           ('8', 'La racine est le nœud du haut, sans parent : est-ce 8 ?'),
           ('6', 'La racine est le nœud du haut, sans parent : est-ce 6 ?')], 1)


def construire():
    os.makedirs(DESSINS, exist_ok=True)
    svgs = {'arbre-5': D.svg_arbre('5(3(1,_),8(_,9(6,_)))')[0],
            'quatre-arbres': D.svg_grille([('4(2(3,_),6(5,_))', 'Arbre 1'), ('4(6(_,5),2(3,_))', 'Arbre 2'),
                                           ('4(2(_,3),6(5,_))', 'Arbre 3'), ('4(2(_,3),6(_,5))', 'Arbre 4')])[0]}
    D.rendre_png(svgs, DESSINS)
    for nom in svgs:
        assert fichier_png(nom)[:8] == bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]), nom
    sorties = []

    # 0 : le témoin : la première question de nsit-poo-1.xml (QCM publié, importé avec succès le 8/12), copiée
    # octet pour octet ; seul le nom du QCM change.
    with open(os.path.join(os.path.dirname(os.path.dirname(ICI)), 'nsi-terminale', 'nsit-poo-1.xml'), encoding='utf-8') as f:
        poo = f.read()
    debut = poo.index('\t<question type="multichoice">')
    temoin = poo[debut:poo.index('\t</question>', debut) + len('\t</question>')]
    sorties.append(fichier(0, 'témoin (copie d\'un QCM publié)', [temoin.split('\n')]))

    # 1 : image à la façon de Pronote, base64 coupé en lignes, <editeur>0</editeur>
    sorties.append(fichier(1, 'image Pronote', [qcu(
        '[Essai] Une image à la façon de Pronote',
        corps('Vérifier qu\'une image s\'affiche.', 'L\'arbre est dessiné sous ce texte (s\'il s\'affiche).', RACINE[0]),
        RACINE[1], RACINE[2], image='arbre-5', editeur=True)]))

    # 2 : la même, base64 sur une seule ligne
    sorties.append(fichier(2, 'image sur une ligne', [qcu(
        '[Essai] Une image, base64 sur une ligne',
        corps('Vérifier qu\'une image s\'affiche.', 'L\'arbre est dessiné sous ce texte (s\'il s\'affiche).', RACINE[0]),
        RACINE[1], RACINE[2], image='arbre-5', une_ligne=True, editeur=True)]))

    # 3 : quatre arbres en une image (2 × 2), options en texte
    sorties.append(fichier(3, 'quatre arbres en une image', [qcu(
        '[Essai] Quatre dessins en une image',
        corps('Passer du code Python au dessin d\'un arbre.', 'La classe est `Noeud(valeur, gauche, droit)`.',
              'Quel dessin représente l\'arbre `a` ?',
              code=['a = Noeud(4,', '    Noeud(2, None, Noeud(3)),', '    Noeud(6, Noeud(5)))']),
        [('Arbre 1', 'Que veut dire le None en deuxième position ?'),
         ('Arbre 2', 'Quel paramètre vient juste après la valeur ?'),
         ('Arbre 3', 'Oui : 3 à droite de 2, 5 à gauche de 6.'),
         ('Arbre 4', 'Dans Noeud(6, Noeud(5)), quel sous-arbre est écrit ?')], 2, image='quatre-arbres', editeur=True)]))

    # 4 : les types déjà publiés, ensemble, dans la forme exacte des QCM publiés (aucune balise nouvelle)
    lignes = ['def inserer(a, v):', '    if a is None:', '        return {L1}', '    if v < a.valeur:',
              '        a.gauche = {L2}', '    else:', '        a.droit = inserer(a.droit, v)', '    return a']

    def code_trous(l1, l2):
        rendu = []
        for l in lignes:
            if '{L1}' in l or '{L2}' in l:
                rendu.append(C.colorer_ligne(l.split('{')[0], 'python') + (l1 if '{L1}' in l else l2))
            else:
                rendu.append(C.colorer_ligne(l, 'python'))
        return f'<div style="{C.STYLE_BLOC}">' + C.lignes_en_blocs(rendu) + '</div>'
    A = 'On construit `a = Noeud(5, Noeud(3, None, Noeud(4)), Noeud(8))`.'
    sorties.append(fichier(4, 'types deja publies', [
        question('multichoice', '[Essai] Choix multiple',
                 corps('Repérer les feuilles d\'un arbre binaire.', A,
                       'Quels nœuds sont des feuilles ? Plusieurs réponses possibles. Le point est donné si toutes tes cases sont justes.'),
                 [reponse(0, '5', 'C\'est la racine : elle a deux enfants, ce n\'est pas une feuille.'),
                  reponse(0, '3', '3 a un enfant, 4 : ce n\'est pas une feuille.'),
                  reponse(50, '4', 'Oui : 4 n\'a aucun enfant, c\'est une feuille.'),
                  reponse(50, '8', 'Oui : 8 n\'a aucun enfant, c\'est une feuille.')],
                 entete=['\t\t<single>false</single>', '\t\t<shuffleanswers>false</shuffleanswers>']),
        question('numerical', '[Essai] Nombre à saisir',
                 corps('Mesurer la hauteur d\'un arbre (convention du cours : un nœud seul 0).', A,
                       'Quelle est sa hauteur ? Écris un nombre.'),
                 [reponse(100, '2', 'Le plus long chemin, 5 → 3 → 4, a 2 arêtes.', '\n\t\t\t<tolerance>0</tolerance>')],
                 usecase='0'),
        question('shortanswer', '[Essai] Réponse courte (une lettre)',
                 corps('Suivre les attributs gauche et droit.',
                       'On construit `a = Noeud("T", Noeud("O", None, Noeud("U")), Noeud("R"))`.',
                       'Que vaut `a.gauche.droit.valeur` ? Écris une seule lettre.'),
                 [reponse(100, r, 'a.gauche est O, et l\'enfant droit de O est U.') for r in ('U', '"U"', "'U'")],
                 usecase='0'),
        question('matching', '[Essai] Association',
                 corps('Reconnaître les parcours d\'un arbre.', 'On construit `a = Noeud(2, Noeud(1), Noeud(3))`.',
                       'Associe chaque suite au parcours qui la donne.'),
                 fin=sum(([f'\t\t<subquestion>', f'\t\t\t<text>{cdata(g)}</text>', '\t\t\t<answer>',
                           f'\t\t\t\t<text>{cdata(d)}</text>', '\t\t\t</answer>', '\t\t</subquestion>']
                          for g, d in (('1 3 2', 'suffixe'), ('2 1 3', 'préfixe'), ('1 2 3', 'infixe'))), [])
                 + ['\t\t<shuffleanswers>true</shuffleanswers>']),
        question('cloze', '[Essai] Texte à trous à listes',
                 corps('Compléter l\'insertion dans un ABR.', 'Choisis dans chaque liste.',
                       code_trous('{:MULTICHOICE:%0%None#~%100%Noeud(v)#~%0%a#~%0%v#}',
                                  '{:MULTICHOICE:%0%Noeud(v)#~%0%inserer(a, v)#~%100%inserer(a.gauche, v)#~%0%a.gauche#}'))),
    ]))

    # 5 : nouveau : des retours pour des réponses fausses précises (nombre, réponse courte, choix d'une liste)
    sorties.append(fichier(5, 'retours par valeur', [
        question('numerical', '[Essai] Nombre : retours des valeurs fausses',
                 corps('Mesurer la hauteur d\'un arbre (convention du cours : un nœud seul 0).', A,
                       'Quelle est sa hauteur ? Écris un nombre.'),
                 [reponse(100, '2', 'Oui : 5 → 3 → 4, 2 arêtes.', '\n\t\t\t<tolerance>0</tolerance>'),
                  reponse(0, '3', 'Tu as compté les nœuds du chemin.', '\n\t\t\t<tolerance>0</tolerance>'),
                  reponse(0, '4', 'C\'est la taille.', '\n\t\t\t<tolerance>0</tolerance>'),
                  reponse(0, '*', 'Repère le plus long chemin et compte ses arêtes.')], usecase='0'),
        question('shortanswer', '[Essai] Réponse courte : retours des valeurs fausses',
                 corps('Suivre les attributs gauche et droit.',
                       'On construit `a = Noeud("T", Noeud("O", None, Noeud("U")), Noeud("R"))`.',
                       'Que vaut `a.gauche.droit.valeur` ? Écris une seule lettre.'),
                 [reponse(100, 'U', 'Oui.'), reponse(100, '"U"', 'Oui.'), reponse(100, "'U'", 'Oui.'),
                  reponse(0, 'R', 'Lis d\'abord .gauche, puis .droit.'), reponse(0, '*', 'Suis les attributs un par un.')],
                 usecase='0'),
        question('cloze', '[Essai] Texte à trous : un retour par choix',
                 corps('Compléter l\'insertion dans un ABR.', 'Choisis dans chaque liste.',
                       code_trous('{:MULTICHOICE:%0%None#L\'arbre resterait vide.~%100%Noeud(v)#Oui : la nouvelle feuille.~'
                                  '%0%a#Ici a vaut None.~%0%v#On renvoie un arbre, pas une clé.}',
                                  '{:MULTICHOICE:%0%Noeud(v)#Le sous-arbre serait perdu.~%0%inserer(a, v)#Le même arbre : sans fin.~'
                                  '%100%inserer(a.gauche, v)#Oui : on range le résultat.~%0%a.gauche#Rien ne change.}'))),
    ]))

    # 6 : un écran sans réponse (type description), puis une question ordinaire
    sorties.append(fichier(6, 'ecran description', [
        ['\t<question type="description">', '\t\t<name>', f'\t\t\t<text>{cdata("[Ouverture] Avant de commencer")}</text>',
         '\t\t</name>', '\t\t<questiontext format="html">',
         '\t\t\t<text>' + cdata('<div style="font-family: Arial, Helvetica, sans-serif; font-size: 15px;"><p><strong>'
                                'Où en es-tu sur les arbres ?</strong></p><p>Cet écran n\'a pas de réponse : il doit '
                                's\'afficher en premier.</p></div>') + '</text>', '\t\t</questiontext>',
         '\t\t<externallink/>', '\t\t<usecase>1</usecase>', '\t\t<defaultgrade>0</defaultgrade>', '\t</question>'],
        temoin.split('\n')]))

    # 7 : une image dans le texte, en data: (balise <img>)
    b = base64.b64encode(fichier_png('arbre-5')).decode('ascii')
    sorties.append(fichier(7, 'image img data dans le texte', [qcu(
        '[Essai] Une image <img> en data: dans le texte',
        corps('Vérifier qu\'une image s\'affiche.', 'L\'arbre est dessiné ci-dessous (s\'il s\'affiche).',
              f'<p><img src="data:image/png;base64,{b}" alt="Un arbre binaire de racine 5." width="257" height="223"></p>',
              RACINE[0]),
        RACINE[1], RACINE[2])]))

    # 8 : catégorie avec description <info>, <idnumber>, et mots-clés <tags>
    q = temoin.split('\n')
    q.insert(-1, '\t\t<tags><tag><text>' + cdata('Arbres') + '</text></tag><tag><text>' + cdata('NSI') + '</text></tag></tags>')
    sorties.append(fichier(8, 'description du QCM et mots cles', [q], categorie_en_plus=[
        '\t\t<info format="html">', '\t\t\t<text>' + cdata('<p>Pour l\'enseignant·e : cette description doit '
                                                         'apparaître dans les propriétés du QCM.</p>') + '</text>',
        '\t\t</info>', '\t\t<idnumber>qcm-essai-8</idnumber>']))

    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for s in sorties:
            z.write(s, os.path.basename(s))
        z.write(os.path.join(ICI, 'LISEZMOI.md'), 'LISEZMOI.md')
    for s in sorties:
        print(os.path.basename(s), os.path.getsize(s))
    print(ZIP, os.path.getsize(ZIP))


if __name__ == '__main__':
    construire()
