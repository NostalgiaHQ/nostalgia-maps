"""de_siauliai: the middle of the city on its real plan, turned so that the boulevard runs from west to east.

  Vilniaus boulevard in the south, Ausros avenue in the north, and Varpo, Tilzes and Vasario 16-osios between them.
  A: the yard in front of the cathedral. B: the clock with the rooster on the boulevard. Ts come from a yard at Varpo, CTs from one at Vasario 16-osios."""
import math
from mapkit import Tx, F, one
from siauliai_parts import *

TITLE, SKY, SPAN = 'de_siauliai: the boulevard, the square and the cathedral', 'siau_day', (-3000, -900, 2600, 3500)
RED, SLAB = Tx('pv_red', .5), 'pv_slab'


def over(m, x0, y0, x1, y1, floors, wall, sides, z=144):
    """Storeys above a passage. The ceiling is painted, the archway gets round heads at its ends."""
    m.box(x0, y0, z, x1, y1, z + 8, {'bot': 'pl_cream', '*': 'tr_trimg'})
    for f in range(floors): m.box(x0, y0, z + 8 + f * 128, x1, y1, z + 8 + (f + 1) * 128, {**{s: F(wall) for s in sides}, '*': 'null'})
    m.box(x0, y0, z + 8 + floors * 128, x1, y1, 144 + floors * 128 + 12, {'top': 'rf_tar', '*': 'tr_trimw'})


def heads(m, axis, at, lo, hi, tex):
    with m.detail():
        for a in at: m.arch(axis, a, (lo + hi) / 2, hi - lo, 144 - 52, 144, 16, {'*': tex}, 'tr_trimg', rise=46, n=8)
CUT, SITES = 128, dict(A=(890, 2990), B=(985, 60))
BRIEF = """de_siauliai - Siauliai, Lithuania

Terrorists: bomb the cathedral (A) or the clock with the rooster on the boulevard (B).
Counter-Terrorists: keep the bomb away from both.

The square and the college lead to A. The boulevard, the shopping passage and the yards lead to B.
The yards join everything in the middle. The terrace of the Photography Museum looks down on B.
"""


def build(m):
    m.coarse = True
    m.shell(-3072, -672, 2576, 3456, -64, 1400)
    G = [(-3072, -672, 2576, 3456, 0, Tx('rd_asphalt', 2)),
         (-2200, -320, 2200, 320, 0, RED), (-2200, -128, 2200, 128, 0, 'pv_grey'), (-2200, 128, 2200, 144, 0, Tx('pv_drain', .5)), (-2200, -144, 2200, -128, 0, Tx('pv_drain', .5)),
         (-176, 320, 176, 2200, 0, 'pv_greydk'), (-112, 320, 112, 2200, 0, 'rd_asphalt'), (-2200, 320, -1944, 2200, 0, 'pv_greydk'), (-2136, 320, -2008, 2200, 0, 'rd_asphalt'), (1944, 320, 2200, 2200, 0, 'pv_greydk'), (2008, 320, 2136, 2200, 0, 'rd_asphalt'),
         (-2200, 2200, 2200, 2500, 0, 'pv_greydk'), (-2200, 2256, 2200, 2444, 0, 'rd_asphalt'), (-176, -320, 176, 320, 0, 'pv_cobble'),
         (-112, 2130, 112, 2200, 0, Tx('rd_cross')), (1944, -128, 2200, 128, 0, 'pv_cobble'), (-2200, -128, -1944, 128, 0, 'pv_cobble'),
         (-1944, 1240, -176, 2200, 0, SLAB), (176, 1300, 1640, 2200, 0, 'gr_leaves'), (1640, 1300, 1944, 1500, 0, 'gr_gravel'), (176, 2120, 1640, 2200, 0, 'pv_cobble'), (176, 1300, 1640, 1380, 0, 'pv_cobble'), (176, 1300, 260, 2200, 0, 'pv_cobble'), (840, 1300, 960, 2200, 0, 'pv_cobble'), (176, 1700, 1640, 1800, 0, 'pv_cobble'), (1560, 1300, 1640, 2200, 0, 'pv_cobble'), (720, 1620, 1080, 1880, 0, 'pv_cobble'),
         (-1500, 560, -620, 1000, 0, 'pv_greydk'), (-1944, 720, -1500, 850, 0, 'pv_cobble'), (-620, 720, -176, 850, 0, 'pv_cobble'), (-1100, 1000, -970, 1240, 0, 'pv_cobble'), (-1380, 640, -1080, 920, 0, 'gr_grass'),
         (560, 560, 1400, 1060, 0, 'pv_cobble'), (1640, 800, 1944, 1300, 0, 'rd_asphalt'), (-2900, 560, -2460, 1280, 0, 'gr_gravel'),
         (300, 2500, 560, 3440, 0, 'gr_grass'), (380, 2500, 500, 3040, 0, 'pv_cobble'), (300, 2860, 560, 2980, 0, 'pv_cobble'), (300, 2500, 560, 2640, 0, 'pv_cobble'),
         (560, 2500, 2200, 3440, 48, 'pv_cobble', 'st_plinth'), (600, 3240, 1180, 3440, 48, 'gr_grass', 'st_plinth'), (1180, 3220, 2200, 3440, 48, 'gr_grass', 'st_plinth'),
         (-1000, -660, 860, -320, 0, Tx('pv_slab', .5)), (-900, 2500, 300, 2980, 0, Tx('pv_slab', .5))]
    m.ground(G)

    # ---- The boulevard, south side: houses with a shopping passage behind their shop windows
    m.building(-2200, -660, -1600, -320, 3, 'fc_cream2', roof='hip', sides='n', shops={'n': ['sh_muz', 'sh_batai', 'sh_knyg']}, balconies='n')
    m.building(-1600, -660, -1000, -320, 3, 'fc_orange', roof='hip', sides='n', shops={'n': ['sh_kavine', 'sh_gele', 'sh_duona']}, rooftex='rf_redold')
    passage(m)
    court(m, 860, -660, 1560, -320, side='n'); m.building(1560, -660, 2200, -320, 3, 'fc_beige', sides='n', shops={'n': ['sh_vaist', 'sh_knyg', 'sh_kavine']}, balconies='n')
    # The ends of the boulevard
    m.building(-2560, -660, -2200, 320, 3, 'fc_salmon', 'gf_orange', sides='e', shops={'e': ['sh_duona', 'sh_batai', 'sh_gele', 'sh_kavine']}, balconies='e')
    m.building(2200, -660, 2560, 320, 3, 'fc_yellow', sides='w', shops={'w': ['sh_knyg', 'sh_duona', 'sh_vaist', 'sh_batai']}, balconies='w', rooftex='rf_redold')

    # ---- West block with its yard
    for y0, y1 in ((320, 720), (850, 1240)): m.building(-1944, y0, -1500, y1, 3, 'fc_cream', 'gf_cream', roof='flat', sides='nsew', shops={'s': ['sh_kavine', 'sh_knyg']} if y0 == 320 else None, balconies='w')
    over(m, -1944, 720, -1500, 850, 3, 'fc_cream', 'we'); heads(m, 'y', (-1936, -1508), 720, 850, 'pl_cream')
    m.building(-1500, 320, -1060, 560, 2, 'fc_brown', 'gf_grey', sides='ns', shops={'s': ['sh_batai', 'sh_gele']}, rooftex='rf_slate', rise=90); m.building(-1060, 320, -620, 560, 3, 'fc_salmon', 'gf_orange', sides='ns', shops={'s': ['sh_vaist', 'sh_duona']}, balconies='sn', rise=90)
    m.building(-1500, 1000, -1100, 1240, 2, 'fc_rose', 'gf_orange', sides='nsew', rise=90, balconies='n'); m.building(-970, 1000, -620, 1240, 2, 'fc_grey', 'gf_grey', sides='nsew', rise=90, rooftex='rf_slate')
    for y0, y1 in ((320, 720), (850, 1240)): m.building(-620, y0, -176, y1, 3, 'fc_orange', 'gf_orange', roof='flat', sides='nsew', shops={'s': ['sh_gele', 'sh_kavine']} if y0 == 320 else None, balconies='e')
    over(m, -620, 720, -176, 850, 3, 'fc_orange', 'we'); heads(m, 'y', (-612, -184), 720, 850, 'pl_orange')
    # ---- East block. The Photography Museum has a terrace on its roof that looks down on B
    for y0, y1 in ((320, 720), (850, 1300)): m.building(176, y0, 560, y1, 3, 'fc_beige', 'gf_cream', roof='flat', sides='nsew', shops={'s': ['sh_duona', 'sh_knyg']} if y0 == 320 else None, balconies='w')
    over(m, 176, 720, 560, 850, 3, 'fc_beige', 'we'); heads(m, 'y', (184, 552), 720, 850, 'pl_beige')
    m.box(560, 320, 0, 1000, 560, 144, {'s': F('sh_muz', .75), 'n': F('gf_grey', .75), 'e': F('gf_grey', .75), 'top': SLAB, '*': 'pl_grey'})
    with m.detail(): m.ring(560, 320, 1000, 560, 132, 144, 6, 'tr_trimw')
    m.box(560, 322, 144, 1000, 334, 184, {'*': 'pl_grey', 'top': 'tr_trimg'}); m.box(988, 334, 144, 1000, 560, 184, {'*': 'pl_grey', 'top': 'tr_trimg'})
    m.box(560, 548, 144, 860, 560, 184, {'*': 'pl_grey', 'top': 'tr_trimg'}); m.stairs(660, 560, 876, 640, 0, 144, 'e', 12); m.box(876, 560, 0, 980, 640, 144, {'top': SLAB, '*': 'st_plinth'}); m.sheet((660, 640), (980, 640), 144, 180, '{rl_bars', solid=True); m.sheet((980, 560), (980, 640), 144, 180, '{rl_bars', solid=True)
    m.umbrella(760, 430, 144, 'aw_blue'); m.planter(600, 376, 144)
    over(m, 1000, 320, 1130, 560, 2, 'fc_white', 'nsw'); heads(m, 'x', (328, 552), 1000, 1130, 'pl_white')
    m.building(1130, 320, 1400, 560, 3, 'fc_white', 'gf_grey', sides='nsw', shops={'s': ['sh_kavine']}, rise=90, balconies='s')
    m.building(1400, 320, 1944, 800, 3, 'fc_yellow', 'gf_sand', sides='nsew', shops={'s': ['sh_batai', 'sh_duona', 'sh_vaist']}, balconies='se')
    over(m, 1400, 800, 1640, 930, 2, 'fc_yellow', 'we'); heads(m, 'y', (1408, 1632), 800, 930, 'pl_yellow'); m.building(1400, 930, 1640, 1300, 2, 'fc_yellow', 'gf_sand', sides='nsew', rise=80)
    m.building(560, 1060, 760, 1300, 2, 'fc_rose', 'gf_orange', sides='nse', rise=80); m.building(890, 1060, 1400, 1300, 3, 'fc_cream2', 'gf_cream', sides='nsw', rise=90, balconies='sn')

    # ---- Streets: the far sides
    m.building(-2460, 320, -2200, 640, 3, 'fc_flats', 'gf_grey', roof='flat', sides='ew', plain='bk_yellow'); m.building(-2460, 800, -2200, 1040, 2, 'fc_rose', 'gf_orange', sides='nsew', rise=70); m.building(-2460, 1200, -2200, 1700, 3, 'fc_cream', sides='esw', rise=90, balconies='e'); m.building(-2460, 1700, -2200, 2500, 3, 'fc_brick', 'gf_grey', sides='e', rise=90, rooftex='rf_slate')
    m.building(-3060, 320, -2460, 560, 2, 'fc_flats', 'gf_grey', roof='flat', sides='n', plain='bk_yellow'); m.building(-3060, 560, -2900, 1280, 3, 'fc_flats', 'gf_grey', roof='flat', sides='e', plain='bk_yellow')
    for i in range(3): m.box(-2900 + i * 147, 1280, 0, -2900 + (i + 1) * 147 - .6 * (i < 2), 1440, 112, {'s': one('mt_green' if i % 2 else 'mt_rust'), 'top': 'rf_tar', '*': 'bk_dark'})
    m.building(-3060, 1440, -2460, 1700, 2, 'fc_grey', 'gf_grey', sides='s', rise=80)
    m.building(2200, 320, 2560, 1040, 3, 'fc_salmon', 'gf_orange', sides='w', balconies='w'); m.building(2200, 1040, 2560, 1700, 4, 'fc_flats', 'gf_grey', roof='flat', sides='w', plain='bk_yellow'); m.building(2200, 1700, 2560, 2500, 3, 'fc_white', 'gf_grey', sides='w', rooftex='rf_slate', balconies='w')
    m.building(1640, 1500, 1944, 2200, 3, 'fc_orange', 'gf_orange', sides='nsew', balconies='we', rise=110)
    m.building(-2200, 2500, -1500, 2860, 3, 'fc_beige', 'gf_cream', sides='s', balconies='s'); m.building(-1500, 2500, -900, 2860, 2, 'fc_yellow', 'gf_sand', sides='s', shops={'s': ['sh_knyg', 'sh_gele', 'sh_muz']}, rooftex='rf_redold')
    college(m)

    # ---- A: the yard of the cathedral, on its hill
    cathedral(m, 1180, 2990, 48, .8)
    for x0, x1 in ((560, 800), (1000, 1960), (2160, 2200)): white_wall(m, x0, 2500, x1, 2516, 48, 64)
    white_wall(m, 560, 2516, 576, 2580, 48, 64); white_wall(m, 560, 2740, 576, 2850, 48, 64); white_wall(m, 560, 2990, 576, 3440, 48, 64)
    for x, y in ((800, 2508), (1000, 2508), (1960, 2508), (2160, 2508), (568, 2580), (568, 2740), (568, 2850), (568, 2990)):
        with m.detail(): m.box(x - 15, y - 15, 0, x + 15, y + 15, 142, 'ch_white'); m.hull([(x + a * 20, y + b * 20, 142) for a in (-1, 1) for b in (-1, 1)] + [(x, y, 172)], {'*': 'rf_red'})
    m.stairs(816, 2420, 984, 2500, 0, 48, 'n', 4); m.stairs(1976, 2420, 2144, 2500, 0, 48, 'n', 4); m.stairs(480, 2596, 560, 2724, 0, 48, 'e', 4); m.stairs(480, 2866, 560, 2974, 0, 48, 'e', 4)
    for b in ((300, 3424, 2200, 3440), (284, 2980, 300, 3440), (2184, 2516, 2200, 3424)): m.box(b[0], b[1], 0, b[2], b[3], 190, {'*': 'ch_white', 'top': 'tr_trimg'})
    m.zone('func_bomb_target', 690, 2790, 48, 1090, 3190, 160)
    # The stone with the old cross of the roof, a bell stand, woodpiles of the repairs
    with m.detail(): m.box(850, 2960, 48, 900, 3050, 138, {'*': 'ch_white'}); m.hull([(x, y, z) for x in (844, 906) for y, z in ((2952, 138), (3058, 138), (3005, 168))], {'*': 'ch_white'}); m.box(873, 3003, 166, 877, 3007, 224, 'mt_gold'); m.box(873, 2990, 200, 877, 3020, 204, 'mt_gold')
    m.sign(850, 3005, 76, 'w', 'sg_sitea', 48, 48, 2)
    m.crate(700, 3160, 48, 64); m.crate(766, 3168, 48, 64); m.crate(724, 3164, 112, 48, 'bx_crate16', 15); m.crate(1096, 2640, 48, 64, 'bx_green'); m.crate(1096, 2706, 48, 52, 'bx_crate', 12); m.crate(660, 2700, 48, 48, 'bx_crate', 8)
    with m.detail(): m.box(1000, 3130, 48, 1020, 3236, 96, {'*': 'ch_white', 'top': 'tr_trimg'}); m.box(1500, 2530, 48, 1516, 2640, 104, {'*': 'ch_white', 'top': 'tr_trimg'})
    for x, y in ((660, 3330), (980, 3340), (1400, 2570), (1780, 2580)): m.tree(x, y, 48, 300, '{tr_green', cage=False, trunk=8)
    m.fir(430, 3200); m.fir(350, 2760, h=360); m.tree(1050, 2580, 48, 260, '{tr_green', cage=False, trunk=7)

    # ---- B: the clock on the boulevard
    rooster_clock(m, 980, 0); m.zone('func_bomb_target', 770, -200, 0, 1200, 200, 120)
    m.sign(1180, -333, 78, 'n', 'sg_siteb', 56, 56, 2)
    m.box(1230, 176, 0, 1390, 320, 32, {'top': Tx('wd_plank', .7), '*': 'st_plinth'}); m.stairs(1198, 208, 1230, 288, 0, 32, 'e', 2); m.umbrella(1310, 260, 32); m.sheet((1230, 177), (1390, 177), 32, 68, '{rl_orn', solid=True)
    m.crate(820, -286, 0, 64); m.crate(886, -286, 0, 64); m.crate(842, -286, 64, 48, 'bx_crate16', 10); m.crate(1180, -170, 0, 56, 'bx_green', 18); m.crate(740, 200, 0, 64, 'bx_crate', 6)
    with m.detail(): m.box(1290, -150, 0, 1330, 20, 46, {'side': Tx('st_granite', .7), 'top': 'gr_grass', '*': 'null'}); m.box(690, -130, 0, 730, 30, 46, {'side': Tx('st_granite', .7), 'top': 'gr_grass', '*': 'null'})
    for y in (-120, -60, 0): m.leaves(1310, y, 46, 40, 30, '{tr_green', stem=.25, turn=y)
    for y in (-100, -40, 10): m.leaves(710, y, 46, 40, 30, '{tr_green', stem=.25, turn=y)
    m.car(1640, 262, 0, 180, 'white', van=True)

    # ---- Along the boulevard
    pelicans(m, 250, 218 - 20, r=96)
    for x, y in ((-330, 40),):  # the round bed with the spruces and the barrel
        with m.detail(): m.tube(x, y, 0, 42, 128, 14, {'side': 'st_plinth', 'top': 'gr_grass', '*': 'null'})
        m.fir(x, y, 36, 440); m.fir(x - 64, y + 40, 36, 300); m.fir(x + 60, y - 50, 36, 330)
    with m.detail(): m.hull([(-330 + a, -128 + math.sin(t) * 26, 30 + math.cos(t) * 26) for a in (-34, 34) for t in [i * math.pi / 6 for i in range(12)]], {'*': 'wd_dark'})
    kiosk(m, -1180, -40, 'sh_knyg'); m.car(-700, -230, 0, 4, 'red'); m.crate(-1010, 210, 0, 64); m.crate(-944, 214, 0, 52, 'bx_green', 10)
    m.car(-1640, 262, 0, 180, 'blue', van=True)
    for x in range(-2000, 2100, 400):
        if abs(x) > 250: m.lamp(x, 168, to='s'); m.lamp(x + 200, -168, to='n')
    for x in (-1800, -1400, -860, -560, 560, 1500, 1840): m.tree(x, 226, h=250)
    for x in (-1900, -1460, -560, 520, 1400, 1760): m.tree(x, -226, h=250)
    for x in (-1560, -1240, 420, 1720): m.bench(x, -190)
    for x, y in ((-1000, -214), (440, 200), (1480, 180), (-1700, -214)): m.planter(x, y)
    for x0, x1, t in ((-1490, -1290, 'aw_red'), (-1050, -850, 'aw_blue'), (200, 350, 'aw_orng'), (1420, 1560, 'aw_red')): m.awning(x0, 320, x1, 560, 130, 's', t)

    # ---- The square: a stage, the fountain, flags and low walls
    for x0, y0, x1, y1 in ((-1300, 1660, -860, 1940),):
        with m.detail():
            for b in ((x0, y0, x1, y0 + 20), (x0, y1 - 20, x1, y1), (x0, y0 + 20, x0 + 20, y1 - 20), (x1 - 20, y0 + 20, x1, y1 - 20)): m.box(b[0], b[1], 0, b[2], b[3], 30, {'*': 'st_granite'})
            m.box(x0 + 20, y0 + 20, 0, x1 - 20, y1 - 20, 2, {'top': 'pv_greydk', '*': 'null'}); m.box(-1130, 1770, 2, -1030, 1830, 88, {'*': 'st_granite'}); m.box(-1100, 1784, 88, -1060, 1816, 140, {'*': 'mt_bronze'})
        with m.ent('func_illusionary', rendermode=2, renderamt=150, skin=-3): m.box(x0 + 20, y0 + 20, 18, x1 - 20, y1 - 20, 22, {'top': '!water', '*': 'null'})
    m.box(-1800, 1400, 0, -1540, 1560, 28, {'top': 'wd_plank', '*': 'st_plinth'}); m.box(-1800, 1400, 28, -1784, 1560, 190, {'*': 'co_panel'}); m.box(-1800, 1240, 0, -1784, 1400, 120, {'*': 'co_panel', 'top': 'tr_trimg'}); m.sign(-1784, 1480, 110, 'e', 'sg_aikste', 150, 20, 2)
    with m.detail(): m.hull([(-1810, y, 190) for y in (1390, 1570)] + [(-1810, y, 198) for y in (1390, 1570)] + [(-1530, y, 214) for y in (1390, 1570)] + [(-1530, y, 222) for y in (1390, 1570)], 'rf_metal'); [m.tube(-1545, y, 28, 215, 4, 8, 'mt_dark') for y in (1408, 1552)]
    for x, y, l in ((-700, 1480, 'x'), (-520, 1900, 'y'), (-1460, 1900, 'y'), (-1180, 1420, 'x'), (-420, 1560, 'y')):
        with m.detail(): m.box(*((x - 80, y - 12, 0, x + 80, y + 12, 44) if l == 'x' else (x - 12, y - 80, 0, x + 12, y + 80, 44)), {'*': 'st_granite', 'top': 'tr_trimg'})
    for i in range(4):
        with m.detail(): m.tube(-300, 1400 + i * 60, 0, 380, 3.4, 6, 'tr_trimw', r1=2)
    for x, y in ((-1700, 2080), (-1380, 2120), (-700, 2110), (-330, 2060), (-740, 1330), (-1440, 1330)): m.tree(x, y, h=270, tex='{tr_green')
    m.fir(-560, 2040, h=380); m.fir(-1560, 1720, h=340); m.crate(-880, 1400, 0, 64); m.crate(-846, 1464, 0, 52, 'bx_green', 14)

    # ---- The park
    with m.detail():
        m.tube(900, 1750, 0, 24, 84, 12, {'top': SLAB, '*': 'st_granite'}); m.box(872, 1722, 24, 928, 1778, 92, {'*': 'st_granite'}); m.hull([(900 + a * k, 1750 + b * k, z) for a in (-1, 1) for b in (-1, 1) for k, z in ((17, 92), (11, 176))], 'mt_bronze'); m.tube(900, 1750, 176, 200, 11, 8, 'mt_bronze', r1=8)
    for b in ((300, 1460, 780, 1484), (1020, 1460, 1480, 1484), (300, 1990, 760, 2014), (1040, 1990, 1480, 2014), (640, 1560, 664, 1690), (1180, 1820, 1204, 1950)):
        with m.detail(): m.box(b[0], b[1], 0, b[2], b[3], 46, {'*': Tx('gr_grass', .5)})
    for x, y in ((380, 1580), (560, 1880), (760, 1540), (1240, 1600), (1420, 1860), (1120, 2070), (620, 2070), (340, 1900), (1420, 1560)): m.tree(x, y, h=290 if x % 40 else 250, tex='{tr_green' if (x + y) % 3 else '{tr_gold', cage=False, trunk=8)
    for x, y, a in ((500, 1750 - 70, 'x'), (1300, 1750 + 70, 'x'), (815, 1500, 'y')): m.bench(x, y, 0, a)
    m.fir(460, 2060, h=400); m.crate(1200, 1700, 0, 52, 'bx_crate', 20)

    # ---- Tilzes street, the yards, Ausros avenue, the spawns
    m.car(-60, 560, 0, 92, 'white', van=True); m.car(70, 1100, 0, 88, 'red'); m.car(-76, 1700, 0, 90, 'blue'); kiosk(m, 60, 2010, 'sh_kavine')
    for y in (460, 1000, 1480, 1900): m.lamp(-150, y, to='e'); m.lamp(150, y + 200, to='w')
    m.crate(-900, 620, 0, 64); m.crate(-900, 690, 0, 64, 'bx_green'); m.crate(-900, 640, 64, 48, 'bx_crate16', 9); m.barrel(-820, 950); m.barrel(-784, 956); m.car(-1230, 905, 0, 0, 'blue'); m.tree(-1260, 760, h=330, tex='{tr_gold', cage=False, trunk=9); m.box(-760, 560, 0, -640, 640, 96, {'s': 'null', '*': Tx('mt_green', .8), 'top': 'rf_tar'})
    # A woodshed in the west yard and a garden wall at the park: without them the teams see each other through the archways and across the square at once
    m.box(-1064, 690, 0, -1004, 890, 96, {'*': Tx('wd_plank', .8)}); m.box(-1072, 682, 96, -996, 898, 104, {'*': 'rf_metal'})
    m.box(1528, 1300, 0, 1544, 1530, 112, {'*': 'bk_yellow'}); m.box(1522, 1300, 112, 1550, 1536, 120, {'*': 'tr_trimg'})
    m.crate(1180, 1000, 0, 64); m.crate(1246, 1004, 0, 64, 'bx_green'); m.crate(620, 980, 0, 64); m.barrel(1340, 620); m.barrel(1340, 660); m.car(1180, 760, 0, 95, 'red'); m.tree(1020, 900, h=280, cage=False, trunk=8)
    for x, y, c, a in ((-1900, 2240, 'red', 2), (-1150, 2460, 'white', 182), (-420, 2245, 'blue', 0), (700, 2240, 'white', 0), (1460, 2455, 'red', 180)): m.car(x, y, 0, a, c)
    kiosk(m, -820, 2330, 'sh_gele'); kiosk(m, 300, 2290, 'sh_duona')
    for x in range(-2000, 2200, 500): m.lamp(x, 2214, to='n')
    for x in (-1650, -1000, -200, 1250, 1700): m.tree(x, 2478, h=260)
    m.car(-2070, 1500, 0, 90, 'white', van=True); m.car(-2120, 470, 0, 88, 'red'); m.car(2070, 620, 0, 90, 'blue'); m.car(2070, 1850, 0, 91, 'white', van=True); m.crate(-1990, 1000, 0, 64); m.crate(1990, 400, 0, 64, 'bx_green', 10)
    m.car(-2830, 620, 0, 90, 'blue'); m.tree(-2840, 1220, h=300, cage=False, trunk=8); m.car(1700, 860, 0, 90, 'white')
    m.sign(-2200, 1400, 150, 'e', 'sg_varpo', 72, 18); m.sign(-176, 400, 150, 'e', 'sg_tilzes', 72, 18); m.sign(176, 1200, 150, 'w', 'sg_tilzes', 72, 18); m.sign(2200, 900, 150, 'w', 'sg_vasario', 92, 18); m.sign(-1000, 2500, 150, 's', 'sg_ausros', 72, 18)
    for x in (-1880, -240, 240, 1500): m.sign(x, 320, 150, 's', 'sg_vilniaus', 72, 18)
    m.spawns('T', -2780, 760, -2480, 1160, 4, 5, 0, 0); m.zone('func_buyzone', -2900, 560, 0, -2200, 1280, 160, team=1)
    m.spawns('CT', 1740, 980, 2180, 1290, 5, 4, 0, 180); m.zone('func_buyzone', 1640, 800, 0, 2200, 1500, 160, team=2)
    m.point('light_environment', 0, 0, 900, angles='0 35 0', pitch='-46', _light='255 240 212 205', _diffuse_light='190 204 228 430')
    m.point('info_texlights', 0, 0, 930, lt_warm='255 222 170 9000', lt_white='235 240 255 8000', sn_batai='255 210 150 300')
    for x, y, z, b in ((-1060, 780, 220, 260), (-1380, 600, 200, 160), (-1720, 785, 110, 120), (-400, 785, 110, 120), (370, 785, 110, 120), (1065, 440, 110, 120), (1520, 865, 110, 120), (900, 900, 200, 200), (-2680, 900, 260, 260), (-800, -470, 110, 130), (-100, -470, 110, 130), (480, -470, 110, 130)): m.point('light', x, y, z, _light=f'255 226 180 {b}')
    # Nobody gets on the roofs; the terrace of the museum stays open
    m.block(-1944, 320, -176, 1240, 400, 1400); m.block(560, 300, 1000, 322, 184, 900)
    # Nor over the three tall walls of the cathedral's yard. The east one is closed from the ground up where the low wall meets it, as its pillars are steps
    m.block(300, 3424, 2200, 3440, 190, 1400); m.block(284, 2980, 300, 3440, 190, 1400); m.block(2184, 2516, 2200, 3424, 190, 1400); m.block(2184, 2490, 2200, 2516, 48, 1400)
    # Nor into the pit behind the garages, from a teammate's shoulders
    m.block(-2916, 1280, -2900, 1440, 0, 1400)


def kiosk(m, x, y, tex):
    m.box(x - 64, y - 50, 0, x + 64, y + 50, 104, {'side': Tx('mt_green', .5), '*': 'mt_green'})
    with m.detail():
        m.box(x - 76, y - 62, 104, x + 76, y + 62, 114, {'side': Tx('tr_trimw', .3), 'top': 'rf_metal', 'bot': 'tr_trimw'})
        for d, s in ((-50, 's'), (50, 'n')): m.sign(x, y + d, 40, s, tex, 110, 60, 2)


def passage(m):
    """A shopping passage behind the fronts, from the boulevard in the west to B."""
    x0, x1, y0, y1, h = -1000, 860, -660, -320, 152; doors = ((-960, -832), (40, 168), (690, 818))
    m.box(x0, y0, 0, x1, y0 + 24, h, {'n': Tx('sn_batai', .75, wall=True), '*': 'pl_cream'})
    m.box(x0, y0 + 24, 0, x0 + 16, y1, h, 'pl_cream'); m.box(x1 - 16, y0 + 24, 0, x1, y1, h, 'pl_cream')
    fronts = ['sh_duona', 'sh_kavine', 'sh_gele', 'sh_knyg', 'sh_batai', 'sh_vaist', 'sh_muz']; u = x0; i = 0
    for d0, d1 in doors + ((x1, x1),):
        n = max(1, round((d0 - u) / 192))
        for k in range(n):
            a, b = u + (d0 - u) * k / n, u + (d0 - u) * (k + 1) / n
            if b - a > 1: m.box(a, y1 - 16, 0, b, y1, h, {'n': F(fronts[i % 7], .75) if b - a > 100 else 'pl_cream', 's': F(fronts[(i + 3) % 7], .75) if b - a > 100 else 'pl_cream', '*': 'pl_cream'}); i += 1
        if d1 > d0:
            m.box(d0, y1 - 16, 116, d1, y1, h, 'pl_cream'); m.awning(d0 - 10, y1, d1 + 10, y1 + 2, 138, 'n', 'aw_orng', 40, 20)
        u = d1
    m.box(x0, y0, h, x1, y1, 160, {'bot': 'pl_white', '*': 'tr_trimw'})
    for x in range(-900, 860, 220):
        with m.detail(): m.box(x - 40, -500, h - 6, x + 40, -476, h, {'bot': Tx('lt_warm', .5), '*': 'mt_grey'})
    for x in (-640, -300, 340, 560):
        with m.detail(): m.box(x - 14, -500, 0, x + 14, -472, h, {'*': Tx('st_granite', .5)})
    m.box(-180, -560, 0, -60, -430, 44, {'*': 'wd_plank'}); m.crate(-560, -590, 0, 64); m.crate(430, -400, 0, 52, 'bx_green', 8); m.planter(600, -600)
    for a, b, wall, fl, rt in ((-1000, -500, 'fc_rose', 2, 'rf_red'), (-500, -100, 'fc_cream', 2, 'rf_redold'), (-100, 360, 'fc_orange', 3, 'rf_red'), (360, 860, 'fc_grey', 2, 'rf_slate')):
        m.building(a, y0, b, y1, fl - 1, wall, wall, 160, 'hip', rt, sides='n', balconies='n' if fl == 3 or a == -1000 else '')


def college(m):
    """The college on the square: brick red below, white above. A hall and a corridor lead to the cathedral's garden."""
    x0, y0, x1, y1, h = -900, 2500, 300, 2980, 160; L = {'s': F('gf_orange', .75), '*': 'pl_cream'}
    m.wall('x', y0 + 8, x0, x1, 0, h, 16, L, [(-760, -632, 0, 116)]); m.box(x0, y1 - 16, 0, x1, y1, h, 'pl_cream'); m.box(x0, y0 + 16, 0, x0 + 16, y1 - 16, h, 'pl_cream'); m.wall('y', x1 - 8, y0 + 16, y1 - 16, 0, h, 16, {'e': 'bk_red', '*': 'pl_cream'}, [(2830, 2950, 0, 116)])
    m.box(-480, y0 + 16, 0, x1 - 16, 2790, h, {'*': 'pl_cream', 'n': F('gf_cream', .75)}); m.box(x0, y0, h, x1, y1, 176, {'bot': 'pl_white', '*': 'tr_trimw'})
    for x, y in ((-690, 2640), (-690, 2860), (-360, 2876), (-60, 2876), (200, 2876)):
        with m.detail(): m.box(x - 30, y - 12, h - 6, x + 30, y + 12, h, {'bot': Tx('lt_white', .5), '*': 'mt_grey'})
    for y in (2660, 2800): 
        with m.detail(): m.tube(-800, y, 0, h, 13, 10, {'*': 'pl_white'}); m.tube(-560, y, 0, h, 13, 10, {'*': 'pl_white'})
    m.bench(-860, 2740, 0, 'y'); m.crate(-540, 2930, 0, 56); m.crate(-120, 2822, 0, 56, 'bx_green')
    m.building(x0, y0, x1, y1, 1, 'fc_white', 'fc_white', 176, 'hip', 'rf_red', sides='se', plain='pl_white', rise=120)
    with m.detail(): m.box(-780, y0 - 30, 124, -612, y0, 136, 'tr_trimw'); [m.tube(x, y0 - 22, 0, 124, 8, 8, 'pl_white') for x in (-772, -620)]


CAMS = dict(boulevard=(-1500, -60, 70, 2, 4, 90), clock_B=(640, -240, 70, 32, 8, 90), cathedral_A=(600, 2620, 118, 50, 22, 95), square=(-1380, 1300, 80, 46, 6, 90), park=(300, 1350, 70, 55, 10, 90), tilzes=(0, 380, 70, 88, 6, 90),
            yard=(-1480, 980, 70, -35, 8, 95), passage=(-820, -480, 64, 3, 0, 90), terrace=(700, 500, 210, -52, -12, 95), ausros=(-1200, 2350, 70, 2, 8, 90), high=(-2300, -300, 1100, 42, -24, 85))
