#!/bin/bash
# shot.sh name view [extra args]: one picture from the game, without opening its window, into shots/
cd "$(dirname "$0")"; . ../percorsi.sh; mkdir -p shots; S="$(pwd -W 2>/dev/null || pwd)/shots"; n=$1; v=$2; shift 2; cd "$OPENOMSI"
OMSI_NO_PRESENCE=1 OMSI_NO_UPDATE=1 timeout 170 ./openomsi.exe --root "$OMSI2" --map "${MP:-maps/Grundorf/global.cfg}" --bus "${BUSP:-Vehicles/Iveco_EuroClass/${BUS:-EuroClass}.bus}" --date ${DT:-2012-06-12} --time ${TM:-11:00} --view $v --size ${SZ:-1280x720} --offscreen "$S/$n.png" "$@" 2>&1 | head -c 8000000 > "$S/$n.log"; echo "$n exit ${PIPESTATUS[0]}"        # (logs capped: with RUST_LOG=debug they grow by gigabytes)
