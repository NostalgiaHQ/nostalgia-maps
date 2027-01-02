#!/bin/bash
# Compiles game/etmain/maps/siauliai.map and packs siauliai.pk3.   FAST=1: no vis and plain light, to look at it. NOLIGHT=1 as well: for bot matches, which need no light (2 s).
# WHERE=build/full TAG=-full: in another folder (a copy of game/), so that a test can go on using game/ meanwhile.
set -e
cd "$(dirname "$0")/.."; G=$PWD/${WHERE:-game}; Q="nice bin/q3map2 -threads 4 -game et -fs_basepath $G -fs_homepath $G"; M=$G/etmain/maps/siauliai; mkdir -p out
$Q -meta -samplesize 32 $M.map > out/bsp$TAG.log 2>&1 || { tail -15 out/bsp$TAG.log; exit 1; }
grep -iE "leaked|warning|error|entity .* has no" out/bsp$TAG.log | sort | uniq -c | sort -rn | head -12 || true
[ -z "$EARLY" ] || /bin/cp -f $M.bsp $EARLY   # the blocks are final here: checks can begin while vis and light go on
$Q -vis $M.map > out/vis$TAG.log 2>&1 || { tail -15 out/vis$TAG.log; exit 1; }
L="-samples 2"; [ -n "$FAST" ] && L="-faster"
SH=$G/etmain/scripts/siauliai.shader   # FAST: one sun sample and a coarser sky, put back right after
if [ -n "$FAST$NOLIGHT" ] && [ -z "$NOLIGHT" ]; then /bin/cp -f $SH $SH.full; trap '/bin/mv -f $SH.full $SH' EXIT; sed -i '' -e 's/125 215 36 2 8/125 215 36 0 1/' -e 's/q3map_skylight 150 3/q3map_skylight 150 2/' $SH; fi
[ -n "$NOLIGHT" ] || $Q -light -fast $L -bounce 0 $M.map > out/light$TAG.log 2>&1 || { tail -15 out/light$TAG.log; exit 1; }
[ -n "$NOLIGHT" ] || grep -iE "warning|error|couldn't" out/light$TAG.log | sort | uniq -c | sort -rn | head -8 || true
if [ -f $SH.full ]; then /bin/mv -f $SH.full $SH; trap - EXIT; fi
cd $G/etmain; /bin/rm -f ../siauliai.pk3; zip -q -r ../siauliai.pk3 siauliai-credits.txt maps/siauliai.bsp maps/siauliai.script maps/siauliai.objdata maps/siauliai_tracemap.tga scripts/siauliai.arena scripts/siauliai.shader levelshots textures/siauliai $(ls -d maps/siauliai 2>/dev/null)
ls -la ../siauliai.pk3 maps/siauliai.bsp
