"""de_nostalgia: an old town in the evening sun. Three ways, as far for one team as for the other.

  A (east, raised): a market place with an arcade and a clock tower. B (west): a railway shed with open skylights and a wagon.
  The middle: double doors, the internet cafe on the way to B, steps and a terrace on the way to A."""
import math
from mapkit import Tx, F, one

TITLE, SKY, SPAN = 'de_nostalgia: one more round', 'nost_eve', (-2150, -2350, 2150, 2000)
ST, SM, UP = 'st_sand', 'st_sandsm', 96


def mass(m, x0, y0, x1, y1, floors, wall, sides, z=0, roof='flat', base=None, **kw):
    """A block of houses. When it stands on higher ground, its foot goes down to the lowest street."""
    if z: m.box(x0, y0, 0, x1, y1, z, {'*': 'st_plinth'})
    base = base or dict(fc_sand='gf_sand', fc_sandlit='gf_sand', fc_sandarch='gf_sand', fc_ochre='gf_sand', fc_brick='gf_grey').get(wall, 'gf_sand'); trim = 'tr_trimg' if wall == 'fc_brick' else 'tr_trims'
    return m.building(x0, y0, x1, y1, floors, wall, base, z, roof, kw.pop('rooftex', 'rf_redold'), trim, sides=sides, plain='bk_red' if wall == 'fc_brick' else ST, **kw)
CUT, SITES = 236, dict(A=(1345, 1060), B=(-1440, 1060))
BRIEF = """de_nostalgia - one more round

Terrorists: bomb the market place with the clock tower (A) or the railway shed (B).
Counter-Terrorists: keep the bomb away from both.

Three ways: the long street to A, the railway yard to B, and the double doors in the middle,
from where the steps lead to A and the internet cafe leads to B.
"""


def build(m):
    m.shell(-2112, -2272, 2064, 1968, -64, 1200); C, W, K = 'pv_cobble', 'pv_slabwarm', 'gr_gravel'
    m.ground([(-2112, -2272, 2064, 1968, 0, Tx('pv_cobble', 2)),
              (-420, -2050, 420, -1600, 0, W), (420, -1960, 1750, -1700, 0, W), (-1800, -1960, -420, -1700, 0, C), (-400, -1600, -120, -800, 0, C), (-400, -800, 260, -300, 0, W), (-260, -300, 260, 760, 0, W), (-60, -800, 60, 700, 0, C),
              (1450, -1700, 1750, 250, 0, W), (-1800, -1700, -1300, 100, 0, K), (-1650, 100, -1400, 560, 0, K), (-1800, 550, -950, 1350, 0, 'co_plain'), (-1650, 550, -1400, 1350, 0, K), (-950, 180, -790, 780, 0, C), (-790, -100, -260, 420, 0, Tx('wd_plank', 1)),
              (420, 280, 800, 480, UP, W, SM), (640, 480, 800, 800, UP, W, SM), (800, 650, 950, 800, UP, W, SM), (950, 600, 1750, 1350, UP, W, SM), (1230, 760, 1470, 1000, UP, C, SM), (580, 1130, 950, 1290, UP, W, SM),
              (-420, 760, 420, 1700, 0, W), (-950, 1130, -420, 1290, 0, C), (-140, 760, 140, 1300, 0, C)])

    # ---- The houses around the streets
    mass(m, -2100, -2260, -420, -1960, 1, 'fc_ochre', 'n', balconies='n'); mass(m, -420, -2260, 420, -2050, 2, 'fc_sandarch', 'n', roof='hip', rise=70, balconies='n'); mass(m, 420, -2260, 2050, -1960, 2, 'fc_sand', 'n', balconies='n')
    mass(m, -1300, -1700, -850, -900, 2, 'fc_brick', 'sw', roof='flat'); mass(m, -850, -1700, -400, -1200, 2, 'fc_sand', 'se', roof='hip', rise=110); mass(m, -850, -1200, -400, -500, 1, 'fc_ochre', 'e', roof='hip', rise=110, balconies='e'); mass(m, -850, -500, -400, -100, 2, 'fc_sandarch', 'e', roof='flat'); mass(m, -1300, -900, -850, 180, 1, 'fc_brick', 'w', roof='hip', rise=120)
    mass(m, -400, -300, -260, -100, 2, 'fc_sandarch', 'se', roof='flat'); m.box(-850, -100, 0, -790, 180, 170, {'*': SM}); m.box(-950, 0, 0, -850, 180, 420, {'*': 'bk_red'})
    mass(m, -120, -1600, 420, -800, 2, 'fc_sandarch', 'swn', roof='hip', rise=120, balconies='w'); mass(m, 420, -1700, 1000, -800, 1, 'fc_sand', 's', roof='flat'); mass(m, 1000, -1700, 1450, -900, 2, 'fc_ochre', 'se', roof='hip', rise=120, balconies='e')
    mass(m, 260, -800, 800, 280, 2, 'fc_sand', 'wn', roof='hip', rise=130, balconies='w'); mass(m, 800, -800, 1120, 280, 1, 'fc_sand', 'n'); mass(m, 1120, -900, 1450, 280, 2, 'fc_sandarch', 'e', roof='flat', balconies='e')
    mass(m, 260, 480, 420, 760, 2, 'fc_ochre', 'wn'); mass(m, 420, 480, 640, 1130, 2, 'fc_sand', 'swen', UP, roof='flat'); mass(m, 640, 800, 950, 1130, 2, 'fc_sandarch', 'sen', UP, roof='hip', rise=90); mass(m, 800, 280, 950, 650, 1, 'fc_ochre', 'wen', UP); mass(m, 950, 280, 1450, 600, 2, 'fc_sand', 'ne', UP, roof='hip', rise=90, balconies='n')
    mass(m, 1750, -1960, 2050, -500, 1, 'fc_sand', 'w', balconies='w'); mass(m, 1900, -500, 2050, -160, 2, 'fc_sandarch', 'w'); mass(m, 1750, -160, 2050, 600, 2, 'fc_ochre', 'w', roof='hip', rise=80, balconies='w'); mass(m, 1750, 600, 2050, 1650, 2, 'fc_sandarch', 'w', UP, balconies='w')
    mass(m, 420, 1290, 950, 1700, 2, 'fc_sand', 'sw', roof='hip', rise=110, balconies='w'); mass(m, -950, 1290, -420, 1700, 2, 'fc_ochre', 'se', roof='hip', rise=110, balconies='e'); mass(m, -950, 1700, 950, 1960, 2, 'fc_sandarch', 's', roof='hip', rise=90, balconies='s')
    mass(m, -790, 420, -260, 760, 2, 'fc_sand', 'en', roof='hip', rise=100, balconies='e'); mass(m, -790, 760, -420, 1130, 2, 'fc_ochre', 'en', roof='flat', balconies='e'); m.box(-950, 780, 0, -790, 1130, 400, {'*': 'bk_red'})
    mass(m, -2100, -1960, -1800, -900, 1, 'fc_brick', 'e'); mass(m, -2100, -900, -1800, 100, 2, 'fc_brick', 'e', roof='hip', rise=80, rooftex='rf_slate')
    # Over the cafe
    m.box(-790, -100, 144, -260, 420, 152, {'bot': 'pl_white', '*': 'tr_trims'}); m.building(-790, -100, -260, 420, 1, 'fc_sandlit', 'fc_sandlit', 152, 'hip', 'rf_redold', 'tr_trims', sides='ew', plain=ST, rise=100)

    cafe(m); doors(m); shed(m); plaza(m); yard(m)

    # ---- The long street to A: a gate with two wings, the slope, a niche to hide in
    m.wall('x', -900, 1450, 1750, 0, 210, 32, {'*': ST}, [(1530, 1680, 0, 150)])
    with m.detail(): m.arch('x', -900, 1605, 150, 100, 150, 34, {'*': ST}, 'tr_trims', rise=48, n=8); leaf(m, 1530, -884, 1480, -820); leaf(m, 1680, -884, 1738, -830); m.box(1444, -920, 210, 1756, -880, 222, 'tr_trims')
    m.ramp(1450, 250, 1750, 600, 0, UP, 'n', W, SM); m.crate(1716, 20, 0, 64); m.crate(1716, 86, 0, 64, 'bx_crate16', 4); m.crate(1490, -560, 0, 64, 'bx_crate', 7); m.crate(1490, -496, 0, 52, 'bx_green', 14); m.barrel(1870, -460); m.barrel(1872, -420); m.crate(1716, -1180, 0, 64); m.car(1530, -1420, 0, 92, 'white')
    for x0, x1, t in ((620, 800, 'aw_red'), (900, 1080, 'aw_blue'), (1160, 1340, 'aw_orng')): stall(m, x0, -1750, x1, t)
    m.crate(520, -1930, 0, 64); m.barrel(1420, -1936); m.crate(1000, -1925, 0, 64, 'bx_green')
    for y in (-1300, -640, -240): lantern(m, 1450, y, 'e')
    for y in (-1050, 200): lantern(m, 1750, y, 'w')
    # ---- Steps and the terrace to A
    m.stairs(260, 300, 420, 460, 0, UP, 'e', 8); m.planter(450, 310, UP); m.crate(700, 320, UP, 56, 'bx_crate', 8); m.bench(780, 560, UP, 'y'); m.leaves(670, 770, UP, 60, 190, '{tr_fir', stem=0); m.crate(830, 676, UP, 48, 'bx_green', 12)
    for x, y, s in ((560, 280, 'n'), (800, 560, 'w')): lantern(m, x, y, s, UP)
    # ---- The way of the CTs
    m.stairs(420, 1130, 580, 1290, 0, UP, 'e', 8); lantern(m, 700, 1290, 's', UP); lantern(m, -700, 1290, 's'); m.crate(-640, 1164, 0, 56, 'bx_green', 6)
    m.car(-280, 1560, 0, 20, 'blue', van=True); m.car(290, 1590, 0, 170, 'white'); m.crate(380, 820, 0, 64); m.barrel(-385, 800); m.barrel(-385, 840)
    for x, y in ((-360, 1080), (360, 1060)): m.tree(x, y, h=270, tex='{tr_gold', cage=False, trunk=8)
    # ---- Where the Ts come from
    m.car(-330, -1990, 0, 6, 'red'); m.crate(370, -1650, 0, 64); m.crate(306, -1646, 0, 52, 'bx_green', 9); m.tree(200, -1990, h=290, tex='{tr_gold', cage=False, trunk=8)
    m.crate(-700, -1740, 0, 64); m.crate(-1100, -1920, 0, 64, 'bx_green'); m.barrel(-1060, -1732); lantern(m, -1000, -1960, 'n'); lantern(m, -250, -2050, 'n'); lantern(m, 250, -2050, 'n'); lantern(m, 900, -1960, 'n')
    m.crate(-168, -1180, 0, 64); m.barrel(-370, -1420); lantern(m, -120, -1400, 'w'); lantern(m, -400, -950, 'e')
    for x0, y0, x1, y1, z in ((-400, -1180, -400, -1020, 10), (260, 560, 260, 700, 20), (-260, 480, -260, 600, 60), (1750, -700, 1750, -540, 30), (420, -1400, 420, -1401, 0)):
        if y1 - y0 > 50: d = 2 if x0 < 0 else -2; m.sheet((x0 + d, y0), (x1 + d, y1), z, z + 230, '{pl_ivy', across=1)
    m.spawns('T', -230, -1960, 260, -1680, 5, 4, 0, 90); m.spawns('CT', -250, 1180, 250, 1460, 5, 4, 0, 270)
    m.zone('func_buyzone', -420, -2050, 0, 420, -1600, 160, team=1); m.zone('func_buyzone', -420, 900, 0, 420, 1700, 160, team=2)
    m.point('light_environment', 0, 0, 900, angles='0 55 0', pitch='-38', _light='255 206 142 225', _diffuse_light='196 180 206 190')
    m.point('info_texlights', 0, 0, 930, lt_warm='255 206 130 7000', lt_white='230 238 255 8000', lt_pink='255 120 190 3000', pc_screen='120 255 140 900', pc_game='180 200 220 900', sg_neon='255 90 170 1200', sg_cafe='90 220 255 1200')


def leaf(m, x0, y0, x1, y1):
    """An open wing of the teal doors."""
    a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a) * 2.5, math.cos(a) * 2.5; pts = [(x + k * nx, y + k * ny, z) for x, y in ((x0, y0), (x1, y1)) for k in (-1, 1) for z in (2, 118)]; m.hull(pts, {'side': one('dr_teal'), '*': 'wd_dark'})


def lantern(m, x, y, side, z=0):
    dx, dy = {'n': (0, 1), 's': (0, -1), 'e': (1, 0), 'w': (-1, 0)}[side]; X, Y = x + dx * 20, y + dy * 20
    with m.thing(): m.box(min(x, X) - 1, min(y, Y) - 1, z + 142, max(x, X) + 1, max(y, Y) + 1, z + 145, 'mt_black'); m.box(X - 6, Y - 6, z + 118, X + 6, Y + 6, z + 136, 'lt_warm'); m.hull([(X + a * 9, Y + b * 9, z + 136) for a in (-1, 1) for b in (-1, 1)] + [(X, Y, z + 146)], 'mt_black'); m.box(X - 7, Y - 7, z + 115, X + 7, Y + 7, z + 118, 'mt_black')
    m.point('light', x + dx * 34, y + dy * 34, z + 122, _light='255 190 110 130')


def stall(m, x0, y, x1, tex, z=0):
    """A market stall against the wall on its north side."""
    with m.detail():
        m.box(x0, y, z, x1, y + 46, z + 38, {'top': Tx('wd_plank', .5), '*': 'wd_plank'})
        for i, t in enumerate(('pl_orange', 'pl_yellow', 'gr_grass', 'pl_salmon')): w = (x1 - x0) / 4; m.box(x0 + i * w + 4, y + 4, z + 38, x0 + (i + 1) * w - 4, y + 34, z + 46, {'top': Tx(t, .4), '*': 'wd_dark'})
        for x in (x0 + 2, x1 - 5): m.box(x, y - 16, z, x + 3, y - 13, z + 100, 'wd_dark')
        m.hull([(x, a, b) for x in (x0 - 8, x1 + 8) for a, b in ((y + 50, z + 128), (y + 50, z + 126), (y - 26, z + 102), (y - 26, z + 94))], {'*': Tx(tex, .6)})


def doors(m):
    """The middle: a wall with the double doors, and the arch to the CTs."""
    m.wall('x', -300, -260, 260, 0, 220, 32, {'*': ST}, [(24, 168, 0, 150)])
    with m.detail(): m.arch('x', -300, 96, 144, 102, 150, 34, {'*': ST}, 'tr_trims', rise=46, n=8); m.box(-262, -320, 220, 262, -280, 232, 'tr_trims'); leaf(m, 24, -284, -14, -226); leaf(m, 168, -284, 190, -218)
    m.wall('x', 730, -260, 260, 0, 300, 60, {'*': ST}, [(-130, 130, 0, 190)])
    with m.detail(): m.arch('x', 730, 0, 260, 100, 190, 62, {'*': ST}, 'tr_trims', rise=86, n=12); m.box(-264, 692, 300, 264, 768, 314, 'tr_trims')
    m.car(130, 80, 0, 86, 'red'); m.crate(-225, 560, 0, 64); m.crate(-225, 624, 0, 64, 'bx_green'); m.crate(-225, 590, 64, 48, 'bx_crate16', 12); m.crate(-200, -250, 0, 56, 'bx_crate', 5); m.crate(190, -640, 0, 64); m.crate(190, -575, 0, 52, 'bx_green', 8)
    m.tree(-300, -560, h=300, tex='{tr_gold', cage=False, trunk=9)
    with m.detail(): m.tube(-300, -560, 0, 22, 54, 10, {'side': SM, 'top': 'gr_dirt', '*': 'null'})
    lantern(m, 260, -500, 'w'); lantern(m, 260, 120, 'w'); m.bench(-200, -760); m.sheet((-260, 690), (260, 690), 230, 294, '{lt_string', across=2)


def cafe(m):
    """NOSTALGIA, internet cafe, open all night. Rows of old screens between the middle and B."""
    x0, y0, x1, y1, h = -790, -100, -260, 420, 144; L = {'e': ST, 'w': ST, '*': 'pl_teal'}
    m.wall('y', x1 - 8, y0, y1, 0, h, 16, {'e': SM, '*': 'pl_teal'}, [(50, 170, 0, 112), (230, 380, 40, 104)]); m.wall('y', x0 + 8, y0, y1, 0, h, 16, {'w': SM, '*': 'pl_teal'}, [(240, 360, 0, 112)]); m.box(x0 + 16, y0, 0, x1 - 16, y0 + 12, h, 'pl_teal'); m.box(x0 + 16, y1 - 12, 0, x1 - 16, y1, h, 'pl_teal')
    with m.detail():
        for b in ((x1 - 16, 230, 36, x1 + 4, 380, 40), (x1 - 12, 302, 40, x1 - 6, 308, 104)): m.box(*b, 'wd_dark')
        m.sign(x1, 110, 158, 'e', 'sg_neon', 200, 50, 5); m.sign(x1, 305, 112, 'e', 'sg_cafe', 120, 34, 4); m.sign(x0, 300, 118, 'w', 'sg_neon', 120, 24, 4)
        for x in (-660, -400):
            for y in (0, 210, 360): m.box(x - 40, y - 7, h - 5, x + 40, y + 7, h, {'bot': Tx('lt_white', .5), '*': 'mt_grey'})
    def desk(x, y, n, face):
        """n places side by side along x, the screens look to n or s."""
        d = 1 if face == 'n' else -1
        with m.detail(): m.box(x, y - 17, 25, x + n * 46, y + 17, 28, {'*': Tx('wd_plank', .5)}); [m.box(a - 2, y - 15, 0, a + 2, y + 15, 25, 'wd_dark') for a in (x + 2, x + n * 46 - 2)]
        with m.thing():
            for i in range(n):
                c = x + 23 + i * 46; t = 'pc_game' if (i + int(y)) % 3 == 0 else 'pc_screen'; yy = y - d * 3
                m.hull([(c + a * 12, yy + d * 9, z) for a in (-1, 1) for z in (31, 54)] + [(c + a * 7, yy - d * 11, z) for a in (-1, 1) for z in (33, 48)], {face: one(t), '*': 'pc_case'}); m.box(c - 8, yy - 8, 28, c + 8, yy + 6, 31, 'pc_case'); m.box(c - 9, y + d * 9, 28, c + 9, y + d * 15, 29.5, 'pc_case'); m.box(c + 13, y - 12, 28, c + 20, y + 8, 46, 'pc_case')
        for i in range(n):
            c = x + 23 + i * 46
            if i % 2 == 0:
                with m.thing(): m.box(c - 9, y + d * 34 - 9, 16, c + 9, y + d * 34 + 9, 19, 'mt_dark'); m.box(c - 9, y + d * 44 - 1, 19, c + 9, y + d * 44 + 1, 42, 'mt_dark'); m.box(c - 1.5, y + d * 34 - 1.5, 0, c + 1.5, y + d * 34 + 1.5, 16, 'mt_black')
    desk(-740, -60, 6, 'n'); desk(-700, 120, 5, 's'); desk(-700, 156, 5, 'n'); desk(-560, 385, 4, 's')
    m.box(-400, -50, 0, -380, 20, 42, {'*': Tx('wd_plank', .5)}); m.box(-380, 0, 0, -290, 20, 42, {'*': Tx('wd_plank', .5)}); m.sign(-340, -88, 60, 'n', 'sg_neon', 120, 30, 2)


def shed(m):
    """B: a brick shed of the railway. The roof has open strips, a wagon stands on the track, a platform runs along the back."""
    x0, y0, x1, y1, h = -1800, 550, -950, 1350, 330; B = {'*': 'bk_red'}; G = Tx('gl_factory', .75, wall=True)
    m.wall('x', y0 + 12, x0, x1, 0, h, 24, B, [(-1620, -1430, 0, 170)]); m.box(x0, y1 - 24, 0, x1, y1, h, B); m.box(x0, y0 + 24, 0, x0 + 24, y1 - 24, h, B); m.wall('y', x1 - 12, y0 + 24, y1 - 24, 0, h, 24, B, [(640, 760, 0, 120), (1145, 1275, 0, 130)])
    with m.detail():
        for y in (700, 900, 1100): m.box(x0 + 24, y - 72, 170, x0 + 27, y + 72, 290, {'e': G, '*': 'mt_dark'})
        for x in (-1660, -1360, -1120): m.box(x - 72, y1 - 27, 170, x + 72, y1 - 24, 290, {'s': G, '*': 'mt_dark'})
        m.arch('x', y0 + 12, -1525, 190, 120, 170, 26, B, 'tr_trimg', rise=48, n=8)
    u = x0  # strips of roof and sky in turn
    for a, b in ((x0, -1640), (-1560, -1340), (-1260, -1100), (-1030, x1)): m.box(a, y0, h, b, y1, h + 14, {'bot': Tx('mt_grey', 1), 'top': Tx('rf_metal', 3), '*': 'mt_dark'})
    with m.thing():
        for y in (690, 880, 1070, 1240): m.box(x0 + 24, y - 5, h - 26, x1 - 24, y + 5, h - 2, {'*': 'mt_dark'}); [m.box(x - 3, y - 3, h - 2, x + 3, y + 3, h + 12, 'mt_dark') for x in (-1600, -1300, -1065)]
    # Platform
    m.box(x0 + 24, 1180, 0, -1180, y1 - 24, 48, {'top': 'pv_slab', '*': Tx('co_panel', 1)}); m.stairs(-1180, 1200, -1116, 1326, 0, 48, 'w', 4); m.sign(-1480, y1 - 25, 110, 's', 'sg_depo', 128, 48, 2)
    wagon(m, -1525, 940); rails(m, -1525, 560, 1180)
    m.zone('func_bomb_target', -1660, 760, 0, -1230, 1130, 160); m.sign(x1 - 24, 940, 90, 'w', 'sg_siteb', 72, 72, 2)
    m.crate(-1210, 980, 0, 64); m.crate(-1210, 1046, 0, 64, 'bx_green'); m.crate(-1146, 1000, 0, 64, 'bx_crate16'); m.crate(-1205, 1014, 64, 52, 'bx_crate', 14); m.crate(-1300, 690, 0, 64, 'bx_crate', 6); m.crate(-1740, 660, 0, 64); m.crate(-1740, 726, 0, 64, 'bx_green'); m.barrel(-1030, 840); m.barrel(-1030, 880); m.barrel(-1066, 862, tex='br_green'); m.crate(-1700, 1290, 48, 56); m.crate(-1290, 1296, 48, 56, 'bx_green', 5)
    for x, y in ((-1180, 800), (-1700, 900), (-1400, 1250)): m.point('light', x, y, 250, _light='255 214 160 220')
    with m.thing():
        for x, y in ((-1180, 800), (-1700, 900), (-1400, 1250)): m.box(x - 1, y - 1, 268, x + 1, y + 1, h, 'mt_black'); m.tube(x, y, 256, 268, 18, 10, {'bot': 'lt_warm', '*': 'mt_green'}, r1=5)


def rails(m, x, y0, y1):
    with m.ent('func_illusionary'):
        y = y0 + 12
        while y < y1: m.box(x - 64, y, 0.2, x + 64, y + 14, 2, {'top': 'wd_dark', '*': 'wd_dark'}); y += 46
        for d in (-38, 36): m.box(x + d, y0, 1, x + d + 4, y1, 6, 'mt_grey')


def wagon(m, x, y, l=290, tex='mt_rust', through=True):
    """A goods wagon along y. Its doors stand open, so one can step through."""
    w = 52; a, b = y - l / 2, y + l / 2; T = {'side': Tx(tex, .8), 'bot': 'mt_dark', 'top': 'mt_dark', '*': tex}
    with m.detail():
        m.box(x - w, a, 30, x + w, b, 42, {'top': 'wd_plank', '*': 'mt_dark'}); parts = ((a, y - 46), (y + 46, b)) if through else ((a, b),)
        for p, q in parts: m.box(x - w, p, 42, x + w, q, 148, T)
        m.hull([(x + u, v, z) for v in (a - 5, b + 5) for u, z in ((-w - 4, 148), (w + 4, 148), (-w - 4, 156), (w + 4, 156), (-26, 170), (26, 170))], {'top': Tx('rf_metal', 1), '*': 'mt_dark'})
        for v in (a + 46, b - 46):
            for d in (-40, 40): m.hull([(x + d + e, v + 15 * math.cos(t), 16 + 15 * math.sin(t)) for e in (-3, 3) for t in [i * math.pi / 5 for i in range(10)]], {'*': 'mt_black'})
        if through: [m.box(x + s * (w + 1) - 1.5, y + s2 * 46, 42, x + s * (w + 1) + 1.5, y + s2 * 46 + s2 * 80, 146, {'*': Tx('mt_green', .8)}) for s, s2 in ((-1, 1), (1, -1))]; [m.box(x + s * 66 - 14, y - 30, 0, x + s * 66 + 14, y + 30, 22, 'wd_plank') for s in (-1, 1)]


def yard(m):
    """The railway yard before B, and the covered way into the shed."""
    rails(m, -1525, -1690, 560); wagon(m, -1525, -900, 320, 'mt_blue'); wagon(m, -1525, -300, 290, 'mt_green', False)
    m.box(-1800, 100, 0, -1650, 550, 200, {'*': 'bk_dark'})
    m.box(-1400, 100, 0, -1300, 550, 200, {'*': 'bk_dark'}); m.box(-1300, 180, 0, -950, 550, 200, {'*': 'bk_dark'}); m.box(-1650, 100, 176, -1400, 550, 200, {'bot': 'co_plain', '*': 'bk_dark'})
    m.building(-1800, 100, -950, 550, 1, 'fc_brick', 'fc_brick', 200, 'hip', 'rf_slate', 'tr_trimg', sides='se', plain='bk_red', rise=110)
    mass(m, -2100, 100, -1800, 1650, 2, 'fc_brick', 'e', roof='flat'); m.building(-1800, 1350, -950, 1650, 2, 'fc_brick', 'gf_grey', 0, 'flat', 'rf_slate', 'tr_trimg', sides='s', plain='bk_red')
    with m.detail(): m.arch('x', 108, -1525, 250, 120, 176, 18, {'*': 'bk_red'}, 'tr_trimg', rise=54, n=8); [m.box(-1535, y, 170, -1515, y + 60, 176, {'bot': Tx('lt_warm', .5), '*': 'mt_dark'}) for y in (200, 400)]
    m.crate(-1760, -1400, 0, 64); m.crate(-1760, -1334, 0, 64, 'bx_green'); m.crate(-1756, -1370, 64, 48, 'bx_crate16', 10); m.crate(-1340, -640, 0, 64); m.crate(-1340, -576, 0, 52, 'bx_crate', 9); m.crate(-1760, -560, 0, 64, 'bx_green'); m.barrel(-1330, -1240); m.barrel(-1330, -1204); m.crate(-1750, 60, 0, 64); m.crate(-1346, 30, 0, 64, 'bx_green', 8); m.crate(-1620, 330, 0, 48, 'bx_crate', 4)
    for y in (-1500, -760, -60): lantern(m, -1800, y, 'e')
    lantern(m, -1300, -1050, 'w'); m.sign(-1525, 99, 206, 's', 'sg_depo', 160, 60, 3)


def plaza(m):
    """A: the market place with its arcade and the clock tower."""
    Z = UP; m.box(950, 1230, Z + 190, 1750, 1350, Z + 214, {'bot': 'pl_cream', 'top': Tx('rf_redold', 1.5), '*': 'tr_trims'}); step = 160
    for i in range(5):
        a = 950 + i * step
        with m.detail(): m.arch('x', 1240, a + 80, 128, Z + 112, Z + 190, 20, {'*': ST}, 'tr_trims', rise=62, n=10)
        for b in ((a, a + 16), (a + step - 16, a + step)): m.box(b[0], 1230, Z + 112, b[1], 1250, Z + 190, {'*': ST})
        if i: m.tube(a, 1240, Z, Z + 112, 13, 10, {'*': Tx(SM, .5)}); m.box(a - 17, 1223, Z, a + 17, 1257, Z + 10, 'tr_trims'); m.box(a - 17, 1223, Z + 102, a + 17, 1257, Z + 112, 'tr_trims')
    m.box(950, 1230, Z, 966, 1250, Z + 112, {'*': ST}); m.box(1734, 1230, Z, 1750, 1250, Z + 112, {'*': ST})
    mass(m, 950, 1350, 1280, 1650, 2, 'fc_sandarch', 's', Z, roof='hip', rise=90); mass(m, 1520, 1350, 1750, 1650, 2, 'fc_sand', 's', Z, roof='flat')
    # The tower
    m.box(1280, 1350, 0, 1520, 1590, 760, {'*': ST}); t = {'side': one('ob_clock'), '*': 'tr_trims'}
    with m.detail():
        for z in (430, 590, 760): m.ring(1280, 1350, 1520, 1590, z, z + 16, 10, 'tr_trims')
        m.box(1340, 1345, 620, 1460, 1350, 740, {'s': one('ob_clock'), '*': 'wd_dark'}); m.box(1275, 1410, 620, 1280, 1530, 740, {'w': one('ob_clock'), '*': 'wd_dark'}); m.box(1520, 1410, 620, 1525, 1530, 740, {'e': one('ob_clock'), '*': 'wd_dark'})
        for a in (1290, 1482):
            for b in (1360, 1552): m.box(a, b, 776, a + 28, b + 28, 900, {'*': SM})
        m.tube(1400, 1470, 800, 850, 40, 10, 'mt_bronze', r1=18)
    m.box(1276, 1346, 900, 1524, 1594, 916, {'*': 'tr_trims'}); m.hull([(1400 + a * 136, 1470 + b * 136, 916) for a in (-1, 1) for b in (-1, 1)] + [(1400, 1470, 1090)], {'top': 'rf_redold', 'side': 'rf_redold', '*': 'tr_trims'})
    m.sign(1400, 1349, Z + 230, 's', 'sg_sitea', 84, 84, 2); m.zone('func_bomb_target', 1130, 760, Z, 1560, 1120, Z + 130)
    # The well, stalls, crates and shade
    n = 10; P = lambda k, r: (1350 + math.cos(k * 2 * math.pi / n) * r, 880 + math.sin(k * 2 * math.pi / n) * r)
    with m.detail():
        for k in range(n): m.prism([P(k, 58), P(k + 1, 58), P(k + 1, 42), P(k, 42)], Z, Z + 40, {'top': 'tr_trims', '*': SM})
        m.tube(1350, 880, Z, Z + 6, 43, n, {'top': 'mt_black', '*': 'null'}); [m.box(x - 3, 877, Z + 40, x + 3, 883, Z + 118, 'wd_dark') for x in (1300, 1400)]; m.hull([(x, y, z) for x in (1290, 1410) for y, z in ((840, Z + 116), (920, Z + 116), (880, Z + 146))], 'rf_redold')
    m.crate(1130, 1010, Z, 64); m.crate(1130, 1076, Z, 64, 'bx_green'); m.crate(1134, 1040, Z + 64, 48, 'bx_crate16', 11); m.crate(1560, 1060, Z, 64, 'bx_crate', 5); m.crate(1620, 800, Z, 64, 'bx_green'); m.crate(1686, 806, Z, 64); m.crate(1640, 800, Z + 64, 44, 'bx_crate', 16); m.crate(1160, 720, Z, 56, 'bx_crate', 12)
    with m.detail(): m.box(1420, 660, Z, 1436, 790, Z + 46, {'*': SM, 'top': 'tr_trims'}); m.box(1000, 880, Z, 1016, 1010, Z + 46, {'*': SM, 'top': 'tr_trims'})
    m.umbrella(1680, 1150, Z, 'aw_orng'); m.planter(990, 630, Z); m.planter(1400, 630, Z)
    for x, y in ((1690, 960), (1010, 1180)): m.tree(x, y, Z, 260, '{tr_gold', cage=False, trunk=8)
    for x in (1030, 1350, 1670): lantern(m, x, 1350, 's', Z)
    lantern(m, 1200, 600, 'n', Z); lantern(m, 1750, 860, 'w', Z); m.sheet((1752 - 4, 980), (1752 - 4, 1140), Z + 30, Z + 270, '{pl_ivy', across=1); m.sheet((1130, 602), (1290, 602), Z + 10, Z + 240, '{pl_ivy', across=1)


CAMS = dict(A=(980, 640, 175, 42, 10, 95), A_arcade=(1720, 1290, 165, 190, -2, 90), long=(1600, -1250, 70, 90, 6, 90), mid=(-330, -780, 70, 52, 8, 95), cafe=(-300, 110, 62, 165, -4, 95), B=(-1000, 700, 66, 150, 8, 95), yard=(-1700, -1600, 70, 72, 6, 90), mid_ct=(0, 850, 66, 268, 2, 90), ct=(0, 1000, 90, 90, 8, 95), terrace=(460, 440, 170, -10, 0, 95), high=(-300, -2000, 1000, 70, -28, 85))
