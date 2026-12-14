#!/usr/bin/env python3
"""La structure de la page élève du Calendrier (calendrier/eleve.js, T402) : ce qui tient les invariants I1 à I5 par
construction, et non par la discipline de qui ajoute un écran (la carte, après T402). Lecture du texte seulement :
ni navigateur, ni base.

Vérifie :
- une seule porte de la page : seul afficher() écrit dans #app (racine.innerHTML), et il demande la décision du
  portier (sessionAccordee) avant d'écrire ; une seule porte de la fenêtre : seul ouvrirFeuille() crée la fenêtre
  (.voile) et l'ajoute à la page, avec la même décision ;
- la décision et le code : sessionAccordee() et codeAffichable() ne font que demander au portier (calendrier/
  eleve-portier.js) ; codeAffichable() n'est appelé que par avecCodeVerifie() ; les deux écrans qui montrent un code
  (« Voici ton code » : ecranCodeVu ; « Mon compte » : compteCode) ne sont appelés que depuis avecCodeVerifie() ;
  session.code ne sert ailleurs qu'à comparer ce que l'élève tape (note, relierOui) ;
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
    for nom in ("afficher", "ouvrirFeuille", "sessionAccordee", "codeAffichable", "avecCodeVerifie", "ecranCodeVu", "compteCode", "renoncer"):
        verifier(len(fn.get(nom, [])) == 1, f"une seule fonction {nom}()")

    def corps(nom):
        a, b = fn[nom][0]
        return nu[a:b], js[a:b]

    # une seule porte de la page
    ecritures = [m.start() for m in re.finditer(r"\bracine\s*\.\s*(innerHTML|outerHTML|textContent|insertAdjacentHTML|appendChild|append|replaceChildren)\b", nu)]
    verifier(len(ecritures) == 1 and dans(ecritures[0], fn["afficher"]), f"seul afficher() écrit dans #app ({len(ecritures)} écriture(s))")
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
    for nom in ("ecranCodeVu", "compteCode"):
        ap = appels(nom)
        ok = ap and all(re.search(r"avecCodeVerifie\(function \(code\) \{ $", js[max(0, p - 60):p]) for p in ap)
        verifier(ok, f"{nom}() n'est appelé que par la fonction passée à avecCodeVerifie(), avec le code qu'elle reçoit ({len(ap)} appel(s))")
    lectures = [m.start() for m in re.finditer(r"\bsession\.code\b", nu)]
    ou = [englobantes(p, fn)[-1:] for p in lectures]
    verifier(all(e and e[0] in ("note", "relierOui") for e in ou), f"session.code ne sert qu'à comparer ce que l'élève tape (note, relierOui) : {ou}")
    codes = [m.start() for m in re.finditer(r"grand-code", js)]
    verifier(codes and all(dans(p, fn["ecranCodeVu"]) or dans(p, fn["compteCode"]) for p in codes), "le grand code n'est dessiné que par ecranCodeVu() et compteCode()")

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
