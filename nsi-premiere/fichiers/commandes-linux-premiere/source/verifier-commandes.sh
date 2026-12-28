#!/bin/bash
# Vérifie, par exécution réelle, les réponses attendues de la feuille « Commandes Linux » (1re NSI).
# Tout se passe dans un dossier jetable (mktemp), effacé à la fin : la racine « / » de l'énoncé
# y est simulée par $R. Usage : bash verifier-commandes.sh
set -u
R=$(mktemp -d)
trap 'rm -rf "$R"' EXIT
ok=0; ko=0
verifie() { # libellé, obtenu, attendu
  if [ "$2" = "$3" ]; then echo "juste : $1 -> $2"; ok=$((ok+1)); else echo "FAUX  : $1 -> obtenu « $2 », attendu « $3 »"; ko=$((ko+1)); fi
}
arbo() {
  rm -rf "$R"/*; mkdir -p "$R/bin" "$R/home/prof/examens" "$R/home/eleve/devoirs/nsi" "$R/home/eleve/projets"
  echo "Inaya;15" > "$R/home/prof/notes.csv"
}

# Les numéros sont ceux de la feuille, à l'écran, sur papier et dans le corrigé (1 à 23).
export LC_ALL=C

# Exemples des tableaux et du cours (questions 1 à 14)
arbo; printf 'Ibrahim;12\n' >> "$R/home/prof/notes.csv"
cd "$R/home/eleve/projets"; verifie "exemple 1 pwd" "${PWD#$R}" "/home/eleve/projets"
cd "$R/home"; cd eleve/projets; verifie "cours : eleve/projets depuis /home" "${PWD#$R}" "/home/eleve/projets"
cd "$R/home/eleve"; cd ../prof; verifie "cours : ../prof depuis /home/eleve" "${PWD#$R}" "/home/prof"
verifie "exemple 7 grep \"Inaya\" notes.csv" "$(grep "Inaya" notes.csv)" "Inaya;15"

# Ce qu'affirment les retours des questions 3, 6, 8, 11 et 12
cd "$R/home/eleve"
verifie "retour 3 : cd ne crée rien" "$(cd absent 2>&1 | sed 's/.*: //')" "No such file or directory"
verifie "retour 6 : cat d'un fichier absent" "$(cat absent.csv 2>&1)" "cat: absent.csv: No such file or directory"
verifie "retour 6 : cat ne crée rien" "$(ls absent.csv 2>/dev/null)" ""
echo a > un.txt; cp un.txt deux.txt; verifie "retour 11 : cp ne fait rien disparaître" "$(ls *.txt | tr '\n' ' ')" "deux.txt un.txt "
mv deux.txt trois.txt; verifie "retours 11 et 12 : mv, toujours un seul fichier" "$(ls deux.txt trois.txt 2>/dev/null)" "trois.txt"

# 15 : chemin absolu de nsi
arbo; cd "$R/home/eleve/devoirs/nsi"
verifie "15 pwd" "${PWD#$R}" "/home/eleve/devoirs/nsi"

# 16 : copie en chemins relatifs, depuis nsi
for dest in "../../projets/" "../../projets" "../../projets/notes.csv"; do
  arbo; cd "$R/home/eleve/devoirs/nsi"
  cp ../../../prof/notes.csv $dest
  verifie "16 cp ../../../prof/notes.csv $dest" "$(ls "$R/home/eleve/projets")" "notes.csv"
done

# 17 : se placer dans examens (relatif ou absolu), puis touch exam1.txt
for chemin in "../../../prof/examens" "../../../prof/examens/" "$R/home/prof/examens" "$R/home/eleve/../prof/examens"; do
  arbo; cd "$R/home/eleve/devoirs/nsi"
  cd "$chemin" && touch exam1.txt
  verifie "17 cd ${chemin#$R} ; touch exam1.txt" "$(ls "$R/home/prof/examens")" "exam1.txt"
done

# 18 : ls ../.. depuis nsi
arbo; cd "$R/home/eleve/devoirs/nsi"
verifie "18 ls ../.." "$(ls ../.. | tr '\n' ' ' | sed 's/ $//')" "devoirs projets"

# 19 et 20 : réorganisation depuis /home/eleve
arbo; cd "$R/home/eleve"
mkdir archives; cd devoirs; mv nsi ../archives/
verifie "19 ls ../archives" "$(ls ../archives)" "nsi"
verifie "20 contenu de /home/eleve" "$(ls "$R/home/eleve" | tr '\n' ' ' | sed 's/ $//')" "archives devoirs projets"
verifie "20 contenu de devoirs (vide)" "$(ls "$R/home/eleve/devoirs" | wc -l)" "0"
verifie "20 contenu de archives" "$(ls "$R/home/eleve/archives")" "nsi"

# 21 : grep depuis projets (L.txt y est créé pour l'essai)
arbo; cd "$R/home/eleve/projets"
printf 'login: eleve\npassword: ********\nfin\n' > L.txt
verifie "21 grep password L.txt" "$(grep password L.txt)" "password: ********"
verifie "21 grep \"password\" L.txt" "$(grep "password" L.txt)" "password: ********"

# 23 : chown : changer de propriétaire demande les droits de root. Sans root, la commande échoue ;
# l'utilisateur « directeur » n'existe pas ici : on vérifie la syntaxe avec l'utilisateur « nobody ».
arbo; cd "$R/home/prof"
if [ "$(id -u)" = "0" ]; then
  chown nobody notes.csv
  verifie "23 (root) chown nobody notes.csv" "$(stat -c %U notes.csv)" "nobody"
else
  chown nobody notes.csv 2>/dev/null && r=reussi || r=refuse
  verifie "23 (sans root) chown refusé" "$r" "refuse"
fi
verifie "23 utilisateur directeur absent (essai)" "$(id directeur >/dev/null 2>&1 && echo present || echo absent)" "absent"
chown directeur notes.csv 2>&1 | sed 's/^/      message réel : /'

echo "Bilan : $ok juste(s), $ko faux"
[ $ko -eq 0 ]
