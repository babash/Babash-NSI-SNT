#!/usr/bin/env python3
"""« Compléter », jamais « recopier et compléter » ; plus de « sur la copie » (Gardien, T353).

Décision de l'enseignant du 7/12 (C22) : « Sur le papier, les "recopier et compléter" deviennent juste des
"compléter", avec la place nécessaire, sauf pour les CC de term. » ; à l'écran : « "Compléter" partout » ;
« Retirer "sur la copie" ». Appliquée aux TD type bac le 14/12 (T343, T344, T350).

L'outil lit l'ÉNONCÉ des pages de TD (`<main class="td">`), bloc par bloc : consignes, texte du sujet entre les
questions. Un bloc qui a deux textes, l'un à l'écran et l'autre sur papier (`data-consigne-papier` sur la consigne, ou
depuis T477 `<span data-verbe-papier="Compléter">Complète</span>` autour d'un mot), est lu deux fois, avec les mots de
l'écran puis avec ceux du papier, et la ligne signalée dit lequel : « (à l'écran) » ou « (sur papier) ». Il signale :
- « recopi… » ou « reprodui… » à moins de 80 caractères d'un « compl… » (avant ou après) ;
- « sur la copie », « sur votre copie », « sur ta copie ».
Hors champ : les contrôles de terminale (`cc-term-*`, qui gardent « Recopier et compléter », comme au bac), les essais
du moteur (`charte/essais/`), et ce qui n'est pas l'énoncé : l'en-tête et le pied, les textes d'écran seuls (« Sur la
copie, on rédige… Ici, choisis… »), les coups de pouce, les retours, les corrections, les options d'un choix, le code
et les commentaires. « Réécris la ligne corrigée » et « réécris avec… » ne sont pas visés.

Usage (depuis la copie du dépôt) :
  python3 -I .github/gardien/recopier.py [DOSSIER]     toutes les pages de TD sous DOSSIER (par défaut : .)
Sortie : une ligne par consigne signalée ; code de retour 1 s'il y en a, 0 sinon.
"""
import os
import re
import sys
from html.parser import HTMLParser

VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
RECOPIER = re.compile(r"(recopi|reprodui)\w*.{0,80}?\bcompl|\bcompl\w*.{0,80}?(recopi|reprodui)", re.I | re.S)
COPIE = re.compile(r"\bsur (la|votre|ta) copie\b", re.I)


EXCLUS = {"td-aide", "td-correction", "td-retour", "td-ecran-seul", "td-options", "td-entete", "td-pied"}
BLOCS = {"p", "li", "div", "section", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "figcaption", "caption", "dd", "dt"}


class Consignes(HTMLParser):
    """Le texte de l'énoncé d'une page de TD, bloc par bloc (consignes et texte du sujet), sans l'en-tête, le pied,
    les coups de pouce, les retours, les corrections, les options d'un choix, les textes d'écran seuls ni le code."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.td = False
        self.pile = []          # (balise, exclu, mot d'écran seul, consigne papier) de chaque élément ouvert
        self.textes = []        # (ligne, support, texte) de chaque texte lu ; support vide : le même des deux côtés
        self.courant = None     # [ligne, texte à l'écran, texte sur papier] du bloc en cours

    def _exclu(self):
        return any(e for _, e, _, _ in self.pile)

    def _ajouter(self, ecran, papier):
        """Ajoute au bloc en cours ce que la page affiche et ce qu'elle imprime."""
        if not self.td or self._exclu():
            return
        if self.courant is None:
            self.courant = [self.getpos()[0], "", ""]
        self.courant[1] += ecran
        self.courant[2] += papier

    def _couper(self):
        if self.courant:
            ligne, ecran, papier = self.courant
            consigne = next((c for _, _, _, c in reversed(self.pile) if c), None)
            if consigne:        # data-consigne-papier : le texte de l'attribut, lu à part, remplace tout le paragraphe
                lus = [("à l'écran", ecran)]
            elif " ".join(ecran.split()) == " ".join(papier.split()):
                lus = [("", ecran)]
            else:
                lus = [("à l'écran", ecran), ("sur papier", papier)]
            self.textes += [(ligne, support, t) for support, t in lus if t.strip()]
        self.courant = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if tag == "main" and "td" in classes:
            self.td = True
        if tag in VIDES:
            if tag == "br":
                self._couper()
            return
        if tag in BLOCS:
            self._couper()
        if a.get("data-consigne-papier"):
            self.textes.append((self.getpos()[0], "sur papier", a["data-consigne-papier"]))
        verbe = tag == "span" and bool(a.get("data-verbe-papier"))
        if verbe:               # le mot du papier, à sa place dans la phrase ; celui de l'écran suit (handle_data)
            self._ajouter("", a["data-verbe-papier"])
        exclu = bool(classes & EXCLUS) or tag in ("header", "footer", "pre", "script", "style", "template", "textarea")
        self.pile.append((tag, exclu, verbe, a.get("data-consigne-papier")))

    def handle_endtag(self, tag):
        if tag in VIDES:
            return
        if tag in BLOCS:        # avant de fermer la balise : le bloc sait encore s'il porte data-consigne-papier
            self._couper()
        for i in range(len(self.pile) - 1, -1, -1):
            if self.pile[i][0] == tag:
                del self.pile[i:]
                break

    def handle_data(self, data):
        self._ajouter(data, "" if any(v for _, _, v, _ in self.pile) else data)


def pages(racine):
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [s for s in sous if not s.startswith(".") and s != "node_modules"]
        rel = os.path.relpath(dossier, racine).replace(os.sep, "/")
        if "/cc-term-" in "/" + rel or rel.startswith("cc-term-") or rel.startswith("charte/essais"):
            continue
        for f in sorted(fichiers):
            if f.endswith(".html"):
                yield os.path.join(dossier, f)


def main():
    racine = sys.argv[1] if len(sys.argv) > 1 else "."
    if racine in ("-h", "--help"):
        print(__doc__)
        return 0
    n_pages = n_consignes = 0
    signales = []
    for chemin in pages(racine):
        with open(chemin, encoding="utf-8") as f:
            p = Consignes()
            p.feed(f.read())
        if not p.td:
            continue
        n_pages += 1
        for ligne, support, texte in p.textes:
            n_consignes += 1
            t = " ".join(texte.split())
            for motif, nom in ((RECOPIER, "recopier et compléter"), (COPIE, "sur la copie")):
                m = motif.search(t)
                if m:
                    debut = max(0, m.start() - 40)
                    ou = f"{os.path.relpath(chemin, racine)}:{ligne}" + (f" ({support})" if support else "")
                    signales.append(f"{ou} : « {nom} » : …{t[debut:m.end() + 40]}…")
    for s in signales:
        print(s)
    print(f"Bilan : {n_pages} page(s) de TD, {n_consignes} bloc(s) lu(s), {len(signales)} à reprendre (C22, 7/12).")
    return 1 if signales else 0


if __name__ == "__main__":
    sys.exit(main())
