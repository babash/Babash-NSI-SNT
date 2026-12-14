#!/usr/bin/env python3
"""Une réponse imprimée ou affichée ailleurs sur la même feuille (C21 ; méthode du Gardien, docs/GARDIEN.md, T267).

Pour chaque question d'une feuille, on prend ses réponses courtes (la première écriture acceptée d'une question
« courte », de chaque case d'un code à trous, de la ligne corrigée d'un « Trouve l'erreur », et l'option juste d'un
choix quand elle est courte), puis on les cherche dans tout le reste de la feuille, corrections exclues :
- les consignes, les retours (texte affiché, sans l'attribut data-si), les coups de pouce, les options et leurs
  retours, les codes affichés (cases vidées), les sorties attendues, les messages des tests cachés d'une question
  d'une AUTRE question ;
- les retours et les coups de pouce de la question elle-même (un retour ne donne jamais la réponse) ;
- hors des questions : « À retenir », les exemples résolus, les légendes et les descriptions des dessins
  (<title>), l'en-tête, « Je sais… ».
Chaque occurrence est imprimée avec son contexte, pour être relue : un « À retenir » ou un exemple résolu peut
contenir une valeur sans donner la réponse ; une consigne, un retour ou un coup de pouce, non.

Une réponse d'un ou deux caractères (« 3 », « A », « 12 ») se trouve des centaines de fois sans rapport : elle n'est
que comptée ; --tout montre chaque occurrence, à relire (T269 : toutes relues pour les cinq feuilles).

Usage : python3 -I source/reponses-ailleurs.py [--tout] [page.html …]   (par défaut : les cinq feuilles)
Sortie : une ligne par occurrence ; le code de retour est 0 (c'est une aide à la relecture, pas un refus),
sauf avec --connues : 1 si une occurrence n'est pas dans la liste CONNUES ci-dessous (relue et admise).
"""
import html.parser, os, re, sys, unicodedata

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAGES = ['arbre/index.html', 'arbre/feuille-2.html', 'arbre/feuille-3.html', 'abr/index.html', 'abr/feuille-2.html']
VIDES = {'area', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'wbr', 'path', 'circle', 'rect',
         'line', 'polyline', 'polygon', 'ellipse', 'use'}

# Occurrences relues et admises (page, numéro écran, source, réponse) : la raison est dite à côté.
CONNUES = {}


class N:
    def __init__(self, tag, attrs, parent):
        self.tag, self.a, self.parent, self.enf = tag, dict(attrs), parent, []

    def classes(self):
        return (self.a.get('class') or '').split()

    def texte(self, sauf=lambda n: False):
        out = []
        for e in self.enf:
            if isinstance(e, str):
                out.append(e)
            elif not sauf(e):
                out.append(e.texte(sauf))
        return ''.join(out)

    def tous(self):
        for e in self.enf:
            if isinstance(e, N):
                yield e
                yield from e.tous()


class Arbre(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = self.cur = N('#', {}, None)

    def handle_starttag(self, tag, attrs):
        n = N(tag, attrs, self.cur)
        self.cur.enf.append(n)
        if tag not in VIDES:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.enf.append(N(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, d):
        self.cur.enf.append(d)


def norm(s):
    s = unicodedata.normalize('NFKD', s.replace('œ', 'oe').replace('Œ', 'OE'))
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace('’', "'").replace(' ', ' ').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def jetons(s):
    return re.findall(r"[a-z0-9_.]+|[^\sa-z0-9_.,;:()\[\]'\"«»?!]", norm(s))


def premiere(alts):
    return alts.split('|')[0].strip()


def est_correction(n):
    return 'td-correction' in n.classes() or n.tag in ('script', 'style') and 'td-tests' not in n.classes()


def decouper_trous(l):
    """comme decouperTrous du moteur : [texte, case, texte, case, …, texte]"""
    out, debut = [], 0
    while True:
        k = l.find('[[', debut)
        if k < 0:
            break
        if k + 2 < len(l) and l[k + 2] == '[' and k > 0 and re.match(r'[\w)\]]', l[k - 1]):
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
    out.append(l[debut:])
    return out


def cases_de(code):
    return [m for l in code.split('\n') for i, m in enumerate(decouper_trous(l)) if i % 2]


def sans_trous(code):
    return '\n'.join(''.join(m if i % 2 == 0 else ' … ' for i, m in enumerate(decouper_trous(l))) for l in code.split('\n'))


def analyser(chemin):
    a = Arbre()
    a.feed(open(chemin, encoding='utf-8').read())
    main = next(n for n in a.racine.tous() if n.tag == 'main')
    e0 = int(main.a.get('data-premiere-question', '1'))
    p0 = int(main.a.get('data-premiere-question-papier', e0))
    qs, ne, np_ = [], e0, p0
    for n in main.tous():
        if n.tag == 'section' and 'td-q' in n.classes() and n.a.get('data-type'):
            sup = n.a.get('data-support')
            num = {'e': None, 'p': None}
            if sup != 'papier':
                num['e'], ne = ne, ne + 1
            if sup != 'ecran':
                num['p'], np_ = np_, np_ + 1
            qs.append((n, num))
    # les textes, chacun avec sa source
    textes = []
    dans_q = {}
    for q, num in qs:
        for d in q.tous():
            dans_q[id(d)] = (q, num)

    def nom(num):
        return 'Q%s' % (num['e'] if num['e'] is not None else str(num['p']) + ' (papier)')

    for q, num in qs:
        qn = nom(num)
        for d in q.tous():
            if any(est_correction(x) for x in ancetres(d, q)) or est_correction(d):
                continue
            c = d.classes()
            if d.tag == 'p' and 'td-consigne' in c:
                textes.append((q, 'consigne de ' + qn, d.texte()))
            elif d.tag == 'p' and 'td-retour' in c:
                textes.append((q, 'retour de ' + qn, d.texte()))
            elif d.tag == 'p' and 'td-aide' in c:
                textes.append((q, 'coup de pouce de ' + qn, d.texte()))
            elif d.tag == 'li' and d.parent is not None and 'td-options' in d.parent.classes():
                textes.append((q, 'option de ' + qn, d.texte()))
                if d.a.get('data-retour'):
                    textes.append((q, "retour d'option de " + qn, d.a['data-retour']))
            elif d.tag == 'pre':
                genre = 'code' if 'td-code' in c else 'attendu' if 'td-attendu' in c else 'message' if 'td-erreur' in c \
                    else 'départ' if 'td-depart' in c else 'pre'
                textes.append((q, genre + ' de ' + qn, sans_trous(d.texte())))
            elif d.tag == 'script' and 'td-tests' in c:
                textes.append((q, 'tests de ' + qn, ' '.join(re.findall(r'"([^"]*)"\s*$', d.texte(), re.M))))
            elif d.tag in ('title', 'figcaption'):
                textes.append((q, 'dessin de ' + qn, d.texte()))
            elif d.tag in ('p', 'li') and not d.classes():
                if not any(x.tag in ('p', 'li', 'pre') for x in ancetres(d, q)):
                    textes.append((q, 'texte de ' + qn, d.texte()))
    # hors des questions : les blocs de texte de premier niveau (p, li, pre, figcaption, title, th, td)
    for d in main.tous():
        if id(d) in dans_q or d.tag in ('script', 'style', 'footer'):
            continue
        if any(est_correction(x) or x.tag in ('footer', 'script') for x in ancetres(d, main)) or est_correction(d):
            continue
        if d.tag in ('p', 'li', 'pre', 'figcaption', 'title', 'h2', 'h3', 'td', 'th') and \
                not any(x.tag in ('p', 'li', 'pre', 'figcaption', 'title', 'td', 'th') for x in ancetres(d, main)):
            if d.tag == 'title' and d.parent is not None and d.parent.tag != 'svg':
                continue
            zone = zone_de(d, main)
            textes.append((None, zone, d.texte()))
    return qs, textes, nom


def ancetres(d, haut):
    x = d.parent
    while x is not None and x is not haut:
        yield x
        x = x.parent


def zone_de(d, main):
    for x in [d] + list(ancetres(d, main)):
        c = x.classes()
        if 'td-encadre' in c and x.a.get('data-genre') == 'retenir':
            return '« À retenir »'
        if 'td-criteres' in c:
            return '« Je sais… »'
        if x.tag == 'header':
            return "l'en-tête"
        if 'td-schema' in c:
            return 'un dessin'
    t = norm(d.texte())
    if t.startswith('exemple resolu'):
        return 'un exemple résolu'
    return 'le texte hors des questions'


def reponses(q):
    t = q.a.get('data-type')
    out = []
    if t == 'courte' and q.a.get('data-reponse'):
        out.append(('valeur', premiere(q.a['data-reponse']), q.a.get('data-comparer') == 'liste'))
    elif t == 'trous':
        pre = next((d for d in q.tous() if d.tag == 'pre' and 'td-code' in d.classes()), None)
        if pre is not None:
            for m in cases_de(pre.texte()):
                out.append(('case', premiere(m), False))
    elif t == 'erreur' and q.a.get('data-reponse'):
        out.append(('ligne corrigée', premiere(q.a['data-reponse']), False))
    elif t in ('qcu', 'cases'):
        for d in q.tous():
            if d.tag == 'li' and 'data-juste' in d.a:
                v = d.texte().strip()
                if len(v) <= 40:
                    out.append(('option juste', v, False))
    return out


def trouve(rep, liste, texte):
    if liste:
        r, tj = jetons(rep), jetons(texte)
        if not r:
            return False
        if len(r) == 1:
            return r[0] in tj
        return any(tj[i:i + len(r)] == r for i in range(len(tj) - len(r) + 1))
    r = norm(rep)
    if re.fullmatch(r'[\w.]+', r):                  # un mot, un nombre, un nom : entier, pas dans un autre
        return re.search(r'(?<![\w.])' + re.escape(r) + r'(?![\w])', norm(texte)) is not None
    return re.sub(r'\s', '', r) in re.sub(r'\s', '', norm(texte))


def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    tout = '--tout' in sys.argv
    pages = args or [os.path.join(RACINE, p) for p in PAGES]
    total = petits = 0
    for chemin in pages:
        qs, textes, nom = analyser(chemin)
        court = os.path.relpath(chemin, RACINE)
        print('== %s : %d questions, %d textes' % (court, len(qs), len(textes)))
        for q, num in qs:
            cons = ' '.join(d.texte() for d in q.tous() if d.tag == 'p' and 'td-consigne' in d.classes())
            vues = set()
            for genre, rep, liste in reponses(q):
                if not rep or rep in ('...',) or rep in vues:
                    continue
                vues.add(rep)
                petit = len(jetons(rep)) == 1 and len(jetons(rep)[0]) <= 2
                for proprio, source, texte in textes:
                    if proprio is q and not source.startswith(('retour', 'coup de pouce', "retour d'option")):
                        continue
                    if not trouve(rep, liste, texte):
                        continue
                    if petit and not tout:
                        petits += 1
                        continue
                    total += 1
                    t = re.sub(r'\s+', ' ', texte).strip()
                    print('  %s (%s « %s ») : dans %s : « %s »' % (nom(num), genre, rep, source, t[:160]))
    print('%d occurrences à relire' % total + ('' if tout else
          ' (et %d d\'une réponse d\'un ou deux caractères, montrées avec --tout)' % petits))


if __name__ == '__main__':
    main()
