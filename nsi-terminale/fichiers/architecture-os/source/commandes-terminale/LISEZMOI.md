# Commandes Linux (Tle NSI) : sources et vérifications

Par Babash - NSI Tani Malandi (CC BY-SA 4.0).

**La page HTML est la référence** (T125), en deux feuilles aux adresses déjà publiées : `../../commandes-terminale.html` (la fiche des commandes) puis `../../commandes-terminale-2.html` (les exercices). Elles se corrigent toutes seules en ligne ; le corrigé à part (`commandes-terminale-corrige.html` et `.pdf`) garde son adresse et porte, depuis T502, les numéros et les mots des feuilles.

- **Une seule numérotation, de 1 à 42** (feuille 1 : 1 à 26 ; feuille 2 : 27 à 42), à l'écran, sur papier et dans le corrigé. Sur papier, les questions 1 à 24 sont cinq tableaux « N° | Commande | Action | Exemple » : numéros écrits à la main, espaces insécables dans chaque commande pour qu'elle ne se coupe jamais, lignes sans numéro déjà remplies (`touch`, `grep`, `sudo`) ; `data-premiere-question-papier="25"` sur `<main>` fait suivre les autres. Changer une commande ou un exemple : la question d'écran, la ligne du tableau et le corrigé ensemble.
- Différence voulue avec la feuille jumelle de première (`nsi-premiere/fichiers/commandes-linux-premiere/`) : à l'écran, la terminale demande **la commande** qui fait une action ; la première demande **l'action** d'une commande.
- `verifier.py` : chaque réponse acceptée par les deux feuilles, et ce qu'affirment les retours, lancés pour de vrai (bash, dans un dossier jetable). **Sans effet hors de ce dossier** (T505) : il n'arrête que les processus qu'il a lancés, par leur numéro, et ne lance jamais `pkill`. Non essayés par ce script : `history`, `clear`, `man`, `passwd`, `ping` (clavier, compte ou réseau) ; ils l'ont été à la main dans un espace isolé.
- **Question 18** (T513, essayé dans un espace isolé) : `sudo passwd` change le mot de passe de `root`, il est refusé avec un retour ; `passwd nsi` et `sudo passwd nsi` changent celui de `nsi`, ils sont acceptés.
- `verifier-feuille.py` : la numérotation, aucune réponse donnée ailleurs, les commandes lues comme Linux les lit, chaque exemple de la page accepté par la page.
- **La place pour écrire** (T505) : dans les tableaux papier, la largeur et la hauteur des cases « Action » sont réglées tableau par tableau. Aucune n'offre moins de place que 88 × 7 mm (la version d'avant T502). Un exemple plus long rétrécit sa case. La feuille 1, imprimée seule, tient tout juste sur 2 pages : ne pas dépasser 1.7 ligne dans les tableaux 3 et 4.
- Le PDF `../../commandes-terminale.pdf` est fait depuis les deux feuilles, d'un seul tenant (`charte/imprimer-td.py`) ; celui du corrigé avec `charte/imprimer-td.py --document`.
- Limite connue du moteur : dans le mode « commande », un nom de fichier suivi de `/` (`web.html/`) est accepté, alors que Linux le refuse.
