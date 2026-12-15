# Le moteur d'avatars `Equipage`

Module JavaScript sans dépendance : `assets/equipage.js`. Il dessine en pixel art (grille de 48 × 64, gabarit « tout rond », contour automatique) l'avatar d'un·e élève décrit par un petit objet JSON, et le margouillat vert à turbine. Démonstration : `charte/avatars.html`.

Rien n'est envoyé, rien n'est gardé par le module : c'est l'application qui garde la description.

## Charger le module

```html
<script src="../assets/equipage.js"></script>
```

Il crée `window.Equipage` (ou `module.exports` sous Node, pour des essais). Il injecte une seule feuille de style (`<style id="equipage-css">`).

## La description (ce que la base garde)

Un objet JSON d’environ 450 octets (600 au plus, avec les huit emplacements remplis par les identifiants les plus longs). Tout champ absent ou inconnu prend sa valeur par défaut : `Equipage.normaliser(d)` renvoie toujours une description valide (à appeler avant d'enregistrer).

```json
{
  "v": 1,
  "lignee": "humain",
  "teint": 5,
  "corps": "moyenne",
  "coiffure": "court",
  "cheveux": "noirs",
  "haut": "tshirt",
  "bas": "pantalon",
  "chaussures": "baskets",
  "objets": { "tete": "aucun", "visage": "aucun", "cou": "aucun", "dos": "aucun", "main": "aucun", "epaule": "aucun", "pieds": "aucun", "autour": "aucun" },
  "fauteuil": false,
  "compagnon": "margouillat",
  "couleurs": { "haut": "canard", "bas": "anthracite", "accent": "cyan", "chaussures": "blanches", "yeux": "bruns" }
}
```

| Champ | Valeurs |
|---|---|
| `lignee` | `humain`, `cyber`, `nuee`, `mutant`, `lagon`, `esprit`, `greffe` |
| `teint` | entier de 1 à 8 (sans effet pour Nuée et Esprit) |
| `corps` | `fine`, `moyenne`, `ronde` |
| `coiffure` | 16 coiffures (`court`, `rase`, `lisses`, `boucles`, `tresses`, `afro_pixel`, `capuche`…) |
| `cheveux` | un nom de la palette `cheveux`, ou `#rrggbb` |
| `haut`, `bas`, `chaussures` | 12 (dont les maillots de Madagascar, blanc, rouge et vert, et des Comores, vert avec le croissant et les quatre étoiles ; sans écusson de fédération, sans marque, sans numéro), 8 (dont le salouva) et 6 pièces ; `haut: "aucun"` n'existe que pour Nuée et Esprit |
| `haut` à gagner (`catalogue.haut_gagne`, T214) | `tshirt_tete_de_mort`, « Tee-shirt noir à tête de mort » (famille `classe`, `gagne: true`) : un trophée de la classe, jamais libre ni en boutique, sans haut fait pour l'instant. `normaliser` l'accepte et le moteur le dessine ; c'est la base (`verifier_avatar`) et la page qui disent si l'élève l'a. Il est à part de `catalogue.haut`, que les pages proposent à tout le monde : une page ne le propose qu'à qui l'a gagné. |
| `objets` | un objet par emplacement, cumulables : 28 pour la tête, 14 pour le visage, 16 au cou et à la taille, 14 dans le dos, 33 dans la main, 12 sur les épaules, 11 aux pieds, 17 autour (145 en tout, version 2.3), rangés en 11 familles (`Equipage.catalogue.familles`) |
| `libre` (champ du catalogue) | `true` pour les pièces de tous les jours, libres pour tout le monde dès le départ : `epaule:kishali`, `tete:kishali_tete`, `tete:bandana` (24/11) |
| `fauteuil` | `true` ou `false` : une aide technique, jamais à gagner |
| `compagnon` | `aucun`, `margouillat` (de départ), `maki`, `robot`, `tortue`, `roussette` (marqués `gagne: true` dans le catalogue) |
| `couleurs.*` | un nom de palette (`tissu`, `neon`, `chaussures`, `yeux`) ou `#rrggbb` |

Les listes exactes, avec les noms à afficher : `Equipage.catalogue`, recopié dans `assets/equipage/catalogue.json` (à régénérer quand le module change). Une base de données peut s'en servir pour vérifier une description, mais le plus simple est de garder le JSON tel quel (`jsonb`) et de le normaliser à l'affichage.

Aucune pièce n'est liée à un genre. Les anciennes clés `accessoire`, `tete` et `visage` (version d'essai) sont reprises dans leur emplacement par `normaliser`. Version 2 : les identifiants retirés de la v1 sont repris (`masque` devient `loup`, `chale` devient `kishali`, `ballon` passe aux pieds en `ballon_foot`, `monocle_visee` devient `monocle_pixels`). Les objets de carte postale de l'ancienne famille « Mayotte » (T112d) sont retirés sans reprise : un identifiant inconnu devient `aucun`. Retirés le 24/11 à la demande de l'enseignant, sans reprise (ils deviennent `aucun`) : `tete:bouchon_mamoudzou` et `main:perche_extensible`. D'autres objets du quotidien sont dessinés dans le module mais pas encore au catalogue (bob, perles, écouteurs, sacoche, sac porté devant, téléphone, bouteille, bracelet, claquettes-chaussettes, deux autres casquettes, le maillot `maillot_foot`) : `normaliser` les refuse tant qu'ils n'y sont pas. Une description v1 reste valide : les emplacements `cou` et `pieds` prennent `aucun`.

### Les familles d'objets

`clin` (clins d'œil), `classe` (les gimmicks de la classe, dont `main:dessin_karim`, « Le dessin de Karim », `main:bouteille_percee`, « La bouteille d'eau percée », tenue au repos, un mince jet vers le haut pendant un geste ; T133c ), `fidelite` (les 4 trophées des hauts faits de fidélité, T133c : `autour:aura_etincelle`, `autour:aura_halo`, `autour:aura_supernova`, `dos:ailes_circuit`), `applis` (les 18 objets des applications, T133b : chacun a aussi les champs `application` et `haut_fait` ; ce sont des trophées, que `aleatoire` ne tire jamais), `heros`, `pirate`, `lycee` (le style du lycée, choisi par l'enseignant : casquette « PLATA O MABAWA », lunettes de ski, peigne, cœlacanthe en peluche ; avec le salouva et les deux maillots en tenue), `punk`, `cyber`, `nature`, `classique`. Chaque objet du catalogue a son champ `famille`. La casquette à slogan a aussi un champ `texte` (le slogan en capitales) : il est illisible sur l'avatar et s'affiche en grand à côté (l'éditeur le montre sous l'aperçu).

Règle de dessin : on reprend les **codes d'un genre** (cape, tricorne, crête…), jamais un objet reconnaissable d'une œuvre. Pour les clins d'œil, **le nom porte la référence, la forme est inventée** (une moufle, un ustensile de cuisine, un objet de la Flottille). Ni arme, ni crâne, ni objet religieux, ni nom d'œuvre ou de personnage, y compris dans les identifiants. Une seule exception au crâne, demandée par l'enseignant (1/12) : la tête de mort du tee-shirt noir, celle du pavillon de la Flottille, en pixels (crâne large et rond, orbites carrées, nez en deux pixels, dents en créneaux ; ni os croisés, ni chapeau, ni crâne allongé).

### Ajouter un objet

La plupart des objets sont des cartes de pixels dans la table `SPR` du module : `ou` (point d'accroche : `main`, `tete`, `visage`, `cou`, `dos`, `epg`, `epd`, `pieds`), `a` (le point d'accroche dans la carte), `r` (les rangées, `.` transparent) ou `f` (plusieurs images), `p` (la palette : `A` et `B` sont les néons de l'avatar, `H` son haut, `S` sa peau). `gros: 1` double la carte (algorithme Scale2x). On l'ajoute ensuite dans `OBJETS` avec son nom, son emplacement et sa famille.

## Afficher un avatar

```js
var a = Equipage.creer(element, description, { taille: 96, etat: 'content' });
a.etat('triste');        // change d'état
a.maj(nouvelleDescription);
a.options({ taille: 48 });
a.description;           // copie normalisée
a.detruire();
```

Options :

| Option | Défaut | Rôle |
|---|---|---|
| `taille` | 96 | hauteur en pixels CSS |
| `etat` | `repos` | `repos`, `content`, `tres_content`, `triste`, `concentre`, `salue`, `dort`, `marche` (2.4) |
| `cadre` | `auto` | `pastille` (visage, sous 32 px), `buste` (32 à 63 px), `entier` (64 px et plus) |
| `compagnon` | `true` | `false` pour cacher le compagnon (il n'apparaît qu'en cadre entier) |
| `anime` | `true` | `false` pour l'image fixe |
| `alt` | texte généré | `''` pour un avatar décoratif (`aria-hidden`) |
| `fond` | selon le thème | `obscur` ou `clair` pour forcer le liseré de lecture |
| `net` | `false` | `true` arrondit la taille à un multiple entier de la grille |

`Equipage.svg(description, options)` renvoie la même image en chaîne SVG. `Equipage.texte(description, etat)` renvoie le texte alternatif.

Netteté : 24 px (pastille 24 × 24), 32 px (buste 32 × 32), 56, 112, 168 ou 224 px (entier) tombent sur des pixels entiers ; les autres tailles restent nettes, avec des pixels de largeur inégale.

## Les états

Huit états. Les sept premiers sont chacun une suite de 3 à 5 images (CSS, sans script) : au repos (respire, regarde à gauche et à droite, cligne), content·e (saute, petits cœurs), très content·e (bras levés, yeux en étoile, confettis : pour la réussite), triste (nuage qui pleut, larmes en cascade, traits d'abattement : après une erreur), concentré·e (tablette, langue tirée, goutte de sueur, engrenage, puis l'ampoule de l'idée), salue (clin d'œil), dort (Zzz et bulle au nez qui éclate : salon d'attente). Avec `prefers-reduced-motion`, à l'impression ou avec `anime: false`, seule la première image reste.

**La marche** (version 2.4.0, T300b et T401), le huitième état : `etat: 'marche'`, de face, 4 images (0,76 s le cycle). Elle est faite pour la carte du Calendrier des vacances, où l'avatar avance sur un chemin ; aucune page publiée du site ne l'utilise encore. Le pied gauche puis le pied droit se lèvent de 2 pixels, le bras opposé balance, le corps rebondit d'un pixel entre deux pas.
- Un objet porté aux pieds (palmes, bottes, ressorts…) suit le pied, avec sa lueur (la fleur du pied Greffé·e) ; ce qui reste au sol (le ballon, le skate, le nuage-taxi) ne se lève pas avec le pied : il suit seulement le rebond du corps.
- En fauteuil, les roues tournent et le corps rebondit, sans pas ; Nuée et Esprit flottent ; le compagnon suit.
- L'image fixe (mouvement réduit, impression, `anime: false`) est un pas, le pied gauche levé.
- Rien ne change dans les autres états : leurs images sont identiques à celles de la version 2.3.0, au caractère près (`node charte/essais/comparer-moteur.js`).
- Essais : `node charte/essais/essai-marche.js` (tout avatar du catalogue, de 24 à 112 px) ; planche à regarder : `charte/essais/pose-de-marche.html` (`?groupe=base|compagnons|dos|autour|pieds|tete|main&taille=112|56&theme=light|dark`).

## Dans les applications (T133b)

Les applications de jeu chargent `assets/signal-commun.css`, `assets/applis.css` puis ce module, depuis le site. Mode d'emploi complet, avec un exemple de lobby, de question et de podium : [`charte/applis.md`](../../charte/applis.md) ; démonstration : `charte/applis.html`.

- États d'usage (alias) : `lobby` (repos), `attente` (concentré·e), `repondu` (repos et fanion), `fete` (très content·e), `applaudit` (content·e).
- Poignée : `geste('salue' | 'saute' | 'rit' | 'sieste' | 'tempete', { duree })` (la tempête : un tour sur soi-même dans un tourbillon, 1,8 s ; état du moteur `tempete`), `bulle(numero, null, { duree })` (seulement la liste fermée du moteur, `Equipage.phrases`, 21 phrases ; tout tableau ou objet fourni par l'appelant est refusé ; 6 bulles au plus par page ; `Equipage.adresse('monsieur' | 'madame')` choisit la forme de la phrase 19), `marque('repondu' | null)`, `serie(n)`.
- Page : `Equipage.calme(bool)`, `Equipage.plafond(n)`, `Equipage.pause(bool)` (automatique quand l'onglet est caché), `Equipage.neutre()` (l'Esprit en capuche), `Equipage.applis`, `Equipage.viderCache()`.
- Données versionnées : `assets/equipage/applis.json` (phrases, gestes, états d'usage, objets et hauts faits) et `assets/equipage/catalogue.json`, régénérés par `node charte/equipage-donnees.js` (`--verifier` pour contrôler). Essais : `node charte/tester-equipage.js`, `python3 -I -B charte/tester-applis.py`.

## Le margouillat

```js
Equipage.margouillat(encadre, { bord: 'haut', position: '80%', taille: 24, etat: 'neutre' });
```

- `bord` : `haut` (il marche dessus), `bas` (au plafond), `gauche` (il monte), `droite` (il descend). L'encadré passe en `position: relative` s'il était statique.
- `taille` : longueur en px, ou une longueur CSS comme `'9mm'` pour le papier.
- `etat` : `neutre`, `content`, `triste` ; `sens` et `miroir` pour forcer l'orientation.
- `encre` : `couleur` (défaut), `noir`, ou `auto` (couleur à l'écran, noir à l'impression).
- `Equipage.margouillatSVG(options)` renvoie la chaîne SVG.

## Compagnon seul

`Equipage.compagnonSVG('maki', { etat: 'content', taille: 48 })`.

## Ce qui reste à l'application

- Garder la description (une par élève), et la liste de ce que l'élève a débloqué (le module dessine tout, il ne sait pas ce qui est gagné).
- Ne montrer les avatars qu'aux camarades de la classe ; aucun classement, aucun score à côté d'un avatar.

Dessins originaux, CC BY-SA 4.0 ; code sous licence MIT. Auteur : Babash - NSI Tani Malandi.
