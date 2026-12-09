/* Calendrier des vacances : la page enseignant·e (version minimale de Noël 2026).
   Fonctions de la base : cv_prof_creer_espace, cv_prof_ouvrir, cv_prof_creer_calendrier,
   cv_prof_tableau, cv_prof_inscriptions, cv_prof_nouveau_code_eleve, cv_prof_renommer_eleve,
   cv_prof_retirer_eleve, cv_prof_supprimer_calendrier, cv_prof_debloquer_reseau.
   Le tableau de suivi ne classe personne : les élèves sont rangés par ordre alphabétique.
   T294/T298 (vacances_0003) : quand le réglage du site COMPTE_COMMUN_CODE_DANS (reglages.js) contient « vacances »,
   les élèves entrent avec le code de leur planque ; la page le dit (message pour Pronote, « Nouveau code » : ce code
   ouvrira aussi la planque d'un·e élève relié·e). Sans ce réglage, les textes sont ceux d'avant. */
(function () {
  "use strict";
  var CV = window.CV, esc = CV.esc, C = window.CV_CONFIG || {}, racine = document.getElementById("app");
  var code = null, espace = null, calCourant = null, tableau = null, minuterie = null, masquer = false;
  // T298 : la durée qu'accepte la base (30 jours avec vacances_0001, 35 avec vacances_0004) : réglage CV_CONFIG.DUREE_MAX
  var DUREE = Math.max(1, Math.min(366, parseInt(C.DUREE_MAX, 10) || 30));
  // une période trop longue pour un calendrier : la fin est avancée, et la page le dit
  function bornerFin(debut, fin) { return CV.ecart(debut, fin) + 1 > DUREE ? CV.ajouter(debut, DUREE - 1) : fin; }
  function phraseCoupee(debut, fin) {
    return CV.ecart(debut, fin) + 1 > DUREE ? "Ces vacances durent " + (CV.ecart(debut, fin) + 1) + " jours ; un calendrier en dure " + DUREE +
      " au plus : la fin proposée est le " + CV.dateLongue(bornerFin(debut, fin)) + "." : "";
  }
  var mem = CV.lire("prof", null);
  // T298 : le Calendrier relié à la planque (réglage du site, jour du collage de vacances_0003)
  var RELIE = (function () { try { var d = (window.CV_SITE || {}).COMPTE_COMMUN_CODE_DANS; return Array.isArray(d) && d.indexOf("vacances") >= 0; } catch (e) { return false; } })();
  if (mem && mem.expire > Date.now()) code = mem.code; else CV.ecrire("prof", null);

  function afficher(html) {
    clearInterval(minuterie);
    racine.innerHTML = '<header class="haut"><div class="titre"><h1>Calendrier des vacances</h1><small>Espace enseignant·e' + (espace ? " · " + esc(espace.nom) : "") + "</small></div>" +
      (code ? '<button class="btn petit" data-act="quitter">Quitter</button>' : "") +
      '<button class="icone" data-act="theme" aria-label="Changer l\'affichage clair ou obscur">' + CV.ICONE_THEME + "</button></header>" + html + CV.pied();
    window.scrollTo(0, 0);
  }
  // le jour de Mayotte selon la base (cv_prof_ouvrir), et non l'horloge de l'appareil, qui peut être fausse
  // le jour de la base, avancé des jours passés depuis sur l'appareil (une page restée ouverte après minuit)
  function aujourdhui() {
    if (!espace || !espace.aujourdhui) return CV.aujourdhuiMayotte();
    if (!espace.vuLocal) espace.vuLocal = CV.aujourdhuiMayotte();
    return CV.ajouter(espace.aujourdhui, Math.max(0, CV.ecart(espace.vuLocal, CV.aujourdhuiMayotte())));
  }
  function message(msg, cls) { return '<div class="message ' + (cls || "ko") + '" role="' + (cls === "ok" ? "status" : "alert") + '">' + esc(msg || "") + "</div>"; }

  // ------------------------------------------------------------ entrer ou créer son espace
  function accueil(msg, cls) {
    if (!CV.enLigne) return afficher(CV.horsService());
    if (code) return ouvrir();
    afficher('<section class="carte"><h2>Ouvrir mon espace</h2><label for="code">Mon code d\'enseignant·e (3 mots et 4 chiffres)</label>' +
      '<input type="text" id="code" class="code-saisie" autocomplete="off" spellcheck="false" placeholder="PION-SURF-BINGO-2741">' +
      '<label class="case-a-cocher"><input type="checkbox" id="garder"> Garder mon code sur cet appareil 60 jours (sur un appareil personnel seulement)</label>' + message(msg, cls) +
      '<div class="pile"><button class="btn plein large" data-act="ouvrir">Ouvrir</button></div></section>' +
      '<section class="carte"><h2>Créer mon espace</h2><p class="doux">Pas de mot de passe ni d\'adresse électronique : un code de 3 mots et 4 chiffres, montré une seule fois.</p>' +
      '<label for="nom">Le nom que verront les élèves</label><input type="text" id="nom" maxlength="40" placeholder="Mme N." autocomplete="off">' +
      '<div class="pile"><button class="btn large" data-act="creer-espace">Créer mon espace</button></div></section>');
  }
  function ouvrirDepuisSaisie() {
    var l = CV.lireCode(document.getElementById("code").value, 3);
    if (l.erreur) return accueil(l.erreur, "info");
    code = l.code;
    if (document.getElementById("garder").checked) CV.ecrire("prof", { code: code, expire: Date.now() + 60 * 86400000 });
    ouvrir();
  }
  function ouvrir() {
    afficher('<p class="doux" role="status">Un instant…</p>');
    CV.rpc("cv_prof_ouvrir", { p_code: code }).then(function (r) {
      if (!r.ok) { if (!r.reseau) { code = null; CV.ecrire("prof", null); } return accueil(r.message); }
      espace = r; listeCalendriers();
    });
  }
  function creerEspace() {
    var nom = (document.getElementById("nom").value || "").trim();
    CV.rpc("cv_prof_creer_espace", { p_nom: nom }).then(function (r) {
      if (!r.ok) return accueil(r.message);
      afficher('<section class="carte"><h2>Voici votre code</h2><div class="grand-code">' + esc(r.code_affiche) + "</div>" +
        "<p><b>Il n'est montré qu'une seule fois</b> et personne ne peut le retrouver, pas même la personne qui gère la base. Notez-le ou imprimez-le. Il ouvre votre espace depuis n'importe quel appareil.</p>" +
        '<label for="verif">Pour vérifier, tapez les 4 chiffres du code</label><input type="text" id="verif" inputmode="numeric" maxlength="4" autocomplete="off"><div id="msg"></div>' +
        '<div class="pile"><button class="btn large" data-act="imprimer">Imprimer</button><button class="btn plein large" data-act="note">Je l\'ai noté</button></div></section>');
      document.querySelector("[data-act=note]").onclick = function () {
        if (document.getElementById("verif").value.trim() !== r.code_affiche.split("-").pop()) { document.getElementById("msg").innerHTML = message("Ce ne sont pas les bons chiffres."); return; }
        code = r.code_affiche; ouvrir();
      };
    });
  }

  // ------------------------------------------------------------ mes calendriers
  function listeCalendriers(msg) {
    var cals = espace.calendriers || [];
    afficher((msg ? message(msg, "ok") : "") + '<div class="entre"><h2>Mes calendriers</h2><button class="btn plein" data-act="nouveau">Nouveau calendrier</button></div>' +
      (cals.length ? '<div class="a-faire">' + cals.map(function (c) {
        return '<button class="case-carte" data-act="voir" data-id="' + esc(c.id) + '"><span class="date"><b>' + esc(c.code) + '</b></span><span class="quoi"><b>' + esc(c.nom) + "</b><span>du " +
          esc(CV.dateCourte(c.debut)) + " au " + esc(CV.dateCourte(c.fin)) + " · " + c.eleves + " élève" + (c.eleves > 1 ? "s" : "") + " · " + (c.themes || []).length + " thème" + ((c.themes || []).length > 1 ? "s" : "") + "</span></span></button>";
      }).join("") + "</div>" : '<p class="doux">Aucun calendrier pour l\'instant.</p>') +
      '<section class="carte"><h2>Le réseau de la salle</h2><p class="doux">Si trop de codes faux ont été tapés depuis le lycée, les élèves sont bloqué·e·s une heure. Depuis le même réseau, vous pouvez les débloquer.</p>' +
      '<button class="btn" data-act="debloquer">Débloquer le réseau</button></section>');
  }

  // ------------------------------------------------------------ créer un calendrier
  // cal : le calendrier à modifier (sinon, un nouveau). Après le premier jour, le premier jour ne change plus,
  // et seules les cases de demain et des jours suivants sont refaites (la base y veille).
  function nouveau(msg, cal) {
    var auj = aujourdhui();
    var vac = (C.VACANCES || []).filter(function (v) { return v.fin >= auj; });
    var debut = vac[0] ? (vac[0].debut < auj ? auj : vac[0].debut) : auj, fin = vac[0] ? vac[0].fin : CV.ajouter(auj, 13);
    var coupee = cal ? "" : phraseCoupee(debut, fin);
    if (!cal) fin = bornerFin(debut, fin);
    var commence = cal && cal.debut <= auj;
    if (cal) { debut = cal.debut; fin = cal.fin; vac = commence ? [] : vac; }
    afficher('<div class="jeu-haut"><button class="btn" data-act="' + (cal ? "voir\" data-id=\"" + esc(cal.id) : "liste") + '">&#8592; ' + (cal ? "Le calendrier" : "Mes calendriers") + "</button></div><h2>" + (cal ? "Modifier « " + esc(cal.nom) + " »" : "Nouveau calendrier") + "</h2>" + message(msg) +
      (commence ? '<p class="message info">Le calendrier a commencé : son premier jour ne change plus. Les cases déjà ouvertes et les résultats ne bougent jamais ; seules les cases de demain et des jours suivants sont refaites.</p>' : "") +
      '<section class="carte"><label for="nomc">Nom (vu par les élèves)</label><input type="text" id="nomc" maxlength="60" placeholder="1NSI : vacances de Noël" value="' + esc(cal ? cal.nom : "") + '">' +
      '<div class="dates"><label>Premier jour <input type="date" id="debut" value="' + debut + '"' + (commence ? " disabled" : ' min="' + auj + '"') + '></label><label>Dernier jour <input type="date" id="fin" value="' + fin + '"></label></div>' +
      (vac.length ? '<p class="doux">' + (vac.length > 1 ? "Raccourcis" : "Raccourci") + " : " + vac.map(function (v, i) { return '<button class="lien" data-act="vac" data-i="' + i + '">' + esc(v.nom) + "</button>"; }).join(" · ") + "</p>" : "") +
      '<p class="doux" id="coupee">' + esc(coupee) + '</p><p class="doux" id="duree"></p></section>' +
      '<section class="carte"><h3>Les thèmes</h3><p class="doux">Cochez librement, quel que soit le niveau de la classe. Les cases alternent entre les thèmes, dans l\'ordre où vous les cochez.</p><div id="themes">Chargement du catalogue…</div><p id="besoin" class="doux"></p></section>' +
      '<section class="carte"><label class="case-a-cocher"><input type="checkbox" id="jauge"' + (!cal || cal.affichage_classe === "jauge" ? " checked" : "") + '> Montrer aux élèves la jauge de toute la classe (des nombres, aucun nom). Décochez pour une très petite classe.</label></section>' +
      '<div id="msg-cal"></div><div class="pile"><button class="btn plein large" data-act="' + (cal ? "modifier-cal" : "creer-cal") + '">' + (cal ? "Enregistrer les changements" : "Créer le calendrier") + "</button></div>");
    nouveau.ordre = cal ? (cal.themes || []).slice() : []; nouveau.vac = vac; nouveau.cal = cal || null;
    CV.catalogue().then(function (cat) {
      // « pret » : relu ; « en_cours » : écrit et contrôlé, pas encore relu (proposé avec la mention « à relire »)
      var prets = cat.themes.filter(function (t) { return t.statut === "pret" || t.statut === "en_cours"; });
      return Promise.all(prets.map(function (t) { return CV.banque(t.id).then(function (b) { t.n = b.exercices.length; t.relus = b.exercices.filter(function (e) { return e.relu; }).length; }, function () { t.n = 0; }); }))
        .then(function () {
          prets = prets.filter(function (t) { return t.n >= 8; });
          nouveau.themes = prets;
          document.getElementById("themes").innerHTML = prets.map(function (t) {
            return '<label class="case-a-cocher"><input type="checkbox" data-theme="' + esc(t.id) + '"> <span><b>' + esc(t.titre) + "</b> <small class=\"etiquette\">" + esc(t.nature === "notion" ? "notion" : "chapitre") +
              "</small> " + (t.niveaux || []).map(function (n) { return '<small class="etiquette">' + esc({ snt: "SNT", "nsi-1re": "1re", "nsi-tle": "Tle" }[n] || n) + "</small>"; }).join(" ") +
              ' <small class="doux">' + t.n + " exercices" + (t.relus < t.n ? ", " + (t.n - t.relus) + " à relire" : "") + "</small></span></label>";
          }).join("") || '<p class="message ko">Aucun thème prêt dans le catalogue.</p>';
          nouveau.ordre.forEach(function (id) { var c = document.querySelector('input[data-theme="' + id + '"]'); if (c) c.checked = true; });
          majBesoin();
        });
    }, function () { document.getElementById("themes").innerHTML = message("Le catalogue des thèmes est illisible : rechargez la page."); });
    racine.removeEventListener("change", majBesoin);
    racine.addEventListener("change", majBesoin);
    majBesoin();
  }
  function majBesoin(ev) {
    if (ev && ev.target && ev.target.hasAttribute && ev.target.hasAttribute("data-theme")) {
      var id = ev.target.getAttribute("data-theme"), o = nouveau.ordre || [];
      if (ev.target.checked) o.push(id); else o.splice(o.indexOf(id), 1);
    }
    var d = document.getElementById("debut"), f = document.getElementById("fin"); if (!d || !f) return;
    var jours = d.value && f.value ? CV.ecart(d.value, f.value) + 1 : 0;
    document.getElementById("duree").textContent = jours > 0 ? jours + " jours sur " + DUREE + " au plus" + (jours > DUREE ? " : trop long." : ".") : "Les dates ne vont pas.";
    var o2 = nouveau.ordre || [], b = document.getElementById("besoin");
    if (!b) return;
    nouveau.courts = [];
    if (!o2.length) { b.textContent = "Aucun thème coché."; return; }
    if (jours < 1 || jours > DUREE) { b.textContent = ""; return; }
    var sim = simuler(d.value, f.value, o2), trouver = function (id) { return (nouveau.themes || []).filter(function (x) { return x.id === id; })[0] || { id: id, titre: id, n: 0, relus: 0 }; };
    var parTheme = o2.map(function (id) {
      var t = trouver(id), besoin = sim.rangs[id] || 0;
      if (besoin > t.n) nouveau.courts.push({ titre: t.titre, n: t.n, besoin: besoin });
      return "<li>" + esc(t.titre) + " : " + (sim.cases[id] || 0) + " case" + ((sim.cases[id] || 0) > 1 ? "s" : "") + ", " + t.n + " exercices" +
        (besoin > t.n ? ' <b class="ko-texte">(pas assez)</b>' : "") + (t.relus < t.n ? ", " + (t.n - t.relus) + " à relire" : "") + "</li>";
    });
    var alerte = nouveau.courts.length ? '<div class="alerte-banque" role="alert"><b>Pas assez d\'exercices.</b><ul>' + nouveau.courts.map(function (c) {
      return "<li>« " + esc(c.titre) + " » n'a que " + c.n + " exercices pour " + c.besoin + " cases : à partir de la case n° " + (c.n + 1) + " de ce thème, " + (Math.min(c.n, c.besoin - c.n) > 1 ? "les exercices 1 à " + Math.min(c.n, c.besoin - c.n) + " reviennent" : "l'exercice 1 revient") +
        ", en révision (" + (Math.min(c.n, c.besoin - c.n) > 1 ? "leur corrigé est" : "son corrigé est") + " déjà ouvert). Aucune case ne reste vide.</li>";
    }).join("") + "</ul><p class=\"mt\">Pour l'éviter : cochez un thème de plus, ou raccourcissez le calendrier. Vous pouvez aussi enregistrer ainsi.</p></div>" : "";
    b.innerHTML = "Ordre des cases : " + o2.map(function (id) { return esc(trouver(id).titre); }).join(", puis ") + ".<ul class=\"liste\">" + parTheme.join("") + "</ul>" + alerte;
  }
  // les cases que fabriquera la base (vacances.generer_cases, mode « alternance ») : le rang le plus haut
  // demandé à chaque thème. Un calendrier commencé garde ses cases jusqu'à aujourd'hui, et la suite
  // continue la rotation des thèmes et le rang des exercices.
  function simuler(debut, fin, themes) {
    var auj = aujourdhui(), c = nouveau.cal, gardees = [], rangs = {}, cases = {};
    if (c && c.debut <= auj && tableau && tableau.cases && calCourant && calCourant.id === c.id) gardees = tableau.cases.filter(function (x) { return x.jour <= auj; });
    gardees.forEach(function (x) { rangs[x.theme] = Math.max(rangs[x.theme] || 0, x.rang); cases[x.theme] = (cases[x.theme] || 0) + 1; });
    var k = gardees.length, depart = gardees.length ? CV.ajouter(auj, 1) : debut;
    for (var j = depart; j <= fin; j = CV.ajouter(j, 1)) {
      var t = themes[k % themes.length]; k++;
      rangs[t] = (rangs[t] || 0) + 1; cases[t] = (cases[t] || 0) + 1;
    }
    return { rangs: rangs, cases: cases };
  }
  // une erreur à l'enregistrement : dite sous le formulaire, sans rien effacer de ce qui a été saisi
  // un seul envoi à la fois : le bouton se grise pendant l'enregistrement (pas de calendrier en double)
  function occupe(oui) { var b = document.querySelector("[data-act=creer-cal], [data-act=modifier-cal]"); if (b) { b.disabled = oui; b.textContent = oui ? "Enregistrement…" : (nouveau.cal ? "Enregistrer les changements" : "Créer le calendrier"); } }
  // T299 : un calendrier trop long (ou des dates qui ne vont pas) n'est pas envoyé : la page le dit, et la base reste juge
  function datesRefusees(d, f) {
    var jours = d && f ? CV.ecart(d, f) + 1 : 0;
    if (jours < 1) return "Les dates ne vont pas : le dernier jour suit le premier.";
    if (jours > DUREE) return "Le calendrier dure " + jours + " jours ; il en dure " + DUREE + " au plus : avancez le dernier jour.";
    return "";
  }
  function erreurCal(msg) { var z = document.getElementById("msg-cal"); if (!z) return; z.innerHTML = message(msg); z.scrollIntoView({ block: "center" }); }
  function confirmerCourts() {
    var c = nouveau.courts || [];
    return !c.length || window.confirm("Pas assez d'exercices pour " + c.map(function (x) { return "« " + x.titre + " » (" + x.n + " pour " + x.besoin + " cases)"; }).join(", ") +
      " : les derniers exercices reprendront les premiers, en révision. Enregistrer quand même ?");
  }
  function creerCalendrier() {
    var nom = document.getElementById("nomc").value.trim(), d = document.getElementById("debut").value, f = document.getElementById("fin").value;
    var o = nouveau.ordre || [];
    if (datesRefusees(d, f)) return erreurCal(datesRefusees(d, f));
    if (!o.length) return erreurCal("Cochez au moins un thème.");
    if (!confirmerCourts()) return;
    occupe(true);
    CV.rpc("cv_prof_creer_calendrier", { p_code: code, p_nom: nom, p_debut: d, p_fin: f, p_themes: o, p_mode: "alternance",
      p_affichage_classe: document.getElementById("jauge").checked ? "jauge" : "aucun" }).then(function (r) {
      if (!r.ok) { occupe(false); return erreurCal(r.message); }
      racine.removeEventListener("change", majBesoin);
      CV.rpc("cv_prof_ouvrir", { p_code: code }).then(function (e) { if (e.ok) espace = e; voir(r.id); });
    });
  }

  function modifierCalendrier() {
    var c = nouveau.cal, o = nouveau.ordre || [];
    var refus = datesRefusees(document.getElementById("debut").value, document.getElementById("fin").value);
    if (refus) return erreurCal(refus);
    if (!o.length) return erreurCal("Cochez au moins un thème.");
    if (!confirmerCourts()) return;
    occupe(true);
    CV.rpc("cv_prof_modifier_calendrier", { p_code: code, p_calendrier: c.id, p_nom: document.getElementById("nomc").value.trim(),
      p_debut: document.getElementById("debut").value, p_fin: document.getElementById("fin").value, p_themes: o, p_mode: c.mode || "alternance",
      p_affichage_classe: document.getElementById("jauge").checked ? "jauge" : "aucun" }).then(function (r) {
      if (!r.ok) { occupe(false); return erreurCal(r.message); }
      racine.removeEventListener("change", majBesoin);
      CV.rpc("cv_prof_ouvrir", { p_code: code }).then(function (e) { if (e.ok) espace = e; voir(c.id, "Calendrier modifié : " + r.cases + " cases."); });
    });
  }

  // ------------------------------------------------------------ un calendrier : inviter et suivre
  function lienEleves(c) { return new URL("./?c=" + c.code, location.href).href; }
  function voir(id, msg) {
    calCourant = (espace.calendriers || []).filter(function (c) { return c.id === id; })[0];
    if (!calCourant) return listeCalendriers();
    racine.removeEventListener("change", majBesoin);
    var c = calCourant, lien = lienEleves(c);
    afficher('<div class="jeu-haut"><button class="btn" data-act="liste">&#8592; Mes calendriers</button></div>' + (msg ? message(msg, "ok") : "") + '<div class="entre"><h2>' + esc(c.nom) + '</h2><button class="btn" data-act="modifier">Modifier</button></div>' +
      '<p class="doux">Du ' + esc(CV.dateLongue(c.debut)) + " au " + esc(CV.dateLongue(c.fin)) + ".</p>" +
      '<section class="carte invite"><h3>Inviter les élèves</h3><div class="invite-grille"><div><p class="doux">Code du calendrier</p><div class="grand-code">' + esc(c.code) + "</div>" +
      '<p class="mono petit-texte">' + esc(lien) + '</p><div class="actions"><button class="btn" data-act="copier">Copier le lien</button><button class="btn" data-act="message">Message pour Pronote</button><button class="btn" data-act="projeter">Projeter</button></div></div>' +
      '<div id="qr" class="qr" role="img" aria-label="QR code du lien du calendrier"></div></div>' +
      '<label class="case-a-cocher"><input type="checkbox" id="inscr"' + (c.inscriptions_ouvertes ? " checked" : "") + '> Inscriptions ouvertes par le lien</label><div id="msg-invite"></div></section>' +
      '<section class="carte"><div class="entre"><h3>Le suivi</h3><span class="direct">en direct</span></div>' +
      '<div class="actions"><label class="case-a-cocher"><input type="checkbox" id="masquer"' + (masquer ? " checked" : "") + '> Masquer les codes (projection)</label><button class="btn" data-act="csv">Exporter en CSV</button></div>' +
      '<div id="tableau"><p class="doux">Chargement…</p></div></section>' +
      '<section class="carte"><h3>Supprimer ce calendrier</h3><p class="doux">Ses cases et tous les résultats des élèves sont effacés. Les comptes des élèves restent.</p><button class="btn" data-act="supprimer">Supprimer…</button></section>');
    try { var q = window.qrcode(0, "M"); q.addData(lien); q.make(); document.getElementById("qr").innerHTML = q.createSvgTag({ scalable: true, margin: 2 }); } catch (e) { document.getElementById("qr").textContent = "QR code indisponible."; }
    document.getElementById("inscr").onchange = function (ev) {
      CV.rpc("cv_prof_inscriptions", { p_code: code, p_calendrier: c.id, p_ouvertes: ev.target.checked }).then(function (r) {
        c.inscriptions_ouvertes = ev.target.checked;
        document.getElementById("msg-invite").innerHTML = r.ok ? message(ev.target.checked ? "Inscriptions ouvertes." : "Inscriptions fermées : les élèves déjà inscrit·e·s continuent.", "ok") : message(r.message);
      });
    };
    document.getElementById("masquer").onchange = function (ev) { masquer = ev.target.checked; dessinerTableau(); };
    chargerTableau();
    minuterie = setInterval(function () { if (document.visibilityState === "visible") chargerTableau(); }, 30000);
  }
  function chargerTableau() {
    if (!calCourant) return;
    CV.rpc("cv_prof_tableau", { p_code: code, p_calendrier: calCourant.id }).then(function (r) {
      var z = document.getElementById("tableau"); if (!z) return;
      if (!r.ok) { z.innerHTML = message(r.message); return; }
      tableau = r; dessinerTableau();
    });
  }
  function joursDifferents(e) {
    var j = {}; e.resultats.forEach(function (r) { if (r.reussi) j[new Date(new Date(r.fait_le).getTime() + 3 * 3600000).toISOString().slice(0, 10)] = 1; });
    return Object.keys(j).length;
  }
  function cellule(e, c, auj) {
    var rs = e.resultats.filter(function (r) { return r.numero === c.numero; }), et = 0, rat = false;
    rs.forEach(function (r) { if (r.reussi && r.dans_les_temps && r.etoiles > et) et = r.etoiles; if (r.reussi && !r.dans_les_temps) rat = true; });
    if (et) return '<td class="t-ok" title="' + et + ' étoile(s)">' + et + "</td>";
    if (rat) return '<td class="t-r" title="rattrapée">R</td>';
    if (c.jour > auj) return '<td class="t-av"></td>';
    return '<td class="t-vide" title="pas encore faite">·</td>';
  }
  function dessinerTableau() {
    var z = document.getElementById("tableau"); if (!z || !tableau) return;
    var t = tableau, auj = t.aujourdhui, ouvertes = t.cases.filter(function (c) { return c.jour <= auj; });
    if (!t.eleves.length) { z.innerHTML = '<p class="doux">Aucun·e élève inscrit·e pour l\'instant. Projetez le lien ou le QR code.</p>'; return; }
    var tete = "<tr><th scope=\"col\">Élève</th><th scope=\"col\">Code</th><th scope=\"col\">Cases faites</th><th scope=\"col\">Jours différents</th><th scope=\"col\">Vu le</th>" +
      t.cases.map(function (c) { return '<th scope="col" class="t-jour" title="' + esc(CV.dateLongue(c.jour) + " · " + c.theme + " n° " + c.rang) + '">' + CV.versDate(c.jour).getUTCDate() + "</th>"; }).join("") + "<th></th></tr>";
    var lignes = t.eleves.map(function (e) {
      var faites = {}; e.resultats.forEach(function (r) { if (r.reussi) faites[r.numero] = 1; });
      // un code vide (compte né de la planque, migration vacances_0003) : « sans code ». T299 : pas « sa planque », car
      // la planque a pu être effacée depuis (le compte du Calendrier reste, sans lien) ; la page ne le sait pas.
      var codeAff = !e.code_affiche ? "sans code" : masquer ? String(e.code_affiche).split("-")[0] + "-•••••-•••" : e.code_affiche;
      return "<tr><th scope=\"row\">" + esc(e.pseudo) + '</th><td class="mono">' + esc(codeAff) + "</td><td>" + Object.keys(faites).length + "/" + ouvertes.length + "</td><td>" + joursDifferents(e) +
        "</td><td>" + esc(CV.dateCourte(new Date(new Date(e.vu_le).getTime() + 3 * 3600000).toISOString().slice(0, 10))) + "</td>" + t.cases.map(function (c) { return cellule(e, c, auj); }).join("") +
        '<td><button class="lien" data-act="eleve" data-id="' + esc(e.id) + '">gérer</button></td></tr>';
    }).join("");
    var pied = '<tr><th scope="row">Réussite par case</th><td></td><td></td><td></td><td></td>' + t.cases.map(function (c) {
      if (c.jour > auj) return "<td></td>";
      var n = t.eleves.filter(function (e) { return e.resultats.some(function (r) { return r.numero === c.numero && r.reussi; }); }).length;
      return "<td>" + Math.round(100 * n / t.eleves.length) + "%</td>";
    }).join("") + "<td></td></tr>";
    // T298 : deux comptes peuvent porter le même pseudo (recopié de la planque, ou après un renommage) : on le dit
    var vus = {}, doublon = t.eleves.some(function (e) { var k = String(e.pseudo || "").toLowerCase(); if (vus[k]) return true; vus[k] = 1; return false; });
    z.innerHTML = '<p class="doux">' + t.eleves.length + " élève" + (t.eleves.length > 1 ? "s" : "") + ", par ordre alphabétique (aucun classement). Chiffre : étoiles gagnées avant le corrigé ; R : rattrapée ; · : pas encore faite.</p>" +
      (doublon ? '<p class="message info">Deux lignes portent le même pseudo : ce sont deux comptes différents, chacun avec ses propres résultats.</p>' : "") +
      '<div class="defile"><table class="suivi"><thead>' + tete + "</thead><tbody>" + lignes + "</tbody><tfoot>" + pied + "</tfoot></table></div>";
  }
  function csv() {
    if (!tableau) return;
    var t = tableau, sep = ";", q = function (v) { v = String(v == null ? "" : v); return /[";\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    var lignes = [["pseudo", "code", "cases faites", "jours différents"].concat(t.cases.map(function (c) { return c.jour + " " + c.theme + " n°" + c.rang; })).map(q).join(sep)];
    t.eleves.forEach(function (e) {
      var faites = {}; e.resultats.forEach(function (r) { if (r.reussi) faites[r.numero] = 1; });
      lignes.push([e.pseudo, e.code_affiche || "", Object.keys(faites).length, joursDifferents(e)].concat(t.cases.map(function (c) {
        var rs = e.resultats.filter(function (r) { return r.numero === c.numero && r.reussi; });
        if (!rs.length) return "";
        var et = Math.max.apply(null, rs.map(function (r) { return r.dans_les_temps ? r.etoiles : 0; }));
        return et ? et : "R";
      })).map(q).join(sep));
    });
    var b = new Blob([String.fromCharCode(0xFEFF) + lignes.join("\r\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "calendrier-" + calCourant.code + ".csv"; document.body.appendChild(a); a.click(); a.remove();
  }
  function gererEleve(id) {
    var e = tableau.eleves.filter(function (x) { return x.id === id; })[0]; if (!e) return;
    var v = document.createElement("div"); v.className = "voile"; v.setAttribute("data-act", "fermer");
    v.innerHTML = '<div class="feuille" role="dialog" aria-modal="true" aria-label="' + esc(e.pseudo) + '"><h2>' + esc(e.pseudo) + "</h2>" +
      (e.code_affiche ? '<p>Code : <span class="mono">' + esc(e.code_affiche) + "</span></p>" : "<p>Cet·te élève est entré·e avec le code de sa planque ; ce compte n'a pas de code du Calendrier.</p>") +
      '<div class="pile"><button class="btn large" data-act="nouveau-code" data-id="' + esc(id) + '">Nouveau code (code perdu ou divulgué)</button>' +
      (!e.code_affiche ? '<p class="doux">Ce code s\'entre à l\'entrée de sa planque : il ouvre sa planque (avatar, crédits, classes ; une nouvelle, si la sienne a été effacée), puis le Calendrier. Donnez-le à cet·te élève seulement.</p>'
        : RELIE ? '<p class="doux">Si son code est relié à sa planque, le nouveau s\'entre à l\'entrée de sa planque et l\'ouvre (avatar, crédits, classes), puis le Calendrier ; sinon, il s\'entre dans le Calendrier. Donnez-le à cet·te élève seulement.</p>' : "") +
      '<button class="btn large" data-act="renommer" data-id="' + esc(id) + '">Renommer</button><button class="btn large" data-act="retirer" data-id="' + esc(id) + '">Retirer de ce calendrier…</button>' +
      '<button class="btn large" data-act="fermer">Fermer</button></div><div id="msg-eleve"></div></div>';
    document.body.appendChild(v);
  }
  function fermer() { var v = document.querySelector(".voile"); if (v) v.remove(); }
  function actionEleve(a, id) {
    var e = tableau.eleves.filter(function (x) { return x.id === id; })[0], zone = document.getElementById("msg-eleve");
    var fin = function (r, ok) { if (zone) zone.innerHTML = r.ok ? message(ok, "ok") : message(r.message); chargerTableau(); };
    if (a === "nouveau-code") {
      // T298 : un code du Calendrier d'un·e élève relié·e à sa planque ouvre aussi sa planque (risque accepté le 8/12, et dit)
      var question = !e.code_affiche
        ? "Donner un code du Calendrier à " + e.pseudo + " ? Ce code s'entrera à l'entrée de sa planque : il ouvrira sa planque (avatar, crédits, classes ; une nouvelle, si la sienne a été effacée), puis le Calendrier. Donnez-le à cet·te élève seulement. Les résultats restent."
        : "Donner un nouveau code à " + e.pseudo + " ? L'ancien ne marchera plus ; les résultats restent." + (RELIE ? " Si son code est relié à sa planque, le nouveau s'entrera à l'entrée de sa planque et l'ouvrira : donnez-le à cet·te élève seulement." : "");
      if (!window.confirm(question)) return;
      var planque = !e.code_affiche;
      return CV.rpc("cv_prof_nouveau_code_eleve", { p_code: code, p_calendrier: calCourant.id, p_eleve: id }).then(function (r) { fin(r, "Nouveau code : " + r.code_affiche + (planque ? ". Il s'entre à l'entrée de sa planque." : "")); });
    }
    if (a === "renommer") {
      var p = window.prompt("Nouveau prénom ou pseudo (jamais de nom de famille) :", e.pseudo); if (!p) return;
      return CV.rpc("cv_prof_renommer_eleve", { p_code: code, p_calendrier: calCourant.id, p_eleve: id, p_pseudo: p }).then(function (r) { fin(r, "Renommé·e."); });
    }
    if (a === "retirer") {
      var c = window.prompt("Retirer " + e.pseudo + " de ce calendrier efface ses résultats de ce calendrier. Écrivez RETIRER pour confirmer :"); if (!c) return;
      return CV.rpc("cv_prof_retirer_eleve", { p_code: code, p_calendrier: calCourant.id, p_eleve: id, p_confirmation: c.trim().toUpperCase() }).then(function (r) { fin(r, "Retiré·e."); });
    }
  }

  // ------------------------------------------------------------ événements
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-act]"); if (!el) return;
    var a = el.getAttribute("data-act");
    if (a === "fermer") { if (el.classList.contains("voile") && ev.target !== el) return; return fermer(); }
    if (a === "theme") return CV.basculerTheme();
    if (a === "ouvrir") return ouvrirDepuisSaisie();
    if (a === "creer-espace") return creerEspace();
    if (a === "imprimer") return window.print();
    if (a === "quitter") { code = null; espace = null; CV.ecrire("prof", null); return accueil("Espace fermé sur cet appareil.", "ok"); }
    if (a === "liste") { racine.removeEventListener("change", majBesoin); calCourant = null; return CV.rpc("cv_prof_ouvrir", { p_code: code }).then(function (r) { if (r.ok) espace = r; listeCalendriers(); }); }
    if (a === "nouveau") return nouveau();
    if (a === "vac") {
      var v = nouveau.vac[+el.getAttribute("data-i")], auj = aujourdhui(), d0 = v.debut < auj ? auj : v.debut;
      document.getElementById("debut").value = d0; document.getElementById("fin").value = bornerFin(d0, v.fin);
      document.getElementById("coupee").textContent = phraseCoupee(d0, v.fin);
      return majBesoin();
    }
    if (a === "creer-cal") return creerCalendrier();
    if (a === "modifier") { clearInterval(minuterie); return nouveau("", calCourant); }
    if (a === "modifier-cal") return modifierCalendrier();
    if (a === "voir") return voir(el.getAttribute("data-id"));
    if (a === "copier") { var l = lienEleves(calCourant); (navigator.clipboard ? navigator.clipboard.writeText(l) : Promise.reject()).then(function () { document.getElementById("msg-invite").innerHTML = message("Lien copié.", "ok"); }, function () { window.prompt("Copiez le lien :", l); }); return; }
    if (a === "message") {
      var m = "Calendrier des vacances « " + calCourant.nom + " » : un mini-jeu par jour, 10 minutes au plus, à partir du " + CV.dateLongue(calCourant.debut) + ". Ouvre ce lien : " + lienEleves(calCourant) +
        " (code " + calCourant.code + ")." + (RELIE ? " Entre avec le code de ta planque (tu peux le créer depuis ce lien) ; jamais ton nom de famille."
                                                     : " Donne un prénom ou un pseudo (jamais ton nom de famille), puis note ton code dans ton cahier.");
      return window.prompt("Message à copier (Pronote, ENT) :", m);
    }
    if (a === "projeter") { var s = document.querySelector(".invite"); if (s && s.requestFullscreen) s.requestFullscreen(); return; }
    if (a === "csv") return csv();
    if (a === "eleve") return gererEleve(el.getAttribute("data-id"));
    if (a === "nouveau-code" || a === "renommer" || a === "retirer") return actionEleve(a, el.getAttribute("data-id"));
    if (a === "supprimer") {
      var conf = window.prompt("Supprimer « " + calCourant.nom + " », ses cases et tous les résultats ? Écrivez le code du calendrier (" + calCourant.code + ") pour confirmer :"); if (!conf) return;
      return CV.rpc("cv_prof_supprimer_calendrier", { p_code: code, p_calendrier: calCourant.id, p_confirmation: conf }).then(function (r) {
        if (!r.ok) return window.alert(r.message);
        CV.rpc("cv_prof_ouvrir", { p_code: code }).then(function (e) { if (e.ok) espace = e; listeCalendriers("Calendrier supprimé."); });
      });
    }
    if (a === "debloquer") return CV.rpc("cv_prof_debloquer_reseau", { p_code: code }).then(function (r) { window.alert(r.ok ? "Réseau débloqué pour le calendrier." : r.message); });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") fermer();
    if (ev.key === "Enter" && ev.target.id === "code") { ev.preventDefault(); ouvrirDepuisSaisie(); }
  });
  accueil();
})();
