#!/usr/bin/env python3
"""Prouve, contre une référence Git (par défaut origin/main), ce que T375 a changé dans les fichiers XML (15/12).

1. Les 15 QCM qui ne sont ni « bases 2 et 16 » ni « listes » : fichier XML identique à l'octet.
2. « listes » : identique à l'octet, une fois l'ancienne accroche remplacée par la nouvelle (décision de
   l'enseignant du 14/12 : « tableaux (les listes de Python) »), dans la question 1 et dans la consigne du devoir.
3. « bases 2 et 16 » (condensé, décision de l'enseignant du 15/12) : chaque question gardée est identique à l'octet
   à la même question de la référence (retrouvée par son nom), la question 1 une fois l'ouverture retirée des deux
   côtés, et une fois appliqués les retours réécrits déclarés dans la source (champ « retours_t375 » : chacun
   remplace exactement un retour de la référence) ; aucune question nouvelle ; les questions retirées sont celles du
   réglage « questions_retirees ».
4. T379 (Critique T376) : en plus, les changements déclarés dans le champ « changements_t379 » de la source (objectif,
   texte d'une option, consigne, fractions des cases fausses d'un choix multiple), appliqués chacun une fois à la
   référence ; les retours repris en T379 sont dans « retours_t375 » (marqués « tache »: « T379 »).

Usage : python3 -I qcm/outils/controler_condense.py [--ref origin/main]
Auteur : Babash - NSI Tani Malandi. Licence MIT."""
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcm_commun as C  # noqa: E402

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
ANCIENNE = 'Où en es-tu sur les tableaux de Python&nbsp;?'
NOUVELLE = 'Où en es-tu sur les tableaux (les listes de Python)&nbsp;?'


def git_show(ref, chemin):
    return subprocess.run(['git', '-C', RACINE, 'show', f'{ref}:{chemin}'], capture_output=True, text=True,
                          check=True).stdout


def blocs(xml):
    """Les blocs <question> du fichier, en texte, avec leur nom."""
    sortie = []
    for m in re.finditer(r'\t<question type="(?!category)[^"]+">.*?\t</question>', xml, re.S):
        nom = re.search(r'<name>\s*<text><!\[CDATA\[(.*?)\]\]></text>', m.group(0), re.S).group(1)
        sortie.append((nom, m.group(0)))
    return sortie


def sans_ouverture(bloc):
    return re.sub(r'(<text><!\[CDATA\[<div[^>]*>).*?<hr>', r'\1', bloc, count=1, flags=re.S)


def main():
    ref = sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else 'origin/main'
    erreurs = []
    fichiers = subprocess.run(['git', '-C', RACINE, 'ls-files', 'qcm/snt', 'qcm/nsi-premiere', 'qcm/nsi-terminale'],
                              capture_output=True, text=True, check=True).stdout.split()
    xmls = [f for f in fichiers if f.endswith('.xml')]
    for f in xmls:
        ici = open(os.path.join(RACINE, f), encoding='utf-8').read()
        la = git_show(ref, f)
        if f.endswith('nsi1-bases-2-et-16.xml'):
            continue
        if f.endswith('nsi1-listes.xml'):
            # l'accroche est écrite deux fois : &nbsp; dans la question 1, l'espace insécable elle-même dans la consigne
            formes = [(ANCIENNE, NOUVELLE), (ANCIENNE.replace('&nbsp;', chr(0xA0)), NOUVELLE.replace('&nbsp;', chr(0xA0)))]
            attendu = la
            for a, b in formes:
                attendu = attendu.replace(a, b)
            if [la.count(a) for a, _ in formes] != [1, 1] or attendu != ici:
                erreurs.append(f'{f} : autre chose que l\'accroche a changé')
            else:
                print(f'ok   {f} : seule l\'accroche change (question 1 et consigne du devoir)')
            continue
        if ici != la:
            erreurs.append(f'{f} : différent de {ref}')
        else:
            print(f'ok   {f} : identique à l\'octet')
    f = 'qcm/nsi-premiere/nsi1-bases-2-et-16.xml'
    ici, la = blocs(open(os.path.join(RACINE, f), encoding='utf-8').read()), dict(blocs(git_show(ref, f)))
    source = json.load(open(os.path.join(RACINE, 'qcm/sources/nsi-premiere/nsi1-bases-2-et-16.json'), encoding='utf-8'))
    retirees = {q['nom'] for q in source['questions'] if q['id'] in source['reglages'].get('questions_retirees', [])}
    noms = {q['id']: q['nom'] for q in source['questions']}
    for r in source.get('retours_t375', []):   # les retours réécrits, appliqués à la référence
        nom = noms[r['question']]
        avant = '<text><![CDATA[' + C.texte_brut(r['avant']) + ']]></text>'
        apres = '<text><![CDATA[' + C.texte_brut(r['apres']) + ']]></text>'
        if nom not in la or la[nom].count(avant) != 1:
            erreurs.append(f'{f} : retour déclaré introuvable dans la référence ({r["question"]}, « {r["option"]} »)')
            continue
        la[nom] = la[nom].replace(avant, apres)
    print(f'ok   {f} : {len(source.get("retours_t375", []))} retours réécrits déclarés, appliqués à la référence')
    for c in source.get('changements_t379', []):
        nom = noms[c['question']]
        if c['champ'] == 'objectif':
            formes = [(f'<strong>Objectif :</strong> {C.texte_html(c["avant"])}</p>',
                       f'<strong>Objectif :</strong> {C.texte_html(c["apres"])}</p>')]
        elif c['champ'] == 'option':
            formes = [(f'<text><![CDATA[{C.texte_brut(c["avant"])}]]></text>\n\t\t\t<feedback>',
                       f'<text><![CDATA[{C.texte_brut(c["apres"])}]]></text>\n\t\t\t<feedback>')]
        elif c['champ'] == 'consigne':
            formes = [(f'<p>{C.texte_html(c["avant"])}</p>', f'<p>{C.texte_html(c["apres"])}</p>')]
        elif c['champ'] == 'fractions des cases fausses':
            formes = [(f'<answer fraction="{c["avant"]}" format=', f'<answer fraction="{c["apres"]}" format=')]
        else:
            erreurs.append(f'{f} : champ inconnu « {c["champ"]} »')
            continue
        for avant, apres in formes:
            n = la.get(nom, '').count(avant)
            if n < 1 or (n > 1 and c['champ'] != 'fractions des cases fausses'):
                erreurs.append(f'{f} : changement T379 introuvable ou ambigu dans la référence ({c["question"]}, {c["champ"]} : {n})')
                continue
            la[nom] = la[nom].replace(avant, apres)
    print(f'ok   {f} : {len(source.get("changements_t379", []))} changements T379 déclarés, appliqués à la référence')
    for i, (nom, bloc) in enumerate(ici):
        if nom not in la:
            erreurs.append(f'{f} : question nouvelle « {nom} »')
        elif (sans_ouverture(bloc) if i == 0 else bloc) != (sans_ouverture(la[nom]) if '<hr>' in la[nom] else la[nom]):
            erreurs.append(f'{f} : « {nom} » a changé')
        else:
            print(f'ok   {f} : question {i + 1} « {nom} » identique à l\'octet' + (' (ouverture retirée)' if i == 0 else '')
                  + ' hors retours et changements déclarés')
    absentes = set(la) - {n for n, _ in ici}
    if absentes != retirees:
        erreurs.append(f'{f} : questions absentes {sorted(absentes)} ≠ réglage questions_retirees {sorted(retirees)}')
    else:
        print(f'ok   {f} : {len(absentes)} questions retirées, celles du réglage questions_retirees')
    ET.fromstring(open(os.path.join(RACINE, f), encoding='utf-8').read())
    print(f'\n{len(xmls)} fichiers XML ; {len(erreurs)} erreur(s)' + ''.join('\n  ' + e for e in erreurs))
    sys.exit(1 if erreurs else 0)


if __name__ == '__main__':
    main()
