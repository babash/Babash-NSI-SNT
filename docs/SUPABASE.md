# Les bases Supabase

*Les applications du site qui utilisent une base, et le socle commun de la base. Retour au [README](../README.md).*

Cinq ressources passent par **Supabase** :
- Alien Python y enregistre la progression des élèves ;
- Court-circuit y garde le code élève, les programmes (« Mes codes ») et la liste des challenges
  réussis à l'entraînement des élèves qui le veulent, et passe par son temps réel pour les duels,
  qui ne sont pas enregistrés ;
- QuizzNSI, dans son propre dépôt depuis le 19 novembre 2026, passe par son temps réel pour les
  séances en classe, qui ne sont pas enregistrées ; depuis le 8 décembre 2026, l'élève qui y entre
  avec son code du site ouvre en plus une session du compte commun, comme dans la planque ;
- l'escape game de première, « Escape game : Le Margouillat a parlé (représentation des données) », publié le 2 décembre 2026 dans son propre
  dépôt ([babash/escape-nsi](https://github.com/babash/escape-nsi)), ne passe que par son temps réel, pour le lien en direct entre les
  postes des groupes et l'écran de l'enseignant·e, qui n'est pas enregistré ;
- le Calendrier des vacances, en service depuis le 20 novembre 2026, y garde le compte de l'élève
  (un prénom ou un pseudo, et son code) et ses résultats, case par case.

Depuis le 24 novembre 2026, le **compte commun** du site (pages `eleve/` et `enseignant/`) y garde
aussi ses comptes, ses espaces enseignant·e et ses classes communes (voir plus bas).

| Application | Dossier | Projet Supabase | Tables |
|---|---|---|---|
| Alien Python (SNT, Programmation) | `snt/fichiers/alien-python/` | « Babash - applications », la base commune des applications (nommée « SNT-1er Jour » jusqu'au 20 novembre 2026) | `alien_classes`, `alien_students`, `alien_progress` |
| Court-circuit (SNT, Programmation ; NSI Première, Constructions élémentaires) | `snt/fichiers/court-circuit/` | la même base commune | le schéma `court_circuit` du code élève, depuis le 13 novembre 2026 : `eleves` (avec, depuis le 19 novembre 2026, la liste des challenges réussis) et `programmes` (données d'élèves), `mots` et `menage` ; les duels passent par les canaux temps réel (diffusion et présence), sans table |
| QuizzNSI (NSI Première et Terminale : 22 cours-quizz d'introduction depuis le 20 novembre 2026, et 3 quizz de révision, dont « POO, piles, files et rappels » depuis le 24 novembre 2026) | le dépôt [babash/quizz-nsi](https://github.com/babash/quizz-nsi) (l'ancien dossier `nsi-terminale/fichiers/quizz-nsi/` redirige vers [babash.github.io/quizz-nsi](https://babash.github.io/quizz-nsi/)) | la même base commune | aucune à elle : les séances passent par les canaux temps réel (diffusion et présence) ; depuis le 8 décembre 2026, avec le code de l'élève, les fonctions `commun_entrer`, `commun_reprise` et `commun_quitter` du compte commun (une session, comme dans la planque) |
| Escape NSI : « Escape game : Le Margouillat a parlé » (NSI Première, représentation des données ; depuis le 2 décembre 2026, dans la bibliothèque seulement) | le dépôt [babash/escape-nsi](https://github.com/babash/escape-nsi) | la même base commune | aucune : le lien en direct passe par les canaux temps réel (diffusion et présence), sans table ni fonction |
| Calendrier des vacances (NSI et SNT : des thèmes cochés par l'enseignant·e) | `calendrier/` | la même base commune | le schéma `vacances` depuis le 20 novembre 2026 : `eleves`, `inscriptions`, `resultats` et `sessions` (données d'élèves), `enseignants`, `calendriers`, `cases`, `mots` et `menage` |

**Alien Python**

- L'adresse du projet et sa clé publique (une clé « publishable », depuis le 12 novembre 2026)
  sont dans `config.js`. Cette clé est publique par conception : les tables sont verrouillées et
  le site ne passe que par les fonctions `alien_*`, qui vérifient les codes (code enseignant
  haché).
- N'importe qui connaissant l'adresse peut créer une classe : les classes des collègues
  arrivent dans la même base. Surveille la table `alien_classes` dans Supabase si besoin.
- Ne fais saisir que des prénoms. Pour supprimer un·e élève : Supabase, *Table Editor*.
- Pour ta propre base : colle `supabase.sql` dans *SQL Editor* de ton projet Supabase,
  puis mets son adresse et sa clé « publishable » dans `config.js` (l'ancienne clé
  « anon public » marche aussi).
- Les exercices d'Alien Python sont d'Alien-Python (© 2021 Mathieu Degrange, licence MIT) :
  la notice est dans `snt/fichiers/alien-python/LICENCE.txt`, à garder en cas de copie.

**Court-circuit**

- **Les duels ne sont pas enregistrés** : le duel en direct et le mini-championnat passent par les
  canaux temps réel de Supabase (diffusion et présence), sans table ni fonction. Le prénom ou le
  pseudo de chaque élève et le code de son robot ne vont qu'aux élèves de sa salle, pendant la
  séance ; le classement vit tant que la page de la salle est ouverte. L'entraînement et le défi
  contre Zéro marchent sans réseau.
- **Le code élève est en service depuis le 13 novembre 2026, et il est facultatif.** L'élève qui
  veut garder ses programmes en ligne (« Mes codes », règle 21) crée un code de 2 mots et
  3 chiffres (par exemple `PINCE-DIODE-482`), qui suffit pour les retrouver sur n'importe quel
  ordinateur. Depuis le 19 novembre 2026, ce code garde aussi sa progression à l'entraînement
  (les 10 challenges) : un challenge réussi sur un appareil compte partout. Sans code élève, rien
  n'est enregistré en ligne, et la progression reste sur l'appareil.
  - **Ce qui est enregistré**, dans le schéma `court_circuit` : le prénom ou le pseudo (2 à
    24 caractères, jamais le nom de famille), le code, un jeton de session, les programmes gardés
    (30 au plus, de 4 000 caractères au plus, avec leur nom), la liste des challenges et des
    hauts-faits réussis à l'entraînement (depuis le 19 novembre 2026 : leurs identifiants
    seulement, 10 au plus, sans date ni code) et les dates de création et de dernière visite.
  - **L'effacement** : un compte, ses programmes et sa progression sont effacés 12 mois après la
    dernière visite. Le ménage passe au plus une fois par heure, quand un·e élève crée son code,
    entre avec lui ou ouvre « Mes codes » : si personne ne se sert du code élève pendant un temps,
    l'effacement attend la visite suivante. L'élève peut tout effacer avant, avec « Effacer mes
    données ».
  - **L'accès** : les tables sont fermées, et la page passe seulement par les sept fonctions `cc_` :
    `cc_solo`, `cc_connexion`, `cc_reprise`, `cc_enregistrer`, `cc_supprimer`, `cc_effacer_moi`
    et, depuis le 19 novembre 2026, `cc_progression`, qui n'accepte que les identifiants des
    10 challenges et ne retire jamais un challenge réussi. Elles vérifient le jeton (chaque entrée
    avec le code en tire un nouveau) et comptent les essais par réseau : 60 créations de code et
    20 codes faux par heure au plus. Dans le jeu, seul·e l'élève voit ses programmes et sa
    progression, avec son code ; il n'y a pas encore de code enseignant·e.
  - **Pour effacer le compte d'un·e élève** (un nom de famille écrit à la place du pseudo, par
    exemple) : Supabase, *Table Editor*, schéma `court_circuit`, table `eleves` ; ses programmes
    et sa progression partent avec lui.
  - **Les migrations** : `snt/fichiers/court-circuit/supabase/0001-codes-eleves.sql` (le schéma et
    les fonctions) et `supabase/0005-registre-court-circuit.sql` du site (le registre des tables),
    appliquées le 13 novembre 2026 après l'accord de l'enseignant sur le SQL ; puis
    `snt/fichiers/court-circuit/supabase/0002-progression.sql` (la progression : la colonne
    `challenges_reussis` de la table `eleves` et la fonction `cc_progression`), appliquée le
    19 novembre 2026 après la relecture de l'Architecte. Pour cette migration seulement,
    l'enseignant a permis qu'elle soit appliquée sans qu'il valide le SQL. Le Gardien a vérifié la
    base, par ses métadonnées seulement, avant de publier la page qui s'en sert. Le mode d'emploi
    (vérifier, revenir en arrière) est dans [`snt/fichiers/court-circuit/supabase/LISEZMOI.md`](../snt/fichiers/court-circuit/supabase/LISEZMOI.md).
- Le temps réel des duels est une exception voulue par l'enseignant (10 novembre 2026) aux
  règles des bases, qui ne s'en servaient pas. La clé de `snt/fichiers/court-circuit/config.js`
  est l'ancienne clé publique « anon » de la même base.
- Pour ta propre copie : mets l'adresse et la clé publique de ton projet Supabase dans
  `config.js` (la clé « publishable », ou l'ancienne clé « anon public »), avec `COMPTES: false`
  et `PROGRESSION_EN_LIGNE: false` tant que ta base n'a pas le code élève. Ou laisse l'adresse
  vide : le jeu passe en mode démo, où une salle passe entre les onglets d'un même navigateur
  (comme avec `?demo` à la fin de l'adresse), et où le code élève et la progression en ligne sont
  imités sur l'appareil (oubliés un jour après leur création). Pour le vrai code élève : lance
  `snt/fichiers/court-circuit/supabase/schema.sql` dans *SQL Editor*, après le socle commun du
  site, puis mets `COMPTES: true` et `PROGRESSION_EN_LIGNE: true` dans `config.js`.
- Sur l'appareil, la progression de l'entraînement (les challenges réussis et le dernier code de
  chacun) reste 30 jours après le dernier entraînement (décision de l'enseignant du 19 novembre
  2026) ; le pseudo, le programme en cours, la vitesse du robot, le niveau de Zéro et le jeton de
  session du code élève, un jour après leur dernière écriture. Passé ce délai, la page les efface
  du navigateur au premier chargement de Court-circuit sur ce poste (la page des élèves ou celle
  de la salle). Le bouton « Effacer ma progression sur cet appareil », sous la liste des
  challenges de l'entraînement, efface tout cela aussitôt et déconnecte l'appareil du code élève,
  sans rien effacer en ligne.

**QuizzNSI**

- **Les séances ne sont pas enregistrées.** La page projetée et les téléphones passent par les
  canaux temps réel de la base commune (diffusion et présence), avec la clé « publishable » de
  son [`config.js`](https://github.com/babash/quizz-nsi/blob/main/config.js), sans aucune table ni
  fonction. L'essai du 19 novembre 2026 sur la vraie base, par GitHub Actions, l'a vérifié : une
  seule connexion, la websocket du temps réel, et aucun appel à une table ou à une fonction. Il a
  été refait le même jour depuis la nouvelle adresse, `https://babash.github.io/quizz-nsi/`.
- **Avec le code de l'élève** (depuis le 8 décembre 2026, l'avatar commun en séance) : entrer son
  code du site ouvre une session du compte commun, comme dans la planque (`commun_entrer`, puis
  `commun_reprise` pour relire son pseudo et son avatar, `commun_quitter` pour « Ce n'est pas moi »
  et « Me déconnecter ») : la base garde un jeton et la date de sa visite, et un code faux compte un
  essai manqué pour le réseau. QuizzNSI ne crée pas de compte et ne change rien au compte (ni pseudo,
  ni avatar, ni crédits, ni hauts faits). Sans compte, rien de plus n'est appelé.
- **Ce qui circule** pendant la séance :
  - dans la présence : le prénom ou le pseudo, un identifiant tiré au hasard et la clé publique de
    chaque téléphone, et la clé publique de la page projetée ;
  - dans la diffusion : ce que montre l'écran projeté (la notion, la question, la bonne réponse, la
    répartition des réponses en nombres, le podium quand il est affiché) ;
  - chiffrés pour la page projetée : les réponses et, depuis le 8 décembre 2026, l'avatar de
    l'élève qui a un code et, au lobby, ses gestes et ses phrases toutes faites (jamais un texte
    écrit), jamais le code ni le jeton du compte.
- **Ce qui est protégé** :
  - la réponse de chaque élève part chiffrée pour la page projetée (ECDH P-256 et AES-GCM, dans le
    navigateur) ;
  - les points et la place d'un·e élève ne sont envoyés à personne : chaque téléphone calcule ses
    points, et la page projetée fait foi pour le podium ;
  - chaque message reçu est contrôlé par un schéma strict, et aucune valeur reçue ne passe par du
    HTML.
- **Les risques acceptés** pour une séance de classe sans compte : quiconque connaît le code de
  séance peut ouvrir une fausse page projetée, qui reçoit aussi les réponses (la vraie page le
  signale) ; il peut aussi faire sortir un·e élève ou lui afficher de faux points, jusqu'au message
  suivant de la vraie page, sans rien changer à ce que compte la page projetée (depuis le
  24 novembre 2026, personne ne peut plus répondre à la place d'un·e élève : sa réponse est chiffrée
  avec la clé de son téléphone) ; les bonnes réponses se lisent dans le fichier du cours, public ;
  l'avatar d'une séance est celui que le téléphone déclare (risque accepté le 8 décembre 2026 : rien
  n'est gardé ni gagné par là). Le mode temps réel est une demande de l'enseignant (décision P10,
  donnée le 19 novembre 2026, avec ces risques acceptés).
- **Sur l'appareil de l'élève** : le code de séance, le pseudo, l'identifiant, la paire de clés du
  téléphone, l'avatar, le numéro du dernier envoi et l'historique de la séance (réponses et points),
  pour revenir après une coupure, dans le navigateur et dans l'onglet. Depuis le 8 décembre 2026,
  tout est effacé à la fin de la séance (les deux copies ; le code de séance quitte aussi l'adresse
  de la page), au départ (« Quitter »), au retrait du pseudo, et sinon au premier chargement d'une
  page de QuizzNSI après 12 heures (la copie de l'onglet : au premier chargement dans cet onglet, ou
  à sa fermeture). Avec un code, la session du compte commun reste après la séance (dans cet onglet
  seulement, un jour au plus ; avec « C'est mon téléphone », dans ce navigateur, 30 jours après la
  dernière visite), jusqu'à « Me déconnecter », proposé à la fin de la séance.
- **En mode autonome**, rien n'est envoyé. Depuis le 20 novembre 2026, la progression de l'élève
  (ses réponses et la diapositive où il ou elle en est) reste sur l'appareil. Elle est effacée au
  premier chargement d'une page de QuizzNSI plus d'un jour après sa dernière réponse ou son
  dernier changement de diapositive, ou par « Recommencer à zéro » ([les données de QuizzNSI](https://github.com/babash/quizz-nsi/blob/main/docs/DONNEES.md)).
- Un navigateur qui ne sait pas chiffrer les réponses (page en http, navigateur trop ancien) le
  dit dès l'entrée, et propose le mode autonome, qui marche sans réseau, comme la version
  imprimable.
- Pour ta propre copie : mets l'adresse et la clé publique de ton projet Supabase dans
  `config.js`, ou laisse l'adresse vide pour le mode démo (entre les onglets d'un même navigateur).
  Le [README de QuizzNSI](https://github.com/babash/quizz-nsi#readme) donne le détail.

**Escape NSI** (le dépôt [babash/escape-nsi](https://github.com/babash/escape-nsi), depuis le
2 décembre 2026 ; un seul jeu pour l'instant, « Le Margouillat a parlé », en NSI Première)

- **Rien n'est enregistré en ligne.** Le lien en direct entre l'écran de l'enseignant·e et les
  postes des groupes passe par les canaux temps réel de la base commune (diffusion et présence),
  avec la clé « publishable » de son
  [fichier de configuration](https://github.com/babash/escape-nsi/blob/main/commun/config.js),
  sans aucune table ni fonction. Il n'a pas pu être essayé avec le vrai service depuis les
  sessions des agents, dont le réseau refuse l'accès : le mode d'emploi du jeu demande de l'essayer
  sur deux postes de la salle avant la première classe.
- **Ce qui circule** : de chaque poste, un identifiant tiré au hasard à l'ouverture de la page, le
  numéro du groupe, l'étape où il en est et les morceaux rendus ; de l'écran de l'enseignant·e, le
  chrono, l'avancement de la classe et les empreintes des codes de passage (jamais les codes). Ni
  nom, ni pseudo, ni réponse.
- **Sur l'appareil** : au poste, l'avancement du groupe (étape, morceaux rendus, saisies en cours,
  indices ouverts) et le dernier code et numéro de groupe, effacés au premier chargement après
  12 heures ; sur l'écran de l'enseignant·e, l'état de la partie, effacé après 6 heures ou par
  « Nouvelle partie ».
- Le détail : le [README du dépôt](https://github.com/babash/escape-nsi#readme) (« Données des élèves ») et le
  [mode d'emploi du socle commun](https://github.com/babash/escape-nsi/blob/main/commun/LISEZMOI.md) (« Ce qui
  circule, exactement »).

**Le Calendrier des vacances** (dossier `calendrier/`)

- **La base** : le schéma `vacances`, avec 9 tables et 22 fonctions d'entrée `cv_`, créé par la
  migration `vacances_0001_calendrier` (20 novembre 2026, 15:31), puis inscrit au registre des
  tables par `base_unique_0009_registre_vacances` (15:33), toutes deux appliquées sur délégation
  de l'enseignant, limitée au Calendrier. La migration `vacances_0002_index_resultats` (un index,
  sans effacer aucune donnée) est appliquée depuis le 24 novembre 2026 (13:30) : c'est la dernière
  de l'historique des migrations du projet.
- **La durée d'un calendrier** : 30 jours au plus (`vacances_0001`).
  - La migration `vacances_0004` porte cette durée à 35 jours au plus (700 cases au plus). Elle
    change deux contraintes et deux fonctions, sans toucher aucune ligne ni aucune donnée d'élève.
    Elle est relue par un Gardien (T299, 8 décembre 2026) et montrable. Elle n'est **pas collée**.
  - Depuis le 9 décembre 2026, la page de l'enseignant·e lit la durée dans le réglage `DUREE_MAX`
    de `calendrier/config.js` (30). Elle n'envoie pas un calendrier plus long.
  - Le réglage passe à 35 juste après le collage, pas avant : sinon, la page proposerait 32 jours,
    et la base les refuserait.
- **Ce qui est gardé en ligne** : le prénom ou le pseudo choisi par l'élève (jamais le nom de
  famille), son code et, pour chaque case jouée, le niveau, la réussite, les étoiles, le nombre
  d'essais et de coups de pouce, la durée et la date. Les réponses tapées ne sont jamais
  envoyées. Un compte est effacé au premier usage de l'application après 12 mois sans visite ;
  un calendrier et ses résultats, au premier usage après 12 mois suivant sa fin.
- **Sur l'appareil de l'élève** (le stockage du navigateur) : la session, la partie en cours et
  les résultats pas encore reçus par la base (quand le réseau manque, ou, depuis le 20 décembre 2026,
  quand le service répond par une erreur au lieu de la base, comme un 503), rattachés à l'élève par
  une empreinte de son code. Un résultat n'est envoyé qu'avec la session de l'élève qui l'a
  produit. Ces données ne sont plus lues après 1 jour, ou 30 jours si l'élève a coché « C'est mon
  téléphone », et elles sont effacées à l'ouverture suivante de la page sur cet appareil.
  « Ce n'est pas moi » ferme la session et ne laisse que les résultats en attente de cet·te
  élève, jusqu'à leur échéance.
- **Effacer** : l'élève, avec « Effacer mes données », en ligne et sur l'appareil ;
  l'enseignant·e, en retirant un·e élève ou en supprimant un calendrier.
- **Aucun classement** : la classe ne voit que des nombres, sans aucun nom, et seulement si
  l'enseignant·e a choisi de les montrer. Chaque élève voit ses propres étoiles, ses cases faites
  et ses jours différents.
- Le détail, les fonctions et les contrôles après application : `calendrier/supabase/LISEZMOI.md`.

**Le compte commun** (pages `eleve/` et `enseignant/`, module `assets/compte-commun.js`)

- **La base** : le schéma `commun` (23 tables, toutes fermées, sans aucune règle d'accès) et
  35 fonctions d'entrée `commun_…` (33 jusqu'au 8 décembre 2026), les seules qu'appelle la page, avec la clé publique
  (« publishable ») du projet. Le SQL (`supabase/0007-compte-commun.sql`, version 2.3, et
  `supabase/0008-enseignants-communs.sql`) a été collé par l'enseignant lui-même dans l'éditeur
  SQL, le 24 novembre 2026 vers 11:20, après un fichier qui retirait une première version collée
  par erreur ; puis, le 8 décembre 2026, le catalogue des avatars (`0010`, 09:19 : la boutique,
  les hauts faits, les trophées, « Offrir un trophée » et « Archiver la classe ») et le haut à
  gagner (`supabase/0014-haut-a-gagner.sql`, 09:21). Rien de cela n'est inscrit dans l'historique des migrations du projet (la requête qui l'y
  inscrirait est dans `supabase/LISEZMOI.md`). La base a été comparée aux fichiers, objet par objet
  (le 24 novembre, puis le 8 décembre 2026 : voir « L'état au 8 décembre 2026 » plus bas).
- **Ce qui est gardé en ligne** : pour l'élève, le prénom ou le pseudo qu'il ou elle choisit (jamais
  le nom de famille), son code (2 mots et 3 chiffres), son avatar, ses classes et ses sessions ;
  pour l'enseignant·e, son nom affiché, son établissement (facultatif) et l'empreinte de son code
  (3 mots et 4 chiffres), jamais le code lui-même ; pour une classe, son nom et son code de 4
  lettres, public. L'XP qu'attribue l'enseignant·e, avec un motif, est gardée dans un journal,
  comme les crédits dépensés dans la boutique ; l'élève n'en voit que son solde de crédits. Les
  hauts faits gagnés et les objets pris ou reçus ont leurs tables ; depuis le 8 décembre 2026
  (catalogue `0010`), un trophée offert garde aussi son motif (3 à 80 caractères), que lisent
  l'élève et ses enseignant·e·s (jamais ses camarades), et l'enseignant·e qui l'a offert ; tout
  s'efface avec le compte. Aucune application n'y écrit encore ; sur le site, l'enseignant·e
  accorde les hauts faits et offre les trophées, et l'élève prend des objets dans la boutique.
- **Sur l'appareil** : le jeton de session de l'élève, dans l'onglet seulement (1 jour au plus après
  l'entrée du code), ou, avec « C'est mon téléphone », dans le navigateur, 30 jours après son dernier
  usage ; tous les sites de `babash.github.io` partagent ce stockage : depuis le 8 décembre 2026,
  QuizzNSI y reconnaît l'élève (dans le même onglet, sans « C'est mon téléphone » ; le détail :
  [COMPTE-COMMUN.md](COMPTE-COMMUN.md), « Ce qui reste ouvert sur l'appareil »). Le code de l'élève n'y
  est jamais gardé. Le code de l'enseignant·e reste dans la page, ou dans l'onglet avec « Rester
  ouvert dans cet onglet », jamais dans le navigateur.
- **Les essais de code** sont comptés par réseau (une empreinte du jour, jamais l'adresse) : au-delà
  de 20 codes d'élève faux en une heure (10 pour un code d'enseignant·e, 30 pour un code de classe),
  ce réseau attend la fin de l'heure, même avec le bon code ; l'enseignant·e, sur le même réseau,
  le débloque dans « Réglages de mon espace » (« Débloquer le réseau de la salle »).
- **Effacer** : l'élève, avec « Effacer mes données » ; l'enseignant·e retire un·e élève d'une
  classe, supprime une classe ou tout son espace (les comptes des élèves restent). Un compte est
  effacé au premier usage du compte commun après 12 mois sans visite, et une session après 1 jour,
  ou 30 jours sans usage.
- **QuizzNSI le lit depuis le 8 décembre 2026** : le pseudo et l'avatar, par une session comme dans
  la planque, sans rien changer au compte. **Pas encore** : les autres applications gardent leurs
  propres codes, et aucune application ne donne de crédit ni de haut fait.
  Le détail : [docs/COMPTE-COMMUN.md](COMPTE-COMMUN.md) et `supabase/LISEZMOI.md`.

**Le socle commun de la base (dossier `supabase/`)**

- La base commune porte SNT 1er jour, Expédition Gombessa, Alien Python, Court-circuit (son
  code élève, sa progression et son temps réel), le temps réel de QuizzNSI et, depuis le
  19 novembre 2026, Lagon Arena (schéma `lagon`, fonctions `public.lagon_…` ; son dépôt
  [babash/lagon-arena](https://github.com/babash/lagon-arena) garde ses migrations et la page
  publiée l'utilise depuis le 20 novembre 2026), et, depuis le 20 novembre 2026, le Calendrier des
  vacances (schéma `vacances`, fonctions `public.cv_…`), et, depuis le 2 décembre 2026, le temps
  réel d'Escape NSI (canaux `escape-nsi:…`, sans table) ; elle porte aussi Hello GO (schéma
  `grand_oral`, fonctions `public.go_…`), suivi par une autre session. SNT 1er jour, Gombessa et
  Alien Python ont encore leurs tables dans `public`, sans commentaire. L'ancien projet de Lagon
  Arena ne garde plus que la Guilde, qui sert toujours. Le 8 décembre 2026, vers 11:10 (heure
  de Mayotte), l'enseignant y a collé `supabase/ancien-projet/retrait-lagon-arena.sql`. Il l'avait
  demandé le jour même, et un Gardien l'avait relu (T278). Le fichier a retiré les 9 tables et
  les 32 fonctions de l'ancien jeu, sans toucher aux objets `guilde_*`. Il remplace le SQL vu le
  20 novembre 2026, qui n'est plus à coller. Le bilan est conforme. Le même jour, un Gardien a
  contrôlé en lecture les métadonnées de l'ancien projet : il ne reste plus aucun objet de
  l'ancien jeu, la Guilde est identique (définitions, codes, droits, RLS), et les conseillers ne
  signalent rien de nouveau. La vérification en lecture du retrait, collée par l'enseignant le même jour
  vers 11:24, est conforme (6 « ok » sur 6, la Guilde comme au bilan) : le retrait est terminé,
  et l'ancien projet ne garde que la Guilde. Le dossier `supabase/` du site garde les migrations qui ne
  relèvent d'aucune application, chacune appliquée après l'accord de l'enseignant sur le SQL :
  `0001` à `0004` (n° 2 du plan de la base unique) le 11 novembre 2026, et `0005` le
  13 novembre 2026 :
  - `0001` ferme les droits par défaut : un objet créé plus tard n'est ouvert à personne sans un
    droit exprès ;
  - `0002` retire à `authenticated` le droit d'appeler les fonctions de `public` (sauf
    `snt_taille_max`, dont se sert une contrainte de SNT 1er jour) et ferme les séquences ; les
    droits d'`anon` ne changent pas ;
  - `0003` crée le schéma `commun` : le compteur des essais de saisie de code (par empreinte du
    réseau, jamais l'adresse), son sel secret, et le registre des tables de toutes les
    applications (dans Supabase : *Table Editor*, schéma `commun`, vue `registre`) ;
  - `0004` retire à `anon` ses droits sur la séquence du Panthéon, dans l'ancien projet de
    Lagon Arena ;
  - `0005` ajoute Court-circuit au registre des tables : son schéma, `court_circuit`, et son
    préfixe, `cc_`, pour une table qui serait dans `public` ;
  - `0009` (le 20 novembre 2026, sur la délégation de l'enseignant pour le Calendrier) ajoute au
    registre le Calendrier des vacances : son schéma, `vacances`, et son préfixe, `cv_`. Sa vue
    reprend celle de `0006` (Hello GO, appliquée le 17 novembre 2026), dont les fichiers ne sont
    pas encore sur `main` ;
  - `0007` (version 2.3) et `0008` créent le compte commun (voir plus haut) : collés par
    l'enseignant dans l'éditeur SQL le 24 novembre 2026, hors de l'historique des migrations,
    après `2026-11-24-retour-avant-socle.sql`, qui a retiré une première version collée par
    erreur. Ses pages, `eleve/` et `enseignant/`, en démonstration depuis le 20 novembre 2026,
    sont branchées sur la base depuis le 24 novembre (`COMPTE_COMMUN_EN_LIGNE: true` dans
    `reglages.js`, avec l'adresse du projet et sa clé publique).
- Chaque migration a son fichier inverse. [`supabase/LISEZMOI.md`](../supabase/LISEZMOI.md) donne l'ordre, les contrôles
  et le retour en arrière. Les migrations d'une application restent dans son propre dépôt.
- Pour ta propre copie : lance `supabase/schema.sql` dans *SQL Editor* d'un projet neuf, avant le
  script d'une application. Il ne se modifie pas à la main : `python3 scripts/supabase_schema.py`
  le fabrique à partir des migrations, et `python3 scripts/supabase_schema.py --verifier` dit
  s'il est à jour. Depuis le 8 décembre 2026 (T276), il contient aussi le catalogue (`0010`,
  versé au dépôt tel que l'enseignant l'a collé) et le haut à gagner (`0014`). Une base neuve
  construite par lui a le même schéma `commun` que la base réelle, objet par objet, droits
  compris (comparé par un Gardien, T278).

Les règles communes des bases sont dans `.claude/consignes/bases.md` (leur détail :
`.claude/consignes/detail/bases.md`) : une seule
base pour toutes les applications, un schéma par application, l'accès par des fonctions, des
migrations avec leur fichier inverse. Aucune base n'est modifiée sans que l'enseignant ait vu le
SQL exact, sauf quand il en donne lui-même la permission pour une migration précise (comme pour
la progression de Court-circuit, le 19 novembre 2026, et pour le Calendrier des vacances, le
20 novembre 2026), et les agents n'en lisent que les
métadonnées, jamais les données des élèves. Ils ne font aucun essai sur une table d'élèves de la
base en ligne : les essais d'écriture se font sur une reproduction locale, avec des données
inventées.

**Comment une migration s'applique aujourd'hui** (constat des 20 et 24 novembre 2026 : l'outil
d'application de la session annule de lui-même toute demande de confirmation de Supabase, et
rien ne tourne) :

1. l'Architecte écrit le fichier (avec `begin;` et `commit;`), son inverse, sa vérification en
   lecture et un résumé exact pour l'enseignant, risques acceptés compris ;
2. un Gardien relit le SQL avant qu'il soit montré à l'enseignant ; un fichier régénéré ensuite
   est comparé à la version relue ;
3. le chef d'orchestre envoie à l'enseignant des fichiers numérotés, dans l'ordre, un par un, et
   l'enseignant colle lui-même chaque fichier, tel quel, dans l'éditeur SQL de Supabase (*SQL
   Editor*, puis *Run*) ;
4. après chaque collage, le chef d'orchestre lance la vérification en lecture, et un Gardien
   contrôle les métadonnées et les conseillers, puis l'inscrit au journal.

Seul un fichier sans instruction à confirmer, comme un simple index, passe par l'outil
(`apply_migration`, au nom du fichier, sans `begin;` ni `commit;`). Un collage ne laisse aucune
trace dans l'historique des migrations du projet : l'y inscrire est une écriture en base, à
montrer aussi à l'enseignant.

**L'état au 25 novembre 2026** (métadonnées lues ce jour-là) : le compte commun (`0007` v2.3 et
`0008`) est en base, sans aucun compte d'élève ni d'enseignant·e ; son catalogue n'a encore que
le margouillat. Relus par un Gardien et pas encore collés, dans cet ordre : Alien Python `0002`
(son schéma `alien`), `0010` (le catalogue, les hauts faits, les trophées), `0012` (le niveau),
`0011` (les séances de QuizzNSI), `vacances_0003` (le Calendrier relié au compte commun), puis
Alien Python `0003` et `0004`. La remise à zéro des comptes (tous, sauf ceux de Hello GO) n'est
pas appliquée : « pas encore » (20 novembre 2026).

**Le haut à gagner** (la migration `0014`, relue par un Gardien le 1er décembre 2026) : elle fait
du tee-shirt noir à tête de mort un trophée de la classe, que la base refuse à qui ne l'a pas
reçu ; les autres hauts restent gratuits. Elle se collait juste après `0010` et sa vérification,
après un comptage en lecture des comptes qui portaient déjà ce haut (0 le 8 décembre 2026).

**L'état au 8 décembre 2026** (métadonnées et `count(*)` lus ce jour-là, T273) : l'enseignant a
collé le catalogue des avatars (`0010`, à 09:19) puis le haut à gagner (`0014`, à 09:21), hors de
l'historique des migrations. Le schéma `commun` a toujours 23 tables, et 35 fonctions `commun_`
(avec `commun_prof_offrir` et `commun_prof_archiver_classe`) ; le catalogue compte 148 éléments
(111 à prendre avec des crédits, 4 libres pour tout le monde, dont le margouillat, et 33 qui ne
s'achètent pas : 4 compagnons, 10 trophées de la classe, tee-shirt compris, 15 objets des
applications et 4 de fidélité), 10 emplacements (les 8 des objets, le compagnon et « Le haut »,
de genre `tenue`) et 33 hauts faits, dont 29 actifs ; aucun compte d'élève ni d'enseignant·e. La
vérification de `0014` donne 11 contrôles « ok » sur 11. La base est identique, objet par objet
(506 objets du schéma `commun` et des fonctions `commun_` : définitions, commentaires, colonnes,
contraintes, index, vue, tables de référence), à une base locale construite avec le socle,
`0007`, `0008`, `0010` (le fichier collé, sha256 `40623614…3022c`) et `0014` (sha256
`7f0041be…e811`) ; les droits sont les mêmes, `service_role` mis à part. Les conseillers :
« RLS sans règle » (INFO) et « security definer appelable par anon » (WARN, dont les 35
fonctions `commun_`), attendus ; « reg* non pris en charge » (WARN, 7 colonnes de
`commun.applications`), déjà relevé le 24 novembre ; 28 index pas encore servis (INFO, tables
vides) ; plus aucune clé étrangère sans index. Le moteur d'avatars 2.3 et les pages du haut à
gagner sont publiés le même jour (T273) : l'enseignant·e peut désormais offrir le tee-shirt.
Le fichier `0010` collé est versé au dépôt (`supabase/0010-catalogue.sql`), avec son inverse et
sa vérification, qui donne 19 contrôles « ok » sur 19 sur la base réelle.

Les fichiers de `0011` (les séances de QuizzNSI), `0012` (le niveau), `vacances_0003` (le
Calendrier relié au compte commun) et Alien Python `0002` à `0004` avaient été relus en
novembre, mais n'ont jamais été versés dans un dépôt : ils sont **perdus** (T276). Il faut les
réécrire contre la base d'aujourd'hui, puis les faire relire par un Gardien avant de les montrer.
**`vacances_0003` est réécrit** (T294, 8 décembre 2026), puis publié avec sa page le
9 décembre 2026 (T299) : `calendrier/supabase/0003-compte-commun.sql`, son inverse et sa vérification.
- Son SQL, relu par un Gardien (T296, puis T299), est montrable. Il n'est **pas collé**.
- La page du Calendrier relié à la planque est publiée sans la ligne de réglage qui l'ouvre
  (`"vacances"` dans `COMPTE_COMMUN_CODE_DANS`) : sans elle, la page des élèves est celle d'avant,
  et les élèves entrent avec leur code du Calendrier. La ligne sera publiée juste après le collage.
`0013` (les retours des élèves, T163) est sur sa branche, jamais relu.

Le retrait de l'ancien Lagon Arena est collé et vérifié (voir plus haut). La remise à zéro des comptes,
relue par un Gardien (T278), n'est **pas collée** :
- `supabase/remise-a-zero-des-comptes.sql`, décidée par
  l'enseignant le 8 décembre 2026, pour après la publication de l'avatar dans les applications.
  Elle efface tous les comptes d'élèves et d'enseignant·e·s, sauf ceux de Hello GO. Elle garde
  les référentiels et les réponses de SNT 1er jour. Elle est irréversible. Elle ne sera montrée
  à l'enseignant qu'au moment de la coller, après une nouvelle relecture : elle refuse de tourner
  si une migration a ajouté, déplacé ou retiré une table d'application.

**« Quizz » avec deux z dans la base** (la migration `0015`, T333 ; décision de l'enseignant du
7 décembre 2026 : « Quizz avec deux z partout ») : `supabase/0015-quizz-deux-z.sql` remplace
« cours-quiz » par « cours-quizz » dans 32 textes du catalogue (3 descriptions d'objets d'avatar,
3 de hauts faits de QuizzNSI, 1 ligne du barème et 25 noms d'activités), chacun par sa clé et
seulement s'il est exactement le texte attendu ; sinon, le fichier s'arrête sans rien modifier.
Aucune clé, table, fonction ni droit ne change, rien n'est effacé, et aucune donnée d'élève n'est
lue ni écrite. Aujourd'hui, seules les 3 descriptions de hauts faits s'affichent, dans la planque
de l'élève (onglet « Hauts faits ») ; les 25 noms d'activités s'afficheront dans le journal des
crédits quand QuizzNSI donnera des crédits (`0011`, à réécrire).
- Son SQL, relu par des Gardiens (T336 et T341, puis T359, le 14 décembre 2026), est montrable :
  il est **à coller par l'enseignant**, et n'est **pas collé**. Sa vérification en lecture, lancée
  sur la base réelle le 14 décembre 2026, donne « ÉCART » pour ses deux premiers contrôles (aucun
  texte à deux z, 32 textes à un z) et « ok » pour les six autres, comme attendu avant le collage.
- Elle est indépendante de `vacances_0003`, de `vacances_0004` et de la remise à zéro des comptes :
  elle se colle avant ou après chacune. Son inverse est prêt. Le détail (où chaque texte
  s'affiche, l'essai local, les empreintes) : `supabase/LISEZMOI.md`, partie « 0015 ».
