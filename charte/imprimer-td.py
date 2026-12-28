#!/usr/bin/env python3
"""Fait le PDF de référence d'un TD en ligne : la feuille vierge, comme le papier.

Usage (serveur local lancé à la racine du dépôt : python3 -m http.server 8000) :
  python3 -I charte/imprimer-td.py http://localhost:8000/charte/td-pilote/index.html charte/td-pilote/td-boucles.pdf

  TD à plusieurs feuilles : toutes les adresses, dans l'ordre, puis le PDF.
  python3 -I charte/imprimer-td.py http://…/td-for.html http://…/td-for-2.html http://…/td-for-3.html td-for.pdf
  Chaque feuille est contrôlée seule (et doit tenir dans son nombre de pages), puis le PDF est fait d'un seul
  tenant : les feuilles se suivent sans saut de page, la deuxième et les suivantes avec une bande de titre fine.

  Pages : 4 au plus par feuille ; une feuille peut en déclarer davantage avec data-pages-max sur <main>
  (exemple : 5 pour un exercice de bac de 6 points).

  Le corrigé (T177) : --corrige devant les adresses. Corrigé COMPACT : toutes les feuilles d'un seul tenant, chacune
  réduite à son bandeau et à la liste serrée, sur deux colonnes, de ses réponses (numéro papier, réponse en gras,
  explication de la correction) ; un nombre pair de pages visé, les blancs mesurés (C14, R32).
  --corrige-feuille : le corrigé SUR LA FEUILLE (chaque feuille remplie par le moteur, window.tdCorrige() : réponses
  dans les champs, correction de chaque question dans un cadre, tableaux remplis), feuilles mises bout à bout :
  python3 -I charte/imprimer-td.py --corrige http://…/arbre/index.html http://…/arbre/feuille-2.html arbre-corrige.pdf
  (le nom du PDF doit finir par « -corrige.pdf » : une feuille vierge n'est jamais écrasée)

  Une page faite SANS le moteur des TD (un cours, une fiche) : --document, une adresse, puis le PDF (T459). Elle est
  imprimée telle quelle (média print, A4), ses liens relatifs récrits en adresse publique, sans les contrôles d'un TD :
  python3 -I charte/imprimer-td.py --document http://…/architecture-os/ordonnancement.html ordonnancement.pdf
  Ses polices ne dépendent pas de la machine (T483) : une pile qui finit par sans-serif est imprimée en Inter, une pile
  qui finit par monospace en DejaVu Sans Mono (assets/fonts/), même si la première police nommée est installée ; une
  police que la page charge elle-même (@font-face, depuis le site) est gardée. Un texte qui sortirait dans une police de
  la machine (autre famille, caractère absent) est refusé, sans écrire de PDF. Les polices sont relues dans le PDF
  lui-même (T489) : le texte d'une image SVG ou d'un iframe est donc contrôlé aussi. Seule limite : un texte que
  Chromium imprime en image (canvas ; image SVG avec un filtre, un masque ou un motif) n'a plus de police dans le PDF : il
  se regarde à l'œil. L'auteur (le crédit entier,
  coauteurs et coautrices compris) et la licence que la page écrit sont posés dans les informations du PDF.

Les polices sont hébergées sur le site (assets/fonts/) : aucune option n'est nécessaire.
(L'ancienne option --polices, pour Google Fonts, est acceptée et ignorée.)

Le script :
1. ouvre la page sans aucun stockage (aucune réponse gardée) et vérifie que tous les champs sont vides ;
2. écrit un repère dans chaque champ et dans chaque éditeur, coche chaque case, remet par de vrais
   clics les lignes des questions « ordre » dans l'ordre de la solution, puis déclenche
   l'impression (événement beforeprint) : le moteur doit tout vider pour de bon ;
3. imprime en A4 et extrait le texte du PDF (pdftotext) : aucun repère, aucune sortie attendue,
   aucun coup de pouce, aucun retour et aucune correction ne doit s'y trouver, et les lignes
   des questions « ordre » doivent y être dans l'ordre mélangé de départ ;
4. après l'impression (afterprint), vérifie que les réponses (et l'ordre de l'élève) sont remises à l'écran ;
5. contrôle la mise en page A4 (style « Signal pirate », T123) : aucune requête hors du site (polices
   comprises), aucun texte imprimé sous 10 pt, aucune ligne de code coupée en deux (trop longue pour
   la page), rien qui déborde de la page, le bandeau et le pied présents, seules les polices du site
   dans le PDF (pdffonts), et tout ce que l'élève remplit (lignes, cases du code, cases à cocher,
   ronds, cadres) tracé d'un trait plein d'au moins 0,5 pt et de contraste 7:1 au moins ;
6. signale (« Attention », sans bloquer) une réponse à l'étroit : réponse modèle plus longue que sa place sur
   papier, à 2,5 mm par caractère écrit à la main (T123e) ; aussi chaque case d'un code à trous (T265) ;
7. signale (« Attention : mise en page », sans bloquer, T140) les défauts de page, lus dans le PDF : une question
   dont la consigne et la place pour répondre tombent sur deux pages, un titre (partie, exercice, encadré) orphelin
   en bas de page, une page (sauf la dernière) avec plus d'un tiers de blanc en bas, une dernière page remplie à
   moins d'un tiers. Une ligne de code trop longue pour sa colonne (elle passerait à la ligne) est une erreur (5) ;
8. mesure le blanc de chaque page (T177, C14 « pleines feuilles A4 » ; T250, C20 « une page dense partout ») avec
   charte/mesurer-blancs.py, sur un PDF de contrôle identique où les lignes, les cases et les cadres à remplir sont
   grisés (la place pour répondre n'est pas un blanc), ainsi que la boîte des dessins (T261) et les cadres de code, de
   console ou d'erreur à la largeur de leur contenu (T265 : le blanc à droite de leurs lignes courtes est la forme du
   code ; un cadre plus large que son contenu n'est pas grisé) : le blanc en bas de chaque page (dernière comprise), la densité
   de chaque page (alerte sous 80 %) et les TROUS à l'intérieur des pages (15 × 13 mm à côté d'un bloc ou sous une
   colonne courte, 8 mm de haut entre deux blocs, 40 mm de large ou 1000 mm² dans un cadre trop large ; seuils et
   calibrage : charte/gabarit-td/LISEZMOI.md, « Nouveautés du 02/12 ») ; « Attention : blanc » pour chacun, avec la
   page, la position et ce qui le borde, et pour un nombre de pages différent de data-pages-cible="N" (sur <main>) ;
   « Remarque » pour un petit blanc dans un cadre un peu plus large que son contenu. Une ligne « blancs : » résume
   chaque feuille.
   Avec --cadres-non-occupes (T268, pour un essai seulement) : les cadres de code à leur largeur ne sont pas grisés
   (charte/essais/essai-cadre-occupe.py chiffre ainsi la règle).
   Avec --image DOSSIER (T261) : chaque page de la feuille, les trous surlignés en rouge et numérotés comme les
   alertes (les mêmes mesures que la ligne « blancs : », faites sur le PDF de contrôle ; mesurer-blancs.py --image,
   lancé seul sur un PDF publié, ne voit pas la place pour répondre grisée ni la boîte des dessins : il donne 0 à 5
   points de densité de moins, mesuré le 3/12 sur la feuille 3 des arbres).
9. (T368, enseignant, 15/12 : « Rétablir les liens ») les liens du PDF sont cliquables et publics : avant d'imprimer,
   chaque lien de la page vers le site local (la page est servie en http://127.0.0.1:PORT/) est récrit en adresse
   publique (https://babash.github.io/Babash-NSI-SNT/…), avec une « Attention » si le fichier visé n'est pas dans le
   dépôt ; après, un lien vers la licence est posé sur « CC BY-SA 4.0 » dans le pied de chaque page A4 (le pied posé
   par @page ne peut pas porter de lien : annotation de lien, texte et image inchangés), et un PDF qui garde un lien
   local (localhost, 127.x, file:) est effacé et refusé. Une ligne « liens : » dit combien de liens il porte.
Il dit le nombre de pages (4 au plus pour un TD).
"""
import base64
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from html import escape as echapper

from playwright.sync_api import sync_playwright

REPERE = 'ZQXREPONSE'
_spec = importlib.util.spec_from_file_location('mesurer_blancs', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mesurer-blancs.py'))
blancs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(blancs)
# noms des polices du site tels que pdffonts les écrit
POLICES_DU_SITE = {'AtkinsonHyperlegible-Regular', 'AtkinsonHyperlegible-Bold', 'AtkinsonHyperlegible-Italic',
                   'JetBrainsMono-Regular', 'JetBrainsMono-Bold', 'JetBrainsMono-Italic', 'JetBrainsMono-BoldItalic',
                   'Anton-Regular', 'VT323-Regular', 'TDSymboles'}
# le bandeau : texte entier, rien de recouvert (le QR code, « Nom et prénom », les objectifs), hauteur en mm
BANDEAU_JS = r"""() => {
  const bd = document.querySelector('.td-bandeau'); if (!bd) return { bandeau_h: 0, bandeau_pb: [], bandeau_av: [] };
  const pb = [], av = [], r = e => e.getBoundingClientRect(), mm = px => Math.round(px * 25.4 / 96 * 10) / 10;
  const croise = (a, b) => a.left < b.right - .5 && b.left < a.right - .5 && a.top < b.bottom - .5 && b.top < a.bottom - .5;
  const textes = [...bd.querySelectorAll('.td-sur-titre, h1, .td-accroche')];
  const qr = bd.querySelector('.td-qr'), rb = r(bd);
  textes.forEach(e => {
    const nom = e.className || e.tagName.toLowerCase();
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible') pb.push(nom + ' : texte coupé');
    if (qr && croise(r(e), r(qr))) pb.push(nom + ' : recouvre le QR code');
    if (r(e).bottom > rb.bottom + .5 || r(e).right > rb.right + .5) pb.push(nom + ' : sort du bandeau');
    [...e.children].forEach(c => { if (r(c).right > r(e).right + 1) pb.push(nom + ' : un mot dépasse'); });
    // l'étendue réelle du texte (un mot insécable peut sortir de la boîte de son élément) : T123c
    const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      if (!n.nodeValue.trim()) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      [...rg.getClientRects()].forEach(t => { if (t.width < .5) return;
        if (t.right > rb.right + .5) pb.push(nom + ' : un mot sort du bandeau');
        if (qr && croise(t, r(qr))) pb.push(nom + ' : un mot touche le QR code');
        const mg = bd.querySelector('.td-margouillat');
        const pe = r(n.parentElement.closest('h1, p, .td-sur-titre > *, .td-accroche') || n.parentElement);
        const tb = { left: t.left, right: t.right, top: Math.max(t.top, pe.top), bottom: Math.min(t.bottom, pe.bottom) };
        if (mg && mg.getClientRects().length && croise(tb, r(mg))) av.push(nom + ' : touche le margouillat (charte/reattribuer-bandeaux.py le déplacera)'); });
    }
  });
  document.querySelectorAll('.td-nom, .td-objectifs').forEach(e => { if (e.getClientRects().length && r(e).top < rb.bottom - .5) pb.push((e.className) + ' : recouvert par le bandeau'); });
  return { bandeau_h: mm(rb.height), bandeau_attendu: bd.classList.contains('td-controle') ? 20 : 28, bandeau_pb: [...new Set(pb)], bandeau_av: [...new Set(av)] };
}"""
# mesures faites en média « print », à la largeur d'une page A4 (794 px)
MESURES = r"""() => { const BANDEAU = (BANDEAU_SRC);
  const pt = px => Math.round(px * 72 / 96 * 10) / 10, vus = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const petit = [], coupees = [], deborde = [];
  document.querySelectorAll('.td *').forEach(el => {
    if (!vus(el)) return;
    const direct = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    // dans un SVG, la taille est en unités du dessin : on la multiplie par l'échelle réelle (viewBox, largeur)
    let echelle = 1;
    if (el instanceof SVGElement && el.getScreenCTM) { const m = el.getScreenCTM(); if (m) echelle = Math.hypot(m.a, m.b); }
    // T177 : un texte de figure nomme sa figure (identifiant, titre ou aria-label du SVG, légende) et sa question
    const figure = e => { const svg = e.closest('svg'); if (!svg) return '';
      const fig = svg.closest('figure'), q = svg.closest('.td-q'), t = svg.querySelector(':scope > title');
      const nom = svg.id || (fig && fig.id) || (t && t.textContent.trim()) || svg.getAttribute('aria-label') || (fig && fig.querySelector('figcaption') ? fig.querySelector('figcaption').textContent.trim() : '');
      return ' — dans la figure « ' + (nom || 'sans titre').slice(0, 60) + ' »' + (q ? ' (' + q.id + ')' : '') + ' : agrandir la figure ou son texte'; };
    if (direct) { const t = parseFloat(getComputedStyle(el).fontSize) * echelle; if (t < 13.3) petit.push((el.className.baseVal !== undefined ? el.tagName : el.className) + ' ' + el.textContent.trim().slice(0, 20) + ' (' + pt(t) + ' pt)' + figure(el)); }
    const r = el.getBoundingClientRect();
    if (r.width && (r.right > 794.5 || r.left < -0.5)) deborde.push(el.tagName + '.' + el.className);
  });
  // seul le code doit tenir sur sa ligne ; une console ou un message d'erreur passe à la ligne
  document.querySelectorAll('.td pre.td-code .td-l').forEach(l => {
    if (!vus(l)) return;
    const h = parseFloat(getComputedStyle(l).lineHeight) || 20;
    if (l.getBoundingClientRect().height > h * 1.5) coupees.push(l.textContent.replace(/^[0-9]+/, '').trim().slice(0, 40));
  });
  // T207 : un message d'erreur dont une ligne se coupe sur papier (« in / <module> ») : signalé, sans bloquer
  const tracesCoupees = [];
  document.querySelectorAll('.td pre.td-erreur').forEach(pr => {
    if (!vus(pr)) return;
    const h = parseFloat(getComputedStyle(pr).lineHeight) || 16, q = pr.closest('.td-q');
    pr.querySelectorAll(':scope > .td-l').forEach(l => { if (l.getBoundingClientRect().height > h * 1.5)
      tracesCoupees.push((q ? q.id : '?') + ' : « ' + l.textContent.trim().slice(0, 40) + ' »'); });
  });
  // tout ce que l'élève remplit : un trait d'au moins 0,5 pt (0,67 px) et de contraste 7:1 au moins sur le papier blanc
  const lum = c => { const v = (c.match(/[\d.]+/g) || [255, 255, 255]).slice(0, 3).map(x => { x = x / 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; });
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const opaque = c => !/rgba\([^)]*,\s*0(\.0+)?\)/.test(c) && c !== 'transparent';
  const rapport = c => 1.05 / (lum(c) + .05);
  const saisies = [], faibles = [];
  document.querySelectorAll('.td input:not([type=hidden]), .td textarea:not(.td-ed-texte), .td-editeur, .td-nom span, .td td.td-vide').forEach(el => {
    if (!vus(el) && !el.classList.contains('td-editeur')) return;
    if (!el.getClientRects().length) return;
    const cs = getComputedStyle(el), traits = [];
    for (const cote of ['Top', 'Right', 'Bottom', 'Left']) {
      const w = parseFloat(cs['border' + cote + 'Width']), st = cs['border' + cote + 'Style'], c = cs['border' + cote + 'Color'];
      if (w > 0 && st !== 'none' && st !== 'hidden' && opaque(c)) traits.push({ w, st, c });
    }
    // lignes d'écriture dessinées en fond (dégradé répété) : leur couleur et leur épaisseur
    const fond = cs.backgroundImage;
    if (fond && fond.includes('gradient')) {
      const cols = (fond.match(/rgba?\([^)]*\)/g) || []).filter(opaque);
      cols.forEach(c => traits.push({ w: 1.2, st: 'solid', c }));
    }
    const nom = (el.className || el.type || el.tagName) + '';
    saisies.push(nom);
    const bons = traits.filter(t => t.w >= 0.66 && t.st !== 'dotted' && rapport(t.c) >= 7);
    const mauvais = traits.filter(t => !(t.w >= 0.66 && t.st !== 'dotted' && rapport(t.c) >= 7));
    if (!bons.length || mauvais.length) faibles.push(nom + ' : ' + (traits.map(t => t.w.toFixed(2) + 'px ' + t.st + ' ' + t.c + ' (' + rapport(t.c).toFixed(1) + ':1)').join(' / ') || 'aucun trait'));
  });
  return { petit, coupees, deborde, tracesCoupees, saisies: saisies.length, faibles, bandeau: !!document.querySelector('.td-bandeau'), pied: !!document.querySelector('.td-pied .td-ia'), ...BANDEAU() };
}"""


def encre_sous_le_haut(pdf, k):
    """Une page sans texte peut porter des lignes à remplir : y a-t-il de l'encre plus bas que 25 mm sous le haut
    de la page, au-dessus du pied de la page A4 (12 mm) ? (image en niveaux de gris, 30 points par pouce)"""
    img = subprocess.run(['pdftoppm', '-r', '30', '-gray', '-f', str(k), '-l', str(k), pdf], capture_output=True).stdout
    entete, _, donnees = img.partition(b'\n255\n')
    larg, haut = (int(x) for x in entete.split()[1:3])
    mm = 30 / 25.4
    for y in range(int(25 * mm), haut - int(13 * mm)):
        if min(donnees[y * larg:(y + 1) * larg]) < 160:
            return True
    return False


# T368 (enseignant, 15/12 : « Rétablir les liens ») : les liens du PDF sont cliquables et visent l'adresse PUBLIQUE.
# La page est servie en local (http://127.0.0.1:PORT/ ou http://localhost:PORT/, à la racine du dépôt) : un lien relatif
# y deviendrait une adresse locale dans le PDF (8 liens corrigés à la main par le Gardien le 14/12). imprimer-td.py
# récrit donc chaque lien vers le site local en adresse publique avant d'imprimer, et refuse un PDF qui garde un lien local.
AUTEUR = 'Babash - NSI Tani Malandi'
PUBLIC = 'https://babash.github.io/Babash-NSI-SNT/'
LICENCE = 'https://creativecommons.org/licenses/by-sa/4.0/deed.fr'
LOCAL = re.compile(r'^(?:https?://(?:localhost|127\.\d+\.\d+\.\d+|0\.0\.0\.0|\[::1\])(?::\d+)?(?:/|$)|file:)', re.I)
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIENS_PUBLICS_JS = r"""base => { const out = [];
  document.querySelectorAll('a[href]').forEach(a => {
    const brut = a.getAttribute('href'); if (!brut || brut.startsWith('#')) return;   // lien dans la page : laissé tel quel
    let u; try { u = new URL(a.href); } catch (e) { return; }
    if (u.origin !== location.origin) return;
    const pub = base + u.pathname.replace(/^\/+/, '') + u.search + u.hash;
    a.setAttribute('href', pub); out.push({ avant: brut, apres: pub, chemin: decodeURIComponent(u.pathname.replace(/^\/+/, '')) });
  });
  const lic = document.querySelector('.td-pied a[href*="creativecommons.org"]');
  return { liens: out, licence: lic ? lic.href : null }; }"""


def liens_publics(p):
    """Récrit en adresse publique les liens de la page vers le site local ; renvoie (liens récrits, adresse de la
    licence du pied) et dit chaque lien récrit dont le fichier visé n'est pas dans le dépôt."""
    r = p.evaluate(LIENS_PUBLICS_JS, PUBLIC)
    for x in r['liens']:
        chemin = x['chemin'].split('#')[0]
        if chemin.endswith('/') or not chemin:
            chemin += 'index.html'
        if not os.path.exists(os.path.join(RACINE, chemin)):
            print(f"  Attention : lien vers un fichier absent du dépôt : {x['avant']} -> {x['apres']}")
    return r['liens'], r['licence'] or LICENCE


def lier_licence(pdf, adresse=LICENCE):
    """Le pied de chaque page A4 (« … · CC BY-SA 4.0 · … », posé par @page : ni lien ni balise possibles) : un lien vers
    la licence est posé sur « CC BY-SA 4.0 » (annotation de lien du PDF, le texte et l'image ne changent pas).
    Renvoie le nombre de pages liées."""
    import pikepdf
    x = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    pages, mots = [], None
    for ligne in x.splitlines():
        m = re.search(r'<page width="([\d.]+)" height="([\d.]+)"', ligne)
        if m:
            mots = []; pages.append((float(m.group(2)), mots)); continue
        m = re.search(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', ligne)
        if m and mots is not None:
            mots.append((float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)))
    rects = {}
    for k, (h, ms) in enumerate(pages):
        for i in range(len(ms) - 2):
            if [w[4] for w in ms[i:i + 3]] == ['CC', 'BY-SA', '4.0'] and ms[i][1] > h - 45:
                a, c = ms[i], ms[i + 2]
                rects[k] = [a[0] - 1, h - max(a[3], c[3]) - 1, c[2] + 1, h - min(a[1], c[1]) + 1]
    if not rects:
        return 0
    with pikepdf.open(pdf, allow_overwriting_input=True) as d:
        for k, r in rects.items():
            page = d.pages[k].obj
            annots = page.get('/Annots')
            if annots is None:
                annots = pikepdf.Array(); page['/Annots'] = annots
            annots.append(d.make_indirect(pikepdf.Dictionary(
                Type=pikepdf.Name.Annot, Subtype=pikepdf.Name.Link, Rect=pikepdf.Array(r), Border=pikepdf.Array([0, 0, 0]),
                A=pikepdf.Dictionary(S=pikepdf.Name.URI, URI=pikepdf.String(adresse)))))
        d.save(pdf)
    return len(rects)


def liens_du_pdf(pdf):
    """Les adresses des liens du PDF (pdfinfo -url)."""
    x = subprocess.run(['pdfinfo', '-url', pdf], capture_output=True, text=True).stdout.splitlines()[1:]
    return [l.split(None, 2)[2].strip() for l in x if len(l.split(None, 2)) == 3]


def finir_liens(pdf, licence=LICENCE):
    """Après l'impression : le lien de la licence posé dans le pied de chaque page, puis aucun lien local. Un PDF qui
    garde un lien local est effacé (il n'est jamais rendu) ; renvoie la liste des erreurs."""
    n = lier_licence(pdf, licence)
    liens = liens_du_pdf(pdf)
    locaux = sorted({u for u in liens if LOCAL.match(u)})
    if locaux:
        os.remove(pdf)
        return [f'lien local dans le PDF ({len(locaux)}) : ' + ', '.join(locaux[:3]) + ' : PDF effacé (adresse publique attendue)']
    print(f'  liens : {len(liens)} lien(s) cliquable(s) dans le PDF, tous publics ; licence liée dans le pied de {n} page(s)')
    return []


def normal(t):
    return ' '.join(t.split())


def reunir(urls):
    """Une seule page HTML pour plusieurs feuilles : la première, puis le <main> des suivantes (classe td-suite)."""
    textes = [urllib.request.urlopen(u).read().decode('utf-8') for u in urls]
    mains = []
    for u, t in zip(urls[1:], textes[1:]):
        m = re.search(r'<main\b[^>]*>.*?</main>', t, re.S)
        if not m:
            sys.exit(f'{u} : pas de <main>')
        mains.append(m.group(0))
    def classe(main, ajout):
        return re.sub(r'<main\b([^>]*)class="([^"]*)"', lambda x: f'<main{x.group(1)}class="{x.group(2)} {ajout}"', main, count=1)
    premier = textes[0]
    pm = re.search(r'<main\b[^>]*>', premier)
    premier = premier[:pm.start()] + classe(pm.group(0), 'td-suite-avant') + premier[pm.end():]
    suites = [classe(x, 'td-suite' + (' td-suite-avant' if i < len(mains) - 1 else '')) for i, x in enumerate(mains)]
    fin = premier.rindex('</body>')
    return premier[:fin] + '\n'.join(suites) + '\n' + premier[fin:]


def corriger_compact(b, urls, sortie):
    """Le corrigé compact (T177, défaut de --corrige) : toutes les feuilles dans une seule page (comme le PDF réuni),
    remplacées chacune par la liste serrée de ses réponses et explications ; les blancs mesurés, un nombre pair de
    pages visé."""
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    if len(urls) > 1:
        html = reunir(urls)
        ctx.route(urls[0], lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
    p = ctx.new_page()
    p.goto(urls[0])
    p.wait_for_selector('.td-barre')
    p.evaluate('document.fonts.ready')
    n = p.evaluate("typeof window.tdCorrige === 'function' ? window.tdCorrige({ compact: true }) : -1")
    if n < 0:
        ctx.close()
        print('  - le moteur n\'a pas de mode corrigé (td-en-ligne.js trop ancien ?)')
        return ['pas de mode corrigé']
    n = p.evaluate("document.querySelectorAll('.td-cc-q').length")
    _, licence = liens_publics(p)
    p.emulate_media(media='print')
    p.pdf(path=sortie, format='A4', print_background=True, prefer_css_page_size=True)
    ctx.close()
    err = finir_liens(sortie, licence)
    if err:
        print('  -', err[0])
        return err
    m = blancs.mesurer(sortie)
    print(f'{sortie} : corrigé compact de {len(urls)} feuille(s), {n} question(s) imprimée(s) corrigée(s), {len(m)} page(s) A4')
    print('  blancs : ' + blancs.resume(m))
    # la dernière page d'un corrigé peut rester en partie vide (enseignant, 1/12) : son bas n'est pas signalé
    if m:
        m[-1] = dict(m[-1], bas=0)
    alertes = blancs.alertes(m)
    if len(m) % 2 and len(m) > 1:
        alertes.append(f'{len(m)} pages : un corrigé fait un nombre pair de pages (recto verso)')
    for a in alertes:
        print('  Attention : corrigé, blanc, ' + a)
    return []


def corriger(b, urls, sortie):
    """Le corrigé sur la feuille (--corrige-feuille, T177) : chaque feuille remplie par window.tdCorrige(), imprimée,
    puis mises bout à bout."""
    erreurs, morceaux = [], []
    dossier_tmp = tempfile.mkdtemp(prefix='corrige-td-', dir=os.path.dirname(os.path.abspath(sortie)))
    try:
        for k, u in enumerate(urls):
            ctx = b.new_context(viewport={'width': 1440, 'height': 900})
            p = ctx.new_page()
            p.goto(u)
            p.wait_for_selector('.td-barre')
            p.evaluate('document.fonts.ready')
            n = p.evaluate("typeof window.tdCorrige === 'function' ? window.tdCorrige() : -1")
            if n < 0:
                erreurs.append(f'{u} : le moteur n\'a pas de mode corrigé (td-en-ligne.js trop ancien ?)')
                ctx.close()
                continue
            _, licence = liens_publics(p)
            p.emulate_media(media='print')
            f = os.path.join(dossier_tmp, f'feuille-{k + 1}.pdf')
            p.pdf(path=f, format='A4', print_background=True, prefer_css_page_size=True)
            morceaux.append(f)
            print(f'feuille {k + 1} : {u} : {n} question(s) corrigée(s)')
            ctx.close()
        if morceaux:
            if len(morceaux) == 1:
                os.replace(morceaux[0], sortie)
            else:
                subprocess.run(['pdfunite'] + morceaux + [sortie], check=True)
            erreurs += finir_liens(sortie, licence)
            if not os.path.exists(sortie):
                morceaux = []
        if morceaux:
            m = blancs.mesurer(sortie)
            print(f'{sortie} : corrigé, {len(m)} page(s) A4')
            print('  blancs : ' + blancs.resume(m))
            if m:
                m[-1] = dict(m[-1], bas=0)      # la dernière page d'un corrigé peut rester en partie vide (1/12)
            for a in blancs.alertes(m):
                print('  Attention : corrigé, blanc, ' + a)
    finally:
        for f in os.listdir(dossier_tmp):
            os.remove(os.path.join(dossier_tmp, f))
        os.rmdir(dossier_tmp)
    for e in erreurs:
        print('  -', e)
    return erreurs


# T483 : les polices d'une page faite sans le moteur. Sans cela, « Roboto, …, sans-serif » donnait Roboto sur une machine
# qui l'a et Inter sur une autre : deux PDF différents. Refaire les fichiers : charte/polices-documents.py.
POLICES_DOCUMENT = {
    'sans-serif': (('inter-400-normal', 400, 'normal'), ('inter-400-italic', 400, 'italic'), ('inter-500-normal', 500, 'normal'),
                   ('inter-600-normal', 600, 'normal'), ('inter-700-normal', 700, 'normal'), ('inter-700-italic', 700, 'italic')),
    'monospace': (('dejavu-sans-mono-400-normal', 400, 'normal'), ('dejavu-sans-mono-700-normal', 700, 'normal'))}
# Chaque pile de polices du texte : sa première famille est servie par la police hébergée de son genre. Une famille
# nommée reçoit un @font-face (il passe devant la police installée, dans les ::before aussi) ; une pile qui commence par
# le mot générique lui-même ne le peut pas : la famille est alors écrite sur l'élément, à la même taille.
POLICES_JS = r"""async fichiers => {
  const deLaPage = new Set([...document.fonts].map(f => f.family.replace(/^["']|["']$/g, '').toLowerCase()));
  const choix = new Map(), refus = new Set(), css = [];
  const face = (nom, genre) => fichiers[genre].forEach(([src, graisse, style]) => css.push(
    `@font-face { font-family: ${JSON.stringify(nom)}; font-weight: ${graisse}; font-style: ${style}; src: url(${src}) format('woff2'); }`));
  const traiter = (pile, el) => {
    const noms = (pile.match(/"[^"]*"|[^,]+/g) || []).map(x => x.trim().replace(/^["']|["']$/g, '')).filter(Boolean);
    const premier = noms[0], genre = noms[noms.length - 1];
    if (deLaPage.has(premier.toLowerCase())) return;
    if (!fichiers[genre]) { refus.add(pile); return; }
    if (premier === genre) { if (el) { const t = getComputedStyle(el).fontSize;
      el.style.setProperty('font-family', '"Document ' + genre + '"', 'important'); el.style.setProperty('font-size', t, 'important'); } return; }
    if (!choix.has(premier)) choix.set(premier, genre); else if (choix.get(premier) !== genre) refus.add(pile);
  };
  const aLire = [];
  document.querySelectorAll('body, body *').forEach(e => {
    if (!e.getClientRects().length) return;
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim())) aLire.push([getComputedStyle(e).fontFamily, e]);
    for (const p of ['::before', '::after', '::marker']) { const c = getComputedStyle(e, p);
      if (p === '::marker' ? getComputedStyle(e).display === 'list-item' : !['none', 'normal', '""'].includes(c.content)) aLire.push([c.fontFamily, null]); }
  });
  aLire.forEach(([pile, el]) => traiter(pile, el));
  Object.keys(fichiers).forEach(g => face('Document ' + g, g));
  choix.forEach((genre, nom) => face(nom, genre));
  const st = document.createElement('style'); st.textContent = css.join('\n'); document.head.appendChild(st);
  document.body.getBoundingClientRect(); await document.fonts.ready;
  // local() : une police prise sur la machine, sous le nom d'une police de la page
  const locales = [...document.styleSheets].flatMap(s => { try { return [...s.cssRules]; } catch (e) { return []; } })
    .filter(r => r instanceof CSSFontFaceRule && /local\(/i.test(r.style.getPropertyValue('src'))).map(r => r.style.getPropertyValue('font-family'));
  return { locales, choix: Object.fromEntries(choix), refus: [...refus], echecs: [...document.fonts].filter(f => f.status === 'error').map(f => f.family) };
}"""


def polices_du_document(p):
    """Donne à la page les polices hébergées, puis demande à Chromium la police qui dessine vraiment chaque texte.
    Renvoie (noms des polices, erreurs)."""
    def donnee(nom):
        with open(os.path.join(RACINE, 'assets', 'fonts', nom + '.woff2'), 'rb') as f:
            return 'data:font/woff2;base64,' + base64.b64encode(f.read()).decode()
    r = p.evaluate(POLICES_JS, {g: [[donnee(n), w, s] for n, w, s in fs] for g, fs in POLICES_DOCUMENT.items()})
    erreurs = [f'police « {x} » : aucune police hébergée ne lui répond (il faut une pile qui finit par sans-serif ou monospace, la même '
               'première famille toujours du même genre, ou un @font-face de la page vers assets/fonts/)' for x in r['refus']]
    erreurs += [f'police « {x} » : le fichier ne se charge pas' for x in r['echecs']]
    erreurs += [f'police {x} : @font-face avec local(), la police de la machine (il faut url(), vers le site)' for x in r['locales']]
    cdp = p.context.new_cdp_session(p)
    cdp.send('DOM.enable')
    cdp.send('CSS.enable')
    cdp.send('DOM.getDocument', {'depth': -1})
    du_site, machine = set(), {}
    p.evaluate("document.querySelectorAll('body, body *').forEach(e => e.setAttribute('data-police-lue', ''))")
    racine = cdp.send('DOM.getDocument')['root']['nodeId']
    for n in cdp.send('DOM.querySelectorAll', {'nodeId': racine, 'selector': '[data-police-lue]'})['nodeIds']:
        for f in cdp.send('CSS.getPlatformFontsForNode', {'nodeId': n})['fonts']:
            if f['isCustomFont']:
                du_site.add(f.get('postScriptName') or f['familyName'])
            else:
                machine[f['familyName']] = n      # le dernier : l'élément le plus profond
    for nom, n in machine.items():
        texte = ' '.join(re.sub(r'<[^>]*>', ' ', cdp.send('DOM.getOuterHTML', {'nodeId': n})['outerHTML']).split())[:50]
        if not r['refus']:
            erreurs.append(f'police de la machine : {nom}, vers « {texte} » (un caractère absent des polices hébergées ?)')
    p.evaluate("document.querySelectorAll('[data-police-lue]').forEach(e => e.removeAttribute('data-police-lue'))")
    cdp.detach()
    return sorted(du_site), erreurs


def poser_informations(pdf, auteur, licence):
    """L'auteur et la licence dans les informations du PDF (Author, Subject). Rien d'autre ne change."""
    import pikepdf
    with pikepdf.open(pdf, allow_overwriting_input=True) as d:
        if auteur:
            d.docinfo['/Author'] = auteur
        if licence:
            d.docinfo['/Subject'] = 'Licence ' + licence
        d.save(pdf)


# T489 : le crédit tel que la page l'écrit, coauteurs et coautrices compris. Le bloc qui porte le nom du site est coupé
# aux « · », aux retours à la ligne et aux blocs ; un morceau qui ajoute un autre nom (« X et Y », « X, Y ») l'emporte.
CREDIT_JS = r"""nom => {
  const metas = [...document.querySelectorAll('meta[name="author" i]')].map(m => m.content.trim()).filter(Boolean);
  const licence = document.querySelector('a[href*="creativecommons.org/licenses/by-sa/4.0"]') ? 'CC BY-SA 4.0' : '';
  const enLigne = e => /^(inline|contents)/.test(getComputedStyle(e).display);
  const lire = n => n.nodeType === 3 ? n.nodeValue : n.nodeType !== 1 || /^(script|style|template|noscript)$/i.test(n.tagName) ? ''
    : n.tagName === 'BR' ? '\u00b7' : (t => enLigne(n) ? t : '\u00b7' + t + '\u00b7')([...n.childNodes].map(lire).join(''));
  const morceaux = [...new Set(lire(document.body).split(/[\u00b7|]/).map(x => x.replace(/\s+/g, ' ').trim()).filter(x => x.includes(nom)))];
  const propre = x => x.replace(/^.*?\b(?:par|auteure?s?|autrices?)\s*:?\s+(?=\p{Lu})/iu, '').replace(/\s*[,;(]?\s*(?:sous )?(?:licence\b|CC[ -]BY).*$/i, '').replace(/[\s.,;]+$/, '');
  const N = "\\p{Lu}[\\p{L}'\u2019-]*(?: (?:-|d[eu]|\\p{Lu}[\\p{L}'\u2019-]*))*(?: \\([^()]*\\))?";
  const credit = new RegExp('^' + N + '(?:(?: et |, | ?; | & )' + N + ')*$', 'u');
  const lus = morceaux.map(propre), entiers = lus.filter(x => x !== nom && credit.test(x)).sort((a, b) => b.length - a.length);
  return { auteur: metas.join(', ') || entiers[0] || (morceaux.length ? nom : ''), licence,
    autres: [...new Set(lus.filter(x => x !== nom && x !== (metas.join(', ') || entiers[0]) && /\bet \p{Lu}|[,;&] ?\p{Lu}/u.test(x)))] };
}"""


def config_polices(masquees, dossier):
    """Le réglage de polices de Chromium, sans les polices de la machine qui portent le nom d'une police de la page :
    sinon, « Inter-Regular » dans le PDF pourrait être celle de la machine, dessinée dans une image SVG."""
    base = os.environ.get('FONTCONFIG_FILE') or '/etc/fonts/fonts.conf'
    x = os.path.join(dossier, 'polices.conf')
    with open(x, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                f'<include ignore_missing="yes">{echapper(base)}</include><selectfont><rejectfont>'
                + ''.join(f'<pattern><patelt name="postscriptname"><string>{echapper(n)}</string></patelt></pattern>' for n in masquees)
                + '</rejectfont></selectfont></fontconfig>')
    return dict(os.environ, FONTCONFIG_FILE=x)


def polices_du_pdf(pdf):
    """Le nom de toutes les polices du PDF, où qu'elles servent (page, image SVG, iframe, masque de transparence)."""
    import pikepdf
    noms = set()
    with pikepdf.open(pdf) as d:
        for o in d.objects:
            if isinstance(o, pikepdf.Dictionary) and o.get('/Type') == '/Font':
                desc = o.get('/FontDescriptor')
                nom = o.get('/BaseFont') or (desc.get('/FontName') if desc is not None else None)
                noms.add(str(nom).lstrip('/').split('+')[-1] if nom is not None else 'police sans nom')
    return noms


def imprimer_document(pw, url, sortie):
    """T459 : une page faite sans le moteur des TD (un cours, une fiche : ordonnancement.html), imprimée comme le fait
    Chromium (média print, A4, taille de page de la feuille de style). Ses liens relatifs, résolus sur le serveur local,
    deviendraient http://127.0.0.1:PORT/… dans le PDF (Bibliothécaire T398 : ordonnancement.pdf, page 4, corrigé à la
    main) : ils sont récrits en adresse publique avant l'impression (N1 : dans un PDF, tout lien est une adresse
    complète), et un PDF qui garde un lien local est refusé. T483 : ses polices sont celles du site, jamais celles de la
    machine ; son auteur (<meta name="author">, sinon le crédit qui porte « Babash - NSI Tani Malandi ») et sa licence
    (le lien vers CC BY-SA 4.0 de la page) vont dans les informations du PDF. T489 : deux passages. Le premier lit les
    polices de la page ; le second imprime, les polices de la machine de même nom masquées, puis toute police du PDF qui
    n'est pas dans cette liste fait refuser. Le PDF est fait à part et n'arrive à sa place qu'accepté : un refus laisse
    intact le PDF qui s'y trouvait. Aucune autre vérification : ce n'est pas une feuille de TD. Renvoie les erreurs."""
    with tempfile.TemporaryDirectory() as dossier:
        fait = os.path.join(dossier, 'document.pdf')
        polices, erreurs, _ = passage_document(pw, url, None, config_polices((), dossier))
        if not erreurs:
            polices, erreurs, page = passage_document(pw, url, fait, config_polices(polices, dossier))
        if erreurs:
            return [e + ' : PDF non écrit' for e in erreurs]
        etrangeres = sorted(polices_du_pdf(fait) - set(polices))
        if etrangeres:
            return [f"police dans le PDF que la page ne charge pas : {', '.join(etrangeres)} (le texte d'une image SVG, d'un "
                    "iframe ou d'une zone de saisie ? mettre le <svg> dans la page ou son texte en tracés ; donner sa police à la zone) : PDF non écrit"]
        adresses = liens_du_pdf(fait)
        locaux = sorted({u for u in adresses if LOCAL.match(u)})
        if locaux:
            return [f'lien local dans le PDF ({len(locaux)}) : ' + ', '.join(locaux[:3]) + ' : PDF non écrit (adresse publique attendue)']
        auteur, licence = page['auteur'], page['licence']
        poser_informations(fait, auteur, licence)
        shutil.copyfile(fait, sortie)
    for x in page['liens']:
        print(f"  lien récrit : {x['avant']} -> {x['apres']}")
    print('  polices : ' + ', '.join(polices) + ' (chargées par la page ou hébergées ; aucune autre dans le PDF)')
    print(f"  informations du PDF : auteur « {auteur or 'aucun'} », licence « {licence or 'aucune'} »")
    if not auteur or not licence:
        print("  Attention : la page n'écrit pas " + ' ni '.join(x for x, v in (('son auteur', auteur), ('sa licence', licence)) if not v)
              + ' : rien n\'est posé à sa place dans le PDF')
    for x in page['autres']:
        print(f'  Attention : la page écrit aussi « {x[:120]} », qui n\'est pas posé : relire l\'auteur du PDF')
    pages = int(next(l for l in subprocess.run(['pdfinfo', sortie], capture_output=True, text=True).stdout.splitlines()
                     if l.startswith('Pages:')).split()[1])
    print(f'{sortie} : {pages} page(s) A4 ; liens : {len(adresses)} lien(s) cliquable(s), tous publics '
          f'({len(page["liens"])} lien(s) de la page récrit(s) en adresse publique)')
    return []


def passage_document(pw, url, pdf, env):
    """Un passage de la page dans Chromium : (ses polices, les erreurs, ce qu'elle écrit). Imprime si un PDF est donné."""
    b = pw.chromium.launch(env=env)
    try:
        p = b.new_page(viewport={'width': 1440, 'height': 900})
        externes = set()
        p.on('request', lambda r: externes.add(r.url) if r.resource_type in ('font', 'stylesheet')
             and not r.url.startswith('data:') and not LOCAL.match(r.url) else None)
        p.goto(url, wait_until='load')
        p.evaluate('document.fonts.ready')
        liens, _ = liens_publics(p)
        p.emulate_media(media='print')
        page = dict(p.evaluate(CREDIT_JS, AUTEUR), liens=liens)
        polices, erreurs = polices_du_document(p)
        erreurs += [f'police ou style chargé hors du site : {u}' for u in sorted(externes)]
        if pdf and not erreurs:
            p.pdf(path=pdf, format='A4', print_background=True, prefer_css_page_size=True)
        return polices, erreurs, page
    finally:
        b.close()


def main():
    if '--document' in sys.argv:
        args = [a for a in sys.argv[1:] if not a.startswith('--')]
        if len(args) != 2 or not args[-1].endswith('.pdf'):
            sys.exit(__doc__)
        with sync_playwright() as pw:
            err = imprimer_document(pw, args[0], args[1])
        for e in err:
            print('  -', e)
        sys.exit(1 if err else 0)
    if '--corrige' in sys.argv or '--corrige-feuille' in sys.argv:
        args = [a for a in sys.argv[1:] if not a.startswith('--')]
        if len(args) < 2 or not args[-1].endswith('.pdf'):
            sys.exit(__doc__)
        # garde-fou (Gardien T181, S5) : un corrigé n'écrase jamais une feuille vierge
        if not os.path.basename(args[-1]).endswith('-corrige.pdf'):
            sys.exit(f'--corrige : le nom du PDF doit finir par « -corrige.pdf » (reçu : {os.path.basename(args[-1])}) ; '
                     'une feuille vierge ne peut pas être écrasée par un corrigé.')
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            err = corriger(b, args[:-1], args[-1]) if '--corrige-feuille' in sys.argv else corriger_compact(b, args[:-1], args[-1])
            b.close()
        sys.exit(1 if err else 0)
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dossier = sys.argv[sys.argv.index('--polices') + 1] if '--polices' in sys.argv else None
    if dossier in args:
        args.remove(dossier)
    global IMAGE
    if '--image' in sys.argv:
        IMAGE = sys.argv[sys.argv.index('--image') + 1]
        if IMAGE in args:
            args.remove(IMAGE)
    if len(args) < 2 or not args[-1].endswith('.pdf'):
        sys.exit(__doc__)
    urls, sortie = args[:-1], args[-1]
    total = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        if len(urls) == 1:
            erreurs, pages, maxi = controler(b, urls[0], sortie)
            if pages > maxi:
                erreurs.append(f'{pages} pages : cette feuille tient sur {maxi} pages au plus (data-pages-max)')
                print('  -', erreurs[-1])
            total = erreurs
        else:
            dossier_tmp = tempfile.mkdtemp(prefix='imprimer-td-', dir=os.path.dirname(os.path.abspath(sortie)))
            for k, u in enumerate(urls):
                print(f'feuille {k + 1} : {u}')
                erreurs, pages, maxi = controler(b, u, os.path.join(dossier_tmp, f'feuille-{k + 1}.pdf'), analyser=False)
                if pages > maxi:
                    erreurs.append(f'feuille {k + 1} : {pages} pages, {maxi} au plus (data-pages-max)')
                    print('  -', erreurs[-1])
                total += erreurs
            for f in os.listdir(dossier_tmp):
                os.remove(os.path.join(dossier_tmp, f))
            os.rmdir(dossier_tmp)
            print(f'PDF réuni, d\'un seul tenant : {sortie}')
            erreurs, pages, maxi = controler(b, urls[0], sortie, html=reunir(urls))
            total += erreurs
        b.close()
    print('PDF vierge : ' + ('oui' if not total else f'NON ({len(total)} problème(s), voir les lignes « - » ci-dessus)'))
    sys.exit(1 if total else 0)

# T123e : les réponses à l'étroit sur papier. Pour chaque « courte » et chaque « libre » à data-lignes="1" imprimées :
# la place pour écrire (case d'un tableau de questions, moins l'étiquette si elle est sur la ligne ; rangée ; ligne
# pleine) et la réponse modèle (la première réponse permise, T261 ; pour une « libre », sa jumelle d'écran ou sa
# correction), à 2,5 mm par caractère écrit à la main. Le moteur règle les tableaux et les rangées ; une ligne
# pleine trop courte se règle dans la page (data-lignes="2" sur une « libre »).
ETROIT = r"""async () => {
  const doc = new DOMParser().parseFromString(await (await fetch(location.href)).text(), 'text/html');
  const mm = px => Math.round(px * 25.4 / 96 * 10) / 10, norm = s => (s || '').replace(/\s+/g, ' ').trim();
  const vis = e => !!(e && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
  const longue = s => (s || '').split('|')[0].trim();      // la première réponse permise (T261)
  function modele(so) {
    if (!so) return '';
    if (so.dataset.type === 'courte') return longue(so.dataset.reponse);
    let p = so.previousElementSibling;
    while (p && !p.matches('.td-q[data-support="ecran"]')) { if (p.matches('.td-q')) { p = null; break; } p = p.previousElementSibling; }
    if (p) {
      if (p.dataset.type === 'courte') return longue(p.dataset.reponse);
      const j = [...p.querySelectorAll('.td-options > li[data-juste]')];
      if (j.length) return j.map(x => norm(x.textContent)).join(' ; ');
      if (p.querySelector('.td-correction')) return norm(p.querySelector('.td-correction').textContent);
    }
    const c = so.querySelector('.td-correction, .td-attendu'); return c ? norm(c.textContent) : '';
  }
  const out = [], membres = new Set();
  document.querySelectorAll('table.td-groupe').forEach(tab => {
    const qs = []; let n = tab.closest('.td-groupe-boite').nextElementSibling;
    while (n) { if (n.matches('.td-q.td-groupe-membre')) qs.push(n); else if (n.matches('.td-q[data-support="ecran"], script, template') || (!vis(n) && !n.matches('.td-q'))) { } else break; n = n.nextElementSibling; }
    const cases = [...tab.querySelectorAll('tbody td.td-groupe-r')];
    const nums = [...tab.querySelectorAll('tbody th.td-groupe-n .td-q-num')].map(e => +norm(e.textContent));
    const ordre = nums.map((x, i) => [x, i]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
    qs.forEach((s, k) => {
      membres.add(s); const r = cases[ordre[k]]; if (!r) return;
      const cs = getComputedStyle(r), rb = r.getBoundingClientRect();
      let place = rb.width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - parseFloat(cs.borderLeftWidth) - parseFloat(cs.borderRightWidth);
      const et = r.querySelector('.td-groupe-etiq');
      if (et) { const rg = document.createRange(); rg.selectNodeContents(et); const rs = [...rg.getClientRects()], der = rs[rs.length - 1];
        const l = r.querySelector('.td-groupe-ligne'), bas = l ? l.getBoundingClientRect().bottom : rb.bottom - parseFloat(cs.paddingBottom);
        if (bas - der.bottom < 6 * 96 / 25.4 - 0.5) place -= der.width + 96 / 25.4; }
      // une case sur deux lignes d'écriture (T177) : la place est celle des deux lignes, l'étiquette étant au-dessus
      if (r.dataset.lignesPapier === '2') place = (rb.width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)) * 2;
      out.push({ id: s.id, num: nums[ordre[k]], ou: r.dataset.lignesPapier === '2' ? 'tableau, 2 lignes' : 'tableau', place: mm(place), modele: modele(doc.getElementById(s.id)) });
    });
  });
  document.querySelectorAll('.td-q[data-type="courte"], .td-q[data-type="libre"][data-lignes="1"]').forEach(s => {
    if (membres.has(s) || !vis(s)) return;
    const ch = s.querySelector(s.dataset.type === 'courte' ? 'input.td-champ' : 'textarea.td-libre'); if (!vis(ch)) return;
    const t = s.querySelector('.td-num-papier') || s.querySelector('.td-q-num');
    // une « courte » à plusieurs lignes d'écriture (T140) : la place est la longueur de toutes ses lignes
    const nl = +(ch.dataset.lignesPapier || 1);
    out.push({ id: s.id, num: norm(t ? t.textContent : ''), ou: s.closest('.td-grille-reponses') ? 'case de grille' : s.classList.contains('td-courte-ligne') ? 'rangée' : (nl > 1 ? nl + ' lignes' : 'ligne pleine'), place: mm(ch.getBoundingClientRect().width * nl), modele: modele(doc.getElementById(s.id)) });
  });
  // T265 : chaque case d'un code à trous (la place : la largeur de la case imprimée ; la réponse modèle : la première
  // réponse permise de la case)
  document.querySelectorAll('[data-td]').forEach(m => (m.tdFeuille ? m.tdFeuille.questions : []).forEach(q => (q.trous || []).forEach((t, i) => {
    if (!vis(t.input) || q.support === 'ecran') return;
    const cs = getComputedStyle(t.input);
    out.push({ id: q.id, num: String(q.numPapier || q.rang), ou: 'case ' + (i + 1) + ' du code à trous',
      place: mm(t.input.getBoundingClientRect().width - parseFloat(cs.borderLeftWidth) - parseFloat(cs.borderRightWidth)), modele: (t.rep[0] || '').trim() });
  })));
  return out.filter(x => x.modele.length * 2.5 > x.place);
}"""

# T140 : les défauts de page, vus dans le PDF lui-même. Des repères invisibles (texte blanc, en position absolue :
# ils ne déplacent rien) sont posés en haut de chaque consigne, de chaque zone de réponse, de chaque titre et de ce qui
# le suit ; un second PDF, identique au premier, dit sur quelle page tombe chacun (pdftotext -bbox).
REPERES_POSER = r"""() => {
  const vis = e => !!(e && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().height > 1);
  const st = document.createElement('style'); st.id = 'td-mep-style';
  st.textContent = '[data-td-mep]::after { content: attr(data-td-mep) !important; position: absolute !important; left: 0 !important; top: 0 !important; '
    + 'font: 10pt/1 monospace !important; color: #fff !important; white-space: nowrap !important; background: none !important; border: 0 !important; '
    + 'margin: 0 !important; padding: 0 !important; width: auto !important; height: auto !important; display: inline !important; }';
  // T177 : la place pour répondre (lignes, cases, cadres) est grisée dans ce PDF de contrôle (même mise en page) :
  // la mesure des blancs ne la compte pas comme un blanc
  // (:not(#td-mep-x) : la plus forte spécificité, devant les règles d'impression en !important)
  st.textContent += ' :is(textarea, input.td-champ, .td-trou, .td-editeur, td.td-vide, .td-cadre, .td-depart-papier):not(#td-mep-x)'
    + ' { background: #999 !important; }';
  // T261 : la boîte d'un dessin (svg) est grisée aussi : le blanc entre ses cases ou ses branches n'est pas un trou, même
  // pour un dessin tout en traits droits (arbre de dossiers à cases rectangulaires), que mesurer-blancs.py seul ne
  // reconnaît pas ; le blanc AUTOUR du dessin (une figure étroite dans une colonne large) reste un trou
  st.textContent += ' .td :is(.td-schema, .td-q, .td-col, .td-encadre, .td-automatismes, p) svg:not(.td-qr svg):not(#td-mep-x) { background: #ddd !important; }';
  // T265 : un cadre de code, de console ou d'erreur À LA LARGEUR DE SON CONTENU (sa plus longue ligne le remplit, à 3 mm
  // près) est grisé lui aussi : le blanc à droite de ses lignes courtes est la forme du code, comme la fin des lignes d'un
  // paragraphe, pas un trou qu'une mise en page pourrait remplir. Un cadre plus large que son contenu (un code court
  // dans un cadre pleine largeur) n'est pas grisé : son blanc reste mesuré (data-largeur-papier="contenu" le resserre).
  st.textContent += ' pre[data-td-mep-plein]:not(#td-mep-x) { background: #ddd !important; }';
  document.querySelectorAll('.td pre:is(.td-code, .td-console, .td-erreur)').forEach(p => {
    if (!vis(p) || p.closest('.td-correction, .td-aide, .td-retour-zone')) return;
    const avant = p.getBoundingClientRect().width, w0 = p.style.width, m0 = p.style.maxWidth;
    p.style.width = 'max-content'; p.style.maxWidth = 'none';
    const nat = p.getBoundingClientRect().width;
    p.style.width = w0; p.style.maxWidth = m0;
    if (avant - nat <= 3 * 96 / 25.4) p.setAttribute('data-td-mep-plein', '');
  });
  document.head.appendChild(st);
  let k = 0; const liste = [];
  const libre = e => getComputedStyle(e, '::after').content === 'none';
  const poser = (e, quoi) => { if (!vis(e) || !libre(e)) return null; const code = 'QXM' + (k++) + 'Q';
    if (getComputedStyle(e).position === 'static') { e.setAttribute('data-td-mep-pos', ''); e.style.position = 'relative'; }
    e.setAttribute('data-td-mep', code); liste.push({ code, quoi }); return code; };
  const qs = [...document.querySelectorAll('.td-q[data-type]')].filter(s => vis(s) && !s.classList.contains('td-groupe-membre'));
  const out = { questions: [], titres: [], liste };
  qs.forEach(s => {
    const n = s.querySelector('.td-num-papier') || s.querySelector('.td-q-num');
    const num = n ? n.textContent.replace(/\s+/g, ' ').trim() : s.id;
    const c = s.querySelector(':scope > .td-consigne') || s.querySelector('.td-q-titre');
    let r = s.querySelector(':scope > .td-reponse');
    if (r && !vis(r)) r = s.querySelector(':scope > pre.td-code-trous, :scope > .td-ordre, :scope > .td-erreur-bloc');
    if (!c || !r || !vis(r)) return;
    const a = poser(c, 'consigne'), b = poser(r, 'réponse');
    if (a && b) out.questions.push({ num, a, b });
  });
  document.querySelectorAll('.td h2.td-partie, .td h3.td-exercice-titre, .td .td-encadre-titre').forEach(h => {
    let x = h.nextElementSibling; while (x && !vis(x)) x = x.nextElementSibling;
    if (!x && h.parentElement.matches('.td-exercice')) { x = h.parentElement.nextElementSibling; while (x && !vis(x)) x = x.nextElementSibling; }
    if (!x) return;
    // ce qui suit : sa consigne, s'il s'agit d'une question (le titre de la question, flottant, n'a pas de hauteur propre)
    const cible = x.matches('.td-q') ? (x.querySelector(':scope > .td-consigne') || x) : x;
    const a = poser(h, 'titre'), b = poser(cible, 'suite');
    if (a && b) out.titres.push({ titre: h.textContent.replace(/\s+/g, ' ').trim().slice(0, 50), a, b });
  });
  // les sauts de page voulus (data-saut, data-nouvelle-page) : la page d'avant peut finir tôt
  out.sauts = [];
  document.querySelectorAll('.td [data-saut="avant"], .td.td-suite[data-nouvelle-page] .td-entete').forEach(e => { const c = e.getAttribute('data-td-mep') || poser(e, 'saut'); if (c) out.sauts.push(c); });
  return out;
}"""
REPERES_RETIRER = r"""() => { document.querySelectorAll('[data-td-mep]').forEach(e => e.removeAttribute('data-td-mep'));
  document.querySelectorAll('[data-td-mep-plein]').forEach(e => e.removeAttribute('data-td-mep-plein'));
  document.querySelectorAll('[data-td-mep-pos]').forEach(e => { e.style.removeProperty('position'); e.removeAttribute('data-td-mep-pos'); });
  const st = document.getElementById('td-mep-style'); if (st) st.remove(); }"""


IMAGE = None      # --image DOSSIER (T261) : les images des trous, écrites à partir du PDF de contrôle


def pages_des_reperes(pdf):
    """{code: page} des repères dans un PDF (pdftotext -bbox)."""
    x = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    out, page = {}, 0
    for ligne in x.splitlines():
        if '<page ' in ligne:
            page += 1
        for m in re.finditer(r'>(QXM\d+Q)<', ligne):
            out.setdefault(m.group(1), page)
    return out


def defauts_de_page(p, sortie, pages, cible=None):
    """Les défauts de page (T140), en « Attention » : question coupée de sa réponse, titre orphelin, page presque
    vide, grand blanc en bas d'une page. Le PDF de repères est fait à côté, puis effacé."""
    att = []
    # --cadres-non-occupes (T268, essai seulement : charte/essais/essai-cadre-occupe.py) : le cadre de code à sa largeur
    # n'est pas grisé, pour chiffrer la règle « un cadre de code à sa largeur compte comme occupé »
    info = p.evaluate(REPERES_POSER.replace("pre[data-td-mep-plein]:not(#td-mep-x) { background: #ddd !important; }", "")
                      if '--cadres-non-occupes' in sys.argv else REPERES_POSER)
    tmp = sortie[:-4] + '.reperes.pdf'
    mesures = []
    try:
        p.pdf(path=tmp, format='A4', print_background=True, prefer_css_page_size=True)
        pg = pages_des_reperes(tmp)
        mesures = blancs.mesurer(tmp)
        if IMAGE:
            # T261 : les images des trous, mesurés sur ce PDF de contrôle, surlignés sur la feuille elle-même
            blancs.surligner(sortie, mesures, IMAGE)
            print(f'  images des trous : {IMAGE}/')
    finally:
        p.evaluate(REPERES_RETIRER)
        if os.path.exists(tmp):
            os.remove(tmp)
    for q in info['questions']:
        a, b = pg.get(q['a']), pg.get(q['b'])
        if a and b and b != a:
            att.append(f"{q['num']} : la consigne (page {a}) et la place pour répondre (page {b}) sont séparées "
                       "(côte à côte, data-ensemble, ou un saut de page voulu)")
    for t in info['titres']:
        a, b = pg.get(t['a']), pg.get(t['b'])
        if a and b and b != a:
            att.append(f"titre orphelin en bas de la page {a} : « {t['titre']} » (ce qui le suit est page {b})")
    # T177 (C14) : le blanc de chaque page, en mm, à la place des pourcentages de T140 ; une page qui finit tôt avant un
    # saut de page voulu (data-saut, data-nouvelle-page) n'est pas signalée pour son bas
    voulues = {pg.get(c) for c in info.get('sauts', [])}
    print('  blancs : ' + blancs.resume(mesures))
    for m in mesures:
        if (m['page'] + 1) in voulues:
            m['bas'] = 0
    att += ['blanc, ' + a for a in blancs.alertes(mesures, cible=cible)]
    for a in blancs.remarques(mesures):
        print('  Remarque : blanc dans un cadre, ' + a)
    # une feuille = 2 pages A4 pleines (recto verso), ou 4, jamais 3 (cible fixée par le chef d'orchestre, 30/11)
    if len(mesures) % 2 and len(mesures) > 1 and not cible:
        att.append(f'{len(mesures)} pages : une feuille fait 2 ou 4 pages pleines (recto verso) ; data-pages-cible="2" ou "4" sur <main>')
    return att


def controler(b, url, sortie, html=None, analyser=True):
    """Contrôle une page (ou les feuilles réunies, html) et écrit son PDF. Renvoie (erreurs, pages, pages au plus)."""
    erreurs = []
    if True:
        ctx = b.new_context(viewport={'width': 1440, 'height': 900})
        if html is not None:
            ctx.route(url, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
        externes = []
        p = ctx.new_page()
        p.on('request', lambda r: externes.append(r.url) if not r.url.startswith(('http://localhost', 'http://127.0.0.1', 'file:', 'data:')) else None)
        p.goto(url)
        p.wait_for_selector('.td-barre')
        p.evaluate('document.fonts.ready')
        ecran = p.evaluate(BANDEAU_JS)
        for x in ecran['bandeau_pb']:
            erreurs.append('bandeau, à l\'écran : ' + x)
        for x in ecran['bandeau_av']:
            print('  Attention : bandeau, à l\'écran : ' + x)
        # (le code de départ d'un éditeur n'est pas une réponse)
        pleins = p.evaluate("[...document.querySelectorAll('.td input, .td textarea:not(.td-ed-texte)')].filter(c => c.type === 'radio' || c.type === 'checkbox' ? c.checked : c.value).length")
        if pleins:
            erreurs.append(f'{pleins} champ(s) déjà rempli(s) à l\'ouverture')
        # des repères partout, pour prouver que l'impression vide vraiment
        n = p.evaluate("""r => { let n = 0;
            document.querySelectorAll('.td input, .td textarea').forEach(c => {
              if (c.type === 'radio' || c.type === 'checkbox') c.checked = true; else { c.value = r + (n++); }
            }); return n; }""", REPERE)
        # les questions « ordre » : l'état n'est pas un champ. On les résout par de vrais clics
        # (flèches ▲ ▼), dans l'ordre de la solution lu dans la source de la page.
        solutions = p.evaluate("""async () => {
            const doc = new DOMParser().parseFromString(await (await fetch(location.href)).text(), 'text/html');
            const sol = {};
            doc.querySelectorAll('.td-q[data-type="ordre"]').forEach(s => {
              sol[s.id] = [...s.querySelectorAll('.td-lignes > li')].map(li => li.textContent.trim());
              if (s.closest('[data-support="ecran"]')) sol[s.id].ecran = true; });
            return Object.fromEntries(Object.entries(sol).map(([k, v]) => [k, { lignes: v, ecran: !!v.ecran }])); }""")
        ordres = {}
        lire = lambda qid: [t.strip() for t in p.locator(f'#{qid} .td-ordre-code').all_inner_texts()]
        if html is not None:
            solutions = {}          # feuilles réunies : les « ordre » ont été contrôlées feuille par feuille (identifiants en double)
        ecran_seul = {qid for qid, x in solutions.items() if x['ecran']}
        solutions = {qid: x['lignes'] for qid, x in solutions.items()}
        for qid, sol in solutions.items():
            depart = lire(qid)
            for cible, ligne in enumerate(sol):
                pos = next(i for i, t in enumerate(lire(qid)) if t == ligne and i >= cible)
                while pos > cible:
                    p.locator(f'#{qid} .td-ordre-ligne').nth(pos).locator('button').first.click()
                    pos -= 1
            if lire(qid) != sol:
                erreurs.append(f'{qid} : les lignes n\'ont pas pu être remises dans l\'ordre de la solution')
            num = p.locator(f'#{qid} .td-q-num').evaluate("e => (e.querySelector('.td-num-papier') || e).textContent").strip()
            ordres[qid] = (num, depart, sol)
        # textes qui ne doivent jamais être imprimés : lus dans la SOURCE de la page (T123c), ligne par ligne. Après le
        # montage, le moteur colle « Correction », « Coup de pouce 1 : » ou les numéros de ligne au texte, qu'on ne
        # retrouverait plus dans le PDF.
        caches = p.evaluate("""async () => {
            const doc = new DOMParser().parseFromString(await (await fetch(location.href)).text(), 'text/html');
            const out = [];
            doc.querySelectorAll('.td-aide, .td-correction, .td-retour, pre.td-attendu').forEach(e => {
              e.textContent.split('\\n').map(l => l.replace(/\\s+/g, ' ').trim()).filter(l => l.length >= 16).forEach(l => out.push(l.slice(0, 40))); });
            return [...new Set(out)]; }""")
        # ces textes et leurs copies (retours, explications) : ce qui reste visible sur papier sans eux est le texte « permis »
        p.evaluate("""() => document.querySelectorAll('.td-aide, .td-correction, .td-retour, pre.td-attendu, .td-retour-zone, .td-explication')
            .forEach(e => e.setAttribute('data-imprimer-td-cache', ''))""")
        _, licence = liens_publics(p)
        p.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        restes = p.evaluate("[...document.querySelectorAll('.td input, .td textarea')].filter(c => c.type === 'radio' || c.type === 'checkbox' ? c.checked : c.value).length")
        if restes:
            erreurs.append(f'{restes} champ(s) non vidé(s) à l\'impression')
        p.emulate_media(media='print')
        # mise en page A4 : la largeur de la page (210 mm, marges latérales dans la page)
        p.set_viewport_size({'width': 794, 'height': 1123})
        p.evaluate('document.fonts.ready')
        mesures = p.evaluate(MESURES.replace('(BANDEAU_SRC)', BANDEAU_JS))
        # (feuilles réunies : chaque feuille a été mesurée seule)
        etroit = p.evaluate(ETROIT) if html is None else []
        for x in etroit:
            print(f"  Attention : réponse à l'étroit, {x['id']} ({x['num']}, {x['ou']}) : réponse modèle de {len(x['modele'])} caractères, "
                  f"environ {len(x['modele']) * 2.5:.0f} mm à la main, pour {x['place']} mm"
                  + (' : data-lignes="2"' if x['ou'] == 'ligne pleine' else ' : data-lignes plus grand' if x['ou'].endswith('lignes')
                     else ' : moins de colonnes dans la grille (data-colonnes), ou une variante acceptée plus courte' if x['ou'] == 'case de grille'
                     else ' : data-largeur (en caractères) plus grand sur la question, ou une réponse plus courte' if 'code à trous' in x['ou']
                     else ' : à signaler au Designer (le moteur doit la régler)'))
        # un texte caché rendu sur papier (une règle d'impression qui l'affiche) : la fuite elle-même, sans lire le PDF
        rendus = p.evaluate("""() => [...document.querySelectorAll('.td-aide, .td-correction, .td-retour, pre.td-attendu, .td-retour-zone, .td-explication')]
            .filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden' && e.textContent.trim())
            .map(e => (e.className || e.tagName) + ' « ' + e.textContent.replace(/\\s+/g, ' ').trim().slice(0, 30) + ' »')""")
        # le texte imprimé hors des textes cachés (pour ne pas confondre une consigne qui cite la sortie attendue)
        permis = p.evaluate("""() => { const st = document.createElement('style');
            st.textContent = '[data-imprimer-td-cache]:not(#z1):not(#z2):not(#z3) { display: none !important; }'; document.head.appendChild(st);
            const t = [...document.querySelectorAll('[data-td]')].map(m => m.innerText).join(' '); st.remove(); return t; }""")
        pied_txt = p.evaluate("[...document.querySelectorAll('.td-pied')].map(e => e.innerText).join(' ')")
        noms = p.evaluate("(document.querySelector('[data-td]').getAttribute('data-auteurs') || '" + AUTEUR + "')")
        maxi = p.evaluate("Math.max(...[...document.querySelectorAll('[data-td]')].map(m => +m.getAttribute('data-pages-max') || 4))")
        nb_feuilles = p.evaluate("document.querySelectorAll('[data-td]').length")
        p.pdf(path=sortie, format='A4', print_background=True, prefer_css_page_size=True)
        liens_err = finir_liens(sortie, licence) if analyser else []
        if liens_err:
            erreurs += liens_err
            ctx.close()
            for e in erreurs:
                print('  -', e)
            return erreurs, 0, 0
        nb_pages = int(next(l for l in subprocess.run(['pdfinfo', sortie], capture_output=True, text=True).stdout.splitlines()
                            if l.startswith('Pages:')).split()[1])
        cible = p.evaluate("+(document.querySelector('[data-td]') || {getAttribute(){return 0}}).getAttribute('data-pages-cible') || 0") or None
        if html is not None:
            cible = None            # PDF réuni : la cible vaut pour chaque feuille, pas pour le recueil
        mep = defauts_de_page(p, sortie, nb_pages, cible) if analyser else []
        for x in mep:
            print('  Attention : mise en page, ' + x)
        p.set_viewport_size({'width': 1440, 'height': 900})
        p.emulate_media(media='screen')
        p.evaluate("window.dispatchEvent(new Event('afterprint'))")
        remis = p.evaluate("r => [...document.querySelectorAll('.td input, .td textarea')].filter(c => (c.value || '').startsWith(r)).length", REPERE)
        if remis != n:
            erreurs.append(f'après l\'impression, {remis} réponse(s) remise(s) sur {n}')
        for qid, (num, depart, sol) in ordres.items():
            if lire(qid) != sol:
                erreurs.append(f'{qid} : après l\'impression, l\'ordre de l\'élève n\'est pas revenu à l\'écran')
        ctx.close()
    if externes:
        erreurs.append('requête hors du site : ' + ', '.join(sorted(set(externes))[:3]))
    if mesures['petit']:
        erreurs.append(f"texte sous 10 pt : {mesures['petit'][:4]}")
    for x in mesures.get('tracesCoupees', []):
        print(f"  Attention : ligne d'un message d'erreur coupée sur papier, {x} : data-erreur=\"dessous\" (le message sous le code) "
              "ou data-proportions sur la question (voir LISEZMOI, « Trouve l'erreur » au code étroit)")
    if mesures['coupees']:
        erreurs.append(f"ligne(s) de code trop longue(s) pour la page : {mesures['coupees'][:4]}")
    if mesures['deborde']:
        erreurs.append(f"débordement hors de la page : {mesures['deborde'][:4]}")
    if mesures['faibles']:
        erreurs.append(f"élément à remplir peu visible sur papier (il faut un trait plein de 0,5 pt et 7:1) : {mesures['faibles'][:4]}")
    for x in mesures['bandeau_pb']:
        erreurs.append('bandeau, sur papier : ' + x)
    for x in mesures['bandeau_av']:
        print('  Attention : bandeau, sur papier : ' + x)
    if mesures['bandeau_h'] > mesures['bandeau_attendu'] + .3:
        print(f"  Attention : bandeau de {mesures['bandeau_h']} mm au lieu de {mesures['bandeau_attendu']} : un texte du bandeau est trop long (titre, accroche ou chapitre ; voir LISEZMOI)")
    for nom in ('bandeau', 'pied'):
        if not mesures[nom]:
            erreurs.append(f'{nom} absent')
    polices_pdf = [l.split()[0] for l in subprocess.run(['pdffonts', sortie], capture_output=True, text=True).stdout.splitlines()[2:]]
    autres = sorted({f.split('+')[-1] for f in polices_pdf} - POLICES_DU_SITE)
    if autres:
        erreurs.append('police de remplacement dans le PDF : ' + ', '.join(autres))
    texte = subprocess.run(['pdftotext', '-layout', sortie, '-'], capture_output=True, text=True, check=True).stdout
    plat = normal(texte)
    if REPERE in texte:
        erreurs.append('une réponse tapée figure dans le PDF')
    plat_permis = normal(permis)
    if rendus:
        erreurs.append(f'{len(rendus)} correction(s), coup(s) de pouce ou retour(s) imprimé(s) : {rendus[:3]}')
    fuites = []
    for c in caches:
        debut = normal(c)
        # imprimé plus souvent que dans les textes visibles (une consigne peut citer la sortie attendue)
        if debut and plat.count(debut) > plat_permis.count(debut):
            fuites.append(debut)
    if fuites:
        erreurs.append(f'texte caché imprimé ({len(fuites)} ligne(s)) : ' + ' | '.join(fuites[:3]))
    # dans le PDF, les lignes de chaque question « ordre » sont dans l'ordre mélangé de départ
    for qid, (num, depart, sol) in ordres.items():
        if qid in ecran_seul:
            continue                  # data-support="ecran" : la question n'est pas imprimée
        debut = plat.find(num + ' ')
        suite = plat[debut:] if debut >= 0 else plat
        fin = suite.find('Question', len(num) + 1)
        bloc = suite[:fin] if fin > 0 else suite
        places = [bloc.find(normal(l)) for l in depart]
        if -1 in places:
            erreurs.append(f'{qid} : lignes introuvables dans le PDF')
        elif places != sorted(places):
            erreurs.append(f'{qid} : les lignes ne sont pas imprimées dans l\'ordre de départ')
        elif depart != sol:
            print(f'{qid} : imprimée dans l\'ordre de départ ({" / ".join(depart)}), pas dans celui de l\'élève')
    pages = int(next(l for l in subprocess.run(['pdfinfo', sortie], capture_output=True, text=True).stdout.splitlines()
                     if l.startswith('Pages:')).split()[1])
    # aucune page ne porte que le pied (le pied de la page A4 et celui du TD) : T123c
    pied_plat = normal(pied_txt)
    for k in range(1, pages + 1):
        tk = normal(subprocess.run(['pdftotext', '-f', str(k), '-l', str(k), sortie, '-'], capture_output=True, text=True).stdout)
        tk = re.sub(re.escape(normal(noms)) + r" ?· ?CC BY-SA 4\.0 ?· ?conçu avec l'aide de l'IA ?· ?\d+ / \d+$", '', tk).strip()
        sans = lambda x: re.sub(r'[\s-]', '', x)        # l'adresse passe à la ligne (« nsi- premiere »)
        if (not tk or (pied_plat and sans(tk) in sans(pied_plat))) and not encre_sous_le_haut(sortie, k):
            erreurs.append(f'page {k} : elle ne porte que le pied de page')
    print(f'{sortie} : {pages} page(s) A4 ; {n} champ(s) remplis puis vidés ; {len(caches)} texte(s) caché(s) contrôlé(s) ; '
          f"{mesures['saisies']} élément(s) à remplir au trait net")
    for e in erreurs:
        print('  -', e)
    return erreurs, pages, maxi * nb_feuilles


if __name__ == '__main__':
    main()
