#!/usr/bin/env python3
"""Essais réels dans Chromium (Playwright) des feuilles ABR 1 et ABR 2 refaites par T348 (C3 bis, C23, C24).

Reprend la mécanique de essayer-ecritures.py (T269) sur les seules questions des feuilles ABR :
- « de quel nœud devient-il l'enfant ? » (questions 6, 12, 29, 40, 44) : les écritures d'avant, et celles ajoutées par
  T348 (« 22 devient l'enfant gauche de 25 », « 22 est… », « il sera… », « l'enfant droit d'Ibrahim » par l'élision du
  moteur du 14/12) ; le mauvais côté et le mauvais nœud restent refusés ;
- les questions passées en bonus restent corrigées, et ce que l'élève lit après une erreur ne donne pas d'autre réponse.

Usage : python3 -I source/essayer-abr.py          ABR 1 (questions 6, 12, 29, 40, 44 et les bonus de T348)
        python3 -I source/essayer-abr.py --abr2   ABR 2 (bonus de T348, trace 57, sortie 70)
        python3 -I source/essayer-abr.py --t349   les questions passées en bonus par T349 (feuille 1, ABR 1, ABR 2)
Un serveur local est lancé ; code de retour 1 si un essai échoue.
Babash - NSI Tani Malandi · MIT.
"""
import importlib.util, os, sys

ICI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('essais', os.path.join(ICI, 'essayer-ecritures.py'))
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)


def phrases(cle, n, s):
    """T348 : les phrases avec la clé insérée ou un pronom (nœud N, côté S)."""
    de = f"d'{n}" if n[0] in 'AEIOUaeiou' else f'de {n}'
    return [f"{cle} devient l'enfant {s} {de}", f"{cle} est l'enfant {s} {de}", f"il sera l'enfant {s} {de}",
            f"elle sera l'enfant {s} {de}", f"{cle} sera le fils {s} {de}", f"il est l'enfant {s} {de}",
            f"{cle} va à {'gauche' if s == 'gauche' else 'droite'} {de}"]


def fausses_phrases(cle, n, autre, s):
    t = 'droit' if s == 'gauche' else 'gauche'
    de = f"d'{n}" if n[0] in 'AEIOUaeiou' else f'de {n}'
    return [f"{cle} devient l'enfant {t} {de}", f"{cle} est l'enfant {s} de {autre}", f"il sera l'enfant {t} {de}"]


A1 = 'abr/index.html'
A2 = 'abr/feuille-2.html'
CAS = [
    (A1, 'q5b', 'courte', E.enfant('25', 'gauche') + phrases('22', '25', 'gauche'),
     E.fausses_enfant('25', '27', 'gauche') + fausses_phrases('22', '25', '27', 'gauche'), []),
    (A1, 'q9d', 'courte', E.enfant('15', 'droit') + phrases('16', '15', 'droit'),
     E.fausses_enfant('15', '18', 'droit') + fausses_phrases('16', '15', '18', 'droit'), []),
    (A1, 'qi2', 'courte', E.enfant('25', 'gauche') + phrases('22', '25', 'gauche') + ["elle aurait dû être l'enfant gauche de 25"],
     E.fausses_enfant('25', '20', 'gauche') + fausses_phrases('22', '25', '20', 'gauche'), []),
    (A1, 'qp2', 'courte', E.enfant('Ibrahim', 'droit') + phrases('Kamal', 'Ibrahim', 'droit') +
     ["d'Ibrahim", "l'enfant droit d'Ibrahim", "fils droit d'Ibrahim", "le fils d'Ibrahim", "à droite d'Ibrahim",
      "c'est l'enfant droit d'Ibrahim", 'ibrahim', 'IBRAHIM'],
     E.fausses_enfant('Ibrahim', 'Faïza', 'droit') + ["enfant gauche d'Ibrahim", "l'enfant droit d'Anli"]
     + fausses_phrases('Kamal', 'Ibrahim', 'Faïza', 'droit'), []),
    (A1, 'q32b', 'courte', E.enfant('50', 'droit') + phrases('60', '50', 'droit'),
     E.fausses_enfant('50', '71', 'droit') + fausses_phrases('60', '50', '71', 'droit'), []),
    # ABR 1 : les questions passées en bonus (T348, C24) restent corrigées
    (A1, 'q1', 'courte', ['7', '7 nœuds', 'taille 7'], ['6', '8'], []),
    (A1, 'q4b', 'courte', ['20 10 5 30 25 27 40', '20, 10, 5, 30, 25, 27, 40'], ['5 10 20 25 27 30 40', '20 10 30 5 25 40 27'], []),
    (A1, 'q7', 'courte', ['10', 'clé 10'], ['aucune', '12', '9'], []),
    (A1, 'q10', 'courte', ['1 3 4 6 7 8 10 13 14'], ['8 3 1 6 4 7 10 14 13'], []),
    (A1, 'q11', 'courte', ['3', '3 arêtes'], ['4'], []),
    (A1, 'q12', 'courte', ['8 3 6 7', '8, 3, 6, 7'], ['8 3 6 4 7', '8 6 7'], ['8 3 6 4']),
    (A1, 'q13', 'courte', ['8 3 6 4', '8, 3, 6 et 4'], ['8 3 6', '8 3 6 4 5'], []),
]


def main():
    if '--t349' in sys.argv:
        E.CAS = CAS_T349
    elif '--abr2' in sys.argv:
        essais_saisis()
        E.CAS = CAS_ABR2
    else:
        E.CAS = CAS
    E.main()


# ABR 2 : les questions passées en bonus (T348, C24) restent corrigées
CAS_ABR2 = [
    (A2, 'q2', 'courte', ['oui', "oui, c'est un ABR"], ['non'], []),
    (A2, 'q4', 'courte', ['40 20 30', '40, 20, 30'], ['40 20 10 30', '40 50 30'], []),
    (A2, 'q8e', 'courte', ['4', '4 appels'], ['3', '5'], []),
]


# T349 (barème réuni, temps-tronc.py) : les questions passées en bonus restent corrigées, sur les feuilles 1, ABR 1 et ABR 2
CAS_T349 = [
    ('arbre/index.html', 'q13', 'courte', ['6', '6 arêtes', 'hauteur 6'], ['7', '2'], []),
    ('arbre/index.html', 'q18', 'courte', ['4', 'hauteur 4', '4 nœuds'], ['3', '5'], []),
    (A1, 'q4', 'courte', ['5 10 20 25 27 30 40', '5, 10, 20, 25, 27, 30, 40'], ['20 10 5 30 25 27 40', '5 10 20 25 30 27 40'], []),
    (A1, 'q8', 'courte', ['9', 'clé 9'], ['aucune', '10', '8'], []),
    (A1, 'q15', 'courte', ['8', '8 arêtes', 'hauteur 8'], ['9', '4'], []),
    (A2, 'q5b', 'courte', ['False', 'faux'], ['True', 'None'], []),
]


def essais_saisis():
    """La trace à trous de la question 57 (q8d) et la sortie de la question 70 (q10a, avec feuille(v)) : saisies réelles."""
    from playwright.sync_api import sync_playwright
    s = E.serveur()
    base = f'http://127.0.0.1:{s.server_address[1]}/{E.CHEMIN}/' + A2
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page()
        for valeurs, attendu in ((['Noeud(16)', '15', '18', '12'], True), (['Noeud(16)', '16', '18', '12'], False),
                                 (['16', '15', '18', '12'], True), (['None', '15', '18', '12'], False)):
            p.goto(base); p.evaluate('localStorage.clear()'); p.goto(base)
            champs = p.locator('#q8d input.td-trou')
            for i, v in enumerate(valeurs):
                champs.nth(i).fill(v)
            p.evaluate("document.querySelector('#q8d .td-actions .td-principal').click()")
            p.wait_for_timeout(300)
            juste = p.evaluate("document.getElementById('q8d').classList.contains('td-est-juste')")
            E.ok(juste == attendu, f'q8d {valeurs} : ' + ('acceptée' if attendu else 'refusée'))
        for texte, attendu in (('[5]', True), ('[2, 5, 8]', False), ('[5, 2, 8]', False)):
            p.goto(base); p.evaluate('localStorage.clear()'); p.goto(base)
            p.fill('#q10a textarea', texte)
            p.evaluate("document.querySelector('#q10a .td-actions .td-principal').click()")
            for _ in range(60):
                p.wait_for_timeout(500)
                fini = p.evaluate("(() => { const q = document.getElementById('q10a'); return q.classList.contains('td-est-juste') || q.classList.contains('td-est-faux') || /Pas encore|Réessaie|pas encore/.test(q.innerText); })()")
                if fini:
                    break
            juste = p.evaluate("document.getElementById('q10a').classList.contains('td-est-juste')")
            E.ok(juste == attendu, f'q10a « {texte} » : ' + ('acceptée' if attendu else 'refusée'))
        code = p.locator('#q10a pre.td-code').first.inner_text()
        E.ok('Noeud(v)' not in code, 'le code de la question 70 ne montre plus Noeud(v) (case de la question 59)')
        b.close()
    s.shutdown()

if __name__ == '__main__':
    main()
