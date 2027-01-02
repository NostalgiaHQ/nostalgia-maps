# Sources of Nostalgia's own maps

`de_nostalgia`, `de_siauliai` and `aim_siauliai` are built from code: Python places the walls, draws the textures and the sky, and compiles the map. A release of the pack does not contain this folder.

| Map | The place |
|---|---|
| `de_nostalgia` | An old town in the evening sun. A is a market place with an arcade and a clock tower, B a railway shed with an open roof. The middle has double doors, and the way to B leads through an internet cafe. |
| `de_siauliai` | The middle of Šiauliai on its real plan: Vilniaus boulevard, Varpo, Tilžės and Vasario 16-osios streets, Aušros avenue, Prisikėlimo square and the park. A is the yard of the cathedral, B the clock with the rooster. |
| `aim_siauliai` | A stretch of the boulevard at dusk, with the fountain of the pelicans. Guns lie on the ground, the cover is the same for both teams. |

![de_nostalgia](pictures/de_nostalgia.jpg)
![de_siauliai](pictures/de_siauliai.jpg)
![aim_siauliai](pictures/aim_siauliai.jpg)

The pictures come from the viewer in `tools`, not from the game.

## Build

Run these in the top folder. They were used on macOS; the signs in the maps are drawn with its fonts.

```
sources/tools/build-compilers.sh                       # once: the map compilers (needs git, cmake and ninja) and the viewer
uv venv .cache/venv && uv pip install --python .cache/venv/bin/python numpy pillow scipy
.cache/venv/bin/python sources/build.py                # all three maps in full quality, into cstrike/
.cache/venv/bin/python sources/build.py de_siauliai --fast --view   # a quick look: pictures in .cache/view
```

`--fast` overwrites the map in `cstrike/` with a rough one, so build in full quality before a commit. `--tex` draws the textures again.

Every build also checks the map. It walks the real collision from all spawns, prints how long each team needs to each bomb site and how soon the teams can see each other, and looks for walls with no texture, which the game would show as holes. When the shape of a map changes, its bot graph has to be made again.

| File | What |
|---|---|
| `src/*.py` | The maps. `siauliai_parts.py` has the cathedral, the clock and the fountain |
| `tools/mapkit.py` | Brushes, houses, arches, stairs, trees, cars |
| `tools/textures.py`, `tools/skies.py`, `tools/texlib.py` | Textures and skies |
| `tools/bsptool.c` | Pictures of a compiled map, the times of the ways, the first sight of the enemy, and walls left without a texture |

## How long the ways are

Seconds from the nearest spawn to the edge of a bomb site, running with a knife. The official maps were measured with the same tool.

| Map | Ts to A, B | CTs to A, B |
|---|---|---|
| de_dust2 | 17.2, 15.3 | 5.5, 7.1 |
| de_inferno | 16.7, 16.7 | 6.8, 7.8 |
| de_train | 12.0, 14.6 | 4.4, 3.9 |
| `de_nostalgia` | 13.7, 13.8 | 4.2, 4.3 |
| `de_siauliai` | 16.0, 15.0 | 7.9, 5.4 |

## Where it comes from

- The plan of Šiauliai: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL. It is about a third of its real size, turned so that the boulevard runs from west to east.
- Textures, skies and shapes are our own. Photos on Wikimedia Commons were only looked at, nothing in the maps is copied from them:
  - [Calle Vilnius, Siauliai, Lituania, 2012-08-09, DD 01](https://commons.wikimedia.org/wiki/File:Calle_Vilnius,_Siauliai,_Lituania,_2012-08-09,_DD_01.JPG), Diego Delso, CC BY-SA 3.0
  - [Calle Vilnius, Siauliai, Lituania, 2012-08-09, DD 02](https://commons.wikimedia.org/wiki/File:Calle_Vilnius,_Siauliai,_Lituania,_2012-08-09,_DD_02.JPG), Diego Delso, CC BY-SA 3.0
  - [Calle Vilnius, Siauliai, Lituania, 2012-08-09, DD 03](https://commons.wikimedia.org/wiki/File:Calle_Vilnius,_Siauliai,_Lituania,_2012-08-09,_DD_03.JPG), Diego Delso, CC BY-SA 3.0
  - [215 Vilniaus St, Šiauliai](https://commons.wikimedia.org/wiki/File:215_Vilniaus_St,_%C5%A0iauliai.jpg), Dor Shabashewitz, CC BY-SA 4.0
  - [Hauptstraße-Siauliai](https://commons.wikimedia.org/wiki/File:Hauptstra%C3%9Fe-Siauliai.jpg), Mosiva, CC BY-SA 3.0
  - [Vilniaus Vasario 16-osios intersection, Šiauliai](https://commons.wikimedia.org/wiki/File:Vilniaus_Vasario_16-osios_intersection,_%C5%A0iauliai.jpg), Dor Shabashewitz, CC BY-SA 4.0
  - [2010 07 26ŠiauliaiGaidys](https://commons.wikimedia.org/wiki/File:2010_07_26%C5%A0iauliaiGaidys.JPG), Lazdynas at Lithuanian Wikipedia, Public domain
  - [Siauliai Cockerel Love Clock (2013)](https://commons.wikimedia.org/wiki/File:Siauliai_Cockerel_Love_Clock_(2013).jpg), Guillaume Speurt, CC BY-SA 2.0
  - [Vilniuská ulice](https://commons.wikimedia.org/wiki/File:Vilniusk%C3%A1_ulice.jpg), Dezidor, CC BY 2.5
  - [Vilniuská ulice v Šiauliai, hodiny](https://commons.wikimedia.org/wiki/File:Vilniusk%C3%A1_ulice_v_%C5%A0iauliai,_hodiny.jpg), Dezidor, CC BY 2.5
  - [Ulice v Šiauliai](https://commons.wikimedia.org/wiki/File:Ulice_v_%C5%A0iauliai.jpg), Dezidor, CC BY 2.5
  - [Siauliainakti7](https://commons.wikimedia.org/wiki/File:Siauliainakti7.jpg), Original uploader was Lazdynas at lt.wikipedia, CC BY-SA 3.0
  - [Šiauliai Шауляй (6) - panoramio](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai_%D0%A8%D0%B0%D1%83%D0%BB%D1%8F%D0%B9_(6)_-_panoramio.jpg), Aleksandrs Timofejev…, CC BY 3.0
  - [Šiauliai Шауляй (7) - panoramio](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai_%D0%A8%D0%B0%D1%83%D0%BB%D1%8F%D0%B9_(7)_-_panoramio.jpg), Aleksandrs Timofejev…, CC BY 3.0
  - [Šiauliai - panoramio (5)](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai_-_panoramio_(5).jpg), Modris Putns, CC BY-SA 3.0
  - [Trylikaukštis](https://commons.wikimedia.org/wiki/File:Trylikauk%C5%A1tis.jpg), Edgarass at Lithuanian Wikipedia, GFDL
  - [A view from the thirteenth floor - panoramio](https://commons.wikimedia.org/wiki/File:A_view_from_the_thirteenth_floor_-_panoramio.jpg), Laima Gūtmane (simka…, CC BY-SA 3.0
  - [Šiauliai, Lithuania - panoramio](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai,_Lithuania_-_panoramio.jpg), Oleg Krivolapov, CC BY-SA 3.0
  - [Catedral de Siauliai, Lituania, 2012-08-09, DD 01](https://commons.wikimedia.org/wiki/File:Catedral_de_Siauliai,_Lituania,_2012-08-09,_DD_01.JPG), Diego Delso, CC BY-SA 3.0
  - [Cathedral of Saints Peter and Paul in Šiauliai, Lithuania in 2018](https://commons.wikimedia.org/wiki/File:Cathedral_of_Saints_Peter_and_Paul_in_%C5%A0iauliai,_Lithuania_in_2018.jpg), Scotch Mist, CC BY-SA 4.0
  - [Siauliu katedra is sono 2009](https://commons.wikimedia.org/wiki/File:Siauliu_katedra_is_sono_2009.jpg), ZwieRys at Lithuanian Wikipedia, GFDL
  - [Šiaulių kolegija ir Katedra](https://commons.wikimedia.org/wiki/File:%C5%A0iauli%C5%B3_kolegija_ir_Katedra.jpg), Original uploader was Edgarass at lt.wikipedia, GFDL
  - [Siauliai Kathedrale St. Antonius 2](https://commons.wikimedia.org/wiki/File:Siauliai_Kathedrale_St._Antonius_2.JPG), Zairon, CC BY-SA 4.0
  - [2010 07 26ŠiauliaiTeismas](https://commons.wikimedia.org/wiki/File:2010_07_26%C5%A0iauliaiTeismas.JPG), Rimantas Lazdynas, CC BY-SA 3.0
  - [2010 07 30Šiauliųpaštas04](https://commons.wikimedia.org/wiki/File:2010_07_30%C5%A0iauli%C5%B3pa%C5%A1tas04.JPG), Rimantas Lazdynas, CC BY-SA 3.0
  - [Kaštonų alėja in Šiauliai](https://commons.wikimedia.org/wiki/File:Ka%C5%A1ton%C5%B3_al%C4%97ja_in_%C5%A0iauliai.jpg), Dor Shabashewitz, CC BY-SA 4.0
- Compilers: [SDHLT](https://github.com/seedee/SDHLT) by seedee and others, with a small patch for macOS in `tools/macos-shim`.
