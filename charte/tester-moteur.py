#!/usr/bin/env python3
"""Essais du moteur des TD en ligne (T177) : ce que fait la page, dans un vrai navigateur (Chromium, Playwright).

Usage (à la racine du dépôt) : python3 -I charte/tester-moteur.py [--pyodide URL]

Pages jouées : charte/gabarit-td/demonstration.html et charte/essais/moteur.html (un serveur local est lancé, puis
arrêté). Sans Python (Pyodide) : les questions « code » ne sont pas jouées ici (verifier-td.py les exécute).
1. Réponses acceptées (R2, R12) : pour chaque cas, des écritures justes acceptées ET des réponses fausses proches
   refusées (listes avec « et », virgules, points-virgules, barres, espaces, crochets ; le mot de la consigne devant
   la valeur ; l'unité ; une liste affichée par Python sans espaces ; l'ordre libre ; la casse et l'accord déclarés ;
   les commandes ; les nombres négatifs ; une liste collée refusée si une valeur a deux chiffres).
2. L'échelle d'aide (G59, R3) : rien avant d'essayer ; après un essai faux « Pas encore. Réessaie. » et « Un coup de
   pouce » (le retour ciblé d'abord, puis les coups de pouce) ; « Voir la correction » après deux ; data-seuils et
   data-retours="aussitot" ; aucun des anciens messages (« Presque », « Suis le programme », « Un coup de pouce peut
   t'aider »).
3. Le bloc « Automatismes » : un seul bouton, chaque question jugée, un état du bloc vrai.
4. L'écran : à 320, 360, 390 et 414 px, sur ces deux pages ET sur toutes les pages de TD du dépôt (--tout) : aucune
   ligne de code dont la première rangée est vide (le vrai retrait), aucun nom coupé au milieu, aucun caret d'un
   message d'erreur sous un autre mot, aucune page qui défile ; une ligne passée à la ligne porte « → » et sa suite
   est plus décalée que la ligne ; les messages d'erreur et un code aligné en colonnes ne passent pas à la ligne ;
   à 1440 px, la figure d'un côte à côte est épinglée ; aucune ligature dans le code ni dans les champs.
6. Le corrigé (window.tdCorrige) sur toutes les pages qui ont un « Trouve l'erreur » : chaque réponse imprimée est
   la réponse déclarée, retrait compris, et le moteur la juge juste ; imprimer-td.py --corrige refuse un nom de PDF
   qui ne finit pas par « -corrige.pdf ».
7. Un avancement enregistré (coup de pouce lu avant d'essayer) : le message dit toujours ce que montrent les boutons.
8. Les cases liées : la réponse de référence est acceptée sans charger Python.
5. Le papier (emulate_media print) : le tableau des automatismes est dans la colonne, à droite de la figure ; quatre
   options sur deux colonnes (ou quatre), jamais trois puis une ; les cases de « Je sais… » sont vides et à
   bord noir ; le cadre de dessin a la taille déclarée ; les lignes d'écriture sont des couches pleines (pas de
   dégradé répété) ; « À retenir » est imprimé.
11. T261 (remplir la page imprimée, C20) : le tableau des capacités des colonnes (verifier-td.py --capacites) essayé
   dans le navigateur ; une colonne à la largeur de son contenu (data-largeur-papier="contenu") : la même largeur dans le
   moteur, dans verifier-td.py et à l'impression, sans ligne coupée, et la même largeur de chaque cadre et dessin dans
   le moteur et verifier-td.py sur toutes les pages de TD du dépôt ; un cadre de code à sa largeur ; un côte à côte
   imbriqué sans data-proportions en 1/2 ; deux dessins en ligne (papier, 1440 et 320 px) ; data-compact ; la marque sur la
   rangée du numéro ; data-erreur="dessous" ; la réponse modèle (la première) ; les espaces insécables (jamais dans le
   code) ; à 320 px, une question bonus et « À ton tour » sans débordement ; ce que verifier-td.py refuse.
   T265 : data-largeur-papier="pleine" sur une courte ; un bloc d'automatismes à figure dans
   une colonne (papier) et la case sous la consigne d'un bloc de moins de 420 px (1000, 1100, 1440 px) ; à 320 px, les
   rangées de suite d'un code large sans bande ni filet.
   T472 : data-verbe-papier (le verbe sur papier et à l'écran, le code gardé), des consignes courtes à deux textes dans un
   tableau de deux colonnes, un span mal écrit refusé.
T268 : plus de débord hors du cadre ; un code trop large prend toute la largeur du cadre (td-serre), puis est réduit
   jusqu'à 10 pt (td-ajuste), et seulement ensuite passe à la suite ; le symbole des bonus (SYMBOLE_BONUS) à côté du
   numéro, sans rangée plus haute, dans « Pour aller plus loin », la pastille d'écran et la légende posée par le moteur.
Code de sortie : 0 si tout est conforme.

Les étoiles (T331) : python3 -I charte/tester-moteur.py --etoiles [page.html …] (sans page : toutes les pages de TD
  du dépôt), à l'écran et sur papier : aucun ★ ne désigne un bonus (le coffre), « À retenir » garde son ★ et n'a aucun
  coffre ; les ★ que le moteur laisse (une phrase) sont listés, avec leurs lignes dans la source.

Relevé des lignes de code qui passent encore à la suite (T268, la liste de ce que les Ateliers raccourcissent) :
  python3 -I charte/tester-moteur.py --lignes-coupees [page.html …] [--json fichier.json]
  (sans page : toutes les pages de TD du dépôt) ; à 1440 et 1000 px, page par page : la question, le numéro de la
  ligne dans son cadre, sa longueur, le nombre de rangées et le début de la ligne ; aussi les cadres qui défilent
  (code aligné en colonnes, message d'erreur, console). Ce relevé ne fait pas échouer : il informe.
"""
import functools
import importlib.util
import http.server
import os
import re
import subprocess
import sys
import threading

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOUT = '--tout' in sys.argv
echecs = []

# mesure du code à l'écran (d'après les outils du Gardien T181) : lignes au retrait faussé (première rangée sans code),
# noms coupés, carets décalés, suites sans « → » ou pas plus décalées que leur ligne, messages d'erreur coupés
MESURE_CODE = r"""() => {
  let lignes = 0, poussees = 0, mots = 0, sansFleche = 0, malDecalees = 0, carets = 0, decales = 0, errCoupees = 0, casesCoupees = 0;
  document.querySelectorAll('pre.td-code').forEach(p => {
    if (p.offsetParent === null || p.closest('.td-correction')) return;
    // une case de code à trous qui dépasse de son cadre ou de sa ligne (Gardien T210) : coupée au bord, ou cadre qui défile pour elle
    const rp = p.getBoundingClientRect(), cs = getComputedStyle(p), bd = parseFloat(cs.borderRightWidth) || 0, bg = parseFloat(cs.borderLeftWidth) || 0;
    p.querySelectorAll('input.td-trou').forEach(i => { if (i.offsetParent === null) return; const ri = i.getBoundingClientRect(), c = i.closest('.td-c');
      const rc = c ? c.getBoundingClientRect() : rp;
      // (une ligne figée ou un code aligné défile dans son cadre par construction, comme sur main : non compté)
      if (c && c.closest('.td-l-fige, .td-aligne')) return;
      if (ri.right > rp.right - bd + 0.5 || ri.left < rp.left + bg - 0.5 || ri.right > rc.right + 2) casesCoupees++; });
    const lh = parseFloat(getComputedStyle(p).lineHeight) || 20;
    p.querySelectorAll(':scope > .td-l').forEach(l => {
      if (getComputedStyle(l).display === 'none') return;
      lignes++;
      const R = l.getBoundingClientRect(); if (R.height < lh * 1.5) return;
      const acc = n => n.nodeType === 1 ? (n.matches('.td-num, .td-ind') ? NodeFilter.FILTER_REJECT : n.matches('input') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP)
        : (n.parentElement.closest('.td-num, .td-ind') ? NodeFilter.FILTER_REJECT : (n.textContent.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT));
      const w = document.createTreeWalker(l, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT, { acceptNode: acc });
      const n = w.nextNode(); let premier = null;
      if (n) { if (n.nodeType === 1) premier = n.getBoundingClientRect(); else { const i = n.textContent.search(/\S/), r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); premier = r.getBoundingClientRect(); }
        if (premier.top - R.top > lh * 0.6) poussees++; }
      // la suite : plus à droite que le début de la ligne, et « → » dans la marge (si la ligne a un numéro)
      const tw = document.createTreeWalker(l, NodeFilter.SHOW_TEXT, { acceptNode: x => x.parentElement.closest('.td-num, .td-ind') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
      let prev = null, t, gaucheSuite = Infinity;
      while ((t = tw.nextNode())) for (let k = 0; k < t.length; k++) {
        const ch = t.textContent[k]; const r = document.createRange(); r.setStart(t, k); r.setEnd(t, k + 1); const b = r.getBoundingClientRect();
        if (!b.width) continue;
        if (premier && b.top > premier.top + lh * 0.5 && /\S/.test(ch)) gaucheSuite = Math.min(gaucheSuite, b.left);
        if (!/\w/.test(ch)) { prev = null; continue; }
        if (prev && b.top > prev.top + lh * 0.5) mots++;
        prev = b;
      }
      if (premier && gaucheSuite < premier.left + 2) malDecalees++;
      const num = l.querySelector(':scope > .td-num');
      if (num && getComputedStyle(num).display !== 'none' && !p.classList.contains('td-sans-num') && !/→/.test(getComputedStyle(num, '::after').content)) sansFleche++;
    });
  });
  document.querySelectorAll('pre.td-erreur').forEach(p => {
    if (p.offsetParent === null) return;
    const lh = parseFloat(getComputedStyle(p).lineHeight) || 20;
    const L = [...p.querySelectorAll(':scope > .td-l')];
    L.forEach((l, i) => {
      if (l.getBoundingClientRect().height > lh * 1.5) errCoupees++;
      const m = l.textContent.match(/^(\s*)(\^+|~+\^+~*)\s*$/); if (!m || i === 0) return;
      const f = (e, k) => { const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (k < n.length) return [n, k]; k -= n.length; } return null; };
      const a = f(L[i - 1], m[1].length), b = f(l, m[1].length); if (!a || !b) return;
      const ra = document.createRange(); ra.setStart(a[0], a[1]); ra.setEnd(a[0], a[1] + 1);
      const rb = document.createRange(); rb.setStart(b[0], b[1]); rb.setEnd(b[0], b[1] + 1);
      carets++; if (Math.abs(rb.getBoundingClientRect().left - ra.getBoundingClientRect().left) > 2) decales++;
    });
  });
  return { lignes, poussees, mots, suites_sans_fleche: sansFleche, suites_mal_decalees: malDecalees, carets, decales, erreurs_coupees: errCoupees, cases_coupees: casesCoupees,
    page: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1 };
}"""


def ok(cond, quoi):
    print(('  ok    ' if cond else '  ÉCHEC ') + quoi)
    if not cond:
        echecs.append(quoi)


def serveur():
    class Silencieux(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    gest = functools.partial(Silencieux, directory=RACINE)
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), gest)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def repondre(p, qid, valeur):
    """Remet la question à zéro (nouvelle page), écrit la valeur, vérifie ; renvoie True si « juste »."""
    p.fill(f'#{qid} input.td-champ', valeur)
    p.click(f'#{qid} .td-actions .td-principal', force=True) if p.is_visible(f'#{qid} .td-actions .td-principal') else p.press(f'#{qid} input.td-champ', 'Enter')
    return p.evaluate(f"document.getElementById('{qid}').classList.contains('td-est-juste')")


CAS = [
    # (page, question, justes, fausses)
    ('demo', 'q1', ['1 4 9', '1, 4 et 9', '1,4,9', '[1, 4, 9]', '1;4;9', '1/4/9', '1 | 4 | 9', '1 → 4 → 9', '1-4-9', '149', '1, 4, et 9'],
     ['1 5 9', '1 4', '9 4 1', '1 4 9 5', '14 9', '1 4 9 et 5']),
    ('demo', 'q2', ['6', '6 nœuds', '6 noeuds', 'taille 6', 'la taille : 6', 't = 6', 't=6', 'taille = 6 nœuds', 'Taille 6'],
     ['5', 'taille 5', '16', '6 5', 't = 66', 'taille6x']),
    ('demo', 'q3', ['3', 'h = 3', 'hauteur 3', '3 arêtes', 'la hauteur est 3', 'hauteur vaut 3'], ['4', 'h = 4', 'hauteur 33', 'h3x']),
    ('demo', 'q6', ['12 5 9', '12, 5 et 9', 'chemin : 12, 5, 9', '[12, 5, 9]'], ['12 9', '12 5 2 9', '1259', '12 5', '5 12 9']),
    ('demo', 'q15', ['12 18 15', '12, 18, 15', '12 → 18 → 15'], ['121815', '12 15 18', '12 18']),
    ('demo', 'q16', ['3', '3 comparaisons'], ['2', '3 4', '33']),
    ('essais', 'e1', ['P N', 'N P', 'P et N', 'N, P', 'n et p'], ['P', 'P N Q', 'P P']),
    ('essais', 'e2', ['droite', 'droit', 'Droite', 'droites'], ['gauche', 'drop', 'dr']),
    ('essais', 'e3', ['SELECT nom FROM eleve', 'select nom from eleve', 'Select Nom From Eleve'], ['SELECT nom FROM eleves', 'SELECT prenom FROM eleve']),
    ('essais', 'e4', ['ls -la', 'ls -al', 'ls -l -a', '$ ls -la', 'ls  -la'], ['LS -la', 'ls -l', 'ls -lah', 'ls la']),
    # T326 : l'élision (« d'Ibrahim » pour « de Ibrahim ») ; jamais une autre valeur, ni un mot collé sans apostrophe
    ('essais', 'e-elision', ["Ibrahim", "l'enfant droit d'Ibrahim", "c'est l'enfant droit d'Ibrahim", "l’enfant droit d’Ibrahim", "enfant droit de Ibrahim"],
     ["l'enfant droit d'Anli", "d'Ibrahima", "l'enfant droit dIbrahim", "l'enfant gauche d'Ibrahim"]),
    ('essais', 'e5', ['-1 4 -3', '-1, 4, -3', '[-1, 4, -3]', '-1 ; 4 ; -3', '-1, 4 et -3'], ['1 4 3', '-1 4 3', '-1-4-3', '-1 -4 -3']),
    ('essais', 'e6', ['20 10 15 30 25', '20, 10, 15, 30 et 25'], ['2010153025', '20 10 15 25 30']),
    ('essais', 'e7', ['Python', 'python', 'Python.'], ['Pyhton', 'Python 3']),
    # T207 : « les » avant « le » ; un article est un mot entier
    ('essais', 'e12', ['Mammifères', 'les Mammifères', 'les mammifères', 'la Mammifères', "l'Mammifères", 'groupe : Mammifères', 'le groupe : Mammifères'],
     ['les Oiseaux', 'lesMammifères', 'Oiseaux', 's Mammifères', 'les Mammifères et les Oiseaux']),
    # T368 : l'espace entre un nombre et son unité ne compte pas ; jamais un autre nombre ni une autre unité
    ('essais', 'e-unite', ['20 kg', '20kg', '20 KG', '20  kg'], ['2 kg', '200kg', '20 g', '20', '2 0kg', '20 kg 5']),
    ('essais', 'e-unite2', ['350 k€', '350k€', '350 K€'], ['35 k€', '3500k€', '350 €', '350', '35 0k€']),
    ('essais', 'e-unite3', ['chmod 600 logs.txt', 'ps7 ps6', '20 points'], ['chmod 600logs.txt', 'ps7ps6', '20points']),
    # T510 (règle R13) : comme Linux les lit ; un « / » final seulement après ce qui peut être un dossier
    ('essais', 'e-cmd-grep', ['grep password L.txt', 'grep  "password"  L.txt', 'grep password<L.txt', 'grep password <L.txt', 'grep "password"< L.txt'],
     ['grep password L.txt/', 'grep password < L.txt/', 'grep password </ L.txt', 'grep password/ L.txt', 'grep "password"L.txt', 'grep/ password L.txt', 'Grep password L.txt', 'grep passwordL.txt']),
    ('essais', 'e-cmd-cp', ['cp web.html ../TP1', 'cp web.html ../TP1/', 'cp web.html "../TP1"/', 'cp web.html ../TP1/web.html', '$ cp  web.html ../TP1/'],
     ['cp web.html/ ../TP1', 'cp web.html ../TP1/web.html/', 'cp/ web.html ../TP1', 'cp "web.html"../TP1', 'cp ../TP1/ web.html', 'cp web.html ../tp1/']),
    ('essais', 'e-cmd-cd', ['cd ../Projets', 'cd ../Projets/', 'cd ..;cd Projets', 'cd ../; cd Projets/', 'cd .. ;cd Projets/'], ['cd/ ../Projets', 'cd ../projets/', 'cd ..;/ cd Projets', 'cd .. cd Projets', 'cd .. & cd Projets']),
    ('essais', 'e-cmd-rm', ['rm notes', 'rm -r archives', 'rm -r archives/'], ['rm notes/', 'rm archives/', 'rm archives', 'rm/ notes']),
    ('essais', 'e-cmd-chmod', ['chmod 755 cours', 'chmod 755 cours/', 'chown prof cours/', 'kill 450', 'pwd'], ['chmod 755/ cours', 'chown prof/ cours', 'kill 450/', 'pwd/']),
    # T514 : bash ne lit pas une option de kill écrite après le numéro ; ls, ou le programme kill lancé par sudo, si
    ('essais', 'e-cmd-chmod', ['kill -KILL 450', 'kill -s KILL 450', 'sudo kill -KILL 450', 'sudo kill 450 -KILL', 'cd TP1 ; kill -KILL 450', 'ls -l TP1', 'ls TP1 -l'],
     ['kill 450 -KILL', 'kill 450 -s KILL', 'kill -s 450 KILL', 'cd TP1 ; kill 450 -KILL', 'kill -kill 450', 'kill KILL 450']),
    ('essais', 'e-cmd-fichiers', ['mv Makefile ../TP1', 'mv Makefile ../TP1/', 'ls conf.d', 'ls conf.d/'], ['mv Makefile/ ../TP1', 'mv Makefile/ ../TP1/']),
    ('essais', 'e-cmd-chemin', ['/home/eleve/nsi', '/home/eleve/nsi/', '/home/eleve/L.txt'], ['/home/eleve/L.txt/', 'home/eleve/nsi', '/home/eleve/Nsi']),
    ('essais', 'e-phrase', ['7', 'il y en a 7', 'renvoie 7', '7 jours', 'il y en a 7 jours'], ['5', 'il y en a 5', 'renvoie 6', '75', 'il y en a 77']),
]


def verificateur():
    """charte/verifier-td.py, importé (son nom a un tiret) : ses constantes et sa règle de largeur, à comparer au moteur."""
    spec = importlib.util.spec_from_file_location('verifier_td', os.path.join(RACINE, 'charte', 'verifier-td.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lire(v, html):
    lu = v.Lecteur()
    lu.feed(html)
    return lu


def essais_t261(p, base, pages):
    """T261 : remplir la page imprimée (critique C20). Chaque nouveauté du LISEZMOI et de MISE-EN-PAGE.md, essayée."""
    print('11. T261 et T265 : colonne et cadre à la largeur du contenu, capacités des colonnes, 1/2 imbriqué, le coffre des bonus dans les tableaux, '
          'réponse modèle, ligne pleine, espaces insécables, bandes d\'indentation, code large à l\'écran, automatismes, data-compact, '
          'figures en ligne, data-erreur="dessous", outils')
    v = verificateur()
    nbsp = chr(0xA0)
    # 11a. le tableau des capacités (verifier-td.py --capacites, recopié dans MISE-EN-PAGE.md) : dans le navigateur, une
    # ligne de cette longueur tient sur une rangée, et une ligne de 2 caractères de plus passe à la ligne
    cas = []
    for prop, pp in [(None, None)] + list(v.PROPORTIONS.items()):
        w = v.PAGE_MM if pp is None else (v.PAGE_MM - v.ECART_MM) * pp[0] / sum(pp)
        for num in (True, False):
            cas.append((prop, num, min(int((w - (v.CADRE_NUM_MM if num else v.CADRE_MM)) / v.MM_CAR), 80)))
    source = open(os.path.join(RACINE, 'charte', 'essais', 'moteur.html'), encoding='utf-8').read()
    tete = source[:source.index('<h2 class="td-partie">')]
    corps = ''
    for k, (prop, num, cap) in enumerate(cas):
        lignes = ['x = ' + '7' * (cap - 4), 'y = ' + '7' * (cap - 2), 'z']
        pre = f'<pre class="td-code" id="cap{k}"{"" if num else " data-numeros=\"non\""}>\n' + '\n'.join(lignes) + '</pre>'
        corps += pre if prop is None else f'<div class="td-cote-a-cote" data-proportions="{prop}"><div class="td-col">{pre}</div><div class="td-col"><p>.</p></div></div>'
    temoin = os.path.join(RACINE, 'charte', 'essais', '.temoin-capacites.html')
    open(temoin, 'w', encoding='utf-8').write(tete + corps + '</main></body></html>')
    try:
        p.set_viewport_size({'width': 794, 'height': 1123}); p.emulate_media(media='screen')
        p.goto(base + '/charte/essais/.temoin-capacites.html'); p.wait_for_timeout(300); p.emulate_media(media='print'); p.wait_for_timeout(200)
        h = p.evaluate("""n => [...Array(n).keys()].map(k => [...document.querySelectorAll('#cap' + k + ' > .td-l')].map(l => l.getBoundingClientRect().height))""", len(cas))
    finally:
        os.remove(temoin)
    for (prop, num, cap), (h1, h2, h3) in zip(cas, h):
        nom = f'{prop or "toute la largeur"}, {"avec" if num else "sans"} numéros'
        ok(h1 < 1.5 * h3, f'capacité {nom} : une ligne de {cap} caractères tient sur une rangée ({h1:.0f} px, une rangée : {h3:.0f} px)')
        if cap < 80:
            ok(h2 > 1.5 * h3, f'capacité {nom} : une ligne de {cap + 2} caractères passe à la ligne (le tableau n\'est pas trop prudent)')

    # 11b. une colonne à la largeur de son contenu : le moteur, verifier-td.py et l'impression comptent la même largeur
    p.emulate_media(media='screen'); p.goto(pages['essais']); p.wait_for_timeout(300); p.emulate_media(media='print'); p.wait_for_timeout(200)
    lu = lire(v, source)
    noeud = lambda i: next(lu.racine.tous(lambda e: e.attrs.get('id') == i))
    for cid in ('m1', 'm4'):
        r = p.evaluate("""id => { const mm = 25.4 / 96, c = document.getElementById(id);
            const rangs = [...c.querySelectorAll('pre .td-l')].map(l => l.getBoundingClientRect().height);
            return { calc: c.tdLargeurs, reel: [...c.querySelectorAll(':scope > .td-col')].map(x => x.getBoundingClientRect().width * mm),
                     rangs: Math.max(...rangs) / Math.min(...rangs) }; }""", cid)
        py = v.largeurs_contenu(noeud(cid), v.PAGE_MM)
        ok(r['calc'] and py and all(abs(a - b) < 0.01 for a, b in zip(r['calc'], py)), f'{cid} : la même largeur dans le moteur ({r["calc"]}) et dans verifier-td.py ({py})')
        ok(r['calc'] and all(abs(a - b) < 0.3 for a, b in zip(r['calc'], r['reel'])), f'{cid} : imprimées, les colonnes ont la largeur calculée ({[round(x, 1) for x in r["reel"]]} mm)')
        ok(r['rangs'] < 1.4, f'{cid} : aucune ligne de code ou de console ne passe à la ligne dans sa colonne')
    r = p.evaluate("""() => { const mm = 25.4 / 96, x = document.getElementById('m5'); return [x.getBoundingClientRect().width * mm, x.parentElement.getBoundingClientRect().width * mm]; }""")
    ok(r[0] < 40 and r[1] > 150, f'm5 : un cadre de code à la largeur de ses lignes ({r[0]:.1f} mm, dans {r[1]:.1f} mm)')
    # 11c. un côte à côte imbriqué sans data-proportions est en 1/2 (avant : les proportions de son parent)
    r = p.evaluate("""() => [...document.querySelectorAll('#m7 > .td-col')].map(x => x.getBoundingClientRect().width)""")
    ok(abs(r[0] - r[1]) < 1, f'm7 (imprimé) : imbriqué dans un 1/3, ses deux colonnes sont égales ({[round(x) for x in r]} px)')
    # 11d. deux dessins côte à côte (data-disposition="ligne")
    hauts = lambda: p.evaluate("""() => [...document.querySelectorAll('#m8 > svg')].map(s => { const b = s.getBoundingClientRect(); return [b.top, b.left]; })""")
    r = hauts()
    ok(abs(r[0][0] - r[1][0]) < 1 and r[1][1] > r[0][1], f'm8 (imprimé) : les deux dessins côte à côte ({r})')
    # 11e. data-compact : un interligne serré pour de bon
    r = p.evaluate("""() => ['m9', 'm10'].map(i => document.getElementById(i).getBoundingClientRect().height)""")
    ok(r[0] < 0.93 * r[1], f'data-compact : le code de 4 lignes est plus court de {round(100 * (1 - r[0] / r[1]))} % ({r[0]:.0f} px contre {r[1]:.0f} px)')
    # 11f. (T268) une question bonus du tronc, dans un tableau : le symbole des bonus (le coffre) à côté du numéro, sur la même
    # ligne ; la colonne des numéros : 17 mm, ou 10 mm dans une colonne étroite (14 mm si le tableau a une question
    # bonus), 12 mm dans un tableau de deux colonnes (14 mm de même) ;
    # aucune étoile ; rien dans un tableau de « Pour aller plus loin »
    r = p.evaluate("""() => { const mm = 25.4 / 96; return [...document.querySelectorAll('table.td-groupe')].map(t => ({
        bonus: [...t.querySelectorAll('th.td-groupe-n > svg.td-symbole-bonus')].map(s => s.getAttribute('data-symbole')),
        ligne: [...t.querySelectorAll('th.td-groupe-n > svg.td-symbole-bonus')].every(s => { const n = s.parentElement.querySelector('.td-q-num').getBoundingClientRect(), b = s.getBoundingClientRect();
          return Math.abs((n.top + n.bottom) / 2 - (b.top + b.bottom) / 2) < 3 && b.left >= n.right - 0.5 && b.right <= s.parentElement.getBoundingClientRect().right + 0.5; }),
        num: Math.round(t.querySelector('tbody th.td-groupe-n').getBoundingClientRect().width * mm * 10) / 10,
        etroit: t.classList.contains('td-groupe-etroit'), deux: t.classList.contains('td-groupe-2'), loin: !!t.closest('.td-aller-plus-loin'),
        etoiles: t.textContent.split(String.fromCharCode(0x2605)).length - 1 })); }""")
    avec = [t for t in r if t['bonus']]
    ok(len(avec) >= 2 and all(set(t['bonus']) == {'coffre'} and t['ligne'] for t in avec) and all(t['etoiles'] == 0 for t in r),
       f'le coffre à côté du numéro, sur la même ligne, dans la colonne ; aucune étoile dans un tableau ({avec})')
    ok(all(abs(t['num'] - ((14 if t['bonus'] else 10) if t['etroit'] else (14 if t['bonus'] else 12) if t['deux'] else 17)) < 0.6 for t in r),
       'la colonne des numéros : 17 mm, 10 mm (étroite), 12 mm (tableau de deux colonnes), 14 mm (étroite ou deux colonnes, avec un bonus) '
       f'({[(t["num"], t["etroit"], t["deux"], bool(t["bonus"])) for t in r]})')
    loin = [t for t in r if t['loin']]
    ok(len(loin) == 1 and not loin[0]['bonus'] and loin[0]['etoiles'] == 0, f'« Pour aller plus loin » : un tableau sans symbole ni étoile ({loin})')
    r = p.evaluate("""() => ['leg1', 'leg2'].map(i => { const e = document.getElementById(i); return { s: e.querySelectorAll('svg.td-symbole-bonus').length,
        etoile: e.textContent.includes(String.fromCharCode(0x2605)), texte: e.textContent.replace(/\\s+/g, ' ').trim() }; })""")
    ok(all(x['s'] == 1 and not x['etoile'] and 'Question marquée' in x['texte'] and 'en plus, pour aller plus loin.' in x['texte'] for x in r),
       f'la légende : posée par le moteur (span.td-legende-bonus), et « Question marquée ★ » déjà écrit, chacune avec le coffre, sans étoile ({r})')
    # T331 : « 1 bonus ★ » déjà écrit et span.td-marque-bonus : le coffre, sans étoile ; le coffre d'une phrase est lu
    # « coffre » par un lecteur d'écran (role="img", aria-label) ; « À retenir » garde son étoile (feuille de style)
    r = p.evaluate("""() => { const e = document.getElementById('leg3'), l = document.querySelector('#leg1 svg');
        return { s: e.querySelectorAll('svg.td-symbole-bonus[role="img"][aria-label="coffre"]').length, etoile: e.textContent.includes(String.fromCharCode(0x2605)),
          legende: l && l.getAttribute('role') === 'img' && l.getAttribute('aria-label') === 'coffre' && !l.hasAttribute('aria-hidden') }; }""")
    ok(r['s'] == 2 and not r['etoile'] and r['legende'], f'« 1 bonus ★ » et la marque td-marque-bonus : le coffre, lu « coffre » par un lecteur d\'écran, comme celui de la légende ({r})')
    # 11f bis. (T268, C22) imprimé : dans un code à trous, 6,2 mm seulement pour une ligne qui a une case ; chaque case de
    # t1 à la place de sa réponse modèle (« 0 » : 12 mm ; « taille(a.droit) », 15 caractères : 40 mm) ; la consigne papier ;
    # le côte à côte « papier seulement », côte à côte sur papier
    r = p.evaluate("""() => { const mm = 25.4 / 96, h = l => Math.round(l.getBoundingClientRect().height * mm * 10) / 10;
        const ls = [...document.querySelectorAll('#t1 pre.td-code .td-l')];
        const c = document.querySelectorAll('#c22 > .td-col');
        return { avec: ls.filter(l => l.querySelector('.td-trou')).map(h), sans: ls.filter(l => !l.querySelector('.td-trou')).map(h),
                 cases: [...document.querySelectorAll('#t1 .td-trou')].map(i => Math.round(i.getBoundingClientRect().width * mm)),
                 consigne: document.querySelector('#t1 .td-consigne').innerText.trim(),
                 cote: c[1].getBoundingClientRect().left > c[0].getBoundingClientRect().right - 1 }; }""")
    ok(all(5.9 <= x <= 6.6 for x in r['avec']) and r['sans'] and all(x < 5.5 for x in r['sans']),
       f'code à trous imprimé : 6,2 mm pour les lignes à case, la hauteur d\'un code ordinaire pour les autres ({r["avec"]}, {r["sans"]})')
    ok(r['cases'] == [12, 40], f'data-trous-papier="reponse" : chaque case à la place de sa réponse modèle (12 et 40 mm attendus : {r["cases"]})')
    ok(r['consigne'] == 'Compléter la fonction dans les cases.', f'data-consigne-papier : la consigne papier imprimée (« {r["consigne"]} »)')
    ok(r['cote'], 'data-ecran="pile" : côte à côte sur papier')
    # 11f ter. (T472) imprimé : data-verbe-papier ne change que le verbe, le code de la phrase garde sa police ; quatre
    # consignes courtes qui portent leurs deux textes restent dans un tableau de deux colonnes (seul le texte imprimé compte)
    VERBE = """() => { const t = s => document.querySelector(s).innerText.replace(/\\s+/g, ' ').trim();
        const boite = document.querySelector('#v2').previousElementSibling;
        return { textes: [t('#v0'), t('#v1 .td-consigne')], code: document.querySelectorAll('#v1 .td-consigne code').length,
                 tableau: boite.matches('.td-groupe-boite') ? boite.querySelector('table').className : 'aucun',
                 cases: [...boite.querySelectorAll('td.td-groupe-q')].map(c => c.innerText.replace(/\\s+/g, ' ').trim()) }; }"""
    r = p.evaluate(VERBE)
    ok(r['textes'] == ['Lire chaque ligne de notes = [12, 7].', 'Lire notes[1], puis expliquer la valeur de len(notes).'] and r['code'] == 2,
       f'data-verbe-papier : le verbe à l\'infinitif sur papier, le code gardé ({r["textes"]})')
    ok('td-groupe-2' in r['tableau'].split() and 'Donner la valeur de notes[1].' in r['cases'] and not any('Donne ' in c or 'Calcule ' in c for c in r['cases']),
       f'quatre consignes courtes à deux textes : un tableau de deux colonnes, le texte papier seul ({r["tableau"]} ; {r["cases"]})')
    r = p.evaluate("""() => { const q = document.getElementById('t1'); q.setAttribute('data-trous-lignes', 'toutes');
        const v = [...q.querySelectorAll('pre.td-code .td-l')].map(l => Math.round(l.getBoundingClientRect().height * 25.4 / 96 * 10) / 10);
        q.removeAttribute('data-trous-lignes'); return v; }""")
    ok(all(5.9 <= x <= 6.6 for x in r), f'data-trous-lignes="toutes" : l\'ancien rendu, 6,2 mm pour toutes les lignes ({r})')
    # 11g. data-erreur="dessous" : le code à la largeur de ses lignes, la zone de réponse prend le reste
    r = p.evaluate("""() => { const b = s => document.querySelector('#r2 > ' + s).getBoundingClientRect(), q = document.getElementById('r2').getBoundingClientRect();
        return { code: b('pre.td-code').width / q.width, rep: b('.td-reponse').width / q.width }; }""")
    ok(r['code'] < 0.4 and r['rep'] > 0.55, f'data-erreur="dessous" : le code étroit à sa largeur, la réponse à côté prend le reste ({r})')
    # 11h. la réponse modèle d'une courte : la première réponse permise
    r = p.evaluate("""() => document.querySelector('[data-td]').tdFeuille.questions.find(q => q.id === 'm11').modele""")
    ok(r == '3', f'm11 : la réponse modèle est la première réponse permise (« {r} »), pas la plus longue')
    # 11i. espaces insécables à l'affichage, jamais dans le code
    t = p.evaluate("""() => document.getElementById('m13').textContent""")
    ok(f'«{nbsp}entre' in t and f'guillemets{nbsp}»' in t and f'phrase{nbsp}«' not in t and f'{nbsp}:' in t and f'question{nbsp}?' in t,
       f'm13 : espace insécable devant « : », « ? », « » » et après « « » (« {t} »)')
    ok(p.evaluate("""() => [...document.querySelectorAll('pre, code')].every(x => !x.textContent.includes(String.fromCharCode(0xA0)))"""),
       'aucune espace insécable posée dans un code')
    ok(p.evaluate("""() => getComputedStyle(document.getElementById('m14')).whiteSpace""") == 'nowrap', 'td-insecable : le mot ne se coupe pas')
    p.emulate_media(media='screen')
    for w in (1440, 320):
        p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(200)
        r = hauts()
        ok(abs(r[0][0] - r[1][0]) < 1, f'm8 à {w} px : les deux dessins côte à côte')
        if w == 1440:
            r = p.evaluate("""() => [...document.querySelectorAll('#m7 > .td-col')].map(x => x.getBoundingClientRect().width)""")
            ok(abs(r[0] - r[1]) < 1, f'm7 à 1440 px : colonnes égales ({[round(x) for x in r]})')
    # 11j. à 320 px, une question bonus et « À ton tour » d'un bloc d'automatismes : la consigne sous le titre, rien ne déborde
    r = p.evaluate("""() => { const q = document.getElementById('m11'); return { defile: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        dessous: q.querySelector('.td-consigne').getBoundingClientRect().top >= q.querySelector('.td-q-titre').getBoundingClientRect().bottom - 1,
        dedans: q.querySelector('.td-consigne').scrollWidth <= q.querySelector('.td-consigne').clientWidth + 1 }; }""")
    ok(r['defile'] <= 0 and r['dessous'] and r['dedans'], f'm11 à 320 px : la consigne sous le titre, la page ne défile pas ({r})')
    p.set_viewport_size({'width': 1280, 'height': 900})

    # 11m. (T265) data-largeur-papier="pleine" sur une courte ; un bloc d'automatismes à figure dans une colonne
    p.emulate_media(media='print'); p.set_viewport_size({'width': 794, 'height': 1123}); p.wait_for_timeout(200)
    r = p.evaluate("""() => { const q = document.getElementById('m15'), i = q.querySelector('input.td-champ'), m = document.getElementById('m16');
        return { rangee: q.classList.contains('td-courte-ligne'), tableau: q.classList.contains('td-groupe-membre'),
                 part: i.getBoundingClientRect().width / q.getBoundingClientRect().width,
                 dessous: i.getBoundingClientRect().top > q.querySelector('.td-consigne').getBoundingClientRect().bottom - 1,
                 voisine: m.classList.contains('td-groupe-membre') }; }""")
    ok(not r['rangee'] and not r['tableau'] and not r['voisine'] and r['part'] > 0.85 and r['dessous'],
       f'm15 (imprimé) : data-largeur-papier="pleine", la ligne sous la consigne, jusqu\'au bord de sa colonne, hors tableau ({r})')
    r = p.evaluate("""() => { const s = document.querySelector('#m19').closest('.td-cote-a-cote').querySelector(':scope > .td-col > svg'),
        t = document.querySelector('#m19 table.td-groupe'); if (!s || !t) return null; const a = s.getBoundingClientRect(), b = t.getBoundingClientRect();
        return { cote: a.right <= b.left + 1, imbrique: !!s.closest('.td-col .td-col'), haut: Math.abs(a.top - b.top) < 60 }; }""")
    ok(r and r['cote'] and r['imbrique'] and r['haut'], f'm19 (imprimé) : dans une colonne, la figure du bloc d\'automatismes à côté de son tableau ({r})')
    p.emulate_media(media='screen')
    # à l'écran (T268) : plus de débord hors du cadre. m17 (97 caractères) ne tient pas, même à 10 pt : cadre resserré, taille
    # normale, la ligne passe à la suite avec « → » ; q12 de la démonstration (80 caractères) tient à 10 pt au moins
    p.set_viewport_size({'width': 1440, 'height': 900}); p.wait_for_timeout(400)
    r = p.evaluate("""() => { const pre = document.getElementById('m17'), lh = parseFloat(getComputedStyle(pre).lineHeight);
        return { serre: pre.classList.contains('td-serre'), taille: getComputedStyle(pre).fontSize, droite: innerWidth - pre.getBoundingClientRect().right,
                 suites: [...pre.querySelectorAll('.td-l > .td-c')].filter(c => c.getBoundingClientRect().height > lh * 1.5).length,
                 defile: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                 dansLaColonne: pre.getBoundingClientRect().right <= document.querySelector('main.td').getBoundingClientRect().right + 0.5 }; }""")
    ok(r['serre'] and r['taille'] == '15.2px' and r['suites'] == 1 and r['defile'] <= 0 and r['dansLaColonne'],
       f'm17 à 1440 px : 97 caractères, la ligne passe à la suite, à la taille normale, sans sortir de la colonne ({r})')
    p.emulate_media(media='print'); p.wait_for_timeout(100)
    r = p.evaluate("""() => { const pre = document.getElementById('m17'); return [getComputedStyle(pre).marginLeft, getComputedStyle(pre).marginRight]; }""")
    p.emulate_media(media='screen')
    ok(r == ['0px', '0px'], f'm17 imprimé depuis 1440 px : aucune marge négative sur papier ({r})')
    for w in (1440, 1000):
        p.set_viewport_size({'width': w, 'height': 900}); p.goto(pages['demo']); p.wait_for_timeout(500)
        r = p.evaluate("""() => { const pre = document.querySelector('#q12 pre.td-code'), q = pre.closest('.td-q'), lh = parseFloat(getComputedStyle(pre).lineHeight);
            const a = pre.getBoundingClientRect(), b = q.getBoundingClientRect(), s = getComputedStyle(q);
            return { taille: parseFloat(getComputedStyle(pre).fontSize), ajuste: pre.classList.contains('td-ajuste'),
                     suites: [...pre.querySelectorAll('.td-l > .td-c')].filter(c => c.getBoundingClientRect().height > lh * 1.5).length,
                     dedans: a.left >= b.left + parseFloat(s.borderLeftWidth) - 0.5 && a.right <= b.right - parseFloat(s.borderRightWidth) + 0.5 }; }""")
        ok(r['ajuste'] and r['taille'] >= 40 / 3 - 0.01 and r['suites'] == 0 and r['dedans'],
           f'q12 (démonstration) à {w} px : la ligne de 80 caractères tient, réduite à 10 pt au moins, dans le cadre de la question ({r})')
    p.goto(pages['essais']); p.wait_for_timeout(400)
    # (le bloc d'automatismes : moins de 420 px, la case sous la consigne ; 420 px et plus, sur sa rangée, la consigne à 170 px au moins)
    for w in (1000, 1100, 1440):
        p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(300)
        r = p.evaluate("""() => { const b = document.getElementById('m19'), c = b.querySelector('#m20 > .td-consigne'), rep = b.querySelector('#m20 > .td-reponse');
            return { bloc: Math.round(b.getBoundingClientRect().width), consigne: Math.round(c.getBoundingClientRect().width), dessous: rep.getBoundingClientRect().top >= c.getBoundingClientRect().bottom - 1 }; }""")
        ok((r['bloc'] < 420 and r['dessous'] and r['consigne'] > 0.6 * r['bloc']) or (r['bloc'] >= 420 and not r['dessous'] and r['consigne'] >= 165),
           f'm19 à {w} px : bloc d\'automatismes de {r["bloc"]} px, la consigne à {r["consigne"]} px, la case {"dessous" if r["dessous"] else "sur sa rangée"}')
    p.set_viewport_size({'width': 1440, 'height': 900}); p.wait_for_timeout(300)
    r = p.evaluate("""() => { const c = document.querySelectorAll('#c22 > .td-col'), t1 = document.querySelector('#t1');
        return { pile: c[1].getBoundingClientRect().top >= c[0].getBoundingClientRect().bottom - 1, consigne: t1.querySelector('.td-consigne').innerText.trim(),
                 cases: [...t1.querySelectorAll('.td-trou')].map(i => Math.round(i.getBoundingClientRect().width)) }; }""")
    ok(r['pile'] and r['consigne'] == 'Recopie et complète la fonction.' and len(set(r['cases'])) == 1,
       f'à 1440 px : data-ecran="pile" l\'une sous l\'autre, la consigne d\'écran, les cases d\'une même largeur ({r})')
    r = p.evaluate(VERBE)
    ok(r['textes'] == ['Lis chaque ligne de notes = [12, 7].', 'Lis notes[1], puis explique la valeur de len(notes).'],
       f'data-verbe-papier : à l\'écran, le verbe écrit dans la page ({r["textes"]})')
    p.set_viewport_size({'width': 320, 'height': 900}); p.wait_for_timeout(400)
    r = p.evaluate("""() => { const pre = document.getElementById('m17'), lh = parseFloat(getComputedStyle(pre).lineHeight);
        const l = [...pre.querySelectorAll('.td-l')].find(x => x.querySelector('.td-c') && x.querySelector('.td-c').getBoundingClientRect().height > lh * 1.5);
        return l ? { rangees: Math.round(l.querySelector('.td-c').getBoundingClientRect().height / lh),
                     bandes: [...l.querySelectorAll(':scope > .td-ind')].map(i => Math.round(i.getBoundingClientRect().height / lh * 10) / 10),
                     serre: pre.classList.contains('td-serre') } : null; }""")
    ok(r and r['rangees'] >= 2 and r['bandes'] and all(x <= 1.05 for x in r['bandes']) and not r['serre'],
       f'm17 à 320 px : la ligne passe à la ligne, ses bandes d\'indentation s\'arrêtent à sa première rangée ({r})')
    p.set_viewport_size({'width': 1280, 'height': 900})

    # 11k. toutes les pages de TD du dépôt : la largeur de chaque cadre et dessin, la même dans le moteur et dans verifier-td.py
    liste = [l.strip()[2:] for l in os.popen(f"cd {RACINE} && grep -rl 'td-en-ligne.js' --include=*.html . | sort") if l.strip()]
    ecarts, n = [], 0
    for u in liste:
        js = p.evaluate("""async u => window.tdLargeursPapier(new DOMParser().parseFromString(await (await fetch(u)).text(), 'text/html'))""", base + '/' + u)
        py = [v.largeur_contenu_mm(x) for x in v.candidats_papier(lire(v, open(os.path.join(RACINE, u), encoding='utf-8').read()).racine)]
        n += len(py)
        if len(js) != len(py) or any(abs(a - b) > 0.01 for a, b in zip(js, py)):
            ecarts.append(u)
    ok(not ecarts, f'{len(liste)} pages, {n} cadres et dessins : la même largeur dans le moteur et dans verifier-td.py ({ecarts[:3]})')

    # 11l. verifier-td.py refuse ce qui est mal écrit
    def erreurs(corps):
        return v.controler_mise_en_page(lire(v, '<main class="td">' + corps + '</main>'))
    code = '<pre class="td-code">x = 1\ny = 2</pre>'
    e = erreurs(f'<div class="td-cote-a-cote"><div class="td-col" data-largeur-papier="contenu">{code}</div><div class="td-col" data-largeur-papier="contenu">{code}</div></div>')
    ok(any('les deux colonnes' in x for x in e), 'verifier-td.py : « contenu » sur les deux colonnes est refusé')
    e = erreurs(f'<div class="td-cote-a-cote" data-proportions-papier="1/3"><div class="td-col" data-largeur-papier="contenu">{code}</div><div class="td-col"></div></div>')
    ok(any('choisir' in x for x in e), 'verifier-td.py : « contenu » avec data-proportions-papier est refusé')
    e = erreurs('<div class="td-cote-a-cote"><div class="td-col" data-largeur-papier="contenu"><p>texte</p></div><div class="td-col"></div></div>')
    ok(any('rien à mesurer' in x for x in e), 'verifier-td.py : « contenu » sur une colonne sans rien de largeur connue est refusé')
    e = erreurs('<figure class="td-schema" data-largeur-papier="contenu"></figure><figure class="td-schema" data-disposition="colonne"></figure>')
    ok(len(e) == 2, f'verifier-td.py : data-largeur-papier="contenu" sur une figure et data-disposition inconnu sont refusés ({len(e)})')
    # (T265) « pleine » sur une question courte : accepté ; sur un cadre de code : refusé
    e = erreurs('<section class="td-q" data-type="courte" id="z2" data-largeur-papier="pleine" data-reponse="1"><p class="td-consigne">C</p></section>')
    ok(not e, f'verifier-td.py : data-largeur-papier="pleine" sur une courte, accepté ({e})')
    e = erreurs('<pre class="td-code" data-largeur-papier="pleine">x = 1</pre>')
    ok(len(e) == 1, f'verifier-td.py : data-largeur-papier="pleine" sur un cadre de code, refusé ({e})')
    # (T510) data-fichiers : des noms seuls, et seulement pour des commandes
    q510 = lambda a, c: f'<section class="td-q" data-type="courte" id="z3" {a} data-comparer="{c}" data-reponse="ls"><p class="td-consigne">C</p></section>'
    e = erreurs(q510('data-fichiers="Makefile|LISEZMOI"', 'commande'))
    ok(not e, f'verifier-td.py : data-fichiers sur une commande, accepté ({e})')
    for a, c in (('data-fichiers=""', 'commande'), ('data-fichiers="projets/Makefile"', 'commande'), ('data-fichiers="a | b"', 'commande'), ('data-fichiers="Makefile"', 'code')):
        e = erreurs(q510(a, c))
        ok(len(e) == 1 and 'data-fichiers' in e[0], f'verifier-td.py : refusé : {a}, mode {c} ({e})')
    # (T472) data-verbe-papier : un span autour du mot seul
    e = erreurs('<p class="td-consigne"><span data-verbe-papier="Donner">Donne</span> <code>x</code>.</p>')
    ok(not e, f'verifier-td.py : data-verbe-papier sur un span, accepté ({e})')
    for mauvais in ('<p class="td-consigne" data-verbe-papier="Donner">Donne <code>x</code>.</p>', '<p><span data-verbe-papier="">Donne</span></p>',
                    '<p><span data-verbe-papier="Donner">Donne <code>x</code></span></p>', '<h1><span data-verbe-papier="Trouver">Trouve</span></h1>',
                    '<p class="td-consigne" data-consigne-papier="Donner x."><span data-verbe-papier="Donner">Donne</span> x.</p>',
                    '<pre class="td-code"><span data-verbe-papier="Donner">Donne</span></pre>',
                    *(f'<p class="td-consigne"><{b}><span data-verbe-papier="Donner">Donne</span></{b}></p>' for b in ('code', 'kbd', 'samp'))):
        e = erreurs(mauvais)
        ok(len(e) == 1 and 'data-verbe-papier' in e[0], f'verifier-td.py : refusé : {mauvais}')
    six = ''.join(f'<p>bloc {k}</p>' for k in range(6))
    e = erreurs(f'<div class="td-cote-a-cote" data-equilibre><div class="td-col"><p>.</p></div><div class="td-col"><section class="td-q" data-type="libre" id="z1"><p class="td-consigne">C</p>{six}</section></div></div>')
    ok(any('6 blocs' in x for x in e), 'verifier-td.py : un 6e bloc entre la consigne et la réponse, avec data-equilibre, est signalé')
    e = erreurs(f'<div class="td-cote-a-cote" data-equilibre><div class="td-col"><p>.</p></div><div class="td-col"><section class="td-q" data-type="libre" id="z1"><p class="td-consigne">C</p>{six[:-12]}</section></div></div>')
    ok(not e, f'verifier-td.py : cinq blocs, accepté ({e})')
    # une ligne de 39 caractères sans numéros dans 1/2 : acceptée ; 40 : refusée (le cadre sans numéros fait 7 mm)
    for n_car, attendu in ((39, True), (40, False)):
        e = erreurs(f'<div class="td-cote-a-cote"><div class="td-col"><pre class="td-code" data-numeros="non">{"x" * n_car}\ny</pre></div><div class="td-col"></div></div>')
        ok((not e) == attendu, f'verifier-td.py : {n_car} caractères sans numéros dans 1/2 {"acceptés" if attendu else "refusés"} ({e[:1]})')


RELEVE = r"""() => { const out = [];
  document.querySelectorAll('pre.td-code, pre.td-erreur').forEach(pre => {
    if (!pre.getClientRects().length) return;
    const lh = parseFloat(getComputedStyle(pre).lineHeight), q = pre.closest('.td-q');
    const t = q && q.querySelector('.td-q-titre .td-q-num');
    const ou = t ? 'question ' + (t.querySelector('.td-num-ecran') || t).textContent.replace(/[^0-9]/g, '') : (q && q.id ? '#' + q.id : 'hors question');
    const taille = getComputedStyle(pre).fontSize;
    let k = 0;
    pre.querySelectorAll('.td-l').forEach(l => { k++; const c = l.querySelector(':scope > .td-c'); if (!c) return;
      const h = c.getBoundingClientRect().height;
      if (h > lh * 1.5) { const n = l.querySelector(':scope > .td-num'); const txt = l.textContent.slice(n ? n.textContent.length : 0).replace(/\s+$/, '');
        out.push({ ou, ligne: k, longueur: txt.length, rangees: Math.round(h / lh), taille, debut: txt.trim().slice(0, 50), genre: 'suite' }); } });
    if (pre.scrollWidth > pre.clientWidth + 1 && !pre.querySelector('.td-l > .td-c'))
      out.push({ ou, ligne: 0, longueur: Math.max(...pre.textContent.split('\n').map(x => x.length)), rangees: 1, taille, debut: pre.textContent.trim().split('\n')[0].slice(0, 50), genre: 'défile' });
  });
  return out; }"""


def lignes_coupees():
    """Relevé, page par page, des lignes de code qui passent encore à la suite (ou qui défilent) à 1440 et 1000 px."""
    import json
    args = [a for a in sys.argv[1:] if a != '--lignes-coupees']
    sortie = None
    if '--json' in args:
        i = args.index('--json'); sortie = args[i + 1]; del args[i:i + 2]
    liste = args or [l.strip()[2:] for l in os.popen(f"cd {RACINE} && grep -rl 'td-en-ligne.js' --include=*.html . | sort") if l.strip()]
    liste = [os.path.relpath(os.path.abspath(u), RACINE) if os.path.exists(u) else u for u in liste]
    s = serveur(); base = f'http://127.0.0.1:{s.server_address[1]}'
    releve = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(); p = b.new_page()
        for w in (1440, 1000):
            p.set_viewport_size({'width': w, 'height': 900})
            for u in liste:
                p.goto(base + '/' + u); p.evaluate('document.fonts.ready'); p.wait_for_timeout(250)
                for x in p.evaluate(RELEVE):
                    releve.setdefault(u, []).append(dict(x, largeur=w))
        b.close()
    s.shutdown()
    n = {1440: 0, 1000: 0}
    for u in sorted(releve):
        print(u)
        for x in releve[u]:
            n[x['largeur']] += 1
            quoi = f"ligne {x['ligne']}, {x['longueur']} caractères, {x['rangees']} rangées" if x['genre'] == 'suite' else f"défile ({x['longueur']} caractères)"
            print(f"  {x['largeur']} px · {x['ou']} · {quoi} · {x['taille']} · {x['debut']}")
    print(f"{len(liste)} pages ; lignes qui passent à la suite ou cadres qui défilent : {n[1440]} à 1440 px, {n[1000]} à 1000 px, sur {len(releve)} pages.")
    if sortie:
        json.dump(releve, open(sortie, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0


RELEVE_ETOILES = r"""() => {
  const ET = String.fromCharCode(0x2605), res = { restes: [], bonus: [], coffreRetenir: 0, retenir: 0, retenirEtoile: 0, coffres: 0 };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: n =>
    n.parentElement.closest('pre, code, kbd, samp, svg, textarea, script, style, noscript, .td-code') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
  let n;
  while ((n = w.nextNode())) {
    const v = n.nodeValue; if (v.indexOf(ET) < 0) continue;
    const el = n.parentElement, bloc = el.closest('p, li, th, td, h1, h2, h3, h4, label, figcaption, div') || el;
    const x = { texte: bloc.textContent.replace(/\s+/g, ' ').trim().slice(0, 90), q: (el.closest('.td-q') || {}).id || '' };
    const k = v.indexOf(ET), av = v.slice(0, k), ap = v.slice(k + 1);
    // un ★ qui désigne un bonus : « bonus ★ », « ★ bonus », dans une question bonus ou dans « Pour aller plus loin »
    if (/bonus[ \u00a0]*$/.test(av) || /^[ \u00a0]*bonus/.test(ap) || el.closest('.td-q[data-bonus], .td-aller-plus-loin')) res.bonus.push(x);
    else res.restes.push(x);
  }
  document.querySelectorAll('.td-encadre[data-genre="retenir"]').forEach(e => {
    res.retenir++; res.coffreRetenir += e.querySelectorAll('.td-symbole-bonus').length;
    const t = e.querySelector('.td-encadre-titre'); if (t && getComputedStyle(t, '::before').content.includes(ET)) res.retenirEtoile++;
  });
  // et tout titre « À retenir » écrit autrement (h2, h3, titre d'encadré, gras) : aucun coffre
  document.querySelectorAll('h2, h3, h4, .td-encadre-titre, b, strong').forEach(t => {
    if (/^\s*(\u2605\s*)?À retenir/.test(t.textContent)) { res.titresRetenir = (res.titresRetenir || 0) + 1; res.coffreRetenir += t.querySelectorAll('.td-symbole-bonus').length; } });
  res.coffres = document.querySelectorAll('svg.td-symbole-bonus').length;
  return res;
}"""


def etoiles():
    """T331 : sur toutes les pages de TD (ou celles données), à l'écran et sur papier : aucun ★ ne désigne plus un bonus,
    aucun coffre dans « À retenir », dont le titre garde son ★ ; les ★ restants (que le moteur ne peut pas reconnaître
    sûrement) sont listés : fichier, ligne de la source, texte. Échoue sur un ★ de bonus ou un coffre dans « À retenir »."""
    args = [a for a in sys.argv[1:] if a not in ('--etoiles', '--tout')]
    liste = args or [l.strip()[2:] for l in os.popen(f"cd {RACINE} && grep -rl 'td-en-ligne.js' --include=*.html . | sort") if l.strip()]
    liste = [os.path.relpath(os.path.abspath(u), RACINE) if os.path.exists(u) else u for u in liste]
    s = serveur(); base = f'http://127.0.0.1:{s.server_address[1]}'
    restes, mauvais, nretenir, ncoffres, ntitres = [], [], 0, 0, 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(); p = b.new_page(viewport={'width': 1280, 'height': 900})
        for u in liste:
            for media in ('screen', 'print'):
                p.emulate_media(media=media)
                p.goto(base + '/' + u); p.evaluate('document.fonts.ready'); p.wait_for_timeout(150)
                r = p.evaluate(RELEVE_ETOILES)
                if r['bonus'] or r['coffreRetenir'] or r['retenirEtoile'] != r['retenir']:
                    mauvais.append((u, media, r['bonus'], r['coffreRetenir'], r['retenir'] - r['retenirEtoile']))
                if media == 'screen':
                    nretenir += r['retenir']; ncoffres += r['coffres']; ntitres += r.get('titresRetenir', 0)
                    src = open(os.path.join(RACINE, u), encoding='utf-8').read().split('\n')
                    for x in r['restes']:
                        lignes = [i + 1 for i, l in enumerate(src) if '\u2605' in l or '&#x2605;' in l]
                        restes.append((u, lignes, x))
        b.close()
    s.shutdown()
    print(f"{len(liste)} pages, à l'écran et sur papier : {ncoffres} coffres posés, {nretenir} encadrés « À retenir » (data-genre), {ntitres} titres « À retenir ».")
    for u, media, bon, cr, sans in mauvais:
        ok(False, f'{u} ({media}) : ★ de bonus {bon}, coffres dans « À retenir » {cr}, « À retenir » sans ★ {sans}')
    ok(not mauvais, 'aucun ★ ne désigne un bonus, aucun coffre dans « À retenir », chaque « À retenir » garde son ★')
    print(f"★ restants, que le moteur ne reconnaît pas sûrement comme un bonus (à voir par l'Atelier) : {len(restes)}")
    for u, lignes, x in restes:
        print(f"  {u} (lignes de la source avec ★ : {lignes}) · question {x['q'] or '-'} · « {x['texte']} »")
    return 1 if echecs else 0


def main():
    if '--lignes-coupees' in sys.argv:
        return lignes_coupees()
    if '--etoiles' in sys.argv:
        return etoiles()
    s = serveur()
    base = f'http://127.0.0.1:{s.server_address[1]}'
    pages = {'demo': base + '/charte/gabarit-td/demonstration.html', 'essais': base + '/charte/essais/moteur.html'}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 1280, 'height': 900})
        p = ctx.new_page()
        erreurs_js = []
        p.on('pageerror', lambda e: erreurs_js.append(str(e)))

        print('1. Réponses acceptées et refusées')
        for page, qid, justes, fausses in CAS:
            for v in justes:
                p.goto(pages[page]); p.evaluate('localStorage.clear()'); p.goto(pages[page])
                ok(repondre(p, qid, v), f'{qid} accepte « {v} »')
            for v in fausses:
                p.goto(pages[page]); p.evaluate('localStorage.clear()'); p.goto(pages[page])
                ok(not repondre(p, qid, v), f'{qid} refuse « {v} »')
        # une liste affichée par Python (question « sortie ») : les espaces ne comptent pas
        for v, attendu in [('[2,3,5,7,8]', True), ('[2, 3, 5, 7, 8]', True), ('[ 2, 3, 5, 7, 8 ]', True), ('[2,3,5,8,7]', False), ('2 3 5 7 8', False), ('[2, 3, 5, 7]', False)]:
            p.goto(pages['demo']); p.evaluate('localStorage.clear()'); p.goto(pages['demo'])
            p.fill('#q12 textarea', v); p.click('#q12 .td-principal')
            ok(p.evaluate("document.getElementById('q12').classList.contains('td-est-juste')") == attendu, f'q12 (sortie) {"accepte" if attendu else "refuse"} « {v} »')

        print("2. L'échelle d'aide")
        p.goto(pages['demo']); p.evaluate('localStorage.clear()'); p.goto(pages['demo'])
        vis = lambda sel: p.is_visible(sel)
        ok(not vis('#q6 .td-actions button:has-text("coup de pouce")'), 'q6 : aucun coup de pouce avant le premier essai')
        ok(not vis('#q6 .td-actions button:has-text("Voir la correction")'), 'q6 : aucune correction avant le premier essai')
        ok(p.evaluate("[...document.querySelectorAll('.td-actions button')].filter(b => b.offsetParent && /coup de pouce|indice/i.test(b.textContent)).length") == 0,
           'aucun bouton « coup de pouce » visible sur la page avant tout essai')
        p.fill('#q6 input.td-champ', '12 5 2 9'); p.click('#q6 .td-principal')
        txt = p.inner_text('#q6 .td-retour-zone')
        ok(txt.strip() == 'Pas encore. Réessaie.', f'q6, 1er essai faux : « Pas encore. Réessaie. » seulement (lu : « {txt.strip()} »)')
        ok(vis('#q6 .td-actions button:has-text("Un coup de pouce")'), 'q6, 1er essai faux : « Un coup de pouce » proposé')
        ok(not vis('#q6 .td-actions button:has-text("Voir la correction")'), 'q6, 1er essai faux : pas encore de correction')
        ok(not vis('#q6 .td-correction'), 'q6 : la correction reste cachée')
        p.click('#q6 .td-actions button:has-text("coup de pouce")')
        ok('de quel côté de 5' in p.inner_text('#q6'), 'q6, 1er clic : le retour ciblé sur la dernière réponse')
        ok(not vis('#q6 .td-aide'), 'q6, 1er clic : pas encore les coups de pouce de la question')
        p.click('#q6 .td-actions button:has-text("coup de pouce")')
        ok(vis('#q6 .td-aide >> nth=0') and not vis('#q6 .td-aide >> nth=1'), 'q6, 2e clic : le premier coup de pouce seul')
        p.fill('#q6 input.td-champ', '12 9'); p.click('#q6 .td-principal')
        ok(vis('#q6 .td-actions button:has-text("Voir la correction")'), 'q6, 2e essai faux : « Voir la correction » proposé')
        p.click('#q6 .td-actions button:has-text("Voir la correction")')
        ok(vis('#q6 .td-correction'), 'q6 : la correction au clic')
        tout = p.inner_text('main')
        for vieux in ['Presque', 'Suis le programme', "Un coup de pouce peut t'aider", 'Vérifie chaque ligne']:
            ok(vieux not in tout, f'aucun « {vieux} » dans la page')
        # data-seuils="2 3"
        p.goto(pages['essais']); p.evaluate('localStorage.clear()'); p.goto(pages['essais'])
        repondre(p, 'e8', '5')
        ok(not vis('#e8 .td-actions button:has-text("coup de pouce")'), 'e8 (seuils 2 3), 1er essai faux : pas de coup de pouce')
        repondre(p, 'e8', '6')
        ok(vis('#e8 .td-actions button:has-text("coup de pouce")') and not vis('#e8 .td-actions button:has-text("Voir la correction")'), 'e8, 2e essai faux : coup de pouce, pas de correction')
        repondre(p, 'e8', '8')
        ok(vis('#e8 .td-actions button:has-text("Voir la correction")'), 'e8, 3e essai faux : la correction')
        repondre(p, 'e9', '5')
        ok('Et le week-end' in p.inner_text('#e9 .td-retour-zone'), 'e9 (aussitot) : le retour ciblé tout de suite')
        # T510 : un « / » de trop n'empêche pas le retour ciblé du mode « commande »
        for v in ('cp ../TP1 web.html', 'cp ../TP1/ web.html'):
            p.goto(pages['essais']); p.evaluate('localStorage.clear()'); p.goto(pages['essais'])
            repondre(p, 'e-cmd-cp', v); p.click('#e-cmd-cp button:has-text("coup de pouce")')
            ok('Quel est le dossier' in p.inner_text('#e-cmd-cp'), f'e-cmd-cp « {v} » : retour ciblé montré')
        # T368 (suite du Gardien T358) : une fausse réponse écrite en phrase reçoit le retour ciblé de sa valeur, avec la
        # même tolérance que la bonne réponse ; une autre valeur fausse, non
        for v, attendu in [('5', True), ('il y en a 5', True), ('renvoie 5', True), ('5 jours', True), ('il y en a 5 jours', True),
                           ('il y en a 6', False), ('55', False), ('le 5 mai', False)]:
            p.goto(pages['essais']); p.evaluate('localStorage.clear()'); p.goto(pages['essais'])
            repondre(p, 'e-phrase', v)
            vu = 'Et le week-end' in p.inner_text('#e-phrase .td-retour-zone')
            ok(vu == attendu, f'e-phrase « {v} » : retour ciblé {"montré" if attendu else "absent"} (lu : {vu})')
        repondre(p, 'e10', '5')
        ok(not vis('#e10 .td-actions button:has-text("coup de pouce")') and not vis('#e10 .td-actions button:has-text("Voir la correction")'),
           'e10 (ni coup de pouce ni retour), 1er essai faux : rien à proposer')
        repondre(p, 'e10', '6')
        ok(vis('#e10 .td-actions button:has-text("Voir la correction")'), 'e10, 2e essai faux : la correction')
        repondre(p, 'e10', '7')
        ok(p.evaluate("document.getElementById('e10').classList.contains('td-est-juste')"), 'e10 : juste au 3e essai')

        print('3. Le bloc « Automatismes »')
        p.goto(pages['demo']); p.evaluate('localStorage.clear()'); p.goto(pages['demo'])
        boutons = p.evaluate("[...document.querySelectorAll('.td-automatismes button')].filter(b => b.offsetParent).map(b => b.textContent)")
        ok(boutons == ['Vérifier les 5 réponses'], f'un seul bouton visible dans le bloc (lu : {boutons})')
        p.fill('#q1 input.td-champ', '1, 4 et 9'); p.fill('#q2 input.td-champ', '5'); p.fill('#q3 input.td-champ', 'h = 3')
        p.click('.td-automatismes .td-auto-actions button')
        etats = p.evaluate("['q1','q2','q3','q4','q5'].map(i => document.getElementById(i).classList.contains('td-est-juste') ? 'juste' : document.getElementById(i).classList.contains('td-est-encore') ? 'encore' : 'rien')")
        ok(etats == ['juste', 'encore', 'juste', 'rien', 'rien'], f'chaque question jugée, les vides laissées (lu : {etats})')
        etat = p.inner_text('.td-auto-etat')
        ok('à reprendre' in etat and '2 questions' in etat, f'état du bloc vrai (lu : « {etat} »)')

        print("4. L'écran")
        for w in (320, 360, 390, 414):
            p.set_viewport_size({'width': w, 'height': 800})
            for nom, u in pages.items():
                p.goto(u); p.wait_for_timeout(200)
                m = p.evaluate(MESURE_CODE)
                ok(m['poussees'] == 0 and m['mots'] == 0 and m['decales'] == 0 and not m['page'],
                   f"{nom} à {w} px : 0 ligne au retrait faussé, 0 nom coupé, 0 caret décalé, page sans défilement ({m['poussees']}, {m['mots']}, {m['decales']}, {m['page']})")
                ok(m['suites_sans_fleche'] == 0 and m['suites_mal_decalees'] == 0, f"{nom} à {w} px : chaque suite porte « → » et est plus décalée que sa ligne ({m['suites_sans_fleche']}, {m['suites_mal_decalees']})")
                ok(m['erreurs_coupees'] == 0, f'{nom} à {w} px : aucun message d\'erreur passé à la ligne ({m["erreurs_coupees"]})')
                ok(m['cases_coupees'] == 0, f'{nom} à {w} px : aucune case de code à trous ne dépasse de son cadre ni de sa ligne ({m["cases_coupees"]})')
        if TOUT:
            liste = [l.strip()[2:] for l in os.popen(f"cd {RACINE} && grep -rl 'td-en-ligne.js' --include=*.html . | sort") if l.strip()]
            for w in (320, 390):
                p.set_viewport_size({'width': w, 'height': 800}); T = {'poussees': 0, 'mots': 0, 'decales': 0, 'page': 0, 'cases_coupees': 0, 'lignes': 0}; ex = []
                for u in liste:
                    p.goto(base + '/' + u); p.wait_for_timeout(120)
                    m = p.evaluate(MESURE_CODE)
                    for k in T: T[k] += int(m[k])
                    if m['poussees'] or m['mots'] or m['decales'] or m['page'] or m['cases_coupees']: ex.append(u)
                ok(not (T['poussees'] or T['mots'] or T['decales'] or T['page'] or T['cases_coupees']), f"toutes les pages ({len(liste)}) à {w} px, {T['lignes']} lignes de code : {T} {ex[:3]}")
        p.set_viewport_size({'width': 320, 'height': 800}); p.goto(pages['demo']); p.wait_for_timeout(200)
        ok(p.is_visible('#q13 .td-l-com') and not p.is_visible('#q13 .td-com-fin') and p.is_visible('#q12 .td-l-com'),
           '320 px : le commentaire de fin de ligne passe au-dessus de sa ligne (code affiché et code à trous)')
        p.set_viewport_size({'width': 1440, 'height': 900}); p.goto(pages['demo']); p.wait_for_timeout(400)
        ok(not p.is_visible('#q13 .td-l-com') and p.is_visible('#q13 .td-com-fin'), '1440 px : le commentaire reste en fin de ligne')
        ok(p.evaluate("getComputedStyle(document.querySelector('#q1').closest('.td-cote-a-cote').querySelector('.td-col')).position") == 'sticky',
           '1440 px : la figure des automatismes est épinglée')
        lig = p.evaluate("""() => [...document.querySelectorAll('pre.td-code, code, input.td-champ, .td-trou, textarea')].filter(e => getComputedStyle(e).fontVariantLigatures !== 'none').length""")
        ok(lig == 0, f'aucune ligature dans le code ni dans les champs ({lig})')

        p.goto(pages['essais']); p.wait_for_timeout(200)
        r = p.evaluate("""() => { const b = document.querySelector('#a1').closest('.td-automatismes'), c = b.closest('.td-cote-a-cote');
          return c ? [c.getAttribute('data-proportions'), !!c.querySelector(':scope > .td-col:first-child > figure'), !!c.querySelector(':scope > .td-col:last-child > .td-automatismes')] : null; }""")
        ok(r == ['1/3', True, True], f'automatismes portant leur figure : côte à côte posé par le moteur, la figure à gauche ({r})')

        print('5. Le papier')
        p.emulate_media(media='print'); p.goto(pages['demo']); p.wait_for_timeout(300)
        r = p.evaluate("""() => { const t = document.querySelector('.td-col table.td-groupe'), f = t && t.closest('.td-cote-a-cote').querySelector('figure');
          return t ? { dans: !!t.closest('.td-col'), adroite: t.getBoundingClientRect().left > f.getBoundingClientRect().right - 1, lignes: t.querySelectorAll('tbody tr').length } : null; }""")
        ok(bool(r) and r['dans'] and r['adroite'] and r['lignes'] == 5, f'le tableau des 5 automatismes est à droite de la figure ({r})')
        ok(p.evaluate("getComputedStyle(document.querySelector('.td-encadre[data-genre=retenir]')).display") != 'none', '« À retenir » est imprimé')
        cases = p.evaluate("""() => { const s = getComputedStyle(document.querySelector('.td-criteres li'), '::before');
          return { fond: s.backgroundColor, bord: s.borderTopWidth, couleur: s.borderTopColor, l: s.width }; }""")
        ok(cases['fond'] == 'rgb(255, 255, 255)' and float(cases['bord'][:-2]) >= 1, f'« Je sais… » : une case vide à bord noir ({cases})')
        p.goto(pages['essais']); p.wait_for_timeout(300)
        # par rangée : le nombre d'options à la hauteur de la première
        cols = p.evaluate("""() => Object.fromEntries(['c4m','c4c','c5c','c3m'].map(i => { const o = [...document.querySelectorAll('#' + i + ' .td-opt')].map(x => Math.round(x.getBoundingClientRect().top));
          return [i, o.filter(t => t === o[0]).length]; }))""")
        ok(cols == {'c4m': 2, 'c4c': 4, 'c5c': 3, 'c3m': 3}, f'options sur papier, par rangée : 2, 4, 3 et 3 ({cols})')
        mm = lambda px: round(px * 25.4 / 96)
        cadre = p.evaluate("(() => { const r = document.querySelector('#d1 textarea').getBoundingClientRect(); return [r.width, r.height]; })()")
        ok([mm(x) for x in cadre] == [90, 50], f'cadre de dessin de 90 × 50 mm (lu : {[mm(x) for x in cadre]})')
        fond = p.evaluate("getComputedStyle(document.querySelector('#d2 textarea')).backgroundImage")
        ok('repeating' not in fond and fond.count('linear-gradient') >= 3, 'lignes d\'écriture : des couches pleines, pas de dégradé répété')
        # le corrigé (window.tdCorrige) : réponses dans les champs, corrections imprimées, tableau rempli
        p.goto(pages['demo']); p.wait_for_timeout(300)
        n = p.evaluate('window.tdCorrige()')
        r = p.evaluate("""() => ({ q2: document.querySelector('#q2 input.td-champ').value,
          q7: [...document.querySelectorAll('#q7 .td-opt')].filter(o => o.querySelector('input').checked).map(o => o.classList.contains('td-opt-juste')),
          corr: getComputedStyle(document.querySelector('#q12 .td-correction')).display,
          table: (document.querySelector('table.td-groupe .td-corr-case') || {}).textContent || '' })""")
        ok(n > 10 and r['q2'] == '6' and r['q7'] == [True] and r['corr'] == 'block' and r['table'].startswith('1 4 9'), f'corrigé : réponses, choix, corrections et tableau remplis ({r})')
        p.emulate_media(media='screen')

        print("6. Le corrigé, « Trouve l'erreur » compris")
        # le modèle commenté ne se monte pas (déjà sur main) ; défauts de CONTENU connus, signalés au Gardien T181 (la
        # réponse déclarée est la ligne fautive) : ils sont dits, pas comptés comme défauts du moteur
        CONNUS = {'nsi-premiere/fichiers/revision-conditions-boucles/seance-revision-eleves-2.html#m3'}
        liste = [l.strip()[2:] for l in os.popen(f"cd {RACINE} && grep -rl 'data-type=\"erreur\"' --include=*.html . | sort") if l.strip() and 'gabarit-td/modele.html' not in l]
        mauvais, n = [], 0
        for u in liste:
            p.goto(base + '/' + u); p.wait_for_timeout(150)
            r = p.evaluate("""() => { if (typeof window.tdCorrige !== 'function') return null; window.tdCorrige(); const out = [];
              document.querySelectorAll('[data-td]').forEach(m => m.tdFeuille.questions.filter(q => q.type === 'erreur' && q.support !== 'ecran' && q.champ && q.repLigne).forEach(q => {
                const decl = q.repLigne.split('|')[0].replace(/\\s+$/, ''), imprime = q.champ.value;
                q.verifier(); out.push({ id: q.id, egal: imprime === decl, juste: q.juste, imprime, decl }); }));
              return out; }""")
            if r is None:
                mauvais.append((u, 'pas de tdCorrige')); continue
            for x in r:
                n += 1
                if u + '#' + x['id'] in CONNUS and x['egal']:
                    print(f"  connu (contenu, hors moteur) : {u} {x['id']} : la réponse déclarée « {x['decl']} » est refusée par le moteur")
                    continue
                if not (x['egal'] and x['juste']): mauvais.append((u, x))
        ok(n > 10 and not mauvais, f"corrigé : {n} lignes corrigées imprimées = réponse déclarée (retrait compris) et jugées justes, sur {len(liste)} pages ({mauvais[:2]})")
        rc = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte', 'imprimer-td.py'), '--corrige', pages['demo'], os.path.join(RACINE, 'charte', '.essai.pdf')], capture_output=True, text=True)
        ok(rc.returncode != 0 and '-corrige.pdf' in (rc.stdout + rc.stderr) and not os.path.exists(os.path.join(RACINE, 'charte', '.essai.pdf')),
           'imprimer-td.py --corrige refuse un PDF qui ne finit pas par « -corrige.pdf »')

        print("7. Avancement enregistré : le message suit les boutons")
        p.goto(pages['demo']); p.evaluate("localStorage.clear(); localStorage.setItem('td:gabarit-moteur-t177', JSON.stringify({cree: Date.now(), version: '1', q: {q6: {essais: 0, aides: 2}}, validee: false}))")
        p.goto(pages['demo']); p.wait_for_timeout(200)
        def accord():
            msg = p.inner_text('#q6 .td-retour-zone').strip().split('\n')[0]
            corr = p.is_visible('#q6 .td-actions button:has-text("Voir la correction")')
            return ('voir la correction' in msg) == corr, msg, corr
        p.fill('#q6 input.td-champ', '12 5 2 9'); p.click('#q6 .td-principal')
        a1 = accord(); ok(a1[0], f'q6, coups de pouce lus avant d\'essayer, 1er essai faux : message et boutons d\'accord {a1}')
        p.click('#q6 .td-actions button:has-text("coup de pouce")')
        a2 = accord(); ok(a2[0] and a2[2], f'q6, après le retour ciblé : la correction proposée, et le message le dit {a2}')
        p.goto(pages['essais']); p.evaluate('localStorage.clear()'); p.goto(pages['essais'])
        for v, attendu in [('print(i)', False), ('  print(i)', False), ('\tprint(i)', True), ('    print(i)', True)]:
            p.goto(pages['essais']); p.evaluate('localStorage.clear()'); p.goto(pages['essais'])
            p.check('#r1 input[type=radio][value="2"]'); p.fill('#r1 input.td-champ', v); p.click('#r1 .td-principal')
            juste = p.evaluate("document.getElementById('r1').classList.contains('td-est-juste')")
            ok(juste == attendu, f'r1 (erreur d\'indentation) {"accepte" if attendu else "refuse"} « {v} »')
            if not attendu:
                p.click('#r1 .td-actions button:has-text("coup de pouce")')
                t = p.inner_text('#r1 .td-retour-zone')
                ok('retrait' in t and '4' not in t, f'r1 « {v} » : le retour fait regarder le retrait, sans donner le nombre d\'espaces')
        ok(p.evaluate("document.querySelector('#e3 input.td-champ').classList.contains('td-mono')"), 'e3 (code + casse) : la case garde sa police de code')

        print('8. Cases liées : la réponse de référence sans Python')
        page_liee = 'nsi-premiere/fichiers/bases-python/td-while-2.html'
        if os.path.exists(os.path.join(RACINE, page_liee)):
            p.goto(base + '/' + page_liee); p.evaluate('localStorage.clear()'); p.goto(base + '/' + page_liee); p.wait_for_timeout(200)
            r = p.evaluate("""() => { const W = window.Worker; let n = 0; window.Worker = function (u, o) { n++; return new W(u, o); };
              const q = document.querySelector('[data-td]').tdFeuille.questions.find(x => x.id === 'q4');
              q.trous.forEach(t => { t.input.value = t.rep[0]; }); q.verifier(); window.Worker = W; return { juste: q.juste, workers: n }; }""")
            ok(r['juste'] and r['workers'] == 0, f'td-while-2 q4 : la réponse de référence est juste sans charger Python ({r})')
        print('9. « Pour aller plus loin », case sur deux lignes, corrigé compact, figure au texte trop petit')
        p.emulate_media(media='screen'); p.goto(pages['essais']); p.evaluate('localStorage.clear()'); p.goto(pages['essais']); p.wait_for_timeout(200)
        jauge = p.inner_text('.td-jauge-texte')
        # (4 : les deux questions de la section, b1 et b2 (T265), et les deux questions data-bonus de la partie T261, m3 et m11)
        ok(jauge.endswith(', et 0 sur 4 pour aller plus loin'), f'avancement : le tronc et « pour aller plus loin » à part (« {jauge} »)')
        ok(p.evaluate("!!document.querySelector('.td-aller-plus-loin h2 > svg.td-symbole-bonus:first-child') && getComputedStyle(document.querySelector('.td-aller-plus-loin h2'), '::before').content === 'none'")
           and 'ne comptent pas' in p.inner_text('.td-loin-note'),
           '« Pour aller plus loin » : titre marqué du coffre (plus de ★) et mention en mots')
        p.fill('#b1 input.td-champ', '7'); p.press('#b1 input.td-champ', 'Enter')
        ok(not p.evaluate("document.querySelector('.td').classList.contains('td-feuille-validee')") and p.inner_text('.td-jauge-texte').endswith('1 sur 4 pour aller plus loin'),
           'une question « pour aller plus loin » juste ne valide pas la feuille')
        p.emulate_media(media='print'); p.wait_for_timeout(200)
        h = p.evaluate("(() => { const c = document.querySelector('td.td-groupe-2l'); return c ? c.getBoundingClientRect().height * 25.4 / 96 : 0; })()")
        ok(h >= 14 and p.evaluate("!!document.querySelector('#a3.td-groupe-membre')"), f'a3 : la réponse longue reste dans le tableau de sa colonne, sur deux lignes ({h:.1f} mm)')
        p.emulate_media(media='screen')
        pdf = os.path.join(RACINE, 'charte', '.essai-corrige.pdf')
        rc = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte', 'imprimer-td.py'), '--corrige', pages['demo'], pdf], capture_output=True, text=True)
        n = int(next((l.split()[-3] for l in rc.stdout.splitlines() if 'corrigé compact' in l), '0'))
        ok(rc.returncode == 0 and n <= 2 and 'question(s) imprimée(s)' in rc.stdout, f'corrigé compact de la démonstration : {n} page(s) ({rc.stdout.strip().splitlines()[:1]})')
        if os.path.exists(pdf): os.remove(pdf)
        source = open(os.path.join(RACINE, 'charte', 'gabarit-td', 'demonstration.html'), encoding='utf-8').read()
        temoin = os.path.join(RACINE, 'charte', 'gabarit-td', '.temoin-petit.html')
        open(temoin, 'w', encoding='utf-8').write(source.replace('</head>', '<style>@media print { #q1 ~ * svg text, .td-col svg text { font-size: 7px !important; } }</style></head>', 1))
        try:
            rc = subprocess.run([sys.executable, '-I', os.path.join(RACINE, 'charte', 'imprimer-td.py'), base + '/charte/gabarit-td/.temoin-petit.html', pdf], capture_output=True, text=True)
        finally:
            os.remove(temoin)
            if os.path.exists(pdf): os.remove(pdf)
        ok('dans la figure « ' in rc.stdout, 'imprimer-td.py : un texte de figure sous 10 pt nomme sa figure')
        print("10. T207 : « Trouve l'erreur » au code étroit, cases à 320 px, feuille sans papier")
        p.emulate_media(media='print'); p.goto(pages['essais']); p.wait_for_timeout(300)
        r = p.evaluate("""() => { const b = (q, s) => document.querySelector('#' + q + ' > ' + s).getBoundingClientRect();
          const q = id => document.getElementById(id).getBoundingClientRect();
          return { r2_trace_sous: b('r2', '.td-erreur-bloc').top >= b('r2', 'pre.td-code').bottom - 1, r2_large: b('r2', '.td-erreur-bloc').width / q('r2').width,
                   r2_rep_droite: b('r2', '.td-reponse').left > b('r2', 'pre.td-code').right - 1,
                   r3_rep_sous: b('r3', '.td-reponse').top >= Math.max(b('r3', '.td-erreur-bloc').bottom, b('r3', 'pre.td-code').bottom) - 1,
                   r3_part: b('r3', '.td-erreur-bloc').width / q('r3').width }; }""")
        ok(r['r2_trace_sous'] and r['r2_large'] > 0.95 and r['r2_rep_droite'], f'data-erreur="dessous" : le message sous le code, toute la largeur ; la réponse à droite du code ({r})')
        ok(r['r3_rep_sous'] and 0.35 < r['r3_part'] < 0.42, f'data-cote-reponse="dessous" et data-proportions="3/5" : la réponse sous tout, le message sur 2/5 ({r})')
        # T393 (R15, 15/12) : « Ta réponse : » (étiquette par défaut) n'est imprimé nulle part ; une data-etiquette l'est
        r = p.evaluate("""() => { const v = l => l.getBoundingClientRect().width > 0;
          const d = [...document.querySelectorAll('.td-q .td-ligne-champ > label.td-etiquette-defaut')];
          const e = [...document.querySelectorAll('.td-q .td-ligne-champ > label:not(.td-etiquette-defaut)')];
          return { defaut: d.length, imprimees: d.filter(v).length, etiquettes: e.length, etiquettes_imprimees: e.filter(v).length }; }""")
        ok(r['defaut'] > 0 and r['imprimees'] == 0 and r['etiquettes_imprimees'] == r['etiquettes'], f'papier : « Ta réponse : » jamais imprimé, une data-etiquette toujours ({r})')
        # T459 (R15, 15/12) : « Trouve l'erreur » imprime « Ligne corrigée : » (l'écran garde « Écris cette ligne corrigée : ») ;
        # l'étiquette « ERREUR » ne descend pas sur l'encre de la première ligne du message : sa boîte mord de 3 px au plus
        # sur la boîte de la ligne (l'interligne, au-dessus de l'encre) ; avec le moteur d'avant, 6 px
        r = p.evaluate("""() => { const lab = [...document.querySelectorAll('.td-q[data-type="erreur"] .td-ligne-champ > label')];
          const chev = []; document.querySelectorAll('.td-erreur-bloc').forEach(b => { const e = b.querySelector('.td-etiquette-console'), l = b.querySelector('pre.td-erreur .td-l');
            if (!e || !l || !e.getClientRects().length) return; const rg = document.createRange(); rg.selectNodeContents(l); const t = rg.getClientRects()[0], re = e.getBoundingClientRect();
            if (t) chev.push(Math.round((re.bottom - t.top) * 10) / 10); });
          return { papier: [...new Set(lab.map(l => l.innerText.replace(/\\s+/g, ' ').trim()))], n: lab.length, chevauchement_px: chev }; }""")
        ok(r['n'] > 0 and r['papier'] == ['Ligne corrigée :'] and r['chevauchement_px'] and all(c <= 3 for c in r['chevauchement_px']),
           f'papier : « Ligne corrigée : » ; l\'étiquette « ERREUR » au-dessus de la 1re ligne du message ({r})')
        p.emulate_media(media='screen'); p.goto(pages['essais']); p.wait_for_timeout(300)
        r = p.evaluate("""() => [...new Set([...document.querySelectorAll('.td-q[data-type="erreur"] .td-ligne-champ > label')].map(l => l.innerText.replace(/\\s+/g, ' ').trim()))]""")
        ok(r and all(x in ('Écris cette ligne corrigée :', 'Écris cette ligne corrigée, avec ses espaces de début de ligne :') for x in r), f'écran : « Écris cette ligne corrigée : » inchangé ({r})')
        p.emulate_media(media='print')
        # T393 : le pied de deux noms (37 à 46 caractères) en police du texte, à 10 mm au moins des bords
        p.goto(base + '/nsi-premiere/fichiers/dm-flash-premiere/dm-premiers-pas/index.html'); p.wait_for_timeout(300)
        r = p.evaluate("() => { const s = document.getElementById('td-pied-auteurs'); return { n: document.querySelector('main').getAttribute('data-auteurs').length, police: !!s && /Atkinson/.test(s.textContent) }; }")
        ok(36 < r['n'] <= 46 and r['police'], f'pied de deux noms : police du texte ({r})')
        p.emulate_media(media='screen'); p.set_viewport_size({'width': 320, 'height': 800}); p.goto(pages['demo']); p.wait_for_timeout(300)
        r = p.evaluate("""() => { const out = []; document.querySelectorAll('pre.td-code .td-trou').forEach(i => { const c = i.closest('.td-colle'), f = i.closest('.td-colle-fin');
            const t = f && [...f.childNodes].find(n => n !== i && n.textContent.trim()); const ri = i.getBoundingClientRect();
            const rt = t ? (t.nodeType === 3 ? (() => { const r = document.createRange(); r.selectNodeContents(t); return r.getBoundingClientRect(); })() : t.getBoundingClientRect()) : null;
            const lc = i.closest('.td-c'), st = getComputedStyle(lc), place = lc.getBoundingClientRect().width - parseFloat(st.paddingLeft) - parseFloat(st.paddingRight);
            const s = document.createElement('span'); s.textContent = '00000'; s.style.cssText = 'position:absolute;visibility:hidden;white-space:pre'; lc.appendChild(s); const cinq = s.getBoundingClientRect().width; s.remove();
            out.push({ large: Math.round(ri.width), mini: Math.round(Math.min(cinq, place)), colle: !!c, suite_meme_rangee: rt ? Math.abs(rt.top - ri.top) < ri.height : true }); }); return out; }""")
        ok(r and all(x['large'] >= x['mini'] - 1 and x['colle'] and x['suite_meme_rangee'] for x in r),
           f'320 px : chaque case de code à trous fait 5 caractères au moins (ou toute la place de sa rangée, si la rangée est plus étroite), dans son bloc, et ce qui la suit (« ), ») reste sur sa rangée ({[x for x in r if not (x["large"] >= x["mini"] - 1 and x["colle"] and x["suite_meme_rangee"])][:3]})')
        p.set_viewport_size({'width': 1280, 'height': 900})
        source = open(os.path.join(RACINE, 'charte', 'gabarit-td', 'demonstration.html'), encoding='utf-8').read()
        temoin = os.path.join(RACINE, 'charte', 'gabarit-td', '.temoin-sans-papier.html')
        open(temoin, 'w', encoding='utf-8').write(source.replace('<main class="td"', '<main class="td" data-papier="non"', 1))
        try:
            p.goto(base + '/charte/gabarit-td/.temoin-sans-papier.html'); p.wait_for_timeout(200)
            sans = p.evaluate("[...document.querySelectorAll('.td-barre-outils button')].map(b => b.textContent)")
        finally:
            os.remove(temoin)
        p.goto(pages['demo']); p.wait_for_timeout(200)
        avec = p.evaluate("[...document.querySelectorAll('.td-barre-outils button')].map(b => b.textContent)")
        ok('Imprimer la feuille' not in sans and 'Imprimer la feuille' in avec, f'data-papier="non" : pas de bouton « Imprimer la feuille » ({sans}) ; sans l\'attribut, il reste')
        essais_t261(p, base, pages)
        # T268 : une feuille sans légende du coffre : « bonus » en toutes lettres à côté du coffre sur papier (titre et tableau)
        source = open(os.path.join(RACINE, 'charte', 'essais', 'moteur.html'), encoding='utf-8').read()
        sans = re.sub(r'<p id="leg[12]">.*?</p>', '', source)
        temoin = os.path.join(RACINE, 'charte', 'essais', '.temoin-sans-legende.html')
        open(temoin, 'w', encoding='utf-8').write(sans)
        try:
            for nom, url in (('sans légende', base + '/charte/essais/.temoin-sans-legende.html'), ('avec légende', pages['essais'])):
                p.set_viewport_size({'width': 1280, 'height': 900}); p.goto(url); p.wait_for_timeout(300); p.emulate_media(media='print')
                r = p.evaluate("""() => ({ classe: document.querySelector('main.td').classList.contains('td-sans-legende-bonus'),
                    mots: [...document.querySelectorAll('.td-groupe-bonus-mot, .td-q-marque-bonus .td-q-bonus-mot')].filter(e => e.getClientRects().length).length })""")
                p.emulate_media(media='screen')
                ok(r['classe'] == (nom == 'sans légende') and (r['mots'] > 0) == (nom == 'sans légende'),
                   f'{nom} : « bonus » en toutes lettres sur papier {"oui" if nom == "sans légende" else "non"} ({r})')
        finally:
            os.remove(temoin)
        ok(not erreurs_js, f'aucune erreur JavaScript ({erreurs_js[:3]})')
        b.close()
    s.shutdown()
    print('Tout est conforme.' if not echecs else f'{len(echecs)} échec(s).')
    return 1 if echecs else 0


if __name__ == '__main__':
    sys.exit(main())
