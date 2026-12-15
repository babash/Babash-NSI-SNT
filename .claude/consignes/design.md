# Design : le résumé

Pour qui dessine, habille ou contrôle l'apparence du site, des TD, des applications et des avatars. Détail : `detail/design.md`. Références : `design/charte.md` et `design/univers.md` du projet, `docs/ORGANISATION.md` (« Le décor »), `charte/applis.md`.

## Ce que l'enseignant cherche
Une identité graphique qui parle à des ados, sans jamais gêner la lecture : « la lisibilité d'abord ». Des feuilles qui s'impriment en noir et blanc et se projettent. Un dessin original, sans emprunt.

## Le style « Signal pirate »
1. **Trait fin, trame, néons en débordement, fond blanc, aucun grand aplat sombre.** Rien d'essentiel par la couleur seule. Police Atkinson Hyperlegible, hébergée sur le site. (20/11)
2. **10 pt au moins** ; exception : les fiches de révision (9,5 pt). (1/12)
3. **Contrastes** : texte courant ≥ 7:1, petit texte ≥ 4,5:1, traits utiles ≥ 3:1 ; jamais d'impression sur fond noir. (contrôles : `.github/gardien/contrastes.py`, `contraste_zone.py`)
4. **Une seule source** pour la palette et les polices : `assets/signal-commun.css`.

## Où il s'applique
5. **Les TD** : gabarit, moteur et outils de `charte/` ; bandeaux de quatre paysages de Mayotte qui tournent ; un margouillat vert caché ; **ni personnage ni récit** sur une feuille (un TD qui a déjà son histoire la garde). (21/11)
6. **Le site et le Calendrier** : le socle commun ; aucune couleur propre à une rubrique. (21/11)
7. **Les applications** : la « piste B », le socle du site (`assets/applis.css`) et une touche légère de l'univers de chacune, qui ne change ni une couleur de texte ni le fonctionnement. (24/11)
8. **Pas encore** : les fiches de révision ; les contrôles gardent le style LaTeX de l'enseignant. (24/11)

## Le code affiché
9. **Toujours coloré, avec l'indentation marquée** : un filet par niveau d'indentation et une bande grise. La lisibilité passe avant l'habillage. (C4)
10. **La coloration se lit en noir et blanc** : mots-clés en gras, fonctions soulignées sans cacher le tiret bas, chaînes en italique, commentaires gris ; 7:1 au moins sur tous les fonds.
11. **Ce qui n'est pas du code n'est pas coloré comme du code.** (R19)
12. **Rien ne sort du cadre** : sur téléphone, aucune ligne de code ne défile de côté et aucune colonne ne sort de l'écran à 320 px ; une ligne trop large passe à la suite avec la flèche, jamais avant le premier mot ni dans un nom. (R23, N4, 1/12, 7/12)
13. Dans QuizzNSI, l'écran de question garde son style : une couleur et une forme par réponse. (C4)

## Le dessin et l'univers
14. **Dessin original** : aucun personnage, logo, illustration ou cadre de carte d'une œuvre.
15. **Un clin d'œil passe par le nom et l'idée, jamais par la forme** : montré sans son nom, un objet ne doit pas être pris pour celui d'une œuvre précise. Aucun nom d'œuvre ni de personnage. (20/11)
16. **Maillots** : couleurs et emblèmes nationaux, un numéro seul ; ni écusson de fédération, ni marque, ni nom de joueur·se réel·le. (20/11)
17. **L'univers « Mamoudzou 2046 »** ne sert que dans les jeux et les avatars. (20/11)
18. Un dessin peut être agrandi, jamais déformé. Le coffre marque les bonus ; l'étoile ne marque que « À retenir ». (N13, 7/12)

## Le moteur
19. **Les fondations d'abord** : le moteur est publié avant la ressource qui en dépend. Un changement du moteur ne casse aucun TD publié : on dit combien de PDF changent, et on les régénère en une passe. (1/12)
20. Les Ateliers n'écrivent aucun style : ce qui leur manque passe par le Designer.
21. **Dans le PDF d'un TD, la licence et « Code source sur GitHub » sont des liens cliquables**, à l'adresse complète, toujours publique. La licence est liée sur « CC BY-SA 4.0 », sans son adresse écrite : question posée à l'enseignant le 15/12. (15/12, N1 ; publié le 15/12 : `charte/imprimer-td.py`, contrôle `.github/gardien/liens_pdf.py`)

## Quand lire le détail
Pour un cas de clin d'œil, de religion ou de maillot, une mesure de contraste contestée, le catalogue des avatars, ou pour relire comme Gardien : `detail/design.md`, puis `design/charte.md` du projet.
