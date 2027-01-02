#!/bin/bash
# Writes the map, compiles only its blocks and checks where a player can walk: roofs and trenches, starts, floors. About a minute.
set -e
cd "$(dirname "$0")/.."; mkdir -p out; python3 src/gen.py > out/gen.log
bin/q3map2 -threads 4 -game et -fs_basepath $PWD/game -fs_homepath $PWD/game -meta -samplesize 32 $PWD/game/etmain/maps/siauliai.map > out/bsp.log 2>&1 || { tail out/bsp.log; exit 1; }
for c in climb starts floors; do python3 src/$c.py $PWD/game/etmain/maps/siauliai.bsp > out/$c.txt 2>&1 & done; wait
cat out/climb.txt out/starts.txt out/floors.txt
