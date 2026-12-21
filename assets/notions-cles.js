/* ═══════════════════════════════════════════════════════════════
   Les notions clés (T171, prototype ; T325, reprise) : la liste courte
   des notions mises en avant par niveau (en terminale, celles des sujets du bac),
   lue dans donnees/referentiels/notions-cles.json (copiée dans
   bibliotheque.json, « referentiels.notions_cles »).

   - qui relève de quelle notion clé (ses notions travaillées, avec
     les notions plus étroites du thésaurus ; en seconde, aussi son
     programme) ;
   - à quelle étape d'une séquence une ressource se range, tant que
     les séquences ne sont pas publiées : une proposition déduite de
     son type et de ses mots-clés (types de T307 compris : Quizz,
     QCM Pronote, Escape game) ;
   - ce qu'une recherche nomme : un niveau (« terminale »), une
     notion clé (« arbre binaire de recherche » → ABR), « type bac » ;
   - la rangée de pastilles, commune à la bibliothèque et aux pages
     de niveau.

   Le style est sobre et injecté ici (fichier de l'Architecte), avec
   les variables de la charte (assets/signal-commun.css) : à reprendre
   par le Designer dans assets/style.css s'il le souhaite.
   Node : module.exports, pour les tests (scripts/tests/test_notions_cles.js).
   ═══════════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  /* ── Outils ─────────────────────────────────────────────────── */

  /* Les accents combinants (U+0300 à U+036F), écrits par leur code (CLAUDE.md, § 4) */
  var DIACRITIQUES = new RegExp('[' + String.fromCharCode(0x300) + '-' + String.fromCharCode(0x36f) + ']', 'g');

  function normaliser(t) {
    return String(t || '').normalize('NFD').replace(DIACRITIQUES, '').toLowerCase()
      .replace(/[œ]/g, 'oe').replace(/[^a-z0-9]+/g, ' ').trim();
  }

  /* Un mot sans son pluriel simple (arbres → arbre, réseaux → reseau) */
  function singulier(m) {
    if (m.length > 4 && /aux$/.test(m)) return m.slice(0, -3) + 'al';
    if (m.length > 3 && /[sx]$/.test(m) && !/ss$/.test(m)) return m.slice(0, -1);
    return m;
  }

  function mots(t) {
    return normaliser(t).split(' ').filter(Boolean).map(singulier);
  }

  /* ── Préparer : index des notions clés à partir de bibliotheque.json ── */

  function Cles(bib) {
    var refs = bib.referentiels || {};
    var nc = refs.notions_cles || { listes: [] };
    var self = this;
    this.listes = nc.listes || [];
    this.parListe = {};
    this.parCle = {};            // « terminale:arbres » → notion clé (avec sa liste)
    this.etroites = {};          // id → notions plus étroites
    this.notions = {};
    ((refs.notions || {}).notions || []).forEach(function (n) {
      self.notions[n.id] = n;
      (n.plus_larges || []).forEach(function (p) { (self.etroites[p] = self.etroites[p] || []).push(n.id); });
    });
    this.parentProg = {};
    (refs.programmes || []).forEach(function (p) {
      (p.themes || []).forEach(function (t) {
        self.parentProg[t.id] = p.id;
        (t.contenus || []).forEach(function (c) { self.parentProg[c.id] = t.id; });
      });
    });
    this.listes.forEach(function (L) {
      self.parListe[L.id] = L;
      (L.notions_cles || []).forEach(function (k) {
        k.liste = L;
        k.cle = L.id + ':' + k.id;
        k.fines = {};
        (k.notions || []).forEach(function (nid) { self.descendance(nid).forEach(function (d) { k.fines[d] = true; }); });
        k.progs = {};
        (k.programme || []).forEach(function (p) { k.progs[p] = true; });
        self.parCle[k.cle] = k;
      });
    });
    this.membres = {};           // cle → [id de fiche]
    this.clesDe = {};            // id de fiche → [cle]
  }

  Cles.prototype.descendance = function (id) {
    var out = [], vus = {}, self = this;
    (function aller(x) {
      if (vus[x]) return;
      vus[x] = true;
      out.push(x);
      (self.etroites[x] || []).forEach(aller);
    })(id);
    return out;
  };

  Cles.prototype.ascendanceProg = function (id) {
    var out = [];
    while (id) { out.push(id); id = this.parentProg[id]; }
    return out;
  };

  /* Une fiche relève-t-elle de la notion clé k ? */
  Cles.prototype.relevede = function (f, k) {
    if ((f.niveaux || []).indexOf(k.liste.niveau) < 0) return false;
    if (k.liste.enseignement && (f.enseignements || []).indexOf(k.liste.enseignement) < 0 &&
        (f.enseignements || []).indexOf('transversal') < 0) return false;
    var tr = (f.notions || {}).travaillees || [];
    for (var i = 0; i < tr.length; i++) if (k.fines[tr[i]]) return true;
    if (k.liste.par_programme) {
      var self = this;
      return (f.programme || []).some(function (p) {
        return self.ascendanceProg(p).some(function (a) { return k.progs[a]; });
      });
    }
    return false;
  };

  Cles.prototype.ajouterFiches = function (fiches) {
    var self = this;
    fiches.forEach(function (f) {
      self.clesDe[f.id] = [];
      Object.keys(self.parCle).forEach(function (c) {
        if (self.relevede(f, self.parCle[c])) {
          (self.membres[c] = self.membres[c] || []).push(f.id);
          self.clesDe[f.id].push(c);
        }
      });
    });
    return this;
  };

  /* Le rang d'une notion clé : terminale, puis première, puis SNT, chacune dans l'ordre du programme (filtre de la bibliothèque) */
  Cles.prototype.rang = function (c) {
    if (!this._rangs) {
      var r = this._rangs = {}, i = 0;
      this.listes.forEach(function (L) { (L.notions_cles || []).forEach(function (k) { r[k.cle] = i++; }); });
    }
    return c in this._rangs ? this._rangs[c] : 9999;
  };

  Cles.prototype.liste = function (id) { return this.parListe[id] || null; };
  Cles.prototype.cle = function (c) { return this.parCle[c] || null; };
  Cles.prototype.nombre = function (c) { return (this.membres[c] || []).length; };

  /* La liste d'une rubrique (« nsi-terminale » → terminale) */
  Cles.prototype.listeDeRubrique = function (rub) {
    return this.listes.filter(function (L) { return L.rubrique === rub; })[0] || null;
  };

  /* ── Les étapes d'une séquence (proposition, en attendant les séquences de T153) ── */

  var ETAPES = {
    'cours-quiz': 'Cours-quizz', fiches: 'Fiches', td: 'TD', 'tp-activites': 'TP et activités',
    'td-bac': 'TD type bac', revisions: 'Réviser', controle: 'Contrôle',
    enseignant: 'Pour l\'enseignant·e', ailleurs: 'Ailleurs sur le web'
  };
  /* L'ordre des séquences de terminale (25/11), le même à chaque niveau (le cours-quizz en tête) ; une étape vide
     est dite en une ligne par la page, et « TD type bac » vide ne l'est qu'en terminale */
  var ORDRE = {
    terminale: ['cours-quiz', 'fiches', 'td', 'tp-activites', 'td-bac', 'revisions', 'controle']
  };

  function aMot(f, liste) {
    var m = (f.mots_cles || []).map(normaliser);
    return liste.some(function (x) { return m.indexOf(normaliser(x)) >= 0; });
  }

  /* L'étape d'une fiche : déduite de son type et de ses mots-clés. misEnAvant dit si la ressource peut être
     mise en avant à ce niveau (C13 : celles de l'enseignant et de ses collègues, et les exceptions du niveau,
     MISES_EN_AVANT d'assets/bibliotheque.js) ; les autres vont dans « Ailleurs sur le web ». */
  Cles.prototype.etape = function (f, misEnAvant) {
    var t = f.types || [], titre = normaliser(f.titre);
    function a(x) { return t.indexOf(x) >= 0; }
    if (!misEnAvant) return 'ailleurs';
    if (aMot(f, ['cours-quiz', 'cours-quizz']) || (a('quizz') && a('cours'))) return 'cours-quiz';
    if (aMot(f, ['type bac']) || /type bac/.test(titre)) return 'td-bac';
    if (a('qcm-pronote') || a('quizz')) return 'revisions';
    if ((a('exerciseur') || a('evaluation')) &&
        (aMot(f, ['QCM', 'Pronote', 'révision', 'révisions', 'quiz de révision']) || /revision/.test(titre))) return 'revisions';
    if (a('evaluation')) return 'controle';
    if (a('td')) return 'td';
    if (a('fiche') || a('cours')) return 'fiches';
    if (['tp', 'activite-debranchee', 'jeu', 'escape-game', 'projet', 'exerciseur'].some(a)) return 'tp-activites';
    return 'enseignant';
  };

  Cles.prototype.ETAPES = ETAPES;

  Cles.prototype.ordreEtapes = function (niveau) {
    return (ORDRE[niveau] || ORDRE.terminale).concat(['enseignant', 'ailleurs']);
  };

  /* ── Ce qu'une recherche nomme ──────────────────────────────── */

  var NIVEAUX = [
    { id: 'terminale', mots: ['terminale', 'tle'] },
    { id: 'premiere', mots: ['premiere', '1re', '1ere'] },
    { id: 'seconde', mots: ['seconde', '2de', 'snt'] }
  ];
  var BAC = [['type', 'bac'], ['sujet', 'de', 'bac'], ['sujet', 'bac'], ['annale'], ['bac']];
  var VIDES = { de: 1, du: 1, des: 1, la: 1, le: 1, les: 1, en: 1, sur: 1, pour: 1, un: 1, une: 1, d: 1, l: 1, et: 1, a: 1, au: 1, aux: 1,
    exercice: 1, exercices: 1, travailler: 1, quoi: 1, ressource: 1, ressources: 1 };

  var ARTICLES = { le: 1, la: 1, les: 1, l: 1 };

  /* Les libellés d'une notion clé : son texte court et son titre, et, pour chaque notion fine,
     son libellé et ses libellés alternatifs français (pas l'anglais : « root » n'est pas un arbre). */
  Cles.prototype.libelles = function (k) {
    if (k._libs) return k._libs;
    var self = this, out = [{ t: k.court, direct: true }, { t: k.libelle, direct: true }];
    Object.keys(k.fines).forEach(function (nid) {
      var n = self.notions[nid];
      if (!n) return;
      var direct = (k.notions || []).indexOf(nid) >= 0;   // une notion de la liste, pas une notion plus étroite
      out.push({ t: n.libelle, direct: direct });
      (n.alternatifs || []).forEach(function (a) { out.push({ t: a, direct: direct }); });
    });
    k._libs = out.map(function (x) {
      var m = mots(x.t);
      while (m.length > 1 && ARTICLES[m[0]]) m = m.slice(1);   // « Le Web » se trouve aussi par « web »
      return { m: m, direct: x.direct };
    }).filter(function (x) { return x.m.length; });
    return k._libs;
  };

  function trouver(suite, dans) {
    for (var i = 0; i + suite.length <= dans.length; i++) {
      var ok = true;
      for (var j = 0; j < suite.length; j++) if (dans[i + j] !== suite[j]) { ok = false; break; }
      if (ok) return i;
    }
    return -1;
  }

  /* « arbres terminale » → { niveaux: ['terminale'], cles: [terminale:arbres], reste: '' }.
     Une notion clé nommée l'est par sa plus longue expression ; entre deux notions de même longueur,
     on garde les deux. Les notions des listes du niveau nommé passent d'abord. */
  Cles.prototype.lire = function (q) {
    var m = mots(q), pris = m.map(function () { return false; });
    var niveaux = [], bac = false, self = this;
    NIVEAUX.forEach(function (N) {
      m.forEach(function (x, i) { if (N.mots.indexOf(x) >= 0) { pris[i] = true; if (niveaux.indexOf(N.id) < 0) niveaux.push(N.id); } });
    });
    BAC.forEach(function (s) {
      var i = trouver(s, m);
      if (i >= 0) { bac = true; for (var j = 0; j < s.length; j++) pris[i + j] = true; }
    });
    var libres = m.map(function (x, i) { return pris[i] ? null : x; });
    /* La plus longue expression gagne ; à longueur égale, une notion nommée directement par la notion clé
       (« ABR » pour ABR) passe avant une notion héritée d'une notion plus large (« ABR » sous Arbres). */
    var meilleurs = [], rang = [0, 0], place = null;
    Object.keys(this.parCle).forEach(function (c) {
      var k = self.parCle[c];
      self.libelles(k).forEach(function (lib) {
        var i = trouver(lib.m, libres);
        if (i < 0) return;
        var r = [lib.m.length, lib.direct ? 1 : 0];
        if (r[0] > rang[0] || (r[0] === rang[0] && r[1] > rang[1])) { rang = r; meilleurs = [c]; place = [i, lib.m.length]; }
        else if (r[0] === rang[0] && r[1] === rang[1] && meilleurs.indexOf(c) < 0) meilleurs.push(c);
      });
    });
    if (place) for (var j = 0; j < place[1]; j++) pris[place[0] + j] = true;
    if (niveaux.length) {
      var aNiveau = meilleurs.filter(function (c) { return niveaux.indexOf(self.parCle[c].liste.niveau) >= 0; });
      if (aNiveau.length) meilleurs = aNiveau;
    }
    var reste = m.filter(function (x, i) { return !pris[i] && !VIDES[x]; });
    return { niveaux: niveaux, bac: bac, cles: meilleurs, reste: reste.join(' '), complet: !reste.length };
  };

  /* La requête sans ses mots de niveau (« arbres terminale » → « arbres ») ; la requête entière si elle n'a que cela */
  function estNiveau(w) {
    var m = mots(w);
    return m.length === 1 && NIVEAUX.some(function (N) { return N.mots.indexOf(m[0]) >= 0; });
  }

  Cles.prototype.sansNiveaux = function (q) {
    var garde = String(q || '').split(/\s+/).filter(function (w) { return !estNiveau(w); }).join(' ').trim();
    return garde || String(q || '').trim();
  };

  /* Les mots de niveau d'une requête, tels qu'écrits */
  Cles.prototype.motsDeNiveau = function (q) {
    return String(q || '').split(/\s+/).filter(estNiveau);
  };

  /* Le nom court d'un niveau, pour une pastille ou une puce */
  Cles.prototype.nomNiveau = function (niveau) {
    return { terminale: 'Terminale', premiere: 'Première', seconde: 'SNT' }[niveau] || niveau;
  };

  /* ── La rangée de pastilles ─────────────────────────────────── */

  var STYLE = [
    '.nc-rangee { margin: 0 0 1.2rem; padding: .7rem .8rem .8rem; border: var(--td-trait-ep, 2px) solid var(--td-encre); background: var(--td-panneau); }',
    '.nc-tete { display: flex; flex-wrap: wrap; align-items: baseline; gap: .3rem .8rem; margin: 0 0 .55rem; }',
    '.nc-titre { margin: 0; font: 400 1.05rem/1.2 var(--td-titres); letter-spacing: .04em; text-transform: uppercase; }',
    '.nc-aide { margin: 0; font-size: .85rem; color: var(--td-encre-douce); }',
    '.nc-niveaux { margin-left: auto; }',
    '.nc-pastilles { display: flex; flex-wrap: wrap; gap: .45rem; margin: 0; padding: 0; list-style: none; }',
    '.nc-pastille { display: inline-flex; align-items: baseline; gap: .35rem; min-height: 2.25rem; padding: .35rem .65rem;',
    '  border: 1px solid var(--td-encre); background: var(--td-fond); color: var(--td-encre); text-decoration: none;',
    '  font: 700 .95rem/1.2 var(--td-texte); cursor: pointer; }',
    '.nc-pastille:hover { box-shadow: 3px 3px 0 var(--td-neon-1); }',
    '.nc-pastille:focus-visible { outline: 3px solid var(--td-focus); outline-offset: 2px; }',
    /* une pastille sans ressource (T404) : en pointillés ; choisie, elle prend les couleurs de la pastille active (règle suivante) */
    '.nc-pastille.nc-vide { border: 2px dashed var(--td-encre-douce); padding: calc(.35rem - 1px) calc(.65rem - 1px); font-weight: 400; color: var(--td-encre-douce); }',
    '.nc-pastille[aria-current="true"], .nc-pastille[aria-pressed="true"] { background: var(--td-principal-fond); color: var(--td-principal-encre); box-shadow: 3px 3px 0 var(--td-neon-2); }',
    '.nc-pastille .nc-nb { font: 400 .78rem/1 var(--td-mono); }',
    '.nc-pastille[aria-current="true"] .nc-nb, .nc-pastille[aria-pressed="true"] .nc-nb { color: inherit; }',
    '.nc-autres { margin-top: .5rem; }',
    '.nc-autres > summary { cursor: pointer; font-size: .9rem; width: max-content; max-width: 100%; }',
    '.nc-autres[open] > summary { margin-bottom: .45rem; }',
    '.nc-carte { margin: 0 0 1rem; padding: .7rem .8rem; border: 1px solid var(--td-encre); border-left: 6px solid var(--td-accent); background: var(--td-info-fond); }',
    '.nc-carte p { margin: 0 0 .3rem; }',
    '.nc-carte .nc-carte-titre { font-weight: 700; font-size: 1.05rem; }',
    '.nc-carte .nc-carte-titre a { color: var(--td-accent); }',
    '.nc-etapes { margin: 0; padding: 0; list-style: none; }',
    '.nc-etape { margin: 0 0 1.3rem; }',
    '.nc-etape > h3 { margin: 0 0 .35rem; padding-bottom: .2rem; border-bottom: 2px solid var(--td-encre); font: 400 1.05rem/1.2 var(--td-titres); letter-spacing: .04em; text-transform: uppercase; }',
    '.nc-etape > h3 .nc-nb { font: 400 .8rem/1 var(--td-mono); text-transform: none; letter-spacing: 0; color: var(--td-encre-douce); }',
    '.nc-etape ul { margin: 0; padding: 0; list-style: none; }',
    '.nc-etape li { padding: .45rem 0; border-bottom: 1px solid var(--td-trait); }',
    '.nc-etape li:last-child { border-bottom: 0; }',
    '.nc-etape li .titre { font-weight: 700; }',
    '.nc-etape li p { margin: .15rem 0 0; font-size: .92rem; }',
    '.nc-repli { margin: 0 0 1rem; }',
    '.nc-repli > summary { cursor: pointer; width: max-content; max-width: 100%; padding: .2rem 0; font-weight: 700; }',
    '.nc-repli[open] > summary { margin-bottom: .5rem; }',
    '.nc-repli > summary:focus-visible { outline: 3px solid var(--td-focus); outline-offset: 2px; }',
    '.nc-vides { margin: 0 0 1.1rem; padding: .4rem .6rem; border: 1px dashed var(--td-trait); font-size: .92rem; }',
    '.nc-etape.nc-secondaire > h3 { border-bottom-width: 1px; }',
    '.nc-bac { margin: 0 0 1.3rem; padding: .7rem .8rem; border: var(--td-trait-ep, 2px) solid var(--td-encre); box-shadow: 4px 4px 0 var(--td-neon-3); background: var(--td-fond); }',
    '.nc-bac p { margin: 0 0 .25rem; }',
    '.nc-entete { margin: 0 0 1rem; }',
    '.nc-entete h2 { margin: 0 0 .2rem; }',
    '.nc-entete p { margin: 0 0 .3rem; }',
    '.nc-fines { font-size: .88rem; color: var(--td-encre-douce); }',
    '@media (max-width: 600px) { .nc-niveaux { margin-left: 0; } .nc-pastille { font-size: .9rem; } }'
  ].join('\n');

  function injecterStyle(doc) {
    if (!doc || doc.getElementById('nc-style')) return;
    var s = doc.createElement('style');
    s.id = 'nc-style';
    s.textContent = STYLE;
    doc.head.appendChild(s);
  }

  /* La rangée d'une liste. options : el (de site.js), liste, active (cle), lien(k) → adresse,
     clic(k, evt) facultatif, niveaux (bouton de choix de la liste) */
  Cles.prototype.rangee = function (o) {
    var el = o.el, self = this, L = o.liste;
    injecterStyle(global.document);
    var idTitre = 'nc-titre-' + L.id;
    var nav = el('nav', { class: 'nc-rangee', 'aria-labelledby': idTitre });
    var ks = L.notions_cles || [];
    /* T404 (choix de l'enseignant du 14/12) : une notion sans ressource garde sa pastille, en pointillés, avec 0 ;
       la légende le dit en mots, pour qui ne voit pas la forme */
    var aVide = ks.some(function (k) { return !self.nombre(k.cle); });
    var tete = el('div', { class: 'nc-tete' }, [
      el('h2', { class: 'nc-titre', id: idTitre }, L.titre + (o.avecNiveau ? ' · ' + o.nomNiveau : '')),
      /* T325 : le chiffre d'une pastille compte toute la bibliothèque, pas seulement la vitrine de la page de niveau */
      el('p', { class: 'nc-aide' }, (L.aide ? L.aide + ' ' : '') + 'Le chiffre compte les ressources de la bibliothèque' +
        (aVide ? String.fromCharCode(0xA0) + '; en pointillés, une notion sans ressource pour l\'instant.' : '.'))
    ]);
    if (o.choixNiveaux) tete.appendChild(o.choixNiveaux);
    nav.appendChild(tete);
    function pastilles(ks) {
      var ul = el('ul', { class: 'nc-pastilles' });
      ks.forEach(function (k) {
        var n = self.nombre(k.cle);
        var actif = o.active === k.cle;
        /* T384 (WCAG 2.5.3, suite A3 de T366) : le nom accessible commence par le texte visible de la pastille */
        var nom = normaliser(k.libelle).indexOf(normaliser(k.court)) === 0 ? k.libelle : k.court + ' (' + k.libelle + ')';
        var titre = nom + ' : ' + (n ? n + ' ressource' + (n > 1 ? 's' : '') : 'aucune ressource pour l\'instant') +
          (k.bac ? ', ' + k.bac + ' exercice' + (k.bac > 1 ? 's' : '') + ' du bac' : '');
        var a = el('a', {
          class: 'nc-pastille' + (n ? '' : ' nc-vide'), href: o.lien(k), title: titre,
          'aria-current': actif ? 'true' : null, 'aria-label': titre
        }, [k.court, el('span', { class: 'nc-nb', 'aria-hidden': 'true' }, String(n))]);
        if (o.clic) a.addEventListener('click', function (e) {
          if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
          e.preventDefault();
          o.clic(k);
        });
        ul.appendChild(el('li', null, a));
      });
      return ul;
    }
    nav.appendChild(pastilles(ks.filter(function (k) { return !k.repli; })));
    var replies = ks.filter(function (k) { return k.repli; });
    if (replies.length) {
      var ouvert = replies.some(function (k) { return k.cle === o.active; });
      nav.appendChild(el('details', { class: 'nc-autres', open: ouvert ? true : null }, [
        el('summary', null, 'Autres notions du programme (' + replies.length + ')'),
        pastilles(replies)
      ]));
    }
    return nav;
  };

  var NotionsCles = {
    Cles: Cles, normaliser: normaliser, mots: mots, ETAPES: ETAPES, injecterStyle: injecterStyle,
    preparer: function (bib) { return new Cles(bib).ajouterFiches(bib.ressources || []); }
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = NotionsCles;
  else global.NotionsCles = NotionsCles;
})(typeof window !== 'undefined' ? window : this);
