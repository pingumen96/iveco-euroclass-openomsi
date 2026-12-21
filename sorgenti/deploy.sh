#!/bin/bash
# copies ../out into openOMSI; only files made by these generators are replaced
cd "$(dirname "$0")"; . ./percorsi.sh; D="$OPENOMSI/Vehicles/Iveco_EuroClass"; O=../out; mkdir -p "$D" "$OPENOMSI/Fonts"
rm -f "$D"/Sound/*.wav "$D"/Texture/Livree/*.{dds,cti} "$D"/Model/*.o3d "$D"/*.bus
cp -r $O/Model $O/Script $O/Sound $O/Texture $O/*.bus $O/*.org "$D/" && cp $O/Fonts/* "$OPENOMSI/Fonts/" && sed -e 's/\r$//' -e 's/$/\r/' Leggimi.txt > "$D/Leggimi.txt" && echo installato
