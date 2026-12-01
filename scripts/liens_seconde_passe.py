#!/usr/bin/env python3
"""Seconde passe du contrôle des liens (lychee), pour écarter les pannes passagères.

Certains sites échouent de temps en temps, puis répondent à la relance. Constat du 07/11 :
education.gouv.fr a laissé sans réponse une machine de GitHub pendant huit minutes, alors
qu'il répondait au même instant à une autre. La seconde passe se fait donc dans un autre job,
c'est-à-dire sur une autre machine, une à deux minutes plus tard. Un lien n'est déclaré mort
que s'il échoue aux deux passes.

Ce qui échoue, ce qui avertit (T191, 1/12/2026) : un lien n'est déclaré **mort**, et ne fait échouer le
workflow, que s'il répond 404 ou 410 aux deux passes. Un lien qui échoue aux deux passes pour une autre raison
(erreur 5xx, délai dépassé, réseau, certificat) est une panne : un avertissement dans le résumé, sans échec.

Sur une branche de travail, seuls les liens ajoutés ou modifiés par la branche (par rapport à main) sont vérifiés
(sous-commande « ajoutes ») : un échec y dit que la branche a écrit un lien qui ne marche pas. Un lien vers le site
lui-même (https://babash.github.io/Babash-NSI-SNT/…) n'est pas encore en ligne avant la publication : il est
vérifié dans les fichiers de la branche, et un fichier absent fait échouer le job.

Usage (dans .github/workflows/verifier.yml) :
  python3 scripts/liens_seconde_passe.py ajoutes BASE lychee/a-verifier.txt lychee/origines.json
      job « Liens des ressources », sur une branche : les liens ajoutés ou modifiés depuis BASE (main) dans les
      fichiers contrôlés, un par ligne, et leur origine (fichier, ligne) ; « nombre=<n> » dans $GITHUB_OUTPUT.
      Code de retour 1 si un lien vers le site désigne un fichier absent de la branche.
  python3 scripts/liens_seconde_passe.py relever lychee/premiere.json lychee/releve.json [lychee/origines.json]
      job « Liens des ressources » : relève les liens en échec à la première passe, avec leur
      fichier et leur ligne. Dans GitHub Actions, écrit dans $GITHUB_OUTPUT « nombre=<n> » et
      « releve=<le relevé en JSON> », pour le job suivant, et écrit le résumé du contrôle.
  python3 scripts/liens_seconde_passe.py liste lychee/releve.json lychee/a-revoir.txt
      job « Liens en échec, seconde passe » : écrit les liens à revérifier, un par ligne.
  python3 scripts/liens_seconde_passe.py bilan lychee/releve.json lychee/seconde.json
      même job : bilan en français (fichier et ligne de chaque lien) dans le résumé ; code de retour 1
      seulement si au moins un lien répond 404 ou 410 aux deux passes.

Les rapports de lychee sont en JSON (--format json) : error_map et timeout_map, rangés par
fichier source, avec pour chaque lien url, status et span (ligne).
"""
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

CARTES = ("error_map", "timeout_map", "fail_map")  # fail_map : nom utilisé par les anciennes versions
NOM_SECONDE = "Liens en échec, seconde passe"
# Les fichiers dont les liens sont contrôlés (les mêmes que la première passe du workflow)
FICHIERS = ["reglages.js", "snt/ressources.js", "nsi-premiere/ressources.js", "nsi-terminale/ressources.js",
            "pp/ressources.js", "autres/ressources.js", "donnees/ressources/*.json"]
SITE = "https://babash.github.io/Babash-NSI-SNT/"
URL = re.compile(r"https?://[^\s\"'<>\\`]+")
MORT = re.compile(r"(?<![0-9])(404|410)(?![0-9])")


def code_mort(texte):
    """Le texte d'erreur de lychee dit-il 404 ou 410 (« Rejected status code: 404 Not Found ») ?"""
    return bool(MORT.search(str(texte or "").split("(error sending request")[0]))



def lire(chemin, quoi="Rapport de lychee"):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        print(f"::error::{quoi} illisible ({chemin}) : {e}")
        sys.exit(1)


def echecs(rapport):
    """{lien: [(source, ligne, erreur)]} pour tous les liens en échec ou hors délai."""
    trouves = {}
    for carte in CARTES:
        for source, liste in (rapport.get(carte) or {}).items():
            for e in liste or []:
                url = e.get("url") if isinstance(e, dict) else None
                if not url:
                    continue
                statut = e.get("status")
                if isinstance(statut, dict):
                    texte = statut.get("text") or ""
                    if statut.get("details"):
                        texte += f" ({statut['details']})"
                else:
                    texte = str(statut or "erreur")
                ligne = (e.get("span") or {}).get("line") if isinstance(e.get("span"), dict) else None
                trouves.setdefault(url, []).append((source, ligne, texte.strip() or "erreur"))
    return trouves


def nombre_annonce(rapport):
    return sum(int(rapport.get(k) or 0) for k in ("errors", "timeouts"))


def verifier_coherence(rapport, trouves, chemin):
    """Si lychee annonce des erreurs qu'on ne sait pas relever, on échoue plutôt que de les taire."""
    if nombre_annonce(rapport) and not trouves:
        print(f"::error::{chemin} annonce {nombre_annonce(rapport)} lien(s) en échec, mais leur liste est "
              "introuvable (format de lychee inattendu) : le contrôle ne peut pas conclure.")
        sys.exit(1)


def source_lisible(source):
    racine = os.environ.get("GITHUB_WORKSPACE", os.getcwd()).rstrip("/") + "/"
    s = str(source)
    if s.startswith("file://"):
        s = s[len("file://"):]
    return s[len(racine):] if s.startswith(racine) else s


def ou(source, ligne, url):
    s = source_lisible(source)
    if ligne is None and os.path.isfile(s):
        with open(s, encoding="utf-8", errors="replace") as f:
            for n, texte in enumerate(f, 1):
                if url in texte:
                    ligne = n
                    break
    return s, ligne


def place(s, ligne):
    return f"{s}, ligne {ligne}" if ligne else s


def echapper(t):
    return str(t).replace("|", "\\|")


def ecrire_resume(texte):
    print(texte)
    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            f.write(texte)


def lignes_ajoutees(base, racine="."):
    """[(fichier, ligne, texte)] des lignes ajoutées ou modifiées depuis la base commune avec BASE."""
    r = subprocess.run(["git", "-C", racine, "diff", "--unified=0", "--no-color", "--no-ext-diff", f"{base}...HEAD", "--"]
                       + FICHIERS, capture_output=True, text=True)
    if r.returncode:
        print(f"::error::Comparaison avec {base} impossible : {r.stderr.strip()}")
        sys.exit(1)
    out, fichier, n = [], None, 0
    for l in r.stdout.splitlines():
        if l.startswith("+++ "):
            fichier = l[6:] if l.startswith("+++ b/") else None
        elif l.startswith("@@"):
            m = re.search(r"\+(\d+)", l)
            n = int(m.group(1)) if m else 0
        elif l.startswith("+") and fichier:
            out.append((fichier, n, l[1:]))
            n += 1
    return out


def fichier_du_site(url, racine="."):
    """Le fichier de la branche qui sera servi à cette adresse du site, ou None s'il n'existe pas."""
    chemin = unquote(urlsplit(url).path)[len(urlsplit(SITE).path):]
    for c in (chemin, os.path.join(chemin, "index.html")):
        p = os.path.join(racine, c)
        if c and os.path.isfile(p):
            return c
    return "." if not chemin else None


def ajoutes(base, sortie, origines_json, racine="."):
    origines = {}
    for fichier, ligne, texte in lignes_ajoutees(base, racine):
        for url in URL.findall(texte):
            url = url.rstrip(".,;:!?)]}")
            origines.setdefault(url, [])
            if [fichier, ligne] not in origines[url]:
                origines[url].append([fichier, ligne])
    du_site = {u: o for u, o in origines.items() if u.startswith(SITE)}
    externes = {u: o for u, o in origines.items() if not u.startswith(SITE)}
    absents = sorted(u for u in du_site if fichier_du_site(urlsplit(u)._replace(query="", fragment="").geturl(), racine) is None)
    os.makedirs(os.path.dirname(sortie) or ".", exist_ok=True)
    with open(sortie, "w", encoding="utf-8") as f:
        f.write("".join(u + "\n" for u in sorted(externes)))
    with open(origines_json, "w", encoding="utf-8") as f:
        json.dump(origines, f, ensure_ascii=False, indent=1)
    sorties = os.environ.get("GITHUB_OUTPUT")
    if sorties:
        with open(sorties, "a", encoding="utf-8") as f:
            f.write(f"nombre={len(externes)}\n")
    lignes = ["## Liens ajoutés ou modifiés par la branche", "",
              f"Comparaison avec main : {len(origines)} lien(s) dans des lignes ajoutées ou modifiées "
              f"({len(externes)} vers d'autres sites, vérifiés en ligne ; {len(du_site)} vers ce site, vérifiés dans "
              "les fichiers de la branche). Tous les liens sont vérifiés sur main, après chaque publication, et chaque lundi.", ""]
    for u in absents:
        for fichier, ligne in du_site[u]:
            print(f"::error file={fichier},line={ligne}::Lien vers le site sans fichier dans la branche : {u}")
        lignes.append(f"- **Fichier absent de la branche** : {u} ({' ; '.join(place(f, l) for f, l in du_site[u])})")
    if not externes:
        lignes.append("Aucun lien vers un autre site n'est ajouté ou modifié : rien à vérifier en ligne.")
    ecrire_resume("\n".join(lignes) + "\n\n")
    return 1 if absents else 0


def relever(premiere, sortie, origines_json=None):
    rapport = lire(premiere)
    trouves = echecs(rapport)
    verifier_coherence(rapport, trouves, premiere)
    origines = lire(origines_json, "Origines des liens") if origines_json and os.path.exists(origines_json) else {}

    def places(url):
        # Sur une branche, la source lue par lychee est la liste des liens ajoutés : on rend leur vraie place
        if url in origines:
            return [[f, l, trouves[url][0][2]] for f, l in origines[url]]
        return [[*ou(src, ligne, url), err] for src, ligne, err in trouves[url]]
    releve = {
        "total": rapport.get("total"),
        "exclus": rapport.get("excludes", 0),
        "echecs": {url: places(url) for url in sorted(trouves)},
    }
    os.makedirs(os.path.dirname(sortie) or ".", exist_ok=True)
    with open(sortie, "w", encoding="utf-8") as f:
        json.dump(releve, f, ensure_ascii=False, indent=1)
    sorties = os.environ.get("GITHUB_OUTPUT")
    if sorties:
        with open(sorties, "a", encoding="utf-8") as f:
            f.write(f"nombre={len(trouves)}\n")
            f.write("releve=" + json.dumps(releve, ensure_ascii=False, separators=(",", ":")) + "\n")

    lignes = ["## Liens des ressources : première passe", ""]
    if not trouves:
        lignes.append(f"Tous les liens répondent : {releve['total']} liens vérifiés ({releve['exclus']} exclus).")
    else:
        lignes += [f"{len(trouves)} lien(s) en échec sur {releve['total']}. Ils sont revérifiés par le job "
                   f"« {NOM_SECONDE} », sur une autre machine, un peu plus tard : c'est lui qui conclut.", "",
                   "| Lien | Erreur | Où |", "|---|---|---|"]
        for url, places in releve["echecs"].items():
            lignes.append(f"| {echapper(url)} | {echapper(places[0][2])} | "
                          f"{echapper(' ; '.join(place(s, l) for s, l, _ in places))} |")
    ecrire_resume("\n".join(lignes) + "\n\n")
    return 0


def liste(releve_json, sortie):
    releve = lire(releve_json, "Relevé de la première passe")
    urls = sorted((releve.get("echecs") or {}))
    if not urls:
        print("::error::Le relevé de la première passe ne contient aucun lien : rien à revérifier.")
        return 1
    os.makedirs(os.path.dirname(sortie) or ".", exist_ok=True)
    with open(sortie, "w", encoding="utf-8") as f:
        f.write("".join(u + "\n" for u in urls))
    print(f"{len(urls)} lien(s) à revérifier :")
    for u in urls:
        print(f"  {u}")
    return 0


def bilan(releve_json, seconde):
    releve = lire(releve_json, "Relevé de la première passe")
    e1 = releve.get("echecs") or {}
    r2 = lire(seconde) if seconde and os.path.exists(seconde) else None
    if r2 is None:
        print("::warning::Pas de rapport de seconde passe : les liens en échec sont comptés comme morts.")
        e2 = {u: [(p[0], p[1], p[2]) for p in places] for u, places in e1.items()}
    else:
        e2 = echecs(r2)
        verifier_coherence(r2, e2, seconde)
        if int(r2.get("total") or 0) < len(e1):
            # Des liens n'ont pas été revérifiés : on ne les déclare pas sains
            print("::warning::La seconde passe a vérifié moins de liens qu'attendu : par prudence, "
                  "tous les liens de la première passe restent en échec.")
            e2 = {**{u: [(p[0], p[1], p[2]) for p in places] for u, places in e1.items()}, **e2}
    # Mort : 404 ou 410 aux deux passes. Toute autre erreur aux deux passes est une panne, signalée sans échec.
    morts = sorted(u for u in e1 if u in e2 and code_mort(e1[u][0][2]) and code_mort(e2[u][0][2]))
    pannes = sorted(u for u in e1 if u in e2 and u not in morts)
    passagers = sorted(u for u in e1 if u not in e2)
    lignes = [
        "## Liens des ressources : seconde passe", "",
        "| | Nombre |", "|---|---|",
        f"| Liens vérifiés à la première passe | {releve.get('total', '?')} |",
        f"| En échec à la première passe | {len(e1)} |",
        f"| Revenus à la seconde passe (panne passagère) | {len(passagers)} |",
        f"| En panne aux deux passes (5xx, délai, réseau : avertissement) | {len(pannes)} |",
        f"| **Morts** (404 ou 410 aux deux passes) | **{len(morts)}** |", "",
    ]
    if morts:
        lignes += ["### Liens morts", "", "| Lien | Erreur | Où |", "|---|---|---|"]
        for url in morts:
            erreur = e2[url][0][2]
            places = []
            for s, l, _ in e1[url]:
                places.append(place(s, l))
                print(f"::error file={s}{',line=' + str(l) if l else ''}::Lien mort : {url} ({erreur})")
            lignes.append(f"| {echapper(url)} | {echapper(erreur)} | {echapper(' ; '.join(places))} |")
        lignes.append("")
    if pannes:
        lignes += ["### En panne aux deux passes (avertissement, sans échec)", "",
                   "Le site ne répond pas correctement, mais rien ne dit que la page a disparu : à revoir s'il dure.", "",
                   "| Lien | Erreur | Où |", "|---|---|---|"]
        for url in pannes:
            erreur = e2[url][0][2]
            places = [place(s, l) for s, l, _ in e1[url]]
            print(f"::warning::Lien en panne aux deux passes : {url} ({erreur})")
            lignes.append(f"| {echapper(url)} | {echapper(erreur)} | {echapper(' ; '.join(places))} |")
        lignes.append("")
    if passagers:
        lignes += ["### Pannes passagères (rien à faire)", ""]
        for url in passagers:
            s, l, err = e1[url][0]
            lignes.append(f"- {url} : {err} à la première passe ({place(s, l)}), puis réponse correcte à la seconde.")
        lignes.append("")
    ecrire_resume("\n".join(lignes) + "\n")
    return 1 if morts else 0


def main():
    if len(sys.argv) >= 5 and sys.argv[1] == "ajoutes":
        return ajoutes(sys.argv[2], sys.argv[3], sys.argv[4])
    if len(sys.argv) >= 4 and sys.argv[1] == "relever":
        return relever(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    if len(sys.argv) >= 4 and sys.argv[1] == "liste":
        return liste(sys.argv[2], sys.argv[3])
    if len(sys.argv) >= 3 and sys.argv[1] == "bilan":
        return bilan(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
