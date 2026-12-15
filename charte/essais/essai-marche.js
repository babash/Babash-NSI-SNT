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
   - en cadre entier, chaque image du pas est comparée à la même image dessinée sans pas ni roue (le même moteur, chargé
     une seconde fois sans « pas » ni « roue » dans l'état « marche ») : un avatar qui marche (ni fauteuil, ni Nuée,
     ni Esprit) lève le pied gauche à l'image 1 et le droit à l'image 3, et rien d'autre ne change que le bas du bon
     côté ; en fauteuil, les roues tournent ; Nuée et Esprit ne font pas de pas (T411 : avant, on comparait les images
     1 et 3 entre elles, que les bras suffisent à rendre différentes) ;
   - le nom lu par le lecteur d'écran finit par « ; marche. ». */
'use strict';
var path = require('path');
var E = require(path.join(__dirname, '..', '..', 'assets', 'equipage.js'));
/* T411 : le même moteur sans « pas » ni « roue » dans l'état « marche » (le bras balance toujours) */
var SOURCE = require('fs').readFileSync(path.join(__dirname, '..', '..', 'assets', 'equipage.js'), 'utf8');
var IMMOBILE = SOURCE;
["pas: 1, roue: 1 }", "roue: 2 }", "pas: 2, roue: 3 }", "roue: 4 }"].forEach(function (m) {
  if (IMMOBILE.split(m).length !== 2) { console.error('ÉCHEC : l\'état « marche » du moteur a changé de forme (« ' + m + ' ») ; ce contrôle est à revoir.'); process.exit(1); }
  IMMOBILE = IMMOBILE.replace(m, '}');
});
var mod = { exports: {} };
new Function('module', IMMOBILE)(mod);
var E0 = mod.exports;
var C = E.catalogue, essais = 0, echecs = 0, vus = {};
var CX = 24, SY0 = 58;
/* les pixels d'une image : « x,y » -> couleur (les rectangles « Mx yhwvh » des chemins) */
function pixels(g) {
  var m = {}, re = /<path[^>]*?(?:fill="([^"]+)"|class="([^"]+)")[^>]*? d="([^"]+)"/g, r;
  while ((r = re.exec(g))) {
    var col = r[1] || r[2], rr = /M(-?[\d.]+) (-?[\d.]+)h([\d.]+)v([\d.]+)/g, q;
    while ((q = rr.exec(r[3]))) {
      for (var y = +q[2]; y < +q[2] + Math.round(+q[4]); y++) for (var x = +q[1]; x < +q[1] + Math.round(+q[3]); x++) m[x + ',' + y] = col;
    }
  }
  return m;
}
function ecarts(a, b) {
  var A = pixels(a), B = pixels(b), d = [];
  Object.keys(A).concat(Object.keys(B)).forEach(function (k) { if (A[k] !== B[k] && d.indexOf(k) < 0) d.push(k); });
  return d.map(function (k) { return k.split(',').map(Number); });
}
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
      var im0 = images(E0.svg(d, o));
      /* le pied du bon côté (bas du corps, y >= 55) ; rien au-dessus de la taille (y < 50) ; rien sous l'autre pied
         (les lueurs et les effets qui épousent la silhouette, aura ou cape, peuvent suivre le pied levé jusqu'à y = 50) */
      [[0, 'gauche', function (x) { return x <= CX; }], [2, 'droit', function (x) { return x >= CX - 1; }]].forEach(function (v) {
        var e = ecarts(im[v[0]], im0[v[0]]), n = v[0] + 1;
        if (d.fauteuil) { if (v[0] === 0) ok(e.length > 0, 'roues qui tournent (image 1) : ' + ici); }
        else if (SANS_PAS[d.lignee]) ok(e.length === 0, 'Nuée et Esprit sans pas (image ' + n + ') : ' + ici);
        else {
          ok(e.some(function (p) { return v[2](p[0]) && p[1] >= SY0 - 3; }), 'pied ' + v[1] + ' levé à l\'image ' + n + ' : ' + ici);
          ok(e.every(function (p) { return p[1] >= SY0 - 8; }), 'image ' + n + ' : rien ne change au-dessus de la taille : ' + ici);
          ok(e.every(function (p) { return v[2](p[0]) || p[1] < SY0 - 3; }), 'image ' + n + ' : l\'autre pied reste au sol : ' + ici);
        }
      });
    }
  }); }); });
});
console.log(descs.length + ' avatars, ' + essais + ' essais, ' + echecs + ' échec(s).');
process.exit(echecs ? 1 : 0);
