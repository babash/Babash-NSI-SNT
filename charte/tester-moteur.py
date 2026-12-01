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
Code de sortie : 0 si tout est conforme.
"""
import functools
import http.server
import os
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
    ('essais', 'e5', ['-1 4 -3', '-1, 4, -3', '[-1, 4, -3]', '-1 ; 4 ; -3', '-1, 4 et -3'], ['1 4 3', '-1 4 3', '-1-4-3', '-1 -4 -3']),
    ('essais', 'e6', ['20 10 15 30 25', '20, 10, 15, 30 et 25'], ['2010153025', '20 10 15 25 30']),
    ('essais', 'e7', ['Python', 'python', 'Python.'], ['Pyhton', 'Python 3']),
    # T207 : « les » avant « le » ; un article est un mot entier
    ('essais', 'e12', ['Mammifères', 'les Mammifères', 'les mammifères', 'la Mammifères', "l'Mammifères", 'groupe : Mammifères', 'le groupe : Mammifères'],
     ['les Oiseaux', 'lesMammifères', 'Oiseaux', 's Mammifères', 'les Mammifères et les Oiseaux']),
]


def main():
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
        ok(jauge.endswith(', et 0 sur 1 pour aller plus loin'), f'avancement : le tronc et « pour aller plus loin » à part (« {jauge} »)')
        ok(p.evaluate("getComputedStyle(document.querySelector('.td-aller-plus-loin h2'), '::before').content") == '"★ "' and 'ne comptent pas' in p.inner_text('.td-loin-note'),
           '« Pour aller plus loin » : titre marqué ★ et mention en mots')
        p.fill('#b1 input.td-champ', '7'); p.press('#b1 input.td-champ', 'Enter')
        ok(not p.evaluate("document.querySelector('.td').classList.contains('td-feuille-validee')") and p.inner_text('.td-jauge-texte').endswith('1 sur 1 pour aller plus loin'),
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
        ok(not erreurs_js, f'aucune erreur JavaScript ({erreurs_js[:3]})')
        b.close()
    s.shutdown()
    print('Tout est conforme.' if not echecs else f'{len(echecs)} échec(s).')
    return 1 if echecs else 0


if __name__ == '__main__':
    sys.exit(main())
