#!/usr/bin/env python3
"""Fichier d'essai d'import pour le QCM des arbres : ce que Pronote fait des dessins, des types de
questions, de l'écran d'ouverture et des informations pour l'enseignant·e.

Usage, depuis la racine du dépôt :
  python3 -I qcm/essais/construire_essai_arbres.py
Écrit qcm/essais/essai-arbres.xml (à importer dans un QCM de test de Pronote, jamais devant des élèves),
qcm/essais/essai-arbres.html (l'aperçu, pour comparer avec ce que montre Pronote) et les dessins dans
qcm/essais/essai-arbres-dessins/.

Chaque question d'essai a, dans son nom, la lettre de l'essai (« [Essai B] … ») ; la feuille de réponse
est dans le LISEZMOI de qcm/ (section « Essai des arbres »). Babash - NSI Tani Malandi · MIT (ce script).
"""
import base64
import html
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(ICI), 'outils'))
import qcm_commun as C  # noqa: E402
import dessiner_arbres_qcm as D  # noqa: E402

DOSSIER_DESSINS = os.path.join(ICI, 'essai-arbres-dessins')
XML = os.path.join(ICI, 'essai-arbres.xml')
APERCU = os.path.join(ICI, 'essai-arbres.html')

# ------------------------------------------------------------------ les dessins de l'essai
ARBRES = {
    'b-racine-5': ('5(3(1,_),8(_,9(6,_)))', None, False),
    'c-racine-7': ('7(2(_,4),9(8,_))', None, False),
    'd-racine-6': ('6(1,4(3,_))', None, False),
    'f-feuilles': ('M(K(_,P),R(N(S,_),T))', None, False),
    'g-hauteur': ('10(20(30,_),40(50(_,60),70))', None, False),
    'h-lettres': ('T(O(L,U(_,S)),R(E,_))', None, False),
    'i-parcours': ('E(A(_,R),T(S,_))', None, False),
    'j-abr': ('12(5(2,9),18(15,_))', None, False),
    'k-1': ('4(2(_,3),6(5,_))', 'Arbre 1', False),
    'k-2': ('4(2(3,_),6(5,_))', 'Arbre 2', False),
    'k-3': ('4(6(_,5),2(3,_))', 'Arbre 3', False),
    'k-4': ('4(2(_,3),6(_,5))', 'Arbre 4', False),
}
SVG, ALT, TAILLE = {}, {}, {}
for nom, (spec, etiquette, prenoms) in ARBRES.items():
    svg, alt, l, h = D.svg_arbre(spec, etiquette, prenoms)
    SVG[nom], ALT[nom], TAILLE[nom] = svg, alt, (l, h)


def png64(nom):
    with open(os.path.join(DOSSIER_DESSINS, nom + '.png'), 'rb') as f:
        return base64.b64encode(f.read()).decode('ascii')


STYLE_IMG = 'max-width: 100%; height: auto; display: inline-block; margin: 4px 8px 4px 0; vertical-align: top;'


def img(nom, forme):
    """forme : 'fichier' (<file> + @@PLUGINFILE@@, la forme de Moodle), 'data' (image en data: dans src),
    'svg' (SVG dans le texte)."""
    l, h = TAILLE[nom]
    alt = html.escape(ALT[nom])
    if forme == 'fichier':
        return f'<img src="@@PLUGINFILE@@/{nom}.png" alt="{alt}" width="{l}" height="{h}" style="{STYLE_IMG}">'
    if forme == 'data':
        return f'<img src="data:image/png;base64,{png64(nom)}" alt="{alt}" width="{l}" height="{h}" style="{STYLE_IMG}">'
    return SVG[nom].replace('<svg ', f'<svg style="{STYLE_IMG}" ', 1)


def fichier(nom):
    return f'\n\t\t\t<file name="{nom}.png" path="/" encoding="base64">{png64(nom)}</file>'


def cdata(t):
    assert ']]>' not in t
    return f'<![CDATA[{t}]]>'


def corps(*morceaux):
    return '<div style="font-family: Arial, Helvetica, sans-serif; font-size: 14px;">' + ''.join(morceaux) + '</div>'


def objectif(t):
    return f'<p style="color: {C.TEXTE_OBJECTIF};"><strong>Objectif :</strong> {html.escape(t)}</p>'


def p(t):
    return f'<p>{C.texte_html(t)}</p>'


def tags(*mots):
    return '\t\t<tags>' + ''.join(f'<tag><text>{html.escape(m)}</text></tag>' for m in mots) + '</tags>'


def entete(type_, nom, texte, fichiers=''):
    return [f'\t<question type="{type_}">',
            f'\t\t<name>\n\t\t\t<text>{cdata(nom)}</text>\n\t\t</name>',
            f'\t\t<questiontext format="html">\n\t\t\t<text>{cdata(texte)}</text>{fichiers}\n\t\t</questiontext>',
            '\t\t<generalfeedback format="html">\n\t\t\t<text></text>\n\t\t</generalfeedback>',
            '\t\t<externallink/>']


def reponse(fraction, texte, fb, fmt='plain_text', extra='', fichiers=''):
    if '<' not in fb:
        fb = C.texte_html(fb)   # `code` en ligne, comme dans les énoncés
    return (f'\t\t<answer fraction="{fraction}" format="{fmt}">\n\t\t\t<text>{cdata(texte)}</text>{fichiers}{extra}\n'
            f'\t\t\t<feedback format="html">\n\t\t\t\t<text>{cdata(fb)}</text>\n\t\t\t</feedback>\n\t\t</answer>')


TAGS = ('NSI', 'Terminale', 'Arbres', 'ABR', 'essai')

# ------------------------------------------------------------------ l'écran d'ouverture et le bloc enseignant·e
OUVERTURE = (
    '<div style="font-family: Arial, Helvetica, sans-serif; font-size: 15px; line-height: 1.5;">'
    '<p><strong>Où en es-tu sur les arbres ?</strong></p>'
    '<p>Ce QCM révise : Arbres, Algorithmes sur les arbres, Arbres binaires de recherche, Récursivité.</p>'
    '<p>À la fin, tu sais mesurer un arbre, le parcourir, y chercher et y insérer une clé.</p>'
    '<p>20 questions, 35 minutes environ : tu cliques, coches ou tapes un nombre ou une lettre.</p>'
    '<p>Garde un brouillon. Une erreur t\'aide : lis chaque retour.</p></div>')

ENSEIGNANT = (
    '<p><strong>QCM Pronote : Arbres binaires et ABR (révision)</strong>. Terminale NSI.</p>'
    '<p>Notions : Arbres ; Algorithmes sur les arbres ; Arbres binaires de recherche ; Récursivité '
    '(programme 2019 : structures de données, arbres ; algorithmique, arbres binaires et ABR).</p>'
    '<p>Objectif : réviser ce qu\'ont travaillé le cours-quizz, les cinq feuilles du TD des arbres et la fiche, '
    'avant le contrôle. Moment conseillé : après le TD type bac, quelques jours avant le contrôle.</p>'
    '<p>Durée : 35 minutes environ (temps calculé, multiplié par 1,5). 20 questions, 1 point chacune : '
    'choix unique, choix multiple, nombres, une lettre à taper, association, texte à trous. '
    'Tout se corrige seul, sans intervention.</p>'
    '<p>Auteur : Babash - NSI Tani Malandi. Licence CC BY-SA 4.0. Conçu avec l\'aide de l\'IA. '
    'Fiche : https://babash.github.io/Babash-NSI-SNT/bibliotheque/?r=qcm-nsit-arbres-revision '
    '(version d\'essai, 8/12/2026).</p>')

# ------------------------------------------------------------------ les questions d'essai
Q = []
APERCU_Q = []   # (nom, html de l'énoncé, liste des réponses lisibles)

# A : l'écran d'ouverture (type description)
Q.append('\n'.join(entete('description', '[Essai A] Avant de commencer (écran sans réponse)', OUVERTURE)
                   + ['\t\t<defaultgrade>0</defaultgrade>', '\t\t<penalty>0</penalty>', '\t\t<hidden>0</hidden>',
                      tags(*TAGS), '\t</question>']))
APERCU_Q.append(('[Essai A] Avant de commencer (type description)', OUVERTURE, []))


def qcu_image(lettre, forme, nom, bonne, autres, libelle):
    texte = corps(objectif('Vérifier que le dessin s\'affiche (forme : ' + libelle + ').'),
                  p('Voici un arbre binaire.'), '<p>' + img(nom, forme) + '</p>', p('Quelle est sa racine ?'))
    rep = [reponse(100 if v == bonne else 0, str(v),
                   'Oui : la racine est le nœud du haut.' if v == bonne else
                   'Le dessin s\'affiche-t-il ? La racine est le nœud tout en haut, sans parent.')
           for v in [autres[0], bonne, autres[1], autres[2]]]
    Q.append('\n'.join(entete('multichoice', f'[Essai {lettre}] Dessin : {libelle}', texte,
                              fichier(nom) if forme == 'fichier' else '')
                       + ['\t\t<defaultgrade>1</defaultgrade>', '\t\t<single>true</single>',
                          '\t\t<shuffleanswers>false</shuffleanswers>', '\t\t<answernumbering>ABCD</answernumbering>']
                       + rep + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append((f'[Essai {lettre}] Dessin : {libelle}', texte.replace(f'@@PLUGINFILE@@/{nom}.png',
                                                                            f'essai-arbres-dessins/{nom}.png'),
                     [f'{v}{" (juste)" if v == bonne else ""}' for v in [autres[0], bonne, autres[1], autres[2]]]))


def construire():
    D.rendre_png(SVG, DOSSIER_DESSINS)

    # B, C, D : les trois formes d'image
    qcu_image('B', 'fichier', 'b-racine-5', 5, [3, 8, 6], 'image PNG jointe (<file>, forme de Moodle)')
    qcu_image('C', 'data', 'c-racine-7', 7, [2, 9, 4], 'image PNG dans le texte (data:)')
    qcu_image('D', 'svg', 'd-racine-6', 6, [1, 4, 3], 'dessin SVG dans le texte')

    # E : options qui sont des dessins (réponses au format html, images jointes)
    code = ['a = Noeud(4,', '    Noeud(2, None, Noeud(3)),', '    Noeud(6, Noeud(5)))']
    texte = corps(objectif('Passer du code Python au dessin d\'un arbre.'),
                  p('La classe `Noeud(valeur, gauche, droit)` est celle du cours ; `None` est l\'arbre vide.'),
                  C.bloc_code(code, 'python'), p('Quel dessin représente l\'arbre `a` ?'))
    fbs = {'k-1': 'Oui : 3 est l\'enfant droit de 2 (le `None` occupe la place de gauche), 5 l\'enfant gauche de 6.',
           'k-2': 'Regarde `Noeud(2, None, Noeud(3))` : que veut dire le `None` en deuxième position ?',
           'k-3': 'Dans `Noeud(valeur, gauche, droit)`, quel paramètre vient juste après la valeur ?',
           'k-4': 'Dans `Noeud(6, Noeud(5))`, un seul sous-arbre est écrit : lequel des deux est-ce ?'}
    ordre = ['k-2', 'k-4', 'k-1', 'k-3']
    rep = [reponse(100 if n == 'k-1' else 0,
                   f'<img src="@@PLUGINFILE@@/{n}.png" alt="{html.escape(ALT[n])}" width="{TAILLE[n][0]}" '
                   f'height="{TAILLE[n][1]}" style="{STYLE_IMG}">', C.texte_html(fbs[n]), fmt='html',
                   fichiers=fichier(n)) for n in ordre]
    Q.append('\n'.join(entete('multichoice', '[Essai E] Réponses dessinées (images dans les options)', texte)
                       + ['\t\t<defaultgrade>1</defaultgrade>', '\t\t<single>true</single>',
                          '\t\t<shuffleanswers>false</shuffleanswers>', '\t\t<answernumbering>ABCD</answernumbering>']
                       + rep + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append(('[Essai E] Réponses dessinées', texte,
                     [f'<img src="essai-arbres-dessins/{n}.png" alt="" width="{TAILLE[n][0] // 2 * 2}">'
                      f'{" (juste)" if n == "k-1" else ""}' for n in ordre]))

    # F : les quatre dessins dans l'énoncé, options « Arbre 1 » à « Arbre 4 » (le repli de E)
    texte = corps(objectif('Passer du code Python au dessin d\'un arbre.'),
                  p('La classe `Noeud(valeur, gauche, droit)` est celle du cours ; `None` est l\'arbre vide.'),
                  C.bloc_code(code, 'python'), p('Quel dessin représente l\'arbre `a` ?'),
                  '<p>' + ''.join(img(n, 'fichier') for n in ('k-1', 'k-2', 'k-3', 'k-4')) + '</p>')
    rep = [reponse(100 if n == 'k-1' else 0, f'Arbre {n[-1]}', C.texte_brut(fbs[n])) for n in ordre]
    Q.append('\n'.join(entete('multichoice', '[Essai F] Quatre dessins dans l\'énoncé, réponses « Arbre n »', texte,
                              ''.join(fichier(n) for n in ('k-1', 'k-2', 'k-3', 'k-4')))
                       + ['\t\t<defaultgrade>1</defaultgrade>', '\t\t<single>true</single>',
                          '\t\t<shuffleanswers>false</shuffleanswers>', '\t\t<answernumbering>ABCD</answernumbering>']
                       + rep + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append(('[Essai F] Quatre dessins dans l\'énoncé', texte.replace('@@PLUGINFILE@@/', 'essai-arbres-dessins/'),
                     [f'Arbre {n[-1]}{" (juste)" if n == "k-1" else ""}' for n in ordre]))

    # G : choix multiple (plusieurs réponses), notation
    feuilles, un_enfant = {'P', 'S', 'T'}, {'K', 'N'}
    texte = corps(objectif('Repérer les feuilles d\'un arbre binaire.'),
                  '<p>' + img('f-feuilles', 'fichier') + '</p>',
                  p('Quels nœuds sont des feuilles ? Plusieurs réponses possibles : coche-les toutes.'),
                  p('Le point est donné si tu coches toutes les bonnes réponses, et seulement elles.'))
    rep = []
    for v in ['K', 'M', 'N', 'P', 'R', 'S', 'T']:
        if v in feuilles:
            rep.append(reponse('33.33333', v, f'Oui : {v} n\'a aucun enfant.'))
        elif v in un_enfant:
            rep.append(reponse('-50', v, f'{v} a un enfant : une feuille n\'en a aucun.'))
        else:
            rep.append(reponse('-50', v, f'{v} a deux enfants. Une feuille est un nœud sans enfant.'))
    Q.append('\n'.join(entete('multichoice', '[Essai G] Choix multiple : plusieurs réponses', texte, fichier('f-feuilles'))
                       + ['\t\t<defaultgrade>1</defaultgrade>', '\t\t<single>false</single>',
                          '\t\t<shuffleanswers>false</shuffleanswers>', '\t\t<answernumbering>none</answernumbering>']
                       + rep + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append(('[Essai G] Choix multiple', texte.replace('@@PLUGINFILE@@/', 'essai-arbres-dessins/'),
                     [v + (' (juste)' if v in feuilles else '') for v in 'KMNPRST']))

    # H : nombre à saisir, avec un retour pour chaque erreur typique, et un retour pour toute autre valeur
    texte = corps(objectif('Appliquer la convention de hauteur donnée par un sujet.'),
                  '<p>' + img('g-hauteur', 'fichier') + '</p>',
                  p('Un sujet écrit : « la hauteur d\'un arbre réduit à un nœud vaut 1, celle de l\'arbre vide 0 ».'),
                  p('Avec cette convention, quelle est la hauteur de cet arbre ? Écris un nombre.'))
    rep = [reponse(100, '4', 'Oui : le plus long chemin a 4 nœuds, et ce sujet compte les nœuds.',
                   extra='\n\t\t\t<tolerance>0</tolerance>'),
           reponse(0, '3', 'C\'est la hauteur avec la convention du cours (les arêtes). Que compte ce sujet ?',
                   extra='\n\t\t\t<tolerance>0</tolerance>'),
           reponse(0, '7', 'Tu as compté tous les nœuds : c\'est la taille. La hauteur ne suit qu\'un chemin.',
                   extra='\n\t\t\t<tolerance>0</tolerance>'),
           reponse(0, '*', 'Repère le chemin le plus long depuis la racine, puis compte ses nœuds.')]
    Q.append('\n'.join(entete('numerical', '[Essai H] Nombre à saisir', texte, fichier('g-hauteur'))
                       + ['\t\t<defaultgrade>1</defaultgrade>'] + rep + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append(('[Essai H] Nombre à saisir', texte.replace('@@PLUGINFILE@@/', 'essai-arbres-dessins/'),
                     ['4 (juste)', '3 (retour : convention du cours)', '7 (retour : la taille)', 'autre (retour général)']))

    # I : réponse courte (une lettre), casse ignorée, guillemets acceptés
    texte = corps(objectif('Suivre les attributs gauche et droit dans un arbre.'),
                  '<p>' + img('h-lettres', 'fichier') + '</p>',
                  p('L\'arbre dessiné s\'appelle `a`. Que vaut `a.gauche.droit.valeur` ? Écris une seule lettre.'))
    rep = [reponse(100, r, 'Oui : `a.gauche` est le nœud O, et son enfant droit est U.')
           for r in ('U', '"U"', "'U'")]
    rep += [reponse(0, 'E', 'Lis de gauche à droite : d\'abord `.gauche`, puis `.droit`.'),
            reponse(0, 'O', 'Tu t\'es arrêté·e à `a.gauche`. Il reste `.droit` à suivre.'),
            reponse(0, 'S', 'Un pas de trop : compte les `.gauche` et `.droit` écrits après `a`.'),
            reponse(0, '*', 'Pars de la racine `a`, puis suis chaque attribut dans l\'ordre où il est écrit.')]
    Q.append('\n'.join(entete('shortanswer', '[Essai I] Réponse courte (une lettre)', texte, fichier('h-lettres'))
                       + ['\t\t<usecase>0</usecase>', '\t\t<defaultgrade>1</defaultgrade>'] + rep
                       + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append(('[Essai I] Réponse courte', texte.replace('@@PLUGINFILE@@/', 'essai-arbres-dessins/'),
                     ['U, u, "U", \'U\', "u", \'u\' (justes)', 'E, O, S (retours)', 'autre (retour général)']))

    # J : association (suite ↔ parcours)
    paires = [('E A R T S', 'préfixe'), ('A R E S T', 'infixe'), ('R A S T E', 'suffixe'), ('E A T R S', 'en largeur')]
    texte = corps(objectif('Reconnaître les quatre parcours d\'un arbre binaire.'),
                  '<p>' + img('i-parcours', 'fichier') + '</p>',
                  p('Associe chaque suite de nœuds au parcours de cet arbre qui la donne.'))
    sous = [f'\t\t<subquestion format="html">\n\t\t\t<text>{cdata(g)}</text>\n\t\t\t<answer>\n\t\t\t\t'
            f'<text>{cdata(d)}</text>\n\t\t\t</answer>\n\t\t</subquestion>' for g, d in [paires[i] for i in (2, 0, 3, 1)]]
    Q.append('\n'.join(entete('matching', '[Essai J] Association', texte, fichier('i-parcours'))
                       + ['\t\t<defaultgrade>1</defaultgrade>', '\t\t<shuffleanswers>true</shuffleanswers>',
                          '\t\t<correctfeedback format="html"><text>' + cdata('Les quatre sont justes.') + '</text></correctfeedback>',
                          '\t\t<partiallycorrectfeedback format="html"><text>' + cdata(
                              'Certaines sont justes. Pour chaque suite, regarde où est la racine E : au début, '
                              'au milieu, à la fin ?') + '</text></partiallycorrectfeedback>',
                          '\t\t<incorrectfeedback format="html"><text>' + cdata(
                              'Repère d\'abord la place de la racine E dans chaque suite.') + '</text></incorrectfeedback>']
                       + sous + [tags(*TAGS), '\t</question>']))
    APERCU_Q.append(('[Essai J] Association', texte.replace('@@PLUGINFILE@@/', 'essai-arbres-dessins/'),
                     [f'{g} → {d}' for g, d in paires]))

    # K : texte à trous à listes (cloze MULTICHOICE), un retour par choix
    def liste(choix, juste, retours):
        morceaux = []
        for c in choix:
            fb = retours[c].replace('`', '').replace('}', '\\}').replace('#', '\\#').replace('~', '\\~')
            morceaux.append(('=' if c == juste else '') + c.replace('}', '\\}') + '#' + fb)
        return '{1:MULTICHOICE:' + '~'.join(morceaux) + '}'
    l1 = liste(['None', 'Noeud(v)', 'a', 'v'], 'Noeud(v)',
               {'None': 'Un arbre vide reste vide : où serait la clé v ?', 'Noeud(v)': 'Oui : la nouvelle feuille.',
                'a': 'Ici `a` est vide : que faut-il créer ?', 'v': 'On renvoie un arbre, pas une clé seule.'})
    l2 = liste(['Noeud(v)', 'inserer(a, v)', 'inserer(a.gauche, v)', 'a.gauche'], 'inserer(a.gauche, v)',
               {'Noeud(v)': 'Et si le sous-arbre gauche n\'est pas vide ? Ses nœuds seraient perdus.',
                'inserer(a, v)': 'Le même arbre, jamais plus petit : la fonction ne s\'arrête pas.',
                'inserer(a.gauche, v)': 'Oui : on insère dans le sous-arbre gauche, et on range le résultat.',
                'a.gauche': 'Rien ne change : v n\'est inséré nulle part.'})
    lignes = ['def inserer(a, v):', '    if a is None:', '        return ' + l1, '    if v < a.valeur:',
              '        a.gauche = ' + l2, '    else:', '        a.droit = inserer(a.droit, v)', '    return a']
    bloc = f'<div style="{C.STYLE_BLOC}">' + C.lignes_en_blocs(
        [C.colorer_ligne(l, 'python') if '{1:' not in l else
         C.colorer_ligne(l.split('{1:')[0], 'python') + '{1:' + l.split('{1:', 1)[1] for l in lignes]) + '</div>'
    texte = corps(objectif('Compléter l\'insertion récursive dans un ABR.'),
                  p('Choisis dans chaque liste ce qui complète la fonction `inserer` du cours.'), bloc)
    Q.append('\n'.join(entete('cloze', '[Essai K] Texte à trous à listes', texte)
                       + ['\t\t<defaultgrade>1</defaultgrade>', '\t\t<penalty>0</penalty>', '\t\t<hidden>0</hidden>',
                          tags(*TAGS), '\t</question>']))
    import re

    def menu(m):
        choix = [c.split('#')[0].lstrip('=') for c in re.split(r'(?<!\\)~', m.group(1))]
        return '<select>' + ''.join(f'<option>{html.escape(c)}</option>' for c in [''] + choix) + '</select>'
    APERCU_Q.append(('[Essai K] Texte à trous à listes', re.sub(r'\{1:MULTICHOICE:(.*?)(?<!\\)\}', menu, texte), ['ligne 3 : Noeud(v)', 'ligne 5 : inserer(a.gauche, v)']))

    infos = ('<infos><name>QCM Pronote : essai des arbres (à supprimer)</name><answernumbering>ABCD</answernumbering>'
             '<niveau>TERMINALE</niveau><matiere>NUMERIQUE SC.INFORM.</matiere></infos>')
    tete = ['<?xml version="1.0" encoding="UTF-8"?>', '<quiz>',
            '\t<!--QCM Pronote : essai des arbres. À importer dans un QCM de test, jamais devant des élèves. '
            'Pour l\'enseignant·e : ' + C.texte_brut(ENSEIGNANT).replace('--', '-') + '-->',
            '\t<question type="category">', '\t\t<category>', '\t\t\t<text>' + cdata(infos) + '</text>', '\t\t</category>',
            '\t\t<info format="html">\n\t\t\t<text>' + cdata(ENSEIGNANT) + '</text>\n\t\t</info>',
            '\t\t<idnumber>qcm-nsit-arbres-essai</idnumber>', '\t</question>']
    with open(XML, 'w', encoding='utf-8') as f:
        f.write('\n'.join(tete + Q + ['</quiz>']) + '\n')

    e = html.escape
    sections = []
    for nom, texte, reps in APERCU_Q:
        sections.append(f'<section class="q"><h2>{e(nom)}</h2><div class="pronote">{texte}</div>'
                        + ('<ul>' + ''.join(f'<li>{r if r.startswith("<img") else e(r)}</li>' for r in reps) + '</ul>'
                           if reps else '') + '</section>')
    page = ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Essai des arbres</title>'
            '<style>:root{--fond:#fff;--texte:#121016}@media (prefers-color-scheme: dark){:root:not([data-theme="light"])'
            '{--fond:#14161a;--texte:#e8e8e8}}:root[data-theme="dark"]{--fond:#14161a;--texte:#e8e8e8}'
            'body{margin:0;background:var(--fond);color:var(--texte);font-family:Arial,sans-serif}'
            'main{max-width:860px;margin:0 auto;padding:16px}section.q{border:1px solid #8c8796;border-radius:8px;'
            'padding:8px 12px;margin:14px 0}.pronote{background:#fff;color:#121016;padding:4px 8px;border-radius:6px}'
            '</style></head><body><main><h1>Essai des arbres : aperçu</h1>'
            '<p>Ce que le fichier essai-arbres.xml devrait montrer dans Pronote. Les réponses justes sont marquées '
            '« (juste) » ; dans le XML, elles ne le sont pas.</p>'
            '<section class="q"><h2>Pour l\'enseignant·e (description de la catégorie)</h2>' + ENSEIGNANT + '</section>'
            + ''.join(sections) + '<footer><p>Babash - NSI Tani Malandi · CC BY-SA 4.0 · conçu avec l\'aide de l\'IA'
            '</p></footer></main></body></html>')
    with open(APERCU, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'{XML} : {os.path.getsize(XML)} octets, {len(Q)} questions')


if __name__ == '__main__':
    construire()
