#!/usr/bin/env python3
"""Prouve, contre une référence Git (par défaut origin/main), qu'une tâche n'a changé dans les fichiers XML que ce
qu'elle déclare (T383, 21/12/2026).

Chaque source peut déclarer les changements d'une tâche dans un champ « changements_<tâche> » (par exemple
« changements_t383 ») : une liste de { question, champ, avant, apres }, mot pour mot. L'outil :
1. exige que tout fichier XML dont la source ne déclare rien pour cette tâche soit identique à l'octet à la référence ;
2. pour chaque fichier qui déclare des changements, applique chacun à la référence, une seule fois : d'abord sous la
   forme d'un texte entier de balise (<![CDATA[avant]]>, une option ou un retour), sinon tel quel (une phrase du
   commentaire pour l'enseignant·e) ; chaque « avant » doit y être exactement une fois, chaque « apres » doit être
   dans le fichier d'aujourd'hui, et le résultat doit être identique à l'octet au fichier d'aujourd'hui.
Un changement marqué « (non affiché) » dans son champ ne touche que la source : il n'est pas cherché dans le XML.

Usage : python3 -I qcm/outils/controler_changements.py --tache T383 [--ref origin/main]
Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import json
import os
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
NIVEAUX = ('snt', 'nsi-premiere', 'nsi-terminale', 'transversal')


def git_show(ref, chemin):
    return subprocess.run(['git', '-C', RACINE, 'show', f'{ref}:{chemin}'], capture_output=True, text=True,
                          check=True).stdout


def appliquer(xml, changements):
    """Applique les changements déclarés à un fichier de référence ; renvoie (fichier obtenu, erreurs)."""
    erreurs = []
    for c in changements:
        if '(non affiché)' in c.get('champ', ''):
            continue
        avant, apres = c['avant'], c['apres']
        balise_avant, balise_apres = f'<![CDATA[{avant}]]>', f'<![CDATA[{apres}]]>'
        if xml.count(balise_avant) == 1:
            xml = xml.replace(balise_avant, balise_apres)
        elif xml.count(avant) == 1:
            xml = xml.replace(avant, apres)
        else:
            erreurs.append(f'{c["question"]}, {c["champ"]} : « {avant[:60]} » est {xml.count(avant)} fois dans la '
                           f'référence (il faut exactement une fois)')
    return xml, erreurs


def main():
    if '--tache' not in sys.argv:
        sys.exit(__doc__)
    tache = sys.argv[sys.argv.index('--tache') + 1].lower()
    ref = sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else 'origin/main'
    champ = f'changements_{tache}'
    erreurs, declares = [], 0
    for niveau in NIVEAUX:
        dossier = os.path.join(RACINE, 'qcm', niveau)
        if not os.path.isdir(dossier):
            continue
        for nom in sorted(os.listdir(dossier)):
            if not nom.endswith('.xml'):
                continue
            chemin = f'qcm/{niveau}/{nom}'
            ici = open(os.path.join(RACINE, chemin), encoding='utf-8').read()
            la = git_show(ref, chemin)
            source = os.path.join(RACINE, 'qcm', 'sources', niveau, nom[:-4] + '.json')
            changements = json.load(open(source, encoding='utf-8')).get(champ, []) if os.path.exists(source) else []
            if not changements:
                if ici != la:
                    erreurs.append(f'{chemin} : différent de {ref}, sans changement déclaré pour {tache.upper()}')
                else:
                    print(f'ok   {chemin} : identique à l\'octet')
                continue
            declares += len(changements)
            attendu, err = appliquer(la, changements)
            erreurs += [f'{chemin} : {e}' for e in err]
            for c in changements:
                if '(non affiché)' not in c.get('champ', '') and c['apres'] not in ici:
                    erreurs.append(f'{chemin} : « {c["apres"][:60]} » absent du fichier')
            if not err and attendu != ici:
                erreurs.append(f'{chemin} : autre chose que les {len(changements)} changements déclarés a changé')
            elif not err:
                print(f'ok   {chemin} : seuls les {len(changements)} changements déclarés ({champ}) diffèrent')
    for e in erreurs:
        print('ERREUR', e)
    print(f'{tache.upper()} contre {ref} : {declares} changements déclarés, {len(erreurs)} erreur(s)')
    sys.exit(1 if erreurs else 0)


if __name__ == '__main__':
    main()
