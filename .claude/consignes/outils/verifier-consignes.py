#!/usr/bin/env python3
"""Contrôle des consignes à deux niveaux (résumés et détail).

Lancement, depuis la racine du dépôt :  python3 -I .claude/consignes/outils/verifier-consignes.py

Vérifie que :
  1. chaque numéro (C1 à C24, R1 à R29, N1 à N17, QCM-1 à QCM-11) est défini dans le détail
     (.claude/consignes/detail/) et cité par au moins un résumé (.claude/consignes/*.md) ;
  2. chaque ligne de la table de correspondance pointe vers un fichier et un titre qui existent ;
  3. chaque résumé a sa note d'intention et sa ligne « Quand lire le détail », et renvoie à un détail qui existe ;
  4. les fiches de rôle et CLAUDE.md ne citent que des fichiers de consignes qui existent.
Affiche aussi le nombre de mots de chaque fichier et les trois mesures de lecture (--mesure).
Code de sortie : 0 si tout est bon, 1 sinon.
"""
import pathlib
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parents[3]
CONS = RACINE / ".claude" / "consignes"
DETAIL = CONS / "detail"
AGENTS = RACINE / ".claude" / "agents"
PAS_DES_RESUMES = {"correspondance.md"}
MOTS_MAX_RESUME = 800
MOTS_MAX_SOCLE = 1800

NUMEROS = ([f"C{i}" for i in range(1, 25)] + [f"R{i}" for i in range(1, 30)]
           + [f"N{i}" for i in range(1, 18)] + [f"QCM-{i}" for i in range(1, 12)])


def lire(chemin):
    return chemin.read_text(encoding="utf-8")


def mots(texte):
    return len(texte.split())


def titres(texte):
    return {re.sub(r"^#+\s*", "", l).strip() for l in texte.split("\n") if l.startswith("#")}


def contient(texte, numero):
    return re.search(r"(?<![\w-])" + re.escape(numero) + r"(?![\w-])", texte) is not None


def defini(texte, numero):
    """Un numéro est défini par une ligne de tableau « | C14 | » ou une puce « - **R10.** »."""
    return (re.search(r"^\| " + re.escape(numero) + r" \|", texte, re.M) is not None
            or re.search(r"^- \*\*" + re.escape(numero) + r"\.\*\*", texte, re.M) is not None)


def main():
    erreurs = []
    resumes = {p.name: lire(p) for p in sorted(CONS.glob("*.md")) if p.name not in PAS_DES_RESUMES}
    details = {p.name: lire(p) for p in sorted(DETAIL.glob("*.md"))}
    socle = lire(RACINE / "CLAUDE.md")

    # 1. les numéros
    for n in NUMEROS:
        ou = [f for f, t in details.items() if defini(t, n)]
        if not ou:
            erreurs.append(f"{n} : défini dans aucun fichier du détail")
        elif len(ou) > 1:
            erreurs.append(f"{n} : défini dans plusieurs fichiers du détail ({', '.join(ou)})")
        if not any(contient(t, n) for t in resumes.values()):
            erreurs.append(f"{n} : cité par aucun résumé")

    # 2. la table de correspondance
    table = lire(CONS / "correspondance.md")
    lignes = [l for l in table.split("\n") if l.startswith("| ") and not l.startswith("|---")]
    renvois = 0
    for l in lignes:
        if "AUCUN RÉSUMÉ" in l:
            erreurs.append("correspondance : " + l[:70])
        for chemin, titre in re.findall(r"`([^`]+\.md)` « (.+?) »(?= ;| \||$)", l):
            renvois += 1
            cible = RACINE / chemin
            if not cible.is_file():
                erreurs.append(f"correspondance : fichier absent, {chemin}")
            elif titre not in titres(lire(cible)):
                erreurs.append(f"correspondance : titre absent de {chemin} : « {titre} »")
    for l in lignes:
        if (l.startswith("| §") and ", l. " in l) or l.startswith("| «") or l.startswith("| `.claude/agents"):
            if len(re.findall(r"`[^`]+\.md` « ", l)) < 2:
                erreurs.append("correspondance : ligne sans résumé ou sans détail : " + l[:70])

    # 3. la forme des résumés
    for f, t in resumes.items():
        if "## Ce que l'enseignant cherche" not in t:
            erreurs.append(f"{f} : pas de note d'intention (« Ce que l'enseignant cherche »)")
        if "## Quand lire le détail" not in t:
            erreurs.append(f"{f} : pas de ligne « Quand lire le détail »")
        if f not in details:
            erreurs.append(f"{f} : pas de détail du même nom")
        if mots(t) > MOTS_MAX_RESUME:
            erreurs.append(f"{f} : {mots(t)} mots, plus de {MOTS_MAX_RESUME}")
    if mots(socle) > MOTS_MAX_SOCLE:
        erreurs.append(f"CLAUDE.md : {mots(socle)} mots, plus de {MOTS_MAX_SOCLE}")

    # 4. les fichiers cités
    sources = {"CLAUDE.md": socle}
    sources.update({"agents/" + p.name: lire(p) for p in sorted(AGENTS.glob("*.md"))})
    sources.update({"consignes/" + f: t for f, t in resumes.items()})
    connus = set(resumes) | {"detail/" + f for f in details} | {"correspondance.md"}
    for nom, t in sources.items():
        for cite in re.findall(r"`(?:\.claude/consignes/|\.\./)?((?:detail/)?[a-z-]+\.md)`", t):
            if cite in connus or cite == "detail/<domaine>.md":
                continue
            if cite.startswith("detail/") or cite in {"td.md", "quizz.md", "fiches.md", "bases.md", "design.md", "site.md"}:
                erreurs.append(f"{nom} : cite `{cite}`, qui n'existe pas dans les consignes")

    print(f"Numéros contrôlés : {len(NUMEROS)} ; renvois de la table : {renvois} ; résumés : {len(resumes)} ; détails : {len(details)}")
    print("Mots : CLAUDE.md", mots(socle), "; résumés", ", ".join(f"{f[:-3]} {mots(t)}" for f, t in resumes.items()))
    if "--mesure" in sys.argv:
        fiche = lambda f: mots(lire(AGENTS / f))
        r = lambda *fs: sum(mots(resumes[f]) for f in fs)
        print("Lecture avant de commencer (cas courant) :")
        print("  Atelier de TD    :", mots(socle) + fiche("atelier.md") + r("exigence-de-qualite.md", "ecriture.md", "td.md"), "mots")
        print("  Atelier des quizz :", mots(socle) + fiche("quiz.md") + r("exigence-de-qualite.md", "ecriture.md", "quizz.md"), "mots")
        print("  Gardien (un TD)  :", mots(socle) + fiche("gardien.md") + r("publication.md", "exigence-de-qualite.md", "ecriture.md", "td.md"), "mots")
    if erreurs:
        print(f"\n{len(erreurs)} erreur(s) :")
        for e in erreurs:
            print("  -", e)
        return 1
    print("Tout est bon.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
