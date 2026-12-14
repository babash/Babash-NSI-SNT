# Le compte commun : un code pour toutes les applications

*Mode d'emploi du module `assets/compte-commun.js` (T101b, T132d). Retour au [sommaire](README.md).*

Un·e élève a **un seul code** (deux mots et trois chiffres, comme `PIRATE-ETRAVE-772`), un compte et un avatar pour toutes les applications. Un·e enseignant·e a **un seul code** (trois mots et quatre chiffres) pour ses classes, ses élèves et les tableaux de bord. La base : les fonctions `commun_…` du projet Supabase (SQL `supabase/0007-compte-commun.sql` et `0008-enseignants-communs.sql`, en base depuis le 24/11/2026 ; le catalogue des avatars, `0010`, et le haut à gagner, `0014`, collés par l'enseignant le 8/12/2026).

## Les pages du site

| Page | Pour qui | Ce qu'on y fait |
|---|---|---|
| `eleve/` (« Ma planque ») | l'élève | créer son code (seul·e ou par le lien de classe `eleve/?classe=ABCD`), entrer avec son code, « Mon avatar », la boutique, ses trophées, ses hauts faits, sa classe, la carte de son code à imprimer, « Ce n'est pas moi », « Effacer mes données » ; venu·e d'une application reliée (`eleve/?retour=…`, voir plus bas), y revenir par « Revenir à la séance » |
| `enseignant/` | l'enseignant·e | créer son espace (le code est montré une seule fois), ses classes (lien et QR code faits dans la page ; archiver une classe), ses élèves (avatar, hauts faits, trophées, nouveau code ; attribuer de l'XP, accorder un haut fait, offrir un trophée), le mode projection, les tableaux de bord des applications, supprimer son espace |

Le réglage `COMPTE_COMMUN_EN_LIGNE` de `reglages.js` choisit le mode : `false`, une démonstration en mémoire (rien n'est envoyé) ; `true`, la base. Quatre réglages taisent ce qui n'existe pas encore :
- `COMPTE_COMMUN_NIVEAU` : le choix du niveau, à mettre à `true` après la migration du niveau ;
- `COMPTE_COMMUN_CODE_DANS` (depuis le 8/12/2026, T281) : les applications reliées dont la version publiée lit déjà le code de l'élève, sans encore donner de crédit ni de haut fait (leurs identifiants, par exemple `["quizz_nsi"]`). La planque dit alors que le code y marche (le chapo, la carte « Je suis nouveau ou nouvelle », l'onglet Applications, « Ouvrir · ton code marche ici », la carte imprimée du code, le bandeau de retour), et leurs hauts faits pas encore gagnés disent par exemple « Bientôt, quand QuizzNSI donnera ses hauts faits. ». Depuis le 8/12/2026 (T297), `["quizz_nsi"]` : la version de QuizzNSI qui lit le code (l'avatar commun en séance, T275) a été publiée le même jour, juste avant. Le tableau s'écrit un identifiant par ligne : une application s'y ajoute d'une ligne, le jour où sa version qui lit le code est publiée, pas avant ;
- `COMPTE_COMMUN_APPLICATIONS` : depuis le même jour, il ne dit plus seulement « une application est branchée ». À mettre à `true` quand les applications donnent crédits et hauts faits (par le serveur ou par la séance : migration 0011 des séances…), que les anciens codes des applications se relient au compte commun et que le code d'enseignant·e les ouvre ; les pages parlent alors des codes et des espaces des applications et des crédits qu'elles donnent ;
- `COMPTE_COMMUN_CATALOGUE` : « Offrir un trophée » et « Archiver la classe » (migration 0010), à `true` depuis le 24/11/2026 : la page ne les propose que si le catalogue lu en base a des objets à prix, donc une fois 0010 en base (depuis le 8/12/2026, les deux sont proposés) ; si la lecture du catalogue échoue, elle ne les propose pas et le dit en haut de l'espace.

La boutique, les hauts faits, les trophées et les pièces libres de la loge (kishali, bandana) suivent, eux, le catalogue lu en base, sans réglage : avant 0010, ils étaient annoncés pour bientôt, sans être proposés (`commun_porter` refusait les pièces) ; depuis le 8/12/2026 (0010 en base), la boutique est ouverte et dit que, pour l'instant, seul·e l'enseignant·e donne des crédits (l'XP attribuée et les hauts faits accordés), et les hauts faits des applications qui ne lisent pas encore le compte restent marqués « Bientôt ».

Le texte des hauts faits que lit l'élève dans la planque vient donc de la base, et non du moteur d'avatars. Depuis le 14/12/2026 (lot « quizz » de l'homogénéisation), le moteur (`Equipage.applis`, `assets/equipage/applis.json`) et sa démonstration (`charte/applis.html`) écrivent « cours-quizz », avec deux z, dans les conditions des trois hauts faits de QuizzNSI ; le catalogue en base (0010) écrit encore « cours-quiz », à un z, dans ces trois conditions et dans la description des trois objets qu'elles donnent. Les aligner demande une migration, montrée à l'enseignant avant d'être collée.

**Le haut à gagner** (`0014`, collée le 8/12/2026 ; moteur d'avatars 2.3 et pages publiés le même jour, T273) : le tee-shirt noir à tête de mort est un trophée de la classe, de l'emplacement « Le haut », sans haut fait pour l'instant. La planque le montre, dessiné, parmi les trophées à gagner (« Ton enseignant·e peut te l'offrir. ») ; l'enseignant·e l'offre par « Offrir un trophée », avec un motif ; la loge ne le propose dans « Haut » qu'à qui l'a reçu, et la base refuse un avatar qui le porte sans l'avoir (`commun.verifier_avatar`). Les autres hauts restent gratuits pour tout avatar. Sa couleur est fixe, comme celle des maillots aux couleurs de Madagascar et des Comores : pour ces hauts, la loge ne propose pas de couleur et écrit « Couleur du haut : Fixe pour ce haut » (depuis le 8/12/2026, T281) ; la couleur choisie reste gardée pour un autre haut, et « Sans haut » garde sa liste. La planque tient sa propre liste des maillots de couleur fixe (`HAUTS_COULEUR_FIXE`, dans `assets/planque.js`) et traite tout haut à gagner comme fixe, le moteur ne publiant pas encore la sienne (`MAILLOT_PAYS`, `HAUT_FIXE`). Le moteur le tient à part des hauts libres (`Equipage.catalogue.haut_gagne`), et `donnees/compte-commun/apparences.json` le range dans `elements` (emplacement `haut`), l'emplacement étant dans `tenues`.

## Les règles que le module garantit

- **Jamais de code ni de jeton dans une adresse.** Les appels partent en `POST`, dans le corps. Un `?code=` ou un `?jeton=` trouvé dans l'adresse est retiré et ignoré. Seul le code de classe (4 lettres, public) peut être dans un lien.
- **La garde du jeton** (clé `compte-commun:session` : le jeton, sa fin, le pseudo et `appareil`) : sans « C'est mon téléphone », dans cet onglet seulement (`sessionStorage`, 1 jour au plus après l'entrée du code : la base refuse ensuite le jeton, qui ne se prolonge pas) ; avec « C'est mon téléphone », dans le navigateur (`localStorage`, 30 jours après le dernier usage, en base comme sur l'appareil : `prolonger`, après chaque appel réussi). Tous les sites de `babash.github.io` ont la même origine : une application lit le jeton posé par une autre (le détail, cas par cas : « Ce qui reste ouvert sur l'appareil », plus bas).
- **Le code de l'enseignant·e** reste en mémoire de la page ; avec « Rester ouvert dans cet onglet », dans l'onglet. Jamais dans le navigateur.
- **Lecture tolérante d'un code** : majuscules ou minuscules, espaces, tirets ou rien, accents : `pirate etrave 772` vaut `PIRATE-ETRAVE-772`.
- **Jamais d'exception** : chaque appel rend une promesse `{ ok: true, … }` ou `{ ok: false, message }`, avec un message en français (code faux, trop d'essais, hors ligne, base injoignable). Une page ne s'arrête jamais à cause du compte commun.
- **Une seule clé** : la clé publique (« publishable ») du projet. Le module refuse une clé « secret » ou « service_role ».
- **Aucune dépendance**, aucune requête vers un autre hôte que la base (et le site pour l'avatar).
- **Aucune redirection ouverte** : la planque ne renvoie que vers une application de la liste blanche, et seulement quand l'élève clique (voir ci-dessous).

## Revenir à l'application d'où l'on vient (`?retour=`)

Depuis le 8/12/2026 (T281), le code se crée et l'avatar se règle dans la planque seulement : une application reliée y envoie l'élève avec l'adresse où revenir, `eleve/?retour=<adresse>`. La planque montre alors, au-dessus de son contenu, « Tu viens d'une séance de QuizzNSI. » (ou « Tu viens de QuizzNSI. ») et un bouton « ← Revenir à la séance » (depuis `rejoindre.html`, la page élève d'une séance) ou « ← Revenir à QuizzNSI » : discret à l'accueil, caché pendant que le code est montré (jusqu'à « C'est noté », pour qu'il soit noté avant de partir), principal dans la planque, et répété sous « C'est porté. » dans la loge. Depuis T288 (8/12/2026), le bandeau naît caché et ne s'affiche que rempli (jamais de cadre vide) : pendant le chargement, il dit « Quand tu as fini ici, reviens-y avec ce bouton. », avec le bouton discret ; si la planque ne s'ouvre pas (catalogue illisible, base injoignable ou en panne, hors connexion, réponse illisible, `apparences.json` illisible, `compte-commun-pages.js` absent), il dit « Ta planque ne s'ouvre pas pour l'instant : tu peux y retourner sans attendre. », avec le bouton principal (qui garde l'allure discrète quand `compte-commun-pages.js` manque) ; sans `compte-commun.js`, il n'y a aucun bouton, car l'adresse ne peut pas être vérifiée (le retour du navigateur reste). En démonstration (réglage à `false` ou incomplet), rien n'est gardé en quittant la page : le bandeau ne promet donc pas que l'application reconnaîtra l'élève. Pour une application de `COMPTE_COMMUN_CODE_DANS` (QuizzNSI depuis le 8/12/2026), en service, le bandeau dit ce qui reste ouvert, avec les mots de la case « C'est mon téléphone » (T288, S8) : à l'accueil, « Crée ton code ou entre avec, puis reviens avec ce bouton : QuizzNSI te reconnaîtra. » ; dans la planque, « Tu es connecté·e dans cet onglet seulement : reviens avec ce bouton, et QuizzNSI te reconnaîtra. » sans la case, et « Tu restes connecté·e dans ce navigateur : QuizzNSI te reconnaîtra. » avec. Pour une application que le réglage ne cite pas, il dit seulement « Quand tu as fini ici, reviens-y avec ce bouton. ». Si l'avatar a été changé sans être porté, le bouton propose « Le porter et revenir » ou « Revenir sans le porter ». `?retour=` survit à la création du code, au lien de classe (`?classe=` est retiré après l'inscription, `?retour=` reste), aux onglets et au rechargement. Sans paramètre, la planque est inchangée.

- **Une seule liste blanche**, `APPLICATIONS_RELIEES` dans `assets/compte-commun.js`, que l'Architecte étend d'une ligne par application : aujourd'hui QuizzNSI (`https://babash.github.io/quizz-nsi/`) et, depuis le 9/12/2026, le Calendrier des vacances (`https://babash.github.io/Babash-NSI-SNT/calendrier/`). Le Calendrier ne lit le code qu'une fois inscrit au réglage `COMPTE_COMMUN_CODE_DANS`, après la migration `vacances_0003`. D'ici là, le bandeau de retour de la planque ne promet pas qu'il reconnaîtra l'élève. Tous les dépôts de l'enseignant partagent l'hôte `babash.github.io` : c'est le chemin de l'application qui est contraint.
- **Ce qui est refusé** (`CompteCommun.adresseDeRetour`) : tout ce qui n'est pas en https sur `babash.github.io` sous l'adresse d'une application de la liste ; un port, un identifiant ; `..`, `//`, `\`, `%2e`, `%2f`, `%5c`, `%00` ; une espace, un caractère de contrôle, `<`, `>`, `"`, `'` et l'accent grave ; une adresse qui n'est pas sous sa forme normale, celle de `location.href` (ce qui écarte aussi un schéma ou un hôte en majuscules, l'Unicode et les noms de domaine internationalisés) ; plus de 400 caractères ; une adresse qui porte `code=`, `code_prof=`, `jeton=`, `token=`, `access_token=`, `refresh_token=`, `pseudo=`, `cle=` ou `retour=` ; depuis T288, ces clés sont aussi cherchées une fois décodées, comme une page les lit (`URLSearchParams` : `?%63ode=`, `?CODE=`, `?code+=`, `?code[]=`, `?code` sans valeur), dans la requête comme dans le fragment. Une valeur refusée est ignorée sans erreur et retirée de l'adresse (`?classe=` reste). Le libellé du bandeau et du bouton vient de la liste, jamais de l'adresse, et la page ne part que sur un clic.
- **Le contrat pour une application** :
  1. l'Architecte l'inscrit dans `APPLICATIONS_RELIEES`, avec son adresse `https://babash.github.io/<dépôt>/` (barre finale comprise) et ses pages de séance ;
  2. le lien vers la planque est `CompteCommun.lienPlanque(location.href)` ; sans le module (site en panne), `https://babash.github.io/Babash-NSI-SNT/eleve/?retour=` suivi de `encodeURIComponent(location.href)` ;
  3. il s'ouvre dans le même onglet, jamais avec `target="_blank"` : le compte ouvert dans l'onglet ne suivrait pas ;
  4. l'adresse de retour ne porte ni code, ni jeton, ni pseudo (sinon elle est ignorée) ; un code de séance public (`?s=`) est permis ;
  5. au retour, la page se recharge et relit le compte (`CompteCommun.qui()`, puis `reprendre()`).
- Le lien « Mon avatar » du bandeau « mes applications » (`CompteCommun.bandeau`) passe lui aussi par `lienPlanque(location.href)`.
- Les essais : `scripts/tests/test_retour_planque.py` (en démonstration, et en ligne avec une API imitée par des réponses inventées, jamais la base ; depuis T288, 290 vérifications avec `--avant` : 7 adresses permises, 59 valeurs hostiles et 4 qui ne sont pas du texte, la planque arrivée avec chacune, le parcours de la séance, tous les états de la planque avec `?retour=` (chargement, erreurs, hors connexion, fichier manquant, réglage incomplet, sans compte, code montré, connecté·e, chaque onglet, session refusée), un guet qui compte, à chaque image affichée, tout bandeau visible et vide, et les rendus) ; sur une base locale, `scripts/tests/test_compte_commun_en_ligne.py`, qui vérifie l'onglet Applications selon `COMPTE_COMMUN_CODE_DANS`.

### Ce qui reste ouvert sur l'appareil

Les mêmes faits pour toutes les applications reliées (relus dans `assets/compte-commun.js`, `garderSession` et `prolonger`, et `supabase/0007-compte-commun.sql`, `commun.sessions.garde_jours` ; essayés sur une base locale, T288 et T297) :

| | Sans « C'est mon téléphone » | Avec « C'est mon téléphone » |
|---|---|---|
| Ce qui est gardé | `{ jeton, jusqu, pseudo, appareil: false }`, sous la clé `compte-commun:session` | le même, avec `appareil: true` |
| Où | `sessionStorage` : **cet onglet seulement**, partagé par les pages de `babash.github.io` ouvertes dans le même onglet (une application le lit si l'élève y revient dans cet onglet) ; un autre onglet ne voit rien ; fermer l'onglet l'efface | `localStorage` : **tout le navigateur**, tous ses onglets, toutes les pages de `babash.github.io` |
| Combien de temps | 1 jour après l'entrée du code, quoi qu'il arrive : la base refuse ensuite le jeton, qui ne se prolonge pas | 30 jours après le dernier usage, en base comme sur l'appareil |
| Ce qui le ferme | fermer l'onglet ; « Me déconnecter » ; « Ce n'est pas moi » ; un jeton expiré | « Me déconnecter » ; « Ce n'est pas moi » ; 30 jours sans usage |
| Jamais | ni code ni jeton dans une adresse (le module les retire) | pareil |

- Une application reconnaît l'élève si `CompteCommun.qui()` rend un compte ; `qui().appareil` dit lequel des deux cas s'applique. Un lien vers la planque ouvert dans un nouvel onglet casse le premier cas : il s'ouvre donc toujours dans le même onglet (le contrat, plus haut).
- Quand une application le dit à l'élève, ce sont les mots de la planque : « Tu restes connecté·e dans ce navigateur » ou « Tu es connecté·e dans cet onglet seulement », et le bouton « Me déconnecter ». QuizzNSI les reprend à la fin d'une séance, depuis le 8/12/2026.

## Brancher une application (exemple de 15 lignes)

```html
<div id="mon-compte"></div>
<script src="https://babash.github.io/Babash-NSI-SNT/assets/compte-commun.js"></script>
<script>
  if (window.CompteCommun) {                         // le site peut être injoignable : le jeu continue
    CompteCommun.configurer({ en_ligne: true, url: 'https://cukahpyqkljiddmimpyi.supabase.co',
                              cle_publique: 'sb_publishable_…' });   // la clé de reglages.js du site
    CompteCommun.bandeau(document.getElementById('mon-compte'), { application: 'quizz_nsi' });
    var qui = CompteCommun.qui();                    // { pseudo } si un compte est ouvert sur l'appareil
    if (qui) {
      CompteCommun.reprendre().then(function (r) {   // la fiche : pseudo, avatar, hauts faits
        if (r.ok) demarrer(r.fiche.pseudo, r.fiche.avatar);   // « Continuer en tant que Zoé ? »
        else demarrer(null);                         // session expirée : on joue avec un pseudo
      });
    } else demarrer(null);
  }
</script>
```

## L'interface

| Appel | Rend |
|---|---|
| `configurer(reglages)` | le mode, `'demo'` ou `'supabase'` |
| `creer(pseudo, { appareil, niveau })` | `{ ok, code_affiche, fiche }` (le jeton reste dans le module) |
| `entrer(code, { appareil })`, `reprendre()`, `quitter()` | la fiche ; `quitter` ferme le compte sur l'appareil (« Ce n'est pas moi ») |
| `qui()`, `connecte()` | le pseudo gardé avec le jeton, sans appel |
| `porter(avatar)`, `renommer(pseudo)`, `lierCode(code)`, `effacerMoi('EFFACER')` | le résultat |
| `classeParCode(code)`, `rejoindre(code)`, `maClasse()` | la classe ; ses camarades (pseudo, avatar, hauts faits ; jamais d'XP, de crédits ni de codes) |
| `evenementPage('td', 'feuille_validee', cle)` | les crédits du barème (feuilles de TD seulement : un téléphone de QuizzNSI ne se donne rien) |
| `bandeau(element, { application })` | le bandeau « Zoé · mes applications » |
| `lienPlanque(adresse)`, `adresseDeRetour(adresse)` | le lien vers la planque, avec `?retour=` quand l'adresse est permise ; l'adresse de retour vérifiée (`{ application, nom, adresse, seance, libelle }`) ou `null` |
| `applicationsDuCode()` | les applications reliées où le code marche déjà (réglage `COMPTE_COMMUN_CODE_DANS` ; toutes en démonstration) |
| `dessinerAvatar(element, avatar, options)` | l'avatar, par le moteur `assets/equipage.js` |
| `prof.creerEspace`, `prof.ouvrir`, `prof.creerClasse`, `prof.modifierClasse`, `prof.classe`, `prof.nouveauCodeEleve`, `prof.supprimerEspace`… | l'espace enseignant·e |
| `disponible(fonction)` | faux pour une fonction d'une migration à venir (le niveau : `0012`, T132e) ; `commun_prof_offrir` et `commun_prof_archiver_classe` (0010, en base depuis le 8/12/2026) le sont avec le réglage `COMPTE_COMMUN_CATALOGUE` et un catalogue lu en base qui a des objets à prix |

## Essayer

- La démonstration : `reglages.js` à `false`, puis `eleve/` et `enseignant/` (codes `DEMO-…`). Test : `scripts/tests/test_compte_commun.py`.
- En ligne, sur une base **locale** (jamais la base réelle) : `python3 -I -B scripts/tests/test_compte_commun_en_ligne.py --psql "psql -h … -p … -U postgres"` reconstruit la base avec les fichiers de `supabase/`, imite l'API (`scripts/calendrier_serveur_essai.py`) et joue les parcours à 320, 768 et 1440 px, en clair et en obscur.
