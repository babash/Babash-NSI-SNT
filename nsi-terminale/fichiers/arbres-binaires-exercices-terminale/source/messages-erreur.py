"""Les messages d'erreur des questions « Trouve l'erreur » : chaque programme est exécuté (Python 3.13), et le
message obtenu est comparé à celui de la page, mot pour mot.

Usage, depuis la racine du dépôt :
    python3 -I nsi-terminale/fichiers/arbres-binaires-exercices-terminale/source/messages-erreur.py

La classe Noeud du cours est fournie au programme, comme dans la page (préambule). Le nom de fichier affiché est
celui de data-fichier.
Babash - NSI Tani Malandi · MIT.
"""
import html
import os
import re
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
PAGES = ['arbre/index.html', 'arbre/feuille-2.html', 'arbre/feuille-3.html', 'abr/index.html', 'abr/feuille-2.html']


def texte(bloc):
    return html.unescape(re.sub(r'<[^>]+>', '', bloc)).strip('\n')


LANCEUR = """import sys, traceback
class Noeud:
    def __init__(self, valeur, g=None, d=None):
        self.valeur = valeur
        self.gauche = g
        self.droit = d
f = sys.argv[1]
try:
    exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), {'Noeud': Noeud, '__name__': '__main__'})
except Exception as e:
    pile = traceback.extract_tb(e.__traceback__)[1:]
    sys.stdout.write('Traceback (most recent call last):\\n' + ''.join(traceback.format_list(pile))
                     + ''.join(traceback.format_exception_only(e)))
"""


def message(code, fichier):
    """Le programme est écrit dans un dossier temporaire sous son nom, puis lancé par un autre Python."""
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, fichier), 'w', encoding='utf-8') as f:
            f.write(code + '\n')
        with open(os.path.join(d, 'lanceur.py'), 'w', encoding='utf-8') as f:
            f.write(LANCEUR)
        r = subprocess.run([sys.executable, '-I', 'lanceur.py', fichier], cwd=d, capture_output=True, text=True)
    return r.stdout.rstrip('\n') or None


ecarts = n = 0
for page in PAGES:
    s = open(os.path.join(RACINE, page), encoding='utf-8').read()
    for m in re.finditer(r'<section class="td-q" data-type="erreur" id="([^"]+)"[^>]*data-fichier="([^"]+)"[^>]*>(.*?)</section>', s, re.S):
        qid, fichier, corps = m.groups()
        code = texte(re.search(r'<pre class="td-code"[^>]*>\n?(.*?)</pre>', corps, re.S).group(1))
        attendu = texte(re.search(r'<pre class="td-erreur"[^>]*>\n?(.*?)</pre>', corps, re.S).group(1))
        obtenu = message(code, fichier)
        n += 1
        if obtenu != attendu:
            ecarts += 1
            print(f'{page} {qid} : le message de la page diffère du message obtenu\n--- page\n{attendu}\n--- obtenu\n{obtenu}\n')
print(f'{n} message(s) d\'erreur exécuté(s), {ecarts} écart(s). Python {sys.version.split()[0]}.')
sys.exit(1 if ecarts else 0)
