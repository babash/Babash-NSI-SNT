#!/usr/bin/env python3
"""Crée le squelette d'un TD en ligne, style « Signal pirate » (T123).

Usage (à la racine du dépôt) :
  python3 -I charte/nouveau-td.py DOSSIER --id IDENTIFIANT --titre "Titre" --niveau "1re NSI" \\
      --chapitre "Programmer en Python" [--bandeau N] [--quiz URL] [--accroche "Une ligne"] [--controle] [--remplacer]

  DOSSIER      dossier du TD, créé s'il n'existe pas (ex. nsi1/fichiers/boucles-td1) ; le script y écrit index.html
  --id         identifiant unique et stable (minuscules, chiffres, tirets), ex. nsi1-boucles-td1
  --titre      le titre ; `for` entre accents graves devient du code ; dans l'onglet (<title>), il est précédé du genre :
               « TD : Titre » (espace insécable), « CC : Titre » avec --controle ; le bandeau, dont la puce dit le genre, porte le titre seul
  --niveau     ex. « SNT », « 1re NSI », « Tle NSI »
  --chapitre   ex. « Programmer en Python »
  --bandeau    facultatif : force le paysage (1 : le cône et la baie · 2 : l'îlot et le lagon · 3 : la ville et la barge ·
               4 : le baobab). Sans lui, le bandeau est TIRÉ DE L'IDENTIFIANT (empreinte SHA-256, modulo 4) : le
               même identifiant donne toujours le même bandeau, sur n'importe quelle branche, sans regarder le
               dépôt ; la répartition est équilibrée en moyenne. Une page qui existe déjà garde son bandeau.
               Pour rééquilibrer d'un coup tous les TD existants : charte/reattribuer-bandeaux.py.
               Aucune correspondance avec le chapitre.
  --quiz       adresse du cours-quizz du chapitre (QR code fabriqué ici, hors ligne) ; sans --quiz, pas de QR code
  --accroche   une ligne sous le titre (facultatif)
  --controle   bandeau de 20 mm, puce « Contrôle » et « CC : Titre » dans l'onglet, quel que soit --genre (le margouillat va alors sur le mémo ou le pied)
  --genre      la puce du bandeau : TD (par défaut), DM, TP, Activité, Séance
  --auteurs    tous les auteurs et autrices, séparés par « ; » : ils vont dans le pied de la page et dans
               le pied de chaque page imprimée (data-auteurs) ; par défaut « Babash - NSI Tani Malandi »
  --feuille    numéro de la feuille d'un TD à plusieurs feuilles (2, 3…) : bande de titre fine sur papier
  --pages-max  nombre de pages A4 admis (4 par défaut ; 5 pour un exercice de bac de 6 points)
  --remplacer  écrase un index.html existant
  --cachette   force la cachette du margouillat (ex. b2, memo, pied) ; sinon elle vient de l'identifiant

Le margouillat est placé d'après l'identifiant (empreinte SHA-256) : une des quatre cachettes du
bandeau, ou le cadre du mémo, ou le trait du pied de page ; le script évite une cachette déjà prise
par un autre TD du dépôt qui a le même bandeau, tant qu'il en reste une libre.
Le QR code est calculé avec assets/qrcode-generator.js (Node), sans aucun service en ligne.
"""
import argparse
import hashlib
import html
import importlib.util
import json
import os
import re
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
MODELE = os.path.join(ICI, "gabarit-td", "modele.html")
DEPOT = "https://github.com/babash/Babash-NSI-SNT/tree/main/"
NOMS = {1: "le cône et la baie", 2: "l'îlot et le lagon", 3: "la ville et la barge", 4: "le baobab"}


def qr_svg(url):
    """Matrice du QR code (correction M) calculée par assets/qrcode-generator.js, puis un seul chemin SVG."""
    lib = os.path.join(RACINE, "assets", "qrcode-generator.js")
    js = ("const q=require(process.argv[1]);const r=q(0,'M');r.addData(process.argv[2]);r.make();"
          "const n=r.getModuleCount(),m=[];for(let y=0;y<n;y++){let l='';for(let x=0;x<n;x++)l+=r.isDark(y,x)?'1':'0';m.push(l)}"
          "console.log(JSON.stringify(m))")
    try:
        sortie = subprocess.run(["node", "-e", js, lib, url], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"QR code impossible (Node est-il installé ?) : {e}")
    m = json.loads(sortie)
    n = len(m)
    d = []
    for y, ligne in enumerate(m):
        for x0, bloc in ((mt.start(), len(mt.group())) for mt in re.finditer("1+", ligne)):
            d.append(f"M{x0} {y}h{bloc}v1h-{bloc}z")
    q = 2   # zone calme, en modules (le cadre blanc ajoute le reste)
    return (f'<svg viewBox="-{q} -{q} {n + 2 * q} {n + 2 * q}" shape-rendering="crispEdges" aria-hidden="true">'
            f'<path d="{"".join(d)}" fill="#121016"/></svg>')


def ignorer(dossier):
    """Dossiers qui ne comptent pas : Git, modules, copies des agents (.claude/) et démonstrations (charte/)."""
    rel = os.path.relpath(dossier, RACINE).replace(os.sep, "/")
    premier = rel.split("/")[0]
    return premier in (".git", ".claude", "charte", "node_modules") or "/node_modules" in rel or "/.git" in rel


def longueurs(o):
    """Avertit quand un texte du bandeau dépasse ce qui tient (le bandeau grandit alors, sur papier aussi)."""
    av = []
    titre = o.titre.replace("`", "")
    if len(titre) > 31:
        av.append(f"titre de {len(titre)} caractères : il passe sur deux lignes, en petit (31 au plus, 26 pour la taille normale)")
    elif len(titre) > 26:
        av.append(f"titre de {len(titre)} caractères : il est imprimé plus petit (26 au plus pour la taille normale)")
    if o.accroche and len(o.accroche) > 25:
        av.append(f"accroche de {len(o.accroche)} caractères (25 au plus) : elle peut passer à la ligne et agrandir le bandeau")
    if o.accroche and o.controle:
        av.append("accroche dans un contrôle : le bandeau de 20 mm grandit (environ 24 mm) ; mieux vaut s'en passer")
    long_mot = max((m for m in re.split(r"[\s`]+", titre) if m), key=len, default="")
    if len(long_mot) > 18:
        av.append(f"le mot « {long_mot} » ({len(long_mot)} caractères) est plus large que la zone du titre : il est coupé en fin de ligne")
    lc = len(o.niveau) + len(o.chapitre)
    if lc > 40:
        av.append(f"niveau et chapitre : {lc} caractères (40 au plus) : la ligne passe à la ligne et agrandit le bandeau")
    for a in av:
        print("Attention :", a, file=sys.stderr)


def cachettes_prises(bandeau, sauf):
    """Cachettes déjà utilisées par les autres TD du dépôt qui ont le même bandeau."""
    prises = set()
    for dossier, _, fichiers in os.walk(RACINE):
        if ignorer(dossier):
            continue
        for f in fichiers:
            if not f.endswith(".html"):
                continue
            chemin = os.path.join(dossier, f)
            if os.path.abspath(chemin) == os.path.abspath(sauf):
                continue
            try:
                t = open(chemin, encoding="utf-8").read()
            except (OSError, UnicodeDecodeError):
                continue
            if f'data-bandeau="{bandeau}"' in t and "{{" not in t:
                prises.update(re.findall(r'data-cachette="([a-z0-9-]+)"', t))
    return prises


def pages_td(sauf):
    """Les pages de TD du dépôt (hors modèle et hors la page visée) : (identifiant, bandeau)."""
    for dossier, _, fichiers in os.walk(RACINE):
        if ignorer(dossier):
            continue
        for f in fichiers:
            chemin = os.path.join(dossier, f)
            if not f.endswith(".html") or os.path.abspath(chemin) == os.path.abspath(sauf):
                continue
            try:
                t = open(chemin, encoding="utf-8").read()
            except (OSError, UnicodeDecodeError):
                continue
            if "{{" in t:
                continue
            i, b = re.search(r'data-td="([^"]+)"', t), re.search(r'class="td-bandeau[^"]*" data-bandeau="([1-4])"', t)
            if i and b:
                yield i.group(1), int(b.group(1))


def bandeau_de(ident):
    """Le bandeau tiré de l'identifiant seul : déterministe, le même sur toutes les branches."""
    return int(hashlib.sha256(ident.encode()).hexdigest(), 16) % 4 + 1


def bandeau_suivant(ident, cible):
    """Une page qui existe déjà garde son bandeau ; sinon, celui de l'identifiant (sans regarder le dépôt)."""
    if os.path.exists(cible):
        b = re.search(r'class="td-bandeau[^"]*" data-bandeau="([1-4])"', open(cible, encoding="utf-8").read())
        if b:
            return int(b.group(1))
    return bandeau_de(ident)


def choisir_cachette(ident, bandeau, prises, forcee=None, controle=False):
    places = json.load(open(os.path.join(RACINE, "assets", "td", "places-margouillat.json"), encoding="utf-8"))
    # le bandeau de 20 mm (contrôle) n'a pas de cachette : le margouillat va sur le mémo ou le pied
    noms = ([] if controle else [f"b{i + 1}" for i in range(len(places[str(bandeau)]))]) + ["memo", "pied"]
    h = int(hashlib.sha256(ident.encode()).hexdigest(), 16)
    ordre = [noms[(h + k) % len(noms)] for k in range(len(noms))]
    nom = forcee or next((c for c in ordre if c not in prises), ordre[0])
    miroir = -1 if (h >> 8) % 2 else 1
    if nom.startswith("b"):
        p = places[str(bandeau)][int(nom[1:]) - 1]
        style = f'--x:{p["x"]}%;--y:{p["y"]}%;--r:{p["r"]}deg;--l:{p["l"]}%;--s:{miroir}'
    elif nom == "memo":
        style = f'--r:{[-6, 4, 8][h % 3]}deg;--s:{miroir}'
    else:
        style = f'--x:{40 + h % 45}%;--r:{[-3, 2, 5][h % 3]}deg;--s:{miroir}'
    return nom, f'<span class="td-margouillat" data-cachette="{nom}" style="{style}"></span>'


def eviter_collision(cible, o, nom):
    """Le margouillat ne tombe jamais sur le texte du bandeau (T123c) : la page est rendue (Playwright), et s'il
    touche le niveau, le titre ou l'accroche, il prend une autre place du même bandeau. Sans Playwright : rien."""
    if not nom.startswith("b") or o.cachette:
        return nom
    try:
        spec = importlib.util.spec_from_file_location("reattribuer", os.path.join(ICI, "reattribuer-bandeaux.py"))
        ra = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ra)
        mes = ra.Mesureur()
    except Exception as e:      # Playwright absent : on prévient seulement
        print(f"(collision du margouillat non contrôlée : {e.__class__.__name__})", file=sys.stderr)
        return nom
    places = json.load(open(os.path.join(RACINE, "assets", "td", "places-margouillat.json"), encoding="utf-8"))
    rel = os.path.relpath(cible, RACINE)
    try:
        t = open(cible, encoding="utf-8").read()
        if not mes.collisions(rel, t):
            return nom
        h = int(hashlib.sha256(o.id.encode()).hexdigest(), 16)
        n = len(places[str(o.bandeau)])
        k0 = int(nom[1:])
        for k in [x for x in ((h + j) % n + 1 for j in range(n)) if x != k0]:
            u = ra.placer(t, o.bandeau, k, places)
            if not mes.collisions(rel, u):
                open(cible, "w", encoding="utf-8").write(u)
                print(f"Le margouillat touchait le texte du bandeau en b{k0} : il passe en b{k}.", file=sys.stderr)
                return f"b{k}"
        print("Attention : le margouillat touche le texte du bandeau à toutes les places (--cachette memo ou pied).", file=sys.stderr)
        return nom
    finally:
        mes.fermer()


def titre_html(t):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(t, quote=False))


def titre_page(genre, titre, controle=False):
    """Le <title> : « TD : Titre », espace insécable écrite par son code (enseignant, 8/12 : « tout ce qui est TD commence
    par TD » ; « Plutôt TD : ») ; « CC : Titre » avec --controle. Un titre donné avec son préfixe ne le reçoit pas deux fois."""
    prefixes = ("CC", "Contrôle") if controle else (genre,)
    genre = prefixes[0]
    titre = re.sub(rf"^(?:{'|'.join(map(re.escape, prefixes))})\s*:\s*", "", titre)
    return f"{html.escape(genre)}&#xa0;: {html.escape(titre)}"


def main():
    a = argparse.ArgumentParser(description="Crée le squelette d'un TD en ligne (style Signal pirate).")
    a.add_argument("dossier")
    a.add_argument("--id", required=True)
    a.add_argument("--titre", required=True)
    a.add_argument("--niveau", required=True)
    a.add_argument("--chapitre", required=True)
    a.add_argument("--bandeau", type=int, choices=(1, 2, 3, 4))
    a.add_argument("--quiz")
    a.add_argument("--accroche")
    a.add_argument("--controle", action="store_true")
    a.add_argument("--remplacer", action="store_true")
    a.add_argument("--cachette")
    a.add_argument("--genre", default="TD", choices=("TD", "DM", "TP", "Activité", "Séance"))
    a.add_argument("--auteurs")
    a.add_argument("--feuille", type=int)
    a.add_argument("--pages-max", type=int, dest="pages_max")
    o = a.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", o.id):
        sys.exit("--id : minuscules, chiffres et tirets seulement (ex. nsi1-boucles-td1).")
    if o.quiz and not re.match(r"https://", o.quiz):
        sys.exit("--quiz : une adresse complète en https://")
    dossier = os.path.abspath(o.dossier)
    cible = os.path.join(dossier, "index.html")
    if os.path.exists(cible) and not o.remplacer:
        sys.exit(f"{cible} existe déjà (--remplacer pour l'écraser).")
    os.makedirs(dossier, exist_ok=True)
    longueurs(o)

    assets = os.path.relpath(os.path.join(RACINE, "assets"), dossier).replace(os.sep, "/")
    chemin_depot = os.path.relpath(dossier, RACINE).replace(os.sep, "/")
    force = bool(o.bandeau)
    if not o.bandeau:
        o.bandeau = bandeau_suivant(o.id, cible)
    nom, marg = choisir_cachette(o.id, o.bandeau, cachettes_prises(o.bandeau, cible), o.cachette, o.controle)
    titre_txt = o.titre.replace("`", "")
    auteurs = " ; ".join(x.strip() for x in (o.auteurs or "Babash - NSI Tani Malandi").split(";") if x.strip())
    qr = ""
    if o.quiz:
        u = html.escape(o.quiz)
        qr = (f'<a class="td-qr" href="{u}" aria-label="Le cours-quizz du chapitre (QR code)">'
              f'{qr_svg(o.quiz)}<span>Cours-quizz</span></a>')
    remplacements = {
        "ID": o.id,
        "TITRE_PAGE": titre_page(o.genre, titre_txt, o.controle),
        "TITRE_HTML": titre_html(o.titre),
        "DESCRIPTION": html.escape(f"{o.genre} en ligne auto-correctif : {titre_txt} ({o.niveau}, {o.chapitre})."),
        "NIVEAU": html.escape(o.niveau),
        "CHAPITRE": html.escape(o.chapitre),
        "BANDEAU": str(o.bandeau),
        "CLASSE_CONTROLE": " td-controle" if o.controle else "",
        "PUCE": "Contrôle" if o.controle else html.escape(o.genre),
        "ATTR_MAIN": (f' data-auteurs="{html.escape(auteurs)}"' if o.auteurs else "")
                     + (f' data-feuille="{o.feuille}"' if o.feuille else "")
                     + (f' data-pages-max="{o.pages_max}"' if o.pages_max else ""),
        "AUTEURS_PIED": html.escape(auteurs),
        "ASSETS": assets,
        "ACCROCHE": f'<p class="td-accroche">{html.escape(o.accroche)}</p>' if o.accroche else "",
        "QR": qr,
        "MARG_BANDEAU": marg if nom.startswith("b") else "",
        "MARG_MEMO": marg if nom == "memo" else "",
        "MARG_PIED": marg if nom == "pied" else "",
        "DEPOT": DEPOT + chemin_depot,
    }
    t = open(MODELE, encoding="utf-8").read()
    # le commentaire d'en-tête du modèle ne parle qu'au modèle : la page générée garde les autres
    t = re.sub(r"<!--\n  GABARIT.*?-->\n", "<!-- TD créé par charte/nouveau-td.py ; mode d'emploi : charte/gabarit-td/LISEZMOI.md -->\n", t, count=1, flags=re.S)
    for k, v in remplacements.items():
        t = t.replace("{{" + k + "}}", v)
    reste = re.findall(r"\{\{[A-Z_]+\}\}", t)
    if reste:
        sys.exit(f"Modèle : champs non remplacés {reste}")
    open(cible, "w", encoding="utf-8").write(t)
    nom = eviter_collision(cible, o, nom)
    print(f"{os.path.relpath(cible, RACINE)} : bandeau {o.bandeau} ({NOMS[o.bandeau]}{', forcé' if force else ', tiré de l’identifiant'}), margouillat « {nom} », "
          + ("QR code du cours-quizz" if o.quiz else "sans QR code (pas de cours-quizz)"))


if __name__ == "__main__":
    main()
