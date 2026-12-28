/* ─────────────────────────────────────────────
   Ressources NSI et SNT : moteur des TD en ligne (T115)

   Transforme une page de TD écrite simplement (des attributs data-…)
   en feuille auto-corrective. Mode d'emploi : design/td-en-ligne.md.

   - Tout se corrige dans le navigateur : rien n'est envoyé.
   - L'avancement sert 24 heures, sur l'appareil seulement. Ensuite il est
     effacé : à l'échéance si la page est ouverte, sinon à la prochaine
     ouverture d'un TD en ligne sur cet appareil.
   - Pas de note, pas de score : une jauge d'avancement, puis
     « Feuille validée ». L'événement td:feuille-validee (identifiant
     de la feuille seulement) est prévu pour le compte commun.
   - Aucune dépendance obligatoire. Python (Pyodide) ne se charge
     qu'à la demande, pour les questions « code ».

   Babash - NSI Tani Malandi · code sous licence MIT
   ───────────────────────────────────────────── */
(function () {
  'use strict';

  var VERSION = '1.1.0';
  var DUREE = 24 * 3600 * 1000;           // un jour au plus (ordinateurs partagés)
  var PREFIXE = 'td:';
  var PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.29.3/full/pyodide.js';   // Python 3.13
  var DELAI_PYTHON = 6000;                // au-delà : boucle infinie probable

  /* La marque des questions bonus (T268, choix de l'enseignant du 7/12 : le coffre ; ★ ne marque que « À retenir »,
     et plus de « ★ bonus » en toutes lettres). UN réglage : SYMBOLE_BONUS, le nom d'un dessin de SYMBOLES_BONUS (les
     deux autres dessins proposés, le cadeau et la pastille « + », sont dans l'historique : commit 9f0dd21). Le moteur
     pose ce dessin partout : à côté du numéro d'une question bonus (titre, tableau sur papier, corrigé compact), dans
     le titre « Pour aller plus loin », dans la pastille « bonus » à l'écran et dans la légende (span.td-legende-bonus,
     ou « Question marquée ★ » déjà écrit).
     Un petit SVG au trait, de la couleur du texte (aucune police, aucun emoji : le PDF ne le remplace jamais). */
  var SYMBOLE_BONUS = 'coffre';
  var SYMBOLES_BONUS = {
    // un coffre au trait : couvercle bombé, deux ferrures, le fermoir plein
    coffre: '<path d="M1.6 8h12.8v6H1.6z"/><path d="M1.6 8V6.6C1.6 4.6 3 3 5 3h6c2 0 3.4 1.6 3.4 3.6V8"/>' +
      '<path d="M4.4 3.4V14M11.6 3.4V14"/><path d="M7 6.8h2v2.8H7z" fill="currentColor"/>'
  };
  var SVG_NS = 'http://www.w3.org/2000/svg';
  // dit : le symbole tient lieu d'un mot dans une phrase (légende, « 1 bonus [coffre] ») : un lecteur d'écran lit
  // « coffre » (T331) ; sinon, à côté du mot « bonus » ou d'un numéro déjà annoncé, il est caché aux lecteurs d'écran
  function symboleBonus(cls, dit) {
    var s = document.createElementNS(SVG_NS, 'svg');
    s.setAttribute('class', 'td-symbole-bonus' + (cls ? ' ' + cls : ''));
    s.setAttribute('viewBox', '0 0 16 16');
    if (dit) { s.setAttribute('role', 'img'); s.setAttribute('aria-label', SYMBOLE_BONUS); }
    else s.setAttribute('aria-hidden', 'true');
    s.setAttribute('focusable', 'false');
    s.setAttribute('data-symbole', SYMBOLE_BONUS);
    s.innerHTML = SYMBOLES_BONUS[SYMBOLE_BONUS] || SYMBOLES_BONUS.coffre;
    return s;
  }
  // la légende, posée par le moteur : « Question marquée [symbole] : en plus, pour aller plus loin. » (espaces insécables
  // autour du symbole : il ne commence ni ne finit jamais une ligne seul)
  var LEGENDE_BONUS = ['Question marquée' + String.fromCharCode(0xA0), String.fromCharCode(0xA0) + ': en plus, pour aller plus loin.'];

  /* ── Petits outils ─────────────────────────── */

  function el(tag, attrs, enfants) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'class') e.className = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k === 'text') e.textContent = v;
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    });
    (enfants || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function sansAccents(s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  function hasard(graine) {                // tirage reproductible (même mélange à chaque visite)
    var h = 2166136261;
    for (var i = 0; i < graine.length; i++) { h ^= graine.charCodeAt(i); h = Math.imul(h, 16777619); }
    return function () { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 100000) / 100000; };
  }
  function choisir(liste, n) { return liste[n % liste.length]; }
  var compteur = 0;
  function nouvelId(p) { return (p || 'td') + '-' + (++compteur); }

  /* ── Stockage sur l'appareil (24 h au plus) ── */

  var stock = {
    lire: function (cle) {
      try {
        var v = JSON.parse(localStorage.getItem(cle) || 'null');
        if (v && v.cree && Date.now() - v.cree > DUREE) { localStorage.removeItem(cle); return null; }
        return v;
      } catch (e) { return null; }
    },
    ecrire: function (cle, v) { try { localStorage.setItem(cle, JSON.stringify(v)); } catch (e) { /* stockage bloqué : la feuille marche quand même */ } },
    effacer: function (cle) { try { localStorage.removeItem(cle); } catch (e) { } },
    purger: function () {           // efface les feuilles de plus d'un jour, sur tout le site
      try {
        for (var i = localStorage.length - 1; i >= 0; i--) {
          var k = localStorage.key(i);
          if (k && k.indexOf(PREFIXE) === 0) stock.lire(k);
        }
      } catch (e) { }
    }
  };

  /* ── Comparer des réponses avec tolérance ──── */

  function normTexte(s) {
    return sansAccents(String(s)).toLowerCase()
      .replace(/[\u2018\u2019\u201c\u201d\u00ab\u00bb"]/g, "'")
      .replace(/[\u00a0\u202f\t]/g, ' ')
      .replace(/\s+/g, ' ').trim()
      .replace(/[.!]$/, '').trim();
  }
  function normCode(s) {             // espaces ignorés hors des chaînes, guillemets équivalents
    s = String(s).replace(/[\u2018\u2019\u201c\u201d]/g, "'").replace(/"/g, "'").trim();
    var out = '', dans = false;
    for (var i = 0; i < s.length; i++) {
      var c = s[i];
      if (c === "'") dans = !dans;
      if (!dans && /\s/.test(c)) continue;
      out += c;
    }
    return out;
  }
  function nombre(s) {
    var t = String(s).trim().replace(/\s/g, '').replace(',', '.');
    return /^[-+]?(\d+\.?\d*|\.\d+)$/.test(t) ? parseFloat(t) : null;
  }
  /* mode « commande » (T140, T510 ; règle R13) : comme le shell. La casse compte ; les espaces multiples et l'invite
     « $ » ne comptent pas ; les options d'une lettre se lisent dans n'importe quel ordre (ls -l -a = ls -al = ls -la) ;
     un mot va d'une espace à l'autre, guillemets compris ("password"L.txt est un seul mot) ; « < », « > », « ; » et « & »
     coupent les mots, avec ou sans espace ; les tubes « | » sont permis (chaque commande est comparée). Un « / » de trop
     à la fin d'un mot n'est toléré que si ce mot peut être un dossier (peutEtreDossier) ou si la réponse attendue
     l'écrit ; l'oublier ne compte jamais. */
  var DOSSIER_SEUL = /^(cd|mkdir|rmdir)$/, DOSSIER_PERMIS = /^(ls|dir|du|tree|find|cp|mv|rm|ln|chmod|chown|chgrp|zip|tar|rsync)$/;
  // le i-ème mot, suivi d'un « / » : Linux peut-il l'accepter ? fichiers : les noms déclarés par data-fichiers
  function peutEtreDossier(mots, i, fichiers) {
    var mot = mots[i].replace(/["']/g, '').replace(/\/$/, ''), nom = mot.split('/').pop(), d = i, f = i + 1;
    if (fichiers.indexOf(nom) >= 0) return false;
    // sa commande : du mot d (après « ; », « && » ou sudo) au mot f, exclu
    while (d > 0 && !/^[;&]/.test(mots[d - 1])) d--;
    while (f < mots.length && !/^[;&]/.test(mots[f])) f++;
    if (mots[d] === 'sudo') d++;
    var cmd = mots[d] || '', avant = mots.slice(d + 1, i), apres = mots.slice(i + 1, f);
    var option = function (m) { return /^-/.test(m); }, autre = function (m) { return !/^-/.test(m); };
    if (i > d && DOSSIER_SEUL.test(cmd)) return true;
    if (/[^.]\.[^.]+$/.test(nom) || nom === '*') return false;                 // notes.csv, *.html : un fichier
    if (i <= d) return mots.length === 1 && mot.indexOf('/') >= 0;             // un chemin seul, sans commande
    if (option(mots[i]) || !DOSSIER_PERMIS.test(cmd)) return false;            // cat, grep, kill, man… : jamais un dossier
    var recursif = avant.concat(apres).some(function (m) { return /^-[A-Za-z]*[rRad]|^--(recursive|archive|dir)$/.test(m); });
    if (cmd === 'rm') return recursif;
    if (cmd === 'cp') return recursif || !apres.some(autre) || avant[avant.length - 1] === '-t';
    if (cmd === 'find') return !/^-i?name$/.test(avant[avant.length - 1] || '');
    if (/^ch/.test(cmd)) return avant.some(function (m) { return autre(m) || (cmd === 'chmod' && /^-[rwxst]+$/.test(m)); });   // après les droits ou le nom
    return true;
  }
  // une ligne de commande → pour chaque commande entre deux tubes : la commande, ses options triées, ses autres mots
  function lireCommande(s, fichiers) {
    return String(s).replace(/[\u00a0\u202f\t]/g, ' ').trim().replace(/^\$\s*/, '').split('|').map(function (seg) {
      var mots = seg.match(/\d*[<>]+|;|&+|(?:"[^"]*"|'[^']*'|\\.|[^\s<>;&])+/g) || [], opts = [], args = [];
      // T514 : bash lit les options de « kill » avant le premier numéro seulement (« kill 450 -KILL » n'envoie pas KILL) ; ls, rm,
      // cp, chmod… les lisent partout. Un « /bin/kill » ou un « sudo kill » n'est pas celui de bash : il les lit partout.
      var kill = false, vus = 0;
      var simple = function (m) { return { mot: m, barre: false, dossier: false }; };
      mots.forEach(function (m, i) {
        var option = i > 0 && !(kill && vus > 0);
        if (i === 0 || /^[;&]/.test(mots[i - 1])) { kill = m === 'kill'; vus = 0; }
        else if (!/^-/.test(m) && !/^(-s|-n)$/.test(mots[i - 1])) vus++;       // un numéro, pas le signal de « -s KILL »
        if (option && /^-[A-Za-z]+$/.test(m)) m.slice(1).split('').forEach(function (c) { opts.push('-' + c); });
        else if (option && /^--?[A-Za-z]/.test(m)) opts.push(m);
        else if (/^\/+$/.test(m)) args.push(simple('/'));                       // la racine, même écrite « // »
        else if (/\/$/.test(m)) args.push({ mot: m.slice(0, -1), barre: true, dossier: peutEtreDossier(mots, i, fichiers) });
        else args.push(simple(m));
      });
      return args.slice(0, 1).concat(opts.sort().map(simple), args.slice(1));
    });
  }
  // souple (retours ciblés) : le « / » final ne compte jamais, pour que l'aide arrive quand même
  function egalCommande(reponse, attendu, fichiers, souple) {
    var a = lireCommande(reponse, fichiers), b = lireCommande(attendu, fichiers);
    return a.length === b.length && a.every(function (seg, k) {
      return seg.length === b[k].length && seg.every(function (x, i) {
        var y = b[k][i];
        return x.mot === y.mot && (souple || !x.barre || y.barre || x.dossier);
      });
    });
  }
  /* une liste de valeurs (T177, R2 et R26 proposées) : « 1, 4 et 9 » = « 1 4 9 » = « 1;4;9 » = « 1/4/9 » = « 1 | 4 | 9 »
     = « [1, 4, 9] » = « 1 → 4 → 9 » = « 1-4-9 ». Les séparateurs : virgule, point-virgule, barre, « / », flèche, tiret
     entre deux valeurs, « et », espaces ; les crochets, parenthèses, accolades et guillemets autour ne comptent pas.
     Un tiret collé devant un nombre (« -1 ») reste son signe. Écrite sans séparateur (« 149 »), elle n'est acceptée
     que si chaque valeur attendue fait un seul caractère (« 1 4 9 », « A B D ») : « 2010153025 » n'est jamais lu
     comme « 20 10 15 30 25 ». */
  function jetonsListe(s) {
    var t = normTexte(s).replace(/['"`]/g, ' ').replace(/[\[\](){}]/g, ' ')
      .replace(/(^|[^\w])-(?=\d)/g, '$1\u0001')                 // signe d'un nombre : gardé
      .replace(/\s*(?:,|;|\/|\||\u2192|->|=>|-|\bet\b|\s)\s*/g, ' ').replace(/\u0001/g, '-').trim();
    return t ? t.split(/\s+/) : [];
  }
  function egalListe(reponse, attendu, ensemble) {
    var a = jetonsListe(reponse), b = jetonsListe(attendu);
    if (a.length === 1 && b.length > 1 && b.every(function (x) { return x.length === 1; }) && a[0].length === b.length) a = a[0].split('');
    if (ensemble) { a = a.slice().sort(); b = b.slice().sort(); }
    return a.length === b.length && a.every(function (x, i) { var n = nombre(x), m = nombre(b[i]); return n !== null && m !== null ? Math.abs(n - m) < 1e-9 : x === b[i]; });
  }
  /* une liste ou un tuple écrits comme Python les affiche (« [1, 2, 5, 8] ») : les espaces après une virgule ou un
     deux-points, et contre un crochet, ne comptent pas (« [1,2,5,8] » est la même liste, T177, R2) ; seulement pour une
     ligne entière qui commence par [ ( { et finit par ] ) } */
  function normRepr(l) {
    return /^[\[({].*[\])}]$/.test(l) ? l.replace(/\s*([,:\[\](){}])\s*/g, '$1') : l;
  }
  /* l'accord (data-tolerer="accord") : le e et le s de fin d'un mot ne comptent pas (« droit » = « droite » = « droits ») */
  function sansAccord(s) { return s.replace(/([a-z]{3,}?)(?:es|e|s)\b/g, '$1'); }
  // mode : texte (défaut), code, exact, commande, liste, ensemble ; suivi de « +casse » ou « +accord » (data-tolerer) ;
  // « commande » : suivi de « +fichiers:… » (data-fichiers) et de « +souple » (retours ciblés)
  function egal(reponse, attendu, mode) {
    var m = String(mode || 'texte').split('+'), tol = m.slice(1);
    mode = m[0];
    if (mode === 'code') {
      var x = normCode(reponse), y = normCode(attendu);
      if (tol.indexOf('casse') >= 0) { x = x.toLowerCase(); y = y.toLowerCase(); }
      if (tol.indexOf('accord') >= 0) { x = sansAccord(sansAccents(x.toLowerCase())); y = sansAccord(sansAccents(y.toLowerCase())); }
      return x === y;
    }
    if (mode === 'commande') {
      var noms = tol.filter(function (x) { return x.indexOf('fichiers:') === 0; }).map(function (x) { return decodeURIComponent(x.slice(9)).split('|'); })[0] || [];
      return egalCommande(reponse, attendu, noms, tol.indexOf('souple') >= 0);
    }
    if (mode === 'liste' || mode === 'ensemble') return egalListe(reponse, attendu, mode === 'ensemble');
    var a = nombre(reponse), b = nombre(attendu);
    if (a !== null && b !== null) return Math.abs(a - b) < 1e-9;
    if (mode === 'exact') return String(reponse).trim() === String(attendu).trim();
    var u = normRepr(normTexte(reponse)), v = normRepr(normTexte(attendu));
    if (tol.indexOf('accord') >= 0) { u = sansAccord(u); v = sansAccord(v); }
    // T368 : l'espace entre un nombre et son unité ne compte pas (« 20kg » = « 20 kg », « 350k€ » = « 350 k€ ») : seulement
    // devant une unité de mesure connue (UNITES), suivie d'une fin de mot ; jamais devant un autre mot (« 20 points »,
    // « 600 backdoor »), un nom à chiffre (« ps7 ps6 ») ni entre deux nombres
    var unite = function (s) { return s.replace(UNITES, '$1'); };
    return u === v || unite(u) === unite(v);
  }
  var UNITES = new RegExp('(\\d)\\s+(?=(?:k\u20ac|m\u20ac|\u20ac|%|\u00b0c|\u00b0|\\$|\u00a3|km/h|mbit/s|gbit/s|kbit/s|mb/s|kg|mg|g|t|km|cm|mm|m|ml|cl|l|ms|s|min|h|ko|mo|go|to|o|bits?|octets?|kb|mb|gb|kbps|mbps|gbps|hz|khz|mhz|ghz|kw|w|v)(?![a-z0-9]))', 'g');
  function unParmi(reponse, liste, mode) { return liste.some(function (x) { return egal(reponse, x, mode); }); }
  function alternatives(s) { return String(s || '').split('|'); }
  // garderDebut (data-espaces="exact") : les espaces de début de ligne comptent (motifs centrés, pyramides)
  function normSortie(s, garderDebut) {
    return String(s).replace(/\r/g, '').split('\n').map(function (l) {
      if (!garderDebut || !l.trim()) return normRepr(normTexte(l));
      return l.replace(/\t/g, '    ').match(/^ */)[0] + normTexte(l);
    }).filter(function (l) { return l !== ''; }).join('\n');
  }
  // [[réponse]] dans une ligne : la case se ferme au premier « ]] » où les crochets de la réponse sont équilibrés
  // (t[0] dans [[t[0]]] reste entier). Renvoie [texte, réponse, texte, réponse, …, texte].
  function decouperTrous(l) {
    var out = [], debut = 0, k;
    while ((k = l.indexOf('[[', debut)) >= 0) {
      // « t[[[i]]] » : après un nom, une parenthèse ou un crochet, le premier « [ » est celui du code (t[ + case + ]) ;
      // ailleurs (« = [[[1, 2]]] »), la case contient une liste (T123c)
      if (l[k + 2] === '[' && k > 0 && /[\w)\]]/.test(l[k - 1])) k++;
      var p = 0, fin = -1;
      for (var j = k + 2; j < l.length; j++) {
        var c = l[j];
        if (c === ']' && p === 0 && l[j + 1] === ']') { fin = j; break; }
        if (c === '[') p++; else if (c === ']' && p > 0) p--;
      }
      if (fin < 0) break;
      out.push(l.slice(debut, k), l.slice(k + 2, fin)); debut = fin + 2;
    }
    out.push(l.slice(debut));
    return out;
  }
  // la largeur de chaque case d'un code à trous, en caractères (T123b, T123c ; sortie de monter_trous en T261 pour servir
  // aussi à la largeur du cadre sur papier, comme verifier-td.py, largeurs_trous) : commune à toutes les cases de la
  // question (data-largeur de la question ou de la page ; sinon la plus longue réponse, arrondie au palier supérieur :
  // 6, 10, 16, 24, 32, 48) ; une ligne qui a plusieurs cases doit tenir sur la page (80 caractères, numéros compris) :
  // la largeur commune est réduite s'il le faut, sans descendre sous la plus longue réponse de cette ligne ; une ligne
  // trop chargée : chaque case garde sa propre largeur (comme avant le 21/11). Renvoie la fonction case -> largeur.
  function reglageLargeurTrous(s) {
    return parseInt((s.closest('[data-largeur]') || { getAttribute: function () { return ''; } }).getAttribute('data-largeur'), 10);
  }
  function largeurTrous(lignes, reglee) {
    var longueur = 0;
    lignes.forEach(function (l) { decouperTrous(l).forEach(function (m, k) { if (k % 2) alternatives(m).forEach(function (r) { longueur = Math.max(longueur, r.trim().length); }); }); });
    var largeurCommune = reglee > 0 ? reglee : [6, 10, 16, 24, 32, 48].filter(function (x) { return x >= longueur; })[0] || longueur;
    var parTrou = false;
    if (!(reglee > 0)) lignes.forEach(function (l) {
      var m = decouperTrous(l), n = (m.length - 1) / 2;
      if (!n) return;
      var texte = m.filter(function (_, k) { return k % 2 === 0; }).join('').length;
      var propre = Math.max.apply(null, m.filter(function (_, k) { return k % 2; }).map(function (x) { return Math.max.apply(null, alternatives(x).map(function (r) { return r.trim().length; })); }));
      var place = Math.floor((72 - texte) / n) - 4;
      if (place < largeurCommune) largeurCommune = Math.max(place, propre, 4);
      if (texte + n * (largeurCommune + 5) > 76) parTrou = true;
    });
    return function (m) { return parTrou ? Math.max.apply(null, alternatives(m).map(function (r) { return r.length; })) + 2 : largeurCommune + 2; };
  }
  // code à trous (T123c) : des commentaires alignés en fin de ligne restent alignés malgré les cases.
  // Un groupe = des lignes avec un commentaire précédé de 2 espaces au moins, qui se suivent ou dont le commentaire
  // commence à la même colonne dans la source ; l'une au moins a une case avant son commentaire, une au moins
  // 3 espaces devant le sien (alignement voulu) ; pas déjà alignées. Chaque ligne garde au moins ses
  // espaces ; le commentaire commence à la même colonne sur tout le groupe (calcul en CSS : les cases n'ont pas la
  // même largeur à l'écran et sur papier). Renvoie { ligne: { coupe, largeur } }.
  var BORDS_IND = [1.6, 1.6, 2.6, 1];
  function commentairesAlignes(lignes, largeurDe) {
    var infos = lignes.map(function (l) {
      var morceaux = decouperTrous(l), brut = 0, dans = null, cases = [], texte = 0;
      for (var k = 0; k < morceaux.length; k++) {
        var m = morceaux[k];
        if (k % 2) { cases.push(largeurDe(m)); brut += m.length + 4; continue; }
        for (var i = 0; i < m.length; i++) {
          var c = m[i];
          if (dans) { if (c === dans) dans = null; }
          else if (c === '"' || c === "'") dans = c;
          else if (c === '#') {
            var av = m.slice(0, i), esp = av.match(/ *$/)[0].length;
            var code = morceaux.slice(0, k).join('') + av;
            if (esp < 2 || !code.trim()) return null;
            var niv = Math.floor(decalage(l) / 4), bords = 0;
            for (var j = 0; j < niv; j++) bords += BORDS_IND[j % 4];
            return { coupe: brut + i - esp, esp: esp, cases: cases.slice(), texte: texte + i - esp, bords: bords };
          }
        }
        brut += m.length; texte += m.length;
      }
      return null;
    });
    // groupes : des lignes qui se suivent, ou dont le commentaire commence à la même colonne dans la source
    var chef = infos.map(function (_, i) { return i; });
    function racine(i) { while (chef[i] !== i) i = chef[i] = chef[chef[i]]; return i; }
    var parCol = {};
    infos.forEach(function (x, i) {
      if (!x) return;
      if (i > 0 && infos[i - 1]) chef[racine(i)] = racine(i - 1);
      var c = x.coupe + x.esp;
      if (parCol[c] !== undefined) chef[racine(i)] = racine(parCol[c]); else parCol[c] = i;
    });
    var groupes = {};
    infos.forEach(function (x, i) { if (x) { x.n = i; (groupes[racine(i)] = groupes[racine(i)] || []).push(x); } });
    var out = {};
    Object.keys(groupes).forEach(function (cle) {
      var groupe = groupes[cle];
      // un alignement voulu : 3 espaces au moins devant un des commentaires (2 espaces seuls : un commentaire ordinaire)
      if (groupe.length < 2 || !groupe.some(function (x) { return x.cases.length; }) || !groupe.some(function (x) { return x.esp >= 3; })) return;
      var sig = function (x) { return [x.texte, x.cases.reduce(function (a, b) { return a + b; }, 0), x.cases.length, x.esp, x.bords].join('|'); };
      if (groupe.every(function (x) { return sig(x) === sig(groupe[0]); })) return;
      var exprs = groupe.map(function (x) {
        return 'calc(' + (x.texte + x.esp) + 'ch' + x.cases.map(function (w) { return ' + max(' + (w + 1) + 'ch, var(--td-trou-min, 0px))'; }).join('') +
          (x.cases.length ? ' + ' + x.cases.length + ' * var(--td-trou-marge, .2em)' : '') + ' + ' + x.bords + 'px)';
      });
      var largeur = 'max(' + exprs.join(', ') + ')';
      groupe.forEach(function (x) { out[x.n] = { coupe: x.coupe, largeur: largeur }; });
    });
    return out;
  }

  /* ── Coloration de Python ──────────────────── */

  var MOTS = ('False None True and as assert async await break class continue def del elif else except finally for from ' +
    'global if import in is lambda nonlocal not or pass raise return try while with yield').split(' ');
  var FONCTIONS = ('print input range len int float str list dict set tuple abs min max sum round sorted reversed ' +
    'enumerate zip type bool isinstance chr ord map filter open help').split(' ');
  // chaînes : triples (docstrings, ouvertes jusqu'en fin de ligne), puis simples ; un « ' » dans "…" reste dans la chaîne
  var RE_TOKEN = /([rRbBfFuU]{0,2}(?:"""(?:[^"\\]|\\.|"(?!""))*(?:"""|$)|'''(?:[^'\\]|\\.|'(?!''))*(?:'''|$))|[rRbBfFuU]{0,2}"(?:[^"\\]|\\.)*"?|[rRbBfFuU]{0,2}'(?:[^'\\]|\\.)*'?)|(#.*$)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_\u00c0-\u024f][\w\u00c0-\u024f]*)|(==|!=|<=|>=|\/\/|\*\*|[-+*\/%<>=])/g;

  var MOTS_SQL = ('SELECT FROM WHERE AND OR NOT INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE PRIMARY KEY FOREIGN REFERENCES ' +
    'JOIN INNER LEFT RIGHT OUTER ON AS ORDER BY GROUP HAVING ASC DESC DISTINCT LIMIT OFFSET NULL IS IN LIKE BETWEEN ' +
    'INTEGER INT TEXT REAL FLOAT DATE BOOLEAN VARCHAR CHAR DROP ALTER ADD UNIQUE CHECK DEFAULT CASCADE UNION EXISTS').split(' ');
  var FONCTIONS_SQL = 'COUNT SUM AVG MIN MAX UPPER LOWER LENGTH ROUND ABS'.split(' ');
  var RE_SQL = /('(?:[^']|'')*'?)|(--.*$)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_\u00c0-\u024f][\w\u00c0-\u024f]*)|(<>|!=|<=|>=|[-+*\/%<>=])/g;
  // le langage d'un code : data-langage sur le pre, la question ou la page (python par défaut ; sql ; texte = sans coloration)
  function langue(e) { var x = e && e.closest ? e.closest('[data-langage]') : null; return x ? x.getAttribute('data-langage') : 'python'; }
  function colorerSql(code) {
    var out = '', i = 0, m;
    RE_SQL.lastIndex = 0;
    while ((m = RE_SQL.exec(code))) {
      out += esc(code.slice(i, m.index)); i = RE_SQL.lastIndex;
      if (m[1]) out += '<span class="tk-ch">' + esc(m[1]) + '</span>';
      else if (m[2]) out += '<span class="tk-com">' + esc(m[2]) + '</span>';
      else if (m[3]) out += '<span class="tk-nb">' + m[3] + '</span>';
      else if (m[4]) {
        var u = m[4].toUpperCase();
        if (MOTS_SQL.indexOf(u) >= 0) out += '<span class="tk-mot">' + esc(m[4]) + '</span>';
        else if (FONCTIONS_SQL.indexOf(u) >= 0 && /^\s*\(/.test(code.slice(i))) out += '<span class="tk-fn">' + esc(m[4]) + '</span>';
        else out += esc(m[4]);
      } else out += '<span class="tk-op">' + esc(m[5]) + '</span>';
      if (m[0] === '') RE_SQL.lastIndex++;
    }
    return out + esc(code.slice(i));
  }
  // etat (facultatif) : { dans: '"""' ou "'''" } quand la ligne commence dans une chaîne triple ; mis à jour pour la ligne suivante
  function colorerMots(code, lang, etat) {        // un morceau de ligne, sans l'indentation
    if (lang === 'texte') return esc(code);
    if (lang === 'sql') return colorerSql(code);
    var out = '', i = 0, m;
    if (etat && etat.dans) {
      var f = code.indexOf(etat.dans);
      if (f < 0) return '<span class="tk-ch">' + esc(code) + '</span>';
      out = '<span class="tk-ch">' + esc(code.slice(0, f + 3)) + '</span>';
      code = code.slice(f + 3); etat.dans = null;
    }
    RE_TOKEN.lastIndex = 0;
    while ((m = RE_TOKEN.exec(code))) {
      out += esc(code.slice(i, m.index)); i = RE_TOKEN.lastIndex;
      if (m[1]) {
        out += '<span class="tk-ch">' + esc(m[1]) + '</span>';
        var tq = m[1].match(/^[rRbBfFuU]{0,2}("""|''')/);
        if (etat && tq && (m[1].length - tq[0].length < 3 || m[1].slice(-3) !== tq[1])) etat.dans = tq[1];
      }
      else if (m[2]) out += '<span class="tk-com">' + esc(m[2]) + '</span>';
      else if (m[3]) out += '<span class="tk-nb">' + m[3] + '</span>';
      else if (m[4]) {
        var w = m[4];
        if (MOTS.indexOf(w) >= 0) out += '<span class="tk-mot">' + w + '</span>';
        else if (FONCTIONS.indexOf(w) >= 0 && /^\s*\(/.test(code.slice(i))) out += '<span class="tk-fn">' + w + '</span>';
        else out += esc(w);
      } else out += '<span class="tk-op">' + esc(m[5]) + '</span>';
      if (m[0] === '') RE_TOKEN.lastIndex++;
    }
    return out + esc(code.slice(i));
  }
  function decalage(l) { return l.match(/^ */)[0].length; }
  /* les blocs d'un code Python sont-ils justes (comme le lit Python) ? Après une ligne qui finit par « : », un bloc plus
     décalé ; un retour en arrière revient à un décalage déjà ouvert ; jamais de décalage sans « : » avant. Les lignes vides,
     les commentaires et les suites de lignes entre parenthèses ne comptent pas (T140b). */
  function retraitsValides(lignes) {
    var pile = [0], attendBloc = false, ouvertes = 0;
    for (var i = 0; i < lignes.length; i++) {
      var l = lignes[i].replace(/\t/g, '    '), t = l.trim();
      if (!t || t[0] === '#') continue;
      var suite = ouvertes > 0;
      var sansCh = t.replace(/("([^"\\]|\\.)*"|'([^'\\]|\\.)*')/g, '""').replace(/#.*$/, '').trim();
      ouvertes += (sansCh.match(/[([{]/g) || []).length - (sansCh.match(/[)\]}]/g) || []).length;
      if (suite) { if (ouvertes <= 0) { ouvertes = 0; attendBloc = /:$/.test(sansCh); } continue; }
      var d = decalage(l), haut = pile[pile.length - 1];
      if (attendBloc) { if (d <= haut) return false; pile.push(d); }
      else if (d > haut) return false;
      else if (d < haut) { while (pile.length && d < pile[pile.length - 1]) pile.pop(); if (!pile.length || pile[pile.length - 1] !== d) return false; }
      attendBloc = ouvertes <= 0 && /:$/.test(sansCh);
      if (ouvertes < 0) ouvertes = 0;
    }
    return !attendBloc;
  }
  // décalage « virtuel » des lignes vides : celui du bloc qui les entoure
  function decalages(lignes) {
    var d = lignes.map(function (l) { return l.trim() ? decalage(l) : -1; });
    for (var i = 0; i < d.length; i++) if (d[i] < 0) {
      var a = 0, b = 0, j;
      for (j = i - 1; j >= 0; j--) if (d[j] >= 0) { a = d[j]; break; }
      for (j = i + 1; j < d.length; j++) if (lignes[j].trim()) { b = decalage(lignes[j]); break; }
      d[i] = -Math.min(a, b) - 1;      // négatif : ligne vide (à dessiner sans texte)
    }
    return d;
  }
  // bloc qui contient la ligne c : sa ligne d'en-tête (… :) et sa fin
  function blocDe(lignes, c) {
    var d = decalages(lignes), dc = d[c] < 0 ? -d[c] - 1 : d[c];
    if (lignes[c] && /:\s*(#.*)?$/.test(lignes[c]) && c + 1 < lignes.length) {
      var dn = d[c + 1] < 0 ? -d[c + 1] - 1 : d[c + 1];
      if (dn > dc) return finBloc(lignes, d, c);              // le curseur est sur l'en-tête
    }
    for (var j = c - 1; j >= 0; j--) {
      if (d[j] >= 0 && d[j] < dc && /:\s*(#.*)?$/.test(lignes[j])) return finBloc(lignes, d, j);
    }
    return null;
  }
  function finBloc(lignes, d, h) {
    var fin = h;
    for (var k = h + 1; k < lignes.length; k++) {
      if (d[k] >= 0 && d[k] <= d[h]) break;
      if (d[k] >= 0) fin = k;
    }
    return { entete: h, fin: fin, niveau: Math.floor(d[h] / 4), mot: (lignes[h].match(/^\s*(\w+)/) || [])[1] || '' };
  }
  // une ligne colorée, avec un filet et une bande grise par niveau d'indentation
  function colorerLigne(ligne, dVirtuel, actif, num, lang, etat) {
    var vide = dVirtuel < 0, lead = vide ? -dVirtuel - 1 : decalage(ligne);
    var niv = Math.floor(lead / 4), out = '';
    for (var k = 0; k < niv; k++) {
      var on = actif && num > actif.entete && num <= actif.fin && k === actif.niveau;
      out += '<span class="td-ind n' + (k % 4) + (on ? ' actif' : '') + '">    </span>';
    }
    if (vide) return out;
    out += esc(ligne.slice(niv * 4, lead));
    return out + colorerMots(ligne.slice(lead), lang, etat);
  }
  function colorer(code, actif, lang) {
    var lignes = code.split('\n'), d = decalages(lignes), etat = { dans: null };
    return lignes.map(function (l, i) {
      if (etat.dans && lang !== 'sql' && lang !== 'texte') {         // ligne dans une chaîne triple : les bandes d'indentation, puis la chaîne
        var lead = Math.min(decalage(l), Math.max(0, d[i] < 0 ? -d[i] - 1 : d[i])), bandes = colorerLigne(l.slice(0, Math.floor(lead / 4) * 4), -Math.floor(lead / 4) * 4 - 1, actif, i);
        return bandes + colorerMots(l.slice(Math.floor(lead / 4) * 4), lang, etat);
      }
      return colorerLigne(l, d[i], actif, i, lang, etat);
    });
  }

  // une ligne de code plus large que la page (80 caractères) passe à la ligne : coupée après « , » ou à une espace,
  // hors d'une chaîne ; la suite est décalée de 4 espaces de plus (T123c). Renvoie { texte, suites: {indice: true} }
  var LARGEUR_PAPIER = 80;
  function couperLongues(code, max) {
    var out = [], suites = {};
    code.split('\n').forEach(function (l) {
      var reste = l, premiere = true, dec = l.match(/^ */)[0] + '    ';
      while (reste.length > max) {
        var dans = null, coupe = -1;
        for (var i = 0; i < reste.length && i < max; i++) {
          var c = reste[i];
          if (dans) { if (c === dans && reste[i - 1] !== '\\') dans = null; continue; }
          if (c === '"' || c === "'") dans = c;
          else if (c === '#') break;
          else if (c === ' ' && i > 20) coupe = reste[i - 1] === ',' ? i : (coupe >= 0 && reste[coupe - 1] === ',' ? coupe : i);
        }
        if (coupe < 0) break;
        if (!premiere) suites[out.length] = true;
        out.push(reste.slice(0, coupe).replace(/ +$/, ''));
        reste = dec + reste.slice(coupe).replace(/^ +/, '');
        premiere = false;
      }
      if (!premiere) suites[out.length] = true;
      out.push(reste);
    });
    return { texte: out.join('\n'), suites: suites };
  }
  var CODE_LONG = 40;
  // sur papier, un bloc de code qui dépasse un tiers de page avec sa consigne peut se couper entre deux lignes, 3 lignes
  // au moins de chaque côté (T123d) : 16 lignes de code (4,7 mm chacune), 11 lignes de code à trous (6,2 mm chacune)
  var CODE_SECABLE = 15, TROUS_SECABLE = 10;
  var DEPART_MAX = 20;      // squelette imprimé jusqu'à 20 lignes (data-depart-papier="oui" pour plus)       // au-delà (en lignes), un code peut être coupé entre deux lignes sur papier (T123c)
  // code affiché (non modifiable), avec numéros de ligne
  /* sur téléphone (560 px et moins), un commentaire de fin de ligne passe AU-DESSUS de sa ligne (T177, R23, demande
     de l'Atelier T168) : le moteur pose une copie de la ligne de commentaire (td-l-com, avec les bandes
     d'indentation), montrée seulement sur téléphone, où le commentaire de fin de ligne (td-com-fin) est caché */
  function commentairesAuDessus(pre) {
    Array.prototype.forEach.call(pre.querySelectorAll(':scope > .td-l'), function (l) {
      var coms = l.querySelectorAll('.tk-com'); if (!coms.length) return;
      var c = coms[coms.length - 1], r = document.createRange();
      r.setStart(l, 0); r.setEndBefore(c);
      var num = l.querySelector(':scope > .td-num'), avant = r.toString().slice(num ? num.textContent.length : 0);
      if (!avant.trim() && !l.querySelector('.td-trou')) return;          // une ligne qui n'est qu'un commentaire
      var copie = el('span', { class: 'td-l td-l-com' }, [el('span', { class: 'td-num', 'aria-hidden': 'true', text: ' ' })]);
      Array.prototype.forEach.call(l.querySelectorAll(':scope > .td-ind, :scope > .td-avant-com > .td-ind'), function (b) { copie.appendChild(b.cloneNode(true)); });
      copie.appendChild(c.cloneNode(true));
      if (l.style.getPropertyValue('--td-niv')) copie.style.setProperty('--td-niv', l.style.getPropertyValue('--td-niv'));
      c.classList.add('td-com-fin');
      l.parentNode.insertBefore(copie, l);
    });
  }
  /* LE RETOUR À LA LIGNE À L'ÉCRAN, SANS FAUSSER LA STRUCTURE (T177, revu après le Gardien T181, B1 et B2). Chaque
     ligne devient : son numéro, ses bandes d'indentation, puis son contenu (span.td-c). Seul le contenu passe à la
     ligne : la première rangée garde toujours le vrai retrait ; les rangées de suite sont décalées de 6 caractères (plus d'un niveau) de
     plus que la ligne, portent « → » dans la marge des numéros, et les bandes descendent avec elles. On coupe aux
     espaces, ou juste après « , », « ( », « [ » ou un « . » suivi d'un nom (<wbr>), jamais au milieu d'un nom : un nom
     plus long que la largeur fait défiler la ligne dans son cadre. Un code aligné en colonnes (une ligne dont le
     retrait n'est pas un multiple de 4 : une matrice, un dictionnaire aligné) ou marqué data-retour-ligne="non" ne
     passe jamais à la ligne (classe td-aligne : il défile dans son cadre). Les messages d'erreur et les consoles ne
     passent jamais à la ligne (les carets restent sous le bon mot). Rien ne change sur papier. */
  var COUPE = /([,(\[]|\.(?=[A-Za-z_]|$))/;
  // le dernier texte avant un nœud (ou le premier après), en descendant dans les morceaux colorés
  function texteVoisin(n, avant) {
    var x = avant ? n.previousSibling : n.nextSibling, parent = n.parentNode;
    while (!x && parent && !parent.classList.contains('td-c')) { x = avant ? parent.previousSibling : parent.nextSibling; parent = parent.parentNode; }
    while (x && x.nodeType === 1 && !x.matches('input')) x = avant ? x.lastChild : x.firstChild;
    return x && x.nodeType === 3 ? x : null;
  }
  function collerCase(input) {
    var colle = el('span', { class: 'td-colle' });
    input.parentNode.insertBefore(colle, input);
    var a = texteVoisin(colle, true);
    // le morceau déplacé garde sa coloration (la boîte tk-… qui l'entoure est recopiée)
    var habille = function (t, src) { var p = src.parentNode; if (p && p.nodeType === 1 && /\btk-/.test(p.className)) { var c = p.cloneNode(false); c.appendChild(t); return c; } return t; };
    // seulement le mot qui touche la case : après la dernière coupure possible (« append( » dans « liste.append( »)
    if (a) { var m = a.nodeValue.match(/(?:[^\s,(\[.]*[,(\[.]|[^\s,(\[.]+)$/); if (m && m[0]) { a.nodeValue = a.nodeValue.slice(0, -m[0].length); colle.appendChild(habille(document.createTextNode(m[0]), a)); } }
    // la case et ce qui la suit (« ), », « ): ») ne se séparent jamais ; s'il le faut, le mot d'avant passe seul au bout de la rangée
    // une case prévue pour moins de 5 caractères : 5 caractères à l'écran (CSS, td-trou-court ; rien ne change sur papier)
    if (parseFloat(input.style.width) < 5) input.classList.add('td-trou-court');
    var fin = el('span', { class: 'td-colle-fin' });
    colle.appendChild(fin); fin.appendChild(input);
    var b = texteVoisin(colle, false);
    if (b) { var n = b.nodeValue.match(/^[^\s,(\[]*[,(\[]?/); if (n && n[0]) { b.nodeValue = b.nodeValue.slice(n[0].length); fin.appendChild(habille(document.createTextNode(n[0]), b)); } }
  }
  function structurerLignes(pre, source) {
    var aligne = pre.getAttribute('data-retour-ligne') === 'non';
    if (aligne) pre.classList.add('td-aligne');
    // une ligne alignée sur la précédente (retrait qui n'est pas un multiple de 4 : suite entre parenthèses, rangée
    // d'une matrice, dictionnaire aligné) et la ligne qu'elle continue ne passent jamais à la ligne : leurs colonnes
    // gardent leur sens (elles défilent dans le cadre si besoin)
    var src = String(source || '').split('\n'), figees = {};
    src.forEach(function (l, i) {
      if (!l.trim() || decalage(l.replace(/\t/g, '    ')) % 4 === 0) return;
      figees[i] = true;
      for (var k = i - 1; k >= 0; k--) if (src[k].trim()) { figees[k] = true; if (decalage(src[k].replace(/\t/g, '    ')) % 4 === 0) break; }
    });
    var rang = 0;
    Array.prototype.forEach.call(pre.querySelectorAll(':scope > .td-l'), function (l) {
      var fige = !l.classList.contains('td-l-com') && !l.classList.contains('td-l-suite') && figees[rang];
      if (!l.classList.contains('td-l-com') && !l.classList.contains('td-l-suite')) rang++;
      if (fige) l.classList.add('td-l-fige');
      var c = el('span', { class: 'td-c' }), n = l.firstChild;
      while (n && n.nodeType === 1 && (n.classList.contains('td-num') || n.classList.contains('td-ind'))) n = n.nextSibling;
      while (n) { var suivant = n.nextSibling; c.appendChild(n); n = suivant; }
      l.appendChild(c);
      // les bandes rangées dans un morceau (code à trous) : sorties du contenu, devant lui (pas dans un commentaire aligné)
      for (;;) {
        var x = c.firstChild;
        while (x && x.nodeType === 3 && !x.nodeValue) x = x.nextSibling;
        while (x && x.nodeType === 1 && !x.classList.contains('td-ind') && !x.classList.contains('td-avant-com') && x.firstChild) {
          x = x.firstChild; while (x && x.nodeType === 3 && !x.nodeValue) x = x.nextSibling;
        }
        if (!x || x.nodeType !== 1 || !x.classList.contains('td-ind')) break;
        l.insertBefore(x, c);
      }
      // une case de code à trous reste avec le mot qui la touche, avant et après (T207 : « rechercher( » et sa case,
      // la case et « , v) » ne se séparent pas en passant à la ligne)
      Array.prototype.forEach.call(c.querySelectorAll('input.td-trou'), collerCase);
      if (aligne || fige) return;
      // des occasions de coupure juste après , ( [ et . devant un nom (dans le texte, jamais dans une case)
      var w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT, { acceptNode: function (x) { return x.parentNode.closest('.td-colle') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } }), textes = [];
      for (var t = w.nextNode(); t; t = w.nextNode()) if (COUPE.test(t.nodeValue)) textes.push(t);
      textes.forEach(function (t) {
        var morceaux = t.nodeValue.split(COUPE), f = document.createDocumentFragment();
        for (var i = 0; i < morceaux.length; i++) {
          if (!morceaux[i]) continue;
          f.appendChild(document.createTextNode(morceaux[i]));
          if (i % 2 === 1 && i < morceaux.length - 1) f.appendChild(document.createElement('wbr'));
        }
        t.parentNode.replaceChild(f, t);
      });
    });
  }
  function afficherCode(pre, opts) {
    opts = opts || {};
    if (pre.classList.contains('td-code-pret')) return pre.getAttribute('data-source');
    var code = (pre.textContent || '').replace(/^\n/, '').replace(/\s+$/, '');
    pre.setAttribute('data-source', code);
    var lignes = colorer(code, null, langue(pre)), suites = opts.suites || {}, num = 0;
    // --td-niv : le niveau d'indentation de la ligne ; une ligne trop longue pour l'écran passe à la ligne, sa suite
    // décalée d'un niveau de plus que la ligne (T177, R23)
    var niv = code.split('\n').map(function (l) { return Math.floor(decalage(l.replace(/\t/g, '    ')) / 4); });
    pre.innerHTML = lignes.map(function (l, i) {
      var st = niv[i] ? ' style="--td-niv:' + niv[i] + '"' : '';
      // une ligne trop large coupée (squelette imprimé) : sa suite porte « → » au lieu d'un numéro
      if (suites[i]) return '<span class="td-l td-l-suite"' + st + '><span class="td-num" aria-hidden="true">→</span>' + (l || ' ') + '</span>';
      return '<span class="td-l"' + st + '><span class="td-num" aria-hidden="true">' + (++num) + '</span>' + (l || ' ') + '</span>';
    }).join('');
    pre.classList.add('td-code-pret');
    commentairesAuDessus(pre);
    structurerLignes(pre, code);
    // un texte qui n'est pas du code (data-langage="texte") n'a pas de numéros de ligne (T140)
    if (lignes.length < 2 || opts.sansNumeros || pre.getAttribute('data-numeros') === 'non' || langue(pre) === 'texte') pre.classList.add('td-sans-num');
    if (lignes.length > CODE_SECABLE) pre.classList.add('td-code-long');     // sur papier : peut passer à la page suivante (T123d)
    return code;
  }

  // message d'erreur de Python, coloré (gras, souligné : lisible en noir et blanc)
  function colorerErreur(texte) {
    return texte.replace(/\s+$/, '').split('\n').map(function (l) {
      var m;
      if (/^Traceback/.test(l)) return '<span class="er-entete">' + esc(l) + '</span>';
      if ((m = l.match(/^(\s*File )(".*?")(, line )(\d+)(.*)$/))) return esc(m[1]) + '<span class="er-fichier">' + esc(m[2]) + '</span>' + esc(m[3]) + '<b class="er-ligne">' + m[4] + '</b>' + esc(m[5]);
      if (/^\s*[\^~]+\s*$/.test(l)) return '<b class="er-fleche">' + esc(l) + '</b>';
      if ((m = l.match(/^(\w*(?:Error|Exception|Warning|Interrupt|Exit))(:?)(.*)$/))) return '<b class="er-type">' + esc(m[1]) + '</b>' + esc(m[2]) + '<span class="er-msg">' + esc(m[3]) + '</span>';
      if (/^\s{4}\S/.test(l)) return '<span class="er-code">' + colorerMots(l) + '</span>';
      return esc(l);
    }).map(function (l) { return '<span class="td-l">' + (l || ' ') + '</span>'; }).join('');
  }

  /* ── Les erreurs de Python, expliquées en français ── */

  var ERREURS = [
    [/SyntaxError: expected ':'/, 'Il manque les <b>deux-points</b> <code>:</code> à la fin de la ligne. Ils sont obligatoires après <code>for</code>, <code>while</code>, <code>if</code>, <code>elif</code>, <code>else</code> et <code>def</code>.'],
    [/SyntaxError: unterminated string literal/, 'Une <b>chaîne de caractères</b> n\'est pas fermée : il manque un guillemet à la fin du texte.'],
    [/SyntaxError: '(\(|\[|\{)' was never closed/, 'Une <b>parenthèse</b> (ou un crochet) est ouverte mais jamais fermée.'],
    [/SyntaxError: unmatched '(.)'/, 'Il y a une parenthèse (ou un crochet) <b>fermante en trop</b>.'],
    [/SyntaxError: invalid syntax\. Maybe you meant '==' or ':=' instead of '='/, 'Pour <b>comparer</b>, on écrit <code>==</code>. Un seul <code>=</code> sert à donner une valeur à une variable.'],
    [/SyntaxError: cannot assign to/, 'À gauche du signe <code>=</code>, il faut un <b>nom de variable</b>. Pour comparer, on écrit <code>==</code>.'],
    [/SyntaxError: invalid syntax/, 'Python ne comprend pas cette ligne : un mot, un signe ou une parenthèse est mal placé. Regarde l\'endroit montré par les <code>^</code>.'],
    [/IndentationError: expected an indented block/, 'Après une ligne qui finit par <code>:</code>, la ligne suivante doit être <b>décalée</b> (4 espaces) : c\'est le bloc qui est répété ou exécuté.'],
    [/IndentationError: unexpected indent/, 'Cette ligne est <b>décalée sans raison</b> : elle ne suit pas une ligne qui finit par <code>:</code>.'],
    [/IndentationError: unindent does not match/, 'Ce décalage ne correspond à <b>aucun bloc</b> au-dessus : aligne la ligne avec le bloc auquel elle appartient.'],
    [/NameError: name '(\w+)' is not defined\. Did you mean: '(\w+)'/, 'Python ne connaît pas le nom <code>$1</code>. Il te propose <code>$2</code> : sans doute une <b>faute de frappe</b>.'],
    [/NameError: name '(\w+)' is not defined/, 'Python ne connaît pas le nom <code>$1</code> : la variable n\'a pas encore reçu de valeur à ce moment-là, ou son nom est mal écrit. S\'il s\'agit d\'un texte, il faut des guillemets.'],
    [/TypeError: can only concatenate str \(not "(\w+)"\) to str/, 'On ne peut pas coller (<code>+</code>) un texte et un nombre. Transforme le nombre en texte avec <code>str()</code>, ou utilise une virgule dans <code>print</code>.'],
    [/TypeError: unsupported operand type\(s\) for (\S+): '(\w+)' and '(\w+)'/, 'L\'opération <code>$1</code> n\'est pas possible entre un <code>$2</code> et un <code>$3</code>. Vérifie le type de chaque valeur (un nombre lu avec <code>input</code> est un texte : <code>int()</code> le transforme en nombre).'],
    [/TypeError: '(\w+)' object cannot be interpreted as an integer/, '<code>range</code> attend des <b>nombres entiers</b>, pas un <code>$1</code>.'],
    [/TypeError: '(\w+)' object is not iterable/, 'On ne peut pas parcourir un <code>$1</code> avec <code>for</code>. Pour répéter n fois, écris <code>for i in range(n):</code>.'],
    [/TypeError: '(\w+)' object is not callable/, 'Des parenthèses suivent un <code>$1</code>, comme si c\'était une fonction. Une variable porte peut-être le nom d\'une fonction.'],
    [/TypeError: (\w+)\(\) takes (\d+) positional arguments? but (\d+) (were|was) given/, 'La fonction <code>$1</code> attend $2 valeur(s) entre parenthèses, mais elle en a reçu $3.'],
    [/TypeError: (\w+)\(\) missing/, 'Il manque une valeur entre les parenthèses de <code>$1</code>.'],
    [/ValueError: invalid literal for int\(\) with base 10: '(.*)'/, '<code>int()</code> ne peut pas transformer <code>\'$1\'</code> en nombre entier.'],
    [/ZeroDivisionError/, 'Une <b>division par zéro</b> : c\'est impossible, en Python comme en maths.'],
    [/IndexError: (\w+) index out of range/, 'L\'indice demandé est <b>trop grand</b> : il n\'y a pas d\'élément à cette place. Le premier indice est 0, le dernier est <code>len(…) - 1</code>.'],
    [/KeyError: (.*)/, 'La clé <code>$1</code> n\'existe pas dans le dictionnaire.'],
    [/AttributeError: '(\w+)' object has no attribute '(\w+)'/, 'Un <code>$1</code> n\'a pas de méthode ou d\'attribut <code>$2</code>.'],
    [/RecursionError/, 'La fonction s\'appelle elle-même <b>sans jamais s\'arrêter</b> : il manque un cas de base.'],
    [/EOFError/, 'Le programme demande une saisie (<code>input</code>) de plus que ce que la page fournit : chaque <code>input()</code> lit une ligne, et il n\'y en a plus.'],
    [/ModuleNotFoundError: No module named '(\w+)'/, 'Le module <code>$1</code> n\'existe pas ici (ou son nom est mal écrit).']
  ];
  var VOCABULAIRE = [
    ['Traceback (most recent call last)', 'trace des appels (le plus récent en dernier)'],
    ['File "…", line N', 'fichier « … », ligne N : là où Python s\'est arrêté'],
    ['^^^^', 'l\'endroit précis de l\'erreur'],
    ['Did you mean', 'voulais-tu dire'],
    ['is not defined', 'n\'est pas défini']
  ];
  function expliquerErreur(texte) {
    var derniere = texte.replace(/\s+$/, '').split('\n').pop();
    for (var i = 0; i < ERREURS.length; i++) {
      var m = derniere.match(ERREURS[i][0]);
      if (m) return ERREURS[i][1].replace(/\$(\d)/g, function (_, n) { return esc(m[+n] || ''); });
    }
    return 'Lis la dernière ligne : elle donne le <b>type</b> de l\'erreur. La ligne <code>File …, line N</code> dit où Python s\'est arrêté.';
  }
  function ligneErreur(texte) {
    var m = texte.match(/line (\d+)(?![\s\S]*line \d+)/);
    return m ? +m[1] : null;
  }
  // bloc « message d'erreur » + bouton « Expliquer en français »
  function blocErreur(texte, parent) {
    var box = el('div', { class: 'td-erreur-bloc' });
    var pre = el('pre', { class: 'td-erreur td-code-pret', html: colorerErreur(texte) });
    var idExp = nouvelId('exp');
    var exp = el('div', { class: 'td-explication', id: idExp, hidden: true });
    exp.innerHTML = '<p><b>En français :</b> ' + expliquerErreur(texte) + '</p>' +
      '<p class="td-vocab">' + VOCABULAIRE.map(function (v) { return '<span><code>' + esc(v[0]) + '</code> : ' + esc(v[1]) + '</span>'; }).join(' · ') + '</p>';
    var bouton = el('button', { type: 'button', class: 'td-bouton td-petit', 'aria-expanded': 'false', 'aria-controls': idExp, text: 'Expliquer en français' });
    bouton.addEventListener('click', function () {
      var ouvert = exp.hidden;
      exp.hidden = !ouvert; bouton.setAttribute('aria-expanded', String(ouvert));
      bouton.textContent = ouvert ? 'Masquer l\'explication' : 'Expliquer en français';
    });
    box.appendChild(el('p', { class: 'td-etiquette-console', text: 'erreur' }));
    box.appendChild(pre); box.appendChild(bouton); box.appendChild(exp);
    if (parent) parent.appendChild(box);
    return box;
  }
  // console compacte : une ligne de sortie par ligne de texte
  function console_(texte, classe) {
    var lignes = String(texte).replace(/\s+$/, '').split('\n');
    var c = el('pre', { class: 'td-console ' + (classe || ''), html: lignes.map(function (l) { return '<span class="td-l">' + (esc(l) || ' ') + '</span>'; }).join('') });
    c.tdSource = lignes.join('\n');      // le texte, pour la largeur sur papier (T261)
    return c;
  }

  /* ── Python à la demande, dans un Worker (on peut l'arrêter) ── */

  var python = { worker: null, pret: null, attente: {}, n: 0 };
  // le lanceur Python du Worker (T123c) : la sortie comparée ne contient que ce qu'affiche le programme ;
  // l'invite d'input() et la saisie (écrites comme dans un terminal) et les print des tests cachés ne sont
  // qu'affichés. Les cadres de la fonction de saisie ne figurent pas dans le message d'erreur.
  var PY_LANCEUR = [
    'import sys, traceback, linecache, builtins',
    'class _TdFlux:',
    '    encoding = "utf-8"',
    '    def __init__(self, seg, genre):',
    '        self.seg, self.genre = seg, genre',
    '    def write(self, t):',
    '        self.seg.append((self.genre, str(t)))',
    '        return len(t)',
    '    def flush(self):',
    '        pass',
    '    def isatty(self):',
    '        return False',
    'def _td_lancer(src, tests, nom, pre="", graine="", saisies=False):',
    '    linecache.cache[nom] = (len(src), None, src.splitlines(True), nom)',
    '    g = {"__name__": "__main__"}',
    '    seg = []',
    '    vrais = (sys.stdout, sys.stderr, builtins.input)',
    '    def saisir(invite=""):',
    '        seg.append(("invite", str(invite)))',
    '        l = sys.stdin.readline()',
    '        if not l:',
    '            raise EOFError("EOF when reading a line")',
    '        l = l[:-1] if l.endswith("\\n") else l',
    '        seg.append(("invite", l + "\\n"))',
    '        return l',
    '    def rapport(e):',
    '        tb = e.__traceback__.tb_next if e.__traceback__ else None',
    '        t = tb',
    '        while t is not None and t.tb_next is not None:',
    '            if t.tb_next.tb_frame.f_code is saisir.__code__:',
    '                t.tb_next = None',
    '                break',
    '            t = t.tb_next',
    '        return "".join(traceback.format_exception(type(e), e, tb))',
    '    def fin(etat, detail):',
    '        sys.stdout, sys.stderr, builtins.input = vrais',
    '        return [etat, detail, "".join(t for k, t in seg if k == "prog"), "".join(t for k, t in seg)]',
    '    sys.stdout = sys.stderr = _TdFlux(seg, "prog")',
    '    if saisies:',
    '        builtins.input = saisir',
    '    try:',
    '        if pre:',
    '            try:',
    '                exec(compile(pre, "preambule.py", "exec"), g)',
    '            except BaseException as e:',
    '                return fin("erreur", rapport(e))',
    '        if graine != "":',
    '            import random',
    '            random.seed(int(graine) if graine.lstrip("-").isdigit() else graine)',
    '        try:',
    '            exec(compile(src, nom, "exec"), g)',
    '        except SystemExit:',
    '            pass',
    '        except BaseException as e:',
    '            return fin("erreur", rapport(e))',
    '        if tests:',
    '            sys.stdout = sys.stderr = _TdFlux(seg, "test")',
    '            try:',
    '                exec(compile(tests, "tests.py", "exec"), g)',
    '            except AssertionError as e:',
    '                return fin("test", str(e))',
    '            except BaseException as e:',
    '                return fin("test", rapport(e))',
    '        return fin("ok", "")',
    '    finally:',
    '        sys.stdout, sys.stderr, builtins.input = vrais'
  ].join('\n');
  function sourceWorker(url) {
    return [
      'importScripts(' + JSON.stringify(url) + ');',
      'var py = loadPyodide({ indexURL: ' + JSON.stringify(url.replace(/[^/]*$/, '')) + ' }).then(function (p) {',
      '  p.runPython(' + JSON.stringify(PY_LANCEUR) + ');',
      '  p.setStdin({ error: true });',
      '  return p;',
      '});',
      'self.onmessage = function (e) {',
      '  var d = e.data, autre = [];',
      '  py.then(function (p) {',
      '    p.setStdout({ batched: function (s) { autre.push(s); } });',
      '    p.setStderr({ batched: function (s) { autre.push(s); } });',
      '    var saisies = typeof d.entrees === "string";',
      '    if (saisies) { var L = d.entrees.split("\\n"), k = 0; p.setStdin({ stdin: function () { return k < L.length ? L[k++] : undefined; } }); }',
      '    else p.setStdin({ error: true });',
      '    var r = p.globals.get("_td_lancer")(d.code, d.tests || "", d.fichier || "mon_code.py", d.pre || "", d.graine || "", saisies).toJs();',
      '    var plus = autre.length ? "\\n" + autre.join("\\n") : "";',
      '    self.postMessage({ id: d.id, etat: r[0], detail: r[1], sortie: r[2] + plus, vue: r[3] + plus });',
      '  }).catch(function (err) { self.postMessage({ id: d.id, etat: "indisponible", detail: String(err) }); });',
      '};'
    ].join('\n');
  }
  function demarrerPython(url) {
    var blob = new Blob([sourceWorker(url)], { type: 'text/javascript' });
    python.worker = new Worker(URL.createObjectURL(blob));
    python.worker.onmessage = function (e) {
      var f = python.attente[e.data.id]; delete python.attente[e.data.id];
      if (f) f(e.data);
    };
    python.worker.onerror = function (e) {
      if (e && e.preventDefault) e.preventDefault();      // erreur traitée : rien dans la console
      Object.keys(python.attente).forEach(function (k) { python.attente[k]({ etat: 'indisponible' }); });
      python.attente = {}; python.worker = null; python.charge = false;
    };
  }
  function lancerPython(url, code, tests, fichier, premier, extra) {
    return new Promise(function (resoudre) {
      try { if (!python.worker) demarrerPython(url); } catch (e) { resoudre({ etat: 'indisponible' }); return; }
      var id = ++python.n;
      // le premier lancement charge Python : on lui laisse plus de temps
      var limite = setTimeout(function () {
        if (!python.attente[id]) return;
        delete python.attente[id];
        python.worker.terminate(); python.worker = null; python.charge = false;   // il faudra recharger Python
        resoudre({ etat: premier ? 'indisponible' : 'trop-long' });
      }, premier ? 240000 : DELAI_PYTHON);
      python.attente[id] = function (r) { clearTimeout(limite); resoudre(r); };
      extra = extra || {};
      python.worker.postMessage({ id: id, code: code, tests: tests, fichier: fichier, pre: extra.pre || '', graine: extra.graine || '', entrees: extra.entrees === undefined || extra.entrees === null ? null : extra.entrees });
    });
  }

  /* ── L'éditeur de code (modèle : Lagon Arena) ── */

  var AIDE_MOTS = {
    'for': ['pour', 'répète pour chaque valeur'], 'while': ['tant que', 'répète tant que la condition est vraie'],
    'if': ['si', 'teste une condition'], 'elif': ['sinon si', 'autre condition'], 'else': ['sinon', 'tous les autres cas'],
    'in': ['dans', 'parcourt les valeurs de…'], 'range': ['intervalle', 'les entiers de début à fin (exclue)'],
    'print': ['afficher', 'affiche des valeurs'], 'input': ['saisir', 'demande un texte'], 'len': ['longueur', 'nombre d\'éléments'],
    'def': ['définir', 'crée une fonction'], 'return': ['renvoyer', 'renvoie le résultat'], 'and': ['et', 'les deux vraies'],
    'or': ['ou', 'au moins une vraie'], 'not': ['non', 'le contraire'], 'True': ['vrai', ''], 'False': ['faux', ''],
    'break': ['sortir', 'quitte la boucle'], 'int': ['entier', 'transforme en entier'], 'str': ['texte', 'transforme en texte'],
    'float': ['décimal', 'transforme en nombre à virgule'], 'abs': ['valeur absolue', ''], 'min': ['minimum', ''], 'max': ['maximum', ''],
    'sum': ['somme', ''], 'round': ['arrondir', ''], 'None': ['rien', '']
  };
  var METHODES = {
    str: ['upper', 'lower', 'replace', 'split', 'strip', 'count', 'find', 'startswith', 'endswith', 'join'],
    list: ['append', 'pop', 'insert', 'remove', 'sort', 'reverse', 'index', 'count']
  };
  var DEBUT_LIGNE = ['for', 'while', 'if', 'elif', 'else', 'def', 'return', 'print', 'break', 'continue', 'pass'];

  function Editeur(conteneur, valeur, etiquette, surChange) {
    var self = this;
    this.surChange = surChange || function () { };
    this.echap = false; this.choix = []; this.sel = 0;
    var idAide = nouvelId('aide'), idListe = nouvelId('ac');
    this.racine = el('div', { class: 'td-editeur' });
    this.gouttiere = el('div', { class: 'td-gouttiere', 'aria-hidden': 'true' });
    this.zone = el('div', { class: 'td-ed-zone' });
    this.pre = el('pre', { class: 'td-ed-rendu', 'aria-hidden': 'true' });
    this.ta = el('textarea', {
      class: 'td-ed-texte', spellcheck: 'false', autocomplete: 'off', autocapitalize: 'off', autocorrect: 'off', wrap: 'off',
      'aria-label': etiquette || 'Ton code Python', 'aria-describedby': idAide, 'aria-autocomplete': 'list',
      'aria-controls': idListe, 'aria-expanded': 'false', rows: '6'
    });
    this.zone.appendChild(this.pre); this.zone.appendChild(this.ta);
    this.racine.appendChild(this.gouttiere); this.racine.appendChild(this.zone);
    this.liste = el('ul', { class: 'td-ac', id: idListe, role: 'listbox', 'aria-label': 'Propositions', hidden: true });
    this.info = el('p', { class: 'td-ed-info', 'aria-live': 'polite' });
    this.aide = el('p', { class: 'td-ed-aide', id: idAide, text: 'Tab indente. Ctrl+Espace propose la suite du mot. Échap puis Tab pour sortir de l\'éditeur.' });
    conteneur.appendChild(this.racine); conteneur.appendChild(this.liste); conteneur.appendChild(this.info); conteneur.appendChild(this.aide);
    this.ta.value = valeur || '';
    this.ta.addEventListener('input', function (e) {
      self.rendre(); self.surChange(self.ta.value);
      if (e.inputType === 'insertText' && e.data && /[\w.\u00c0-\u024f]/.test(e.data)) self.proposer(false);
      else if (e.inputType === 'deleteContentBackward' && self.ouvert()) self.proposer(false);
      else self.fermer();
    });
    this.ta.addEventListener('keydown', function (e) { self.touche(e); });
    this.ta.addEventListener('blur', function () { self.echap = false; setTimeout(function () { self.fermer(); self.rendre(); }, 150); });
    ['click', 'keyup', 'focus'].forEach(function (ev) {
      self.ta.addEventListener(ev, function (e) { if (!(e.key && /Arrow(Up|Down)/.test(e.key) && self.ouvert())) self.rendre(); });
    });
    this.zone.addEventListener('scroll', function () { self.fermer(); });
    this.rendre();
  }
  Editeur.prototype.valeur = function (v) { if (v === undefined) return this.ta.value; this.ta.value = v; this.rendre(); };
  Editeur.prototype.rendre = function (ligneErr) {
    var v = this.ta.value, lignes = v.split('\n');
    var focus = document.activeElement === this.ta;
    var c = v.slice(0, this.ta.selectionStart).split('\n').length - 1;
    var bloc = focus ? blocDe(lignes, c) : null;
    if (ligneErr !== undefined) this.err = ligneErr;
    var err = this.err, rendu = colorer(v, bloc);
    this.pre.innerHTML = rendu.map(function (l, i) {
      var cls = i + 1 === err ? ' td-l-err' : bloc && i === bloc.entete ? ' td-l-entete' : '';
      return '<span class="td-l' + cls + '">' + (l || ' ') + '</span>';
    }).join('');
    this.gouttiere.innerHTML = lignes.map(function (_, i) {
      var cls = i + 1 === err ? 'err' : bloc && i >= bloc.entete && i <= bloc.fin ? 'bloc' : '';
      return '<span class="' + cls + '">' + (i + 1) + '</span>';
    }).join('');
    var large = Math.max.apply(null, lignes.map(function (l) { return l.length; }).concat([24]));
    this.ta.style.minWidth = this.pre.style.minWidth = 'calc(' + (large + 2) + 'ch + 1.2rem)';
    this.ta.style.height = 'auto'; this.ta.style.height = this.ta.scrollHeight + 'px';
    if (focus && !this.ouvert()) {
      if (bloc) {
        var nom = { 'for': 'la boucle for', 'while': 'la boucle while', 'if': 'le if', 'elif': 'le elif', 'else': 'le else', 'def': 'la fonction' }[bloc.mot] || 'le bloc';
        this.info.innerHTML = c === bloc.entete
          ? 'Ligne ' + (c + 1) + ' : en-tête de <b>' + nom + '</b>, son bloc va jusqu\'à la ligne ' + (bloc.fin + 1) + '.'
          : 'Ligne ' + (c + 1) + ' : dans <b>' + nom + '</b> de la ligne ' + (bloc.entete + 1) + '.';
      } else this.info.textContent = 'Ligne ' + (c + 1) + ' : hors de tout bloc.';
    }
  };
  Editeur.prototype.inserer = function (txt, debut, fin, curseur) {
    this.ta.setRangeText(txt, debut, fin, 'end');
    if (curseur !== undefined) this.ta.selectionStart = this.ta.selectionEnd = debut + curseur;
    this.ta.dispatchEvent(new Event('input'));
  };
  // ce qui a du sens à cet endroit : mots-clés, variables déjà définies, méthodes du type
  Editeur.prototype.suggestions = function (mot, avant) {
    var v = this.ta.value, out = [], vus = {};
    var m0 = sansAccents(mot).toLowerCase();
    function ajouter(nom, genre, role) {
      if (vus[nom] || nom === mot) return;
      var fr = AIDE_MOTS[nom] ? sansAccents(AIDE_MOTS[nom][0]).replace(/\s/g, '') : '';
      var n = nom.toLowerCase(), s = null;
      if (n.indexOf(m0) === 0) s = 0; else if (fr && fr.indexOf(m0.replace(/\s/g, '')) === 0) s = 1; else if (m0.length > 1 && n.indexOf(m0) > 0) s = 2;
      if (s === null) return;
      vus[nom] = 1; out.push({ nom: nom, genre: genre, role: role || (AIDE_MOTS[nom] ? AIDE_MOTS[nom][0] : ''), s: s });
    }
    var pt = avant.match(/([A-Za-z_]\w*|["')\]])\.$/);
    if (pt) {                      // après un point : les méthodes
      var t = null, nomVar = pt[1];
      if (/["']/.test(nomVar)) t = 'str';
      else if (nomVar === ']') t = 'list';
      else {
        var aff = v.match(new RegExp('\\b' + nomVar + '\\s*=\\s*(.)'));
        if (aff) t = aff[1] === '[' ? 'list' : /["'i]/.test(aff[1]) ? 'str' : null;
      }
      (t ? METHODES[t] : METHODES.str.concat(METHODES.list)).forEach(function (n) { ajouter(n, 'méthode', t ? 'de ' + t : ''); });
    } else {
      var debut = avant.trim() === '';
      var noms = {}, re = /^\s*(?:for\s+(\w+)\s+in|def\s+(\w+)|(\w+)\s*=[^=])/gm, r;
      while ((r = re.exec(v))) noms[r[1] || r[2] || r[3]] = r[2] ? 'fonction' : 'variable';
      var param = /def\s+\w+\s*\(([^)]*)\)/g;
      while ((r = param.exec(v))) r[1].split(',').forEach(function (p) { p = p.trim().split('=')[0].trim(); if (p) noms[p] = 'variable'; });
      Object.keys(noms).forEach(function (n) { ajouter(n, noms[n], noms[n]); });
      if (debut) DEBUT_LIGNE.forEach(function (n) { ajouter(n, 'mot-clé'); });
      else {
        if (/\bfor\s+\w+\s+in\s+\w*$/.test(avant)) ajouter('range', 'fonction');
        ['in', 'and', 'or', 'not', 'True', 'False', 'None', 'range', 'len', 'int', 'str', 'float', 'input', 'abs', 'min', 'max', 'sum', 'round'].forEach(function (n) { ajouter(n, MOTS.indexOf(n) >= 0 ? 'mot-clé' : 'fonction'); });
      }
    }
    out.sort(function (a, b) { return a.s - b.s || (a.genre === 'variable' ? -1 : 0) - (b.genre === 'variable' ? -1 : 0) || a.nom.length - b.nom.length; });
    return out.slice(0, 7);
  };
  Editeur.prototype.proposer = function (force) {
    var v = this.ta.value, s = this.ta.selectionStart;
    var deb = v.lastIndexOf('\n', s - 1) + 1, avant = v.slice(deb, s);
    if (/#/.test(avant) || (avant.split(/["']/).length % 2 === 0)) return this.fermer();   // dans un commentaire ou une chaîne
    var m = avant.match(/[A-Za-z_\u00c0-\u024f][\w\u00c0-\u024f]*$/) || (/\.$/.test(avant) ? [''] : null);
    if (!m || (!force && m[0] === '' && !/\.$/.test(avant))) return this.fermer();
    if (/^[\w(]/.test(v.slice(s))) return this.fermer();
    this.mot = { debut: s - m[0].length, mot: m[0] };
    this.choix = this.suggestions(m[0], avant.slice(0, avant.length - m[0].length));
    if (!this.choix.length) return this.fermer();
    this.sel = 0; this.dessiner();
  };
  Editeur.prototype.dessiner = function () {
    var self = this;
    this.liste.innerHTML = '';
    this.choix.forEach(function (c, k) {
      var li = el('li', { role: 'option', id: self.liste.id + '-' + k, 'aria-selected': String(k === self.sel), class: k === self.sel ? 'on' : '' }, [
        el('code', { text: c.nom + (c.genre === 'fonction' || c.genre === 'méthode' ? '()' : '') }),
        el('span', { class: 'td-ac-role', text: c.genre + (c.role && c.role !== c.genre ? ' · ' + c.role : '') })
      ]);
      li.addEventListener('mousedown', function (e) { e.preventDefault(); self.sel = k; self.accepter(); });
      self.liste.appendChild(li);
    });
    this.liste.hidden = false;
    this.ta.setAttribute('aria-expanded', 'true');
    this.ta.setAttribute('aria-activedescendant', this.liste.id + '-' + this.sel);
    // position : sous le mot (police à chasse fixe)
    var cs = getComputedStyle(this.ta), v = this.ta.value, s = this.mot.debut;
    var ligne = v.slice(0, s).split('\n').length - 1, col = s - (v.lastIndexOf('\n', s - 1) + 1);
    var lh = parseFloat(cs.lineHeight) || 20, cw = this.largeurCar();
    var zr = this.zone.getBoundingClientRect(), pr = this.liste.parentNode.getBoundingClientRect();
    var x = zr.left - pr.left + parseFloat(cs.paddingLeft) + col * cw - this.zone.scrollLeft;
    var y = zr.top - pr.top + parseFloat(cs.paddingTop) + (ligne + 1) * lh + 2;
    this.liste.style.left = Math.max(0, Math.min(x, pr.width - this.liste.offsetWidth)) + 'px';
    this.liste.style.top = y + 'px';
    var c = this.choix[this.sel];
    this.info.textContent = c.nom + ' : ' + c.genre + (c.role && c.role !== c.genre ? ', ' + c.role : '') + '. Entrée pour choisir.';
  };
  Editeur.prototype.largeurCar = function () {
    if (this.cw) return this.cw;
    var cs = getComputedStyle(this.ta), m = el('span', { text: 'MMMMMMMMMM' });
    m.style.cssText = 'position:absolute;visibility:hidden;white-space:pre;font-family:' + cs.fontFamily + ';font-size:' + cs.fontSize;
    document.body.appendChild(m); this.cw = m.getBoundingClientRect().width / 10; m.remove();
    return this.cw;
  };
  Editeur.prototype.fermer = function () {
    this.liste.hidden = true; this.choix = [];
    this.ta.setAttribute('aria-expanded', 'false'); this.ta.removeAttribute('aria-activedescendant');
  };
  Editeur.prototype.ouvert = function () { return !this.liste.hidden && this.choix.length > 0; };
  Editeur.prototype.accepter = function () {
    var c = this.choix[this.sel]; if (!c) return;
    var s = this.ta.selectionStart, txt = c.nom, cur;
    if (c.genre === 'fonction' || c.genre === 'méthode') { txt += '()'; cur = txt.length - 1; }
    else if (['for', 'while', 'if', 'elif', 'in', 'and', 'or', 'not', 'return'].indexOf(c.nom) >= 0) txt += ' ';
    else if (c.nom === 'else') txt += ':';
    this.fermer();
    this.inserer(txt, this.mot.debut, s, cur);
  };
  Editeur.prototype.touche = function (e) {
    var ta = this.ta, v = ta.value, s = ta.selectionStart, f = ta.selectionEnd;
    if (this.echap && e.key === 'Tab') { this.echap = false; return; }       // sortir de l'éditeur (WCAG 2.1.2)
    if (['Shift', 'Control', 'Alt', 'Meta'].indexOf(e.key) < 0) this.echap = false;
    if (this.ouvert()) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault(); this.sel = (this.sel + (e.key === 'ArrowDown' ? 1 : -1) + this.choix.length) % this.choix.length; this.dessiner(); return;
      }
      if (e.key === 'Enter' || e.key === 'Tab') { e.preventDefault(); this.accepter(); return; }
      if (e.key === 'Escape') { e.preventDefault(); this.fermer(); return; }
    }
    if (e.key === 'Escape') { this.echap = true; this.info.textContent = 'Appuie sur Tab pour sortir de l\'éditeur.'; return; }
    if (e.key === ' ' && e.ctrlKey) { e.preventDefault(); this.proposer(true); return; }
    var deb = v.lastIndexOf('\n', s - 1) + 1;
    if (e.key === 'Tab') {
      e.preventDefault();
      if (s === f && !e.shiftKey) { this.inserer('    ', s, f); return; }
      var finL = v.indexOf('\n', f - (f > s && v[f - 1] === '\n' ? 1 : 0)), fin = finL < 0 ? v.length : finL;
      var bloc = v.slice(deb, fin).split('\n').map(function (l) { return e.shiftKey ? l.replace(/^ {1,4}/, '') : '    ' + l; }).join('\n');
      ta.setRangeText(bloc, deb, fin, 'select'); ta.dispatchEvent(new Event('input'));
    } else if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      var ligne = v.slice(deb, s), ind = ligne.match(/^ */)[0];
      if (/:\s*(#.*)?$/.test(ligne)) ind += '    ';
      else if (/^\s*(return|break|continue|pass)\b/.test(ligne)) ind = ind.slice(4);
      this.inserer('\n' + ind, s, f);
    } else if (e.key === 'Backspace' && s === f) {
      var av = v.slice(deb, s);
      if (av.length >= 4 && /^ +$/.test(av)) { e.preventDefault(); this.inserer('', s - (av.length % 4 || 4), s); }
    }
  };

  /* ── Retours bienveillants ─────────────────── */

  /* L'échelle d'aide (T140, revue en T177 ; goûts G5, G8, G59 et G60 de l'enseignant, pour les trois niveaux). La page
     dit d'abord seulement si c'est juste, puis aide peu à peu, toujours au clic :
     - avant tout essai : rien (on essaie seul·e ou à deux) ;
     - après 1 essai faux (premier seuil) : « Pas encore. Réessaie. » et le bouton « Un coup de pouce » : il montre
       d'abord ce qui ne va pas dans la dernière réponse (retour ciblé data-si, data-retour d'une option, cases
       fausses, ligne où la sortie diffère, test qui échoue…), puis les coups de pouce de la question (p.td-aide),
       un par un ; ils disent où regarder, jamais la réponse ;
     - après 2 essais faux (second seuil), ou quand tous les coups de pouce ont été lus : « Voir la correction » ;
     - une réponse rédigée (libre) : la correction après avoir écrit quelque chose ; une question juste garde sa
       correction, pour comparer.
     Réglages : data-seuils="1 2" (défaut) sur <main>, une partie ou une question : essais faux avant le coup de pouce,
     avant la correction ; data-retours="aussitot" : le retour ciblé dès le 1er essai, sans clic (comportement d'avant).
     Les messages ne disent que ce qui est vrai (R3) : aucun message tiré au hasard. */
  var BRAVO = ['Juste !'];
  var ENCORE = ['Pas encore. Réessaie.'];
  var SEUILS = [1, 2];
  function attributProche(e, nom) { var x = e.closest('[' + nom + ']'); return x ? x.getAttribute(nom) : null; }
  // data-tolerer="casse accord" (question, partie ou <main>) : ajouté au mode de comparaison (T177)
  function modeAvec(s, base) {
    var t = (attributProche(s, 'data-tolerer') || '').trim().split(/\s+/).filter(function (x) { return x === 'casse' || x === 'accord'; });
    // T510 : data-fichiers="Makefile|LISEZMOI" (question, partie ou <main>), les fichiers sans extension du mode « commande »
    var f = base === 'commande' && attributProche(s, 'data-fichiers');
    return [base].concat(t, f ? ['fichiers:' + encodeURIComponent(f)] : []).join('+');
  }

  /* ── Une question ──────────────────────────── */

  function Question(feuille, section, rang, index) {
    this.f = feuille; this.s = section; this.rang = rang;
    this.type = section.getAttribute('data-type');
    this.id = section.id || ('q' + (index || rang));
    section.id = this.id;
    // data-support="papier" : imprimée seulement, jamais comptée ; data-support="ecran" : à l'écran seulement
    this.support = section.getAttribute('data-support') || '';
    // « Écris le programme » : obligatoire si la page porte data-code="obligatoire" (défaut de nouveau-td.py, 21/11)
    // ou si la question porte data-obligatoire ; data-bonus en fait toujours un bonus
    var codeObligatoire = section.hasAttribute('data-obligatoire') || !!section.closest('[data-code="obligatoire"]');
    // une partie « Pour aller plus loin » (section.td-aller-plus-loin, décision de l'enseignant du 01/12) : ses questions
    // sont hors du tronc de la feuille, comptées à part
    this.loin = !!section.closest('.td-aller-plus-loin');
    this.bonus = this.loin || section.hasAttribute('data-bonus') || (this.type === 'code' && !codeObligatoire);
    this.compte = this.support !== 'papier' && this.type !== 'libre';
    this.etat = feuille.memoire.q[this.id] || { essais: 0, aides: 0 };
    this.juste = !!this.etat.juste;
  }
  Question.prototype.enregistrer = function () {
    this.etat.juste = this.juste;
    this.f.memoire.q[this.id] = this.etat;
    this.f.sauver();
  };
  Question.prototype.monter = function () {
    var q = this, s = this.s, idTitre = nouvelId('titre');
    s.classList.add('td-q-prete');
    s.setAttribute('aria-labelledby', idTitre);
    // une question des deux supports peut avoir un autre numéro sur papier (après des questions d'un seul support)
    // le mot « Question » dans sa propre boîte (T140) : une mise en page compacte peut ne garder que le numéro sur papier
    var numero = function (n) { return [el('span', { class: 'td-q-mot', text: 'Question ' }), String(n)]; };
    var num = this.numPapier !== null && this.numPapier !== undefined && this.numPapier !== this.rang
      ? el('span', { class: 'td-q-num' }, [el('span', { class: 'td-num-ecran' }, numero(this.rang)), el('span', { class: 'td-num-papier', 'aria-hidden': 'true' }, numero(this.numPapier))])
      : el('span', { class: 'td-q-num' }, numero(this.rang));
    // dans un exercice (section.td-exercice, titre h3), la question est un titre de niveau 4 (T140)
    var titre = el(s.closest('.td-exercice') ? 'h4' : 'h3', { class: 'td-q-titre', id: idTitre }, [
      num,
      this.type === 'libre' && this.support !== 'papier' ? el('span', { class: 'td-q-bonus td-ecran-seul', text: 'non corrigée en ligne' }) : null,
      // une question bonus du tronc : à l'écran, la pastille « [symbole] bonus » ; sur papier, le symbole seul, à côté du
      // numéro (T268 ; la légende de la feuille le dit)
      this.bonus && !this.loin ? el('span', { class: 'td-q-bonus td-q-marque-bonus' }, [symboleBonus(), el('span', { class: 'td-q-bonus-mot', text: 'bonus' })]) : null,
      // après un exemple résolu (encadré « Exemple » juste avant, ou à côté) : « À ton tour » (T140, goût G5)
      s.hasAttribute('data-a-ton-tour') ? el('span', { class: 'td-q-tour', text: 'À ton tour' }) : null,
      el('span', { class: 'td-q-etat', 'aria-hidden': 'true' })
    ]);
    s.insertBefore(titre, s.firstChild);
    this.titre = titre;
    s.querySelectorAll('pre.td-code').forEach(function (p) { if (q.type !== 'trous' && !p.closest('.td-options')) afficherCode(p); });
    s.querySelectorAll('pre.td-erreur').forEach(function (p) {
      var b = blocErreur(p.textContent.replace(/^\n/, ''));
      p.parentNode.replaceChild(b, p);
    });
    this.zone = el('div', { class: 'td-reponse' });
    var apres = s.querySelector('.td-aide, .td-correction');
    s.insertBefore(this.zone, apres || null);
    this['monter_' + this.type].call(this);
    this.monterActions();
    this.afficherEtat(false);
  };

  // actions communes : vérifier, coup de pouce, correction, retour
  Question.prototype.monterActions = function () {
    var q = this, s = this.s;
    this.aides = Array.prototype.slice.call(s.querySelectorAll('.td-aide'));
    // l'échelle d'aide (G59) : les seuils, réglables ; les indices ne sont offerts qu'après des essais
    this.aussitot = attributProche(s, 'data-retours') === 'aussitot';
    var sv = (attributProche(s, 'data-seuils') || '').trim().split(/\s+/).map(Number);
    this.seuils = [sv[0] > 0 ? sv[0] : SEUILS[0], sv[1] > 0 ? sv[1] : SEUILS[1]];
    this.correction = s.querySelector('.td-correction');
    this.retours = Array.prototype.slice.call(s.querySelectorAll('.td-retour'));
    this.aides.forEach(function (a, i) {
      a.hidden = i >= q.etat.aides;
      a.insertBefore(el('b', { class: 'td-aide-num', text: 'Coup de pouce ' + (i + 1) + ' : ' }), a.firstChild);
    });
    this.retours.forEach(function (r) { r.hidden = true; });
    if (this.correction) {
      this.correction.hidden = !this.etat.vu;
      this.correction.insertBefore(el('p', { class: 'td-corr-titre', text: 'Correction' }), this.correction.firstChild);
      this.correction.querySelectorAll('pre.td-code').forEach(function (p) { if (!p.classList.contains('td-code-pret')) afficherCode(p); });
    }
    this.retour = el('div', { class: 'td-retour-zone', role: 'status', 'aria-live': 'polite' });
    var barre = el('div', { class: 'td-actions' });
    if (this.type !== 'code' && this.type !== 'libre') {
      this.bVerifier = el('button', { type: 'button', class: 'td-bouton td-principal', text: 'Vérifier' });
      this.bVerifier.addEventListener('click', function () { q.verifier(); });
      barre.appendChild(this.bVerifier);
    }
    // le coup de pouce : toujours présent, caché tant qu'il n'y a rien à montrer (échelle d'aide)
    this.bAide = el('button', { type: 'button', class: 'td-bouton', text: 'Un coup de pouce', hidden: true });
    this.bAide.addEventListener('click', function () { q.aider(); });
    barre.appendChild(this.bAide);
    this.bCorr = el('button', { type: 'button', class: 'td-bouton', text: 'Voir la correction', hidden: true, 'aria-expanded': 'false' });
    if (this.correction) { this.correction.id = this.correction.id || nouvelId('corr'); this.bCorr.setAttribute('aria-controls', this.correction.id); }
    this.bCorr.addEventListener('click', function () { q.voirCorrection(); });
    barre.appendChild(this.bCorr);
    this.zone.appendChild(barre);
    this.zone.appendChild(this.retour);
    this.majBoutons();
  };
  // l'échelle d'aide (G59) : un coup de pouce ? la correction ? (une question juste n'a plus besoin d'aide, mais garde
  // sa correction pour comparer)
  Question.prototype.retourEnAttente = function () { return !!((this.differes && this.differes.length) || this.marquer); };
  Question.prototype.indiceOffert = function () {
    if (this.juste || this.type === 'libre' || this.etat.essais < this.seuils[0]) return false;
    return this.retourEnAttente() || this.aides.length > this.etat.aides;
  };
  Question.prototype.correctionOfferte = function () {
    if (this.etat.vu) return false;
    if (this.type === 'libre') return !!(this.correction && String(this.etat.valeur || '').trim());
    if (this.juste) return this.etat.essais > 0;
    if (this.etat.essais >= this.seuils[1]) return true;
    // tous les coups de pouce lus (et le retour vu) : la correction, au clic, sans attendre un autre essai
    return this.etat.essais >= this.seuils[0] && this.aides.length > 0 && this.etat.aides >= this.aides.length && !this.retourEnAttente();
  };
  Question.prototype.majBoutons = function () {
    if (this.bAide) {
      var reste = this.aides.length - this.etat.aides + (this.retourEnAttente() ? 1 : 0);
      this.bAide.hidden = !this.indiceOffert();
      this.bAide.textContent = this.etat.aides || this.retourVu ? 'Un autre coup de pouce' + (reste > 1 ? ' (' + reste + ')' : '') : 'Un coup de pouce';
    }
    this.bCorr.hidden = !this.correctionOfferte();
    // le message d'un essai faux dit exactement ce que proposent les boutons visibles
    if (this.msgEncore && this.msgEncore.isConnected && !this.juste)
      this.msgEncore.textContent = !this.bCorr.hidden ? 'Pas encore. Tu peux réessayer, ou voir la correction.' : ENCORE[0];
  };
  Question.prototype.aider = function () {
    // d'abord ce qui ne va pas dans la dernière réponse, puis les coups de pouce de la question
    if (this.retourEnAttente()) { this.retourVu = true; this.montrerDifferes(); this.majBoutons(); return; }
    var a = this.aides[this.etat.aides]; if (!a) return;
    a.hidden = false; this.etat.aides++;
    a.setAttribute('tabindex', '-1'); a.focus();
    this.majBoutons(); this.enregistrer();
  };
  Question.prototype.voirCorrection = function () {
    this.etat.vu = true;
    this.montrerDifferes();
    if (this.correction) { this.correction.hidden = false; this.correction.setAttribute('tabindex', '-1'); this.correction.focus(); }
    else this.dire('La bonne réponse : ' + this.attenduTexte(), 'info');
    this.bCorr.setAttribute('aria-expanded', 'true');
    this.majBoutons(); this.enregistrer();
  };
  // ce qui en dit plus que « juste ou faux » (une explication, une case marquée, la sortie attendue) : gardé pour le clic
  // sur « Voir la correction » (goût G8) ; tout de suite avec data-retours="aussitot", ou si la correction est déjà vue
  Question.prototype.plusTard = function (noeud) {
    espacesSignes(noeud);
    if (this.aussitot || this.etat.vu) { this.retour.appendChild(noeud); return; }
    (this.differes = this.differes || []).push(noeud);
    this.majBoutons();
  };
  Question.prototype.montrerDifferes = function () {
    var d = this.differes || [];
    if (this.marquer) { this.marquer(); this.marquer = null; }
    if (!d.length) return;
    var bloc = el('div', { class: 'td-differes' }, [el('p', { class: 'td-differes-titre', text: 'Ta dernière réponse' })]);
    bloc.setAttribute('tabindex', '-1');
    d.forEach(function (n) { n.hidden = false; bloc.appendChild(n); });
    this.retour.appendChild(bloc);
    this.differes = [];
    if (this.retourVu) bloc.focus();
  };
  Question.prototype.dire = function (html, genre) {
    this.retour.className = 'td-retour-zone ' + (genre || '');
    this.retour.innerHTML = '';
    if (html) this.retour.appendChild(espacesSignes(el('p', { html: html })));
  };
  Question.prototype.conclure = function (juste, cible) {
    this.etat.essais++;
    this.juste = juste;
    var n = this.etat.essais + this.rang;
    this.retours.forEach(function (r) { r.hidden = true; });
    this.differes = []; this.marquer = null; this.retourVu = false;
    if (juste) {
      this.dire('<b>✓ ' + choisir(BRAVO, n) + '</b>', 'juste');
      if (this.surJuste) this.surJuste();
    } else {
      // seulement ce qui est vrai (R3) : ni « presque », ni « suis le programme » ; les boutons disent le reste
      // le message suit les boutons (Gardien T181, B5) : majBoutons le récrit à chaque changement
      this.dire('<b class="td-msg-encore"></b>', 'encore');
      this.msgEncore = this.retour.querySelector('.td-msg-encore');
      if (cible) { var c = cible.cloneNode(true); c.hidden = false; c.removeAttribute('id'); this.plusTard(c); }
    }
    this.afficherEtat(true);
    this.majBoutons(); this.enregistrer();
    this.f.maj(true);
  };
  Question.prototype.afficherEtat = function () {
    this.s.classList.toggle('td-est-juste', this.juste);
    this.s.classList.toggle('td-est-encore', !this.juste && this.etat.essais > 0);
    var e = this.titre.querySelector('.td-q-etat');
    e.textContent = this.juste ? '✓ réussie' : this.etat.essais ? 'à reprendre' : '';
    this.titre.setAttribute('aria-label', 'Question ' + this.rang + (this.bonus ? ', bonus' : '') + (this.juste ? ', réussie' : ''));
  };
  Question.prototype.retourPour = function (valeur, mode) {
    if (/^commande/.test(mode || '')) mode += '+souple';
    for (var i = 0; i < this.retours.length; i++) {
      if (unParmi(valeur, alternatives(this.retours[i].getAttribute('data-si')), mode)) return this.retours[i];
    }
    // T368 (suite du Gardien T358) : la réponse écrite en phrase (« il y en a 6 », « renvoie 4 ») reçoit le retour ciblé
    // de sa valeur, après la même tolérance que la comparaison à la bonne réponse (data-avant, data-unite, article)
    var valeurs = this.type === 'courte' && this.sansMots ? this.sansMots(valeur).slice(1) : [];
    for (var k = 0; k < valeurs.length; k++) {
      for (var j = 0; j < this.retours.length; j++) {
        if (unParmi(valeurs[k], alternatives(this.retours[j].getAttribute('data-si')), mode)) return this.retours[j];
      }
    }
    return null;
  };
  Question.prototype.attenduTexte = function () { return esc(alternatives(this.s.getAttribute('data-reponse'))[0]); };

  /* réponse courte */
  Question.prototype.monter_courte = function () {
    var q = this, id = nouvelId('rep');
    this.mode = modeAvec(this.s, this.s.getAttribute('data-comparer') || 'texte');
    this.champ = el('input', { type: 'text', id: id, class: 'td-champ', autocomplete: 'off', spellcheck: 'false', autocapitalize: 'off' });
    if (this.mode.split('+')[0] === 'code' || this.mode.split('+')[0] === 'commande') this.champ.classList.add('td-mono');
    this.champ.value = this.etat.valeur || '';
    this.champ.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); q.verifier(); } });
    this.champ.addEventListener('input', function () { q.etat.valeur = q.champ.value; q.enregistrer(); });
    var etiq = this.s.getAttribute('data-etiquette');
    this.zone.appendChild(el('div', { class: 'td-ligne-champ' }, [el('label', { for: id, class: etiq ? null : 'td-etiquette-defaut', text: etiq || 'Ta réponse :' }), this.champ]));
    this.mettreDeCote();
  };
  // la longueur imprimée d'une consigne : sans ce qui est réservé à l'écran (T472 : une consigne qui porte ses deux textes,
  // data-consigne-papier ou data-verbe-papier, comptait les deux, et pouvait sortir de sa rangée ou de son tableau)
  function longueurSans(e, classe) {
    var d = e.cloneNode(true);
    d.querySelectorAll('.' + classe).forEach(function (x) { x.remove(); });
    return d.textContent.replace(/\s+/g, ' ').trim().length;
  }
  // sur papier, une réponse courte simple (une consigne, une ligne à remplir, ni code ni tableau ni figure) tient
  // sur une seule ligne : la consigne, puis la ligne à remplir (T123c, « Resserrer »). Écran inchangé.
  var IMPRIME_SANS = /^(td-aide|td-correction|td-retour|td-attendu|td-q-titre|td-consigne|td-reponse)$/;
  Question.prototype.courteSimple = function () {
    // une réponse rédigée d'une ligne (libre, data-lignes="1") tient aussi sur une rangée (T123d)
    var uneLigne = this.type === 'libre' && (this.s.getAttribute('data-lignes') || '').trim() === '1';
    if ((this.type !== 'courte' && !uneLigne) || this.s.classList.contains('td-cote')) return false;
    // data-largeur-papier="pleine" (T265) : sur papier, la ligne d'écriture sous la consigne, sur toute la largeur de sa
    // colonne (ni rangée, ni tableau « N° | Consigne | Réponse »), quelle que soit la longueur de la réponse modèle
    if (this.s.getAttribute('data-largeur-papier') === 'pleine') return false;
    var consignes = 0, ok = true;
    Array.prototype.forEach.call(this.s.children, function (c) {
      if (c.matches('script, [data-support="ecran"], .td-plus-loin:not([data-support="papier"])')) return;
      if (c.matches('p.td-consigne')) { consignes++; if (c.querySelector('pre, table, svg, img, figure, ul, ol, br') || longueurSans(c, 'td-ecran-seul') > 150) ok = false; return; }
      if (!Array.prototype.some.call(c.classList, function (k) { return IMPRIME_SANS.test(k); })) ok = false;
    });
    return ok && consignes === 1;
  };
  Question.prototype.verifier_courte = function () {
    var v = this.champ.value;
    if (!v.trim()) return this.dire('Écris ta réponse dans la case, puis vérifie.', 'info');
    var ok = unParmi(v, alternatives(this.s.getAttribute('data-reponse')), this.mode) || this.avecMots(v);
    this.conclure(ok, ok ? null : this.retourPour(v, this.mode));
  };

  /* QCU et cases à cocher */
  Question.prototype.monter_qcu = function () { this.monterOptions('radio'); };
  Question.prototype.monter_cases = function () { this.monterOptions('checkbox'); };
  Question.prototype.monterOptions = function (genre) {
    var q = this, ul = this.s.querySelector('.td-options'), nom = nouvelId('opt');
    var fs = el('fieldset', { class: 'td-choix' }, [el('legend', { class: 'td-invisible', text: genre === 'radio' ? 'Choisis une réponse' : 'Coche toutes les bonnes réponses' })]);
    if (genre === 'checkbox') fs.appendChild(el('p', { class: 'td-indic', 'aria-hidden': 'true', text: 'Plusieurs réponses possibles.' }));
    this.options = [];
    var lis = Array.prototype.slice.call(ul.children).map(function (li, i) { return { li: li, i: i }; });
    // data-ordre="melange" (question ou page) : options mélangées, toujours de la même façon pour cette question ;
    // data-ordre="fixe" sur la question garde l'ordre écrit. Sans attribut : l'ordre écrit (pages d'avant le 21/11).
    var ordre = (this.s.closest('[data-ordre]') || { getAttribute: function () { return 'fixe'; } }).getAttribute('data-ordre');
    if (ordre === 'melange' && lis.length > 1) {
      var r = hasard(this.f.id + '/' + this.id + '/options'), essai = 0, sur;
      do {
        sur = lis.slice();
        for (var a = sur.length - 1; a > 0; a--) { var b = Math.floor(r() * (a + 1)), t = sur[a]; sur[a] = sur[b]; sur[b] = t; }
      } while (sur.every(function (x, k) { return x.i === k; }) && ++essai < 10);
      lis = sur;
    }
    lis.forEach(function (x, pos) {
      var li = x.li, i = x.i;
      var idc = nom + '-' + i;
      var input = el('input', { type: genre, name: nom, id: idc, value: String(i) });
      input.checked = (q.etat.valeur || []).indexOf(i) >= 0;
      input.addEventListener('change', function () { q.etat.valeur = q.options.filter(function (o) { return o.input.checked; }).map(function (o) { return o.i; }); q.enregistrer(); });
      var lab = el('label', { for: idc, class: 'td-option' });
      while (li.firstChild) lab.appendChild(li.firstChild);
      lab.querySelectorAll('pre.td-code').forEach(function (p) { afficherCode(p, { sansNumeros: true }); });
      fs.appendChild(el('div', { class: 'td-opt' }, [input, lab]));
      q.options.push({ i: i, pos: pos, input: input, juste: li.hasAttribute('data-juste'), retour: li.getAttribute('data-retour') });
    });
    ul.parentNode.removeChild(ul);
    // sur papier, des options courtes passent sur trois ou quatre colonnes
    if (!fs.querySelector('pre') && this.options.length >= 3) {
      var plus = Math.max.apply(null, this.options.map(function (o) { return o.input.parentNode.textContent.trim().length; }));
      // jamais une rangée incomplète seule (trois puis un, T177) : 4 options courtes sur une ligne, sinon deux par
      // ligne ; 3 ou 6 options sur trois colonnes ; 5 options : trois puis deux
      var n = this.options.length;
      if (plus <= 12 && n === 4) fs.classList.add('td-choix-4');
      else if (plus <= 12 && n >= 7 && n % 4 !== 1) fs.classList.add('td-choix-4');
      else if (plus <= 26 && n !== 4 && n % 3 !== 1) fs.classList.add('td-choix-3');
    }
    this.zone.appendChild(fs);
    this.mettreDeCote();
  };
  // sur papier, un code étroit (34 caractères au plus : la moitié de la ligne, numéros compris) se met à gauche et la réponse à droite (sortie, qcu, cases) ;
  // data-cote="non" l'empêche, data-cote="oui" le force
  Question.prototype.mettreDeCote = function () {
    var codes = Array.prototype.filter.call(this.s.children, function (c) { return c.matches('pre.td-code'); });
    var cote = this.s.getAttribute('data-cote');
    // déjà dans une mise en page déclarée (colonnes, côte à côte, grille : T140) : la question reste d'un bloc
    if (cote !== 'oui' && this.s.closest(CONTENEURS_MEP)) return;
    if (cote === 'non' || codes.length !== 1 || this.s.querySelector(':scope > table, :scope > .td-table')) return;
    if (this.options && this.options.some(function (o) { return o.input.parentNode.querySelector('pre'); })) return;
    var source = this.sourceTrous || codes[0].getAttribute('data-source') || codes[0].textContent;
    var large = Math.max.apply(null, source.split('\n').map(function (l) { return l.length; }));
    if (cote === 'oui' || large <= 34) this.s.classList.add('td-cote');
  };
  /* data-unite="bits|bit" : la réponse juste suivie d'une unité est acceptée (« 8 bits ») ; data-avant="hauteur|h" : la
     réponse juste précédée du mot de la consigne (T140, étendu en T177, R2) : « hauteur 3 », « la hauteur : 3 »,
     « h = 3 », « h=3 », « la hauteur est 3 », « hauteur vaut 3 ». Un article seul devant la valeur (« le 10 ») est
     accepté dès que data-avant ou data-unite est posé. La valeur elle-même est toujours comparée comme sans ces mots :
     aucune réponse fausse ne passe. */
  // l'article devant la valeur : « l' » collé, ou un mot entier suivi d'une espace (« les » avant « le » : T207)
  var ARTICLE = /^(?:l'\s*|(?:les|la|le|une|un|du|de la|des)\s+)/;
  Question.prototype.avecMots = function (v) {
    var liste = alternatives(this.s.getAttribute('data-reponse')), mode = this.mode;
    return this.sansMots(v).some(function (x) { return unParmi(x, liste, mode); });
  };
  // T368 : les valeurs que la réponse peut porter, une fois retirés les mots permis (data-avant, data-unite, article) ;
  // la réponse normalisée elle-même en tête. Vide sans data-avant ni data-unite. Sert à la bonne réponse (avecMots) et
  // aux retours ciblés (retourPour) : « il y en a 6 » reçoit le retour de « 6 » avec la même tolérance.
  Question.prototype.sansMots = function (v) {
    var u = this.s.getAttribute('data-unite'), a = this.s.getAttribute('data-avant');
    if (!u && !a) return [];
    var t = normTexte(v);
    var debuts = a ? alternatives(a).map(normTexte).filter(Boolean) : [], fins = u ? alternatives(u).map(normTexte).filter(Boolean) : [];
    // T326 : l'élision devant la valeur (« l'enfant droit d'Ibrahim » pour « l'enfant droit de ») : un début qui finit
    // par « de », « le », « la » ou « que » est aussi essayé élidé (« d' », « l' », « qu' »), collé à la valeur
    debuts.slice().forEach(function (d) {
      var m = d.match(/(^|\s)(de|le|la|que)$/);
      if (m) debuts.push(d.slice(0, d.length - m[2].length) + (m[2] === 'que' ? 'qu' : m[2].charAt(0)) + "'");
    });
    var essais = [t, t.replace(ARTICLE, '')];
    essais.slice().forEach(function (x) {
      debuts.forEach(function (d) {
        if (x.indexOf(d) !== 0) return;
        var reste = x.slice(d.length);
        if (reste && d.slice(-1) !== "'" && !/^[\s=:]/.test(reste)) return;   // « h » n'est pas le début de « hauteur3 »
        essais.push(reste.replace(/^\s*(?:=|:|est de|est|vaut|egale?)?\s*/, '').trim());
      });
    });
    essais.slice().forEach(function (x) { fins.forEach(function (f) { if (x.length > f.length && x.slice(-f.length) === f) essais.push(x.slice(0, -f.length).trim()); }); });
    return [t].concat(essais.filter(function (x) { return x && x !== t; }));
  };
  Question.prototype.verifier_qcu = function () {
    var coche = this.options.filter(function (o) { return o.input.checked; });
    if (!coche.length) return this.dire('Choisis une réponse, puis vérifie.', 'info');
    var o = coche[0], ok = o.juste;
    this.conclure(ok, null);
    if (!ok && o.retour) this.plusTard(el('p', { text: o.retour }));
  };
  Question.prototype.verifier_cases = function () {
    var q = this, coche = this.options.filter(function (o) { return o.input.checked; });
    if (!coche.length) return this.dire('Coche au moins une case, puis vérifie.', 'info');
    var ok = this.options.every(function (o) { return o.juste === o.input.checked; });
    this.conclure(ok, null);
    if (!ok) {
      coche.filter(function (o) { return !o.juste && o.retour; }).forEach(function (o) { q.plusTard(el('p', { text: o.retour })); });
      if (this.options.some(function (o) { return o.juste && !o.input.checked; })) this.plusTard(el('p', { text: 'Il manque au moins une bonne réponse.' }));
    }
  };
  Question.prototype.attenduTexte_options = function () {
    return this.options.filter(function (o) { return o.juste; }).map(function (o) { return 'choix ' + (o.pos + 1); }).join(', ');
  };

  /* compléter un code : [[réponse|autre réponse]] dans le pre.td-code */
  Question.prototype.monter_trous = function () {
    var q = this, pre = this.s.querySelector('pre.td-code');
    var texte = pre.textContent.replace(/^\n/, '').replace(/\s+$/, '');
    this.texteTrous = texte;
    this.trous = [];
    var lignes = texte.split('\n'), d = decalages(lignes.map(function (l) { return decouperTrous(l).map(function (m, k) { return k % 2 ? 'x' : m; }).join(''); }));
    var lang = langue(pre);
    // largeur commune à toutes les cases de la question (elle ne trahit pas la réponse) : data-largeur (en caractères)
    // sur la question ou la page ; sinon la plus longue réponse, arrondie au palier supérieur (6, 10, 16, 24, 32, 48)
    var largeurDe = largeurTrous(lignes, reglageLargeurTrous(this.s));
    pre.innerHTML = '';
    var alignes = lang === 'python' ? commentairesAlignes(lignes, largeurDe) : {};
    lignes.forEach(function (l, n) {
      var span = el('span', { class: 'td-l' });
      var nv = Math.floor(decalage(l.replace(/\t/g, '    ')) / 4);
      if (nv) span.style.setProperty('--td-niv', String(nv));
      span.appendChild(el('span', { class: 'td-num', 'aria-hidden': 'true', text: String(n + 1) }));
      var al = alignes[n];
      if (al) {
        // commentaire aligné (T123c) : le code avant le commentaire prend la même largeur sur toutes les lignes
        // du groupe, cases comprises (à l'écran comme sur papier, où les cases sont plus larges)
        var avant = el('span', { class: 'td-avant-com' });
        avant.style.minWidth = al.largeur;
        span.appendChild(avant);
        ajouter(avant, decouperTrous(l.slice(0, al.coupe)), n, false);
        ajouter(span, decouperTrous(l.slice(al.coupe).replace(/^ +/, '')), n, true);
      } else ajouter(span, decouperTrous(l), n, false);
      pre.appendChild(span);
    });
    function ajouter(cible, morceaux, n, commentaire) {
      morceaux.forEach(function (m, k) {
        if (k % 2 === 0) {
          var h = el('span');
          if (commentaire) h.innerHTML = k === 0 ? colorerMots(m, lang) : (m ? '<span class="tk-com">' + esc(m) + '</span>' : '');
          else h.innerHTML = k === 0 ? colorerLigne(m, m.trim() ? decalage(m) : d[n], null, n, lang) : colorerMots(m, lang);
          cible.appendChild(h);
        } else {
          var rep = alternatives(m), num = q.trous.length;
          var largeur = largeurDe(m);
          var input = el('input', {
            type: 'text', class: 'td-trou', size: String(largeur), autocomplete: 'off', spellcheck: 'false', autocapitalize: 'off',
            'aria-label': 'Case ' + (num + 1) + ', ligne ' + (n + 1)
          });
          input.style.width = (largeur + 1) + 'ch';
          // T268 (C22) : data-trous-papier="reponse" (sur la question, son code ou la page) : sur papier, chaque case a sa
          // propre largeur, la place de sa réponse modèle (la première permise) écrite à la main, à 2,5 mm par caractère,
          // plus 2 mm (12 mm au moins) ; à l'écran, la largeur commune ne change pas (elle ne trahit pas la réponse)
          if ((q.s.closest('[data-trous-papier]') || { getAttribute: function () { return ''; } }).getAttribute('data-trous-papier') === 'reponse')
            input.style.setProperty('--td-trou-papier', trouPapierMm(m) + 'mm');
          input.value = (q.etat.valeur || [])[num] || '';
          input.addEventListener('input', function () { q.etat.valeur = q.trous.map(function (t) { return t.input.value; }); q.enregistrer(); });
          input.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); q.verifier(); } });
          q.trous.push({ input: input, rep: rep, ligne: n });
          cible.appendChild(input);
        }
      });
    }
    pre.classList.add('td-code-pret', 'td-code-trous');
    if (langue(pre) === 'texte' || pre.getAttribute('data-numeros') === 'non') pre.classList.add('td-sans-num');
    if (lignes.length > TROUS_SECABLE) pre.classList.add('td-code-long');     // T123d : un tiers de page
    // largeur du code sur papier (chaque case compte pour sa largeur) : code étroit = réponse à côté
    commentairesAuDessus(pre);
    structurerLignes(pre, texte);
    this.sourceTrous = lignes.map(function (l) { return decouperTrous(l).map(function (m, k) { return k % 2 ? new Array(largeurDe(m) + 4).join('x') : m; }).join(''); }).join('\n');
    this.mettreDeCote();
  };
  /* cases liées (T140b, Critique T150 ; retour du Gardien 45). Dans une question à trous qui donne sa sortie attendue
     (pre.td-attendu, en Python), quand TOUTES les cases sont acceptées une par une mais qu'elles sont liées, le code rempli
     est EXÉCUTÉ (comme le fait verifier-td.py) et doit donner la sortie attendue : l'exécution ne sert qu'à REFUSER une
     combinaison fausse, jamais à accepter une case refusée. Cases liées : deux cases sur une même ligne dont l'une a
     plusieurs réponses permises (« while n >= 0 » : chaque case est permise seule, le programme affiche 0 de trop), ou
     deux cases aux mêmes réponses permises remplies de la même façon (la même ligne écrite deux fois). Sinon, rien ne
     change (Python n'est pas chargé). Sans Python (pas de connexion) : case par case. data-execution="non" sur la
     question : jamais d'exécution ; data-execution="oui" : exécution dès que toutes les cases sont acceptées. */
  Question.prototype.trousLies = function () {
    var t = this.trous, i, j;
    for (i = 0; i < t.length; i++) for (j = i + 1; j < t.length; j++) {
      if (t[i].ligne === t[j].ligne && (t[i].rep.length > 1 || t[j].rep.length > 1)) return true;
      if (t[i].rep.length > 1 && t[i].rep.slice().sort().join('|') === t[j].rep.slice().sort().join('|') &&
          normCode(t[i].input.value) === normCode(t[j].input.value)) return true;
    }
    return false;
  };
  Question.prototype.codeRempli = function () {
    var k = 0, trous = this.trous;
    return this.texteTrous.split('\n').map(function (l) {
      return decouperTrous(l).map(function (m, i) { return i % 2 ? trous[k++].input.value.trim() : m; }).join('');
    }).join('\n');
  };
  Question.prototype.verifierTrousExecutes = function (faux, att) {
    var q = this, s = this.s, premier = !python.charge;
    var pre = s.querySelector('script.td-preambule') || (s.closest('[data-td]') || document).querySelector('script.td-preambule:not(.td-q script)');
    var attr = function (n) { return att.hasAttribute(n) ? att.getAttribute(n) : s.getAttribute(n); };
    var attendu = att.textContent.replace(/^\n/, '').replace(/\s+$/, ''), ex = s.getAttribute('data-espaces') === 'exact';
    if (this.bVerifier) this.bVerifier.disabled = true;
    this.dire(premier ? 'Python se charge pour exécuter ton code… (la première fois, cela peut prendre quelques secondes)' : 'Ton code tourne…', 'info');
    lancerPython(this.f.pyodide, this.codeRempli(), '', s.getAttribute('data-fichier') || 'mon_code.py', premier,
      { pre: pre ? pre.textContent : '', entrees: attr('data-entrees'), graine: attr('data-graine') }).then(function (r) {
      if (q.bVerifier) q.bVerifier.disabled = false;
      if (r.etat === 'indisponible') { q.conclureTrous(faux); return; }      // sans Python : case par case
      if (r.etat !== 'trop-long') python.charge = true;
      var ok = r.etat === 'ok' && normSortie(r.sortie, ex) === normSortie(attendu, ex);
      q.conclureTrous(ok ? [] : null);
      if (r.etat === 'trop-long') q.retour.appendChild(el('p', { html: 'Le code rempli tourne encore après ' + DELAI_PYTHON / 1000 + ' secondes : c\'est sans doute une <b>boucle infinie</b>.' }));
      else if (!ok && !faux.length) q.plusTard(el('p', { text: 'Chaque case, seule, peut sembler juste, mais le programme rempli ne fait pas ce qui est demandé : vérifie que les cases vont ensemble.' }));
    });
  };
  // faux : les cases à marquer ; null : le programme est faux sans qu'une case seule le soit (cases liées)
  // (échelle d'aide : les cases fausses ne sont marquées qu'avec la correction, ou tout de suite avec data-retours="aussitot")
  Question.prototype.conclureTrous = function (faux) {
    var juste = faux !== null && !faux.length, trous = this.trous;
    trous.forEach(function (t) { t.input.setAttribute('aria-invalid', 'false'); });
    this.conclure(juste, null);
    if (faux && faux.length) {
      this.marquer = function () { trous.forEach(function (t) { t.input.setAttribute('aria-invalid', String(faux.indexOf(t) >= 0)); }); };
      if (this.aussitot || this.etat.vu) { this.marquer(); this.marquer = null; }
      this.plusTard(el('p', { text: faux.length === 1 ? 'Une case est à revoir (elle est marquée d\'un trait épais).' : faux.length + ' cases sont à revoir (elles sont marquées d\'un trait épais).' }));
    }
  };
  Question.prototype.verifier_trous = function () {
    var vides = this.trous.filter(function (t) { return !t.input.value.trim(); }).length;
    if (vides === this.trous.length) return this.dire('Remplis les cases du code, puis vérifie.', 'info');
    var mode = modeAvec(this.s, 'code');
    var faux = this.trous.filter(function (t) { return !unParmi(t.input.value, t.rep, mode); });
    // data-distinct : deux cases qui demandent deux éléments différents n'acceptent pas la même réponse (T140)
    if (this.s.hasAttribute('data-distinct')) {
      var vus = {};
      this.trous.forEach(function (t) { var k = normCode(t.input.value); if (!k) return; if (vus[k] && faux.indexOf(t) < 0) faux.push(t); vus[k] = true; });
    }
    var att = this.s.querySelector('pre.td-attendu');
    var exe = this.s.getAttribute('data-execution');
    // la réponse de référence (la première réponse permise de chaque case) : verifier-td.py l'exécute et vérifie sa
    // sortie ; elle est acceptée sans charger Python (Gardien T181). Toute autre combinaison liée reste exécutée.
    var reference = this.trous.every(function (t) { return normCode(t.input.value) === normCode(t.rep[0]); });
    if (att && !vides && exe !== 'non' && !reference && langue(this.s.querySelector('pre.td-code') || this.s) === 'python' &&
        !faux.length && (exe === 'oui' || this.trousLies())) {
      this.verifierTrousExecutes(faux, att);
      return;
    }
    this.conclureTrous(faux);
  };
  Question.prototype.attenduTexte_trous = function () { return this.trous.map(function (t) { return '<code>' + esc(t.rep[0]) + '</code>'; }).join(', '); };

  /* prévoir la sortie */
  Question.prototype.monter_sortie = function () {
    var q = this, id = nouvelId('sortie'), att = this.s.querySelector('pre.td-attendu');
    this.attendu = att ? att.textContent.replace(/^\n/, '').replace(/\s+$/, '') : '';
    if (att) att.parentNode.removeChild(att);
    var n = this.attendu.split('\n').length;
    this.champ = el('textarea', { id: id, class: 'td-champ td-mono td-sortie', rows: String(Math.max(2, n + 1)), spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off' });
    // sur papier : data-lignes lignes à remplir (sinon, autant que de lignes attendues)
    this.champ.style.setProperty('--td-lignes', String(+this.s.getAttribute('data-lignes') || n));
    this.champ.value = this.etat.valeur || '';
    this.champ.addEventListener('input', function () { q.etat.valeur = q.champ.value; q.enregistrer(); });
    this.zone.appendChild(el('div', { class: 'td-ligne-champ td-bloc-champ' }, [
      el('label', { for: id, text: this.s.getAttribute('data-etiquette') || 'Ce que le programme affiche (une ligne par ligne d\'affichage) :' }), this.champ]));
    this.mettreDeCote();
    this.surJuste = function () {
      this.retour.appendChild(el('p', { class: 'td-etiquette-console', text: 'sortie' }));
      this.retour.appendChild(console_(this.attendu));
    };
  };
  Question.prototype.verifier_sortie = function () {
    var v = this.champ.value;
    if (!v.trim()) return this.dire('Écris ce que le programme affiche, puis vérifie.', 'info');
    var ex = this.s.getAttribute('data-espaces') === 'exact';
    var ok = normSortie(v, ex) === normSortie(this.attendu, ex);
    var cible = ok ? null : this.retourPour(v, 'texte');
    this.conclure(ok, cible);
    if (!ok) {
      var a = normSortie(v, ex).split('\n'), b = normSortie(this.attendu, ex).split('\n');
      if (a.length !== b.length) this.plusTard(el('p', { text: 'Compte les lignes : le programme en affiche ' + (a.length < b.length ? 'plus' : 'moins') + ' que toi.' }));
      else for (var i = 0; i < b.length; i++) if (a[i] !== b[i]) { this.plusTard(el('p', { text: 'Le bon nombre de lignes. Regarde à partir de ta ligne ' + (i + 1) + '.' })); break; }
    }
  };
  Question.prototype.attenduTexte_sortie = function () { return '<br>' + esc(this.attendu).replace(/\n/g, '<br>'); };

  /* réponse libre (data-type="libre", data-lignes="4") : des lignes à remplir sur papier ; à l'écran, une zone
     de brouillon non corrigée (la question ne compte jamais dans l'avancement) */
  Question.prototype.monter_libre = function () {
    // data-lignes="0" : aucune ligne sur papier (réponse dans un tableau, « entoure sur le code ») ; sans attribut : 3 (T123c)
    var q = this, id = nouvelId('libre'), a = this.s.getAttribute('data-lignes'), n = a !== null && a.trim() !== '' && !isNaN(+a) ? Math.max(0, Math.round(+a)) : 3;
    this.champ = el('textarea', { id: id, class: 'td-champ td-libre' + (n ? '' : ' td-sans-ligne'), rows: String(Math.max(1, n)), spellcheck: 'true' });
    this.champ.style.setProperty('--td-lignes', String(n));
    // cadre à dessiner (data-zone="cadre", T140) à la taille choisie (T177, R18) : data-hauteur et data-largeur en mm
    if (this.s.getAttribute('data-zone') === 'cadre') {
      var h = parseFloat(this.s.getAttribute('data-hauteur')), l = parseFloat(this.s.getAttribute('data-largeur'));
      if (h > 0) this.champ.style.setProperty('--td-cadre-h', h + 'mm');
      if (l > 0) this.champ.style.setProperty('--td-cadre-l', l + 'mm');
      if (!n && h > 0) this.champ.classList.remove('td-sans-ligne');
    }
    this.champ.value = this.etat.valeur || '';
    this.champ.addEventListener('input', function () { q.etat.valeur = q.champ.value; q.enregistrer(); if (q.bCorr) q.majBoutons(); });
    this.zone.appendChild(el('div', { class: 'td-ligne-champ td-bloc-champ' }, [
      el('label', { for: id, class: this.support === 'papier' ? 'td-invisible' : (this.s.getAttribute('data-etiquette') ? null : 'td-etiquette-defaut'), text: this.s.getAttribute('data-etiquette') || 'Ta réponse (rédigée, non corrigée ici : compare avec la correction) :' }), this.champ]));
    this.mettreDeCote();       // data-cote : le code à gauche, les lignes à droite (T123c)
  };
  Question.prototype.verifier_libre = function () { };

  /* remettre des lignes dans l'ordre */
  Question.prototype.monter_ordre = function () {
    var q = this, ol = this.s.querySelector('.td-lignes');
    this.lignesJustes = Array.prototype.slice.call(ol.children).map(function (li) { return li.textContent.replace(/\s+$/, ''); });
    ol.parentNode.removeChild(ol);
    var n = this.lignesJustes.length, ordre, r = hasard(this.f.id + this.id), essai = 0;
    // l'ordre mélangé de départ (toujours le même) : c'est lui qui s'imprime
    do {
      ordre = this.lignesJustes.map(function (_, i) { return i; });
      for (var i = n - 1; i > 0; i--) { var j = Math.floor(r() * (i + 1)), t = ordre[i]; ordre[i] = ordre[j]; ordre[j] = t; }
    } while (this.estDansOrdre(ordre) && ++essai < 20);
    this.ordreDepart = ordre.slice();
    var garde = this.etat.valeur;
    this.ordre = garde && garde.length === n ? garde.slice() : ordre;
    this.liste = el('ol', { class: 'td-ordre', 'aria-label': 'Lignes à remettre dans l\'ordre' });
    this.annonce = el('p', { class: 'td-invisible', 'aria-live': 'assertive' });
    this.zone.appendChild(el('p', { class: 'td-indic', text: 'Utilise les flèches ▲ ▼ (ou Alt + flèche haut ou bas) pour déplacer une ligne.' }));
    this.zone.appendChild(this.liste); this.zone.appendChild(this.annonce);
    this.dessinerOrdre();
    this.mettreDeCote();
  };
  Question.prototype.estDansOrdre = function (ordre) {
    var L = this.lignesJustes;
    return ordre.every(function (k, i) { return L[k] === L[i]; });   // deux lignes identiques peuvent s'échanger
  };
  Question.prototype.dessinerOrdre = function (focusSur, sens) {
    var q = this, n = this.ordre.length;
    this.liste.innerHTML = '';
    this.ordre.forEach(function (k, pos) {
      var texte = q.lignesJustes[k];
      var code = el('pre', { class: 'td-code td-code-pret td-sans-num td-ordre-code', html: '<span class="td-l">' + colorerLigne(texte, decalage(texte), null, 0, langue(q.s)) + '</span>' });
      structurerLignes(code, texte);       // une ligne longue passe à la ligne sans défiler (T177)
      var court = texte.trim();
      var haut = el('button', { type: 'button', class: 'td-bouton td-fleche', 'aria-label': 'Monter la ligne « ' + court + ' »', text: '▲', disabled: pos === 0 });
      var bas = el('button', { type: 'button', class: 'td-bouton td-fleche', 'aria-label': 'Descendre la ligne « ' + court + ' »', text: '▼', disabled: pos === n - 1 });
      haut.addEventListener('click', function () { q.deplacer(pos, -1, 'haut'); });
      bas.addEventListener('click', function () { q.deplacer(pos, 1, 'bas'); });
      var li = el('li', { class: 'td-ordre-ligne', tabindex: '-1' }, [el('span', { class: 'td-ordre-num', 'aria-hidden': 'true', text: String(pos + 1) }), code, el('span', { class: 'td-ordre-btn' }, [haut, bas])]);
      li.addEventListener('keydown', function (e) {
        if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); q.deplacer(pos, e.key === 'ArrowUp' ? -1 : 1, e.key === 'ArrowUp' ? 'haut' : 'bas'); }
      });
      q.liste.appendChild(li);
    });
    if (focusSur !== undefined) {
      var li = this.liste.children[focusSur], b = li.querySelectorAll('button')[sens === 'haut' ? 0 : 1];
      (b && !b.disabled ? b : li.querySelector('button:not([disabled])')).focus();
    }
  };
  Question.prototype.deplacer = function (pos, d, sens) {
    var p2 = pos + d; if (p2 < 0 || p2 >= this.ordre.length) return;
    var t = this.ordre[pos]; this.ordre[pos] = this.ordre[p2]; this.ordre[p2] = t;
    this.etat.valeur = this.ordre.slice(); this.enregistrer();
    this.dessinerOrdre(p2, sens);
    this.annonce.textContent = 'Ligne « ' + this.lignesJustes[t].trim() + ' » en position ' + (p2 + 1) + ' sur ' + this.ordre.length + '.';
  };
  Question.prototype.verifier_ordre = function () {
    var ok = this.estDansOrdre(this.ordre), q = this;
    this.conclure(ok, null);
    if (!ok) {
      var bien = this.ordre.filter(function (k, i) { return q.lignesJustes[k] === q.lignesJustes[i]; }).length;
      this.plusTard(el('p', { text: bien + ' ligne(s) sur ' + this.ordre.length + ' déjà à leur place. Demande-toi : que faut-il préparer avant la boucle ? que doit-elle répéter ? que faire après ?' }));
    }
  };
  Question.prototype.attenduTexte_ordre = function () { return '<br><code>' + this.lignesJustes.map(esc).join('<br>') + '</code>'; };

  /* trouve l'erreur : choisir la ligne, puis écrire la ligne corrigée */
  Question.prototype.monter_erreur = function () {
    var q = this, pre = this.s.querySelector('pre.td-code-pret');
    var source = pre.getAttribute('data-source').split('\n'), nom = nouvelId('ligne');
    this.ligneJuste = +this.s.getAttribute('data-ligne');
    this.repLigne = this.s.getAttribute('data-reponse');
    this.sourceErreur = source;
    this.erreurRetrait = /\b(IndentationError|TabError)\b/.test(this.s.textContent);
    var fs = el('fieldset', { class: 'td-choix td-choix-lignes' }, [el('legend', { text: 'Quelle ligne faut-il corriger ?' })]);
    var choix = el('div', { class: 'td-lignes-choix' });
    this.radios = source.map(function (_, i) {
      var idr = nom + '-' + i, r = el('input', { type: 'radio', name: nom, id: idr, value: String(i + 1) });
      r.checked = q.etat.ligne === i + 1;
      r.addEventListener('change', function () { q.etat.ligne = i + 1; q.enregistrer(); });
      choix.appendChild(el('span', { class: 'td-ligne-radio' }, [r, el('label', { for: idr, text: 'ligne ' + (i + 1) })]));
      return r;
    });
    fs.appendChild(choix);
    this.zone.appendChild(fs);
    if (this.repLigne) {
      var id = nouvelId('corr');
      this.champ = el('input', { type: 'text', id: id, class: 'td-champ td-mono', autocomplete: 'off', spellcheck: 'false', autocapitalize: 'off' });
      this.champ.value = this.etat.valeur || '';
      this.champ.addEventListener('input', function () { q.etat.valeur = q.champ.value; q.enregistrer(); });
      this.champ.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); q.verifier(); } });
      this.zone.appendChild(el('div', { class: 'td-ligne-champ' }, [el('label', { for: id }, [
        // T459 (15/12 : « impersonnel sur papier, "tu" en ligne », R15) : à l'écran « Écris cette ligne corrigée : »,
        // sur papier « Ligne corrigée : » (la consigne de la question ne dit pas toujours d'écrire la ligne)
        el('span', { class: 'td-ecran-seul', text: 'Écris cette ligne corrigée' }), el('span', { class: 'td-papier-seul', text: 'Ligne corrigée' }),
        this.erreurRetrait ? el('span', { class: 'td-ecran-seul', text: ', avec ses espaces de début de ligne' }) : null, ' :']), this.champ]));
    }
    if (this.s.getAttribute('data-cote') === 'oui') this.mettreDeCote();     // « trouve l'erreur » : sur demande seulement (T123c)
    if (this.s.classList.contains('td-cote')) this.erreurACote();
  };
  /* « Trouve l'erreur » au code étroit (data-cote="oui"), sur papier (T207), réglages à déclarer (rien d'automatique :
     la mise en page des TD existants ne change pas) :
     - data-proportions="3/5" (comme un côte à côte : la part du CODE ; 1/2 par défaut) : les deux colonnes ;
     - data-erreur="dessous" : le message d'erreur SOUS le code, sur toute la largeur (ses lignes ne se coupent plus),
       la zone de réponse à droite du code ;
     - data-cote-reponse="dessous" : la zone de réponse sous le code et le message, sur toute la largeur.
     imprimer-td.py signale un message d'erreur dont une ligne se coupe sur papier. */
  Question.prototype.erreurACote = function () {
    var s = this.s, p = PROPORTIONS[s.getAttribute('data-proportions') || ''] || null;
    if (p) s.style.setProperty('--td-cote-d', 'calc((100% - 6mm) * ' + (p[1] / (p[0] + p[1])).toFixed(4) + ')');
    if (s.getAttribute('data-erreur') === 'dessous') s.classList.add('td-erreur-dessous');
    if (s.getAttribute('data-cote-reponse') === 'dessous') s.classList.add('td-reponse-dessous');
  };
  Question.prototype.verifier_erreur = function () {
    var choisie = this.radios.filter(function (r) { return r.checked; })[0];
    if (!choisie) return this.dire('Choisis d\'abord la ligne à corriger.', 'info');
    var bonneLigne = +choisie.value === this.ligneJuste;
    var bonneCorr = !this.repLigne || unParmi(this.champ.value, alternatives(this.repLigne), 'code');
    // erreur d'indentation (T140b, Critique T150) : le mode « code » ignore les espaces, la ligne fautive recopiée telle
    // quelle passait. Le décalage compte : le code, avec la ligne de l'élève à sa place, doit avoir des blocs justes ; et si
    // la réponse attendue porte un décalage, le même (une tabulation vaut 4 espaces).
    var texteJuste = bonneCorr, retraitFaux = false;
    if (bonneCorr && this.repLigne && this.erreurRetrait) {
      var v = this.champ.value.replace(/\t/g, '    ').replace(/\s+$/, ''), d = decalage(v), L = this.sourceErreur.slice();
      L[this.ligneJuste - 1] = v;
      var avecDecalage = alternatives(this.repLigne).filter(function (a) { return /^\s/.test(a) && egal(v, a, 'code'); });
      bonneCorr = retraitsValides(L) && (!avecDecalage.length || avecDecalage.some(function (a) { return decalage(a.replace(/\t/g, '    ')) === d; }));
      retraitFaux = texteJuste && !bonneCorr;
    }
    this.conclure(bonneLigne && bonneCorr, null);
    if (!bonneLigne) this.plusTard(el('p', { html: 'Ce n\'est pas cette ligne. Le message de Python donne un indice : cherche <code>line …</code>, puis le type d\'erreur sur la dernière ligne.' }));
    // le bon texte, mais pas le bon retrait (Gardien T181, S6) : une question qui fait regarder le retrait, sans le donner
    else if (retraitFaux) this.plusTard(el('p', { text: 'C\'est bien la bonne ligne, et le bon texte. Regarde maintenant son retrait : dans quel bloc doit-elle être ? Combien d\'espaces ont les autres lignes de ce bloc ?' }));
    else if (!bonneCorr) this.plusTard(el('p', { text: this.champ.value.trim() ? 'C\'est bien la bonne ligne ! Ta correction n\'est pas encore juste : relis le message d\'erreur.' : 'C\'est bien la bonne ligne ! Écris maintenant la ligne corrigée.' }));
  };
  Question.prototype.attenduTexte_erreur = function () { return 'ligne ' + this.ligneJuste + (this.repLigne ? ' : <code>' + esc(alternatives(this.repLigne)[0]) + '</code>' : ''); };

  /* écrire et lancer du code (Python à la demande) */
  Question.prototype.monter_code = function () {
    var q = this, s = this.s, dep = s.querySelector('.td-depart'), tests = s.querySelector('script.td-tests');
    var depart = dep ? dep.textContent.replace(/^\n/, '') : '';
    if (dep) dep.parentNode.removeChild(dep);
    // un ou plusieurs essais : chaque pre.td-attendu peut porter ses data-entrees (une ligne par input()) et sa data-graine
    var attr = function (e, n) { return e && e.hasAttribute(n) ? e.getAttribute(n) : (s.hasAttribute(n) ? s.getAttribute(n) : null); };
    var atts = Array.prototype.slice.call(s.querySelectorAll('pre.td-attendu'));
    this.essais = (atts.length ? atts : [null]).map(function (a) {
      return { attendu: a ? a.textContent.replace(/^\n/, '').replace(/\s+$/, '') : null, entrees: attr(a, 'data-entrees'), graine: attr(a, 'data-graine') };
    });
    atts.forEach(function (a) { a.parentNode.removeChild(a); });
    this.attendu = this.essais[0].attendu;
    // préambule : du Python exécuté avant le programme (le robot, des données…), sur la question ou pour toute la page
    var pre = s.querySelector('script.td-preambule') || (s.closest('[data-td]') || document).querySelector('script.td-preambule:not(.td-q script)');
    this.preambule = pre ? pre.textContent : '';
    this.tests = tests ? tests.textContent : '';
    this.fichier = this.s.getAttribute('data-fichier') || 'mon_code.py';
    // sur papier, le code de départ (le squelette à compléter) est imprimé en haut du cadre à remplir, en code de
    // 10 pt (T123c), sauf s'il est déjà affiché dans la question ; dessous, les lignes d'écriture de 7 mm. data-lignes
    // donne alors la hauteur de tout le cadre (en lignes de 7 mm, squelette compris), avec 2 lignes d'écriture au
    // moins ; sans data-lignes : le squelette et 3 lignes d'écriture.
    var lignesDepart = 0, choixDepart = s.getAttribute('data-depart-papier');
    var longDepart = depart.replace(/\s+$/, '').split('\n').length;
    // un long squelette (plus de 20 lignes) coûte une page : sur papier, une ligne le signale à la place, sauf
    // data-depart-papier="oui" ; data-depart-papier="non" ne l'imprime jamais (T123c)
    if (depart.trim() && choixDepart !== 'non' && longDepart > DEPART_MAX && choixDepart !== 'oui') {
      this.zone.appendChild(el('p', { class: 'td-depart-note td-papier-seul', 'aria-hidden': 'true', text: 'Code de départ : ' + longDepart + ' lignes, dans la page en ligne. Écrire ici les lignes à ajouter.' }));
    } else if (depart.trim() && choixDepart !== 'non') {
      var dejaVu = Array.prototype.some.call(s.querySelectorAll('pre.td-code'), function (p) {
        return !p.closest('.td-correction') && (p.getAttribute('data-source') || p.textContent).trim() === depart.trim();
      });
      if (!dejaVu) {
        var coupe = couperLongues(depart.replace(/\s+$/, ''), LARGEUR_PAPIER);
        var imp = el('pre', { class: 'td-code td-depart-papier td-papier-seul', 'aria-hidden': 'true', text: coupe.texte });
        this.zone.appendChild(imp);
        afficherCode(imp, { suites: coupe.suites });
        lignesDepart = imp.querySelectorAll('.td-l:not(.td-l-com)').length;
      }
    }
    var box = el('div', { class: 'td-ed-boite' });
    this.zone.appendChild(box);
    this.ed = new Editeur(box, this.etat.valeur !== undefined ? this.etat.valeur : depart, 'Ton programme Python, question ' + this.rang, function (v) { q.etat.valeur = v; q.enregistrer(); });
    if (lignesDepart) {
      // une ligne de code imprimée (10 pt × 1,32) vaut 0,665 ligne d'écriture (7 mm)
      var reste = s.hasAttribute('data-lignes') ? Math.max(2, +s.getAttribute('data-lignes') - lignesDepart * 0.665) : 3;
      this.ed.racine.style.setProperty('--td-lignes-papier', String(Math.round(reste * 100) / 100));
    } else if (s.hasAttribute('data-lignes')) this.ed.racine.style.setProperty('--td-lignes-papier', String(+s.getAttribute('data-lignes')));
    this.depart = depart;
    var barre = el('div', { class: 'td-actions' });
    this.bLancer = el('button', { type: 'button', class: 'td-bouton td-principal', text: 'Lancer et vérifier' });
    this.bLancer.addEventListener('click', function () { q.lancer(); });
    var bRaz = el('button', { type: 'button', class: 'td-bouton', text: 'Repartir du code de départ' });
    bRaz.addEventListener('click', function () { q.ed.valeur(q.depart); q.etat.valeur = q.depart; q.enregistrer(); q.ed.ta.focus(); });
    barre.appendChild(this.bLancer); barre.appendChild(bRaz);
    this.zone.appendChild(barre);
    var saisies = this.essais.filter(function (e) { return e.entrees !== null; });
    if (saisies.length) this.zone.appendChild(el('p', { class: 'td-indic', text: 'Les saisies (input) sont fournies par la page, une ligne par input() : ' + saisies.map(function (e) { return e.entrees.split('\n').join(', '); }).join(' ; puis ') + '.' }));
    this.zone.appendChild(el('p', { class: 'td-indic td-py-note', text: 'Python se charge au premier lancement (une seule fois, environ 10 Mo). Sans connexion, compare ton programme avec la correction.' }));
  };
  Question.prototype.lancer = function () {
    var q = this, code = this.ed.valeur();
    if (!code.trim()) return this.dire('Écris ton programme, puis lance-le.', 'info');
    var premier = !python.charge;
    this.bLancer.disabled = true;
    this.dire(premier ? 'Python se charge… (la première fois, cela peut prendre quelques secondes)' : 'Ton programme tourne…', 'info');
    var lent = premier ? setTimeout(function () { q.dire('Python se charge encore : la connexion est lente. Patiente un peu…', 'info'); }, 15000) : null;
    var essais = this.essais, k = 0, ex = this.s.getAttribute('data-espaces') === 'exact';
    function suivant() {
      var e = essais[k];
      return lancerPython(q.f.pyodide, code, q.tests, q.fichier, premier && k === 0, { pre: q.preambule, entrees: e.entrees, graine: e.graine }).then(function (r) {
        r.essai = e;
        r.ok = r.etat === 'ok' && (e.attendu === null || normSortie(r.sortie, ex) === normSortie(e.attendu, ex));
        if (r.ok && ++k < essais.length) return suivant();
        return r;
      });
    }
    suivant().then(function (r) {
      clearTimeout(lent);
      q.bLancer.disabled = false;
      if (r.etat === 'indisponible') {
        if (window.console) console.warn('TD en ligne : Python indisponible.', r.detail || '');
        q.dire('Python n\'a pas pu se charger (pas de connexion, ou connexion trop lente). Tu peux comparer ton programme avec la correction.', 'info');
        q.etat.essais = Math.max(q.etat.essais, q.seuils[1]); q.majBoutons(); q.enregistrer();
        return;
      }
      if (r.etat !== 'trop-long') python.charge = true;
      if (r.etat === 'trop-long') {
        q.conclure(false, null);
        q.retour.appendChild(el('p', { html: 'Ton programme tourne encore après ' + DELAI_PYTHON / 1000 + ' secondes : c\'est sans doute une <b>boucle infinie</b>. Vérifie que la condition du <code>while</code> finit par devenir fausse.' }));
        return;
      }
      var ok = r.ok, att = r.essai.attendu;
      q.ed.rendre(r.etat === 'erreur' ? ligneErreur(r.detail) : null);
      q.conclure(ok, null);
      if (essais.length > 1 || r.essai.entrees !== null) q.retour.appendChild(el('p', { text: (essais.length > 1 ? 'Essai ' + (k + 1) + ' sur ' + essais.length : 'Essai') + (r.essai.entrees !== null ? ', avec les saisies : ' + r.essai.entrees.split('\n').join(' ; ') : '') }));
      var vue = r.vue !== undefined ? r.vue : r.sortie;      // ce qui s'affiche : invites et saisies comprises
      if (vue && vue.trim()) { q.retour.appendChild(el('p', { class: 'td-etiquette-console', text: 'ta sortie' })); q.retour.appendChild(console_(vue)); }
      // « n'affiche rien » : seulement si c'est la cause probable (pas après un programme juste vérifié par des tests)
      else if (r.etat === 'ok' && (!ok || (!q.tests.trim() && att === null))) q.retour.appendChild(el('p', { text: 'Ton programme n\'affiche rien. As-tu utilisé print ?' }));
      if (r.etat === 'erreur') blocErreur(r.detail, q.retour);
      else if (r.etat === 'test') q.plusTard(el('p', { text: r.detail || 'Un test ne passe pas.' }));
      else if (!ok && att !== null) {
        q.plusTard(el('p', { class: 'td-etiquette-console', text: 'sortie attendue' }));
        q.plusTard(console_(att, 'td-console-attendu'));
      }
    });
  };
  Question.prototype.attenduTexte_code = function () { return 'voir la correction'; };

  Question.prototype.verifier = function () { this['verifier_' + this.type].call(this); };
  ['qcu', 'cases'].forEach(function (t) { Question.prototype['attenduTexte_' + t] = Question.prototype.attenduTexte_options; });
  var attenduBase = Question.prototype.attenduTexte;
  Question.prototype.attenduTexte = function () { var f = this['attenduTexte_' + this.type]; return f ? f.call(this) : attenduBase.call(this); };

  /* ── La feuille ────────────────────────────── */

  function Feuille(racine) {
    this.r = racine;
    this.id = racine.getAttribute('data-td') || location.pathname;
    this.version = racine.getAttribute('data-td-version') || '1';
    this.cle = PREFIXE + this.id;
    this.pyodide = racine.getAttribute('data-pyodide') || window.TD_PYODIDE || PYODIDE;
    this.memoire = stock.lire(this.cle);
    if (!this.memoire || this.memoire.version !== this.version) this.memoire = { cree: 0, version: this.version, q: {}, validee: false };
  }
  Feuille.prototype.sauver = function () {
    if (!this.memoire.cree) this.memoire.cree = Date.now();
    stock.ecrire(this.cle, this.memoire);
    this.majExpiration();
  };
  Feuille.prototype.monter = function () {
    var f = this;
    this.r.classList.add('td-pret');
    // T268 (C22) : une consigne qui change sur papier, sans écrire deux span : data-consigne-papier="…" (du texte) sur
    // p.td-consigne. Le moteur en fait les deux span habituels (td-ecran-seul : la consigne écrite ; td-papier-seul : le
    // texte de l'attribut), avant de lire les questions : les tableaux de questions et les outils les voient comme écrits.
    // T472 : un seul mot change sur papier (le verbe, à l'infinitif) : <span data-verbe-papier="Donner">Donne</span>, dans
    // une consigne, un paragraphe ou un titre. Le reste de la phrase, son code compris, n'est écrit qu'une fois. Les
    // deux mêmes span, dans le span de la page.
    this.r.querySelectorAll('span[data-verbe-papier]').forEach(function (c) {
      var ecran = el('span', { class: 'td-ecran-seul' });
      while (c.firstChild) ecran.appendChild(c.firstChild);
      c.appendChild(ecran);
      c.appendChild(el('span', { class: 'td-papier-seul', text: c.getAttribute('data-verbe-papier') }));
    });
    this.r.querySelectorAll('p.td-consigne[data-consigne-papier]').forEach(function (c) {
      var ecran = el('span', { class: 'td-ecran-seul' });
      while (c.firstChild) ecran.appendChild(c.firstChild);
      c.appendChild(ecran);
      c.appendChild(el('span', { class: 'td-papier-seul', text: c.getAttribute('data-consigne-papier') }));
    });
    // titre long : réduction mesurée (26 caractères tiennent à la taille normale, 31 à la taille réduite)
    var h1 = this.r.querySelector('.td-bandeau h1');
    if (h1) { var lg = longueurSans(h1, 'td-papier-seul'); if (lg > 31) h1.classList.add('td-titre-tres-long'); else if (lg > 26) h1.classList.add('td-titre-long'); }
    // numérotation (T123c) : une suite de numéros pour l'écran, une pour le papier. Une question data-support="ecran"
    // ne compte que sur l'écran, une data-support="papier" que sur le papier : les deux variantes d'une question qui
    // se suivent portent le même numéro, et aucun support ne saute de numéro (5 questions à l'écran pour un tableau
    // sur papier : 5 numéros à l'écran, 1 sur papier). Feuille 2, 3… d'un TD : data-premiere-question sur <main>
    // (et data-premiere-question-papier s'il diffère), posés par charte/numeroter-feuilles.py.
    var depart = parseInt(this.r.getAttribute('data-premiere-question'), 10) || 1;
    var departP = parseInt(this.r.getAttribute('data-premiere-question-papier'), 10) || depart;
    var ne = depart - 1, np = departP - 1;
    this.questions = Array.prototype.slice.call(this.r.querySelectorAll('.td-q[data-type]')).map(function (s, i) {
      var sup = s.getAttribute('data-support') || '';
      var e = sup !== 'papier' ? ++ne : null, p = sup !== 'ecran' ? ++np : null;
      var q = new Question(f, s, e !== null ? e : p, i + 1);
      q.numPapier = p;
      return q;
    });
    this.auteurs();
    this.largeursContenu();
    // la réponse modèle de chaque question, lue avant le montage (T123e : la place sur papier)
    this.questions.forEach(function (q) { try { q.modele = q.lireModele(); } catch (e) { q.modele = null; } });
    this.questions.forEach(function (q) {
      try { q.monter(); } catch (e) { q.s.classList.add('td-q-cassee'); if (window.console) console.error('Question ' + q.id + ' :', e); }
    });
    this.questions.forEach(function (q) { if (q.courteSimple()) q.s.classList.add('td-courte-ligne'); });
    this.tableauxARemplir();
    this.allerPlusLoin();
    this.legendesBonus();
    this.automatismesFigure();
    this.miseEnPage();
    this.automatismes();
    this.regrouperPapier();
    this.codeACoteDeLaFigure();
    // le code affiché hors des questions (mémo, exemples)
    this.r.querySelectorAll('pre.td-code:not(.td-code-pret)').forEach(function (p) { afficherCode(p); });
    this.r.querySelectorAll('pre.td-erreur:not(.td-code-pret)').forEach(function (p) { p.parentNode.replaceChild(blocErreur(p.textContent.replace(/^\n/, '')), p); });
    this.r.querySelectorAll('pre.td-sortie-exemple').forEach(function (p) {
      var c = console_(p.textContent.replace(/^\n/, ''));
      if (p.hasAttribute('data-largeur-papier')) c.setAttribute('data-largeur-papier', p.getAttribute('data-largeur-papier'));   // T261
      p.parentNode.replaceChild(c, p);
    });
    this.espacesInsecables();
    this.monterBarre();
    this.maj(false);
    this.ajusterCodes();
  };
  /* T261 : « ? », « ! », « : », « ; » et « » » jamais seuls en début de ligne, « « » jamais seul en fin de ligne (67 pages
     avaient « ? » seul à la ligne à 320 px). L'espace ordinaire qui les sépare du mot devient une espace insécable
     (U+00A0), posée à l'affichage, dans le texte de la feuille (consignes, paragraphes, tableaux, encadrés, corrections),
     jamais dans le code (pre, code, kbd, samp), les champs ni les dessins. Pas d'espace FINE insécable (U+202F) : la
     police Atkinson Hyperlegible ne l'a pas, le PDF passerait à une police de remplacement ; l'espace insécable a la
     largeur d'une espace ordinaire, la mise en page ne bouge donc que là où la ligne se coupait devant le signe. Une
     page n'a rien à écrire. Pour un mot à trait d'union (« ci-contre ») : <span class="td-insecable">ci-contre</span>
     (le trait d'union insécable U+2011 n'est pas non plus dans la police). */
  var INSECABLE = String.fromCharCode(0xA0);
  // T326 : aussi dans ce que le moteur écrit plus tard (retour d'une option data-retour, message de la zone de retour),
  // par espacesSignes(noeud) dans plusTard et dire : à l'écran comme sur papier.
  Feuille.prototype.espacesInsecables = function () { espacesSignes(this.r); };
  function espacesSignes(racine) {
    var w = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT, { acceptNode: function (n) {
      return n.parentElement.closest('pre, code, kbd, samp, textarea, script, style, svg, .td-code, .td-mono') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
    } }), noeuds = [];
    while (w.nextNode()) if (/[ \t\n\r]+[?!:;»]|«[ \t\n\r]+/.test(w.currentNode.nodeValue)) noeuds.push(w.currentNode);
    noeuds.forEach(function (n) {
      n.nodeValue = n.nodeValue.replace(/[ \t\n\r]+([?!:;»])/g, INSECABLE + '$1').replace(/«[ \t\n\r]+/g, '«' + INSECABLE);
    });
    return racine;
  }
  // Un code trop large pour son cadre, sur un écran de 769 px et plus (T268, décision de l'enseignant du 7/12 : « couper
  // la ligne, mais éviter au maximum » ; plus aucun débord hors du cadre) : le moteur essaie, dans l'ordre,
  //   1. toute la largeur du cadre (classe td-serre) : la marge des numéros resserrée (2,6 em → 1,75 em, assez pour deux
  //      chiffres), presque plus de blanc à droite, et, pour un code posé dans une question ou un encadré (hors colonnes),
  //      ses marges intérieures de gauche et de droite (jusqu'à 3 px du bord : le code reste dans le cadre) ;
  //   2. une police plus petite (classe td-ajuste), jamais sous CODE_MIN_PX = 10 pt (13,33 px), la taille minimale de la
  //      charte (« 10 pt au moins ») ; à 1440 px, le code passe de 15,2 px à 13,33 px au plus (12 % de moins) ;
  //   3. sinon, la ligne passe à la suite, avec « → » (comme avant), à la taille normale et cadre resserré.
  // Un téléphone (moins de 769 px) garde sa règle : la ligne passe à la suite. Le papier a ses propres règles.
  // tester-moteur.py --lignes-coupees relève, page par page, les lignes qui passent encore à la suite à 1440 et 1000 px.
  var CODE_MIN_PX = 40 / 3;               // 10 pt
  Feuille.prototype.ajusterCodes = function () {
    var r = this.r, minuterie = null;
    function deborde(p) {
      p.classList.add('td-mesure');
      var w = p.clientWidth, sw = p.scrollWidth;
      p.classList.remove('td-mesure');
      return { w: w, sw: sw, trop: sw > w + 0.5 };
    }
    function ajuster() {
      r.querySelectorAll('pre.td-code, pre.td-erreur').forEach(function (p) {
        p.classList.remove('td-ajuste', 'td-serre'); p.style.removeProperty('--td-reduc');
        p.style.removeProperty('--td-serre-g'); p.style.removeProperty('--td-serre-d');
        if (!p.getClientRects().length || window.innerWidth < 769) return;     // téléphone : la ligne passe à la ligne
        // mesuré sans retour à la ligne (T177 : à l'écran, une ligne trop longue passe à la ligne)
        var m = deborde(p);
        if (!m.trop) return;
        // 1. toute la largeur du cadre (pas pour plus de 99 lignes : trois chiffres de numéro)
        if (p.querySelectorAll('.td-num').length < 100) {
          p.classList.add('td-serre');
          var cadre = p.parentElement.closest('.td-q, .td-encadre');
          if (cadre && !p.parentElement.closest('.td-col, .td-colonnes, .td-grille-reponses, .td-options')) {
            var rc = cadre.getBoundingClientRect(), rp = p.getBoundingClientRect(), sc = getComputedStyle(cadre);
            var g = rp.left - rc.left - parseFloat(sc.borderLeftWidth) - 3, d = rc.right - parseFloat(sc.borderRightWidth) - 3 - rp.right;
            // seulement la marge intérieure du cadre (24 px au plus) : un code plus étroit que sa question ne bouge pas
            if (g > 0 && g <= 24) p.style.setProperty('--td-serre-g', g + 'px');
            if (d > 0 && d <= 24) p.style.setProperty('--td-serre-d', d + 'px');
          }
          m = deborde(p); if (!m.trop) return;
        }
        // 2. une police plus petite, jusqu'à 10 pt
        var px = parseFloat(getComputedStyle(p).fontSize), f = Math.floor((m.w - 2) / m.sw * 1000) / 1000;
        if (f * px >= CODE_MIN_PX - 0.01) {
          p.style.setProperty('--td-reduc', String(f));
          p.classList.add('td-ajuste');
          // les marges en em rétrécissent avec la police : une dernière vérification
          if (deborde(p).trop) { p.style.setProperty('--td-reduc', String(Math.max(CODE_MIN_PX / px, f - 0.01))); }
        }
        // 3. sinon : la ligne passe à la suite, avec « → »
      });
      // une case et le mot qui la touche : gardés ensemble seulement s'ils tiennent sur une rangée (sinon, coupure entre eux)
      r.querySelectorAll('pre.td-code .td-colle').forEach(function (c) { c.classList.remove('td-colle-tient'); });
      r.querySelectorAll('pre.td-code .td-colle').forEach(function (c) {
        var l = c.closest('.td-c');
        if (!l || !c.getClientRects().length || c.childNodes.length < 2) return;
        c.classList.add('td-colle-tient');
        var st = getComputedStyle(l), droite = l.getBoundingClientRect().right - parseFloat(st.paddingRight) - parseFloat(st.borderRightWidth);
        if (c.getBoundingClientRect().right > droite + 1) c.classList.remove('td-colle-tient');
      });
      // T326 : sur téléphone (moins de 769 px), une ligne figée (alignée sur une autre) qui porte une case passe à la
      // suite (td-fige-suite : Golden Sac, questions 12 et 13, cases « poids » et « place » hors du cadre à 320 px),
      // sauf si sa première rangée resterait vide (son début ne tient pas après le retrait d'alignement) : elle défile
      // alors dans son cadre, comme avant. Un cadre qui défile encore porte une ombre à droite (td-defile) : l'indice
      // qu'il y a plus loin.
      r.querySelectorAll('pre.td-code .td-l.td-fige-suite').forEach(function (l) { l.classList.remove('td-fige-suite'); });
      r.querySelectorAll('pre.td-defile').forEach(function (p) { p.classList.remove('td-defile'); });
      if (window.innerWidth >= 769) return;
      r.querySelectorAll('pre.td-code:not(.td-aligne) .td-l.td-l-fige').forEach(function (l) {
        if (!l.querySelector('.td-trou') || !l.getClientRects().length) return;
        l.classList.add('td-fige-suite');
        var c = l.querySelector('.td-c'); if (!c) return;
        var w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT, { acceptNode: function (n) {
          return n.nodeType === 1 ? (n.matches('input') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP) : (/\S/.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT);
        } }), n = w.nextNode(), premier;
        if (!n) return;
        if (n.nodeType === 1) premier = n.getBoundingClientRect();
        else { var i = n.nodeValue.search(/\S/), rg = document.createRange(); rg.setStart(n, i); rg.setEnd(n, i + 1); premier = rg.getBoundingClientRect(); }
        var lh = parseFloat(getComputedStyle(l.closest('pre')).lineHeight) || 20;
        if (premier.top - l.getBoundingClientRect().top > lh * 0.6) l.classList.remove('td-fige-suite');
      });
      r.querySelectorAll('pre.td-code, pre.td-erreur, pre.td-console').forEach(function (p) {
        if (p.getClientRects().length && !p.closest('.td-correction') && p.scrollWidth > p.clientWidth + 1) p.classList.add('td-defile');
      });
    }
    var f = this;
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(ajuster);
    // une police chargée après « fonts.ready » (Gardien T181, S7, non reproduit) : on remesure aussi au chargement complet
    if (document.readyState !== 'complete') window.addEventListener('load', ajuster);
    if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', ajuster);
    window.addEventListener('resize', function () { clearTimeout(minuterie); minuterie = setTimeout(ajuster, 150); });
  };
  /* sur papier, des questions courtes qui se suivent (réponse d'un mot, d'une valeur, d'une ligne : « courte », et
     « libre » à data-lignes="1") s'impriment en un tableau « N° | Consigne | Réponse » (T123d, décision du 22/11
     « Regrouper les questions courtes ») ; en deux colonnes de questions si toutes les consignes sont courtes.
     Automatique, à partir de 2 questions ; data-regrouper="non" sur <main>, une partie ou une question l'empêche.
     Les numéros restent ceux de la suite papier. À l'écran, rien ne change : le tableau est papier seul, et les
     questions regroupées sont cachées à l'impression seulement.
     T123e : la réponse modèle doit tenir dans sa case, écrite à la main. Place demandée : 2,5 mm par caractère de la
     réponse modèle (la première réponse permise, T261 ; pour une « libre », sa jumelle d'écran ou sa correction),
     20 mm au moins. Place d'une étiquette imprimée (10 pt) : 1,9 mm par caractère, plus 1 mm. La case « Réponse »
     fait 58 mm (64 mm avec une réponse rédigée) et s'élargit jusqu'à 100 mm pour la plus longue réponse du tableau ;
     une question qui ne tiendrait pas dans 100 mm reste hors tableau, avec sa ligne pleine. L'étiquette passe
     au-dessus de la zone d'écriture quand elle en prendrait plus du tiers, ou quand elle ne laisserait pas la place
     de la réponse. Deux colonnes (case de 30 mm, 40 mm avec une réponse rédigée, élargie jusqu'à 44 mm) seulement si
     chaque réponse y tient, avec son étiquette sur une ligne. Une « libre » seule garde sa ligne pleine ; une « courte » seule reste sur la
     rangée de sa consigne si sa réponse y tient (ligne de 64 à 110 mm), sinon elle a sa ligne pleine. */
  var GROUPE_COURT = 48;
  var CONTENEURS_MEP = '.td-cote-a-cote, .td-colonnes, .td-grille-reponses';
  var MM_CAR_MAIN = 2.5, MM_CAR_ETIQ = 1.9, MM_UTILE_MIN = 20, MM_MARGES = 4;
  var CASE_MM = 58, CASE_REDIGE_MM = 64, CASE_MAX_MM = 100, CASE2_MM = 30, CASE2_REDIGE_MM = 40, CASE2_MAX_MM = 44, RANGEE_MM = 64, RANGEE_MAX_MM = 110;
  // la réponse modèle d'une question, lue avant le montage (les options sont encore dans la page) : null si aucune
  function texteNet(e) { return e ? e.textContent.replace(/\s+/g, ' ').trim() : ''; }
  // la réponse modèle d'une « courte » : la PREMIÈRE réponse permise (T261 ; avant, la plus longue des variantes acceptées,
  // qui donnait une place d'écriture faite pour une variante que l'élève n'écrit pas)
  function premiere(s) { return alternatives(s)[0].trim(); }
  Question.prototype.lireModele = function () {
    if (this.type === 'courte') return premiere(this.s.getAttribute('data-reponse'));
    if (this.type !== 'libre') return null;
    // la jumelle d'écran : la question data-support="ecran" qui la précède (sans autre question entre elles)
    var p = this.s.previousElementSibling;
    while (p && !p.matches('.td-q[data-support="ecran"]')) { if (p.matches('.td-q')) { p = null; break; } p = p.previousElementSibling; }
    if (p) {
      if (p.getAttribute('data-type') === 'courte') return premiere(p.getAttribute('data-reponse'));
      var justes = p.querySelectorAll('.td-options > li[data-juste]');
      if (justes.length) return Array.prototype.map.call(justes, texteNet).join(' ; ');
      if (p.querySelector('.td-correction')) return texteNet(p.querySelector('.td-correction'));
    }
    var c = this.s.querySelector('.td-correction, .td-attendu');
    return c ? texteNet(c) : null;
  };
  // place demandée (mm) par la réponse modèle, à la main ; Infinity si elle est inconnue (une « libre » sans modèle)
  Question.prototype.placeMain = function () {
    if (this.modele === null || this.modele === undefined) return Infinity;
    return Math.max(MM_UTILE_MIN, this.modele.length * MM_CAR_MAIN);
  };
  function largeurEtiq(t) { return t ? t.length * MM_CAR_ETIQ + 1 : 0; }
  // dans une case de largeur utile u (mm) : l'étiquette sur la ligne d'écriture, ou au-dessus ; null si rien ne tient
  function placerEtiq(besoin, etiqMm, u, uneLigne) {
    if (!etiqMm) return besoin <= u ? 'aucune' : null;
    if (etiqMm <= u / 3 && u - etiqMm - 1 >= besoin) return 'ligne';
    if (besoin <= u && (!uneLigne || etiqMm <= u)) return 'dessus';
    return null;
  }
  // largeur utile (mm) qu'il faut à une case pour la réponse : l'étiquette sur la ligne d'écriture si elle n'en prend
  // pas plus du tiers (et si la case reste sous max), sinon au-dessus (sur une ligne si uneLigne)
  function utileMin(besoin, etiqMm, max, uneLigne) {
    if (!etiqMm) return besoin;
    var u = besoin + etiqMm + 1;
    if (etiqMm <= u / 3 && u + MM_MARGES <= max) return u;
    return uneLigne ? Math.max(besoin, etiqMm) : besoin;
  }
  Feuille.prototype.regrouperPapier = function () {
    var groupes = [], cur = [], prec = null;
    // une question placée dans une mise en page déclarée (colonnes, côte à côte, grille : T140) n'entre jamais
    // dans un tableau automatique : l'Atelier a choisi sa place
    function papierVisible(e) { return !e.matches('script, template, noscript, [hidden], [data-support="ecran"], .td-ecran-seul, .td-memo:not([data-support="papier"]), .td-plus-loin:not([data-support="papier"])'); }
    function suivantImprime(e) { var n = e.nextElementSibling; while (n && !papierVisible(n)) n = n.nextElementSibling; return n; }
    this.questions.forEach(function (q) {
      if (q.support === 'ecran') return;      // invisible sur papier : elle ne sépare pas deux questions
      var base = q.type === 'libre' ? CASE_REDIGE_MM : CASE_MM;
      // dans une colonne d'un côte à côte (T177) : le tableau prend la largeur de la colonne (la figure à côté)
      var maxi = caseMaxi(q.s);
      var ok = q.s.classList.contains('td-courte-ligne') && q.support !== 'ecran' && q.numPapier && !q.s.closest('.td-colonnes, .td-grille-reponses') &&
        (q.s.closest('[data-regrouper]') || { getAttribute: function () { return ''; } }).getAttribute('data-regrouper') !== 'non' &&
        maxi >= MM_UTILE_MIN + MM_MARGES && utileMin(q.placeMain() / (maxi < CASE_MAX_MM ? 2 : 1), largeurEtiq(q.s.getAttribute('data-etiquette') || ''), maxi) + MM_MARGES <= maxi;
      // (dans une colonne étroite, une réponse qui tient en DEUX lignes de la case entre aussi dans le tableau, sur deux
      // lignes : T177 ; sur toute la largeur, rien ne change)
      if (ok && prec && suivantImprime(prec.s) === q.s && prec.s.parentNode === q.s.parentNode) cur.push(q);
      else { if (cur.length > 1) groupes.push(cur); cur = ok ? [q] : []; }
      prec = ok ? q : null;
    });
    if (cur.length > 1) groupes.push(cur);
    groupes.forEach(function (g) {
      var lignes = g.map(function (q) {
        var c = q.s.querySelector(':scope > p.td-consigne'), etiq = q.s.getAttribute('data-etiquette') || '';
        return { q: q, c: c, etiq: etiq, etiqMm: largeurEtiq(etiq), besoin: q.placeMain(), long: c ? longueurSans(c, 'td-ecran-seul') : 0 };
      });
      // une réponse rédigée (libre) a besoin de plus de place qu'un mot ou une valeur
      var redige = g.some(function (q) { return q.type === 'libre'; });
      // deux colonnes de questions : la case fait 30 mm (40 mm avec une réponse rédigée), élargie jusqu'à 44 mm pour
      // la plus longue réponse ; l'étiquette y tient sur une ligne
      var base1 = redige ? CASE_REDIGE_MM : CASE_MM, base2 = redige ? CASE2_REDIGE_MM : CASE2_MM;
      var u2 = Math.max(base2, Math.ceil(Math.max.apply(null, lignes.map(function (l) { return utileMin(l.besoin, l.etiqMm, CASE2_MAX_MM, true); })) + MM_MARGES));
      var maxi = caseMaxi(g[0].s), etroit = maxi < CASE_MAX_MM;
      var deux = !etroit && g.length >= 4 && u2 <= CASE2_MAX_MM && lignes.every(function (l) { return l.long <= GROUPE_COURT; });
      // une colonne : la case s'élargit pour la plus longue réponse du tableau (58 ou 64 mm, jusqu'à 100 mm) ; dans une
      // colonne étroite (côte à côte), elle part de la place de la plus longue réponse (30 mm au moins)
      if (etroit) base1 = Math.min(base1, Math.max(30, maxi * 0.45));
      // la case s'élargit pour les réponses d'une ligne ; une réponse plus longue que la case la plus large passe sur
      // deux lignes d'écriture dans sa case (au lieu de sortir du tableau)
      var uneLigne = lignes.filter(function (l) { return utileMin(l.besoin, l.etiqMm, maxi) + MM_MARGES <= maxi; });
      var largeur = deux ? u2 : Math.min(maxi, Math.max(base1,
        Math.ceil(Math.max.apply(null, (uneLigne.length ? uneLigne : lignes).map(function (l) { return Math.min(maxi - MM_MARGES, utileMin(l.besoin, l.etiqMm, maxi)); })) + MM_MARGES)));
      lignes.forEach(function (l) { l.deuxLignes = etroit && !deux && l.besoin > largeur - MM_MARGES - (l.etiqMm && l.etiqMm <= (largeur - MM_MARGES) / 3 ? l.etiqMm + 1 : 0); });
      var parCol = deux ? Math.ceil(g.length / 2) : g.length, cols = deux ? 2 : 1;
      var avecBonus = lignes.some(function (l) { return l.q.bonus && !l.q.loin; });
      var table = el('table', { class: 'td-groupe' + (deux ? ' td-groupe-2' : '') + (redige ? ' td-groupe-redige' : '') + (etroit ? ' td-groupe-etroit' : '') + (avecBonus ? ' td-groupe-avec-bonus' : '') });
      if (largeur !== (deux ? base2 : (redige ? CASE_REDIGE_MM : CASE_MM))) table.style.setProperty('--td-groupe-r', Math.round(largeur * 10) / 10 + 'mm');
      var tete = el('tr');
      for (var k = 0; k < cols; k++) ['N°', 'Consigne', 'Réponse'].forEach(function (t, i) { tete.appendChild(el('th', { scope: 'col', class: ['td-groupe-n', 'td-groupe-q', 'td-groupe-r'][i], text: t })); });
      table.appendChild(el('thead', null, [tete]));
      var corps = el('tbody');
      for (var r = 0; r < parCol; r++) {
        var tr = el('tr');
        for (var k2 = 0; k2 < cols; k2++) {
          var l = lignes[k2 * parCol + r];
          if (!l) { tr.appendChild(el('td', { colspan: '3', class: 'td-groupe-rien' })); continue; }
          var cons = el('td', { class: 'td-groupe-q' });
          // une question bonus du tronc : le symbole des bonus (SYMBOLE_BONUS) à côté du numéro, sur la même ligne, sans
          // élargir la colonne ni doubler la rangée (T268 ; avant : « ★ » sous le numéro (la rangée doublait), puis, en
          // T265, « ★ bonus » en tête de la consigne ; « ★ » marque « À retenir »). Dans « Pour aller plus loin », rien :
          // le titre de la partie porte le symbole.
          if (l.c) Array.prototype.forEach.call(l.c.childNodes, function (n) { cons.appendChild(n.cloneNode(true)); });
          insecables(cons);
          tr.appendChild(el('th', { scope: 'row', class: 'td-groupe-n' + (l.q.bonus && !l.q.loin ? ' td-groupe-n-bonus' : '') },
            [el('span', { class: 'td-q-num', text: String(l.q.numPapier) }), l.q.bonus && !l.q.loin ? symboleBonus('td-groupe-bonus') : null]));
          // (« bonus » en toutes lettres en tête de la consigne, montré seulement sur une feuille sans légende)
          if (l.q.bonus && !l.q.loin) cons.insertBefore(el('span', { class: 'td-groupe-bonus-mot', text: 'bonus' }), cons.firstChild);
          tr.appendChild(cons);
          var place = l.etiq ? placerEtiq(l.besoin, l.etiqMm, largeur - MM_MARGES, deux) : 'aucune';
          if (l.deuxLignes) place = l.etiq ? 'dessus' : 'aucune';
          tr.appendChild(el('td', { class: 'td-groupe-r td-vide' + (place === 'dessus' ? ' td-groupe-etiq-dessus' : '') + (l.deuxLignes ? ' td-groupe-2l' : ''), 'data-lignes-papier': l.deuxLignes ? '2' : null },
            l.etiq ? [el('span', { class: 'td-groupe-etiq', text: l.etiq }), place === 'dessus' ? el('span', { class: 'td-groupe-ligne' }) : null] : []));
          if (l.deuxLignes) tr.lastChild.appendChild(el('span', { class: 'td-groupe-lignes2', 'aria-hidden': 'true' }));
          l.q.s.classList.add('td-groupe-membre');
        }
        corps.appendChild(tr);
      }
      table.appendChild(corps);
      g[0].s.parentNode.insertBefore(el('div', { class: 'td-table td-groupe-boite td-papier-seul', 'aria-hidden': 'true' }, [table]), g[0].s);
    });
    // hors tableau : une « libre » garde sa ligne pleine ; une « courte » reste sur sa rangée si sa réponse y tient
    this.questions.forEach(function (q) {
      if (q.type === 'courte' && q.support !== 'ecran' && q.placeMain() > 45) q.s.style.setProperty('--td-champ-l', Math.ceil(q.placeMain() + 2) + 'mm');
      if (!q.s.classList.contains('td-courte-ligne') || q.s.classList.contains('td-groupe-membre')) return;
      if (q.type === 'libre') { q.s.classList.remove('td-courte-ligne'); return; }
      var etiqMm = largeurEtiq(q.s.getAttribute('data-etiquette') || '');
      // la rangée : l'étiquette, 2,5 mm d'écart, la ligne (2 mm de marges)
      var besoin = q.placeMain() + (etiqMm ? etiqMm + 2.5 : 0) + 2;
      if (besoin > RANGEE_MAX_MM || besoin > largeurPapierMm(q.s)) q.s.classList.remove('td-courte-ligne');
      else if (besoin > RANGEE_MM) q.s.style.setProperty('--td-rangee-r', Math.ceil(besoin) + 'mm');
    });
    // une « courte » sur sa ligne pleine dont la réponse modèle ne tient pas (GHOST, INSERT SQL : suite du Gardien 33) :
    // deux lignes d'écriture, ou plus (T140) ; data-lignes="2" sur une « courte » le demande aussi
    this.questions.forEach(function (q) {
      if (q.type !== 'courte' || q.support === 'ecran' || !q.champ || q.s.classList.contains('td-groupe-membre')) return;
      var voulu = parseInt(q.s.getAttribute('data-lignes'), 10) || 0, n = voulu;
      if (!q.s.classList.contains('td-courte-ligne') && !q.s.closest('.td-grille-reponses')) {
        var etiqMm = largeurEtiq(q.s.getAttribute('data-etiquette') || '');
        var ligne = largeurPapierMm(q.s) - (etiqMm ? etiqMm + 2.5 : 0) - MM_MARGES;
        if (isFinite(q.placeMain())) n = Math.max(n, Math.ceil(q.placeMain() / ligne));
      }
      if (n >= 2) {
        q.s.classList.remove('td-courte-ligne');
        q.s.classList.add('td-courte-multi');
        q.s.style.setProperty('--td-lignes-courte', String(n));
        q.champ.setAttribute('data-lignes-papier', String(n));
      }
    });
  };
  // la plus large case « Réponse » possible à l'endroit d'une question : 100 mm sur toute la largeur ; dans une colonne,
  // ce que laissent le numéro (12 mm) et une consigne de 30 mm au moins (T177)
  function caseMaxi(e) { return Math.min(CASE_MAX_MM, largeurPapierMm(e) - 12 - 30); }
  /* largeur d'écriture sur papier (mm) à l'endroit d'un élément : 186 mm (A4 moins les marges), ou la part de sa
     colonne dans une mise en page déclarée (T140) ; 6 mm entre deux colonnes */
  var PAGE_UTILE_MM = 186, ECART_COL_MM = 6;
  var PROPORTIONS = { '1/2': [1, 1], '1/3': [1, 2], '2/3': [2, 1], '2/5': [2, 3], '3/5': [3, 2], '1/4': [1, 3], '3/4': [3, 1] };
  function largeurPapierMm(e) {
    var w = PAGE_UTILE_MM, chaine = [];
    for (var x = e; x && !(x.matches && x.matches('[data-td]')); x = x.parentElement) chaine.unshift(x);
    chaine.forEach(function (x) {
      if (x.matches('.td-cote-a-cote > .td-col') && x.parentElement.tdLargeurs) {
        // une colonne à la largeur de son contenu (T261) : les deux largeurs sont calculées, en mm
        w = x.parentElement.tdLargeurs[Array.prototype.indexOf.call(x.parentElement.querySelectorAll(':scope > .td-col'), x) === 0 ? 0 : 1];
      } else if (x.matches('.td-cote-a-cote > .td-col')) {
        // sur papier, data-proportions-papier l'emporte (T250)
        var p = PROPORTIONS[x.parentElement.getAttribute('data-proportions-papier') || x.parentElement.getAttribute('data-proportions') || '1/2'] || [1, 1];
        var k = Array.prototype.indexOf.call(x.parentElement.querySelectorAll(':scope > .td-col'), x);
        w = (w - ECART_COL_MM) * p[k === 0 ? 0 : 1] / (p[0] + p[1]);
      } else if (x.parentElement && x.parentElement.matches('.td-colonnes, .td-grille-reponses')) {
        var n = parseInt(x.parentElement.getAttribute('data-colonnes'), 10) || (x.parentElement.matches('.td-colonnes') ? 2 : 3);
        w = (w - ECART_COL_MM * (n - 1)) / n;
      }
    });
    return w;
  }
  /* ── Une colonne à la largeur de son contenu, sur papier (T261) ──
     data-largeur-papier="contenu" sur l'un des deux div.td-col d'un côte à côte : sur papier, cette colonne prend la
     largeur de son plus large cadre (code, code à trous, code de départ, console, message d'erreur) ou dessin (un svg
     dont l'attribut width est un nombre de px, un cadre à dessiner à data-largeur en mm) ; l'autre colonne prend le
     reste. La largeur est CALCULÉE à partir du texte, avant le montage, par la même règle que verifier-td.py
     (largeur_contenu_mm) : le moteur (place des réponses), l'outil (longueur des lignes de code) et l'impression
     comptent la même largeur. Bornes : 30 mm au moins, et 50 mm au moins pour l'autre colonne (40 % de la place dans une colonne
     étroite : un côte à côte imbriqué). L'écran ne change pas
     (il garde data-proportions). Mesures (papier, 10 pt) : un caractère de code 2,117 mm ; le cadre d'un code 14,3 mm
     avec ses numéros de ligne, 7 mm sans ; d'une console 6 mm ; une case 12 mm au moins, plus 1,2 mm de marges ; les
     filets d'indentation. Vérifié sur les 131 pages de TD du dépôt (2/12) : la largeur calculée n'est jamais sous la
     largeur imprimée de plus de 0,3 mm, sauf d'un commentaire aligné (d'où TROU_COM_MM) ; +1 mm de jeu à l'arrondi. */
  var MM_CAR_CODE = 2.117, CADRE_NUM_MM = 14.3, CADRE_SANS_NUM_MM = 7.0, CADRE_CONSOLE_MM = 6.0;
  // data-trous-papier="reponse" (T268) : la case, sur papier, à la place de sa réponse modèle (comme verifier-td.py)
  function trouPapierMm(m) { return Math.max(12, Math.ceil(alternatives(m)[0].trim().length * 2.5 + 2)); }
  var TROU_MIN_MM = 12, TROU_MARGES_MM = 1.2, PX_MM = 25.4 / 96, COL_CONTENU_MIN_MM = 30, COL_AUTRE_MIN_MM = 50;
  var TROU_COM_MM = 2;      // un commentaire aligné dans un code à trous : 2 mm de jeu (l'alignement se calcule en CSS)
  function lignesDe(pre) { return (pre.tdSource !== undefined ? pre.tdSource : pre.textContent).replace(/^\n/, '').replace(/\s+$/, '').replace(/\t/g, '    ').split('\n'); }
  // la colonne d'un commentaire de fin de ligne (« # » hors d'une chaîne, précédé de 2 espaces au moins), ou -1
  function debutCommentaire(t) {
    var dans = null;
    for (var i = 0; i < t.length; i++) {
      var c = t[i];
      if (dans) { if (c === dans) dans = null; } else if (c === '"' || c === "'") dans = c;
      else if (c === '#') return /\S {2,}$/.test(t.slice(0, i)) ? i : -1;
    }
    return -1;
  }
  // largeur sur papier (mm) d'un cadre ou d'un dessin, 0 s'il n'en a pas de connue
  function largeurContenuMm(x) {
    var q = x.closest('.td-q'), type = q ? q.getAttribute('data-type') : '';
    if (x.matches('svg')) { var px = Number(x.getAttribute('width')); return px > 0 ? px * PX_MM : 0; }
    if (x.matches('.td-q[data-zone="cadre"][data-largeur]')) return parseFloat(x.getAttribute('data-largeur')) || 0;
    if (x.matches('pre.td-console, pre.td-sortie-exemple, pre.td-erreur')) {
      return Math.max.apply(null, lignesDe(x).map(function (l) { return l.length; })) * MM_CAR_CODE + CADRE_CONSOLE_MM;
    }
    if (!x.matches('pre.td-code, pre.td-depart')) return 0;
    var lignes = lignesDe(x), texte = langue(x) === 'texte' || x.getAttribute('data-numeros') === 'non';
    if (type === 'trous' && q.querySelector('pre.td-code') === x) {
      // un code à trous : le texte, plus chaque case (sa largeur en caractères, 12 mm au moins, et ses marges) ; un
      // commentaire de fin de ligne compté au plus loin (comme s'il était aligné sur la plus longue ligne qui en a un)
      var largeurDe = largeurTrous(lignes, reglageLargeurTrous(q)), avantCom = 0, com = 0;
      var papierRep = (q.closest('[data-trous-papier]') || { getAttribute: function () { return ''; } }).getAttribute('data-trous-papier') === 'reponse';
      var mesures = lignes.map(function (l) {
        var m = decouperTrous(l), mm = 0, k0 = -1;
        m.forEach(function (t, k) {
          if (k % 2) { mm += (papierRep ? trouPapierMm(t) : Math.max((largeurDe(t) + 1) * MM_CAR_CODE, TROU_MIN_MM)) + TROU_MARGES_MM; return; }
          var c = k0 < 0 ? debutCommentaire(t) : -1;
          if (c >= 0) { k0 = k; mm += c * MM_CAR_CODE; com = Math.max(com, (t.length - c) * MM_CAR_CODE); }
          else mm += (k0 < 0 ? t.length : 0) * MM_CAR_CODE;
        });
        mm += bordsMm(l);
        if (k0 >= 0) avantCom = Math.max(avantCom, mm);
        return k0 >= 0 ? 0 : mm;
      });
      return Math.max(Math.max.apply(null, mesures), avantCom ? avantCom + com + TROU_COM_MM : 0) + (texte ? CADRE_SANS_NUM_MM : CADRE_NUM_MM);
    }
    var sansNum = texte || lignes.length < 2;
    return Math.max.apply(null, lignes.map(function (l) { return l.length * MM_CAR_CODE + bordsMm(l); })) + (sansNum ? CADRE_SANS_NUM_MM : CADRE_NUM_MM);
  }
  // les filets d'indentation s'ajoutent à la largeur des caractères (BORDS_IND, en px, un par niveau)
  function bordsMm(l) { var n = Math.floor(decalage(l) / 4), b = 0; for (var j = 0; j < n; j++) b += BORDS_IND[j % 4]; return b * PX_MM; }
  // ce qui compte dans une colonne : ce qui s'imprime (ni correction, ni sortie attendue, ni écran seul, ni choix)
  var HORS_PAPIER = '.td-correction, .td-attendu, .td-options, [data-support="ecran"], .td-ecran-seul, [hidden], template, script, .td-aide';
  function candidatsPapier(col) {
    return Array.prototype.filter.call(col.querySelectorAll('pre.td-code, pre.td-depart, pre.td-console, pre.td-sortie-exemple, pre.td-erreur, svg, .td-q[data-zone="cadre"][data-largeur]'), function (x) {
      if (x.closest(HORS_PAPIER) || x.parentElement.closest('svg, pre')) return false;
      var q = x.closest('.td-q');
      return !(x.matches('pre.td-depart') && q && q.getAttribute('data-depart-papier') === 'non');
    });
  }
  function largeurColContenuMm(col) {
    return candidatsPapier(col).reduce(function (w, x) { return Math.max(w, largeurContenuMm(x)); }, 0);
  }
  Feuille.prototype.largeursContenu = function () {
    // le texte de chaque cadre avant le montage (numéros de ligne, cases) : la largeur se calcule sur la source
    this.r.querySelectorAll('pre').forEach(function (p) { p.tdSource = p.textContent; });
    this.r.querySelectorAll('.td-cote-a-cote').forEach(function (c) {
      var cols = c.querySelectorAll(':scope > .td-col');
      if (cols.length !== 2) return;
      var k = cols[0].getAttribute('data-largeur-papier') === 'contenu' ? 0 : cols[1].getAttribute('data-largeur-papier') === 'contenu' ? 1 : -1;
      if (k < 0) return;
      var w = largeurColContenuMm(cols[k]);
      if (!w) { if (window.console) console.warn('data-largeur-papier="contenu" : rien de largeur connue dans la colonne', cols[k]); return; }
      var place = largeurPapierMm(c) - ECART_COL_MM;
      // l'autre colonne garde 50 mm, ou 40 % de la place dans une colonne étroite (un côte à côte imbriqué)
      w = Math.min(Math.max(Math.ceil(w + 1), COL_CONTENU_MIN_MM), place - Math.min(COL_AUTRE_MIN_MM, 0.4 * place));
      c.tdLargeurs = k === 0 ? [w, place - w] : [place - w, w];
      c.classList.add('td-largeur-contenu');
      c.style.setProperty('--td-cols-papier', k === 0 ? w + 'mm minmax(0, 1fr)' : 'minmax(0, 1fr) ' + w + 'mm');
    });
  };
  // pour les essais (charte/tester-moteur.py) : la largeur calculée d'un cadre ou d'une colonne, en mm
  window.tdLargeurPapier = function (x) { return x.matches('.td-col') ? largeurColContenuMm(x) : largeurContenuMm(x); };
  // (et, pour une page entière lue par DOMParser : la largeur de chaque cadre ou dessin compté, dans l'ordre de la page)
  window.tdLargeursPapier = function (racine) { return candidatsPapier(racine).map(largeurContenuMm); };
  // dans une case étroite, un code de la consigne ne se coupe qu'à une espace, jamais au milieu d'une expression
  // (pokemons[1] / ["types"]) ; un mot de code de plus de 24 caractères peut encore se couper (sinon il déborderait)
  function insecables(cellule) {
    cellule.querySelectorAll('code').forEach(function (c) {
      if (c.children.length) return;
      var t = c.textContent;
      c.textContent = '';
      t.split(/(\s+)/).forEach(function (m) {
        if (!m) return;
        if (/^\s+$/.test(m) || m.length > 24) c.appendChild(document.createTextNode(m));
        else c.appendChild(el('span', { class: 'td-insecable', text: m }));
      });
    });
  }
  /* sur papier, « Écris le programme » avec une grille ou un schéma (le robot) : la figure à droite, le cadre à remplir
     à sa gauche, si le code de départ est étroit (48 caractères au plus) ; data-cote="non" l'empêche (T123d) */
  Feuille.prototype.codeACoteDeLaFigure = function () {
    this.questions.forEach(function (q) {
      if (q.type !== 'code' || q.s.getAttribute('data-cote') === 'non') return;
      var figs = q.s.querySelectorAll(':scope > svg, :scope > figure, :scope > .td-schema');
      if (figs.length !== 1 || q.s.querySelector(':scope > pre.td-code, :scope > .td-table')) return;
      var large = Math.max.apply(null, String(q.depart || '').split('\n').map(function (l) { return l.length; }));
      if (large <= 48) q.s.classList.add('td-code-figure');
    });
  };
  /* mise en page déclarée (T140) : le titre des encadrés (un mot réel, lu par les lecteurs d'écran), le premier bloc
     d'un côte à côte qui reste visible à l'écran large pendant qu'on répond à côté (s'il tient dans la fenêtre), et
     les erreurs d'écriture signalées dans la console (verifier-td.py les refuse) */
  var GENRES_ENCADRE = { retenir: 'À retenir', rappel: 'Rappel', methode: 'Méthode', attention: 'Attention', exemple: 'Exemple' };
  Feuille.prototype.miseEnPage = function () {
    var r = this.r;
    r.querySelectorAll('.td-encadre').forEach(function (e) {
      var g = e.getAttribute('data-genre') || 'rappel', mot = GENRES_ENCADRE[g] || GENRES_ENCADRE.rappel;
      if (!GENRES_ENCADRE[g]) e.setAttribute('data-genre', 'rappel');
      var t = e.querySelector(':scope > .td-encadre-titre');
      if (!t) { t = el('p', { class: 'td-encadre-titre', text: mot }); e.insertBefore(t, e.firstChild); }
      if (!t.id) t.id = nouvelId('encadre');
      e.setAttribute('role', 'note');
      e.setAttribute('aria-labelledby', t.id);
    });
    r.querySelectorAll('.td-cote-a-cote').forEach(function (c) {
      var cols = c.querySelectorAll(':scope > .td-col');
      if (cols.length !== 2 && window.console) console.warn('td-cote-a-cote : deux blocs div.td-col attendus, ' + cols.length + ' trouvé(s)', c);
      if (c.hasAttribute('data-proportions') && !PROPORTIONS[c.getAttribute('data-proportions')] && window.console) console.warn('data-proportions inconnu : ' + c.getAttribute('data-proportions'));
      if (c.hasAttribute('data-proportions-papier') && !PROPORTIONS[c.getAttribute('data-proportions-papier')] && window.console) console.warn('data-proportions-papier inconnu : ' + c.getAttribute('data-proportions-papier'));
    });
    var premiers = Array.prototype.map.call(r.querySelectorAll('.td-cote-a-cote:not([data-collant="non"]) > .td-col:first-child'), function (x) { return x; });
    if (!premiers.length) return;
    var barre = function () { var b = r.querySelector('.td-barre'); return b ? b.getBoundingClientRect().height : 0; };
    function regler() {
      var haut = Math.ceil(barre() + 12), fenetre = window.innerHeight;
      premiers.forEach(function (x) {
        x.classList.remove('td-collant');
        var voisin = x.nextElementSibling;
        // collant seulement à l'écran large (deux colonnes), s'il tient dans la fenêtre et si l'autre bloc est plus long
        if (window.innerWidth < 1000 || !voisin) return;
        if (x.getBoundingClientRect().height + haut + 12 <= fenetre && voisin.getBoundingClientRect().height > x.getBoundingClientRect().height) {
          x.classList.add('td-collant');
          x.parentElement.style.setProperty('--td-haut-collant', haut + 'px');
        }
      });
    }
    var minuterie = null;
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(regler);
    window.addEventListener('resize', function () { clearTimeout(minuterie); minuterie = setTimeout(regler, 150); });
  };
  /* bloc « Automatismes » (T177, C15) : div.td-automatismes autour de petites questions (courte, qcu, cases). À l'écran,
     des rangées compactes (numéro, consigne, case) et UN bouton « Vérifier » pour tout le bloc : il vérifie chaque
     question remplie ; chacune garde son état, son coup de pouce et sa correction (échelle d'aide). Sur papier, rien
     de propre au bloc : ses questions courtes forment le tableau « N° | Consigne | Réponse » habituel (à côté de la
     figure dans un côte à côte). Entrée dans une case : la question seule. */
  // un bloc d'automatismes qui porte sa figure (figure, svg ou .td-schema enfant direct) : le moteur le met côte à côte,
  // la figure à gauche (data-proportions du bloc, « 1/3 » par défaut) (T177) ; depuis T265, aussi dans une colonne d'un
  // côte à côte (un côte à côte imbriqué : ses proportions sont les siennes, plus celles de son parent, T261)
  // la partie « Pour aller plus loin » : son titre (le premier h2 de la section) porte le symbole des bonus et la mention, en mots
  Feuille.prototype.allerPlusLoin = function () {
    this.r.querySelectorAll('.td-aller-plus-loin').forEach(function (sec) {
      var h = sec.querySelector(':scope > h2');
      if (!h) { h = el('h2', { class: 'td-partie' }, ['Pour aller plus loin']); sec.insertBefore(h, sec.firstChild); }
      h.classList.add('td-titre-loin');
      // T268 : le symbole des bonus en tête du titre (avant : « ★ » par la feuille de style, l'étoile d'« À retenir »)
      if (!h.querySelector(':scope > .td-symbole-bonus')) { h.insertBefore(document.createTextNode(' '), h.firstChild); h.insertBefore(symboleBonus(), h.firstChild); }
      if (!sec.querySelector(':scope > .td-loin-note')) h.insertAdjacentElement('afterend', el('p', { class: 'td-loin-note', text: 'Pour aller plus loin, quand le reste de la feuille est fini : ces questions ne comptent pas pour valider la feuille.' }));
    });
  };
  /* La légende du symbole des bonus (T268) : le moteur l'écrit, aucune page n'écrit le symbole. Une page pose
     <span class="td-legende-bonus"></span> là où la légende doit être (dans « Dans la séance », par exemple) : le moteur
     y met « Question marquée [symbole] : en plus, pour aller plus loin. ». Un texte déjà écrit « Question marquée ★ »
     (les cinq feuilles des arbres, 7/12) est lu de même : son « ★ » devient le symbole (la légende reste vraie). */
  Feuille.prototype.legendesBonus = function () {
    // une feuille sans légende (ni span.td-legende-bonus, ni « Question marquée ★ ») : sur papier, « bonus » est écrit en
    // toutes lettres à côté du coffre (classe td-sans-legende-bonus ; aucune page ne porte alors un symbole inexpliqué)
    var legende = !!this.r.querySelector('.td-legende-bonus') || /Question marquée[ \u00a0]*\u2605/.test(this.r.textContent);
    this.r.classList.toggle('td-sans-legende-bonus', !legende);
    this.r.querySelectorAll('.td-legende-bonus').forEach(function (s) {
      if (s.querySelector('.td-symbole-bonus')) return;
      s.textContent = '';
      s.appendChild(document.createTextNode(LEGENDE_BONUS[0])); s.appendChild(symboleBonus('', true)); s.appendChild(document.createTextNode(LEGENDE_BONUS[1]));
    });
    var w = document.createTreeWalker(this.r, NodeFilter.SHOW_TEXT, { acceptNode: function (n) {
      return n.parentElement.closest('pre, code, svg, textarea, script, style') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
    } }), noeuds = [], motif = /(Question marquée[ \u00a0]*)\u2605/;
    while (w.nextNode()) if (motif.test(w.currentNode.nodeValue)) noeuds.push(w.currentNode);
    noeuds.forEach(function (n) {
      var m;
      while ((m = motif.exec(n.nodeValue))) {
        var apres = n.splitText(m.index + m[1].length);      // apres commence par « ★ »
        apres.nodeValue = apres.nodeValue.slice(1);
        n.nodeValue = n.nodeValue.replace(/[ \u00a0]*$/, String.fromCharCode(0xA0));
        n.parentNode.insertBefore(symboleBonus('', true), apres);
        n = apres;
      }
    });
    this.etoilesBonus();
  };
  /* T331 : un « ★ » écrit dans une page pour un bonus devient le symbole des bonus (décision du 7/12 : ★ ne marque plus
     que « À retenir »), à l'écran comme sur papier. Le moteur ne convertit que ce qu'il reconnaît sûrement :
       1. « N bonus ★ » (l'en-tête « 9 questions et 1 bonus ★ ») et « ★ bonus » ;
       2. un ★ dans une question bonus (data-bonus) ou dans la partie « Pour aller plus loin » (.td-aller-plus-loin).
     Jamais dans un encadré « À retenir » (son ★ est posé par la feuille de style), ni dans le code ou un dessin. Un ★
     ailleurs reste tel quel : charte/tester-moteur.py --etoiles le relève, page par page, pour l'Atelier.
     Et un titre « Pour aller plus loin » écrit hors d'une section .td-aller-plus-loin porte aussi le symbole. Une page
     neuve écrit <span class="td-marque-bonus"></span> là où le symbole doit être (l'en-tête « 1 bonus »). */
  Feuille.prototype.etoilesBonus = function () {
    var ETOILE = String.fromCharCode(0x2605);
    var w = document.createTreeWalker(this.r, NodeFilter.SHOW_TEXT, { acceptNode: function (n) {
      return n.parentElement.closest('pre, code, kbd, samp, svg, textarea, script, style, .td-code, .td-encadre[data-genre="retenir"]') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
    } }), noeuds = [];
    while (w.nextNode()) if (w.currentNode.nodeValue.indexOf(ETOILE) >= 0) noeuds.push(w.currentNode);
    noeuds.forEach(function (n) {
      var contexte = !!n.parentElement.closest('.td-q[data-bonus], .td-aller-plus-loin');
      var v = n.nodeValue, i, morceaux = [], debut = 0;
      for (i = 0; i < v.length; i++) {
        if (v.charAt(i) !== ETOILE) continue;
        var avant = v.slice(0, i), apres = v.slice(i + 1);
        if (contexte || /bonus[ \u00a0]*$/.test(avant) || /^[ \u00a0]*bonus/.test(apres)) { morceaux.push([debut, i]); debut = i + 1; }
      }
      if (!morceaux.length) return;
      var parent = n.parentNode, frag = document.createDocumentFragment();
      morceaux.forEach(function (m) {
        frag.appendChild(document.createTextNode(v.slice(m[0], m[1]).replace(/ $/, String.fromCharCode(0xA0))));
        frag.appendChild(symboleBonus('', true));
      });
      frag.appendChild(document.createTextNode(v.slice(debut)));
      parent.replaceChild(frag, n);
    });
    // une page neuve n'écrit pas le symbole : <span class="td-marque-bonus"></span> (« 9 questions et 1 bonus [coffre] »)
    this.r.querySelectorAll('span.td-marque-bonus').forEach(function (m) {
      if (!m.querySelector('.td-symbole-bonus')) { m.textContent = ''; m.appendChild(symboleBonus('', true)); }
    });
    this.r.querySelectorAll('h2.td-partie').forEach(function (h) {
      if (h.closest('.td-aller-plus-loin') || h.querySelector('.td-symbole-bonus')) return;
      if (h.textContent.replace(/\s+/g, ' ').trim() !== 'Pour aller plus loin') return;
      h.classList.add('td-titre-loin');
      h.insertBefore(document.createTextNode(' '), h.firstChild); h.insertBefore(symboleBonus(), h.firstChild);
    });
  };
  Feuille.prototype.automatismesFigure = function () {
    this.r.querySelectorAll('.td-automatismes').forEach(function (bloc) {
      var figs = Array.prototype.filter.call(bloc.children, function (c) { return c.matches('figure, svg, .td-schema'); });
      if (!figs.length) return;
      var cote = el('div', { class: 'td-cote-a-cote', 'data-proportions': bloc.getAttribute('data-proportions') || '1/3' });
      if (bloc.hasAttribute('data-coupable')) cote.setAttribute('data-coupable', '');
      if (bloc.hasAttribute('data-equilibre')) cote.setAttribute('data-equilibre', '');   // T250 : colonnes de même hauteur
      if (bloc.hasAttribute('data-proportions-papier')) cote.setAttribute('data-proportions-papier', bloc.getAttribute('data-proportions-papier'));
      var c1 = el('div', { class: 'td-col' }), c2 = el('div', { class: 'td-col' });
      bloc.parentNode.insertBefore(cote, bloc);
      figs.forEach(function (x) { c1.appendChild(x); });
      cote.appendChild(c1); cote.appendChild(c2); c2.appendChild(bloc);
    });
  };
  Feuille.prototype.automatismes = function () {
    var f = this;
    this.r.querySelectorAll('.td-automatismes').forEach(function (bloc) {
      var qs = f.questions.filter(function (q) { return q.s.closest('.td-automatismes') === bloc && q.support !== 'papier' && q.bVerifier; });
      if (!qs.length) return;
      bloc.classList.add('td-auto-pret');
      qs.forEach(function (q) { q.s.classList.add('td-auto-q'); });
      var etat = el('p', { class: 'td-auto-etat', role: 'status', 'aria-live': 'polite' });
      var bouton = el('button', { type: 'button', class: 'td-bouton td-principal', text: 'Vérifier ' + (qs.length > 1 ? 'les ' + qs.length + ' réponses' : 'la réponse') });
      bouton.addEventListener('click', function () {
        var faites = 0, justes = 0;
        qs.forEach(function (q) {
          var rempli = q.champ ? !!q.champ.value.trim() : q.options ? q.options.some(function (o) { return o.input.checked; }) : true;
          if (!rempli) { if (!q.juste) q.dire('', ''); return; }
          faites++; q.verifier(); if (q.juste) justes++;
        });
        var reste = qs.length - faites;
        etat.textContent = !faites ? 'Réponds d\'abord, puis vérifie.' :
          justes === faites && !reste ? 'Tout est juste.' :
          (justes === faites ? 'Juste pour l\'instant. ' : 'Reprends celles marquées « à reprendre ». ') + (reste ? (reste > 1 ? reste + ' questions ne sont pas encore remplies.' : 'Une question n\'est pas encore remplie.') : '');
      });
      bloc.appendChild(el('div', { class: 'td-auto-actions td-ecran-seul' }, [bouton, etat]));
    });
  };
  // tableau à remplir (T123c) : data-case-largeur (mm) et data-case-hauteur (lignes d'écriture) sur <table>,
  // data-case-largeur sur un <th> pour sa colonne ; les cellules vides deviennent des cases à remplir
  Feuille.prototype.tableauxARemplir = function () {
    this.r.querySelectorAll('table[data-case-largeur], table[data-case-hauteur], table[data-pleine-largeur]').forEach(function (t) {
      var l = parseFloat(t.getAttribute('data-case-largeur')), h = parseFloat(t.getAttribute('data-case-hauteur'));
      if (l > 0) t.style.setProperty('--td-case-l', l + 'mm');
      if (h > 0) t.style.setProperty('--td-case-h', String(h));
      t.classList.add('td-a-remplir');
      t.querySelectorAll('td').forEach(function (c) { if (!c.textContent.trim() && !c.children.length) c.classList.add('td-vide'); });
      t.querySelectorAll('th[data-case-largeur]').forEach(function (c) {
        var x = parseFloat(c.getAttribute('data-case-largeur'));
        if (x > 0) { c.style.width = x + 'mm'; c.style.minWidth = x + 'mm'; }
      });
    });
  };
  // data-auteurs sur <main> : tous les noms dans le pied de chaque page imprimée (décision du 21/11)
  var AUTEUR_DEFAUT = 'Babash - NSI Tani Malandi';
  Feuille.prototype.auteurs = function () {
    var a = this.r.getAttribute('data-auteurs'), noms = (a || AUTEUR_DEFAUT).replace(/\s+/g, ' ').trim();
    // le pied de la page (dans le flux) redit les mêmes noms : sur papier, il est réduit à son trait (T123c)
    var pied = this.r.querySelector('.td-pied');
    if (pied) {
      var tete = (pied.textContent || '').replace(/\s+/g, ' ').trim().split(' · ')[0];
      var memes = function (x) { return x.replace(/\s*(;|,| et )\s*/g, '|').toLowerCase(); };     // « ; » ou « et » : mêmes noms
      if (memes(tete) === memes(noms)) pied.classList.add('td-pied-redondant');
      // sur papier, une ligne en fin de feuille : « Code source sur GitHub : » et l'adresse lisible (T123c)
      var lien = Array.prototype.filter.call(pied.querySelectorAll('a[href*="github.com"]'), function (a) { return /code source/i.test(a.textContent); })[0];
      if (lien && !pied.querySelector('.td-source-papier')) {
        var adresse = lien.getAttribute('href').replace(/^https?:\/\//, '').replace(/\/$/, '');
        // T368 (enseignant, 15/12 : « Rétablir les liens ») : l'adresse écrite est aussi un vrai lien, cliquable dans le
        // PDF ; même rendu qu'avant sur papier (le texte ne change pas). L'adresse visée est l'adresse complète du pied.
        pied.insertBefore(el('p', { class: 'td-source-papier td-papier-seul', 'aria-hidden': 'true' }, [el('span', { text: 'Code source sur GitHub : ' }), el('a', { class: 'td-adresse', href: lien.href, tabindex: '-1', text: adresse })]), pied.querySelector('.td-margouillat'));
        lien.classList.add('td-lien-source');
      }
    }
    if (!a || document.getElementById('td-pied-auteurs')) return;
    var txt = noms.replace(/\\/g, '\\\\').replace(/"/g, '\\"');
    var st = document.createElement('style');
    st.id = 'td-pied-auteurs';
    // un pied long tient sur une ligne : police du texte (plus étroite que la police du code), séparateurs simples (T123c).
    // T393 : dès 37 caractères de noms (46 avant) : en police du code, deux noms (44 caractères) menaient le pied à
    // 4,5 mm des bords de la feuille, dans la marge que beaucoup d'imprimantes n'impriment pas ; 36 caractères laissent
    // 10 mm de chaque côté (2,117 mm par caractère, 52 caractères en plus des noms).
    var long = noms.length > 36;
    var sep = long ? ' · ' : '  ·  ';
    st.textContent = '@page { @bottom-center { content: "' + txt + sep + 'CC BY-SA 4.0' + sep + 'conçu avec l\'aide de l\'IA' + sep + '" counter(page) " / " counter(pages);' +
      (long ? ' font-family: "Atkinson Hyperlegible", "TD Symboles", sans-serif;' : '') + ' } }';
    document.head.appendChild(st);
  };
  Feuille.prototype.monterBarre = function () {
    var f = this;
    var requises = this.questions.filter(function (q) { return q.compte && !q.bonus; }).length;
    this.jauge = el('div', { class: 'td-jauge', role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': String(requises), 'aria-label': 'Avancement de la feuille' }, [el('span', { class: 'td-jauge-plein' })]);
    this.texteJauge = el('p', { class: 'td-jauge-texte' });
    this.validee = el('p', { class: 'td-validee', role: 'status', 'aria-live': 'polite' });
    this.expire = el('p', { class: 'td-expire' });
    var confirmer = el('span', { class: 'td-confirmer', hidden: true }, [
      el('span', { text: 'Effacer tes réponses à cette feuille, sur cet appareil ? ' }),
      el('button', { type: 'button', class: 'td-bouton td-petit', text: 'Oui, effacer', onclick: function () { f.effacer(); } }),
      el('button', { type: 'button', class: 'td-bouton td-petit', text: 'Annuler', onclick: function () { confirmer.hidden = true; bEff.hidden = false; bEff.focus(); } })
    ]);
    var bEff = el('button', { type: 'button', class: 'td-bouton td-petit', text: 'Effacer mes réponses', onclick: function () { bEff.hidden = true; confirmer.hidden = false; confirmer.querySelector('button').focus(); } });
    var bTheme = el('button', { type: 'button', class: 'td-bouton td-petit td-theme', onclick: function () { f.basculerTheme(bTheme); } });
    this.majTheme(bTheme);
    var bImp = el('button', { type: 'button', class: 'td-bouton td-petit', text: 'Imprimer la feuille', onclick: function () { window.print(); } });   // beforeprint vide la feuille
    // la barre collée en haut ne garde que la jauge (une ligne) ; les outils restent dans la page
    var barre = el('div', { class: 'td-barre', role: 'region', 'aria-label': 'Avancement' }, [
      el('div', { class: 'td-barre-jauge' }, [this.texteJauge, this.jauge])
    ]);
    // data-papier="non" sur <main> : une feuille faite sur machine seule (TP sans papier, décision du 1/12) n'offre pas
    // « Imprimer la feuille » (T207). Ctrl+P reste possible : la feuille vierge s'imprime comme avant.
    var sansPapier = this.r.getAttribute('data-papier') === 'non';
    var outils = el('div', { class: 'td-barre-outils' }, [bTheme, sansPapier ? null : bImp, bEff, confirmer]);
    var entete = this.r.querySelector('.td-entete');
    var apres = entete ? entete.nextSibling : this.r.firstChild;
    this.r.insertBefore(outils, apres); this.r.insertBefore(barre, outils);
    this.barre = barre;
    this.garderFocusVisible();
    var fin = el('div', { class: 'td-fin' }, [this.validee, el('p', { class: 'td-vie-privee', text: 'Rien n\'est envoyé : tout se corrige sur cet appareil. Tes réponses servent 24 heures, sur cet appareil seulement. Ensuite, elles sont effacées : à cette heure-là si la page est encore ouverte, sinon à la prochaine ouverture d\'un TD en ligne sur cet appareil.' }), this.expire]);
    espacesSignes(fin);   // T331 : « envoyé : », « effacées : » (le texte est posé après espacesInsecables)
    var pied = this.r.querySelector('.td-pied');
    this.r.insertBefore(fin, pied || null);
  };
  Feuille.prototype.maj = function (annoncer) {
    var req = this.questions.filter(function (q) { return q.compte && !q.bonus; });
    var faites = req.filter(function (q) { return q.juste; }).length;
    var bonus = this.questions.filter(function (q) { return q.compte && q.bonus; });
    var bf = bonus.filter(function (q) { return q.juste; }).length;
    var pc = req.length ? Math.round(100 * faites / req.length) : 100;
    this.jauge.firstChild.style.width = pc + '%';
    this.jauge.setAttribute('aria-valuenow', String(faites));
    var txt = faites + ' question' + (faites > 1 ? 's' : '') + ' réussie' + (faites > 1 ? 's' : '') + ' sur ' + req.length;
    // « 18 sur 18, et 3 sur 9 pour aller plus loin » quand la feuille a une partie « Pour aller plus loin » (T177)
    var loin = bonus.some(function (q) { return q.loin; });
    if (bonus.length) txt += loin ? ', et ' + bf + ' sur ' + bonus.length + ' pour aller plus loin' : ' · bonus' + INSECABLE + ': ' + bf + ' sur ' + bonus.length;
    this.texteJauge.textContent = 'Avancement' + INSECABLE + ': ' + faites + ' sur ' + req.length + (bonus.length ? (loin ? ', et ' + bf + ' sur ' + bonus.length + ' pour aller plus loin' : ' · bonus ' + bf + ' sur ' + bonus.length) : '');
    // une feuille sans question corrigée en ligne (réponses rédigées, papier) n'est jamais « validée » d'office (T123c)
    if (!req.length) {
      txt = 'Aucune question corrigée en ligne sur cette feuille' + (bonus.length ? ' · bonus' + INSECABLE + ': ' + bf + ' sur ' + bonus.length : '');
      this.texteJauge.textContent = txt;
      this.jauge.firstChild.style.width = '0%';
    }
    this.texteJauge.title = txt;
    this.jauge.setAttribute('aria-valuetext', txt);
    var toutes = req.length > 0 && faites === req.length;
    this.r.classList.toggle('td-feuille-validee', toutes);
    this.validee.textContent = toutes ? '✓ Feuille validée : tu as réussi toutes les questions. Tu peux être fier·e de ce que tu as appris !' : '';
    if (toutes && !this.memoire.validee) {
      this.memoire.validee = true; if (this.memoire.cree) this.sauver();
      if (annoncer) {
        // point d'accroche pour le compte commun : l'identifiant de la feuille, jamais les réponses
        document.dispatchEvent(new CustomEvent('td:feuille-validee', { detail: { feuille: this.id, version: this.version } }));
      }
    } else if (!toutes && this.memoire.validee) { this.memoire.validee = false; this.sauver(); }
    this.majExpiration();
  };
  Feuille.prototype.majExpiration = function () {
    if (!this.expire) return;
    if (!this.memoire.cree) { this.expire.textContent = ''; return; }
    var d = new Date(this.memoire.cree + DUREE);
    this.expire.textContent = 'Gardées jusqu\'au ' + d.toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' }) + ' à ' + d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) + ' ; ensuite, elles sont effacées (aussitôt si la page est ouverte, sinon à la prochaine ouverture d\'un TD en ligne).';
    this.programmerEffacement();
  };
  // impression : la feuille vierge. Les réponses sont vraiment retirées de la page
  // (elles ne sont pas dans le PDF), puis remises après l'impression, sans toucher au stockage.
  /* LE CORRIGÉ IMPRIMÉ (T177, à la demande de l'Atelier T168) : window.tdCorrige() remplit la feuille avec les réponses
     attendues et montre chaque correction ; imprimer-td.py --corrige en fait le PDF. Écran : rien ne change tant
     qu'on ne l'appelle pas. Les réponses : courte (première réponse permise), choix (bonnes options cochées et
     marquées ✓), trous (première réponse de chaque case), sortie (la sortie attendue), « trouve l'erreur » (la ligne
     et sa correction), tableaux de questions courtes (la réponse et son explication dans la case) ; la correction
     sous chaque question (celle de la jumelle d'écran pour une question papier qui n'en a pas). */
  Feuille.prototype.corrige = function () {
    var f = this;
    document.documentElement.classList.add('td-mode-corrige');
    var texteDe = function (c) { if (!c) return ''; var d = c.cloneNode(true); d.querySelectorAll('.td-corr-titre').forEach(function (t) { t.remove(); }); return d.textContent.replace(/\s+/g, ' ').trim(); };
    this.questions.forEach(function (q) {
      if (q.support === 'ecran') return;
      var t = q.type, s = q.s;
      try {
        if (t === 'courte' && q.champ) q.champ.value = alternatives(s.getAttribute('data-reponse'))[0];
        if ((t === 'qcu' || t === 'cases') && q.options) q.options.forEach(function (o) { o.input.checked = o.juste; o.input.parentNode.classList.toggle('td-opt-juste', o.juste); });
        if (t === 'trous' && q.trous) q.trous.forEach(function (x) { x.input.value = x.rep[0]; });
        if (t === 'sortie' && q.champ) q.champ.value = q.attendu;
        if (t === 'erreur') {
          (q.radios || []).forEach(function (r) { r.checked = +r.value === q.ligneJuste; });
          if (q.champ && q.repLigne) q.champ.value = alternatives(q.repLigne)[0].replace(/\s+$/, '');      // le retrait compte (Gardien T181, B3)
          var lg = s.querySelector('.td-choix-lignes legend'); if (lg) lg.setAttribute('data-ligne', String(q.ligneJuste));
        }
        var c = q.correction;
        if (!c) {
          // une question papier sans correction : celle de sa jumelle d'écran (la question écran qui la précède)
          var p = s.previousElementSibling;
          while (p && !p.matches('.td-q[data-support="ecran"]')) { if (p.matches('.td-q')) { p = null; break; } p = p.previousElementSibling; }
          var cp = p && p.querySelector('.td-correction');
          if (cp) { c = cp.cloneNode(true); c.removeAttribute('id'); s.appendChild(c); q.correction = c; }
        }
        if (c) { c.hidden = false; c.classList.add('td-corr-imprimee'); }
      } catch (e) { if (window.console) console.error('corrigé ' + q.id, e); }
    });
    // les tableaux « N° | Consigne | Réponse » : la réponse et son explication dans la case
    this.r.querySelectorAll('.td-groupe-boite').forEach(function (b) {
      var membres = [], n = b.nextElementSibling;
      while (n) { if (n.matches('.td-q.td-groupe-membre')) membres.push(n); else if (!n.matches('.td-q[data-support="ecran"], script, template')) break; n = n.nextElementSibling; }
      var parNum = {};
      membres.forEach(function (m) {
        var q = f.questions.filter(function (x) { return x.s === m; })[0]; if (!q) return;
        var v = q.type === 'courte' ? alternatives(m.getAttribute('data-reponse'))[0] : '';
        parNum[String(q.numPapier)] = { v: v, e: texteDe(q.correction) };
      });
      b.querySelectorAll('tbody tr').forEach(function (tr) {
        var cells = tr.children;
        for (var i = 0; i + 2 < cells.length; i += 3) {
          var r = parNum[cells[i].textContent.replace(/\D/g, '')];
          if (!r) continue;
          cells[i + 2].appendChild(el('span', { class: 'td-corr-case' }, [r.v ? el('b', { text: r.v }) : null, r.e && r.e !== r.v ? el('span', { class: 'td-corr-explication', text: r.e }) : null]));
        }
      });
    });
    return this.questions.length;
  };
  /* LE CORRIGÉ COMPACT (T177, demande de l'Atelier T168 : C14 vaut aussi pour un corrigé). window.tdCorrige({ compact:
     true }) remplace, pour l'impression, le corps de chaque feuille par une liste serrée : pour chaque question
     imprimée, son numéro papier, la réponse attendue (en gras, en code si c'est du code) et l'explication de sa
     correction, sur deux colonnes ; un code ou une sortie trop larges pour une colonne prennent toute la largeur. Les
     figures, l'« À retenir » et les consignes ne sont pas recopiés : le corrigé se lit avec la feuille à côté. */
  function texteCorr(c) { if (!c) return null; var d = c.cloneNode(true); d.removeAttribute('id'); d.hidden = false; d.classList.remove('td-corr-imprimee');
    d.querySelectorAll('.td-corr-titre').forEach(function (t) { t.remove(); }); d.className = 'td-cc-expl'; return d; }
  Feuille.prototype.reponseDe = function (q) {
    var t = q.type, s = q.s;
    if (t === 'courte') return { texte: alternatives(s.getAttribute('data-reponse'))[0], code: /code|commande/.test(q.mode || '') };
    if ((t === 'qcu' || t === 'cases') && q.options) return { texte: q.options.filter(function (o) { return o.juste; }).map(function (o) { return o.input.parentNode.querySelector('label').textContent.replace(/\s+/g, ' ').trim(); }).join(' ; ') };
    if (t === 'trous' && q.trous) return { texte: q.trous.map(function (x) { return x.rep[0]; }).join('  ·  '), code: true };
    if (t === 'sortie') return { bloc: q.attendu };
    if (t === 'erreur') return { texte: 'ligne ' + q.ligneJuste, bloc: q.repLigne ? alternatives(q.repLigne)[0].replace(/\s+$/, '') : null };
    if (t === 'ordre' && q.lignesJustes) return { bloc: q.lignesJustes.join('\n') };
    return null;
  };
  Feuille.prototype.corrigeCompact = function () {
    var f = this, liste = el('div', { class: 'td-corrige-compact' });
    this.questions.forEach(function (q) {
      if (q.support === 'ecran' || q.numPapier === null || q.numPapier === undefined) return;
      var rep = f.reponseDe(q), corr = q.correction;
      // une question papier sans réponse ni correction : celles de sa jumelle d'écran
      if (!rep || !corr) {
        var p = q.s.previousElementSibling;
        while (p && !p.matches('.td-q[data-support="ecran"]')) { if (p.matches('.td-q')) { p = null; break; } p = p.previousElementSibling; }
        var jumelle = p && f.questions.filter(function (x) { return x.s === p; })[0];
        if (jumelle) { rep = rep || f.reponseDe(jumelle); corr = corr || jumelle.correction; }
      }
      var tete = el('p', { class: 'td-cc-tete' }, [el('span', { class: 'td-cc-n', text: String(q.numPapier) }), q.bonus ? el('span', { class: 'td-cc-bonus' }, [symboleBonus()]) : null]);
      if (rep && rep.texte) tete.appendChild(el(rep.code ? 'code' : 'b', { class: 'td-cc-rep', text: rep.texte }));
      var item = el('div', { class: 'td-cc-q' }, [tete]);
      var large = false;
      if (rep && rep.bloc) {
        item.appendChild(el('pre', { class: 'td-cc-bloc', text: rep.bloc }));
        large = rep.bloc.split('\n').some(function (l) { return l.length > 38; });
      }
      var e = texteCorr(corr);
      if (e) {
        item.appendChild(e);
        if (Array.prototype.some.call(e.querySelectorAll('pre'), function (pr) { return (pr.getAttribute('data-source') || pr.textContent).split('\n').some(function (l) { return l.length > 38; }); }) || e.querySelector('table')) large = true;
        // une figure plus large qu'une colonne (environ 88 mm, 330 px) prend toute la largeur ; une petite reste dans sa colonne
        Array.prototype.forEach.call(e.querySelectorAll('svg'), function (g) { var vb = (g.getAttribute('viewBox') || '').split(/[\s,]+/); if ((parseFloat(g.getAttribute('width')) || parseFloat(vb[2]) || 0) > 330) large = true; });
      }
      if (large) item.classList.add('td-cc-large');
      liste.appendChild(item);
    });
    var titre = el('h2', { class: 'td-partie td-cc-titre', text: 'Corrigé' });
    var pied = this.r.querySelector(':scope > .td-pied');
    this.r.insertBefore(titre, pied || null);
    this.r.insertBefore(liste, pied || null);
    this.r.classList.add('td-compact');
  };
  Feuille.prototype.viderPourImpression = function () {
    if (this.sauvegarde || document.documentElement.classList.contains('td-mode-corrige')) return;
    var s = this.sauvegarde = { champs: [], editeurs: [] };
    this.r.querySelectorAll('input, textarea').forEach(function (c) {
      if (c.classList.contains('td-ed-texte')) return;
      s.champs.push([c, c.value, c.checked]);
      if (c.type === 'radio' || c.type === 'checkbox') c.checked = false; else c.value = '';
    });
    this.questions.forEach(function (q) { if (q.ed) { s.editeurs.push([q.ed, q.ed.valeur()]); q.ed.valeur(''); } });
    // un état qui n'est pas un champ : l'ordre des lignes reprend l'ordre mélangé de départ
    s.ordres = [];
    this.questions.forEach(function (q) {
      if (q.ordreDepart) { s.ordres.push([q, q.ordre]); q.ordre = q.ordreDepart.slice(); q.dessinerOrdre(); }
    });
  };
  Feuille.prototype.restaurerApresImpression = function () {
    var s = this.sauvegarde; if (!s) return;
    s.champs.forEach(function (x) { if (x[0].type === 'radio' || x[0].type === 'checkbox') x[0].checked = x[2]; else x[0].value = x[1]; });
    s.editeurs.forEach(function (x) { x[0].valeur(x[1]); });
    s.ordres.forEach(function (x) { x[0].ordre = x[1]; x[0].dessinerOrdre(); });
    this.sauvegarde = null;
  };
  // échéance atteinte, page ouverte : on efface vraiment (et on recharge la feuille vide)
  Feuille.prototype.programmerEffacement = function () {
    var f = this;
    clearTimeout(this.minuteur);
    if (!this.memoire.cree) return;
    var reste = this.memoire.cree + DUREE - Date.now();
    this.minuteur = setTimeout(function () { f.echeance(); }, Math.max(0, Math.min(reste, 2147483000)));
    if (!this.surVisible) {
      this.surVisible = function () { if (!document.hidden) f.echeance(); };
      document.addEventListener('visibilitychange', this.surVisible);    // minuteurs ralentis en arrière-plan
      setInterval(function () { f.echeance(); }, 60000);                // et après une mise en veille : l'heure est vérifiée chaque minute
    }
  };
  Feuille.prototype.echeance = function () {
    if (!this.memoire.cree) return;
    if (Date.now() - this.memoire.cree < DUREE) { this.programmerEffacement(); return; }
    stock.effacer(this.cle);
    location.reload();
  };
  // la barre collée en haut ne doit jamais cacher l'élément qui a le focus (WCAG 2.4.11)
  Feuille.prototype.garderFocusVisible = function () {
    var barre = this.barre, html = document.documentElement;
    function hauteur() { return barre.getBoundingClientRect().height; }
    function regler() { html.style.scrollPaddingTop = Math.ceil(hauteur() + 8) + 'px'; }
    regler();
    if (window.ResizeObserver) new ResizeObserver(regler).observe(barre); else window.addEventListener('resize', regler);
    document.addEventListener('focusin', function (e) {
      var t = e.target; if (!t || barre.contains(t) || !t.getBoundingClientRect) return;
      var r = t.getBoundingClientRect(), bas = barre.getBoundingClientRect().bottom;
      if (getComputedStyle(barre).position === 'sticky' && r.top < bas + 4 && r.bottom > 0) window.scrollBy(0, r.top - bas - 8);
    });
  };
  Feuille.prototype.effacer = function () {
    stock.effacer(this.cle);
    location.reload();
  };
  Feuille.prototype.majTheme = function (b) {
    var t = document.documentElement.getAttribute('data-theme');
    var obscur = t ? t === 'dark' : !!(window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches);
    b.textContent = 'Affichage obscur';            // libellé fixe ; l'état est dans aria-pressed (WCAG 2.5.3)
    b.setAttribute('aria-pressed', String(obscur));
  };
  Feuille.prototype.basculerTheme = function (b) {
    var obscur = b.getAttribute('aria-pressed') === 'true';
    var m = obscur ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', m);
    try { localStorage.setItem('theme', m); } catch (e) { }     // même réglage que le site
    this.majTheme(b);
  };

  /* ── Démarrage ─────────────────────────────── */

  function appliquerTheme() {
    try {
      var t = localStorage.getItem('theme');
      if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
    } catch (e) { }
  }
  appliquerTheme();
  function demarrer() {
    stock.purger();
    var feuilles = [];
    document.querySelectorAll('[data-td]').forEach(function (r) { var f = new Feuille(r); f.monter(); r.tdFeuille = f; feuilles.push(f); });
    window.addEventListener('beforeprint', function () { feuilles.forEach(function (f) { f.viderPourImpression(); }); });
    window.addEventListener('afterprint', function () { feuilles.forEach(function (f) { f.restaurerApresImpression(); }); });
    window.tdCorrige = function (opts) {
      var n = feuilles.reduce(function (n, f) { return n + f.corrige(); }, 0);
      if (opts && opts.compact) { document.documentElement.classList.add('td-mode-compact'); feuilles.forEach(function (f) { f.corrigeCompact(); }); }
      return n;
    };
  }
  window.TDenLigne = { version: VERSION, colorer: colorer, expliquerErreur: expliquerErreur, egal: egal, normSortie: normSortie, decouperTrous: decouperTrous };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', demarrer); else demarrer();
})();
