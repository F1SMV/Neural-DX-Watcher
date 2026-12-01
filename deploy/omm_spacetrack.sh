#!/bin/sh
# Télécharge les OMM (Space-Track) des satellites du registre et de la configuration
# active, dans data/omm_local.json. Planifié par cron (voir deploy/README-omm-spacetrack.md).
set -eu

DIR="$HOME/Neural-DX-Watcher"
ENV="$HOME/.config/neural-dx/spacetrack.env"
USER_ST=$(sed -n 's/^SPACETRACK_USER=//p' "$ENV")
PASS_ST=$(sed -n 's/^SPACETRACK_PASS=//p' "$ENV")
JAR=$(mktemp)
TMP="$DIR/data/omm_local.json.tmp"
trap 'rm -f "$JAR" "$TMP"' EXIT

# NORAD à demander : satellites actifs de la configuration + tous ceux du registre.
# Le registre seul ne suffit pas : sans ces numéros, la synchro rétrograde en « statut_inconnu ».
NORADS=$(python3 -I -c '
import json, sys
ids = set()
cfg = json.load(open(sys.argv[1]))
ids |= {int(s["norad"]) for s in cfg if s.get("active") and s.get("norad")}
reg = json.load(open(sys.argv[2]))
reg = reg["satellites"] if isinstance(reg, dict) else reg
ids |= {int(s["norad"]) for s in reg if s.get("norad")}
print(",".join(str(i) for i in sorted(ids)))
' "$DIR/data/satellites_config.json" "$DIR/data/ham_satellites.json")

if [ -z "$NORADS" ]; then
    echo "$(date -u +%FT%TZ) Aucun NORAD à demander : arrêt" >&2
    exit 1
fi

curl -fsS -c "$JAR" -o /dev/null --max-time 60 \
    --data-urlencode "identity=$USER_ST" --data-urlencode "password=$PASS_ST" \
    https://www.space-track.org/ajaxauth/login
curl -fsS -b "$JAR" --max-time 120 -o "$TMP" \
    "https://www.space-track.org/basicspacedata/query/class/gp/NORAD_CAT_ID/$NORADS/format/json"
curl -fsS -b "$JAR" -o /dev/null https://www.space-track.org/ajaxauth/logout || true

# Validation : liste JSON non vide avec NORAD_CAT_ID
N=$(python3 -I -c '
import json, sys
data = json.load(open(sys.argv[1]))
if not isinstance(data, list) or not data:
    raise SystemExit("réponse Space-Track vide ou invalide")
print(sum(1 for i in data if "NORAD_CAT_ID" in i))
' "$TMP")

mv "$TMP" "$DIR/data/omm_local.json"
echo "$(date -u +%FT%TZ) Space-Track OK: $N objets (demandés : $(echo "$NORADS" | tr ',' '\n' | wc -l))"
