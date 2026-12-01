#!/usr/bin/env python3
"""Tests de scripts/liens_seconde_passe.py (T191) : les liens ajoutés par une branche, et le bilan des deux passes.

- « ajoutes » : sur un petit dépôt Git fabriqué (main, puis une branche), seuls les liens des lignes ajoutées ou
  modifiées sont retenus, avec leur fichier et leur ligne ; un lien vers le site est cherché dans les fichiers de la
  branche, et un fichier absent fait échouer ;
- « bilan » : seul un 404 ou un 410 aux deux passes fait échouer ; un 503, un délai dépassé ou une erreur réseau aux
  deux passes donne un avertissement, sans échec ; un lien revenu à la seconde passe n'est qu'une panne passagère.

Usage (depuis la racine du dépôt) :  python3 -I -B scripts/tests/test_liens_seconde_passe.py
Python 3 et git, sans dépendance. Code de retour : 0 si tous les cas passent, 1 sinon.
"""
import json
import os
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(ICI), "liens_seconde_passe.py")
n = echecs = 0


def cas(titre, ok, detail=""):
    global n, echecs
    n += 1
    if ok:
        print("  ok     " + titre)
    else:
        echecs += 1
        print("  ÉCHEC  " + titre + ("\n         " + str(detail) if detail else ""))


def lancer(args, dossier):
    env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_OUTPUT", "GITHUB_STEP_SUMMARY")}
    env["GITHUB_OUTPUT"] = os.path.join(dossier, "sorties.txt")
    return subprocess.run([sys.executable, "-I", "-B", SCRIPT] + args, cwd=dossier, capture_output=True, text=True, env=env)


def git(d, *a):
    subprocess.run(["git", "-C", d] + list(a), check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "Essai", "GIT_AUTHOR_EMAIL": "essai@example.invalid",
                        "GIT_COMMITTER_NAME": "Essai", "GIT_COMMITTER_EMAIL": "essai@example.invalid"})


def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(texte)


def lychee(entrees, total=None):
    """Un rapport de lychee (format JSON) : {url: texte d'erreur}."""
    return {"total": len(entrees) if total is None else total, "errors": len(entrees), "timeouts": 0,
            "error_map": {"lychee/a-revoir.txt": [{"url": u, "status": {"text": t}} for u, t in entrees.items()]}}


with tempfile.TemporaryDirectory() as d:
    print("Liens ajoutés par une branche")
    git(d, "init", "-q", "-b", "main")
    fiche = os.path.join(d, "donnees", "ressources", "a.json")
    ecrire(fiche, '{\n  "url": "https://ancien.example/page",\n  "fin": 1\n}\n')
    ecrire(os.path.join(d, "snt", "fichiers", "td", "index.html"), "<p>TD</p>\n")
    ecrire(os.path.join(d, "notes.md"), "https://hors-controle.example/\n")
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "main")
    git(d, "checkout", "-q", "-b", "travail")
    ecrire(fiche, '{\n  "url": "https://ancien.example/page",\n  "autre": "https://nouveau.example/x.",\n'
                  '  "site": "https://babash.github.io/Babash-NSI-SNT/snt/fichiers/td/",\n  "fin": 1\n}\n')
    ecrire(os.path.join(d, "notes.md"), "https://hors-controle.example/\nhttps://autre-hors-controle.example/\n")
    git(d, "commit", "-q", "-am", "branche")
    r = lancer(["ajoutes", "main", "lychee/a-verifier.txt", "lychee/origines.json"], d)
    cas("un lien du site présent dans la branche : succès", r.returncode == 0, r.stdout + r.stderr)
    liste = open(os.path.join(d, "lychee", "a-verifier.txt"), encoding="utf-8").read().split()
    cas("seul le lien externe ajouté est à vérifier (ponctuation finale ôtée)", liste == ["https://nouveau.example/x"], liste)
    orig = json.load(open(os.path.join(d, "lychee", "origines.json"), encoding="utf-8"))
    cas("son origine : le fichier et la ligne", orig.get("https://nouveau.example/x") == [["donnees/ressources/a.json", 3]], orig)
    cas("un fichier hors du contrôle n'est pas lu", not any("hors-controle" in u for u in orig))
    cas("« nombre » pour le workflow", open(os.path.join(d, "sorties.txt"), encoding="utf-8").read().splitlines()[-1] == "nombre=1")

    ecrire(fiche, '{\n  "url": "https://ancien.example/page",\n  "site": "https://babash.github.io/Babash-NSI-SNT/pp/absent.pdf",\n  "fin": 1\n}\n')
    git(d, "commit", "-q", "-am", "lien vers un fichier absent")
    r = lancer(["ajoutes", "main", "lychee/a-verifier.txt", "lychee/origines.json"], d)
    cas("un lien du site sans fichier dans la branche : échec", r.returncode == 1 and "absent.pdf" in r.stdout, r.stdout)
    cas("aucun lien externe ajouté : nombre=0", "nombre=0" in open(os.path.join(d, "sorties.txt"), encoding="utf-8").read().splitlines()[-1])

    print("Bilan des deux passes")
    os.makedirs(os.path.join(d, "lychee"), exist_ok=True)

    def bilan(premiere, seconde):
        json.dump(lychee(premiere), open(os.path.join(d, "p.json"), "w"))
        r1 = lancer(["relever", "p.json", "releve.json"], d)
        json.dump(lychee(seconde, total=len(premiere)), open(os.path.join(d, "s.json"), "w"))
        return r1, lancer(["bilan", "releve.json", "s.json"], d)

    _, r = bilan({"https://a.example/": "Rejected status code: 404 Not Found"},
                 {"https://a.example/": "Rejected status code: 404 Not Found"})
    cas("404 aux deux passes : lien mort, échec", r.returncode == 1 and "Lien mort" in r.stdout, r.stdout)
    _, r = bilan({"https://a.example/": "Rejected status code: 410 Gone"}, {"https://a.example/": "Rejected status code: 410 Gone"})
    cas("410 aux deux passes : échec", r.returncode == 1)
    _, r = bilan({"https://www.france-ioi.org/algo/chapters.php": "Rejected status code: 503 Service Unavailable"},
                 {"https://www.france-ioi.org/algo/chapters.php": "Rejected status code: 503 Service Unavailable"})
    cas("503 aux deux passes : avertissement, sans échec", r.returncode == 0 and "::warning::" in r.stdout and "Lien mort" not in r.stdout, r.stdout)
    _, r = bilan({"https://b.example/": "Timeout"}, {"https://b.example/": "Network error: Connection failed"})
    cas("délai puis erreur réseau : avertissement, sans échec", r.returncode == 0 and "::warning::" in r.stdout)
    _, r = bilan({"https://c.example/": "Rejected status code: 404 Not Found"}, {"https://c.example/": "Rejected status code: 503 Service Unavailable"})
    cas("404 puis 503 : pas confirmé, avertissement", r.returncode == 0)
    _, r = bilan({"https://d.example/": "Rejected status code: 404 Not Found"}, {})
    cas("revenu à la seconde passe : panne passagère, succès", r.returncode == 0 and "passagère" in r.stdout)
    _, r = bilan({"https://e.example/x404y": "Rejected status code: 503 Service Unavailable"},
                 {"https://e.example/x404y": "Rejected status code: 503 Service Unavailable"})
    cas("« 404 » dans l'adresse n'est pas un 404", r.returncode == 0)

print(f"\n{n} cas, {echecs} échec(s)")
sys.exit(1 if echecs else 0)
