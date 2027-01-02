# Nostalgia map pack

Maps for Counter-Strike 1.6 that [Nostalgia](https://nostalgia-games-server.download) servers offer beside the maps the game comes
with: community maps, with the files each needs and a [YaPB](https://github.com/yapb/yapb) bot graph for each, and
Nostalgia's own maps. Nostalgia's
desktop apps and its Docker image ship a release of this pack: a server finds the maps in its map lists, its rotation
and the in-game admin menu. Zombie Plague's `zm_` maps show only on Zombie servers, GunGame's `gg_` maps only on
GunGame servers, and the `td_` maps only on Tower Defence servers, which play no others. Some maps every server offers also suit a mode, so its servers list them first, after its own maps:
`de_pripyat` on Zombie servers, `de_dust2_xmas` and `cs_deathmatch` on GunGame servers.

## Layout

| Path | What |
|---|---|
| `cstrike/` | The maps and their files (WADs, models, sounds, skies, overviews), laid out as in the game folder |
| `graphs/` | YaPB's graph of each map that has one, as `<map>.graph` |
| `etmain/` | Maps for Wolfenstein: Enemy Territory, each one `.pk3`. They have releases of their own |
| `sources/` | The code Nostalgia's own classic maps and its Enemy Territory map are built from. Releases leave it out |
| `maps.json` | Each map's game mode, makers, source, bot graph author and files |

A map's file that the game already has is left out of the pack, so servers and players use the game's own. The
WADs only `csgo_mirage` uses hold just the textures it draws, and files no map loads are left out.

## Maps

### Classic, CSDM and War3FT

| Map | Made by | Source | Bot graph by |
|---|---|---|---|
| `aim_map` | Filip "tntman" Orrby, Johan "w00d" Bjarnle | [GameBanana](https://gamebanana.com/mods/82314) | `[POD]Tassadarmaster` |
| `aim_siauliai` | Nostalgia | [sources](sources) | Nostalgia, with YaPB's analyzer |
| `awp_india` | unknown | [varq.net](https://varq.net/en/maps/counter-strike-1.6/awp_india) | `$_Vladislav` |
| `cs_deathmatch` | unknown | [download-cs.net](https://download-cs.net/) | `SoUlFaThEr` |
| `cs_mansion` | unknown | [varq.net](https://varq.net/en/maps/counter-strike-1.6/cs_mansion) | `$_Vladislav` |
| `cs_rio` | Mataleone, Joca Crocodilo | [GameBanana](https://gamebanana.com/mods/92362) | `Bot_Guy_updated_by_BK` |
| `cs_swetofor` | Freimaurer; original by ??RIDDLER??; textures by Brute, Blupish | [GameBanana](https://gamebanana.com/mods/92486) | Nostalgia, with YaPB's analyzer |
| `csgo_mirage` | unknown, after Valve's Mirage | [all-cs.ru](https://all-cs.ru/) | `Владислав` |
| `de_alexandra` | Serialmapper | [GameBanana](https://gamebanana.com/mods/83026) | `EatingPizza` |
| `de_alps` | Gimli | [GameBanana](https://gamebanana.com/mods/83034) | `>BKA< T Wrecks` |
| `de_ancient` | AKA_Perndog | [GameBanana](https://gamebanana.com/mods/83051) | Nostalgia, with YaPB's analyzer |
| `de_aztec_go` | Xno_kun, after Valve's de_aztec | [GameBanana](https://gamebanana.com/mods/447515) | `Mysticpawn` |
| `de_cpl_fire` | Chris Auty | [GameBanana](https://gamebanana.com/mods/83489) | Nostalgia, with YaPB's analyzer |
| `de_cpl_mill` | unknown | [GameBanana](https://gamebanana.com/mods/83491) | `ThE_MarD` |
| `de_dust2_2x2` | unknown | [varq.net](https://varq.net/en/maps/counter-strike-1.6/de_dust2_2x2) | `$_Vladislav` |
| `de_dust2_extra` | pesim1st | [GameBanana](https://gamebanana.com/mods/524963) | Nostalgia, with YaPB's analyzer |
| `de_dust2_xmas` | xPaw | [GameBanana](https://gamebanana.com/mods/83799) | `ANTICHRISTUS REX` |
| `de_mirage` | BubkeZ | [GameBanana](https://gamebanana.com/mods/84487) | `fixes by validslav overitab` |
| `de_nostalgia` | Nostalgia | [sources](sources) | Nostalgia, with YaPB's analyzer |
| `de_overpass` | Tatu Eugen | [smash-cs.ru](https://smash-cs.ru/) | `Mikibenjoj` |
| `de_pripyat` | -SpawN- (Polikarpov Anton) | [cs-mapper.clan.su](http://cs-mapper.clan.su/) | `Sacripan __@_Y` |
| `de_siauliai` | Nostalgia | [sources](sources) | Nostalgia, with YaPB's analyzer |
| `de_westwood` | Cc_NIPPER | [GameBanana](https://gamebanana.com/mods/85382) | `Overitab` |
| `ffa_mongs` | MaMuS; MON community (2023-2025 edition) | [MON](https://mon.gs) | unknown |
| `fy_iceworld` | Fantasy | [GameBanana](https://gamebanana.com/mods/86288) | `Overitab` |
| `fy_pool_day` | Squall | [GameBanana](https://gamebanana.com/mods/86562) | `Overitab` |
| `fy_snow` | unknown | [varq.net](https://varq.net/en/maps/counter-strike-1.6/fy_snow) | `MODRISH` |

### Zombie Plague (shown only on Zombie servers)

| Map | Made by | Source | Bot graph by |
|---|---|---|---|
| `zm_dust2` | Blok-13 | [GameBanana](https://gamebanana.com/mods/88241) | `EfeDursun125` |
| `zm_gorod_new` | unknown | [varq.net](https://varq.net/en/maps/counter-strike-1.6/zm_gorod_new) | `CCCP`; extended by Nostalgia, with YaPB's analyzer |
| `zm_kievpass` | DimeX | [all-cs.ru](https://all-cs.ru/) | `Mysticpawn` |

### GunGame (shown only on GunGame servers)

| Map | Made by | Source | Bot graph by |
|---|---|---|---|
| `gg_adrenalin` | unknown | [GameBanana](https://gamebanana.com/mods/96095) | `Sannech` |
| `gg_bikini` | unknown; edited by Blackcock | [GameBanana](https://gamebanana.com/mods/96136) | `Blackcock` |
| `gg_dust` | bufeon | [all-cs.ru](https://all-cs.ru/) | Nostalgia, with YaPB's analyzer |
| `gg_simpsons` | unknown | [download-cs.net](https://download-cs.net/) | Nostalgia, with YaPB's analyzer |

### Tower Defence (shown only on Tower Defence servers)

| Map | Made by | The place |
|---|---|---|
| `td_dust` | Nostalgia | A desert town |
| `td_aztec` | Nostalgia | Jungle ruins in the rain |
| `td_castle` | Nostalgia | A castle's yard |
| `td_suburb` | Nostalgia | A street of houses and gardens |
| `td_siauliai` | Nostalgia | The boulevard of Šiauliai, Lithuania |
| `td_xen` | Nostalgia | A bridge of rock in Half-Life's Borderworld |

Creatures walk a fixed way on them, so they have no bot graphs: Tower Defence has no bots.

### Wolfenstein: Enemy Territory

| Map | Made by | Source |
|---|---|---|
| `siauliai` | Nostalgia; cars, kiosks and mast by 12 authors | [sources](sources/et-siauliai) |

To play it on any Enemy Territory server, put [siauliai.pk3](etmain/siauliai.pk3) in the server's `etmain` folder and start the map with `map siauliai`.
Players need the file too: the server can send it, or they put it in their own `etmain` folder.

## Releases

Pushing a `v*` tag builds `frag16-maps-<version>.tar.gz` (`cstrike/`, `graphs/` and `maps.json`) the same way every
time, and attaches it and its SHA-256 to the tag's release. Nostalgia pins a release by that SHA-256.

The Enemy Territory maps come out apart from those: pushing an `et-v*` tag attaches each `.pk3` in `etmain/` and its SHA-256 to
that tag's release.

## Credits and licences

Each map belongs to its makers, named above, and is shared here as they shared it: free to download and play. A maker
who wants their map out of the pack can open an issue, and it goes in the next release.

The `td_` maps and their `td_toon` sky are Nostalgia's own work, with textures drawn for them. `td_siauliai` also has pieces of
four photographs of Šiauliai from Wikimedia Commons, straightened, recoloured and made to repeat:

- [Vilniuská ulice v Šiauliai, hodiny](https://commons.wikimedia.org/wiki/File:Vilniusk%C3%A1_ulice_v_%C5%A0iauliai,_hodiny.jpg) by Dezidor, [CC BY
  2.5](https://creativecommons.org/licenses/by/2.5)
- [Šiauliai (6) - panoramio](https://commons.wikimedia.org/wiki/File:%C5%A0iauliai_%D0%A8%D0%B0%D1%83%D0%BB%D1%8F%D0%B9_(6)_-_panoramio.jpg) by Aleksandrs
  Timofejev, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0)
- [2010 07 26ŠiauliaiGaidys](https://commons.wikimedia.org/wiki/File:2010_07_26%C5%A0iauliaiGaidys.JPG) and [2010 07
  26ŠiauliaiNykštukai4](https://commons.wikimedia.org/wiki/File:2010_07_26%C5%A0iauliaiNyk%C5%A1tukai4.JPG) by Lazdynas, public domain

`de_nostalgia`, `de_siauliai` and `aim_siauliai` are Nostalgia's own work too, with their own textures and skies. The
streets of the two Šiauliai maps follow the plan of the city: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL. Photographs of
the places were looked at and not copied; [sources/README.md](sources/README.md) names them.

The bot graphs from [YaPB's graph database](https://github.com/yapb/graph) are licensed under [CC BY-SA
4.0](https://creativecommons.org/licenses/by-sa/4.0/); they are unchanged, with authors named above and inside the
graphs, except `zm_gorod_new`'s: Nostalgia changed it. Its ladders and upper floor are `CCCP`'s, the rest was made with
YaPB's analyzer, and it stays under CC BY-SA 4.0. The `ffa_mongs` graph came with the supplied map archive; its author
is unknown. The graphs by Nostalgia were made with YaPB's analyzer, and links a player's body can't follow were taken
out.
