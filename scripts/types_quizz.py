#!/usr/bin/env python3
"""Les types « Quizz », « QCM Pronote » et « Escape game » sur les fiches (T307, demandes de l'enseignant des 7/12 et 8/12/2026).

Le référentiel a reçu les trois types (donnees/referentiels/valeurs.json) ; les fiches sont mises à jour ensuite par
le Bibliothécaire. Ce script dit, fiche par fiche, l'état d'arrivée attendu, et le vérifie :
  - les QCM Pronote (`qcm-nsi1-…`, `qcm-nsit-…`, `qcm-snt-…`) : « QCM Pronote » seul ;
  - les cours-quizz d'introduction de QuizzNSI (`quizznsi-…`, sauf `quizznsi-revision-…`) : « Cours » et « Quizz » ;
  - les quizz de révision de QuizzNSI (`quizznsi-revision-…`) : « Quizz » seul ;
  - l'escape game du binaire (`escape-margouillat-a-parle`) : « Escape game », en premier ;
  - partout : une fiche qui porte le mot-clé « cours-quiz » porte le type « Quizz ».
Les autres fiches (`snt-escape-game-enigmes`, `bibliotheque-qcm-pronote`, `quiz-piles-files-lyceum`…) sont au
jugement du Bibliothécaire : le script les liste, sans rien exiger.

Usage (depuis la racine du dépôt) :
  python3 -B scripts/types_quizz.py                  vérifier les fiches du dépôt (code 1 s'il reste un écart)
  python3 -B scripts/types_quizz.py --racine DIR     vérifier les fiches d'une autre copie
  python3 -B scripts/types_quizz.py --simuler DIR    écrire l'état d'arrivée dans les fiches de la copie DIR (pour les
                                                     tests : jamais sur le dépôt lui-même ; le JSON est réécrit sans
                                                     garder sa mise en forme)
"""
import argparse
import glob
import json
import os
import re
import sys

RACINE_DEFAUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QCM_PRONOTE = re.compile(r"^qcm-(nsi1|nsit|snt)-")
AU_JUGEMENT = ["snt-escape-game-enigmes", "bibliotheque-qcm-pronote", "quiz-piles-files-lyceum"]


def attendu(fid):
    """(types exacts attendus, ou None ; type exigé en premier, ou None) pour une fiche, d'après son identifiant."""
    if QCM_PRONOTE.match(fid):
        return ["qcm-pronote"], None
    if fid.startswith("quizznsi-revision-"):
        return ["quizz"], None
    if fid.startswith("quizznsi-"):
        return ["cours", "quizz"], None
    if fid == "escape-margouillat-a-parle":
        return None, "escape-game"
    return None, None


def cours_quiz(f):
    return any(isinstance(m, str) and m.strip().lower() == "cours-quiz" for m in f.get("mots_cles") or [])


def lire(racine):
    out = {}
    for p in sorted(glob.glob(os.path.join(racine, "donnees", "ressources", "*.json"))):
        with open(p, encoding="utf-8") as fh:
            out[p] = json.load(fh)
    return out


def verifier(racine):
    ecarts, vues = [], 0
    for p, f in lire(racine).items():
        fid, types = f.get("id", ""), list(f.get("types") or [])
        exacts, premier = attendu(fid)
        if exacts is not None or premier is not None:
            vues += 1
        if exacts is not None and sorted(types) != sorted(exacts):
            ecarts.append(f"{fid} : types {types}, attendu {exacts}")
        if premier is not None and (not types or types[0] != premier):
            ecarts.append(f"{fid} : types {types}, attendu « {premier} » en premier")
        if cours_quiz(f) and "quizz" not in types:
            ecarts.append(f"{fid} : mot-clé « cours-quiz » sans le type « quizz »")
    fiches = {f.get("id"): f for f in lire(racine).values()}
    print(f"{vues} fiches attendues vérifiées ; {len(ecarts)} écart(s).")
    for e in ecarts:
        print("  ÉCART  " + e)
    print("Au jugement du Bibliothécaire (pour information) :")
    for fid in AU_JUGEMENT:
        if fid in fiches:
            print(f"  {fid} : {fiches[fid].get('types')}")
    return 1 if ecarts else 0


def simuler(racine):
    if os.path.realpath(racine) == os.path.realpath(RACINE_DEFAUT):
        sys.exit("--simuler écrit dans les fiches : jamais sur le dépôt lui-même, seulement sur une copie de travail")
    n = 0
    for p, f in lire(racine).items():
        exacts, premier = attendu(f.get("id", ""))
        types = list(f.get("types") or [])
        if exacts is not None:
            types = list(exacts)
        elif premier is not None:
            types = [premier] + [t for t in types if t not in (premier, "jeu")]
        elif cours_quiz(f) and "quizz" not in types:
            types = types + ["quizz"]
        if types != f.get("types"):
            f["types"] = types
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(f, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
            n += 1
    print(f"{n} fiches mises dans l'état d'arrivée (copie {racine})")
    return 0


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--racine", default=RACINE_DEFAUT)
    a.add_argument("--simuler", metavar="DIR")
    args = a.parse_args()
    if args.simuler:
        return simuler(os.path.abspath(args.simuler))
    return verifier(os.path.abspath(args.racine))


if __name__ == "__main__":
    sys.exit(main())
