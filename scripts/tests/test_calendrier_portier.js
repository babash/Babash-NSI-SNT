#!/usr/bin/env node
/* Le portier de la page élève du Calendrier des vacances (calendrier/eleve-portier.js, T402) : les décisions qui
   tiennent les invariants I1 à I5, essayées sans navigateur ni base, sur toutes les combinaisons.
   1. Ce que disent les invariants (table de calendrier/supabase/LISEZMOI.md), écrit ici à la main.
   2. L'équivalence avec l'écriture d'avant T402 (les fonctions de calendrier/eleve.js de main 2086a30, recopiées
      telles quelles ci-dessous) : même réponse, mêmes appels à qui() et à estAccordee(), dans le même ordre, même
      session (clés, ordre des clés, valeurs).

   Usage (depuis la racine du dépôt) :  node scripts/tests/test_calendrier_portier.js [DOSSIER_DU_DEPOT]
   Code de retour : 0 si tous les cas passent, 1 sinon. Node seul, sans dépendance. Données inventées. */
'use strict';
const path = require('path');

const racine = path.resolve(process.argv[2] || path.join(__dirname, '..', '..'));
const P = require(path.join(racine, 'calendrier', 'eleve-portier.js'));

let n = 0, echecs = 0;
function cas(titre, ok, detail) {
  n++;
  if (!ok) { echecs++; console.log('  ÉCHEC  ' + titre + (detail ? '\n         ' + detail : '')); }
}
function produit(listes) {
  return listes.reduce((acc, l) => acc.flatMap(a => l.map(x => a.concat([x]))), [[]]);
}

/* ---------------------------------------------------------------- l'écriture d'avant T402, recopiée (main 2086a30) */
const AVANT = {
  empreinte(t) {
    let h1 = 0xdeadbeef, h2 = 0x41c6ce57, i, c;
    t = 'cv:' + String(t || '');
    for (i = 0; i < t.length; i++) { c = t.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677); }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return (h2 >>> 0).toString(36) + (h1 >>> 0).toString(36);
  },
  // sessionAccordee(), avec session, BRANCHE et CC.qui en paramètres
  accordee(session, BRANCHE, qui) {
    if (!session || !BRANCHE) return true;
    const q = qui();
    if (session.planque || session.relie) return !!(q && session.marque && q.marque === session.marque);
    return !q;
  },
  // codeAffichable(rep), avec session, BRANCHE et sessionAccordee en paramètres
  codeAffichable(session, BRANCHE, rep, sessionAccordee) {
    if (!session || !session.code) return null;
    if (!BRANCHE) return session.code;
    if (!rep || !rep.ok || rep.relie !== false || session.planque || session.relie || !sessionAccordee()) return null;
    return session.code;
  },
  // relierAttendu(), sans le sessionStorage
  intentionValide(r, session, maintenant) {
    return !!(r && session && !session.planque && r.proprio === session.proprio && r.jeton === AVANT.empreinte(session.jeton) && r.exp > maintenant);
  },
  intention(session, maintenant, delai) {
    return { proprio: session.proprio, jeton: AVANT.empreinte(session.jeton), exp: maintenant + delai };
  },
  // garderSession(r, garder, marque), sans l'écriture sur l'appareil
  nouvelleSession(r, garder, marque, BRANCHE, maintenant) {
    const UN_JOUR = 86400000, TRENTE_JOURS = 30 * UN_JOUR;
    const session = { jeton: r.jeton, pseudo: r.pseudo, code: r.code_affiche || null, proprio: r.proprio ? 'p' + r.proprio : AVANT.empreinte(r.code_affiche), garder: !!garder,
      planque: !!r.planque, relie: !!r.relie, expire: maintenant + (garder ? TRENTE_JOURS : UN_JOUR) };
    if (r.planque) { session.onglet = !garder; session.marque = marque || null; }
    else if (BRANCHE && !garder) session.onglet = true;
    return session;
  }
};

/* ---------------------------------------------------------------- les états (inventés) */
const MARQUE_A = 'marqueA', MARQUE_B = 'marqueB';
// T410 (Gardien T407, D) : deux planques sans marque (marque nulle, ou absente), inatteignables aujourd'hui
// (CompteCommun.qui() donne toujours une marque) : une session sans marque n'y est jamais accordée, même si les deux
// marques « valent » null ou undefined
const PLANQUES = { aucune: null, A: { pseudo: 'Ana', appareil: false, marque: MARQUE_A }, B: { pseudo: 'Bilal', appareil: true, marque: MARQUE_B },
  'sans-marque': { pseudo: 'Chams', appareil: false, marque: null }, 'marque-absente': { pseudo: 'Lou', appareil: true } };
const SESSIONS = {
  aucune: null,
  'code-non-relie': { jeton: 'j1', pseudo: 'Ines', code: 'DOMINO-JOKER-482', proprio: 'x1', planque: false, relie: false },
  'code-sans-code': { jeton: 'j1b', pseudo: 'Ines', code: null, proprio: 'x1b', planque: false, relie: false },
  'planque-A': { jeton: 'j2', pseudo: 'Ana', code: null, proprio: 'p2', planque: true, relie: true, marque: MARQUE_A },
  'relie-A-ici': { jeton: 'j3', pseudo: 'Ines', code: 'DOMINO-JOKER-482', proprio: 'x3', planque: false, relie: true, marque: MARQUE_A },
  'relie-sans-marque': { jeton: 'j4', pseudo: 'Ines', code: 'DOMINO-JOKER-482', proprio: 'x4', planque: false, relie: true },
  'planque-sans-marque': { jeton: 'j5', pseudo: 'Ana', code: null, proprio: 'p5', planque: true, relie: true, marque: null }
};
const REPONSES = { aucune: null, 'pas-relie': { ok: true, relie: false }, relie: { ok: true, relie: true }, 'relie-absent': { ok: true },
  refus: { ok: false, message: 'Ta session a expiré.' }, reseau: { ok: false, reseau: true } };

/* ---------------------------------------------------------------- 1. ce que disent les invariants */
// I1, I4 (table du LISEZMOI) : avec le réglage
const ATTENDU_I1 = {
  aucune: { aucune: true, A: true, B: true, 'sans-marque': true, 'marque-absente': true },
  'code-non-relie': { aucune: true, A: false, B: false, 'sans-marque': false, 'marque-absente': false },
  'code-sans-code': { aucune: true, A: false, B: false, 'sans-marque': false, 'marque-absente': false },
  'planque-A': { aucune: false, A: true, B: false, 'sans-marque': false, 'marque-absente': false },
  'relie-A-ici': { aucune: false, A: true, B: false, 'sans-marque': false, 'marque-absente': false },
  'relie-sans-marque': { aucune: false, A: false, B: false, 'sans-marque': false, 'marque-absente': false },
  'planque-sans-marque': { aucune: false, A: false, B: false, 'sans-marque': false, 'marque-absente': false }
};
for (const se of Object.keys(SESSIONS)) {
  for (const pl of Object.keys(PLANQUES)) {
    cas(`I1/I4 avec le réglage : session ${se}, planque ${pl}`, P.accordee(SESSIONS[se], true, () => PLANQUES[pl]) === ATTENDU_I1[se][pl]);
    cas(`sans le réglage : toute session est accordée (${se}, ${pl})`, P.accordee(SESSIONS[se], false, () => PLANQUES[pl]) === true);
  }
}
cas('sans le réglage, la planque n\'est pas lue', P.accordee(SESSIONS['code-non-relie'], false, () => { throw new Error('lue'); }) === true);
cas('sans session, la planque n\'est pas lue', P.accordee(null, true, () => { throw new Error('lue'); }) === true);

// I2 : un code n'est donné que sur « pas relié » frais, pour un ancien code non relié et accordé
for (const se of Object.keys(SESSIONS)) {
  for (const re of Object.keys(REPONSES)) {
    for (const acc of [true, false]) {
      const s = SESSIONS[se], code = P.codeAffichable(s, true, REPONSES[re], () => acc);
      const attendu = se === 'code-non-relie' && re === 'pas-relie' && acc ? s.code : null;
      cas(`I2 avec le réglage : session ${se}, réponse ${re}, accordée ${acc}`, code === attendu, `donne ${code}`);
      const sans = P.codeAffichable(s, false, REPONSES[re], () => { throw new Error('lue'); });
      cas(`I2 sans le réglage : le code de la session, sans demander (${se}, ${re})`, sans === (s && s.code ? s.code : null));
    }
  }
}

// I3 : l'intention de cette session, de ce jeton, avant son échéance ; jamais pour une session de la planque
{
  const s = SESSIONS['code-non-relie'], t0 = 1765000000000, i = P.intention(s, t0, 15 * 60000);
  cas('I3 : l\'intention vaut pour sa session avant l\'échéance', P.intentionValide(i, s, t0 + 1));
  cas('I3 : pas à l\'échéance', !P.intentionValide(i, s, t0 + 15 * 60000));
  cas('I3 : pas pour un autre propriétaire', !P.intentionValide(i, Object.assign({}, s, { proprio: 'autre' }), t0));
  cas('I3 : pas pour un autre jeton', !P.intentionValide(i, Object.assign({}, s, { jeton: 'autre' }), t0));
  cas('I3 : pas pour une session de la planque', !P.intentionValide(i, Object.assign({}, s, { planque: true }), t0));
  cas('I3 : pas sans session, ni sans intention', !P.intentionValide(i, null, t0) && !P.intentionValide(null, s, t0));
  cas('I3 : l\'intention ne garde ni le code ni le jeton', JSON.stringify(i).indexOf(s.code) < 0 && JSON.stringify(i).indexOf('"' + s.jeton + '"') < 0);
}

// I5 : sans « C'est mon téléphone », avec le réglage, toute session vit dans l'onglet ; un jour, ou 30
{
  const t0 = 1765000000000;
  for (const planque of [false, true]) {
    for (const garder of [false, true]) {
      for (const branche of [false, true]) {
        const r = { jeton: 'j', pseudo: 'Ines', code_affiche: planque ? null : 'DOMINO-JOKER-482', proprio: planque ? 42 : undefined, planque, relie: planque };
        const s = P.nouvelleSession(r, garder, 'm', branche, t0);
        const onglet = planque ? !garder : (branche && !garder ? true : undefined);
        cas(`I5 : planque ${planque}, « C'est mon téléphone » ${garder}, réglage ${branche} : onglet ${onglet}`, s.onglet === onglet);
        cas(`I5 : durée (planque ${planque}, garder ${garder})`, s.expire - t0 === (garder ? 30 : 1) * 86400000);
        cas(`I5 : la marque seulement pour l'entrée par la planque (${planque})`, planque ? s.marque === 'm' : !('marque' in s));
      }
    }
  }
}

/* ---------------------------------------------------------------- 2. l'équivalence avec l'écriture d'avant */
function journalise(fn) {
  const appels = [];
  return [function () { appels.push('appel'); return fn(); }, appels];
}
for (const [se, pl, br] of produit([Object.keys(SESSIONS), Object.keys(PLANQUES), [false, true]])) {
  const [q1, j1] = journalise(() => PLANQUES[pl]), [q2, j2] = journalise(() => PLANQUES[pl]);
  cas(`équivalence accordee (${se}, ${pl}, réglage ${br})`, P.accordee(SESSIONS[se], br, q1) === AVANT.accordee(SESSIONS[se], br, q2) && j1.length === j2.length);
}
for (const [se, re, acc, br] of produit([Object.keys(SESSIONS), Object.keys(REPONSES), [false, true], [false, true]])) {
  const [a1, j1] = journalise(() => acc), [a2, j2] = journalise(() => acc);
  cas(`équivalence codeAffichable (${se}, ${re}, ${acc}, réglage ${br})`,
    P.codeAffichable(SESSIONS[se], br, REPONSES[re], a1) === AVANT.codeAffichable(SESSIONS[se], br, REPONSES[re], a2) && j1.length === j2.length);
}
{
  const textes = ['', 'DOMINO-JOKER-482', 'j1', 'é', 'x'.repeat(200), undefined, null, 12];
  for (const t of textes) cas(`équivalence empreinte (${String(t).slice(0, 20)})`, P.empreinte(t) === AVANT.empreinte(t));
  const t0 = 1765000000000;
  for (const se of Object.keys(SESSIONS)) {
    const s = SESSIONS[se];
    if (!s) continue;
    cas(`équivalence intention (${se})`, JSON.stringify(P.intention(s, t0, 900000)) === JSON.stringify(AVANT.intention(s, t0, 900000)));
    for (const dt of [-1, 0, 1, 900000, 900001]) {
      for (const i of [AVANT.intention(s, t0, 900000), { proprio: s.proprio, jeton: 'faux', exp: t0 + 900000 }, null]) {
        cas(`équivalence intentionValide (${se}, ${dt})`, P.intentionValide(i, s, t0 + dt) === AVANT.intentionValide(i, s, t0 + dt));
      }
    }
  }
  const reponses = [
    { jeton: 'j', pseudo: 'Ines', code_affiche: 'DOMINO-JOKER-482' },
    { jeton: 'j', pseudo: 'Ines', code_affiche: 'DOMINO-JOKER-482', relie: true },
    { jeton: 'j', pseudo: 'Ana', code_affiche: null, proprio: 42, planque: true, relie: true },
    { jeton: 'j', pseudo: 'Ana', proprio: 7 }
  ];
  for (const r of reponses) {
    for (const [garder, marque, br] of produit([[false, true, undefined], ['m', null, undefined], [false, true]])) {
      cas(`équivalence nouvelleSession (${JSON.stringify(r).slice(0, 40)}, ${garder}, ${marque}, ${br})`,
        JSON.stringify(P.nouvelleSession(r, garder, marque, br, t0)) === JSON.stringify(AVANT.nouvelleSession(r, garder, marque, br, t0)));
    }
  }
}

console.log(`${n} cas, ${echecs} échec(s).`);
process.exit(echecs ? 1 : 0);
