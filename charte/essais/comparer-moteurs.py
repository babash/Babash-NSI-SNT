#!/usr/bin/env python3
"""Ce que change un nouveau moteur des TD, page par page (T268) : à rejouer par le Gardien et par l'Atelier.

Usage (à la racine du dépôt) :
  python3 -I charte/essais/comparer-moteurs.py [--ref origin/main] [--ecran] [--sortie fichier.jsonl] [page.html …]
  (--garder dossier : les deux PDF de chaque page y sont gardés, pour les mesurer avec mesurer-blancs.py)
  python3 -I charte/essais/comparer-moteurs.py --resume --sortie fichier.jsonl   (le résumé seul, sans rien rendre)

Les pages de TD de la copie de travail (toutes, sans argument) sont rendues deux fois : avec le moteur de REF
(assets/td-en-ligne.js et .css lus par « git show REF:… », les pages restant celles de la copie) et avec le moteur de
la copie. On ne compare donc que le moteur.
- Papier : la feuille vierge, imprimée comme imprimer-td.py (fenêtre de 1440 px, « beforeprint », média print, A4) ;
  le nombre de pages avant et après, et les pages qui changent (image à 50 ppp en gris, comparée à l'octet près).
- --ecran : captures pleine page à 320, 768 et 1440 px, comparées de même.
- Les causes possibles : ce que le nouveau moteur pose sur la page et qui change le rendu (symbole des bonus, colonne
  des numéros à 14 mm, cadre de code ou colonne à la largeur du contenu, côte à côte imbriqué, figures en ligne,
  ligne pleine, réponse modèle, espaces insécables, code resserré ou réduit à l'écran). C'est une liste de ce qui est
  présent, pas une preuve : on regarde les pages qui changent.
- Le PDF publié de chaque feuille : parmi les PDF des fiches qui citent la page (donnees/ressources/*.json) et ceux
  que donne le nom du dossier, celui qui imprime les consignes de ses deux premières questions (T459) ; s'il y en a
  plusieurs, ceux qui impriment le plus de ses consignes (T462 : le sien et le recueil).
Le résultat (une ligne JSON par page) est repris là où il s'était arrêté si on relance avec la même --sortie
(le conteneur redémarre). Le résumé final : les feuilles qui changent de nombre de pages (à corriger dans la page,
dans la même publication que le moteur), puis les PDF publiés touchés.
Code de sortie : 1 si une feuille change de nombre de pages, 0 sinon.
"""
import functools
import glob
import hashlib
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOTEUR = ('assets/td-en-ligne.js', 'assets/td-en-ligne.css')


def argument(nom, defaut):
    if nom in sys.argv:
        i = sys.argv.index(nom); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
    return defaut


REF = argument('--ref', 'origin/main')
SORTIE = argument('--sortie', os.path.join(tempfile.gettempdir(), 'comparer-moteurs.jsonl'))
ECRAN = '--ecran' in sys.argv
GARDER = argument('--garder', None)    # dossier où garder les deux PDF de chaque page (avant, après), pour les mesurer
PAGES = [a for a in sys.argv[1:] if not a.startswith('--')]


def serveur():
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=RACINE))
    threading.Thread(target=h.serve_forever, daemon=True).start()
    return h


def ancien(chemin):
    return subprocess.run(['git', '-C', RACINE, 'show', f'{REF}:{chemin}'], capture_output=True, check=True).stdout


def contexte(b, vieux, **kw):
    """Un contexte de navigateur : avec le moteur de REF (vieux) ou celui de la copie."""
    ctx = b.new_context(**kw)
    if vieux:
        def servir(corps, genre):
            return lambda route: route.fulfill(body=corps, content_type=genre)
        for chemin, corps in vieux.items():
            ctx.route(f'**/{chemin}*', servir(corps, 'text/css' if chemin.endswith('.css') else 'application/javascript'))
    return ctx


def imprimer(b, vieux, url, sortie):
    """Comme imprimer-td.py (feuille vierge)."""
    ctx = contexte(b, vieux, viewport={'width': 1440, 'height': 900})
    p = ctx.new_page()
    p.goto(url); p.wait_for_selector('.td-barre'); p.evaluate('document.fonts.ready')
    p.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    p.emulate_media(media='print'); p.set_viewport_size({'width': 794, 'height': 1123}); p.evaluate('document.fonts.ready')
    p.pdf(path=sortie, format='A4', print_background=True, prefer_css_page_size=True)
    causes = None
    if not vieux:
        causes = p.evaluate(CAUSES)
    ctx.close()
    return causes


def rasters(pdf):
    n = int(next(l for l in subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout.splitlines()
                 if l.startswith('Pages:')).split()[1])
    return [hashlib.md5(subprocess.run(['pdftoppm', '-r', '50', '-gray', '-f', str(k), '-l', str(k), pdf],
                                       capture_output=True).stdout).hexdigest() for k in range(1, n + 1)]


def capture(b, vieux, url, largeur):
    ctx = contexte(b, vieux, viewport={'width': largeur, 'height': 900})
    p = ctx.new_page(); p.goto(url); p.wait_for_selector('.td-barre'); p.evaluate('document.fonts.ready'); p.wait_for_timeout(300)
    img = p.screenshot(full_page=True, animations='disabled')
    serre = p.evaluate("[...document.querySelectorAll('pre.td-serre, pre.td-ajuste')].filter(e => e.getClientRects().length).length") if not vieux else 0
    ctx.close()
    return hashlib.md5(img).hexdigest(), serre


# ce que le nouveau moteur pose sur la page imprimée (causes possibles d'un changement)
CAUSES = r"""() => { const n = s => document.querySelectorAll(s).length, c = {};
  c['symbole des bonus'] = [...document.querySelectorAll('svg.td-symbole-bonus')].filter(e => e.getClientRects().length).length;
  c['colonne des numéros à 14 mm'] = n('table.td-groupe-avec-bonus.td-groupe-etroit, table.td-groupe-avec-bonus.td-groupe-2');
  c['largeur du contenu (colonne ou cadre)'] = n('[data-largeur-papier="contenu"]');
  c['ligne pleine'] = n('[data-largeur-papier="pleine"]');
  c['côte à côte imbriqué'] = n('.td-col .td-cote-a-cote');
  c['figures en ligne'] = n('[data-disposition="ligne"]');
  c['légende du symbole'] = n('.td-legende-bonus') + [...document.querySelectorAll('svg.td-symbole-bonus')].filter(e => !e.closest('.td-q-titre, table, h2, .td-cc-tete')).length;
  for (const k in c) if (!c[k]) delete c[k];
  return c; }"""


def causes_source(chemin):
    """Causes lues dans la source : réponse modèle (la première, plus la plus longue) et espaces devant ? ! : ; »."""
    t = open(os.path.join(RACINE, chemin), encoding='utf-8').read()
    c = {}
    modele = 0
    for m in re.finditer(r'<section class="td-q"[^>]*data-type="courte"[^>]*>', t):
        r = re.search(r'data-reponse="([^"]*)"', m.group(0))
        if r and 'data-support="ecran"' not in m.group(0):
            alts = [a.strip() for a in r.group(1).split('|')]
            if len(alts) > 1 and len(alts[0]) != max(map(len, alts)):
                modele += 1
    if modele:
        c['réponse modèle = la première'] = modele
    # T268 : dans un code à trous imprimé, 6,2 mm seulement pour les lignes à case (sauf data-trous-lignes="toutes")
    trous = 0
    if 'data-trous-lignes="toutes"' not in t:
        for m in re.finditer(r'<section class="td-q"[^>]*data-type="trous"[^>]*>.*?<pre class="td-code[^"]*"[^>]*>(.*?)</pre>', t, flags=re.S):
            if 'data-support="ecran"' not in m.group(0)[:300] and any('[[' not in l for l in m.group(1).strip('\n').split('\n') if l.strip()):
                trous += 1
    if trous:
        c['code à trous : lignes sans case plus basses'] = trous
    corps = re.sub(r'<(pre|code|script|style|svg|textarea)\b.*?</\1>', '', t, flags=re.S)
    corps = re.sub(r'<[^>]+>', '', corps)
    insec = len(re.findall(r'[ \t\n\r]+[?!:;»]|«[ \t\n\r]+', corps))
    if insec:
        c['espaces insécables'] = insec
    return c


@functools.lru_cache(maxsize=None)
def texte_pdf(pdf):
    """Le texte d'un PDF, sans espaces ni sauts de ligne, en minuscules (pour y chercher une feuille)."""
    t = subprocess.run(['pdftotext', os.path.join(RACINE, pdf), '-'], capture_output=True, text=True).stdout
    return re.sub(r'\s+', '', t).casefold()


def empreinte(pg, tout=False):
    """Ce que la feuille imprime à coup sûr : les consignes de ses deux premières questions imprimées
    (data-consigne-papier si elle existe ; le mot de data-verbe-papier à la place de celui de l'écran), sinon ses deux
    premiers titres de partie ; sans espaces, en minuscules (30 caractères chacune). Avec tout=True : les
    consignes de toutes ses questions imprimées (T462 : deux feuilles peuvent commencer par les mêmes questions,
    les automatismes des arbres)."""
    import html as H
    src = open(os.path.join(RACINE, pg), encoding='utf-8').read()
    out = []
    for m in re.finditer(r'<section\b[^>]*class="[^"]*\btd-q\b[^"]*"[^>]*>(.*?)</section>', src, re.S):
        if 'data-support="ecran"' in m.group(0)[:m.group(0).index('>')]:
            continue
        c = re.search(r'<p\b[^>]*class="td-consigne"([^>]*)>(.*?)</p>', m.group(1), re.S)
        if not c:
            continue
        pap = re.search(r'data-consigne-papier="([^"]*)"', c.group(1))
        corps = re.sub(r'<span\b[^>]*\bdata-verbe-papier="([^"]*)"[^>]*>.*?</span>', r'\1', c.group(2), flags=re.S)
        corps = re.sub(r'<(\w+)\b[^>]*class="[^"]*\btd-ecran-seul\b[^"]*"[^>]*>.*?</\1>', '', corps, flags=re.S)
        t = H.unescape(pap.group(1) if pap else re.sub(r'<[^>]+>', '', corps))
        t = re.sub(r'\s+', '', t).casefold()[:30]
        if len(t) >= 12:
            out.append(t)
        if len(out) == 2 and not tout:
            break
    if not out:         # une feuille sans question en section (un tableau de conversions) : ses deux premiers titres
        for m in re.finditer(r'<h2\b([^>]*)>(.*?)</h2>', src, re.S):
            t = re.sub(r'\s+', '', H.unescape(re.sub(r'<[^>]+>', '', m.group(2)))).casefold()[:30]
            if 'ecran' not in m.group(1) and len(t) >= 6:
                out.append(t)
            if len(out) == 2:
                break
    return out


def pdf_publie(pg):
    """Le PDF publié qui contient la feuille. T459 : les PDF candidats (ceux des fiches qui citent la page, puis ceux
    que donne le nom du dossier) sont lus, et seul celui qui imprime les consignes de la feuille est gardé. (Avant, le
    premier PDF qui suivait la page dans la fiche était pris : td-for.html donnait cours-for.pdf, le PDF du cours.)"""
    cands = []
    for f in sorted(glob.glob(os.path.join(RACINE, 'donnees/ressources/*.json'))):
        try:
            docs = json.load(open(f, encoding='utf-8')).get('documents') or []
        except (ValueError, OSError):
            continue
        fic = [str(d.get('fichier', '')) for d in docs]
        if pg in fic:
            cands += [x for x in fic if x.endswith('.pdf') and 'corrige' not in x and x not in cands]
    d, b = os.path.split(pg)
    base = re.sub(r'-\d+$', '', b[:-5]) if b != 'index.html' and not b.startswith('feuille') else os.path.basename(d)
    n = '1' if b == 'index.html' else (re.findall(r'-(\d+)\.html$', b) or ['1'])[0]
    for cand in (os.path.join(d, base + '.pdf'), os.path.join(os.path.dirname(d), base + '.pdf'),
                 os.path.join(d, os.path.basename(d) + '-' + n + '.pdf')):
        if os.path.exists(os.path.join(RACINE, cand)) and cand not in cands:
            cands.append(cand)
    emp = empreinte(pg)
    if not emp:
        return []
    cands = [c for c in cands if os.path.exists(os.path.join(RACINE, c)) and all(e in texte_pdf(c) for e in emp)]
    # T462 : deux feuilles qui commencent par les mêmes questions (arbres, feuilles 2 et 3 : des automatismes) sont
    # toutes deux dans le PDF de l'autre. On ne garde que les PDF qui impriment le plus de consignes de la feuille :
    # le sien et le recueil, qui les impriment toutes.
    tout = empreinte(pg, tout=True)
    score = {c: sum(e in texte_pdf(c) for e in tout) for c in cands}
    return sorted(c for c in cands if score[c] == max(score.values()))


def main():
    if '--resume' in sys.argv:          # le résumé seul, d'après --sortie (sans rien rendre ; causes de la source recalculées)
        fait = {}
        for l in open(SORTIE, encoding='utf-8'):
            x = json.loads(l)
            if 'pa' in x and os.path.exists(os.path.join(RACINE, x['page'])):
                x['causes'] = dict({k: v for k, v in (x.get('causes') or {}).items() if k not in ('réponse modèle = la première', 'espaces insécables')},
                                   **causes_source(x['page']))
                x['publie'] = pdf_publie(x['page'])
            fait[x['page']] = x
        resume(fait, list(fait))
        return 0
    pages = PAGES or sorted(l.strip()[2:] for l in os.popen(f"cd {RACINE} && grep -rl 'td-en-ligne.js' --include=*.html . ")
                            if l.strip() and 'modele.html' not in l)
    pages = [os.path.relpath(os.path.abspath(p), RACINE) if os.path.exists(p) else p for p in pages]
    vieux = {c: ancien(c) for c in MOTEUR}
    fait = {}
    if os.path.exists(SORTIE):
        for l in open(SORTIE, encoding='utf-8'):
            x = json.loads(l); fait[x['page']] = x
    h = serveur(); base = f'http://127.0.0.1:{h.server_address[1]}'
    tmp = tempfile.mkdtemp()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for pg in pages:
            if pg in fait and (not ECRAN or '320' in fait[pg]):
                continue
            r = fait.get(pg, {'page': pg})
            url = f'{base}/{pg}'
            try:
                if 'pa' not in r:
                    fa, fb = os.path.join(tmp, 'a.pdf'), os.path.join(tmp, 'b.pdf')
                    imprimer(b, vieux, url, fa)
                    causes = imprimer(b, None, url, fb)
                    ra, rb = rasters(fa), rasters(fb)
                    if GARDER:
                        import shutil
                        os.makedirs(GARDER, exist_ok=True)
                        nom = pg.replace('/', '--')[:-5]
                        shutil.copy(fa, os.path.join(GARDER, nom + '--avant.pdf'))
                        shutil.copy(fb, os.path.join(GARDER, nom + '--apres.pdf'))
                    r.update(pa=len(ra), pb=len(rb), diff=[k + 1 for k in range(max(len(ra), len(rb)))
                                                          if k >= len(ra) or k >= len(rb) or ra[k] != rb[k]],
                             causes=dict(causes, **causes_source(pg)), publie=pdf_publie(pg))
                if ECRAN:
                    for w in (320, 768, 1440):
                        a, _ = capture(b, vieux, url, w); n, serre = capture(b, None, url, w)
                        r[str(w)] = a != n
                        if serre:
                            r.setdefault('causes', {})[f'code resserré ou réduit à {w} px'] = serre
            except Exception as e:      # une page qui ne s'imprime pas : notée, on continue
                r['erreur'] = str(e)[:200]
            with open(SORTIE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
            fait[pg] = r
            print(json.dumps(r, ensure_ascii=False), flush=True)
        b.close()
    h.shutdown()
    resume(fait, pages)
    return 1 if any(fait[p].get('pa') != fait[p].get('pb') for p in pages if p in fait and 'pa' in fait[p]) else 0


def resume(fait, pages):
    res = [fait[p] for p in pages if p in fait]
    nb = [x for x in res if 'pa' in x and x['pa'] != x['pb']]
    papier = [x for x in res if x.get('diff')]
    publiees = [x for x in papier if not x['page'].startswith('charte/')]
    print()
    print(f'Moteur de {REF} → moteur de la copie, {len(res)} pages de TD.')
    print(f'Papier : {len(papier)} feuilles changent ({len(publiees)} publiées, '
          f'{sum(len(x["diff"]) for x in publiees)} pages de feuilles publiées).')
    print(f'Feuilles qui changent de nombre de pages : {len(nb)}')
    for x in nb:
        print(f'  {x["page"]} : {x["pa"]} → {x["pb"]} pages ; causes possibles : {x.get("causes")}')
    if ECRAN:
        for w in ('320', '768', '1440'):
            print(f'Écran à {w} px : {sum(1 for x in res if x.get(w))} pages changent')
    erreurs = [x for x in res if 'erreur' in x]
    if erreurs:
        print(f'Pages non rendues : {[(x["page"], x["erreur"][:80]) for x in erreurs]}')
    par_pdf = {}
    for x in publiees:
        for p in x.get('publie') or ['(PDF publié non trouvé)']:
            par_pdf.setdefault(p, []).append(x)
    print(f'PDF publiés touchés : {len([p for p in par_pdf if not p.startswith("(")])}')
    for p in sorted(par_pdf):
        print(f'  {p}')
        for x in par_pdf[p]:
            print(f'    {x["page"]} : {x["pa"]} → {x["pb"]} pages ; pages qui changent : {", ".join(map(str, x["diff"]))} ; '
                  f'causes possibles : {", ".join(f"{k} ({v})" for k, v in (x.get("causes") or {}).items())}')


if __name__ == '__main__':
    sys.exit(main())
