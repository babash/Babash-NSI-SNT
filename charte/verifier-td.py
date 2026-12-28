#!/usr/bin/env python3
"""Vérifie une page de TD en ligne : chaque programme est exécuté pour de vrai.

Usage : python3 -I charte/verifier-td.py chemin/vers/td.html [autre.html…]
        python3 -I charte/verifier-td.py --erreur taxi.py   (le message à copier)
        python3 -I charte/verifier-td.py --capacites        (caractères de code par colonne, pour MISE-EN-PAGE.md)

Ce qui est contrôlé, question par question (attribut data-type) :
- sortie   : la sortie réelle du code est celle de pre.td-attendu ;
- courte   : avec data-verifier="sortie", la sortie réelle est une des réponses ;
- trous    : le code rempli avec la première réponse de chaque case s'exécute
             (et donne pre.td-attendu s'il y en a un) ;
- ordre    : les lignes, dans l'ordre juste, s'exécutent (et donnent pre.td-attendu) ;
- erreur   : le message réel de Python est celui de pre.td-erreur, mot pour mot,
             et le code corrigé (data-ligne + data-reponse) s'exécute sans erreur ;
- code     : chaque pre.td-code[data-verifier="correction"] donne pre.td-attendu ;
- options  : un li[data-verifier="arret"] s'arrête, un li[data-verifier="infini"]
             tourne encore après 2 secondes.
Le message d'erreur est produit comme dans le moteur (même nom de fichier,
même format que python3 fichier.py).

Ajouts du 21/11 (mêmes attributs que le moteur) :
- script.td-preambule (sur la question ou pour toute la page) : du Python exécuté avant
  le programme, dans le même espace (le robot, des données) ;
- data-entrees (une ligne par input()) et data-graine (random.seed) sur la question
  ou sur chaque pre.td-attendu d'une question « code » (plusieurs essais) ;
- data-espaces="exact" : les espaces de début de ligne comptent ;
- data-langage="sql" : la requête est exécutée par SQLite sur les tables de la page
  (script.td-tables, type="text/x-sql", sur la question ou pour toute la page) ;
  sans tables, la question est signalée « non vérifiée » sans erreur ;
  data-langage="texte" : rien à exécuter ;
- « erreur » : si la ligne corrigée garde un décalage fautif (IndentationError),
  le décalage juste est cherché (0, 4, 8… espaces).

Mise en page déclarée (T140) : td-cote-a-cote (deux div.td-col), data-proportions, data-colonnes,
data-genre des encadrés, data-saut, section.td-exercice et son titre sont bien écrits ; et, dans une
colonne, chaque ligne de code tient sur papier (la largeur de la colonne, à 10 pt).
T261 : data-largeur-papier (« pleine » sur une figure ou, T265, une question courte ; « contenu » sur une colonne, un cadre de code ou une console),
une colonne à la largeur de son contenu comptée comme le moteur (largeur_contenu_mm), data-disposition="ligne" sur
une figure ; T472 : data-verbe-papier sur un span autour du mot seul ; et cinq blocs au plus entre la consigne et la réponse de la zone que data-equilibre fait grandir.

Ajouts du 21/11, T123c :
- les tests cachés (script.td-tests) d'une question « code » sont exécutés après chaque correction,
  comme dans le moteur (leurs print n'entrent pas dans la sortie comparée) ;
- data-langage est lu d'abord sur le <pre> du code, puis sur la question et la page ;
- comme dans le moteur, l'invite d'input() (le texte entre les parenthèses) n'entre pas
  dans la sortie comparée : pre.td-attendu ne contient que ce qu'affiche print.
"""
import html.parser
import math
import os
import re
import sqlite3
import subprocess
import sys
import tempfile

LANCEUR = r'''
import sys, traceback, linecache
nom, fsrc, fpre, graine, ftests = sys.argv[1:6]
src = open(fsrc, encoding="utf-8").read()
pre = open(fpre, encoding="utf-8").read()
linecache.cache[nom] = (len(src), None, src.splitlines(True), nom)
g = {"__name__": "__main__"}
# comme le moteur : l'invite d'input() n'entre pas dans la sortie comparée
def _saisir(invite=""):
    l = sys.stdin.readline()
    if not l:
        raise EOFError("EOF when reading a line")
    return l[:-1] if l.endswith("\n") else l
import builtins
builtins.input = _saisir
if pre:
    exec(compile(pre, "preambule.py", "exec"), g)
if graine != "":
    import random
    random.seed(int(graine) if graine.lstrip("-").isdigit() else graine)
try:
    exec(compile(src, nom, "exec"), g)
except SystemExit:
    pass
except BaseException as e:
    sys.stdout.flush()
    tb = e.__traceback__.tb_next if e.__traceback__ else None
    t = tb
    while t is not None and t.tb_next is not None:
        if t.tb_next.tb_frame.f_code is _saisir.__code__:
            t.tb_next = None
            break
        t = t.tb_next
    sys.stderr.write("".join(traceback.format_exception(type(e), e, tb)))
    sys.exit(1)
# les tests cachés (script.td-tests), comme le moteur : après le programme, dans le même espace ; leurs print
# ne vont pas dans la sortie comparée
tests = open(ftests, encoding="utf-8").read()
if tests:
    sys.stdout.flush()
    sys.stdout = sys.stderr
    try:
        exec(compile(tests, "tests.py", "exec"), g)
    except AssertionError as e:
        sys.stderr.write("TEST : " + (str(e) or "un test ne passe pas") + "\n")
        sys.exit(2)
    except BaseException as e:
        sys.stderr.write("TEST : " + "".join(traceback.format_exception(type(e), e, e.__traceback__.tb_next if e.__traceback__ else None)))
        sys.exit(2)
'''


class Noeud:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.enfants = tag, dict(attrs), parent, []

    def classes(self):
        return (self.attrs.get('class') or '').split()

    def texte(self):
        return ''.join(e if isinstance(e, str) else e.texte() for e in self.enfants)

    def tous(self, pred):
        for e in self.enfants:
            if isinstance(e, Noeud):
                if pred(e):
                    yield e
                yield from e.tous(pred)


VIDES = {'meta', 'link', 'br', 'img', 'input', 'hr', 'source', 'wbr'}


class Lecteur(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = Noeud('#', {}, None)
        self.cur = self.racine

    def handle_starttag(self, tag, attrs):
        n = Noeud(tag, attrs, self.cur)
        self.cur.enfants.append(n)
        if tag not in VIDES:
            self.cur = n

    def handle_endtag(self, tag):
        c = self.cur
        while c is not self.racine and c.tag != tag:
            c = c.parent
        if c is not self.racine:
            self.cur = c.parent

    def handle_data(self, data):
        self.cur.enfants.append(data)


def code_de(t):
    return t[1:] if t.startswith('\n') else t


def lancer(code, fichier='mon_code.py', delai=5, pre='', entrees=None, graine=None, tests=''):
    with tempfile.TemporaryDirectory() as d:
        fs, fp = os.path.join(d, 'src.py'), os.path.join(d, 'pre.py')
        open(fs, 'w', encoding='utf-8').write(code)
        open(fp, 'w', encoding='utf-8').write(pre or '')
        ft = os.path.join(d, 'tests.py')
        open(ft, 'w', encoding='utf-8').write(tests or '')
        try:
            r = subprocess.run([sys.executable, '-I', '-c', LANCEUR, fichier, fs, fp, graine or '', ft],
                               input=entrees if entrees is not None else '', capture_output=True, text=True, timeout=delai, cwd=d)
            return r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired:
            return None, '', ''


def lancer_sql(requete, tables):
    """Exécute les tables puis la requête avec SQLite ; renvoie (0, lignes « a | b », '') ou (1, '', message)."""
    base = sqlite3.connect(':memory:')
    try:
        base.executescript(tables)
        lignes = []
        for instr in [x for x in requete.split(';') if x.strip()]:
            cur = base.execute(instr)
            if cur.description:
                lignes += [' | '.join('' if c is None else str(c) for c in rang) for rang in cur.fetchall()]
        return 0, '\n'.join(lignes) + ('\n' if lignes else ''), ''
    except sqlite3.Error as e:
        return 1, '', f'{type(e).__name__}: {e}'
    finally:
        base.close()


def decouper_trous(l):
    """[[réponse]] : la case se ferme au premier « ]] » où les crochets de la réponse sont équilibrés (comme le moteur)."""
    out, debut = [], 0
    while True:
        k = l.find('[[', debut)
        if k < 0:
            break
        # « t[[[i]]] » : après un nom, une parenthèse ou un crochet, le premier « [ » est celui du code (comme le moteur)
        if l[k + 2:k + 3] == '[' and k > 0 and (l[k - 1].isalnum() or l[k - 1] in '_)]'):
            k += 1
        p, fin = 0, -1
        for j in range(k + 2, len(l)):
            c = l[j]
            if c == ']' and p == 0 and l[j + 1:j + 2] == ']':
                fin = j
                break
            if c == '[':
                p += 1
            elif c == ']' and p > 0:
                p -= 1
        if fin < 0:
            break
        out += [l[debut:k], l[k + 2:fin]]
        debut = fin + 2
    return out + [l[debut:]]


def remplir_trous(code):
    return '\n'.join(''.join(m.split('|')[0].strip() if k % 2 else m for k, m in enumerate(decouper_trous(l))) for l in code.split('\n'))


def sortie_norm(t, exact=False):
    """Comme le moteur : lignes vides ignorées, fins de ligne sans espaces ; début de ligne gardé si exact."""
    lignes = [l.rstrip() if exact else l.strip() for l in t.replace('\r', '').split('\n')]
    return '\n'.join(l for l in lignes if l.strip())


def _blocs_haut(code):
    """Les blocs de premier niveau : [nom ou None, genre ('def', 'class' ou None), lignes]."""
    blocs, cur = [], []
    for l in code.split('\n'):
        if l.strip() and not l[0].isspace() and cur and not cur[-1].rstrip().endswith('\\'):
            blocs.append(cur)
            cur = []
        cur.append(l)
    if cur:
        blocs.append(cur)
    out = []
    for b in blocs:
        m = re.match(r'(def|class)\s+(\w+)', b[0])
        out.append([m.group(2) if m else None, m.group(1) if m else None, b])
    return out


def _sans_blancs_finaux(lignes):
    """Sépare les lignes vides de fin (elles restent entre les blocs)."""
    k = len(lignes)
    while k > 0 and not lignes[k - 1].strip():
        k -= 1
    return lignes[:k], lignes[k:]


def _methodes(classe_lignes):
    """Les méthodes d'une classe : {nom: (début, fin, retrait)}, fin exclue, sans les lignes vides de fin."""
    corps = [l for l in classe_lignes[1:] if l.strip()]
    if not corps:
        return {}, '    '
    retrait = corps[0][:len(corps[0]) - len(corps[0].lstrip())]
    res, i = {}, 1
    while i < len(classe_lignes):
        l = classe_lignes[i]
        m = re.match(re.escape(retrait) + r'def\s+(\w+)', l)
        if m and not l[len(retrait)].isspace():
            j = i + 1
            while j < len(classe_lignes) and (not classe_lignes[j].strip() or
                                             len(classe_lignes[j]) - len(classe_lignes[j].lstrip()) > len(retrait)):
                j += 1
            while j > i + 1 and not classe_lignes[j - 1].strip():
                j -= 1
            res[m.group(1)] = (i, j, retrait)
            i = j
        else:
            i += 1
    return res, retrait


def sur_depart(depart, correction):
    """Pose une correction partielle sur le code de départ, comme l'élève qui complète le squelette dans le moteur :
    une fonction ou une classe que le départ contient prend sa place (au même endroit) ; une méthode (une fonction
    dont le départ a une méthode du même nom, ou dont le premier paramètre est self) remplace celle de sa classe ;
    une fonction ou une classe nouvelle va avant la première instruction de premier niveau ; le reste, à la fin."""
    import textwrap
    corr = [b for b in _blocs_haut(textwrap.dedent(correction)) if any(l.strip() for l in b[2])]
    dep = _blocs_haut(depart)
    nouveaux, fin = [], []
    for nom, genre, lignes in corr:
        lignes, _ = _sans_blancs_finaux(lignes)
        if nom is None:
            if '\n'.join(lignes).strip() not in depart:
                fin.append(lignes)
            continue
        haut = next((b for b in dep if b[0] == nom and b[1] == genre), None)
        if haut is not None:
            _, blancs = _sans_blancs_finaux(haut[2])
            haut[2] = lignes + blancs
            continue
        classes = [b for b in dep if b[1] == 'class']
        hote = None
        if genre == 'def':
            hote = next((b for b in classes if nom in _methodes(b[2])[0]), None)
            if hote is None and re.match(r'def\s+\w+\s*\(\s*self\b', lignes[0]) and classes:
                hote = classes[-1]
        if hote is not None:
            meth, retrait = _methodes(hote[2])
            indente = [(retrait + l) if l.strip() else l for l in lignes]
            if nom in meth:
                i, j, _ = meth[nom]
                hote[2] = hote[2][:i] + indente + hote[2][j:]
            else:
                tete, blancs = _sans_blancs_finaux(hote[2])
                hote[2] = tete + [''] + indente + blancs
            continue
        nouveaux.append(lignes + [''])
    k = next((i for i, b in enumerate(dep) if b[0] is None and any(
        l.strip() and not l.lstrip().startswith(('#', 'from ', 'import ', '@')) for l in b[2])), len(dep))
    morceaux = [b[2] for b in dep[:k]] + nouveaux + [b[2] for b in dep[k:]] + fin
    return '\n'.join('\n'.join(m) for m in morceaux) + '\n'


def classe(c):
    return lambda n: c in n.classes()


def attribut_herite(n, nom, defaut=None):
    while n is not None:
        if isinstance(n, Noeud) and nom in n.attrs:
            return n.attrs[nom]
        n = n.parent
    return defaut


def verifier(chemin):
    lu = Lecteur()
    lu.feed(open(chemin, encoding='utf-8').read())
    erreurs, n, notes = [], 0, []

    def ko(q, msg):
        erreurs.append(f'{q} : {msg}')

    def script(s, classe_):
        """Le script de la question, sinon celui de la page (hors des questions)."""
        x = next(s.tous(classe(classe_)), None)
        if x is None:
            x = next(lu.racine.tous(lambda y: classe_ in y.classes() and not any('td-q' in a.classes() for a in ancetres(y, lu.racine))), None)
        return code_de(x.texte()) if x is not None else ''

    for s in lu.racine.tous(lambda x: 'td-q' in x.classes() and 'data-type' in x.attrs):
        n += 1
        q, t = s.attrs.get('id', f'question {n}'), s.attrs['data-type']
        fichier = s.attrs.get('data-fichier', 'mon_code.py')
        # data-langage : sur le <pre> du code (comme dans le moteur), sinon sur la question ou la page
        pre_code = next((p for p in s.tous(lambda x: x.tag == 'pre' and ('td-code' in x.classes() or 'td-depart' in x.classes()))
                         if 'data-langage' in p.attrs and not any('td-options' in a.classes() for a in ancetres(p, s))), None)
        langage = pre_code.attrs['data-langage'] if pre_code is not None else attribut_herite(s, 'data-langage', 'python')
        pre = script(s, 'td-preambule')
        exact = s.attrs.get('data-espaces') == 'exact'
        ent, gr = s.attrs.get('data-entrees'), s.attrs.get('data-graine')
        if t == 'libre' or langage == 'texte':
            continue
        if langage == 'sql':
            tables = script(s, 'td-tables')
            if not tables:
                notes.append(f'{q} : SQL non vérifié (la page ne donne pas ses tables : script.td-tables)')
                continue
            lancer_q = lambda code, fichier=None, **k: lancer_sql(code, tables)
        else:
            lancer_q = lambda code, fichier='mon_code.py', **k: lancer(code, fichier, pre=pre, entrees=k.get('entrees', ent), graine=k.get('graine', gr), delai=k.get('delai', 5), tests=k.get('tests', ''))
        codes = [p for p in s.tous(lambda x: x.tag == 'pre' and 'td-code' in x.classes())
                 if not any('td-options' in a.classes() or 'td-correction' in a.classes() for a in ancetres(p, s))]
        att = next(s.tous(classe('td-attendu')), None)
        attendu = code_de(att.texte()).rstrip() if att else None
        code = code_de(codes[0].texte()) if codes else ''
        if t == 'sortie':
            rc, out, err = lancer_q(code, fichier)
            if rc != 0 or out.rstrip() != attendu:
                ko(q, f'sortie réelle {out!r} {err!r}, attendue {attendu!r}')
        elif t == 'courte' and s.attrs.get('data-verifier') == 'sortie':
            rc, out, err = lancer_q(code, fichier)
            if rc != 0 or out.strip() not in s.attrs.get('data-reponse', '').split('|'):
                ko(q, f'sortie réelle {out!r} {err!r}, réponses {s.attrs.get("data-reponse")!r}')
        elif t == 'trous':
            rc, out, err = lancer_q(remplir_trous(code), fichier)
            if rc != 0 or (attendu is not None and out.rstrip() != attendu):
                ko(q, f'code rempli : sortie {out!r} {err!r}, attendue {attendu!r}')
        elif t == 'ordre':
            lignes = [li.texte().rstrip() for li in s.tous(lambda x: x.tag == 'li' and x.parent and 'td-lignes' in x.parent.classes())]
            rc, out, err = lancer_q('\n'.join(lignes), fichier)
            if rc != 0 or (attendu is not None and out.rstrip() != attendu):
                ko(q, f'lignes dans l\'ordre : sortie {out!r} {err!r}, attendue {attendu!r}')
        elif t == 'erreur':
            pe = next(s.tous(classe('td-erreur')), None)
            rc, out, err = lancer_q(code, fichier)
            if pe is None or err.rstrip() != code_de(pe.texte()).rstrip():
                ko(q, 'message réel différent :\n' + err)
            ligne = int(s.attrs.get('data-ligne', '0'))
            rep = s.attrs.get('data-reponse')
            if rep:
                L = code.split('\n')
                fautive = L[ligne - 1]
                garde = fautive[:len(fautive) - len(fautive.lstrip())]
                # le décalage d'origine d'abord ; puis, s'il est fautif (IndentationError), 0, 4, 8… espaces
                essais = [garde] + [' ' * k for k in range(0, 17, 4) if ' ' * k != garde]
                for dec in essais:
                    L[ligne - 1] = dec + rep.split('|')[0].strip()
                    rc, out, err2 = lancer_q('\n'.join(L), fichier)
                    if rc == 0:
                        break
                    if dec == garde:
                        err = err2
                if rc != 0:
                    ko(q, 'le code corrigé ne marche pas :\n' + err)
        elif t == 'code':
            corr = list(s.tous(lambda x: x.tag == 'pre' and x.attrs.get('data-verifier') == 'correction'))
            if not corr:
                ko(q, 'aucune correction à vérifier (pre.td-code data-verifier="correction")')
            # un essai par pre.td-attendu (chacun avec ses data-entrees, data-graine), ou un seul
            atts = list(s.tous(lambda x: x.tag == 'pre' and 'td-attendu' in x.classes())) or [None]
            for c in corr:
                for a_ in atts:
                    att = code_de(a_.texte()).rstrip() if a_ is not None else None
                    e_ = a_.attrs.get('data-entrees', ent) if a_ is not None else ent
                    g_ = a_.attrs.get('data-graine', gr) if a_ is not None else gr
                    src = code_de(c.texte())
                    tests_q = next((code_de(x.texte()) for x in s.tous(classe('td-tests'))), '') if langage == 'python' else ''
                    rc, out, err = lancer_q(src, fichier, entrees=e_, graine=g_, tests=tests_q)
                    dep = next((code_de(x.texte()) for x in s.tous(classe('td-depart'))), '')
                    seule = ''
                    if rc not in (0, None) and dep.strip() and tests_q:
                        # une correction qui ne donne que la partie à compléter : on la pose sur le code de départ
                        # (chaque fonction à sa place, chaque méthode dans sa classe), comme l'élève qui complète le squelette
                        rc2, out2, err2 = lancer_q(sur_depart(dep, src), fichier, entrees=e_, graine=g_, tests=tests_q)
                        if rc2 != 0:
                            # T123e : l'échec rapporté est celui de la correction posée sur le départ (celui que verrait
                            # l'élève) ; celui de la correction seule (souvent un NameError) n'est donné qu'en second
                            seule = ' ; la correction seule : ' + (err.strip().splitlines() or [''])[-1][:160]
                        rc, out, err = rc2, out2, err2
                    if rc == 2:
                        ko(q, ('la correction posée sur le code de départ' if seule else 'la correction') + ' ne passe pas les tests cachés : ' + err.strip()[-300:] + seule)
                    elif rc != 0 or (att is not None and sortie_norm(out, exact) != sortie_norm(att, exact)):
                        ko(q, ('la correction posée sur le code de départ : ' if seule else 'correction : ') + f'sortie {out!r} {err!r}, attendue {att!r}' + (f' (saisies {e_!r})' if e_ is not None else '') + seule)
        for li in s.tous(lambda x: x.tag == 'li' and 'data-verifier' in x.attrs):
            v = li.attrs['data-verifier']
            pre_ = next(li.tous(lambda x: x.tag == 'pre'), None)
            rc, out, err = lancer_q(code_de(pre_.texte()) if pre_ else '', fichier, delai=2)
            if v == 'arret' and rc != 0:
                ko(q, 'une option devait s\'arrêter : ' + (err or 'elle tourne encore après 2 s'))
            if v == 'infini' and rc is not None:
                ko(q, 'une option devait tourner sans fin, elle s\'arrête')
    mep = controler_mise_en_page(lu)
    erreurs += ['mise en page : ' + e for e in mep if not e.startswith('note : ')]
    notes += [e[len('note : '):] for e in mep if e.startswith('note : ')]
    return n, erreurs, notes


# ── Mise en page déclarée (T140) : attributs bien écrits, et code qui tient dans sa colonne sur papier ──
PROPORTIONS = {'1/2': (1, 1), '1/3': (1, 2), '2/3': (2, 1), '2/5': (2, 3), '3/5': (3, 2), '1/4': (1, 3), '3/4': (3, 1)}
GENRES = {'retenir', 'rappel', 'methode', 'attention', 'exemple'}
PAGE_MM, ECART_MM, MM_CAR = 186, 6, 2.117          # largeur utile A4 ; entre deux colonnes ; un caractère de code à 10 pt
CADRE_NUM_MM, CADRE_MM = 14.3, 7.0                 # cadre d'un code, avec ou sans ses numéros de ligne (7.0 : mesuré le 2/12, T261 ; 4.1 avant, faux)
CADRE_CONSOLE_MM = 6.0                              # cadre d'une console (trait gauche, marges)
CONTENEURS = {'td-cote-a-cote', 'td-colonnes', 'td-grille-reponses'}


# ── Une colonne à la largeur de son contenu (T261) : data-largeur-papier="contenu" sur un div.td-col. La même règle que
# le moteur (assets/td-en-ligne.js, largeurContenuMm, largeurColContenuMm, largeursContenu) : à garder identiques.
CADRE_SANS_NUM_MM = 7.0                             # un code sans numéros (mesuré : 39 caractères dans 1/2, 2/12)
TROU_MIN_MM, TROU_MARGES_MM, TROU_COM_MM = 12, 1.2, 2
PX_MM = 25.4 / 96
BORDS_IND = [1.6, 1.6, 2.6, 1]                      # filets d'indentation (px), un par niveau
COL_CONTENU_MIN_MM, COL_AUTRE_MIN_MM = 30, 50
HORS_PAPIER = {'td-correction', 'td-attendu', 'td-options', 'td-ecran-seul', 'td-aide'}


def lignes_de(pre):
    t = pre.texte()
    t = t[1:] if t.startswith('\n') else t
    return t.rstrip().replace('\t', '    ').split('\n')


def bords_mm(l):
    n = (len(l) - len(l.lstrip(' '))) // 4
    return sum(BORDS_IND[j % 4] for j in range(n)) * PX_MM


def debut_commentaire(t):
    """La colonne d'un « # » de fin de ligne (hors d'une chaîne, précédé de 2 espaces au moins), ou -1 (comme le moteur)."""
    dans = None
    for i, c in enumerate(t):
        if dans:
            if c == dans:
                dans = None
        elif c in '"\'':
            dans = c
        elif c == '#':
            return i if re.search(r'\S {2,}$', t[:i]) else -1
    return -1


def alternatives(m):
    return m.split('|')


def trou_papier_mm(m):
    """data-trous-papier="reponse" (T268) : la case, sur papier, à 2,5 mm par caractère de sa réponse modèle (la première
    permise), plus 2 mm ; 12 mm au moins (comme le moteur, TROU_PAPIER_MM)."""
    return max(TROU_MIN_MM, math.ceil(len(alternatives(m)[0].strip()) * 2.5 + 2))


def largeurs_trous(lignes, reglee):
    """La largeur de chaque case d'un code à trous, en caractères (comme le moteur, largeurTrous)."""
    longueur = max([len(r.strip()) for l in lignes for k, m in enumerate(decouper_trous(l)) if k % 2 for r in alternatives(m)] or [0])
    commune = reglee if reglee > 0 else next((x for x in (6, 10, 16, 24, 32, 48) if x >= longueur), longueur)
    par_trou = False
    if not reglee > 0:
        for l in lignes:
            m = decouper_trous(l)
            n = (len(m) - 1) // 2
            if not n:
                continue
            texte = len(''.join(x for k, x in enumerate(m) if k % 2 == 0))
            propre = max(max(len(r.strip()) for r in alternatives(x)) for k, x in enumerate(m) if k % 2)
            place = (72 - texte) // n - 4
            if place < commune:
                commune = max(place, propre, 4)
            if texte + n * (commune + 5) > 76:
                par_trou = True
    return lambda m: (max(len(r) for r in alternatives(m)) + 2) if par_trou else commune + 2


def largeur_contenu_mm(x):
    """Largeur sur papier (mm) d'un cadre (code, code à trous, console) ou d'un dessin ; 0 si elle n'est pas connue."""
    q = next((a for a in ancetres(x, None) if isinstance(a, Noeud) and 'td-q' in a.classes()), None)
    if 'td-q' in x.classes():
        q = x
    typ = q.attrs.get('data-type', '') if q is not None else ''
    if x.tag == 'svg':
        try:
            return max(float(x.attrs.get('width', '')), 0) * PX_MM
        except ValueError:
            return 0
    if 'td-q' in x.classes():
        try:
            return float(x.attrs.get('data-largeur', '')) if x.attrs.get('data-zone') == 'cadre' else 0
        except ValueError:
            return 0
    cl = set(x.classes())
    if x.tag != 'pre':
        return 0
    if cl & {'td-console', 'td-sortie-exemple', 'td-erreur'}:
        return max(len(l) for l in lignes_de(x)) * MM_CAR + CADRE_CONSOLE_MM
    if not cl & {'td-code', 'td-depart'}:
        return 0
    lignes = lignes_de(x)
    texte = attribut_herite(x, 'data-langage', 'python') == 'texte' or x.attrs.get('data-numeros') == 'non'
    premier = next(q.tous(lambda e: e.tag == 'pre' and 'td-code' in e.classes()), None) if q is not None else None
    if typ == 'trous' and premier is x:
        try:
            reglee = int(attribut_herite(q, 'data-largeur', '') or 0)
        except ValueError:
            reglee = 0
        largeur_de = largeurs_trous(lignes, reglee)
        papier_rep = attribut_herite(q, 'data-trous-papier', '') == 'reponse'
        avant_com = com = 0
        mesures = []
        for l in lignes:
            mm, k0 = 0, -1
            for k, t in enumerate(decouper_trous(l)):
                if k % 2:
                    # T268 : data-trous-papier="reponse" : chaque case à la place de sa réponse modèle écrite à la main
                    mm += (trou_papier_mm(t) if papier_rep else max((largeur_de(t) + 1) * MM_CAR, TROU_MIN_MM)) + TROU_MARGES_MM
                    continue
                c = debut_commentaire(t) if k0 < 0 else -1
                if c >= 0:
                    k0 = k
                    mm += c * MM_CAR
                    com = max(com, (len(t) - c) * MM_CAR)
                else:
                    mm += (len(t) if k0 < 0 else 0) * MM_CAR
            mm += bords_mm(l)
            if k0 >= 0:
                avant_com = max(avant_com, mm)
            mesures.append(0 if k0 >= 0 else mm)
        return max(max(mesures), avant_com + com + TROU_COM_MM if avant_com else 0) + (CADRE_SANS_NUM_MM if texte else CADRE_NUM_MM)
    sans_num = texte or len(lignes) < 2
    return max(len(l) * MM_CAR + bords_mm(l) for l in lignes) + (CADRE_SANS_NUM_MM if sans_num else CADRE_NUM_MM)


def candidats_papier(col):
    """Les cadres et dessins qui comptent dans une colonne (ce qui s'imprime : ni correction, ni sortie attendue, ni
    écran seul), dans l'ordre de la page (comme le moteur, candidatsPapier)."""
    out = []
    cands = col.tous(lambda e: (e.tag == 'pre' and set(e.classes()) & {'td-code', 'td-depart', 'td-console', 'td-sortie-exemple', 'td-erreur'})
                     or e.tag == 'svg' or ('td-q' in e.classes() and e.attrs.get('data-zone') == 'cadre' and 'data-largeur' in e.attrs))
    for x in cands:
        anc = [a for a in ancetres(x, col) if isinstance(a, Noeud)]
        if any(HORS_PAPIER & set(a.classes()) or a.attrs.get('data-support') == 'ecran' or 'hidden' in a.attrs
               or a.tag in ('template', 'script', 'svg', 'pre') for a in anc) or HORS_PAPIER & set(x.classes()) or 'hidden' in x.attrs:
            continue
        if x.attrs.get('data-support') == 'ecran':
            continue
        q = next((a for a in anc if 'td-q' in a.classes()), None)
        if 'td-depart' in x.classes() and q is not None and q.attrs.get('data-depart-papier') == 'non':
            continue
        out.append(x)
    return out


def largeur_col_contenu_mm(col):
    """La plus grande largeur connue dans une colonne."""
    return max([largeur_contenu_mm(x) for x in candidats_papier(col)] or [0])


def largeurs_contenu(c, place):
    """Les deux largeurs (mm) d'un côte à côte dont une colonne est à la largeur de son contenu, ou None."""
    cols = [e for e in c.enfants if isinstance(e, Noeud) and 'td-col' in e.classes()]
    if len(cols) != 2:
        return None
    k = 0 if cols[0].attrs.get('data-largeur-papier') == 'contenu' else 1 if cols[1].attrs.get('data-largeur-papier') == 'contenu' else -1
    if k < 0:
        return None
    w = largeur_col_contenu_mm(cols[k])
    if not w:
        return None
    place -= ECART_MM
    w = min(max(math.ceil(w + 1), COL_CONTENU_MIN_MM), place - min(COL_AUTRE_MIN_MM, 0.4 * place))
    return (w, place - w) if k == 0 else (place - w, w)


def largeur_mm(n):
    """Largeur sur papier (mm) à l'endroit du nœud n : 186 mm, ou la part de sa colonne."""
    chaine = list(ancetres(n, None))[::-1] + [n]
    w = PAGE_MM
    for x in chaine:
        if not isinstance(x, Noeud):
            continue
        par = x.parent
        lc = largeurs_contenu(par, w) if 'td-col' in x.classes() and par is not None and 'td-cote-a-cote' in par.classes() else None
        if lc:
            # une colonne à la largeur de son contenu (T261)
            cols = [e for e in par.enfants if isinstance(e, Noeud) and 'td-col' in e.classes()]
            w = lc[0 if cols.index(x) == 0 else 1]
        elif 'td-col' in x.classes() and par is not None and 'td-cote-a-cote' in par.classes():
            # sur papier, data-proportions-papier l'emporte (T250)
            p = PROPORTIONS.get(par.attrs.get('data-proportions-papier') or par.attrs.get('data-proportions', '1/2'), (1, 1))
            cols = [e for e in par.enfants if isinstance(e, Noeud) and 'td-col' in e.classes()]
            k = cols.index(x) if x in cols else 0
            w = (w - ECART_MM) * p[0 if k == 0 else 1] / sum(p)
        elif par is not None and ('td-colonnes' in par.classes() or 'td-grille-reponses' in par.classes()):
            nc = int(par.attrs.get('data-colonnes', '2' if 'td-colonnes' in par.classes() else '3'))
            w = (w - ECART_MM * (nc - 1)) / nc
    return w


def capacite(n, numeros=True):
    """Caractères de code qui tiennent sur une ligne, sur papier, à l'endroit du nœud n."""
    return int((largeur_mm(n) - (CADRE_NUM_MM if numeros else CADRE_MM)) / MM_CAR)


def controler_mise_en_page(lu):
    """Erreurs d'écriture des moyens de mise en page (T140) et lignes de code trop longues pour leur colonne."""
    err = []
    r = lu.racine
    for c in r.tous(classe('td-cote-a-cote')):
        cols = [e for e in c.enfants if isinstance(e, Noeud)]
        if len(cols) != 2 or not all(e.tag == 'div' and 'td-col' in e.classes() for e in cols):
            err.append("td-cote-a-cote : il faut exactement deux blocs div.td-col (et rien d'autre) ; trouvé : "
                       + ', '.join(e.tag + '.' + '.'.join(e.classes()) for e in cols))
        for nom in ('data-proportions', 'data-proportions-papier'):
            v = c.attrs.get(nom)
            if v is not None and v not in PROPORTIONS:
                err.append(f'{nom}="{v}" inconnu (permis : {", ".join(PROPORTIONS)})')
    # data-verbe-papier (T472) : un span de texte simple, hors d'un code, avec le mot du papier
    for x in r.tous(lambda e: 'data-verbe-papier' in e.attrs):
        v = (x.attrs['data-verbe-papier'] or '').strip()
        dans = [a for a in ancetres(x, None) if isinstance(a, Noeud) and (a.tag in ('pre', 'code', 'kbd', 'samp', 'h1') or 'data-consigne-papier' in a.attrs)]
        if x.tag != 'span' or not v or not x.texte().strip() or any(isinstance(e, Noeud) for e in x.enfants) or dans:
            err.append(f'data-verbe-papier="{v}" : à écrire sur un span autour du mot seul, sans balise dedans, hors du code, du '
                       'titre de la page et d\'une consigne qui a déjà data-consigne-papier : <span data-verbe-papier="Donner">Donne</span>')
    # data-largeur-papier (T250, T261) : « pleine » sur une figure ; « contenu » sur une colonne (une seule des deux, sans
    # data-proportions-papier), sur un cadre de code ou une console
    for x in r.tous(lambda e: 'data-largeur-papier' in e.attrs):
        v, cl = x.attrs['data-largeur-papier'], set(x.classes())
        if v == 'pleine' and x.tag == 'figure' and 'td-schema' in cl:
            continue
        if v == 'pleine' and 'td-q' in cl and x.attrs.get('data-type') == 'courte':
            continue                    # T265 : la ligne d'écriture sur toute la largeur de sa colonne
        if v == 'contenu' and x.tag == 'pre' and cl & {'td-code', 'td-console', 'td-sortie-exemple'}:
            continue
        if v == 'contenu' and 'td-col' in cl and x.parent is not None and 'td-cote-a-cote' in x.parent.classes():
            par = x.parent
            cols = [e for e in par.enfants if isinstance(e, Noeud) and 'td-col' in e.classes()]
            if all(e.attrs.get('data-largeur-papier') == 'contenu' for e in cols):
                err.append('data-largeur-papier="contenu" sur les deux colonnes d\'un côte à côte : une seule prend la largeur de son contenu')
            elif 'data-proportions-papier' in par.attrs:
                err.append('data-largeur-papier="contenu" et data-proportions-papier sur le même côte à côte : choisir l\'un ou l\'autre')
            elif not largeur_col_contenu_mm(x):
                err.append('data-largeur-papier="contenu" sur une colonne sans code, console ni dessin de largeur connue '
                           '(svg à width en px, cadre à data-largeur) : rien à mesurer')
            continue
        err.append(f'data-largeur-papier="{v}" sur {x.tag}.{".".join(x.classes())} : « pleine » sur figure.td-schema ou une question courte ; « contenu » '
                   'sur un div.td-col de côte à côte, un pre.td-code ou une console')
    # T268 : une question bonus du tronc imprimée porte le coffre à côté de son numéro ; la feuille doit dire ce qu'il veut
    # dire : <span class="td-legende-bonus"></span> (le moteur la remplit) ou « Question marquée ★ » déjà écrit
    def bonus_papier(e):
        if 'td-q' not in e.classes() or e.attrs.get('data-support') == 'ecran' or 'data-bonus' not in e.attrs:
            return False
        return not any('td-aller-plus-loin' in a.classes() for a in ancetres(e, None) if isinstance(a, Noeud))
    if any(True for _ in r.tous(bonus_papier)):
        legende = any(True for _ in r.tous(classe('td-legende-bonus'))) or re.search('Question marquée[\\s' + chr(0xA0) + ']*' + chr(0x2605), r.texte())
        if not legende:
            err.append('note : question bonus du tronc imprimée (data-bonus) sans légende du coffre : le moteur écrit alors « bonus » '
                       'en toutes lettres à côté du coffre sur papier ; pour le coffre seul, poser <span class="td-legende-bonus"></span> '
                       '(dans « Dans la séance », par exemple), que le moteur remplit')
    for x in r.tous(lambda e: 'data-disposition' in e.attrs):
        if x.attrs['data-disposition'] != 'ligne' or 'td-schema' not in x.classes():
            err.append(f'data-disposition="{x.attrs["data-disposition"]}" : seulement « ligne », sur une figure.td-schema à plusieurs dessins')
    # data-equilibre (T250) : la dernière zone qui grandit a cinq blocs au plus entre sa consigne et sa réponse (T261)
    for c in r.tous(lambda e: 'data-equilibre' in e.attrs):
        for col in ([e for e in c.enfants if isinstance(e, Noeud) and 'td-col' in e.classes()] or [c]):
            imprimes = [e for e in col.enfants if isinstance(e, Noeud) and e.tag not in ('script', 'template')
                        and e.attrs.get('data-support') != 'ecran' and 'hidden' not in e.attrs and not HORS_PAPIER & set(e.classes())]
            if not imprimes or imprimes[-1].attrs.get('data-type') != 'libre':
                continue
            q = imprimes[-1]
            enf = [e for e in q.enfants if isinstance(e, Noeud)]
            i = next((k for k, e in enumerate(enf) if 'td-consigne' in e.classes()), None)
            if i is None:
                continue
            blocs = [e for e in enf[i + 1:] if e.tag not in ('script', 'template') and not HORS_PAPIER & set(e.classes())
                     and e.attrs.get('data-support') != 'ecran' and 'hidden' not in e.attrs]
            if len(blocs) > 5:
                err.append(f'{q.attrs.get("id", "")} : {len(blocs)} blocs entre la consigne et la réponse, dans la zone que data-equilibre '
                           'fait grandir : 5 au plus (le 6e passerait sous la réponse) ; regrouper deux paragraphes, ou un bloc avant la question')
    for c in r.tous(lambda x: 'data-proportions-papier' in x.attrs and 'td-cote-a-cote' not in x.classes()):
        if 'td-automatismes' not in c.classes() or c.attrs['data-proportions-papier'] not in PROPORTIONS:
            err.append(f'data-proportions-papier="{c.attrs["data-proportions-papier"]}" : sur un div.td-cote-a-cote (ou un bloc '
                       f'd\'automatismes qui porte sa figure), avec une valeur de data-proportions ({", ".join(PROPORTIONS)})')
    for c in r.tous(lambda x: 'td-colonnes' in x.classes() or 'td-grille-reponses' in x.classes()):
        nom = 'td-colonnes' if 'td-colonnes' in c.classes() else 'td-grille-reponses'
        v = c.attrs.get('data-colonnes')
        permis = ('2', '3') if nom == 'td-colonnes' else ('2', '3', '4', '5', '6')
        if v is not None and v not in permis:
            err.append(f'{nom} : data-colonnes="{v}" (permis : {", ".join(permis)})')
        if nom == 'td-grille-reponses':
            for q in c.enfants:
                if isinstance(q, Noeud) and q.tag not in ('script', 'template') and not ('td-q' in q.classes() and q.attrs.get('data-type') == 'courte'):
                    err.append(f'td-grille-reponses : seulement des questions « courte » (trouvé {q.tag} {q.attrs.get("id", "")})')
    for e in r.tous(classe('td-encadre')):
        if e.attrs.get('data-genre', 'rappel') not in GENRES:
            err.append(f'td-encadre : data-genre="{e.attrs.get("data-genre")}" (permis : {", ".join(sorted(GENRES))})')
    for e in r.tous(lambda x: 'data-saut' in x.attrs):
        if e.attrs['data-saut'] not in ('avant', 'apres'):
            err.append(f'data-saut="{e.attrs["data-saut"]}" (permis : avant, apres)')
    # T177 : les attributs du moteur, bien écrits
    for q in r.tous(lambda x: 'td-q' in x.classes() and 'data-type' in x.attrs):
        qid = q.attrs.get('id', '')
        c = q.attrs.get('data-comparer')
        if c is not None and c not in ('texte', 'code', 'exact', 'commande', 'liste', 'ensemble'):
            err.append(f'{qid} : data-comparer="{c}" (permis : texte, code, exact, commande, liste, ensemble)')
        if c in ('liste', 'ensemble') and q.attrs.get('data-type') != 'courte':
            err.append(f'{qid} : data-comparer="{c}" ne sert qu\'à une question « courte »')
        # (data-largeur d'une question « trous » est la largeur des cases, en caractères : T123b ; rien à voir)
        for nom in ('data-hauteur', 'data-largeur'):
            v = q.attrs.get(nom)
            if v is not None and q.attrs.get('data-zone') == 'cadre':
                try:
                    if not 10 <= float(v) <= (260 if nom == 'data-hauteur' else 186):
                        raise ValueError
                except ValueError:
                    err.append(f'{qid} : {nom}="{v}" (en mm : 10 à {260 if nom == "data-hauteur" else 186})')
    for x in r.tous(lambda x: 'data-tolerer' in x.attrs):
        mots = x.attrs['data-tolerer'].split()
        if not mots or any(m not in ('casse', 'accord') for m in mots):
            err.append(f'data-tolerer="{x.attrs["data-tolerer"]}" (permis : casse, accord)')
    # T510 : data-fichiers, les fichiers sans extension du mode « commande »
    for x in r.tous(lambda x: 'data-fichiers' in x.attrs):
        noms = (x.attrs['data-fichiers'] or '').split('|')
        if any(not n or n != n.strip() or '/' in n for n in noms):
            err.append(f'data-fichiers="{x.attrs["data-fichiers"]}" (des noms de fichiers séparés par « | », sans « / » ni espace autour)')
        if not any(q.attrs.get('data-comparer') == 'commande' for q in [x, *x.tous(lambda q: True)]):
            err.append(f'data-fichiers="{x.attrs["data-fichiers"]}" ne sert qu\'à une question data-comparer="commande"')
    for x in r.tous(lambda x: 'data-seuils' in x.attrs):
        v = x.attrs['data-seuils'].split()
        if len(v) != 2 or not all(m.isdigit() and int(m) > 0 for m in v) or int(v[0]) > int(v[1]):
            err.append(f'data-seuils="{x.attrs["data-seuils"]}" (deux entiers, le premier au plus égal au second : « 1 2 »)')
    for x in r.tous(lambda x: 'data-pages-cible' in x.attrs):
        if x.attrs['data-pages-cible'] not in ('1', '2', '3', '4', '5', '6'):
            err.append(f'data-pages-cible="{x.attrs["data-pages-cible"]}" (un nombre de pages : 1 à 6)')
    for x in r.tous(lambda x: 'data-papier' in x.attrs):
        if x.attrs['data-papier'] != 'non' or 'td' not in x.classes():
            err.append(f'data-papier="{x.attrs["data-papier"]}" : seulement data-papier="non", sur <main class="td"> (une feuille sans papier)')
    for q in r.tous(lambda x: 'td-q' in x.classes() and x.attrs.get('data-type') == 'erreur'):
        for nom, permis in (('data-erreur', ('dessous',)), ('data-cote-reponse', ('gauche', 'dessous'))):
            if nom in q.attrs and q.attrs[nom] not in permis:
                err.append(f'{q.attrs.get("id", "")} : {nom}="{q.attrs[nom]}" (permis : {", ".join(permis)})')
        if 'data-proportions' in q.attrs and q.attrs['data-proportions'] not in PROPORTIONS:
            err.append(f'{q.attrs.get("id", "")} : data-proportions="{q.attrs["data-proportions"]}" inconnu')
    for b in r.tous(classe('td-automatismes')):
        for q in b.enfants:
            if isinstance(q, Noeud) and q.tag not in ('script', 'template', 'figure', 'svg', 'p') and 'td-schema' not in q.classes() \
                    and not ('td-q' in q.classes() and q.attrs.get('data-type') in ('courte', 'qcu', 'cases', 'libre')):
                err.append(f'td-automatismes : seulement sa figure, un paragraphe et des questions courte, qcu, cases ou libre (trouvé {q.tag} {q.attrs.get("id", "")})')
    for e in r.tous(lambda x: x.tag == 'section' and 'td-exercice' in x.classes()):
        if not any(isinstance(h, Noeud) and h.tag == 'h3' and 'td-exercice-titre' in h.classes() for h in e.enfants):
            err.append('section.td-exercice sans titre h3.td-exercice-titre')
    # le code dans une colonne : chaque ligne doit tenir sur papier (sinon elle passe à la ligne, illisible)
    dans = lambda x: any(isinstance(a, Noeud) and (CONTENEURS & set(a.classes())) for a in ancetres(x, None))
    for pre in r.tous(lambda x: x.tag == 'pre' and ('td-code' in x.classes() or 'td-depart' in x.classes()) and dans(x)):
        if any(isinstance(a, Noeud) and ('td-correction' in a.classes() or 'td-options' in a.classes()) for a in ancetres(pre, None)):
            continue
        q = next((a for a in ancetres(pre, None) if isinstance(a, Noeud) and 'td-q' in a.classes()), None)
        if q is not None and q.attrs.get('data-type') == 'trous':
            continue                    # les cases d'un code à trous s'élargissent : imprimer-td.py le mesure
        if q is not None and 'td-depart' in pre.classes() and q.attrs.get('data-depart-papier') == 'non':
            continue
        # sans numéros de ligne : data-numeros="non", un texte (data-langage="texte") ou une seule ligne (comme le moteur)
        num = not (pre.attrs.get('data-numeros') == 'non' or attribut_herite(pre, 'data-langage', 'python') == 'texte'
                   or len(code_de(pre.texte()).rstrip().split('\n')) < 2)
        place = largeur_mm(pre) - (CADRE_NUM_MM if num else CADRE_MM)
        for i, l in enumerate(code_de(pre.texte()).rstrip().replace('\t', '    ').split('\n'), 1):
            # T261 : chaque niveau d'indentation ajoute son filet (0,3 à 0,7 mm) à la largeur des caractères
            if len(l.rstrip()) * MM_CAR + bords_mm(l) > place:
                cap = int((place - bords_mm(l)) / MM_CAR)
                err.append(f'ligne {i} de code ({len(l.rstrip())} caractères) trop longue pour sa colonne : {cap} au plus sur papier, à ce retrait '
                           f'(« {l.strip()[:40]} ») ; élargir la colonne (data-proportions), data-numeros="non", ou couper la ligne')
    # une console (sortie, extrait de terminal) dans une colonne passe à la ligne si elle est trop large : illisible
    for pre in r.tous(lambda x: x.tag == 'pre' and ('td-sortie-exemple' in x.classes() or 'td-console' in x.classes()) and dans(x)):
        cap = int((largeur_mm(pre) - CADRE_CONSOLE_MM) / MM_CAR)
        for i, l in enumerate(code_de(pre.texte()).rstrip().split('\n'), 1):
            if len(l.rstrip()) > cap:
                err.append(f'ligne {i} de la console ({len(l.rstrip())} caractères) trop longue pour sa colonne : {cap} au plus sur papier '
                           f'(« {l.strip()[:40]} ») ; élargir la colonne (data-proportions)')
    return err


def ancetres(n, jusqua):
    a = n.parent
    while a is not None and a is not jusqua:
        yield a
        a = a.parent


def tableau_capacites():
    """Le tableau « Combien de caractères de code tiennent dans une colonne » de MISE-EN-PAGE.md, écrit par l'outil
    (les mêmes constantes que le contrôle des lignes ; vérifié dans le navigateur par tester-moteur.py, T261)."""
    cols = [('toute la largeur', None)] + [(k, v) for k, v in sorted(PROPORTIONS.items(), key=lambda kv: -kv[1][0] / sum(kv[1]))]
    lignes = ['| Colonne | ' + ' | '.join(c for c, _ in cols) + ' |', '|---' * (len(cols) + 1) + '|']
    for nom, num in (('avec numéros de ligne', True), ('sans numéros (`data-numeros="non"`, texte, une seule ligne)', False)):
        cases = []
        for _, p in cols:
            w = PAGE_MM if p is None else (PAGE_MM - ECART_MM) * p[0] / sum(p)
            n = int((w - (CADRE_NUM_MM if num else CADRE_MM)) / MM_CAR)
            cases.append(str(min(n, 80)))      # 80 caractères au plus par ligne en A4 (CLAUDE.md, § 5), même si davantage tiennent
        lignes.append(f'| {nom} | ' + ' | '.join(cases) + ' |')
    return '\n'.join(lignes)


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == '--capacites':
        print(tableau_capacites())
        sys.exit(0)
    if len(sys.argv) == 3 and sys.argv[1] == '--erreur':
        # le message à copier dans pre.td-erreur, au format du moteur
        rc, out, err = lancer(open(sys.argv[2], encoding='utf-8').read(), os.path.basename(sys.argv[2]))
        sys.stdout.write(err or 'Aucune erreur : ce programme marche.\n')
        sys.exit(0)
    total = 0
    for chemin in sys.argv[1:]:
        n, err, notes = verifier(chemin)
        print(f'{chemin} : {n} questions, {"tout est juste" if not err else str(len(err)) + " problème(s)"}')
        for e in err:
            print('  -', e)
        for x in notes:
            print('  (note)', x)
        total += len(err)
    print(sys.version.split()[0])
    sys.exit(1 if total else 0)
