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
4. L'écran : à 320 px, aucune ligne de code ni de console ne défile de côté, et la page non plus ; à 1440 px, la
   figure d'un côte à côte est épinglée (position: sticky) ; aucune ligature dans le code ni dans les champs.
5. Le papier (emulate_media print) : le tableau des automatismes est dans la colonne, à droite de la figure ; quatre
   options sur deux colonnes (ou quatre), jamais trois puis une ; les cases de « Je sais… » sont vides et à
   bord noir ; le cadre de dessin a la taille déclarée ; les lignes d'écriture sont des couches pleines (pas de
   dégradé répété) ; « À retenir » est imprimé.
Code de sortie : 0 si tout est conforme.
"""
import functools
import http.server
import os
import sys
import threading

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
echecs = []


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
        for w in (320, 375):
            p.set_viewport_size({'width': w, 'height': 800})
            for nom, u in pages.items():
                p.goto(u); p.wait_for_timeout(200)
                larges = p.evaluate("""() => [...document.querySelectorAll('pre.td-code, pre.td-console, pre.td-erreur')].filter(e => e.getClientRects().length && e.scrollWidth > e.clientWidth + 1).length""")
                ok(larges == 0, f'{nom} à {w} px : aucun code ni console qui défile ({larges})')
                ok(p.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth'), f'{nom} à {w} px : la page ne défile pas de côté')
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
        ok(not erreurs_js, f'aucune erreur JavaScript ({erreurs_js[:3]})')
        b.close()
    s.shutdown()
    print('Tout est conforme.' if not echecs else f'{len(echecs)} échec(s).')
    return 1 if echecs else 0


if __name__ == '__main__':
    sys.exit(main())
