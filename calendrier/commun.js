/* Calendrier des vacances : outils communs à la page élève et à la page enseignant·e.
   Appels à la base (fonctions cv_…), dates de Mayotte, lecture tolérante des codes,
   affichage du code Python ou SQL, stockage sur l'appareil (jamais indispensable). */
(function () {
  "use strict";
  var CV = window.CV = window.CV || {};
  var C = window.CV_CONFIG || {};

  // ------------------------------------------------------------ l'adresse de la base
  // Sur un poste de développement (localhost), ?api=http://127.0.0.1:port remplace la base :
  // c'est ainsi qu'on essaie les pages sur une copie locale. Jamais ailleurs.
  var api = C.SUPABASE_URL, enLigne = !!C.EN_LIGNE;
  try {
    var q = new URLSearchParams(location.search).get("api");
    if (q && /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && /^http:\/\/(localhost|127\.0\.0\.1):\d+$/.test(q)) { api = q; enLigne = true; }
  } catch (e) { /* rien */ }
  CV.enLigne = enLigne;

  // ------------------------------------------------------------ appeler une fonction cv_…
  // Renvoie toujours un objet { ok, … } : une panne de réseau donne { ok: false, reseau: true, message }.
  // T419 : une erreur du service (statut HTTP d'erreur, réponse illisible) donne { ok: false, panne: true, message } ;
  // une réponse de la fonction elle-même (« Ta session a expiré… ») n'a ni reseau ni panne : c'est la base qui répond.
  CV.PAS_DE_RESEAU = "Pas de réseau pour l'instant. Réessayer dans un moment.";
  CV.rpc = function (nom, args) {
    if (!enLigne) return Promise.resolve({ ok: false, horsService: true, message: "Le calendrier n'est pas encore en service." });
    return fetch(api + "/rest/v1/rpc/" + nom, {
      method: "POST",
      headers: { "apikey": C.SUPABASE_KEY, "Content-Type": "application/json" },
      body: JSON.stringify(args || {})
    }).then(function (r) {
      return r.json().then(function (j) {
        if (!r.ok) return { ok: false, panne: true, message: "La base a refusé la demande (" + r.status + "). Réessayer dans un moment." };
        return j && typeof j === "object" ? j : { ok: false, panne: true, message: "Réponse illisible." };
      }, function () { return { ok: false, panne: true, message: "Réponse illisible (" + r.status + ")." }; });
    }, function () {
      return { ok: false, reseau: true, message: CV.PAS_DE_RESEAU };
    });
  };

  // ------------------------------------------------------------ stockage sur l'appareil
  CV.lire = function (cle, defaut) {
    try { var v = localStorage.getItem("cv:" + cle); return v == null ? defaut : JSON.parse(v); } catch (e) { return defaut; }
  };
  CV.ecrire = function (cle, val) {
    try { if (val == null) localStorage.removeItem("cv:" + cle); else localStorage.setItem("cv:" + cle, JSON.stringify(val)); } catch (e) { /* navigation privée */ }
  };

  // ------------------------------------------------------------ dates (AAAA-MM-JJ, jours de Mayotte)
  function versDate(s) { var p = s.split("-"); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])); }
  CV.versDate = versDate;
  CV.ajouter = function (s, n) { var d = versDate(s); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
  CV.ecart = function (a, b) { return Math.round((versDate(b) - versDate(a)) / 86400000); };
  CV.aujourdhuiMayotte = function () {
    return new Date(Date.now() + 3 * 3600000).toISOString().slice(0, 10);  // UTC+3, sans heure d'été
  };
  var FJ = new Intl.DateTimeFormat("fr-FR", { weekday: "short", timeZone: "UTC" });
  var FD = new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" });
  var FC = new Intl.DateTimeFormat("fr-FR", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });
  CV.jourCourt = function (s) { return FJ.format(versDate(s)).replace(".", ""); };
  CV.dateLongue = function (s) { return FD.format(versDate(s)); };
  CV.dateCourte = function (s) { return FC.format(versDate(s)); };

  // ------------------------------------------------------------ texte et code
  CV.esc = function (t) { return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var PLEINE = String.fromCharCode(0x2605), VIDE = String.fromCharCode(0x2606);
  CV.etoiles = function (n, max) {
    var t = ""; for (var i = 0; i < (max || n); i++) t += i < n ? PLEINE : VIDE;
    return '<span class="etoiles" aria-label="' + n + " étoile" + (n > 1 ? "s" : "") + '">' + t + "</span>";
  };
  var MC_PY = /^(for|in|while|if|elif|else|def|return|and|or|not|True|False|None|pass|break|continue|is|lambda|class|import|from)$/;
  var FN_PY = /^(print|range|len|input|int|str|float|bool|round|list|dict|type|abs|min|max|sum)$/;
  var MC_SQL = /^(SELECT|FROM|WHERE|AND|OR|NOT|ORDER|BY|ASC|DESC|JOIN|ON|INNER|LEFT|AS|GROUP|HAVING|COUNT|SUM|AVG|MIN|MAX|DISTINCT|INSERT|INTO|VALUES|UPDATE|SET|DELETE|CREATE|TABLE|PRIMARY|KEY|FOREIGN|REFERENCES|NULL|IS|LIKE|IN|LIMIT|INTEGER|TEXT|REAL)$/;
  CV.langage = "python";
  // sans langage de programmation (« aucun ») : le HTML seul est coloré (balises en gras, valeurs en italique),
  // tout autre texte reste tel quel
  function colorerHtml(texte) {
    if (texte.indexOf("<") < 0) return CV.esc(texte);
    var re = /(<!--.*?-->)|(<\/?)([A-Za-z][A-Za-z0-9]*)|("[^"]*")/g, out = "", i = 0, m;
    while ((m = re.exec(texte))) {
      out += CV.esc(texte.slice(i, m.index));
      if (m[1]) out += '<span class="com">' + CV.esc(m[1]) + "</span>";
      else if (m[3]) out += CV.esc(m[2]) + '<span class="kw">' + m[3] + "</span>";
      else out += '<span class="str">' + CV.esc(m[4]) + "</span>";
      i = re.lastIndex;
    }
    return out + CV.esc(texte.slice(i));
  }
  // T425 : dans un long mot sans espace (15 caractères au moins : « print(a.gauche.valeur) »), une possibilité de
  // coupure (<wbr>) après chaque « . », « , » et « ( » qui n'est pas le dernier caractère du mot : une ligne trop
  // longue pour l'écran s'y coupe, au lieu de couper un nom (« vale↳ur »). Jamais dans une chaîne, un commentaire ou
  // un nombre (3.5). Sans effet sur une ligne qui tient. Mesuré à 320 px sur les 9 banques publiées et le pilote
  // « Arbres » (22 578 lignes rendues, jeu et corrigé) : en Python et en SQL, 57 coupures dans un nom avant, 11 après ;
  // aucune ligne qui tenait ne se replie ; une seule ligne prend une rangée de plus (corrigé de nsi2-structures-donnees-030).
  CV.MOT_COUPABLE = 15;
  function coupures(texte) {
    var ici = {}, re = /\S+/g, m;
    while ((m = re.exec(texte))) {
      if (m[0].length < CV.MOT_COUPABLE) continue;
      for (var k = 0; k < m[0].length - 1; k++) if (".,(".indexOf(m[0].charAt(k)) >= 0) ici[m.index + k] = true;
    }
    return ici;
  }
  CV.colorer = function (texte, langage) {
    if ((langage || CV.langage) === "aucun") return colorerHtml(texte);
    var sql = (langage || CV.langage) === "sql";
    var re = /("[^"]*"|'[^']*')|(#.*$|--.*$)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)/g, out = "", i = 0, m;
    var ici = coupures(texte), brut = function (a, b) {
      var t = "";
      for (var k = a; k < b; k++) t += CV.esc(texte.charAt(k)) + (ici[k] ? "<wbr>" : "");
      return t;
    };
    while ((m = re.exec(texte))) {
      out += brut(i, m.index);
      // une chaîne courte ne se coupe jamais en fin de ligne (une date '2026-02-01' reste entière)
      if (m[1]) out += '<span class="str' + (m[1].length <= 14 ? " entier" : "") + '">' + CV.esc(m[1]) + "</span>";
      else if (m[2] && (sql ? m[2][0] === "-" : m[2][0] === "#")) out += '<span class="com">' + CV.esc(m[2]) + "</span>";
      else if (m[2]) out += CV.esc(m[2]);
      else if (m[3]) out += '<span class="nb">' + m[3] + "</span>";
      else if (sql ? MC_SQL.test(m[4].toUpperCase()) && m[4] === m[4].toUpperCase() : MC_PY.test(m[4])) out += '<span class="kw">' + m[4] + "</span>";
      // une fonction : souligner les fonctions connues, celles qu'on appelle (nom suivi de « ( ») et celles qu'on définit
      else if (!sql && (FN_PY.test(m[4]) || /^\s*\(/.test(texte.slice(re.lastIndex)) || /\bdef\s+$/.test(texte.slice(0, m.index)))) out += '<span class="fn">' + m[4] + "</span>";
      else out += CV.esc(m[4]);
      i = re.lastIndex;
    }
    return out + brut(i, texte.length);
  };
  // une ligne de code, avec un guide par niveau d'indentation (4 espaces) : une bande grise et un filet
  // de tracé différent par niveau (plein, tirets, points, fin), comme dans les TD (règle 20).
  // T165 : la ligne se replie si l'écran est étroit, sans jamais rien cacher : les guides descendent sur
  // toute la hauteur, la suite est décalée de deux caractères (retrait suspendu) et marquée d'une flèche
  // de continuation (calendrier.css, .lc). `html`, s'il est donné, remplace le texte coloré (les trous).
  CV.indentation = function (texte) { return Math.floor(/^( *)/.exec(texte)[1].length / 4); };
  CV.ligneCode = function (texte, html, classe) {
    var n = CV.indentation(texte), g = "";
    for (var k = 0; k < n; k++) g += '<span class="guide n' + (k % 4) + '"></span>';
    return '<span class="lc' + (classe ? " " + classe : "") + '">' + (n ? '<span class="ind" aria-hidden="true">' + g + "</span>" : "") +
      '<span class="txt">' + (html != null ? html : CV.colorer(texte.slice(n * 4))) + "</span></span>";
  };
  // un petit programme de plusieurs lignes (dans une carte ou une option), avec ses guides
  CV.blocLignes = function (texte) { return String(texte).split("\n").map(function (l) { return CV.ligneCode(l); }).join(""); };
  // o.decalage (T408) : le nombre de lignes du préambule replié au-dessus ; la numérotation continue après lui,
  // comme dans le programme réellement exécuté (préambule + code), donc comme dans les messages de Python.
  CV.blocCode = function (lignes, o) {
    o = o || {};
    var dec = o.decalage || 0;
    return '<div class="code' + (o.touchable ? " touchable" : "") + '">' + lignes.map(function (l, i) {
      var cls = o.classes && o.classes[i] ? " " + o.classes[i] : "";
      var debut = o.touchable ? '<button type="button" data-j="ligne" data-i="' + i + '" class="ligne' + cls + '" aria-label="Ligne ' + (dec + i + 1) + '">' : '<div class="ligne' + cls + '">';
      return debut + '<span class="num">' + (dec + i + 1) + "</span>" + CV.ligneCode(l) + (o.touchable ? "</button>" : "</div>");
    }).join("") + "</div>";
  };
  // T408 : le préambule d'une question (un début de programme commun, la classe Noeud par exemple) : celui de
  // la question s'il est écrit (null : aucun), sinon celui de l'exercice. { titre, code } ou null.
  CV.preambule = function (ex, q) {
    var p = q && Object.prototype.hasOwnProperty.call(q, "preambule") ? q.preambule : ex && ex.preambule;
    return p && p.code ? p : null;
  };
  CV.lignesPreambule = function (p) { return p ? String(p.code).split("\n").length : 0; };
  // replié au-dessus du code (décision de l'enseignant du 14/12 : « un clic pour la voir ») ; un vrai
  // <details>, donc au doigt, au clavier (Entrée, Espace) et au lecteur d'écran (« réduit », « développé »).
  // maniere : « suite » (un programme numéroté qui continue après lui), « ordre » (déjà en place, avant les
  // lignes à remettre dans l'ordre), « cartes » (au début de chacun des petits programmes des cartes).
  CV.blocPreambule = function (p, maniere, ouvert) {
    if (!p) return "";
    var n = CV.lignesPreambule(p), lignes = n > 1 ? "Lignes 1 à " + n : "Ligne 1";
    var titre = maniere === "cartes" ? "Au début de chaque programme : " + p.titre + " (" + n + " ligne" + (n > 1 ? "s" : "") + ")" :
      maniere === "ordre" ? lignes + ", déjà en place : " + p.titre : lignes + " : " + p.titre;
    return '<details class="preambule"' + (ouvert ? " open" : "") + '><summary><span class="preambule-titre">' + CV.esc(titre) +
      '</span><span class="preambule-voir" aria-hidden="true"></span></summary>' + CV.blocCode(String(p.code).split("\n")) + "</details>";
  };
  CV.melange = function (t) { var a = t.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var x = a[i]; a[i] = a[j]; a[j] = x; } return a; };

  // ------------------------------------------------------------ les codes (spécification T39, § 1.2)
  CV.MOTS = ("DOMINO PUZZLE DAMIER TOUPIE MARELLE YOYO ECHECS CARTE JOKER ATOUT QUILLE BALLON RAQUETTE FILET FRISBEE CERCEAU " +
    "SCORE BONUS COMBO QUETE TRESOR ENIGME REBUS CHARADE SUDOKU MEMORY BINGO KARTING MIKADO TANGRAM CARROM TOBOGGAN " +
    "HAMAC PARASOL SORBET DIABOLO DEDALE PION ARCADE AVATAR FINALE MATCH SPRINT ORIGAMI CUBE TOTEM DEFI JONGLAGE " +
    "BOWLING TENNIS JUDO FANION PLONGEON SURF RUGBY BASKET FLIPPER BILLARD SLALOM GOLF TAQUIN RALLYE HOCKEY SQUASH").split(" ");
  var ACCENTS = new RegExp("[" + String.fromCharCode(0x300) + "-" + String.fromCharCode(0x36f) + "]", "g");
  function distance(a, b) {
    var p = [], i, j; for (j = 0; j <= b.length; j++) p[j] = j;
    for (i = 1; i <= a.length; i++) { var c = [i]; for (j = 1; j <= b.length; j++) c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] !== b[j - 1] ? 1 : 0)); p = c; }
    return p[b.length];
  }
  function proche(m) { return CV.MOTS.slice().sort(function (a, b) { return distance(m, a) - distance(m, b); })[0]; }
  // nbMots : 2 (élève) ou 3 (enseignant·e) ; nbChiffres : 3 ou 4. Renvoie { code } ou { erreur }.
  CV.lireCode = function (texte, nbMots) {
    var t = String(texte || "").normalize("NFD").replace(ACCENTS, "").toUpperCase().replace(/Œ/g, "OE").replace(/[^A-Z0-9]+/g, " ").trim();
    var m = /^(.*?)[ ]?([0-9OIL]{3,4})$/.exec(t);
    var exemple = nbMots === 3 ? "PION-SURF-BINGO-2741" : "DOMINO-JOKER-482";
    if (!m) return { erreur: "Un code a " + nbMots + " mots puis des chiffres, comme " + exemple + "." };
    var chiffres = m[2].replace(/O/g, "0").replace(/[IL]/g, "1");
    var lettres = m[1].replace(/0/g, "O").replace(/1/g, "I");
    var parts = lettres.split(" ").filter(Boolean);
    for (var i = 0; i < parts.length; i++) {
      if (CV.MOTS.indexOf(parts[i]) < 0 && !decoupe(parts[i], 1)) {
        if (parts.length >= nbMots || parts[i].length <= 8) return { erreur: parts[i] + " n'est pas dans la liste : voulais-tu dire " + proche(parts[i]) + " ?" };
      }
    }
    var mots = decoupe(parts.join(""), nbMots);
    if (!mots) {
      var autre = decoupe(parts.join(""), nbMots === 2 ? 3 : 2);
      if (autre) return { erreur: nbMots === 2 ? "C'est un code d'enseignant·e (3 mots) : la page des élèves demande ton code à 2 mots." : "C'est un code d'élève (2 mots) : l'espace enseignant·e demande un code à 3 mots." };
      return { erreur: "Un code a " + nbMots + " mots puis des chiffres, comme " + exemple + "." };
    }
    return { code: mots.join("-") + "-" + chiffres };
  };
  function decoupe(s, n) {
    if (n === 0) return s === "" ? [] : null;
    for (var i = 0; i < CV.MOTS.length; i++) {
      if (s.indexOf(CV.MOTS[i]) === 0) { var r = decoupe(s.slice(CV.MOTS[i].length), n - 1); if (r) return [CV.MOTS[i]].concat(r); }
    }
    return null;
  }

  // ------------------------------------------------------------ banques d'exercices (fichiers du dépôt)
  var banques = {};
  CV.catalogue = function () {
    if (banques._catalogue) return banques._catalogue;
    return (banques._catalogue = fetch("exercices/catalogue.json").then(function (r) {
      if (!r.ok) throw new Error("catalogue " + r.status);
      return r.json();
    }));
  };
  CV.banque = function (id) {
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(id)) return Promise.reject(new Error("thème illisible"));
    if (banques[id]) return banques[id];
    return (banques[id] = fetch("exercices/" + id + ".json").then(function (r) {
      if (!r.ok) { delete banques[id]; throw new Error("banque " + id + " : " + r.status); }
      return r.json();
    }, function (e) { delete banques[id]; throw e; }));
  };
  CV.themeDe = function (b) { return (b && (b.theme || b.chapitre)) || {}; };

  // ------------------------------------------------------------ affichage clair ou obscur
  // le même réglage que le site (clé « theme » : light, dark, ou rien pour suivre l'appareil),
  // pour qu'un choix fait sur le site vaille aussi ici ; l'ancienne clé « cv:theme » est reprise une fois
  function lireMode() {
    try {
      var v = localStorage.getItem("theme"), ancien = localStorage.getItem("cv:theme");
      if (!v && ancien) { v = JSON.parse(ancien); localStorage.setItem("theme", v); }
      if (ancien != null) localStorage.removeItem("cv:theme");
      return v === "light" || v === "dark" ? v : null;
    } catch (e) { return null; }
  }
  var th = lireMode(); if (th) document.documentElement.setAttribute("data-theme", th);
  CV.basculerTheme = function () {
    var r = document.documentElement, a = r.getAttribute("data-theme");
    var sombre = a ? a === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches, m = sombre ? "light" : "dark";
    r.setAttribute("data-theme", m);
    try { localStorage.setItem("theme", m); } catch (e) { /* navigation privée */ }
  };
  CV.ICONE_THEME = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  CV.ICONE_COMPTE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>';
  // le pied de page, comme celui du site : auteur, licences, dépôt, mention de l'IA (décisions du 07/11, 10/11 et 20/11)
  CV.pied = function () {
    var nbsp = String.fromCharCode(0xA0);
    return '<footer class="pied"><p class="pied-ligne">Babash' + nbsp + "-" + nbsp + "NSI Tani Malandi · exercices " +
      '<a href="https://creativecommons.org/licenses/by-sa/4.0/deed.fr" rel="license">CC BY-SA 4.0</a> · code <a href="https://opensource.org/license/mit" rel="license">MIT</a> · ' +
      '<a href="' + CV.esc(C.DEPOT || "#") + '">Code source sur GitHub</a> · conçu avec l\'aide de l\'IA</p>' +
      '<p class="pied-ligne"><a href="../">Ressources NSI et SNT</a></p></footer>';
  };
  CV.horsService = function () {
    return '<div class="message info" role="status">Le calendrier n\'est pas encore en service. Il ouvrira bientôt, à la même adresse.</div>';
  };
})();
