#!/usr/bin/env python3
"""Inventaire d'homogénéité : les écarts de forme dans le texte affiché (Gardien, tâche hebdomadaire
« Homogénéisation »).

Usage (depuis la copie du dépôt) :
  python3 -I .github/gardien/homogeneite.py --depot site=DOSSIER [--depot quizz-nsi=DOSSIER]
      [--depot fiches-nsi=DOSSIER] [--noms] [--titres] [--exemples N [--regle CLÉ]] [--sous CHEMIN]
      [--json SORTIE.json]

Compte, par dépôt et par type de fichier, les écarts de FORME dans le texte affiché (jamais dans le
code, les scripts, les attributs ni les réponses) : typographie française, noms des collections,
titres des ressources. Il lit les pages (.html, .ejs, .njk, .hbs), le Markdown (.md) et les champs de
texte des fichiers JSON (titre, accroche, résumé, crédits…), sans les référentiels, les schémas, les
annales ni les paquets npm ; il ignore .git/, node_modules/, dist/, tests/, scripts/depots-renommes/,
.claude/… et les fichiers construits de la bibliothèque (donnees/bibliotheque*.json, jamais commités),
qui recopient les fiches : une copie où la bibliothèque a été construite les compterait deux fois.
  --noms          les variantes réellement écrites du nom de chaque collection, application ou
                  notion (par exemple le bloc « Fiches de révision », avec « FichesNSI », l'ancien nom) ;
  --titres        le titre (<title>, titre, front matter) et le h1 de chaque fichier ;
  --exemples N    N extraits par règle et par dépôt (--regle CLÉ : ceux d'une seule règle) ;
  --sous CHEMIN   seulement les fichiers dont le chemin commence par CHEMIN ;
  --json SORTIE   tout l'inventaire, avec les fichiers où se lit chaque variante.
Ne modifie rien : il lit les fichiers et n'écrit que le fichier de --json. Les chiffres de chaque
passage sont suivis dans coordination/homogeneisation.md du projet.
Code de sortie : 0 (un inventaire, pas un contrôle : aucun écart ne le fait échouer) ; 2 pour un usage
incorrect (--depot sans « = », dossier absent).
"""
import argparse, collections, html.parser, json, os, re, sys

NBSP = chr(0xA0); FINE = chr(0x202F); APO = chr(0x2019); ELL = chr(0x2026)
INSEC = NBSP + FINE
GO = chr(0xAB); GF = chr(0xBB)

HORS_TEXTE = {'script', 'style', 'code', 'pre', 'kbd', 'samp', 'textarea', 'svg', 'template', 'noscript', 'var', 'tt'}

class Texte(html.parser.HTMLParser):
    """Texte affiché d'une page, sans le code ni les scripts."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pile = []; self.morceaux = []; self.titre = None; self.h1 = None; self._cap = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hors = tag in HORS_TEXTE or 'hidden' in a
        cl = a.get('class') or ''
        if re.search(r'\b(console|code|td-code|editeur|erreur-python|cm-|hljs)\b', cl): hors = True
        if tag not in ('br', 'img', 'input', 'meta', 'link', 'hr', 'source', 'wbr', 'col', 'area', 'base', 'embed', 'track', 'param'):
            self.pile.append((tag, hors))
        if tag in ('title', 'h1') and getattr(self, 'titre' if tag == 'title' else 'h1') is None:
            self._cap = (tag, [])
    def handle_endtag(self, tag):
        for i in range(len(self.pile) - 1, -1, -1):
            if self.pile[i][0] == tag:
                del self.pile[i:]; break
        if self._cap and self._cap[0] == tag:
            v = re.sub(r'\s+', ' ', ''.join(self._cap[1])).strip()
            if tag == 'title': self.titre = v
            else: self.h1 = v
            self._cap = None
    def handle_data(self, d):
        if self._cap is not None: self._cap[1].append(d)
        if any(h for _, h in self.pile): 
            self.morceaux.append(' § ')   # du code au milieu d'une phrase
            return
        self.morceaux.append(d)

def texte_html(src):
    p = Texte()
    try: p.feed(src)
    except Exception: pass
    return ''.join(p.morceaux), p.titre, p.h1

def texte_md(src):
    src = re.sub(r'^---\n.*?\n---\n', '', src, flags=re.S)
    src = re.sub(r'```.*?```', ' § ', src, flags=re.S)
    src = re.sub(r'~~~.*?~~~', ' § ', src, flags=re.S)
    src = re.sub(r'<(script|style|pre|code)\b.*?</\1>', ' § ', src, flags=re.S)
    src = re.sub(r'`[^`\n]*`', ' § ', src)
    src = re.sub(r'\]\([^)]*\)', ']', src)
    src = re.sub(r'<[^>]+>', ' ', src)
    src = re.sub(r'https?://\S+', ' § ', src)
    return src

CLES_JSON_TEXTE = {'titre', 'accroche', 'resume', 'presentation', 'objectif', 'texte', 'enonce', 'question', 'feedback',
                   'retour', 'explication', 'libelle', 'description', 'sous_titre', 'consigne', 'indice', 'cours', 'intro',
                   'conclusion', 'nom', 'credits', 'note', 'etiquette', 'label', 'aide', 'coup_de_pouce', 'bilan', 'legende'}
def textes_json(o, cle=None, sortie=None):
    if sortie is None: sortie = []
    if isinstance(o, dict):
        for k, v in o.items(): textes_json(v, k, sortie)
    elif isinstance(o, list):
        for v in o: textes_json(v, cle, sortie)
    elif isinstance(o, str) and cle in CLES_JSON_TEXTE:
        s = re.sub(r'`[^`\n]*`', ' § ', o)
        s = re.sub(r'<(code|pre)\b.*?</\1>', ' § ', s, flags=re.S)
        s = re.sub(r'<[^>]+>', ' ', s)
        sortie.append(s)
    return sortie

REGLES = [
 # (clé, libellé, expression)
 ('guillemet_droit', 'guillemets droits "…" dans une phrase', re.compile(r'(?<![=\w(\[{§])"[^"\n§]{2,80}"(?![\w)\]}])')),
 ('guillemet_ouvrant_sans_insecable', '« sans espace insécable après', re.compile(GO + r'(?![' + INSEC + r'])')),
 ('guillemet_fermant_sans_insecable', '» sans espace insécable avant', re.compile(r'(?<![' + INSEC + r'])' + GF)),
 ('ponctuation_haute_espace_simple', 'espace simple (sécable) avant ; : ? !', re.compile(r'(?<=[\w»)' + APO + r']) [;:?!](?=\s|$)')),
 ('ponctuation_haute_collee', '; ? ! collé au mot', re.compile(r'(?<=[a-zàâçéèêëîïôûùüÿœ])[;?!](?=\s|$)')),
 ('apostrophe_droite', "apostrophe droite ' dans un mot", re.compile(r"(?<=[A-Za-zÀ-ÿ])'(?=[A-Za-zÀ-ÿ«])")),
 ('apostrophe_courbe', 'apostrophe courbe ’ dans un mot', re.compile(r'(?<=[A-Za-zÀ-ÿ])' + APO + r'(?=[A-Za-zÀ-ÿ«])')),
 ('trois_points', 'trois points ... au lieu de …', re.compile(r'(?<!\.)\.\.\.(?!\.)')),
 ('points_de_suspension', 'points de suspension … (caractère unique)', re.compile(ELL)),
 ('majuscule_sans_accent', 'majuscule sans accent (A retenir, Ecris, Etape…)', re.compile(r'(?:(?<=^)|(?<=[.!?»:]\s)|(?<=\n))(?:A (?=retenir|toi|ton|faire|noter|savoir|l[ae\'’]|chaque|partir|quoi|quel|vous|présent)|E(?=cri[st]|tape|tant|nonc|value|tudi|xécut(?!e\b)|galement|tat|lève|diteur|cran|preuve)|Ou (?=se |est |sont )|Ca )', re.M)),
 ('numero_de_chapitre', 'numéro de chapitre', re.compile(r'\b[Cc]hapitre\s+(?:\d+|[IVX]+\b|un\b|deux\b)')),
 ('nombre_unite_espace_simple', 'nombre et unité séparés par une espace simple', re.compile(r'\d (?:min(?:utes?)?|h|s|ms|pts?|points?|px|mm|cm|km|kg|Mo|Go|ko|octets?|bits?|%|€|pages?|questions?)\b')),
 ('tiret_double', 'double tiret -- ou tiret cadratin', re.compile(r'(?<![-<!])--(?![->])| — ')),
]

NOMS = collections.OrderedDict([
 ('Fiches de révision (collection, dépôt fiches-nsi)', re.compile(r'Fiches?[ -]?NSI\b|fiches?[ -]nsi\b|Fiches de r[ée]vision(?: de)? NSI|fiches de r[ée]vision(?: de)? NSI', re.I)),
 ('QuizzNSI (application, dépôt quizz-nsi)', re.compile(r'\bQuizz?[ -]?NSI\b|\bquizz?-nsi\b', re.I)),
 ('cours-quiz (type de ressource)', re.compile(r'\bcours[ -]quizz?\b', re.I)),
 ('quiz / quizz (mot)', re.compile(r'\bquizz?(?:es)?\b(?![ -]?nsi)', re.I)),
 ('Timeline (frise, dépôt timeline-nsi)', re.compile(r'\bTimeline[ -]?NSI\b|\btimeline-nsi\b|\bla Timeline\b|\bFrise chronologique[^.,;:]{0,25}|\bjeu de la frise\b', re.I)),
 ('SNT 1er jour (dépôt snt-premier-jour)', re.compile(r'\bSNT[ -]+(?:1er|premier)[ -]jour\b|\bsnt-premier-jour\b|\bSNT-1er-Jour\b', re.I)),
 ('Système d’exploitation humain (dépôt os-humain)', re.compile(r"Syst[èe]me d.exploitation humain|\bOS[ -]humain\b|\bos-humain\b", re.I)),
 ('Opération MIRAGE (dépôt mirage)', re.compile(r'Op[ée]ration MIRAGE|\bMIRAGE\b|\bMirage\b|TP[ -]commandes[ -]hacker', re.I)),
 ('Expédition Gombessa (dépôt gombessa)', re.compile(r'Exp[ée]dition Gombessa|\bGombessa\b', re.I)),
 ('Lagon Arena', re.compile(r'\bLagon[ -]?Arena\b', re.I)),
 ('Court-circuit', re.compile(r'\bCourt[ -]circuit\b', re.I)),
 ('Alien Python', re.compile(r'\bAlien[ -]?Python\b', re.I)),
 ('Calendrier des vacances', re.compile(r'\bCalendrier des vacances\b', re.I)),
 ('Hello GO', re.compile(r'\bHello[ -]?GO\b', re.I)),
 ('Site : Ressources NSI et SNT', re.compile(r'\bRessources (?:NSI|SNT)(?: et | ?/ ?| ?& ?|-)(?:NSI|SNT)\b', re.I)),
 ('Auteur affiché', re.compile(r'Babash\s*[-–—]\s*NSI Tani Malandi|Babash(?! - NSI Tani Malandi)\b(?!\.github|/)', re.I)),
 ('Mention IA', re.compile(r"[Cc]on[çc]ue?s? avec l.aide de l.IA|avec l.aide d.une IA|avec l.aide de l.intelligence artificielle|aide de l.IA", re.I)),
 ('Lien du dépôt', re.compile(r'Code source(?: sur GitHub)?|Voir sur GitHub|D[ée]p[ôo]t GitHub', re.I)),
 ('Notion : arbres binaires', re.compile(r"\b(?:[Ll]es |[Uu]n |[Ll].)?[Aa]rbres? binaires?(?! de recherche)\b")),
 ('Notion : arbres binaires de recherche', re.compile(r"\b(?:[Ll]es |[Uu]n |[Ll].)?(?:[Aa]rbres? binaires? de recherche|ABR\b|[Aa]rbres? de recherche)")),
 ('Notion : piles et files', re.compile(r"\b(?:[Ll]es )?[Pp]iles?(?: et |, | ?/ ?)(?:les )?[Ff]iles?\b")),
 ('Notion : POO', re.compile(r"\bPOO\b|[Pp]rogrammation orientée objets?|[Pp]rogrammation objet\b")),
 ('Notion : récursivité', re.compile(r"\b(?:[Ll]a )?[Rr][ée]cursivit[ée]\b|\b[Rr]écursion\b")),
 ('Notion : dictionnaires', re.compile(r"\b(?:[Ll]es )?[Dd]ictionnaires?\b")),
 ('Niveau : première', re.compile(r"\b1re\b|\b1ère\b|\b1ere\b|\b1<sup>|\b[Pp]remière\b(?= NSI|s?\b)")),
 ('Niveau : terminale', re.compile(r"\bTle\b|\bTale\b|\bTerm\b\.?|\b[Tt]erminales?\b")),
 ('Titres de parties (TD)', re.compile(r"[ÀA] retenir|Automatismes?|Je sais ?(?:…|\.\.\.)?|Pour aller plus loin|Je m.entra[îi]ne|Un coup de pouce|Coup de pouce|Pas encore\. R[ée]essaie\.?|L.essentiel\b|[ÀA] ton tour")),
])

EXCLUS = re.compile(r'(^|/)(node_modules|vendor|\.git|dist|__pycache__|tests?|scripts/depots-renommes|pyodide|\.claude|assets/fonts)(/|$)')

def genre(depot, rel):
    r = rel.replace('\\', '/')
    if depot == 'site':
        if r.startswith('donnees/ressources/'): return 'fiches de bibliothèque'
        if r.startswith('donnees/'): return 'données (vitrine, référentiels)'
        if re.match(r'(nsi-premiere|nsi-terminale|snt|pp|autres)/fichiers/', r):
            if re.search(r'/td-bac-|type-bac', r): return 'TD type bac'
            if re.search(r'/(cc-|controle)', r): return 'contrôles'
            return 'ressources (TD, TP, cours)'
        if r.startswith('qcm/'): return 'QCM Pronote'
        if r.startswith('calendrier/'): return 'Calendrier'
        if r.startswith(('docs/', 'charte/', 'supabase/')) or r.endswith('.md'): return 'documentation'
        return 'pages du site'
    if depot == 'quizz-nsi':
        if r.startswith('cours/') and r.endswith('.json'): return 'cours-quiz'
        if r.endswith('.md'): return 'documentation'
        return 'pages de l\'application'
    if depot == 'fiches-nsi':
        if r.startswith('content/'): return 'fiches de révision'
        if r.endswith('.md'): return 'documentation'
        return 'gabarits et pages'
    return 'autre'

def fichiers(racine):
    for d, ds, fs in os.walk(racine):
        ds[:] = [x for x in ds if not EXCLUS.search(os.path.relpath(os.path.join(d, x), racine).replace('\\', '/') + '/')]
        for f in fs:
            if f.endswith(('.html', '.md', '.json', '.ejs', '.njk', '.hbs')):
                yield os.path.join(d, f)

def lire(chemin, rel):
    try:
        with open(chemin, encoding='utf-8') as f: src = f.read()
    except Exception: return None, None, None
    if len(src) > 3_000_000: return None, None, None
    if rel.endswith('.json'):
        if rel.endswith(('package.json', 'package-lock.json')) or '/schema/' in rel or 'referentiels/' in rel or '/annales/' in rel: return None, None, None
        if re.fullmatch(r'donnees/bibliotheque[^/]*\.json', rel): return None, None, None   # construits, recopient les fiches
        try: o = json.loads(src)
        except Exception: return None, None, None
        t = None
        if isinstance(o, dict): t = o.get('titre')
        return '\n'.join(textes_json(o)), t if isinstance(t, str) else None, None
    if rel.endswith('.md'):
        m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', src, re.M) or re.search(r'^#\s+(.+)$', src, re.M)
        return texte_md(src), m.group(1).strip() if m else None, None
    return texte_html(src)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--depot', action='append', required=True, metavar='NOM=DOSSIER',
                    help='un dépôt à inventorier : son nom (site, quizz-nsi, fiches-nsi) et sa copie ; plusieurs fois')
    ap.add_argument('--json', metavar='SORTIE', help="écrire tout l'inventaire dans ce fichier JSON")
    ap.add_argument('--exemples', type=int, default=0, metavar='N', help='N extraits par règle et par dépôt')
    ap.add_argument('--noms', action='store_true', help='les variantes écrites de chaque nom')
    ap.add_argument('--titres', action='store_true', help='le titre et le h1 de chaque fichier')
    ap.add_argument('--regle', metavar='CLÉ', help='avec --exemples : les extraits d\'une seule règle')
    ap.add_argument('--sous', metavar='CHEMIN', help='seulement les fichiers dont le chemin commence par CHEMIN')
    a = ap.parse_args()
    for dep in a.depot:
        if '=' not in dep: ap.error('--depot %s : écrire NOM=DOSSIER, par exemple site=.' % dep)
        if not os.path.isdir(dep.split('=', 1)[1]): ap.error('--depot %s : ce dossier n\'existe pas' % dep)
    compte = collections.defaultdict(collections.Counter)   # (dépôt, genre) -> règle -> n
    ex = collections.defaultdict(list)
    noms = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # chose -> variante -> dépôt
    nomsf = collections.defaultdict(lambda: collections.defaultdict(set))
    titres = []
    nfich = collections.Counter()
    for dep in a.depot:
        nom, racine = dep.split('=', 1)
        for ch in sorted(fichiers(racine)):
            rel = os.path.relpath(ch, racine).replace('\\', '/')
            if a.sous and not rel.startswith(a.sous): continue
            t, titre, h1 = lire(ch, rel)
            if t is None: continue
            g = genre(nom, rel); nfich[(nom, g)] += 1
            if titre or h1: titres.append((nom, rel, titre, h1))
            for cle, lib, rx in REGLES:
                for m in rx.finditer(t):
                    compte[(nom, g)][cle] += 1
                    if a.exemples and (not a.regle or a.regle == cle) and len(ex[(cle, nom)]) < a.exemples:
                        s = t[max(0, m.start() - 35):m.end() + 35].replace('\n', ' ').replace(NBSP, '⍽').replace(FINE, '⍽')
                        ex[(cle, nom)].append(f'{rel}: …{s}…')
            for chose, rx in NOMS.items():
                for m in rx.finditer(t):
                    v = re.sub(r'\s+', ' ', m.group(0).replace(NBSP, ' ').replace(APO, "'")).strip()
                    noms[chose][v][nom] += 1; nomsf[chose][v].add(f'{nom}:{rel}')
    regles = [c for c, _, _ in REGLES]
    print('ÉCARTS PAR DÉPÔT ET PAR TYPE (occurrences dans le texte affiché, hors code)')
    for (nom, g) in sorted(compte.keys() | nfich.keys()):
        c = compte[(nom, g)]
        print(f'\n{nom} / {g} ({nfich[(nom, g)]} fichiers)')
        for r in regles:
            if c[r]: print(f'   {c[r]:6d}  {r}')
    tot = collections.Counter()
    for c in compte.values(): tot.update(c)
    print('\nTOTAL'); [print(f'   {tot[r]:6d}  {r}') for r in regles]
    if a.exemples:
        print('\nEXEMPLES')
        for (cle, nom), l in sorted(ex.items()):
            print(f'\n[{cle}] {nom}'); [print('   ' + x[:230]) for x in l]
    if a.noms:
        print('\nNOMS : variantes réellement écrites')
        for chose, vs in noms.items():
            print(f'\n{chose}')
            for v, d in sorted(vs.items(), key=lambda kv: -sum(kv[1].values())):
                print(f'   {sum(d.values()):5d}  {v!r:45s} ' + ', '.join(f'{k} {n}' for k, n in sorted(d.items())))
    if a.titres:
        print('\nTITRES')
        for nom, rel, t, h in titres: print(f'{nom}\t{rel}\t{t}\t{h}')
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as sortie:
            json.dump({'ecarts': {f'{k[0]} / {k[1]}': dict(v) for k, v in compte.items()}, 'total': dict(tot),
                       'noms': {c: {v: dict(d) for v, d in vs.items()} for c, vs in noms.items()},
                       'noms_fichiers': {c: {v: sorted(s) for v, s in vs.items()} for c, vs in nomsf.items()},
                       'titres': titres}, sortie, ensure_ascii=False, indent=1)

if __name__ == '__main__': main()
