#!/usr/bin/env bash
# Après une publication : attend la fin des workflows GitHub Actions du commit
# (déploiement GitHub Pages et « Vérifier le site »), puis affiche leurs jobs et les lignes
# utiles des journaux (erreurs et bilan des données de la bibliothèque, liens en échec et
# seconde passe, mise en ligne du commit, chiffres du site en ligne : depuis T216, les cartes
# de chaque rubrique et le nombre écrit dans son en-tête et sur sa carte de l'accueil).
# Usage : bash .github/gardien/attendre_actions.sh SHA [DELAI_MAX_SECONDES=900] [PAS=45]
# Attention : l'API veut le SHA complet ; un SHA court est complété par git si possible.
# Depuis T12, le job « Site en ligne » attend le déploiement de ce commit précis
# (scripts/attendre_deploiement.py) : plus besoin de le relancer après le déploiement (I1).
# Pour un commit publié avant T12, la relance reste : gh api -X POST
# repos/babash/Babash-NSI-SNT/actions/jobs/ID/rerun.
set -u
case "${1:-}" in
  -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
  "") sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
sha="$1"; max="${2:-900}"; pas="${3:-45}"
if [ "${#sha}" -lt 40 ]; then sha=$(git rev-parse "$sha" 2>/dev/null || echo "$sha"); fi
depot="repos/babash/Babash-NSI-SNT"
debut=$(date +%s)
while :; do
  lignes=$(gh api "$depot/actions/runs?head_sha=$sha&per_page=20" \
    --jq '.workflow_runs[] | [.id, .name, .run_attempt, .status, (.conclusion // "-"), .updated_at] | @tsv' 2>&1)
  ecoule=$(( $(date +%s) - debut ))
  echo "== $(date -u +%H:%M:%S) (+${ecoule}s)"
  echo "$lignes"
  if [ -n "$lignes" ] && ! echo "$lignes" | grep -qE $'\t(queued|in_progress|waiting|pending|requested)\t'; then
    break
  fi
  if [ "$ecoule" -ge "$max" ]; then echo "DÉLAI DÉPASSÉ"; exit 2; fi
  sleep "$pas"
done
echo "TERMINÉ"
for run in $(echo "$lignes" | cut -f1); do
  gh api "$depot/actions/runs/$run/jobs" --jq '.jobs[] | "\(.id)\t\(.name)\t\(.conclusion)\t\(.started_at) -> \(.completed_at)"' |
  while IFS=$'\t' read -r job nom conclusion quand; do
    echo "-- job $job « $nom » : $conclusion ($quand)"
    case "$nom" in
      "Données de la bibliothèque"|"Liens des ressources"|"Liens en échec, seconde passe"|"Site en ligne")
        gh api "$depot/actions/jobs/$job/logs" 2>/dev/null | sed -E 's/^[0-9TZ:.-]+ //' |
          grep -E '^ERREUR|^Bilan :|Les données|^\| .*(Total|Successful|Errors|Excluded|Timeouts)|\[ERROR\]|Tous les liens répondent|lien\(s\) en échec|Liens vérifiés|En échec à la première|Revenus|En panne aux deux passes|Morts|Lien mort|Liens ajoutés ou modifiés|Comparaison avec main|Fichier absent de la branche|commit attendu|déploiement (n.a pas|en cours|dans un état)|a échoué|n.est pas sur|le commit est en ligne|remplacé|fichier\(s\) servi|identique|différent|La version en ligne|ressources affichées|cartes / |écrit dans l.en-tête|écrit sur la carte|^accueil|^Total|Pages déposées|correctement|^ - |::error|##\[(error|warning|notice)\]' |
          grep -v -e 'echo ' -e '\[36;1m' ;;
    esac
  done
done
if echo "$lignes" | grep -q $'\tfailure\t'; then exit 1; fi
exit 0
