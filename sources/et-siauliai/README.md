# siauliai, a map for Wolfenstein: Enemy Territory

The middle of Šiauliai as a battlefield, on the city's real plan and heights, built from code: Python places the ground, the houses and everything in them, and paints the textures. The map is [etmain/siauliai.pk3](../../etmain/siauliai.pk3).

![The radio mast, the trench by the cathedral, the bus stop and the steel stair](siauliai.jpg)

The pictures come from the viewer in `src`, not from the game.

## The match

The Allies attack, the Axis defend, for 20 minutes:

1. The Allies blow up the barricade at the foot of the steps of Aušros takas with dynamite.
2. They take the flag in front of the cathedral, and start from there.
3. They blow up the radio transmitter on Resurrection Square, and win.

Behind the cathedral either team can build a command post. Two long trenches cross the cathedral square, five roofs can be walked on, and houses have up to three storeys. The Axis come back every 20 seconds, and so do the Allies. The cathedral is never a target.

## Build

Used on macOS. Put the game's own packs (`pak0.pk3` is enough) in `game/etmain`: the map uses a few of the game's models. Their shapes are compiled into the map; their pictures are not in `siauliai.pk3`, and come from the player's own game. Python needs Pillow.

```
src/build-q3map2.sh                 # once: the map compiler, into bin/
python3 src/gen.py                  # the map, its script, texts and pictures, into game/etmain
src/compile.sh                      # game/siauliai.pk3, with full light
src/check.sh                        # can a player get everywhere: roofs, trenches, starts, floors
VIEW="14,-31,60,1.9,-25,260" python3 src/see.py out/look.jpg   # a picture without the game
```

| File in `src` | What |
|---|---|
| `gen.py` | The whole map, its script and texts. Everything to tune is here |
| `city.py`, `rooms.py`, `war.py` | The city, the houses to enter, and the traces of war |
| `props.py`, `mesh.py`, `real.py`, `models/` | Our own models, and those by others |
| `paint.py` | Paints the textures |
| `look.py`, `dem.py`, `osm.json`, `dem.json` | The plan of the city and its heights |
| `import/` | How the models by others were fetched and made smaller |
| `above.py`, `see.py`, `see.c` | The map from above, and pictures without the game |

## Terms

The map is free to download, play, host and pass on, unchanged and free of charge. Changing or selling it needs Nostalgia's permission. What others made keeps its own licence:

- **Plan of the city** (`src/osm.json`): © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
- **Heights** (`src/dem.json`): [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) on AWS, by Mapzen from its sources.
- **Models** (`src/models`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We made them smaller, scaled them, darkened the glass, painted wear and burnt versions, and gave the VAZ 2199 a Lithuanian number plate.

| Here | Title | Author | Page |
|---|---|---|---|
| vaz2101 (car, also burnt) | VAZ 2101 | Javkal | https://sketchfab.com/3d-models/vaz-2101-95d34f63b5b14e2197fd41383776e031 |
| zaz (car, also burnt) | ZAZ-1105 "Dana" FreeLowPoly | sMoKi | https://sketchfab.com/3d-models/zaz-1105-dana-freelowpoly-74cc5d3c2c7c42d18dc45dafd65cf666 |
| volga (car without wheels) | Gaz 24 | Sergey Egelsky | https://sketchfab.com/3d-models/gaz-24-8492f930a3b64b52a24b7c4dff9f7b4f |
| moskvich (car) | Moskvitch (low poly) | pinokio21 | https://sketchfab.com/3d-models/moskvitch-low-poly-34d6c2c308d24d6c849b1ce604dba409 |
| vaz2199 (car, also burnt) | Vaz 2199 / Ваз 2199 | Yo.Ri | https://sketchfab.com/3d-models/vaz-2199-2199-a205332373bc4610a3d3487f731c0e13 |
| euro80 (car) | Generic 80s european car | Henry VIII | https://sketchfab.com/3d-models/generic-80s-european-car-af108d4773df4722a62420f65dd5b8fe |
| uaz (van) | Uaz 452 | Sergey Egelsky | https://sketchfab.com/3d-models/uaz-452-4f45aa2e9180437b9687b3d567069ca9 |
| raf (van, also burnt) | RAF Taxi Van low-poly | Libau Media | https://sketchfab.com/3d-models/raf-taxi-van-low-poly-fa7d006173df4c3fbe0bfd1fc514bfaa |
| paz (bus at the stop) | Paz Bus | Yo.Ri | https://sketchfab.com/3d-models/paz-bus-f895bb31d5d244f6828608f438189993 |
| wreckbus (burnt-out bus) | destroyed Bus 01 | o0ozexo0o | https://sketchfab.com/3d-models/destroyed-bus-01-fdf39ca893a64368af45f82a6b6d68a4 |
| kiosk90 (kiosk) | Simple 90's Kiosk | Vagabondare | https://sketchfab.com/3d-models/simple-90s-kiosk-a04e69a838054f7cb39a635943ab9b0d |
| kioskrust (kiosk) | Rusty Kiosk 01 | randombug | https://sketchfab.com/3d-models/rusty-kiosk-01-882bfc1b677f48eb82d6dc9f7516c299 |
| kioskgreen (kiosk) | Portuguese kiosk | ineesgoncalvees | https://sketchfab.com/3d-models/portuguese-kiosk-14e69be7554e4f74a14086ad06250c3b |
| mast (mast of the radio station) | Radio tower | Gunnar Correa | https://sketchfab.com/3d-models/radio-tower-b179114c6b104b0a86fed9c88795b6eb |
| shelter (bus stop) | Simple Bus Stop | Vagabondare | https://sketchfab.com/3d-models/simple-bus-stop-ac13a4bade94409fa688f1c4185f126d |

Everything else is our own. These photographs on Wikimedia Commons were only looked at, nothing in the map is copied from them:

| Photograph (Wikimedia Commons) | Author | Licence | Looked at for |
|---|---|---|---|
| [Šiauliai201407.JPG](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai201407.JPG) | Schlarpi | CC BY-SA 3.0 | park of the sun discs: benches, trees, paving, municipality |
| [Siauliai centras.jpg](https://commons.wikimedia.org/wiki/File:Siauliai_centras.jpg) | AdisX at Lithuanian Wikipedia | CC BY-SA 3.0 | Resurrection Square and the college's columns |
| [Cathedral of Saints Peter and Paul in Šiauliai, Lithuania in 2018 (2).jpg](https://commons.wikimedia.org/wiki/File:Cathedral_of_Saints_Peter_and_Paul_in_%C5%A0iauliai,_Lithuania_in_2018_(2).jpg) | Scotch Mist | CC BY-SA 4.0 | cathedral front, churchyard gate |
| [Siauliai Kathedrale St. Antonius 4.JPG](https://commons.wikimedia.org/wiki/File:Siauliai_Kathedrale_St._Antonius_4.JPG) | Zairon | CC BY-SA 4.0 | cathedral side and cross roof |
| [Siauliu katedra is sono 2009.jpg](https://commons.wikimedia.org/wiki/File:Siauliu_katedra_is_sono_2009.jpg) | ZwieRys at Lithuanian Wikipedia | GFDL | cathedral roof, clock tower, street lamp |
| [Šv. Petro ir Povilo katedros.jpg](https://commons.wikimedia.org/wiki/File:%C5%A0v._Petro_ir_Povilo_katedros.jpg) | Edgarass at Lithuanian Wikipedia | GFDL | churchyard, parked cars |
| [Šaulio paminklas ir bažnyčia 2009.jpg](https://commons.wikimedia.org/wiki/File:%C5%A0aulio_paminklas_ir_ba%C5%BEny%C4%8Dia_2009.jpg) | not named | GFDL | golden archer's pillar, cathedral from below |
| [Šiauliai - panoramio (2).jpg](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai_-_panoramio_(2).jpg) | Modris Putns | CC BY-SA 3.0 | golden archer |
| [Hauptstraße-Siauliai.jpg](https://commons.wikimedia.org/wiki/File:Hauptstra%C3%9Fe-Siauliai.jpg) | Mosiva | CC BY-SA 3.0 | balconies |
| [Saulės diskai - panoramio.jpg](https://commons.wikimedia.org/wiki/File:Saul%C4%97s_diskai_-_panoramio.jpg) | Aleksandrs Timofejev… | CC BY 3.0 | sun discs, dark paving |
| [Siauliusavivaldybe.jpg](https://commons.wikimedia.org/wiki/File:Siauliusavivaldybe.jpg) | Rimantas Lazdynas | CC BY-SA 3.0 | municipality's front |
| [A view from the thirteenth floor - panoramio.jpg](https://commons.wikimedia.org/wiki/File:A_view_from_the_thirteenth_floor_-_panoramio.jpg) | Laima Gūtmane (simka… | CC BY-SA 3.0 | block of flats, roofs |
| [Šiauliai Шауляй (7) - panoramio.jpg](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai_%D0%A8%D0%B0%D1%83%D0%BB%D1%8F%D0%B9_(7)_-_panoramio.jpg) | Aleksandrs Timofejev… | CC BY 3.0 | lamps, tree guards, troughs |
| [2010 05 22 126Katedra.JPG](https://commons.wikimedia.org/wiki/File:2010_05_22_126Katedra.JPG) | Rimantas Lazdynas | CC BY-SA 3.0 | trees on the slope |

The compiler is q3map2 from [netradiant-custom](https://github.com/Garux/netradiant-custom), with small changes for macOS in `src/build-q3map2.sh` and `src/shim`.
