#!/usr/bin/env node
/* T401 (Designer) : l'état « marche » du moteur d'avatars (2.4.0) se rend pour tout avatar.

   Usage (à la racine du dépôt) :  node charte/essais/essai-marche.js

   Avatars essayés : les 7 lignées × 3 corps × avec ou sans fauteuil ; chaque objet de chaque emplacement
   (dos, effets « autour », pieds… le catalogue entier), sur un corps debout et sur un fauteuil ; chaque compagnon ;
   chaque haut, bas, chaussures et coiffure ; le tee-shirt à tête de mort ; les modèles ; l'Esprit en capuche ;
   200 avatars au hasard. Tailles 24, 32, 48, 56 et 112 px ; cadres auto et entier ; avec et sans compagnon.
   Pour chacun :
   - 4 images animées, l'image fixe (anime: false) en une seule, identique à la première image ;
   - aucun « undefined » ni « NaN » dans le dessin ;
   - en cadre entier, un avatar qui marche (ni fauteuil, ni Nuée, ni Esprit) lève le pied gauche à l'image 1 et le
     droit à l'image 3 : les deux images diffèrent ; en fauteuil, les roues tournent (les images 1 et 3 diffèrent) ;
   - le nom lu par le lecteur d'écran finit par « ; marche. ». */
'use strict';
var path = require('path');
var E = require(path.join(__dirname, '..', '..', 'assets', 'equipage.js'));
var C = E.catalogue, essais = 0, echecs = 0, vus = {};
function ok(c, m) { essais++; if (!c) { echecs++; if (!vus[m]) { vus[m] = 1; console.error('ÉCHEC : ' + m); } } }
function images(s) {
  return s.split('<g class="eq-img eq-i').slice(1).map(function (g) { return g.replace(/^\d+"( style="[^"]*")?/, '').replace(/<\/svg>$/, ''); });
}
var SANS_PAS = { nuee: 1, esprit: 1 };
var descs = [];
function ajoute(nom, d) { descs.push({ nom: nom, d: E.normaliser(d) }); }
C.lignee.forEach(function (l) { C.corps.forEach(function (c) { [false, true].forEach(function (f) {
  ajoute(l.id + '/' + c.id + (f ? '/fauteuil' : ''), { lignee: l.id, corps: c.id, fauteuil: f });
}); }); });
Object.keys(C.objets).forEach(function (emp) { C.objets[emp].forEach(function (o) { if (o.id === 'aucun') return;
  var ob = {}; ob[emp] = o.id;
  ajoute(emp + ':' + o.id, { objets: ob, haut: 'tshirt_tete_de_mort' });
  ajoute(emp + ':' + o.id + '/fauteuil', { objets: ob, fauteuil: true, corps: 'ronde' });
}); });
C.compagnon.forEach(function (k) { ajoute('compagnon:' + k.id, { compagnon: k.id }); });
['haut', 'bas', 'chaussures', 'coiffure'].forEach(function (cle) { C[cle].forEach(function (v) { var d = {}; d[cle] = v.id; ajoute(cle + ':' + v.id, d); }); });
ajoute('tee-shirt à tête de mort, kishali, ballon', { haut: 'tshirt_tete_de_mort', objets: { epaule: 'kishali', tete: 'kishali_tete', pieds: 'ballon_foot' } });
Object.keys(E.modeles).forEach(function (k) { ajoute('modèle:' + k, E.modeles[k].description); });
ajoute('Esprit en capuche', E.neutre());
for (var g = 0; g < 200; g++) ajoute('hasard:' + g, E.aleatoire(g * 6007 + 11));

descs.forEach(function (x) {
  var d = x.d;
  [24, 32, 48, 56, 112].forEach(function (t) { ['auto', 'entier'].forEach(function (cadre) { [true, false].forEach(function (cp) {
    var o = { taille: t, etat: 'marche', cadre: cadre, compagnon: cp };
    var s = E.svg(d, o), f = E.svg(d, Object.assign({}, o, { anime: false }));
    var im = images(s), fi = images(f), ici = x.nom + ' (' + t + ' px, ' + cadre + (cp ? '' : ', sans compagnon') + ')';
    ok(im.length === 4, '4 images : ' + ici);
    ok(fi.length === 1, 'image fixe unique : ' + ici);
    ok(fi[0] === im[0], 'image fixe = première image : ' + ici);
    ok(!/undefined|NaN/.test(s + f), 'ni undefined ni NaN : ' + ici);
    ok(/; marche\.</.test(s), 'nom lu « ; marche. » : ' + ici);
    if (cadre === 'entier' && t >= 48) {
      var bouge = d.fauteuil || !SANS_PAS[d.lignee];
      if (bouge) ok(im[0] !== im[2], 'pied gauche puis droit (ou roues) : les images 1 et 3 diffèrent : ' + ici);
    }
  }); }); });
});
console.log(descs.length + ' avatars, ' + essais + ' essais, ' + echecs + ' échec(s).');
process.exit(echecs ? 1 : 0);
