/* ═══════════════════════════════════════════════════════════════
   L'histogramme des annales (T189) : les chapitres traités au bac,
   année par année, sur la page bibliotheque/annales/.

   - region(centre) : la région d'un sujet (son centre sans la
     précision entre parenthèses ; les sujets zéro à part). Même règle
     que scripts/annales_histogramme.py (comparés par
     scripts/tests/test_annales_histogramme.js).
   - compter(...) : les nombres, à partir des exercices que la page a
     déjà préparés et filtrés ; rien n'est écrit en dur.
   - dessiner(...) : le graphique en SVG écrit à la main (aucune
     bibliothèque), avec un tableau de données équivalent.

   Un exercice classé dans plusieurs chapitres compte une fois dans
   chacun ; le nombre d'exercices de l'année, lui, ne le compte
   qu'une fois. Le style est provisoire (injecté ici), à reprendre
   par le Designer dans assets/style.css.
   Node : module.exports, pour les tests.
   ═══════════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  var SUJETS_ZERO = 'Sujets zéro';
  var SVG = 'http://www.w3.org/2000/svg';

  function region(centre) {
    var c = String(centre || '?').trim();
    if (/^sujet\s*0/i.test(c)) return SUJETS_ZERO;
    return c.replace(/\s*\([^)]*\)\s*$/, '') || '?';
  }

  function trierRegions(t) {
    return t.slice().sort(function (a, b) {
      if ((a === SUJETS_ZERO) !== (b === SUJETS_ZERO)) return a === SUJETS_ZERO ? 1 : -1;
      return a.toLowerCase().localeCompare(b.toLowerCase(), 'fr');
    });
  }

  /* Les nombres du graphique.
     tous        : tous les exercices préparés par la page (pour savoir si une année a des sujets)
     base        : les exercices qui passent les filtres, sauf le chapitre et l'année
     chapitres   : les identifiants à montrer, dans l'ordre
     valeurs(x)  : les chapitres d'un exercice (« a-classer » s'il n'en a pas)
     regionsChoisies : les régions filtrées ([] = toutes)
     Retour : { annees, parAnnee: {a: nb d'exercices de l'année}, sansSujet: {a: true},
                series: [{ id, parAnnee: {a: n}, total }], distincts: {a: n}, total } */
  function compter(tous, base, chapitres, valeurs, regionsChoisies) {
    var annees = [];
    tous.forEach(function (x) { if (annees.indexOf(x.sujet.annee) < 0) annees.push(x.sujet.annee); });
    annees.sort(function (a, b) { return a - b; });
    var sujetsVus = {};
    tous.forEach(function (x) {
      if (!regionsChoisies.length || regionsChoisies.indexOf(region(x.sujet.centre)) >= 0) sujetsVus[x.sujet.annee] = true;
    });
    var parAnnee = {}, sansSujet = {}, distincts = {};
    annees.forEach(function (a) { parAnnee[a] = 0; distincts[a] = 0; if (!sujetsVus[a]) sansSujet[a] = true; });
    var series = chapitres.map(function (c) {
      var p = {};
      annees.forEach(function (a) { p[a] = 0; });
      return { id: c, parAnnee: p, total: 0 };
    });
    var index = {};
    series.forEach(function (s, i) { index[s.id] = i; });
    var total = 0;
    base.forEach(function (x) {
      var a = x.sujet.annee;
      parAnnee[a]++;
      var dedans = false;
      valeurs(x).forEach(function (c) {
        if (index[c] === undefined) return;
        series[index[c]].parAnnee[a]++;
        series[index[c]].total++;
        dedans = true;
      });
      if (dedans) { distincts[a]++; total++; }
    });
    return { annees: annees, parAnnee: parAnnee, sansSujet: sansSujet, series: series, distincts: distincts, total: total };
  }

  function part(n, sur) { return sur ? Math.round(100 * n / sur) : 0; }

  /* ── Le style (provisoire) ──────────────────────────────────── */

  var STYLE = [
    '.histo { margin: 0 0 1.4rem; padding: .8rem .9rem 1rem; border: var(--td-trait-ep, 2px) solid var(--td-encre); background: var(--td-fond); }',
    '.histo h2 { margin: 0 0 .3rem; font: 400 1.25rem/1.15 var(--td-titres); text-transform: uppercase; letter-spacing: .03em; }',
    '.histo-reglages { display: flex; flex-wrap: wrap; gap: .5rem 1rem; align-items: end; margin: .5rem 0 .7rem; }',
    '.histo-reglages label { display: flex; flex-direction: column; gap: .2rem; font-size: .88rem; font-weight: 700; min-width: 0; max-width: 100%; }',
    '.histo-reglages select { font: inherit; font-weight: 400; font-size: .95rem; padding: .3rem .4rem; min-height: 2.2rem; width: 100%; max-width: 22rem;',
    '  border: 1px solid var(--td-encre); background: var(--td-fond); color: var(--td-encre); }',
    '.histo-reglages .histo-mesure { display: flex; flex-direction: column; gap: .2rem; font-size: .88rem; font-weight: 700; }',
    '.histo-resume { margin: .2rem 0 .6rem; font-size: .95rem; }',
    '.histo-grille { display: grid; grid-template-columns: repeat(auto-fill, minmax(15.5rem, 1fr)); gap: .9rem 1.1rem; margin: 0; padding: 0; list-style: none; }',
    '.histo-panneau { margin: 0; min-width: 0; }',
    '.histo-panneau h3 { margin: 0 0 .1rem; font-size: .95rem; line-height: 1.25; }',
    '.histo-panneau h3 button { appearance: none; border: 0; padding: 0; background: none; cursor: pointer; font: inherit; font-weight: 700; color: var(--td-accent);',
    '  text-align: left; text-decoration: underline; text-underline-offset: 2px; }',
    '.histo-panneau h3 .nb { font-weight: 400; color: var(--td-encre-douce); text-decoration: none; }',
    '.histo svg { display: block; width: 100%; height: auto; overflow: visible; }',
    '.histo .barre { fill: var(--td-accent); }',
    '.histo .barre-choisie { fill: var(--td-principal-fond); stroke: var(--td-neon-2); stroke-width: 2; }',
    '.histo .barre-annee { fill: none; stroke: var(--td-trait); stroke-width: 1; stroke-dasharray: 3 2; }',
    '.histo .axe { stroke: var(--td-encre); stroke-width: 1; }',
    '.histo .val { fill: var(--td-encre); font: 700 12px var(--td-texte); }',
    '.histo .an { fill: var(--td-encre); font: 400 11.5px var(--td-mono); }',
    '.histo .sur { fill: var(--td-encre-douce); font: 400 10.5px var(--td-texte); }',
    '.histo .sans { fill: var(--td-encre-douce); font: 400 11px var(--td-texte); }',
    '.histo .cible { fill: transparent; cursor: pointer; }',
    '.histo .cible:hover + .barre, .histo .cible:focus + .barre { stroke: var(--td-neon-1); stroke-width: 3; }',
    '.histo g[role="button"]:focus { outline: none; }',
    '.histo g[role="button"]:focus .cible { stroke: var(--td-focus); stroke-width: 3; }',
    '.histo-legende { margin: .6rem 0 0; font-size: .85rem; color: var(--td-encre-douce); }',
    '.histo-empile { display: flex; flex-wrap: wrap; gap: .6rem 1.2rem; align-items: flex-start; }',
    '.histo-empile-dessin { flex: 1 1 22rem; min-width: 0; }',
    '.histo-cles { flex: 1 1 15rem; min-width: 0; max-width: 100%; margin: 0; padding: 0; list-style: none; }',
    '.histo-cle span { min-width: 0; overflow-wrap: anywhere; }',
    '.histo-cle { display: flex; align-items: center; gap: .45rem; width: 100%; min-height: 2.1rem; padding: .15rem .2rem; margin: 0;',
    '  appearance: none; border: 0; background: none; cursor: pointer; text-align: left; font: inherit; font-size: .88rem; color: var(--td-encre); }',
    '.histo .histo-cle svg { flex: none; width: 22px; height: 16px; }',
    '.histo-cle-titre { text-decoration: underline; text-underline-offset: 2px; }',
    '.histo-cle .nb { white-space: nowrap; }',
    '.histo-cle .nb { color: var(--td-encre-douce); font: 400 .78rem var(--td-mono); }',
    '.histo-cle:hover, .histo-cle:focus-visible { outline: 2px solid var(--td-focus); outline-offset: 1px; }',
    '.histo .motif-fond { fill: var(--td-fond); }',
    '.histo .motif-plein { fill: var(--td-accent); }',
    '.histo .motif-trait { stroke: var(--td-encre); stroke-width: 1.6; fill: none; }',
    '.histo .motif-trait.fin { stroke-width: 1.1; }',
    '.histo .motif-point { fill: var(--td-encre); }',
    '.histo .motif-pale { fill: var(--td-panneau-2); }',
    '.histo .seg-fond { stroke: var(--td-encre); stroke-width: 1; }',
    '.histo .seg-etiquette { fill: var(--td-fond); stroke: var(--td-encre); stroke-width: .6; }',
    '.histo .seg-val { fill: var(--td-encre); font: 700 11px var(--td-texte); }',
    '.histo .seg { cursor: pointer; outline: none; }',
    '.histo .seg:hover .seg-fond, .histo .seg:focus .seg-fond { stroke: var(--td-focus); stroke-width: 3; }',
    '.histo-chaque { margin-top: 1rem; }',
    '.histo-chaque > summary { font-weight: 700; }',
    '@media (pointer: coarse) { .histo-cle { min-height: 2.75rem; } }',
    '.histo-source { margin: .4rem 0 0; font-size: .82rem; color: var(--td-encre-douce); }',
    '.histo-vide { margin: .6rem 0; padding: .6rem .8rem; border: 1px dashed var(--td-trait); font-style: italic; }',
    '.histo details { margin-top: .7rem; }',
    '.histo details > summary { cursor: pointer; font-size: .92rem; width: max-content; max-width: 100%; }',
    '.histo-tableau-cadre { overflow-x: auto; max-width: 100%; margin-top: .4rem; }',
    '.histo table { border-collapse: collapse; font-size: .85rem; }',
    '.histo th, .histo td { border: 1px solid var(--td-trait); padding: .2rem .4rem; text-align: right; }',
    '.histo th[scope="row"] { text-align: left; font-weight: 400; }',
    '.histo td button { appearance: none; border: 0; background: none; padding: 0; font: inherit; color: var(--td-accent); text-decoration: underline; cursor: pointer; }',
    '@media print { .histo { break-inside: avoid; } .histo-reglages, .histo details { display: none !important; }',
    '  .histo .motif-plein { fill: #555555; }',
    '  .histo .barre { fill: #555555; } .histo .barre-choisie { fill: #000000; } .histo-panneau { break-inside: avoid; } }'
  ].join('\n');

  function injecterStyle() {
    var d = global.document;
    if (!d || d.getElementById('histo-style')) return;
    var s = d.createElement('style');
    s.id = 'histo-style';
    s.textContent = STYLE;
    d.head.appendChild(s);
  }

  function svg(tag, attrs, texte) {
    var n = global.document.createElementNS(SVG, tag);
    Object.keys(attrs || {}).forEach(function (k) { if (attrs[k] != null) n.setAttribute(k, attrs[k]); });
    if (texte != null) n.textContent = texte;
    return n;
  }

  /* Un histogramme : une barre par année.
     o : { annees, valeurs: {a: n}, surAnnee: {a: n}, sansSujet, mesure ('nombre' | 'part'), max, grand (bool),
           choisie (année), clic(a) facultatif, etiquette(a) → texte pour le lecteur d'écran }
     Sans couleur seule : chaque barre porte son nombre (ou sa part) écrit au-dessus ; « pas de sujet » est écrit. */
  function barres(o) {
    /* Sur un téléphone, le grand graphique garde des lettres de taille normale : un dessin plus étroit */
    var etroit = o.grand && global.innerWidth && global.innerWidth < 640;
    var L = o.grand ? (etroit ? 290 : 520) : 250, H = o.grand ? (etroit ? 200 : 230) : 130, haut = 20, bas = o.grand ? 40 : 22, gauche = 4;
    var n = o.annees.length, pas = (L - gauche) / n, large = Math.min(o.grand ? 46 : 26, pas * 0.62);
    var hUtile = H - haut - bas;
    var s = svg('svg', { viewBox: '0 0 ' + L + ' ' + H, role: o.clic && o.grand ? 'group' : 'img', 'aria-hidden': o.grand ? null : 'true',
      'aria-label': o.grand ? o.titre : null, focusable: 'false' });
    s.appendChild(svg('line', { class: 'axe', x1: 0, x2: L, y1: H - bas + 0.5, y2: H - bas + 0.5 }));
    o.annees.forEach(function (a, i) {
      var cx = gauche + pas * i + pas / 2;
      var nb = o.valeurs[a] || 0, sur = o.surAnnee[a] || 0;
      var v = o.mesure === 'part' ? part(nb, sur) : nb;
      var h = o.max ? Math.round(hUtile * v / o.max) : 0;
      if (v && h < 2) h = 2;
      var y = H - bas - h;
      var g = s;
      if (o.clic && !o.sansSujet[a]) {
        g = svg('g', o.grand ? { role: 'button', tabindex: '0', 'aria-label': o.etiquette(a), 'aria-pressed': o.choisie === a ? 'true' : 'false' } : {});
        var cible = svg('rect', { class: 'cible', x: cx - pas / 2 + 1, y: haut - 4, width: pas - 2, height: hUtile + 4 + (o.grand ? 4 : 0) });
        g.appendChild(cible);
        g.addEventListener('click', function () { o.clic(a); });
        if (o.grand) g.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); o.clic(a); }
        });
        s.appendChild(g);
      }
      if (o.grand && o.mesure === 'nombre' && !o.sansSujet[a] && o.max) {
        var hA = Math.round(hUtile * sur / o.max);
        g.appendChild(svg('rect', { class: 'barre-annee', x: cx - large / 2 - 3, y: H - bas - hA, width: large + 6, height: hA }));
      }
      if (o.sansSujet[a]) {
        s.appendChild(svg('text', { class: 'sans', x: cx, y: H - bas - 6, 'text-anchor': 'middle' }, o.grand ? 'pas de sujet' : '–'));
      } else {
        if (h) g.appendChild(svg('rect', { class: o.choisie === a ? 'barre barre-choisie' : 'barre', x: cx - large / 2, y: y, width: large, height: h }));
        g.appendChild(svg('text', { class: 'val', x: cx, y: y - 5, 'text-anchor': 'middle' }, o.mesure === 'part' ? v + ' %' : String(v)));
      }
      s.appendChild(svg('text', { class: 'an', x: cx, y: H - bas + 14, 'text-anchor': 'middle' }, o.grand ? String(a) : '’' + String(a).slice(2)));
      if (o.grand && !o.sansSujet[a]) {
        s.appendChild(svg('text', { class: 'sur', x: cx, y: H - bas + 29, 'text-anchor': 'middle' }, 'sur ' + sur));
      }
    });
    return s;
  }

  /* ── La barre empilée (une par année) ───────────────────────── */

  var grilleOuverte = false;     // « Voir chaque chapitre » : reste ouvert d'un rendu à l'autre
  var SEGMENTS = 6;              // les chapitres les plus fréquents ; les autres sont réunis
  var MOTIFS = ['plein', 'obliques', 'points', 'horizontales', 'quadrillage', 'contre-obliques', 'verticales', 'pale'];

  /* Les motifs des segments : on les distingue sans la couleur (trame, hachures, points) */
  function motifs(prefixe) {
    var defs = svg('defs');
    function motif(nom, dessin) {
      var p = svg('pattern', { id: prefixe + nom, patternUnits: 'userSpaceOnUse', width: 8, height: 8 });
      p.appendChild(svg('rect', { class: 'motif-fond', x: 0, y: 0, width: 8, height: 8 }));
      dessin.forEach(function (d) { p.appendChild(svg(d[0], d[1])); });
      defs.appendChild(p);
    }
    motif('plein', [['rect', { class: 'motif-plein', x: 0, y: 0, width: 8, height: 8 }]]);
    motif('obliques', [['path', { class: 'motif-trait', d: 'M-2,10 L10,-2 M-2,2 L2,-2 M6,10 L10,6' }]]);
    motif('points', [['circle', { class: 'motif-point', cx: 2, cy: 2, r: 1.6 }], ['circle', { class: 'motif-point', cx: 6, cy: 6, r: 1.6 }]]);
    motif('horizontales', [['path', { class: 'motif-trait', d: 'M0,2 L8,2 M0,6 L8,6' }]]);
    motif('quadrillage', [['path', { class: 'motif-trait fin', d: 'M0,4 L8,4 M4,0 L4,8' }]]);
    motif('contre-obliques', [['path', { class: 'motif-trait', d: 'M-2,-2 L10,10 M6,-2 L10,2 M-2,6 L2,10' }]]);
    motif('verticales', [['path', { class: 'motif-trait', d: 'M2,0 L2,8 M6,0 L6,8' }]]);
    motif('pale', [['rect', { class: 'motif-pale', x: 0, y: 0, width: 8, height: 8 }]]);
    return defs;
  }

  var compteurRendu = 0;

  /* Les segments de la barre empilée : les chapitres les plus fréquents (au plus SEGMENTS, ou tous s'il n'en reste
     qu'un de plus), dans le même ordre chaque année, puis les autres réunis. Ordre égal : celui des chapitres. */
  function segments(series, annees) {
    var tri = series.filter(function (s) { return s.total; }).map(function (s, i) { return { s: s, i: i }; })
      .sort(function (a, b) { return b.s.total - a.s.total || a.i - b.i; }).map(function (x) { return x.s; });
    var gardes = tri.length <= SEGMENTS + 1 ? tri : tri.slice(0, SEGMENTS);
    var reste = tri.slice(gardes.length);
    var segs = gardes.map(function (s) { return { id: s.id, parAnnee: s.parAnnee, total: s.total }; });
    if (reste.length) {
      var p = {}, tot = 0;
      annees.forEach(function (a) { p[a] = 0; reste.forEach(function (s) { p[a] += s.parAnnee[a]; }); tot += p[a]; });
      segs.push({ id: '', autres: reste.length, parAnnee: p, total: tot });
    }
    return { segments: segs, gardes: gardes, reste: reste };
  }

  function empile(o, N, series, ou) {
    var el = o.el, prefixe = 'hm' + (++compteurRendu) + '-';
    var choix = segments(series, N.annees);
    var gardes = choix.gardes, reste = choix.reste;
    var segs = choix.segments.map(function (sg, i) {
      sg.titre = sg.autres ? 'Autres chapitres (' + sg.autres + ')' : o.texteChapitre(sg.id);
      sg.motif = sg.autres ? 'pale' : MOTIFS[i];
      return sg;
    });
    var somme = {}, maxSomme = 1;
    N.annees.forEach(function (a) {
      somme[a] = 0;
      segs.forEach(function (s) { somme[a] += s.parAnnee[a]; });
      maxSomme = Math.max(maxSomme, somme[a]);
    });
    function valeur(s, a) { return o.mesure === 'part' ? part(s.parAnnee[a], somme[a]) : s.parAnnee[a]; }
    function detail(s, a) {
      return a + ', ' + s.titre + ' : ' + s.parAnnee[a] + ' (' + part(s.parAnnee[a], somme[a]) + ' % des chapitres classés cette année-là ; '
        + N.parAnnee[a] + ' exercices dans l\'année). ' + (s.autres ? 'Voir chaque chapitre.' : 'Choisir ce chapitre.');
    }
    function choisir(s) {
      if (s.autres) {
        grilleOuverte = true;
        var d = global.document.querySelector('.histo-chaque');
        if (d) { d.open = true; if (d.scrollIntoView) d.scrollIntoView({ block: 'start' }); var sm = d.querySelector('summary'); if (sm) sm.focus(); }
      } else o.surChapitre(s.id);
    }

    var etroit = global.innerWidth && global.innerWidth < 640;
    var L = etroit ? 300 : 560, H = etroit ? 300 : 320, haut = 26, bas = 24;
    var n = N.annees.length, pas = L / n, large = Math.min(etroit ? 38 : 64, pas * 0.7), hUtile = H - haut - bas;
    var s = svg('svg', { viewBox: '0 0 ' + L + ' ' + H, role: 'group', 'aria-label': 'Les chapitres de chaque année, empilés' + ou
      + '. Flèches gauche et droite : année ; haut et bas : chapitre ; Entrée : choisir.' });
    s.appendChild(motifs(prefixe));
    s.appendChild(svg('line', { class: 'axe', x1: 0, x2: L, y1: H - bas + 0.5, y2: H - bas + 0.5 }));
    var grille = [];   // grille[annee][segment] = élément focusable, pour les flèches
    N.annees.forEach(function (a, i) {
      var cx = pas * i + pas / 2, y = H - bas;
      var col = [];
      s.appendChild(svg('text', { class: 'an', x: cx, y: H - bas + 16, 'text-anchor': 'middle' }, String(a)));
      if (N.sansSujet[a] || !somme[a]) {
        s.appendChild(svg('text', { class: 'sans', x: cx, y: H - bas - 6, 'text-anchor': 'middle' }, N.sansSujet[a] ? 'pas de sujet' : '0'));
        grille.push(col);
        return;
      }
      var hBarre = o.mesure === 'part' ? hUtile : Math.round(hUtile * somme[a] / maxSomme);
      segs.forEach(function (sg, k) {
        var v = sg.parAnnee[a];
        if (!v) return;
        var h = hBarre * v / somme[a];
        y -= h;
        var g = svg('g', { class: 'seg', role: 'button', tabindex: '-1', 'aria-label': detail(sg, a) });
        g.appendChild(svg('title', null, detail(sg, a)));
        g.appendChild(svg('rect', { class: 'seg-fond', x: cx - large / 2, y: y, width: large, height: h, fill: 'url(#' + prefixe + sg.motif + ')' }));
        if (h >= 15) {
          var txt = o.mesure === 'part' ? valeur(sg, a) + ' %' : String(v);
          var lt = txt.length * 7 + 6;
          g.appendChild(svg('rect', { class: 'seg-etiquette', x: cx - lt / 2, y: y + h / 2 - 7.5, width: lt, height: 15 }));
          g.appendChild(svg('text', { class: 'seg-val', x: cx, y: y + h / 2 + 4, 'text-anchor': 'middle' }, txt));
        }
        g.addEventListener('click', function () { choisir(sg); });
        g.addEventListener('keydown', function (e) {
          var ia = i, ik = col.indexOf(g), cible = null;
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choisir(sg); return; }
          if (e.key === 'ArrowUp') cible = col[ik + 1];
          else if (e.key === 'ArrowDown') cible = col[ik - 1];
          else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
            var pasA = e.key === 'ArrowRight' ? 1 : -1;
            for (var j = ia + pasA; j >= 0 && j < grille.length && !cible; j += pasA) {
              if (grille[j].length) cible = grille[j][Math.min(ik, grille[j].length - 1)];
            }
          }
          if (cible) { e.preventDefault(); g.setAttribute('tabindex', '-1'); cible.setAttribute('tabindex', '0'); cible.focus(); }
        });
        s.appendChild(g);
        col.push(g);
      });
      s.appendChild(svg('text', { class: 'val', x: cx, y: y - 6, 'text-anchor': 'middle' }, N.parAnnee[a] + ' ex.'));
      grille.push(col);
    });
    for (var j = 0; j < grille.length; j++) if (grille[j].length) { grille[j][0].setAttribute('tabindex', '0'); break; }

    /* La légende, à côté : dans l'ordre de la pile (le haut de la liste = le haut de la barre) */
    var leg = el('ul', { class: 'histo-cles', 'aria-label': 'Légende : un motif par chapitre' });
    segs.slice().reverse().forEach(function (sg) {
      var echantillon = svg('svg', { viewBox: '0 0 22 16', width: 22, height: 16, 'aria-hidden': 'true', focusable: 'false' });
      echantillon.appendChild(svg('rect', { class: 'seg-fond', x: 0.5, y: 0.5, width: 21, height: 15, fill: 'url(#' + prefixe + sg.motif + ')' }));
      var b = el('button', { type: 'button', class: 'histo-cle' }, [echantillon,
        el('span', { class: 'histo-cle-texte' }, [el('span', { class: 'histo-cle-titre' }, sg.titre), el('span', { class: 'nb' }, ' · ' + sg.total)])]);
      b.setAttribute('aria-label', sg.titre + ' : ' + sg.total + (sg.autres ? '. Voir chaque chapitre.' : '. Choisir ce chapitre.'));
      b.addEventListener('click', function () { choisir(sg); });
      leg.appendChild(el('li', null, b));
    });
    var cadre = el('div', { class: 'histo-empile' }, [el('div', { class: 'histo-empile-dessin' }, s), leg]);
    var expl = o.mesure === 'part'
      ? 'Chaque barre fait 100 % : la part de chaque chapitre parmi les chapitres classés cette année-là. Un exercice qui porte sur plusieurs chapitres compte dans chacun ; au-dessus de la barre, le nombre d\'exercices de l\'année (« ex. »).'
      : 'Chaque segment : le nombre d\'exercices de l\'année classés dans ce chapitre. Un exercice qui porte sur plusieurs chapitres compte dans chacun : la barre est donc plus haute que le nombre d\'exercices de l\'année, écrit au-dessus (« ex. »).';
    return el('div', null, [cadre, el('p', { class: 'histo-legende' }, expl + ' Les ' + gardes.length + ' chapitres les plus fréquents'
      + (reste.length ? ', puis les ' + reste.length + ' autres réunis' : '') + ', dans le même ordre chaque année. Un segment ou la légende choisit un chapitre ;'
      + ' les flèches parcourent les segments au clavier.')]);
  }

  /* Le graphique complet. o : { el, chapitres: [{id, titre}], nombres (compter), mesure, regions: [noms],
     regionsChoisies, choixChapitre (id ou ''), anneesChoisies, texteChapitre(id), source,
     surChapitre(id), surRegion(nom), surMesure(m), surBarre(id, annee) } */
  function dessiner(o) {
    injecterStyle();
    var el = o.el, N = o.nombres;
    var bloc = el('section', { class: 'histo', 'aria-labelledby': 'histo-titre', 'data-total': String(N.total) });
    bloc.appendChild(el('h2', { id: 'histo-titre' }, 'Les chapitres au bac, année par année'));

    /* Les réglages : ce sont les filtres de la page (chapitre, région), pas un second jeu */
    var reglages = el('div', { class: 'histo-reglages' });
    var selC = el('select', { id: 'histo-chapitre' });
    selC.appendChild(el('option', { value: '', selected: o.choixChapitre === '' ? true : null }, 'Tous les chapitres'));
    if (o.choixChapitre === '*') selC.appendChild(el('option', { value: '*', selected: true, disabled: true }, 'Plusieurs chapitres (filtres)'));
    o.chapitres.forEach(function (c) {
      selC.appendChild(el('option', { value: c.id, selected: o.choixChapitre === c.id ? true : null }, c.titre));
    });
    selC.addEventListener('change', function () { o.surChapitre(selC.value); });
    reglages.appendChild(el('label', { for: 'histo-chapitre' }, ['Chapitre', selC]));
    var selR = el('select', { id: 'histo-region' });
    selR.appendChild(el('option', { value: '', selected: o.regionsChoisies.length ? null : true }, 'Toutes les régions'));
    if (o.regionsChoisies.length > 1) selR.appendChild(el('option', { value: '*', selected: true, disabled: true }, 'Plusieurs régions (filtres)'));
    o.regions.forEach(function (r) {
      selR.appendChild(el('option', { value: r, selected: o.regionsChoisies.length === 1 && o.regionsChoisies[0] === r ? true : null }, r));
    });
    selR.addEventListener('change', function () { o.surRegion(selR.value); });
    reglages.appendChild(el('label', { for: 'histo-region' }, ['Région', selR]));
    var mode = el('div', { class: 'mode', role: 'group', 'aria-label': 'Ce que mesurent les barres' });
    [['nombre', 'Nombre'], ['part', 'Part de l\'année']].forEach(function (m) {
      var b = el('button', { type: 'button', class: 'mode-btn', 'aria-pressed': o.mesure === m[0] ? 'true' : 'false' }, m[1]);
      b.addEventListener('click', function () { o.surMesure(m[0]); });
      mode.appendChild(b);
    });
    reglages.appendChild(el('div', { class: 'histo-mesure' }, [el('span', null, 'Barres'), mode]));
    bloc.appendChild(reglages);

    var ou = o.regionsChoisies.length ? ' (' + o.regionsChoisies.join(', ') + ')' : '';
    var series = N.series;
    var seul = series.length === 1 ? series[0] : null;
    var totalAnnees = 0;
    N.annees.forEach(function (a) { totalAnnees += N.parAnnee[a]; });

    if (!totalAnnees) {
      bloc.appendChild(el('p', { class: 'histo-vide', role: 'status' }, 'Aucun exercice avec ces filtres' + ou + '.'));
      bloc.appendChild(el('p', { class: 'histo-source' }, o.source));
      return bloc;
    }

    function etiquette(s, a) {
      if (N.sansSujet[a]) return a + ' : pas de sujet' + ou;
      return a + ' : ' + s.parAnnee[a] + ' exercice' + (s.parAnnee[a] > 1 ? 's' : '') + ' sur ' + N.parAnnee[a]
        + ' (' + part(s.parAnnee[a], N.parAnnee[a]) + ' %). Afficher ces exercices.';
    }

    if (seul) {
      var titre = o.texteChapitre(seul.id);
      bloc.appendChild(el('p', { class: 'histo-resume', role: 'status' }, [el('strong', null, titre + ou + ' : '),
        seul.total ? seul.total + ' exercice' + (seul.total > 1 ? 's' : '') + ' de ' + N.annees[0] + ' à ' + N.annees[N.annees.length - 1]
          + ', sur ' + totalAnnees + '.' : 'aucun exercice de ' + N.annees[0] + ' à ' + N.annees[N.annees.length - 1] + '.']));
      if (!seul.total) {
        bloc.appendChild(el('p', { class: 'histo-vide' }, 'Aucun exercice de ce chapitre' + ou + ' : le graphique reste à zéro.'));
      }
      var max = 0;
      N.annees.forEach(function (a) {
        max = Math.max(max, o.mesure === 'part' ? part(seul.parAnnee[a], N.parAnnee[a]) : N.parAnnee[a]);
      });
      bloc.appendChild(barres({ annees: N.annees, valeurs: seul.parAnnee, surAnnee: N.parAnnee, sansSujet: N.sansSujet, mesure: o.mesure,
        max: o.mesure === 'part' ? Math.max(max, 1) : max, grand: true, choisie: o.anneesChoisies.length === 1 ? +o.anneesChoisies[0] : null,
        titre: 'Exercices de « ' + titre + ' » par année', clic: function (a) { o.surBarre(seul.id, a); },
        etiquette: function (a) { return etiquette(seul, a); } }));
      bloc.appendChild(el('p', { class: 'histo-legende' }, o.mesure === 'part'
        ? 'Chaque barre : la part des exercices de l\'année qui portent sur ce chapitre (« sur » : le nombre d\'exercices de l\'année). Un clic sur une barre montre ses exercices dans la liste.'
        : 'Barre pleine : les exercices de ce chapitre ; cadre en pointillés et « sur » : tous les exercices de l\'année. Un clic sur une barre montre ses exercices dans la liste.'));
    } else {
      bloc.appendChild(el('p', { class: 'histo-resume', role: 'status' }, [el('strong', null, totalAnnees + ' exercices' + ou), ' de '
        + N.annees[0] + ' à ' + N.annees[N.annees.length - 1] + ' : '
        + N.annees.map(function (a) { return a + ' : ' + (N.sansSujet[a] ? 'pas de sujet' : N.parAnnee[a]); }).join(' · ') + '.']));
      bloc.appendChild(empile(o, N, series, ou));
      var grille = el('details', { class: 'histo-chaque', open: grilleOuverte ? true : null });
      grille.addEventListener('toggle', function () { grilleOuverte = grille.open; });
      grille.appendChild(el('summary', null, 'Voir chaque chapitre, année par année (' + series.filter(function (s) { return s.total; }).length + ')'));
      var maxG = 0;
      series.forEach(function (s) {
        N.annees.forEach(function (a) { maxG = Math.max(maxG, o.mesure === 'part' ? part(s.parAnnee[a], N.parAnnee[a]) : s.parAnnee[a]); });
      });
      var ul = el('ul', { class: 'histo-grille' });
      var nulles = series.filter(function (s) { return !s.total; });
      series.filter(function (s) { return s.total; }).sort(function (a, b) { return b.total - a.total || 0; }).forEach(function (s) {
        var li = el('li', { class: 'histo-panneau' });
        var b = el('button', { type: 'button', 'aria-label': o.texteChapitre(s.id) + ' : ' + s.total + ' exercices. Choisir ce chapitre.' },
          [o.texteChapitre(s.id), el('span', { class: 'nb' }, ' · ' + s.total)]);
        b.addEventListener('click', function () { o.surChapitre(s.id); });
        li.appendChild(el('h3', null, b));
        li.appendChild(barres({ annees: N.annees, valeurs: s.parAnnee, surAnnee: N.parAnnee, sansSujet: N.sansSujet, mesure: o.mesure,
          max: Math.max(maxG, 1), grand: false, clic: function (a) { o.surBarre(s.id, a); }, etiquette: function (a) { return etiquette(s, a); } }));
        ul.appendChild(li);
      });
      if (ul.childNodes.length) grille.appendChild(ul);
      if (nulles.length) {
        var p0 = el('p', { class: 'histo-legende' }, [el('strong', null, 'Aucun exercice' + ou + ' : ')]);
        nulles.forEach(function (s, i) {
          if (i) p0.appendChild(global.document.createTextNode(', '));
          var b0 = el('button', { type: 'button', class: 'lien-bouton' }, o.texteChapitre(s.id));
          b0.addEventListener('click', function () { o.surChapitre(s.id); });
          p0.appendChild(b0);
        });
        p0.appendChild(global.document.createTextNode('.'));
        grille.appendChild(p0);
      }
      grille.appendChild(el('p', { class: 'histo-legende' }, 'Un petit histogramme par chapitre, tous à la même échelle, du plus fréquent au moins fréquent ; '
        + 'le nombre écrit sur chaque barre est ' + (o.mesure === 'part' ? 'la part des exercices de l\'année.' : 'le nombre d\'exercices.')
        + ' « – » : pas de sujet cette année-là. Un exercice qui porte sur plusieurs chapitres compte une fois dans chacun. '
        + 'Le titre d\'un chapitre le choisit ; une barre montre ses exercices dans la liste.'));
      bloc.appendChild(grille);
    }

    /* Le tableau de données équivalent, pour le clavier et les lecteurs d'écran */
    var t = el('table');
    t.appendChild(el('caption', { class: 'invisible' }, 'Nombre d\'exercices par chapitre et par année' + ou));
    t.appendChild(el('thead', null, el('tr', null, [el('th', { scope: 'col' }, 'Chapitre')].concat(N.annees.map(function (a) {
      return el('th', { scope: 'col' }, String(a));
    })).concat([el('th', { scope: 'col' }, 'Total')]))));
    var tb = el('tbody');
    tb.appendChild(el('tr', null, [el('th', { scope: 'row' }, 'Exercices de l\'année')].concat(N.annees.map(function (a) {
      return el('td', null, N.sansSujet[a] ? 'pas de sujet' : String(N.parAnnee[a]));
    })).concat([el('td', null, String(totalAnnees))])));
    series.forEach(function (s) {
      tb.appendChild(el('tr', null, [el('th', { scope: 'row' }, o.texteChapitre(s.id))].concat(N.annees.map(function (a) {
        if (N.sansSujet[a]) return el('td', null, '–');
        var txt = o.mesure === 'part' ? s.parAnnee[a] + ' (' + part(s.parAnnee[a], N.parAnnee[a]) + ' %)' : String(s.parAnnee[a]);
        if (!s.parAnnee[a]) return el('td', null, txt);
        var b = el('button', { type: 'button', 'aria-label': o.texteChapitre(s.id) + ', ' + etiquette(s, a) }, txt);
        b.addEventListener('click', function () { o.surBarre(s.id, a); });
        return el('td', null, b);
      })).concat([el('td', null, String(s.total))])));
    });
    t.appendChild(tb);
    bloc.appendChild(el('details', null, [el('summary', null, 'Le tableau des données'), el('div', { class: 'histo-tableau-cadre' }, t)]));
    bloc.appendChild(el('p', { class: 'histo-source' }, o.source));
    return bloc;
  }

  var Histo = { region: region, trierRegions: trierRegions, compter: compter, segments: segments, part: part, dessiner: dessiner, SUJETS_ZERO: SUJETS_ZERO };
  if (typeof module !== 'undefined' && module.exports) module.exports = Histo;
  else global.AnnalesHistogramme = Histo;
})(typeof window !== 'undefined' ? window : this);
