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
   garde rien, ni en ligne ni sur l'appareil. Sans ce réglage, la page est celle d'avant T294, mot pour mot, sauf
   l'écran du calendrier, qui montre depuis T426 la carte (voir LA CARTE plus bas), sans un mot de la planque.
   LES INVARIANTS DE L'APPAREIL (T298, après le quatrième tour du Gardien T299), avec le réglage « vacances ». Ils sont
   tenus par construction :
   - I1. Une session du Calendrier reliée à une planque (entrée par la planque, ou code relié, quel que soit le chemin
     du lien) ne vit sur l'appareil que tant que CETTE planque y est ouverte (même marque : CompteCommun.qui().marque,
     une empreinte du jeton). Planque fermée, expirée, absente de cet onglet, ou différente : la session est abandonnée
     (fermée en base et sur l'appareil) avant tout affichage. Un code relié tapé ici n'ouvre pas de session : on entre
     par sa planque. Pas de planque ouverte, pas de calendrier relié.
   - I2. Le Calendrier n'affiche jamais le code d'un compte que la base dit relié (ce code ouvre la planque) : il la
     consulte juste avant de montrer un code (« Mon compte », « Voici ton code »), même dans une page restée ouverte,
     puis, tant qu'un code est à l'écran, toutes les 20 secondes environ, onglet au premier plan (onglet caché : aucune
     demande). Relié : la session est abandonnée (I1). La base ne le confirme plus : tous les codes à l'écran (dans la
     page et dans la fenêtre) sont retirés ensemble, et la session reste sur l'appareil quand la base ne répond pas
     (pas de réseau, rien en 10 secondes, erreur du service comme un 503) ; quand la base répond que la session
     n'existe plus, elle est fermée ici aussi : tout de suite à l'ouverture d'un code, à la demande suivante pendant
     la veille (« Réessayer »). Au retour au premier plan, la page redemande tout de suite à la base, mais ne réagit
     qu'à « relié » ; une base qui ne répond plus n'est vue qu'au tour suivant de la veille. Relié ailleurs, un code
     déjà affiché peut donc rester à l'écran une trentaine de secondes au plus, onglet au premier plan (onglet caché :
     à compter de son retour) : c'est l'onglet laissé ouvert, dit dans le risque (calendrier/supabase/LISEZMOI.md).
     Sans code à l'écran, la veille s'arrête : aucune demande de plus. Le code d'un ancien compte non relié n'est
     montré qu'à la session qui lui est accordée.
   - I3. L'intention de relier (« Aller à ma planque » depuis « Relier à ma planque ») est consommée au premier retour
     de cette session, relié ou non, question ouverte ou non.
   - I4. Rien d'une session non accordée n'est dessiné, lu ni atteignable : la question « Relier … ? » s'ouvre sur un
     fond neutre, page inerte ; aucune session ne se relie sans que la personne présente retape le code.
   - I5. Sans « C'est mon téléphone », toute session (planque ou code) vit dans l'onglet seulement, un jour au plus.
   Où ils sont tenus (T402) :
   - les décisions sont dans le portier (calendrier/eleve-portier.js), en fonctions pures : accordee (I1, I4),
     codeAffichable (I2), intention et intentionValide (I3), nouvelleSession (I5). Ici, sessionAccordee() et
     codeAffichable() ne font que lui demander ;
   - deux portes, toutes deux gardées, dessinent seules un écran entier ou ouvrent une fenêtre : afficher() pour la page
     (le jeu compris), ouvrirFeuille() pour la fenêtre ; elles consultent sessionAccordee() avant de dessiner, et
     renoncer() sinon (abandonner la session, repartir du début). calendrier(), compte(), jouer() et reverifier() la
     consultent aussi avant d'appeler la base. fermer() retire la fenêtre ;
   - après le dessin d'un écran, cinq mises à jour partielles, nommées, écrivent encore dans la page sans repasser par
     une porte : la jauge (lancerDirect), l'avatar (dessinerMonAvatar), les messages de la question « Relier … ? »
     (relierOui), le jeu, dans #jeu (CV.jouer, arrêté par afficher() au dessin suivant, par actif) et, depuis T426, la
     carte, dans #carte (dessinerCarte : la route, les balises, l'avatar qui marche ; arrêtée de même, par actif). Une
     réponse de la base n'y est dessinée que pour la session qui l'a demandée (et, pour la jauge, le même calendrier) ;
     chaque attente de la carte (l'avatar de la planque, un pas de la marche, la bulle, un changement de largeur)
     commence par encore() : la même session, le même calendrier, le même état, le même écran, et elle dans actif ;
   - un code ne s'affiche que par avecCodeVerifie() (cv_reprise juste avant, puis codeAffichable ; relié ou injoignable :
     pas de code), seule à appeler les deux écrans qui le montrent ; puis veillerCode() redemande à la base tant qu'un
     code est à l'écran (afficher() et fermer() l'arrêtent dès qu'il n'y en a plus), et retirerCode() les retire tous
     ensemble ; l'attente n'a aucun bouton ; demarrer() consomme l'intention (I3) ; garderSession() demande au portier
     où vit la session (I5).
   Table des états : calendrier/supabase/LISEZMOI.md. Un écran de plus : une fonction qui dessine par afficher(), se
   déclare dans actif s'il tourne, et ajoute ses boutons dans ACTIONS (ce qu'a fait la carte, T426).
   LA CARTE (T426, « Le relais des balises », maquette et feuille du Designer : assets/carte-calendrier.css) : la vue
   par défaut du calendrier (« Ta route ») ; « Voir les cases » montre la vue d'avant (tuiles, « À faire maintenant »,
   la grille), « Voir ma route » y revient, sans rien redemander à la base. Le calcul est dans calendrier/carte.js
   (fonctions pures). Tout se déduit de ce que la base rend déjà (cv_calendrier, ou cv_calendrier_sans_compte) : rien de
   nouveau en base, rien de gardé sur l'appareil (la vue choisie et la place de l'avatar restent en mémoire, le temps
   que la page est ouverte). L'avatar : celui de la planque (avec le réglage, entrée par la planque ou code relié, dont
   la planque est alors ouverte ici, I1 ; lu par commun_reprise, comme la vignette d'avant) ; sinon l'Esprit en capuche et le margouillat, le compagnon de départ de tout le
   monde, qui ne sont l'avatar de personne. Avec plusieurs thèmes par jour, le chemin d'un jour est sa première
   branche réussie (le fait_le que la base rend déjà).
   Essais : scripts/tests/test_calendrier_invariants.py (toutes les combinaisons), test_calendrier_portier.js (les
   décisions, sans navigateur), test_calendrier_structure.py (les deux portes, les cinq mises à jour partielles et
   leurs gardes, le code), test_calendrier_veille.py (la veille d'un code affiché), test_calendrier_envoi.py (l'envoi
   différé d'un résultat), test_calendrier_carte.js et test_calendrier_carte.py (la carte). */
(function () {
  "use strict";
  var CV = window.CV, esc = CV.esc, P = CV.portier, racine = document.getElementById("app");
  var UN_JOUR = 86400000, TRENTE_JOURS = 30 * UN_JOUR;
  // l'intention de relier vaut 15 minutes (I3)
  var DELAI_RELIER = 15 * 60000;
  // une empreinte du code (cyrb53) : elle rattache les données à l'élève sans écrire son code (le portier)
  var empreinte = P.empreinte;
  var params = new URLSearchParams(location.search);
  var codeLien = (params.get("c") || params.get("classe") || "").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 4);
  // T402 : L'ÉTAT DE LA PAGE, tout entier ici (rien n'est déclaré ailleurs) :
  // - session : la session du Calendrier (null : personne ; voir garderSession) ; codeLien : le calendrier du lien ;
  // - etatCal, calId : le calendrier montré (gardé en mémoire seulement) ; banques, tables : les exercices chargés ;
  // - vue : l'écran montré ; actif : l'écran qui tourne ({ vue, arreter } : le jeu) ; minuterie : la jauge en direct ;
  // - questionRelier : vrai tant que la question « Relier … ? » est ouverte pour une session pas accordée à la personne
  //   présente ; seules les actions de la question marchent alors, toute autre abandonne la session (T299) ;
  // - sansCompte : le calendrier du lien, joué sans compte ; calsDuLien : les calendriers de l'élève, quand le lien en
  //   propose un autre ;
  // - avatarFiche, derniersGains, creditsHF, attenteHF, annonceRelier, planqueFermee : ce que la planque a dit
  //   (l'avatar, les gains pas encore montrés, les crédits des hauts faits, le message du lien, la planque fermée) ;
  // - T426 : vueCal, la vue du calendrier (« route » : la carte, par défaut ; « cases » : les tuiles et la grille, comme
  //   avant), horsLigneVu (le calendrier montré est celui d'avant la coupure du réseau), routeVue (où l'avatar se tenait
  //   au dernier dessin de la carte, et quelles balises étaient rallumées : pour qu'il marche jusqu'à sa nouvelle place).
  //   En mémoire seulement : rien de cela n'est gardé sur l'appareil.
  menage();
  var session = lireSession(), etatCal = null, calId = null, banques = {}, tables = {}, minuterie = null;
  var vue = "", actif = null, questionRelier = false, sansCompte = null, calsDuLien = null;
  var vueCal = "route", horsLigneVu = false, routeVue = null;
  var avatarFiche = null, derniersGains = null, creditsHF = null, attenteHF = Promise.resolve(), annonceRelier = null, planqueFermee = false;
  if (session) calId = repris(cleEleve("calendrier"), null);

  // ------------------------------------------------------------ T294 : le compte commun (la planque)
  // Branché seulement si le site le dit (COMPTE_COMMUN_CODE_DANS contient « vacances », jour du collage
  // de vacances_0003) et que le module du compte commun est là, en service. Sinon : la page d'avant.
  var CC = window.CompteCommun || null, BRANCHE = brancher();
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
  // I5 : où vit la session (l'onglet ou le navigateur) et combien de temps, le portier le décide (nouvelleSession).
  // T299 (quatrième tour) : avec le réglage, tout code du Calendrier entré sans « C'est mon téléphone », relié ou
  // non, vit dans l'onglet seulement : un autre onglet ne peut ni l'y lire ni le relier à sa planque (sans le
  // réglage, comme avant : dans le navigateur, un jour)
  function garderSession(r, garder, marque) {
    session = P.nouvelleSession(r, garder, marque, BRANCHE, Date.now());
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
  function fermerSession() { CV.ecrire("session", null); ecrireOnglet(null); session = null; calId = null; }
  // T298 : la session du Calendrier ne passe jamais avant la planque ouverte sur l'appareil.
  // - entrée par la planque : valable tant que la même planque est ouverte (même marque) ;
  // - un code du Calendrier : valable s'il n'y a aucune planque ouverte, ou si c'est celle à laquelle il a été relié
  //   sur cet appareil ; ou, une fois, au retour de « Relier à ma planque » (dans cet onglet, dans l'heure).
  // LE SEUL ENDROIT qui décide si la session du Calendrier est accordée à la personne présente (I1, I4).
  // La règle est celle du portier (accordee) : reliée à une planque, seulement avec CETTE planque ouverte ici ; un ancien
  // code non relié, seulement si aucune planque n'est ouverte ici (sinon : la question, ou l'abandon).
  function sessionAccordee() { return P.accordee(session, BRANCHE, function () { return CC.qui(); }); }
  // LE SEUL ENDROIT qui donne un code du Calendrier à afficher (I2) : jamais celui d'un compte que la base dit relié,
  // jamais celui d'une session qui n'est pas accordée à la personne présente
  // I2 par construction (le portier, codeAffichable) : seulement sur une réponse fraîche de la base qui dit « pas relié »
  // (jamais sur la foi d'un drapeau gardé, qui peut dater : le compte a pu être relié depuis, dans un autre onglet)
  function codeAffichable(rep) { return P.codeAffichable(session, BRANCHE, rep, sessionAccordee); }
  // I2 : avant de montrer un code, demander à la base si ce compte est relié ; relié : I1 (abandon) ; base injoignable :
  // pas de code. suite(code, r) reçoit le code à montrer, ou null, et la réponse de la base (rien sans le réglage).
  // T410 : une base injoignable ne confirme pas non plus un code déjà affiché dans la page (« Mon compte » ouvert sur
  // « Voici ton code ») : il est retiré avant que la fenêtre dise « Ton code ne s'affiche pas pour l'instant ».
  // T419 (Gardien T415, cas E) : trois sortes de réponse, comme la veille.
  // - la base répond « pas relié » ou « relié » (r.ok) : le code, ou I1 ;
  // - la base répond que la session n'existe plus (r.ok faux, sans reseau ni panne : « Ta session a expiré… ») : la
  //   session est fermée ici aussi, et la page repart du début (comme avant) ;
  // - la base ne répond pas : aucun code, la session reste. Pas de réseau (r.reseau) ou rien en 10 secondes : comme
  //   T410 (un code de la page laisse la place à « Pas de réseau », avec « Réessayer » ; « Mon compte » dit « pas de
  //   réseau »). Une erreur du service (r.panne : 503, réponse illisible) : la fenêtre ne s'ouvre pas, un code de la
  //   page part, et la page montre le message de l'erreur, avec « Réessayer ». Une réponse arrivée après les 10
  //   secondes ne compte que si elle dit « relié » (I1).
  function avecCodeVerifie(suite) {
    if (!BRANCHE) return suite(codeAffichable(null));
    var s0 = session, repondu = false;
    var minuteur = setTimeout(function () { if (!repondu) { repondu = true; conclure({ ok: false, reseau: true, message: CV.PAS_DE_RESEAU }); } }, ATTENTE_BASE);
    CV.rpc("cv_reprise", { p_jeton: s0.jeton }).then(function (r) {
      var tard = repondu; repondu = true; clearTimeout(minuteur);
      if (session !== s0) return;
      if (tard) { if (r.ok) { session.relie = !!r.relie; ecrireSession(); if (!sessionAccordee()) renoncer(); } return; }
      conclure(r);
    });
    function conclure(r) {
      if (session !== s0) return;
      if (!r.ok && !r.reseau && !r.panne) { fermer(); fermerSession(); return demarrer(); }
      if (r.ok) { session.relie = !!r.relie; ecrireSession(); }
      if (!sessionAccordee()) return renoncer();
      if (r.panne) { fermer(); return erreur(r.message); }
      var code = codeAffichable(r);
      if (!r.ok) retirerCode(s0, r);
      suite(code, r);
      veillerCode(s0);
    }
  }
  // T402 (la suite laissée le 9/12) : TANT QU'UN CODE EST À L'ÉCRAN, la page redemande à la base, toutes les 20 secondes
  // environ (onglet au premier plan ; onglet caché, le tour passe sans demande), si ce compte a été relié ailleurs (I2) :
  // - relié : la session suit I1 (abandonnée), le code part avec elle ;
  // - pas relié : le code reste ;
  // - toute autre réponse (la session n'existe plus, erreur du service, pas de réseau, ou rien en 10 secondes) : la
  //   base ne confirme plus, TOUS les codes à l'écran sont retirés ensemble (T410), sans fermer la session : un code
  //   dans la page (« Voici ton code ») laisse la place au message, avec « Réessayer », et la fenêtre ouverte
  //   par-dessus se ferme ; un code dans la fenêtre seulement (« Mon compte ») : elle se redessine sans code (pas de
  //   réseau, rien en 10 secondes : « pas de réseau ») ou se ferme (toute réponse de refus). Le geste suivant
  //   redemande à la base.
  // T419 : au retour au premier plan, reverifier() demande tout de suite à la base, mais ne réagit qu'à « relié » ; une
  // base qui ne répond plus n'est vue qu'au tour suivant de la veille (dans 20 secondes au plus, puis 10 d'attente).
  // T410 : la veille ne tourne que si un code est vraiment à l'écran (une case .grand-code non vide, dans la page sur
  // l'écran « Voici ton code », ou dans la fenêtre) : afficher() et fermer() l'arrêtent dès qu'il n'y en a plus, et
  // avecCodeVerifie() la relance après avoir montré un code. Sans le réglage, aucune.
  var VEILLE_CODE = 20000, ATTENTE_BASE = 10000, veille = null;
  function codeDans(el) { var g = el && el.querySelector(".grand-code"); return !!(g && g.textContent.trim()); }
  function codesALEcran() { return { page: vue === "code" && codeDans(racine), fenetre: codeDans(document.querySelector(".voile")) }; }
  function codeALEcran() { var c = codesALEcran(); return c.page || c.fenetre; }
  function arreterVeille() { clearInterval(veille); veille = null; }
  function veillerCode(s0) {
    arreterVeille();
    if (!codeALEcran()) return;
    veille = setInterval(function () {
      if (session !== s0 || !codeALEcran()) return arreterVeille();
      if (document.visibilityState !== "visible") return;
      var repondu = false, minuteur = setTimeout(function () { if (!repondu) { repondu = true; retirerCode(s0, { ok: false, reseau: true, message: CV.PAS_DE_RESEAU }); } }, ATTENTE_BASE);
      CV.rpc("cv_reprise", { p_jeton: s0.jeton }).then(function (r) {
        var tard = repondu; repondu = true; clearTimeout(minuteur);
        if (session !== s0) return;
        if (r.ok) { session.relie = !!r.relie; ecrireSession(); if (!sessionAccordee()) return renoncer(); return; }
        if (!tard) retirerCode(s0, r);
      });
    }, VEILLE_CODE);
  }
  // T410 (Gardien T407, A1) : retirer TOUS les codes à l'écran, et non l'un ou l'autre. Un code dans la page : la fenêtre
  // se ferme d'abord (la page redevient atteignable), puis la page montre le message, avec « Réessayer ».
  function retirerCode(s0, r) {
    if (session !== s0) return;
    var c = codesALEcran();
    if (c.page) { fermer(); return erreur(r.message || CV.PAS_DE_RESEAU); }
    if (c.fenetre) return r.reseau ? compteCode(null, attente().length) : fermer();
  }
  // T299 : l'intention de relier est notée quand l'élève touche « Aller à ma planque » dans la fenêtre « Relier » ;
  // elle vaut pour cette session du Calendrier seulement (son propriétaire et l'empreinte de son jeton), dans cet
  // onglet, 15 minutes. Elle ne relie rien : au retour, la question nomme les deux comptes, et il faut retaper son
  // code du Calendrier pour relier.
  function relierAttendu() {
    try {
      return P.intentionValide(JSON.parse(sessionStorage.getItem("cv:relier") || "null"), session, Date.now());
    } catch (e) { return false; }
  }
  function noterRelier(oui) {
    try {
      if (oui && session) sessionStorage.setItem("cv:relier", JSON.stringify(P.intention(session, Date.now(), DELAI_RELIER)));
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
  // T402 : LA réponse à un refus du portier (I1, I4) : fermer la fenêtre, abandonner la session, repartir du début.
  // Partout où la page la donnait mot pour mot (« questionRelier = false; fermer(); abandonner(); return demarrer(); »).
  function renoncer() { questionRelier = false; fermer(); abandonner(); return demarrer(); }
  // au retour sur la page (onglet remis au premier plan, retour arrière, planque changée dans un autre onglet)
  function reverifier() {
    // I1, I2 : un ancien code non relié a pu être relié dans un autre onglet : la base le dit, la session suit I1
    if (BRANCHE && session && !sansCompte && !questionRelier && !session.planque && !session.relie && sessionAccordee()) {
      var s0 = session;
      CV.rpc("cv_reprise", { p_jeton: s0.jeton }).then(function (r) {
        if (session !== s0 || !r.ok || !r.relie) return;
        session.relie = true; ecrireSession(); renoncer();
      });
    }
    if (questionRelier && session && !CC.qui()) return renoncer();
    if (!session || sansCompte || sessionAccordee()) return;
    // T402 : renoncer() (et non plus « fermer(); abandonner(); demarrer(); ») : la question « Relier … ? » ouverte au
    // départ ne survit pas à l'abandon (avant, le premier clic sur l'écran suivant était perdu)
    renoncer();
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
      // T426 : la base ne répond pas (pas de réseau, page hors service, ou erreur du service, que commun.js marque panne :
      // un statut HTTP d'erreur, une réponse illisible comme un 503 au corps non JSON) : le résultat reste sur l'appareil
      // et repartira. Avant T426, un 503 au corps non JSON (« Réponse illisible (503). ») passait pour le refus définitif
      // de la base (« Résultat illisible : il n'a pas été gardé. ») : le résultat était retiré, donc perdu, et la fin de
      // partie disait « Résultat enregistré. ». Seule une réponse de la base elle-même (ni reseau ni panne) le retire.
      if (r.reseau || r.horsService || r.panne) return null;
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
  // T402 : LA SEULE porte qui dessine un écran entier de la page (#app). Elle demande la décision du portier avant de
  // dessiner : rien d'une session non accordée n'est rendu (sauf l'attente, sans bouton, et le fond neutre de la
  // question). L'autre porte est celle de la fenêtre, ouvrirFeuille(), gardée de même ; elle seule ouvre une fenêtre.
  // Après le dessin, seules cinq mises à jour partielles écrivent encore dans la page : la jauge (lancerDirect),
  // l'avatar (dessinerMonAvatar), les messages de la question « Relier … ? » (relierOui), le jeu (CV.jouer, dans #jeu)
  // et la carte (dessinerCarte, dans #carte) ; une réponse de la base n'y est dessinée que pour la session qui l'a
  // demandée (session === s0). scripts/tests/test_calendrier_structure.py vérifie, en lisant le texte, que rien
  // d'autre n'écrit dans la page (le contenu, l'ajout ou le retrait d'un élément, la valeur d'un champ, les attributs,
  // la classe et le style les plus courants, écrits par leur nom, et l'avatar du moteur), et ces gardes. Il ne voit pas
  // une écriture par un nom calculé (el[nom] = …) ni par une propriété ou une méthode moins courante (la liste :
  // docs/VERIFICATION.md) ; aucune n'est employée ici.
  // Un écran qui tourne (le jeu, la carte et la marche de son avatar) se déclare dans actif ({ vue, arreter }) après
  // s'être dessiné : afficher() l'arrête dès que la page est redessinée, même pour le même écran (la carte redessinée
  // ne laisse pas tourner l'ancienne). o.telQuel : ni focus ni défilement (le jeu les règle lui-même) ; o.large et
  // o.barre : la carte (la largeur de la page, la place de la barre du bas).
  function afficher(v, html, o) {
    if (BRANCHE && session && v !== "question" && v !== "attente" && !sessionAccordee()) return renoncer();
    vue = v; if (actif) { actif.arreter(); actif = null; }
    racine.innerHTML = html + CV.pied();
    // T426 : la carte prend la largeur de la page (o.large) et laisse la place de la barre du bas (o.barre) ; tout
    // autre écran garde la page d'avant (seulement la classe page)
    racine.classList.toggle("large", !!(o && o.large));
    racine.classList.toggle("route-avec-barre", !!(o && o.barre));
    if (veille && !codeALEcran()) arreterVeille(); // T410 : plus de code à l'écran, plus de veille
    if (o && o.telQuel) return;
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
          // T419 : avec le réglage, une erreur du service (503…) ne ferme pas non plus la session ici : « Réessayer »
          // après « Voici ton code » ne doit pas perdre un code pas encore noté ; seule la base dit qu'elle n'existe plus
          if (r.reseau || (BRANCHE && r.panne)) return erreur(r.message);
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
        calsDuLien = cals;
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
  function accueil(k) {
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
    avecCodeVerifie(function (code, r) {
      // T410 (Gardien T407, A3) : avec le réglage, jamais « Voici ton code » sans code (« regarde ton code » y demandait
      // de regarder un code absent). La base ne répond pas : le message, avec « Réessayer », comme au rechargement. Le
      // compte est relié à cette planque (relié ici, depuis « Mon compte ») : on entre par la planque, il n'y a plus
      // de code à noter, le calendrier.
      if (BRANCHE && !code) {
        if (r && r.ok) { garde(cleEleve("note"), null); return calendrier(); }
        return erreur((r && r.message) || CV.PAS_DE_RESEAU);
      }
      ecranCodeVu(msg, code);
    });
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
    if (BRANCHE && (questionRelier || !sessionAccordee())) return renoncer();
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
  // T426 : deux vues du même calendrier, sans rien demander de plus à la base : la carte (« Ta route », par défaut) et
  // les cases (les tuiles, « À faire maintenant » et la grille, comme avant) ; on passe de l'une à l'autre d'un bouton.
  function dessinerCalendrier(horsLigne) {
    horsLigneVu = !!horsLigne;
    if (vueCal === "route" && CV.carte) return dessinerRoute(horsLigne);
    var e = etatCal, cal = e.calendrier, s = e.score, cases = e.cases;
    var aFaire = cases.filter(function (c) { return c.etat === "ouverte" && !enAttente(c).length; });
    var nAtt = attente().length;
    var html = bandeau(session.pseudo + " · " + cal.nom) +
      (horsLigne ? '<div class="message info" role="status">Pas de réseau : voici ton calendrier tel qu\'il était quand cette page l\'a chargé.</div>' : "") +
      (BRANCHE ? cartePlanqueCalendrier() : "") + messageAttente() + boutonVue("route") +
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
  function messageAttente() {
    var nAtt = attente().length;
    return nAtt ? '<div class="message info" role="status">' + nAtt + " résultat" + (nAtt > 1 ? "s attendent" : " attend") + ' sur ce téléphone jusqu\'au ' + esc(jusquA(attente())) + ' : ' + (nAtt > 1 ? "ils partiront" : "il partira") + ' dès que le réseau revient. <button class="lien" data-act="renvoyer">Réessayer maintenant</button></div>' : "";
  }
  // le bouton qui passe d'une vue à l'autre (T426)
  function boutonVue(vers) {
    return vers === "route" ? '<p class="vue-bascule"><button class="lien" data-act="vue-route">Voir ma route</button></p>' : "";
  }

  // ------------------------------------------------------------ T426 : la carte, « Le relais des balises »
  // La page : l'en-tête, la ligne de l'élève, la carte (vide : dessinerCarte() la remplit, une fois sa largeur connue),
  // et à côté (sur ordinateur) ou dessous, « Aujourd'hui », les chemins (plusieurs thèmes par jour) et la classe ; sur
  // téléphone, « Aujourd'hui » passe dans la barre du bas. Tout vient de l'état déjà lu (cv_calendrier) : aucune demande
  // de plus à la base. Le calcul de la carte est dans calendrier/carte.js (fonctions pures).
  function modeleCarte() {
    var titres = {}, envoi = {};
    Object.keys(banques).forEach(function (t) { if (banques[t]) titres[t] = CV.themeDe(banques[t]).titre || t; });
    if (!sansCompte) attente().forEach(function (a) { if (a.calendrier === calId) envoi[a.numero] = true; });
    return CV.carte.preparer(etatCal, { sansCompte: !!sansCompte, envoi: envoi, titres: titres });
  }
  function dessinerRoute(horsLigne) {
    var e = etatCal, cal = e.calendrier, m = modeleCarte(), sc = !!sansCompte, credits = BRANCHE && !sc && session && (session.planque || session.relie);
    var tete = sc ? bandeau(cal.nom + " · sans compte") +
        '<div class="message info" role="status">Tu joues sans compte : rien n\'est gardé, ni ici ni en ligne. Pour garder tes cases et gagner des crédits pour ton avatar, entre avec le code de ta planque.</div>' +
        '<div class="pile"><a class="btn large" href="' + esc(lienPlanque()) + '">Aller à ma planque</a></div>'
      : bandeau(session.pseudo + " · " + cal.nom) +
        (horsLigne ? '<div class="message info" role="status">Pas de réseau : voici ton calendrier tel qu\'il était quand cette page l\'a chargé.</div>' : "") +
        ligneEleve(m) + messageAttente();
    var recit = !m.fini && m.allumees === 0 ? '<p class="route-recit">Les balises de la Flottille se sont éteintes pour les vacances. Chaque case réussie en rallume une sur ta route.' +
      (credits ? " Avec ta planque, chaque case validée rapporte 5 crédits à ton avatar, une fois par case, et chaque haut fait en rapporte aussi." : "") + "</p>" : "";
    var html = tete + recit + '<div class="route-mise"><div><section class="route-boite" aria-labelledby="t-carte"><div class="route-tete"><h2 id="t-carte">Ta route</h2>' +
      '<button class="route-lien" data-act="retrouver">Me retrouver</button><button class="route-lien" data-act="vue-cases">Voir les cases</button></div>' +
      '<div class="route-defile" id="defile"><ol class="route-carte" id="carte"></ol></div></section></div>' +
      '<aside class="route-cote" aria-label="À côté de ta route">' + coteRoute(m, credits) + (sc ? "" : jauge(e.classe)) + "</aside></div>";
    var barre = barreRoute(m);
    afficher(sc ? "sans-compte" : "calendrier", html + barre, { large: true, barre: !!barre });
    if (vue !== (sc ? "sans-compte" : "calendrier")) return; // la porte a refusé (I1, I4) : rien de plus
    dessinerCarte();
    if (!sc) lancerDirect();
  }
  // la ligne de l'élève : qui, combien de balises rallumées, combien de jours différents ; aucun total, aucun rang.
  // Avec la planque : son lien, et les gains annoncés par la base (ou « Relier à ma planque »).
  function ligneEleve(m) {
    var j = etatCal.score.jours_differents || 0, n = m.allumees;
    var t = n === 0 ? "Aucune balise rallumée pour l'instant." : n + " balise" + (n > 1 ? "s rallumées" : " rallumée") + " · " + j + " jour" + (j > 1 ? "s différents" : " joué");
    if (BRANCHE && !(session.planque || session.relie)) return '<div class="route-eleve"><b>' + esc(session.pseudo) + '</b><span class="route-doux">' + esc(t) + "</span></div>" + cartePlanqueCalendrier();
    var g = BRANCHE ? prendreGains() : null, annonce = BRANCHE && annonceRelier ? '<div class="message ok" role="status">' + esc(annonceRelier) + "</div>" : "";
    if (BRANCHE) annonceRelier = null;
    return '<div class="route-eleve"><b>' + esc(session.pseudo) + '</b><span class="route-doux">' + esc(t) + "</span>" +
      (BRANCHE ? '<a href="' + esc(lienPlanque()) + '">Mon avatar et ma planque</a>' : "") + "</div>" + annonce + (BRANCHE ? lignesGains(g) : "");
  }
  function coteRoute(m, credits) {
    var auj = m.aujourdhui, c = m.duJour, fourches = m.mode === "chaque_theme", h, d = m.jours.filter(function (x) { return x.jour === auj; })[0];
    if (m.fini) {
      h = "<h2 id=\"t-auj\">Les vacances sont finies</h2><p>Toutes les cases restent ouvertes : " + (m.sansCompte ? "tu peux les jouer, et revoir les corrigés." : "tu peux rallumer les balises qui manquent, et revoir les corrigés.") + "</p>";
    } else if (!c.length) {
      h = "<h2 id=\"t-auj\">Aujourd'hui</h2><p>" + prochaine(etatCal.cases, auj) + "</p>";
    } else if (!fourches) {
      var x = c[0];
      h = "<h2 id=\"t-auj\">Aujourd'hui</h2>" + (x.allumee ? "<p>La case du jour est faite. " + prochaine(etatCal.cases, auj) + "</p>"
        : "<p><b>" + esc(CV.carte.long(auj)) + "</b><br>" + esc(x.titre) + (x.envoi ? " : ton résultat attend d'être envoyé." : "") + "</p>" +
          '<div class="pile"><button class="btn plein large" data-act="case" data-n="' + x.numero + '">Jouer la case du jour</button></div>');
    } else if (d && d.chemin !== null) {
      h = "<h2 id=\"t-auj\">Aujourd'hui</h2><p>Ton chemin du jour passe par « " + esc(d.cases[d.chemin].titre) + " ». Les autres branches restent ouvertes. " + prochaine(etatCal.cases, auj) + "</p>";
    } else {
      h = "<h2 id=\"t-auj\">Aujourd'hui</h2><p><b>" + esc(CV.carte.long(auj)) + "</b><br>" + (m.sansCompte ? "Choisis une branche : une par thème." :
        "Choisis ton chemin : une branche par thème. La première que tu rallumes devient ton chemin du jour ; les autres restent ouvertes.") + "</p>" +
        '<div class="pile"><button class="btn plein large" data-act="aller-jour">' + (m.sansCompte ? "Voir les branches du jour" : "Choisir mon chemin") + "</button></div>";
    }
    var n = fourches ? m.joursRates.length : m.aRallumer.length;
    if (n && !m.sansCompte) h += '<p class="doux mt">' + (fourches ? n + " jour" + (n > 1 ? "s" : "") + " sans chemin" : n + " balise" + (n > 1 ? "s" : "") + " à rallumer") +
      " : rien n'est perdu, " + (fourches ? "une branche" : "une case") + " se rattrape.</p>";
    var out = '<section class="carte route-aujourd" aria-labelledby="t-auj">' + h + "</section>";
    if (fourches) out += '<section class="carte" aria-labelledby="t-leg"><h2 id="t-leg">Les chemins</h2><ul class="route-legende">' +
      '<li><svg viewBox="0 0 40 12" aria-hidden="true"><path d="M2 6h36" class="l-pris"/></svg>ton chemin, rallumé</li>' +
      '<li><svg viewBox="0 0 40 12" aria-hidden="true"><path d="M2 6h36" class="l-detour"/></svg>un détour rallumé</li>' +
      '<li><svg viewBox="0 0 40 12" aria-hidden="true"><path d="M2 6h36" class="l-laisse"/></svg>une branche laissée, toujours ouverte</li></ul>' +
      (m.sansCompte ? "" : '<p class="doux mt">Le chemin d\'un jour est la première branche que tu rallumes ce jour-là.' + (credits ? " Chaque branche rallumée rapporte 5 crédits, celle du chemin comme les autres." : "") + "</p>") + "</section>";
    return out;
  }
  // sur le téléphone (moins de 900 px) : la case du jour reste sous le pouce
  function barreRoute(m) {
    var auj = m.aujourdhui, c = m.duJour, fourches = m.mode === "chaque_theme", d = m.jours.filter(function (x) { return x.jour === auj; })[0], quoi, bouton = "";
    if (m.fini) {
      var r0 = m.sansCompte ? null : m.cases.filter(function (x) { return !x.allumee; })[0];
      quoi = "<b>Les vacances sont finies</b>" + (m.sansCompte ? "Toutes les cases restent ouvertes." : esc(m.allumees + " balise" + (m.allumees > 1 ? "s rallumées" : " rallumée") + " sur " + m.cases.length));
      if (r0) bouton = '<button class="btn" data-act="case" data-n="' + r0.numero + '">Rallumer</button>';
    } else if (!c.length) return "";
    else if (!fourches) {
      if (c[0].allumee) return "";
      var n = m.sansCompte ? 0 : m.aRallumer.length;
      quoi = "<b>Aujourd'hui</b>" + esc(CV.carte.jourCourt(auj) + " · " + c[0].titre + (c[0].envoi ? " · envoi en attente" : n ? " · " + n + " à rallumer" : ""));
      bouton = '<button class="btn plein" data-act="case" data-n="' + c[0].numero + '">Jouer</button>';
    } else {
      if (d && d.chemin !== null) return "";
      quoi = "<b>Aujourd'hui</b>" + esc(CV.carte.jourCourt(auj) + " · " + (m.sansCompte ? "une branche par thème" : "choisis ton chemin"));
      bouton = '<button class="btn plein" data-act="aller-jour">Choisir</button>';
    }
    return '<div class="route-barre"><div class="route-quoi">' + quoi + "</div>" + bouton + "</div>";
  }
  // LA CINQUIÈME MISE À JOUR PARTIELLE (T426) : la carte, dans #carte, juste après afficher() (il faut sa largeur).
  // Elle écrit la route, les balises et l'avatar ; puis l'avatar marche (état « marche » du moteur 2.4) jusqu'à sa
  // nouvelle place quand une balise s'est rallumée depuis le dernier dessin, et la carte se redessine si sa largeur
  // change. Elle se déclare dans actif (afficher() l'arrête au dessin suivant) ; chacune de ses attentes (l'avatar de
  // la planque, chaque pas de la marche, la bulle, le changement de largeur) commence par encore() : la même session, le
  // même calendrier, le même état, le même écran, et toujours elle dans actif. Mouvement réduit : l'avatar est posé à
  // sa nouvelle place, sans marcher.
  function dessinerCarte() {
    var ol = document.getElementById("carte"), box = document.getElementById("defile");
    if (!ol || !box || !etatCal || !CV.carte) return;
    var s0 = session, c0 = calId, e0 = etatCal, v0 = vue, E = window.Equipage, moi = { vue: v0, arreter: arreter };
    var poignee = null, raf = 0, minuteurs = [], g = null, largeur = -1, posee = null;
    var calme = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    var m = modeleCarte(), cle = (s0 ? s0.proprio : "sans-compte") + "|" + (sansCompte ? sansCompte.calendrier.id || "" : c0);
    var avant = routeVue && routeVue.cle === cle ? routeVue : null, perso = !!(BRANCHE && s0 && (s0.planque || s0.relie) && !sansCompte); // relié : la même planque, ouverte ici (I1)
    function encore() { return session === s0 && calId === c0 && etatCal === e0 && vue === v0 && actif === moi; }
    function arreter() {
      cancelAnimationFrame(raf); minuteurs.forEach(clearTimeout); minuteurs = [];
      window.removeEventListener("resize", surTaille);
      if (poignee) poignee.detruire();
      poignee = null;
    }
    if (actif) actif.arreter();
    actif = moi;
    var lit = {}; m.cases.forEach(function (c) { if (c.allumee) lit[c.numero] = true; });
    function centrer(p, doux) {
      if (!p) return;
      var cible = Math.max(0, p.y - box.clientHeight * 0.48);
      if (doux && !calme) box.scrollTo({ top: cible, behavior: "smooth" }); else box.scrollTop = cible;
    }
    function poser(p) {
      var li = ol.querySelector(".route-avatar"); if (!li || !p) return;
      var q = CV.carte.placer(p.x, p.y, p.dy, g.AV, g.W);
      li.style.left = q.left + "px"; li.style.top = q.top + "px";
    }
    function creerAvatar(etat) {
      var z = ol.querySelector(".route-avatar > span");
      if (!z || !E || typeof E.creer !== "function") return;
      if (poignee) poignee.detruire();
      poignee = null;
      var desc = perso ? avatarFiche : E.neutre();
      if (!desc) return;
      try { poignee = E.creer(z, desc, { taille: g.AV, cadre: "entier", etat: etat, alt: "", net: true }); } catch (e) { poignee = null; }
    }
    function dessiner(eclats) {
      largeur = ol.clientWidth;
      g = CV.carte.route(m, largeur, { bulle: m.allumees === 0 });
      ol.classList.toggle("serre", !!g.serre);
      ol.style.height = g.H + "px";
      var ec = "";
      if (eclats && !calme) Object.keys(lit).forEach(function (n) { if (!avant.allumees[n]) { var b = g.balise(+n); if (b) ec += '<span class="route-eclat" style="left:' + b.x + "px;top:" + b.y + 'px"></span>'; } });
      ol.innerHTML = g.html + ec + '<svg class="route-trace" width="1" height="1" aria-hidden="true" focusable="false"><path id="route-mesure" fill="none" stroke="none" d=""/></svg>' +
        '<li class="route-avatar" aria-hidden="true"><span></span></li>';
    }
    function arrivee() { return m.mode !== "chaque_theme" && g.posIci.cle === g.etapes.length - 1; }
    // la marche : d'où l'avatar se tenait au dessin d'avant, jusqu'à sa nouvelle place, le long de la route
    function marcher(depuis) {
      var p = document.getElementById("route-mesure"), d = g.trajet(depuis, g.posIci);
      p.setAttribute("d", d);
      var L = p.getTotalLength(), t0 = null, DUREE = Math.min(3000, Math.max(800, L * 8));
      if (poignee) poignee.etat("marche");
      raf = requestAnimationFrame(function pas(t) {
        if (!encore()) return;
        if (!t0) t0 = t;
        var u = Math.min(1, (t - t0) / DUREE), e = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2, pt = p.getPointAtLength(e * L);
        poser({ x: pt.x, y: pt.y, dy: u < 1 ? (depuis.dy + (g.posIci.dy - depuis.dy) * u) : g.posIci.dy });
        if (u < 1) { raf = requestAnimationFrame(pas); return; }
        poser(g.posIci);
        if (poignee) { poignee.etat(arrivee() ? "tres_content" : "repos"); poignee.geste("saute", { duree: 1800 }); }
      });
    }
    function surTaille() {
      minuteurs.push(setTimeout(function () {
        if (!encore()) return;
        if (ol.clientWidth === largeur) return;
        cancelAnimationFrame(raf); dessiner(false); creerAvatar(arrivee() ? "tres_content" : "repos"); poser(g.posIci); centrer(g.posIci);
      }, 200));
    }
    dessiner(!!avant);
    // l'avatar avance s'il est plus loin qu'au dessin d'avant (il ne recule jamais) : il part d'où il était
    var depuis = avant && avant.pos.cle < g.posIci.cle && !m.sansCompte ? g.posDe(avant.pos) : null;
    routeVue = { cle: cle, pos: { cle: g.posIci.cle, i: g.posIci.i || 0, k: g.posIci.k || 0 }, allumees: lit };
    function commencer() {
      creerAvatar(depuis && !calme ? "repos" : arrivee() ? "tres_content" : "repos");
      if (depuis && !calme) { poser(depuis); centrer(g.posIci); marcher(depuis); }
      else { poser(g.posIci); centrer(g.posIci); }
      // la bulle du départ (phrase 4 de la liste fermée du moteur), au premier dessin, tant qu'aucune balise n'est rallumée
      if (!avant && m.allumees === 0 && !m.fini && poignee) minuteurs.push(setTimeout(function () { if (!encore()) return; if (poignee) poignee.bulle(4, null, { duree: 8000 }); }, 300));
    }
    if (perso && !avatarFiche) {
      poser(g.posIci); centrer(g.posIci);
      CC.reprendre().then(function (r) {
        if (session !== s0 || !encore()) return;
        if (r.ok && r.fiche) avatarFiche = r.fiche.avatar;
        else perso = false; // la planque ne répond pas : l'Esprit en capuche fait la route
        commencer();
      });
    } else commencer();
    window.addEventListener("resize", surTaille);
    moi.retrouver = function () { if (!encore() || !g) return; centrer(g.posIci, true); };
    moi.allerJour = function () {
      if (!encore() || !g) return;
      var p = g.carrefour ? g.carrefour(m.aujourdhui) : null;
      if (p) centrer({ y: p.y + 60 }, true);
      var b = ol.querySelector(".route-branche.du-jour .route-balise"); if (b) b.focus({ preventScroll: true });
    };
  }
  // T294 : en haut du calendrier, l'avatar de la planque et les gains, ou « Relier à ma planque »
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
    // T402 (I1) : la réponse ne vaut que pour la session qui l'a demandée : si la planque a changé entre-temps, l'avatar
    // de l'ancienne n'est ni dessiné ni gardé pour la nouvelle
    var s0 = session;
    CC.reprendre().then(function (r) { if (session !== s0) return; if (r.ok && r.fiche) { avatarFiche = r.fiche.avatar; dessiner(avatarFiche); } else z.remove(); });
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
    var s0 = session;
    CC.calendrier.relier(session.jeton).then(function (r) {
      // T402 : la session a changé pendant la demande (planque fermée ou changée ailleurs) : rien n'est noté sur l'autre
      if (session !== s0) return;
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
      var s0 = session, c0 = calId; // T402 : la jauge d'un calendrier ne se dessine que sur ce calendrier, pour cette session
      CV.rpc("cv_classe", { p_jeton: session.jeton, p_calendrier: calId }).then(function (r) {
        if (r.ok && vue === "calendrier" && session === s0 && calId === c0) { var j = document.getElementById("jauge"); if (j) j.outerHTML = jauge(r.classe); }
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
  function changerVue(v) {
    if (!etatCal || (vue !== "calendrier" && vue !== "sans-compte")) return;
    vueCal = v;
    if (sansCompte) dessinerSansCompte(); else dessinerCalendrier(horsLigneVu);
    var b = document.querySelector('[data-act="' + (v === "route" ? "vue-cases" : "vue-route") + '"]'); if (b) b.focus({ preventScroll: true });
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
        '<p class="objectif">Objectif : ' + esc(x.ex.objectif) + "</p>" + cheminDeLaCase(c) +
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
  // T426 : plusieurs thèmes par jour, sur la carte : ce que la branche est pour le chemin du jour (aucune donnée de plus :
  // le chemin d'un jour est sa première branche réussie)
  function cheminDeLaCase(c) {
    if (vueCal !== "route" || !CV.carte || sansCompte || etatCal.calendrier.mode !== "chaque_theme" || c.etat === "a_venir") return "";
    var m = modeleCarte(), d = m.jours.filter(function (x) { return x.jour === c.jour; })[0], k = m.cases.filter(function (x) { return x.numero === c.numero; })[0];
    if (!d || !k) return "";
    var ce = c.jour === m.aujourdhui ? "Ton chemin du jour" : "Le chemin de ce jour";
    if (d.chemin === null) return "<p>" + ce + " sera la première branche que tu rallumes. Les autres restent ouvertes.</p>";
    if (d.chemin === k.k) return "<p>Cette branche est " + ce.charAt(0).toLowerCase() + ce.slice(1) + ".</p>";
    return "<p>" + ce + " passe par « " + esc(d.cases[d.chemin].titre) + " ». Cette branche reste ouverte : si tu la réussis, c'est un détour.</p>";
  }
  function ouvrirFeuille(html, titre, estQuestion) {
    if (BRANCHE && session && !estQuestion && !sessionAccordee()) return renoncer();
    fermer();
    var v = document.createElement("div");
    v.className = "voile"; v.setAttribute("data-act", "fermer");
    v.innerHTML = '<div class="feuille" role="dialog" aria-modal="true" aria-label="' + esc(titre) + '">' + html + '<div class="pile"><button class="btn large" data-act="fermer">Fermer</button></div></div>';
    document.body.appendChild(v);
    if (BRANCHE) racine.inert = true; // T299 : la page derrière la fenêtre n'est atteignable ni au clavier ni au lecteur d'écran
    var b = v.querySelector(".niveau, .btn"); if (b) b.focus();
  }
  function fermer() { var v = document.querySelector(".voile"); if (v) v.remove(); if (BRANCHE) racine.inert = false; if (veille && !codeALEcran()) arreterVeille(); }
  // T299 : fermer la question « Relier … ? » sans relier abandonne la session du code (la planque ouverte passe avant)
  function fermerFenetre() {
    var question = !!document.getElementById("code-relier");
    fermer();
    if (question && session && (questionRelier || !sessionAccordee())) renoncer();
  }
  function clePartie(numero, niv) { return "partie:" + (session ? session.proprio : "?") + ":" + calId + ":" + numero + ":" + niv; }

  // ------------------------------------------------------------ jouer, terminer, envoyer
  function jouer(n, niv) {
    // (questionRelier est toujours faux ici : on n'arrive à jouer() que par un clic, que le gestionnaire des clics
    // refuse quand la question est ouverte ; sans compte, il n'y a pas de session : renoncer() est la réponse d'avant)
    if (BRANCHE && session && !sansCompte && !sessionAccordee()) return renoncer();
    fermer();
    var c = trouverCase(n), x = exercice(c); if (!x) return;
    afficher("jeu", '<div id="jeu"></div>', { telQuel: true });
    if (vue !== "jeu") return;
    actif = CV.jouer(document.getElementById("jeu"), {
      exercice: x.ex, niveau: niv, langage: x.langage, tables: x.tables, titreCase: CV.dateCourte(c.jour),
      sauvegarde: sansCompte ? null : repris(clePartie(n, niv), null),
      surSauver: function (g) { if (!sansCompte && session) garde(clePartie(n, niv), g); },
      surQuitter: function () { actif = null; if (sansCompte) return dessinerSansCompte(); calendrier(); },
      surFin: function (r) { actif = null; if (sansCompte) return finSansCompte(c, r); terminer(c, x, r); }
    });
    actif.vue = "jeu";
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
    if (BRANCHE && (questionRelier || !sessionAccordee())) return renoncer();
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
    // T426 : la carte aussi, avec l'Esprit en capuche (rien n'est gardé : aucune route derrière lui)
    if (vueCal === "route" && CV.carte) { etatCal = sansCompte; return dessinerRoute(false); }
    var e = sansCompte, cases = e.cases, aFaire = cases.filter(function (c) { return c.etat === "ouverte"; });
    afficher("sans-compte", bandeau(e.calendrier.nom + " · sans compte") +
      '<div class="message info" role="status">Tu joues sans compte : rien n\'est gardé, ni ici ni en ligne. Pour garder tes cases et gagner des crédits pour ton avatar, entre avec le code de ta planque.</div>' +
      '<div class="pile"><a class="btn large" href="' + esc(lienPlanque()) + '">Aller à ma planque</a></div>' + boutonVue("route") +
      "<h2>À faire maintenant</h2><div class=\"a-faire\">" + (aFaire.length ? aFaire.map(carteCase).join("") : '<p class="doux">Rien à faire pour l\'instant. ' + prochaine(cases, e.aujourdhui) + "</p>") + "</div>" +
      '<h2>Le calendrier</h2><div class="grille">' + cases.map(function (c) { return tuile(c, e.aujourdhui); }).join("") + "</div>" +
      '<div class="legende"><span class="l-ouv">ouverte</span><span class="l-cor">corrigé ouvert</span><span class="l-av">à venir</span></div>');
  }

  // ------------------------------------------------------------ événements
  // T402 : ce que fait chaque bouton (data-act), une entrée par action ; un écran de plus y ajoute les siennes
  var ACTIONS = {
    fermer: function (el, ev) { if (el.classList.contains("voile") && ev.target !== el) return; return fermerFenetre(); },
    theme: function () { return CV.basculerTheme(); },
    demarrer: function () { return demarrer(); },
    nouveau: function () { return ecranNouveau(); },
    creer: function () { return creer(); },
    note: function () { return note(); },
    connexion: function () { return ecranConnexion(); },
    entrer: function () { return entrer(); },
    calendrier: function () { fermer(); return sansCompte ? dessinerSansCompte() : calendrier(); },
    continuer: function () { return entrerPlanque(); },
    "pas-moi-planque": function () { return quitterPlanque(); },
    "sans-compte": function () { return ouvrirSansCompte(); },
    relier: function () { return relier(); },
    "relier-oui": function () { return relierOui(); },
    "aller-relier": function () { noterRelier(true); }, // la navigation suit le lien
    "pas-moi-code": function () { return renoncer(); },
    "mes-calendriers": function () { return CV.rpc("cv_reprise", { p_jeton: session.jeton }).then(function (r) { if (r.ok) apresEntreeSansLien(r); }); },
    "case": function (el) { return fenetreCase(+el.getAttribute("data-n")); },
    // T426 : les deux vues du calendrier (la carte, les cases), sans rien redemander à la base ; et, sur la carte,
    // « Me retrouver » (l'avatar) et « Choisir » (les branches du jour)
    "vue-cases": function () { return changerVue("cases"); },
    "vue-route": function () { return changerVue("route"); },
    retrouver: function () { if (actif && actif.retrouver) actif.retrouver(); },
    "aller-jour": function () { if (actif && actif.allerJour) actif.allerJour(); },
    jouer: function (el) { return jouer(+el.getAttribute("data-n"), +el.getAttribute("data-niv")); },
    corrige: function (el) { return corrige(+el.getAttribute("data-n")); },
    renvoyer: function () { return envoyer().then(calendrier); },
    compte: function () { return compte(); },
    choisir: function (el) { choisir(el.getAttribute("data-id")); return calendrier(); },
    changer: function () { fermer(); return CV.rpc("cv_reprise", { p_jeton: session.jeton }).then(function (r) { if (r.ok) { calId = null; choisirCalendrier(r.calendriers || []); } }); },
    rejoindre: function () {
      return CV.rpc("cv_rejoindre", { p_jeton: session.jeton, p_code_calendrier: codeLien }).then(function (r) {
        if (!r.ok) return erreur(r.message);
        choisir(r.calendrier); calendrier();
      });
    },
    "pas-rejoindre": function () { codeLien = ""; return choisirCalendrier(calsDuLien || []); },
    "pas-moi": function () {
      // les résultats en attente restent sur l'appareil, rattachés à cet·te élève seulement, jusqu'à leur échéance
      var mes = attente();
      if (mes.length && !window.confirm("Des résultats attendent encore sur ce téléphone. Quitter quand même ? Ils y restent jusqu'au " + jusquA(mes) +
        " : ils partiront si tu reviens avant sur ce téléphone avec ton code. Personne d'autre ne peut les envoyer.")) return;
      // T298 : « Me déconnecter » ferme les deux, la session du Calendrier et la planque ouverte sur l'appareil
      var parPlanque = BRANCHE && (session.planque || session.relie), planqueOuverte = BRANCHE && !!CC.qui();
      fermer(); CV.rpc("cv_deconnexion", { p_jeton: session.jeton }); effacerAppareil(true); noterRelier(false);
      if (parPlanque || planqueOuverte) { avatarFiche = null; return CC.quitter().then(function () { if (parPlanque) return demarrer(); ecranConnexion("Session fermée sur cet appareil (ta planque aussi). Pour revenir, tape ton code.", "info"); }); }
      return ecranConnexion("Session fermée sur cet appareil. Pour revenir, tape ton code.", "info");
    },
    effacer: function () {
      if (!window.confirm(BRANCHE && (session.planque || session.relie) ? "Effacer ton compte du Calendrier, tes calendriers et tous tes résultats ici ? C'est définitif. Ta planque reste." : "Effacer ton compte, tes calendriers et tous tes résultats ? C'est définitif.")) return;
      // entré·e par la planque ou relié : le message le dit (quand la réponse arrive, la session est déjà fermée)
      var relie = !!(session.planque || session.relie);
      return CV.rpc("cv_effacer_moi", { p_jeton: session.jeton }).then(function (r) {
        if (!r.ok) return erreur(r.message || "L'effacement n'a pas marché : réessaie.", "calendrier");
        fermer(); effacerAppareil();
        afficher("efface", bandeau() + '<div class="message ok" role="status">' + (BRANCHE && relie
          ? "Ton compte du Calendrier et tes résultats sont effacés, dans la base et sur cet appareil. Ta planque (avatar, crédits, hauts faits) reste : elle s'efface dans ta planque."
          : "Ton compte et tes résultats sont effacés, dans la base et sur cet appareil.") + "</div>");
      });
    }
  };
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-act]"); if (!el) return;
    var a = el.getAttribute("data-act");
    // T299 (quatrième tour) : la question « Relier … ? » ouverte pour une session pas accordée : seules ses actions
    if (questionRelier && ["fermer", "relier-oui", "pas-moi-code", "theme"].indexOf(a) < 0) return renoncer();
    if (Object.prototype.hasOwnProperty.call(ACTIONS, a)) return ACTIONS[a](el, ev);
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
