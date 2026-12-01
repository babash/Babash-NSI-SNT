#!/usr/bin/env node
/* Tests de l'histogramme des annales (T189) : les nombres de assets/annales-histogramme.js, calculés sur les vraies
   données, égalent ceux de scripts/annales_histogramme.py (deux calculs indépendants), pour chaque chapitre, chaque
   région et chaque année ; la règle des régions est la même des deux côtés ; les cas vides ne cassent rien.

   Usage (depuis la racine du dépôt) :  node scripts/tests/test_annales_histogramme.js [DOSSIER_DU_DEPOT]
   Code de retour : 0 si tous les cas passent, 1 sinon. Node et Python 3, sans dépendance. */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const racine = path.resolve(process.argv[2] || path.join(__dirname, '..', '..'));
const H = require(path.join(racine, 'assets', 'annales-histogramme.js'));
const lire = (...c) => JSON.parse(fs.readFileSync(path.join(racine, 'donnees', ...c), 'utf8'));
const py = JSON.parse(execFileSync('python3', ['-I', '-B', path.join(racine, 'scripts', 'annales_histogramme.py'), '--json', '--racine', racine], { encoding: 'utf8' }));

let n = 0, echecs = 0;
function cas(titre, ok, detail) {
  n++;
  if (ok) { if (process.env.BAVARD) console.log('  ok     ' + titre); }
  else { echecs++; console.log('  ÉCHEC  ' + titre + (detail ? '\n         ' + detail : '')); }
}

/* Les exercices, préparés comme la page les prépare (assets/annales.js, preparer) */
const annales = lire('annales', 'annales-bac-nsi.json');
const classes = lire('annales', 'notions-par-exercice.json');
const ids = classes.chapitres.map(c => c.id);
const ex = [];
annales.epreuve_ecrite.sujets.forEach(s => (s.exercices || []).forEach(x => {
  const c = classes.exercices[s.id + '#' + x.n];
  ex.push({ sujet: s, chapitres: c ? c.chapitres.map(k => k.chapitre).filter(k => ids.includes(k)) : [] });
}));
const valeurs = x => x.chapitres.length ? x.chapitres : ['a-classer'];
const tous = ids.concat('a-classer');

console.log('Régions');
const centres = [...new Set(annales.epreuve_ecrite.sujets.map(s => s.centre))];
const regionsJs = H.trierRegions([...new Set(centres.map(H.region))]);
cas('les mêmes régions, dans le même ordre, que le script Python', JSON.stringify(regionsJs) === JSON.stringify(py.regions),
  JSON.stringify(regionsJs) + ' / ' + JSON.stringify(py.regions));
cas('« Métropole (remplacement) » est en Métropole', H.region('Métropole (remplacement)') === 'Métropole');
cas('« Sujet 0 (format 2023) » est dans les sujets zéro', H.region('Sujet 0 (format 2023)') === 'Sujets zéro');
cas('« La Réunion et Mayotte » reste entière', H.region('La Réunion et Mayotte') === 'La Réunion et Mayotte');

console.log('Toutes les régions');
let N = H.compter(ex, ex, tous, valeurs, []);
cas('les années', JSON.stringify(N.annees) === JSON.stringify(py.annees));
N.annees.forEach(a => cas('exercices de ' + a, N.parAnnee[a] === py.exercices[a], N.parAnnee[a] + ' / ' + py.exercices[a]));
N.series.forEach(s => N.annees.forEach(a => cas(s.id + ' ' + a, s.parAnnee[a] === py.par_chapitre[s.id][a], s.parAnnee[a] + ' / ' + py.par_chapitre[s.id][a])));
cas('tout exercice compte au moins une fois (à classer compris)', N.total === ex.length, N.total + ' / ' + ex.length);
const somme = N.series.reduce((t, s) => t + s.total, 0);
cas('les séries comptent un exercice une fois par chapitre (somme > exercices)', somme >= ex.length);

console.log('Chaque région, chaque chapitre');
py.regions.forEach(r => {
  const base = ex.filter(x => H.region(x.sujet.centre) === r);
  const M = H.compter(ex, base, tous, valeurs, [r]);
  M.annees.forEach(a => {
    cas(r + ' ' + a + ' : exercices', M.parAnnee[a] === py.exercices_par_region[r][a]);
    cas(r + ' ' + a + ' : « pas de sujet » si et seulement si aucun sujet', !!M.sansSujet[a] === (py.sujets_par_region[r][a] === 0));
  });
  M.series.forEach(s => M.annees.forEach(a => cas(r + ' ' + s.id + ' ' + a, s.parAnnee[a] === py.par_chapitre_region[s.id][r][a])));
  /* Un chapitre seul : le total du graphique égale le nombre d'exercices que la liste montre (chapitre et région filtrés) */
  tous.forEach(c => {
    const un = H.compter(ex, base, [c], valeurs, [r]);
    const liste = base.filter(x => valeurs(x).includes(c)).length;
    cas(r + ' / ' + c + ' : total du graphique = liste', un.total === liste, un.total + ' / ' + liste);
  });
});

console.log('Barre empilée');
[[], ...py.regions.map(r => [r])].forEach(rs => {
  const base = rs.length ? ex.filter(x => rs.includes(H.region(x.sujet.centre))) : ex;
  const M = H.compter(ex, base, tous, valeurs, rs);
  const S = H.segments(M.series, M.annees);
  const nom = rs[0] || 'toutes les régions';
  cas(nom + ' : 8 segments au plus', S.segments.length <= 8, S.segments.length);
  M.annees.forEach(a => {
    const pile = S.segments.reduce((t, s) => t + s.parAnnee[a], 0);
    const chap = M.series.reduce((t, s) => t + s.parAnnee[a], 0);
    cas(nom + ' ' + a + ' : la pile compte chaque classement une fois (autres compris)', pile === chap, pile + ' / ' + chap);
    cas(nom + ' ' + a + ' : la pile atteint au moins le nombre d\'exercices', pile >= M.parAnnee[a]);
  });
  const t = S.gardes.map(s => s.total);
  cas(nom + ' : les plus fréquents d\'abord', t.every((v, i) => !i || t[i - 1] >= v) && S.reste.every(s => s.total <= (t[t.length - 1] || 0)));
});

console.log('Cas vides');
const vide = H.compter(ex, [], tous, valeurs, ['Liban']);
cas('aucun exercice : des zéros, pas d\'erreur', vide.total === 0 && vide.annees.every(a => vide.parAnnee[a] === 0));
cas('part sans exercice : 0, pas NaN', H.part(0, 0) === 0 && H.part(1, 3) === 33);

console.log('\n' + n + ' cas, ' + echecs + ' échec(s)');
process.exit(echecs ? 1 : 0);
