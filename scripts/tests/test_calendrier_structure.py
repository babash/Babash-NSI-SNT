#!/usr/bin/env python3
"""La structure de la page élève du Calendrier (calendrier/eleve.js, T402) : ce qui tient les invariants I1 à I5 par
construction, et non par la discipline de qui ajoute un écran (la carte, après T402). Lecture du texte seulement :
ni navigateur, ni base.

Vérifie :
- une seule porte de la page : seul afficher() remplace tout le contenu de #app (racine.innerHTML), et il demande la
  décision du portier (sessionAccordee) avant d'écrire ; une seule porte de la fenêtre : seul ouvrirFeuille() crée la fenêtre
  (.voile) et l'ajoute à la page, avec la même décision ;
- toute autre écriture dans la page (innerHTML, outerHTML, textContent, ajout ou retrait d'un élément, un avatar
  dessiné, le jeu lancé ; depuis T419, aussi la valeur d'un champ, les attributs, la classe et le style les plus
  courants, écrits par leur nom ; depuis T426, l'avatar du moteur créé ou changé, Equipage.creer, poignee.etat…) est
  dans fermer() (qui retire la fenêtre) ou dans l'une des cinq mises à jour partielles nommées : lancerDirect (la
  jauge), dessinerMonAvatar (l'avatar), relierOui (les messages de la question « Relier … ? »), jouer (CV.jouer, dans
  #jeu) et, depuis T426, dessinerCarte (la carte, dans #carte). Ce motif ne voit pas tout : une écriture par un nom
  calculé (el[nom] = …), ou par une propriété ou une méthode moins courante (la liste exacte de ce qu'il ne voit pas :
  docs/VERIFICATION.md, Gardien T421) ; aucune n'est employée aujourd'hui. Dans ces fonctions, chaque réponse attendue
  (.then) commence par vérifier que la session est celle qui l'a demandée (session === s0 ou !==), et, pour la jauge,
  le même calendrier ; elles n'ont pas d'autre attente (minuterie, événement), sauf la minuterie de la jauge et, pour
  la carte, ses pas de marche, sa bulle et le changement de largeur, dont chacun commence par encore() (la même
  session, le même calendrier, le même état, le même écran, et la carte toujours déclarée dans actif) ; afficher()
  arrête la carte (actif.arreter) au dessin suivant ;
- la décision et le code : sessionAccordee() et codeAffichable() ne font que demander au portier (calendrier/
  eleve-portier.js) ; codeAffichable() n'est appelé que par avecCodeVerifie() ; les deux écrans qui montrent un code
  (« Voici ton code » : ecranCodeVu ; « Mon compte » : compteCode) ne sont appelés que depuis la fonction passée à
  avecCodeVerifie(), avec le code qu'elle reçoit, ou avec null ;
  session.code ne sert ailleurs qu'à comparer ce que l'élève tape (note, relierOui) ;
- la veille d'un code affiché (T410) : elle ne démarre que s'il y a un code à l'écran, et afficher() et fermer(), seules
  à retirer un code de l'écran, l'arrêtent quand il n'y en a plus ;
- le portier est chargé avant la page, et ne lit ni n'écrit rien d'autre que ses paramètres.

Usage (depuis la racine du dépôt) :  python3 -I -B scripts/tests/test_calendrier_structure.py [DOSSIER_DU_DEPOT]
Code de retour : 0 si tout passe, 1 sinon.
"""
import os
import re
import sys

RACINE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ECHECS = []


def verifier(cond, quoi):
    print(("OK     " if cond else "ÉCHEC  ") + quoi, flush=True)
    if not cond:
        ECHECS.append(quoi)


def sans_chaines(js):
    """Le texte, chaînes, expressions régulières littérales et commentaires remplacés par des espaces (mêmes positions),
    pour compter les accolades et chercher les appels sans se tromper sur le HTML des chaînes."""
    out, i, n, dernier = [], 0, len(js), ";"
    while i < n:
        c = js[i]
        if js.startswith("//", i):
            j = js.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i)); i = j
        elif js.startswith("/*", i):
            j = js.find("*/", i + 2) + 2
            out.append(re.sub(r"[^\n]", " ", js[i:j])); i = j
        elif c in "\"'`" or (c == "/" and dernier in "(,=:!&|?;{}[+"):
            # une chaîne, ou une expression régulière littérale (après ( , = : ! & | ? ; { } [ +)
            j, classe = i + 1, False
            while j < n and (js[j] != c or classe):
                if js[j] == "\\":
                    j += 1
                elif c == "/" and js[j] == "[":
                    classe = True
                elif c == "/" and js[j] == "]":
                    classe = False
                j += 1
            out.append(c + re.sub(r"[^\n]", " ", js[i + 1:j]) + c); i = j + 1; dernier = "x"
        else:
            out.append(c); i += 1
            if not c.isspace():
                dernier = c
    return "".join(out)


def fonctions(js, nu):
    """{nom: (début, fin)} des déclarations « function nom(…) { … } » (corps compris), d'après le texte nu."""
    res = {}
    for m in re.finditer(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(", nu):
        k = nu.index("{", m.end())
        prof, j = 0, k
        while True:
            if nu[j] == "{":
                prof += 1
            elif nu[j] == "}":
                prof -= 1
                if prof == 0:
                    break
            j += 1
        res.setdefault(m.group(1), []).append((m.start(), j + 1))
    return res


def dans(pos, plages):
    return any(a <= pos < b for a, b in plages)


def englobantes(pos, fn):
    """Les fonctions nommées qui contiennent pos, de la plus large à la plus étroite."""
    return [nom for nom, pl in sorted(fn.items(), key=lambda x: x[1][0][0]) for a, b in pl if a <= pos < b]


def main():
    js = open(os.path.join(RACINE, "calendrier", "eleve.js"), encoding="utf-8").read()
    nu = sans_chaines(js)
    verifier(len(nu) == len(js), "lecture : le texte nu garde les positions")
    fn = fonctions(js, nu)
    for nom in ("afficher", "ouvrirFeuille", "fermer", "sessionAccordee", "codeAffichable", "avecCodeVerifie", "ecranCodeVu", "compteCode", "renoncer", "veillerCode"):
        verifier(len(fn.get(nom, [])) == 1, f"une seule fonction {nom}()")

    def corps(nom):
        a, b = fn[nom][0]
        return nu[a:b], js[a:b]

    # une seule porte de la page
    ecritures = [m.start() for m in re.finditer(r"\bracine\s*\.\s*(innerHTML|outerHTML|textContent|insertAdjacentHTML|appendChild|append|replaceChildren)\b", nu)]
    verifier(len(ecritures) == 1 and dans(ecritures[0], fn["afficher"]), f"seul afficher() écrit par racine, tout #app ({len(ecritures)} écriture(s))")
    na, _ = corps("afficher")
    verifier(na.find("sessionAccordee()") >= 0 and na.find("sessionAccordee()") < na.find("racine.innerHTML"),
             "afficher() demande la décision du portier avant d'écrire")
    verifier(not re.search(r"getElementById\(\s*\"app\"\s*\)", re.sub(r"var CV = [^\n]*", "", js)), "#app n'est pris qu'une fois (racine)")
    # une seule porte de la fenêtre
    voiles = [m.start() for m in re.finditer(r"\.className\s*=|document\.body\.appendChild|createElement\(", nu)]
    verifier(voiles and all(dans(p, fn["ouvrirFeuille"]) for p in voiles), f"seul ouvrirFeuille() crée et ajoute la fenêtre ({len(voiles)} endroit(s))")
    nf, _ = corps("ouvrirFeuille")
    verifier(nf.find("sessionAccordee()") >= 0 and nf.find("sessionAccordee()") < nf.find("createElement"),
             "ouvrirFeuille() demande la décision du portier avant d'ouvrir")
    # T410 (Gardien T407, B) : les écritures hors des deux portes, chacune nommée et gardée
    partielles = {"lancerDirect": "la jauge", "dessinerMonAvatar": "l'avatar", "relierOui": "les messages de la question", "jouer": "le jeu",
                  "dessinerCarte": "la carte"}
    # T419 (Gardien T415, M14 à M16) : aussi la valeur d'un champ, un attribut, une classe, un style (le contenu ne
    # passe pas que par innerHTML : un champ rempli, un title ou une classe qui montre un texte écrivent aussi)
    motif = (r"\.\s*(innerHTML|outerHTML|textContent|innerText|outerText|nodeValue|"
             r"value|defaultValue|checked|selected|selectedIndex|disabled|hidden|inert|open|className|id|title|lang|dir|"
             r"src|href|alt|placeholder|htmlFor|tabIndex|contentEditable|aria[A-Z]\w*|style|cssText)\s*[-+]?=(?!=)|"
             r"\.\s*(dataset|style)\s*(\.\s*\w+|\[[^\]]*\])\s*[-+]?=(?!=)|"
             r"\.\s*(insertAdjacentHTML|insertAdjacentElement|insertAdjacentText|appendChild|append|prepend|"
             r"replaceChildren|replaceWith|replaceChild|insertBefore|before|after|remove|removeChild|"
             r"setAttribute|setAttributeNS|removeAttribute|toggleAttribute|setProperty|removeProperty|setRangeText|select)\s*\(|"
             r"\.\s*classList\s*\.\s*(add|remove|toggle|replace)\s*\(|\bdocument\.write|\bdessinerAvatar\s*\(|\bCV\.jouer\s*\(|"
             # T426 : l'avatar du moteur d'avatars, créé ou changé (il écrit dans l'élément qu'on lui donne)
             r"\b(E|Equipage)\.creer\s*\(|\bpoignee\.(etat|geste|bulle|detruire|maj)\s*\(")
    toutes = [m.start() for m in re.finditer(motif, nu)]
    hors = [(js[p:p + 30], englobantes(p, fn)) for p in toutes
            if not any(dans(p, fn[k]) for k in ["afficher", "ouvrirFeuille", "fermer"] + list(partielles))]
    verifier(not hors, f"rien d'autre n'écrit dans la page que les deux portes, fermer() et les cinq mises à jour partielles ({len(toutes)} écriture(s) ; hors : {hors})")
    for nom, quoi in partielles.items():
        verifier(len(fn.get(nom, [])) == 1 and any(dans(p, fn[nom]) for p in toutes), f"{nom}() ({quoi}) écrit dans la page, et une seule fois déclarée")
    cv = [p for p in toutes if nu.startswith("CV.jouer", p)]
    verifier(cv and all(dans(p, fn["jouer"]) for p in cv), "le jeu n'est lancé que par jouer(), juste après afficher(\"jeu\")")
    _, tj = corps("jouer")
    tj = re.sub(r"//[^\n]*", "", tj)
    verifier(0 <= tj.find('afficher("jeu"') < tj.find('if (vue !== "jeu") return') < tj.find("CV.jouer("),
             "jouer() lance le jeu seulement si afficher(\"jeu\") a dessiné (vue === \"jeu\")")
    for nom in ("lancerDirect", "dessinerMonAvatar", "relierOui"):
        nb, _ = corps(nom)
        thens = [m.end() for m in re.finditer(r"\.then\(\s*function\s*\([^)]*\)\s*\{", nb)]
        decl = nb.find("s0 = session")
        gardes = [re.sub(r"\s+", " ", nb[t:t + 220].split(";")[0]) for t in thens]
        ok = thens and 0 <= decl < thens[0] and all(re.search(r"session [!=]== s0", g) for g in gardes)
        if nom == "lancerDirect":
            ok = ok and all("calId === c0" in g for g in gardes) and "c0 = calId" in nb
        verifier(bool(ok), f"{nom}() : chaque réponse de la base commence par vérifier la session qui l'a demandée{' et le calendrier' if nom == 'lancerDirect' else ''} ({gardes})")
    # et aucune autre attente dans ces fonctions (une minuterie ou un événement y écrirait hors de ces gardes),
    # sauf la minuterie de la jauge, dont chaque tour passe par la réponse gardée ci-dessus
    for nom in ("lancerDirect", "dessinerMonAvatar", "relierOui", "jouer"):
        nb, _ = corps(nom)
        att = re.findall(r"\b(setTimeout|setInterval|requestAnimationFrame|addEventListener|queueMicrotask)\s*\(", nb)
        verifier(att == (["setInterval"] if nom == "lancerDirect" else []), f"{nom}() : pas d'autre attente que la réponse gardée ({att})")
    # T426 : la carte (dessinerCarte), la cinquième mise à jour partielle. Sa garde, encore(), dit : la même session, le
    # même calendrier, le même état, le même écran, et elle toujours déclarée dans actif (afficher() l'arrête). Chacune de
    # ses attentes commence par cette garde ; elle n'en a pas d'autre ; arreter() les annule toutes.
    nc, tc_ = corps("dessinerCarte")
    gen = re.search(r"function encore\(\) \{ return ([^;]*); \}", nc)
    verifier(gen and all(x in gen.group(1) for x in ("session === s0", "calId === c0", "etatCal === e0", "vue === v0", "actif === moi")),
             f"dessinerCarte() : sa garde encore() vérifie la session, le calendrier, l'état, l'écran et actif ({gen.group(1) if gen else None})")
    verifier(re.search(r"s0 = session, c0 = calId, e0 = etatCal, v0 = vue", nc) is not None and nc.find("s0 = session") < nc.find("actif = moi"),
             "dessinerCarte() : la session, le calendrier, l'état et l'écran sont notés avant tout dessin, et elle se déclare dans actif")
    rappels = [m.end() for m in re.finditer(r"(\.then|setTimeout|requestAnimationFrame)\(\s*function\s*\w*\s*\([^)]*\)\s*\{", nc)]
    gardes = [re.sub(r"\s+", " ", nc[t:t + 60]).strip() for t in rappels]
    verifier(len(rappels) >= 4 and all(g.startswith("if (!encore()) return;") or g.startswith("if (session !== s0 || !encore()) return;") for g in gardes),
             f"dessinerCarte() : chaque attente (réponse, pas de marche, bulle, largeur) commence par encore() ({len(rappels)} : {gardes})")
    att = re.findall(r"\b(setTimeout|setInterval|requestAnimationFrame|addEventListener|queueMicrotask)\s*\(", nc)
    verifier(sorted(set(att)) == ["addEventListener", "requestAnimationFrame", "setTimeout"] and nc.count("addEventListener(") == 1
             and 'window.addEventListener("resize", surTaille)' in tc_, f"dessinerCarte() : pas d'autre attente que la marche, la bulle et la largeur ({att})")
    na2 = re.search(r"function arreter\(\) \{(.*?)\n    \}", tc_, re.S)
    verifier(na2 and all(x in na2.group(1) for x in ("cancelAnimationFrame(raf)", "minuteurs.forEach(clearTimeout)", 'removeEventListener("resize", surTaille)', "poignee.detruire()")),
             "dessinerCarte() : arreter() annule la marche, les minuteries, l'écoute de la largeur, et détruit l'avatar")
    st = re.search(r"function surTaille\(\) \{\s*minuteurs\.push\(setTimeout\(function \(\) \{\s*if \(!encore\(\)\) return;", nc)
    verifier(st is not None, "dessinerCarte() : le changement de largeur passe par une minuterie gardée")
    for f_ in ("moi.retrouver", "moi.allerJour"):
        mm = re.search(re.escape(f_) + r" = function \(\) \{\s*if \(!encore\(\)", nc)
        verifier(mm is not None, f"dessinerCarte() : {f_}() (un bouton de la carte) commence par encore()")
    na, _ = corps("afficher")
    verifier("if (actif) { actif.arreter(); actif = null; }" in re.sub(r"\s+", " ", na), "afficher() arrête l'écran qui tourne (le jeu, la carte) avant de dessiner")
    inertes = [m.start() for m in re.finditer(r"\.inert\s*=", nu)]
    verifier(all(dans(p, fn["ouvrirFeuille"]) or dans(p, fn["fermer"]) for p in inertes), "seules ouvrirFeuille() et fermer() rendent la page inerte ou non")

    # la décision et le code
    _, ts = corps("sessionAccordee")
    verifier("P.accordee(" in ts and len(ts.splitlines()) == 1, "sessionAccordee() ne fait que demander au portier (P.accordee)")
    _, tc = corps("codeAffichable")
    verifier("P.codeAffichable(" in tc and len(tc.splitlines()) == 1, "codeAffichable() ne fait que demander au portier (P.codeAffichable)")
    def appels(nom):
        return [m.start() for m in re.finditer(r"(?<![\w.])" + nom + r"\s*\(", nu) if not nu[max(0, m.start() - 9):m.start()].endswith("function ")]
    ca = appels("codeAffichable")
    verifier(ca and all(dans(p, fn["avecCodeVerifie"]) for p in ca), f"codeAffichable() n'est appelé que dans avecCodeVerifie() ({len(ca)} appel(s))")
    # les fonctions passées à avecCodeVerifie() (« function (code) » ou « function (code, r) ») : leurs corps
    passees = []
    for m in re.finditer(r"avecCodeVerifie\(function \(code(, r)?\) \{", nu):
        k, prof = m.end() - 1, 0
        for j in range(k, len(nu)):
            prof += {"{": 1, "}": -1}.get(nu[j], 0)
            if prof == 0:
                passees.append((k, j + 1))
                break
    for nom in ("ecranCodeVu", "compteCode"):
        ap = appels(nom)
        # dans le corps d'une fonction passée à avecCodeVerifie(), avec le code qu'elle reçoit (ecranCodeVu(msg, code),
        # compteCode(code, n)) ; ou sans code du tout (null : la veille de T402 retire le code de « Mon compte »)
        arg = {"ecranCodeVu": "ecranCodeVu(msg, code)", "compteCode": "compteCode(code, n)"}[nom]
        ok = ap and all((dans(p, passees) and js.startswith(arg, p)) or js.startswith(nom + "(null,", p) for p in ap)
        verifier(ok, f"{nom}() n'est appelé que par la fonction passée à avecCodeVerifie(), avec le code qu'elle reçoit, ou avec null ({len(ap)} appel(s))")
    lectures = [m.start() for m in re.finditer(r"\bsession\.code\b", nu)]
    ou = [englobantes(p, fn)[-1:] for p in lectures]
    verifier(all(e and e[0] in ("note", "relierOui") for e in ou), f"session.code ne sert qu'à comparer ce que l'élève tape (note, relierOui) : {ou}")
    codes = [m.start() for m in re.finditer(r'class="grand-code"', js)]
    verifier(codes and all(dans(p, fn["ecranCodeVu"]) or dans(p, fn["compteCode"]) for p in codes), "le grand code n'est dessiné que par ecranCodeVu() et compteCode()")

    # T410 : la veille d'un code affiché s'arrête dès qu'aucun code n'est à l'écran : afficher() et fermer(), les seules
    # fonctions qui retirent un code de l'écran, l'arrêtent alors ; elle ne démarre que s'il y a un code à l'écran
    for nom in ("afficher", "fermer"):
        nb, _ = corps(nom)
        verifier("if (veille && !codeALEcran()) arreterVeille()" in re.sub(r"\s+", " ", nb), f"{nom}() arrête la veille quand aucun code n'est plus à l'écran")
    nv, _ = corps("veillerCode")
    verifier(re.search(r"arreterVeille\(\);\s*if \(!codeALEcran\(\)\) return;", nv) is not None, "veillerCode() ne démarre que si un code est à l'écran")

    # le portier
    html = open(os.path.join(RACINE, "calendrier", "index.html"), encoding="utf-8").read()
    verifier(0 <= html.find('src="eleve-portier.js"') < html.find('src="eleve.js"') and html.find('src="commun.js"') < html.find('src="eleve-portier.js"'),
             "index.html charge le portier après commun.js et avant eleve.js")
    portier = sans_chaines(open(os.path.join(RACINE, "calendrier", "eleve-portier.js"), encoding="utf-8").read())
    interdits = re.findall(r"\b(localStorage|sessionStorage|document|fetch|CV\.rpc|Date\.now|CompteCommun|setTimeout|setInterval)\b", portier)
    verifier(not interdits, f"le portier ne lit ni n'écrit rien d'autre que ses paramètres ({sorted(set(interdits))})")

    print(f"\n{'Tout passe' if not ECHECS else str(len(ECHECS)) + ' échec(s)'}.")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
