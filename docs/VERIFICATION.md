# La publication et la vérification automatique

*La mise en ligne par « Publier le site », les contrôles de l'onglet Actions, et le même contrôle sur ton ordinateur. Retour au [README](../README.md).*

## La mise en ligne

Depuis le 17 novembre 2026, le site est mis en ligne par le workflow **« Publier le site »**
(`.github/workflows/publier.yml`), et la source de GitHub Pages est « GitHub Actions »
(**Settings → Pages** ; voir [Réutiliser le site](REUTILISER.md#activer-github-pages-une-seule-fois)).
À chaque envoi, sur toutes les branches, et à la demande (**Run workflow**), son job
« Construire le site » :

1. valide les données de la bibliothèque (`scripts/valider_donnees.py`) ;
2. contrôle les banques d'exercices du Calendrier des vacances (`scripts/calendrier_exercices.py`,
   depuis le 20 novembre 2026) : leur forme, puis chaque programme, précédé de son préambule s'il en
   a un (T408), exécuté avec Python ou SQLite, doit afficher ce que l'exercice annonce ; une erreur
   arrête aussi la publication. Depuis le 15 décembre 2026 (T417), cette étape tourne avec Python 3.13,
   installé par l'action officielle setup-python pour elle seule (les autres gardent le `python3` de l'image) :
   les messages d'erreur des banques sont ceux de Python 3.13 ;
3. construit les fichiers de la bibliothèque à partir des fiches (`scripts/construire_bibliotheque.py`,
   voir [l'onglet Bibliothèque](BIBLIOTHEQUE.md#longlet-bibliothèque)) ;
4. prépare le site à publier : tout le dépôt, sauf les fichiers et dossiers cachés (`.github/`,
   `.gitignore`…), avec les fichiers construits.

Puis, sur `main` seulement, le job « Mettre en ligne » le publie (environnement `github-pages`),
en quelques minutes au total. Sur une autre branche, ce job est sauté : c'est normal, la branche
est seulement essayée. Une erreur dans les données arrête la construction : rien n'est mis en
ligne, et le site garde sa version précédente, intacte, jusqu'à la correction. Si la source de
GitHub Pages est « Deploy from a branch », le workflow le signale par un avertissement et ne met
rien en ligne : GitHub publie alors la branche telle quelle, sans les fichiers de la
bibliothèque, et l'onglet Bibliothèque affiche une erreur.

Les fichiers construits (`donnees/bibliotheque.json`, `donnees/bibliotheque-complete.json` et
`donnees/bibliotheque-textes.json`) ne sont **jamais commités** : `.gitignore` les écarte. Les
fiches restent la seule source, et le site en ligne a toujours des fichiers construits à partir
de la version publiée.

## Les contrôles

Le fichier `.github/workflows/verifier.yml` lance cinq contrôles, visibles dans l'onglet
**Actions** du dépôt (coche verte : tout va bien ; croix rouge : clique pour voir le détail) :

- **Données de la bibliothèque**, à chaque modification, sur toutes les branches, et à la
  demande : `scripts/valider_donnees.py --github` vérifie les fiches, la vitrine et les
  référentiels du dossier `donnees/` (voir [les données de la bibliothèque](BIBLIOTHEQUE.md)). Une erreur fait
  échouer le contrôle (croix rouge). Depuis le 21 novembre 2026, une fiche ou la vitrine qui cite
  l'ancienne adresse d'un dépôt renommé est une erreur : les dépôts sont renommés sans
  redirection, et l'ancienne adresse de leur site (`babash.github.io/<ancien nom>/…`) ne mène
  nulle part (la liste est dans `scripts/depots-renommes/`). Il vérifie aussi que le classement des exercices des annales
  du bac par chapitre (`donnees/annales/notions-par-exercice.json`) est à jour des annales
  (`scripts/annales_notions.py --verifier`, depuis le 20 novembre 2026) : après une mise à jour
  des annales, on relance `python3 scripts/annales_notions.py`, sinon le contrôle échoue. Le même
  job essaie ensuite la construction de la
  bibliothèque, comme « Publier le site », dans un dossier temporaire, et lance les tests du
  thésaurus et de la recherche (`scripts/tests/test_notions.py`, `scripts/tests/test_recherche.js`),
  celui de l'histogramme des annales, dont les nombres sont comparés à ceux de
  `scripts/annales_histogramme.py` (`scripts/tests/test_annales_histogramme.js`, depuis le
  1er décembre 2026), celui des notions clés de la recherche par notions, dont la liste validée par
  l'enseignant, mot pour mot et dans l'ordre (`scripts/tests/test_notions_cles.js`, depuis le
  15 décembre 2026), celui de la validation de l'[espace administrateur](ADMIN.md), comparée à celle du script
  (`scripts/tests/test_admin_donnees.js`), et celui des dépôts renommés
  (`scripts/tests/test_depots_renommes.py`, depuis le 21 novembre 2026) :
  une branche qui casserait la publication est ainsi repérée avant d'arriver sur `main`. Les avertissements et les informations sont dans le
  résumé du run, sans échec, et les erreurs et avertissements apparaissent aussi en
  annotations sur les fichiers concernés. Les quinze avertissements connus (l'éditeur d'Alien
  Python, les TD 1 et 2 de POO, la licence de la fiche Python de SNT, deux sites en `http://`,
  les critères de l'éditeur de neuf notebooks Capytale de l'enseignant : voir
  [les données de la bibliothèque](BIBLIOTHEQUE.md)) y figurent donc à chaque run. Le thésaurus des notions est aussi
  comparé à celui de `main` (pour un envoi sur `main`, à celui d'avant l'envoi) : une notion
  publiée qui a disparu fait échouer le contrôle, car un identifiant publié est définitif. Une
  branche en retard sur `main` y échoue aussi quand `main` a reçu des notions depuis (elles
  manquent à la branche) : la rebaser sur `main` le règle.
- **Calendrier des vacances**, depuis le 24 novembre 2026 (T135), à chaque modification, sur toutes
  les branches, et à la demande : le contrôle des banques d'exercices (`scripts/calendrier_exercices.py`,
  le même que « Publier le site » : la forme, puis chaque programme exécuté avec Python ou SQLite),
  ses tests (`scripts/tests/test_calendrier_exercices.py`), tous deux avec Python 3.13 depuis le
  15 décembre 2026 (T417, comme dans « Publier le site »), depuis le même jour (T402, T410)
  les tests de la page des élèves, sans base ni navigateur (voir plus bas), puis le moteur des 12 mini-jeux joué
  dans Chromium (`scripts/tests/test_calendrier_jeux.py`, avec Playwright 1.63.0) : chaque niveau
  des deux gabarits d'exemple, une erreur puis la bonne réponse, au doigt et au clavier, à 320 px
  en clair et en obscur (depuis le 20 décembre 2026, T425 : sur un écran de 320 × 568, le retour de
  l'erreur et celui de la bonne réponse doivent être entiers à l'écran et dits au lecteur d'écran),
  derrière un mandataire témoin (voir plus bas) : aucune requête ne peut sortir de la machine, et
  l'essai échoue si une requête l'a tenté. Une banque fautive est ainsi
  vue sur la branche de l'Atelier, avant d'arriver sur `main`. Une erreur fait échouer le contrôle ;
  depuis le 15 décembre 2026 (T408, T414), c'en est une aussi qu'un arbre aux étiquettes de moins de
  9,6 px sur un écran de 320 px, ou qu'un `message` d'« erreur » qui ne diffère du message réel
  (préambule et code exécutés ensemble) que par son numéro de ligne : le numéro cité est celui de
  l'écran, préambule compris. Les avertissements (exercices pas encore relus, puzzles trop longs pour
  essayer toutes les dispositions) se lisent dans le journal du job.
  Les tests de la page des élèves : les décisions du portier (`calendrier/eleve-portier.js`) sur
  toutes les combinaisons d'états, avec leur équivalence aux décisions écrites avant T402
  (`scripts/tests/test_calendrier_portier.js`, 685 cas), et la structure de `calendrier/eleve.js`
  (`scripts/tests/test_calendrier_structure.py` : deux portes seules dessinent un écran entier ou
  ouvrent une fenêtre ; quatre mises à jour partielles, nommées, écrivent encore dans la page, et une
  réponse de la base n'y est dessinée que pour la session qui l'a demandée ; un code n'arrive à
  l'écran que par un seul chemin ; depuis le 15 décembre 2026 (T410, T419), la veille d'un code
  affiché ne tourne qu'avec un code à l'écran). Ce second essai lit le texte. Il reconnaît les
  écritures de contenu (`innerHTML`, `outerHTML`, `textContent`, `innerText`), l'ajout ou le retrait
  d'un élément par les méthodes usuelles (`append`, `appendChild`, `insertAdjacentHTML`,
  `replaceChildren`, `remove`…), l'avatar et le jeu ; depuis T419, aussi la valeur d'un champ
  (`value`, `checked`…), les attributs les plus courants (`setAttribute`, `removeAttribute`, `title`,
  `id`, `hidden`, `disabled`, `aria…`…), la classe (`className`, `classList`) et le style (`style`,
  `setProperty`), écrits par leur nom : le Gardien T421 a essayé les 12 mutations de l'Architecte,
  que l'essai d'avant laissait passer, et 8 autres, toutes vues. Il ne voit ni une écriture entre
  crochets (`el[nom] = …`, même `el["textContent"] = …`), ni des propriétés ou méthodes moins
  courantes : 15 autres essayées par le même Gardien passent sans être vues (`a.text`, `select.add`,
  `valueAsNumber`, `role`, `type`, `maxLength`, `readOnly`, `srcset`, `label`, le texte d'un nœud par
  `data` ou `appendData`, `Object.assign`, `setHTMLUnsafe`, `Range.insertNode`, `showModal`).
  `calendrier/eleve.js` n'en emploie aucune aujourd'hui ; une telle écriture se cherche à la
  relecture. Les autres essais de la page, avec une base locale et Chromium, se lancent à la main :
  leur liste est dans `calendrier/supabase/LISEZMOI.md` (« Les essais »). Ils imitent le site et l'API
  par des routes de Playwright. Des demandes leur échappaient (Gardiens T421 et T429, sous un mandataire
  local qui refuse tout et note chaque tentative) : la veille 5 ou 6 par passage, vers l'hôte de la
  vraie base, quand l'essai retirait une route qui tenait une demande `cv_reprise` sans réponse ; les
  invariants 10 à 14 et la planque 1 ou 2, surtout vers `babash.github.io`, quand l'essai fermait une
  page ou un contexte avec des demandes encore en route. Depuis le 20 décembre 2026 (T425), ces essais
  (planque, invariants, veille, courses) et celui des mini-jeux lancent Chromium par
  `scripts/tests/calendrier_reseau.py`, derrière un **mandataire témoin** local qui refuse tout et note
  chaque demande avec son heure : rien ne peut sortir de la machine, et l'essai échoue dès qu'une
  demande a visé un autre hôte que le serveur local. Une demande tenue sans réponse est coupée avant que
  sa route soit retirée, et, avant de fermer une page ou un contexte, l'essai laisse les routes répondre
  aux demandes encore en route, 5 secondes au plus. `scripts/tests/test_calendrier_reseau.py` (sans
  base, une minute) montre que le garde voit chacune de ces fuites, et rien quand elle est fermée. Ces
  essais peuvent donc se lancer avec le réseau. Le 20 décembre 2026, le Gardien T431 les a joués sur la
  fusion de T425, avec en plus un mandataire mort dans l'environnement : l'essai à l'envers 3 fois, la
  planque 3 fois, les invariants et les courses 2 fois, la veille et les mini-jeux une fois ; tous
  passent, le témoin n'a reçu aucune demande, et les demandes des pages (4 338 dans la planque, 6 015 dans
  les invariants) visent toutes une adresse imitée. L'Architecte a vu une seule tentative, vers `babash.github.io`, dans l'essai de la
  planque (1 passage sur 6), refusée par le témoin : l'essai échoue alors, comme il doit. Sa cause la plus
  probable est une fermeture : des demandes déjà servies restent comptées « en route » (Playwright n'en
  signale pas la fin), le calme attend alors ses 5 secondes entières, puis ferme sans voir une demande
  partie dans les derniers instants. Depuis le 20 décembre 2026
  (T426), l'essai de l'envoi différé d'un résultat (`scripts/tests/test_calendrier_envoi.py`) joue la
  page sur une base simulée (`scripts/tests/calendrier_simule.py` : un serveur local répond aux
  fonctions de la base, avec des données inventées) ; il vérifie qu'aucune demande ne part vers un
  autre hôte et qu'aucune n'échoue (aucune tentative de sortie le 20 décembre 2026). Chromium y est
  lancé avec une règle de résolution qui ne connaît aucun nom sauf 127.0.0.1 ; elle ne retient pas
  une demande quand un mandataire est déclaré dans l'environnement, comme dans les sessions des
  agents : la demande part alors au mandataire (essayé par le Gardien T429).
- **Moteur d'avatars**, depuis le 24 novembre 2026 (T133b), à chaque modification, sur toutes les
  branches, et à la demande : `node charte/tester-equipage.js`, sans navigateur (une demi-minute
  environ). L'existant doit se dessiner au caractère près comme avec le moteur de référence (celui
  de `main` avant T133b, `0b44455`, que le job rapatrie à part), sauf les deux objets retirés ; les
  18 objets des applications (avec leurs identifiants de haut fait), les objets de la version 2.2
  (gimmicks, fidélité, pièces libres, le kishali sur la tête avec toutes les coiffures), le
  tee-shirt noir à tête de mort de la version 2.3 (un haut à gagner, jamais parmi les hauts libres
  ni tiré au hasard, dessiné sur toutes les lignées et tous les corps, avec ou sans les kishalis,
  dans tous les états, et nommé par le texte de l'avatar), le geste
  « tempête », les états d'usage, la liste fermée des phrases et les clés héritées
  refusées sont essayés, et les fichiers de données (`assets/equipage/catalogue.json` et
  `assets/equipage/applis.json`) doivent être à jour. Une erreur fait échouer le contrôle. Un
  changement voulu d'un dessin existant demande de changer le moteur de référence de l'essai.
  Depuis le 15 décembre 2026 (version 2.4), le tee-shirt y est aussi essayé dans l'état « marche ».
  Se lancent à la main, à chaque changement du moteur, et ne tournent pas dans ce job :
  `node charte/essais/essai-marche.js` (la marche, sur 605 avatars : chaque image du pas est
  comparée à la même image sans pas ; il échoue sur un moteur sans pied levé, ou qui lève le
  mauvais pied), `node charte/essais/comparer-moteur.js <moteur> <moteur de référence>` (les
  autres états, au caractère près) et `python3 -I -B scripts/apparences_compte_commun.py --verifier`
  (les apparences du compte commun, `donnees/compte-commun/apparences.json`, à régénérer quand le
  catalogue ou la version du moteur change).
- **Liens des ressources** : les liens de `reglages.js`, des fichiers `ressources.js` et des
  fiches de la bibliothèque (`donnees/ressources/*.json` : les documents, les auteurs et autrices,
  les crédits). Depuis le 1er décembre 2026 (T191), leur portée dépend de la branche :
  - sur `main`, après chaque envoi, chaque lundi et à la demande (**Run workflow**) : tous ces liens ;
  - sur une autre branche, à chaque envoi : seulement les liens des lignes que la branche ajoute ou
    modifie par rapport à `main`. Un lien vers le site lui-même (`babash.github.io/Babash-NSI-SNT/…`)
    n'est en ligne qu'après la publication : il est cherché dans les fichiers de la branche, et un
    fichier absent fait échouer le contrôle. Une croix rouge sur une branche dit donc ce que la
    branche a cassé, et non la panne d'un site qu'elle n'a pas touché.

  Un lien en échec est revérifié par un second job, « Liens en échec, seconde passe », donc sur une
  autre machine de GitHub, une à deux minutes plus tard. Depuis le 14 décembre 2026 (T307), sur
  `main`, ce job attend d'abord que GitHub Pages ait mis en ligne le commit envoyé
  (`scripts/attendre_deploiement.py`, 15 minutes au plus ; si l'attente échoue, la seconde passe a
  lieu quand même) : un lien vers une ressource que ce même envoi ajoute n'est plus vu mort à son
  premier envoi. **Seul un lien qui répond 404
  (« introuvable ») ou 410 (« supprimé ») aux deux passes est déclaré mort** et fait échouer le
  contrôle. Un lien en panne aux deux passes pour une autre raison (erreur 5xx du serveur, délai
  dépassé, réseau, certificat) est un avertissement, sans échec : il est compté dans le tableau en
  tête du résumé de la seconde passe, listé juste dessous (après les liens morts, s'il y en a), et
  signalé en annotation jaune en tête de la page du run. Le résumé liste aussi les liens morts, avec
  le fichier et la ligne, et les pannes passagères (revenues à la seconde passe).
  Ne sont pas testés : les pages qui demandent une connexion (Capytale, claude.ai),
  algorea.org, qui refuse les robots, kenney.nl, qui répond « introuvable » (404) aux
  machines de GitHub alors que la page existe, et la racine de l'adresse de la base Supabase
  (`https://<projet>.supabase.co`, dans `reglages.js` depuis le compte commun), qui n'est pas une
  page et répond 404 par nature ; lychee écarte aussi de lui-même les domaines réservés aux
  exemples et aux essais (`.invalid`, par exemple). Les sites qui répondent « accès refusé » (403) ou
  « trop de requêtes » (429) aux robots sont comptés comme valides.
- **Site en ligne**, après chaque modification de `main` : le contrôle attend que « Publier le
  site » ait réellement mis en ligne ce commit (`scripts/attendre_deploiement.py`), puis télécharge
  les fichiers du site que l'envoi ajoute ou modifie, sur tous ses commits (par exemple la
  fusion d'une branche et le commit du README envoyés ensemble), et vérifie qu'ils sont
  identiques à ceux du dépôt. Les fichiers du site qui ne sont pas comparés (plus de 5 Mo, ou
  au-delà des 200 premiers) sont signalés dans le résumé. Ensuite, il affiche chaque rubrique
  dans Chrome et vérifie qu'aucune erreur n'apparaît et que la rubrique montre une carte par
  entrée de la vitrine : les ressources qu'elle place dans la rubrique et qui ont un document
  visible de l'extérieur, une ressource placée dans deux groupes ayant deux cartes (ligne
  « snt 24 cartes / 24 entrées de la vitrine », par exemple ; depuis le 17 novembre 2026, les
  rubriques ne lisent plus les listes `ressources.js`). Depuis le 1er décembre 2026, il vérifie
  aussi le nombre écrit dans l'en-tête de chaque rubrique et sur sa carte de l'accueil : il doit
  égaler les ressources distinctes de la rubrique, et un écart fait échouer le contrôle (lignes
  « 23 écrit dans l'en-tête / 23 ressources distinctes » et « 23 écrit sur la carte « snt » /
  23 ressources distinctes ») ; une rubrique vide, qui affiche « à venir », compte pour 0, dans
  son en-tête comme sur sa carte (T224). Il vérifie aussi **la bibliothèque** : `donnees/bibliotheque.json`
  se lit en ligne et contient exactement les fiches visibles de l'extérieur du commit publié ; la
  page `bibliotheque/` en affiche autant, sans erreur (dans le journal du job, une ligne comme
  « bibliothèque 132 ressources affichées / 132 fiches visibles de l'extérieur ») ; une recherche trouve une ressource
  par un mot de son titre ; la fiche complète de trois ressources s'ouvre (`?r=identifiant`). Les
  fichiers construits ne sont pas dans le dépôt : c'est ce contrôle qui les vérifie, et non la
  comparaison des fichiers. Il affiche aussi **la page des annales du bac** (`bibliotheque/annales/`,
  depuis le 20 novembre 2026) : elle montre tous les exercices des annales du commit publié, sans
  erreur et avec le lien « Code source sur GitHub », et la version imprimable du chapitre le plus
  fourni a un QR code par exercice (ligne « annales 315 exercices affichés / 315 dans les
  données »).

  Il contrôle ensuite **les fichiers déposés sur le site** que citent les fiches de la
  bibliothèque (le champ `fichier` de leurs documents, cachés compris, puisque tout fichier du
  dépôt est en ligne). Un document de fiche
  absent du dépôt fait échouer le contrôle. Chaque fichier qui n'est pas une page (PDF, notebook,
  code…) doit répondre en ligne ; il est redemandé jusqu'à trois fois, à 15 secondes d'intervalle
  (ligne « Fichiers déposés (PDF, notebooks, code…) : N / N répondent en ligne »). Chaque page
  (TD, fiches, diaporamas, applications, pages de lecture des activités Capytale) est affichée
  dans Chrome, quatre à la fois, et doit montrer un vrai contenu : une page vue vide (moins de
  80 caractères de texte, ou un titre « 404 ») est réaffichée deux fois, à 15 secondes
  d'intervalle, avant d'être déclarée, et le journal donne pour chaque page la longueur du texte
  affiché. Deux lignes les comptent : « Pages déposées : N / N s'affichent » pour celles des
  ressources que la vitrine met en avant dans les rubriques, et « Pages citées par les fiches :
  N / N s'affichent » pour celles de toutes les fiches. Cette étape a 30 minutes au plus.

  Il vérifie enfin le lien « Code source sur GitHub » : l'accueil, chaque rubrique et la bibliothèque doivent l'avoir,
  vers le dépôt du réglage `depot`, sinon le contrôle échoue ; une page déposée qui ne l'a pas
  encore, citée par une fiche, est seulement signalée dans le résumé, sans échec
  (la liste `CODE_SOURCE_EXCEPTIONS` de
  `.github/verifier-site.py` peut en dispenser une page, avec sa raison ; elle est vide). Le
  résumé donne l'heure de chaque étape. Si un commit plus récent est mis en ligne entre-temps,
  c'est son propre contrôle qui vérifie le site, en ne comparant que les fichiers de son envoi ;
  pour comparer aussi ceux de l'envoi précédent, relance le contrôle à la main avec le champ
  « depuis ». Lancé à la main (**Run workflow** dans l'onglet Actions), ce contrôle vérifie le
  site tel que `main` l'a mis en ligne ; la comparaison porte sur le dernier commit de `main`,
  ou sur tous les commits qui suivent celui que tu indiques dans le champ « depuis ».

Le même contrôle des pages se lance sur ton ordinateur, depuis le dossier du site :
`python3 scripts/construire_bibliotheque.py` (les fichiers de la bibliothèque, que `.gitignore`
écarte), `python3 -m http.server 8000`, puis dans un autre terminal
`python3 .github/verifier-site.py http://localhost:8000` (une à deux minutes). Ses tests :
`python3 -I -B scripts/tests/test_verifier_site.py`.

Avant chaque publication, le Gardien fait aussi ses propres contrôles : [GARDIEN.md](GARDIEN.md).
