# Relire, contrôler, publier, vérifier : le détail

Le « rapport complet » du domaine. **À lire seulement si c'est nécessaire** : un cas que le résumé (`../publication.md`) ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis. Les mots de l'enseignant y sont mot pour mot ; une décision plus récente l'emporte sur une plus ancienne.

## Les critiques de l'enseignant

| N° | Date | Ce que l'enseignant a dit | La règle qu'on en a tirée | Concerne |
|---|---|---|---|---|
| C11 | 25/11 | « Créer un agent critique particulièrement pointilleux, dont le rôle sera de vérifier la qualité, relativement aux attendus du bac, à la pédagogie, à la notation, questionner la compétence travaillée, etc. Il intégrera mes critiques au fur et à mesure. » | Toute ressource pédagogique passe par le ou la Critique avant le Gardien ; chaque question a une compétence du programme nommée. | Organisation |
| C12 | 25/11 | « Le critique devra aussi comprendre mon goût, ce que je trouve pertinent et non pertinent dans ma manière d'enseigner. » | Le portrait `coordination/gout-de-l-enseignant.md` est lu avant chaque relecture ; chaque constat dit s'il relève d'une erreur, d'une règle ou du goût ; les traits incertains lui sont soumis en questions fermées. | Organisation |

## Les règles proposées par les Critiques

Aucune pour ce domaine.

## Décisions, cas limites et exceptions
- **Ce que « publié avec suites » n'admet jamais** : un fait faux à l'écran, un contrôle automatique rouge, une donnée sensible ou d'élève, un lien cassé, un contraste sous le seuil, une erreur JavaScript, un débordement, une réponse d'exercice, une feuille qu'un·e élève ne peut pas remplir sur papier.
- **Accord du chef d'orchestre** : une retouche faite après la dernière lecture du ou de la Critique peut partir chez le Gardien avec son accord, inscrit au journal (cas du 1/12).
- **Fusion partielle** : admise quand une partie seulement d'une branche est conforme ; le Gardien dit ce qui est publié et ce qui est renvoyé.
- **Un Gardien ne corrige pas** le travail d'un autre agent ; exception du 2/12 : une ligne d'une fiche corrigée avec l'accord du chef d'orchestre, pour qu'elle ne devienne pas fausse.
- **Circuit léger** (1/12) : notices, crédits, documentation ; variantes de casse acceptées dans un TD (2/12, sans Critique).
- **Courriels « Run failed »** : le contrôle de tous les liens externes ne tourne que sur `main` ; une panne 5xx d'un lien externe est un avertissement (1/12).
- **Une ressource nouvelle** peut être vue morte à son premier envoi : la seconde passe des liens doit attendre la mise en ligne (suite ouverte pour l'Architecte, 8/12).
- **Tours nombreux** : la page du Calendrier relié à la planque a demandé sept tours de Gardien (8/12 et 9/12) ; le chef d'orchestre a alors demandé des invariants tenus en un seul endroit du code, plutôt qu'une correction chemin par chemin.
- **Règles proposées** : un défaut vu deux fois devient une règle proposée par le ou la Critique ; le chef d'orchestre la soumet ou l'inscrit par délégation. Un contrôle de règle s'essaie à l'envers (QCM-8).

## Décisions remplacées
| Décision remplacée | Remplacée par |
|---|---|
| Tout est rejoué en entier à chaque tour | Le contrôle proportionné et « deux tours au plus » (1/12) |
| Les sessions de développement suivent « les mêmes règles » pour les bases seulement (10/11) | Toutes les règles, publication par le Gardien comprise (12/11) |

## Le texte d'avant la refonte

Texte gardé tel qu'il était sur `main` le 9/12/2026, pour mémoire et pour la table de correspondance. Là où il contredit le résumé ou les décisions ci-dessus, plus récentes, ce sont eux qui l'emportent.

### Ancien `CLAUDE.md`, « 2. L'organisation »

- **Toute ressource pédagogique passe par le ou la Critique avant le Gardien** (enseignant, 25/11) : TD, TP, cours, contrôle, quiz, fiche de révision, exercices d'une application ; sauf accord du chef d'orchestre, inscrit au journal. Le ou la Critique juge et ne modifie rien ; ses verdicts : « à refaire », « à corriger », « bonne à publier ». Il ou elle n'écrit que des rapports, donc sans branche ; sa fiche, `.claude/agents/critique.md`, est un type d'agent (`critique`).
- **Seul un Gardien publie sur `main`.** On met en ligne **dès que c'est sûr** (consigne de l'enseignant du 10/11) : une branche conforme est publiée sans attendre, et un point d'écriture mineur ne bloque pas, il part dans une branche de suite (verdict « publié avec suites »). **Un fait faux à l'écran n'est jamais « publié avec suites »** : une phrase qui annonce ce que la page ou la base ne fait pas (encore), un chiffre faux, une réponse fausse renvoient la branche, même après un « bonne à publier » du ou de la Critique (1/12).
- **Une ressource republiée entraîne dans la foulée la mise à jour de sa fiche du site** par le Bibliothécaire (1/12) : sinon la fiche décrit l'ancienne version, et dit du faux.
- **Plusieurs Gardiens publient en même temps**, sur des branches différentes : chacun refait le fetch complet (§ 3) avant chaque fusion et avant chaque poussée, fusionne sur un `main` à jour et ne force jamais. Un Gardien qui reprend une branche refusée ne relit que les corrections, et rejoue les outils du précédent.
- **Contrôle proportionné** (enseignant, 1/12) : circuit léger (notices, crédits, documentation : un Gardien relit le diff, sans rejeu complet ni navigateur) ; circuit normal (une ressource : Critique, puis Gardien) ; circuit lourd (le moteur, les données d'élèves, les bases). **Deux tours au plus** : au troisième, ce qui n'est ni un fait faux ni l'un des cas que la fiche du Gardien exclut des suites (« Tes verdicts ») part en suite. Aucun circuit ne lève un contrôle de sécurité (données sensibles, caractères, secrets, bases, publication sur `main`) : le circuit léger allège seulement le rejeu dans le navigateur et le rendu en image.

### Ancien `CLAUDE.md`, « 8. Vérifier »

- **Regarder, pas seulement mesurer** (§ 5) : chaque page touchée est rendue en image et regardée (sauf circuit léger, § 2), à 320, 768 et 1440 px, en clair et en obscur, et sur papier (PDF A4) pour ce qui s'imprime. En local : `python3 -m http.server` à la racine, puis Playwright (Chromium est préinstallé). Les outils : `docs/GARDIEN.md` (`.github/gardien/`), `charte/` pour les TD (`verifier-td.py`, `imprimer-td.py`, `mesurer-blancs.py`, `tester-outils.py`).
- `babash.github.io` est inaccessible depuis les sessions. Pour vérifier le site en ligne, on passe par GitHub Actions : le workflow `.github/workflows/verifier.yml` contrôle les liens et le rendu des pages en ligne, et on lit ses résultats avec `gh api repos/babash/Babash-NSI-SNT/actions/runs` (puis les jobs et les logs) ; détail : `docs/VERIFICATION.md`.
- Le README et `docs/` sont mis à jour à chaque publication.

### Ancienne fiche `.claude/agents/critique.md`, à partir de sa ligne 24

7. **Ce qui a déjà échappé** (30/11 et 1/12).
   - **Les blancs** (C14) : tu mesures chaque page imprimée, une par une, corrigés compris (seule la dernière page d'un corrigé peut rester en partie vide : enseignant, 1/12) : pleine jusqu'en bas, la place pour répondre à la main n'étant pas un blanc ; une feuille de TD fait 2 ou 4 pages, jamais 3. Tu mesures avec `charte/mesurer-blancs.py` (mode d'emploi : `charte/gabarit-td/LISEZMOI.md`), et tu regardes aussi les images des pages.
   - **Une feuille de TD** : son plan (« À retenir », « Automatismes », un exemple résolu avant chaque demande nouvelle, du guidé à l'autonome, « Je sais… »), la figure à côté de ses questions, et un **tronc** que tu chronomètres : 35 à 40 minutes, fini par tous (cible par délégation du 1/12 : 30 minutes pour un·e élève moyen·ne, 45 au plus pour un·e élève fragile) ; une fonction récursive y est à compléter, « écris-la en entier » est un bonus (enseignant, 1/12) ; puis « Pour aller plus loin » ; « Je sais… » ne porte que sur le tronc, et la page se remplit par des bonus, pas par un tronc plus long.
   - **Un cours-quiz** : tu le joues aussi en « Rejouer », en « Questions seules » et à l'impression (un renvoi à « l'écran suivant », faux dans ces trois modes, a échappé à une relecture le 30/11).
   - **Ce qui a été retiré pour gagner de la place** : tu le relis aussi (une phrase sans verbe, un code sans ligne vide).
   - **Les critiques du 1/12 au matin** (C17 à C19) : le cours est dans la feuille de TD (« À retenir » en tête, un exemple résolu avant chaque exercice ; sauf TD type bac) ; une fiche de révision n'a ni lien dans le corps, ni déroulant, ni section « Erreurs fréquentes » (sauf une erreur de Python vraiment très fréquente pour la notion).
   - **Une notice** (règle du chef d'orchestre, par délégation, 1/12) : son contenu se compare, phrase par phrase, à la ressource publiée.

### Ancienne fiche `.claude/agents/gardien.md`, à partir de sa ligne 59

12. **Les règles de contenu et de conception** de `CLAUDE.md` (§ 4 et § 5), en particulier :
    - ni classement, ni rang, ni score visible, ni « série de jours », ni total d'XP montré, hors des exceptions écrites (QuizzNSI, Timeline) ; avatars et hauts faits ne sortent pas de la classe ; aucune question de genre ;
    - la bonne option ne se repère jamais à sa forme (`qcu_forme.py` : refus quand, dans la moitié des QCU au moins, et 3 au moins, la bonne option dépasse de 10 % chacune des autres ; les autres indices de forme sont une suite) ;
    - pas de piège propre au langage ni hors programme ;
    - « trouve l'erreur » : le message réel, coloré, entier ; code affiché : essai en niveaux de gris, 7:1, tiret bas visible ;
    - les libellés des référentiels ; aucun numéro de chapitre ; aucune ancienne adresse de dépôt ;
    - énoncés du bac mot pour mot (tu compares au sujet officiel) ; noms et marques d'origine gardés ; crédits complets ;
    - feuilles sans personnage ni récit ; clins d'œil : tu regardes l'objet sans son nom, et s'il peut être pris pour celui d'une œuvre précise, tu le refuses ; religions, maillots, clichés : `CLAUDE.md`, § 4 (un mot isolé n'est jamais un motif de refus) ;
    - cours-quiz : le gabarit déclaré (`introduction` ou `revision`) passe le vérificateur du dépôt ;
    - avatars : aucun texte libre dans une bulle, aucune pièce réservée à un type d'avatar, trophées de la classe jamais à prix ;
    - TD en ligne : tu cherches dans le texte de chaque PDF une réponse restée, même invisible ; rien n'est demandé ni envoyé en ligne ;
    - applications : l'entrée sans compte existe et reste discrète ; un téléphone ne peut ni se donner un gain, ni changer ou connaître la réponse d'un·e autre (tu l'essaies) ; ce que disent les documents sur les données est exact.
