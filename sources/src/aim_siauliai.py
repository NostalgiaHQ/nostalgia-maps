"""aim_siauliai: a stretch of the Vilniaus boulevard at dusk. The cover is the same for both sides, turned half around the fountain."""
import math
from mapkit import Tx, F, one
from siauliai_parts import pelicans, rooster_clock, cathedral

TITLE, SKY, SPAN = 'aim_siauliai: the boulevard at dusk', 'siau_dusk', (-1700, -1000, 2900, 1000)
CUT, SITES = 130, {}
BRIEF = """aim_siauliai - Siauliai, Lithuania

The Vilniaus boulevard on an autumn evening, with the fountain of the pelicans,
the clock with the rooster and the cathedral over the roofs.

Take a gun from the ground and hold your side of the fountain.
The cover is the same for both teams.
"""


def build(m):
    X, Y = 1216, 416
    m.shell(-1760, -1024, 3200, 1536, -64, 1700)
    m.ground([(-1760, -1024, 3200, 1536, 0, 'rd_asphalt'), (-X, -Y, X, Y, 0, Tx('pv_red', .5)), (-X, -144, X, 144, 0, 'pv_grey'), (-X, 144, X, 160, 0, Tx('pv_drain', .5)), (-X, -160, X, -144, 0, Tx('pv_drain', .5)),
              (-X - 300, -Y, -X, Y, 0, 'pv_cobble'), (X, -Y, X + 300, Y, 0, 'pv_cobble')])
    north = [(-1216, -800, 3, 'fc_cream', ['sn_kavine', 'sn_batai'], 'hip', 'rf_red'), (-800, -416, 2, 'fc_salmon', ['sn_gele', 'sn_duona'], 'flat', None), (-416, 64, 3, 'fc_orange', ['sn_knyg', 'sn_kavine'], 'hip', 'rf_red'),
             (64, 480, 2, 'fc_grey', ['sn_vaist', 'sn_batai'], 'flat', None), (480, 832, 3, 'fc_yellow', ['sn_duona', 'sn_gele'], 'hip', 'rf_redold'), (832, 1216, 3, 'fc_beige', ['sn_muz', 'sn_kavine'], 'hip', 'rf_red')]
    south = [(-1216, -832, 3, 'fc_rose', ['sn_vaist', 'sn_knyg'], 'hip', 'rf_red'), (-832, -448, 3, 'fc_cream2', ['sn_duona', 'sn_batai'], 'hip', 'rf_redold'), (-448, 0, 2, 'fc_brick', ['sn_kavine', 'sn_muz'], 'flat', None),
             (0, 416, 3, 'fc_beige', ['sn_gele', 'sn_vaist'], 'hip', 'rf_red'), (416, 800, 2, 'fc_white', ['sn_batai', 'sn_knyg'], 'flat', None), (800, 1216, 3, 'fc_orange', ['sn_duona', 'sn_kavine'], 'hip', 'rf_red')]
    for row, y0, y1, s in ((north, Y, Y + 288, 's'), (south, -Y - 288, -Y, 'n')):
        for i, (a, b, fl, wall, shops, roof, rt) in enumerate(row):
            m.building(a, y0, b, y1, fl, wall, 'gf_cream', roof=roof, rooftex=rt or 'rf_tar', sides=s, shops={s: shops}, balconies=s if i % 2 == 0 else '')
            if i % 2: w = (b - a) / 2; m.awning(a + 14, y0, a + w - 14, y1, 128, s, ('aw_red', 'aw_blue', 'aw_orng')[i % 3])
    # The ends: a house across the boulevard on each side
    m.building(-X - 560, -Y - 288, -X - 256, Y + 288, 3, 'fc_salmon', 'gf_orange', sides='e', shops={'e': ['sn_knyg', 'sn_duona', 'sn_kavine', 'sn_gele']}, balconies='e', trim='tr_trimw')
    m.building(X + 256, -Y - 288, X + 560, Y + 288, 2, 'fc_beige', 'gf_cream', sides='w', shops={'w': ['sn_vaist', 'sn_batai', 'sn_muz', 'sn_duona']}, balconies='w')
    for s in (-1, 1):  # the gaps beside them
        for x0, x1 in ((-X - 256, -X), (X, X + 256)): m.building(x0, s * (Y + 144) - 144, x1, s * (Y + 144) + 144, 2, 'fc_grey', 'gf_grey', sides='ns', roof='flat')
    cathedral(m, 2000, 640)
    pelicans(m, 0, 0)
    for s in (-1, 1):
        # Long flower beds in the middle: full cover when ducked, head out when standing
        for y, l in ((-96, 88), (70, 72)):
            with m.detail(): m.box(s * 430 - 20, s * y - l / 2, 0, s * 430 + 20, s * y + l / 2, 46, {'side': Tx('st_granite', .7), 'top': Tx('gr_grass', .5), '*': 'null'})
            for k in (-1, 0, 1): m.leaves(s * 430, s * y + k * l * .3, 46, 34, 28, '{tr_green', stem=.25, turn=k)
        # A newspaper kiosk on one side, a van on the other
        kx, ky = s * 640, s * 286
        m.box(kx - 62, ky - 48, 0, kx + 62, ky + 48, 104, {'side': Tx('mt_green', .5), '*': 'mt_green'})
        with m.detail():
            m.box(kx - 74, ky - 60, 104, kx + 74, ky + 60, 114, {'side': Tx('tr_trimw', .3), 'top': 'rf_metal', 'bot': 'tr_trimw'}); m.sign(kx, ky - s * 48, 42, 's' if s > 0 else 'n', 'sn_knyg', 108, 58, 2)
        m.car(s * 760, -s * 300, heading=0 if s > 0 else 180, colour='white', van=True)
        # Crates and a low wall near the spawn
        m.crate(s * 930, s * 60, 0, 64); m.crate(s * 930, s * 124, 0, 64); m.crate(s * 930, s * 96, 64, 48, 'bx_crate16', 12); m.crate(s * 880, -s * 150, 0, 52, 'bx_green', 20)
        m.barrel(s * 250, s * 330); m.barrel(s * 250, s * 368); m.barrel(s * 218, s * 350)
        m.umbrella(s * 300, -s * 320, tex='aw_orng'); m.umbrella(s * 440, -s * 335, tex='aw_red')
        with m.detail(): m.box(s * 232 - 3, -s * 408, 0, s * 232 + 3, -s * 236, 40, {'side': Tx('wd_plank', .5), '*': 'wd_plank'})
        m.bench(s * 590, -s * 200); m.bench(s * 180, s * 214)
        for x in (150, 530, 1010):
            m.lamp(s * x, 178, to='s', lit=True, light='255 196 122 260'); m.lamp(s * x, -178, to='n', lit=True, light='255 196 122 260')
        for x in (330, 760, 1120): m.tree(s * x, 232 if x != 760 else 200, h=230, tex='{tr_gold'); m.tree(s * x, -232 if x != 760 else -200, h=230, tex='{tr_gold')
        for x in (90,): m.planter(s * x, s * 232, r=24); m.planter(s * x, -s * 232, r=24)
        for x in (270, 690): m.sheet((s * x, -Y), (s * x, Y), 270, 400, '{lt_string', across=3)
        # Spawns and the guns on the ground
        m.spawns('CT' if s > 0 else 'T', *((1030, -320, 1200, 320) if s > 0 else (-1200, -320, -1030, 320)), 2, 10, 0, 180 if s > 0 else 0)
        for i, (item, n) in enumerate(((4, 4), (6, 4), (10, 2), (15, 2), (17, 4))):
            for k in range(2): m.point('armoury_entity', s * 1000, s * (-250 + i * 125 + k * 42), 20, item=item, count=n, angles='0 %d 0' % (180 if s > 0 else 0))
    rooster_clock(m, X + 190, 250); m.tree(-X - 190, -250, h=260, tex='{tr_gold'); m.tree(-X - 190, 250, h=260, tex='{tr_gold')
    m.sign(-416 + 70, Y, 150, 's', 'sg_vilniaus', 72, 18); m.sign(416 - 70, -Y, 150, 'n', 'sg_vilniaus', 72, 18)
    # Nobody climbs on awnings or roofs
    for s in (-1, 1): m.block(-X, s * (Y - 50) if s > 0 else -Y, X, Y if s > 0 else -Y + 50, 150, 900)
    m.point('light_environment', 0, 0, 500, angles='0 10 0', pitch='-22', _light='255 172 118 190', _diffuse_light='150 150 205 190')
    m.point('info_texlights', 0, 0, 520, lt_warm='255 200 130 2500', **{'sn_' + k: '255 190 110 420' for k in ('kavine', 'vaist', 'knyg', 'duona', 'gele', 'batai', 'muz')})
CAMS = dict(boulevard=(-1000, 60, 90, 0, 0, 90), fountain=(-330, -190, 70, 28, 3, 90), clock=(900, -20, 64, 12, 12, 90), side=(560, -370, 60, 120, 6, 90), high=(-1150, -380, 420, 22, -18, 90))
