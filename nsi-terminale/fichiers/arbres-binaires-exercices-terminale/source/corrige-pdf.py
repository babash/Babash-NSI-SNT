#!/usr/bin/env python3
"""Fait le PDF corrigé d'une ou plusieurs feuilles : la feuille imprimée, avec la correction de chaque question.

Le dépôt n'a pas d'outil de corrigé pour les TD en ligne (charte/imprimer-td.py fait la feuille vierge) :
ce script imprime la page comme « Imprimer la feuille », puis rend visibles les corrections
(div.td-correction, cachées sur papier) sous chaque question, dans un cadre marqué « Correction ».
Les corrections des questions « écran seul » ne sont pas imprimées : leur jumelle papier a la sienne.

Usage (serveur local lancé à la racine du dépôt) :
  python3 -I nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/corrige-pdf.py \
      http://localhost:8000/…/arbre/index.html …/arbre-1-corrige.pdf
Plusieurs feuilles : plusieurs paires « adresse sortie ».
Babash - NSI Tani Malandi · MIT.
"""
import sys
from playwright.sync_api import sync_playwright

CSS = """
@media print {
  .td-q:not([data-support="ecran"]) > .td-correction, .td-q:not([data-support="ecran"]) .td-correction[hidden] {
    display: block !important; border: 1.2px solid #121016; border-left-width: 4px; padding: 1.2mm 2.5mm; margin: 1mm 0 1.5mm;
    break-inside: avoid; font-size: 10pt;
  }
  .td-q:not([data-support="ecran"]) > .td-correction figure svg { color: #121016; }
}
"""

paires = sys.argv[1:]
assert paires and len(paires) % 2 == 0, __doc__
with sync_playwright() as p:
    b = p.chromium.launch()
    for url, sortie in zip(paires[::2], paires[1::2]):
        c = b.new_context()
        # le moteur vide la feuille à l'impression (beforeprint) : ici on garde les réponses
        c.add_init_script("""(() => { const a = window.addEventListener;
          window.addEventListener = function (t, f, o) { if (t === 'beforeprint') return; return a.call(this, t, f, o); }; })();""")
        pg = c.new_page()
        pg.goto(url, wait_until='networkidle')
        pg.add_style_tag(content=CSS)
        # les réponses attendues dans les champs (réponses courtes, cases à trous, choix), sans déclencher
        # l'impression du moteur (qui viderait les champs) ; puis les corrections rendues visibles
        pg.evaluate(r"""() => {
          const premier = s => (s || '').split('|')[0];
          document.querySelectorAll('.td-q').forEach(q => {
            const t = q.getAttribute('data-type');
            if (t === 'courte') { const i = q.querySelector('input.td-champ'); if (i) i.value = q.getAttribute('data-parcours') || premier(q.getAttribute('data-reponse')); }
          });
          document.querySelectorAll('.td-correction').forEach(e => e.hidden = false);
        }""")
        # choix : cocher les bonnes options (le moteur garde data-juste sur la source : on relit la page d'origine)
        justes = pg.evaluate(r"""async () => { const r = await fetch(location.href); const t = await r.text();
          const d = new DOMParser().parseFromString(t, 'text/html'); const o = {};
          d.querySelectorAll('section.td-q').forEach(q => { const lis = [...q.querySelectorAll('.td-options > li')];
            if (lis.length) o[q.id] = lis.map((l, i) => l.hasAttribute('data-juste') ? i : -1).filter(i => i >= 0);
            const pre = q.querySelector('pre.td-code'); if (q.getAttribute('data-type') === 'trous' && pre)
              o[q.id + '/trous'] = [...pre.textContent.matchAll(/\[\[(.*?)\]\](?!\])/g)].map(m => m[1].split('|')[0]); });
          return o; }""")
        for qid, val in justes.items():
            if qid.endswith('/trous'):
                champs = pg.locator(f'section#{qid[:-6]} input.td-trou')
                for k in range(min(champs.count(), len(val))):
                    champs.nth(k).fill(val[k])
            else:
                for r in val:
                    loc = pg.locator(f'section#{qid} fieldset.td-choix input[value="{r}"]')
                    if loc.count():
                        loc.first.check()
        # les tableaux de questions courtes (papier) : la réponse attendue et son explication dans la case « Réponse »
        pg.evaluate(r"""() => {
          const parNum = {};
          const main = document.querySelector('main.td');
          let k = +(main.getAttribute('data-premiere-question-papier') || main.getAttribute('data-premiere-question') || 1);
          document.querySelectorAll('section.td-q:not([data-support="ecran"])').forEach(q => {
            const v = q.getAttribute('data-parcours') || (q.getAttribute('data-reponse') || '').split('|')[0];
            const c = q.querySelector('.td-correction');
            let e = '';
            if (c) { const d = c.cloneNode(true); d.querySelectorAll('.td-corr-titre').forEach(t => t.remove()); e = d.textContent.replace(/\s+/g, ' ').trim(); }
            parNum[String(k++)] = { v: v, e: e };
          });
          document.querySelectorAll('table.td-groupe tr').forEach(tr => {
            const cells = [...tr.children];
            for (let i = 0; i + 2 < cells.length; i += 3) {
              const n = cells[i].textContent.replace(/\D/g, ''), r = parNum[n];
              if (r && cells[i + 2]) {
                const b = document.createElement('b'); b.textContent = r.v; b.style.color = '#121016';
                cells[i + 2].appendChild(b);
                if (r.e) { const e = document.createElement('div'); e.textContent = r.e; e.style.cssText = 'font-size:10pt;font-weight:400;color:#121016;line-height:1.25;margin-top:.5mm';
                  cells[i + 2].appendChild(e); }
              }
            }
          });
          // « Trouve l'erreur » : le numéro de la ligne et la ligne corrigée
          document.querySelectorAll('section.td-q[data-type="erreur"]').forEach(q => {
            const n = q.getAttribute('data-ligne');
            const champ = q.querySelector('input.td-champ'); if (champ) champ.value = (q.getAttribute('data-reponse') || '').split('|')[0];
            const r = q.querySelector('input[type="radio"][value="' + n + '"]'); if (r) r.checked = true;
            const w = document.createTreeWalker(q, NodeFilter.SHOW_TEXT);
            for (let t = w.nextNode(); t; t = w.nextNode()) if (/Ligne n°\s*…+/.test(t.nodeValue)) t.nodeValue = t.nodeValue.replace(/…+/, ' ' + n);
          });
        }""")
        # les bonnes options cochées et marquées
        for qid, val in justes.items():
            if qid.endswith('/trous'):
                continue
            for r in val:
                pg.evaluate("""([id, r]) => { const i = document.querySelector('section#' + id + ' fieldset.td-choix input[value="' + r + '"]');
                  if (!i) return; i.checked = true; const l = i.parentNode.querySelector('label');
                  if (l) { l.style.fontWeight = '700'; l.insertAdjacentText('afterbegin', '✓ '); } }""", [qid, r])
        pg.emulate_media(media='print')
        pg.pdf(path=sortie, format='A4', print_background=True, prefer_css_page_size=True)
        print(sortie)
        c.close()
    b.close()
