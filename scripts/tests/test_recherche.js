#!/usr/bin/env node
/* Tests du moteur de recherche (assets/recherche.js), avec le vrai thésaurus et des fiches fabriquées.

   Usage (depuis la racine du dépôt) :  node scripts/tests/test_recherche.js [DOSSIER_DU_DEPOT]
   Code de retour : 0 si tous les cas passent, 1 sinon. Node seul, sans dépendance. */
'use strict';
const fs = require('fs');
const path = require('path');

const racine = path.resolve(process.argv[2] || path.join(__dirname, '..', '..'));
const R = require(path.join(racine, 'assets', 'recherche.js'));
const notions = JSON.parse(fs.readFileSync(path.join(racine, 'donnees', 'referentiels', 'notions.json'), 'utf8'));
const valeurs = JSON.parse(fs.readFileSync(path.join(racine, 'donnees', 'referentiels', 'valeurs.json'), 'utf8'));

let n = 0, echecs = 0;
function cas(titre, ok, detail) {
  n++;
  if (ok) console.log('  ok     ' + titre);
  else { echecs++; console.log('  ÉCHEC  ' + titre + (detail ? '\n         ' + detail : '')); }
}

/* Des fiches fabriquées : champs de recherche et notions */
const FICHES = [
  ['boucles-for', { titre: 'Les boucles for en Python', resume: 'Répéter un nombre de fois connu avec range.' }],
  ['tant-que', { titre: 'Tant que : la boucle while', resume: 'Répéter tant qu\'une condition est vraie.' }],
  ['robot', { titre: 'Un robot qui avance', resume: 'Avancer jusqu\'au mur.' },
    { travaillees: ['prog.boucle.non-bornee'] }],
  ['sql', { titre: 'Bases de données et SQL', resume: 'Interroger une base avec SELECT et WHERE.' }],
  ['objets', { titre: 'Premiers pas', resume: 'Une voiture, sa couleur, sa vitesse.' }, { travaillees: ['prog.poo.classe'] }],
  ['dicho', { titre: 'Recherche dichotomique dans un tableau trié', presentation: 'On coupe en deux à chaque étape.' }],
  ['debranche', { titre: 'Le crêpier psychorigide', mots: ['Activité débranchée', 'Débranché'] }],
  ['reseau', { titre: 'Réseaux : TCP/IP et routage', bo: ['Protocole TCP/IP : paquets, routage des paquets'] }],
  ['journaux', { titre: 'Les journaux et les animaux', resume: 'Pluriels en -aux.' }],
];

function index() {
  const ix = new R.Index({ notions });
  ix.ajouterSynonymes(['types', 'usages', 'langages', 'roles'].flatMap(l => valeurs[l].map(v => [v.libelle].concat(v.alternatifs || []))));
  FICHES.forEach(([id, champs, nts]) => ix.ajouter(id, champs, nts));
  ix.preparer();
  return ix;
}
const ix = index();
const ids = q => ix.chercher(q).resultats.map(r => r.id);
const contient = (q, attendus) => { const t = ids(q); return attendus.every(a => t.includes(a)); };

console.log('Mots');
cas('« Boucles » et « boucle » ont la même racine', R.racine(R.normaliser('Boucles')) === R.racine(R.normaliser('boucle')));
cas('« données » et « donnée » ont la même racine', R.racine('donnees') === R.racine('donnee'));
cas('« réseaux » et « réseau » ont la même racine', R.racine(R.normaliser('Réseaux')) === R.racine(R.normaliser('réseau')));
cas('« journaux » et « journal » ont la même racine', R.racine('journaux') === R.racine('journal'));
cas('« class » garde son s', R.racine('class') === 'class');
cas('accents, majuscules et ligatures', R.normaliser('Œuvre ÉLÈVE Cœur') === 'oeuvre eleve coeur');
cas('découpage : apostrophe et ponctuation', R.decouper("l'algorithme, TCP/IP").map(x => x.forme).join(' ') === 'l algorithme tcp ip');
cas('distance : une lettre échangée compte 1', R.distance('dichotomie', 'dichotmoie', 2) === 1);

console.log('Recherche');
cas('« boucle » trouve for, while, et la fiche classée sans le mot', contient('boucle', ['boucles-for', 'tant-que', 'robot']),
    'trouvées : ' + ids('boucle'));
cas('« boucle » : les fiches qui écrivent le mot passent avant', ids('boucle').indexOf('robot') > ids('boucle').indexOf('boucles-for'));
cas('« while » trouve la boucle non bornée et la fiche classée sous elle', contient('while', ['tant-que', 'robot']), 'trouvées : ' + ids('while'));
cas('« while » ne trouve pas la boucle bornée seule', !ids('while').includes('boucles-for') || ids('while').indexOf('boucles-for') > 1);
cas('« BDD » trouve « Bases de données et SQL »', ids('BDD')[0] === 'sql', 'trouvées : ' + ids('BDD'));
cas('« base de donnée » (singulier) trouve SQL', ids('base de donnée')[0] === 'sql');
cas('« objets » trouve la fiche classée sous « classe et instance »', ids('objets').includes('objets'), 'trouvées : ' + ids('objets'));
cas('« POO » aussi', ids('POO').includes('objets'));
cas('début de mot : « dicho »', ids('dicho')[0] === 'dicho');
cas('libellé caché du thésaurus : « dicotomie »', ids('dicotomie').includes('dicho'), 'trouvées : ' + ids('dicotomie'));
const faute = ix.chercher('dichotomei');
cas('faute de frappe : « dichotomei » trouve la dichotomie', faute.resultats.length && faute.resultats[0].id === 'dicho');
cas('… et propose « dichotomie »', faute.suggestion && R.normaliser(faute.suggestion).startsWith('dichotom'), 'suggestion : ' + faute.suggestion);
cas('synonyme d\'une valeur : « sans ordinateur » trouve le débranché', ids('sans ordinateur').includes('debranche'), 'trouvées : ' + ids('sans ordinateur'));
cas('plusieurs mots : tous requis (« réseau tcp »)', JSON.stringify(ids('réseau tcp')) === '["reseau"]', 'trouvées : ' + ids('réseau tcp'));
const partiel = ix.chercher('routage python');
cas('aucune fiche n\'a tous les mots : résultats partiels signalés', partiel.partiel && partiel.resultats.length >= 2);
cas('mot vide seul : aucune clause', ix.chercher('de la').clauses.length === 0);
cas('mot inconnu : rien, et des suggestions proches', ix.chercher('xqzwv').resultats.length === 0 && Array.isArray(ix.suggestions('rezo')));
cas('« rezau » propose « réseau »', ix.suggestions('rezau').some(s => R.normaliser(s).startsWith('reseau')), 'suggestions : ' + ix.suggestions('rezau'));
cas('pluriels en -aux : « journal » trouve « journaux »', ids('journal').includes('journaux'));

console.log('Rôles des notions (décision du 13/11/2026)');
const ix3 = new R.Index({ notions });
ix3.ajouter('tri-travaille', { titre: 'Ranger des cartes' }, { travaillees: ['algo.tri.insertion'] });
ix3.ajouter('tri-prerequis', { titre: 'Une course de robots' }, { prerequises: ['algo.tri'] });
ix3.ajouter('tri-ancien', { titre: 'Un vieux classement' }, { enseignees: ['algo.tri'], evaluees: ['algo.tri'] });
ix3.preparer();
const ids3 = q => ix3.chercher(q).resultats.map(r => r.id);
cas('« tri » : la notion travaillée passe avant la notion prérequise', ids3('tri')[0] === 'tri-travaille' && ids3('tri').includes('tri-prerequis'),
    'trouvées : ' + ids3('tri'));
cas('les anciens rôles « enseignees » et « evaluees » ne sont plus lus', !ids3('tri').includes('tri-ancien'), 'trouvées : ' + ids3('tri'));

console.log('Texte des documents');
const ix2 = index();
ix2.ajouterTextes([{ ressource: 'robot', document: 0, texte: 'Exercice 3 : écrire une fonction récursive qui calcule la factorielle.' }]);
cas('un mot du document hébergé trouve la fiche', ix2.chercher('factorielle').resultats.map(r => r.id).includes('robot'));
const res = ix2.chercher('factorielle').resultats[0];
cas('… avec le champ « texte »', res && res.champs.includes('texte'));
cas('extrait autour du mot', (R.extrait(ix2.docs[ix2.parId.robot].textes[0].texte, res.trouves) || '').includes('factorielle'));

console.log('Surlignage');
const s = R.surligner('Les boucles for en Python', ix.chercher('boucle').resultats.find(r => r.id === 'boucles-for').trouves);
cas('« boucles » est surligné', s.some(x => x.marque && x.texte === 'boucles'), JSON.stringify(s));
cas('le texte est rendu tel quel', s.map(x => x.texte).join('') === 'Les boucles for en Python');
cas('les mots vides ne sont jamais surlignés', !R.surligner('la boucle de la page', ['la', 'boucl']).some(x => x.marque && x.texte === 'la'));

console.log('Un mot court déjà connu n\'est pas un début de mot (T218)');
{
  const ix3 = new R.Index({ notions });
  ix3.ajouter('bac', { titre: 'Sujets du bac' });
  ix3.ajouter('sauvegarde', { titre: 'Faire un backup' });
  ix3.ajouter('dichotomie', { titre: 'La dichotomie' });
  ix3.preparer();
  const ids = q => ix3.chercher(q).resultats.map(r => r.id);
  cas('« bac » ne trouve pas « backup »', ids('bac').join() === 'bac', ids('bac').join());
  cas('« dicho » trouve encore « dichotomie »', ids('dicho').includes('dichotomie'));
}

console.log('Pertinence des filtres (T218)');
{
  /* Des fiches fabriquées : niveaux, types, notions (les notions plus larges héritées sont dans « notions ») */
  const F = [
    { id: 'a-rare', niv: ['terminale'], type: ['td'], notion: ['arbre', 'abr'], propres: 1 },
    { id: 'b-large', niv: ['terminale'], type: ['td'], notion: ['arbre', 'abr', 'graphe', 'pile', 'file'], propres: 4 },
    { id: 'c-deux-niv', niv: ['premiere', 'terminale'], type: ['td', 'cours'], notion: ['arbre', 'abr'], propres: 1 },
    { id: 'd-sans', niv: ['seconde'], type: ['quiz'], notion: ['boucle'], propres: 1 },
    { id: 'e-graphe', niv: ['terminale'], type: ['quiz'], notion: ['graphe'], propres: 1 },
    { id: 'f-td', niv: ['seconde'], type: ['td'], notion: ['boucle'], propres: 1 },
  ];
  const filtres = [
    { id: 'niv', valeurs: f => f.niv },
    { id: 'type', valeurs: f => f.type },
    { id: 'notion', valeurs: f => f.notion, propres: f => f.propres },
  ];
  const P = new R.Pertinence(F, filtres);
  const ordre = (choisis, texte) => F.filter(f => Object.keys(choisis).every(k => choisis[k].some(v => filtres.find(x => x.id === k).valeurs(f).includes(v))))
    .map(f => ({ f, c: P.cle(f, choisis, texte && texte[f.id]) }))
    .sort((x, y) => R.comparerCles(x.c, y.c) || (x.f.id < y.f.id ? -1 : 1)).map(x => x.f.id);

  cas('idf : un critère rare pèse plus qu\'un critère répandu', P.idf('notion', 'graphe') > P.idf('niv', 'terminale'));
  cas('idf : toujours positif, même pour une valeur de presque toutes les fiches', P.idf('type', 'td') > 0);
  cas('idf : une valeur absente ne pèse rien', P.idf('notion', 'inconnue') === 0);
  cas('tf : à critères égaux, la fiche qui porte peu de notions passe devant',
    ordre({ notion: ['abr'] }).join() === 'a-rare,c-deux-niv,b-large', ordre({ notion: ['abr'] }).join());
  cas('tf : sur deux filtres, la fiche d\'un seul niveau passe devant celle de deux niveaux',
    ordre({ niv: ['terminale'], notion: ['abr'] }).join() === 'a-rare,c-deux-niv,b-large', ordre({ niv: ['terminale'], notion: ['abr'] }).join());
  const deux = ordre({ notion: ['abr', 'graphe'] });
  cas('plus de critères satisfaits ne fait jamais descendre : « abr » et « graphe » d\'abord', deux[0] === 'b-large', deux.join());
  /* Propriété, sur toutes les paires de toutes les combinaisons de deux critères : nombre plus grand → pas après */
  const valeurs = [['niv', 'terminale'], ['niv', 'seconde'], ['type', 'td'], ['type', 'quiz'], ['notion', 'abr'], ['notion', 'graphe'], ['notion', 'boucle']];
  let viol = [];
  valeurs.forEach(a => valeurs.forEach(b => {
    const ch = {}; [a, b].forEach(([k, v]) => { ch[k] = (ch[k] || []).concat(ch[k] && ch[k].includes(v) ? [] : [v]); });
    const cles = F.map(f => [f.id, P.cle(f, ch, null)]);
    cles.forEach(([i, x]) => cles.forEach(([j, y]) => { if (x.nombre > y.nombre && R.comparerCles(x, y) > 0) viol.push(i + '/' + j); }));
  }));
  cas('propriété : une fiche qui satisfait plus de critères n\'est jamais classée après (49 requêtes)', !viol.length, viol.slice(0, 5).join(' '));
  const t1 = ordre({ niv: ['terminale'] }), t2 = ordre({ niv: ['terminale'] });
  cas('stable : la même requête donne le même ordre', t1.join() === t2.join());
  cas('à égalité, la clé ne départage pas (0) : la page départage',
    R.comparerCles(P.cle(F[0], { type: ['td'] }), P.cle(F[5], { type: ['td'] })) === 0);
  const tx = { 'a-rare': { couverture: 1, score: 2, max: 8 }, 'c-deux-niv': { couverture: 1, score: 8, max: 8 } };
  cas('texte et filtres s\'ajoutent : un meilleur score de texte départage deux fiches de même nombre',
    ordre({ niv: ['terminale'] }, tx)[0] === 'c-deux-niv', ordre({ niv: ['terminale'] }, tx).join());
  cas('un mot trouvé compte comme un critère satisfait',
    P.cle(F[1], { niv: ['terminale'] }, { couverture: 1, score: 0.1, max: 8 }).nombre === 2);
  const sansB = P.cle(F[1], { notion: ['abr'] }), avecB = P.cle(F[1], { notion: ['abr'] }, null, 1.25);
  cas('bonus : multiplie le poids (×1,25), jamais le nombre de critères',
    avecB.nombre === sansB.nombre && Math.abs(avecB.valeur - 1.25 * sansB.valeur) < 1e-12);
  cas('bonus : une fiche bien plus ciblée passe encore devant une fiche avec bonus (« a-rare » sans, « b-large » avec)',
    R.comparerCles(P.cle(F[0], { notion: ['abr'] }), avecB) < 0);
  cas('bonus : il départage deux fiches proches (« c-deux-niv » avec bonus passe devant « a-rare » sans, sur Terminale + ABR)',
    R.comparerCles(P.cle(F[2], { niv: ['terminale'], notion: ['abr'] }, null, 1.25), P.cle(F[0], { niv: ['terminale'], notion: ['abr'] })) < 0);
  let violB = [];
  valeurs.forEach(a => valeurs.forEach(b => {
    const ch = {}; [a, b].forEach(([k, v]) => { ch[k] = (ch[k] || []).concat(ch[k] && ch[k].includes(v) ? [] : [v]); });
    const cles = F.map((f, i) => [f.id, P.cle(f, ch, null, i % 2 ? 1.25 : 1)]);
    cles.forEach(([i, x]) => cles.forEach(([j, y]) => { if (x.nombre > y.nombre && R.comparerCles(x, y) > 0) violB.push(i + '/' + j); }));
  }));
  cas('propriété avec bonus : plus de critères satisfaits ne fait jamais descendre', !violB.length, violB.slice(0, 5).join(' '));
  const th = new R.Thesaurus(notions);
  const feuilleTest = R.feuilles(['donnees.arbre', 'donnees.arbre.abr', 'algo.parcours'], id => th.ascendance(id));
  cas('valeurs propres : « arbres » et « ABR » comptent pour une', feuilleTest.join() === 'donnees.arbre.abr,algo.parcours', feuilleTest.join());
}

console.log('\n' + n + ' cas, ' + echecs + ' échec(s)');
process.exit(echecs ? 1 : 0);
