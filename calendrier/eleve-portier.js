/* Calendrier des vacances : le portier de la page élève (T402).
   Les décisions qui tiennent les invariants I1 à I5 (écrits en tête de calendrier/eleve.js), en fonctions pures :
   elles ne lisent que ce qu'on leur passe, n'écrivent rien, n'appellent pas la base et ne dessinent rien.
   calendrier/eleve.js garde l'état (la session, l'écran) et ne décide rien lui-même : il demande ici, puis agit.
   Ce qui est « paresseux » (la planque ouverte, la décision d'accorder) est passé comme une fonction, appelée
   seulement quand la décision en a besoin, dans le même ordre qu'avant T402.
   Essai sans navigateur : scripts/tests/test_calendrier_portier.js (node). */
(function () {
  "use strict";
  var UN_JOUR = 86400000, TRENTE_JOURS = 30 * UN_JOUR;

  // une empreinte du code ou du jeton (cyrb53, préfixe « cv: ») : elle rattache les données à l'élève sans écrire son
  // code. Elle est gardée sur les appareils (clés « cv:partie:<empreinte>:… ») : elle ne doit jamais changer.
  function empreinte(t) {
    var h1 = 0xdeadbeef, h2 = 0x41c6ce57, i, c;
    t = "cv:" + String(t || "");
    for (i = 0; i < t.length; i++) { c = t.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677); }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return (h2 >>> 0).toString(36) + (h1 >>> 0).toString(36);
  }

  // I1, I4 : LA décision. La session du Calendrier est-elle accordée à la personne présente ?
  // - sans session, ou sans le réglage « vacances » (branche faux) : oui, comme avant ;
  // - reliée à une planque (entrée par la planque, ou code relié ici) : seulement avec CETTE planque ouverte ici (même
  //   marque) ; un code relié sans marque (relié ailleurs, ou en le tapant dans la planque) : jamais ;
  // - un ancien code non relié : seulement si aucune planque n'est ouverte ici.
  // qui() : la planque ouverte sur l'appareil (CompteCommun.qui()), lue seulement ici et seulement si besoin.
  function accordee(session, branche, qui) {
    if (!session || !branche) return true;
    var q = qui();
    if (session.planque || session.relie) return !!(q && session.marque && q.marque === session.marque);
    return !q;
  }

  // I2 : LE SEUL endroit qui donne un code du Calendrier à afficher, ou null.
  // Avec le réglage : seulement sur une réponse fraîche de la base (rep, de cv_reprise) qui dit « pas relié », jamais
  // sur la foi d'un drapeau gardé (il peut dater : le compte a pu être relié depuis, ailleurs), jamais pour une session
  // entrée par la planque ou reliée, jamais pour une session qui n'est pas accordée (estAccordee(), lu en dernier).
  // Sans le réglage : le code de la session, comme avant.
  function codeAffichable(session, branche, rep, estAccordee) {
    if (!session || !session.code) return null;
    if (!branche) return session.code;
    if (!rep || !rep.ok || rep.relie !== false || session.planque || session.relie || !estAccordee()) return null;
    return session.code;
  }

  // I3 : l'intention de relier (notée par « Aller à ma planque » dans la fenêtre « Relier ») vaut pour cette session du
  // Calendrier seulement (son propriétaire et l'empreinte de son jeton), et jusqu'à son échéance.
  function intention(session, maintenant, delai) {
    return { proprio: session.proprio, jeton: empreinte(session.jeton), exp: maintenant + delai };
  }
  function intentionValide(r, session, maintenant) {
    return !!(r && session && !session.planque && r.proprio === session.proprio && r.jeton === empreinte(session.jeton) && r.exp > maintenant);
  }

  // I5 : la session née d'une réponse de la base (cv_inscription, cv_connexion, ou l'entrée par la planque), et où elle
  // vit : entrée par la planque sans « C'est mon téléphone » (garder faux), dans l'onglet seulement, avec la marque de
  // la planque ; avec le réglage, tout code entré sans « C'est mon téléphone », relié ou non, aussi ; sinon, dans le
  // navigateur (sans clé « onglet »). Un jour, ou 30 avec « C'est mon téléphone ».
  function nouvelleSession(r, garder, marque, branche, maintenant) {
    var s = { jeton: r.jeton, pseudo: r.pseudo, code: r.code_affiche || null, proprio: r.proprio ? "p" + r.proprio : empreinte(r.code_affiche), garder: !!garder,
      planque: !!r.planque, relie: !!r.relie, expire: maintenant + (garder ? TRENTE_JOURS : UN_JOUR) };
    if (r.planque) { s.onglet = !garder; s.marque = marque || null; }
    else if (branche && !garder) s.onglet = true;
    return s;
  }

  var P = { empreinte: empreinte, accordee: accordee, codeAffichable: codeAffichable, intention: intention,
    intentionValide: intentionValide, nouvelleSession: nouvelleSession, UN_JOUR: UN_JOUR, TRENTE_JOURS: TRENTE_JOURS };
  if (typeof module === "object" && module && module.exports) module.exports = P;
  else window.CV.portier = P;
})();
