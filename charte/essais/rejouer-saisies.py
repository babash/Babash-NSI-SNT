#!/usr/bin/env python3
"""Les mêmes saisies, avec le moteur de REF et avec celui de la copie : même verdict, même retour ? (T472)

Usage (à la racine du dépôt) :
  python3 -I charte/essais/rejouer-saisies.py [--ref origin/main] [--tout] [page.html …]     (sans page : toutes les pages de TD)
  --tout : écrit toutes les différences, au lieu des 10 premières de chaque page

Chaque page est ouverte deux fois (le moteur de REF servi à la place de celui de la copie, comme comparer-moteurs.py).
Dans la page, chaque question qui se corrige sans Python reçoit des saisies, puis un clic sur « Vérifier » :
- courte : ses réponses permises et les valeurs de ses retours ciblés (12 de chaque au plus), la même en majuscules, avec
  un « x » collé, « zzz » et « 0 » ; en mode « commande » (T510) : toutes ses réponses permises, et chacune avec un « / »
  ajouté ou retiré à la fin de chaque mot, puis sans l'espace qui suit un guillemet ;
- choix : la bonne réponse, chaque option seule, toutes ;
- code à trous : les réponses modèles, puis une case fausse à la fois (4 au plus), puis tout faux ;
- trouve l'erreur : la bonne ligne et sa correction, la correction sur une autre ligne, une correction fausse ;
- sortie : la sortie attendue, puis fausse ; ordre : l'ordre affiché.
Après chaque saisie : la question est-elle juste, et le texte du retour. Une question « code » (Python) n'est pas jouée.
Code de sortie : 0 si tout est identique, 1 sinon.
"""
import importlib.util
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
ARGS, sys.argv = sys.argv, sys.argv[:1]         # comparer-moteurs.py lit ses arguments en se chargeant
spec = importlib.util.spec_from_file_location('comparer_moteurs', os.path.join(ICI, 'comparer-moteurs.py'))
cm = importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)

JOUER = r"""async () => {
  const src = new DOMParser().parseFromString(await (await fetch(location.href)).text(), 'text/html'), out = [];
  document.querySelectorAll('.td-q[data-type]').forEach(s => {
    const type = s.getAttribute('data-type'), o = src.getElementById(s.id), b = s.querySelector('.td-actions .td-principal') ;
    if (!o || !s.id || !['courte', 'qcu', 'cases', 'trous', 'erreur', 'sortie', 'ordre'].includes(type)) return;
    const mettre = (c, v) => { c.value = v; c.dispatchEvent(new Event('input', { bubbles: true })); };
    const champ = () => s.querySelector('.td-reponse input.td-champ, .td-reponse textarea');
    const juger = nom => {
      if (b) b.click(); else { const c = champ(); if (c) c.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); }
      const z = s.querySelector('.td-retour-zone');
      out.push([s.id, nom, s.classList.contains('td-est-juste'), z ? z.textContent.replace(/\s+/g, ' ').trim() : '']);
    };
    const alts = (o.getAttribute('data-reponse') || '').split('|');
    if (type === 'courte' && champ()) {
      const si = [...o.querySelectorAll('.td-retour[data-si]')].flatMap(r => r.getAttribute('data-si').split('|'));
      if (/^commande/.test(o.getAttribute('data-comparer') || '')) {
        const plus = new Set(alts);
        alts.forEach(a => { const m = a.split(' '); m.forEach((x, k) => { const y = m.slice(); y[k] = /.\/$/.test(x) ? x.slice(0, -1) : x + '/'; plus.add(y.join(' ')); }); plus.add(a.replace(/(["']) /g, '$1')); });
        plus.forEach(v => { mettre(champ(), v); juger(v); });
      }
      [...alts.slice(0, 12), ...si.slice(0, 12), alts[0].toUpperCase(), alts[0] + 'x', 'zzz', '0'].forEach(v => { mettre(champ(), v); juger(v); });
    } else if (type === 'qcu' || type === 'cases') {
      const inp = [...s.querySelectorAll('.td-choix input')];
      const jeux = [inp.map(i => { const l = i.closest('li'); return !!(l && l.hasAttribute('data-juste')); }), ...inp.map((x, k) => inp.map((y, j) => j === k))];
      if (type === 'cases') jeux.push(inp.map(() => true));
      jeux.forEach((j, k) => { inp.forEach((i, n) => { if (i.checked !== j[n]) { i.checked = j[n]; i.dispatchEvent(new Event('change', { bubbles: true })); } }); juger('choix ' + k); });
    } else if (type === 'trous') {
      const cases = [...s.querySelectorAll('input.td-trou')], pre = o.querySelector('pre.td-code');
      const rep = [...pre.textContent.matchAll(/\[\[([\s\S]*?)\]\]/g)].map(m => m[1].split('|')[0]);
      const jeux = [rep, ...rep.slice(0, 4).map((x, k) => rep.map((y, j) => j === k ? 'zzz' : y)), rep.map(() => 'zzz')];
      jeux.forEach((j, k) => { cases.forEach((c, n) => mettre(c, j[n] === undefined ? '' : j[n])); juger('trous ' + k); });
    } else if (type === 'erreur') {
      const r = [...s.querySelectorAll('input[type=radio]')], bon = +o.getAttribute('data-ligne') - 1;
      [[bon, alts[0]], [bon === 0 ? 1 : 0, alts[0]], [bon, 'zzz']].forEach(([l, v], k) => {
        if (r[l]) { r[l].checked = true; r[l].dispatchEvent(new Event('change', { bubbles: true })); }
        const c = champ(); if (c) mettre(c, v); juger('erreur ' + k); });
    } else if (type === 'sortie') {
      const a = o.querySelector('.td-attendu'), t = a ? a.textContent.replace(/^\n/, '') : '';
      [t, t + 'x', 'zzz'].forEach((v, k) => { const c = champ(); if (c) { mettre(c, v); juger('sortie ' + k); } });
    } else juger(type);
  });
  return out; }"""


def main():
    a = ARGS[1:]
    tout = '--tout' in a
    a = [x for x in a if x != '--tout']
    if '--ref' in a:
        i = a.index('--ref'); cm.REF = a[i + 1]; del a[i:i + 2]
    pages = a or sorted(l.strip()[2:] for l in os.popen(f"cd {cm.RACINE} && grep -rl 'td-en-ligne.js' --include=*.html . ")
                        if l.strip() and 'modele.html' not in l)
    vieux = {c: cm.ancien(c) for c in cm.MOTEUR}
    h = cm.serveur(); n = questions = justes = ecarts = 0
    with cm.sync_playwright() as pw:
        b = pw.chromium.launch()
        for pg in pages:
            r = []
            for v in (vieux, None):
                ctx = cm.contexte(b, v, viewport={'width': 1440, 'height': 900}); p = ctx.new_page()
                p.goto(f'http://127.0.0.1:{h.server_address[1]}/{pg}'); p.wait_for_selector('.td-barre')
                r.append(p.evaluate(JOUER)); ctx.close()
            n += len(r[0]); questions += len({x[0] for x in r[0]}); justes += sum(x[2] for x in r[0])
            faux = [(x, y) for x, y in zip(*r) if x != y] + ([('nombre de saisies', len(r[0]), len(r[1]))] if len(r[0]) != len(r[1]) else [])
            ecarts += len(faux)
            for f in faux if tout else faux[:10]:
                print(f'  {pg} : {f}', flush=True)
        b.close()
    h.shutdown()
    print(f'{len(pages)} pages, {questions} questions, {n} saisies ({justes} jugées justes), moteur de {cm.REF} puis de la copie : {ecarts} différence(s).')
    return 1 if ecarts or not n else 0


if __name__ == '__main__':
    sys.exit(main())
