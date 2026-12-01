# TP « Arbre phylogénétique » : sources et outils

TP de terminale NSI, chapitre « arbres » (Atelier T170, décembre 2026). Une page en ligne auto-corrective, faite en salle sur machine. Ce TP n'a **pas de feuille papier** : c'est une exception à la règle 19, décidée par l'enseignant le 01/12/2026. La page reste imprimable sans aucune réponse.

## Les fichiers
| Fichier | Rôle |
|---|---|
| `../index.html` | la page du TP (moteur des TD : `assets/td-en-ligne.js`) |
| `dessiner.py` | dessine les arbres en SVG original et les range dans la page, entre `<!--arbre:nom-->` et `<!--/arbre-->` |
| `descentes.py` | construit les réponses acceptées de la question 12 (la descente) à partir de la table caractère ↔ groupe : chaque nœud nommé par son caractère ou son groupe, « la racine » pour le premier ; 256 écritures |
| `reponses.py` | recalcule toutes les réponses par exécution ; `--verifier` les compare à la page |
| `../arbre-phylogenetique-corrige.pdf` | le corrigé compact (`charte/imprimer-td.py --corrige`) |

Commandes, à la racine du dépôt :
```
python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/dessiner.py
python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/descentes.py
python3 -I nsi-terminale/fichiers/tp-arbre-phylogenetique/source/reponses.py --verifier
python3 -I charte/verifier-td.py nsi-terminale/fichiers/tp-arbre-phylogenetique/index.html
```

## L'arbre et ses sources
Neuf espèces. Chaque ancêtre commun porte deux noms : en Python, le nom de son groupe ; sur le dessin, un caractère partagé par les espèces placées sous lui, et par elles seules parmi les neuf, sauf perte, dite sur la page. Le caractère est hérité : il est souvent plus ancien que l'ancêtre commun de nos espèces (« qu'il avait déjà », sur la page).

| Groupe (en Python) | Caractère (sur le dessin) | Espèces | Source |
|---|---|---|---|
| Vertébrés | vertèbres | les neuf ; le requin a un squelette en cartilage, vertèbres comprises (dit sur la page) | Lecointre et Camus 2007 |
| Ostéichthyens | os | toutes, sauf le requin (squelette cartilagineux) | Lecointre et Camus 2007 ; Lecointre et coll. 2010 |
| Tétrapodes | 4 membres | grenouille et amniotes ; la baleine a perdu ses pattes arrière (dit sur la page) | Lecointre et Camus 2007 ; Thewissen et coll. 2009 |
| Amniotes | amnios | margouillat, poule, humain, maki, zébu, baleine | Lecointre et Camus 2007 |
| Sauropsidés | écailles soudées (cornées ; chez la poule, sur les pattes) | margouillat, poule | Lecointre et Camus 2007 ; livret enseignant du zoo de Montpellier |
| Mammifères | mamelles | humain, maki, zébu, baleine | Lecointre et Camus 2007 |
| Primates | ongles plats | humain, maki ; le maki a une griffe de toilette au deuxième orteil de chaque pied (dit sur la page) | Ohlendorf et Heymann 2020 ; le maki est *Eulemur fulvus*, un primate : CSPN de Mayotte 2020 |
| Cétartiodactyles | double poulie (un os de la cheville en forme de double poulie) | zébu, baleine ; la baleine l'a perdue avec ses pattes arrière, ses ancêtres fossiles l'ont (dit sur la page) | Thewissen et coll. 2009 |

Les références :
- G. Lecointre et G. Camus, « La classification du vivant, mode d'emploi », Planet-Vie (ENS), 18/06/2007 : https://planet-vie.ens.fr/node/1366/download/pdf
- G. Lecointre, C. Gallut, B. Chanet et A. Dettaï, *Pour la Science* n° 390, avril 2010, p. 56-63 : https://glecointre.mnhn.fr/docs/diffusion/PLSrififi.pdf
- D. Casane et P. Laurenti, « Penser la biologie dans un cadre phylogénétique », *médecine/sciences* 28-12, 2012, p. 1121-1127 : https://www.medecinesciences.org/en/articles/medsci/pdf/2012/12/medsci20122812p1121.pdf (lecture : les nœuds sont des ancêtres déduits, aucune espèce actuelle n'est basale, tourner un nœud ne change rien)
- J. G. M. Thewissen et coll., « From Land to Water », *Evolution: Education and Outreach* 2, 2009, p. 272-288 : https://link.springer.com/article/10.1007/s12052-009-0135-2
- C. Ohlendorf et E. W. Heymann, « Do saki monkeys possess a grooming claw? », *Primate Biology* 7, 2020, p. 19-23 : https://pmc.ncbi.nlm.nih.gov/articles/PMC7513581/
- Conseil scientifique du patrimoine naturel de Mayotte, avis n° 2020-07 (le lémur brun, *Eulemur fulvus*) : https://www.mayotte.gouv.fr/index.php/contenu/telechargement/20539/158027/file/2020-07_DEP-lemuriens.pdf ; « maki » = *Eulemur fulvus* : Mayotte Hebdo, 31/01/2022
- La tortue (« Pour aller plus loin ») : sa place a été longtemps discutée ; Y. Chiari et coll., *BMC Biology* 10:65, 2012 : https://pmc.ncbi.nlm.nih.gov/articles/PMC3473239/
- La polytomie : Understanding Evolution (University of California Museum of Paleontology), « Phylogenetic pitchforks » : https://evolution.berkeley.edu/phylogenetic-systematics/reading-trees-a-quick-review/phylogenetic-pitchforks
- Lire un arbre pour une même espèce : T. R. Gregory, « Understanding Evolutionary Trees », *Evolution: Education and Outreach* 1, 2008 : https://link.springer.com/doi/10.1007/s12052-008-0035-x
- Les écailles des Sauropsidés : livret enseignant « Classer le vivant », zoo de Montpellier : https://zoo.montpellier.fr/sites/default/files/livret_enseignant_classer_le_vivant.pdf

**Écartés** (voir la note de cadrage) : la tortue dans le tronc, la roussette, le dugong, le chat, le chien.

**Simplifications dites sur la page** (vérifiées une à une) :
- un nœud porte le nom du groupe que forment ses espèces dans ce petit arbre : l'ancêtre commun de nos quatre mammifères n'est pas le premier mammifère (légende de l'arbre) ;
- le caractère est hérité d'un ancêtre qui l'avait déjà (« À retenir ») ;
- un caractère peut se perdre (la baleine, sous la légende) ;
- la proximité se lit pour une même espèce (« À retenir », d'après T. R. Gregory, « Understanding Evolutionary Trees », *Evolution: Education and Outreach*, 2008) ;
- la hauteur d'une feuille ne dit ni son âge ni un progrès (correction de la question 10) ;
- les caractères sont des indices, les arbres actuels viennent surtout de l'ADN, et l'arbre ne porte aucune date (sous la légende).

Dessins originaux (aucune illustration reprise), des noms dans des étiquettes, sans animal dessiné.

Babash - NSI Tani Malandi · CC BY-SA 4.0 (texte et dessins), MIT (scripts) · conçu avec l'aide de l'IA.
