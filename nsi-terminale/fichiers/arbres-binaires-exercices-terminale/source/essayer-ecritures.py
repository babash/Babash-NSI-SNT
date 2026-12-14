#!/usr/bin/env python3
"""Essais réels dans le navigateur (Chromium, Playwright) des questions changées par T269 : chaque écriture juste est
acceptée, chaque réponse fausse refusée, et les retours et coups de pouce lus ne donnent pas la réponse d'une autre
question (on cherche dans leur texte des réponses interdites, données pour chaque question).

Usage : python3 -I source/essayer-ecritures.py [arbre/feuille-2.html#q10 …]   (un serveur local est lancé ; sans argument, tous les cas)
Sortie : une ligne par essai ; code de retour 1 si un essai échoue.
"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(ICI)
RACINE = os.path.abspath(os.path.join(TD, '..', '..', '..'))
CHEMIN = os.path.relpath(TD, RACINE).replace(os.sep, '/')
echecs = []

# Les écritures de « l'enfant de quel nœud » (T269, T2) : celles d'un·e élève, le nœud N et le côté S (gauche ou droit).
def enfant(n, s):
    a = 'à gauche' if s == 'gauche' else 'à droite'
    return [f'{n}', f'de {n}', f'le nœud {n}', f'noeud {n}', f'nœud {n}', f'du nœud {n}', f'la clé {n}', f'clé {n}',
            f'enfant de {n}', f"l'enfant de {n}", f'fils de {n}', f'le fils de {n}', f'fille de {n}',
            f'enfant {s} de {n}', f"l'enfant {s} de {n}", f'enfant {s} du nœud {n}', f"l'enfant {s} du noeud {n}",
            f'fils {s} de {n}', f'le fils {s} de {n}', f'fils {s} du nœud {n}', f'{a} de {n}', f'{a} du {n}',
            f'{a} du nœud {n}', f'{s} de {n}', f'{n}, {a}', f'{n} {a}', f'{n} ({a})', f'{n}, enfant {s}',
            f'{n} (enfant {s})', f'{n}, fils {s}', f"c'est l'enfant {s} de {n}", f"il devient l'enfant {s} de {n}",
            f"elle devient l'enfant {s} de {n}", f'sous {n}', f'sous {n}, {a}', f'Enfant {s.capitalize()} de {n}.',
            f'{n} {s}', f'le {n}', f'Nœud {n}, {a}']


def fausses_enfant(n, autre_n, s):
    t = 'droit' if s == 'gauche' else 'gauche'
    at = 'à droite' if s == 'gauche' else 'à gauche'
    return [f'{autre_n}', f'enfant {s} de {autre_n}', f'enfant {t} de {n}', f'fils {t} de {n}', f'{at} de {n}',
            f'{n}, {at}', f'{n} ({at})', f'{n}{n}', f'nœud {autre_n}', f'{n} et {autre_n}']


# (page, question, type, justes, fausses, interdits dans ce que lit l'élève après une réponse fausse)
CAS = [
    # feuille 3
    ('arbre/feuille-3.html', 'q12', 'courte',
     ['return g + d + [a.valeur]', 'return suffixe(a.gauche) + suffixe(a.droit) + [a.valeur]', 'return (g + d + [a.valeur])'],
     ['return g + d + a.valeur', 'return d + g + [a.valeur]', 'return [a.valeur] + g + d', 'g + d + [a.valeur]'], []),
    ('arbre/feuille-3.html', 'q13c', 'courte', ['7 9 3 5 4 1', '7, 9, 3, 5, 4, 1', '[7, 9, 3, 5, 4, 1]'],
     ['7 3 9 1 5 4', '7 3 1 5 4 9', '7 9 5 4 3 1', '7 9 3 1 5 4'], ['7 9 3 5 4 1', 'n.gauche']),
    ('arbre/feuille-3.html', 'q13b', 'qcu', ['Les nœuds sortent dans l'], ["On évite ainsi", 'La file range', 'La file permet'],
     ['dernier entré sort', 'dernier ajouté', 'pile']),
    ('arbre/feuille-3.html', 'q12e', 'erreur', [(6, 'return [a.valeur] + g + d'), (6, 'return [a.valeur] + prefixe(a.gauche) + prefixe(a.droit)')],
     [(6, 'return a.valeur + g + d'), (3, 'return []'), (6, 'return g + [a.valeur] + d')], []),
    ('arbre/feuille-3.html', 'q5', 'courte', ['13', '13 appels'], ['6', '7', '12'], []),
    # ABR 1 : « de quel nœud devient-il l'enfant » (T2), et les retours qui donnaient une autre réponse (T3)
    ('abr/index.html', 'q5b', 'courte', enfant('25', 'gauche'), fausses_enfant('25', '27', 'gauche'), []),
    ('abr/index.html', 'q9d', 'courte', enfant('15', 'droit'), fausses_enfant('15', '18', 'droit'), []),
    ('abr/index.html', 'qi2', 'courte', enfant('25', 'gauche'), fausses_enfant('25', '20', 'gauche'), []),
    ('abr/index.html', 'qp2', 'courte', enfant('Ibrahim', 'droit') + ["d'Ibrahim", "l'enfant droit d'Ibrahim", "fils droit d'Ibrahim",
     "le fils d'Ibrahim", "à droite d'Ibrahim", 'ibrahim', 'IBRAHIM'], fausses_enfant('Ibrahim', 'Faïza', 'droit') + ["enfant gauche d'Ibrahim"], []),
    ('abr/index.html', 'q32b', 'courte', enfant('50', 'droit'), fausses_enfant('50', '71', 'droit'), []),
    ('abr/index.html', 'q8b', 'qcu', ["C'est un ABR : pour chaque nœud, les clés"],
     ["C'est un ABR : pour chaque nœud, son enfant", 'Ce n\'est pas un ABR : 7', 'Ce n\'est pas un ABR : son parcours'],
     ['arbre C', "l'arbre B", 'Arbre C']),
    ('abr/index.html', 'q33', 'courte', ['5 7 50', '5, 7 et 50'], ['5 7 71', '5 50'], ['(50)']),
    ('abr/index.html', 'q16f', 'courte', ['10 20 30 40 50 60 70', '70 60 50 40 30 20 10'], ['40 20 60 10 30 50 70', '10 20 30 40 50 70 60 x'],
     ['hauteur 2', 'de hauteur 2']),
    ('abr/index.html', 'q16d', 'courte', ['3', '3 comparaisons'], ['2', '4'], ["2, c'est la hauteur", 'hauteur 2']),
    # ABR 2 : les retours des 63 et 67 ne donnent plus les réponses des 55 et 68 (T3)
    ('abr/feuille-2.html', 'q10b', 'courte', ['7', '7 appels', 'sept'], ['3', '6', '8'], ['12, 5, 18', 'vrai dans']),
    ('abr/feuille-2.html', 'q10d', 'courte', ['13', '13 appels'], ['4', '6', '7'], ["4, c'est", 'rechercher']),
    ('abr/feuille-2.html', 'q7', 'courte', ['4', '4 appels'], ['3', '6'], ['13']),
    # feuilles 1 et 2 : les retours qui donnaient la réponse d'une autre question (passe de T269)
    ('arbre/index.html', 'q2', 'courte', ['6'], ['3'], ["c'est la hauteur"]),
    ('arbre/index.html', 'q3', 'courte', ['3'], ['6'], ["c'est la taille"]),
    ('arbre/index.html', 'q5b', 'courte', ['4'], ['6'], ["c'est la taille", '6']),
    ('arbre/index.html', 'qt4', 'courte', ['7'], ['6'], ['4 matchs au premier tour, puis 2']),
    ('arbre/index.html', 'q13', 'courte', ['6'], ['3'], ["c'est la hauteur", 'arbre 7 dessiné']),
    ('arbre/index.html', 'q18', 'courte', ['4'], ['3'], ['(les arêtes)']),
    ('arbre/index.html', 'q18b', 'courte', ['2'], ['1'], ['(les arêtes)']),
    ('arbre/index.html', 'q11c', 'courte', ['2'], ['3'], ['hauteur de I']),
    ('arbre/index.html', 'q19', 'courte', ['4'], ['3'], ['(les arêtes)']),
    # T347 (C3) : questions 18 et 19, les écritures de 44 à 49 caractères
    ('arbre/index.html', 'q12a', 'courte', ['Noeud(3, None, Noeud(1))', 'racine = Noeud(3, g=None, d=Noeud(1, None, None))',
     'arbre = Noeud(3, None, Noeud(1, None, None))', 'n3 = Noeud(3, g=None, d=Noeud(1, None, None))'], ['Noeud(3, Noeud(1))', 'racine = Noeud(3, g=Noeud(1, None, None))'], []),
    ('arbre/index.html', 'q12d', 'courte', ['Noeud(8, Noeud(7))', 'racine = Noeud(8, g=Noeud(7, None, None), d=None)',
     'noeud = Noeud(8, Noeud(7, None, None), None)'], ['Noeud(8, None, Noeud(7))', 'a = Noeud(8, d=Noeud(7, None, None))'], []),
    ('arbre/feuille-2.html', 'q2', 'courte', ['6', '6 nœuds', 'taille 6'], ['2', '5'], ["c'est la hauteur"]),   # T347 : l'arbre 6(4(_, 5(2, _)), 9(8, _))
    ('arbre/feuille-2.html', 'q1', 'courte', ['2 8', '2, 8', '2 et 8'], ['8 2', '5 8', '4 9'], []),
    ('arbre/feuille-2.html', 'q3', 'courte', ['3', '3 arêtes', 'hauteur 3'], ['2', '4'], ['6 → 4 → 5']),
    ('arbre/feuille-2.html', 'q8c', 'courte', ['7'], ['13'], ["c'est taille", '13']),
    ('arbre/feuille-2.html', 'q8b', 'courte', ['201'], ['200'], ['7 arbres vides', '6 nœuds']),
    ('arbre/feuille-2.html', 'q11', 'qcu', ['hauteur'], ['profondeur_racine'], ['renvoie 3']),
    # T347 (C23) : la partie 2 sur 5(3, 8(_, 9)), la partie 3 sur 6(4, 9(8(_, 7), _)), les arbres vides de l'arbre 7 dessinés
    ('arbre/feuille-2.html', 'q7', 'trous', [['-1', '-1', '0', '-1', '0', '1', '2'], ['−1', '−1', '0', '−1', '0', '1', '2']],
     [['-1', '-1', '0', '-1', '0', '0', '1'], ['0', '0', '1', '0', '1', '2', '3'], ['-1', '-1', '0', '-1', '0', '1', '1']], []),
    ('arbre/feuille-2.html', 'q10', 'courte', ['3', '3 arêtes', 'mystere 3'], ['1', '2', '4', '5'], ['renvoie 3', '3 arêtes']),
    ('arbre/feuille-2.html', 'q8a', 'courte', ['7', '7 arbres vides'], ['6', '8', '4'], ['13']),
]


def serveur():
    class Silencieux(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencieux, directory=RACINE))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def ok(cond, quoi):
    print(('  ok    ' if cond else '  ÉCHEC ') + quoi)
    if not cond:
        echecs.append(quoi)


def poser(p, qid, genre, v):
    if genre == 'courte':
        p.fill(f'#{qid} input.td-champ', v)
    elif genre == 'qcu':
        n = p.evaluate("""([q, t]) => { const net = x => x.replace(/\\s+/g, ' ');
            for (const i of document.querySelectorAll('#' + q + ' input[type=radio], #' + q + ' input[type=checkbox]')) {
              const l = i.closest('label, li') || i.parentElement;
              if (net(l.textContent).includes(net(t))) { i.click(); return 1; } } return 0; }""", [qid, v])
        ok(n == 1, f'option « {v} » trouvée')
    elif genre == 'trous':                          # T347 : les cases d'un code à trous, dans l'ordre de la page
        champs = p.locator(f'#{qid} input.td-champ, #{qid} input.td-trou')
        ok(champs.count() == len(v), f'{champs.count()} cases pour {len(v)} valeurs')
        for k, x in enumerate(v):
            champs.nth(k).fill(x)
    elif genre == 'erreur':
        ligne, texte = v
        p.locator(f'#{qid} input[type=radio]').nth(ligne - 1).check(force=True)
        p.fill(f'#{qid} input.td-champ', texte)
    if p.is_visible(f'#{qid} .td-actions .td-principal'):
        p.click(f'#{qid} .td-actions .td-principal')
    elif genre == 'courte':                         # une rangée d'un tableau d'automatismes : Entrée
        p.press(f'#{qid} input.td-champ', 'Enter')
    else:                                           # un choix dans une rangée : le bouton, par le script
        p.evaluate(f"document.querySelector('#{qid} .td-actions .td-principal').click()")
    return p.evaluate(f"document.getElementById('{qid}').classList.contains('td-est-juste')")


def lu_apres_erreur(p, qid):
    """après un essai faux : chaque clic sur « Un coup de pouce » (retour ciblé, puis coups de pouce un par un)"""
    textes = []
    for _ in range(4):
        b = p.locator(f'#{qid} .td-actions button:has-text("coup de pouce")')
        if not b.count() or not b.first.is_visible():
            break
        b.first.click()
        textes.append(p.evaluate(f"""(() => {{ const s = document.getElementById('{qid}');
            return [...s.querySelectorAll('.td-retour-zone, .td-aide')].filter(e => e.offsetParent).map(e => e.innerText).join(' | '); }})()"""))
    return ' | '.join(textes)


def main():
    s = serveur()
    base = f'http://127.0.0.1:{s.server_address[1]}/{CHEMIN}/'
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_context(viewport={'width': 1280, 'height': 900}).new_page()
        erreurs_js = []
        p.on('pageerror', lambda e: erreurs_js.append(str(e)))
        for page, qid, genre, justes, fausses, interdits in CAS:
            if len(sys.argv) > 1 and not any(f'{page}#{qid}'.startswith(x) for x in sys.argv[1:]):   # T347 : un filtre
                continue
            print(f'{page} #{qid}')
            for v in justes:
                p.goto(base + page); p.evaluate('localStorage.clear()'); p.goto(base + page)
                ok(poser(p, qid, genre, v), f'accepte « {v} »')
            for v in fausses:
                p.goto(base + page); p.evaluate('localStorage.clear()'); p.goto(base + page)
                juste = poser(p, qid, genre, v)
                ok(not juste, f'refuse « {v} »')
                lu = lu_apres_erreur(p, qid)
                print('        lu : ' + ' '.join(lu.split())[:240])
                for x in interdits:
                    ok(x.lower() not in lu.lower(), f'après « {v} », rien ne dit « {x} »')
        ok(not erreurs_js, 'aucune erreur JavaScript' + (f' : {erreurs_js[:2]}' if erreurs_js else ''))
        b.close()
    s.shutdown()
    print(f'{len(echecs)} échec(s).')
    sys.exit(1 if echecs else 0)


if __name__ == '__main__':
    main()
