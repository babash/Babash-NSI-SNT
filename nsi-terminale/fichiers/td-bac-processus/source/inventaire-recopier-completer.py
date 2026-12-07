#!/usr/bin/env python3
"""Inventaire des consignes « recopier pour compléter » (critique C22 de l'enseignant, 7/12).

C22 : « Sur le papier, les "recopier et compléter" deviennent juste des "compléter", avec la place
nécessaire, sauf pour les CC de term. »

Le script cherche, dans les ressources du site (pages HTML de TD, TP, activités, DM, TD type bac ;
sources LaTeX des contrôles ; texte des PDF qui n'ont ni page HTML ni source LaTeX à côté), toutes les
consignes qui demandent de recopier, réécrire ou reproduire. Il écarte ce qui n'est pas une consigne
(coup de pouce, retour, correction, corrigé, commentaire de code, phrase de cours) et range le reste.

Usage (à la racine du dépôt) :
  python3 -I nsi-terminale/fichiers/td-bac-processus/source/inventaire-recopier-completer.py > inventaire.md
  … --numeros http://127.0.0.1:8000   (numéros de question affichés, lus dans la page par Playwright)

Écrit pour la tâche T270 (Atelier) ; à reprendre par le Gardien dans .github/gardien/ s'il en fait un contrôle.
"""
import os
import re
import subprocess
import sys

from bs4 import BeautifulSoup

RACINES = ["nsi-premiere/fichiers", "nsi-terminale/fichiers", "snt/fichiers", "pp/fichiers", "autres/fichiers"]
MOTIF = re.compile(r"\b(recopi\w*|r[ée]?[ée]cri[rst]\w*|reprodui\w*|redessin\w*)", re.I)
# « réécris la ligne corrigée » d'un « Trouve l'erreur » : une ligne, pas un code à recopier (cas c)
LIGNE_CORRIGEE = re.compile(r"r[ée]?[ée]cri\w*\W+(la|cette)\s+ligne", re.I)
HORS_CONSIGNE = {"td-aide", "td-retour", "td-correction", "td-memo", "td-encadre", "td-objectifs", "td-criteres"}


def type_ressource(chemin):
    c = chemin.replace("\\", "/")
    if "/cc-term-" in c:
        return "contrôle de terminale (exclu)"
    if "/cc-prem-" in c or "/controle" in c and "nsi-premiere" in c:
        return "contrôle de première"
    if "/controle" in c:
        return "contrôle de terminale (exclu)"
    if "/td-bac-" in c or "type-bac" in c:
        return "TD type bac"
    if "/dm-" in c:
        return "DM"
    if "/capytale/" in c:
        return "notebook (écran seul)"
    return "TD, TP ou activité"


def niveau(chemin):
    for n, nom in (("nsi-premiere", "1re NSI"), ("nsi-terminale", "Tle NSI"), ("snt", "SNT"), ("pp", "PP")):
        if chemin.startswith(n):
            return nom
    return "?"


def classe_de(el):
    return set(el.get("class") or [])


def contexte_html(texte_node):
    """Renvoie (est_consigne, question, raison) pour un nœud de texte."""
    q = None
    for parent in texte_node.parents:
        if parent.name is None:
            continue
        cl = classe_de(parent)
        if cl & HORS_CONSIGNE:
            return False, None, "aide, retour, correction ou mémo"
        if parent.name in ("script", "style", "pre", "code") and not cl & {"td-consigne"}:
            return False, None, "code ou script"
        if parent.name == "section" and "td-q" in cl and q is None:
            q = parent
    return True, q, ""


def ce_qui_est_imprime(q):
    """Ce que la feuille imprimée offre aujourd'hui pour répondre (lu dans la source)."""
    if q is None:
        return "énoncé hors question", "?"
    t = q.get("data-type", "?")
    sup = q.get("data-support", "")
    if sup == "ecran":
        return f"question d'écran seul ({t}) ; voir sa jumelle papier", "écran"
    if t == "trous":
        return "code à trous imprimé avec ses cases", "a"
    if q.find("table") is not None and q.find("td", string=lambda s: s is None or not s.strip()) is not None:
        return f"tableau imprimé avec des cases vides ({t})", "a"
    if t == "code":
        dep = q.find("pre", class_="td-depart")
        lig = q.get("data-lignes", "")
        if dep is not None and q.get("data-depart-papier") != "non":
            return f"code de départ imprimé, puis lignes d'écriture (data-lignes={lig or 'défaut'})", "b"
        return f"cadre de lignes d'écriture (data-lignes={lig or 'défaut'}), sans le code", "b"
    if t == "libre":
        zone = q.get("data-zone", "lignes")
        return f"{zone} vide(s) (data-lignes={q.get('data-lignes', 'défaut')}, data-hauteur={q.get('data-hauteur', '-')})", "b"
    if t in ("qcu", "cases"):
        return f"choix ({t}) : rien à recopier", "c"
    if t == "courte":
        return "case de réponse courte", "a"
    return f"type {t}", "?"


def html(chemin):
    with open(chemin, encoding="utf-8") as f:
        soupe = BeautifulSoup(f.read(), "html.parser")
    main = soupe.find("main")
    td = main is not None and "td" in classe_de(main)
    for noeud in soupe.find_all(string=MOTIF):
        if noeud.parent is None or noeud.parent.name in ("script", "style", "title"):
            continue
        ok, q, raison = contexte_html(noeud)
        bloc = noeud.parent
        while bloc.name in ("b", "i", "em", "strong", "code", "span", "a", "sup", "sub"):
            bloc = bloc.parent
        phrase = " ".join(bloc.get_text(" ", strip=True).split())
        yield {
            "fichier": chemin, "consigne": ok, "raison": raison, "td": td,
            "id": q.get("id") if q is not None else "", "q": q, "texte": phrase,
        }


def tex(chemin):
    nom = os.path.basename(chemin)
    with open(chemin, encoding="utf-8", errors="replace") as f:
        for i, ligne in enumerate(f, 1):
            if MOTIF.search(ligne) and not ligne.lstrip().startswith("%"):
                corrige = "corrige" in nom
                yield {"fichier": f"{chemin}:{i}", "consigne": not corrige,
                       "raison": "corrigé" if corrige else "", "td": False, "id": "", "q": None,
                       "texte": " ".join(ligne.split())[:300]}


def pdf_seul(chemin):
    dossier = os.path.dirname(chemin)
    voisins = os.listdir(dossier)
    if any(v.endswith((".html", ".tex")) for v in voisins) or os.path.isdir(os.path.join(dossier, "source")):
        return
    texte = subprocess.run(["pdftotext", "-q", chemin, "-"], capture_output=True, text=True).stdout
    texte = " ".join(texte.split())
    for m in MOTIF.finditer(texte):
        yield {"fichier": chemin, "consigne": True, "raison": "", "td": False, "id": "", "q": None,
               "texte": texte[max(0, m.start() - 80): m.end() + 120]}


def est_instruction(t):
    """Une consigne de recopie : le verbe à l'infinitif ou à l'impératif, en tête de phrase ou après « a. »."""
    return re.search(r"(^|[.:;)\]}]\s*|\\\\\s*|\\\w+\s*|\b[a-d]\.\s*|\d\.\s*|,\s*)(recopi(er|e|ez)|r[ée]?[ée]cri(re|s|vez)|reprodui(re|s|sez)|redessin(er|e))\b", t, re.I) is not None


def classer(r):
    t = r["texte"]
    if not r["consigne"]:
        return None
    if not est_instruction(t):
        return None
    ty = type_ressource(r["fichier"])
    if ty == "notebook (écran seul)":
        return ("écran", "notebook Capytale : on recopie dans une cellule, rien d'imprimé", ty)
    if LIGNE_CORRIGEE.search(t):
        return ("c", "« Trouve l'erreur » : réécrire une ligne corrigée", ty)
    if re.search(r"r[ée]?[ée]cri\w*-?l[ea]? avec|r[ée]?[ée]cri\w* le corps", t, re.I):
        return ("c", "réécrire autrement (une autre boucle, une seule ligne) : écrire un programme", ty)
    if re.search(r"parmi les deux propositions", t, re.I):
        return ("c", "« recopier » une proposition parmi deux : un choix", ty)
    if r["q"] is not None:
        imp, cl = ce_qui_est_imprime(r["q"])
        return (cl, imp, ty)
    return ("?", "source LaTeX ou PDF : à regarder", ty)


def numeros(base, fichiers):
    """Numéro affiché de chaque question (impression émulée), lu dans la page."""
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as p:
        nav = p.chromium.launch()
        page = nav.new_page()
        for f in sorted(fichiers):
            page.goto(f"{base}/{f}")
            page.emulate_media(media="print")
            page.wait_for_timeout(400)
            for i, t in page.evaluate("""() => [...document.querySelectorAll('section.td-q')].map(q =>
                [q.id, (q.querySelector('.td-q-num, .td-q-titre') || {}).textContent || ''])"""):
                res[(f, i)] = " ".join(t.split())[:20]
        nav.close()
    return res


def main():
    base = None
    if "--numeros" in sys.argv:
        base = sys.argv[sys.argv.index("--numeros") + 1].rstrip("/")
    lignes, ecartes = [], []
    for racine in RACINES:
        for d, _, fs in os.walk(racine):
            for n in sorted(fs):
                c = os.path.join(d, n)
                if n.endswith(".html"):
                    it = html(c)
                elif n.endswith(".tex"):
                    it = tex(c)
                elif n.endswith(".pdf"):
                    it = pdf_seul(c)
                else:
                    continue
                for r in it:
                    k = classer(r)
                    if k is None:
                        ecartes.append(r)
                    else:
                        lignes.append((r, k))
    num = numeros(base, {r["fichier"] for r, k in lignes if r["fichier"].endswith(".html") and r["td"]}) if base else {}
    print("| Fichier | Question | Niveau | Type | Classe | Imprimé aujourd'hui | Texte exact |")
    print("|---|---|---|---|---|---|---|")
    for r, (cl, imp, ty) in sorted(lignes, key=lambda x: (x[1][2], x[0]["fichier"])):
        qn = num.get((r["fichier"], r["id"]), "")
        q = f"{qn} (`{r['id']}`)" if r["id"] else "-"
        texte = r["texte"].replace("|", "\\|")
        print(f"| `{r['fichier']}` | {q} | {niveau(r['fichier'])} | {ty} | {cl} | {imp} | {texte} |")
    print()
    print(f"Écartés (pas une consigne de recopie : aide, retour, correction, corrigé, phrase de cours, commentaire) : {len(ecartes)}")


if __name__ == "__main__":
    main()
