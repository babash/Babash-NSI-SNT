# L'organisation du dépôt

*Les dossiers et les fichiers du site. Retour au [README](../README.md).*

Le site est publié par GitHub Pages à partir de la branche `main`, par le workflow « Publier le site » ([la mise en ligne](VERIFICATION.md#la-mise-en-ligne)) : les pages et les fichiers déposés sont en ligne à la même place, sous `https://babash.github.io/Babash-NSI-SNT/`, avec les fichiers de la bibliothèque, construits à la publication et jamais commités ([Activer GitHub Pages](REUTILISER.md#activer-github-pages-une-seule-fois)).

```
README.md                   la présentation du site
CONTRIBUTING.md             les règles du travail sur GitHub
docs/                       la documentation : ce fichier et les autres (sommaire : docs/README.md)
  pedagogie/                la pédagogie : philosophie, règles universelles, types de ressources
LICENSE                     la licence MIT du code
CLAUDE.md                   le socle commun de l'équipe d'agents
.claude/agents/             la fiche de chaque rôle (dont celle du ou de la Critique, depuis le 25/11/2026)
.claude/consignes/          les règles par domaine : un résumé d'une page chacun (depuis le 14/12/2026)
  detail/                   le détail de chaque domaine, à lire seulement si c'est nécessaire
index.html                  l'accueil (ne pas toucher)
reglages.js                 titre du site, liste des rubriques, textes du pied de page
snt/
  ressources.js             l'ancienne liste de la rubrique SNT, plus lue depuis le 17/11/2026
  fichiers/                 ← les PDF et fiches de la rubrique SNT
    capytale/<id>/          les activités Capytale : notebook (.ipynb), page de lecture, fichiers à joindre
    <dossier>/<td>/         un TD au style « Signal pirate » : sa page en ligne (index.html, feuille-2.html…) ;
                            son PDF, à côté (<td>.pdf), est sa feuille vierge ; source/ garde le LaTeX
                            d'origine et le script qui calcule les réponses
  index.html                (ne pas toucher)
nsi-premiere/   …           même organisation pour chaque rubrique
nsi-terminale/  …
pp/             …
autres/         …
bibliotheque/               l'onglet Bibliothèque (ne pas toucher)
  annales/                  la page des annales du bac NSI par notion (assets/annales.js), liée
                            depuis la bibliothèque
admin/                      l'espace administrateur (ADMIN.md ; ne pas toucher)
eleve/                      le compte commun, côté élève (« Ma planque » : l'avatar, la boutique, les
                            trophées, les hauts faits, la classe), en service depuis le 24/11/2026 sur
                            la base (fonctions commun_…) : sans lien depuis le site, non indexé
                            (assets/planque.js, assets/compte-commun.js ; docs/COMPTE-COMMUN.md)
enseignant/                 l'espace enseignant·e du compte commun, en service de la même façon
                            (assets/espace-enseignant.js ; QR codes : assets/qrcode-generator.js) ;
                            COMPTE_COMMUN_EN_LIGNE: false dans reglages.js les remet en démonstration
calendrier/                 le Calendrier des vacances, en service depuis le 20/11/2026 : la page des élèves
                            (index.html), l'espace enseignant·e (prof.html), les banques d'exercices
                            (exercices/, contrôlées à chaque envoi et à chaque publication ; depuis le 1/12/2026,
                            exercices/outils/aides_orphelines.py signale une aide qui cite un nom absent du code de
                            sa question, à lancer à la main ; le format et ses règles : exercices/LISEZMOI.md, qui
                            demande depuis le 15/12/2026 de garder à côté de chaque banque nouvelle le script qui la
                            fabrique et calcule ses réponses, exercices/outils/<thème>.py ; les 9 banques publiées
                            n'ont pas encore le leur) et les migrations de sa base (supabase/, voir SUPABASE.md)
assets/                     mise en page et fonctionnement (ne pas toucher)
  signal-commun.css         la palette et les polices communes au site et aux TD (style « Signal
                            pirate », 21/11/2026), leur seule source depuis le 24/11/2026 ;
                            style.css, chargé après lui : la mise en page du site
  td-en-ligne.js, .css      le moteur des TD en ligne auto-correctifs (Python, avec Pyodide, chargé
                            à la demande depuis jsDelivr, jamais copié dans le dépôt) et leur style
                            « Signal pirate » : une seule feuille de style pour l'écran clair,
                            l'écran obscur et le papier, qui charge signal-commun.css (@import)
  td/                       les dessins des TD, repris par le bandeau du site : les 4 bandeaux qui
                            tournent (avec leurs variantes de 20 mm pour les contrôles et leurs
                            versions obscures), la marge et le margouillat caché
                            (places-margouillat.json : ses cachettes) ; refaits par
                            charte/bandeaux-td.py
  fonts/                    les polices des TD et du site, hébergées sur le site (aucun appel à un
                            serveur de polices), avec leurs licences (LISEZMOI.md) ; et, depuis le
                            28/12/2026, Inter et DejaVu Sans Mono, qu'aucune page ne charge, pour les
                            PDF que fait charte/imprimer-td.py --document
  equipage.js, equipage/    le moteur d'avatars (pixel art, sans dépendance ; version 2.4 depuis le
                            15/12/2026, avec l'interface des applications de jeu, le tee-shirt
                            noir à tête de mort, un haut à gagner (2.3), et l'état « marche » (2.4),
                            qu'aucune page du site n'utilise encore) ; equipage/ : son contrat
                            (LISEZMOI.md), son catalogue (catalogue.json) et le fichier des
                            applications (applis.json : les phrases de la liste fermée, les gestes,
                            les objets de trophée et leurs hauts faits), générés depuis le module par
                            charte/equipage-donnees.js : ne pas les modifier à la main
  applis.css                le socle d'habillage des applications de jeu (le design du site et une
                            touche propre à chacune, data-appli), chargé après signal-commun.css ;
                            mode d'emploi : charte/applis.md
charte/                     les pages de démonstration du Designer, sans lien depuis le site et non
                            indexées, et les outils des TD : le gabarit (gabarit-td/ : le modèle
                            commenté, un exemple rendu et LISEZMOI.md, le mode d'emploi des
                            Ateliers), le TD pilote (td-pilote/, avec son PDF), le script qui crée
                            le squelette d'un TD (nouveau-td.py), le vérificateur de ses réponses
                            (verifier-td.py), le script qui fait le PDF depuis la feuille vierge et
                            contrôle sa mise en page (imprimer-td.py, qui réunit aussi les
                            feuilles d'un TD en un seul PDF), celui qui dessine les bandeaux
                            (bandeaux-td.py), celui qui les répartit entre tous les TD
                            (reattribuer-bandeaux.py), celui qui refait la police « TD Symboles »
                            (symboles-td.py), celui qui refait les polices des PDF de documents
                            (polices-documents.py), celui qui fait continuer les numéros des questions
                            d'une feuille à l'autre (numeroter-feuilles.py), celui qui essaie les
                            outils des TD sur des témoins de fuite (tester-outils.py), celui qui
                            joue le moteur des TD dans Chromium (tester-moteur.py, --tout pour
                            toutes les pages), celui qui mesure le blanc, la densité et les
                            trous des pages d'un PDF (mesurer-blancs.py, ses témoins figés dans
                            essais/, et essais/essai-remplir.py, l'essai des réglages papier
                            sur la feuille 1 des arbres), le guide de mise en page au cas par cas
                            (gabarit-td/MISE-EN-PAGE.md, avec mise-en-page.html, l'exemple de
                            chaque moyen, et demonstration.html, celle du moteur du 1/12/2026),
                            trois TD remis en page comme modèles (exemples-mise-en-page/), la page
                            d'essais du moteur (essais/moteur.html), les deux comparaisons d'un
                            nouveau moteur des TD avec l'ancien (essais/comparer-moteurs.py, page
                            par page, et essais/rejouer-saisies.py, réponse par réponse), la
                            démonstration du moteur d'avatars (avatars.html), celle du socle des
                            applications (applis.html, avec son mode d'emploi applis.md) et les
                            essais du moteur (tester-equipage.js, joué à chaque envoi par
                            « Vérifier le site », et tester-applis.py, dans Chromium ; pour la
                            marche : essais/essai-marche.js, essais/comparer-moteur.js et la
                            planche essais/pose-de-marche.html), et celui
                            du miroir coloré de l'éditeur d'Alien Python (tester-alien-miroir.py)
qcm/                        les QCM Pronote (qcm/LISEZMOI.md) : par niveau (snt/, nsi-premiere/,
                            nsi-terminale/), le fichier XML Moodle à importer dans Pronote, l'aperçu
                            élève et le corrigé enseignant·e de chaque QCM, liés depuis sa fiche de la
                            bibliothèque (les onglets ne montrent que ceux que la vitrine place) ;
                            sources/ (les sources JSON, d'où tout est construit, et le script
                            de calcul d'un QCM, <id>-calculs.py) et outils/ (dont construire_qcm.py,
                            verifier_qcm.py, essais_a_l_envers.py, et les dessins des arbres :
                            dessiner_arbres_qcm.py, qcm_dessins.py) ; essais/ (les fichiers
                            d'essai d'import dans Pronote, un par chose essayée)
donnees/                    les fiches et les référentiels de la bibliothèque (BIBLIOTHEQUE.md) ;
                            ses fichiers bibliotheque*.json sont construits à la publication
  annales/                  l'inventaire des sujets du bac de NSI, mis à jour chaque 1er janvier et
                            1er août (annales/LISEZMOI.md), et le classement de leurs exercices par
                            chapitre (notions-par-exercice.json, construit par
                            scripts/annales_notions.py) ; la page bibliotheque/annales/ les lit
  compte-commun/            les apparences de l'avatar du compte commun (apparences.json, construit par
                            scripts/apparences_compte_commun.py depuis assets/equipage/catalogue.json,
                            à relancer quand le catalogue change ; relancé pour la version 2.2 du
                            moteur : la famille « fidelite » y est une famille de trophées, et les
                            pièces marquées « libre » (le kishali, sur la tête ou sur les épaules,
                            et le bandana) ne se vendent jamais ; puis pour la version 2.3 : le
                            tee-shirt noir à tête de mort y est un trophée de l'emplacement « haut »,
                            rangé à part dans « tenues », jamais parmi les hauts libres ; puis pour
                            la version 2.4, où seul le numéro de version change) et les tableaux de bord
                            des applications (tableaux-de-bord.json)
.github/                    publication et vérification automatique (VERIFICATION.md), outils du Gardien (GARDIEN.md)
scripts/                    vérification automatique, validation des données, construction de la
                            bibliothèque, script complet de la base, et les dépôts renommés
                            (depots-renommes/, avec l'outil renommer_depots.py)
supabase/                   le socle commun de la base des applications (SUPABASE.md)
```

Chaque fichier a un rôle propriétaire : voir [L'équipe d'agents](AGENTS.md).

## Les activités Capytale

Les dossiers `fichiers/capytale/<id>/` de SNT, de NSI Première et de NSI Terminale réunissent
21 activités Capytale de l'enseignant et de collègues (novembre 2026), une par dossier, nommé
d'après l'identifiant de sa fiche (`donnees/ressources/<id>.json`). Chaque dossier contient le
notebook à importer dans Capytale ou Basthon (`.ipynb`, sorties vidées), une page de lecture
(`lecture.html`, qui affiche le notebook sans compte et ne l'exécute pas) et les fichiers à
joindre (modules Python, images, données). Chaque activité garde sa licence, donnée au pied de
sa page et dans sa fiche ; trois d'entre elles sont sous licence non commerciale (voir
[Licence](../README.md#licence)). La bibliothèque les montre toutes ; les rubriques, celles que la
vitrine place (le sapin des fonctions et le Pokédex, pour l'instant).

## Recompiler un document LaTeX

Le PDF de la plupart des contrôles `cc-*`, et de quelques cours, vient d'une source LaTeX gardée dans leur
sous-dossier `source/`, dont le `LISEZMOI.md` donne la commande de compilation. (Le PDF d'un TD au style « Signal
pirate », lui, est imprimé depuis sa page par `charte/imprimer-td.py` : son LaTeX n'est gardé que pour mémoire.)
Toutes ces sources demandent le français de babel, que le paquet `texlive-lang-french` installe sous Ubuntu et
Debian. Une session d'agent ne l'a pas toujours : **on le vérifie avant de recompiler**.

1. `kpsewhich french.ldf` répond le chemin du fichier : le français est là. S'il ne répond rien, l'installer
   d'abord : `apt-get update`, puis `apt-get install -y texlive-lang-french`.
2. Copier `source/` hors du dépôt et y recompiler le document **avant de le modifier** : il doit redonner le PDF
   publié (même nombre de pages, même texte avec `pdftotext`). Sinon, l'écart vient de l'installation, et la
   comparaison d'après ne voudrait rien dire.
3. Modifier la source, recompiler, vérifier que la commande finit sans erreur, puis comparer au PDF publié : seul
   ce qu'on a voulu changer doit bouger.

**Un PDF produit ne prouve rien.** Sans le français, `latexmk` finit en erreur (« Package babel Error: Unknown option
'french' »), mais en mode non interactif (`-interaction=nonstopmode`) il laisse quand même un PDF, faux : des lignes
coupées ailleurs, l'espace perdue avant un deux-points, et, dans un contrôle, « Run LATEX again to produce the
table » à la place du tableau du barème (essayé sur le contrôle de première sur les types construits).

## Le décor

Depuis le 21 novembre 2026, le site a le style des TD, « Signal pirate » (maquette validée par
l'enseignant). Le bandeau de chaque page est l'un des quatre paysages de Mayotte des TD
(`assets/td/`, dessins originaux), tiré à chaque page par `assets/site.js` (fonction `bandeau`),
jamais deux fois de suite le même ; `?bandeau=1` à `?bandeau=4`, ajouté à l'adresse, en force un.
Le margouillat vert s'y cache à l'une des places prévues pour ce paysage
(`assets/td/places-margouillat.json`). Aucune couleur n'est propre à une rubrique : le niveau est
écrit dans une puce (SNT, 1re, Tle, PP, Tous). La palette et les polices, en clair et en obscur,
sont dans `assets/signal-commun.css`, commune au site et aux TD ; la mise en page du site est dans
`assets/style.css`. Depuis le 24 novembre 2026 (T123d), `assets/td-en-ligne.css` charge
`signal-commun.css` par `@import` (sa première règle) : la palette n'a plus qu'une source, et la règle
« les lignes 18 à 133 de `signal-commun.css` sont les lignes 19 à 134 de `td-en-ligne.css` » n'a plus
cours (il n'y a plus de copie à garder identique). Une couleur ou une police se change donc dans
`signal-commun.css` seulement, et le changement vaut à la fois pour le site, les TD et le Calendrier
des vacances, qui la charge aussi depuis le 24 novembre 2026 : sa feuille (`calendrier/calendrier.css`)
ne garde que la mise en page de ses écrans, sans couleur propre.
