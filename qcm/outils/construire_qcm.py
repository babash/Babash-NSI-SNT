#!/usr/bin/env python3
"""Construit les QCM Pronote (XML Moodle) et leurs aperçus HTML à partir des sources JSON.

Usage (depuis la racine du dépôt) :
  python3 -I qcm/outils/construire_qcm.py                     # tous les quiz
  python3 -I qcm/outils/construire_qcm.py --livrables DOSSIER # écrit aussi les notes de cadrage et l'avant/après

Les sources sont dans qcm/sources/<niveau>/<id>.json ; les sorties dans qcm/<niveau>/ : <id>.xml (à importer),
<id>.html (aperçu élève, sans aucune marque de la bonne réponse) et <id>-corrige.html (corrigé enseignant·e).
La bonne réponse de chaque QCU est placée par une suite équilibrée et sans motif, tirée de l'identifiant
du quiz : la sortie est la même à chaque construction.

Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import argparse
import html
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcm_commun as C  # noqa: E402
import qcm_dessins as DS  # noqa: E402

DEPOT = 'https://github.com/babash/Babash-NSI-SNT'
NIVEAUX = {'snt': 'Seconde, SNT', 'nsi-premiere': 'Première NSI', 'nsi-terminale': 'Terminale NSI', 'transversal': 'Transversal'}


def cdata(t):
    assert ']]>' not in t
    return f'<![CDATA[{t}]]>'


def fractions_qcm(n):
    base = 100 // n
    reste = 100 - base * n
    return [base + (1 if i < reste else 0) for i in range(n)]


def listes_des_trous(q):
    """Les listes déroulantes d'un texte à trous, dans l'ordre où elles apparaissent."""
    return [m.group(1).split('|') for l in q.get('lignes', []) for m in re.finditer(r'\[\[(.+?)\]\]', l)
            if any(p.startswith('*') for p in m.group(1).split('|'))]


def ordres_trous(q):
    """Pour chaque liste déroulante, l'ordre des choix : un mélange stable (même sortie à chaque
    construction), tel que la place de la bonne réponse ne suive pas le numéro du trou."""
    listes = listes_des_trous(q)
    for essai in range(5000):
        rnd = random.Random(f'{q["id"]}|{essai}|' + '|'.join(q.get('lignes', [])))
        ordres = []
        for choix in listes:
            c = list(choix)
            rnd.shuffle(c)
            ordres.append(c)
        pos = [[p.startswith('*') for p in c].index(True) for c in ordres]
        if not C.motif_trous(pos):
            return ordres
    raise RuntimeError(f'{q["id"]} : aucun ordre sans motif pour les listes déroulantes')


def paires_melangees(q):
    """Les paires d'un appariement dans un ordre mélangé et stable : jamais l'ordre de la solution
    (réponses rangées), pour que ni Pronote ni l'aperçu ne la montrent."""
    paires = list(q['paires'])
    for essai in range(5000):
        rnd = random.Random(f'{q["id"]}|{essai}|' + '|'.join(g for g, _ in paires))
        p = list(paires)
        rnd.shuffle(p)
        if not C.dans_l_ordre([d for _, d in p]) and (len(p) < 3 or p != paires):
            return p
    return paires


def echapper_cloze(t):
    """Les caractères spéciaux du format cloze de Moodle (}, #, ~, /, \", \\) sont précédés d'une barre inverse."""
    for c in '\\}#~/"':
        t = t.replace(c, '\\' + c)
    return t


def trous_vers_cloze(segment, ordres, retours=None):
    """[[a|b]] : réponse courte (variantes) ; [[*juste|faux|faux]] : liste déroulante (ordre mélangé).
    retours : un itérateur de {choix: retour}, un par liste (facultatif) ; le retour suit le choix, après #."""
    def remplace(m):
        contenu = m.group(1)
        morceaux = contenu.split('|')
        if any(p.startswith('*') for p in morceaux):
            parts = []
            r = next(retours) if retours else None
            for p in next(ordres):
                fb = echapper_cloze(C.texte_brut(r[p.lstrip('*')])) if r else ''
                if p.startswith('*'):
                    parts.append(f'%100%{p[1:]}#{fb}')
                else:
                    parts.append(f'%0%{p}#{fb}')
            return '{:MULTICHOICE:' + '~'.join(parts) + '}'
        return '{:SHORTANSWER:' + '~'.join(f'%100%{p}#' for p in morceaux) + '}'
    return re.sub(r'\[\[(.+?)\]\]', remplace, segment)


def ligne_a_trous(ligne, langage, pour_apercu, ordres, retours=None):
    sortie = []
    pos = 0
    for m in re.finditer(r'\[\[(.+?)\]\]', ligne):
        sortie.append(C.colorer_ligne(ligne[pos:m.start()], langage))
        morceaux = m.group(1).split('|')
        liste = any(p.startswith('*') for p in morceaux)
        if liste and pour_apercu:
            morceaux = next(ordres)
        if pour_apercu == 'eleve':
            # Ce que voit l'élève : un champ vide, ou une liste déroulante dans l'ordre du fichier, sans marque.
            if liste:
                choix = ''.join(f'<option>{html.escape(p.lstrip("*"))}</option>' for p in morceaux)
                sortie.append(f'<select class="trou" disabled aria-label="liste de choix"><option>…</option>{choix}</select>')
            else:
                sortie.append('<span class="trou vide" aria-label="champ à remplir">&#160;&#160;&#160;&#160;&#160;&#160;</span>')
        elif pour_apercu:
            bonnes = [p.lstrip('*') for p in morceaux if p.startswith('*')] or morceaux
            sortie.append(f'<span class="trou">{html.escape(" ou ".join(bonnes) if not liste else bonnes[0])}</span>')
        else:
            sortie.append(trous_vers_cloze(m.group(0), ordres, retours))
        pos = m.end()
    sortie.append(C.colorer_ligne(ligne[pos:], langage))
    return ''.join(sortie)


REGLAGES = {
    # Les réglages d'un quiz pour Pronote (T282). Chacun se change d'un mot dans la source, selon les essais
    # d'import (qcm/essais/arbres/). Les valeurs par défaut sont celles des 16 QCM publiés, plus l'image de Pronote.
    'forme_image': 'pronote',        # pronote | svg | html (| fichier | data, non retenus) : voir qcm_dessins.py
    'editeur': False,                # <editeur>0</editeur> après <defaultgrade>, comme l'export de Pronote avec image
    'ouverture_forme': 'consigne',   # consigne (hors XML : texte à coller dans la consigne du devoir) | question1 | description
    'enseignant_forme': 'commentaire',  # commentaire (en tête du fichier) | info (<info> et <idnumber> dans la catégorie)
    'mots_cles_tags': False,         # <tags> sur chaque question
    'retours_association': False,    # correctfeedback, partiallycorrectfeedback, incorrectfeedback d'une association
    'retours_par_valeur': False,     # réponses fausses précises (nombre, réponse courte) avec leur retour, et « * »
    'retours_par_choix': False,      # un retour par choix des listes d'un texte à trous (après #)
    'dessins_en_options': False,     # en SVG : les quatre dessins à comparer sont les options (sinon une grille étiquetée)
    'objectif_couleur': False,
    'code_souple': False,            # le code et les consoles passent à la ligne (retrait de suite) au lieu de sortir du cadre
    'consignes': 'tu',               # tu (« Écris un nombre. ») | impersonnel (« Écrire un nombre. », table de la source)
    'questions_retirees': [],        # une version plus courte du quiz (voir appliquer_variante, qcm_commun.py)
    'pied_ia': False,                # « conçu avec l'aide de l'IA » au pied de l'aperçu et du corrigé
    'positions': '',                 # les lettres justes des choix uniques, imposées (T290) ; sinon tirées de l'identifiant
    'regles_t287': True,             # les règles de la Critique T287 (verifier_qcm.py) ; false : QCM écrit avant le 8/12 (T313)
    'bloc_t317': True,               # T317 (Critique T314) : espaces insécables de l'ouverture, « comment on répond » tiré des
                                     # types, bloc sans « la difficulté monte », réglage des retours ; false : le modèle des
                                     # arbres, publié avant, dont le fichier ne change pas
}
# objectif_couleur : la ligne « Objectif » en gris #3b3b3b (16 QCM publiés) ; sans couleur, elle suit le thème de Pronote
# (lisible aussi en mode sombre).
# Résultats des essais d'import du 8/12 (enseignant) : retours par valeur et par choix affichés (essai 05) ;
# type description retiré à l'import (06) ; <img> filtré (07) ; <info>, <idnumber> et <tags> ignorés (08).


def reglage(quiz, cle):
    return (quiz or {}).get('reglages', {}).get(cle, REGLAGES[cle])


def texte_question(q, pour_apercu=False, quiz=None, lettre=None, ouverture=False):
    morceaux = ['<div style="font-family: Arial, Helvetica, sans-serif; font-size: 14px;">']
    if ouverture:
        morceaux.append(ecran_ouverture(quiz, court=True) + '<hr>')
    if quiz and not reglage(quiz, 'objectif_couleur'):
        morceaux.append(f'<p><strong>Objectif :</strong> {C.texte_html(q["objectif"])}</p>')
    else:
        morceaux.append(f'<p style="color: {C.TEXTE_OBJECTIF};"><strong>Objectif :</strong> {C.texte_html(q["objectif"])}</p>')
    for p in q.get('enonce', []):
        morceaux.append(f'<p>{C.texte_html(p)}</p>')
    image = DS.image_de_la_question(q, lettre, quiz) if quiz else None
    # l'image dans le texte : dans les aperçus toujours, dans le XML seulement si la forme n'est pas celle de Pronote
    dans_le_texte = image and (pour_apercu or DS.forme(quiz) != 'pronote')
    if dans_le_texte and q.get('arbre'):
        morceaux.append('<p>' + DS.balise(quiz, image[0], image[1], bool(pour_apercu)) + '</p>')
    souple = bool(quiz) and reglage(quiz, 'code_souple')
    if q.get('code'):
        morceaux.append((C.bloc_code_souple if souple else C.bloc_code)(q['code'], q.get('langage', 'python')))
    if q.get('console'):
        morceaux.append('<p>Console :</p>')
        morceaux.append((C.bloc_console_souple if souple else C.bloc_console)(q['console']))
    if q.get('type') == 'trous':
        ordres = iter(ordres_trous(q))
        retours = (iter(q['retours_trous']) if q.get('retours_trous') and reglage(quiz, 'retours_par_choix')
                   and not pour_apercu else None)
        lang = q.get('langage_trous', q.get('langage', 'texte'))   # « texte » : des listes sous le code
        lignes = [ligne_a_trous(l, lang, pour_apercu, ordres, retours) for l in q['lignes']]
        if lang in ('python', 'sql', 'bash') and souple:
            corps = ''.join(C._ligne_souple(re.sub(r'&nbsp;(?![^<]*</span>)', ' ', h) if False else h.replace('&nbsp;', ' ')
                                            if not h.startswith('<span style="' + C.STYLE_INDENT) else
                                            _souple_indente(h), len(l) - len(l.lstrip(' ')))
                            for h, l in zip(lignes, q['lignes']))
            morceaux.append(f'<div style="{C.STYLE_BLOC}">{corps}</div>')
        elif lang in ('python', 'sql', 'bash'):
            morceaux.append(f'<div style="{C.STYLE_BLOC}">' + C.lignes_en_blocs(lignes) + '</div>')
        else:
            morceaux.append('<p>' + '<br>'.join(lignes) + '</p>')
    for p in q.get('question', []):
        morceaux.append(f'<p>{C.texte_html(p)}</p>')
    if dans_le_texte and not q.get('arbre'):
        morceaux.append('<p>' + DS.balise(quiz, image[0], image[1], bool(pour_apercu)) + '</p>')
    morceaux.append('</div>')
    return ''.join(morceaux)


def _souple_indente(h):
    """Une ligne de texte à trous déjà colorée : garde les filets d'indentation (leurs espaces insécables), rend
    sécables les autres espaces."""
    fin_indent = 0
    motif = re.compile(r'(<span style="' + re.escape(C.STYLE_INDENT) + r'">(?:&nbsp;)+</span>&nbsp;)')
    m = re.match(r'(?:' + motif.pattern + r')+', h)
    if m:
        fin_indent = m.end()
    return h[:fin_indent] + h[fin_indent:].replace('&nbsp;', ' ')


def balises_mots_cles(quiz, q):
    mots = list(quiz.get('mots_cles', [])) + list(q.get('mots_cles', []))
    if not mots or not reglage(quiz, 'mots_cles_tags'):
        return []
    return ['\t\t<tags>' + ''.join(f'<tag><text>{cdata(m)}</text></tag>' for m in mots) + '</tags>']


def xml_question(q, lettre, quiz=None, ouverture=False):
    t = q.get('type', 'qcu')
    typ = {'qcu': 'multichoice', 'qcm': 'multichoice', 'appariement': 'matching', 'numerique': 'numerical',
           'reponse_courte': 'shortanswer', 'trous': 'cloze'}[t]
    image = DS.image_de_la_question(q, lettre, quiz) if quiz else None
    fichiers = DS.fichier_xml(quiz, image[0]) if image and DS.forme(quiz) == 'fichier' else ''
    texte = texte_question(q, quiz=quiz, lettre=lettre, ouverture=ouverture) if quiz else texte_question(q)
    x = [f'\t<question type="{typ}">',
         f'\t\t<name>\n\t\t\t<text>{cdata(q["nom"])}</text>\n\t\t</name>',
         f'\t\t<questiontext format="html">\n\t\t\t<text>{cdata(texte)}</text>{fichiers}\n\t\t</questiontext>']
    if image and DS.forme(quiz) == 'pronote':
        x += DS.image_base64_xml(quiz, image[0])
    x.append('\t\t<externallink/>')
    usecase = '1' if (t == 'reponse_courte' and q.get('casse')) else ('0' if t in ('reponse_courte', 'numerique') else '1')
    x.append(f'\t\t<usecase>{usecase}</usecase>')
    x.append(f'\t\t<defaultgrade>{q.get("points", 1)}</defaultgrade>')
    if quiz and reglage(quiz, 'editeur'):
        x.append('\t\t<editeur>0</editeur>')

    def reponse(fraction, texte, fb, extra='', spec=None):
        if spec and DS.dessins_en_options(quiz):   # une option qui est un dessin (le retour reste du texte)
            return (f'\t\t<answer fraction="{fraction}" format="html">\n\t\t\t<text>{cdata(DS.svg_option(spec)[0])}</text>\n'
                    f'\t\t\t<feedback>\n\t\t\t\t<text>{cdata(C.texte_brut(fb))}</text>\n\t\t\t</feedback>\n\t\t</answer>')
        return (f'\t\t<answer fraction="{fraction}" format="plain_text">\n\t\t\t<text>{cdata(C.texte_brut(texte))}</text>{extra}\n'
                f'\t\t\t<feedback>\n\t\t\t\t<text>{cdata(C.texte_brut(fb))}</text>\n\t\t\t</feedback>\n\t\t</answer>')
    if t == 'qcu':
        x.append('\t\t<single>true</single>')
        x.append('\t\t<shuffleanswers>false</shuffleanswers>')
        for o in C.ordonner_options(q, lettre):
            x.append(reponse(100 if o.get('juste') else 0, o['texte'], o['feedback'], spec=o.get('spec')))
    elif t == 'qcm':
        x.append('\t\t<single>false</single>')
        x.append('\t\t<shuffleanswers>false</shuffleanswers>')
        justes = [o for o in q['options'] if o.get('juste')]
        fr = iter(fractions_qcm(len(justes)))
        # « penalite_qcm » : une case fausse retire autant qu'une case juste rapporte (sans effet si Pronote
        # note en tout ou rien, son réglage par défaut)
        faux = f'-{100 // len(justes)}' if (quiz or {}).get('penalite_qcm') else 0
        for o in q['options']:
            x.append(reponse(next(fr) if o.get('juste') else faux, o['texte'], o['feedback'], spec=o.get('spec')))
    elif t == 'appariement':
        for g, d in paires_melangees(q):
            x.append(f'\t\t<subquestion>\n\t\t\t<text>{cdata(C.texte_brut(g))}</text>\n'
                     f'\t\t\t<answer>\n\t\t\t\t<text>{cdata(C.texte_brut(d))}</text>\n\t\t\t</answer>\n\t\t</subquestion>')
        x.append('\t\t<shuffleanswers>true</shuffleanswers>')
        if reglage(quiz, 'retours_association'):
            for balise, cle in (('correctfeedback', 'juste'), ('partiallycorrectfeedback', 'partiel'),
                                ('incorrectfeedback', 'faux')):
                if q.get('retours', {}).get(cle):
                    x.append(f'\t\t<{balise} format="html">\n\t\t\t<text>{cdata(C.texte_html(q["retours"][cle]))}</text>'
                             f'\n\t\t</{balise}>')
    elif t == 'numerique':
        x.append(reponse(100, str(q['reponse']), q['feedback'],
                         f'\n\t\t\t<tolerance>{q.get("tolerance", 0)}</tolerance>'))
        if reglage(quiz, 'retours_par_valeur'):
            for v in q.get('valeurs_fausses', []):
                x.append(reponse(0, str(v['valeur']), v['feedback'], '\n\t\t\t<tolerance>0</tolerance>'))
            if q.get('feedback_autre'):
                x.append(reponse(0, '*', q['feedback_autre']))
    elif t == 'reponse_courte':
        for r in q['reponses']:
            x.append(reponse(100, r, q['feedback']))
        if reglage(quiz, 'retours_par_valeur'):
            for v in q.get('valeurs_fausses', []):
                x.append(reponse(0, str(v['valeur']), v['feedback']))
            if q.get('feedback_autre'):
                x.append(reponse(0, '*', q['feedback_autre']))
    if quiz:
        x += balises_mots_cles(quiz, q)
    x.append('\t</question>')
    return '\n'.join(x)


def construire_xml(quiz, positions):
    nouveau = bool(quiz.get('ouverture') or quiz.get('enseignant') or quiz.get('reglages') or DS.a_des_dessins(quiz))
    commentaire = f'{quiz["titre"]} : Babash - NSI Tani Malandi, CC BY-SA 4.0'
    if quiz.get('enseignant'):
        commentaire = 'Pour l\'enseignant·e. ' + html.unescape(C.texte_brut(re.sub(r'</p>', ' ', re.sub(r'<(?!/p>)[^>]+>', '', bloc_enseignant(quiz)))))
        if quiz.get('ouverture') and reglage(quiz, 'ouverture_forme') == 'consigne':
            commentaire += ' Consigne du devoir, à coller dans Pronote : ' + ' '.join(phrases_ouverture(quiz))
        elif quiz.get('ouverture'):
            commentaire += (' Consigne du devoir, à coller dans Pronote (en tête de la question 1, en plus court) : '
                            + ' '.join(phrases_ouverture(quiz)))
        commentaire = re.sub(r'[ \t\n]+([.,])', r'\1', re.sub(r'[ \t\n]+', ' ', commentaire))  # T317 : garde les insécables.replace('--', '-').strip()
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<quiz>', f'\t<!--{commentaire}-->',
         '\t<question type="category">', '\t\t<category>',
         '\t\t\t<text>' + cdata(f'<infos><name>{html.escape(quiz["titre"], quote=False)}</name><answernumbering>123</answernumbering>'
                               f'<niveau>{C.NIVEAU_PRONOTE[quiz["niveau"]]}</niveau><matiere>NUMERIQUE SC.INFORM.</matiere></infos>') + '</text>',
         '\t\t</category>']
    if quiz.get('enseignant') and reglage(quiz, 'enseignant_forme') == 'info':
        x += [f'\t\t<info format="html">\n\t\t\t<text>{cdata(bloc_enseignant(quiz))}</text>\n\t\t</info>',
              f'\t\t<idnumber>qcm-{quiz["id"]}</idnumber>']
    x.append('\t</question>')
    if quiz.get('ouverture') and reglage(quiz, 'ouverture_forme') == 'description':
        x += ['\t<question type="description">',
              f'\t\t<name>\n\t\t\t<text>{cdata(quiz["ouverture"]["nom"])}</text>\n\t\t</name>',
              f'\t\t<questiontext format="html">\n\t\t\t<text>{cdata(ecran_ouverture(quiz))}</text>\n\t\t</questiontext>',
              '\t\t<externallink/>', '\t\t<usecase>1</usecase>', '\t\t<defaultgrade>0</defaultgrade>'] \
            + balises_mots_cles(quiz, {}) + ['\t</question>']
    tete_q1 = bool(quiz.get('ouverture')) and reglage(quiz, 'ouverture_forme') == 'question1'
    it = iter(positions)
    for i, q in enumerate(quiz['questions']):
        x.append(xml_question(q, next(it) if C.est_qcu(q) else None, quiz if nouveau else None,
                              ouverture=tete_q1 and i == 0))
    x.append('</quiz>')
    return '\n'.join(x) + '\n'


EN_LETTRES = {12: 'douze', 15: 'quinze', 16: 'seize', 20: 'vingt', 25: 'vingt-cinq', 30: 'trente', 35: 'trente-cinq'}


def phrases_ouverture(quiz, court=False):
    """Le texte d'ouverture, adressé à l'élève (règle de l'enseignant du 8/12). Version longue (60 mots au plus) :
    la consigne du devoir. Version courte (40 mots au plus, sans « À la fin ») : en tête de la question 1."""
    o = quiz['ouverture']
    p = [o['accroche'], o['revise']]
    if not court and o.get('a_la_fin'):
        p.append(o['a_la_fin'])
    n, d = len(quiz['questions']), o['duree_minutes']
    if o.get('nombres_en_lettres'):   # T313 : quand la réponse de la question 1 est ce nombre (« 12 »), en lettres
        n, d = EN_LETTRES[n].capitalize(), EN_LETTRES[d]
    reponses = facons_de_repondre(quiz) if reglage(quiz, 'bloc_t317') else o['reponses']
    p += [f'{n} questions, {d} minutes environ : {reponses}.',
          o.get('fin', 'Garde un brouillon. Une erreur t\'aide : lis le retour.')]
    if reglage(quiz, 'bloc_t317'):   # T317 (D5) : espace insécable avant « ? » et « : », écrite par son code
        p = [re.sub(r' ([?:;!])', chr(0xA0) + r'\1', t) for t in p]
    return p


VERBES = (('qcu', 'cliques'), ('qcm', 'coches'), ('numerique', 'tapes'), ('reponse_courte', 'tapes'),
          ('trous_a_taper', 'tapes'), ('appariement', 'relies'), ('trous_a_listes', 'choisis'))


def facons_de_repondre(quiz):
    """T317 (D3) : les mêmes mots pour les mêmes façons de répondre, tirés des types des questions."""
    t = set()
    for q in quiz['questions']:
        t |= types_fins(q)
    v = []
    for cle, verbe in VERBES:
        if cle in t and verbe not in v:
            v.append(verbe)
    if v == ['cliques']:
        return 'tu cliques sur une seule réponse'
    return 'tu ' + (', '.join(v[:-1]) + ' ou ' + v[-1] if len(v) > 1 else v[0])


def types_fins(q):
    """Le type d'une question, et pour un texte à trous la forme de ses trous, telle qu'elle s'écrit dans le
    fichier : [[*juste|faux]] devient une liste ({:MULTICHOICE:}), [[a|b]] une case à taper ({:SHORTANSWER:})."""
    t = q.get('type', 'qcu')
    if t != 'trous':
        return {t}
    trous = re.findall(r'\[\[(.+?)\]\]', ' '.join(q['lignes']))
    return {'trous_a_listes' if any(p.startswith('*') for p in x.split('|')) else 'trous_a_taper' for x in trous}


def ecran_ouverture(quiz, court=False):
    p = phrases_ouverture(quiz, court)
    if reglage(quiz, 'bloc_t317'):   # dans le XML, l'espace insécable s'écrit &nbsp; (comme le code du modèle)
        p = [C.texte_html(t).replace(chr(0xA0), '&nbsp;') for t in p]
    else:
        p = [C.texte_html(t) for t in p]
    if court:   # en tête de la question 1 : des paragraphes simples (un bloc à style serait pris pour du code)
        return f'<p><strong>{p[0]}</strong></p>' + ''.join(f'<p>{t}</p>' for t in p[1:])
    return ('<div style="font-family: Arial, Helvetica, sans-serif; font-size: 14px; line-height: 1.45;">'
            f'<p><strong>{p[0]}</strong></p>' + ''.join(f'<p>{t}</p>' for t in p[1:]) + '</div>')


def bloc_enseignant(quiz):
    """Les informations pour l'enseignant·e (description de la catégorie, commentaire en tête du fichier)."""
    e = quiz['enseignant']
    types = {'qcu': ('choix unique', 'choix uniques'), 'qcm': ('choix multiple', 'choix multiples'),
             'numerique': ('nombre à saisir', 'nombres à saisir'), 'reponse_courte': ('réponse courte', 'réponses courtes'),
             'appariement': ('association', 'associations'),
             'trous_a_listes': ('texte à trous à listes', 'textes à trous à listes'),
             'trous_a_taper': ('texte à trous à compléter au clavier', 'textes à trous à compléter au clavier'),
             'trous_mixtes': ('texte à trous à listes et à cases à taper', 'textes à trous à listes et à cases à taper')}
    from collections import Counter
    # T317 (B1) : le libellé d'un texte à trous vient de la forme de ses trous dans le fichier, pas de son type
    c = Counter(('trous_mixtes' if len(types_fins(q)) > 1 else next(iter(types_fins(q)))) for q in quiz['questions'])
    detail = ', '.join(f'{n} {types[t][n > 1]}' for t, n in c.most_common())
    v2 = reglage(quiz, 'bloc_t317')
    programme = ' ; '.join(p.split(' : ', 1)[-1] for p in quiz['programme'])
    if v2:   # T317 (I3) : les intitulés exacts du référentiel du site
        programme = ' ; '.join(C.intitule_programme(p.split(' : ', 1)[0]) for p in quiz['programme'])
    ordre = ('Ne pas mélanger les questions : la question 1 porte le texte d\'ouverture. '
             'Régler le devoir pour afficher la correction et les retours après chaque réponse : l\'ouverture dit '
             'à l\'élève de lire le retour (réglage à essayer dans Pronote).' if v2 else
             'Ne pas mélanger les questions : la question 1 porte le texte d\'ouverture, et la difficulté monte.')
    morceaux = [f'<p><strong>{html.escape(quiz["titre"])}</strong>. {html.escape(NIVEAUX[quiz["niveau"]])}.</p>',
                '<p>Notions : ' + html.escape(' ; '.join(e['notions_libelles'])) + '. Programme (2019) : '
                + html.escape(programme) + '.</p>',
                f'<p>Objectif : {html.escape(e["objectif"])} Moment conseillé : {html.escape(e["moment"])}</p>',
                f'<p>{len(quiz["questions"])} questions ({detail}), '
                f'{quiz["ouverture"]["duree_minutes"] if quiz.get("ouverture") else ""} minutes environ '
                f'({html.escape(e["duree"])}). {html.escape(e["bareme"])} '
                'Tout se corrige seul, sans intervention. ' + html.escape(ordre) + '</p>',
                f'<p>Auteur : {html.escape(quiz["auteur"])}. Licence {html.escape(quiz.get("licence", "CC BY-SA 4.0"))}. '
                f'Conçu avec l\'aide de l\'IA. Fiche : <a href="{html.escape(e["fiche"])}">{html.escape(e["fiche"])}</a>. '
                f'Version {html.escape(e["version"])}, {html.escape(e["date"])}.</p>']
    return ''.join(morceaux)


def positions_du_quiz(quiz):
    n = sum(1 for q in quiz['questions'] if C.est_qcu(q))
    impose = reglage(quiz, 'positions')
    if impose:   # contrôlées comme les autres par verifier_qcm.py (équilibre, séries, période)
        assert len(impose) == n and set(impose) <= set(C.LETTRES), f'{quiz["id"]} : positions {impose} pour {n} QCU'
        return impose
    return C.positions_equilibrees(n, quiz['id'])


# ---------------------------------------------------------------- aperçus HTML
# Deux aperçus par quiz :
#   <id>.html          aperçu « élève » : ce que l'élève voit avant de répondre, options dans l'ordre du
#                      fichier XML, sans aucune marque de la bonne réponse et sans les retours ;
#   <id>-corrige.html  corrigé enseignant·e : la bonne réponse est écrite en toutes lettres
#                      (« Bonne réponse »), pas seulement indiquée par une couleur, avec tous les retours.
CSS = """
:root{--fond:#ffffff;--texte:#1b1b1b;--doux:#4a4a4a;--carte:#f5f6f8;--bord:#d5d8de;--lien:#0a4f96;--bonne:#14532d;--bonne-fond:#eef7f0;--alerte:#7a2e00;--alerte-fond:#fff4e5}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--fond:#14161a;--texte:#e8e8e8;--doux:#b8bcc4;--carte:#1f2329;--bord:#3a3f48;--lien:#8ab8ff;--bonne:#a7e8b9;--bonne-fond:#17271c;--alerte:#ffd29a;--alerte-fond:#2e2210}}
:root[data-theme="dark"]{--fond:#14161a;--texte:#e8e8e8;--doux:#b8bcc4;--carte:#1f2329;--bord:#3a3f48;--lien:#8ab8ff;--bonne:#a7e8b9;--bonne-fond:#17271c;--alerte:#ffd29a;--alerte-fond:#2e2210}
*{box-sizing:border-box}body{margin:0;background:var(--fond);color:var(--texte);font-family:Arial,Helvetica,sans-serif;line-height:1.5}
main{max-width:860px;margin:0 auto;padding:16px}h1{font-size:1.5rem;margin:.2em 0}.meta{color:var(--doux);font-size:.95rem}
section.q{background:var(--carte);border:1px solid var(--bord);border-radius:8px;padding:12px 14px;margin:16px 0;overflow-wrap:anywhere}
section.q h2{font-size:1.05rem;margin:0 0 .4em}.type{color:var(--doux);font-size:.85rem}
.pronote>div>div[style]{overflow-x:auto;overflow-wrap:normal;word-break:normal;white-space:nowrap}
@media print{.pronote>div>div[style]{overflow:visible;white-space:pre-wrap;overflow-wrap:anywhere}}ol.opts{padding-left:1.6em}ol.opts li{margin:.5em 0;padding:4px 6px;border-radius:5px}
.fb{display:block;color:var(--doux);font-size:.92rem}
.trou{border:0;border-bottom:2px solid #8a4b2a;padding:0 3px;font:inherit;background:transparent;color:inherit}
a{color:var(--lien)}footer{color:var(--doux);font-size:.9rem;border-top:1px solid var(--bord);margin-top:24px;padding-top:10px}
.pronote{background:#ffffff;color:#1b1b1b;border-radius:6px;padding:2px 10px;margin:6px 0}
table{border-collapse:collapse}td,th{border:1px solid var(--bord);padding:3px 8px;text-align:left}ul.choix{padding-left:1.4em}
.avertissement{background:var(--alerte-fond);color:var(--alerte);border:1px solid var(--bord);border-radius:6px;padding:8px 12px}
li.bonne{background:var(--bonne-fond);border-left:4px solid var(--bonne)}.etiquette{font-weight:bold;color:var(--bonne)}.etiquette-faux{font-weight:bold;color:var(--doux)}
p.reponse{margin:.4em 0}
@media print{section.q h2,section.q p.type,.pronote>div>p:first-child{break-after:avoid;page-break-after:avoid}
section.q h2,#consigne,li,tr,p.reponse,.fb{break-inside:avoid;page-break-inside:avoid}
.pronote>div>div[style]{break-inside:avoid;page-break-inside:avoid}}
"""

# T342 : la mise en page imprimée du corrigé (pleines pages A4, C14). Les règles anti-coupure (T313, T317) gardent
# l'énoncé avec son code ; elles laissaient des bas de page vides quand une question entière passait à la page
# suivante. Le script PAGINER (corrigé seulement) mesure la page avant l'impression (classe « impression », même
# largeur que la page A4 : 186 mm) : options courtes sur deux colonnes, code à côté du texte quand il est étroit,
# puis, page par page, il redéplie ces blocs (une colonne, code sous le texte) tant que le bas de page se remplit
# sans que la coupure change, et pose les sauts de page lui-même. Les coupures permises : avant une question,
# avant « Bonne réponse », entre deux options ; jamais dans un titre, un énoncé ou un code.
CSS_IMPRESSION = """
@page{size:A4;margin:12mm}
html.impression body{background:#fff;color:#1b1b1b;font-size:14px;line-height:1.4}
html.impression .pronote>div{font-size:14px!important}
html.impression .fb,html.impression .type,html.impression .meta{font-size:13.5px}
html.impression h1{font-size:1.3rem;margin:1mm 0}
html.impression main>p{margin:1.5mm 0}
html.impression #enseignant p,html.impression #consigne p{margin:1.5mm 0}
html.impression section.q{background:none;border:0;border-top:1px solid #8a8f98}
html.impression .pronote{padding:0;margin:3px 0}
html.impression main{width:186mm;max-width:none;padding:0;margin:0}
html.impression section.q{margin:0 0 3mm;padding:2mm 3mm;border-radius:0}
html.impression .pronote>div>div[style]{overflow:visible;white-space:pre-wrap;overflow-wrap:anywhere}
html.impression ol.opts li{margin:.25em 0}
html.impression ol.opts li.pg{float:left;width:calc(50% - 2mm);margin:0 0 .25em}
html.impression ol.opts li.pd{margin:0 0 .25em 50%}
html.impression ol.opts li.pd+li{clear:both}
html.impression ol.opts::after{content:"";display:block;clear:both}
html.impression section.cote .pronote>div{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:4mm;align-items:start}
html.impression section.cote .pronote>div>*{grid-column:1}
html.impression section.cote .pronote>div>.fig{grid-column:2;grid-row:1 / span 30;max-width:110mm;margin-top:0}
html.impression section.joint>p.reponse{display:inline}
html.impression section.joint>p.reponse+p.fb{display:inline;margin-left:.4em}
html.impression section.joint>p.fb+ol.opts{margin-top:.4em}
html.impression .saut{break-before:page;page-break-before:always;margin-top:0}
"""

PAGINER = r"""<script>
/* T342 : pleines pages A4 pour le corrigé imprimé (voir CSS_IMPRESSION dans construire_qcm.py). */
(function () {
  var MM = 96 / 25.4, H = 273 * MM - 5, SEULE = 200, PARTAGE = 60, BOUT = 400;
  function haut(e) { return e.getBoundingClientRect().top + window.scrollY; }
  function bas(e) { return e.getBoundingClientRect().bottom + window.scrollY; }
  var tous = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  function coupures() {   /* les éléments devant lesquels une page peut commencer, dans l'ordre */
    var c = [];
    Array.prototype.forEach.call(document.querySelector('main').children, function (e) {
      c.push(e);
      if (e.id === 'enseignant') {   /* le bloc pour l'enseignant·e : de la prose, coupable entre ses paragraphes */
        Array.prototype.slice.call(e.children, 2).forEach(function (p) { c.push(p); });
        return;
      }
      if (!e.matches('section.q')) return;
      var hr = e.querySelector('.pronote>div>hr');   /* question 1 : l'ouverture, puis l'énoncé et son code */
      if (hr && hr.nextElementSibling) c.push(hr.nextElementSibling);
      var r = e.querySelector(':scope>p.reponse'); if (r) c.push(r);
      var ol = e.querySelector(':scope>ol.opts');
      if (ol) Array.prototype.slice.call(ol.children, 1).forEach(function (li) { c.push(li); });
    });
    return c;
  }
  /* les leviers : un bloc qu'on peut serrer (deux options côte à côte, code à côté du texte), avec sa zone :
     un levier ne sert sur une page que si toute sa zone y est, et aucune page ne commence dans sa zone */
  function leviers() {
    var l = [];
    tous('section.q').forEach(function (s) {
      var pr = s.querySelector(':scope>.pronote'), code = null;   /* le code, ou le dessin, de l'énoncé */
      if (pr && pr.firstElementChild) Array.prototype.forEach.call(pr.firstElementChild.children, function (e) {
        if (!code && (e.matches('div[style]') || (e.matches('p') && e.querySelector('svg')))) code = e;
      });
      if (code) code.classList.add('fig');
      if (code && !s.querySelector('.pronote img, .pronote>div>hr'))
        l.push({ d: s, f2: pr, f: function (o) { s.classList.toggle('cote', o); }, code: code });
      var li = s.querySelectorAll(':scope>ol.opts>li');   /* deux options côte à côte, paire par paire */
      for (var k = 0; k + 1 < li.length; k += 2) (function (g, d) {
        l.push({ d: g, f2: d, avant: 2, f: function (o) { g.classList.toggle('pg', o); d.classList.toggle('pd', o); } });
      })(li[k], li[k + 1]);
      var r = s.querySelector(':scope>p.reponse');
      if (r && r.nextElementSibling && r.nextElementSibling.matches('p.fb'))
        l.push({ d: r, f2: r.nextElementSibling, avant: 2, f: function (o) { s.classList.toggle('joint', o); } });
    });
    return l;
  }
  function paginer() {
    document.documentElement.classList.add('impression');
    tous('.saut,.cote,.pg,.pd,.joint').forEach(function (e) { e.classList.remove('saut', 'cote', 'pg', 'pd', 'joint'); });
    /* la consigne du devoir d'abord, puis le bloc pour l'enseignant·e, qui remplit le bas de la page 1 */
    var en = document.getElementById('enseignant'), co = document.getElementById('consigne');
    if (en && co && en.nextElementSibling === co) en.parentNode.insertBefore(co, en);
    /* tout se mesure déplié (une colonne) ; un levier ne change que la hauteur de son bloc (gains additifs) */
    var main = document.querySelector('main'), y0 = haut(main), c = coupures();
    var y = c.map(function (e) { return haut(e) - y0; }), fin = bas(main) - y0;
    var lv = leviers().map(function (x) {
      x.z = [haut(x.d) - y0 - (x.avant || 0), bas(x.f2) - y0];
      var a = bas(main); x.f(true);
      x.g = Math.floor((a - bas(main)) / MM);
      if (x.code && x.code.offsetWidth > 110 * MM) x.g = 0;
      x.f(false); return x;
    }).filter(function (x) { return x.g >= 2; });
    /* programmation dynamique : la suite de coupures qui laisse le moins de blanc en bas des pages */
    var n = c.length, meilleur = [], choix = [], pris = [];
    /* T468 (Critique T385, S2) : une coupure entre deux options coûte plus cher, surtout si elle laisse une option
       seule d'un côté ; elle reste permise quand l'éviter laisserait un grand blanc (pleines pages, C14) ;
       BOUT : une dernière page qui ne porterait que quelques lignes */
    var separe = c.map(function (e) {
      if (!e.matches('ol.opts>li')) return 0;
      var l = Array.prototype.indexOf.call(e.parentNode.children, e), t = e.parentNode.children.length;
      return l === 1 || l === t - 1 ? SEULE : PARTAGE;
    });
    for (var i = 0; i <= n; i++) meilleur[i] = Infinity;
    meilleur[0] = 0;
    function serrer(ya, yb, besoin) {   /* les leviers de la page : le plus petit total qui fait tout tenir */
      var g = lv.filter(function (x) { return x.z[0] >= ya - 1 && x.z[1] <= yb + 1; });
      var tot = g.reduce(function (s, x) { return s + x.g; }, 0), t = [[]];
      if (besoin <= 0) return { gain: 0, l: [] };
      if (tot < besoin) return null;
      for (var s = 1; s <= tot; s++) t[s] = null;
      g.forEach(function (x) { for (var s = tot; s >= x.g; s--) if (!t[s] && t[s - x.g]) t[s] = t[s - x.g].concat([x]); });
      for (var s2 = besoin; s2 <= tot; s2++) if (t[s2]) return { gain: s2, l: t[s2] };
      return null;
    }
    for (var a = 0; a < n; a++) {
      if (meilleur[a] === Infinity) continue;
      for (var b = a + 1; b <= n; b++) {
        var yb = b < n ? y[b] : fin, h = (yb - y[a]) / MM;
        if (h > 273 * 1.6) break;
        var r = serrer(y[a], yb, Math.ceil(h - H / MM));
        if (!r) continue;
        var reste = H / MM - h + r.gain;
        var cout = meilleur[a] + 40 + (b < n ? separe[b] : a && h - r.gain < 25 ? BOUT : 0) + (b < n ? Math.pow(Math.max(0, reste - 1), 2) + 30 * Math.pow(Math.max(0, reste - 4), 2) : 0);
        if (cout < meilleur[b]) { meilleur[b] = cout; choix[b] = a; pris[b] = r.l; }
      }
    }
    if (meilleur[n] === Infinity) return;
    for (var b2 = n; b2 > 0; b2 = choix[b2]) {
      pris[b2].forEach(function (x) { x.f(true); });
      if (b2 < n) c[b2].classList.add('saut');
    }
  }
  window.paginerCorrige = paginer;
  window.addEventListener('beforeprint', paginer);
  window.addEventListener('afterprint', function () {
    document.documentElement.classList.remove('impression');
    var en = document.getElementById('enseignant'), co = document.getElementById('consigne');
    if (en && co && co.nextElementSibling === en) co.parentNode.insertBefore(en, co);
  });
})();
</script>"""

# Sur un téléphone, l'aperçu a les marges d'un écran de Pronote (et non plus 100 px de cadres autour du texte) :
# on y voit ce que l'élève verra (quiz écrits depuis le 8/12 seulement).
CSS_TELEPHONE = ('@media (max-width: 420px){main{padding:8px}section.q{padding:8px 8px}.pronote{padding:2px 4px}'
                 'ol.opts{padding-left:1.4em}}')

CSS_CORRIGE = '\n.ins{white-space:nowrap}'   # voir retour_html (T468)

TYPES = {'qcu': 'QCU, une seule réponse', 'qcm': 'Choix multiple', 'appariement': 'Appariement',
         'numerique': 'Réponse numérique', 'reponse_courte': 'Réponse courte', 'trous': 'Texte à trous'}


def options_dans_l_ordre(q, lettre):
    """Les options dans l'ordre exact du fichier XML."""
    return C.ordonner_options(q, lettre) if q.get('type', 'qcu') == 'qcu' else q['options']


def texte_option(o, quiz):
    """Le texte d'une option dans un aperçu : son texte, ou son dessin si les dessins sont les options."""
    if o.get('spec') and DS.dessins_en_options(quiz):
        return DS.svg_option(o['spec'])[0]
    return html.escape(C.texte_brut(o['texte']))


def bloc_eleve(q, lettre, quiz=None):
    e = html.escape
    t = q.get('type', 'qcu')
    b = []
    if t in ('qcu', 'qcm'):
        b.append('<ol class="opts" type="A">')
        b += [f'<li>{texte_option(o, quiz)}</li>' for o in options_dans_l_ordre(q, lettre)]
        b.append('</ol>')
    elif t == 'appariement':
        # Pronote propose, pour chaque élément, une liste des réponses : on les montre triées, sans les relier.
        droites = sorted({d for _, d in q['paires']}, key=lambda s: C.texte_brut(s).lower())
        b.append('<table><tr><th>Élément</th><th>Réponse à choisir</th></tr>' +
                 ''.join(f'<tr><td>{e(g)}</td><td><span class="trou vide">&#160;&#160;&#160;&#160;&#160;&#160;</span></td></tr>' for g, _ in paires_melangees(q))
                 + '</table>')
        b.append('<p>Réponses proposées :</p><ul class="choix">' + ''.join(f'<li>{e(d)}</li>' for d in droites) + '</ul>')
    elif t in ('numerique', 'reponse_courte'):
        b.append('<p>Réponse : <span class="trou vide" aria-label="champ à remplir">&#160;&#160;&#160;&#160;&#160;&#160;&#160;&#160;</span></p>')
    return b


ORDINAUX = ['première', 'deuxième', 'troisième', 'quatrième', 'cinquième', 'sixième', 'septième', 'huitième']


# T468 (Critique T385, S1) : dans le corrigé, un calcul court (« 29 + 1 ? ») et un signe de ponctuation double ne se
# coupent pas en fin de ligne. Seul l'affichage change (white-space) : le texte reste celui du fichier, au caractère près.
OPERATEURS = {'+', '×', '−', '-', '*', '/', '//', '%', '**', '=', '==', '!=', '<', '<=', '>', '>='}
RELATIONS = {'=', '==', '!=', '<', '<=', '>', '>='}
INSECABLE_MAX = 22   # caractères : au-delà (320 px), on coupe avant une relation, puis avant un « + »


def retour_html(t):
    mots = C.texte_brut(t).split(' ')
    groupes = [[mots[0]]]
    for a, m in zip(mots, mots[1:]):
        if a in OPERATEURS or m in OPERATEURS or a.endswith('«') or re.match('[?:;!»]', m):
            groupes[-1].append(m)
        else:
            groupes.append([m])

    def couper(g, signes):
        parts = [[]]
        for m in g:
            if m in signes and parts[-1]:
                parts.append([])
            parts[-1].append(m)
        return parts
    sortie = []
    for g in groupes:
        for signes in (set(), RELATIONS, OPERATEURS - {'×', '*', '**'}):
            parts = [x for y in ([g] if not signes else parts)
                     for x in (couper(y, signes) if len(' '.join(y)) > INSECABLE_MAX else [y])]
        sortie += parts
    return ' '.join(f'<span class="ins">{html.escape(" ".join(g))}</span>' if len(g) > 1 else html.escape(g[0])
                    for g in sortie)


def bloc_corrige(q, lettre, quiz=None):
    e = html.escape
    t = q.get('type', 'qcu')
    b = []
    if t in ('qcu', 'qcm'):
        opts = options_dans_l_ordre(q, lettre)
        bonnes = ['ABCDEFGHIJKL'[i] for i, o in enumerate(opts) if o.get('juste')]
        b.append(f'<p class="reponse"><span class="etiquette">{"Bonne réponse" if len(bonnes) == 1 else "Bonnes réponses"} :</span> {", ".join(bonnes)}</p>')
        if quiz and quiz.get('reglages'):
            # T293 : Pronote peut numéroter les options de 1 à 4 ; le rang de l'option reste vrai dans les deux cas
            rangs = [ORDINAUX['ABCDEFGHIJKL'.index(x)] for x in bonnes]
            nums = [str('ABCDEFGHIJKL'.index(x) + 1) for x in bonnes]
            et = lambda l: l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' et ' + l[-1]
            b.append(f'<p class="fb">{et(bonnes)} : {et(["la " + r for r in rangs])} option{"s" if len(rangs) > 1 else ""} '
                     f'dans l\'ordre du fichier ({"numéro " if len(nums) == 1 else "numéros "}{et(nums)} si Pronote numérote '
                     f'les options de 1 à {len(opts)}).</p>')
        b.append('<ol class="opts" type="A">')
        for o in opts:
            if o.get('juste'):
                # choix multiple : l'erreur de qui ne coche pas cette bonne case (T291, R3 : clé des statistiques)
                oubli = (f'<span class="fb">Erreur visée, si la case n\'est pas cochée : {retour_html(o["erreur_si_non_coche"])}</span>'
                         if o.get('erreur_si_non_coche') else '')
                b.append(f'<li class="bonne"><span class="etiquette">Bonne réponse : </span>{texte_option(o, quiz)}{oubli}'
                         f'<span class="fb">Retour : {retour_html(o["feedback"])}</span></li>')
            else:
                vise = f'<span class="fb">Erreur visée : {retour_html(o["erreur"])}</span>' if o.get('erreur') else ''
                b.append(f'<li><span class="etiquette-faux">Distracteur : </span>{texte_option(o, quiz)}{vise}'
                         f'<span class="fb">Retour : {retour_html(o["feedback"])}</span></li>')
        b.append('</ol>')
    elif t == 'appariement':
        b.append('<table><tr><th>Élément</th><th>Association attendue</th></tr>' +
                 ''.join(f'<tr><td>{e(g)}</td><td>{e(d)}</td></tr>' for g, d in paires_melangees(q)) + '</table>')
    elif t == 'numerique':
        b.append(f'<p class="reponse"><span class="etiquette">Réponse attendue :</span> {e(str(q["reponse"]))} (tolérance {q.get("tolerance", 0)})</p>')
    elif t == 'reponse_courte':
        b.append(f'<p class="reponse"><span class="etiquette">Réponses acceptées :</span> {e(" ; ".join(q["reponses"]))}'
                 f' ({"casse respectée" if q.get("casse") else "majuscules indifférentes"})</p>')
    elif t == 'trous':
        b.append('<p class="reponse"><span class="etiquette">Réponses attendues :</span> écrites dans les trous ci-dessus.</p>')
    if t == 'appariement' and q.get('feedback') and quiz and quiz.get('reglages') and not reglage(quiz, 'retours_association'):
        b.append(f'<p class="fb">Explication (pour l\'enseignant·e, non envoyée) : {retour_html(q["feedback"])}</p>')
    elif t not in ('qcu', 'qcm') and q.get('feedback'):
        b.append(f'<p class="fb">Retour : {retour_html(q["feedback"])}</p>')
    if q.get('valeurs_fausses') and quiz and quiz.get('reglages') and not reglage(quiz, 'retours_par_valeur'):
        b.append('<p class="fb"><strong>Retours des valeurs fausses : écrits, non envoyés dans le fichier.</strong></p>')
    if q.get('valeurs_fausses'):
        b.append('<ul>' + ''.join(f'<li><span class="etiquette-faux">Réponse fausse {e(str(v["valeur"]))} : </span>'
                                  f'<span class="fb">Retour : {retour_html(v["feedback"])}</span></li>'
                                  for v in q['valeurs_fausses']) + '</ul>')
    if q.get('feedback_autre'):
        b.append(f'<p class="fb">Retour : toute autre réponse : {retour_html(q["feedback_autre"])}</p>')
    if q.get('retours') and quiz and quiz.get('reglages') and not reglage(quiz, 'retours_association'):
        b.append('<p class="fb"><strong>Retours écrits, non envoyés dans le fichier</strong> (pas essayés à ce jour dans '
                 'Pronote) : dans Pronote, cette question n\'a aucun retour.</p>')
    for cle, lib in (('juste', 'tout juste'), ('partiel', 'en partie juste'), ('faux', 'tout faux')):
        if q.get('retours', {}).get(cle):
            b.append(f'<p class="fb">Retour : {lib} : {retour_html(q["retours"][cle])}</p>')
    if q.get('retours_trous') and quiz and quiz.get('reglages') and not reglage(quiz, 'retours_par_choix'):
        b.append('<p class="fb"><strong>Retours des choix : écrits, non envoyés dans le fichier.</strong></p>')
    for n, r in enumerate(q.get('retours_trous', []), 1):
        b.append(f'<p class="fb">Liste {n} :</p><ul>' + ''.join(
            f'<li><code>{e(k)}</code><span class="fb">Retour : {retour_html(v)}</span></li>' for k, v in r.items()) + '</ul>')
    return b


def apercu_html(quiz, positions, corrige=False):
    e = html.escape
    it = iter(positions)
    corps = []
    for i, q in enumerate(quiz['questions'], 1):
        t = q.get('type', 'qcu')
        lettre = next(it) if C.est_qcu(q) else None
        mode = 'corrige' if corrige else 'eleve'
        tete = i == 1 and bool(quiz.get('ouverture')) and reglage(quiz, 'ouverture_forme') == 'question1'
        texte = (texte_question(q, pour_apercu=mode, quiz=quiz, lettre=lettre, ouverture=tete)
                 if DS.a_des_dessins(quiz) or tete else texte_question(q, pour_apercu=mode))
        bloc = [f'<section class="q" id="{e(q["id"])}"><h2>{i}. {e(q["nom"])}</h2>',
                f'<p class="type">{e(TYPES[t])}</p>',
                '<div class="pronote">' + texte + '</div>']
        bloc += bloc_corrige(q, lettre, quiz) if corrige else bloc_eleve(q, lettre, quiz)
        bloc.append('</section>')
        corps.append('\n'.join(bloc))
    ident = e(quiz['id'])
    if quiz.get('ouverture'):
        if corrige:
            corps.insert(0, '<section class="q" id="consigne"><h2>Consigne du devoir, à coller dans Pronote</h2>'
                         f'<div class="pronote">{ecran_ouverture(quiz)}</div><p class="meta">Si les questions sont '
                         'mélangées dans Pronote, seule cette consigne reste en premier.</p></section>')
    if corrige and quiz.get('enseignant'):
        corps.insert(0, '<section class="q" id="enseignant"><h2>Pour l\'enseignant·e</h2>'
                     f'{bloc_enseignant(quiz)}</section>')
    if corrige:
        titre = f'Corrigé enseignant·e : {quiz["titre"]}'
        tete = (f'<p class="avertissement"><strong>Corrigé enseignant·e.</strong> Cette page donne les bonnes réponses et tous les retours. '
                f'Elle sert à relire le quizz ; elle ne se donne pas aux élèves. L\'aperçu sans réponses : <a href="{ident}.html">{ident}.html</a>.</p>')
        robots = '<meta name="robots" content="noindex">\n'
    else:
        titre = quiz['titre']
        tete = ('<p class="meta">Les questions et les options telles que l\'élève les voit, dans l\'ordre du fichier, '
                'sans les réponses ni les retours.</p>')
        robots = ''
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{e(titre)}</title>
<style>{CSS}{CSS_TELEPHONE if quiz.get('reglages') else ''}{CSS_CORRIGE + CSS_IMPRESSION if corrige else ''}</style>
</head>
<body>
<main>
<p class="meta">{"Corrigé" if corrige else "Aperçu"} d'un QCM Pronote · {e(NIVEAUX[quiz['niveau']])}</p>
<h1>{e(titre)}</h1>
<p class="meta">{len(quiz['questions'])} questions · fichier à importer dans Pronote : <a href="{ident}.xml">{ident}.xml</a></p>
{tete}
{''.join(corps)}
<footer>Babash - NSI Tani Malandi · CC BY-SA 4.0{" · conçu avec l'aide de l'IA" if reglage(quiz, 'pied_ia') else ""} · <a href="{DEPOT}">Code source sur GitHub</a></footer>
</main>
{PAGINER if corrige else ''}</body>
</html>
"""


# ---------------------------------------------------------------- livrables
def note_cadrage(quiz):
    from collections import Counter
    themes = Counter(re.match(r'\[([^\]]+)\]', q['nom']).group(1) for q in quiz['questions'])
    types = Counter(q.get('type', 'qcu') for q in quiz['questions'])
    lignes = [f'# Note de cadrage : {quiz["titre"]}', '',
              f'Validée par délégation de l\'enseignant (chef d\'orchestre, 20/11/2026). Fichier : `qcm/{quiz["niveau"]}/{quiz["id"]}.xml`.', '',
              '| Champ | Contenu |', '|---|---|',
              f'| Niveau | {quiz["niveau_affiche"]} : {quiz.get("justification_niveau", "")} |',
              f'| Programme (BO 2019) | {"<br>".join(quiz["programme"])} |',
              f'| Notions du référentiel | {", ".join("`" + n + "`" for n in quiz["notions"])} |',
              f'| Questions | {len(quiz["questions"])} : ' + ', '.join(f'{v} {k}' for k, v in types.items()) + ' |',
              f'| Contexte | {quiz.get("contexte", "")} |',
              f'| Sources | {"<br>".join(quiz["sources"])} |', '',
              '## Objectifs', ''] + [f'- {o}' for o in quiz['objectifs']] + ['', '## Répartition et progression', '']
    lignes += [f'- {k} : {v} question(s)' for k, v in themes.items()]
    if quiz.get('progression'):
        lignes += ['', quiz['progression']]
    lignes += ['', '## Les questions', '', '| # | Nom | Type | Origine |', '|---|---|---|---|']
    for i, q in enumerate(quiz['questions'], 1):
        lignes.append(f'| {i} | {q["nom"].replace("|", "/")} | {q.get("type", "qcu")} | {q.get("origine", "nouvelle")} |')
    return '\n'.join(lignes) + '\n'


def avant_apres(quiz):
    l = [f'## {quiz["titre"]} (`qcm/{quiz["niveau"]}/{quiz["id"]}.xml`)', '']
    l.append('Sources : ' + ' ; '.join(quiz['sources']) + '.')
    l.append('')
    fonds = [q for q in quiz['questions'] if q.get('fond')]
    l.append(f'### Corrections de fond ({len(fonds)})')
    l.append('')
    if fonds:
        l += ['| Question | Origine | Avant | Après | Raison |', '|---|---|---|---|---|']
        for q in fonds:
            for f in (q['fond'] if isinstance(q['fond'], list) else [q['fond']]):
                l.append(f'| {q["nom"].replace("|", "/")} | {q.get("origine", "")} | {f["avant"].replace("|", "/")} | {f["apres"].replace("|", "/")} | {f["raison"].replace("|", "/")} |')
    else:
        l.append('Aucune.')
    l += ['', '### Changements de forme', ''] + [f'- {x}' for x in quiz.get('forme', [])]
    l += ['', '### Questions retirées ou déplacées', '']
    if quiz.get('retirees'):
        l += ['| Origine | Raison |', '|---|---|'] + [f'| {r["origine"]} | {r["raison"]} |' for r in quiz['retirees']]
    else:
        l.append('Aucune.')
    return '\n'.join(l) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--livrables')
    ap.add_argument('--dessins', action='store_true', help='rend les PNG des arbres qui manquent ou ont changé')
    a = ap.parse_args()
    tous = C.lire_sources()
    for quiz in tous:
        assert quiz['niveau'] == quiz['_niveau_dossier'], quiz['id']
        quiz['niveau_affiche'] = NIVEAUX[quiz['niveau']]
        pos = positions_du_quiz(quiz)
        if DS.a_des_dessins(quiz):
            if a.dessins:
                rendus = DS.rendre(quiz, pos)
                print(f'{quiz["id"]} : {len(rendus)} dessin(s) rendu(s)')
            manque = DS.problemes(quiz, pos)
            if manque:
                sys.exit(f'{quiz["id"]} : dessins à refaire ({"; ".join(manque[:3])}…) : lancer avec --dessins')
        d = os.path.join(C.RACINE_QCM, quiz['niveau'])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, quiz['id'] + '.xml'), 'w', encoding='utf-8') as f:
            f.write(construire_xml(quiz, pos))
        with open(os.path.join(d, quiz['id'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(apercu_html(quiz, pos))
        with open(os.path.join(d, quiz['id'] + '-corrige.html'), 'w', encoding='utf-8') as f:
            f.write(apercu_html(quiz, pos, corrige=True))
        print(f'{quiz["niveau"]}/{quiz["id"]} : {len(quiz["questions"])} questions, positions {pos}')
    if a.livrables:
        os.makedirs(a.livrables, exist_ok=True)
        for quiz in tous:
            with open(os.path.join(a.livrables, f'cadrage-{quiz["id"]}.md'), 'w', encoding='utf-8') as f:
                f.write(note_cadrage(quiz))
        with open(os.path.join(a.livrables, 'avant-apres-qcm.md'), 'w', encoding='utf-8') as f:
            f.write('# Avant/après des QCM Pronote révisés (T111)\n\nAtelier des quiz. Généré par `qcm/outils/construire_qcm.py --livrables`. '
                    'Les corrections de fond ont été validées en bloc par délégation de l\'enseignant (20/11/2026).\n\n')
            for quiz in tous:
                f.write(avant_apres(quiz) + '\n')


if __name__ == '__main__':
    main()
