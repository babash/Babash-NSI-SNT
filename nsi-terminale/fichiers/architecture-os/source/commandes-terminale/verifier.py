#!/usr/bin/env python3
"""Commandes Linux (Tle NSI, deux feuilles) : les réponses et ce qu'affirment les retours, obtenus par exécution.

Usage : python3 -I verifier.py   (bash, coreutils, procps)
Dans un dossier jetable (supprimé à la fin), on recrée /home/nsi/{TP1,Projets,Images}, puis on lance chaque réponse
acceptée par la feuille 2 depuis le dossier de la consigne : l'effet attendu doit être là (et l'original toujours en
place pour une copie). Les droits sont lus avec stat, l'arrêt forcé est essayé sur un vrai processus qui refuse SIGTERM.
Puis les réponses acceptées par la feuille 1, complétées par un argument quand il en faut un, et les faits que disent les
retours et les corrections des deux feuilles (T502, T505).
Les réponses qui commencent par sudo ne sont essayées qu'en root, sans le mot sudo.
Sans effet hors du dossier jetable (T505) : le script ne vise que les processus qu'il a lancés, par leur numéro. Il ne lance
jamais pkill (qui viserait toute la machine) : pgrep, borné à ses propres enfants, dit qui serait choisi, sans signal. Il ne
lance pas non plus « kill PID -9 » : bash y lit un groupe de processus, le groupe 9.
Non essayés ici, parce qu'ils demandent un clavier, un réseau ou un vrai compte : history, clear, man, passwd, ping.
Code de sortie : 0 si tout est juste, 1 sinon.
"""
import html
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
PAGE1 = os.path.join(ICI, '..', '..', 'commandes-terminale.html')
PAGE2 = os.path.join(ICI, '..', '..', 'commandes-terminale-2.html')
faux = juste = 0


def dire(ok, libelle, obtenu=''):
    global faux, juste
    juste, faux = juste + bool(ok), faux + (not ok)
    print('juste :' if ok else 'FAUX  :', libelle, '->', str(obtenu).replace('\n', ' '))


def sh(cmd, cwd):
    env = {'LC_ALL': 'C', 'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': racine}
    r = subprocess.run(['bash', '-c', 'umask 022; ' + cmd], cwd=cwd, env=env, capture_output=True, text=True, input='y\n', timeout=20)
    return r.returncode, (r.stdout + r.stderr).strip()


def reponses(qid, page=PAGE2):
    t = open(page, encoding='utf-8').read()
    m = re.search(r'id="%s" (?:data-support="ecran" )?data-comparer="commande" data-etiquette="\$" data-reponse="([^"]*)"' % qid, t)
    return html.unescape(m.group(1)).split('|')


with tempfile.TemporaryDirectory() as racine:
    def R(chemin):
        return os.path.join(racine, chemin.lstrip('/'))

    def arbre():
        sh('rm -rf home && mkdir -p home/nsi/TP1 home/nsi/Projets home/nsi/Images && echo page > home/nsi/Projets/web.html '
           '&& touch home/nsi/Images/plage.png', racine)

    def absolu(cmd):   # les chemins absolus de la feuille, ramenés dans le dossier jetable
        return re.sub(r'(?<=[\s"\'])/home', R('/home'), cmd)

    # 27 à 31 : (dossier de départ, ce qu'on regarde après, ce qu'on doit lire)
    CAS = {
        'q1': ('/home/nsi/TP1', 'pwd', '/home/nsi/Projets'),
        'q2': ('/home/nsi/Projets', 'pwd', '/home/nsi'),
        'q3': ('/home/nsi/TP1', None, 'plage.png'),
        'q4': ('/home/nsi/Projets', 'cat "%s" "%s"' % (R('/home/nsi/TP1/web.html'), R('/home/nsi/Projets/web.html')), 'page\npage'),
        'q5': ('/home/nsi', 'ls -F "%s"' % R('/home/nsi/TP1'), 'Archives/'),
    }
    for q, (depart, controle, attendu) in CAS.items():
        for cmd in reponses(q):
            arbre()
            rc, out = sh(absolu(cmd) + ('\n' + controle if controle else ''), R(depart))
            out = out.replace(racine, '')
            dire(rc == 0 and (attendu in out if q in ('q3', 'q4') else out.split('\n')[-1] == attendu), f'{int(q[1:]) + 26} {cmd}', out)

    # 36 : un vrai processus nommé calcul_fou.py, qui refuse la demande d'arrêt (SIGTERM)
    arbre()
    d = R('/home/nsi/TP1')
    open(os.path.join(d, 'calcul_fou.py'), 'w').write(
        'import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\nprint("pret", flush=True)\ntime.sleep(30)\n')

    def sans_sudo(cmd):   # sudo lance /bin/kill, et non le kill du shell (qui seul connaît -n)
        return re.sub('^sudo ', '', re.sub('^sudo kill', '/bin/kill', cmd))

    def essai(cmd):
        p = subprocess.Popen([sys.executable, 'calcul_fou.py'], cwd=d, stdout=subprocess.PIPE, text=True)
        p.stdout.readline()
        m = re.fullmatch(r'pkill (-\w+) -f (\S+)', cmd)
        if m:   # qui pkill choisirait-il, parmi nos seuls enfants ? puis le même signal, au seul numéro de notre processus
            vus = subprocess.run(['pgrep', '-P', str(os.getpid()), '-f', m[2]], capture_output=True, text=True).stdout.split()
            cmd = f'kill {m[1]} 450' if vus == [str(p.pid)] else 'false'
        sh(re.sub(r'\b450\b', str(p.pid), cmd), d)
        time.sleep(0.2)
        arrete = p.poll() is not None
        p.kill()
        p.wait()
        p.stdout.close()
        return arrete

    for cmd in reponses('q10'):
        if cmd.startswith('sudo ') and os.geteuid():
            continue
        dire(essai(sans_sudo(cmd)), '36 ' + cmd, 'arrêté')
    for cmd in ('kill 450', 'kill -9 calcul_fou.py', 'kill -9'):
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

    # 1 à 24 : les réponses acceptées par la feuille 1, une par une, dans un dossier refait à chaque fois
    b = R('/bac')

    def bac():
        sh('rm -rf bac && mkdir -p bac/Documents bac/dossier_vide bac/tmp && cd bac && touch Documents/b && for f in a.txt b.txt doc.txt ancien.txt td.txt '
           'fichier fichier.txt fichier.temp notes.txt config.conf a.py devoirs.py script.sh; do echo page > $f; done', racine)

    def contenu():
        return {os.path.relpath(os.path.join(x, y), b) for x, ds, fs in os.walk(b) for y in ds + fs}

    # question : ce qu'on ajoute à une commande donnée sans argument
    AJOUT = {6: 'neuf', 7: 'a.txt neuf', 8: 'a.txt neuf', 9: 'fichier', 10: 'dossier_vide', 12: 'a.txt', 15: 'cd', 17: '[nom] a.py'}
    MOTS = {'[source]': 'a.txt', '[destination]': 'neuf', '[commande]': 'cd', '[droits]': '700', '/tmp/': 'tmp/', '[chemin]': 'Documents'}
    for num in (1, 2, 3, 6, 7, 8, 9, 10, 12, 13, 15, 16, 17, 19, 20, 22, 23):
        for rep in reponses('q%d' % num, PAGE1):
            cmd = re.sub('^sudo ', '', rep)
            if (cmd != rep or num == 17) and os.geteuid():
                continue
            if num in (20, 23) and not sh('command -v ' + cmd.split()[0], racine)[1]:
                print("non essayée (commande absente d'ici) :", num, rep)
                continue
            bac()
            avant = contenu()
            if num == 13:
                cmd = {'find': 'find . -name a.py', 'find -name': 'find -name a.py', 'find . -name': 'find . -name a.py',
                       'find [dossier] -name [nom]': 'find . -name a.py'}.get(cmd, cmd)
            elif num == 16:
                cmd = 'chmod 700 script.sh' if cmd == 'chmod' else cmd if 'script.sh' in cmd or ']' in cmd else cmd + ' script.sh'
            elif num in AJOUT and all(m.startswith('-') for m in cmd.split()[1:]):
                cmd += ' ' + AJOUT[num]
            for x, y in MOTS.items():
                cmd = cmd.replace(x, y)
            cmd = cmd.replace('[dossier]', {6: 'neuf', 10: 'dossier_vide'}.get(num, 'Documents')).replace('[fichier]', {16: 'script.sh', 17: 'a.py'}.get(num, 'fichier'))
            cmd = cmd.replace('[nom]', 'neuf') if num == 6 else re.sub(r'\[nom\]|prof', str(os.geteuid()), cmd)
            if num == 10 or (num == 3 and 'dossier' in cmd):
                sh('mkdir -p dossier', b)
                avant = contenu()
            args = [m for m in cmd.split()[1:] if not m.startswith('-')]
            lancee = cmd + ' -b -n 1' if num == 20 else cmd   # top : une seule image, sans clavier
            rc, out = sh(lancee + {3: '; pwd', 16: '; stat -c %a script.sh', 17: '; stat -c %u a.py'}.get(num, ''), b)
            apres = contenu()
            neufs, partis = apres - avant, avant - apres
            ok = {1: out == b, 3: out != b and out.startswith(racine.rsplit('/', 1)[0]), 6: neufs == {args[0]} if args else False,
                  7: bool(len(args) == 2 and not partis and (neufs == {args[1]} or neufs == {args[1] + args[0]} or args[1] == 'b.txt')),
                  8: bool(len(args) == 2 and partis == {args[0]} and args[1] in apres), 9: bool(args) and partis == {args[0]},
                  10: bool(args) and partis == {args[0]}, 12: out == 'page', 13: out.endswith(('a.py', 'fichier.txt')),
                  16: rc == 0 and out != '644', 17: rc == 0 and out == str(os.geteuid())}.get(num, rc == 0 and bool(out))
            dire(ok, f'{num} {rep}' + ('' if cmd == rep else f' (lancée : {cmd})'), out[:70])

    # 11 : une vraie archive ; 21 : un vrai processus, le nôtre, par son numéro
    with zipfile.ZipFile(os.path.join(b, 'archive.zip'), 'w') as a:
        a.writestr('dedans.txt', 'page')
    if sh('command -v unzip', b)[1]:
        dire('dedans.txt' in sh('unzip archive.zip; ls dedans.txt', b)[1].split('\n')[-1], '11 unzip archive.zip', 'dedans.txt est là')
    for rep in reponses('q21', PAGE1):
        if rep.startswith('sudo ') and os.geteuid():
            continue
        p = subprocess.Popen(['sleep', '30'])
        cmd = sans_sudo(rep)
        cmd = re.sub(r'\[PID\]|PID|1234', str(p.pid), cmd)
        cmd = cmd if str(p.pid) in cmd else f'{cmd} {p.pid}'
        sh(cmd, b)
        time.sleep(0.1)
        dire(p.poll() is not None, '21 ' + rep, 'arrêté')
        p.kill()
        p.wait()

    # ce que disent les retours et les corrections
    for libelle, cmd, attendu in (
            ('retour 9 : rmdir refuse un fichier', 'rmdir garde.txt', "rmdir: failed to remove 'garde.txt': Not a directory"),
            ('retour 10 : rm seul refuse un dossier', 'mkdir vide; rm vide', "rm: cannot remove 'vide': Is a directory"),
            ('10 : rm -d, dossier vide', 'rm -d vide; ls -d vide', "ls: cannot access 'vide': No such file or directory"),
            ('10 : rmdir refuse un dossier plein', 'rmdir sous', "rmdir: failed to remove 'sous': Directory not empty"),
            ('retour 10 : rm -r, dossier plein', 'mkdir p; touch p/a; rm -r p; ls -d p', "ls: cannot access 'p': No such file or directory"),
            ('correction 7 : cp sans -r', 'cp sous copie', "cp: -r not specified; omitting directory 'sous'"),
            ('correction 7 : cp -r', 'cp -r sous copie; ls copie', 'c.tmp'),
            ('retour 1 : cd ne donne pas de réponse', 'cd TP1', ''),
            ('retour 2 : dir existe sous Linux', 'mkdir l; touch l/a; dir l', 'a'),
            ('retour 12 : head, dix lignes au plus', 'seq 30 | head | wc -l; seq 30 | tail | wc -l', '10\n10'),
            ('retour 42 : une ligne avec un nombre', 'echo "NSI : 15 sur 20" > n.txt; cat n.txt | grep "NSI"', 'NSI : 15 sur 20'),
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
