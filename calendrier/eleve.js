/* Calendrier des vacances : la page élève.
   Fonctions de la base : cv_calendrier_par_code, cv_inscription, cv_connexion, cv_rejoindre,
   cv_reprise, cv_calendrier, cv_resultat, cv_classe, cv_deconnexion, cv_effacer_moi.
   Ce que garde l'appareil (localStorage, clés « cv: ») : la session, la partie en cours, les
   résultats pas encore reçus par la base (envoi différé), le calendrier choisi et « code noté ».
   Tout est rattaché à l'élève par une empreinte de son code (jamais le code lui-même, sauf dans
   la session), et tout a une échéance : 1 jour après l'écriture, ou 30 jours si « C'est mon
   téléphone » est coché. Après l'échéance, rien n'est plus lu, et tout est effacé à l'ouverture
   suivante de la page. Un résultat n'est envoyé qu'avec la session de l'élève qui l'a produit.
   T294 (vacances_0003) : quand le réglage du site COMPTE_COMMUN_CODE_DANS (reglages.js) contient
   « vacances », la page se branche sur le compte commun : on entre avec le code de sa planque
   (cv_entrer_commun, par assets/compte-commun.js, qui garde le jeton de la planque), on y voit son
   avatar, la base annonce les gains (crédits, hauts faits) ; un ancien code du Calendrier marche
   encore et se relie (cv_relier_planque) ; « Jouer sans compte » (cv_calendrier_sans_compte) ne
   garde rien, ni en ligne ni sur l'appareil. Sans ce réglage, la page est celle d'avant, mot pour mot.
   LES INVARIANTS DE L'APPAREIL (T298, après le quatrième tour du Gardien T299), avec le réglage « vacances » ;
   sans lui, la page est celle d'avant, mot pour mot. Ils sont tenus par construction :
   - I1. Une session du Calendrier reliée à une planque (entrée par la planque, ou code relié, quel que soit le chemin
     du lien) ne vit sur l'appareil que tant que CETTE planque y est ouverte (même marque : CompteCommun.qui().marque,
     une empreinte du jeton). Planque fermée, expirée, absente de cet onglet, ou différente : la session est abandonnée
     (fermée en base et sur l'appareil) avant tout affichage. Un code relié tapé ici n'ouvre pas de session : on entre
     par sa planque. Pas de planque ouverte, pas de calendrier relié.
   - I2. Le Calendrier n'affiche jamais le code d'un compte que la base dit relié (ce code ouvre la planque) : il la
     consulte juste avant de montrer un code (« Mon compte », « Voici ton code »), même dans une page restée ouverte. Un
     code déjà affiché reste à l'écran jusqu'au retour au premier plan ou au geste suivant : c'est l'onglet laissé
     ouvert, dit dans le risque (calendrier/supabase/LISEZMOI.md). Le code d'un ancien compte non relié n'est montré
     qu'à la session qui lui est accordée.
   - I3. L'intention de relier (« Aller à ma planque » depuis « Relier à ma planque ») est consommée au premier retour
     de cette session, relié ou non, question ouverte ou non.
   - I4. Rien d'une session non accordée n'est dessiné, lu ni atteignable : la question « Relier … ? » s'ouvre sur un
     fond neutre, page inerte ; aucune session ne se relie sans que la personne présente retape le code.
   - I5. Sans « C'est mon téléphone », toute session (planque ou code) vit dans l'onglet seulement, un jour au plus.
   Où ils sont tenus : sessionAccordee() est le SEUL endroit qui décide (I1, I4) ; afficher(), ouvrirFeuille(),
   jouer(), calendrier(), compte() et reverifier() le consultent avant tout rendu, et abandonnent la session sinon ;
   codeAffichable() est le SEUL endroit qui donne un code à afficher (I2), et seulement sur une réponse fraîche de la
   base (avecCodeVerifie : cv_reprise juste avant ; relié ou injoignable : pas de code) ; l'attente n'a aucun bouton ; demarrer() consomme l'intention (I3) ;
   garderSession() choisit l'onglet ou le navigateur (I5). Table des états : calendrier/supabase/LISEZMOI.md.
   Essai : scripts/tests/test_calendrier_invariants.py (toutes les combinaisons). */
(function () {
  "use strict";
  var CV = window.CV, esc = CV.esc, racine = document.getElementById("app");
  var UN_JOUR = 86400000, TRENTE_JOURS = 30 * UN_JOUR;
  var params = new URLSearchParams(location.search);
  var codeLien = (params.get("c") || params.get("classe") || "").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 4);
  menage();
  var session = lireSession(), etatCal = null, calId = null, banques = {}, jeu = null, minuterie = null;
  if (session) calId = repris(cleEleve("calendrier"), null);

  // ------------------------------------------------------------ T294 : le compte commun (la planque)
  // Branché seulement si le site le dit (COMPTE_COMMUN_CODE_DANS contient « vacances », jour du collage
  // de vacances_0003) et que le module du compte commun est là, en service. Sinon : la page d'avant.
  var CC = window.CompteCommun || null, BRANCHE = brancher(), sansCompte = null, avatarFiche = null, derniersGains = null;
  function brancher() {
    try {
      var r = window.CV_SITE || {}, dans = r.COMPTE_COMMUN_CODE_DANS;
      if (!CC || !CV.enLigne || r.COMPTE_COMMUN_EN_LIGNE !== true || !Array.isArray(dans) || dans.indexOf("vacances") < 0) return false;
      CC.configurer(r);
      return CC.mode() === "supabase" && !!CC.calendrier;
    } catch (e) { return false; }
  }
  function lienPlanque() { return CC.lienPlanque(location.href); }
  // ce qui reste ouvert sur l'appareil : les mots de la planque et de QuizzNSI. Une fois entré·e, c'est la session du
  // Calendrier qui le dit (gardée dans l'onglet ou dans le navigateur, comme la planque) ; avant, celle de la planque.
  function phraseAppareil() {
    var dansNavigateur = session && (session.planque || session.relie) ? !session.onglet : !!(CC.qui() || {}).appareil;
    return dansNavigateur ? "Tu restes connecté·e dans ce navigateur." : "Tu es connecté·e dans cet onglet seulement.";
  }
  // les gains annoncés par la base : sobres, sans total ni comparaison. T298 : les crédits des cases et ceux de chaque
  // haut fait à part (« +5 crédits pour ta case. », « Haut fait : Première case (+20 crédits). »), d'après le
  // catalogue public (CompteCommun.calendrier.creditsDesHautsFaits) ; sans lui, une seule ligne, haut fait compris.
  var creditsHF = null, attenteHF = Promise.resolve();
  function lignesGains(g) {
    if (!g) return "";
    var l = [], hf = g.hauts_faits || [], parHF = 0, connus = !!creditsHF;
    hf.forEach(function (h) { if (creditsHF && typeof creditsHF[h.id] === "number") parHF += creditsHF[h.id]; else connus = false; });
    var parCases = (g.credits || 0) - (connus ? parHF : 0);
    if (!hf.length || (connus && parCases >= 0)) {
      if (parCases > 0) l.push("+" + parCases + " crédits pour " + (parCases === 5 ? "ta case." : "tes cases validées."));
      hf.forEach(function (h) { l.push("Haut fait : " + h.nom + (connus && creditsHF[h.id] > 0 ? " (+" + creditsHF[h.id] + " crédits)." : ".")); });
    } else {
      if (g.credits > 0) l.push("+" + g.credits + " crédits pour ton avatar, avec " + (hf.length > 1 ? "tes hauts faits." : "ton haut fait."));
      hf.forEach(function (h) { l.push("Haut fait : " + h.nom + "."); });
    }
    (g.elements || []).forEach(function (e) { l.push(e.nom + " : à toi, à porter dans ta planque."); });
    return l.length ? '<div class="message ok gains" role="status">' + l.map(esc).join("<br>") + "</div>" : "";
  }

  // ------------------------------------------------------------ ce que garde l'appareil
  // une empreinte du code (cyrb53) : elle rattache les données à l'élève sans écrire son code
  function empreinte(t) {
    var h1 = 0xdeadbeef, h2 = 0x41c6ce57, i, c;
    t = "cv:" + String(t || "");
    for (i = 0; i < t.length; i++) { c = t.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677); }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return (h2 >>> 0).toString(36) + (h1 >>> 0).toString(36);
  }
  function duree() { return session && session.garder ? TRENTE_JOURS : UN_JOUR; }
  function cleEleve(nom) { return nom + ":" + (session ? session.proprio : "?"); }
  // une valeur gardée avec son échéance ; lue seulement avant l'échéance
  function garde(cle, val) { CV.ecrire(cle, val == null ? null : { v: val, exp: Date.now() + duree() }); }
  function repris(cle, defaut) {
    var o = CV.lire(cle, null);
    if (!o || typeof o !== "object" || typeof o.exp !== "number" || o.exp < Date.now()) { if (o != null) CV.ecrire(cle, null); return defaut; }
    return o.v;
  }
  // à l'ouverture : efface tout ce qui a passé son échéance, et ce qu'écrivaient les versions d'avant
  function menage() {
    var cles = [], maintenant = Date.now();
    try { for (var i = 0; i < localStorage.length; i++) cles.push(localStorage.key(i)); } catch (e) { return; }
    cles.forEach(function (k) {
      if (!k || k.indexOf("cv:") !== 0) return;
      var nom = k.slice(3), o = CV.lire(nom, null);
      if (nom === "theme") return;
      if (nom === "session") { if (!o || !o.expire || o.expire < maintenant || !o.proprio) CV.ecrire(nom, null); return; }
      if (nom === "attente") { ecrireAttente(Array.isArray(o) ? o : []); return; }
      if (/^(partie|calendrier|note):/.test(nom)) { repris(nom, null); return; }
      CV.ecrire(nom, null); // dernier-etat:…, calendrier, note, et toute autre clé ancienne
    });
  }

  // ------------------------------------------------------------ session et envoi différé
  // T298 : une session entrée par la planque sans « C'est mon téléphone » vit dans l'onglet seulement (sessionStorage,
  // comme la planque) ; toute autre session, dans le navigateur (localStorage), comme avant.
  function lireOnglet() { try { var v = sessionStorage.getItem("cv:session"); return v ? JSON.parse(v) : null; } catch (e) { return null; } }
  function ecrireOnglet(s) { try { if (s) sessionStorage.setItem("cv:session", JSON.stringify(s)); else sessionStorage.removeItem("cv:session"); } catch (e) { /* navigation privée */ } }
  function lireSession() {
    var o = lireOnglet(), s = o || CV.lire("session", null);
    if (!s || !s.jeton || !s.expire || s.expire < Date.now() || !s.proprio) { CV.ecrire("session", null); ecrireOnglet(null); return null; }
    return s;
  }
  function ecrireSession() {
    if (!session) return;
    if (session.onglet) { ecrireOnglet(session); CV.ecrire("session", null); } else { CV.ecrire("session", session); ecrireOnglet(null); }
  }
  function garderSession(r, garder, marque) {
    session = { jeton: r.jeton, pseudo: r.pseudo, code: r.code_affiche || null, proprio: r.proprio ? "p" + r.proprio : empreinte(r.code_affiche), garder: !!garder,
      planque: !!r.planque, relie: !!r.relie, expire: Date.now() + (garder ? TRENTE_JOURS : UN_JOUR) };
    if (r.planque) { session.onglet = !garder; session.marque = marque || null; }
    // T299 (quatrième tour) : avec le réglage, tout code du Calendrier entré sans « C'est mon téléphone », relié ou
    // non, vit dans l'onglet seulement : un autre onglet ne peut ni l'y lire ni le relier à sa planque (sans le
    // réglage, comme avant : dans le navigateur, un jour)
    else if (BRANCHE && !garder) session.onglet = true;
    ecrireSession();
  }
  // « Effacer mes données » : tout ce que l'appareil garde de cet·te élève (session, parties, attente, choix) ;
  // « Ce n'est pas moi » (garderAttente) : tout, sauf ses résultats en attente, qui gardent leur échéance
  function effacerAppareil(garderAttente) {
    var p = session ? session.proprio : null, cles = [];
    if (p) {
      if (!garderAttente) ecrireAttente(attenteTous().filter(function (x) { return x.proprio !== p; }));
      try { for (var i = 0; i < localStorage.length; i++) cles.push(localStorage.key(i)); } catch (e) { /* rien */ }
      cles.forEach(function (k) { if (k && /^cv:(partie|calendrier|note):/.test(k) && k.split(":")[2] === p) CV.ecrire(k.slice(3), null); });
    }
    fermerSession();
  }
  var planqueFermee = false;
  function fermerSession() { CV.ecrire("session", null); ecrireOnglet(null); session = null; calId = null; }
  // T298 : la session du Calendrier ne passe jamais avant la planque ouverte sur l'appareil.
  // - entrée par la planque : valable tant que la même planque est ouverte (même marque) ;
  // - un code du Calendrier : valable s'il n'y a aucune planque ouverte, ou si c'est celle à laquelle il a été relié
  //   sur cet appareil ; ou, une fois, au retour de « Relier à ma planque » (dans cet onglet, dans l'heure).
  // LE SEUL ENDROIT qui décide si la session du Calendrier est accordée à la personne présente (I1, I4).
  function sessionAccordee() {
    if (!session || !BRANCHE) return true;
    var q = CC.qui();
    // I1 : reliée à une planque (par l'entrée de la planque ou par un lien, quel qu'il soit) : seulement avec CETTE
    // planque ouverte ici ; un code relié sans marque (relié ailleurs, ou en le tapant dans la planque) : jamais
    if (session.planque || session.relie) return !!(q && session.marque && q.marque === session.marque);
    // un ancien code non relié : seulement si aucune planque n'est ouverte ici (sinon : la question, ou l'abandon)
    return !q;
  }
  // LE SEUL ENDROIT qui donne un code du Calendrier à afficher (I2) : jamais celui d'un compte que la base dit relié,
  // jamais celui d'une session qui n'est pas accordée à la personne présente
  function codeAffichable(rep) {
    if (!session || !session.code) return null;
    if (!BRANCHE) return session.code;
    // I2 par construction : seulement sur une réponse fraîche de la base qui dit « pas relié » (jamais sur la foi
    // d'un drapeau gardé, qui peut dater : le compte a pu être relié depuis, dans un autre onglet)
    if (!rep || !rep.ok || rep.relie !== false || session.planque || session.relie || !sessionAccordee()) return null;
    return session.code;
  }
  // I2 : avant de montrer un code, demander à la base si ce compte est relié ; relié : I1 (abandon) ; base injoignable :
  // pas de code. suite(code) reçoit le code à montrer, ou null.
  function avecCodeVerifie(suite) {
    if (!BRANCHE) return suite(session.code);
    var s0 = session;
    CV.rpc("cv_reprise", { p_jeton: s0.jeton }).then(function (r) {
      if (session !== s0) return;
      if (!r.ok && !r.reseau) { fermer(); fermerSession(); return demarrer(); }
      if (r.ok) { session.relie = !!r.relie; ecrireSession(); }
      if (!sessionAccordee()) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
      suite(codeAffichable(r));
    });
  }
  // T299 : l'intention de relier est notée quand l'élève touche « Aller à ma planque » dans la fenêtre « Relier » ;
  // elle vaut pour cette session du Calendrier seulement (son propriétaire et l'empreinte de son jeton), dans cet
  // onglet, 15 minutes. Elle ne relie rien : au retour, la question nomme les deux comptes, et il faut retaper son
  // code du Calendrier pour relier.
  var DELAI_RELIER = 15 * 60000;
  function relierAttendu() {
    try {
      var r = JSON.parse(sessionStorage.getItem("cv:relier") || "null");
      return !!(r && session && !session.planque && r.proprio === session.proprio && r.jeton === empreinte(session.jeton) && r.exp > Date.now());
    } catch (e) { return false; }
  }
  function noterRelier(oui) {
    try {
      if (oui && session) sessionStorage.setItem("cv:relier", JSON.stringify({ proprio: session.proprio, jeton: empreinte(session.jeton), exp: Date.now() + DELAI_RELIER }));
      else sessionStorage.removeItem("cv:relier");
    } catch (e) { /* rien */ }
  }
  // abandonner la session du Calendrier : fermée en base et sur l'appareil ; ses résultats en attente restent,
  // rattachés à son ou sa propriétaire, jusqu'à leur échéance (comme « Ce n'est pas moi »)
  function abandonner() {
    if (!session) return;
    CV.rpc("cv_deconnexion", { p_jeton: session.jeton });
    effacerAppareil(true); avatarFiche = null; etatCal = null; noterRelier(false);
  }
  // au retour sur la page (onglet remis au premier plan, retour arrière, planque changée dans un autre onglet)
  function reverifier() {
    // I1, I2 : un ancien code non relié a pu être relié dans un autre onglet : la base le dit, la session suit I1
    if (BRANCHE && session && !sansCompte && !questionRelier && !session.planque && !session.relie && sessionAccordee()) {
      var s0 = session;
      CV.rpc("cv_reprise", { p_jeton: s0.jeton }).then(function (r) {
        if (session !== s0 || !r.ok || !r.relie) return;
        session.relie = true; ecrireSession(); fermer(); abandonner(); demarrer();
      });
    }
    if (questionRelier && session && !CC.qui()) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    if (!session || sansCompte || sessionAccordee()) return;
    fermer(); abandonner(); demarrer();
  }
  window.addEventListener("pageshow", function (ev) { if (ev.persisted) reverifier(); });
  document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible") reverifier(); });
  window.addEventListener("storage", function (ev) { if (!ev.key || ev.key.indexOf("compte-commun:") === 0) reverifier(); });
  // tous les résultats en attente sur l'appareil (de tous les élèves), sans ceux qui ont passé leur échéance
  function attenteTous() {
    var a = CV.lire("attente", []), maintenant = Date.now();
    a = (Array.isArray(a) ? a : []).filter(function (x) { return x && x.proprio && x.cle && typeof x.exp === "number" && x.exp >= maintenant; });
    return a;
  }
  function ecrireAttente(a) {
    var maintenant = Date.now();
    a = a.filter(function (x) { return x && x.proprio && x.cle && typeof x.exp === "number" && x.exp >= maintenant; });
    CV.ecrire("attente", a.length ? a : null);
  }
  // ceux de l'élève connecté·e seulement : les seuls qu'on montre et qu'on envoie
  function attente() { return session ? attenteTous().filter(function (x) { return x.proprio === session.proprio; }) : []; }
  function retirerAttente(x) { ecrireAttente(attenteTous().filter(function (y) { return y.cle !== x.cle; })); }
  // l'échéance la plus proche d'une liste de résultats en attente, en clair (« 21 novembre à 10:15 »)
  function jusquA(a) {
    var m = Math.min.apply(null, a.map(function (x) { return x.exp; }).concat([Date.now() + duree()]));
    return new Date(m).toLocaleString("fr-FR", { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" });
  }
  function envoyer() {
    var a = attente();
    if (!a.length || !session) return Promise.resolve(null);
    var r0 = a[0];
    return CV.rpc("cv_resultat", { p_jeton: session.jeton, p_calendrier: r0.calendrier, p_numero: r0.numero, p_niveau: r0.niveau, p_reussi: r0.reussi,
      p_etoiles: r0.etoiles, p_essais: r0.essais, p_coups_de_pouce: r0.coups, p_duree_s: r0.duree }).then(function (r) {
      if (r.reseau || r.horsService) return null;
      if (r.ok || /illisible|pas encore ouverte|pas dans ce calendrier/.test(r.message || "")) {
        // reçu (ou refusé pour de bon : on ne le renvoie pas sans fin)
        retirerAttente(r0);
        if (r.ok && r.etat && r0.calendrier === calId) etatCal = r.etat;
        if (r.ok && r.gains) noterGains(r.gains);
        if (BRANCHE && r.ok && r.gains && session && !session.relie) { session.relie = true; ecrireSession(); }
        return envoyer().then(function (x) { return x || r; });
      }
      if (/session a expiré/.test(r.message || "")) { planqueFermee = !!(session && (session.planque || session.relie)); fermerSession(); }
      return r;
    });
  }
  // T294 : les gains reçus, réunis jusqu'à ce que la page les montre
  function noterGains(g) {
    if (!g || !(g.credits > 0 || (g.hauts_faits || []).length || (g.elements || []).length)) return;
    // les crédits de chaque haut fait : lus une fois (catalogue public), avant que la page montre les gains
    if ((g.hauts_faits || []).length && !creditsHF && CC && CC.calendrier && CC.calendrier.creditsDesHautsFaits) {
      attenteHF = CC.calendrier.creditsDesHautsFaits().then(function (x) { if (x) creditsHF = x; });
    }
    var d = derniersGains || { credits: 0, hauts_faits: [], elements: [] };
    d.credits += g.credits || 0; d.hauts_faits = d.hauts_faits.concat(g.hauts_faits || []); d.elements = d.elements.concat(g.elements || []);
    derniersGains = d;
  }
  function prendreGains() { var d = derniersGains; derniersGains = null; return d; }
  window.addEventListener("online", function () { envoyer().then(function () { if (vue === "calendrier") calendrier(); }); });

  // ------------------------------------------------------------ affichage
  var vue = "";
  function afficher(v, html) {
    // I1, I4 : rien d'une session non accordée n'est rendu (sauf l'attente et le fond neutre de la question)
    if (BRANCHE && session && v !== "question" && v !== "attente" && !sessionAccordee()) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    vue = v; if (jeu && v !== "jeu") { jeu.arreter(); jeu = null; }
    racine.innerHTML = html + CV.pied();
    var h = racine.querySelector("h1, h2"); if (h && v !== "calendrier") { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    window.scrollTo(0, 0);
  }
  function bandeau(sous) {
    return '<header class="haut"><div class="titre"><h1>Calendrier des vacances</h1><small>' + esc(sous || "") + "</small></div>" +
      (session ? '<button class="icone" data-act="compte" aria-label="Mon code et mon compte">' + CV.ICONE_COMPTE + "</button>" : "") +
      '<button class="icone" data-act="theme" aria-label="Changer l\'affichage clair ou obscur">' + CV.ICONE_THEME + "</button></header>";
  }
  // T299 : l'en-tête sans pseudo ni bouton « Mon code et mon compte » (la question « Relier … ? »)
  function bandeauNeutre() {
    return '<header class="haut"><div class="titre"><h1>Calendrier des vacances</h1><small></small></div>' +
      '<button class="icone" data-act="theme" aria-label="Changer l\'affichage clair ou obscur">' + CV.ICONE_THEME + "</button></header>";
  }
  // I4 : avec le réglage, l'attente n'a aucun bouton (ni « Mon code et mon compte ») : rien n'est cliquable avant la
  // décision de sessionAccordee() ; sans le réglage, comme avant
  function attendre(msg) { afficher("attente", (BRANCHE ? bandeauNeutre() : bandeau()) + '<p class="doux" role="status">' + esc(msg || "Un instant…") + "</p>"); }
  function erreur(msg, retour) {
    afficher("erreur", bandeau() + '<div class="message ko" role="alert">' + esc(msg) + '</div><div class="pile"><button class="btn large" data-act="' + (retour || "demarrer") + '">Réessayer</button></div>');
  }

  // ------------------------------------------------------------ démarrage
  function demarrer() {
    if (!CV.enLigne) return afficher("hors", bandeau() + CV.horsService());
    // I3 : l'intention de relier est consommée au premier retour, quoi qu'il arrive ensuite
    var intention = !!(session && BRANCHE && !session.planque && relierAttendu());
    if (intention) noterRelier(false);
    var question = intention && !!CC.qui() && !session.relie;
    if (session && !question && !sessionAccordee()) abandonner();
    if (session) {
      attendre("Je retrouve ton calendrier…");
      return envoyer().then(function () { return CV.rpc("cv_reprise", { p_jeton: session.jeton }); }).then(function (r) {
        if (!r.ok) {
          if (r.reseau) return erreur(r.message);
          fermerSession(); return demarrer();
        }
        if (BRANCHE) { session.relie = !!r.relie; if (!session.garder) session.onglet = true; ecrireSession(); }
        if (BRANCHE && question && !session.relie && CC.qui()) {
          // I4 : la question « Relier … ? » s'ouvre sur un fond neutre : rien de cette session n'est dessiné
          afficher("question", bandeauNeutre() + '<p class="doux" role="status">Une question avant d\'entrer.</p>');
          return relier();
        }
        // I1 : la base peut apprendre ici que le code est relié (H7) : la décision est reprise avant tout affichage
        if (!sessionAccordee()) { abandonner(); return demarrer(); }
        if (BRANCHE) noterGains(r.gains);
        return apresEntree(r);
      });
    }
    // T294 : un compte de la planque est ouvert sur l'appareil : « Continuer en tant que… ? »
    if (BRANCHE && CC.qui()) return ecranContinuer();
    if (codeLien) {
      attendre();
      return CV.rpc("cv_calendrier_par_code", { p_code_calendrier: codeLien }).then(function (r) {
        if (!r.ok) return r.reseau ? erreur(r.message) : afficher("lien", bandeau() + '<div class="message ko" role="alert">' + esc(r.message) + "</div>" + carteConnexion());
        accueil(r);
      });
    }
    if (BRANCHE) return afficher("connexion", bandeau() + '<section class="carte"><p>Ton enseignant·e te donne le lien de ton calendrier. Entre avec le code de ta planque, ou avec ton code du Calendrier.</p></section>' +
      cartePlanque() + carteConnexion(null, null, true));
    afficher("connexion", bandeau() + '<section class="carte"><p>Ton enseignant·e te donne le lien de ton calendrier. Si tu as déjà un code, entre-le ici.</p></section>' + carteConnexion());
  }

  // ------------------------------------------------------------ T294 : entrer avec la planque
  function cartePlanque() {
    return '<section class="carte"><h2>Entrer avec mon code</h2><p>Ton code se crée dans ta planque. C\'est le même pour toutes les applications du site, avec ton avatar.</p>' +
      '<div class="pile"><a class="btn plein large" href="' + esc(lienPlanque()) + '">Aller à ma planque</a></div>' +
      '<p class="doux">Crée ton code ou entre avec, puis reviens ici avec le bouton « Revenir au Calendrier des vacances ».</p></section>';
  }
  function ecranContinuer(msg) {
    var q = CC.qui();
    afficher("continuer", bandeau() + '<section class="carte"><h2>Continuer en tant que ' + esc(q.pseudo || "toi") + " ?</h2>" +
      "<p>Ta planque est ouverte sur cet appareil. " + esc(phraseAppareil()) + "</p>" +
      '<div class="message ko" role="alert">' + esc(msg || "") + "</div>" +
      '<div class="pile"><button class="btn plein large" data-act="continuer">Oui, c\'est moi</button><button class="btn large" data-act="pas-moi-planque">Ce n\'est pas moi</button></div></section>');
  }
  function entrerPlanque() {
    attendre("J'ouvre ton calendrier…");
    CC.calendrier.entrer(codeLien || null).then(function (r) {
      if (!r.ok) {
        if (r.sans_session) return demarrer();
        return ecranContinuer(r.message);
      }
      var q = CC.qui();
      if (!q) return demarrer();
      garderSession({ jeton: r.jeton_calendrier, pseudo: r.pseudo, code_affiche: null, proprio: r.proprio, planque: true, relie: true }, !!q.appareil, q.marque);
      noterGains(r.gains);
      if (r.calendrier) choisir(r.calendrier); else calId = repris(cleEleve("calendrier"), null);
      if (r.message_calendrier) {
        var cals = r.calendriers || [];
        return afficher("rejoindre", bandeau(session.pseudo) + '<div class="message ko" role="alert">' + esc(r.message_calendrier) + "</div>" +
          '<div class="pile">' + (cals.length ? '<button class="btn large" data-act="mes-calendriers">Mes calendriers</button>' : "") +
          '<a class="btn large" href="' + esc(lienPlanque()) + '">Aller à ma planque</a></div>');
      }
      apresEntreeSansLien(r);
    });
  }
  // après l'entrée par la planque, le calendrier du lien est déjà rejoint par la base
  function apresEntreeSansLien(r) { var c = codeLien; codeLien = ""; choisirCalendrier(r.calendriers || []); codeLien = c; }
  function quitterPlanque() {
    attendre("Je ferme ta planque sur cet appareil…");
    CC.quitter().then(function () { demarrer(); });
  }
  function apresEntree(r) {
    var cals = r.calendriers || [];
    if (codeLien) {
      // le lien d'un calendrier : déjà dedans (même nom et mêmes dates) ? sinon, on propose de le rejoindre
      return CV.rpc("cv_calendrier_par_code", { p_code_calendrier: codeLien }).then(function (k) {
        if (!k.ok) return choisirCalendrier(cals);
        var deja = cals.filter(function (c) { return c.nom === k.nom && c.debut === k.debut && c.fin === k.fin; })[0];
        if (deja) { choisir(deja.id); return calendrier(); }
        afficher("rejoindre", bandeau(session.pseudo) + '<section class="carte"><h2>Rejoindre « ' + esc(k.nom) + " » ?</h2><p>Avec " + esc(k.enseignant) +
          ", du " + esc(CV.dateLongue(k.debut)) + " au " + esc(CV.dateLongue(k.fin)) + '. Tu gardes ton code et tes autres calendriers.</p><div class="pile">' +
          '<button class="btn plein large" data-act="rejoindre">Rejoindre</button><button class="btn large" data-act="pas-rejoindre">Non, rester où je suis</button></div></section>');
        apresEntree.cals = cals;
      });
    }
    return choisirCalendrier(cals);
  }
  function choisir(id) { calId = id; garde(cleEleve("calendrier"), id); }
  function choisirCalendrier(cals) {
    if (!cals.length) return afficher("vide", bandeau(session.pseudo) + '<section class="carte"><p>Tu n\'es encore dans aucun calendrier. Ouvre le lien donné par ton enseignant·e.</p></section>');
    var ici = cals.filter(function (c) { return c.id === calId; })[0];
    if (ici) return calendrier();
    if (cals.length === 1) { choisir(cals[0].id); return calendrier(); }
    afficher("choix", bandeau(session.pseudo) + "<h2>Mes calendriers</h2><div class=\"a-faire\">" + cals.map(function (c) {
      return '<button class="case-carte" data-act="choisir" data-id="' + esc(c.id) + '"><span class="date"><b>' + CV.versDate(c.debut).getUTCDate() + "</b><span>" + esc(CV.jourCourt(c.debut)) +
        '</span></span><span class="quoi"><b>' + esc(c.nom) + "</b><span>du " + esc(CV.dateCourte(c.debut)) + " au " + esc(CV.dateCourte(c.fin)) + "</span></span></button>";
    }).join("") + "</div>");
  }

  // ------------------------------------------------------------ accueil par le lien, nouveau code, connexion
  var calLien = null;
  function accueil(k) {
    calLien = k;
    afficher("accueil", bandeau(k.nom + " · " + k.enseignant) + '<section class="carte"><h2>' + esc(k.nom) + '</h2><p class="doux">Avec ' + esc(k.enseignant) + ", du " +
      esc(CV.dateLongue(k.debut)) + " au " + esc(CV.dateLongue(k.fin)) + ".</p>" +
      '<ul class="liste"><li>Chaque jour, une case s\'ouvre : un mini-jeu de 10 minutes au plus.</li><li>Trois cases à faire au plus à la fois. Une case oubliée se rattrape : rien ne se perd.</li>' +
      "<li>Le corrigé expliqué s'ouvre trois jours après la case.</li><li>Aucun classement : chacun·e avance à son rythme.</li></ul>" +
      (BRANCHE
        ? (k.inscriptions_ouvertes ? "" : '<p class="message info">Les inscriptions sont fermées : si tu es déjà dans ce calendrier, entre avec ton code.</p>') + "</section>" + cartePlanque() +
          '<section class="carte"><h2>J\'ai un code du Calendrier</h2><p class="doux">Les codes du Calendrier déjà donnés marchent encore ici, tant qu\'ils ne sont pas reliés à une planque ; un code relié s\'entre à l\'entrée de la planque.</p><div class="pile"><button class="btn large" data-act="connexion">Entrer avec mon code du Calendrier</button></div></section>' +
          '<p class="sans-compte"><button class="lien" data-act="sans-compte">Jouer sans compte</button> : rien n\'est gardé, ni ici ni en ligne.</p>'
        : '<div class="pile">' + (k.inscriptions_ouvertes ? '<button class="btn plein large" data-act="nouveau">Je suis nouveau ou nouvelle</button>' : '<p class="message info">Les inscriptions sont fermées : si tu as un code, entre-le.</p>') +
          '<button class="btn large" data-act="connexion">J\'ai déjà un code</button></div></section>'));
  }
  function caseGarder(id) {
    return '<label class="case-a-cocher"><input type="checkbox" id="' + id + '"> <span>C\'est mon téléphone : me garder connecté·e 30 jours. ' +
      "Sinon, au bout d'un jour, cet appareil oublie ma session, ma partie en cours et mes résultats pas encore envoyés.</span></label>";
  }
  function ecranNouveau(msg) {
    afficher("nouveau", bandeau() + '<section class="carte"><h2>Créer mon code</h2><label for="pseudo">Ton prénom ou un pseudo</label>' +
      '<input type="text" id="pseudo" maxlength="24" autocomplete="off"><p class="rappel">Jamais ton nom de famille. 2 à 24 caractères.</p>' + caseGarder("garder") +
      '<div class="message ko" role="alert">' + esc(msg || "") + '</div><div class="pile"><button class="btn plein large" data-act="creer">Créer mon code</button><button class="btn large" data-act="demarrer">Retour</button></div></section>');
  }
  function creer() {
    var p = (document.getElementById("pseudo").value || "").replace(/\s+/g, " ").trim(), garder = document.getElementById("garder").checked;
    if (p.length < 2 || p.length > 24) return ecranNouveau("Écris un prénom ou un pseudo de 2 à 24 caractères (jamais ton nom de famille).");
    attendre("Je crée ton code…");
    CV.rpc("cv_inscription", { p_code_calendrier: codeLien, p_pseudo: p }).then(function (r) {
      if (!r.ok) return ecranNouveau(r.message);
      garderSession(r, garder); choisir(r.calendrier); garde(cleEleve("note"), false);
      ecranCode();
    });
  }
  function ecranCode(msg) {
    if (BRANCHE) attendre();
    avecCodeVerifie(function (code) { ecranCodeVu(msg, code); });
  }
  function ecranCodeVu(msg, code) {
    afficher("code", bandeau() + '<section class="carte"><h2>Voici ton code, ' + esc(session.pseudo) + '</h2><div class="grand-code" aria-label="Ton code">' + esc(code || "") + "</div>" +
      "<p>Note-le dans ton cahier. Il suffit pour revenir, depuis n'importe quel téléphone ou ordinateur. Garde-le pour toi.</p>" +
      '<label for="chiffres">Pour vérifier, tape les 3 chiffres de ton code</label><input type="text" id="chiffres" inputmode="numeric" maxlength="4" autocomplete="off">' +
      '<div class="message ko" role="alert">' + esc(msg || "") + '</div><div class="pile"><button class="btn plein large" data-act="note">Je l\'ai noté</button></div></section>');
  }
  function note() {
    var v = document.getElementById("chiffres").value.trim().replace(/[oO]/g, "0").replace(/[iIlL]/g, "1");
    if (v !== session.code.split("-").pop()) return ecranCode("Ce ne sont pas les bons chiffres : regarde ton code et recopie-le.");
    garde(cleEleve("note"), null); calendrier();
  }
  function carteConnexion(msg, cls, duCalendrier) {
    return '<section class="carte"><h2>' + (duCalendrier || BRANCHE ? "J\'ai un code du Calendrier" : "J\'ai déjà un code") + '</h2><label for="code">Ton code' + (BRANCHE ? " du Calendrier" : "") + "</label>" + '<input type="text" id="code" class="code-saisie" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="DOMINO-JOKER-482">' +
      '<p class="rappel">Majuscules, minuscules, espaces ou tirets : tout est accepté.</p>' + caseGarder("garder2") + '<div class="message ' + (cls || "ko") + '" role="alert">' + esc(msg || "") + "</div>" +
      '<div class="pile"><button class="btn plein large" data-act="entrer">Entrer</button>' + (codeLien ? '<button class="btn large" data-act="demarrer">Retour</button>' : "") + "</div></section>";
  }
  function ecranConnexion(msg, cls) { afficher("connexion", bandeau() + carteConnexion(msg, cls)); }
  function entrer() {
    var l = CV.lireCode(document.getElementById("code").value, 2), garder = document.getElementById("garder2").checked;
    if (l.erreur) return ecranConnexion(l.erreur, "info");
    attendre("Je vérifie ton code…");
    CV.rpc("cv_connexion", { p_code: l.code }).then(function (r) {
      if (!r.ok) return ecranConnexion(r.message);
      if (BRANCHE && r.relie) {
        // I1 : un code relié à une planque n'ouvre pas de session ici : on entre par sa planque
        CV.rpc("cv_deconnexion", { p_jeton: r.jeton });
        var m = "Ce code du Calendrier est relié à une planque : entre par ta planque, avec le code de ta planque ou avec ce code.";
        return CC.qui() ? ecranContinuer(m) : afficher("connexion", bandeau() + '<div class="message info" role="status">' + esc(m) + "</div>" + cartePlanque());
      }
      garderSession(r, garder); garde(cleEleve("note"), null); calId = repris(cleEleve("calendrier"), null);
      envoyer().then(function () { apresEntree(r); });
    });
  }

  // ------------------------------------------------------------ le calendrier
  var tables = {};
  function chargerBanques(themes) {
    return Promise.all(themes.map(function (t) {
      return CV.banque(t).then(function (b) {
        banques[t] = b;
        // un thème SQL : ses tables, montrées (repliables) à côté de chaque question
        if (CV.themeDe(b).langage === "sql" && !tables[t]) {
          return fetch("exercices/" + t + ".tables.json").then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { tables[t] = j && j.tables; }, function () { tables[t] = null; });
        }
      }, function () { banques[t] = null; });
    }));
  }
  function exercice(c) {
    var b = banques[c.theme]; if (!b || !c.rang) return null;
    var n = b.exercices.length; if (!n) return null;
    // une banque plus courte que le calendrier : les exercices reviennent dans l'ordre, en révision (jamais de case vide)
    return { ex: b.exercices[(c.rang - 1) % n], revision: c.rang > n, langage: CV.themeDe(b).langage, titreTheme: CV.themeDe(b).titre || c.theme, tables: tables[c.theme] };
  }
  function calendrier() {
    if (!session) return demarrer();
    if (BRANCHE && (questionRelier || !sessionAccordee())) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    if (repris(cleEleve("note"), true) === false) return ecranCode();
    attendre("J'ouvre ton calendrier…");
    envoyer().then(function () { return attenteHF; }).then(function () { return CV.rpc("cv_calendrier", { p_jeton: session.jeton, p_calendrier: calId }); }).then(function (r) {
      if (!r.ok) {
        if (r.reseau && etatCal) return dessinerCalendrier(true);
        if (/expiré/.test(r.message || "")) {
          // T299 : entrée par la planque (par exemple après « Nouveau code » de l'enseignant·e) : on revient par la planque
          if (session.planque || session.relie) { fermerSession(); return demarrer(); }
          fermerSession(); return ecranConnexion("Ta session a expiré : entre de nouveau ton code.", "info");
        }
        if (/pas dans ce calendrier/.test(r.message || "")) { garde(cleEleve("calendrier"), null); calId = null; return demarrer(); }
        return erreur(r.message, "calendrier");
      }
      etatCal = r.etat; // gardé en mémoire seulement, jamais sur l'appareil
      return chargerBanques(etatCal.calendrier.themes || []).then(function () { dessinerCalendrier(false); });
    });
  }
  function resultatsCase(c) { var o = {}; (c.resultats || []).forEach(function (r) { o[r.niveau] = r; }); return o; }
  function enAttente(c) { return attente().filter(function (a) { return a.calendrier === calId && a.numero === c.numero; }); }
  function dessinerCalendrier(horsLigne) {
    var e = etatCal, cal = e.calendrier, s = e.score, cases = e.cases;
    var aFaire = cases.filter(function (c) { return c.etat === "ouverte" && !enAttente(c).length; });
    var nAtt = attente().length;
    var html = bandeau(session.pseudo + " · " + cal.nom) +
      (horsLigne ? '<div class="message info" role="status">Pas de réseau : voici ton calendrier tel qu\'il était quand cette page l\'a chargé.</div>' : "") +
      (BRANCHE ? cartePlanqueCalendrier() : "") +
      (nAtt ? '<div class="message info" role="status">' + nAtt + " résultat" + (nAtt > 1 ? "s attendent" : " attend") + ' sur ce téléphone jusqu\'au ' + esc(jusquA(attente())) + ' : ' + (nAtt > 1 ? "ils partiront" : "il partira") + ' dès que le réseau revient. <button class="lien" data-act="renvoyer">Réessayer maintenant</button></div>' : "") +
      '<section class="carte" aria-label="Mon score"><div class="score">' +
      '<div class="tuile"><b>' + s.etoiles + "</b><span>étoiles</span></div>" +
      '<div class="tuile"><b>' + s.faites + "/" + cases.length + "</b><span>cases faites</span></div>" +
      '<div class="tuile"><b>' + s.jours_differents + "</b><span>jour" + (s.jours_differents > 1 ? "s différents" : " joué") + "</span></div></div>" +
      (s.rattrapees ? '<p class="doux mt">Et ' + s.rattrapees + " case" + (s.rattrapees > 1 ? "s rattrapées" : " rattrapée") + ".</p>" : "") + "</section>" +
      jauge(e.classe) +
      "<h2>À faire maintenant</h2><div class=\"a-faire\">" + (aFaire.length ? aFaire.map(carteCase).join("") : '<p class="doux">Rien à faire pour l\'instant. ' + prochaine(cases, e.aujourdhui) + "</p>") + "</div>" +
      '<h2>Le calendrier</h2><div class="grille">' + cases.map(function (c) { return tuile(c, e.aujourdhui); }).join("") + "</div>" +
      '<div class="legende"><span class="l-ouv">ouverte</span><span class="l-fai">faite</span><span class="l-cor">corrigé ouvert</span><span class="l-av">à venir</span></div>';
    afficher("calendrier", html);
    if (BRANCHE && session.planque) dessinerMonAvatar();
    lancerDirect();
  }
  // T294 : en haut du calendrier, l'avatar de la planque et les gains, ou « Relier à ma planque »
  var annonceRelier = null;
  function cartePlanqueCalendrier() {
    var g = prendreGains(), annonce = annonceRelier ? '<div class="message ok" role="status">' + esc(annonceRelier) + "</div>" : "";
    annonceRelier = null;
    if (session.planque || session.relie) {
      return '<section class="carte planque-carte" aria-label="Ma planque"><div class="planque-ligne">' +
        (session.planque ? '<div id="mon-avatar" class="mon-avatar"></div>' : "") +
        '<div class="planque-texte"><p><b>' + esc(session.pseudo) + "</b></p><p class=\"doux\">Chaque case validée rapporte 5 crédits à ton avatar, une fois par case ; chaque haut fait en rapporte aussi.</p>" +
        '<a class="btn petit" href="' + esc(lienPlanque()) + '">Mon avatar et ma planque</a></div></div>' + annonce + lignesGains(g) + "</section>";
    }
    return '<section class="carte planque-carte" aria-label="Ma planque"><p>Ton code du Calendrier n\'est pas relié à ta planque. Relie-le : tes cases compteront pour ton avatar (crédits et hauts faits), celles déjà faites aussi.</p>' +
      '<div class="pile"><button class="btn large" data-act="relier">Relier à ma planque</button></div></section>';
  }
  function dessinerMonAvatar() {
    var z = document.getElementById("mon-avatar"); if (!z) return;
    function dessiner(av) { var zz = document.getElementById("mon-avatar"); if (zz && av) CC.dessinerAvatar(zz, av, { taille: "petit", pseudo: session.pseudo }); }
    if (avatarFiche) return dessiner(avatarFiche);
    CC.reprendre().then(function (r) { if (r.ok && r.fiche) { avatarFiche = r.fiche.avatar; dessiner(avatarFiche); } else z.remove(); });
  }
  // « Relier à ma planque » : avec la planque ouverte sur l'appareil, tout de suite ; sinon, d'abord la planque
  function relier() {
    var q = CC.qui();
    if (!q) {
      return ouvrirFeuille('<h2>Relier à ma planque</h2><p>Ouvre d\'abord ta planque : crée ton code ou entre avec, puis reviens ici avec le bouton « Revenir au Calendrier des vacances » (dans le quart d\'heure, dans cet onglet). ' +
        "Je te demanderai alors de retaper ton code du Calendrier pour relier.</p>" +
        '<div class="pile"><a class="btn plein large" data-act="aller-relier" href="' + esc(lienPlanque()) + '">Aller à ma planque</a></div>', "Relier à ma planque");
    }
    // T299 : la question nomme les deux comptes ; rien ne se relie sans retaper le code du Calendrier ; le focus va
    // sur « Ne pas relier ». Fermer la fenêtre sans relier (« Ne pas relier », « Fermer », Échap) ou « Ce n'est pas
    // moi » abandonne la session du code du Calendrier : elle ne passe pas avant la planque ouverte.
    ouvrirFeuille("<h2>Relier le compte du Calendrier de " + esc(session.pseudo) + " à la planque de " + esc(q.pseudo || "ce compte") + " ?</h2>" +
      "<p>Les cases de " + esc(session.pseudo) + ", celles déjà faites comprises, compteront pour l'avatar de cette planque, et ce code du Calendrier ouvrira aussi cette planque. " +
      "Ne relie que si les deux sont à toi.</p>" +
      '<label for="code-relier">Pour relier, retape ton code du Calendrier</label><input type="text" id="code-relier" class="code-saisie" autocomplete="off" autocapitalize="characters" spellcheck="false">' +
      '<div class="message ko" role="alert"></div><div class="pile"><button class="btn large" data-act="fermer" id="pas-maintenant">Ne pas relier</button>' +
      '<button class="btn plein large" data-act="relier-oui">Relier les deux</button><button class="btn large" data-act="pas-moi-code">Ce n\'est pas moi</button></div>', "Relier à ma planque", true);
    questionRelier = !sessionAccordee();
    var b = document.getElementById("pas-maintenant"); if (b) b.focus();
  }
  function relierOui() {
    var champ = document.getElementById("code-relier"), m = document.querySelector(".voile .message.ko");
    var l = CV.lireCode(champ ? champ.value : "", 2);
    if (l.erreur || !session.code || l.code !== session.code) { if (m) m.textContent = l.erreur || "Ce n'est pas le code du Calendrier de ce compte : rien n'est relié."; return; }
    var q = CC.qui();
    if (!q) { if (m) m.textContent = "Ta planque n'est plus ouverte sur cet appareil : rien n'est relié."; return; }
    CC.calendrier.relier(session.jeton).then(function (r) {
      if (!r.ok) { if (m) m.textContent = r.message; return; }
      questionRelier = false;
      session.relie = true; session.marque = q.marque; if (!session.garder) session.onglet = true;
      ecrireSession(); noterGains(r.gains); annonceRelier = r.message; fermer();
      calendrier();
    });
  }
  function jauge(k) {
    if (!k || k.affichage !== "jauge") return "";
    var objectif = Math.max(1, (k.eleves || 0) * (k.cases_du_calendrier || 0)), p = Math.min(100, Math.round(100 * (k.cases_faites || 0) / objectif));
    return '<section class="carte" id="jauge" aria-label="Toute la classe"><div class="entre"><b>Toute la classe</b><span class="direct">en direct</span></div>' +
      '<div class="jauge" role="img" aria-label="' + p + ' % du défi de la classe"><i style="width:' + p + '%"></i></div>' +
      '<p class="doux">' + k.cases_faites + " cases faites sur " + objectif + ", dont " + k.cases_faites_aujourdhui + " aujourd'hui. Chaque case faite fait avancer tout le monde.</p>" +
      '<p class="fictif">Aucun nom, aucun classement.</p></section>';
  }
  function lancerDirect() {
    clearInterval(minuterie);
    minuterie = setInterval(function () {
      if (vue !== "calendrier" || document.visibilityState !== "visible" || !session) return;
      CV.rpc("cv_classe", { p_jeton: session.jeton, p_calendrier: calId }).then(function (r) {
        if (r.ok && vue === "calendrier") { var j = document.getElementById("jauge"); if (j) j.outerHTML = jauge(r.classe); }
      });
    }, 30000);
  }
  function prochaine(cases, auj) {
    var c = cases.filter(function (x) { return x.jour > auj; })[0];
    return c ? "La prochaine case s'ouvre " + esc(CV.dateLongue(c.jour)) + "." : "Le calendrier est fini : les cases se rejouent quand tu veux.";
  }
  function carteCase(c) {
    var x = exercice(c), d = CV.versDate(c.jour);
    return '<button class="case-carte" data-act="case" data-n="' + c.numero + '"><span class="date"><span>' + esc(CV.jourCourt(c.jour)) + "</span><b>" + d.getUTCDate() + "</b></span>" +
      '<span class="quoi"><b>' + (x ? esc(x.ex.titre) : "Case " + c.numero) + "</b><span>" + (x ? esc(CV.NOMS_TYPES[x.ex.type] || "Mini-jeu") + " · " + esc(x.titreTheme) + (x.revision ? " · révision" : "") + " · " : "Exercice introuvable : préviens ton enseignant·e.<br>") +
      "10 min au plus<br>Corrigé le " + esc(CV.dateCourte(c.corrige_le)) + "</span></span></button>";
  }
  function tuile(c, auj) {
    var r = resultatsCase(c), att = enAttente(c).length, et = 0, rat = false;
    Object.keys(r).forEach(function (k) { if (r[k].dans_les_temps && r[k].etoiles > et) et = r[k].etoiles; if (r[k].reussi && !r[k].dans_les_temps) rat = true; });
    var marque = att ? "envoi…" : c.etat === "a_venir" ? "à venir" : c.etat === "ouverte" ? "à faire" : c.etat === "en_attente" ? "attend" : et ? CV.etoiles(et) : rat ? "rattrapée" : c.etat === "faite" ? "faite" : "corrigé";
    var nom = CV.dateLongue(c.jour) + " : " + { a_venir: "à venir", ouverte: "ouverte, à faire", en_attente: "attend son tour", faite: "faite", corrigee: "corrigé ouvert" }[c.etat];
    var cls = att ? "faite" : c.etat;
    return '<button class="jour ' + cls + (rat ? " rattrapee" : "") + (c.jour === auj ? " aujourdhui" : "") + '" data-act="case" data-n="' + c.numero + '" aria-label="' + esc(nom) + '">' +
      '<span class="j">' + esc(CV.jourCourt(c.jour)) + '</span><span class="n">' + CV.versDate(c.jour).getUTCDate() + '</span><span class="e">' + marque + "</span></button>";
  }
  function trouverCase(n) { return etatCal.cases.filter(function (c) { return c.numero === n; })[0]; }

  // ------------------------------------------------------------ la fenêtre d'une case
  function fenetreCase(n) {
    var c = trouverCase(n), x = exercice(c), r = resultatsCase(c), html, auj = etatCal.aujourdhui;
    if (c.etat === "a_venir") {
      var j = CV.ecart(auj, c.jour);
      html = "<h2>" + esc(CV.dateLongue(c.jour)) + "</h2><p>Cette case s'ouvre dans " + j + " jour" + (j > 1 ? "s" : "") + ".</p>";
    } else if (!x) {
      html = "<h2>" + esc(CV.dateLongue(c.jour)) + '</h2><div class="message ko" role="alert">L\'exercice de cette case (thème « ' + esc(c.theme) + " », n° " + c.rang +
        ") est introuvable. Préviens ton enseignant·e ; les autres cases marchent.</div>";
    } else {
      var cor = c.etat === "corrigee";
      html = "<h2>" + esc(x.ex.titre) + '</h2><p class="doux">' + esc(CV.dateLongue(c.jour)) + " · " + esc(CV.NOMS_TYPES[x.ex.type]) + " · " + esc(x.titreTheme) + (x.revision ? " · révision" : "") + "</p>" +
        '<p class="objectif">Objectif : ' + esc(x.ex.objectif) + "</p>" +
        (x.revision ? '<p class="message info">Révision : cet exercice est déjà passé dans le calendrier. Il revient pour t\'entraîner encore ; il compte comme une nouvelle case.</p>' : "") +
        (c.etat === "en_attente" ? '<p class="message info">Cette case attend son tour : fais d\'abord les plus anciennes. Tu peux quand même la jouer.</p>' : "") +
        (cor ? '<p class="message info">Le corrigé est ouvert. Tu peux encore jouer : c\'est un rattrapage, il compte comme case faite.</p>'
             : '<p class="doux">Choisis ton niveau. Un niveau suffit ; les autres sont des bonus. Corrigé le ' + esc(CV.dateLongue(c.corrige_le)) + ".</p>") +
        '<div class="niveaux">' + x.ex.niveaux.map(function (nv, i) {
          var rr = r[i + 1], partie = repris(clePartie(c.numero, i + 1), null), att = enAttente(c).some(function (a) { return a.niveau === i + 1; });
          return '<button class="niveau" data-act="jouer" data-n="' + n + '" data-niv="' + (i + 1) + '"><span><b>' + CV.etoiles(i + 1, 3) + " " + CV.NOMS_NIVEAUX[i] + "</b><small>" +
            nv.items.length + " question" + (nv.items.length > 1 ? "s" : "") + ", environ " + nv.duree + " min" + (partie ? " · partie en cours : reprendre" : "") + "</small></span>" +
            (att ? '<span class="fait">envoi en attente</span>' : rr && rr.reussi ? '<span class="fait">' + (rr.dans_les_temps ? "réussi" : "rattrapé") + "</span>" : "") + "</button>";
        }).join("") + "</div>" +
        (cor ? '<div class="pile"><button class="btn large" data-act="corrige" data-n="' + n + '">Voir le corrigé expliqué</button></div>' : "");
    }
    ouvrirFeuille(html, "Case du " + CV.dateLongue(c.jour));
  }
  function ouvrirFeuille(html, titre, estQuestion) {
    if (BRANCHE && session && !estQuestion && !sessionAccordee()) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    fermer();
    var v = document.createElement("div");
    v.className = "voile"; v.setAttribute("data-act", "fermer");
    v.innerHTML = '<div class="feuille" role="dialog" aria-modal="true" aria-label="' + esc(titre) + '">' + html + '<div class="pile"><button class="btn large" data-act="fermer">Fermer</button></div></div>';
    document.body.appendChild(v);
    if (BRANCHE) racine.inert = true; // T299 : la page derrière la fenêtre n'est atteignable ni au clavier ni au lecteur d'écran
    var b = v.querySelector(".niveau, .btn"); if (b) b.focus();
  }
  function fermer() { var v = document.querySelector(".voile"); if (v) v.remove(); if (BRANCHE) racine.inert = false; }
  // T299 : fermer la question « Relier … ? » sans relier abandonne la session du code (la planque ouverte passe avant)
  function fermerFenetre() {
    var question = !!document.getElementById("code-relier");
    fermer();
    if (question && session && (questionRelier || !sessionAccordee())) { questionRelier = false; abandonner(); demarrer(); }
  }
  // T299 (quatrième tour) : vrai tant que la question « Relier … ? » est ouverte pour une session pas accordée à la
  // personne présente ; seules les actions de la question marchent alors, toute autre abandonne la session
  var questionRelier = false;
  function clePartie(numero, niv) { return "partie:" + (session ? session.proprio : "?") + ":" + calId + ":" + numero + ":" + niv; }

  // ------------------------------------------------------------ jouer, terminer, envoyer
  function jouer(n, niv) {
    if (BRANCHE && session && !sansCompte && !sessionAccordee()) { fermer(); abandonner(); return demarrer(); }
    fermer();
    var c = trouverCase(n), x = exercice(c); if (!x) return;
    vue = "jeu"; racine.innerHTML = '<div id="jeu"></div>' + CV.pied();
    jeu = CV.jouer(document.getElementById("jeu"), {
      exercice: x.ex, niveau: niv, langage: x.langage, tables: x.tables, titreCase: CV.dateCourte(c.jour),
      sauvegarde: sansCompte ? null : repris(clePartie(n, niv), null),
      surSauver: function (g) { if (!sansCompte && session) garde(clePartie(n, niv), g); },
      surQuitter: function () { jeu = null; if (sansCompte) return dessinerSansCompte(); calendrier(); },
      surFin: function (r) { jeu = null; if (sansCompte) return finSansCompte(c, r); terminer(c, x, r); }
    });
  }
  function terminer(c, x, r) {
    CV.ecrire(clePartie(c.numero, r.niveau), null);
    var a = attenteTous();
    a.push({ proprio: session.proprio, exp: Date.now() + duree(), cle: Date.now().toString(36) + Math.random().toString(36).slice(2, 8),
      calendrier: calId, numero: c.numero, niveau: r.niveau, reussi: true, etoiles: r.etoiles, essais: r.essais, coups: r.coups, duree: r.duree });
    ecrireAttente(a);
    var dlt = etatCal.aujourdhui < c.corrige_le;
    var min = Math.floor(r.duree / 60), sec = r.duree % 60;
    var proc = r.ratees === 0 ? "Tout juste du premier coup." : "Tu as corrigé " + r.ratees + " erreur" + (r.ratees > 1 ? "s" : "") + " en route : c'est en se trompant qu'on apprend.";
    function ecran(statut) {
      afficher("fin", bandeau() + '<section class="carte bravo"><h2>Case réussie</h2><div>' + CV.etoiles(r.niveau, 3) + "</div><p>" + proc + '</p><p class="doux">' +
        (r.coups ? r.coups + " coup" + (r.coups > 1 ? "s" : "") + " de pouce · " : "Sans coup de pouce · ") + min + " min " + sec + " s</p>" +
        '<p class="message ' + (statut === "ok" ? "ok" : "info") + '" role="status">' + (statut === "ok" ? "Résultat enregistré." : statut === "attente" ? "Résultat gardé sur ce téléphone jusqu'au " + jusquA(attente()) + " : il partira dès que le réseau revient si tu restes connecté·e ici, sinon quand tu reviendras ici avec ton code." : "Envoi en cours…") + "</p>" +
        (dlt ? '<p class="doux">Le corrigé expliqué s\'ouvre ' + esc(CV.dateLongue(c.corrige_le)) + ".</p>" : '<p class="doux">Rattrapage : la case compte comme faite.</p>') +
        (BRANCHE && statut === "ok" ? lignesGains(prendreGains()) : "") +
        '<div class="pile">' + (r.niveau < 3 ? '<button class="btn plein large" data-act="jouer" data-n="' + c.numero + '" data-niv="' + (r.niveau + 1) + '">Bonus : essayer le niveau ' + CV.NOMS_NIVEAUX[r.niveau].toLowerCase() + "</button>" : "") +
        '<button class="btn large" data-act="calendrier">Retour au calendrier</button></div></section>');
    }
    ecran("envoi");
    envoyer().then(function (rep) { return attenteHF.then(function () { return rep; }); }).then(function (rep) {
      if (vue !== "fin") return;
      ecran(attente().some(function (b) { return b.calendrier === calId && b.numero === c.numero && b.niveau === r.niveau; }) ? "attente" : "ok");
      if (rep && !rep.ok && !rep.reseau && /expiré/.test(rep.message || "") && planqueFermee) { planqueFermee = false; return demarrer(); }
      if (rep && !rep.ok && !rep.reseau && /expiré/.test(rep.message || "")) ecranConnexion("Ta session a expiré : entre de nouveau ton code. Ton résultat attend sur ce téléphone jusqu'au " + jusquA(attente()) + " : il partira quand tu entreras ton code.", "info");
    });
  }
  function finSansCompte(c, r) {
    afficher("fin", bandeau() + '<section class="carte bravo"><h2>Case réussie</h2><div>' + CV.etoiles(r.niveau, 3) + "</div>" +
      '<p class="message info" role="status">Sans compte, rien n\'est gardé : ni la case, ni les crédits.</p>' +
      '<div class="pile">' + (r.niveau < 3 ? '<button class="btn plein large" data-act="jouer" data-n="' + c.numero + '" data-niv="' + (r.niveau + 1) + '">Bonus : essayer le niveau ' + CV.NOMS_NIVEAUX[r.niveau].toLowerCase() + "</button>" : "") +
      '<button class="btn large" data-act="calendrier">Retour au calendrier</button></div></section>');
  }
  function corrige(n) {
    fermer();
    var c = trouverCase(n), x = exercice(c);
    if (!x || c.etat !== "corrigee") return sansCompte ? dessinerSansCompte() : calendrier();
    afficher("corrige", bandeau() + '<div class="jeu-haut"><button class="btn" data-act="calendrier">&#8592; Calendrier</button><span class="ou">' + esc(CV.dateCourte(c.jour)) + "</span></div>" +
      "<h1>Corrigé : " + esc(x.ex.titre) + '</h1><p class="objectif">Objectif : ' + esc(x.ex.objectif) + "</p>" + CV.corrige(x.ex, x.langage, x.tables));
  }

  // ------------------------------------------------------------ mon compte
  function compte() {
    // T299 : jamais le code d'une session qui n'est pas accordée à la personne présente
    if (BRANCHE && (questionRelier || !sessionAccordee())) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    var n = attente().length;
    if (BRANCHE && (session.planque || session.relie)) {
      // I2 : un compte relié à une planque : jamais son code du Calendrier, on entre par sa planque
      return ouvrirFeuille("<h2>" + esc(session.pseudo) + "</h2><p>" + (session.planque ? "Tu es entré·e avec le code de ta planque. "
        : "Ton compte du Calendrier est relié à ta planque : tu entres avec le code de ta planque. ") + esc(phraseAppareil()) +
        (session.onglet ? " Ferme l'onglet ou touche « Me déconnecter » : ta planque et ton calendrier se ferment ici." : "") + "</p>" +
        (n ? '<p class="message info">' + n + " résultat" + (n > 1 ? "s attendent" : " attend") + " encore sur ce téléphone, jusqu'au " + esc(jusquA(attente())) + ".</p>" : "") +
        '<div class="pile"><a class="btn large" href="' + esc(lienPlanque()) + '">Mon avatar et ma planque</a><button class="btn large" data-act="changer">Changer de calendrier</button>' +
        '<button class="btn large" data-act="pas-moi">Me déconnecter (ce n\'est pas moi)</button>' +
        '<button class="btn large" data-act="effacer">Effacer mes données du Calendrier</button></div>' +
        '<p class="doux">« Effacer mes données du Calendrier » efface tes calendriers et tes résultats ici. Ta planque (avatar, crédits, hauts faits) reste : elle s\'efface dans ta planque.</p>', "Mon compte");
    }
    avecCodeVerifie(function (code) { compteCode(code, n); });
  }
  function compteCode(code, n) {
    ouvrirFeuille("<h2>" + esc(session.pseudo) + "</h2>" + (code ? '<p>Ton code :</p><div class="grand-code">' + esc(code) + '</div><p class="doux">Garde-le pour toi. Avec lui, tu reviens depuis n\'importe quel appareil.</p>'
      : '<p class="message info">Ton code ne s\'affiche pas pour l\'instant (pas de réseau) : réessaie dans un moment.</p>') +
      (n ? '<p class="message info">' + n + " résultat" + (n > 1 ? "s attendent" : " attend") + " encore sur ce téléphone, jusqu'au " + esc(jusquA(attente())) + ".</p>" : "") +
      (BRANCHE ? '<div class="pile"><button class="btn large" data-act="relier">Relier à ma planque</button></div>' : "") +
      '<div class="pile"><button class="btn large" data-act="changer">Changer de calendrier</button><button class="btn large" data-act="pas-moi">Ce n\'est pas moi (quitter sur cet appareil)</button>' +
      '<button class="btn large" data-act="effacer">Effacer mes données</button></div>', "Mon compte");
  }

  var effacerApres = {};

  // ------------------------------------------------------------ T294 : jouer sans compte
  // Les cases ouvertes du calendrier du lien ; rien n'est envoyé ni gardé (pas même la partie en cours).
  function ouvrirSansCompte() {
    attendre("J'ouvre le calendrier…");
    CV.rpc("cv_calendrier_sans_compte", { p_code_calendrier: codeLien }).then(function (r) {
      if (!r.ok) return erreur(r.message);
      var auj = r.aujourdhui;
      sansCompte = { aujourdhui: auj, calendrier: r.calendrier, cases: (r.cases || []).map(function (c) {
        return { numero: c.numero, jour: c.jour, theme: c.theme, rang: c.rang, corrige_le: c.corrige_le, resultats: [],
          etat: c.jour > auj ? "a_venir" : auj >= c.corrige_le ? "corrigee" : "ouverte" };
      }) };
      etatCal = sansCompte;
      chargerBanques(r.calendrier.themes || []).then(dessinerSansCompte);
    });
  }
  function dessinerSansCompte() {
    var e = sansCompte, cases = e.cases, aFaire = cases.filter(function (c) { return c.etat === "ouverte"; });
    afficher("sans-compte", bandeau(e.calendrier.nom + " · sans compte") +
      '<div class="message info" role="status">Tu joues sans compte : rien n\'est gardé, ni ici ni en ligne. Pour garder tes cases et gagner des crédits pour ton avatar, entre avec le code de ta planque.</div>' +
      '<div class="pile"><a class="btn large" href="' + esc(lienPlanque()) + '">Aller à ma planque</a></div>' +
      "<h2>À faire maintenant</h2><div class=\"a-faire\">" + (aFaire.length ? aFaire.map(carteCase).join("") : '<p class="doux">Rien à faire pour l\'instant. ' + prochaine(cases, e.aujourdhui) + "</p>") + "</div>" +
      '<h2>Le calendrier</h2><div class="grille">' + cases.map(function (c) { return tuile(c, e.aujourdhui); }).join("") + "</div>" +
      '<div class="legende"><span class="l-ouv">ouverte</span><span class="l-cor">corrigé ouvert</span><span class="l-av">à venir</span></div>');
  }

  // ------------------------------------------------------------ événements
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-act]"); if (!el) return;
    var a = el.getAttribute("data-act");
    if (questionRelier && ["fermer", "relier-oui", "pas-moi-code", "theme"].indexOf(a) < 0) { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    if (a === "fermer") { if (el.classList.contains("voile") && ev.target !== el) return; return fermerFenetre(); }
    if (a === "theme") return CV.basculerTheme();
    if (a === "demarrer") return demarrer();
    if (a === "nouveau") return ecranNouveau();
    if (a === "creer") return creer();
    if (a === "note") return note();
    if (a === "connexion") return ecranConnexion();
    if (a === "entrer") return entrer();
    if (a === "calendrier") { fermer(); return sansCompte ? dessinerSansCompte() : calendrier(); }
    if (a === "continuer") return entrerPlanque();
    if (a === "pas-moi-planque") return quitterPlanque();
    if (a === "sans-compte") return ouvrirSansCompte();
    if (a === "relier") return relier();
    if (a === "relier-oui") return relierOui();
    if (a === "aller-relier") { noterRelier(true); return; } // la navigation suit le lien
    if (a === "pas-moi-code") { questionRelier = false; fermer(); abandonner(); return demarrer(); }
    if (a === "mes-calendriers") return CV.rpc("cv_reprise", { p_jeton: session.jeton }).then(function (r) { if (r.ok) apresEntreeSansLien(r); });
    if (a === "case") return fenetreCase(+el.getAttribute("data-n"));
    if (a === "jouer") return jouer(+el.getAttribute("data-n"), +el.getAttribute("data-niv"));
    if (a === "corrige") return corrige(+el.getAttribute("data-n"));
    if (a === "renvoyer") return envoyer().then(calendrier);
    if (a === "compte") return compte();
    if (a === "choisir") { choisir(el.getAttribute("data-id")); return calendrier(); }
    if (a === "changer") { fermer(); return CV.rpc("cv_reprise", { p_jeton: session.jeton }).then(function (r) { if (r.ok) { calId = null; choisirCalendrier(r.calendriers || []); } }); }
    if (a === "rejoindre") {
      return CV.rpc("cv_rejoindre", { p_jeton: session.jeton, p_code_calendrier: codeLien }).then(function (r) {
        if (!r.ok) return erreur(r.message);
        choisir(r.calendrier); calendrier();
      });
    }
    if (a === "pas-rejoindre") { codeLien = ""; return choisirCalendrier(apresEntree.cals || []); }
    if (a === "pas-moi") {
      // les résultats en attente restent sur l'appareil, rattachés à cet·te élève seulement, jusqu'à leur échéance
      var mes = attente();
      if (mes.length && !window.confirm("Des résultats attendent encore sur ce téléphone. Quitter quand même ? Ils y restent jusqu'au " + jusquA(mes) +
        " : ils partiront si tu reviens avant sur ce téléphone avec ton code. Personne d'autre ne peut les envoyer.")) return;
      // T298 : « Me déconnecter » ferme les deux, la session du Calendrier et la planque ouverte sur l'appareil
      var parPlanque = BRANCHE && (session.planque || session.relie), planqueOuverte = BRANCHE && !!CC.qui();
      fermer(); CV.rpc("cv_deconnexion", { p_jeton: session.jeton }); effacerAppareil(true); noterRelier(false);
      if (parPlanque || planqueOuverte) { avatarFiche = null; return CC.quitter().then(function () { if (parPlanque) return demarrer(); ecranConnexion("Session fermée sur cet appareil (ta planque aussi). Pour revenir, tape ton code.", "info"); }); }
      return ecranConnexion("Session fermée sur cet appareil. Pour revenir, tape ton code.", "info");
    }
    if (a === "effacer") {
      if (!window.confirm(BRANCHE && (session.planque || session.relie) ? "Effacer ton compte du Calendrier, tes calendriers et tous tes résultats ici ? C'est définitif. Ta planque reste." : "Effacer ton compte, tes calendriers et tous tes résultats ? C'est définitif.")) return;
      effacerApres.relie = !!(session.planque || session.relie);
      return CV.rpc("cv_effacer_moi", { p_jeton: session.jeton }).then(function (r) {
        if (!r.ok) return erreur(r.message || "L'effacement n'a pas marché : réessaie.", "calendrier");
        fermer(); effacerAppareil();
        afficher("efface", bandeau() + '<div class="message ok" role="status">' + (BRANCHE && (session === null) && effacerApres.relie
          ? "Ton compte du Calendrier et tes résultats sont effacés, dans la base et sur cet appareil. Ta planque (avatar, crédits, hauts faits) reste : elle s'efface dans ta planque."
          : "Ton compte et tes résultats sont effacés, dans la base et sur cet appareil.") + "</div>");
      });
    }
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") fermerFenetre();
    if (ev.key === "Enter" && ev.target.tagName === "INPUT") {
      var id = ev.target.id;
      if (id === "code-relier") { ev.preventDefault(); return relierOui(); }
      if (id === "pseudo") { ev.preventDefault(); creer(); } else if (id === "chiffres") { ev.preventDefault(); note(); } else if (id === "code") { ev.preventDefault(); entrer(); }
    }
  });
  window.CV_ELEVE = { etat: function () { return etatCal; }, attente: attente };
  demarrer();
})();
