# Design : le détail

Le « rapport complet » du domaine. **À lire seulement si c'est nécessaire** : un cas que le résumé (`../design.md`) ne tranche pas, une règle à interpréter, un doute, un travail de Critique ou de Gardien sur ce point précis. Les mots de l'enseignant y sont mot pour mot ; une décision plus récente l'emporte sur une plus ancienne.

## Les critiques de l'enseignant

| N° | Date | Ce que l'enseignant a dit | La règle qu'on en a tirée | Concerne |
|---|---|---|---|---|
| C4 | 24/11 | « Pour les questions je préférais le style d'avant, plus lisible, notamment le code : une couleur et une forme par réponse, coloration syntaxique et indentation marquée. » | Le code montré à l'élève est toujours coloré, avec l'indentation marquée ; la lisibilité passe avant l'habillage. | Quizz, TD, applications |

## Les règles proposées par les Critiques

Appliquées par délégation, en attendant l'avis de l'enseignant. Sur les numéros : `socle.md`, « La numérotation des règles ».

- **R19.** Ce qui n'est pas du code n'est pas coloré comme du code. *(Critiques de première (T150), de terminale (T151), des TD type bac (T148) et des contrôles (T158), 25/11.)*
- **R23.** Sur téléphone, aucune ligne de code ne défile de côté. *(Critiques de première (T150), de terminale (T151), des TD type bac (T148) et des contrôles (T158), 25/11.)* **Remplacement ou précision :** Précisée le 1/12 et le 7/12 : la ligne passe à la suite avec la flèche ; les messages d'erreur et les blocs alignés défilent dans leur cadre.
- **N4.** « aucune colonne hors écran à 320 px » Règle : À 320 px, aucune colonne ne sort de l'écran. *(Critique des fiches (T173), 30/11 ; mots du journal.)*

## Décisions, cas limites et exceptions
- **C4** vise l'écran de question de QuizzNSI, et fonde la règle générale : le code est toujours coloré, l'indentation marquée, et la lisibilité passe avant l'habillage.
- **Le coffre** (clic du 7/12) : un dessin au trait du moteur marque les questions bonus ; ★ ne marque plus que « À retenir » ; le moteur pose la légende. Ce moteur est publié depuis le 14/12 (T340).
- **Liens des PDF des TD** (14/12, confirmée le 15/12 ; source : `coordination/decisions-2026-12-15.md` du projet) : rétablir les liens (cliquables, adresse complète). Dans le PDF d'un TD, la licence et « Code source sur GitHub » sont des liens cliquables, écrits avec leur adresse complète, toujours publique (celle de la licence, celle du dépôt sur GitHub) : jamais une adresse relative ni `localhost` (N1). Remplace : ces deux mentions imprimées sans lien. Publié le 15/12 (moteur et outils du Designer T368, 89 PDF refaits par l'Atelier T369, Gardien T373) : `charte/imprimer-td.py` pose ces liens et refuse un PDF qui garde un lien local ; `.github/gardien/liens_pdf.py` les relit. Trois PDF restent sans ces liens jusqu'à leur remise en page (`tp-pygame-attrape-objets.pdf`, `seance-revision-eleves.pdf`, `dm-conversion-binaire-liste.pdf`) ; avec « Imprimer la feuille » du navigateur, « Code source sur GitHub » se clique, mais le pied de page (licence) reste sans lien. Dans ces PDF, la licence est liée sur les mots « CC BY-SA 4.0 », sans que son adresse soit écrite en toutes lettres : l'écrire ou non est une question posée à l'enseignant le 15/12, pas encore tranchée.
- **Code large** : la ligne passe à la suite avec le repère « → », jamais avant le premier mot, jamais dans un nom ; les messages d'erreur et les blocs alignés défilent dans leur cadre (délégation, 1/12) ; « éviter au maximum » d'avoir à couper (enseignant, 7/12).
- **Carte du Calendrier** (8/12) : « on doit voir l'avatar dans le calendrier, il doit avoir un rôle ; on peut faire une carte style Slay the Spire par exemple » : clin d'œil par l'idée, jamais par la forme ; pas de classement.
- **Avatars** : le moteur 2.3 est publié (8/12) ; les objets « bouchon de Mamoudzou » et « perche à mangue extensible » sont retirés du catalogue (24/11) ; un objet au prénom d'un·e élève seulement avec son accord, rapporté par l'enseignant.
- **Personnes réelles** : pas de photo ni de portrait d'une personne réelle (réserve du chef d'orchestre, 1/12, sur l'escape game).
- **Religions et emblèmes** : `detail/ecriture.md`.
- **Fiches de révision** : 9,5 pt et 8,25 pt, exception à « 10 pt au moins » (`detail/fiches.md`).

## Décisions remplacées
| Décision remplacée | Remplacée par |
|---|---|
| Charte « Réseau la nuit », 9 runners (07/11) | Le style « Signal pirate » (20/11, 14:45) |
| Les personnages peuvent rester sur une feuille comme repères graphiques (20/11, 14:15) | Les feuilles de TD n'ont pas de personnage (20/11, vers 14:55) |
| Un chat mutant caché sur la feuille (20/11) | Le margouillat (20/11) |
| L'étoile marque aussi les bonus (2/12) | Le coffre (7/12) |
| Dans les PDF des TD, la licence et « Code source » sans lien cliquable | Liens rétablis, cliquables, à l'adresse complète (enseignant, 14/12, confirmé le 15/12) |

## Le texte d'avant la refonte

Texte gardé tel qu'il était sur `main` le 9/12/2026, pour mémoire et pour la table de correspondance. Là où il contredit le résumé ou les décisions ci-dessus, plus récentes, ce sont eux qui l'emportent.

### Ancien `CLAUDE.md`, « 4. Les règles de contenu »

- **Clins d'œil aux œuvres connues** (20/11). Par le nom et l'idée, avec un jeu de mots, jamais par la forme : montré sans son nom, un objet ne doit pas être pris pour celui d'une œuvre précise. Aucun nom d'œuvre ni de personnage dans une création ; un slogan se détourne de la même façon (« PLATA O MABAWA »). **Maillots** : couleurs et emblèmes nationaux, un numéro seul ; ni écusson de fédération, ni marque, ni nom de joueur·se réel·le.
- **Design : le style « Signal pirate »** (trait fin, trame, néons en débordement, fond blanc, aucun grand aplat sombre, rien d'essentiel par la couleur, 10 pt au moins (exception : les fiches de révision, § 5), police Atkinson Hyperlegible hébergée sur le site). Dessin original : aucun personnage, logo, illustration ou cadre de carte d'une œuvre (Android: Netrunner, mangas, jeux). Contrastes : texte courant ≥ 7:1, petit texte ≥ 4,5:1, traits utiles ≥ 3:1 ; jamais d'impression sur fond noir. Où il s'applique :
  - **les TD** (depuis le 21/11) : gabarit, moteur et outils de `charte/` ; bandeaux de quatre paysages de Mayotte qui tournent ; un margouillat vert caché ; **ni personnage ni récit** sur une feuille (un TD qui a déjà son histoire la garde) ;
  - **le site** (depuis le 21/11) et le Calendrier : palette et polices dans `assets/signal-commun.css`, seule source (`docs/ORGANISATION.md`, « Le décor ») ;
  - **les applications** (24/11) : la « piste B », c'est-à-dire le socle du site (`assets/applis.css`) et une touche légère de l'univers propre à chacune (`charte/applis.md`) ; l'écran de question de QuizzNSI garde son style d'avant (une couleur et une forme par réponse, code coloré, indentation marquée) ;
  - **pas encore** : les fiches de révision, et les contrôles, qui gardent le style LaTeX des contrôles de l'enseignant (24/11).
- **Univers** « Mamoudzou 2046 » (la Flottille, l'équipage, les lignées ; `design/univers.md`) : son histoire ne sert que dans les jeux et les avatars.

### Ancien `CLAUDE.md`, « 5. Les règles de conception »

- **Code affiché** : un filet par niveau d'indentation et une bande grise ; une coloration qui se lit aussi en noir et blanc (mots-clés en gras, fonctions soulignées sans cacher le tiret bas, chaînes en italique, commentaires gris), à 7:1 au moins sur tous les fonds ; des consoles compactes ; 80 caractères au plus par ligne en A4, 27 dans un cours-quiz.
