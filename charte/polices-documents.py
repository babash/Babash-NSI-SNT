#!/usr/bin/env python3
"""Refait les polices de `imprimer-td.py --document` : sous-ensembles d'Inter 4.0 et de DejaVu Sans Mono 2.37 (T483).

Usage (fontTools et brotli installés ; paquets Debian fonts-inter et fonts-dejavu) :
  python3 -I charte/polices-documents.py /usr/share/fonts/opentype/inter /usr/share/fonts/truetype/dejavu assets/fonts

Seuls les caractères gardés changent (UNI, ci-dessous) : dessins, chasses, crénage et noms restent ceux d'origine, pour
qu'un document déjà publié ressorte à l'identique. Licences : Inter (SIL OFL 1.1, sans nom réservé) ; DejaVu (Bitstream
Vera, Arev : une version modifiée ne doit s'appeler ni « Bitstream », ni « Vera », ni « Tavmjong Bah », ni « Arev » ; elle
peut garder le nom DejaVu).
"""
import os
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

# latin, latin étendu A, ponctuation, exposants et indices, monnaies, grec, flèches, mathématiques, filets, formes, coches
UNI = ((0x20, 0x7E), (0xA0, 0x17F), (0x2C6, 0x2DD), (0x300, 0x304), (0x391, 0x3C9), (0x2010, 0x2044), (0x2070, 0x209C),
       (0x20A0, 0x20BF), (0x2100, 0x2122), (0x2150, 0x215F), (0x2190, 0x21FF), (0x2200, 0x22FF), (0x2500, 0x25FF),
       (0x2605, 0x2606), (0x2610, 0x2612), (0x2713, 0x2718))
FICHIERS = (('Inter-Regular.otf', 'inter-400-normal'), ('Inter-Italic.otf', 'inter-400-italic'), ('Inter-Medium.otf', 'inter-500-normal'),
            ('Inter-SemiBold.otf', 'inter-600-normal'), ('Inter-Bold.otf', 'inter-700-normal'), ('Inter-BoldItalic.otf', 'inter-700-italic'),
            ('DejaVuSansMono.ttf', 'dejavu-sans-mono-400-normal'), ('DejaVuSansMono-Bold.ttf', 'dejavu-sans-mono-700-normal'))


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    inter, dejavu, sortie = sys.argv[1:]
    for source, nom in FICHIERS:
        o = subset.Options()
        o.flavor, o.name_IDs, o.name_languages, o.notdef_outline = 'woff2', ['*'], ['*'], True
        o.layout_features = o.layout_features + ['tnum', 'pnum', 'case', 'zero']    # tnum : les numéros des listes (1. 2. 3.)
        f = TTFont(os.path.join(inter if source.startswith('Inter') else dejavu, source), recalcTimestamp=False)
        s = subset.Subsetter(o)
        s.populate(unicodes=[c for a, b in UNI for c in range(a, b + 1)])
        s.subset(f)
        f.flavor = 'woff2'
        cible = os.path.join(sortie, nom + '.woff2')
        f.save(cible)
        print(f'{cible} : {os.path.getsize(cible) // 1024} Ko, {len(f.getBestCmap())} caractères')


if __name__ == '__main__':
    main()
