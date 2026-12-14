#!/usr/bin/env python3
"""Vérifie les QCM Pronote : sources JSON, XML produits, exécution du code, doublons.

Usage (depuis la racine du dépôt) :
  python3 -I qcm/outils/verifier_qcm.py            # tous les quiz
  python3 -I qcm/outils/verifier_qcm.py --sans-execution

Contrôles :
  - XML bien formé, catégorie Pronote, balises obligatoires de chaque type
    (name, questiontext format="html" en CDATA, externallink, usecase, defaultgrade, single,
    shuffleanswers, answer + feedback) ; XML à jour par rapport à la source ;
  - QCU : 4 options, une seule juste (100), options toutes différentes, aucun gras ;
  - un feedback d'au moins 40 caractères pour chaque option, au tutoiement, sans formule sèche ;
  - objectif affiché au début, nom « [Thème] … » ;
  - position de la bonne réponse : équilibrée (A à D), sans série de 3, sans période ;
    la bonne réponse n'est nettement la plus longue que dans 40 % des QCU au plus (erreur), et pas la
    plus longue dans plus de 40 % des QCU (avertissement) ;
  - impression : une règle @media print fait passer le code et les consoles à la ligne, avec un retrait
    pour la suite (contrôle des pages en PDF A4 : outil coupe_impression.py du Gardien, avec Playwright) ;
  - aperçus : l'aperçu élève (<id>.html) ne marque jamais la bonne réponse, ne montre aucun retour et garde
    l'ordre du XML ; le corrigé (<id>-corrige.html) écrit « Bonne réponse : X » pour chaque QCU ;
  - coloration : tout bloc de code est coloré, chaque couleur a un contraste ≥ 7:1 sur son fond, et la
    coloration se lit aussi en noir et blanc (gras, souligné, italique) ;
  - exécution : chaque vérification Python (python3 -I) et SQL (SQLite en mémoire) donne le résultat annoncé ;
  - consoles : tout message d'erreur est coloré, son type en gras ; une console SQL affiche le vrai message de SQLite ;
  - ordre : les listes déroulantes d'un texte à trous ne placent pas la bonne réponse selon le numéro du trou,
    et un appariement ne range pas ses paires dans l'ordre de la solution ;
  - le nom et l'objectif d'une question ne contiennent pas un mot de la seule bonne option (avertissement) ;
  - caractères invisibles ou de contrôle refusés ;
  - doublons : deux questions (énoncé + code) identiques (erreur) ou presque (à relire), dans un quiz ou entre deux quiz ;
  - (T282, pour les quiz qui en ont) écran d'ouverture : type description, en premier, 60 mots au plus ;
    bloc enseignant·e : <info> et <idnumber> dans la catégorie ; mots-clés <tags> sur chaque question ;
  - dessins : SVG et PNG à jour, chaque image jointe a son <file>, un texte de remplacement, une largeur de 340 px
    au plus ; contrastes du dessin (encre, accent, étiquette) à 7:1 au moins sur le blanc ; pour un QCU à dessins,
    l'option juste « Arbre k », la lettre juste et l'image étiquetée « Arbre k » désignent le même arbre ;
  - retours des valeurs fausses (nombre, réponse courte) : 40 caractères au moins, au tutoiement ;
  - script de calcul du quiz (sources/<niveau>/<id>-calculs.py), s'il existe : exécuté ; il recalcule chaque
    bonne réponse, vérifie que chaque option fausse est fausse, et compare à la source.
Code de sortie 1 en cas d'erreur.

Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import argparse
import html
import difflib
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcm_commun as C  # noqa: E402
import construire_qcm as B  # noqa: E402
import qcm_dessins as DS  # noqa: E402

ERREURS = []
AVERTISSEMENTS = []
SECHES = re.compile(r'^\s*(Faux|Absurde|Grosse erreur|Erreur grave|Incorrect|Inapproprié|Mauvaise pratique)\b', re.I)
VOUS = re.compile(r'\b(vous|votre|vos)\b', re.I)


VIDES = set("le la les l de des du d un une et à a en au aux ou est pas par sur ne n se s ce c qui que qu y il "
            "elle on son sa ses pour dans avec ils mais si plus sans tout tous être avoir".split())


def mots(t):
    t = t.lower().replace(chr(0x2019), "'")
    return {m for m in re.findall(r"==|!=|<=|>=|[0-9a-zà-öø-ÿ_²³ⁿ]+", t) if m not in VIDES}


def indices_de_reponse(q):
    """Les mots de la seule bonne option (absents des distracteurs et de l'énoncé) que le nom ou
    l'objectif affiché contient : ils donneraient la réponse avant la question."""
    if q.get('type', 'qcu') != 'qcu' or not any(o.get('juste') for o in q.get('options', [])):
        return set()
    juste = [o for o in q['options'] if o.get('juste')][0]
    autres = set().union(*(mots(o['texte']) for o in q['options'] if not o.get('juste')))
    contexte = mots(' '.join(q.get('enonce', []) + q.get('question', []) + q.get('code', []) + q.get('console', [])))
    # le nom entier, thème entre crochets compris : « [Super-utilisateur] … » compte aussi
    return (mots(juste['texte']) - autres - contexte) & (mots(q.get('nom', '')) | mots(q.get('objectif', '')))


def err(quiz, q, msg):
    ERREURS.append(f'{quiz}{" " + q if q else ""} : {msg}')


def avert(quiz, q, msg):
    AVERTISSEMENTS.append(f'{quiz}{" " + q if q else ""} : {msg}')


def caracteres(quiz, chemin):
    with open(chemin, encoding='utf-8') as f:
        t = f.read()
    for i, c in enumerate(t):
        if c in '\n\t':
            continue
        if unicodedata.category(c) in ('Cc', 'Cf', 'Zl', 'Zp') or c == chr(0xAD):
            err(quiz, None, f'caractère invisible U+{ord(c):04X} dans {os.path.basename(chemin)} (position {i})')
    if chr(92) + 'u' in t:
        err(quiz, None, f'séquence « barre oblique inverse + u » dans {os.path.basename(chemin)}')


# ---------------------------------------------------------------- exécution
def executer_python(code):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'extrait.py')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(code)
        r = subprocess.run([sys.executable, '-I', p], capture_output=True, text=True, timeout=10, cwd=d)
    derniere = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ''
    return r.stdout.rstrip('\n'), derniere


def base_sql(quiz, q):
    c = sqlite3.connect(':memory:', isolation_level=None)
    if q.get('cles_etrangeres') or quiz.get('cles_etrangeres'):
        c.execute('PRAGMA foreign_keys = ON')
    c.executescript('\n'.join(quiz.get('schema_sql', []) + q.get('schema_sql', [])))
    return c


def verifier_execution(quiz, q):
    qid = q['id']
    v = q.get('verifications', [])
    if (q.get('code') or q.get('type') == 'trous') and not v and not q.get('note_verification'):
        err(quiz['id'], qid, 'du code sans vérification ni note_verification')
    for k, ver in enumerate(v, 1):
        lab = f'vérification {k}' + (f' ({ver["option"]})' if ver.get('option') else '')
        if 'sql' in ver:
            c = base_sql(quiz, q)
            try:
                for avant in ver.get('avant', []):
                    c.execute(avant)
                cur = c.execute(ver['sql'])
                res = [list(r) for r in cur.fetchall()]
                if 'apres' in ver:
                    res = [list(r) for r in c.execute(ver['apres']).fetchall()]
                if 'erreur_sql' in ver:
                    err(quiz['id'], qid, f'{lab} : erreur SQL attendue « {ver["erreur_sql"]} », obtenu {res}')
                elif 'resultat' in ver and res != ver['resultat']:
                    err(quiz['id'], qid, f'{lab} : attendu {ver["resultat"]}, obtenu {res}')
                elif 'different_de' in ver:
                    autre = [list(r) for r in base_sql(quiz, q).execute(ver['different_de']).fetchall()]
                    if autre == res:
                        err(quiz['id'], qid, f'{lab} : les deux requêtes donnent le même résultat {res}')
            except sqlite3.Error as e:
                if 'erreur_sql' not in ver or ver['erreur_sql'] not in str(e):
                    err(quiz['id'], qid, f'{lab} : erreur SQL inattendue : {e}')
            continue
        lignes = list(quiz.get('prelude_python', []))
        if ver.get('reprendre_code', True) and q.get('code') and q.get('langage', 'python') == 'python':
            lignes += q['code']
        lignes += ver.get('code', [])
        code = '\n'.join(lignes) + '\n'
        sortie, derniere = executer_python(code)
        if 'message' in ver:
            if derniere != ver['message']:
                err(quiz['id'], qid, f'{lab} : message attendu « {ver["message"]} », obtenu « {derniere} »')
        elif 'erreur' in ver:
            if not derniere.startswith(ver['erreur']):
                err(quiz['id'], qid, f'{lab} : erreur attendue {ver["erreur"]}, obtenu « {derniere or sortie} »')
        else:
            if derniere:
                err(quiz['id'], qid, f'{lab} : erreur inattendue « {derniere} »')
            elif sortie != ver.get('sortie', ''):
                err(quiz['id'], qid, f'{lab} : sortie attendue {ver.get("sortie")!r}, obtenue {sortie!r}')


# ---------------------------------------------------------------- source
def verifier_source(quiz, executer):
    for champ in ('id', 'titre', 'niveau', 'programme', 'notions', 'objectifs', 'sources', 'questions'):
        if champ not in quiz:
            err(quiz.get('id', '?'), None, f'champ « {champ} » absent')
    if quiz.get('auteur') != 'Babash - NSI Tani Malandi':
        err(quiz['id'], None, 'auteur absent ou différent de « Babash - NSI Tani Malandi »')
    ids = [q['id'] for q in quiz['questions']]
    if len(set(ids)) != len(ids):
        err(quiz['id'], None, 'identifiants de question en double')
    n = len(quiz['questions'])
    if not 15 <= n <= 21:
        avert(quiz['id'], None, f'{n} questions (15 à 20 visées)')
    longues = 0
    nb_qcu = 0
    plus_longues = 0
    for q in quiz['questions']:
        qid = q['id']
        t = q.get('type', 'qcu')
        if not re.match(r'^\[[^\]]+\] \S', q.get('nom', '')):
            err(quiz['id'], qid, 'nom absent ou pas au format « [Thème] … »')
        if len(q.get('objectif', '')) < 15:
            err(quiz['id'], qid, 'objectif absent ou trop court')
        indices = indices_de_reponse(q)
        if indices:
            avert(quiz['id'], qid, f'le nom ou l\'objectif contient un mot de la seule bonne option : {", ".join(sorted(indices))}')
        for ligne in q.get('console', []):
            if ' error' in ligne.lower() or 'Error' in ligne:
                if not C.RE_ERREUR.match(ligne):
                    err(quiz['id'], qid, f'console : message d\'erreur non reconnu, donc non coloré : « {ligne} »')
        if q.get('console') and q.get('langage') == 'sql' and executer:
            try:
                base_sql(quiz, q).execute(' '.join(q['code']))
                err(quiz['id'], qid, 'console SQL : la requête ne provoque aucune erreur')
            except sqlite3.Error as e:
                if not q['console'][-1].endswith(str(e)):
                    err(quiz['id'], qid, f'console SQL : SQLite répond « {e} », la console affiche « {q["console"][-1]} »')
        textes = ' '.join(q.get('enonce', []) + q.get('question', []))
        if VOUS.search(textes):
            err(quiz['id'], qid, 'énoncé au vouvoiement (forme impersonnelle attendue)')
        if t in ('qcu', 'qcm'):
            opts = q['options']
            justes = [o for o in opts if o.get('juste')]
            if t == 'qcu':
                nb_qcu += 1
                if len(opts) != 4:
                    err(quiz['id'], qid, f'{len(opts)} options (4 attendues)')
                if len(justes) != 1:
                    err(quiz['id'], qid, f'{len(justes)} réponses justes (1 attendue)')
                if justes:
                    L = sorted((len(C.texte_brut(o['texte'])), bool(o.get('juste'))) for o in opts)
                    if L[-1][1] and L[-1][0] > 1.25 * L[-2][0] and L[-1][0] - L[-2][0] > 8:
                        longues += 1
                    if L[-1][1] and L[-1][0] > L[-2][0]:
                        plus_longues += 1
            elif len(justes) < 2:
                err(quiz['id'], qid, 'choix multiple avec moins de 2 réponses justes (faire un QCU)')
            vus = [re.sub(r'\s+', ' ', C.texte_brut(o['texte']).strip()) for o in opts]
            if len(set(vus)) != len(vus):
                err(quiz['id'], qid, 'options identiques')
            for i, o in enumerate(opts):
                fb = C.texte_brut(o.get('feedback', ''))
                if len(fb) < 40:
                    err(quiz['id'], qid, f'option {i + 1} : feedback absent ou de moins de 40 caractères')
                if VOUS.search(fb):
                    err(quiz['id'], qid, f'option {i + 1} : feedback au vouvoiement')
                if SECHES.search(fb):
                    err(quiz['id'], qid, f'option {i + 1} : feedback qui commence sèchement')
                if '**' in o['texte']:
                    err(quiz['id'], qid, f'option {i + 1} : gras dans une option')
        elif t == 'appariement':
            if len(q.get('paires', [])) < 3:
                err(quiz['id'], qid, 'appariement de moins de 3 paires')
            if len(q.get('feedback', '')) < 40:
                err(quiz['id'], qid, 'explication absente ou trop courte')
        elif t in ('numerique', 'reponse_courte', 'trous'):
            if len(q.get('feedback', '')) < 40:
                err(quiz['id'], qid, 'feedback absent ou trop court')
            if VOUS.search(q.get('feedback', '')):
                err(quiz['id'], qid, 'feedback au vouvoiement')
            for v in q.get('valeurs_fausses', []) + ([{'valeur': '*', 'feedback': q['feedback_autre']}]
                                                      if q.get('feedback_autre') else []):
                fb = C.texte_brut(v['feedback'])
                if len(fb) < 40 or VOUS.search(fb) or SECHES.search(fb):
                    err(quiz['id'], qid, f'retour de la valeur fausse {v["valeur"]} : moins de 40 caractères, vouvoiement ou formule sèche')
                bonnes = [str(q.get('reponse', ''))] + [r.strip('\'"').lower() for r in q.get('reponses', [])]
                if str(v['valeur']).lower() in bonnes:
                    err(quiz['id'], qid, f'la valeur fausse {v["valeur"]} est aussi une bonne réponse')
            if t == 'reponse_courte':
                if not q.get('reponses'):
                    err(quiz['id'], qid, 'aucune réponse acceptée')
                if any(len(r.split()) > 3 and not re.fullmatch(r'[0-9A-Fa-f ]+', r) for r in q['reponses']):
                    err(quiz['id'], qid, 'réponse courte de plus de 3 mots')
            if t == 'trous' and not any('[[' in l for l in q.get('lignes', [])):
                err(quiz['id'], qid, 'texte à trous sans trou')
        else:
            err(quiz['id'], qid, f'type inconnu « {t} »')
        if executer:
            verifier_execution(quiz, q)
    if nb_qcu and longues / nb_qcu > 0.4:
        err(quiz['id'], None, f'la bonne réponse est nettement la plus longue dans {longues}/{nb_qcu} QCU (40 % au plus)')
    elif longues:
        avert(quiz['id'], None, f'bonne réponse nettement la plus longue dans {longues}/{nb_qcu} QCU')
    if nb_qcu and plus_longues / nb_qcu > 0.4:
        avert(quiz['id'], None, f'bonne réponse la plus longue dans plus de 40 % des questions ({plus_longues}/{nb_qcu} QCU)')


# ---------------------------------------------------------------- XML
def verifier_xml(quiz, chemin):
    with open(chemin, encoding='utf-8') as f:
        brut = f.read()
    try:
        racine = ET.fromstring(brut)
    except ET.ParseError as e:
        err(quiz['id'], None, f'XML mal formé : {e}')
        return
    pos = B.positions_du_quiz(quiz)
    attendu = B.construire_xml(quiz, pos)
    if brut != attendu:
        err(quiz['id'], None, 'XML pas à jour : relancer construire_qcm.py')
    qs = racine.findall('question')
    if not qs or qs[0].get('type') != 'category' or '<infos><name>' not in (qs[0].findtext('category/text') or ''):
        err(quiz['id'], None, 'catégorie Pronote (infos, name, niveau, matiere) absente')
    if quiz.get('enseignant') and B.reglage(quiz, 'enseignant_forme') == 'info' and (
            qs[0].find('info') is None or qs[0].find('idnumber') is None):
        err(quiz['id'], None, 'catégorie sans <info> (bloc enseignant·e) ou sans <idnumber>')
    if quiz.get('enseignant') and 'Pour l\'enseignant' not in brut[:3000]:
        err(quiz['id'], None, 'bloc enseignant·e absent du commentaire en tête du fichier')
    if quiz.get('ouverture'):
        for court, plafond in ((False, 60), (True, 40)):
            n = len([m for m in ' '.join(B.phrases_ouverture(quiz, court)).split() if re.search(r'\w', m)])
            if n > plafond:
                err(quiz['id'], None, f'texte d\'ouverture {"court " if court else ""}de {n} mots ({plafond} au plus)')
    verifier_balises(quiz, racine, chemin)
    qs = qs[1:]
    verifier_ouverture_q1(quiz, qs)
    verifier_bloc_enseignant(quiz, brut, qs)
    if quiz.get('ouverture') and B.reglage(quiz, 'ouverture_forme') == 'description':
        if not qs or qs[0].get('type') != 'description':
            err(quiz['id'], None, 'écran d\'ouverture (question description) absent ou pas en premier')
        else:
            texte = re.sub(r'<[^>]+>', ' ', qs[0].findtext('questiontext/text') or '')
            n = len([m for m in texte.split() if re.search(r'\w', m)])
            if n > 60:
                err(quiz['id'], None, f'écran d\'ouverture de {n} mots (60 au plus)')
            qs = qs[1:]
    if quiz.get('mots_cles') and B.reglage(quiz, 'mots_cles_tags'):
        for q in qs:
            if q.find('tags') is None:
                err(quiz['id'], None, f'question « {q.findtext("name/text")} » sans mots-clés <tags>')
    if DS.a_des_dessins(quiz):
        verifier_dessins(quiz, racine, qs)
    if len(qs) != len(quiz['questions']):
        err(quiz['id'], None, 'nombre de questions différent de la source')
    lettres = ''
    for q, src in zip(qs, quiz['questions']):
        qid = src['id']
        t = q.get('type')
        for tag in ('name/text', 'questiontext', 'externallink', 'usecase', 'defaultgrade'):
            if q.find(tag) is None:
                err(quiz['id'], qid, f'balise <{tag}> absente')
        if q.find('questiontext').get('format') != 'html':
            err(quiz['id'], qid, 'questiontext sans format="html"')
        qt = q.findtext('questiontext/text') or ''
        debut = qt.find('<hr>') + 4 if '<hr>' in qt[:1500] else 0   # après le texte d'ouverture de la question 1
        if 'Objectif :' not in qt[debut:debut + 400]:
            err(quiz['id'], qid, 'objectif non affiché au début')
        if (src.get('code') and C.FOND_CODE not in qt):
            err(quiz['id'], qid, 'bloc de code non coloré')
        if t == 'multichoice':
            for tag in ('single', 'shuffleanswers'):
                if q.find(tag) is None:
                    err(quiz['id'], qid, f'balise <{tag}> absente')
            ans = q.findall('answer')
            if any(a.find('feedback/text') is None for a in ans):
                err(quiz['id'], qid, 'réponse sans <feedback>')
            if q.findtext('single') == 'true':
                fr = [a.get('fraction') for a in ans]
                if fr.count('100') != 1 or any(x not in ('0', '100') for x in fr):
                    err(quiz['id'], qid, f'fractions {fr} (une à 100, les autres à 0)')
                else:
                    lettres += C.LETTRES[fr.index('100')]
            if any(re.search(r'<(b|strong)\b', a.findtext('text') or '') for a in ans):
                err(quiz['id'], qid, 'gras dans une option')
        elif t == 'shortanswer':
            if not q.findall('answer'):
                err(quiz['id'], qid, 'réponse courte sans réponse')
        elif t == 'numerical':
            if q.find('answer/tolerance') is None:
                err(quiz['id'], qid, 'réponse numérique sans tolérance')
        elif t == 'matching':
            if len(q.findall('subquestion')) < 3:
                err(quiz['id'], qid, 'appariement de moins de 3 paires')
            droites = [s.findtext('answer/text') for s in q.findall('subquestion')]
            if C.dans_l_ordre(droites):
                err(quiz['id'], qid, f'appariement dans l\'ordre de la solution : {droites}')
        elif t == 'cloze':
            if '{:' not in qt:
                err(quiz['id'], qid, 'texte à trous sans trou')
            pos = [[c.startswith('%100%') for c in m.split('~')].index(True)
                   for m in re.findall(r'\{:MULTICHOICE:([^}]*)\}', qt)]
            if C.motif_trous(pos):
                err(quiz['id'], qid, f'listes déroulantes : la bonne réponse suit le numéro du trou (places {pos})')
        for ligne in src.get('console', []):
            m = C.RE_ERREUR.match(ligne)
            if m and f'<strong>{C.echapper_code(m.group("type"))}</strong>' not in qt:
                err(quiz['id'], qid, f'console : message d\'erreur non coloré « {ligne} »')
    # positions
    if lettres:
        from collections import Counter
        c = Counter(lettres)
        n = len(lettres)
        bas, haut = n // 4 - (1 if n >= 8 else 0), -(-n // 4) + (1 if n >= 8 else 0)
        for L in C.LETTRES:
            if not bas <= c.get(L, 0) <= haut:
                err(quiz['id'], None, f'positions déséquilibrées : {lettres} ({dict(c)})')
                break
        series, periode = C.motif(lettres)
        if series:
            err(quiz['id'], None, f'série de la même lettre : {series} dans {lettres}')
        if periode:
            err(quiz['id'], None, f'motif périodique ({periode}) dans {lettres}')
    # contrastes
    fonds = {C.FOND_CODE: C.styles_de_couleur(brut) | {C.TEXTE_CODE},
             C.FOND_CONSOLE: {C.TEXTE_CONSOLE, C.ERREUR_CONSOLE}, C.FOND_CODE_EN_LIGNE: {C.TEXTE_CODE_EN_LIGNE}, '#ffffff': {C.TEXTE_OBJECTIF}}
    for fond, cols in fonds.items():
        for col in cols:
            r = C.contraste(col, fond)
            if r < C.SEUIL_CONTRASTE:
                err(quiz['id'], None, f'contraste {col} sur {fond} : {r:.2f}:1 ({C.SEUIL_CONTRASTE:.0f}:1 au moins)')
    for classe, forme in C.FORMES.items():
        if f'<span style="color: {C.COULEURS[classe]};">' in brut:
            err(quiz['id'], None, f'{classe} marqué par la couleur seule ({forme} attendu)')
    caracteres(quiz['id'], chemin)


def verifier_ouverture(quiz):
    """Règle de l'enseignant (8/12) pour tous les QCM Pronote : un texte d'ouverture adressé à l'élève, en tête de
    la question 1 (Pronote retire le type description), et le bloc pour l'enseignant·e (T313)."""
    if not quiz.get('ouverture'):
        err(quiz['id'], None, 'aucun texte d\'ouverture (champ « ouverture » de la source)')
    elif B.reglage(quiz, 'ouverture_forme') != 'question1':
        err(quiz['id'], None, 'ouverture hors de la question 1 : seule forme gardée par Pronote (essai 06)')
    if not quiz.get('enseignant'):
        err(quiz['id'], None, 'aucun bloc pour l\'enseignant·e (champ « enseignant » de la source)')
    if not quiz['titre'].startswith('QCM Pronote : '):
        err(quiz['id'], None, f'nom « {quiz["titre"]} » : pas de la forme « QCM Pronote : … »')


def verifier_ouverture_q1(quiz, qs):
    """T313 : l'ouverture est en tête de l'énoncé de la question 1, avant le filet, en 60 mots au plus
    (qs : les questions du fichier, sans la catégorie)."""
    if not (quiz.get('ouverture') and B.reglage(quiz, 'ouverture_forme') == 'question1'):
        return
    if not qs:
        err(quiz['id'], None, 'aucune question')
        return
    # T313 : l'ouverture est bien en tête de l'énoncé de la question 1, avant le filet, en 60 mots au plus
    texte = qs[0].findtext('questiontext/text') or ''
    debut = '<div style="font-family: Arial, Helvetica, sans-serif; font-size: 14px;">'
    if not texte.startswith(debut + B.ecran_ouverture(quiz, court=True) + '<hr>'):
        err(quiz['id'], None, 'question 1 : le texte d\'ouverture n\'est pas en tête de l\'énoncé, avant le filet')
    else:
        tete = re.sub(r'<[^>]+>', ' ', texte[:texte.find('<hr>')])
        n = len([m for m in tete.split() if re.search(r'\w', m)])
        if n > 40:   # T317 (D8) : 40 mots en tête de la question 1, 60 dans la consigne du devoir
            err(quiz['id'], None, f'question 1 : texte d\'ouverture de {n} mots (40 au plus)')
    consigne = ' '.join(B.phrases_ouverture(quiz))
    n = len([m for m in consigne.split() if re.search(r'\w', m)])
    if n > 60:
        err(quiz['id'], None, f'consigne du devoir de {n} mots (60 au plus)')


LIBELLES_TROUS = {('MULTICHOICE',): 'à listes', ('SHORTANSWER',): 'à compléter au clavier',
                  ('MULTICHOICE', 'SHORTANSWER'): 'à listes et à cases à taper'}


def verifier_bloc_enseignant(quiz, brut, qs):
    """T317 (Critique T314, B1, I2, I3) : le bloc pour l'enseignant·e se lit dans le fichier produit. Le libellé de
    chaque texte à trous vient des trous écrits dans le XML ({:MULTICHOICE:} : à listes ; {:SHORTANSWER:} : à
    compléter au clavier) ; les lignes du programme sont les intitulés du référentiel ; pas de « la difficulté
    monte », non vérifié, hors du modèle des arbres."""
    if not quiz.get('enseignant'):
        return
    m = re.search(r'<!--(.*?)-->', brut, re.S)
    commentaire = m.group(1) if m else ''
    from collections import Counter
    c = Counter()
    for q in qs:
        if q.get('type') == 'cloze':
            formes = tuple(sorted(set(re.findall(r'\{\d*:(MULTICHOICE|SHORTANSWER)[_A-Z]*:', q.findtext('questiontext/text') or ''))))
            c[formes] += 1
    for formes, n in c.items():
        libelle = LIBELLES_TROUS.get(formes)
        attendu = f'{n} {"textes" if n > 1 else "texte"} à trous {libelle}'
        if not libelle or not re.search(re.escape(attendu) + r'[,)]', commentaire):
            err(quiz['id'], None, f'bloc enseignant·e : « {attendu} » attendu (lu dans les trous du fichier)')
    if not c and 'à trous' in commentaire:
        err(quiz['id'], None, 'bloc enseignant·e : il annonce un texte à trous que le fichier n\'a pas')
    if B.reglage(quiz, 'bloc_t317'):
        if 'difficulté monte' in commentaire:
            err(quiz['id'], None, 'bloc enseignant·e : « la difficulté monte », non vérifié')
        for p in quiz['programme']:
            if C.intitule_programme(p.split(' : ', 1)[0]) not in commentaire:
                err(quiz['id'], None, f'bloc enseignant·e : intitulé du référentiel absent pour {p.split(" : ", 1)[0]}')


# Les balises que montrent les exports de Pronote (les 18 exports de l'enseignant, et l'export avec image cité sur
# le forum de WIMS) : toute autre balise peut faire rejeter le fichier en silence (essai du 8/12).
BALISES_PRONOTE = {'quiz', 'question', 'category', 'text', 'name', 'questiontext', 'externallink', 'usecase',
                   'defaultgrade', 'single', 'shuffleanswers', 'answer', 'feedback', 'tolerance', 'subquestion',
                   'image_base64', 'editeur'}
BALISES_REGLAGE = {'info': ('enseignant_forme', 'info'), 'idnumber': ('enseignant_forme', 'info'),
                   'tags': ('mots_cles_tags', True), 'tag': ('mots_cles_tags', True),
                   'file': ('forme_image', 'fichier'), 'correctfeedback': ('retours_association', True),
                   'partiallycorrectfeedback': ('retours_association', True),
                   'incorrectfeedback': ('retours_association', True)}


def verifier_balises(quiz, racine, chemin):
    """Seulement les balises de Pronote, sauf celles qu'un réglage du quiz demande (à essayer d'abord)."""
    inconnues = set()
    for el in racine.iter():
        if el.tag in BALISES_PRONOTE:
            continue
        cle, valeur = BALISES_REGLAGE.get(el.tag, (None, None))
        if cle and B.reglage(quiz, cle) == valeur:
            continue
        inconnues.add(el.tag)
    if inconnues:
        err(quiz['id'], None, f'balises inconnues des exports de Pronote : {sorted(inconnues)}')
    for q in racine.findall('question'):
        if q.get('type') == 'description' and B.reglage(quiz, 'ouverture_forme') != 'description':
            err(quiz['id'], None, 'question de type description : Pronote ne l\'exporte jamais (réglage à essayer)')
        if len(q.findall('image_base64')) > 1:
            err(quiz['id'], None, 'plus d\'une image dans une question')
        for im in q.findall('image_base64'):
            import base64
            import binascii
            donnees = (im.findtext('text') or '').strip()
            try:
                brut = base64.b64decode(re.sub(r'\s+', '', donnees), validate=True)
            except (binascii.Error, ValueError):
                err(quiz['id'], None, f'image de « {q.findtext("name/text")} » : base64 illisible')
                continue
            if brut[:8] != DS.SIGNATURE_PNG:
                err(quiz['id'], None, f'image de « {q.findtext("name/text")} » : ce n\'est pas un PNG')
            if any(len(l.strip()) > 76 for l in donnees.splitlines()):
                err(quiz['id'], None, f'image de « {q.findtext("name/text")} » : lignes de plus de 76 caractères')


def verifier_dessins(quiz, racine, qs):
    import dessiner_arbres_qcm as D
    pos = B.positions_du_quiz(quiz)
    for p in DS.problemes(quiz, pos):
        err(quiz['id'], None, f'dessin : {p} (lancer construire_qcm.py --dessins)')
    for couleur in (D.ENCRE, D.ACCENT, D.ENCRE_DOUCE):
        if C.contraste(couleur, '#FFFFFF') < C.SEUIL_CONTRASTE:
            err(quiz['id'], None, f'dessin : contraste de {couleur} sur le blanc sous 7:1')
    it = iter(pos)
    for xq, src in zip(qs, quiz['questions']):
        lettre = next(it) if C.est_qcu(src) else None
        for fb in xq.iter('feedback'):
            if re.search(r'<(svg|img)\b', fb.findtext('text') or ''):
                err(quiz['id'], src['id'], 'dessin dans un retour : l\'import échoue (essai 16 du 8/12)')
        for texte in [xq.findtext('questiontext/text') or ''] + [a.findtext('text') or '' for a in xq.findall('answer')]:
            verifier_svg(quiz, src['id'], texte)
        if DS.dessins_en_options(quiz) and (src.get('dessins') or src.get('dessins_qcm')):
            import dessiner_arbres_qcm as D2
            opts = C.ordonner_options(src, lettre) if src.get('dessins') else src['options']
            for a, o in zip(xq.findall('answer'), opts):
                attendu = html.escape(D2.TD.decrire(D2.TD.placer(D2.TD.lire(o['spec']))[0]))
                if a.get('format') != 'html' or f'aria-label="{attendu}"' not in (a.findtext('text') or ''):
                    err(quiz['id'], src['id'], f'option dessinée : le dessin ne correspond pas à {o["spec"]}')
                if (float(a.get('fraction')) > 0) != bool(o.get('juste')):
                    err(quiz['id'], src['id'], 'option dessinée : la lettre juste ne désigne pas le bon dessin')
            continue
        image = DS.image_de_la_question(src, lettre, quiz)
        if not image:
            continue
        nom, arbres = image
        svg, alt, l, h = DS.svg_de(arbres)
        plafond = 340 if len(arbres) == 1 else 460
        if l > plafond:
            err(quiz['id'], src['id'], f'dessin {nom} : {l} px de large ({plafond} au plus, pour un téléphone)')
        if len(alt) < 20:
            err(quiz['id'], src['id'], 'dessin sans texte de remplacement')
        if DS.forme(quiz) == 'pronote':
            im = xq.find('image_base64/text')
            if im is None or re.sub(r'\s+', '', im.text or '') != DS.png64(quiz, nom):
                err(quiz['id'], src['id'], f'image {nom} absente du XML ou différente du PNG')
            if '<img' in (xq.findtext('questiontext/text') or ''):
                err(quiz['id'], src['id'], 'balise <img> dans le texte, alors que la forme est celle de Pronote')
        elif DS.forme(quiz) in ('svg', 'html'):
            qt = xq.findtext('questiontext/text') or ''
            if xq.find('image_base64') is not None or DS.balise(quiz, nom, arbres) not in qt:
                err(quiz['id'], src['id'], f'dessin {nom} absent du texte de l\'énoncé (forme {DS.forme(quiz)})')
            if re.search(r'<(style|script)\b|\bclass=|\bid=|xlink|@font-face', qt):
                err(quiz['id'], src['id'], 'dessin : style, script, classe, id, xlink ou police embarquée')
        if src.get('dessins'):
            k = DS.NUMEROS[lettre]
            fr = [a.get('fraction') for a in xq.findall('answer')]
            textes = [a.findtext('text') for a in xq.findall('answer')]
            juste = [d for d in src['dessins'] if d.get('juste')][0]
            if textes != [f'Arbre {i}' for i in range(1, 5)]:
                err(quiz['id'], src['id'], f'options {textes} : « Arbre 1 » à « Arbre 4 », dans l\'ordre, attendues')
            if fr.index('100') != k - 1:
                err(quiz['id'], src['id'], 'la lettre juste ne désigne pas le bon dessin')
            if arbres[k - 1] != (juste['spec'], f'Arbre {k}'):
                err(quiz['id'], src['id'], f'l\'arbre étiqueté « Arbre {k} » dans l\'image n\'est pas le bon dessin')
        if src.get('dessins_qcm'):
            for a, d, i in zip(xq.findall('answer'), src['dessins_qcm'], range(1, 9)):
                if (a.findtext('text') != f'Arbre {i}' or (float(a.get('fraction')) > 0) != bool(d.get('juste'))
                        or arbres[i - 1] != (d['spec'], f'Arbre {i}')):
                    err(quiz['id'], src['id'], f'choix multiple à dessins : option {i} incohérente avec l\'image')


INTERDITS_SVG = {'style', 'script', 'foreignObject', 'image', 'use', 'a'}


def verifier_svg(quiz, qid, texte):
    """Chaque SVG du texte : bien formé, fond blanc dessiné, un texte de remplacement, aucun élément ni attribut
    qui risque d'être filtré (style, script, id, classe, lien, police embarquée)."""
    for m in re.finditer(r'<svg\b.*?</svg>', texte, re.S):
        try:
            racine = ET.fromstring(m.group(0))
        except ET.ParseError as e:
            err(quiz['id'], qid, f'SVG mal formé : {e}')
            continue
        if not (racine.get('aria-label') or racine.find('{http://www.w3.org/2000/svg}title') is not None):
            err(quiz['id'], qid, 'SVG sans texte de remplacement')
        for el in racine.iter():
            nom = el.tag.split('}')[-1]
            if nom in INTERDITS_SVG or any(k in ('id', 'class') or 'href' in k for k in el.attrib):
                err(quiz['id'], qid, f'SVG : élément ou attribut interdit ({nom})')
        if '@font-face' in m.group(0) or 'Atkinson' in m.group(0):
            err(quiz['id'], qid, 'SVG : police embarquée ou police du site (police du système attendue)')
        if 'fill="#FFFFFF"' not in m.group(0):
            err(quiz['id'], qid, 'SVG sans fond blanc dessiné')


MOTS_EXTREMES = re.compile(r"\b(au plus|au moins|au maximum|au minimum|pire (des )?cas|meilleur (des )?cas|le plus|la plus|"
                           r"les plus|le moins|la moins|les moins|minimale?s?|maximale?s?|minimum|maximum)\b", re.I)
SIGNES = set(':;,?!()=<>+*/.-')


def est_du_code(t):
    """Une option écrite en code (Python ou SQL), et non en phrase."""
    t = C.texte_brut(t).strip()
    return bool(re.match(r"(return|def|if|for|while|print|SELECT|UPDATE|INSERT|DELETE)\b", t)
                or re.search(r"\w\(.*\)|\b\w+\.\w+\b|\s(==|=|\+|-)\s", t)) and not re.search(r"[A-Za-zÀ-ÿ]{3,} [a-zà-ÿ]{3,} [a-zà-ÿ]{3,} [a-zà-ÿ]{3,}", t)


def forme_arbre(spec):
    """La forme d'un arbre écrit « V(G,D) », « _ » pour l'arbre vide, « V » ou « V(_,_) » pour une feuille :
    une chaîne canonique, sans les valeurs (T291 : « L » et « L(_,_) » ont la même forme)."""
    i = 0

    def arbre():
        nonlocal i
        if spec[i] == '_':
            i += 1
            return '_'
        while i < len(spec) and spec[i] not in '(),':
            i += 1
        if i < len(spec) and spec[i] == '(':
            i += 1
            g = arbre()
            i += 1   # ,
            d = arbre()
            i += 1   # )
            return f'({g},{d})'
        return '(_,_)'
    return arbre()


def traits_dessin(spec):
    f = forme_arbre(spec)
    return {'nœuds': f.count('('), 'forme': f, 'profondeur': max(f[:k].count('(') - f[:k].count(')') for k in range(len(f) + 1))}


def jetons(t):
    """Les mots (en minuscules), les nombres et les signes d'une option."""
    t = C.texte_brut(t).lower().replace(chr(0x2019), "'")
    return set(re.findall(r"[0-9a-zà-öø-ÿ_]+|[:;,?!()=<>+*/.-]", t))


def verifier_forme_options(quiz):
    """Règles 1 et 2 de la Critique T287 (pour les quiz qui ont des réglages, donc écrits depuis le 8/12) :
    la bonne option n'est jamais l'option à part (aucun mot, nombre ou signe commun aux trois distracteurs ne lui
    manque) ; dans une question « au plus », « pire cas »…, la bonne valeur n'est pas l'extrême des options."""
    for q in quiz['questions']:
        if q.get('type', 'qcu') != 'qcu':
            continue
        if q.get('dessins'):   # T291 : un dessin juste ne se distingue pas non plus (taille, profondeur, forme)
            tj = traits_dessin([d for d in q['dessins'] if d.get('juste')][0]['spec'])
            tf = [traits_dessin(d['spec']) for d in q['dessins'] if not d.get('juste')]
            for k in tj:
                if len({t[k] for t in tf}) == 1 and tf[0][k] != tj[k]:
                    err(quiz['id'], q['id'], f'le bon dessin est le dessin à part ({k})')
            continue
        juste = [o for o in q['options'] if o.get('juste')][0]
        faux = [o for o in q['options'] if not o.get('juste')]
        communs = set.intersection(*(jetons(o['texte']) for o in faux)) - jetons(juste['texte'])
        if communs:
            err(quiz['id'], q['id'], f'la bonne option est l\'option à part : {sorted(communs)} dans les trois distracteurs, pas en elle')
        # T291 : un signe que seule la bonne option porte ; la seule en code ; nettement la plus longue en mots
        seuls = (jetons(juste['texte']) & SIGNES) - set().union(*(jetons(o['texte']) for o in faux))
        if seuls:
            err(quiz['id'], q['id'], f'la bonne option est seule à porter {sorted(seuls)}')
        code = [est_du_code(o['texte']) for o in faux]
        if len(set(code)) == 1 and code[0] != est_du_code(juste['texte']):
            err(quiz['id'], q['id'], 'la bonne option est la seule ' + ('en phrase' if code[0] else 'en code'))
        mots_n = lambda t: len(C.texte_brut(t).split())
        if all(mots_n(juste['texte']) >= mots_n(o['texte']) + 2 for o in faux):
            err(quiz['id'], q['id'], 'la bonne option a au moins deux mots de plus que chaque distracteur')
        texte = ' '.join(q.get('enonce', []) + q.get('question', []))
        try:
            valeurs = [float(C.texte_brut(o['texte']).replace(',', '.')) for o in q['options']]
        except ValueError:
            valeurs = None
        if valeurs and MOTS_EXTREMES.search(texte):
            v = float(C.texte_brut(juste['texte']).replace(',', '.'))
            if v in (max(valeurs), min(valeurs)):
                err(quiz['id'], q['id'], 'question « au plus / pire cas » : la bonne valeur est l\'extrême des options (poser un nombre à saisir)')


def verifier_retours_texte(quiz):
    """Aucun « < » ni « > » dans un retour (T287, I11) : écrire « plus petit que », « plus grand que »."""
    for q in quiz['questions']:
        retours = ([o.get('feedback', '') for o in q.get('options', []) + q.get('dessins', []) + q.get('dessins_qcm', [])]
                   + [q.get('feedback', ''), q.get('feedback_autre', '')] + [v['feedback'] for v in q.get('valeurs_fausses', [])]
                   + list(q.get('retours', {}).values()) + [v for r in q.get('retours_trous', []) for v in r.values()])
        for r in retours:
            if '<' in r or '>' in r:
                err(quiz['id'], q['id'], f'« < » ou « > » dans un retour : « {r[:60]}… »')


def verifier_formes_arbres(quiz):
    """Règle 5 (T287) : deux questions ne dessinent pas la même forme d'arbre (seules les valeurs changeraient)."""
    vues = {}
    for q in quiz['questions']:
        if q.get('arbre'):
            forme = forme_arbre(q['arbre'])   # T291 : formes comparées après normalisation
            if forme in vues:
                err(quiz['id'], q['id'], f'même forme d\'arbre que {vues[forme]}')
            vues[forme] = q['id']
    # les dessins des options d'une autre question : à relire (une option peut avoir la forme d'un énoncé sans indice)
    for q in quiz['questions']:
        for d in q.get('dessins', []) + q.get('dessins_qcm', []):
            f = forme_arbre(d['spec'])
            if f in vues and vues[f] != q['id']:
                avert(quiz['id'], q['id'], f'un dessin d\'option a la forme de l\'arbre de {vues[f]} : vérifier qu\'il ne donne pas d\'indice')


def verifier_fiche_et_corrige(quiz, corrige, fiche=None):
    """Règle 4 (T287) : la fiche et le corrigé ne décrivent que ce que contient le fichier importé. Pour un QCM écrit
    avant le 8/12 (réglage regles_t287 à false, T313), un écart de la fiche est un point à relire, pour le
    Bibliothécaire, et non une erreur du QCM."""
    err_fiche = err if B.reglage(quiz, 'regles_t287') else avert
    n = len(quiz['questions'])
    avec_dessin = sum(1 for q in quiz['questions'] if q.get('arbre') or q.get('dessins') or q.get('dessins_qcm'))
    sans_retour = [q['id'] for q in quiz['questions'] if q.get('type') == 'appariement'
                   and not B.reglage(quiz, 'retours_association')]
    with open(corrige, encoding='utf-8') as f:
        c = f.read()
    for qid in sans_retour:
        bloc = c[c.find(f'id="{qid}"'):]
        bloc = bloc[:bloc.find('</section>')]
        if 'Retour : tout' in bloc and 'non envoy' not in bloc:
            err(quiz['id'], qid, 'corrigé : des retours sont montrés sans dire qu\'ils ne sont pas dans le fichier')
    fiche = fiche or os.path.join(C.RACINE_QCM, '..', 'donnees', 'ressources', f'qcm-{quiz["id"]}.json')
    if not os.path.exists(fiche):
        return
    import json
    with open(fiche, encoding='utf-8') as f:
        texte = ' '.join(str(v) for k, v in json.load(f).items() if k in ('resume', 'presentation', 'accroche', 'objectif'))
    for m in re.finditer(r'(?<!version de )\b(\d+) questions(?! sur)', texte):
        if int(m.group(1)) != n:
            err_fiche(quiz['id'], None, f'fiche : « {m.group(0)} », le fichier en a {n}')
    # T291 : « N questions sur M portent… » et la durée, comparés au fichier
    for m in re.finditer(r'\b(\d+) questions sur (\d+) portent', texte):
        if (int(m.group(1)), int(m.group(2))) != (avec_dessin, n):
            err_fiche(quiz['id'], None, f'fiche : « {m.group(0)} », le fichier : {avec_dessin} sur {n}')
    duree = quiz.get('ouverture', {}).get('duree_minutes')
    if duree:
        for m in re.finditer(r'(?:[Dd]urée\s*:\s*|questions, )(\d+) minutes', texte):
            if int(m.group(1)) != duree:
                err_fiche(quiz['id'], None, f'fiche : « {m.group(0)} », le fichier annonce {duree} minutes')
    if re.search(r'chaque question porte son arbre', texte, re.I) and avec_dessin < n:
        err_fiche(quiz['id'], None, f'fiche : « chaque question porte son arbre », mais {avec_dessin} sur {n} seulement')
    if sans_retour and re.search(r'(pour|à) chaque option|chaque option a son retour', texte, re.I) and 'sauf' not in texte:
        err_fiche(quiz['id'], None, 'fiche : « un retour pour chaque option », mais une association n\'a aucun retour dans le fichier')


def verifier_calculs(quiz):
    script = os.path.join(os.path.dirname(quiz['_chemin']), quiz['id'] + '-calculs.py')
    if os.path.exists(script):
        r = subprocess.run([sys.executable, '-I', script, '--source', quiz['_chemin']], capture_output=True, text=True,
                           timeout=300)
        if r.returncode != 0:
            err(quiz['id'], None, 'script de calcul : ' + (r.stdout.strip().splitlines() or ['?'])[-1][:300]
                + ' ' + r.stderr.strip()[-300:])


# ---------------------------------------------------------------- aperçus
MARQUES = re.compile(r'class="[^"]*\b(juste|bonne|marque|etiquette)\b|Bonnes? réponses? :|Réponses? (attendues?|acceptées)|Juste ·|Distracteur|Retour :', re.I)


def verifier_apercus(quiz, eleve, corrige):
    """L'aperçu élève ne montre jamais la bonne réponse ; le corrigé l'écrit en toutes lettres."""
    with open(eleve, encoding='utf-8') as f:
        h = f.read()
    m = MARQUES.search(h)
    if m:
        err(quiz['id'], None, f'aperçu élève : la bonne réponse est signalée (« {m.group(0)} »)')
    lettres = iter(B.positions_du_quiz(quiz))
    with open(corrige, encoding='utf-8') as f:
        c = f.read()
    for nom, page in (('aperçu élève', h), ('corrigé', c)):
        # à l'impression, le code et les consoles passent à la ligne au lieu d'être coupés
        if not re.search(r'@media print\{[^}]*\{[^}]*white-space:pre-wrap', page):
            err(quiz['id'], None, f'{nom} : pas de règle d\'impression qui fait passer le code à la ligne')
        if 'white-space:nowrap' in page and page.count('text-indent: -') == 0 and quiz_a_du_code(quiz):
            err(quiz['id'], None, f'{nom} : lignes de code sans retrait pour la suite')
    if 'Corrigé enseignant·e' not in c or 'noindex' not in c:
        err(quiz['id'], None, 'corrigé : titre « Corrigé enseignant·e » ou balise noindex absents')
    for q in quiz['questions']:
        t = q.get('type', 'qcu')
        lettre = next(lettres) if C.est_qcu(q) else None
        for o in q.get('options', []):
            fb = html_texte(o['feedback'])
            if fb in h:
                err(quiz['id'], q['id'], 'aperçu élève : un retour (feedback) est affiché')
                break
        if t == 'qcu':
            if q['id'] not in c or f'<span class="etiquette">Bonne réponse :</span> {lettre}</p>' not in c:
                err(quiz['id'], q['id'], f'corrigé : « Bonne réponse : {lettre} » absent')
        if t in ('qcu', 'qcm'):
            ordre = [B.texte_option(o, quiz) for o in B.options_dans_l_ordre(q, lettre)]
            pos = [h.find(f'<li>{x}</li>', h.find(f'id="{q["id"]}"')) for x in ordre]
            if -1 in pos or pos != sorted(pos):
                err(quiz['id'], q['id'], "aperçu élève : options absentes ou pas dans l'ordre du XML")


def quiz_a_du_code(quiz):
    return any(q.get('code') or q.get('console') for q in quiz['questions'])


def html_texte(t):
    import html as H
    return H.escape(C.texte_brut(t))


# ---------------------------------------------------------------- doublons
def cle(q):
    t = ' '.join(q.get('enonce', []) + q.get('question', []) + q.get('code', []) + q.get('lignes', []))
    return re.sub(r'\s+', ' ', t.lower()).strip()


def verifier_doublons(tous):
    items = [(quiz['id'], q['id'], cle(q)) for quiz in tous for q in quiz['questions']]
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][2], items[j][2]
            if len(a) < 30 or abs(len(a) - len(b)) > 0.2 * max(len(a), len(b)):
                continue
            r = difflib.SequenceMatcher(None, a, b).ratio()
            if a == b:
                err(f'{items[i][0]} {items[i][1]}', None, f'doublon exact de {items[j][0]} {items[j][1]}')
            elif r >= 0.9:
                avert(f'{items[i][0]} {items[i][1]}', None, f'très proche de {items[j][0]} {items[j][1]} ({r:.2f})')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sans-execution', action='store_true')
    a = ap.parse_args()
    tous = C.lire_sources()
    if not tous:
        print('aucune source')
        return 1
    for quiz in tous:
        caracteres(quiz['id'], quiz['_chemin'])
        verifier_ouverture(quiz)
        verifier_source(quiz, not a.sans_execution)
        if not a.sans_execution:
            verifier_calculs(quiz)
        if quiz.get('reglages') and B.reglage(quiz, 'regles_t287'):
            verifier_forme_options(quiz)
            verifier_retours_texte(quiz)
            verifier_formes_arbres(quiz)
        x = os.path.join(C.RACINE_QCM, quiz['niveau'], quiz['id'] + '.xml')
        h = os.path.join(C.RACINE_QCM, quiz['niveau'], quiz['id'] + '.html')
        k = os.path.join(C.RACINE_QCM, quiz['niveau'], quiz['id'] + '-corrige.html')
        if not all(os.path.exists(f) for f in (x, h, k)):
            err(quiz['id'], None, 'XML, aperçu élève ou corrigé absent : lancer construire_qcm.py')
            continue
        verifier_xml(quiz, x)
        for f, attendu in ((h, B.apercu_html(quiz, B.positions_du_quiz(quiz))),
                           (k, B.apercu_html(quiz, B.positions_du_quiz(quiz), corrige=True))):
            with open(f, encoding='utf-8') as g:
                if g.read() != attendu:
                    err(quiz['id'], None, f'{os.path.basename(f)} pas à jour : relancer construire_qcm.py')
            caracteres(quiz['id'], f)
        verifier_apercus(quiz, h, k)
        if quiz.get('reglages'):
            verifier_fiche_et_corrige(quiz, k)
    verifier_doublons(tous)
    nq = sum(len(q['questions']) for q in tous)
    nv = sum(len(x.get('verifications', [])) for q in tous for x in q['questions'])
    for m in AVERTISSEMENTS:
        print('  à relire :', m)
    for m in ERREURS:
        print('ERREUR', m)
    print(f'{len(tous)} quiz, {nq} questions, {nv} vérifications par exécution'
          + ('' if not a.sans_execution else ' (non lancées)') + f' : {len(ERREURS)} erreur(s), {len(AVERTISSEMENTS)} point(s) à relire.')
    return 1 if ERREURS else 0


if __name__ == '__main__':
    sys.exit(main())
