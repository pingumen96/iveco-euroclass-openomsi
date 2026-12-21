#!/bin/bash
# builds the bus into ../out: model first (it writes info.json), the rest side by side
cd "$(dirname "$0")"; [ -f percorsi.sh ] || { echo "manca percorsi.sh: copia percorsi.esempio.sh e correggi le cartelle"; exit 1; }
. ./percorsi.sh; export PYTHONIOENCODING=utf-8; mkdir -p ../out/Model ../out/Script ../out/Sound ../out/Texture ../out/Fonts
python model.py ../out/Model > /dev/null || exit 1
pids=(); python liv.py ../out > liv.log 2>&1 & pids+=($!); python tex.py ../out ../out/Fonts > tex.log 2>&1 & pids+=($!); python tex_i.py ../out ../out/Fonts > texi.log 2>&1 & pids+=($!); (python scr.py ../out && python cfg.py ../out) > scr.log 2>&1 & pids+=($!); python snd.py ../out > snd.log 2>&1 & pids+=($!)
for p in ${pids[@]}; do wait $p || { echo FALLITO; tail -n 5 liv.log tex.log texi.log scr.log snd.log; exit 1; }; done; echo costruito
for t in $(grep -hoiE "^ec_[a-z0-9_]+\.(dds|bmp)" ../out/Model/ec_model.cfg | sort -u); do [ -f ../out/Texture/$t ] || echo "manca $t"; done
