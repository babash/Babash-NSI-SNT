#!/usr/bin/env python3
"""Commandes Linux (Tle NSI, deux feuilles) : les réponses et ce qu'affirment les retours, obtenus par exécution.

Usage : python3 -I verifier.py   (bash, coreutils, procps)
Dans un dossier jetable (supprimé à la fin), on recrée /home/nsi/{TP1,Projets,Images}, puis on lance chaque réponse
acceptée par la feuille 2 depuis le dossier de la consigne : l'effet attendu doit être là (et l'original toujours en
place pour une copie). Les droits sont lus avec stat, l'arrêt forcé est essayé sur un vrai processus qui refuse SIGTERM.
Puis les faits que disent les retours et les corrections des deux feuilles (T502).
Les réponses qui commencent par sudo ne sont essayées qu'en root, sans le mot sudo.
Code de sortie : 0 si tout est juste, 1 sinon.
"""
import html
import os
import re
import subprocess
import sys
import tempfile
import time

ICI = os.path.dirname(os.path.abspath(__file__))
PAGE2 = os.path.join(ICI, '..', '..', 'commandes-terminale-2.html')
faux = juste = 0


def dire(ok, libelle, obtenu=''):
    global faux, juste
    juste, faux = juste + bool(ok), faux + (not ok)
    print('juste :' if ok else 'FAUX  :', libelle, '->', str(obtenu).replace('\n', ' '))


def sh(cmd, cwd):
    env = {'LC_ALL': 'C', 'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': cwd}
    r = subprocess.run(['bash', '-c', 'umask 022; ' + cmd], cwd=cwd, env=env, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def reponses(qid):
    t = open(PAGE2, encoding='utf-8').read()
    m = re.search(r'id="%s" data-comparer="commande" data-etiquette="\$" data-reponse="([^"]*)"' % qid, t)
    return html.unescape(m.group(1)).split('|')


with tempfile.TemporaryDirectory() as racine:
    def R(chemin):
        return os.path.join(racine, chemin.lstrip('/'))

    def arbre():
        sh('rm -rf home && mkdir -p home/nsi/TP1 home/nsi/Projets home/nsi/Images && echo page > home/nsi/Projets/web.html '
           '&& touch home/nsi/Images/plage.png', racine)

    def absolu(cmd):   # les chemins absolus de la feuille, ramenés dans le dossier jetable
        return re.sub(r'(?<=\s)/home', R('/home'), cmd)

    # 27 à 31 : (dossier de départ, ce qu'on regarde après, ce qu'on doit lire)
    CAS = {
        'q1': ('/home/nsi/TP1', 'pwd', '/home/nsi/Projets'),
        'q2': ('/home/nsi/Projets', 'pwd', '/home/nsi'),
        'q3': ('/home/nsi/TP1', None, 'plage.png'),
        'q4': ('/home/nsi/Projets', 'cat ../TP1/web.html web.html', 'page\npage'),
        'q5': ('/home/nsi', 'ls -F "%s"' % R('/home/nsi/TP1'), 'Archives/'),
    }
    for q, (depart, controle, attendu) in CAS.items():
        for cmd in reponses(q):
            arbre()
            rc, out = sh(absolu(cmd) + ('\n' + controle if controle else ''), R(depart))
            out = out.replace(racine, '')
            dire(rc == 0 and (attendu in out if q in ('q3', 'q4') else out == attendu), f'{int(q[1:]) + 26} {cmd}', out)

    # 36 : un vrai processus nommé calcul_fou.py, qui refuse la demande d'arrêt (SIGTERM)
    arbre()
    d = R('/home/nsi/TP1')
    open(os.path.join(d, 'calcul_fou.py'), 'w').write(
        'import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\nprint("pret", flush=True)\ntime.sleep(30)\n')

    def essai(cmd):
        p = subprocess.Popen([sys.executable, 'calcul_fou.py'], cwd=d, stdout=subprocess.PIPE, text=True)
        p.stdout.readline()
        script = os.path.join(d, 'essai.sh')   # dans un fichier : pkill -f ne doit pas se viser lui-même
        open(script, 'w').write(re.sub(r'\b450\b', str(p.pid), cmd) + '\n')
        subprocess.run(['bash', script], capture_output=True, text=True)
        time.sleep(0.2)
        arrete = p.poll() is not None
        p.kill()
        p.wait()
        p.stdout.close()
        return arrete

    for cmd in reponses('q10'):
        if cmd.startswith('sudo ') and os.geteuid():
            continue
        dire(essai(re.sub('^sudo ', '', cmd)), '36 ' + cmd, 'arrêté')
    for cmd in ('kill 450', 'kill 450 -9', 'kill -9 calcul_fou.py', 'kill -9'):
        dire(not essai(cmd), '36, refusée : ' + cmd, 'toujours en marche')

    # 37 à 40 : les droits
    sh('touch script.sh secret.txt', d)

    def droits(cmd, fichier='script.sh'):
        sh('chmod 764 script.sh; ' + re.sub('^sudo ', '', cmd), d)
        return sh('stat -c %A ' + fichier, d)[1]

    dire(droits('true') == '-rwxrw-r--', '37 départ', droits('true'))
    for q, attendu in (('q12', '-rwxrwxrwx'), ('q13', '-rwxrw-r-x')):
        for cmd in reponses(q):
            dire(droits(cmd) == attendu, f'{int(q[1:]) + 26} {cmd}', droits(cmd))
    dire(droits('chmod 640 secret.txt', 'secret.txt') == '-rw-r-----', '40 chmod 640', droits('chmod 640 secret.txt', 'secret.txt'))
    for cmd, attendu in {'chmod a+rwx script.sh': '-rwxrwxrwx', 'chmod a=rwx script.sh': '-rwxrwxrwx', 'chmod 765 script.sh': '-rwxrw-r-x',
                         'chmod o=rx script.sh': '-rwxrw-r-x', 'chmod o+rx script.sh': '-rwxrw-r-x',
                         'chmod +x script.sh': '-rwxrwxr-x', 'chmod 666 script.sh': '-rw-rw-rw-',
                         'chmod x+o script.sh': '-rwxrw-r--', 'chmod o + x script.sh': '-rwxrw-r--'}.items():
        dire(droits(cmd) == attendu, 'retour 38 ou 39 : ' + cmd, droits(cmd))

    # 41 et 42 (un fichier caché, un sous-dossier : rm *.tmp n'y touche pas, même avec -r)
    n = R('/home/nsi')
    sh('touch a.tmp b.tmp garde.txt; mkdir sous; touch sous/c.tmp; rm *.tmp', n)
    dire(sh('ls', n)[1].split() == ['Images', 'Projets', 'TP1', 'garde.txt', 'sous'], '41 rm *.tmp', sh('ls', n)[1])
    dire(sh('touch a.tmp; rm -r *.tmp; ls sous', n)[1] == 'c.tmp', 'retour 41 : les autres dossiers', 'sous/c.tmp est là')
    sh(r'printf "NSI et NSI\nmaths\nTP de NSI\n" > notes.txt', n)
    dire(sh('cat notes.txt | grep "NSI"', n)[1] == 'NSI et NSI\nTP de NSI', '42 cat | grep', sh('cat notes.txt | grep "NSI"', n)[1])

    # ce que disent les retours et les corrections
    for libelle, cmd, attendu in (
            ('retour 9 : rmdir refuse un fichier', 'rmdir garde.txt', "rmdir: failed to remove 'garde.txt': Not a directory"),
            ('retour 10 : rm seul refuse un dossier', 'mkdir vide; rm vide', "rm: cannot remove 'vide': Is a directory"),
            ('10 : rm -d, dossier vide', 'rm -d vide; ls -d vide', "ls: cannot access 'vide': No such file or directory"),
            ('10 : rmdir refuse un dossier plein', 'rmdir sous', "rmdir: failed to remove 'sous': Directory not empty"),
            ('retour 10 : rm -r, dossier plein', 'mkdir p; touch p/a; rm -r p; ls -d p', "ls: cannot access 'p': No such file or directory"),
            ('correction 7 : cp sans -r', 'cp sous copie', "cp: -r not specified; omitting directory 'sous'"),
            ('correction 7 : cp -r', 'cp -r sous copie; ls copie', 'c.tmp'),
            ('retour 1 : cd n\'affiche rien', 'cd TP1', ''),
            ('retour 3 : mv ne te déplace pas', 'touch m; mv m m2; pwd', n),
            ('retour 17 : chown garde les droits', 'touch dr; chmod 754 dr; chown $(id -u) dr; stat -c %a dr', '754'),
            ('tête : la casse', 'touch notes.txt; ls Notes.txt', "ls: cannot access 'Notes.txt': No such file or directory"),
            ('retour 30 : TP1 n\'est pas dans Projets', 'cd Projets; cp web.html TP1/', "cp: cannot create regular file 'TP1/': Not a directory"),
            ('retour 31 : TP1 n\'est pas dans home', 'mkdir ../TP1/Archives', "mkdir: cannot create directory '../TP1/Archives': No such file or directory")):
        out = sh(cmd, n)[1]
        dire(out == attendu, libelle, out)
    dire('no help topics' in sh('help ls', n)[1], 'retour 14 : help ls', sh('help ls', n)[1])
print(f'Bilan : {juste} juste(s), {faux} faux')
sys.exit(1 if faux else 0)
