#!/usr/bin/env python3
"""Les nombres de l'histogramme des annales (T189), tirés des données seules.

Lit donnees/annales/annales-bac-nsi.json (les sujets et leurs exercices) et donnees/annales/notions-par-exercice.json
(le classement des exercices dans les chapitres) et compte, pour chaque année :
  - les sujets et les exercices, en tout et par région ;
  - les exercices de chaque chapitre (un exercice classé dans plusieurs chapitres compte une fois dans chacun) ;
  - les exercices « à classer » (aucun chapitre).

La région d'un sujet est son centre d'examen sans la précision entre parenthèses (« Métropole (remplacement) » →
« Métropole », « Centres étrangers (groupe 1) » → « Centres étrangers ») ; les sujets zéro forment « Sujets zéro ».
Même règle que region() dans assets/annales-histogramme.js : les garder identiques (scripts/tests/test_annales_histogramme.js
compare les deux).

Usage (à la racine du dépôt) :
  python3 scripts/annales_histogramme.py            le résumé lisible (années, régions, trous)
  python3 scripts/annales_histogramme.py --json     tous les nombres, en JSON (pour les tests)
Python 3 standard. Code de retour : 0, ou 1 si un fichier manque ou est illisible.
"""
import argparse
import json
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A_CLASSER = "a-classer"
SUJETS_ZERO = "Sujets zéro"


def region(centre):
    """La région d'un centre d'examen : sans sa précision entre parenthèses ; les sujets zéro à part."""
    c = str(centre or "?").strip()
    if re.match(r"^sujet\s*0", c, re.I):
        return SUJETS_ZERO
    return re.sub(r"\s*\([^)]*\)\s*$", "", c) or "?"


def lire(racine, *chemin):
    with open(os.path.join(racine, "donnees", *chemin), encoding="utf-8") as f:
        return json.load(f)


def compter(racine=RACINE):
    annales = lire(racine, "annales", "annales-bac-nsi.json")
    classes = lire(racine, "annales", "notions-par-exercice.json")
    chapitres = [c["id"] for c in classes.get("chapitres", [])]
    par_ex = classes.get("exercices", {})
    sujets = annales["epreuve_ecrite"]["sujets"]
    annees = sorted({s["annee"] for s in sujets})
    regions = sorted({region(s.get("centre")) for s in sujets}, key=lambda r: (r == SUJETS_ZERO, r.lower()))
    t = {
        "annees": annees,
        "regions": regions,
        "chapitres": chapitres + [A_CLASSER],
        "sujets": {str(a): 0 for a in annees},
        "exercices": {str(a): 0 for a in annees},
        "sujets_par_region": {r: {str(a): 0 for a in annees} for r in regions},
        "exercices_par_region": {r: {str(a): 0 for a in annees} for r in regions},
        "par_chapitre": {c: {str(a): 0 for a in annees} for c in chapitres + [A_CLASSER]},
        "par_chapitre_region": {c: {r: {str(a): 0 for a in annees} for r in regions} for c in chapitres + [A_CLASSER]},
        "exercices_par_sujet": {},
        "centres": {},
    }
    for s in sujets:
        a, r = str(s["annee"]), region(s.get("centre"))
        t["sujets"][a] += 1
        t["sujets_par_region"][r][a] += 1
        t["centres"].setdefault(r, set()).add(s.get("centre"))
        n = len(s.get("exercices", []))
        t["exercices_par_sujet"].setdefault(a, set()).add(n)
        for x in s.get("exercices", []):
            t["exercices"][a] += 1
            t["exercices_par_region"][r][a] += 1
            c = par_ex.get(f"{s['id']}#{x['n']}") or {}
            chaps = [k.get("chapitre") for k in c.get("chapitres", []) if k.get("chapitre") in chapitres] or [A_CLASSER]
            for k in dict.fromkeys(chaps):
                t["par_chapitre"][k][a] += 1
                t["par_chapitre_region"][k][r][a] += 1
    t["centres"] = {r: sorted(v) for r, v in t["centres"].items()}
    t["exercices_par_sujet"] = {a: sorted(v) for a, v in t["exercices_par_sujet"].items()}
    t["source"] = {"annales": annales.get("verifie_le") or annales.get("version"), "classement": classes.get("version")}
    return t


def resume(t):
    lignes = [f"Années : {t['annees'][0]} à {t['annees'][-1]}",
              "Sujets par année : " + ", ".join(f"{a} : {n}" for a, n in t["sujets"].items()),
              "Exercices par année : " + ", ".join(f"{a} : {n}" for a, n in t["exercices"].items()),
              "Exercices par sujet : " + ", ".join(f"{a} : {'/'.join(map(str, v))}" for a, v in t["exercices_par_sujet"].items()),
              f"Total : {sum(t['sujets'].values())} sujets, {sum(t['exercices'].values())} exercices, "
              f"{sum(t['par_chapitre'][A_CLASSER].values())} à classer",
              f"Régions ({len(t['regions'])}) :"]
    for r in t["regions"]:
        sans = [a for a, n in t["sujets_par_region"][r].items() if not n]
        lignes.append(f"  {r} ({', '.join(t['centres'][r])}) : "
                      + ", ".join(f"{a} {n}" for a, n in t["sujets_par_region"][r].items() if n) + " sujet(s)"
                      + (f" ; aucun sujet en {', '.join(sans)}" if sans else ""))
    return "\n".join(lignes)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--json", action="store_true", help="tous les nombres, en JSON")
    p.add_argument("--racine", default=RACINE, help="une autre copie du dépôt")
    a = p.parse_args()
    try:
        t = compter(a.racine)
    except (OSError, ValueError, KeyError) as e:
        print(f"lecture impossible : {e}", file=sys.stderr)
        return 1
    print(json.dumps(t, ensure_ascii=False, indent=1) if a.json else resume(t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
