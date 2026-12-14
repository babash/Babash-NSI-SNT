#!/usr/bin/env node
/* Tests des notions clés (T171, T325) : assets/notions-cles.js avec les vrais référentiels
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
  { id: 'arbre-quiz', titre: 'QuizzNSI : cours-quizz « Arbres »', niveaux: ['terminale'], enseignements: ['nsi'], types: ['cours', 'quizz'], origine: 'ma-creation',
    notions: { travaillees: ['donnees.arbre'] } },
  { id: 'qcm-arbres', titre: 'QCM Pronote : arbres', niveaux: ['terminale'], enseignements: ['nsi'], types: ['qcm-pronote'], origine: 'ma-creation',
    notions: { travaillees: ['donnees.arbre'] } },
  { id: 'fiche-arbres', titre: 'Les arbres binaires', niveaux: ['terminale'], enseignements: ['nsi'], types: ['fiche'], origine: 'collegue',
    notions: { travaillees: ['donnees.arbre'] } },
  { id: 'escape', titre: 'Escape game', niveaux: ['terminale'], enseignements: ['nsi'], types: ['escape-game', 'jeu'], origine: 'ma-creation',
    notions: { travaillees: ['donnees.arbre'] } },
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
/* La mise en avant est décidée par la page (MISES_EN_AVANT d'assets/bibliotheque.js) : on la lit ici comme elle */
const js = fs.readFileSync(path.join(racine, 'assets', 'bibliotheque.js'), 'utf8');
const MISES = {};
(js.match(/var MISES_EN_AVANT = \{([\s\S]*?)\};/) || [, ''])[1].replace(/(\w+): \[([^\]]*)\]/g, (_, niv, ids) => {
  MISES[niv] = (ids.match(/'([^']+)'/g) || []).map(x => x.slice(1, -1));
});
const enAvant = (f, niv) => ['ma-creation', 'collegue'].includes(f.origine) || (MISES[niv] || []).includes(f.id);
const etape = (id, niv) => c.etape(par[id], enAvant(par[id], niv || 'terminale'));
cas('les exceptions de la page sont lues (Terminus et CyberCase en terminale)', (MISES.terminale || []).includes('cybercase'), JSON.stringify(MISES));
cas('cours-quizz (types Cours et Quizz)', etape('arbre-quiz') === 'cours-quiz');
cas('QCM Pronote : « Réviser »', etape('qcm-arbres') === 'revisions');
cas('TD type bac avant TD', etape('abr-bac') === 'td-bac');
cas('TD', etape('abr-td') === 'td');
cas('fiche d\'un·e collègue : à son étape (mise en avant, T218)', etape('fiche-arbres') === 'fiches');
cas('escape game : « TP et activités »', etape('escape') === 'tp-activites');
cas('contrôle', etape('rip') === 'controle');
cas('ressource externe : « Ailleurs sur le web » (C13)', etape('arbre-externe') === 'ailleurs');
cas('exception du niveau (CyberCase en terminale) : à son étape', etape('cybercase') === 'tp-activites');
cas('CyberCase n\'est pas une exception en seconde', etape('cybercase', 'seconde') === 'ailleurs');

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
lu('arbres', ['terminale:arbres']);
lu('routage', ['terminale:routage']);
lu('dictionnaires', ['terminale:dictionnaires', 'premiere:dictionnaires']);
lu('chiffrement', ['terminale:securisation']);

console.log('Le référentiel (décisions du 1/12)');
const tle = nc.listes.find(x => x.id === 'terminale');
const arbres = tle.notions_cles.find(k => k.id === 'arbres');
cas('« Arbres » réunit arbres et ABR : une ressource ABR seule est dans « Arbres »', c.clesDe['abr-td'].includes('terminale:arbres'));
cas('« Arbres » compte les exercices des chapitres arbres et abr', JSON.stringify(arbres.annales) === JSON.stringify(['arbres', 'abr']));
cas('ABR reste une pastille', tle.notions_cles.some(k => k.id === 'abr' && !k.repli));
cas('les notions rares sont repliées (mise au point, modularité, paradigmes, calculabilité, systèmes sur puce, histoire)',
  ['mise-au-point', 'modularite', 'paradigmes', 'calculabilite', 'soc', 'histoire-tle'].every(id => tle.notions_cles.find(k => k.id === id).repli));
cas('aucun numéro de chapitre dans un libellé', nc.listes.every(Lx => Lx.notions_cles.every(k => !/chapitre\s*\d/i.test(k.court + ' ' + k.libelle))));
cas('aucune liste de mises en avant dans le référentiel (une seule liste : assets/bibliotheque.js)', nc.listes.every(Lx => !('mises_en_avant' in Lx)));

/* T404 : la liste validée par l'enseignant le 14/12/2026 (« Publier telle quelle »), mot pour mot et dans l'ordre */
console.log('La liste validée le 14/12');
const VALIDEE = {
  terminale: { titre: 'Notions du bac',
    rangee: ['POO', 'Dictionnaires', 'Piles et files', 'Arbres', 'ABR', 'Graphes', 'SQL', 'Processus', 'Routage', 'Chiffrement',
      'Récursivité', 'Diviser pour régner', 'Programmation dynamique', 'Recherche textuelle'],
    repli: ['Mise au point', 'Modularité', 'Paradigmes', 'Calculabilité', 'Systèmes sur puce', 'Histoire'] },
  premiere: { titre: 'Notions clés',
    rangee: ['Binaire', 'Booléens', 'Tableaux', 'p-uplets', 'Dictionnaires', 'Données en table', 'Web', 'Architecture', 'Linux',
      'Réseau', 'Conditions et boucles', 'Fonctions', 'Tris', 'Dichotomie', 'Gloutons', 'k plus proches voisins'],
    repli: ['Flottants et texte', 'Variables', 'Chaînes de caractères', "Parcours d'un tableau", 'Complexité', 'Histoire'] },
  seconde: { titre: 'Les thèmes de SNT',
    rangee: ['Internet', 'Le Web', 'Réseaux sociaux', 'Données structurées', 'Localisation', 'Objets connectés',
      'Photographie numérique', 'Intelligence artificielle', 'Programmation'],
    repli: [] }
};
Object.keys(VALIDEE).forEach(id => {
  const Lx = nc.listes.find(x => x.id === id), V = VALIDEE[id];
  const r = Lx.notions_cles.filter(k => !k.repli).map(k => k.court), p = Lx.notions_cles.filter(k => k.repli).map(k => k.court);
  cas(id + ' : titre « ' + V.titre + ' »', Lx.titre === V.titre, Lx.titre);
  cas(id + ' : la rangée, mot pour mot et dans l\'ordre', JSON.stringify(r) === JSON.stringify(V.rangee), r.join(', '));
  cas(id + ' : les notions repliées, mot pour mot et dans l\'ordre', JSON.stringify(p) === JSON.stringify(V.repli), p.join(', '));
});

console.log('\n' + n + ' cas, ' + echecs + ' échec(s)');
process.exit(echecs ? 1 : 0);
