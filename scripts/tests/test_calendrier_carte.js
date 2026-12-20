// Le calcul de la carte du Calendrier (calendrier/carte.js, T426), sans navigateur ni base : node scripts/tests/test_calendrier_carte.js
// Des états inventés, faits comme vacances.etat (0001) : 1 à 35 jours, une case par jour ou une par thème (1 à 8 thèmes),
// à toute largeur de 260 à 1200 px, avec ou sans compte. Vérifie :
// - une balise par case, chacune un bouton data-act="case" de son numéro, dans l'ordre des cases ; aucun « undefined »,
//   « NaN » ni « null » dans le HTML ; « Tu es ici » une seule fois ;
// - rallumée = au moins un résultat réussi, et rien d'autre (un résultat qui attend sur l'appareil ne rallume pas) ;
// - l'avatar : sur la balise rallumée la plus loin, à l'arrivée si la dernière l'est, au départ sinon ; il ne recule
//   jamais quand une balise de plus s'allume ;
// - plusieurs thèmes : le chemin d'un jour est sa première branche réussie (le fait_le le plus ancien), même si une
//   autre branche du jour a été réussie avant dans l'ordre des thèmes ;
// - sans compte : aucune balise rallumée, aucune « À faire » ni « À rallumer » dans le passé, l'avatar juste avant la
//   case du jour ;
// - le trajet de la marche va de l'ancienne place à la nouvelle (ses deux bouts).
"use strict";
var C = require("../../calendrier/carte.js");
var echecs = 0, essais = 0;
function verifier(c, quoi) { essais++; if (!c) { echecs++; if (echecs < 30) console.log("ÉCHEC  " + quoi); } }

function jourDe(debut, i) { var d = new Date(debut + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + i - 1); return d.toISOString().slice(0, 10); }
// reussites : { numero: [jour du résultat, …] } ; aujourdhui : le numéro du jour
function etat(jours, auj, mode, themes, reussites) {
  var debut = "2026-12-11", cases = [], num = 0, k = 0, ouv = 0;
  for (var j = 1; j <= jours; j++) {
    (mode === "chaque_theme" ? themes : [themes[k % themes.length]]).forEach(function (t) {
      num++; k++;
      var res = (reussites[num] || []).map(function (jr, i) { return { niveau: i + 1, reussi: true, etoiles: 1, dans_les_temps: jr < j + 3, fait_le: jourDe(debut, jr) + "T08:" + String(10 + (num * 7) % 50) + ":00Z" }; });
      var faite = res.some(function (r) { return r.dans_les_temps; });
      var e = auj < j ? "a_venir" : auj >= j + 3 ? "corrigee" : faite ? "faite" : "ouverte";
      if (e === "ouverte") { ouv++; if (ouv > 3) e = "en_attente"; }
      cases.push({ numero: num, jour: jourDe(debut, j), theme: auj < j ? null : t, etat: e, corrige_le: jourDe(debut, j + 3), resultats: res });
    });
  }
  return { aujourdhui: jourDe(debut, auj), calendrier: { mode: mode, themes: themes, ouvertes_max: 3, debut: debut, fin: jourDe(debut, jours) }, cases: cases };
}
var THEMES = ["py-variables-types", "py-conditions", "py-boucles", "py-fonctions", "binaire", "nsi2-sql", "nsi1-listes-dictionnaires", "snt-internet-web"];
function hasard(graine) { return function () { graine = (graine * 1103515245 + 12345) % 2147483648; return graine / 2147483648; }; }
var alea = hasard(426);

function boutons(html) { var r = [], re = /<button class="route-balise[^"]*" data-act="([^"]*)" data-n="(\d+)" aria-label="([^"]*)"/g, m; while ((m = re.exec(html))) r.push({ act: m[1], n: +m[2], nom: m[3] }); return r; }

// une case par jour
[1, 2, 3, 4, 7, 12, 30, 32, 35].forEach(function (jours) {
  [0, 1, Math.ceil(jours / 2), jours, jours + 1].forEach(function (auj) {
    [260, 320, 375, 600, 768, 1100].forEach(function (W) {
      var re = {}; for (var n = 1; n <= jours; n++) if (n < auj && alea() < 0.7) re[n] = [alea() < 0.2 ? n + 4 : n];
      var e = etat(jours, auj, "alternance", THEMES.slice(0, 3), re), quoi = jours + " jours, jour " + auj + ", " + W + " px";
      var envoi = {}; if (auj >= 1 && auj <= jours) envoi[auj] = true;
      var m = C.preparer(e, { envoi: envoi }), g = C.route(m, W, { bulle: m.allumees === 0 });
      var b = boutons(g.html);
      verifier(b.length === jours && b.every(function (x, i) { return x.n === i + 1 && x.act === "case"; }), quoi + " : une balise par case, dans l'ordre");
      verifier(!/undefined|NaN|null/.test(g.html), quoi + " : ni undefined, ni NaN, ni null");
      verifier((g.html.match(/u es ici/g) || []).length === 1, quoi + " : « Tu es ici » une fois");
      var lit = e.cases.filter(function (c) { return c.resultats.some(function (r) { return r.reussi; }); }).map(function (c) { return c.numero; });
      verifier(m.allumees === lit.length, quoi + " : rallumée = au moins un résultat réussi");
      if (envoi[auj] && !re[auj]) verifier(!m.cases[auj - 1].allumee, quoi + " : un résultat qui attend sur l'appareil ne rallume pas");
      var voulu = !lit.length ? 0 : lit[lit.length - 1] === jours ? jours + 1 : lit[lit.length - 1];
      verifier(g.posIci.cle === voulu, quoi + " : l'avatar sur l'étape " + g.posIci.cle + " au lieu de " + voulu);
      verifier(g.posIci.x >= 0 && g.posIci.x <= W && g.posIci.y > 0 && g.posIci.y < g.H, quoi + " : l'avatar dans la carte");
      // une balise de plus, plus loin : il avance (jamais ne recule), et le trajet va d'une place à l'autre
      var libre = e.cases.filter(function (c) { return c.etat !== "a_venir" && !c.resultats.length; }).pop();
      if (libre) {
        var re2 = JSON.parse(JSON.stringify(re)); re2[libre.numero] = [auj];
        var m2 = C.preparer(etat(jours, auj, "alternance", THEMES.slice(0, 3), re2), {}), g2 = C.route(m2, W, { bulle: m2.allumees === 0 });
        verifier(g2.posIci.cle >= g.posIci.cle, quoi + " : l'avatar ne recule pas");
        if (g2.posIci.cle > g.posIci.cle) {
          var p0 = g2.posDe({ cle: g.posIci.cle }), d = g2.trajet(p0, g2.posIci), nb = d.match(/-?\d+(\.\d+)?/g).map(Number);
          verifier(Math.abs(nb[0] - p0.x) < 0.2 && Math.abs(nb[1] - p0.y) < 0.2 && Math.abs(nb[nb.length - 2] - g2.posIci.x) < 0.2 && Math.abs(nb[nb.length - 1] - g2.posIci.y) < 0.2,
            quoi + " : le trajet va de l'ancienne place à la nouvelle");
        }
      }
      // sans compte
      var ms = C.preparer(e, { sansCompte: true }), gs = C.route(ms, W, {});
      verifier(ms.allumees === 0 && ms.cases.every(function (c) { return c.vu === "avenir" || c.vu === "libre" || (c.vu === "ouverte" && c.jour === e.aujourdhui); }), quoi + " : sans compte, ni rallumée, ni « à faire » ni « à rallumer » passées");
      var jd = ms.cases.filter(function (c) { return c.jour === e.aujourdhui; })[0];
      verifier(gs.posIci.cle === (jd ? jd.numero - 1 : 0), quoi + " : sans compte, l'avatar juste avant la case du jour (" + gs.posIci.cle + ")");
    });
  });
});

// plusieurs thèmes par jour
[1, 2, 3, 5, 8].forEach(function (nt) {
  [1, 6, 16].forEach(function (jours) {
    [1, Math.ceil(jours / 2), jours + 1].forEach(function (auj) {
      [260, 320, 768, 1100].forEach(function (W) {
        var re = {}, num = 0;
        for (var j = 1; j <= jours; j++) for (var k = 0; k < nt; k++) { num++; if (j < auj && alea() < 0.4) re[num] = [j + (alea() < 0.3 ? 1 : 0)]; }
        var e = etat(jours, auj, "chaque_theme", THEMES.slice(0, nt), re), m = C.preparer(e, {}), g = C.route(m, W, {}), quoi = nt + " thèmes, " + jours + " jours, jour " + auj + ", " + W + " px";
        var b = boutons(g.html);
        verifier(b.length === jours * nt && b.every(function (x, i) { return x.n === i + 1; }), quoi + " : une branche par case, dans l'ordre");
        verifier(!/undefined|NaN|null/.test(g.html), quoi + " : ni undefined, ni NaN, ni null");
        verifier((g.html.match(/u es ici/g) || []).length <= 1, quoi + " : « Tu es ici » une fois au plus");
        // le chemin de chaque jour : la première branche réussie (fait_le le plus ancien)
        var dernier = null;
        m.jours.forEach(function (d) {
          var c = e.cases.filter(function (x) { return x.jour === d.jour && x.resultats.length; });
          c.sort(function (a, z) { var fa = a.resultats.map(function (r) { return r.fait_le; }).sort()[0], fz = z.resultats.map(function (r) { return r.fait_le; }).sort()[0]; return fa < fz ? -1 : fa > fz ? 1 : a.numero - z.numero; });
          var voulu = c.length ? (c[0].numero - 1) % nt : null;
          verifier(d.chemin === voulu, quoi + " : le chemin du " + d.jour + " est " + d.chemin + " au lieu de " + voulu);
          if (voulu !== null) dernier = { i: d.i, k: voulu };
        });
        verifier(dernier ? g.posIci.i === dernier.i && g.posIci.k === dernier.k : g.posIci.cle === 0, quoi + " : l'avatar sur la branche du dernier chemin");
        verifier(g.posIci.x >= 0 && g.posIci.x <= W && g.posIci.y > 0 && g.posIci.y < g.H, quoi + " : l'avatar dans la carte");
        if (dernier) { var d0 = g.trajet(g.posDe({ i: 0 }), g.posIci), nb = d0.match(/-?\d+(\.\d+)?/g).map(Number);
          verifier(Math.abs(nb[nb.length - 2] - g.posIci.x) < 0.2 && Math.abs(nb[nb.length - 1] - g.posIci.y) < 0.2, quoi + " : le trajet finit sur la branche du chemin"); }
      });
    });
  });
});

// un chemin choisi en jouant : la deuxième branche réussie d'abord, puis la première ; le chemin reste la deuxième
var e1 = etat(3, 2, "chaque_theme", THEMES.slice(0, 3), {});
e1.cases[1].resultats = [{ niveau: 1, reussi: true, etoiles: 1, dans_les_temps: true, fait_le: "2026-12-11T08:00:00Z" }];
e1.cases[0].resultats = [{ niveau: 1, reussi: true, etoiles: 1, dans_les_temps: true, fait_le: "2026-12-11T09:30:00Z" }];
var m1 = C.preparer(e1, {});
verifier(m1.jours[0].chemin === 1 && m1.cases[0].vu === "allumee", "le chemin est la première branche réussie dans le temps (la deuxième), l'autre est un détour rallumé");
verifier(/détour, balise rallumée/.test(C.route(m1, 320, {}).html), "un détour est dit « détour, balise rallumée »");

console.log(essais + " vérifications, " + echecs + " échec(s).");
process.exit(echecs ? 1 : 0);
