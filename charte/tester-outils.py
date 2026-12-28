#!/usr/bin/env python3
"""Essais des outils des TD (T123c) : ils doivent voir une fuite, et ne rien voir sur une feuille saine.

Usage (à la racine du dépôt) : python3 -I charte/tester-outils.py

1. imprimer-td.py sur le gabarit : « PDF vierge : oui ».
2. Témoins de fuite (pages temporaires, effacées ensuite, à côté de la page d'origine) : la page avec une règle
   d'impression qui affiche les corrections, puis une qui affiche les sorties attendues, puis une qui affiche les
   coups de pouce. imprimer-td.py doit répondre « NON » et nommer la fuite. Pages : le gabarit, et le témoin du
   Gardien 25 (« La casse du siècle », corrections forcées à l'impression : 18 corrections imprimées).
3. verifier-td.py sur le gabarit : « tout est juste ».
4. numeroter-feuilles.py --tout --verifier : il passe sur tout le dépôt, sans « Problème ».
5. Corrections partielles (T123d) : verifier-td.py pose une correction qui ne donne qu'une fonction ou une méthode
   sur le code de départ, comme l'élève : la fonction à sa place, la méthode dans sa classe. Les 10 cas des TD type
   bac (charte/essais/corrections-partielles.json) passent leurs tests cachés, et le départ seul ne les passe pas ;
   plus 4 cas écrits ici (méthode nouvelle, fonction nouvelle avant les instructions, correction en retrait, classe).
6. Correction posée qui échoue (T123e) : une page témoin (effacée ensuite) dont la correction partielle est fausse ;
   verifier-td.py doit la refuser et rapporter l'échec de la correction POSÉE (« posée sur le code de départ »,
   l'assertion des tests cachés), et non d'abord le NameError de la correction seule.
7. Réponses à l'étroit sur papier (T123e) : imprimer-td.py ne signale aucune réponse à l'étroit dans un tableau ni
   sur une rangée sur les pages des tableaux (le gabarit, « Décimal et binaire » de SNT, les conditions) ; et le
   signale sur un témoin dont les cases « Réponse » sont réduites à 15 mm.
8. Mise en page déclarée (T140) :
   - la page d'exemple charte/gabarit-td/mise-en-page.html : « PDF vierge : oui » et « tout est juste » ;
   - l'ordre de lecture : sur papier, dans des colonnes (td-colonnes), les numéros descendent la première colonne puis
     la deuxième ; dans une grille (td-grille-reponses) ou un côte à côte, ils vont de gauche à droite puis vers le
     bas ; sur téléphone (320 px), une seule colonne dans l'ordre de la page ; au clavier (Tab), les champs viennent
     dans l'ordre des numéros ;
   - verifier-td.py refuse un témoin mal écrit (trois blocs dans un côte à côte, proportion inconnue, ligne de code
     trop longue pour sa colonne, console trop large, genre d'encadré inconnu) ;
   - imprimer-td.py signale les défauts de page d'un témoin (titre orphelin, consigne séparée de sa réponse, dernière
     page presque vide) et n'en signale aucun sur un modèle soigné (charte/exemples-mise-en-page/conversions) ;
   - une « courte » plus longue qu'une ligne pleine a deux lignes d'écriture (GHOST q7 et q8 : plus de réponse à
     l'étroit).
9. Une page dense partout (T250, C20) : mesurer-blancs.py
   - signale, trou par trou (page, position et taille en mm), une page trouée (charte/essais/blancs-troue.pdf : la
     page 1 de la feuille 1 des arbres publiée le 1/12) et sa densité sous 80 % ;
   - ne signale rien sur une page dense (charte/essais/blancs-dense.pdf : une page du TD des commandes Linux) ;
   - ne compte pas la place pour répondre comme un trou : un témoin (cadre à dessiner de 60 mm, six lignes
     d'écriture) n'a aucun grand trou ; le même, cadre sans trait, a son trou ;
   - ne voit aucun trou dans de la prose (intertitres, fins courtes de paragraphes, long code plein : trois pages
     figées dans charte/essais/prose-*.pdf), mais voit le blanc à droite d'un arbre étiqueté (arbre-etiquete.pdf) ;
   - voit un code court dans un cadre pleine largeur (« dans un cadre plus large que son contenu ») et un blanc de
     12 mm au-dessus d'un encadré (« entre deux blocs ») ;
   - data-equilibre (papier) : un cadre à dessiner grandit, jusqu'à 1,5 fois sa taille et pas plus, même suivi de sa
     jumelle d'écran ; le tableau que le moteur construit avec des courtes grandit ; les blocs d'une question restent
     dans leur ordre ; data-proportions-papier : la largeur de la proportion ; rien ne change à l'écran ;
   - data-proportions-papier : verifier-td.py et l'impression disent la même chose d'un code trop long pour la
     colonne papier (refusé et coupé), et d'un code qui y tient (accepté, entier).
10. T261 : imprimer-td.py --image écrit les images des trous mesurés sur le PDF de contrôle ; la boîte d'un dessin à
   cases rectangulaires (arbre de dossiers) n'y est pas un trou, alors que mesurer-blancs.py seul en voit ; la place
   pour écrire d'une réponse courte suit sa première réponse permise.
11. T265 : imprimer-td.py signale une case de code à trous à l'étroit ; un cadre de code à la largeur de son contenu n'a
   aucun blanc mesuré (il est grisé dans le PDF de contrôle), un cadre pleine largeur pour le même code est signalé ; un
   blanc sous un dessin, dans un encadré, est un trou.
12. T368 : les liens du PDF sont cliquables et publics (un lien relatif récrit en adresse publique, la licence liée dans
   le pied de chaque page, « Code source sur GitHub » cliquable) ; un lien local est refusé (PDF effacé) ; dans un
   recueil, une feuille data-nouvelle-page imprime son encadré d'objectifs et « Nom et prénom ».
13. T462 : comparer-moteurs.py relie chaque feuille à son PDF publié et au recueil, et à eux seuls, même quand deux
   feuilles commencent par les mêmes questions (arbres, feuilles 2 et 3 : des automatismes) ; td-for.html ne donne
   pas le PDF du cours. (À l'envers : l'outil de T459 donnait arbre-2.pdf et arbre-3.pdf aux deux feuilles.)
14. T483 : imprimer-td.py --document ne dépend pas des polices de la machine : ordonnancement.html donne le même PDF
   (texte placé, pixels) avec toutes les polices installées et sans Roboto, Inter ni DejaVu Sans Mono (à l'envers :
   Chromium seul donne deux PDF différents) ; l'auteur et la licence de la page sont dans les informations du PDF, et
   rien n'y est posé si la page ne les écrit pas ; un caractère absent des polices hébergées et une police à
   empattements sont refusés, sans PDF.
15. T483 : nouveau-td.py écrit « TD : Titre » dans <title> (espace insécable), le bandeau garde le titre seul ; aucune
   page de charte/ n'a l'ancienne forme « Titre : TD en ligne ». T489 : « CC : Titre » avec --controle.
16. T489 : imprimer-td.py --document relit les polices du PDF : le texte d'une image SVG (police à empattements, ou
   Inter prise sur la machine), d'un iframe, une police local() sont refusés, sans toucher au PDF déjà en place ; une
   image SVG sans texte est acceptée. À l'envers : le même PDF fait par Chromium porte bien une police étrangère. Le
   crédit d'une page écrite à deux est posé entier (la page réelle controle-systeme-exploitation).
Code de sortie : 0 si tout est conforme.
"""
import functools
import importlib.util
import json
import http.server
import os
import re
import subprocess
import sys
import tempfile
import threading

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
PAGES = ['charte/gabarit-td/index.html', 'nsi-premiere/fichiers/algorithmes-gloutons-premiere/casse-du-siecle/index.html']
FUITES = {
    'corrections': ('.td .td-q .td-correction, .td .td-q .td-correction *', 'correction'),
    'attendus': ('.td .td-q pre.td-attendu', 'attendu'),
    'coups de pouce': ('.td .td-q .td-aide', 'aide'),
}


class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def lancer(*args):
    r = subprocess.run([sys.executable, '-I', *args], capture_output=True, text=True, cwd=RACINE)
    return r.returncode, r.stdout + r.stderr


CAS_ECRITS = [
    ('méthode nouvelle, mise dans sa classe',
     'class Pile:\n    def __init__(self):\n        self.t = []\n\np = Pile()\np.empiler(3)\nprint(p.t)\n',
     'def empiler(self, x):\n    self.t.append(x)\n', 'p2 = Pile(); p2.empiler(1); assert p2.t == [1]\n'),
    ('fonction nouvelle, avant les instructions',
     'def double(x):\n    return 2 * x\n\nprint(quadruple(3))\n',
     'def quadruple(x):\n    return double(double(x))\n', 'assert quadruple(2) == 8\n'),
    ('correction écrite en retrait, méthode remplacée à sa place',
     'class A:\n    def f(self):\n        ...\n\n    def g(self):\n        return self.f() + 1\n\nprint(A().g())\n',
     '    def f(self):\n        return 1\n', 'assert A().g() == 2\n'),
    ('classe remplacée à sa place',
     'class B:\n    ...\n\nb = B()\nprint(b.v)\n',
     'class B:\n    def __init__(self):\n        self.v = 5\n', 'assert B().v == 5\n'),
]


def essayer_corrections_partielles(noter):
    spec = importlib.util.spec_from_file_location('verifier_td', os.path.join(ICI, 'verifier-td.py'))
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    cas = json.load(open(os.path.join(ICI, 'essais', 'corrections-partielles.json'), encoding='utf-8'))
    cas = [(f"{c['page']} {c['question']}", c['depart'], c['correction'], c['tests'], c['fichier'], c['preambule']) for c in cas]
    cas += [(n, d, c, t, 'mon_code.py', '') for n, d, c, t in CAS_ECRITS]
    for nom, dep, corr, tests, fichier, pre in cas:
        rc, out, err = v.lancer(v.sur_depart(dep, corr), fichier, pre=pre, tests=tests)
        rc0, _, _ = v.lancer(dep, fichier, pre=pre, tests=tests)
        noter(rc == 0 and rc0 != 0, f'correction partielle posée sur le départ : {nom}'
              + ('' if rc == 0 else ' : ' + err.strip().splitlines()[-1][:120] if err.strip() else '')
              + ('' if rc0 != 0 else ' (le départ seul passe déjà : essai sans valeur)'))


TEMOIN_POSE = '''<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Témoin</title></head><body>
<main class="td" data-td="temoin"><section class="td-q" data-type="code" id="q1" data-obligatoire>
<p class="td-consigne">Écris la méthode <code>empiler</code>.</p>
<pre class="td-depart">
class Pile:
    def __init__(self):
        self.t = []

    def empiler(self, x):
        ...
</pre>
<script type="text/x-python" class="td-tests">
_p = Pile()
_p.empiler(1)
_p.empiler(2)
assert _p.t == [1, 2], "Après empiler(1) puis empiler(2), t doit valoir [1, 2]. Il vaut : " + repr(_p.t)
</script>
<pre class="td-code" data-verifier="correction">
def empiler(self, x):
    self.t.insert(0, x)
</pre>
</section></main></body></html>
'''
PAGES_ETROIT = ['charte/gabarit-td/index.html', 'snt/fichiers/binaire-seance/activite-conversion-binaire/index.html',
                'nsi-premiere/fichiers/python-exercices-bases-premiere/exercices-conditions-2.html']


def essayer_correction_posee_fausse(noter):
    temoin = os.path.join(ICI, 'essais', '.temoin-posee.html')
    open(temoin, 'w', encoding='utf-8').write(TEMOIN_POSE)
    try:
        rc, out = lancer('charte/verifier-td.py', os.path.relpath(temoin, RACINE))
    finally:
        os.remove(temoin)
    ligne = next((l.strip() for l in out.splitlines() if 'q1' in l), '')
    # le NameError de la correction seule n'est donné qu'en second, après « la correction seule »
    nom = ligne.find('NameError')
    vu = rc != 0 and 'posée sur le code de départ' in ligne and 'Il vaut' in ligne and (nom < 0 or nom > ligne.find('la correction seule') >= 0)
    noter(vu, 'correction posée fausse : refusée, échec de la correction posée rapporté (' + ligne[:110] + ')')


def essayer_etroit(noter, base, pdf):
    for page in PAGES_ETROIT:
        if not os.path.exists(os.path.join(RACINE, page)):
            continue
        rc, out = lancer('charte/imprimer-td.py', base + page, pdf)
        moteur = [l.strip() for l in out.splitlines() if "réponse à l'étroit" in l and 'ligne pleine' not in l]
        noter(not moteur, f'{page} : aucune réponse à l\'étroit dans un tableau ni sur une rangée' + (f' ({moteur[0][:100]})' if moteur else ''))
    page = PAGES_ETROIT[1]
    source = open(os.path.join(RACINE, page), encoding='utf-8').read()
    temoin = os.path.join(os.path.dirname(os.path.join(RACINE, page)), '.temoin-etroit.html')
    regle = '<style>@media print { .td table.td-groupe .td-groupe-r { width: 15mm !important; } }</style>'
    open(temoin, 'w', encoding='utf-8').write(source.replace('</head>', regle + '</head>', 1))
    try:
        rc, out = lancer('charte/imprimer-td.py', base + os.path.relpath(temoin, RACINE).replace(os.sep, '/'), pdf)
    finally:
        os.remove(temoin)
    vus = [l for l in out.splitlines() if "réponse à l'étroit" in l]
    noter(len(vus) >= 2, f'témoin aux cases de 15 mm : {len(vus)} réponse(s) à l\'étroit signalée(s)')


TEMOIN_MEP = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Témoin</title></head><body>
<main class="td" data-td="temoin-mep">
<div class="td-cote-a-cote" data-proportions="5/7"><div class="td-col"></div><div class="td-col"></div><div class="td-col"></div></div>
<div class="td-cote-a-cote"><div class="td-col"><pre class="td-code">
une_variable_au_nom_bien_trop_long_pour_cette_colonne = 1</pre>
<pre class="td-sortie-exemple">
UID     PID   PPID  C  CMD           un extrait bien trop large</pre></div><div class="td-col"></div></div>
<div class="td-encadre" data-genre="astuce"><p>?</p></div>
</main></body></html>
"""
ORDRE_JS = r"""(sel) => {
  const box = document.querySelector(sel); if (!box) return null;
  // T177 : les questions courtes d'une colonne peuvent former un tableau « N° | Consigne | Réponse » (une rangée chacune)
  const qs = [...box.querySelectorAll(':scope > .td-q, :scope > .td-col > .td-q, :scope > .td-col > .td-groupe-boite tbody th.td-groupe-n')].filter(q => q.getClientRects().length);
  return qs.map(q => { const r = q.getBoundingClientRect(), n = q.matches('th') ? q : (q.querySelector('.td-num-papier') || q.querySelector('.td-q-num'));
    return { n: parseInt(n.textContent.replace(/\D+/g, ''), 10), x: Math.round(r.left), y: Math.round(r.top) }; }).sort((a, b) => a.y - b.y);
}"""


def essayer_mise_en_page(noter, base, pdf):
    from playwright.sync_api import sync_playwright
    page = 'charte/gabarit-td/mise-en-page.html'
    rc, out = lancer('charte/imprimer-td.py', base + page, pdf)
    noter(rc == 0 and 'PDF vierge : oui' in out, 'mise-en-page.html : PDF vierge')
    rc, out = lancer('charte/verifier-td.py', page)
    noter(rc == 0 and 'tout est juste' in out, 'mise-en-page.html : verifier-td.py, tout est juste')
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page(viewport={'width': 794, 'height': 1123})
        p.goto(base + page)
        p.wait_for_selector('.td-pret', state='attached')
        p.emulate_media(media='print')
        col = p.evaluate(ORDRE_JS, '.td-colonnes')
        # colonnes de journal : trié par (colonne, hauteur), les numéros croissent
        ordre = [x['n'] for x in sorted(col, key=lambda x: (x['x'], x['y']))]
        noter(len(col) >= 2 and ordre == sorted(ordre) and len({x['x'] for x in col}) >= 2,
              f'papier, colonnes : numéros dans l\'ordre de lecture (colonne après colonne) {ordre}')
        gr = p.evaluate(ORDRE_JS, '.td-grille-reponses')
        ordre = [x["n"] for x in sorted(gr, key=lambda x: (round(x["y"] / 4), x["x"]))]
        noter(len(gr) >= 3 and ordre == sorted(ordre) and len({x['y'] for x in gr}) == 1,
              f'papier, grille : numéros de gauche à droite {ordre}')
        cc = p.evaluate(ORDRE_JS, '.td-cote-a-cote[data-proportions="3/5"]')
        noter(len(cc) == 3 and [x['n'] for x in cc] == sorted(x['n'] for x in cc), 'papier, côte à côte : les questions de la colonne dans l\'ordre')
        p.emulate_media(media='screen')
        p.set_viewport_size({'width': 320, 'height': 800})
        p.wait_for_timeout(200)
        tel = p.evaluate(ORDRE_JS, '.td-colonnes') + p.evaluate(ORDRE_JS, '.td-grille-reponses')
        noter(len({x['x'] for x in tel}) == 1 and [x['n'] for x in tel] == sorted(x['n'] for x in sorted(tel, key=lambda x: x['y'])),
              '320 px : une seule colonne, dans l\'ordre des numéros')
        deb = p.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
        noter(deb <= 0, f'320 px : aucun défilement horizontal ({deb} px)')
        # clavier : l'ordre de tabulation des champs suit l'ordre des numéros
        p.set_viewport_size({'width': 1440, 'height': 900})
        champs = p.evaluate("""() => [...document.querySelectorAll('.td-grille-reponses input.td-champ, .td-cote-a-cote input.td-champ')]
            .map(c => c.id)""")
        vus = []
        p.focus('#' + champs[0])
        for _ in range(60):
            i = p.evaluate('document.activeElement.id')
            if i in champs and i not in vus:
                vus.append(i)
            if len(vus) == len(champs):
                break
            p.keyboard.press('Tab')
        noter(vus == champs, f'clavier : les champs dans l\'ordre de la page ({len(vus)}/{len(champs)})')
        # écran large : le côte à côte sort de la colonne de lecture, sans dépasser la fenêtre
        l = p.evaluate("(() => { const r = document.querySelector('.td-cote-a-cote').getBoundingClientRect(); return [r.left, r.right, innerWidth]; })()")
        noter(l[0] >= 0 and l[1] <= l[2] and l[1] - l[0] > 800, f'1440 px : côte à côte élargi dans la fenêtre ({round(l[0])}..{round(l[1])})')
        b.close()
    # verifier-td.py : un témoin mal écrit est refusé, avec chaque raison
    temoin = os.path.join(ICI, 'essais', '.temoin-mep.html')
    open(temoin, 'w', encoding='utf-8').write(TEMOIN_MEP)
    try:
        rc, out = lancer('charte/verifier-td.py', os.path.relpath(temoin, RACINE))
    finally:
        os.remove(temoin)
    attendus = ['exactement deux blocs', 'data-proportions="5/7"', 'trop longue pour sa colonne', 'ligne 1 de la console', 'data-genre="astuce"']
    manque = [a for a in attendus if a not in out]
    noter(rc != 0 and not manque, 'verifier-td.py : témoin de mise en page mal écrite refusé' + (f' (manque : {manque})' if manque else ''))
    # imprimer-td.py : défauts de page vus dans le PDF (témoin : une règle force les sauts au mauvais endroit)
    page = 'charte/gabarit-td/mise-en-page.html'
    source = open(os.path.join(RACINE, page), encoding='utf-8').read()
    regle = ('<style>@media print { .td h2.td-partie:nth-of-type(2) { break-after: page !important; } '
             '#q5 > .td-consigne { break-after: page !important; } }</style>')  # q4 : dans le tableau de sa colonne depuis T177
    temoin = os.path.join(RACINE, 'charte', 'gabarit-td', '.temoin-pages.html')
    open(temoin, 'w', encoding='utf-8').write(source.replace('</head>', regle + '</head>', 1))
    try:
        rc, out = lancer('charte/imprimer-td.py', base + 'charte/gabarit-td/.temoin-pages.html', pdf)
    finally:
        os.remove(temoin)
    noter('titre orphelin' in out, 'imprimer-td.py : titre orphelin vu')
    noter('sont séparées' in out, 'imprimer-td.py : consigne séparée de sa réponse vue')
    rc, out = lancer('charte/imprimer-td.py', base + 'charte/exemples-mise-en-page/conversions/index.html', pdf)
    mep = [l.strip() for l in out.splitlines() if 'mise en page' in l and 'mise en page, blanc' not in l]
    noter(rc == 0 and not mep, 'modèle « Conversions » : aucun défaut de page' + (f' ({mep[0][:100]})' if mep else ''))
    # T177 (C14) : le blanc mesuré. La démonstration : une ligne « blancs : », la place pour répondre (le cadre de dessin)
    # n'est pas comptée ; un témoin où une partie est poussée à la page suivante : le blanc en bas est signalé, en mm
    rc, out = lancer('charte/imprimer-td.py', base + 'charte/gabarit-td/demonstration.html', pdf)
    ligne = next((l for l in out.splitlines() if l.strip().startswith('blancs :')), '')
    noter(rc == 0 and 'p. 1 : bas' in ligne and 'p. 2 : bas' in ligne and '89×' not in ligne and '90×' not in ligne,
          'imprimer-td.py : blancs mesurés sur la démonstration, cadre de dessin non compté (' + ligne.strip()[:90] + ')')
    page = 'charte/gabarit-td/demonstration.html'
    source = open(os.path.join(RACINE, page), encoding='utf-8').read()
    temoin = os.path.join(RACINE, 'charte', 'gabarit-td', '.temoin-blancs.html')
    open(temoin, 'w', encoding='utf-8').write(source.replace('</head>', '<style>@media print { .td h2.td-partie:nth-of-type(2) { break-before: page !important; } }</style></head>', 1))
    try:
        rc, out = lancer('charte/imprimer-td.py', base + 'charte/gabarit-td/.temoin-blancs.html', pdf)
    finally:
        os.remove(temoin)
    noter(re.search(r'page 1 : \d+ mm de blanc en bas', out) is not None, 'imprimer-td.py : blanc en bas d\'une page poussée signalé, en mm')
    noter('pages pour 2 visées' in out, 'imprimer-td.py : data-pages-cible="2" contrôlé (3 pages au lieu de 2)')
    ghost = 'nsi-premiere/fichiers/operation-ghost/fiche-eleve-ghost.html'
    if os.path.exists(os.path.join(RACINE, ghost)):
        rc, out = lancer('charte/imprimer-td.py', base + ghost, pdf)
        etroit = [l for l in out.splitlines() if "réponse à l'étroit" in l and ('q7 ' in l or 'q8 ' in l)]
        noter(rc == 0 and not etroit, 'GHOST q7 et q8 : deux lignes d\'écriture, plus de réponse à l\'étroit')


# T250 (C20) : la densité de la page. Un témoin : la place pour répondre (un cadre à dessiner, des lignes d'écriture),
# un code court dans un cadre pleine largeur, un blanc de 12 mm au-dessus d'un encadré, et les trois options du moteur
ARBRE_T250 = ('<svg viewBox="0 0 200 260" width="200" height="260" role="img" aria-label="Un arbre"><g fill="none" stroke="currentColor" '
              'stroke-width="1.6"><path d="M100 30L40 120M100 30L160 120M40 120L20 220M40 120L70 220M160 120L180 220"/><circle cx="100" '
              'cy="30" r="14"/><circle cx="40" cy="120" r="14"/><circle cx="160" cy="120" r="14"/><circle cx="20" cy="220" r="14"/>'
              '<circle cx="70" cy="220" r="14"/><circle cx="180" cy="220" r="14"/></g></svg>')
PROSE_T250 = ('<p>Une phrase qui prend toute la largeur de la page imprimée, pour que la zone mesurée soit bien bornée à gauche '
              'et à droite, comme un paragraphe ordinaire d\'une feuille de TD.</p>')
TEMOIN_DENSE = PROSE_T250 + """
  <h2 class="td-partie">Témoin de la place pour répondre</h2>
  <section class="td-q" data-type="libre" id="qa-papier" data-support="papier" data-zone="cadre" data-lignes="0" data-hauteur="60">
    <p class="td-consigne">Dessine l'arbre dans le cadre.</p>
  </section>
  <section class="td-q" data-type="libre" id="qb-papier" data-support="papier" data-lignes="6">
    <p class="td-consigne">Explique en quelques phrases.</p>
  </section>
""" + PROSE_T250 + PROSE_T250
TEMOIN_TROUS = PROSE_T250 + """
  <pre class="td-code" id="code-court">x = 3
y = x + 1
print(x, y)</pre>
""" + PROSE_T250 + """
  <div style="height: 12mm"></div>
  <div class="td-encadre" data-genre="rappel"><p>Un encadré qui prend toute la largeur de la page, sous un blanc de 12 mm.</p></div>
""" + PROSE_T250
TEMOIN_OPTIONS = f"""
  <div class="td-cote-a-cote" data-proportions="1/2" data-proportions-papier="1/4" id="o-prop">
    <div class="td-col"><figure class="td-schema">{ARBRE_T250.replace('width="200" height="260"', 'width="120" height="156"')}</figure></div>
    <div class="td-col"><p>Une question à côté d'une figure étroite.</p></div></div>
  <div class="td-cote-a-cote" data-proportions="1/2" data-equilibre id="o-jumelle">
    <div class="td-col"><figure class="td-schema">{ARBRE_T250}</figure></div>
    <div class="td-col"><section class="td-q" data-type="libre" id="qj-papier" data-support="papier" data-zone="cadre" data-lignes="0" data-hauteur="20">
      <p class="td-consigne">Dessine son sous-arbre gauche.</p></section>
      <section class="td-q" data-type="courte" id="qj" data-support="ecran" data-reponse="40">
      <p class="td-consigne">À l'écran : la racine du sous-arbre gauche ?</p></section></div></div>
  <div class="td-cote-a-cote" data-proportions="1/2" data-equilibre id="o-groupe">
    <div class="td-col"><figure class="td-schema">{ARBRE_T250}</figure></div>
    <div class="td-col">
      <section class="td-q" data-type="courte" id="qg1" data-reponse="1"><p class="td-consigne">Sa racine ?</p></section>
      <section class="td-q" data-type="courte" id="qg2" data-reponse="2"><p class="td-consigne">Sa taille ?</p></section>
      <section class="td-q" data-type="courte" id="qg3" data-reponse="3"><p class="td-consigne">Sa hauteur ?</p></section></div></div>
  <div class="td-cote-a-cote" data-proportions="1/2" data-equilibre id="o-ordre">
    <div class="td-col"><figure class="td-schema">{ARBRE_T250}</figure></div>
    <div class="td-col"><section class="td-q" data-type="libre" id="qo" data-support="papier" data-lignes="2">
      <p class="td-consigne">Lis ce code.</p>
      <pre class="td-code" id="qo-code">def f(a):
    return a</pre>
      <p id="qo-suite">Puis explique ce que renvoie f(3).</p></section></div></div>
"""
OPTIONS_JS = r"""() => { const mm = 25.4 / 96, R = e => e.getBoundingClientRect();
  const cols = id => [...document.querySelectorAll('#' + id + ' > .td-col')].map(c => ({ l: R(c).width * mm, bas: R(c).bottom * mm }));
  const tab = document.querySelector('#o-groupe .td-table');
  return { prop: cols('o-prop'), jumelle: cols('o-jumelle'), cadre: R(document.querySelector('#qj-papier textarea')).height * mm,
    groupe: cols('o-groupe'), table: tab ? R(tab).height * mm : 0, tableBas: tab ? R(tab).bottom * mm : 0,
    ordre: ['#qo .td-consigne', '#qo-code', '#qo-suite', '#qo .td-reponse'].map(s => R(document.querySelector(s)).top * mm),
    lignes: R(document.querySelector('#qo textarea')).height * mm }; }"""


def temoin_page(contenu):
    source = open(os.path.join(ICI, 'gabarit-td', 'demonstration.html'), encoding='utf-8').read()
    debut = source.index('</header>') + len('</header>')
    fin = source.index('<footer class="td-pied">')
    return (source[:debut] + contenu + source[fin:]).replace('data-pages-cible="2"', '')


def essayer_bas_sans_pied(noter, mb):
    """T459 : le bas de la zone mesurée (et donc « bas » et la densité) ne dépend pas du pied de page. La même page
    (une vraie page, commandes Linux, puis une page faite à la main) sans pied, avec son pied, et avec son pied monté
    ou descendu de 1 ou 2 mm (il reste dans la marge du bas) : les bornes doivent être les mêmes. (À l'envers : l'outil d'avant T459 les déplaçait.)"""
    g, W, H = mb.grille(os.path.join(ICI, 'essais', 'blancs-dense.pdf'), 1)
    mb.GRIS.clear()
    pied = [y for y in range(H - mb.PIED_MM, H) if any(g[y])]
    variantes = {}
    for nom, dy in (('sans pied', None), ('pied publié', 0), ('pied 1 mm plus haut', -1), ('pied 2 mm plus haut', -2), ('pied 1 mm plus bas', 1)):
        v = [bytearray(r) for r in g]
        for y in pied:
            v[y] = bytearray(W)
        if dy is not None:
            for y in pied:
                if 0 <= y + dy < H:
                    v[y + dy] = bytearray(g[y])
        variantes[nom] = mb.bornes(v, W, H)
    faite = {}
    for nom, (a, b) in (('sans pied', (None, None)), ('pied à 289 mm', (289, 292)), ('pied à 287 mm', (287, 291)), ('pied à 290 mm', (290, 293))):
        v = [bytearray(210) for _ in range(297)]
        for y in range(20, 251):
            v[y][20:190] = b'\x01' * 170
        if a:
            for y in range(a, b + 1):
                v[y][40:170] = b'\x01' * 130
        faite[nom] = mb.bornes(v, 210, 297)
    ok = len(set(variantes.values())) == 1 and len(set(faite.values())) == 1 and next(iter(faite.values())) == (20, 297 - getattr(mb, 'ZONE_BAS_MM', mb.PIED_MM), 250)
    noter(ok, 'le bas de la zone mesurée ne dépend pas du pied : '
          + ('mêmes bornes sans pied et avec un pied plus haut ou plus bas (vraie page : haut, bas, dernière encre = '
             + ', '.join(map(str, next(iter(variantes.values())))) + ' mm)' if ok else
             'bornes DIFFÉRENTES : ' + '; '.join(f'{k} {v}' for k, v in list(variantes.items()) + list(faite.items()))))


ARBRES = 'nsi-terminale/fichiers/arbres-binaires-exercices-terminale/'
PDF_ATTENDUS = {
    ARBRES + 'arbre/feuille-2.html': [ARBRES + 'arbre-2.pdf', ARBRES + 'arbre.pdf'],
    ARBRES + 'arbre/feuille-3.html': [ARBRES + 'arbre-3.pdf', ARBRES + 'arbre.pdf'],
    ARBRES + 'abr/index.html': [ARBRES + 'abr-1.pdf', ARBRES + 'abr.pdf'],
    'nsi-premiere/fichiers/bases-python/td-for.html': ['nsi-premiere/fichiers/bases-python/td-for.pdf'],
}


def essayer_pdf_publie(noter):
    """T462 : le PDF publié d'une feuille, tel que le trouve comparer-moteurs.py (sans rien rendre)."""
    spec = importlib.util.spec_from_file_location('comparer_moteurs', os.path.join(ICI, 'essais', 'comparer-moteurs.py'))
    cm = importlib.util.module_from_spec(spec)
    argv = sys.argv[:]
    sys.argv = [sys.argv[0]]        # comparer-moteurs.py lit ses arguments en se chargeant
    try:
        spec.loader.exec_module(cm)
    finally:
        sys.argv = argv
    faux = []
    for page, attendus in PDF_ATTENDUS.items():
        vus = cm.pdf_publie(page)
        if vus != attendus:
            faux.append(f'{page} : {vus} au lieu de {attendus}')
    noter(not faux, 'comparer-moteurs.py : chaque feuille reliée à son PDF et au recueil seulement '
          + ('(arbres feuilles 2 et 3, ABR feuille 1, td-for)' if not faux else '— ' + ' ; '.join(faux)))


def essayer_densite(noter, base, pdf):
    spec = importlib.util.spec_from_file_location('mesurer_blancs', os.path.join(ICI, 'mesurer-blancs.py'))
    mb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mb)
    m = mb.mesurer(os.path.join(ICI, 'essais', 'blancs-troue.pdf'))
    al = mb.alertes(m)
    trous = [a for a in al if ' : trou ' in a]
    noter(len(trous) >= 3 and all(re.search(r'page 1 : trou \d+, \d+ × \d+ mm \(à \d+ mm du bord gauche, \d+ mm du haut\)', a) for a in trous)
          and any('densité' in a for a in al),
          f'page trouée (arbres, feuille 1, page 1) : {len(trous)} trous signalés, avec position et taille, densité {m[0]["densite"]} %')
    m = mb.mesurer(os.path.join(ICI, 'essais', 'blancs-dense.pdf'))
    al = mb.alertes(m)
    essayer_bas_sans_pied(noter, mb)
    noter(not al and m[0]['densite'] >= 80, f'page dense (commandes Linux) : aucune alerte, densité {m[0]["densite"]} %'
          + (f' ({al[0][:90]})' if al else ''))
    # de la prose n'est pas un trou (Gardien T255, tour 2) ; l'étiquette d'un nœud, dans la boîte de son dessin, n'en est pas
    def trous_de(nom):
        return mb.vrais_trous(mb.mesurer(os.path.join(ICI, 'essais', nom))[0])
    t = trous_de('prose-intertitres.pdf')
    noter(not t, f'intertitres « Partie A », « Partie B » (TD type bac, processus, p. 1) : aucun trou ({len(t)})')
    t = [x for x in trous_de('prose-fins-de-paragraphe.pdf') if x['x'] + x['l'] >= 195]
    noter(not t, f'fins courtes de paragraphes (« (PDF). », « pile. », TD type bac, piles et files 2, p. 1) : aucun trou contre la marge ({len(t)})')
    t = [x for x in trous_de('prose-code-long.pdf') if x['l'] >= 80]
    noter(not t, f'un long code plein (DM POO cartes, p. 1) : aucun trou dans le code ({len(t)})')
    t = [x for x in trous_de('arbre-etiquete.pdf') if '« 18 »' in x['ou']]
    noter(bool(t), 'arbre étiqueté (ABR 2, p. 2) : le blanc à droite de l\'arbre est un trou' + (f" ({t[0]['l']} × {t[0]['h']} mm)" if t else ' : AUCUN'))
    temoin = os.path.join(ICI, 'gabarit-td', '.temoin-dense.html')
    adresse = base + 'charte/gabarit-td/.temoin-dense.html'

    def imprimer_et_mesurer(contenu, regle=''):
        open(temoin, 'w', encoding='utf-8').write(temoin_page(contenu).replace('</head>', regle + '</head>', 1))
        try:
            rc, out = lancer('charte/imprimer-td.py', adresse, pdf)
            return mb.mesurer(pdf), out
        finally:
            os.remove(temoin)
    # la place pour répondre n'est pas un trou ; le même cadre sans trait en est un (mesuré sur le PDF publié)
    for nom, regle, attendu in (('avec son trait', '', 0), ('sans trait', '<style>@media print { #qa-papier textarea { border: 0 !important; } }</style>', 1)):
        m, _ = imprimer_et_mesurer(TEMOIN_DENSE, regle)
        tr = [t for x in m for t in mb.vrais_trous(x) if t['l'] >= 50 and t['h'] >= 40]
        if attendu:
            noter(len(tr) >= 1, f'cadre à dessiner {nom} : un trou de {tr[0]["l"]} × {tr[0]["h"]} mm' if tr else f'cadre à dessiner {nom} : AUCUN trou vu')
        else:
            noter(not tr, f"cadre à dessiner, lignes d'écriture {nom} : pas un trou")
    # un code court dans un cadre pleine largeur ; un blanc de 12 mm au-dessus d'un encadré
    m, _ = imprimer_et_mesurer(TEMOIN_TROUS)
    tous = [t for x in m for t in mb.vrais_trous(x)]
    cadre = [t for t in tous if t['genre'] == 'dans un cadre' and t['l'] >= 100]
    bande = [t for t in tous if t['genre'] == 'entre deux blocs' and t['h'] >= 10]
    noter(bool(cadre), 'code court dans un cadre pleine largeur : ' + (f"trou de {cadre[0]['l']} × {cadre[0]['h']} mm, « {cadre[0]['ou'][:40]} »" if cadre else 'AUCUN trou'))
    noter(bool(bande), 'blanc de 12 mm au-dessus d\'un encadré : ' + (f"trou de {bande[0]['l']} × {bande[0]['h']} mm, entre deux blocs" if bande else 'AUCUN trou'))
    # les options du moteur, sur papier et à l'écran
    from playwright.sync_api import sync_playwright
    page = temoin_page(TEMOIN_OPTIONS)
    sans = re.sub(r' data-proportions-papier="[^"]*"| data-equilibre', '', page)
    res, ecrans = {}, {}
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for nom, contenu in (('avec', page), ('sans', sans)):
                open(temoin, 'w', encoding='utf-8').write(contenu)
                p = b.new_page(viewport={'width': 794, 'height': 1123})
                p.goto(adresse)
                p.wait_for_selector('.td-pret', state='attached')
                p.emulate_media(media='print')
                res[nom] = p.evaluate(OPTIONS_JS)
                p.close()
                for largeur in (320, 1440):
                    p = b.new_page(viewport={'width': largeur, 'height': 900})
                    p.goto(adresse)
                    p.wait_for_selector('.td-pret', state='attached')
                    p.evaluate('document.fonts.ready')
                    ecrans[(nom, largeur)] = p.screenshot(full_page=True)
                    p.close()
            b.close()
    finally:
        if os.path.exists(temoin):
            os.remove(temoin)
    a, z = res['avec'], res['sans']
    noter(abs(a['prop'][0]['l'] - 45) < 1 and abs(z['prop'][0]['l'] - 90) < 1,
          f"data-proportions-papier=\"1/4\" : {a['prop'][0]['l']:.0f} mm sur papier (90 mm sans)")
    noter(abs(a['cadre'] - 30) < .6 and z['cadre'] < 20.6 and abs(a['jumelle'][1]['bas'] - a['jumelle'][0]['bas']) < 1,
          f"data-equilibre, cadre suivi de sa jumelle d'écran : {z['cadre']:.0f} → {a['cadre']:.0f} mm (1,5 fois, pas plus) ; colonnes de même hauteur")
    noter(a['table'] > z['table'] + 10 and abs(a['tableBas'] - a['groupe'][0]['bas']) < 3,
          f"data-equilibre, tableau construit par le moteur : {z['table']:.0f} → {a['table']:.0f} mm, jusqu'au bas de la colonne voisine")
    noter(a['ordre'] == sorted(a['ordre']) and a['lignes'] > z['lignes'] + 3 and a['lignes'] <= z['lignes'] * 1.5 + .6,
          f"data-equilibre, question à deux blocs : ordre gardé ({', '.join(f'{v:.0f}' for v in a['ordre'])} mm) ; lignes {z['lignes']:.0f} → {a['lignes']:.0f} mm")
    noter(all(ecrans[('avec', l)] == ecrans[('sans', l)] for l in (320, 1440)), "les options : rien ne change à l'écran (320 et 1440 px)")
    # data-proportions-papier : verifier-td.py et l'impression disent la même chose
    code = 'une_variable = [1, 2, 3, 4]'          # 27 caractères : tient en 1/2 (35), pas en 1/4
    for papier, tient in (('1/4', False), ('1/2', True)):
        contenu = (f'<div class="td-cote-a-cote" data-proportions="1/2" data-proportions-papier="{papier}"><div class="td-col">'
                   f'<pre class="td-code">{code}</pre></div><div class="td-col"><p>Une colonne de texte.</p></div></div>')
        chemin = os.path.join(ICI, 'gabarit-td', '.temoin-prop.html')
        open(chemin, 'w', encoding='utf-8').write(temoin_page(contenu))
        try:
            rcv, outv = lancer('charte/verifier-td.py', 'charte/gabarit-td/.temoin-prop.html')
            rci, outi = lancer('charte/imprimer-td.py', base + 'charte/gabarit-td/.temoin-prop.html', pdf)
        finally:
            os.remove(chemin)
        refuse_v = 'trop longue pour sa colonne' in outv
        coupe_i = 'trop longue(s) pour la page' in outi
        noter(refuse_v == coupe_i == (not tient),
              f'data-proportions-papier="{papier}", code de {len(code)} caractères : verifier-td.py '
              f'{"refuse" if refuse_v else "accepte"}, imprimer-td.py {"le coupe" if coupe_i else "le garde entier"}')


def essayer_t261(noter, base, pdf):
    """T261 : imprimer-td.py --image (les trous du PDF de contrôle, surlignés) ; la boîte d'un dessin à cases
    rectangulaires n'est pas un trou pour imprimer-td.py (sa boîte est grisée dans le PDF de contrôle), alors que
    mesurer-blancs.py seul, sur le même PDF, y voit des trous ; la réponse modèle d'une courte est sa première réponse."""
    cases = [(290, 10, 'Téléphone'), (60, 80, 'Photos'), (520, 80, 'Documents'), (0, 150, 'Plage'), (130, 150, 'Lycée'),
             (450, 150, 'Cours'), (590, 150, 'Jeux')]
    traits = [(350, 40, 350, 60), (120, 60, 580, 60), (120, 60, 120, 80), (580, 60, 580, 80), (120, 110, 120, 130),
              (60, 130, 190, 130), (60, 130, 60, 150), (190, 130, 190, 150), (580, 110, 580, 130), (510, 130, 650, 130),
              (510, 130, 510, 150), (650, 130, 650, 150)]
    svg = ('<svg viewBox="0 0 710 182" width="710" height="182" role="img" aria-label="Un arbre de dossiers à cases rectangulaires.">'
           '<title>Un arbre de dossiers à cases rectangulaires.</title><g fill="none" stroke="currentColor" stroke-width="2">'
           + ''.join(f'<rect x="{x}" y="{y}" width="120" height="30"/>' for x, y, _ in cases)
           + ''.join(f'<path d="M{a} {b}L{c} {d}"/>' for a, b, c, d in traits) + '</g><g fill="currentColor" font-size="16" text-anchor="middle">'
           + ''.join(f'<text x="{x + 60}" y="{y + 21}">{t}</text>' for x, y, t in cases) + '</g></svg>')
    contenu = (f'<h2 class="td-partie">Témoin T261</h2><figure class="td-schema">{svg}<figcaption>Les dossiers.</figcaption></figure>'
               '<section class="td-q" data-type="courte" id="t1" data-reponse="ok|une réponse acceptée bien plus longue que la case ne '
               'le permettrait à la main"><p class="td-consigne">Une réponse courte.</p></section>')
    chemin = os.path.join(ICI, 'gabarit-td', '.temoin-t261.html')
    dossier = os.path.join(RACINE, 'charte', '.essai-images')
    open(chemin, 'w', encoding='utf-8').write(temoin_page(contenu))
    try:
        rc, out = lancer('charte/imprimer-td.py', '--image', dossier, base + 'charte/gabarit-td/.temoin-t261.html', pdf)
        images = sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []
        spec = importlib.util.spec_from_file_location('mesurer_blancs', os.path.join(ICI, 'mesurer-blancs.py'))
        mb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mb)
        seul = [a for a in mb.alertes(mb.mesurer(pdf)) if ' : trou ' in a]
    finally:
        os.remove(chemin)
        for f in (os.listdir(dossier) if os.path.isdir(dossier) else []):
            os.remove(os.path.join(dossier, f))
        if os.path.isdir(dossier):
            os.rmdir(dossier)
    trous = [l for l in out.splitlines() if ' : trou ' in l]
    noter(rc == 0 and bool(images) and 'images des trous' in out, f'imprimer-td.py --image : {len(images)} image(s) écrite(s), PDF vierge')
    noter(not trous and bool(seul), f'un arbre de dossiers à cases rectangulaires : aucun trou pour imprimer-td.py (sa boîte est grisée dans le '
          f'PDF de contrôle) ; mesurer-blancs.py seul y voit {len(seul)} trou(s) (sa limite, dite dans le LISEZMOI) ({trous[:1]})')
    noter('t1' not in ' '.join(l for l in out.splitlines() if 'étroit' in l),
          'la place pour écrire suit la première réponse permise (« ok ») : pas de « réponse à l\'étroit » pour une variante plus longue')


def essayer_t265(noter, base, pdf):
    """T265 : imprimer-td.py signale une case de code à trous à l'étroit ; un cadre de code à la largeur de son contenu est
    grisé dans le PDF de contrôle (le blanc à droite de ses lignes courtes n'est pas mesuré), un cadre plus large que son
    contenu reste signalé ; un blanc sous un dessin, dans un encadré, est un trou."""
    chemin = os.path.join(ICI, 'gabarit-td', '.temoin-t265.html')
    url = base + 'charte/gabarit-td/.temoin-t265.html'

    def imprimer(contenu):
        open(chemin, 'w', encoding='utf-8').write(temoin_page('<h2 class="td-partie">Témoin T265</h2>' + contenu))
        try:
            return lancer('charte/imprimer-td.py', url, pdf)
        finally:
            os.remove(chemin)
    # 1. les cases d'un code à trous : la réponse modèle (la première permise), à 2,5 mm par caractère écrit à la main
    rc, out = imprimer('<section class="td-q" data-type="trous" id="t1" data-largeur="10"><p class="td-consigne">Complète.</p>'
                       '<pre class="td-code">\nx = [[3]]\nnom = [[premiere_valeur_de_la_liste|a]]\nprint(nom)</pre></section>')
    etroit = [l for l in out.splitlines() if 'code à trous' in l and 'étroit' in l]
    noter(rc == 0 and len(etroit) == 1 and 'case 2 du code à trous' in etroit[0] and '27 caractères' in etroit[0],
          f'case de code à trous à l\'étroit (data-largeur="10") : la case de « premiere_valeur_de_la_liste » (27 caractères) signalée, pas celle de « 3 » ({etroit})')
    # 2. un cadre à la largeur de son contenu : pas de trou ni de remarque dans le cadre ; le même code dans un cadre
    #    pleine largeur : « dans un cadre plus large que son contenu »
    code = '\n'.join(['resultat = calculer_la_moyenne_des_notes(liste_des_notes)'] + [f'x{k} = {k}' for k in range(8)])
    # (le blanc dans le cadre de l'objectif, en tête du témoin, n'est pas celui du code)
    dans = lambda o: [l for l in o.splitlines() if 'dans un cadre' in l and not l.startswith('  blancs') and ('x0' in l or 'resultat' in l)]
    rc1, out1 = imprimer(f'<pre class="td-code" data-largeur-papier="contenu">\n{code}</pre>')
    rc2, out2 = imprimer(f'<pre class="td-code">\n{code}</pre>')
    noter(rc1 == 0 and not dans(out1) and rc2 == 0 and any('plus large que son contenu' in l for l in dans(out2)),
          f'un cadre de code à sa largeur : aucun blanc mesuré dans le cadre ; pleine largeur : « plus large que son contenu » ({dans(out1)[:1]} ; {dans(out2)[:1]})')
    # 3. un blanc sous un dessin, dans un encadré (texte à gauche, petit dessin à droite) : un trou
    svg = ('<svg viewBox="0 0 120 90" width="120" height="90" role="img" aria-label="Un petit arbre."><title>Un petit arbre.</title>'
           '<g fill="none" stroke="currentColor" stroke-width="2"><path d="M60 18L30 60M60 18L90 60"/><circle cx="60" cy="15" r="12" fill="#fff"/>'
           '<circle cx="30" cy="66" r="12" fill="#fff"/><circle cx="90" cy="66" r="12" fill="#fff"/></g></svg>')
    texte = ' '.join(['Un paragraphe de cours assez long pour remplir sa colonne sur plusieurs lignes, bien plus haut que le dessin.'] * 6)
    rc, out = imprimer(f'<div class="td-encadre" data-genre="retenir"><p class="td-encadre-titre">À retenir</p><div class="td-cote-a-cote" data-proportions="2/3">'
                       f'<div class="td-col"><p>{texte}</p></div><div class="td-col"><figure class="td-schema">{svg}<figcaption>Le petit arbre.</figcaption></figure></div></div></div>')
    sous = [l for l in out.splitlines() if 'dans un encadré, sous un dessin' in l]
    noter(rc == 0 and len(sous) == 1, f'un blanc sous un dessin, dans un encadré : un trou ({sous[:1]})')


def essayer_t368(noter, base, pdf):
    """T368 (enseignant, 15/12 : « Rétablir les liens ») : les liens du PDF sont cliquables et publics ; un lien relatif est
    récrit en adresse publique, la licence est liée dans le pied de chaque page, « Code source sur GitHub » est un lien ;
    un PDF qui garderait un lien local est refusé et effacé. Un recueil : une feuille data-nouvelle-page imprime son
    encadré d'objectifs, comme seule."""
    dossier = os.path.join(ICI, 'gabarit-td')
    chemins = []

    def ecrire(nom, contenu):
        c = os.path.join(dossier, nom); chemins.append(c)
        open(c, 'w', encoding='utf-8').write(contenu)
        return base + 'charte/gabarit-td/' + nom

    def urls_du_pdf():
        x = subprocess.run(['pdfinfo', '-url', pdf], capture_output=True, text=True).stdout.splitlines()[1:]
        return [(int(l.split()[0]), l.split(None, 2)[2].strip()) for l in x if len(l.split(None, 2)) == 3]
    try:
        # 1. un lien relatif dans la page : adresse publique dans le PDF ; licence et code source cliquables
        u = ecrire('.temoin-t368.html', temoin_page('<h2 class="td-partie">Témoin T368</h2><p>Voir le '
                                                     '<a href="../td-pilote/index.html">TD pilote</a>.</p>'))
        rc, out = lancer('charte/imprimer-td.py', u, pdf)
        liens = urls_du_pdf() if os.path.exists(pdf) else []
        pages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1)) if liens else 0
        adresses = [a for _, a in liens]
        noter(rc == 0 and 'https://babash.github.io/Babash-NSI-SNT/charte/td-pilote/index.html' in adresses
              and not any('127.0.0.1' in a or 'localhost' in a for a in adresses),
              f'lien relatif : adresse publique dans le PDF, aucune adresse locale ({[a for a in adresses if "pilote" in a]})')
        lic = {k for k, a in liens if a.startswith('https://creativecommons.org/licenses/by-sa/4.0')}
        noter(pages > 0 and lic == set(range(1, pages + 1)), f'licence liée dans le pied de chaque page ({len(lic)} page(s) sur {pages})')
        noter(any(a.startswith('https://github.com/babash/Babash-NSI-SNT/') for a in adresses) and 'liens :' in out,
              '« Code source sur GitHub » : un lien cliquable dans le PDF, ligne « liens : » écrite')
        # 2. un lien vers une adresse locale qui n'est pas la page servie : PDF refusé et effacé
        u = ecrire('.temoin-t368-local.html', temoin_page('<h2 class="td-partie">Témoin T368</h2><p>Voir '
                                                           '<a href="http://127.0.0.1:9/ailleurs.html">ailleurs</a>.</p>'))
        rc, out = lancer('charte/imprimer-td.py', u, pdf)
        noter(rc != 0 and 'lien local dans le PDF' in out and not os.path.exists(pdf), 'lien local : PDF refusé et effacé')
        # 2 bis. (T459) une page faite sans le moteur (un cours : ordonnancement.html) : --document récrit son lien
        # relatif en adresse publique ; la même page imprimée par Chromium sans récriture garde l'adresse locale (à l'envers)
        doc = ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Cours témoin</title></head><body style="font-family: sans-serif">'
               '<p>Les exercices sont dans le <a href="../td-pilote/index.html">TD pilote</a>.</p></body></html>')
        u = ecrire('.temoin-t459-document.html', doc)
        rc, out = lancer('charte/imprimer-td.py', '--document', u, pdf)
        adresses = [a for _, a in urls_du_pdf()] if os.path.exists(pdf) else []
        noter(rc == 0 and adresses == ['https://babash.github.io/Babash-NSI-SNT/charte/td-pilote/index.html'],
              f'--document (un cours hors moteur) : lien relatif en adresse publique dans le PDF ({adresses})')
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(); pg.goto(u); pg.emulate_media(media='print')
            pg.pdf(path=pdf, format='A4'); b.close()
        brut = [a for _, a in urls_du_pdf()]
        noter(len(brut) == 1 and brut[0].startswith(base), f'à l\'envers : sans --document, Chromium écrit l\'adresse locale ({brut})')
        # 3. recueil : la feuille 2, data-nouvelle-page, imprime son encadré d'objectifs (et « Nom et prénom »)
        page2 = temoin_page('<h2 class="td-partie">Feuille 2</h2>').replace('<main class="td"', '<main class="td" data-nouvelle-page data-feuille="2"', 1)
        page2 = page2.replace("voir chaque nouveauté du moteur", "OBJECTIF DE LA FEUILLE DEUX")
        u1 = ecrire('.temoin-t368-f1.html', temoin_page('<h2 class="td-partie">Feuille 1</h2>'))
        u2 = ecrire('.temoin-t368-f2.html', page2)
        rc, out = lancer('charte/imprimer-td.py', u1, u2, pdf)
        texte = subprocess.run(['pdftotext', pdf, '-'], capture_output=True, text=True).stdout if os.path.exists(pdf) else ''
        noter(rc == 0 and 'OBJECTIF DE LA FEUILLE DEUX' in texte and texte.count('Nom et prénom') == 2,
              f'recueil : la feuille data-nouvelle-page imprime son encadré et « Nom et prénom » ({texte.count("Nom et prénom")} fois)')
    finally:
        for c in chemins:
            if os.path.exists(c):
                os.remove(c)


def essayer_t483(noter, base, pdf):
    """Le PDF d'un document ne dépend pas de la machine (14) ; le <title> d'une nouvelle feuille (15)."""
    from playwright.sync_api import sync_playwright
    conf, temoin = pdf[:-4] + '.conf', os.path.join(RACINE, 'charte', '.temoin-t483.html')
    dossier = os.path.join(RACINE, 'charte', '.temoin-t483')
    adresse = base + 'nsi-terminale/fichiers/architecture-os/ordonnancement.html'

    def empreinte():
        mots = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout.split('</head>')[-1]
        return mots, subprocess.run(['pdftoppm', '-r', '60', pdf], capture_output=True).stdout

    def infos():
        x = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
        return dict((k, v.strip()) for k, _, v in (l.partition(':') for l in x.splitlines()))

    def chromium_seul(env):
        with sync_playwright() as pw:
            b = pw.chromium.launch(env=env)
            p = b.new_page()
            p.goto(adresse)
            p.pdf(path=pdf, format='A4', print_background=True, prefer_css_page_size=True)
            b.close()
        return empreinte()

    try:
        with open(conf, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><include>/etc/fonts/fonts.conf</include>'
                    '<selectfont><rejectfont>' + ''.join(f'<pattern><patelt name="family"><string>{x}</string></patelt></pattern>'
                                                         for x in ('Roboto', 'Inter', 'DejaVu Sans Mono')) + '</rejectfont></selectfont></fontconfig>')
        sans = dict(os.environ, FONTCONFIG_FILE=conf)
        commande = [sys.executable, '-I', 'charte/imprimer-td.py', '--document', adresse, pdf]
        r1 = subprocess.run(commande, capture_output=True, text=True, cwd=RACINE)
        e1, i = empreinte(), infos()
        r2 = subprocess.run(commande, capture_output=True, text=True, cwd=RACINE, env=sans)
        e2 = empreinte()
        noter(r1.returncode == r2.returncode == 0 and e1 == e2 and len(e1[1]) > 1000,
              '--document : le même PDF avec et sans les polices de la machine')
        noter(chromium_seul(dict(os.environ)) != chromium_seul(sans), 'à l\'envers : Chromium seul donne deux PDF différents')
        noter(i.get('Author') == 'Babash - NSI Tani Malandi' and i.get('Subject') == 'Licence CC BY-SA 4.0',
              f"--document : auteur et licence dans les informations du PDF ({i.get('Author')}, {i.get('Subject')})")
        for nom, corps, attendu in (('sans auteur ni licence', '<p>Texte</p>', None),
                                    ('caractère absent', f'<p>Texte {chr(0x96E8)}</p>', 'police de la machine'),
                                    ('empattements', '<p style="font-family: Georgia, serif">Texte</p>', 'aucune police hébergée')):
            with open(temoin, 'w', encoding='utf-8') as f:
                f.write('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Témoin</title></head>'
                        f'<body style="font-family: sans-serif">{corps}</body></html>')
            if os.path.exists(pdf):
                os.remove(pdf)
            rc, out = lancer('charte/imprimer-td.py', '--document', base + 'charte/.temoin-t483.html', pdf)
            if attendu:
                noter(rc != 0 and attendu in out and not os.path.exists(pdf), f'--document, {nom} : refusé, sans PDF')
            else:
                noter(rc == 0 and 'Author' not in infos() and 'Subject' not in infos() and "n'écrit pas son auteur" in out,
                      f'--document, {nom} : rien n\'est posé dans le PDF, et c\'est dit')
        os.makedirs(dossier, exist_ok=True)
        lancer('charte/nouveau-td.py', dossier, '--id', 'temoin-t483', '--titre', 'Lire un arbre', '--niveau', 'Tle NSI', '--chapitre', 'Arbres')
        with open(os.path.join(dossier, 'index.html'), encoding='utf-8') as f:
            t = f.read()
        noter('<title>TD&#xa0;: Lire un arbre</title>' in t and '<h1>Lire un arbre</h1>' in t, 'nouveau-td.py : « TD : Titre » dans l\'onglet, le titre seul dans le bandeau')
        for titre in ('Les arbres', 'CC : Les arbres', 'Contrôle : Les arbres'):
            lancer('charte/nouveau-td.py', dossier, '--id', 'temoin-t483', '--titre', titre, '--niveau', 'Tle NSI', '--chapitre', 'Arbres',
                   '--controle', '--remplacer')
            with open(os.path.join(dossier, 'index.html'), encoding='utf-8') as f:
                t = f.read()
            noter('<title>CC&#xa0;: Les arbres</title>' in t and '>Contrôle<' in t, f'nouveau-td.py --controle, « {titre} » : « CC : Les arbres » dans l\'onglet')
        anciennes = [os.path.relpath(os.path.join(d, x), RACINE) for d, _, fs in os.walk(ICI) for x in fs if x.endswith('.html')
                     and re.search(r'<title>[^<]*en ligne\b', open(os.path.join(d, x), encoding='utf-8').read())]
        noter(not anciennes, f'charte/ : aucun <title> de l\'ancienne forme ({anciennes})')
    finally:
        for x in (conf, temoin, os.path.join(dossier, 'index.html')):
            if os.path.exists(x):
                os.remove(x)
        if os.path.isdir(dossier):
            os.rmdir(dossier)


def essayer_t489(noter, base, pdf):
    """Les polices relues dans le PDF d'un document, et le crédit entier d'une page écrite à deux (16)."""
    from playwright.sync_api import sync_playwright
    page, dessin = (os.path.join(RACINE, 'charte', '.temoin-t489' + x) for x in ('.html', '.svg'))
    nom, ancien = 'Babash - NSI Tani Malandi', b'le PDF deja en place'

    def ecrire(corps):
        with open(page, 'w', encoding='utf-8') as f:
            f.write('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Témoin</title></head>'
                    f'<body style="font-family: sans-serif"><p>Texte</p>{corps}</body></html>')
        with open(pdf, 'wb') as f:
            f.write(ancien)

    def polices():
        return {l.split()[0].split('+')[-1] for l in subprocess.run(['pdffonts', pdf], capture_output=True, text=True).stdout.splitlines()[2:]}

    def auteur():
        x = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
        return next((l.split(':', 1)[1].strip() for l in x.splitlines() if l.startswith('Author:')), '')

    adresse = base + 'charte/.temoin-t489.html'
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="40">{}</svg>'
    texte = '<text x="5" y="25" font-family="{}">Dessin</text>'
    image = '<img src=".temoin-t489.svg" alt="">'
    try:
        for cas, dans, corps, refuse in (
                ('image SVG, empattements', texte.format('Georgia, serif'), image, True),
                ('image SVG, Inter de la machine', texte.format('Inter, serif'), image, True),
                ('iframe', '', '<iframe srcdoc="<p style=font-family:serif>Cadre</p>"></iframe>', True),
                ('local()', '', '<style>@font-face { font-family: Maison; src: local("DejaVu Serif"), local("Liberation Serif") }</style>'
                                '<p style="font-family: Maison, sans-serif">Maison</p>', True),
                ('image SVG sans texte', '<path d="M0 0h20v20z"/>', image, False)):
            with open(dessin, 'w', encoding='utf-8') as f:
                f.write(svg.format(dans))
            ecrire(corps)
            rc, out = lancer('charte/imprimer-td.py', '--document', adresse, pdf)
            with open(pdf, 'rb') as f:
                intact = f.read() == ancien
            if refuse:
                noter(rc == 1 and intact and '- police ' in out, f'--document, {cas} : refusé, le PDF en place est intact')
            else:
                noter(rc == 0 and polices() == {'Inter-Regular'}, f'--document, {cas} : accepté ({sorted(polices())})')
            if cas == 'image SVG, empattements':
                with sync_playwright() as pw:
                    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(adresse); pg.pdf(path=pdf); b.close()
                noter(any('Serif' in x or 'Georgia' in x for x in polices()), f'à l\'envers : Chromium seul met la police du SVG dans le PDF ({sorted(polices())})')
        for corps, attendu in ((f'<p>Conçu par {nom} et Awa Diallo · Mayotte</p>', f'{nom} et Awa Diallo'),
                               (f'<p>Awa Diallo et {nom}, licence CC BY-SA 4.0</p>', f'Awa Diallo et {nom}'),
                               (f'<p>{nom}, pour ses élèves.</p><p><b>{nom}</b> et <b>Awa Diallo</b><br>Mayotte</p>', f'{nom} et Awa Diallo'),
                               (f'<p>{nom}, CC BY-SA 4.0</p>', nom)):
            ecrire(corps)
            lancer('charte/imprimer-td.py', '--document', adresse, pdf)
            noter(auteur() == attendu, f'--document, crédit : « {auteur()} »')
        reelle = 'snt/fichiers/controle-systeme-exploitation/controle-systeme-exploitation'
        if os.path.exists(os.path.join(RACINE, reelle + '.html')):
            lancer('charte/imprimer-td.py', '--document', base + reelle + '.html', pdf)
            noter(auteur() == nom + ' et Johanne Bakalara (enseignante de NSI à Bandrélé)', f'--document, une page écrite à deux : « {auteur()} »')
    finally:
        for x in (page, dessin):
            if os.path.exists(x):
                os.remove(x)


def essayer_t514(noter):
    """numeroter-feuilles.py : les lignes numérotées à la main d'un tableau papier comptent, et ne sont jamais récrites."""
    q = lambda sup: f'<section class="td-q" data-type="libre"{sup}><p>C</p></section>\n'
    ecran, papier = ' data-support="ecran"', ' data-support="papier"'
    table = lambda *n: f'<div class="td-table"{papier}><table>' + ''.join(f'<tr><th scope="row">{x}</th><td></td></tr>' for x in n) + '</table></div>\n'
    page = lambda attrs, corps: f'<script src="td-en-ligne.js"></script>\n<main class="td" data-td="t"{attrs}>\n{corps}</main>\n'
    pq, pp = ' data-premiere-question="%d"', ' data-premiere-question-papier="%d"'
    f1 = page(pq % 1 + pp % 4, table(1, '–', 2) + q(ecran) * 2 + table(3) + q(ecran) + q(''))
    f2 = page(pq % 5, q('') * 2)
    essais = [
        ('numéros justes', f1, f2, 0, 0, None),
        ('feuille 1 sans son premier numéro papier', f1.replace(pp % 4, ''), f2, 1, 0, (f1, f2)),
        ('feuille 2 mal numérotée', f1, f2.replace('"5"', '"2"'), 1, 0, (f1, f2)),
        ('un numéro du tableau faux', f1.replace('row">3<', 'row">4<'), f2, 1, 1, None),
        ('un tableau après une question sur papier', f1, page(pq % 5, q('') + table(6)), 1, 1, None),
        ('un tableau dans une question ne compte pas', f1, page(pq % 5, f'<section class="td-q" data-type="libre">{table(1, 2)}</section>\n'), 0, 0, None),
    ]
    for nom, a, b, rc_v, rc_e, ecrit in essais:
        with tempfile.TemporaryDirectory() as d:
            ch = [os.path.join(d, 'index.html'), os.path.join(d, 'feuille-2.html')]
            for c, t in zip(ch, (a, b)):
                open(c, 'w', encoding='utf-8').write(t)
            lus = lambda: tuple(open(c, encoding='utf-8').read() for c in ch)
            r1, o1 = lancer('charte/numeroter-feuilles.py', d, '--verifier')
            intact = lus() == (a, b)
            r2, o2 = lancer('charte/numeroter-feuilles.py', d)
            noter(intact and r1 == rc_v and r2 == rc_e and lus() == (ecrit or (a, b)),
                  f'numeroter-feuilles.py (T514) : {nom} (codes {r1} et {r2})')


def main():
    serveur = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencieux, directory=RACINE))
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{serveur.server_address[1]}/'
    pdf = os.path.join(RACINE, 'charte', '.essai-outils.pdf')
    resultats = []

    def noter(ok, msg):
        resultats.append(ok)
        print(('OK    ' if ok else 'ÉCHEC ') + msg)

    rc, out = lancer('charte/imprimer-td.py', base + PAGES[0], pdf)
    noter(rc == 0 and 'PDF vierge : oui' in out, 'gabarit : PDF vierge')
    for page in PAGES:
        if not os.path.exists(os.path.join(RACINE, page)):
            continue
        source = open(os.path.join(RACINE, page), encoding='utf-8').read()
        for nom, (sel, mot) in FUITES.items():
            temoin = os.path.join(os.path.dirname(os.path.join(RACINE, page)), '.temoin-fuite.html')
            regle = '<style>@media print { ' + sel + ' { display: block !important; } }</style>'
            open(temoin, 'w', encoding='utf-8').write(source.replace('</head>', regle + '</head>', 1))
            try:
                rc, out = lancer('charte/imprimer-td.py', base + os.path.relpath(temoin, RACINE).replace(os.sep, '/'), pdf)
            finally:
                os.remove(temoin)
            vu = rc != 0 and 'PDF vierge : NON' in out and ('imprimé(s)' in out or 'texte caché imprimé' in out)
            ligne = next((l.strip() for l in out.splitlines() if 'imprimé(s)' in l or 'caché imprimé' in l), '')
            noter(vu, f'{page} : {nom} imprimés : fuite vue ({ligne[:110]})')
    rc, out = lancer('charte/verifier-td.py', 'charte/gabarit-td/index.html')
    noter(rc == 0 and 'tout est juste' in out, 'gabarit : verifier-td.py, tout est juste')
    essayer_corrections_partielles(noter)
    essayer_correction_posee_fausse(noter)
    essayer_etroit(noter, base, pdf)
    essayer_mise_en_page(noter, base, pdf)
    essayer_densite(noter, base, pdf)
    essayer_t261(noter, base, pdf)
    essayer_t265(noter, base, pdf)
    essayer_t368(noter, base, pdf)
    essayer_pdf_publie(noter)
    essayer_t483(noter, base, pdf)
    essayer_t489(noter, base, pdf)
    essayer_t514(noter)
    rc, out = lancer('charte/numeroter-feuilles.py', '--tout', '--verifier')
    noter('Problème' not in out and 'Traceback' not in out, 'numeroter-feuilles.py --tout --verifier : tout le dépôt, sans problème (' + out.strip().splitlines()[-1] + ')')
    if os.path.exists(pdf):
        os.remove(pdf)
    serveur.shutdown()
    print(f'{sum(resultats)} / {len(resultats)} essais conformes')
    sys.exit(0 if all(resultats) else 1)


if __name__ == '__main__':
    main()
