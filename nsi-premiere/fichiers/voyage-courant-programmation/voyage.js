/* ─────────────────────────────────────────────
   Le voyage « Du courant électrique à la programmation » : ce qui bouge dans les pages.
   - le choix Auto / Clair / Obscur du site (clé « theme », la même que le site) ;
   - les bancs d'interrupteurs (une rangée de 1 à 8, l'octet et ses quatre lectures) ;
   - les questions corrigées dans le navigateur, avec l'échelle d'aide des TD en ligne
     (charte/gabarit-td/LISEZMOI.md, § 5) : rien avant un essai ; après un essai faux,
     « Un coup de pouce » ; après deux essais faux, « Voir la correction ».
   Rien n'est envoyé ni enregistré : recharger la page efface les réponses.
   Auteur : Babash - NSI Tani Malandi. Code sous licence MIT.
   ───────────────────────────────────────────── */
(function () {
  "use strict";
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ── 1. Clair / obscur ── */
  (function () {
    var bs = $$("[data-theme-choix]"), m = "";
    try { m = localStorage.getItem("theme") || ""; } catch (e) {}
    function marque(v) { bs.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-theme-choix") === v)); }); }
    marque(m);
    bs.forEach(function (b) {
      b.addEventListener("click", function () {
        var v = b.getAttribute("data-theme-choix"), h = document.documentElement;
        if (v) h.setAttribute("data-theme", v); else h.removeAttribute("data-theme");
        try { if (v) localStorage.setItem("theme", v); else localStorage.removeItem("theme"); } catch (e) {}
        marque(v);
      });
    });
  })();

  /* ── 2. Un interrupteur : une lampe, son bit, son poids éventuel ── */
  var LAMPE = '<svg viewBox="0 0 34 46" aria-hidden="true" focusable="false">' +
    '<g class="l-rayon"><line x1="17" y1="1" x2="17" y2="5"/><line x1="3" y1="7" x2="6" y2="10"/><line x1="31" y1="7" x2="28" y2="10"/><line x1="0" y1="19" x2="4" y2="19"/><line x1="34" y1="19" x2="30" y2="19"/></g>' +
    '<path class="l-verre" d="M17 8 C9 8 6 14 6 19 C6 24 11 27 12 31 L22 31 C23 27 28 24 28 19 C28 14 25 8 17 8 Z"/>' +
    '<path class="l-trame" d="M17 8 C9 8 6 14 6 19 C6 24 11 27 12 31 L22 31 C23 27 28 24 28 19 C28 14 25 8 17 8 Z"/>' +
    '<path class="l-fil" d="M14 31 L14 22 L17 19 L20 22 L20 31"/>' +
    '<path class="l-culot" d="M12 33 H22 M12.5 36 H21.5 M13 39 H21 M15 42 H19"/></svg>';

  function interrupteur(rang, poids) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "vy-int"; b.setAttribute("aria-pressed", "false");
    b.innerHTML = LAMPE + '<span class="vy-bit" aria-hidden="true">0</span><span class="vy-poids" aria-hidden="true">' + (poids ? poids : "") + "</span>";
    b.dataset.rang = rang;
    if (poids) b.dataset.poids = poids;
    return b;
  }
  function libelle(b, nom) {
    var on = b.getAttribute("aria-pressed") === "true";
    b.setAttribute("aria-label", nom + " : " + (on ? "allumé, 1" : "éteint, 0"));
    b.querySelector(".vy-bit").textContent = on ? "1" : "0";
  }

  /* ── 3. Le banc « Combien de messages ? » ── */
  $$("[data-banc='messages']").forEach(function (banc) {
    var rangee = banc.querySelector(".vy-rangee"), sortie = banc.querySelector("output"),
        moins = banc.querySelector("[data-pas='-1']"), plus = banc.querySelector("[data-pas='1']"),
        msg = banc.querySelector(".vy-message"), compte = banc.querySelector(".vy-compte"),
        liste = banc.querySelector(".vy-trouves"), noteListe = banc.querySelector(".vy-note-liste"),
        n = parseInt(banc.getAttribute("data-depart") || "1", 10), vus = {};
    function message() { return $$(".vy-int", rangee).map(function (b) { return b.getAttribute("aria-pressed") === "true" ? "1" : "0"; }).join(""); }
    function affiche() {
      var m = message(); msg.textContent = m;
      vus[m] = true;
      var cles = Object.keys(vus).sort();
      compte.textContent = String(cles.length);
      liste.innerHTML = "";
      if (n <= 4) {
        cles.forEach(function (c) { var li = document.createElement("li"); li.textContent = c; liste.appendChild(li); });
        liste.hidden = false; noteListe.hidden = true;
      } else { liste.hidden = true; noteListe.hidden = false; }
    }
    function construit() {
      rangee.innerHTML = ""; vus = {};
      for (var i = 0; i < n; i++) {
        var b = interrupteur(i + 1, null);
        libelle(b, "Interrupteur " + (i + 1));
        b.addEventListener("click", function () {
          this.setAttribute("aria-pressed", String(this.getAttribute("aria-pressed") !== "true"));
          libelle(this, "Interrupteur " + this.dataset.rang); affiche();
        });
        rangee.appendChild(b);
      }
      sortie.textContent = String(n);
      moins.disabled = n <= 1; plus.disabled = n >= 8;
      affiche();
    }
    moins.addEventListener("click", function () { if (n > 1) { n--; construit(); } });
    plus.addEventListener("click", function () { if (n < 8) { n++; construit(); } });
    var raz = banc.querySelector("[data-action='oublier']");
    if (raz) raz.addEventListener("click", function () { $$(".vy-int", rangee).forEach(function (b) { b.setAttribute("aria-pressed", "false"); libelle(b, "Interrupteur " + b.dataset.rang); }); vus = {}; affiche(); });
    construit();
  });

  /* ── 4. L'octet et ses quatre lectures ── */
  var HEXA = "0123456789ABCDEF";
  function nomGris(v) {
    if (v === 0) return "noir";
    if (v === 255) return "blanc";
    if (v < 64) return "gris très foncé";
    if (v < 128) return "gris foncé";
    if (v < 192) return "gris clair";
    return "gris très clair";
  }
  function lettre(v) {
    if (v === 32) return { val: "espace", det: "le caractère « espace » (code 32)" };
    if (v > 32 && v < 127) return { val: String.fromCharCode(v), det: "code " + v + " de la table ASCII" };
    if (v < 32 || v === 127) return { val: "(invisible)", det: "codes 0 à 31 et 127 : des commandes, pas des lettres" };
    return { val: "(hors table)", det: "la table ASCII s'arrête à 127" };
  }
  $$("[data-banc='octet']").forEach(function (banc) {
    var rangee = banc.querySelector(".vy-rangee"), POIDS = [128, 64, 32, 16, 8, 4, 2, 1];
    var o = {
      bin: banc.querySelector("[data-lecture='binaire']"),
      nb: banc.querySelector("[data-lecture='nombre']"), nbDet: banc.querySelector("[data-lecture='nombre-detail']"),
      car: banc.querySelector("[data-lecture='lettre']"), carDet: banc.querySelector("[data-lecture='lettre-detail']"),
      gris: banc.querySelector("[data-lecture='gris']"), grisNom: banc.querySelector("[data-lecture='gris-nom']"), pastille: banc.querySelector(".vy-pastille"),
      h1: banc.querySelector("[data-lecture='hexa-1']"), h2: banc.querySelector("[data-lecture='hexa-2']"),
      p1: banc.querySelector("[data-lecture='paquet-1']"), p2: banc.querySelector("[data-lecture='paquet-2']"),
      hx: banc.querySelector("[data-lecture='hexa']")
    };
    function bits() { return $$(".vy-int", rangee).map(function (b) { return b.getAttribute("aria-pressed") === "true" ? 1 : 0; }); }
    function affiche() {
      var t = bits(), v = 0, termes = [];
      t.forEach(function (x, i) { if (x) { v += POIDS[i]; termes.push(POIDS[i]); } });
      var s = t.join("");
      o.bin.textContent = s.slice(0, 4) + " " + s.slice(4);
      o.nb.textContent = String(v);
      o.nbDet.textContent = termes.length ? (termes.length > 1 ? termes.join(" + ") + " = " + v : "le poids " + v + " seul") : "aucun interrupteur allumé : 0";
      var l = lettre(v); o.car.textContent = l.val; o.carDet.textContent = l.det;
      o.gris.textContent = "niveau " + v + " sur 255"; o.grisNom.textContent = nomGris(v);
      o.pastille.style.background = "rgb(" + v + "," + v + "," + v + ")";
      var a = v >> 4, b = v & 15;
      o.p1.textContent = s.slice(0, 4); o.p2.textContent = s.slice(4);
      o.h1.textContent = HEXA[a]; o.h2.textContent = HEXA[b];
      o.hx.textContent = HEXA[a] + HEXA[b];
    }
    POIDS.forEach(function (p, i) {
      var b = interrupteur(i + 1, p);
      libelle(b, "Bit de poids " + p);
      b.addEventListener("click", function () {
        this.setAttribute("aria-pressed", String(this.getAttribute("aria-pressed") !== "true"));
        libelle(this, "Bit de poids " + this.dataset.poids); affiche();
      });
      rangee.appendChild(b);
    });
    $$("[data-octet]", banc).forEach(function (bt) {
      bt.addEventListener("click", function () {
        var v = parseInt(bt.getAttribute("data-octet"), 10);
        $$(".vy-int", rangee).forEach(function (b, i) { b.setAttribute("aria-pressed", String(!!(v & POIDS[i]))); libelle(b, "Bit de poids " + POIDS[i]); });
        affiche();
      });
    });
    affiche();
  });

  /* ── 5. Les questions ── */
  function normalise(type, brut) {
    var s = String(brut).trim().replace(/[\s.]/g, "");
    if (type === "nombre") return /^\d+$/.test(s) ? String(parseInt(s, 10)) : null;
    if (type === "binaire") { s = s.replace(/^0b/i, ""); return /^[01]+$/.test(s) ? String(parseInt(s, 2)) : null; }
    if (type === "hexa") { s = s.replace(/^(0x|#)/i, "").toUpperCase(); return /^[0-9A-F]+$/.test(s) ? String(parseInt(s, 16)) : null; }
    return s;
  }
  function formatInvalide(type) {
    if (type === "binaire") return "Écris seulement des 0 et des 1.";
    if (type === "hexa") return "Écris seulement des chiffres de 0 à 9 et des lettres de A à F.";
    return "Écris seulement un nombre, en chiffres.";
  }

  $$(".vy-q").forEach(function (q) {
    var type = q.getAttribute("data-type"), attendu = (q.getAttribute("data-reponse") || "").split("|"),
        champ = q.querySelector("input.ap-champ"), verif = q.querySelector("[data-action='verifier']"),
        etat = q.querySelector(".vy-etat"), retour = q.querySelector(".vy-retour"),
        btPouce = q.querySelector("[data-action='pouce']"), btCorr = q.querySelector("[data-action='correction']"),
        aide = q.querySelector(".vy-aide"), corr = q.querySelector(".vy-correction"),
        pouces = $$(".vy-pouce", q), cibles = $$(".vy-si", q),
        faux = 0, lus = 0, cibleLue = true, derniere = null, juste = false;
    var valeurs = attendu.map(function (a) { return normalise(type, a); });

    function lue() { if (type === "choix") { var c = q.querySelector("input[type=radio]:checked"); return c ? c.value : ""; } return champ.value; }
    function maj() {
      btPouce.hidden = juste || faux === 0 || (lus >= pouces.length && cibleLue);
      btCorr.hidden = juste || !(faux >= 2 || (faux >= 1 && lus >= pouces.length && cibleLue));
    }
    function message(t) { etat.textContent = t; }
    function verifier() {
      var brut = lue();
      if (String(brut).trim() === "") { q.dataset.etat = "vide"; message(type === "choix" ? "Choisis d'abord une réponse." : "Écris d'abord ta réponse."); return; }
      var v = normalise(type, brut);
      if (v === null) { q.dataset.etat = "vide"; message(formatInvalide(type)); return; }
      if (valeurs.indexOf(v) >= 0) {
        juste = true; q.dataset.etat = "juste"; message("Juste !");
        aide.hidden = true; corr.hidden = false; maj(); return;
      }
      faux++; derniere = v; q.dataset.etat = "faux";
      cibleLue = !cibles.some(function (c) { return normalise(type, c.getAttribute("data-si")) === v; });
      cibles.forEach(function (c) { c.hidden = true; });
      maj();
      message(btCorr.hidden ? "Pas encore. Réessaie." : "Pas encore. Tu peux réessayer, ou voir la correction.");
    }
    verif.addEventListener("click", verifier);
    if (champ) champ.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); verifier(); } });
    btPouce.addEventListener("click", function () {
      aide.hidden = false;
      if (!cibleLue) {
        cibles.forEach(function (c) { c.hidden = normalise(type, c.getAttribute("data-si")) !== derniere; });
        cibleLue = true;
      } else if (lus < pouces.length) { pouces[lus].hidden = false; lus++; }
      maj();
      if (!btCorr.hidden) message("Pas encore. Tu peux réessayer, ou voir la correction.");
      var vis = $$(".vy-si:not([hidden]), .vy-pouce:not([hidden])", aide); if (vis.length) vis[vis.length - 1].focus();
    });
    btCorr.addEventListener("click", function () { corr.hidden = false; btCorr.hidden = true; btPouce.hidden = true; corr.focus(); });
    maj();
  });
})();
