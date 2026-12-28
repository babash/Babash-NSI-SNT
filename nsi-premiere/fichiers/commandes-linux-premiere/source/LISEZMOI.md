# Commandes Linux, 1re NSI : sources

Par Babash - NSI Tani Malandi, CC BY-SA 4.0.

- La page HTML auto-corrective `../commandes-premiere-eleve.html` est désormais la référence (T125, style « Signal pirate ») : elle reprend le recto (le rôle de chaque commande) et le verso (les exercices) de l'ancienne fiche. Son impression vierge est `../commandes-premiere-eleve.pdf` (`charte/imprimer-td.py`).
- `../commandes-premiere-corrige.html` : l'ancien corrigé ; depuis T494, il porte les numéros de la feuille (1 à 23) et ses exemples.
- `verifier-commandes.sh` : rejoue chaque réponse attendue de la feuille par une exécution réelle de `bash` (et, depuis T494, les exemples du cours et ce qu'affirment les retours), dans un dossier jetable (`mktemp -d`, effacé à la fin) où l'arborescence de l'énoncé est recréée.
- **Une seule numérotation, de 1 à 23**, à l'écran, sur papier et dans le corrigé. Les questions 1 à 14 ont deux jumelles : un choix à l'écran (`q1`), une réponse à écrire sur papier (`q1-papier`), avec la même consigne : modifier les deux ensemble. Contrôle : `python3 -I verifier-feuille.py`.
- Les `data-reponse` des jumelles papier ne sont jamais imprimés : ils fixent seulement la largeur de la colonne « Réponse » (37 caractères au plus dans chaque tableau, pour trois colonnes de même largeur).
