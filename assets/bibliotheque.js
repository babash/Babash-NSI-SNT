/* ═══════════════════════════════════════════════════════════════
   La bibliothèque : toutes les ressources visibles de l'extérieur,
   avec une recherche par mots-clés et par notions, des filtres sur
   tous les classements, deux vues (liste, cartes) et la fiche
   complète de chaque ressource (?r=identifiant).

   Données : donnees/bibliotheque.json, construit à chaque
   publication à partir des fiches (scripts/construire_bibliotheque.py),
   et donnees/bibliotheque-textes.json (texte des documents hébergés),
   chargé à la première recherche.
   L'adresse garde la recherche, les filtres, le tri et la vue :
   elle se partage telle quelle.
   ═══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var R = window.Recherche;
  var O = null;               // les outils de site.js (el, barreHaut, piedDePage…)
  var bib = null;             // bibliotheque.json
  var refs = null;            // les référentiels, par identifiant
  var index = null;           // l'index de recherche
  var fiches = [], parId = {};
  var derive = {};            // id → valeurs de chaque filtre (calculées une fois)
  var textes = { etat: 'absent' };
  var PAR_PAGE = 30;
  var NC = null;            // T171 : les notions clés (assets/notions-cles.js), si la page les a
  var repliOuvert = false;    // T325 : la rangée repliée pendant une recherche, ouverte par l'utilisateur·rice
  var listeMontree = '';      // T171 : la liste de notions clés montrée en tête (terminale, premiere, seconde)

  /* T192 : « sans » garde les valeurs exclues de chaque filtre (un « − » à côté de la case : « sans les évaluations ») ;
     T325 : nivLu, le niveau lu dans la recherche (« arbres terminale ») */
  var etat = { q: '', filtres: {}, sans: {}, tri: '', vue: 'liste', r: '', nombre: PAR_PAGE, nivLu: [] };
  var ui = {};                // éléments de la page
  var ouverts = {};           // branches dépliées des filtres en arbre
  var minuterie = null;

  /* ── Outils ─────────────────────────────────────────────────── */

  function el(tag, attrs, enfants) { return O.el(tag, attrs, enfants); }

  function libelle(liste, id) {
    var v = refs.valeurs[liste] && refs.valeurs[liste][id];
    return v ? v.libelle : id;
  }

  function court(liste, id) {
    var v = refs.valeurs[liste] && refs.valeurs[liste][id];
    return v ? (v.court || v.libelle) : id;
  }

  function unique(t) {
    return t.filter(function (x, i) { return x != null && t.indexOf(x) === i; });
  }

  /* Un texte avec ses mots trouvés surlignés (<mark>), sans jamais passer par du HTML */
  function surligne(texte, trouves) {
    if (!trouves || !trouves.length) return document.createTextNode(texte || '');
    var f = document.createDocumentFragment();
    R.surligner(texte, trouves).forEach(function (m) {
      f.appendChild(m.marque ? el('mark', null, m.texte) : document.createTextNode(m.texte));
    });
    return f;
  }

  /* Un texte long de fiche : `code`, **gras** et retours à la ligne, plus le surlignage */
  function texteRiche(texte, trouves) {
    var f = document.createDocumentFragment();
    String(texte || '').split('\n').forEach(function (ligne, i) {
      if (i) f.appendChild(el('br'));
      ligne.split(/(`[^`]+`|\*\*[^*]+\*\*)/).forEach(function (m) {
        if (!m) return;
        if (/^`[^`]+`$/.test(m)) f.appendChild(el('code', null, m.slice(1, -1)));
        else if (/^\*\*[^*]+\*\*$/.test(m)) { var s = el('strong'); s.appendChild(surligne(m.slice(2, -2), trouves)); f.appendChild(s); }
        else f.appendChild(surligne(m, trouves));
      });
    });
    return f;
  }

  function urlFichier(chemin) {
    return O.racine + chemin;
  }

  /* L'adresse d'un document : un fichier du site ou un lien externe */
  function infoDocument(d) {
    return O.analyser(d.url || urlFichier(d.fichier), O.racine);
  }

  /* ── Les durées ─────────────────────────────────────────────── */

  var DUREES = [
    { id: 'courte', libelle: '30 min ou moins', min: 0, max: 30 },
    { id: 'seance', libelle: 'De 30 min à 1 h', min: 31, max: 60 },
    { id: 'longue', libelle: 'De 1 h à 2 h', min: 61, max: 120 },
    { id: 'plusieurs', libelle: 'Plus de 2 h', min: 121, max: Infinity },
    { id: 'inconnue', libelle: 'Non précisée' }
  ];

  /* « 1 h 30 » → [90, 90] ; « 15 min à 45 min » → [15, 45] ; « 2 séances » → [110, 110] (55 min la séance) */
  function minutes(texte) {
    var t = R.normaliser(texte), out = [], m;
    var motif = /(\d+)\s*(?:h|heures?)(?:\s*(\d+))?|(\d+)\s*min(?:utes?)?|(\d+)\s*seances?/g;
    while ((m = motif.exec(t))) {
      if (m[1]) out.push(60 * +m[1] + (m[2] ? +m[2] : 0));
      else if (m[3]) out.push(+m[3]);
      else if (m[4]) out.push(55 * +m[4]);
    }
    return out.length ? [Math.min.apply(null, out), Math.max.apply(null, out)] : null;
  }

  function dureesDe(f) {
    var m = f.duree ? minutes(f.duree) : null;
    if (!m) return ['inconnue'];
    return DUREES.filter(function (d) { return d.min !== undefined && d.min <= m[1] && m[0] <= d.max; })
      .map(function (d) { return d.id; });
  }

  /* ── Les filtres ────────────────────────────────────────────── */

  /* Chaque filtre : son nom dans l'adresse, son titre, les valeurs d'une ressource, leur libellé et leur ordre */
  function ordreReferentiel(liste) {
    var ids = Object.keys(refs.valeurs[liste] || {});
    return function (a, b) { return ids.indexOf(a) - ids.indexOf(b); };
  }

  function famille(id) {
    var u = refs.valeurs.usages[id];
    return u ? u.famille : '';
  }

  var FILTRES = [];

  function definirFiltres() {
    FILTRES = [
      { id: 'ens', titre: 'Enseignement', ouvert: true, valeurs: function (f) { return f.enseignements || []; },
        libelle: function (v) { return libelle('enseignements', v); }, ordre: ordreReferentiel('enseignements') },
      { id: 'niv', titre: 'Niveau', ouvert: true, valeurs: function (f) { return f.niveaux || []; },
        libelle: function (v) { return libelle('niveaux', v); }, ordre: ordreReferentiel('niveaux') },
      /* T171 : les notions clés, celles des sujets du bac en terminale ; l'arbre complet du thésaurus reste plus bas */
      { id: 'cle', titre: 'Notions clés', ouvert: true, valeurs: function (f) { return NC ? NC.clesDe[f.id] || [] : []; },
        libelle: function (v) { var k = NC && NC.cle(v); return k ? k.court + ' (' + NC.nomNiveau(k.liste.niveau) + ')' : v; },
        ordre: function (a, b) { return NC ? NC.rang(a) - NC.rang(b) : 0; }, limite: 8 },
      { id: 'prog', titre: 'Programme officiel', arbre: 'programme', valeurs: function (f) { return derive[f.id].programme; } },
      { id: 'notion', titre: 'Toutes les notions (thésaurus)', arbre: 'notions', valeurs: function (f) { return derive[f.id].notions; },
        aide: 'Les fiches ne sont pas encore classées par notion.' },
      { id: 'type', titre: 'Type', ouvert: true, valeurs: function (f) { return f.types || []; },
        libelle: function (v) { return libelle('types', v); }, ordre: ordreReferentiel('types') },
      { id: 'usage', titre: 'Modalités', valeurs: function (f) { return (f.usages || []).filter(function (u) { return famille(u) === 'modalite'; }); },
        libelle: function (v) { return libelle('usages', v); }, ordre: ordreReferentiel('usages') },
      { id: 'prerequis', titre: 'Prérequis', valeurs: function (f) {
          var p = (f.usages || []).filter(function (u) { return famille(u) === 'prerequis'; });
          return p.length ? p : ['aucun'];
        },
        libelle: function (v) { return v === 'aucun' ? 'Aucun prérequis' : libelle('usages', v); },
        ordre: function (a, b) { return a === 'aucun' ? -1 : b === 'aucun' ? 1 : ordreReferentiel('usages')(a, b); } },
      { id: 'duree', titre: 'Durée', valeurs: function (f) { return derive[f.id].durees; },
        libelle: function (v) { return (DUREES.filter(function (d) { return d.id === v; })[0] || {}).libelle || v; },
        ordre: function (a, b) { return DUREES.map(function (d) { return d.id; }).indexOf(a) - DUREES.map(function (d) { return d.id; }).indexOf(b); } },
      { id: 'doc', titre: 'Documents', valeurs: function (f) { return unique(f.documents.map(function (d) { return d.role; })); },
        libelle: function (v) { return libelle('roles', v); }, ordre: ordreReferentiel('roles') },
      { id: 'format', titre: 'Formats', valeurs: function (f) { return unique(f.documents.map(function (d) { return d.format; })); },
        libelle: function (v) { return libelle('formats', v); }, ordre: ordreReferentiel('formats') },
      { id: 'lang', titre: 'Langages', valeurs: function (f) { return f.langages || []; },
        libelle: function (v) { return libelle('langages', v); }, ordre: ordreReferentiel('langages') },
      { id: 'donnees', titre: 'Données d\'élèves', valeurs: function (f) {
          var d = f.donnees_eleves || {};
          return [d.collecte ? (d.facultative ? 'facultative' : 'collecte') : 'aucune'];
        },
        libelle: function (v) { return { aucune: 'Aucune collecte', facultative: 'Collecte facultative', collecte: 'Collecte de données' }[v]; },
        ordre: function (a, b) { var o = ['aucune', 'facultative', 'collecte']; return o.indexOf(a) - o.indexOf(b); } },
      { id: 'orig', titre: 'Origine', valeurs: function (f) { return f.origine ? [f.origine] : []; },
        libelle: function (v) { return libelle('origines', v); }, ordre: ordreReferentiel('origines') },
      { id: 'auteur', titre: 'Autrices et auteurs', valeurs: function (f) { return unique((f.auteurs || []).map(function (a) { return a.nom; })); },
        libelle: function (v) { return v; }, ordre: null, limite: 12 },
      { id: 'pix', titre: 'Compétences Pix', valeurs: function (f) { return f.competences_pix || []; },
        libelle: function (v) { return refs.pix[v] ? refs.pix[v].libelle : v; },
        ordre: function (a, b) { return String((refs.pix[a] || {}).numero).localeCompare(String((refs.pix[b] || {}).numero)); } },
      { id: 'statut', titre: 'Statut de la fiche', valeurs: function (f) { return f.statut ? [f.statut] : []; },
        libelle: function (v) { return libelle('statuts', v); }, ordre: ordreReferentiel('statuts') }
    ];
    /* T192 : toute valeur d'un filtre en liste peut être exclue (« − ») ; pas celles des arbres (programme, notions),
       où exclure une branche entière serait plus déroutant qu'utile */
    FILTRES.forEach(function (F) { if (!F.arbre) F.exclure = true; });
    FILTRES.forEach(function (F) {
      if (F.arbre) F.propres = function (f) { return derive[f.id].propres[F.id]; };
    });
  }

  /* Le style du « − » : assets/style.css, § 8 « Bibliothèque » (T207). */

  /* Ce qu'on calcule une fois par ressource : programme et notions avec leurs ancêtres, durées */
  function ascendanceProgramme(id) {
    var out = [], n = refs.noeuds[id];
    while (n) { out.push(n.id); n = n.parent ? refs.noeuds[n.parent] : null; }
    return out;
  }

  function deriver(f) {
    var prog = [];
    (f.programme || []).forEach(function (id) { prog = prog.concat(ascendanceProgramme(id)); });
    /* Le filtre « Toutes les notions (thésaurus) » porte sur la liste des notions travaillées et leurs notions plus larges ;
       une notion prérequise est seulement citée (elle compte un peu dans la recherche, et dans « classée sous ») */
    var notions = [], cites = {};
    ['travaillees', 'prerequises'].forEach(function (role) {
      ((f.notions || {})[role] || []).forEach(function (nid) {
        cites[nid] = cites[nid] || role;
        if (role === 'travaillees') index.thesaurus.ascendance(nid).forEach(function (a) { notions.push(a); });
      });
    });
    /* T218 : ses valeurs propres, pour la pertinence (une notion et sa notion plus large comptent pour une) */
    var propres = {
      prog: R.feuilles(f.programme || [], ascendanceProgramme).length,
      notion: R.feuilles((f.notions || {}).travaillees || [], function (id) { return index.thesaurus.ascendance(id); }).length
    };
    derive[f.id] = { programme: unique(prog), notions: unique(notions), durees: dureesDe(f), cites: cites, propres: propres };
  }

  function filtreActif(id) {
    return (etat.filtres[id] || []).length > 0;
  }

  function exclus(id) {
    return etat.sans[id] || [];
  }

  /* Le nombre de filtres actifs : les valeurs choisies (+) et les valeurs exclues (−) */
  function nbFiltresActifs() {
    var n = 0;
    Object.keys(etat.filtres).forEach(function (k) { n += etat.filtres[k].length; });
    Object.keys(etat.sans).forEach(function (k) { n += etat.sans[k].length; });
    return n;
  }

  function viderFiltres() {
    etat.filtres = {};
    etat.sans = {};
  }

  /* Les ressources qui passent la recherche et tous les filtres, sauf celui qu'on excepte */
  function passe(f, sauf) {
    /* T325 : un niveau nommé dans la recherche (« arbres terminale ») filtre comme le filtre Niveau */
    if (etat.nivLu.length && sauf !== 'niv' && !filtreActif('niv') &&
        !etat.nivLu.some(function (n) { return (f.niveaux || []).indexOf(n) >= 0; })) return false;
    /* Les « + » d'un filtre s'ajoutent (l'un ou l'autre) ; un « − » retire toujours (T192) */
    return FILTRES.every(function (F) {
      if (F.id === sauf) return true;
      var vals = F.valeurs(f);
      if (exclus(F.id).some(function (v) { return vals.indexOf(v) >= 0; })) return false;
      if (!filtreActif(F.id)) return true;
      return etat.filtres[F.id].some(function (v) { return vals.indexOf(v) >= 0; });
    });
  }

  /* ── L'état et l'adresse ────────────────────────────────────── */

  var TRIS = [
    { id: 'pertinence', libelle: 'Pertinence' },
    { id: 'titre', libelle: 'Titre (A à Z)' },
    { id: 'recent', libelle: 'Ajout le plus récent' },
    { id: 'niveau', libelle: 'Niveau' }
  ];

  function lireAdresse() {
    var p;
    try { p = new URLSearchParams(location.search); } catch (e) { p = { get: function () { return null; } }; }
    etat.q = p.get('q') || '';
    etat.r = p.get('r') || '';
    etat.vue = ['cartes', 'liste'].indexOf(p.get('vue')) >= 0 ? p.get('vue') : 'etapes';
    etat.tri = TRIS.some(function (t) { return t.id === p.get('tri'); }) ? p.get('tri') : '';
    viderFiltres();
    FILTRES.forEach(function (F) {
      var v = p.get(F.id);
      if (v) etat.filtres[F.id] = unique(v.split(',').filter(Boolean));
      var s = F.exclure ? p.get('sans-' + F.id) : null;
      if (s) etat.sans[F.id] = unique(s.split(',').filter(function (x) { return x && (etat.filtres[F.id] || []).indexOf(x) < 0; }));
      if (etat.sans[F.id] && !etat.sans[F.id].length) delete etat.sans[F.id];
    });
    etat.nombre = PAR_PAGE;
  }

  function requeteAdresse(sans) {
    var p = new URLSearchParams();
    if (etat.q) p.set('q', etat.q);
    FILTRES.forEach(function (F) {
      if (filtreActif(F.id)) p.set(F.id, etat.filtres[F.id].join(','));
      if (exclus(F.id).length) p.set('sans-' + F.id, exclus(F.id).join(','));
    });
    if (etat.tri) p.set('tri', etat.tri);
    if (etat.vue !== 'etapes') p.set('vue', etat.vue);
    if (etat.r && sans !== 'r') p.set('r', etat.r);
    var s = p.toString();
    return s ? '?' + s : '';
  }

  function ecrireAdresse(nouvelle) {
    try {
      var url = location.pathname + requeteAdresse();
      if (nouvelle) history.pushState(null, '', url); else history.replaceState(null, '', url);
    } catch (e) { /* adresse inchangée : sans importance */ }
  }

  function adresseFiche(id) {
    var garde = etat.r;
    etat.r = id;
    var s = requeteAdresse();
    etat.r = garde;
    return location.pathname + s;
  }

  /* ── La recherche ───────────────────────────────────────────── */

  var resultat = null; // le dernier résultat de recherche { parId: {id: r}, brut }
  var pertinence = null; // T218 : R.Pertinence sur toutes les fiches et tous les filtres

  function chercher() {
    etat.nivLu = [];
    etat.lu = null;
    if (!etat.q.trim()) { resultat = null; return; }
    var texte = etat.q;
    if (NC) {
      etat.lu = NC.lire(etat.q);
      var reste = NC.sansNiveaux(etat.q);
      if (etat.lu.niveaux.length && reste !== etat.q.trim()) { etat.nivLu = etat.lu.niveaux; texte = reste; }
    }
    var brut = index.chercher(texte);
    var par = {};
    brut.resultats.forEach(function (r, i) { r.rang = i; par[r.id] = r; });
    /* T384 : la requête ne nomme qu'un type (« quizz », « cours-quizz ») : ce type d'abord, dans le tri par pertinence */
    resultat = { brut: brut, parId: par, demande: R.typesDemandes(texte, refs) };
    if (textes.etat === 'absent') chargerTextes();
  }

  function chargerTextes() {
    textes.etat = 'en cours';
    fetch(O.racine + 'donnees/bibliotheque-textes.json').then(function (r) {
      if (!r.ok) throw new Error('code ' + r.status);
      return r.json();
    }).then(function (t) {
      index.ajouterTextes(t.documents || []);
      index.preparer();
      textes.etat = 'charge';
      textes.nombre = (t.documents || []).length;
      if (etat.q) { chercher(); rendre(); }
    }).catch(function (e) {
      textes.etat = 'erreur';
      textes.erreur = String(e && e.message || e);
      if (etat.q) rendre();
    });
  }

  /* T218 : le tri par pertinence a un sens dès qu'une recherche ou une valeur choisie (+) est active ;
     une valeur exclue (−) retire des ressources, elle ne classe pas les autres */
  function pertinenceUtile() {
    return !!resultat || Object.keys(etat.filtres).some(filtreActif);
  }

  function triEffectif() {
    var t = etat.tri || (pertinenceUtile() ? 'pertinence' : 'titre');
    return t === 'pertinence' && !pertinenceUtile() ? 'titre' : t;
  }

  /* T218, décisions de l'enseignant du 1/12 : ses ressources et celles de ses collègues reçoivent un léger bonus
     de pertinence (BONUS, sur le poids seulement : le nombre de critères satisfaits reste premier, et une ressource
     d'ailleurs très ciblée peut encore passer devant), et passent d'abord à égalité.
     Exceptions par niveau (.claude/consignes/site.md, règle 12, comme dans la vitrine) : ces ressources
     d'ailleurs sont traitées comme celles de l'enseignant, au niveau concerné seulement, c'est-à-dire quand ce niveau
     est choisi dans le filtre « Niveau ». Liste tenue à la main, d'après .claude/consignes/site.md, règle 12 : à changer avec elle.
     scripts/tests/test_bibliotheque.py (comparer_vitrine) la compare à donnees/vitrine.json : une ressource d'ailleurs
     placée dans une section du programme de l'onglet d'un niveau doit être ici, et une exception d'ici ne doit pas
     y être seulement au second plan (« Ailleurs sur le web », « Sites ressources ») ; ZType, sans programme, n'est
     pas dans la vitrine. */
  var BONUS = 1.25;
  /* T384 : mots-clés de recherche jamais affichés (formes normalisées ; voir la fiche complète) */
  var MOTS_NON_AFFICHES = ['quiz', 'cours quiz'];
  var NOTRES = ['ma-creation', 'collegue'];
  var MISES_EN_AVANT = {
    terminale: ['terminus-jeu-commandes', 'cybercase'],
    seconde: ['compute-it-python', 'ztype'],
    premiere: ['algorea-preparation']
  };

  /* T325 : mise en avant à un niveau donné (la page d'une notion clé est celle d'un niveau) */
  function notreAuNiveau(f, niveau) {
    return NOTRES.indexOf(f.origine) >= 0 || (MISES_EN_AVANT[niveau] || []).indexOf(f.id) >= 0;
  }

  function notre(f) {
    if (NOTRES.indexOf(f.origine) >= 0) return true;
    return (etat.filtres.niv || []).some(function (n) { return (MISES_EN_AVANT[n] || []).indexOf(f.id) >= 0; });
  }

  /* Les ressources à afficher, dans l'ordre */
  function selection() {
    var liste = fiches.filter(function (f) {
      return (!resultat || resultat.parId[f.id]) && passe(f, null);
    });
    var tri = triEffectif();
    var cles = {};
    if (tri === 'pertinence') {
      var max = 0, demande = resultat ? resultat.demande : null;
      if (resultat) resultat.brut.resultats.forEach(function (r) { max = Math.max(max, r.score); });
      liste.forEach(function (f) {
        var r = resultat && resultat.parId[f.id];
        cles[f.id] = pertinence.cle(f, etat.filtres, r ? { couverture: r.couverture, score: r.score, max: max } : null,
                                    notre(f) ? BONUS : 1, demande);
      });
    }
    var cmp = {
      /* T218 : critères satisfaits, puis (T384) une ressource obsolète après les autres et le type que nomme la
         requête d'abord, puis poids (R.Pertinence, avec le bonus), puis l'enseignant et ses collègues d'abord,
         puis le titre */
      pertinence: function (a, b) {
        return R.comparerCles(cles[a.id], cles[b.id]) || (notre(b) ? 1 : 0) - (notre(a) ? 1 : 0) || cmp.titre(a, b);
      },
      titre: function (a, b) { return R.normaliser(a.titre).localeCompare(R.normaliser(b.titre)) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0); },
      recent: function (a, b) { return String((b.dates || {}).ajout || '').localeCompare(String((a.dates || {}).ajout || '')) || cmp.titre(a, b); },
      niveau: function (a, b) {
        var o = ['seconde', 'premiere', 'terminale'];
        function rang(f) { var n = (f.niveaux || []).map(function (x) { return o.indexOf(x); }); return n.length ? Math.min.apply(null, n) : 9; }
        return rang(a) - rang(b) || cmp.titre(a, b);
      }
    };
    return liste.sort(cmp[tri]);
  }

  /* ── La page ────────────────────────────────────────────────── */

  function champRecherche() {
    var input = el('input', {
      type: 'search', id: 'recherche', class: 'recherche', placeholder: 'Chercher : boucle, SQL, réseau, débranché…',
      autocomplete: 'off', spellcheck: 'false', enterkeyhint: 'search', 'aria-describedby': 'recherche-aide'
    });
    input.value = etat.q;
    input.addEventListener('input', function () {
      clearTimeout(minuterie);
      minuterie = setTimeout(function () {
        etat.q = input.value.trim();
        etat.nombre = PAR_PAGE;
        if (etat.r) { etat.r = ''; }
        ecrireAdresse(false);
        chercher();
        rendre();
      }, 140);
    });
    document.addEventListener('keydown', function (e) {
      var cible = e.target.tagName;
      if (e.key === '/' && cible !== 'INPUT' && cible !== 'TEXTAREA' && cible !== 'SELECT' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault();
        input.focus();
        input.select();
      }
      if (e.key === 'Escape' && e.target === input && input.value) {
        input.value = '';
        etat.q = '';
        ecrireAdresse(false);
        chercher();
        rendre();
      }
    });
    ui.input = input;
    ui.statut = el('p', { class: 'statut', id: 'recherche-statut', 'aria-live': 'polite' });
    return el('div', { class: 'cherche', role: 'search' }, [
      el('label', { for: 'recherche', class: 'invisible' }, 'Chercher dans la bibliothèque'),
      el('span', { class: 'cherche-ico', 'aria-hidden': 'true' }, '>'),
      input,
      el('p', { class: 'invisible', id: 'recherche-aide' }, 'La recherche tient compte des synonymes, des notions et des fautes de frappe. Touche « / » pour revenir ici.'),
      ui.statut
    ]);
  }

  function construire(racine) {
    racine.appendChild(O.barreHaut('bibliotheque'));
    var page = el('div', { class: 'page bibliotheque' });
    racine.appendChild(page);
    /* T126b : le bandeau en rotation ; le chapo et la recherche passent dessous, dans .intro.
       La fiche d'une ressource garde ce bandeau et les filtres à côté (décision du 21/11). */
    ui.nbBandeau = el('span', { hidden: true });
    page.appendChild(O.bandeau({ puce: 'Tous', surTitre: ['SNT, NSI et pour la classe', ui.nbBandeau], titre: 'Bibliothèque' }));
    ui.chapo = el('p', { class: 'chapo' });
    page.appendChild(el('div', { class: 'intro' }, [ui.chapo, champRecherche()]));
    ui.alerte = el('div');
    page.appendChild(ui.alerte);

    var corps = el('div', { class: 'rub-corps' });
    ui.filtres = el('div', { class: 'filtres-liste' });
    ui.nbFiltres = el('span', { class: 'nb' });
    ui.panneau = el('details', { class: 'filtres' }, [
      el('summary', null, ['Filtres ', ui.nbFiltres]),
      ui.filtres
    ]);
    var large = window.matchMedia ? window.matchMedia('(min-width: 1080px)') : null;
    function ajuster() { ui.panneau.open = !!(large && large.matches); }
    ajuster();
    if (large) {
      if (large.addEventListener) large.addEventListener('change', ajuster);
      else if (large.addListener) large.addListener(ajuster);
    }
    corps.appendChild(el('aside', { class: 'cote', 'aria-label': 'Filtres' }, ui.panneau));
    ui.main = el('main', { id: 'contenu', tabindex: '-1' });
    corps.appendChild(ui.main);
    page.appendChild(corps);
    page.appendChild(O.piedDePage());
  }

  /* ── Les filtres : rendu ────────────────────────────────────── */

  /* Une valeur prend l'un des trois états : rien, choisie (+), exclue (−) */
  function mettre(liste, F, v, oui) {
    var t = (liste[F.id] || []).filter(function (x) { return x !== v; });
    if (oui) t.push(v);
    if (t.length) liste[F.id] = t; else delete liste[F.id];
  }

  function basculer(F, v, coche) {
    mettre(etat.filtres, F, v, coche);
    if (coche) mettre(etat.sans, F, v, false);
    etat.nombre = PAR_PAGE;
    etat.r = '';
    ecrireAdresse(false);
    rendre();
  }

  function exclure(F, v, oui) {
    mettre(etat.sans, F, v, oui);
    if (oui) mettre(etat.filtres, F, v, false);
    etat.nombre = PAR_PAGE;
    etat.r = '';
    ecrireAdresse(false);
    rendre();
  }

  /* T192 (réponse de l'enseignant du 1/12) : dans un filtre en liste, un seul bouton par valeur, qui tourne :
     rien → inclure (coche) → exclure (« sans », barré) → rien. Suppr ou Retour arrière remet à rien. Les arbres
     (programme, notions) gardent leurs cases. */
  var ETATS = { rien: 'non filtré', avec: 'inclus', sans: 'exclu' };
  var PROCHAIN = { rien: 'Appuyer pour inclure', avec: 'Appuyer pour exclure', sans: 'Appuyer pour ne plus filtrer' };

  function mettreEtat(F, v, e) {
    mettre(etat.filtres, F, v, e === 'avec');
    mettre(etat.sans, F, v, e === 'sans');
    etat.nombre = PAR_PAGE;
    etat.r = '';
    ecrireAdresse(false);
    rendre();
  }

  function caseFiltre(F, v, texte, n) {
    var id = 'f-' + F.id + '-' + O.slug(v);
    var coche = (etat.filtres[F.id] || []).indexOf(v) >= 0;
    var sans = exclus(F.id).indexOf(v) >= 0;
    if (!F.exclure) {
      var input = el('input', { type: 'checkbox', id: id, checked: coche ? true : null });
      input.addEventListener('change', function () {
        basculer(F, v, input.checked);
        var x = document.getElementById(id);
        if (x) x.focus();
      });
      return el('label', { class: 'filtre-case' + (n || coche ? '' : ' est-vide'), for: id }, [
        input, el('span', { class: 'filtre-nom' }, texte), el('span', { class: 'nb' }, String(n))
      ]);
    }
    var e = coche ? 'avec' : sans ? 'sans' : 'rien';
    var b = el('button', {
      type: 'button', id: id, 'aria-describedby': 'filtres-aide',
      class: 'filtre-case filtre-cycle etat-' + e + (n || e !== 'rien' ? '' : ' est-vide'),
      'aria-label': F.titre + ' : ' + texte + ', ' + ETATS[e] + ' (' + n + '). ' + PROCHAIN[e] + '.'
    }, [
      el('span', { class: 'marque', 'aria-hidden': 'true' }, e === 'avec' ? String.fromCharCode(0x2713) : e === 'sans' ? String.fromCharCode(0x2212) : ''),
      el('span', { class: 'filtre-nom' }, [e === 'sans' ? el('span', { class: 'filtre-sans' }, 'sans') : null, texte]),
      el('span', { class: 'nb' }, String(n))
    ]);
    function garder() { var x = document.getElementById(id); if (x) x.focus(); }
    b.addEventListener('click', function () {
      mettreEtat(F, v, { rien: 'avec', avec: 'sans', sans: 'rien' }[e]);
      garder();
    });
    b.addEventListener('keydown', function (ev) {
      if ((ev.key === 'Delete' || ev.key === 'Backspace') && e !== 'rien') {
        ev.preventDefault();
        mettreEtat(F, v, 'rien');
        garder();
      }
    });
    return b;
  }

  /* Les nombres d'un filtre : pour chaque valeur, les ressources qui passent la recherche et les autres filtres */
  function compter(F) {
    var n = {};
    fiches.forEach(function (f) {
      if (resultat && !resultat.parId[f.id]) return;
      if (!passe(f, F.id)) return;
      F.valeurs(f).forEach(function (v) { n[v] = (n[v] || 0) + 1; });
    });
    return n;
  }

  function filtreSimple(F, n) {
    var choisis = (etat.filtres[F.id] || []).concat(exclus(F.id));
    var vals = Object.keys(n).concat(choisis.filter(function (v) { return !n[v]; }));
    vals = unique(vals);
    if (F.ordre) vals.sort(F.ordre);
    else vals.sort(function (a, b) { return (n[b] || 0) - (n[a] || 0) || a.localeCompare(b); });
    if (!vals.length) return null;
    var ul = el('ul', { class: 'filtre-valeurs' });
    var limite = F.limite && !ouverts['tout-' + F.id] ? F.limite : Infinity;
    vals.forEach(function (v, i) {
      if (i >= limite && choisis.indexOf(v) < 0) return;
      ul.appendChild(el('li', null, caseFiltre(F, v, F.libelle(v), n[v] || 0)));
    });
    var bloc = [ul];
    if (vals.length > limite) {
      var b = el('button', { type: 'button', class: 'lien-bouton' }, 'Voir les ' + vals.length);
      b.addEventListener('click', function () { ouverts['tout-' + F.id] = true; rendre(); });
      bloc.push(b);
    }
    return bloc;
  }

  /* Un arbre : programme officiel (programme › thème › contenu) ou notions (domaine › … ) */
  function filtreArbre(F, n) {
    var choisis = etat.filtres[F.id] || [];
    var racines, enfants, nom;
    if (F.arbre === 'programme') {
      racines = bib.referentiels.programmes.map(function (p) { return p.id; });
      enfants = function (id) { return refs.noeuds[id] ? refs.noeuds[id].enfants : []; };
      nom = function (id) { var x = refs.noeuds[id]; return x.niveau === 'programme' ? x.intitule : (x.court || x.intitule); };
    } else {
      racines = bib.referentiels.notions.domaines || [];
      enfants = function (id) { return index.thesaurus.etroites[id] || []; };
      nom = function (id) { return refs.notions[id] ? refs.notions[id].libelle : id; };
    }
    function visible(id) { return n[id] || choisis.indexOf(id) >= 0; }
    function branche(ids, profondeur) {
      var ul = el('ul', { class: 'filtre-valeurs' + (profondeur ? ' filtre-sous' : '') });
      ids.filter(visible).forEach(function (id) {
        var sous = enfants(id).filter(visible);
        var cle = F.id + ':' + id;
        var deplie = ouverts[cle] || sous.some(function (s) { return choisis.indexOf(s) >= 0 || descendChoisi(s); });
        var li = el('li', { class: 'filtre-noeud' });
        var ligne = el('div', { class: 'filtre-ligne' });
        if (sous.length) {
          var b = el('button', { type: 'button', class: 'deplier', 'aria-expanded': deplie ? 'true' : 'false',
                                 'aria-label': (deplie ? 'Replier ' : 'Déplier ') + nom(id) },
            /* T194 : un chevron (▾ déplié, ▸ replié), pour ne pas ressembler au « − » d'une valeur exclue */
            String.fromCharCode(deplie ? 0x25BE : 0x25B8));
          b.addEventListener('click', function () {
            ouverts[cle] = !deplie;
            rendre();
            var x = document.querySelector('[data-cle="' + cle + '"] .deplier');
            if (x) x.focus();
          });
          ligne.appendChild(b);
        } else {
          ligne.appendChild(el('span', { class: 'deplier-vide', 'aria-hidden': 'true' }));
        }
        ligne.appendChild(caseFiltre(F, id, nom(id), n[id] || 0));
        li.setAttribute('data-cle', cle);
        li.appendChild(ligne);
        if (sous.length && deplie) li.appendChild(branche(sous, profondeur + 1));
        ul.appendChild(li);
      });
      return ul;
    }
    function descendChoisi(id) {
      return enfants(id).some(function (s) { return choisis.indexOf(s) >= 0 || descendChoisi(s); });
    }
    var arbre = branche(racines, 0);
    return arbre.childNodes.length ? [arbre] : null;
  }

  function rendreFiltres() {
    O.vider(ui.filtres);
    /* T192, T194 : le geste ne se devine pas : il est écrit, avec sa portée (les arbres gardent leurs cases) */
    ui.filtres.appendChild(el('p', { class: 'filtres-aide', id: 'filtres-aide' }, [
      'Dans les listes (Type, Niveau, Origine…), sur une valeur ronde : ', el('b', null, 'un appui'), ' l\'inclut (' + String.fromCharCode(0x2713) + '), ',
      el('b', null, 'deux'), ' l\'excluent (« sans »), ', el('b', null, 'trois'), ' la remettent à rien ; au clavier, Espace ou Entrée, et Suppr remet à rien. ',
      'Programme officiel et Toutes les notions (thésaurus) gardent leurs cases carrées, à cocher.'
    ]));
    var actifs = 0;
    FILTRES.forEach(function (F) {
      var n = compter(F);
      var contenu = F.arbre ? filtreArbre(F, n) : filtreSimple(F, n);
      var nbActifs = (etat.filtres[F.id] || []).length + exclus(F.id).length;
      actifs += nbActifs;
      if (!contenu && !F.aide) return;
      var cle = 'facette:' + F.id;
      var ouvert = ouverts[cle] !== undefined ? ouverts[cle] : (F.ouvert || nbActifs > 0);
      var d = el('details', { class: 'facette', open: ouvert ? true : null }, [
        el('summary', null, [F.titre, nbActifs ? el('span', { class: 'nb' }, ' (' + nbActifs + ')') : null])
      ]);
      d.addEventListener('toggle', function () { ouverts[cle] = d.open; });
      if (contenu) contenu.forEach(function (c) { d.appendChild(c); });
      else d.appendChild(el('p', { class: 'filtre-aide' }, F.aide));
      ui.filtres.appendChild(d);
    });
    ui.nbFiltres.textContent = actifs ? '(' + actifs + ' actif' + (actifs > 1 ? 's' : '') + ')' : '';
  }

  /* ── Les résultats ──────────────────────────────────────────── */

  function puces() {
    var out = [];
    FILTRES.forEach(function (F) {
      (etat.filtres[F.id] || []).forEach(function (v) {
        var texte = F.arbre === 'programme' ? (refs.noeuds[v] ? (refs.noeuds[v].court || refs.noeuds[v].intitule) : v)
          : F.arbre === 'notions' ? (refs.notions[v] ? refs.notions[v].libelle : v) : F.libelle(v);
        var b = el('button', { type: 'button', class: 'puce', 'aria-label': 'Retirer le filtre ' + F.titre + ' : ' + texte }, [
          el('span', { class: 'puce-quoi' }, F.titre + ' : '), texte, el('span', { 'aria-hidden': 'true' }, ' ×')
        ]);
        b.addEventListener('click', function () { basculer(F, v, false); ui.main.focus(); });
        out.push(b);
      });
      exclus(F.id).forEach(function (v) {
        var texte = F.libelle(v);
        var b = el('button', { type: 'button', class: 'puce puce-sans', 'aria-label': 'Retirer le filtre ' + F.titre + ' : sans ' + texte }, [
          el('span', { class: 'puce-quoi' }, F.titre + ' : '), el('span', { class: 'filtre-sans' }, 'sans'), ' ', texte,
          el('span', { 'aria-hidden': 'true' }, ' ×')
        ]);
        b.addEventListener('click', function () { exclure(F, v, false); ui.main.focus(); });
        out.push(b);
      });
    });
    if (out.length > 1) {
      var tout = el('button', { type: 'button', class: 'lien-bouton' }, 'Retirer tous les filtres');
      tout.addEventListener('click', function () { viderFiltres(); ecrireAdresse(false); rendre(); ui.main.focus(); });
      out.push(tout);
    }
    return out.length ? el('div', { class: 'puces' }, out) : null;
  }

  function outilsResultats(n) {
    var tri = el('select', { id: 'tri' });
    TRIS.forEach(function (t) {
      if (t.id === 'pertinence' && !pertinenceUtile()) return;
      var choisi = triEffectif() === t.id;
      tri.appendChild(el('option', { value: t.id, selected: choisi ? true : null }, t.libelle));
    });
    tri.addEventListener('change', function () { etat.tri = tri.value; ecrireAdresse(false); rendre(); document.getElementById('tri').focus(); });
    var vue = el('div', { class: 'mode', role: 'group', 'aria-label': 'Vue' });
    var modes = [['liste', 'Liste'], ['cartes', 'Cartes']];
    if (cleUnique() && !etat.q) modes.unshift(['etapes', 'Par étape']);
    var effective = vueEffective();
    modes.forEach(function (v) {
      var b = el('button', { type: 'button', class: 'mode-btn', 'aria-pressed': effective === v[0] ? 'true' : 'false' }, v[1]);
      b.addEventListener('click', function () { etat.vue = v[0]; ecrireAdresse(false); rendre(); });
      vue.appendChild(b);
    });
    return el('div', { class: 'outils-resultats' }, [
      el('p', { class: 'compte' }, O.pluriel(n, 'ressource', 'ressources')),
      el('div', { class: 'tri' }, [el('label', { for: 'tri' }, 'Trier par '), tri]),
      vue
    ]);
  }

  /* ── T171 : les notions clés ─────────────────────────────────── */

  /* La notion clé choisie, quand il n'y en a qu'une */
  function cleUnique() {
    var c = etat.filtres.cle || [];
    return NC && c.length === 1 && NC.cle(c[0]) ? NC.cle(c[0]) : null;
  }

  /* « Par étape » vaut pour une notion clé seule, sans recherche ; sinon, la liste */
  function vueEffective() {
    if (etat.vue === 'etapes') return cleUnique() && !etat.q ? 'etapes' : 'liste';
    return etat.vue;
  }

  function adresseCle(k) {
    return location.pathname + '?cle=' + encodeURIComponent(k.cle);
  }

  function choisirCle(k) {
    var deja = cleUnique() === k;
    etat.filtres = deja ? {} : { cle: [k.cle] };
    etat.q = ''; ui.input.value = ''; etat.r = ''; etat.nombre = PAR_PAGE; etat.vue = 'etapes';
    listeMontree = k.liste.id;
    chercher();
    ecrireAdresse(true);
    rendre();
    var x = document.querySelector('.nc-pastille[aria-current="true"]') || document.querySelector('.nc-pastille');
    if (x) x.focus();
  }

  /* La liste montrée : celle de la notion choisie, sinon celle du niveau filtré ou lu, sinon la terminale */
  function listeEnTete() {
    var k = cleUnique();
    if (k) return k.liste;
    var niv = (etat.filtres.niv || []).length === 1 ? etat.filtres.niv[0] : (etat.nivLu.length === 1 ? etat.nivLu[0] : '');
    var L = listeMontree && NC.liste(listeMontree);
    if (!L || (niv && L.niveau !== niv)) L = NC.listes.filter(function (x) { return x.niveau === niv; })[0] || L;
    return L || NC.listes[0];
  }

  function rangeeCles() {
    if (!NC || !NC.listes.length) return null;
    var L = listeEnTete();
    var choix = el('div', { class: 'mode nc-niveaux', role: 'group', 'aria-label': 'Niveau des notions' });
    NC.listes.forEach(function (x) {
      var b = el('button', { type: 'button', class: 'mode-btn', 'aria-pressed': x === L ? 'true' : 'false' }, NC.nomNiveau(x.niveau));
      b.addEventListener('click', function () {
        listeMontree = x.id;
        rendre();
        var y = document.querySelector('.nc-niveaux [aria-pressed="true"]');
        if (y) y.focus();
      });
      choix.appendChild(b);
    });
    var k = cleUnique();
    return NC.rangee({ el: el, liste: L, active: k ? k.cle : '', lien: adresseCle, clic: choisirCle, choixNiveaux: choix });
  }

  function lienAnnales(k, texte) {
    return el('a', { href: O.racine + 'bibliotheque/annales/' + (O.surDisque ? 'index.html' : '') + '?' + k.annales_requete }, texte);
  }

  /* La recherche nomme une notion clé : une carte vers sa page, en tête des résultats */
  /* T384 (suite A6 de T366) : le chiffre d'une notion clé compte les ressources de son niveau ; « aucune ressource »
     le dit, car la recherche montre parfois juste en dessous une ressource d'un autre niveau */
  /* T384 : des guillemets qui ne se séparent pas de leur mot en fin de ligne (espaces insécables) */
  function guillemets(t) {
    var e = String.fromCharCode(0xA0);
    return String.fromCharCode(0xAB) + e + t + e + String.fromCharCode(0xBB);
  }

  function deNiveau(niveau) {
    return { terminale: 'de terminale', premiere: 'de première', seconde: 'de SNT' }[niveau] || 'de ce niveau';
  }

  function carteRecherche() {
    if (!NC || !etat.lu || (!etat.lu.cles.length && !etat.nivLu.length)) return null;
    var out = el('div', { class: 'nc-cartes' });
    etat.lu.cles.slice(0, 3).forEach(function (c) {
      var k = NC.cle(c), n = NC.nombre(c);
      var a = el('a', { href: adresseCle(k) }, k.libelle + ' (' + NC.nomNiveau(k.liste.niveau) + ')');
      a.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
        e.preventDefault();
        choisirCle(k);
      });
      var lignes = [el('p', { class: 'nc-carte-titre' }, ['Notion clé : ', a])];
      var detail = n ? O.pluriel(n, 'ressource', 'ressources') + (n > 1 ? ', rangées' : ', rangée') + ' par étape : cours-quizz, fiches, TD, TP et activités, '
        + (k.liste.niveau === 'terminale' ? 'TD type bac, ' : '') + 'réviser, contrôle.'
        : 'Aucune ressource ' + deNiveau(k.liste.niveau) + ' sur cette notion pour l\'instant.';
      lignes.push(el('p', null, detail));
      if (k.bac && k.annales_requete) {
        lignes.push(el('p', null, [lienAnnales(k, O.pluriel(k.bac, 'exercice du bac', 'exercices du bac') + ' sur cette notion'),
          etat.lu.bac ? ' (vous cherchez un sujet de bac).' : '.']));
      }
      out.appendChild(el('div', { class: 'nc-carte' }, lignes));
    });
    if (etat.nivLu.length) {
      out.appendChild(el('p', { class: 'note' }, '« ' + NC.motsDeNiveau(etat.q).join(' ') +
        ' » est lu comme le niveau : ' + etat.nivLu.map(function (n) { return NC.nomNiveau(n); }).join(', ') + '.'));
    }
    return out;
  }

  /* Une ressource, en une ligne, dans une étape */
  function ligneEtape(f) {
    var li = el('li');
    li.appendChild(lienPrincipal(f, null, 'titre'));
    var p = el('p', null, [el('span', { class: 'chemin' }, (f.types || []).map(function (x) { return libelle('types', x); }).join(', ') +
      (f.duree ? ' · ' + f.duree : '')), ' · ', lienFiche(f, 'Fiche complète')]);
    li.appendChild(p);
    return li;
  }

  /* La page d'une notion : ses ressources rangées par étape de séquence, puis les sujets du bac */
  function vueEtapes(liste) {
    var k = cleUnique(), L = k.liste;
    var out = el('div', { class: 'nc-notion' });
    var fines = Object.keys(k.fines).map(function (nid) { return refs.notions[nid] ? refs.notions[nid].libelle : nid; });
    out.appendChild(el('div', { class: 'nc-entete' }, [
      el('h2', null, k.libelle),
      el('p', null, NC.nomNiveau(L.niveau) + ' · ' + O.pluriel(liste.length, 'ressource', 'ressources') +
        (liste.length < NC.nombre(k.cle) ? ' avec ces filtres (' + NC.nombre(k.cle) + ' sans eux)' : '') +
        (liste.length > 1 ? ', rangées' : ', rangée') + ' par étape de séquence (proposition déduite du type, des mots-clés, du titre et de l\'origine de chaque ressource).'),
      fines.length ? el('p', { class: 'nc-fines' }, 'Notions du thésaurus réunies : ' + fines.join(', ') + '.') : null
    ]));
    if (k.bac && k.annales_requete) {
      out.appendChild(el('div', { class: 'nc-bac' }, [
        el('p', null, el('strong', null, 'Sujets du bac')),
        el('p', null, [O.pluriel(k.bac, 'exercice', 'exercices') + ' des sujets de l\'écrit (2021 à 2026) portent sur cette notion, '
          + 'd\'après le classement de la page des annales (en partie automatique, signalé exercice par exercice). ',
          lienAnnales(k, k.annales_requete.indexOf('chapitre=') === 0 ? 'Les voir, avec le PDF de chaque sujet' : 'Les chercher dans les annales'), '.'])
      ]));
    }
    var groupes = {};
    liste.forEach(function (f) {
      var e = NC.etape(f, notreAuNiveau(f, L.niveau));
      (groupes[e] = groupes[e] || []).push(f);
    });
    Object.keys(groupes).forEach(function (e) {
      groupes[e].sort(function (a, b) { return R.normaliser(a.titre).localeCompare(R.normaliser(b.titre)); });
    });
    var ul = el('ol', { class: 'nc-etapes' });
    var vides = [];   // T325 : les étapes sans ressource, dites en une ligne (le manque se voit, sans allonger la page)
    NC.ordreEtapes(L.niveau).forEach(function (e) {
      var g = groupes[e] || [];
      var secondaire = e === 'enseignant' || e === 'ailleurs';
      if (!g.length) {
        if (!secondaire && (e !== 'td-bac' || L.niveau === 'terminale')) vides.push(NC.ETAPES[e] || e);
        return;
      }
      var li = el('li', { class: 'nc-etape' + (secondaire ? ' nc-secondaire' : '') });
      li.appendChild(el('h3', null, [NC.ETAPES[e] || e, el('span', { class: 'nc-nb' }, ' · ' + g.length)]));
      li.appendChild(el('ul', null, g.map(ligneEtape)));
      ul.appendChild(li);
    });
    if (vides.length) {
      out.appendChild(el('p', { class: 'nc-vides' }, (vides.length > 1 ? 'Pas encore de ressource à ces étapes : ' : 'Pas encore de ressource à cette étape : ')
        + vides.join(', ') + '.'));
    }
    out.appendChild(ul);
    return out;
  }

  /* Pourquoi une ressource est trouvée : les champs, les notions, un extrait du document */
  var CHAMPS = { titre: 'titre', mots: 'mots-clés et classements', resume: 'résumé', bo: 'programme officiel',
                 docs: 'documents et autrices ou auteurs', presentation: 'présentation', texte: 'texte d\'un document' };

  function raison(f, r) {
    if (!r) return null;
    var morceaux = [];
    var champs = r.champs.filter(function (c) { return c !== 'titre'; }).map(function (c) { return CHAMPS[c]; });
    if (champs.length) morceaux.push('Trouvée dans : ' + champs.join(', '));
    var cites = derive[f.id].cites;
    var notions = r.notions.filter(function (nid) { return cites[nid]; }).map(function (nid) { return refs.notions[nid].libelle; });
    if (notions.length) morceaux.push('classée sous ' + notions.map(function (x) { return '« ' + x + ' »'; }).join(', '));
    var p = el('p', { class: 'raison' }, morceaux.join(' ; ') + (morceaux.length ? '.' : ''));
    if (r.champs.indexOf('texte') >= 0) {
      var doc = (index.docs[index.parId[f.id]].textes || []).map(function (t) {
        return { t: t, x: R.extrait(t.texte, r.trouves, 80) };
      }).filter(function (o) { return o.x; })[0];
      if (doc) {
        var d = f.documents[doc.t.document] || {};
        var q = el('q', null, surligne(doc.x, r.trouves));
        p.appendChild(el('span', { class: 'extrait' }, [' Dans « ' + (d.titre || libelle('roles', d.role)) + ' » : ', q]));
      }
    }
    return morceaux.length || r.champs.indexOf('texte') >= 0 ? p : null;
  }

  function principal(f) {
    return f.documents.filter(function (d) { return d.principal; })[0] || f.documents[0];
  }

  function lienPrincipal(f, r, classe) {
    var d = principal(f);
    var info = infoDocument(d);
    var a = info ? O.lienVers(info, '', classe) : el('span', { class: classe });
    a.appendChild(surligne(f.titre, r && r.trouves));
    return a;
  }

  function lienFiche(f, texte) {
    var a = el('a', { class: 'lien-fiche', href: adresseFiche(f.id) }, texte || 'Fiche complète');
    a.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
      e.preventDefault();
      ouvrirFiche(f.id);
    });
    return a;
  }

  function meta(f) {
    return [
      (f.enseignements || []).map(function (x) { return libelle('enseignements', x); }).join(', '),
      (f.niveaux || []).map(function (x) { return court('niveaux', x); }).join(', '),
      (f.types || []).map(function (x) { return libelle('types', x); }).join(', ')
    ].filter(Boolean).join(' · ');
  }

  function etiquettes(f) {
    var p = el('p', { class: 'tags' });
    (f.usages || []).filter(function (u) { return famille(u) === 'modalite'; }).slice(0, 4)
      .forEach(function (u) { p.appendChild(el('span', null, libelle('usages', u))); });
    (f.langages || []).forEach(function (l) { p.appendChild(el('span', null, libelle('langages', l))); });
    if (f.duree) p.appendChild(el('span', null, f.duree));
    if (f.donnees_eleves && f.donnees_eleves.collecte) {
      p.appendChild(el('span', null, f.donnees_eleves.facultative ? 'Données d\'élèves : facultatif' : 'Données d\'élèves'));
    }
    var info = infoDocument(principal(f));
    if (info) p.appendChild(el('span', { class: 'site' }, info.type));
    return p;
  }

  function blocListe(f) {
    var r = resultat && resultat.parId[f.id];
    var cq = O.estCoursQuiz(f);
    var li = el('li', { class: 'res' + (cq ? ' res-cours-quiz' : '') });
    if (cq) li.appendChild(O.etiquetteCoursQuiz());
    li.appendChild(lienPrincipal(f, r, 'titre'));
    li.appendChild(el('p', { class: 'chemin' }, meta(f)));
    var res = el('p');
    res.appendChild(surligne(f.resume, r && r.trouves));
    li.appendChild(res);
    var pq = raison(f, r);
    if (pq) li.appendChild(pq);
    li.appendChild(etiquettes(f));
    var autres = f.documents.length - 1;
    li.appendChild(el('p', { class: 'actions-fiche' }, [
      lienFiche(f, 'Fiche complète'),
      autres > 0 ? el('span', { class: 'nb' }, ' · ' + O.pluriel(autres, 'autre document', 'autres documents')) : null
    ]));
    return li;
  }

  function blocCarte(f) {
    var r = resultat && resultat.parId[f.id];
    var cq = O.estCoursQuiz(f);
    var c = el('li', { class: 'noeud carte' + (cq ? ' res-cours-quiz' : '') });
    c.appendChild(el('p', { class: 'noeud-meta' }, meta(f)));
    var h = el('h3');
    if (cq) h.appendChild(O.etiquetteCoursQuiz());
    h.appendChild(lienPrincipal(f, r, 'titre'));
    c.appendChild(h);
    var p = el('p', { class: 'noeud-texte' });
    p.appendChild(surligne(f.resume, r && r.trouves));
    c.appendChild(p);
    var pq = raison(f, r);
    if (pq) c.appendChild(pq);
    c.appendChild(el('p', { class: 'actions-fiche' }, lienFiche(f, 'Fiche complète')));
    return c;
  }

  function lienRequete(texte, q) {
    var a = el('a', { href: location.pathname + '?q=' + encodeURIComponent(q) }, texte);
    a.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
      e.preventDefault();
      etat.q = q;
      ui.input.value = q;
      etat.nombre = PAR_PAGE;
      ecrireAdresse(false);
      chercher();
      rendre();
      ui.input.focus();
    });
    return a;
  }

  /* T390 : les valeurs de l'adresse que la bibliothèque ne connaît pas (notion clé, notion du thésaurus, partie du
     programme), d'une adresse ancienne ou mal recopiée : on le dit au lieu de « Aucune ressource ne correspond ».
     Une notion clé n'est dite inconnue que si la liste des notions clés est lue (un échec de lecture n'est pas
     une notion inconnue).
     T466 : de même pour les autres filtres, dont les valeurs viennent des référentiels (valeurs.json, compétences Pix)
     ou de la page (durées, données d'élèves, « aucun » prérequis). Un référentiel absent : rien n'est dit inconnu.
     Les autrices et auteurs ne sont pas une liste fermée : un nom absent n'est pas signalé. */
  function dansListe(liste, famille_) {
    return function (v) {
      var r = refs.valeurs[liste];
      if (!r || !Object.keys(r).length) return null;
      return !!r[v] && (!famille_ || r[v].famille === famille_);
    };
  }
  var INCONNUS = {
    ens: { noms: ['un enseignement inconnu', 'des enseignements inconnus'], connue: dansListe('enseignements') },
    niv: { noms: ['un niveau inconnu', 'des niveaux inconnus'], connue: dansListe('niveaux') },
    cle: { noms: ['une notion clé inconnue', 'des notions clés inconnues'], connue: function (v) { return NC ? !!NC.cle(v) : null; } },
    prog: { noms: ['une partie du programme inconnue', 'des parties du programme inconnues'], connue: function (v) { return !!refs.noeuds[v]; } },
    notion: { noms: ['une notion inconnue', 'des notions inconnues'], connue: function (v) { return !!refs.notions[v]; } },
    type: { noms: ['un type inconnu', 'des types inconnus'], connue: dansListe('types') },
    usage: { noms: ['une modalité inconnue', 'des modalités inconnues'], connue: dansListe('usages', 'modalite') },
    prerequis: { noms: ['un prérequis inconnu', 'des prérequis inconnus'],
      connue: function (v) { return v === 'aucun' || dansListe('usages', 'prerequis')(v); } },
    duree: { noms: ['une durée inconnue', 'des durées inconnues'],
      connue: function (v) { return DUREES.some(function (d) { return d.id === v; }); } },
    doc: { noms: ['un rôle de document inconnu', 'des rôles de document inconnus'], connue: dansListe('roles') },
    format: { noms: ['un format inconnu', 'des formats inconnus'], connue: dansListe('formats') },
    lang: { noms: ['un langage inconnu', 'des langages inconnus'], connue: dansListe('langages') },
    donnees: { noms: ['un choix de données d\'élèves inconnu', 'des choix de données d\'élèves inconnus'],
      connue: function (v) { return ['aucune', 'facultative', 'collecte'].indexOf(v) >= 0; } },
    orig: { noms: ['une origine inconnue', 'des origines inconnues'], connue: dansListe('origines') },
    pix: { noms: ['une compétence Pix inconnue', 'des compétences Pix inconnues'],
      connue: function (v) { return Object.keys(refs.pix).length ? !!refs.pix[v] : null; } },
    statut: { noms: ['un statut inconnu', 'des statuts inconnus'], connue: dansListe('statuts') }
  };
  function valeursInconnues() {
    var out = [];
    FILTRES.forEach(function (F) {
      var I = INCONNUS[F.id];
      if (!I) return;
      var inc = (etat.filtres[F.id] || []).concat(exclus(F.id)).filter(function (v) { return I.connue(v) === false; });
      if (inc.length) out.push({ F: F, valeurs: inc });
    });
    return out;
  }

  /* T473 : « A », « A et B », « A, B et C » */
  function enumerer(l) {
    return l.length < 2 ? l.join('') : l.slice(0, -1).join(', ') + ' et ' + l[l.length - 1];
  }

  function avisInconnues(inconnues, classe) {
    var parts = inconnues.map(function (x) {
      return INCONNUS[x.F.id].noms[x.valeurs.length > 1 ? 1 : 0] + ' (' + x.valeurs.map(guillemets).join(', ') + ')';
    });
    return el('p', { class: classe }, ['L\'adresse que tu as suivie nomme ' + enumerer(parts) + ' : ',
      el('a', { href: location.pathname }, 'voir toute la bibliothèque'), '.']);
  }

  /* Rien trouvé : correction, notion connue sans ressource, suggestions, filtres à retirer */
  function blocVide(sansFiltres) {
    var out = el('div', { class: 'vide-bloc' });
    var inconnues = valeursInconnues();
    if (inconnues.length) {
      out.appendChild(avisInconnues(inconnues, 'vide'));
      return out;
    }
    var brut = resultat && resultat.brut;
    /* T404 : une notion clé sans ressource (sa pastille est en pointillés) : on le dit, et on garde les sujets du bac */
    var kv = cleUnique();
    if (kv && !etat.q && !NC.nombre(kv.cle) && nbFiltresActifs() === 1) {
      out.appendChild(el('p', { class: 'vide' }, 'Aucune ressource ' + deNiveau(kv.liste.niveau) + ' sur ' + guillemets(kv.libelle) +
        ' pour l\'instant.'));
      if (kv.bac && kv.annales_requete) {
        out.appendChild(el('p', null, [lienAnnales(kv, O.pluriel(kv.bac, 'exercice du bac', 'exercices du bac') + ' sur cette notion'), '.']));
      }
      return out;
    }
    out.appendChild(el('p', { class: 'vide' }, etat.q ? 'Aucune ressource ne correspond à « ' + etat.q + ' »' +
      (nbFiltresActifs() ? ' avec ces filtres.' : '.') : 'Aucune ressource ne correspond à ces filtres.'));
    if (brut && brut.suggestion) {
      out.appendChild(el('p', null, ['Vouliez-vous dire ', lienRequete(brut.suggestion, brut.suggestion), ' ?']));
    }
    if (brut) {
      brut.clauses.filter(function (c) { return c.notions.length; }).forEach(function (c) {
        var n = refs.notions[c.notions[0]];
        if (n) out.appendChild(el('p', null, '« ' + n.libelle + ' » est une notion du thésaurus, mais aucune ressource de la bibliothèque ne la travaille encore.'));
      });
      var sugg = index.suggestions(etat.q, 4).filter(function (s) { return R.normaliser(s) !== R.normaliser(brut.suggestion || ''); });
      if (sugg.length) {
        var p = el('p', null, 'Suggestions : ');
        sugg.forEach(function (s, i) { if (i) p.appendChild(document.createTextNode(', ')); p.appendChild(lienRequete(s, s)); });
        out.appendChild(p);
      }
    }
    if (sansFiltres) {
      var b = el('button', { type: 'button', class: 'lien-bouton' }, 'Retirer les filtres (' + O.pluriel(sansFiltres, 'ressource', 'ressources') + ' sans eux)');
      b.addEventListener('click', function () { viderFiltres(); ecrireAdresse(false); rendre(); ui.main.focus(); });
      out.appendChild(el('p', null, b));
    }
    return out;
  }

  function rendreResultats() {
    var liste = selection();
    var main = ui.main;
    O.vider(main);
    /* T325 : pendant une recherche, la carte de la notion nommée vient d'abord et la rangée se replie
       (sur téléphone, elle repousserait les résultats d'un écran entier) */
    var rangee = rangeeCles();
    var carte = carteRecherche();
    if (rangee && etat.q) {
      rangee = el('details', { class: 'nc-repli', open: repliOuvert ? true : null }, [
        el('summary', null, 'Les notions clés par niveau (' + NC.listes.map(function (x) { return NC.nomNiveau(x.niveau); }).join(', ') + ')'), rangee]);
    }
    if (rangee && etat.q) rangee.addEventListener('toggle', function () { repliOuvert = rangee.open; });
    if (carte && etat.q) main.appendChild(carte);
    if (rangee) main.appendChild(rangee);
    main.appendChild(el('h2', { class: 'invisible' }, 'Résultats'));
    main.appendChild(outilsResultats(liste.length));
    var p = puces();
    if (p) main.appendChild(p);
    if (carte && !etat.q) main.appendChild(carte);
    var brut = resultat && resultat.brut;
    if (brut && brut.corrections.length && liste.length) {
      main.appendChild(el('p', { class: 'note' }, brut.corrections.map(function (c) {
        return 'Mot introuvable : « ' + c.de + ' » ; résultats pour « ' + c.vers + ' ».';
      }).join(' ')));
    }
    if (brut && brut.partiel && liste.length) {
      main.appendChild(el('p', { class: 'note' }, 'Aucune ressource ne contient tous les mots : voici celles qui en contiennent une partie.'));
    }
    if (liste.length) {
      var inconnues = valeursInconnues();
      if (inconnues.length) main.appendChild(avisInconnues(inconnues, 'note'));
    }
    if (etat.q && textes.etat === 'erreur') {
      main.appendChild(el('p', { class: 'note' }, 'La recherche dans le texte des documents n\'est pas disponible pour le moment (' + textes.erreur + ').'));
    }
    if (!liste.length) {
      var sans = nbFiltresActifs() ? fiches.filter(function (f) { return !resultat || resultat.parId[f.id]; }).length : 0;
      main.appendChild(blocVide(sans));
    } else if (vueEffective() === 'etapes') {
      main.appendChild(vueEtapes(liste));
    } else {
      var montrees = liste.slice(0, etat.nombre);
      if (etat.vue === 'cartes') {
        main.appendChild(el('ul', { class: 'noeuds cartes' }, montrees.map(blocCarte)));
      } else {
        main.appendChild(el('ul', { class: 'ressources resultats' }, montrees.map(blocListe)));
      }
      if (liste.length > montrees.length) {
        var reste = liste.length - montrees.length;
        var b = el('button', { type: 'button', class: 'plus' }, 'Afficher ' + Math.min(PAR_PAGE, reste) + ' de plus (' + reste + ' restantes)');
        b.addEventListener('click', function () {
          etat.nombre += PAR_PAGE;
          rendre();
          var items = ui.main.querySelectorAll('.res > .titre, .carte .titre');
          if (items[montrees.length]) items[montrees.length].focus();
        });
        main.appendChild(b);
      }
    }
    ui.statut.textContent = etat.q ? O.pluriel(liste.length, 'ressource trouvée', 'ressources trouvées') : '';
  }

  /* ── La fiche complète ──────────────────────────────────────── */

  function ouvrirFiche(id) {
    etat.r = id;
    ecrireAdresse(true);
    rendre();
    window.scrollTo(0, 0);
    if (ui.main) ui.main.focus();
  }

  function fermerFiche() {
    etat.r = '';
    ecrireAdresse(true);
    rendre();
    if (ui.main) ui.main.focus();
  }

  function ligne(dl, terme, valeur) {
    if (valeur == null || valeur === '' || (Array.isArray(valeur) && !valeur.length)) return;
    var dd = el('dd');
    (Array.isArray(valeur) ? valeur : [valeur]).forEach(function (v, i) {
      if (i) dd.appendChild(document.createTextNode(', '));
      dd.appendChild(typeof v === 'object' ? v : document.createTextNode(v));
    });
    dl.appendChild(el('div', { class: 'synthese-ligne' }, [el('dt', null, terme), dd]));
  }

  /* Un lien qui applique un filtre (programme, notion…) */
  function lienFiltre(F, v, texte) {
    var garde = { filtres: etat.filtres, sans: etat.sans, r: etat.r, q: etat.q };
    viderFiltres(); etat.filtres[F] = [v]; etat.r = ''; etat.q = '';
    var href = location.pathname + requeteAdresse();
    etat.filtres = garde.filtres; etat.sans = garde.sans; etat.r = garde.r; etat.q = garde.q;
    var a = el('a', { href: href }, texte);
    a.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
      e.preventDefault();
      viderFiltres(); etat.filtres[F] = [v]; etat.r = ''; etat.q = ''; ui.input.value = '';
      chercher();
      ecrireAdresse(true);
      rendre();
      ui.main.focus();
    });
    return a;
  }

  function placements(id) {
    var out = [];
    var v = bib.vitrine;
    if (!v) return out;
    (v.rubriques || []).forEach(function (rub) {
      (rub.sections || []).forEach(function (s) {
        var ici = (s.ressources || []).indexOf(id) >= 0 ||
          (s.sous_sections || []).some(function (ss) { return (ss.ressources || []).indexOf(id) >= 0; });
        if (!ici) return;
        var titre = s.titre || (refs.noeuds[s.programme] ? refs.noeuds[s.programme].intitule : s.id || '');
        var r = O.ordreRubriques().filter(function (x) { return x.id === rub.id; })[0];
        out.push(el('a', { href: r ? O.urlRubrique(r) : O.racine + rub.id + '/' }, (r ? r.nom : rub.id) + ', ' + titre));
      });
    });
    return out;
  }

  function criteres(objet, liste, valeur, champ) {
    var entree = refs.valeurs[liste] && refs.valeurs[liste][valeur];
    var crit = (entree && entree[champ]) || [];
    var ul = el('ul', { class: 'criteres' });
    crit.forEach(function (c) {
      var ok = objet[c.id] === true;
      ul.appendChild(el('li', { class: ok ? 'oui' : 'non' }, [
        el('span', { class: 'marque-critere', 'aria-hidden': 'true' }, ok ? '✓' : '✗'),
        el('span', { class: 'invisible' }, ok ? 'Oui : ' : 'Non : '),
        c.libelle
      ]));
    });
    return ul;
  }

  function sourcesDe(ids) {
    var srcs = (bib.referentiels.notions.sources || []);
    return ids.map(function (sid) {
      var s = srcs.filter(function (x) { return x.id === sid; })[0];
      if (!s) return sid;
      var ref = s.reference.split('.')[0];
      return s.url ? el('a', { href: s.url, rel: 'noopener', target: '_blank' }, ref) : ref;
    });
  }

  function rendreFiche() {
    var f = parId[etat.r];
    var main = ui.main;
    O.vider(main);
    var retour = el('a', { class: 'retour', href: location.pathname + requeteAdresse('r') }, '← Retour aux résultats');
    retour.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
      e.preventDefault();
      fermerFiche();
    });
    main.appendChild(retour);
    if (!f) {
      document.title = 'Ressource introuvable – Bibliothèque – ' + O.titreSite();
      main.appendChild(el('h2', null, 'Ressource introuvable'));
      main.appendChild(el('p', { class: 'vide' }, 'Aucune ressource « ' + etat.r + ' » dans la bibliothèque : elle a peut-être été renommée, retirée ou cachée.'));
      return;
    }
    document.title = f.titre + ' – Bibliothèque – ' + O.titreSite();
    var r = resultat && resultat.parId[f.id];
    var t = r && r.trouves;
    var art = el('article', { class: 'fiche-complete' });
    var h = el('h2', { class: 'fiche-titre' });
    h.appendChild(surligne(f.titre, t));
    art.appendChild(h);
    if (f.accroche) { var acc = el('p', { class: 'chapo' }); acc.appendChild(surligne(f.accroche, t)); art.appendChild(acc); }
    var d = principal(f), info = infoDocument(d);
    if (info) art.appendChild(el('p', { class: 'ouvrir' }, O.lienVers(info, 'Ouvrir : ' + (d.titre || libelle('roles', d.role)), 'bouton-ouvrir')));

    // Synthèse
    var dl = el('dl', { class: 'synthese' });
    ligne(dl, 'Enseignement', (f.enseignements || []).map(function (x) { return lienFiltre('ens', x, libelle('enseignements', x)); }));
    ligne(dl, 'Niveau', (f.niveaux || []).map(function (x) { return lienFiltre('niv', x, libelle('niveaux', x)); }));
    ligne(dl, 'Programme officiel', (f.programme || []).map(function (id) {
      var n = refs.noeuds[id];
      if (!n) return id;
      var p = refs.noeuds[n.programme];
      var th = n.niveau === 'contenu' ? refs.noeuds[n.parent] : null;
      return lienFiltre('prog', id, (p ? (p.court || p.intitule) + ' › ' : '') + (th ? (th.court || th.intitule) + ' › ' : '') + n.intitule);
    }));
    var notions = f.notions || {};
    [['travaillees', 'Notions travaillées'], ['prerequises', 'Notions prérequises']].forEach(function (x) {
      ligne(dl, x[1], (notions[x[0]] || []).map(function (nid) { return lienFiltre('notion', nid, refs.notions[nid] ? refs.notions[nid].libelle : nid); }));
    });
    if (NC) ligne(dl, 'Notions clés', (NC.clesDe[f.id] || []).map(function (c) {
      var k = NC.cle(c);
      return lienFiltre('cle', c, k.court + ' (' + NC.nomNiveau(k.liste.niveau) + ')');
    }));
    ligne(dl, 'Type', (f.types || []).map(function (x) { return lienFiltre('type', x, libelle('types', x)); }));
    ligne(dl, 'Modalités', (f.usages || []).filter(function (u) { return famille(u) === 'modalite'; }).map(function (x) { return libelle('usages', x); }));
    var pre = (f.usages || []).filter(function (u) { return famille(u) === 'prerequis'; });
    ligne(dl, 'Prérequis', pre.length ? pre.map(function (x) { return libelle('usages', x); }) : 'aucun');
    ligne(dl, 'Durée', f.duree);
    ligne(dl, 'Langages', (f.langages || []).map(function (x) { return libelle('langages', x); }));
    ligne(dl, 'Compétences Pix', (f.competences_pix || []).map(function (x) { return refs.pix[x] ? refs.pix[x].numero + ' ' + refs.pix[x].libelle : x; }));
    ligne(dl, 'Origine', f.origine ? libelle('origines', f.origine) : '');
    ligne(dl, 'Autrices et auteurs', (f.auteurs || []).map(function (a) {
      var t2 = a.nom + (a.role ? ' (' + a.role + ')' : '');
      return a.lien ? el('a', { href: a.lien, rel: 'noopener', target: '_blank' }, t2) : t2;
    }));
    ligne(dl, 'Licence', f.licence);
    var de = f.donnees_eleves || {};
    /* T315 : un détail qui commence par la réponse (« Non : rien n'est envoyé… », « Oui : … ») ne la redit pas
       après le début de la ligne (« aucune collecte : Non : … ») : on retire ce « Non » ou ce « Oui » de tête,
       seulement s'il est d'accord avec « collecte » (sinon la fiche se contredit, et la ligne le montre telle quelle). */
    var detail = String(de.detail || '').replace(de.collecte ? /^\s*oui\s*[:,;.]\s*/i : /^\s*non\s*[:,;.]\s*/i, '');
    ligne(dl, 'Données d\'élèves', (de.collecte ? (de.facultative ? 'collecte facultative' : 'oui') : 'aucune collecte')
      + (detail ? ' : ' + detail : ''));
    ligne(dl, 'Statut de la fiche', f.statut ? libelle('statuts', f.statut) : '');
    ligne(dl, 'Ajoutée le', (f.dates || {}).ajout ? new Date(f.dates.ajout + 'T12:00:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }) : '');
    ligne(dl, 'Sur le site', placements(f.id));
    art.appendChild(el('h3', null, 'En bref'));
    art.appendChild(dl);

    // Documents
    art.appendChild(el('h3', null, f.documents.length > 1 ? 'Les ' + f.documents.length + ' documents' : 'Le document'));
    var ul = el('ul', { class: 'documents' });
    f.documents.forEach(function (doc) {
      var i2 = infoDocument(doc);
      var titre = doc.titre || libelle('roles', doc.role);
      ul.appendChild(el('li', null, [
        i2 ? O.lienVers(i2, titre) : titre,
        ' ', el('span', { class: 'type' }, '(' + [libelle('roles', doc.role), libelle('formats', doc.format), i2 && !i2.interne ? i2.type : null]
          .filter(function (x, k, a) { return x && a.indexOf(x) === k; }).join(', ') + (doc.principal ? ', document principal' : '') + ')')
      ]));
    });
    art.appendChild(ul);

    if (f.presentation) { art.appendChild(el('h3', null, 'Présentation')); var pr = el('p'); pr.appendChild(texteRiche(f.presentation, t)); art.appendChild(pr); }
    if (f.objectif) { art.appendChild(el('h3', null, 'Objectif')); art.appendChild(el('p', null, texteRiche(f.objectif, t))); }
    if ((f.criteres_reussite || []).length) {
      art.appendChild(el('h3', null, 'Critères de réussite'));
      art.appendChild(el('ol', null, f.criteres_reussite.map(function (c) { return el('li', null, texteRiche(c, t)); })));
    }
    if (f.editeur_code) {
      art.appendChild(el('h3', null, 'L\'éditeur de code'));
      art.appendChild(criteres(f.editeur_code, 'usages', 'editeur-de-code', 'criteres'));
      if (f.editeur_code.remarque) art.appendChild(el('p', { class: 'petit' }, f.editeur_code.remarque));
    }
    if (f.td_en_ligne) {
      art.appendChild(el('h3', null, 'La page en ligne du TD'));
      art.appendChild(criteres(f.td_en_ligne, 'types', 'td', 'criteres_en_ligne'));
      if (f.td_en_ligne.remarque) art.appendChild(el('p', { class: 'petit' }, f.td_en_ligne.remarque));
    }

    // Difficultés connues des élèves, pour les notions travaillées (thésaurus)
    var diff = [];
    (notions.travaillees || []).forEach(function (nid) {
      var n = refs.notions[nid];
      (n && n.difficultes || []).forEach(function (x) { diff.push({ notion: n.libelle, d: x }); });
    });
    if (diff.length) {
      art.appendChild(el('h3', null, 'Difficultés connues des élèves'));
      art.appendChild(el('ul', { class: 'difficultes' }, diff.map(function (x) {
        return el('li', null, [el('strong', null, x.notion + ' : '), x.d.texte, x.d.precision ? ' (' + x.d.precision + ')' : '',
          el('span', { class: 'source' }, [' Source : '].concat(sourcesDe(x.d.sources).reduce(function (acc, s, i) {
            return acc.concat(i ? ['; ', s] : [s]);
          }, [])).concat(['.']))]);
      })));
    }

    if ((f.liees || []).length) {
      art.appendChild(el('h3', null, 'Ressources liées'));
      art.appendChild(el('ul', null, f.liees.map(function (l) {
        var g = parId[l.ressource];
        if (!g) return null;
        return el('li', null, [l.relation === 'suite-de' ? 'Fait suite à : ' : 'Voir aussi : ', lienFiche(g, g.titre)]);
      })));
    }
    if (f.credits) { art.appendChild(el('h3', null, 'Crédits')); art.appendChild(el('p', null, f.credits)); }
    /* T384 : « Quizz avec deux z partout » (décision de l'enseignant du 7/12) : les mots-clés techniques « quiz » et
       « cours-quiz », gardés dans les fiches pour la recherche, ne sont pas affichés */
    var motsAffiches = (f.mots_cles || []).filter(function (m) { return MOTS_NON_AFFICHES.indexOf(R.normaliser(m)) < 0; });
    if (motsAffiches.length) {
      art.appendChild(el('p', { class: 'tags' }, motsAffiches.map(function (m) { return el('span', null, m); })));
    }
    main.appendChild(art);
  }

  /* ── Ensemble ───────────────────────────────────────────────── */

  function rendre() {
    if (!bib) return;
    rendreFiltres();
    if (etat.r) {
      rendreFiche();
    } else {
      document.title = (etat.q ? '« ' + etat.q + ' » – ' : '') + 'Bibliothèque – ' + O.titreSite();
      rendreResultats();
    }
  }

  function alerte(titre, texte) {
    O.vider(ui.alerte);
    ui.alerte.appendChild(el('div', { class: 'alerte', role: 'alert' }, [
      el('p', null, el('strong', null, titre)), el('p', { class: 'petit' }, texte)
    ]));
  }

  function demarrer(donnees) {
    bib = donnees;
    refs = R.references(bib.referentiels);
    index = new R.Index({ notions: bib.referentiels.notions });
    index.ajouterSynonymes(R.groupesSynonymes(bib.referentiels));
    fiches = bib.ressources || [];
    parId = {};
    fiches.forEach(function (f) {
      parId[f.id] = f;
      index.ajouter(f.id, R.champsFiche(f, refs), f.notions);
    });
    index.preparer();
    fiches.forEach(deriver);
    if (window.NotionsCles && bib.referentiels.notions_cles) NC = window.NotionsCles.preparer(bib);
    definirFiltres();
    pertinence = new R.Pertinence(fiches, FILTRES);
    lireAdresse();
    ui.input.value = etat.q;
    ui.nbBandeau.textContent = O.pluriel(fiches.length, 'ressource', 'ressources');
    ui.nbBandeau.hidden = false;
    ui.chapo.textContent = O.pluriel(fiches.length, 'ressource', 'ressources') + ' de SNT, de NSI et pour la classe, avec leurs documents. '
      + 'Cherchez un mot ou une notion (' + guillemets('boucle') + ' trouve aussi for et while), puis affinez avec les filtres. ';
    /* T116 : les exercices du bac NSI par chapitre, sur leur propre page */
    ui.chapo.appendChild(el('a', { href: O.racine + 'bibliotheque/annales/' + (O.surDisque ? 'index.html' : '') }, 'Annales du bac NSI par notion'));
    ui.chapo.appendChild(document.createTextNode('.'));
    chercher();
    rendre();
    window.addEventListener('popstate', function () {
      lireAdresse();
      ui.input.value = etat.q;
      chercher();
      rendre();
    });
  }

  window.pageBibliotheque = function (racine, outils) {
    O = outils;
    try {
      construire(racine);
    } catch (e) {
      if (window.console) console.error(e);
      return;
    }
    if (O.surDisque) {
      alerte('La bibliothèque a besoin d\'un petit serveur', 'Ouverte depuis le disque, la page ne peut pas lire ses données. '
        + 'Lancer « python3 scripts/construire_bibliotheque.py » puis « python3 -m http.server » à la racine du dépôt, '
        + 'et ouvrir http://localhost:8000/bibliotheque/.');
      return;
    }
    ui.main.appendChild(el('p', { class: 'vide' }, 'Chargement de la bibliothèque…'));
    fetch(O.racine + 'donnees/bibliotheque.json').then(function (r) {
      if (!r.ok) throw new Error(r.status === 404 ? 'fichier introuvable' : 'code ' + r.status);
      return r.json();
    }).then(function (donnees) {
      if (!donnees || !Array.isArray(donnees.ressources) || !donnees.referentiels) throw new Error('contenu inattendu');
      demarrer(donnees);
    }).catch(function (e) {
      O.vider(ui.main);
      alerte('La bibliothèque n\'a pas pu se charger', 'Le fichier donnees/bibliotheque.json n\'a pas pu être lu ('
        + (e && e.message || e) + '). Il est construit à chaque publication par le workflow « Publier le site » ; '
        + 'sur un ordinateur, lancer « python3 scripts/construire_bibliotheque.py » à la racine du dépôt.');
      if (window.console) console.error(e);
    });
  };
})();
