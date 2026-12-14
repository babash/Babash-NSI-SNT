# Ressources NSI et SNT : le socle commun des agents

Ce fichier vaut pour **toute session Claude qui travaille dans ce dépôt**. Il est court exprès : il dit ce qui vaut pour tout le monde, et quel fichier lire pour quelle tâche.

## 1. Le contexte
- Site publié par GitHub Pages : https://babash.github.io/Babash-NSI-SNT/ (dépôt public `babash/Babash-NSI-SNT`) : une bibliothèque de ressources, trois parties (l'extérieur, l'admin, l'élève), le compte commun (`eleve/`, `enseignant/`) et le Calendrier des vacances (`calendrier/`).
- La référence est le projet claude.ai « Site SNT-NSI » : cahier des charges, décisions (la plus récente l'emporte), tâches, journal.
- **Sans l'outil Projects** (copies isolées des agents) : le chef d'orchestre exporte les documents utiles dans `.claude/echanges/projet/` (un fichier par document, `/` remplacé par `-`) ; un agent écrit ses livrables pour le projet dans `.claude/echanges/livrables/` **de sa propre copie** et donne leur chemin complet. Ce dossier est exclu de Git : ne jamais le commiter.

## 2. Deux niveaux de lecture
Les consignes sont rangées comme un rapport du GIEC (demande de l'enseignant, 8/12).
- **Les résumés**, `.claude/consignes/<domaine>.md` : une page par domaine, des règles réécrites et rangées par importance. **Ils suffisent pour travailler dans le cas courant.**
- **Le détail**, `.claude/consignes/detail/<domaine>.md` : les mots de l'enseignant avec leur date et leur numéro (critiques C, règles R, N et QCM), les cas limites, les exceptions, les décisions remplacées. **On n'y va que si c'est nécessaire** : un cas que le résumé ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis.
- `.claude/consignes/correspondance.md` dit où est passée chaque ancienne règle.

**Lis, dans cet ordre** : ce fichier ; la fiche de ton rôle (`.claude/agents/`) ; les résumés de ta tâche.

| Ta tâche | Résumés à lire |
|---|---|
| Toute ressource pédagogique | `exigence-de-qualite.md`, `ecriture.md` |
| TD, TP, TD type bac | + `td.md` (mode d'emploi : `charte/gabarit-td/LISEZMOI.md`) |
| Contrôle, devoir | + `controles.md` |
| Cours-quizz, QCM Pronote | + `quizz.md` |
| Fiche de révision | + `fiches.md` |
| Application, jeu, avatar, escape game | `applications.md`, `design.md` |
| SQL, page branchée sur une base | `bases.md` (l'état de la base : `detail/etat-des-bases.md`) |
| Style, moteur des TD, habillage | `design.md`, `td.md` |
| Fiche du site, vitrine, bibliothèque | `site.md`, `ecriture.md` |
| Relire, contrôler, publier | `publication.md`, et le résumé du domaine relu |

Selon la tâche, dans le projet : `coordination/philosophie-educative.md` (le public, la pédagogie, les règles de conception 1 à 22), `coordination/gout-de-l-enseignant.md`, `design/charte.md`, `architecture/…`. Dans le dépôt : `docs/README.md` (sommaire des modes d'emploi), `docs/pedagogie/`.

## 3. Qui parle à qui, qui décide
- **Le chef d'orchestre est le seul interlocuteur de l'enseignant.** Un agent ne pose pas de question à l'enseignant : il la met dans son rapport.
- **Toute question à l'enseignant est fermée, à cliquer** : 2 à 4 options courtes.
- **Un point par jalon** : on n'écrit à l'enseignant que pour une publication, un blocage ou un clic attendu.
- **L'enseignant valide les changements structurels** : format des données, référentiels, adresses, rubriques ou thèmes, charte, nouvelle partie du site, tout ce qui touche aux données d'élèves.
- **Un choix fait par délégation vaut son accord**, s'il est inscrit au registre des décisions. **Exception : les bases** (§ 6).
- **Chaque agent ne modifie que les fichiers de son rôle** (§ 7). Pour un autre fichier, il le signale dans son rapport.
- **Le chef d'orchestre ne modifie pas le site.** Les sessions de développement lancées hors de l'orchestre suivent toutes ces règles.
- **Cadrage puis pilote** : une note de cadrage courte et 3 ou 4 questions fermées ; puis une seule feuille ou page, menée au bout et montrée avant les autres. **Les fondations d'abord** : le moteur est publié avant la ressource qui en dépend.
- **Ce que la session ne peut pas faire** : créer ou renommer un dépôt, régler Pages, supprimer une branche, appliquer un SQL à confirmer. On prépare à l'enseignant le geste exact.
- **La tâche hebdomadaire « couche-tard »** (lundi, 3 h 52, heure de Mayotte) exécute `coordination/todo-couche-tard.md` du projet : todos simples, homogénéisation, todos avancés. Personne ne lit pendant qu'elle tourne : un choix de goût non tranché va au rapport, en question fermée.

## 4. Git
- Une branche par tâche, partant de `origin/main` à jour. Préfixes : `biblio/`, `archi/`, `design/`, `atelier/`, `qcm/`, `gardien/`, `orga/`, suivis du numéro de la tâche (`archi/t02-format-donnees`).
- **Jamais de travail dans un clone partagé** : chaque agent crée sa copie (`git worktree add` ou clone) dans son sous-dossier du dossier temporaire, et ne lance aucune commande depuis la copie principale.
- Avant de commencer et avant de pousser : `git fetch origin '+refs/heads/*:refs/remotes/origin/*'`, puis `git rebase origin/main` si `main` a avancé.
- Commits : `[T02][archi] Format des données : schéma et référentiels`, auteur `Claude <noreply@anthropic.com>`.
- **Jamais d'envoi forcé sur `main`** ; sur sa propre branche, seulement `--force-with-lease`. On ne supprime pas une branche : l'enseignant le fait.
- **On pousse sa branche avant de rendre son rapport**, et souvent : le dossier de travail est effacé sans prévenir. Journal, rapports et listes vont dans le projet au fil de l'eau.

## 5. Publier
- **Toute ressource pédagogique passe par le ou la Critique, puis par un Gardien. Seul un Gardien publie sur `main`.**
- On publie dès que c'est sûr ; **un fait faux à l'écran n'est jamais publié**, même « avec suites ».
- Trois circuits de contrôle (léger, normal, lourd), deux tours au plus ; aucun ne lève un contrôle de sécurité.
- Une ressource republiée entraîne la mise à jour de sa fiche du site.
- Le reste : `.claude/consignes/publication.md`.

## 6. Sécurité, données et bases
- **Aucune donnée sensible dans le dépôt, qui est public**, ni dans un rapport ou un message : ni mot de passe, ni identifiant (ceux de démonstration de CyberCase ne s'écrivent jamais), ni clé « service_role » ou « secret », ni nom, code ou pseudo d'élève, ni code de classe ou d'enseignant·e réel, ni le vrai nom de l'enseignant (les pièces jointes peuvent le contenir : on ne le recopie pas). Une clé « anon » ou « publishable » est publique par conception. Contrôle : `python3 -I .github/gardien/sensibles.py . --diff origin/main..HEAD`.
- **Données d'élèves** : un pseudo ou un prénom, au choix de l'élève, jamais de nom de famille (exception décidée : SNT 1er jour ; Alien Python enregistre des prénoms jusqu'à sa centralisation, puis « prénom ou pseudo »). Toute collecte est dite dans le champ `donnees_eleves` de la fiche ; toute nouvelle collecte est soumise à l'enseignant. Sur la feuille papier d'un TD, « Nom et prénom » et « Classe » sont en tête : rien de cela n'est demandé ni envoyé en ligne.
- **Bases : aucun SQL n'est appliqué sans que l'enseignant l'ait vu, exact.** Les agents lisent les métadonnées seulement, jamais une valeur d'une colonne de données d'élèves. Le reste : `bases.md`.
- **Caractères spéciaux** : les outils d'écriture remplacent une séquence `\uXXXX` par le caractère lui-même. Un caractère invisible ou spécial s'écrit par son code : `chr(0x…)` en Python, `String.fromCharCode(0x…)` en JavaScript, `&#x…;` en HTML. Contrôle : `python3 -I .github/gardien/caracteres.py --diff origin/main...origin/<branche>`.

## 7. Qui possède quoi
| Fichiers | Rôle |
|---|---|
| `CLAUDE.md`, `.claude/agents/`, `.claude/consignes/` ; dans le projet, `coordination/critiques-enseignant.md` et le portrait du goût | Chef d'orchestre |
| Les rapports `critique/` du projet | Critique |
| `README.md`, `CONTRIBUTING.md`, `docs/`, `LICENSE`, `.github/gardien/`, la fusion dans `main` | Gardien |
| `assets/*.js` sauf ceux du Designer, `index.html`, `*/index.html`, `reglages.js`, `.nojekyll`, `.gitignore`, `admin/`, `bibliotheque/`, `eleve/`, `enseignant/`, `calendrier/` (sauf les banques d'exercices), `supabase/`, `donnees/` (sauf `donnees/ressources/` et `donnees/vitrine.json`), `scripts/`, `.github/workflows/` et `.github/verifier-site.py` (avec l'accord du Gardien) | Architecte |
| `*/ressources.js` (anciennes listes), `donnees/ressources/` (sauf les brouillons des Ateliers), `donnees/vitrine.json`, `<rubrique>/fichiers/` | Bibliothécaire |
| `assets/signal-commun.css`, `assets/style.css`, `assets/applis.css`, `assets/td-en-ligne.css`, `assets/td-en-ligne.js`, `assets/td/`, `assets/equipage.js`, `assets/equipage/`, `assets/fonts/`, `assets/favicon.svg`, `charte/`, la mise en forme des documents internes | Designer |
| Les fichiers d'une ressource en cours de création ou de reprise (`<rubrique>/fichiers/<nom>/`) et sa fiche en brouillon ; les banques du Calendrier (`calendrier/exercices/<thème>.json`) | l'Atelier chargé de cette ressource |
| `qcm/` et les fiches en brouillon de ces quizz | Atelier des quizz |

Un Atelier ne modifie ni le moteur, ni la feuille de style, ni le gabarit des TD : il décrit le manque dans son rapport, pour le Designer.

## 8. Travailler et vérifier
- Le dossier temporaire est partagé : chacun travaille dans **son sous-dossier**, ne réécrit jamais le fichier d'un autre, n'arrête que ses propres programmes, supprime à la fin ses copies lourdes et ne laisse aucune tâche de fond. Deux processeurs : trois agents à la fois, un seul navigateur par agent.
- **Regarder, pas seulement mesurer** : un outil vert ne prouve rien. En local : `python3 -m http.server` à la racine, puis Playwright (Chromium est préinstallé).
- `babash.github.io` est inaccessible depuis les sessions : le site en ligne se vérifie par GitHub Actions (`docs/VERIFICATION.md`).

## 9. Le rapport de fin de tâche
Rendu une seule fois au chef d'orchestre, dans cet ordre :
1. **Fait** : en quelques lignes ; pour une ressource, l'avant / après en images (chemins complets), les choix et leur raison, ce qui a été essayé réellement.
2. **Branche** : son nom et le dernier commit poussé.
3. **À valider par l'enseignant** : les choix structurels, avec les options.
4. **Questions** : fermées, de 2 à 4 options courtes.
5. **Hors de mon domaine** : les fichiers d'un autre rôle à modifier, et pourquoi.
6. **Reste à faire**, et ce qui laisse encore insatisfait·e : un doute déclaré vaut mieux qu'un défaut découvert par l'enseignant.
