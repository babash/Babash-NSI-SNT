# Commandes Linux, 1re NSI : sources

Par Babash - NSI Tani Malandi, CC BY-SA 4.0.

- La page HTML auto-corrective `../commandes-premiere-eleve.html` est désormais la référence (T125, style « Signal pirate ») : elle reprend le recto (le rôle de chaque commande) et le verso (les exercices) de l'ancienne fiche. Son impression vierge est `../commandes-premiere-eleve.pdf` (`charte/imprimer-td.py`).
- `../commandes-premiere-corrige.html` : l'ancien corrigé ; depuis T494, il porte les numéros de la feuille (1 à 23) et ses exemples.
- `verifier-commandes.sh` : rejoue chaque réponse attendue de la feuille par une exécution réelle de `bash` (et, depuis T494, les exemples du cours et ce qu'affirment les retours), dans un dossier jetable (`mktemp -d`, effacé à la fin) où l'arborescence de l'énoncé est recréée.
- **Une seule numérotation, de 1 à 23**, à l'écran, sur papier et dans le corrigé. Sur papier, les questions 1 à 14 sont trois tableaux « N° | Commande | Action | Exemple » (T496) : numéros écrits à la main, espaces insécables dans chaque commande pour qu'elle ne se coupe jamais ; `data-premiere-question-papier="15"` sur `<main>` fait suivre les autres. Changer une commande ou un exemple : la question d'écran et la ligne du tableau ensemble. Contrôle : `python3 -I verifier-feuille.py`.
- Depuis le moteur T510 (28/12/2026), le mode « commande » refuse, comme Linux, un nom de fichier suivi de `/` (`L.txt/`) et un mot collé à une chaîne entre guillemets (`grep "password"L.txt`).
