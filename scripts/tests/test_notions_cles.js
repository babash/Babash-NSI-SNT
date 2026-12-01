#!/usr/bin/env node
/* Tests des notions clés (T171, prototype) : assets/notions-cles.js avec les vrais référentiels
   (thésaurus, programmes, donnees/referentiels/notions-cles.json) et des fiches fabriquées.

   Usage (depuis la racine du dépôt) :  node scripts/tests/test_notions_cles.js [DOSSIER_DU_DEPOT]
   Code de retour : 0 si tous les cas passent, 1 sinon. Node seul, sans dépendance. */
'use strict';
const fs = require('fs');
const path = require('path');

const racine = path.resolve(process.argv[2] || path.join(__dirname, '..', '..'));
const NC = require(path.join(racine, 'assets', 'notions-cles.js'));
const lire = (...c) => JSON.parse(fs.readFileSync(path.join(racine, 'donnees', ...c), 'utf8'));

let n = 0, echecs = 0;
function cas(titre, ok, detail) {
  n++;
  if (ok) console.log('  ok     ' + titre);
  else { echecs++; console.log('  ÉCHEC  ' + titre + (detail ? '\n         ' + detail : '')); }
}

const nc = lire('referentiels', 'notions-cles.json');
const FICHES = [
  { id: 'abr-td', titre: 'TD sur les ABR', niveaux: ['terminale'], enseignements: ['nsi'], types: ['td'], origine: 'ma-creation',
    notions: { travaillees: ['donnees.arbre.abr'] } },
  { id: 'abr-bac', titre: 'TD type bac : les ABR', niveaux: ['terminale'], enseignements: ['nsi'], types: ['td'], origine: 'ma-creation',
    mots_cles: ['type bac'], notions: { travaillees: ['donnees.arbre.abr'] } },
  { id: 'arbre-quiz', titre: 'Cours-quiz arbres', niveaux: ['terminale'], enseignements: ['nsi'], types: ['exerciseur'], origine: 'ma-creation',
    mots_cles: ['cours-quiz'], notions: { travaillees: ['donnees.arbre'] } },
  { id: 'arbre-externe', titre: 'Un visualiseur', niveaux: ['terminale'], enseignements: ['nsi'], types: ['outil-classe'], origine: 'externe',
    notions: { travaillees: ['donnees.arbre'] } },
  { id: 'arbre-prerequis', titre: 'Graphes', niveaux: ['terminale'], enseignements: ['nsi'], types: ['tp'], origine: 'ma-creation',
    notions: { travaillees: ['donnees.graphe'], prerequises: ['donnees.arbre'] } },
  { id: 'arbre-premiere', titre: 'Arborescence', niveaux: ['premiere'], enseignements: ['nsi'], types: ['td'], origine: 'ma-creation',
    notions: { travaillees: ['donnees.arbre'] } },
  { id: 'rip', titre: 'RIP', niveaux: ['terminale'], enseignements: ['nsi'], types: ['evaluation'], origine: 'ma-creation',
    notions: { travaillees: ['reseau.routage.rip'] } },
  { id: 'cybercase', titre: 'CyberCase', niveaux: ['terminale'], enseignements: ['nsi'], types: ['jeu'], origine: 'externe',
    notions: { travaillees: ['donnees.bdd.sql.interrogation'] } },
  { id: 'snt-photo', titre: 'Photo', niveaux: ['seconde'], enseignements: ['snt'], types: ['tp'], origine: 'ma-creation',
    programme: ['snt-2019.photographie.pixels'], notions: { travaillees: [] } }
];
const bib = {
  referentiels: {
    notions: lire('referentiels', 'notions.json'),
    programmes: lire('referentiels', 'programmes.json').programmes,
    notions_cles: nc
  },
  ressources: FICHES
};
const c = NC.preparer(bib);
const par = {};
FICHES.forEach(f => { par[f.id] = f; });

console.log('Appartenance');
cas('une ABR relève d\'« ABR » et d\'« Arbres » (notion plus étroite)', c.clesDe['abr-td'].includes('terminale:abr') && c.clesDe['abr-td'].includes('terminale:arbres'));
cas('« Arbres » ne prend pas une ABR pour la seule notion « Arbres » à l\'envers', !c.clesDe['arbre-quiz'].includes('terminale:abr'));
cas('une notion prérequise ne compte pas', !c.clesDe['arbre-prerequis'].includes('terminale:arbres'));
cas('le niveau compte : une ressource de première n\'est pas dans les notions du bac', !c.clesDe['arbre-premiere'].some(k => k.startsWith('terminale:')));
cas('RIP relève de « Routage »', c.clesDe.rip.includes('terminale:routage'));
cas('en seconde, le programme suffit (Photographie numérique)', c.clesDe['snt-photo'].includes('seconde:snt-photographie'));

console.log('Étapes');
const L = c.liste('terminale');
cas('cours-quiz', c.etape(par['arbre-quiz'], 'terminale', L) === 'cours-quiz');
cas('TD type bac avant TD', c.etape(par['abr-bac'], 'terminale', L) === 'td-bac');
cas('TD', c.etape(par['abr-td'], 'terminale', L) === 'td');
cas('contrôle', c.etape(par.rip, 'terminale', L) === 'controle');
cas('ressource externe : « Ailleurs sur le web » (C13)', c.etape(par['arbre-externe'], 'terminale', L) === 'ailleurs');
cas('exception du niveau (CyberCase en terminale) : à son étape', c.etape(par.cybercase, 'terminale', L) === 'tp-activites');

console.log('Lecture d\'une recherche');
function lu(q, attendu, niveaux) {
  const r = c.lire(q);
  const ok = JSON.stringify(r.cles) === JSON.stringify(attendu) && (!niveaux || JSON.stringify(r.niveaux) === JSON.stringify(niveaux));
  cas('« ' + q + ' » → ' + attendu.join(', ') + (niveaux ? ' ; niveau ' + niveaux.join(', ') : ''), ok, JSON.stringify(r));
}
lu('arbre binaire de recherche', ['terminale:abr']);
lu('ABR', ['terminale:abr']);
lu('arbres terminale', ['terminale:arbres'], ['terminale']);
lu('de quoi travailler les arbres en terminale', ['terminale:arbres'], ['terminale']);
lu('exercice type bac routage', ['terminale:routage']);
lu('RIP', ['terminale:routage']);
lu('POO', ['terminale:poo']);
lu('programmation dynamique', ['terminale:prog-dynamique']);
lu('dictionnaires 1re', ['premiere:dictionnaires'], ['premiere']);
lu('web', ['premiere:web', 'seconde:snt-web']);
cas('« type bac » est repéré', c.lire('exercice type bac routage').bac === true);
cas('« terminal » (Linux) n\'est pas le niveau terminale', c.lire('terminal linux').niveaux.length === 0);
cas('la recherche sans ses mots de niveau', c.sansNiveaux('arbres Terminale') === 'arbres' && c.sansNiveaux('terminale') === 'terminale');
cas('« root » (anglais) ne mène pas aux arbres', !c.lire('root').cles.includes('terminale:arbres'));

console.log('\n' + n + ' cas, ' + echecs + ' échec(s)');
process.exit(echecs ? 1 : 0);
