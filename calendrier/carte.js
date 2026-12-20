/* Calendrier des vacances : la carte « Le relais des balises » (T426), le calcul seulement.
   D'après la maquette du Designer (charte/essais/carte-calendrier/index.html, T300 et T401) et sa note
   (charte/essais/carte-calendrier/pour-l-architecte.md) : mêmes formules de mise en page, mêmes classes
   (assets/carte-calendrier.css, route-…), mêmes paysages, recopiés tels quels (toute retouche passe par le Designer).
   Ici, des fonctions PURES : elles ne lisent que ce qu'on leur passe (l'état du calendrier rendu par la base, la
   largeur de la carte), n'écrivent rien, n'appellent pas la base et ne touchent pas la page. Elles rendent le HTML de
   la carte et la géométrie (où sont les balises, où se tient l'avatar, le trajet de sa marche). C'est
   calendrier/eleve.js qui l'écrit dans la page (dessinerCarte, une mise à jour partielle gardée par la session).
   - Rien de nouveau en base : tout se déduit de vacances.etat (les cases, leur état, leurs résultats et leur fait_le).
   - Rallumée : une case qui a au moins un résultat réussi (dans les temps ou en rattrapage). Rien d'autre n'allume
     une balise ; un résultat qui attend sur l'appareil (« Envoi… ») ne l'allume pas : la page ne dit pas ce que la base
     n'a pas encore reçu.
   - L'avatar : sur la balise rallumée la plus loin, il ne recule jamais ; au départ s'il n'y en a aucune.
   - De vrais embranchements (mode chaque_theme, une case par thème et par jour) : le chemin d'un jour est la première
     branche réussie ce jour-là (le fait_le le plus ancien de ses résultats réussis), un choix que l'élève fait en
     jouant et que la base garde déjà ; aucune autre donnée, ni en base ni sur l'appareil. Les autres branches restent
     ouvertes (un détour, si elles sont réussies).
   - Sans compte (cv_calendrier_sans_compte) : rien n'est gardé, donc aucune route derrière ; l'Esprit en capuche
     attend juste avant la case du jour ; les cases passées ne disent ni « À faire » ni « À rallumer ».
   Essai sans navigateur : scripts/tests/test_calendrier_carte.js (node) ; dans Chromium : test_calendrier_carte.py. */
(function () {
  "use strict";

  function esc(t) { return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  // ───────────── les dates (AAAA-MM-JJ, jours de Mayotte, comme commun.js)
  function versDate(s) { var p = String(s).split("-"); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])); }
  function ecart(a, b) { return Math.round((versDate(b) - versDate(a)) / 86400000); }
  var FL = new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" });
  var FC = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "short", timeZone: "UTC" });
  var FJ = new Intl.DateTimeFormat("fr-FR", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });
  function long(s) { var t = FL.format(versDate(s)); return t.charAt(0).toUpperCase() + t.slice(1); }   // « Vendredi 25 décembre »
  function court(s) { return FC.format(versDate(s)); }                                                // « 25 déc. »
  function jourCourt(s) { return FJ.format(versDate(s)); }                                            // « ven. 25 déc. »
  function numero(s) { return versDate(s).getUTCDate(); }

  // ───────────── les thèmes : le nom entier (titre de la banque), un nom court et un mot (les branches, sans couleur)
  // Les cinq premiers sont ceux de la maquette du Designer ; pour un autre thème, le premier mot de son titre
  // (sans article) et ses trois premières lettres, en attendant les mots du Designer.
  var MOTS_THEMES = {
    "py-variables-types": { court: "Variables", cle: "=" },
    "py-conditions": { court: "Conditions", cle: "if" },
    "py-boucles": { court: "Boucles", cle: "for" },
    "py-fonctions": { court: "Fonctions", cle: "def" },
    "binaire": { court: "Binaire", cle: "01" }
  };
  function motsDe(id, titre) {
    if (MOTS_THEMES[id]) return MOTS_THEMES[id];
    var t = String(titre || id || "").replace(/^(les|le|la|l')\s*/i, "").replace(/^l\u2019\s*/i, "");
    var m = (t.split(/[\s,]+/)[0] || "?");
    m = m.charAt(0).toUpperCase() + m.slice(1);
    return { court: m, cle: m.slice(0, 3) };
  }

  // ───────────── ce que la carte montre, déduit de vacances.etat (rien de nouveau)
  // etat : la réponse de la base (aujourdhui, calendrier, cases[]) ; o : { sansCompte, envoi: {numero: true} (résultats
  // qui attendent sur l'appareil), titres: {thème: titre} (des banques chargées) }.
  function preparer(etat, o) {
    o = o || {};
    var cal = etat.calendrier || {}, auj = etat.aujourdhui, themes = cal.themes || [], fourches = cal.mode === "chaque_theme";
    var parJour = {}, ordreJours = [];
    var cases = (etat.cases || []).map(function (c) {
      var reussis = (c.resultats || []).filter(function (r) { return r && r.reussi; });
      var premiere = reussis.map(function (r) { return String(r.fait_le || ""); }).sort()[0] || null;
      var x = { numero: c.numero, jour: c.jour, theme: c.theme, etat: c.etat, corrige_le: c.corrige_le,
        allumee: !o.sansCompte && reussis.length > 0, premiere: premiere, envoi: !!(o.envoi && o.envoi[c.numero]) };
      x.titre = c.theme ? ((o.titres && o.titres[c.theme]) || c.theme) : "";
      if (!parJour[c.jour]) { parJour[c.jour] = []; ordreJours.push(c.jour); }
      x.k = parJour[c.jour].length; parJour[c.jour].push(x);
      return x;
    });
    ordreJours.sort();
    var jours = ordreJours.map(function (j, i) {
      var l = parJour[j], lit = l.filter(function (c) { return c.allumee; });
      // le chemin du jour : la première branche réussie ce jour-là (le fait_le le plus ancien), sinon aucun
      lit.sort(function (a, b) { return a.premiere < b.premiere ? -1 : a.premiere > b.premiere ? 1 : a.k - b.k; });
      return { jour: j, i: i + 1, cases: l, chemin: fourches && lit.length ? lit[0].k : null };
    });
    var m = { mode: fourches ? "chaque_theme" : "alternance", aujourdhui: auj, themes: themes, ouvertesMax: cal.ouvertes_max || 3,
      debut: cal.debut || (ordreJours[0] || auj), fin: cal.fin || (ordreJours[ordreJours.length - 1] || auj),
      sansCompte: !!o.sansCompte, cases: cases, jours: jours };
    m.fini = !!(ordreJours.length && auj > ordreJours[ordreJours.length - 1]);
    m.avant = !!(ordreJours.length && auj < ordreJours[0]);
    cases.forEach(function (c) { c.vu = etatVu(m, c); });
    if (fourches) jours.forEach(function (d) {
      d.cases.forEach(function (c) { if (d.chemin !== null && d.chemin !== c.k && !c.allumee && c.vu !== "avenir") c.vu = "libre"; });
      d.rate = !m.sansCompte && d.chemin === null && d.cases.some(function (c) { return c.etat === "corrigee"; });
    });
    m.allumees = cases.filter(function (c) { return c.allumee; }).length;
    m.duJour = cases.filter(function (c) { return c.jour === auj; });
    m.aRallumer = cases.filter(function (c) { return c.vu === "rallumer"; });
    m.joursRates = jours.filter(function (d) { return d.rate; });
    return m;
  }
  // l'état vu d'une balise : la forme, puis un mot (jamais la couleur seule) ; voir la note du Designer, § 5
  function etatVu(m, c) {
    if (c.allumee) return "allumee";
    if (c.etat === "a_venir") return "avenir";
    if (m.sansCompte) return c.jour === m.aujourdhui ? "ouverte" : "libre"; // sans compte, rien n'est su du passé
    if (c.etat === "corrigee") return "rallumer";
    if (c.etat === "en_attente") return "attente";
    return "ouverte";
  }
  var MOTS = { libre: "", allumee: "", ouverte: "À faire", attente: "Après", rallumer: "À rallumer", avenir: "" };
  function dit(e, m) {
    return { libre: "case ouverte", allumee: "balise rallumée", ouverte: "à faire", attente: "à faire après les " + m.ouvertesMax + " plus anciennes",
      rallumer: "à rallumer, le corrigé est ouvert" }[e];
  }

  // ───────────── les paysages des tronçons : dessins au trait du Designer (Mayotte 2046), recopiés tels quels
  var NEON = function (d, n) { return '<path d="' + d + '" style="stroke:var(--td-neon-' + n + ')" transform="translate(1.6 1.6)"/>'; };
  var EAU = function (y) { return '<path d="M2 ' + y + 'h16M26 ' + y + 'h8M42 ' + y + 'h20M70 ' + y + 'h10M88 ' + y + 'h22M8 ' + (y + 5) + 'h12M34 ' + (y + 5) + 'h24M74 ' + (y + 5) + 'h18M100 ' + (y + 5) + 'h10" stroke-width=".9"/>'; };
  var PAYSAGES = [
    { nom: "La baie du cône", sous: "départ, sous le téléphérique de pirogues", lieu: "la baie du cône",
      svg: function () { var flanc = "M80 9C86 20 92 34 104 42";
        return NEON(flanc, 1) + '<path d="M58 42C66 34 72 20 77 10Q79 6 81 9' + flanc.slice(5) + 'Z" fill="url(#trame-p)"/><path d="M58 42C66 34 72 20 77 10Q79 6 81 9' + flanc.slice(5) + '"/>' +
          '<path d="M0 42H120"/><path d="M0 42Q10 38 22 41T44 41" stroke-width=".9"/>' + EAU(47) +
          '<path d="M24 40 79 7" stroke-width=".9"/><path d="M26 42 79 10" stroke-width=".8" stroke-dasharray="2 2"/>' +
          '<path d="M43 29v4M38 33h11l-2 3h-7zM39 33l-3-2M48 33l3-2"/><path d="M60 19v4M55 23h11l-2 3h-7zM56 23l-3-2M65 23l3-2"/>' + NEON("M38 36h9", 2) +
          '<path d="M12 48h12l-2 3h-8zM18 48v-8l5 6z" stroke-width="1"/>'; } },
    { nom: "L'îlot de sable", sous: "et le feu rouge dans le lagon", lieu: "l'îlot de sable",
      svg: function () {
        return '<path d="M0 40H120"/>' + EAU(46) +
          '<path d="M62 40C72 38 76 30 80 25Q82 22 84 26C88 32 98 37 116 40Z" fill="url(#trame-p)"/><path d="M62 40C72 38 76 30 80 25Q82 22 84 26C88 32 98 37 116 40"/>' +
          '<ellipse cx="88" cy="48" rx="24" ry="3" fill="url(#trame-p)"/><ellipse cx="88" cy="48" rx="24" ry="3"/>' +
          NEON("M37 14v22", 2) + '<rect x="27" y="14" width="10" height="22" fill="var(--td-panneau)"/><circle cx="32" cy="19" r="2.6" style="fill:var(--td-encre)"/><circle cx="32" cy="25.5" r="2.6"/><circle cx="32" cy="32" r="2.6"/>' +
          '<path d="M32 36v17M28 53h8l-1 3h-6zM25 11l-2-2M39 11l2-2"/>' +
          '<path d="M4 50h12l-2 3h-8zM10 50v-9l5 7z" stroke-width="1"/>'; } },
    { nom: "La ville et le mont", sous: "sous la barge-drone", lieu: "la ville et le mont",
      svg: function () {
        return '<path d="M40 46C50 38 56 26 63 21Q65 19 67 22C75 30 86 40 100 46Z" fill="url(#trame-p)"/><path d="M40 46C50 38 56 26 63 21Q65 19 67 22C75 30 86 40 100 46"/>' +
          '<path d="M2 46V36h12v10M14 46V31h10v15M24 46V38h11v8M98 46V34h10v12M108 46V38h11v8"/><path d="M5 39h3M17 34h3M17 39h3M27 41h3M101 37h3M111 41h3" stroke-width="1.6"/>' +
          '<path d="M0 46H120"/>' + EAU(51) +
          '<path d="M42 16h38l-4 5H46z" fill="url(#trame-p)"/><path d="M42 16h38l-4 5H46zM52 16v-5h16v5M60 11V5M46 6h14M66 6h14M53 6v5M73 6v5"/>' + NEON("M46 6h14M66 6h14", 1) + NEON("M46 21h30", 2); } },
    { nom: "Le baobab aux paraboles", sous: "arrivée, sous les lampions", lieu: "le baobab",
      svg: function () {
        return '<path d="M0 50H120"/>' + EAU(55).replace(/h(\d+)/g, function (x, n) { return "h" + Math.round(n * 0.8); }) +
          '<path d="M50 50C53 40 53 30 54 23H66C67 30 67 40 70 50Z" fill="url(#trame-p)"/><path d="M50 50C53 40 53 30 54 23H66C67 30 67 40 70 50"/>' +
          '<path d="M55 23C50 16 44 14 38 11M58 23C58 16 56 10 56 5M62 23C64 16 68 12 74 9M65 23C72 18 80 18 86 14"/>' +
          '<path d="M33 4a7 7 0 0 0 10 10zM38 9l-4-4M84 7a7 7 0 0 1 8 11zM88 12l3-3"/>' +
          '<path d="M6 50V24M114 50V24"/><path d="M6 26Q28 38 53 30M67 30Q90 38 114 26" stroke-width=".9"/>' + NEON("M6 26Q28 38 53 30M67 30Q90 38 114 26", 2) +
          '<path d="M16 31h4v5h-4zM28 34h4v5h-4zM40 33h4v5h-4zM78 33h4v5h-4zM90 34h4v5h-4zM102 31h4v5h-4z" fill="var(--td-panneau)"/>'; } }
  ];
  function paysageSVG(i) { return '<svg class="route-paysage" viewBox="0 0 120 60" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">' + PAYSAGES[i].svg() + "</svg>"; }
  // la trame des paysages (points fins), une fois par carte
  var TRAME = '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs><pattern id="trame-p" width="3" height="3" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r=".55" style="fill:var(--td-encre)"/></pattern></defs></svg>';

  function badgeSVG(type) {
    if (type === "rallumer") return '<span class="route-badge" aria-hidden="true"><svg viewBox="0 0 14 14"><path d="M3 7a4 4 0 1 0 1.3-3M3 2v3h3" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>';
    // le sablier : « après », une case qui attend son tour derrière les plus anciennes
    if (type === "attente") return '<span class="route-badge" aria-hidden="true"><svg viewBox="0 0 14 14"><path d="M4 2h6M4 12h6M4.5 2c0 3 5 3.5 5 5s-5 2-5 5M9.5 2c0 3-5 3.5-5 5s5 2 5 5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg></span>';
    return "";
  }
  function rayons() {
    var r = "";
    for (var i = 0; i < 8; i++) { var a = i * Math.PI / 4, c = Math.cos(a), s = Math.sin(a); r += "M" + (34 + 27 * c).toFixed(1) + " " + (34 + 27 * s).toFixed(1) + "L" + (34 + 32 * c).toFixed(1) + " " + (34 + 32 * s).toFixed(1); }
    return '<svg class="route-rayons" viewBox="0 0 68 68" aria-hidden="true"><path d="' + r + '" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" style="color:var(--td-encre)"/></svg>';
  }
  function tailleAvatar(W) { return W >= 700 ? 112 : 56; }
  function r1(v) { return Math.round(v * 10) / 10; }

  // ───────────── une case par jour : la route des balises
  // o : { bulle: place pour la bulle du départ }. Rend { html, H, W, AV, etapes, ici, pos, trajet(a, b), eclat(numero) }.
  function routeA(m, W, o) {
    o = o || {};
    var AV = tailleAvatar(W), n = m.cases.length, T = n + 2, maxC = Math.max(3, Math.min(9, Math.floor(W / 84)));
    var C = Math.min(maxC, Math.max(3, Math.ceil(T / 4))), R = Math.ceil(T / C), pas = W / C, ROW = 132 + (AV - 56), STRIP = 72;
    var rangs = [0, 0, 0, 0], base = Math.floor(R / 4), ordre = base ? [0, 1, 2, 3] : [0, 3, 1, 2], u;
    for (u = 0; u < 4; u++) rangs[u] = base;
    for (u = 0; u < R % 4; u++) rangs[ordre[u]]++;
    var items = [{ repere: "depart" }].concat(m.cases.map(function (c) { return { c: c }; }), [{ repere: "arrivee" }]);
    var noeuds = [], y = 0, ligne = 0, pris = 0, dernier = -1, premier = -1, t, i;
    for (t = 0; t < 4; t++) if (rangs[t]) { dernier = t; if (premier < 0) premier = t; }
    for (t = 0; t < 4; t++) {
      if (!rangs[t]) continue;
      noeuds.push({ troncon: t, y: y + 4 }); y += STRIP;
      var liste = t === dernier ? items.slice(pris) : items.slice(pris, pris + rangs[t] * C);
      pris += liste.length;
      for (i = 0; i < liste.length; i += C) {
        var rang = liste.slice(i, i + C), sens = ligne % 2 === 0;
        if (o.bulle && t === premier && i === 0) y += 48; // la place de la bulle, au départ
        for (var k = 0; k < rang.length; k++) { rang[k].x = pas * ((sens ? k : C - 1 - k) + 0.5); rang[k].y = y + 66 + (AV - 56); noeuds.push(rang[k]); }
        y += ROW; ligne++;
      }
    }
    var H = y + 10, etapes = noeuds.filter(function (x) { return x.repere || x.c; });
    function seg(a, b) {
      if (a.y === b.y) return "L" + r1(b.x) + " " + r1(b.y);
      // d'un rang à l'autre : une boucle sur le côté, qui ne passe pas sur la date
      var s = a.x > W / 2 ? 1 : -1, bo = Math.min(pas * 0.62, 60);
      return "C" + r1(a.x + s * bo) + " " + r1(a.y) + " " + r1(b.x + s * bo) + " " + r1(b.y) + " " + r1(b.x) + " " + r1(b.y);
    }
    // où est l'avatar : sur la balise rallumée la plus loin ; à l'arrivée si la dernière l'est ; au départ sinon
    var ici = 0;
    etapes.forEach(function (x, j) { if (x.c && x.c.allumee) ici = j; });
    if (n && etapes[etapes.length - 2].c.allumee) ici = etapes.length - 1;
    // sans compte : aucune route derrière ; l'Esprit attend juste avant la case du jour
    if (m.sansCompte) { var jd = -1; etapes.forEach(function (x, j) { if (jd < 0 && x.c && x.c.jour === m.aujourdhui) jd = j; }); ici = Math.max(0, jd - 1); }
    var dFait = "M" + r1(etapes[0].x) + " " + r1(etapes[0].y), dReste = "";
    for (var e = 1; e < etapes.length; e++) { var s = seg(etapes[e - 1], etapes[e]); if (e <= ici && !m.sansCompte) dFait += s; else dReste += "M" + r1(etapes[e - 1].x) + " " + r1(etapes[e - 1].y) + s; }
    var lis = [TRAME, '<svg class="route-trace" width="' + r1(W) + '" height="' + H + '" aria-hidden="true" focusable="false"><path class="reste" d="' + dReste + '"/><path class="fait-neon" d="' + dFait + '"/><path class="fait" d="' + dFait + '"/></svg>'];
    function bord(x) { return x.x < pas * 0.75 ? " bord-g" : x.x > W - pas * 0.75 ? " bord-d" : ""; }
    var lieuArrivee = PAYSAGES[dernier < 0 ? 0 : dernier].lieu;
    noeuds.forEach(function (x, idx) {
      if ("troncon" in x) {
        var droite = x.troncon > 0 && noeuds[idx - 1] && noeuds[idx - 1].x < W / 2, p = PAYSAGES[x.troncon];
        lis.push('<li class="route-troncon' + (droite ? " droite" : "") + '" style="top:' + x.y + 'px">' + paysageSVG(x.troncon) + "<h3><span>" + esc(p.nom) + "</span><small>" + esc(p.sous) + "</small></h3></li>");
      } else lis.push(etapeHTML(m, x, etapes.indexOf(x) === ici, bord(x), lieuArrivee));
    });
    var g = { html: lis.join(""), H: H, W: W, AV: AV, etapes: etapes, ici: ici, dy: 24 };
    g.pos = function (j) { var x = etapes[j]; return { cle: j, x: x.x, y: x.y, dy: 24 }; };
    g.posIci = g.pos(ici);
    // le trajet de la marche, d'une étape à une autre plus loin, le long de la route
    g.trajet = function (pa, pb) { var a = pa.cle, b = pb.cle, d = "M" + r1(etapes[a].x) + " " + r1(etapes[a].y); for (var j = a + 1; j <= b; j++) d += seg(etapes[j - 1], etapes[j]); return d; };
    // une place gardée d'un dessin à l'autre ({ cle }), dans la géométrie de ce dessin (la largeur a pu changer)
    g.posDe = function (p) { return g.pos(Math.max(0, Math.min(etapes.length - 1, p.cle))); };
    g.balise = function (num) { for (var j = 0; j < etapes.length; j++) if (etapes[j].c && etapes[j].c.numero === num) return { x: etapes[j].x, y: etapes[j].y }; return null; };
    return g;
  }
  function etapeHTML(m, x, ici, bord, lieuArrivee) {
    if (x.repere) {
      var dep = x.repere === "depart", atteint = dep || ici;
      return '<li class="route-etape repere' + (atteint ? " atteint" : "") + '" style="left:' + r1(x.x) + "px;top:" + r1(x.y) + 'px"><span class="route-balise" aria-hidden="true"><span>' + (dep ? "&#9873;" : "&#9733;") + "</span></span>" +
        '<span class="route-etiq' + bord + '" aria-hidden="true"><b>' + (dep ? "Départ" : "Arrivée") + "</b><br><span>" + esc(dep ? PAYSAGES[0].lieu : lieuArrivee) + "</span></span>" +
        '<span class="sr">' + (dep ? "Départ de la route" : "Arrivée de la route") + (ici ? " : tu es ici." : ".") + "</span></li>";
    }
    var c = x.c, e = c.vu, auj = c.jour === m.aujourdhui;
    var mot = c.envoi ? "Envoi…" : auj && e === "ouverte" ? "Aujourd'hui" : MOTS[e];
    var lab = nomBalise(m, c, ici);
    return '<li class="route-etape ' + e + (auj ? " aujourdhui" : "") + '" style="left:' + r1(x.x) + "px;top:" + r1(x.y) + 'px" data-n="' + c.numero + '">' +
      '<button class="route-balise" data-act="case" data-n="' + c.numero + '" aria-label="' + esc(lab) + '">' + (e === "allumee" ? rayons() : "") + '<span class="route-num">' + numero(c.jour) + "</span>" + badgeSVG(e) + "</button>" +
      '<span class="route-etiq' + bord + '" aria-hidden="true">' + (mot ? "<b>" + mot + "</b><br>" : "") + "<span>" + esc(e === "avenir" ? jourCourt(c.jour) : court(c.jour)) + "</span></span></li>";
  }
  // le nom lu d'une balise : la date longue, le thème, l'état en mots (jamais la couleur seule)
  function nomBalise(m, c, ici) {
    var e = c.vu, auj = c.jour === m.aujourdhui, reste = ecart(m.aujourdhui, c.jour);
    return long(c.jour) + ", " + (e === "avenir" ? "à venir : s'ouvre dans " + reste + " jour" + (reste > 1 ? "s" : "")
      : c.titre + " : " + (auj && e === "ouverte" ? "la case du jour, à faire" : dit(e, m))) +
      (c.envoi ? ", ton résultat attend d'être envoyé" : "") + (ici ? ". Tu es ici." : ".");
  }

  // ───────────── plusieurs thèmes par jour : un carrefour par jour, une branche par thème, qui se rejoignent
  function routeFourches(m, W, o) {
    o = o || {};
    var AV = tailleAvatar(W), nT = Math.max(1, m.themes.length || (m.jours[0] ? m.jours[0].cases.length : 1));
    var large = W / nT >= 116, cols = Math.max(1, Math.min(nT, Math.floor(W / 56))), lignes = Math.ceil(nT / cols), ROWH = 64;
    var BAL = 84 + (AV - 56), DAY = 150 + (AV - 56) + (lignes - 1) * ROWH, cx = W / 2, pasB = W / Math.min(nT, cols), y0 = 36 + (o.bulle ? 48 : 0);
    function xDe(k) { return pasB * ((k % cols) + 0.5); }
    function yCarrefour(i) { return y0 + (i - 1) * DAY; }
    function yBranche(i, k) { return yCarrefour(i) + BAL + Math.floor(k / cols) * ROWH; }
    function haut(i, k) { var y = yCarrefour(i), x = xDe(k), yb = yBranche(i, k); return "M" + r1(cx) + " " + r1(y + 7) + "C" + r1(cx) + " " + r1(y + BAL * 0.55) + " " + r1(x) + " " + r1(yb - BAL * 0.5) + " " + r1(x) + " " + r1(yb - 22); }
    function bas(i, k) { var x = xDe(k), yb = yBranche(i, k), yn = yCarrefour(i + 1); return "M" + r1(x) + " " + r1(yb + 22) + "C" + r1(x) + " " + r1(yb + 50) + " " + r1(cx) + " " + r1(yn - 50) + " " + r1(cx) + " " + r1(yn - 7); }
    var N = m.jours.length, lis = [], route = { pris: "", detour: "", laisse: "" }, dernier = null;
    // le carrefour où se tient l'avatar quand il n'est sur aucune branche : sans compte, celui du jour ; sans chemin
    // encore, le premier
    var iCarrefour = null;
    if (m.sansCompte) { iCarrefour = 1; m.jours.forEach(function (d) { if (d.jour <= m.aujourdhui) iCarrefour = d.i; }); }
    else if (!m.jours.some(function (d) { return d.chemin !== null; })) iCarrefour = 1;
    m.jours.forEach(function (d) {
      var i = d.i, y = yCarrefour(i), av = d.jour > m.aujourdhui, auj = d.jour === m.aujourdhui, ch = d.chemin;
      lis.push('<li class="route-carrefour' + (av ? " vide" : "") + '" style="top:' + r1(y) + 'px"><span class="route-noeud" style="left:' + r1(cx) + 'px"></span>' +
        '<span class="route-date" aria-hidden="true">' + (auj ? "<b>Aujourd'hui</b>" : d.rate ? "<b>À rallumer</b>" : "") + "<span>" + esc(jourCourt(d.jour)) + "</span></span>" +
        '<span class="sr">' + esc(long(d.jour)) + (av ? " : à venir." : ch !== null ? " : ton chemin passe par " + esc(d.cases[ch].titre) + "." : m.sansCompte ? "." :
          auj ? " : ton chemin du jour sera la première branche que tu rallumes." : d.rate ? " : aucun chemin pris ce jour-là ; une branche se rattrape." : " : pas encore de chemin.") +
          (iCarrefour === i ? " Tu es ici." : "") + "</span></li>");
      d.cases.forEach(function (c) {
        var e = c.vu, k = c.k, pris = ch === k, x = xDe(k), yb = yBranche(i, k), h = haut(i, k), b = i < N ? bas(i, k) : "";
        if (pris) route.pris += h + b; else if (c.allumee) route.detour += h + b; else route.laisse += h + b;
        var etiq = e === "avenir" ? "·" : (large ? motsDe(c.theme, c.titre).court : motsDe(c.theme, c.titre).cle);
        var lab = (e === "avenir" ? long(c.jour) + " : à venir" : c.titre + ", " + long(c.jour) + " : " + (pris ? "ton chemin, balise rallumée" : c.allumee ? "détour, balise rallumée" :
          e === "libre" && ch !== null ? "branche laissée, toujours ouverte" : auj && e === "ouverte" ? "à faire aujourd'hui" : dit(e, m))) +
          (c.envoi ? ", ton résultat attend d'être envoyé" : "");
        lis.push({ i: i, k: k, html: '<li class="route-branche' + (auj ? " du-jour" : "") + '" style="left:' + r1(x) + "px;top:" + r1(yb) + 'px"><button class="route-balise ' + e + '" data-act="case" data-n="' + c.numero + '" aria-label="' + esc(lab) + "@ICI@" + '">' +
          esc(etiq) + badgeSVG(e) + "</button></li>" });
        if (pris) dernier = { i: i, k: k };
      });
    });
    // où est l'avatar : sur la balise de son chemin la plus loin ; sans chemin, au premier carrefour ;
    // sans compte, au carrefour du jour (rien n'est gardé)
    var pos;
    if (m.sansCompte) pos = { cle: 0, x: cx, y: yCarrefour(iCarrefour), dy: 0 };
    else if (dernier) pos = { cle: dernier.i, i: dernier.i, k: dernier.k, x: xDe(dernier.k), y: yBranche(dernier.i, dernier.k), dy: 22 };
    else pos = { cle: 0, x: cx, y: yCarrefour(1), dy: 0 };
    var H = Math.max(y0 + 60, y0 + N * DAY - 40);
    var html = TRAME + '<svg class="route-trace" width="' + r1(W) + '" height="' + r1(H) + '" aria-hidden="true" focusable="false"><path class="laisse" d="' + route.laisse + '"/><path class="detour" d="' + route.detour + '"/>' +
      '<path class="pris-neon" d="' + route.pris + '"/><path class="pris" d="' + route.pris + '"/></svg>' +
      lis.map(function (l) { return typeof l === "string" ? l : l.html.replace("@ICI@", dernier && l.i === dernier.i && l.k === dernier.k && !m.sansCompte ? ". Tu es ici." : "."); }).join("");
    var g = { html: html, H: r1(H), W: W, AV: AV, posIci: pos, large: large, serre: !large, dy: 22 };
    // le trajet de la marche : de la balise du chemin d'avant (ou du premier carrefour) à celle du nouveau chemin
    g.trajet = function (a, b) {
      var d = a.i ? "M" + r1(xDe(a.k)) + " " + r1(yBranche(a.i, a.k)) + "L" + r1(xDe(a.k)) + " " + r1(yBranche(a.i, a.k) + 22) + bas(a.i, a.k).replace(/^M[^C]*/, "") : "M" + r1(cx) + " " + r1(yCarrefour(1));
      return d + "L" + r1(cx) + " " + r1(yCarrefour(b.i) + 7) + haut(b.i, b.k).replace(/^M[^C]*/, "") + "L" + r1(xDe(b.k)) + " " + r1(yBranche(b.i, b.k));
    };
    g.posDe = function (p) { return p && p.i ? { cle: p.i, i: p.i, k: p.k, x: xDe(p.k), y: yBranche(p.i, p.k), dy: 22 } : { cle: 0, i: 0, x: cx, y: yCarrefour(1), dy: 0 }; };
    g.balise = function (num) { var r = null; m.jours.forEach(function (d) { d.cases.forEach(function (c) { if (c.numero === num) r = { x: xDe(c.k), y: yBranche(d.i, c.k) }; }); }); return r; };
    g.carrefour = function (jour) { var r = null; m.jours.forEach(function (d) { if (d.jour === jour) r = { x: cx, y: yCarrefour(d.i) }; }); return r; };
    return g;
  }

  // la carte : HTML et géométrie, selon le mode
  function route(m, W, o) { return m.mode === "chaque_theme" ? routeFourches(m, W, o) : routeA(m, W, o); }
  // l'avatar posé : les pieds sur le haut de la balise (dy : sa demi-hauteur), le corps (et non le compagnon) centré sur
  // elle ; le compagnon reste dans la carte
  function placer(x, y, dy, AV, W) { var k = AV / 56; return { left: r1(Math.max(0, Math.min(x - 26 * k, W - 76 * k))), top: r1(y - (dy === undefined ? 24 : dy) - AV + 6 * k) }; }

  var API = { preparer: preparer, route: route, placer: placer, nomBalise: nomBalise, motsDe: motsDe, long: long, court: court, jourCourt: jourCourt, PAYSAGES: PAYSAGES };
  if (typeof module === "object" && module && module.exports) module.exports = API;
  else window.CV.carte = API;
})();
