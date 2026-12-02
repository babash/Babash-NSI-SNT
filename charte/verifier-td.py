#!/usr/bin/env python3
"""Vérifie une page de TD en ligne : chaque programme est exécuté pour de vrai.

Usage : python3 -I charte/verifier-td.py chemin/vers/td.html [autre.html…]
        python3 -I charte/verifier-td.py --erreur taxi.py   (le message à copier)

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

Ajouts du 21/11, T123c :
- les tests cachés (script.td-tests) d'une question « code » sont exécutés après chaque correction,
  comme dans le moteur (leurs print n'entrent pas dans la sortie comparée) ;
- data-langage est lu d'abord sur le <pre> du code, puis sur la question et la page ;
- comme dans le moteur, l'invite d'input() (le texte entre les parenthèses) n'entre pas
  dans la sortie comparée : pre.td-attendu ne contient que ce qu'affiche print.
"""
import html.parser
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
    erreurs += ['mise en page : ' + e for e in controler_mise_en_page(lu)]
    return n, erreurs, notes


# ── Mise en page déclarée (T140) : attributs bien écrits, et code qui tient dans sa colonne sur papier ──
PROPORTIONS = {'1/2': (1, 1), '1/3': (1, 2), '2/3': (2, 1), '2/5': (2, 3), '3/5': (3, 2), '1/4': (1, 3), '3/4': (3, 1)}
GENRES = {'retenir', 'rappel', 'methode', 'attention', 'exemple'}
PAGE_MM, ECART_MM, MM_CAR = 186, 6, 2.117          # largeur utile A4 ; entre deux colonnes ; un caractère de code à 10 pt
CADRE_NUM_MM, CADRE_MM = 14.3, 4.1                 # cadre d'un code, avec ou sans ses numéros de ligne
CADRE_CONSOLE_MM = 6.0                              # cadre d'une console (trait gauche, marges)
CONTENEURS = {'td-cote-a-cote', 'td-colonnes', 'td-grille-reponses'}


def largeur_mm(n):
    """Largeur sur papier (mm) à l'endroit du nœud n : 186 mm, ou la part de sa colonne."""
    chaine = list(ancetres(n, None))[::-1] + [n]
    w = PAGE_MM
    for x in chaine:
        if not isinstance(x, Noeud):
            continue
        par = x.parent
        if 'td-col' in x.classes() and par is not None and 'td-cote-a-cote' in par.classes():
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
        cap = capacite(pre, pre.attrs.get('data-numeros') != 'non')
        for i, l in enumerate(code_de(pre.texte()).rstrip().split('\n'), 1):
            if len(l.rstrip()) > cap:
                err.append(f'ligne {i} de code ({len(l.rstrip())} caractères) trop longue pour sa colonne : {cap} au plus sur papier '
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


if __name__ == '__main__':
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
