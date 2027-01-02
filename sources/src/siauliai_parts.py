"""Places of Siauliai, built after photos on Wikimedia Commons and the plan of OpenStreetMap."""
import math
from mapkit import Tx, F, one


def cathedral(m, x, y, z=0, s=1.):
    """St. Peter and St. Paul. x, y: the middle of the front, which looks west."""
    W = Tx('ch_white', 1); R = {'top': 'rf_red', 'side': 'rf_red', 'bot': 'tr_trimw'}; q = lambda v: v * s
    def box(a, b, c, d, e, f, t): m.box(x + q(a), y + q(b), z + q(c), x + q(d), y + q(e), z + q(f), t)
    win = Tx('ch_window', 1.4 * s, wall=True); fr = Tx('ch_frieze', .9, wall=True)
    box(150, -190, 0, 900, 190, 120, W); box(150, -190, 120, 900, 190, 390, {'n': win, 's': win, '*': W}); box(150, -190, 390, 900, 190, 448, {'n': fr, 's': fr, '*': W})
    m.hull([(x + q(a), y + q(b), z + q(c)) for a in (140, 900) for b, c in ((-206, 448), (206, 448), (0, 690))], {**R, 'w': W, 'e': W})
    box(470, -270, 0, 690, 270, 400, {'n': win, 's': win, '*': W})
    m.hull([(x + q(a), y + q(b), z + q(c)) for b in (-282, 282) for a, c in ((456, 400), (704, 400), (580, 610))], {**R, 'n': W, 's': W})
    m.tube(x + q(900), y, z, z + q(430), q(170), 12, {'side': W, '*': 'null'}); m.tube(x + q(900), y, z + q(430), z + q(600), q(184), 12, {'side': 'rf_red', 'top': 'rf_red', '*': 'tr_trimw'}, r1=0)
    # The tower: a square foot, then three tiers of eight sides and the tall dark helmet
    box(0, -95, 0, 190, 95, 540, W)
    c = x + q(95)
    with m.deco():
        for h in (300, 420, 540): m.ring(x, y - q(95), x + q(190), y + q(95), z + q(h), z + q(h + 14), 8, 'tr_trimw')
        for yy in (-112, 112): m.tube(x + q(14), y + q(yy), z, z + q(250), q(30), 8, {'side': W, '*': 'null'}); m.tube(x + q(14), y + q(yy), z + q(250), z + q(350), q(36), 8, {'*': 'ch_spire'}, r1=0)
    h, r = 554, 92
    for i, (hh, t) in enumerate(((170, 'ch_belfry'), (160, 'ch_belfry'), (110, 'ch_belfry'))):
        m.tube(c, y, z + q(h), z + q(h + hh), q(r), 8, {'side': Tx(t, 1, wall=True, across=1), '*': W}); m.tube(c, y, z + q(h + hh), z + q(h + hh + 14), q(r + 9), 8, {'*': Tx('tr_trimw', .5)}); h += hh + 14; r -= 9
    m.tube(c, y, z + q(h), z + q(h + 70), q(r + 6), 8, {'*': 'ch_spire'}, r1=q(40)); m.tube(c, y, z + q(h + 70), z + q(h + 360), q(40), 8, {'*': 'ch_spire'}, r1=q(3))
    with m.deco(): m.tube(c, y, z + q(h + 352), z + q(h + 372), q(9), 8, 'mt_gold'); m.box(c - 2, y - 2, z + q(h + 370), c + 2, y + 2, z + q(h + 420), 'mt_gold'); m.box(c - 2, y - 14, z + q(h + 396), c + 2, y + 14, z + q(h + 400), 'mt_gold')
    # The gate in front
    with m.detail():
        m.sign(x - 1, y, z, 'w', 'dr_dark', 72, 120, 4)
        for yy in (-54, 54): m.box(x - 22, y + yy - 14, z, x, y + yy + 14, z + 150, W)
        m.hull([(x + a, y + b, z + c) for a in (-26, 0) for b, c in ((-74, 150), (74, 150), (0, 205))], W)
        for k in (-1, 1): m.hull([(x + a, y + k * b, z + c) for a in (-40, 0) for b, c in ((84, 142.6), (0, 205), (84, 151), (0, 213.4))], {'top': 'rf_red', '*': 'tr_trimw'})


def white_wall(m, x0, y0, x1, y1, z=0, h=72):
    """The low white wall with a tiled top around the churchyard, along x or y."""
    m.box(x0, y0, z, x1, y1, z + h, {'*': 'ch_white'})
    with m.detail():
        if x1 - x0 > y1 - y0: m.hull([(x, y, w) for x in (x0, x1) for y, w in ((y0 - 5, z + h), (y1 + 5, z + h), ((y0 + y1) / 2, z + h + 12))], {'*': 'rf_red', 'bot': 'tr_trimw'})
        else: m.hull([(x, y, w) for y in (y0, y1) for x, w in ((x0 - 5, z + h), (x1 + 5, z + h), ((x0 + x1) / 2, z + h + 12))], {'*': 'rf_red', 'bot': 'tr_trimw'})


def rooster_clock(m, x, y, z=0):
    """Gaidziu laikrodis: a concrete post, a dark wooden head with a clock on every side and the rooster on top."""
    with m.detail():
        m.tube(x, y, z, z + 10, 62, 8, {'side': 'st_plinth', 'top': Tx('pv_cobble', .5), '*': 'null'})
        m.hull([(x + a * k, y + b * k, w) for k, w in ((21, z + 10), (17, z + 210)) for a in (-1, 1) for b in (-1, 1)], 'co_plain')
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): m.box(x + a * 20 - 4, y + b * 20 - 4, z + 120, x + a * 20 + 4, y + b * 20 + 4, z + 212, 'wd_dark'); m.box(x + a * 23 - 7, y + b * 23 - 7, z + 92, x + a * 23 + 7, y + b * 23 + 7, z + 110, 'mt_bronze')
        m.box(x - 26, y - 26, z + 210, x + 26, y + 26, z + 224, 'wd_dark'); m.box(x - 30, y - 30, z + 224, x + 30, y + 30, z + 284, {'side': one('ob_clock'), '*': 'wd_dark'})
        for a in (-1, 1):
            for b in (-1, 1): m.box(x + a * 32 - 5, y + b * 32 - 5, z + 218, x + a * 32 + 5, y + b * 32 + 5, z + 290, 'wd_dark')
        m.box(x - 42, y - 42, z + 290, x + 42, y + 42, z + 300, 'wd_dark'); m.hull([(x + a * k, y + b * k, w) for k, w in ((36, z + 300), (10, z + 322)) for a in (-1, 1) for b in (-1, 1)], 'rf_slate')
        m.box(x - 1.5, y - 1.5, z + 322, x + 1.5, y + 1.5, z + 336, 'mt_black'); rooster(m, x, y, z + 334)


def rooster(m, x, y, z):
    s = lambda p, d=5: m.hull([(x + a, y + k, z + b) for a, b in p for k in (-d / 2, d / 2)], 'mt_bronze')
    s([(-14, 10), (10, 6), (16, 16), (4, 22), (-12, 20)], 12); s([(8, 14), (16, 14), (17, 32), (11, 34)], 7); s([(17, 27), (24, 29), (17, 31)], 3); s([(9, 32), (18, 31), (16, 40), (10, 39)], 2)
    for k in range(4): s([(-10, 14 + k * 2), (-28 - k * 2, 18 + k * 9), (-24, 24 + k * 9), (-8, 20)], 3)


def pelicans(m, x, y, z=0, r=112):
    """The fountain with the pelicans at the corner of Tilzes street: a round pool, a stone and bronze birds."""
    n = 12; a = [(i + .5) / n * 2 * math.pi for i in range(n)]; P = lambda k, rr: (x + math.cos(a[k % n]) * rr, y + math.sin(a[k % n]) * rr)
    with m.detail():
        for k in range(n): m.prism([P(k, r), P(k + 1, r), P(k + 1, r - 18), P(k, r - 18)], z, z + 34, {'top': Tx('st_granite', .7), '*': 'st_granite'})
        m.tube(x, y, z, z + 3, r - 17, n, {'top': 'pv_greydk', '*': 'null'})
        m.tube(x, y, z + 3, z + 62, 46, 8, {'*': 'st_granite'}, r1=34)
        for t in (0, 2.09, 4.19):
            bx, by = x + 17 * math.cos(t), y + 17 * math.sin(t); c, s = math.cos(t), math.sin(t)
            f = lambda pts, d: m.hull([(bx + u * c - v * s, by + u * s + v * c, z + 62 + w) for u, w in pts for v in (-d / 2, d / 2)], 'mt_bronze')
            f([(-9, 10), (6, 6), (11, 20), (4, 30), (-8, 26)], 15); f([(3, 26), (9, 24), (12, 50), (6, 52)], 5); f([(6, 46), (14, 46), (12, 54), (6, 54)], 8); f([(12, 50), (34, 32), (30, 30), (12, 45)], 4); f([(-2, 0), (3, 0), (3, 10), (-2, 10)], 4)
    with m.ent('func_illusionary', rendermode=2, renderamt=150, skin=-3): m.tube(x, y, z + 20, z + 24, r - 18, n, {'top': '!water', '*': 'null'})


def court(m, x0, y0, x1, y1, z=0, side='s'):
    """A white public building with a pediment in the middle, like the court on the boulevard."""
    top = m.building(x0, y0, x1, y1, 1, 'fc_white', 'gf_grey', z, 'hip', 'rf_slate', sides=side, plain='pl_white', rise=70); c = (x0 + x1) / 2; yy = y0 if side == 's' else y1; d = -1 if side == 's' else 1
    with m.detail():
        m.box(c - 150, yy, z, c + 150, yy + d * 14, top, {side: F('fc_white'), '*': 'pl_white'})
        for k in range(5): m.tube(c - 132 + k * 66, yy + d * 22, z, top - 14, 8, 10, {'*': 'pl_white'})
        m.box(c - 160, yy, top - 14, c + 160, yy + d * 34, top + 6, Tx('tr_trimw', .6)); m.hull([(x, y, w) for y in (yy, yy + d * 34) for x, w in ((c - 166, top + 6), (c + 166, top + 6), (c, top + 92))], {'top': 'rf_slate', 'side': 'pl_white', '*': 'pl_white'})
    return top
