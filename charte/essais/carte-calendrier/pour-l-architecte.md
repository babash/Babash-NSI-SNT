# La carte du Calendrier : ce qu'il faut brancher (note du Designer pour l'Architecte)

*T300 (8/12), complétée par T401 (14/12). Maquette de référence : `charte/essais/carte-calendrier/index.html` (données inventées, rien de branché). Feuille de style : `assets/carte-calendrier.css`, chargée aujourd'hui par la seule maquette. Moteur d'avatars avec la marche : version 2.4.0 (branche `design/t401-pose-de-marche`), à publier avant la carte.*

**Ce que dit cette note** : comment intégrer la carte dans `calendrier/eleve.js` **sans aucune donnée nouvelle en base**, avec ce que rend déjà `vacances.etat`. Le chemin gardé en base (§ 8) est une suite possible, hors de ce premier branchement.

## 1. Ce que l'enseignant a choisi (clics du 8/12)
- **Le relais des balises** : l'avatar avance sur une route de balises ; chaque case réussie en rallume une.
- **De vrais embranchements** dans un calendrier à plusieurs thèmes par jour (`mode = 'chaque_theme'`).
- **Rien des camarades** sur la carte : seulement « le signal de la classe » (la jauge actuelle, sans nom).
- **Pendant les vacances**, mais la qualité avant la date.
- Rien qui classe : ni total d'XP ni de crédits, ni rang ; on dit « jours différents ».

## 2. Qui fait quoi
| Quoi | Fichier | Rôle |
|---|---|---|
| Les styles de la carte (classes `route-…`) | `assets/carte-calendrier.css` | Designer |
| L'avatar, ses états (`marche`, `repos`, `tres_content`) et ses gestes (`saute`), ses bulles (liste fermée) | `assets/equipage.js` | Designer |
| Les quatre paysages (dessins au trait, SVG en ligne) | la maquette, fonction `PAYSAGES` : à recopier tels quels ; toute retouche passe par le Designer | Designer (dessin), Architecte (copie) |
| Le calcul de la carte (positions, tracé, états), l'ouverture de la fenêtre d'une case, les données | `calendrier/eleve.js` | Architecte |
| Charger la feuille et le moteur | `calendrier/index.html` | Architecte |
| Les styles de la page autour (en-tête, `.btn`, `.jauge`, `.voile`, `.feuille`, `.message`) | `calendrier/calendrier.css`, inchangé | Architecte |

**Charger**, dans `calendrier/index.html`, après `calendrier.css` :
```html
<link rel="stylesheet" href="../assets/carte-calendrier.css">
<script src="../assets/equipage.js"></script>
```
Si le moteur manque (fichier absent, erreur), la carte reste juste : l'avatar se dessine par `CC.dessinerAvatar` (remplacement, sans marche).

**Aucune collision** : toutes les classes de la feuille commencent par `route-`. Essayé : la maquette avec et sans `calendrier/calendrier.css` chargée avant ; pour chaque élément de la carte (434 à 490 selon la scène ; 5 scènes, 320 et 1440 px), la position, la taille, la police, les couleurs, les bordures et les ombres calculées sont identiques.

## 3. Ce que la carte remplace, dans `dessinerCalendrier`
- Les tuiles du score (étoiles, cases faites, jours), « À faire maintenant », la grille et sa légende.
- La carte de la planque se réduit à une ligne (`.route-eleve`) : le pseudo, « N balises rallumées · N jours différents », le lien « Mon avatar et ma planque ». Les étoiles restent dans la fenêtre d'une case et dans la vue en liste ; elles ne s'affichent plus en total.
- Restent tels quels : la fenêtre d'une case (`fenetreCase`), le jeu, la fin de partie, les gains (`lignesGains`), le message « hors ligne », les résultats en attente d'envoi, « Relier à ma planque ».
- Sans compte (`dessinerSansCompte`) : la même carte, avec l'Esprit en capuche (§ 5).

## 4. La structure du DOM
```html
<p class="route-recit">…</p>                         <!-- la phrase d'histoire : le premier jour seulement -->
<div class="route-eleve"><b>Pseudo</b><span class="route-doux">12 balises rallumées · 10 jours différents</span><a href="…">Mon avatar et ma planque</a></div>
<div class="route-mise">
  <div>
    <section class="route-boite" aria-labelledby="t-carte">
      <div class="route-tete"><h2 id="t-carte">Ta route</h2>
        <button class="route-lien" id="retrouver">Me retrouver</button>
        <button class="route-lien" id="vue-bt" aria-pressed="false">Voir en liste</button></div>
      <div class="route-defile" id="defile">                <!-- la boîte qui défile -->
        <ol class="route-carte" id="carte" style="height:…px">  <!-- hauteur calculée -->
          <svg class="route-trace" width="W" height="H" aria-hidden="true">
            <path class="reste" d="…"/><path class="fait-neon" d="…"/><path class="fait" d="…"/>   <!-- une case par jour -->
            <!-- plusieurs thèmes : laisse, detour, pris-attente, pris-neon, pris -->
          </svg>
          <li class="route-troncon [droite]" style="top:…px"><svg class="route-paysage" …/><h3><span>La baie du cône</span><small>départ, …</small></h3></li>
          <li class="route-etape repere atteint" style="left:x;top:y"><span class="route-balise" aria-hidden="true"><span>⚑</span></span><span class="route-etiq [bord-g|bord-d]" aria-hidden="true"><b>Départ</b><br><span>la baie du cône</span></span><span class="sr">Départ de la route.</span></li>
          <li class="route-etape ÉTAT [aujourdhui]" style="left:x;top:y" data-n="numéro">
            <button class="route-balise" data-act="case" data-n="numéro" aria-label="Ven 25 décembre, Le binaire : la case du jour, à faire.">
              <svg class="route-rayons">…</svg>   <!-- rallumée seulement -->
              <span class="route-num">25</span>
              <span class="route-badge" aria-hidden="true"><svg>…</svg></span>   <!-- à rallumer (flèche) ou après (sablier) -->
            </button>
            <span class="route-etiq [bord-g|bord-d]" aria-hidden="true"><b>Aujourd'hui</b><br><span>25 déc.</span></span>
          </li>
          <!-- plusieurs thèmes : li.route-carrefour [vide] (span.route-noeud, span.route-date, span.sr) puis li.route-branche [du-jour] > button.route-balise.ÉTAT -->
          <li class="route-avatar" aria-hidden="true"><span><!-- Equipage.creer --></span></li>
        </ol>
      </div>
    </section>
  </div>
  <aside class="route-cote">
    <section class="bloc route-aujourd">Aujourd'hui … [Jouer la case du jour]</section>   <!-- masqué sous 900 px : la barre du bas le dit -->
    <section>Les chemins : ul.route-legende (plusieurs thèmes seulement)</section>
    <section>Le signal de la classe : la jauge actuelle</section>
  </aside>
</div>
<div class="route-barre" hidden>…<div class="route-quoi"><b>Aujourd'hui</b>ven. 25 déc. · Le binaire · 1 à rallumer</div><button class="btn plein">Jouer</button></div>
```
- Le `main` de la page prend la classe `route-avec-barre` : il laisse la place de la barre du bas (96 px sous 900 px, 24 px au-delà).
- Les boutons des balises gardent `data-act="case"` et `data-n` : l'écouteur actuel ouvre `fenetreCase(n)` sans changement. L'ordre du DOM est l'ordre des jours : au clavier (Tab), on va de jour en jour.
- La vue en liste (`#vue-bt`) remplace l'`ol` par `div.route-liste` (une ligne `li.route-liste-l` par case, ou par jour `p.route-liste-jour` avec ses branches), qui dit la même chose en texte, avec un bouton « Ouvrir » par case.

## 5. Les données : tout vient de `vacances.etat` (rien de nouveau)
`etatCal` rend déjà : `aujourdhui`, `calendrier` (`mode`, `themes`, `ouvertes_max`, `delai_correction`), `cases[]` (`numero`, `jour`, `theme` (null si à venir), `etat` : `a_venir` | `ouverte` | `en_attente` | `faite` | `corrigee`, `corrige_le`, `resultats[]` : `niveau`, `reussi`, `etoiles`, `dans_les_temps`, `fait_le`), `score.jours_differents`, `classe`.

**Rallumée** : la case a au moins un résultat `reussi` (dans les temps ou en rattrapage). C'est la seule chose qui allume une balise.

### L'état d'une balise : la forme, puis un mot, jamais la couleur seule
| État (classe sur `li.route-etape`, ou sur le bouton dans une branche) | Quand (`vacances.etat`) | Forme | Mot de l'étiquette | Nom lu (fin de `aria-label`) |
|---|---|---|---|---|
| `allumee` | un résultat `reussi` | disque plein (encre), huit rayons | — | « balise rallumée » |
| `ouverte` + `aujourdhui` | `jour == aujourdhui`, pas rallumée | double trait, anneau, second anneau qui pulse | « Aujourd'hui » | « la case du jour, à faire » |
| `ouverte` | `etat == 'ouverte'` | double trait | « À faire » | « à faire » |
| `attente` | `etat == 'en_attente'` | double trait et sablier | « Après » | « à faire après les 3 plus anciennes » |
| `rallumer` | `etat == 'corrigee'`, pas rallumée | tirets et flèche de retour | « À rallumer » | « à rallumer, le corrigé est ouvert » |
| `avenir` | `etat == 'a_venir'` | pointillés, chiffre en encre douce | la date seule (« dim. 27 déc. ») | « à venir : s'ouvre dans N jours » |
| `libre` | sans compte, jour passé ; branche laissée | trait simple | — | « case ouverte » ; « branche laissée, toujours ouverte » |
| repère `repere` (`atteint`) | départ, arrivée | losange (plein quand atteint) | « Départ » / « Arrivée » | « Départ de la route », « Arrivée de la route » |

- Le nom lu commence par la date longue et le thème : « Ven 25 décembre, Le binaire : … ». Quand l'avatar est sur la balise : « … Ton avatar est ici. »
- **Un résultat en attente d'envoi** (`enAttente(c)`, téléphone hors ligne) : la balise garde son état et l'étiquette dit « Envoi… » ; l'avatar n'avance pas avant la réponse de la base. Une page ne dit jamais ce que la base n'a pas encore.

### Où se tient l'avatar (une case par jour)
- Sur la balise rallumée la plus loin (la case rallumée de plus grand numéro) ; à l'arrivée si la dernière case est rallumée ; au départ sinon. Il ne recule jamais.
- Les cases manquées restent derrière lui, « À rallumer » une fois leur corrigé ouvert.
- Quand une case est validée : la balise s'allume, le tracé `fait` s'allonge jusqu'à elle, l'avatar y marche (`etat('marche')`, trajet le long du tracé, 8 ms par pixel, 0,8 s au moins), puis `etat('repos')` et `geste('saute')`. La ligne de l'élève et « Aujourd'hui » se redisent aussitôt (« La case du jour est faite. La prochaine s'ouvre demain. »).

### Les embranchements (plusieurs thèmes par jour), sans donnée nouvelle : le repli
- Chaque jour s'ouvre sur un carrefour ; la route se divise en une branche par thème (dans l'ordre de `calendrier.themes` ; à venir, le thème est caché : la branche montre « · »), puis se rejoint au carrefour suivant.
- **Le chemin d'un jour est la première case réussie ce jour-là** : parmi les cases du jour qui ont un résultat `reussi`, celle dont le `fait_le` le plus ancien est le plus tôt. Avant toute réussite, le jour n'a pas de chemin : l'avatar attend sur le tronc, au milieu des branches.
- La fenêtre d'une case dit alors : « Ton chemin du jour sera la première branche que tu rallumes. Les autres restent ouvertes. » **Aucun bouton « Prendre ce chemin »** tant que le chemin n'est pas gardé en base (la maquette le montre avec `?repli=1`).
- Les traits : chemin rallumé (épais plein, classe `pris`) ; branche réussie hors du chemin, un « détour » (fin plein, `detour`) ; branche laissée (pointillés, `laisse`). « Les chemins » (`.route-legende`) les rappelle à côté de la carte. Le trait « chemin pris, à rallumer » (`pris-attente`) ne sert qu'avec le chemin gardé (§ 8).
- Un jour sans chemin, une fois son corrigé ouvert : la date du carrefour dit « À rallumer » ; réussir l'une de ses branches comble la route.
- **« Après », avec plusieurs thèmes** : la base compte `ouvertes_max` *cases* ; avec 5 cases par jour, presque tout passerait « Après ». La maquette compte **3 jours** ouverts sans chemin, à l'affichage seulement (les cases restent jouables). C'est une proposition en attente de l'enseignant (question du rapport T300) ; d'ici là, garder l'`etat` de la base.
- Une case par jour (Noël) : aucun embranchement.

### Sans compte (`cv_calendrier_sans_compte`)
- L'Esprit en capuche (`Equipage.neutre()`) attend juste avant la case du jour, sans route derrière lui : rien n'est gardé, ni ici ni en ligne.
- Les cases passées ne disent ni « À faire » ni « À rallumer » (classe `libre`) ; la case du jour dit « Aujourd'hui ». Une case réussie pendant la visite peut s'allumer en mémoire jusqu'à ce qu'on quitte la page.
- La phrase : « Tu joues sans compte : l'Esprit en capuche fait la route avec toi, mais rien n'est gardé, ni ici ni en ligne. » et le lien vers la planque.

## 6. Le calcul de la carte (à recopier de la maquette)
- **Une case par jour** (`carteA`) : la route serpente en rangs de C balises ; `W` = largeur de `.route-carte`.
  - `C = min(max(3, min(9, ⌊W / 84⌋)), max(3, ⌈(n + 2) / 4⌉))` ; tous les rangs sont pleins, sauf le dernier ; les rangs se répartissent entre les quatre paysages (une route trop courte en montre moins : d'abord la baie du départ, puis le baobab de l'arrivée).
  - Un rang : 132 px de haut (+ 56 px quand l'avatar fait 112 px) ; un titre de paysage : 72 px ; la balise au centre de sa colonne (`pas = W / C`).
  - D'un rang à l'autre, la route passe par le bord, en boucle vers l'extérieur ; le titre du paysage se pose du côté opposé (`droite`).
  - Sur la première et la dernière colonne, l'étiquette s'aligne vers l'intérieur (`bord-g`, `bord-d`) : elle ne sort pas de la carte, et la boucle ne la croise pas.
  - Essayé : de 4 à 35 cases, la scène du milieu des vacances et les quatre scènes à plusieurs thèmes, à 320, 375, 768, 1024 et 1440 px (185 cartes) : aucune route sur un titre ni sur une étiquette, aucune balise sur une autre, rien hors de la carte, aucune erreur, aucun défilement de côté (`python3 -I -B charte/essais/carte-calendrier/essai-carte.py` ; la maquette prend `?jours=N`).
- **Plusieurs thèmes** (`carteFourches`) : un jour = 150 px (+ 56 avec l'avatar de 112 px) ; les branches à `W / 5` ; leurs balises font 44 × 44 px, 104 × 44 px avec le nom du thème quand la carte fait 600 px ou plus (sinon le mot de Python : `=`, `if`, `for`, `def`, `01`).
- **L'avatar** : `Equipage.creer(span, avatar, { taille: 56 (112 si la carte fait 700 px ou plus), cadre: 'entier', etat: 'repos', alt: '', net: true })`, dans `li.route-avatar` (positionné en `left/top`, les pieds sur le haut de la balise : voir `placer()` de la maquette). Avec la planque : `CC.reprendre().fiche.avatar` (déjà lu par `dessinerMonAvatar`).
- À l'ouverture, `.route-defile` défile pour mettre l'avatar aux 48 % de sa hauteur ; « Me retrouver » y revient (en douceur, sauf mouvement réduit).
- La bulle du premier jour : `poignee.bulle(4)` (phrase 4 de la liste fermée), 8 s. Aucune autre bulle sur la carte.

## 7. Écrans, thèmes, mouvement, impression
- **320 à 899 px** : la carte, puis la classe, dessous ; « Aujourd'hui » quitte le côté et passe dans la barre du bas (`.route-barre`, fixe, la case du jour et « Jouer », ou « Choisir » sans chemin). La boîte de la carte fait au plus `min(60vh, 34rem)` et défile seule ; la page ne défile jamais de côté (vérifié à 320 px).
- **900 px et plus** : deux colonnes, la carte et le côté (20 rem, collant) ; la carte fait au plus la hauteur de l'écran moins 150 px ; pas de barre du bas.
- **Clair et obscur** : rien à faire, tout vient des variables de `signal-commun.css` (`--td-*`), qui suivent le réglage de l'appareil et le bouton de la page (`data-theme`).
- **Mouvement réduit** (`prefers-reduced-motion: reduce`) : aucun trajet (l'avatar est posé à l'arrivée), ni pulsation, ni « +5 », ni éclat. Le moteur montre alors l'image fixe de chaque état (la marche : un pas).
- **Impression** : la carte n'est pas faite pour le papier ; si on l'imprime, ni néon, ni trame, ni avatar, ni barre ; la boîte s'ouvre en entier.

### Les contrastes, mesurés sur le rendu (maquette, `window.auditer()`)
54 rendus (9 scènes, 320, 768 et 1440 px, clair et obscur) : 1 094 mesures, aucune sous le seuil. Puis, par élément, le plus faible des deux thèmes (16 rendus et leurs vues en liste) :

| Élément | Clair | Obscur | Seuil |
|---|---|---|---|
| Trait de la route à venir, des branches laissées, bord des balises à venir | 3,49:1 | 4,16:1 | 3:1 |
| Liens « Me retrouver », « Voir en liste » | 8,22:1 | 12,64:1 | 7:1 |
| Ligne de l'élève (`.route-doux`), étiquettes et dates (encre douce) | 9,92:1 | 10,88:1 | 4,5:1 (petit texte) |
| Chiffre d'une balise à venir | 9,92:1 | 10,88:1 | 7:1 |
| Bord des balises à faire, chemins pris et détours | 18,89:1 | 15,47:1 | 3:1 |
| Titres, mots d'état, barre du bas | 18,89:1 | 15,47:1 | 7:1 |

Les étiquettes ont un fond plein : la trame n'est jamais sous un texte. Les néons ne sont que des ombres décalées, du décor.

## 8. Plus tard (hors de ce branchement) : le chemin gardé en base
Seulement si l'enseignant le valide, SQL montré : une table `vacances.chemins` (élève, calendrier, jour, thème, `choisi_le`), une fonction `cv_chemin`, et `chemins: [{ jour, theme }]` dans `vacances.etat`. Le bouton « Prendre ce chemin » (et le trait `pris-attente`) n'apparaît qu'après le collage, par un réglage du site. Détail : rapport T300. D'ici là, le repli du § 5 est la règle, et il reste vrai ensuite pour les jours sans chemin gardé.

## 9. Ce qui reste à l'Architecte, dans l'ordre
1. Le moteur d'avatars 2.4.0 publié (Gardien, circuit lourd).
2. Cette feuille et la maquette publiées (Gardien).
3. Le branchement dans `calendrier/eleve.js` et `calendrier/index.html` : une case par jour et embranchements en repli, sans SQL ; Critique, puis Gardien.
4. La fiche du Calendrier (Bibliothécaire) : la carte, et aucune donnée nouvelle.
