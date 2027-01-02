# The things that stand in the streets, each a small model of our own. People here are 72 units tall, so these are built at about 40 units to a metre.
#   props.all() gives name: (Mesh, boxes that stop people and bullets [(x0, y0, z0, x1, y1, z1)])
import math, random
from mesh import Mesh, add, unit, sub
def tree(seed, leaf, height, crown, cards, trunk=11, low=.3, squash=.8):
    R = random.Random(seed); m = Mesh(); z0 = height * low; top = (R.uniform(-14, 14), R.uniform(-14, 14), height * .62)
    m.tube('bark', (0, 0, -24), (top[0] * .3, top[1] * .3, z0), trunk * 1.25, trunk * .85, 7, 2, 2); m.tube('bark', (top[0] * .3, top[1] * .3, z0), top, trunk * .85, trunk * .35, 5, 2, 2)
    c = (top[0] * .6, top[1] * .6, height - crown * squash)
    for i in range(4): a = i * 1.57 + R.uniform(-.4, .4); m.tube('bark', (top[0] * .3, top[1] * .3, z0 + R.uniform(-4, height * .12)), (c[0] + math.cos(a) * crown * .6, c[1] + math.sin(a) * crown * .6, c[2] + R.uniform(-.2, .25) * crown), trunk * .5, 2, 4, 1, 2)
    nm = lambda p: unit((p[0] - c[0], p[1] - c[1], (p[2] - c[2]) * 1.2))
    for i in range(cards):   # spread evenly over a ball, a third of them deeper inside
        h = 1 - 2 * (i + .5) / cards; r = math.sqrt(1 - h * h); a = i * 2.39996 + R.uniform(-.2, .2); k = crown * (R.uniform(.62, .74) if i % 3 else R.uniform(.2, .45)); d = (r * math.cos(a), r * math.sin(a), h)
        p = (c[0] + d[0] * k, c[1] + d[1] * k, c[2] + d[2] * k * squash); t = R.uniform(0, 3.14); s = crown * R.uniform(.44, .56)
        right = (-math.sin(a + R.uniform(-.7, .7)), math.cos(a + R.uniform(-.7, .7)), R.uniform(-.25, .25)); right = unit(right); up = unit((R.uniform(-.35, .35) - d[0] * h * .6, R.uniform(-.35, .35) - d[1] * h * .6, 1)); m.card(leaf, p, tuple(x * s for x in right), tuple(x * s for x in up), nm)
    return m, [(-trunk * .9, -trunk * .9, -24, trunk * .9, trunk * .9, z0 + height * .2)]
def fir(height=420):
    m = Mesh(); m.tube('bark', (0, 0, -24), (0, 0, height * .5), 9, 5, 6, 1, 2)
    for k in range(7):
        z, r = height * (.12 + .12 * k), 96 * (1 - k / 7.6)
        for i in range(5): a = i * 1.257 + k * .6; d = (math.cos(a), math.sin(a), 0); m.card('leaf_fir', (d[0] * r * .5, d[1] * r * .5, z + r * .2), (-d[1] * r * .62, d[0] * r * .62, 0), (d[0] * r * .55, d[1] * r * .55, -r * .42), lambda p: unit((p[0], p[1], 40)))
    m.card('leaf_fir', (0, 0, height * .9), (26, 0, 0), (0, 0, 46), lambda p: unit((p[0], p[1], 40))); return m, [(-9, -9, -24, 9, 9, 150)]
def young():
    """A young street tree in an iron guard, as on the boulevard."""
    m, _ = tree(31, 'leaf_lime', 210, 62, 12, 4, .45, .95); 
    for i in range(6): a = i * 1.047; x, y = 15 * math.cos(a), 15 * math.sin(a); m.tube('iron', (x, y, 0), (x * .8, y * .8, 74), 1.1, 1.1, 3)
    for z in (20, 50, 73): r = 15 * (1 - .2 * z / 74); [m.tube('iron', (r * math.cos(i * 1.047), r * math.sin(i * 1.047), z), (r * math.cos(i * 1.047 + 1.047), r * math.sin(i * 1.047 + 1.047), z), 1, 1, 3) for i in range(6)]
    m.box('iron', -24, -24, -2, 24, 24, 1.5, 48); return m, [(-9, -9, 0, 9, 9, 100)]
def juniper():
    m = Mesh(); R = random.Random(5)
    for i in range(11): a = i * 2.4; r = 34 * math.sqrt(i / 11); m.card('leaf_fir', (r * math.cos(a), r * math.sin(a), 20 - r * .15), (34 * math.cos(a + 1.4), 34 * math.sin(a + 1.4), 0), (R.uniform(-9, 9), R.uniform(-9, 9), 26), lambda p: unit((p[0], p[1], p[2] + 10)))
    return m, []
def lamp(arms=1, height=208):
    m = Mesh(); m.lathe('iron', [(8, -8), (8, 10), (4.5, 18), (3, height)], 6)
    for k in range(arms):
        s = 1 - 2 * k; m.tube('iron', (0, 0, height - 3), (s * 34, 0, height + 6), 1.8, 1.5, 4); m.box('iron', min(s * 24, s * 52), -7, height + 5, max(s * 24, s * 52), 7, height + 10, 32); z = height + 4.9; a, b = sorted((s * 27, s * 49)); m.quad('lampglass', (a, 5, z), (b, 5, z), (b, -5, z), (a, -5, z))
    return m, [(-4, -4, 0, 4, 4, height)]
def parklamp():
    m = Mesh(); m.lathe('iron', [(7, -4), (3.4, 12), (2.6, 143)], 5); m.lathe('lampglass', [(6, 143), (11, 158), (7, 171)], 6); m.lathe('iron', [(13, 170), (0, 180)], 6); return m, [(-4, -4, 0, 4, 4, 150)]
def bench(back=True):
    m = Mesh()
    for x in (-32, 32): m.box('iron', x - 2, -10, -4, x + 2, 11, 17, 32); back and m.box('iron', x - 2, 9, 17, x + 2, 12, 36, 32)
    m.box('wood', -40, -10, 17, 40, 8, 19.5, 64, bottom=True)
    if back: [m.quad('wood', (-40 * s, 9, z), (40 * s, 9, z), (40 * s, 9, z + 11), (-40 * s, 9, z + 11), 1.2, .35) for s in (1, -1) for z in (24,)]
    return m, [(-40, -10, 0, 40, 11, 19)] + ([(-40, 7, 19, 40, 12, 37)] if back else [])
def bin_(): m = Mesh(); m.lathe('wood', [(8, 0), (9.5, 27)], 6, 3); m.lathe('iron', [(10.5, 27), (10.5, 31), (0, 32)], 6); return m, [(-8, -8, 0, 8, 8, 30)]
def planter(l, w, h, plant='hedge', high=16):
    """A granite trough with greenery: l along x. Real cover."""
    m = Mesh(); a, b = l / 2, w / 2; m.box('granite', -a, -b, -24, a, b, h, 96, top=False)
    for x0, y0, x1, y1 in ((-a - 2, -b - 2, a + 2, -b + 5), (-a - 2, b - 5, a + 2, b + 2), (-a - 2, -b + 5, -a + 5, b - 5), (a - 5, -b + 5, a + 2, b - 5)): m.box('granite', x0, y0, h - 5, x1, y1, h, 96, bottom=True)
    if plant == 'hedge': m.box('hedge', -a + 6, -b + 6, h - 8, a - 6, b - 6, h + high, 72)
    else:
        m.quad('grass', (-a, -b, h - 4), (a, -b, h - 4), (a, b, h - 4), (-a, b, h - 4), l / 96, w / 96); n = max(1, round(l / 30)); k = max(1, round(w / 30))
        for i in range(n):
            for j in range(k): x, y = -a + (i + .5) * l / n, -b + (j + .5) * w / k; [m.card('flower', (x, y, h + 6), (19 * math.cos(t), 19 * math.sin(t), 0), (0, 0, 15), lambda p: (0, 0, 1)) for t in (.4 + i, 1.97 + i)]
    return m, [(-a, -b, -24, a, b, h + (high if plant == 'hedge' else 0))]
def hedge(l, w=30, h=46): m = Mesh(); m.box('hedge', -l / 2, -w / 2, -12, l / 2, w / 2, h, 72); return m, [(-l / 2, -w / 2, -12, l / 2, w / 2, h)]
def car(paint, estate=False):
    """A parked car of no make, 4.3 m long, nose to +x."""
    m = Mesh(); W = 35; side = [(-88, 14), (88, 14), (90, 30), (84, 37), (46, 42), (-88, 42 if estate else 43), (-91, 28)]
    for s in (-1, 1): p = [(x, s * W, z) for x, z in side]; m.poly(paint, p if s < 0 else p[::-1], [(x / 64, z / 64) for x, z in (side if s < 0 else side[::-1])])
    for (xa, za), (xb, zb) in zip(side[1:], side[2:] + side[:1]): m.quad(paint, (xa, -W, za), (xa, W, za), (xb, W, zb), (xb, -W, zb))
    m.quad('rubber', (-88, W, 14), (88, W, 14), (88, -W, 14), (-88, -W, 14))
    k, t = W - 2, W - 8; A, B, C, D = (44, 41), (17, 61), (-62 if estate else -42, 61), (-88 if estate else -74, 42)
    m.quad('glass', (A[0], -k, A[1]), (A[0], k, A[1]), (B[0], t, B[1]), (B[0], -t, B[1])); m.quad(paint, (B[0], -t, B[1]), (B[0], t, B[1]), (C[0], t, C[1]), (C[0], -t, C[1])); m.quad('glass', (C[0], -t, C[1]), (C[0], t, C[1]), (D[0], k, D[1]), (D[0], -k, D[1]))
    for s in (-1, 1): p = [(D[0], s * k, D[1]), (A[0], s * k, A[1]), (B[0], s * t, B[1]), (C[0], s * t, C[1])]; m.poly('glass', p if s < 0 else p[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)]); q = [(-20, s * (k + .4), 41), (-15, s * (k + .4), 41), (-15, s * (t + .5), 61), (-20, s * (t + .5), 61)]; m.poly(paint, q if s < 0 else q[::-1], [(0, 0), (.1, 0), (.1, .1), (0, .1)])
    for x in (-58, 58):
        for s in (-1, 1): o = s * (W + 1); r = [(x + k * math.cos(i * math.pi / 4) , o + (s * .4 if k < 10 else 0), 14 + k * math.sin(i * math.pi / 4)) for k in (14, 8) for i in range(8)]; [m.poly(c, q if s < 0 else q[::-1], [(i * .1, i * i * .01) for i in range(8)]) for c, q in (('rubber', r[:8]), ('car_grey', r[8:]))]
    for s in (-1, 1): m.box('lampglass', 88, s * 26 - 6, 28, 90.6, s * 26 + 6, 34, 16); m.box('car_red', -91.4, s * 27 - 5, 29, -89, s * 27 + 5, 37, 16)
    return m, [(-88, -W, 0, 88, W, 42), (-66 if estate else -58, -t, 42, 28, t, 60)]
def bus():
    m = Mesh(); L, W, H = 230, 50, 124
    m.box('car_blue', -L, -W, 14, L, W, 52, 64, top=False); m.box('glass', -L + 1, -W + 1, 52, L - 1, W - 1, 100, 64, top=False); m.box('car_blue', -L, -W, 100, L, W, H, 64)
    for x in range(-L, L + 1, 92): [m.box('car_blue', max(-L, x - 4), s * W - .5, 52, min(L, x + 4), s * W + .5, 100, 64) for s in (-1, 1)]
    for x in (-130, 150): [m.tube('rubber', (x, s * (W - 12), 19), (x, s * (W + 1), 19), 19, 19, 10, cap=True) for s in (-1, 1)]
    for s in (-1, 1): m.box('lampglass', L, s * 36 - 8, 26, L + 2, s * 36 + 8, 36, 16)
    m.box('car_white', -L - .6, -W - .6, 40, L + .6, W + .6, 46, 64, top=False); return m, [(-L, -W, 0, L, W, H)]
def kiosk():
    m = Mesh(); m.box('granite', -62, -44, -24, 62, 44, 6, 96); m.box('car_white', -58, -40, 6, 58, 40, 40, 64, top=False); m.box('glass', -57, -39, 40, 57, 39, 82, 64, top=False); m.box('car_white', -58, -40, 82, 58, 40, 96, 64, top=False); m.box('car_blue', -68, -54, 96, 68, 50, 104, 64, bottom=True)
    for x in (-58, 54): [m.box('car_white', x, y, 40, x + 4, y + 4, 82, 32) for y in (-40, 36)]
    return m, [(-62, -44, -24, 62, 44, 104)]
def stop():
    """A bus stop's shelter, open to the front (-y)."""
    m = Mesh()
    for x in (-78, 0, 78): m.tube('iron', (x, 20, 0), (x, 20, 104), 2.5, 2.5, 5)
    for x in (-78, 78): m.tube('iron', (x, -24, 0), (x, -24, 104), 2.5, 2.5, 5)
    m.box('iron', -86, -34, 102, 86, 28, 107, 64, bottom=True); m.box('glass', -76, 18.5, 14, 76, 20, 92, 64, bottom=True); m.box('wood', -50, 2, 17, 50, 16, 20, 64, bottom=True); [m.box('iron', x - 2, 4, 0, x + 2, 14, 17, 32) for x in (-44, 44)]; m.box('car_blue', -79, -22, 20, -76, 18, 96, 64); m.box('paint', -79.5, -18, 26, -75.5, 14, 90, 64)
    return m, [(-78, 17, 0, 78, 22, 104), (-80, -24, 0, -75, 20, 104), (-50, 2, 0, 50, 16, 20), (-86, -34, 102, 86, 28, 107)]
def discs():
    """Three steel discs leaning on one another in a shallow basin, our own design after the square's name."""
    m = Mesh(); m.lathe('granite', [(132, -24), (132, 18), (118, 18), (118, 2)], 16, 12); m.poly('water', [(118 * math.cos(i * math.pi / 8), 118 * math.sin(i * math.pi / 8), 9) for i in range(16)], [(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(16)])
    boxes = []
    for k in range(3):
        a = k * 2.094 + .5; n = (math.cos(a), math.sin(a), .12); n = unit(n); c = (n[0] * 52, n[1] * 52, 72); m.tube('steel', add(c, n, -6), add(c, n, 6), 66, 66, 20, 0, 0, cap=True); m.tube('steel', add(c, n, 6), add(c, n, -6), 65.8, 65.8, 20, 0, 0, cap=True)
    for i in range(16): b = (i + .5) * math.pi / 8; x, y = 125 * math.cos(b), 125 * math.sin(b); boxes.append((x - 20, y - 20, -24, x + 20, y + 20, 18))
    return m, boxes + [(-62, -62, 0, 62, 62, 128)]
def fountain():
    m = Mesh(); n = 20; m.lathe('granite', [(212, -40), (212, 26), (190, 26), (190, 6)], n, 18); m.poly('water', [(190 * math.cos(i * 2 * math.pi / n), 190 * math.sin(i * 2 * math.pi / n), 16) for i in range(n)], [(2 * math.cos(i * 2 * math.pi / n), 2 * math.sin(i * 2 * math.pi / n)) for i in range(n)]); m.lathe('granite', [(40, 0), (34, 40), (62, 54), (62, 60), (20, 60), (16, 84), (34, 92), (0, 94)], 10, 3)
    for i in range(10): a = i * .6283; c, s = math.cos(a), math.sin(a); m.card('jet', (c * 88, s * 88, 52), (c * 44, s * 44, 0), (0, 0, 42), lambda p: (0, 0, 1))
    b = []
    for i in range(n): a = (i + .5) * 2 * math.pi / n; x, y = 200 * math.cos(a), 200 * math.sin(a); b.append((x - 26, y - 26, -40, x + 26, y + 26, 26))
    return m, b + [(-40, -40, 0, 40, 40, 92)]
def post(): m = Mesh(); m.lathe('iron', [(4, -6), (4, 30), (5.5, 32), (5.5, 36), (0, 39)], 6); return m, []
def flagpole(): m = Mesh(); m.lathe('car_white', [(5, -8), (3, 420), (0, 424)], 6); [m.quad(c, (4, .5, z), (100, .5, z), (100, .5, z + 21), (4, .5, z + 21)) or m.quad(c, (100, -.5, z), (4, -.5, z), (4, -.5, z + 21), (100, -.5, z + 21)) for c, z in (('car_red', 344), ('flaggreen', 365), ('gold', 386))]; return m, [(-4, -4, 0, 4, 4, 300)]
def board(): m = Mesh(); [m.box('iron', x - 2, -2, -6, x + 2, 2, 84, 32) for x in (-28, 28)]; m.box('car_dark', -32, -3, 28, 32, 3, 88, 64, bottom=True); [m.quad('townmap', (-28 * s, -3.6 * s, 32), (28 * s, -3.6 * s, 32), (28 * s, -3.6 * s, 84), (-28 * s, -3.6 * s, 84)) for s in (1, -1)]; return m, [(-32, -4, 0, 32, 4, 88)]
def table(): m = Mesh(); m.lathe('wood', [(22, 30), (22, 33), (0, 33)], 8); m.lathe('iron', [(12, 0), (2, 3), (2, 30)], 6); m.lathe('car_red', [(70, 92), (36, 108), (0, 118)], 8); m.lathe('car_white', [(0, 116), (36, 106), (70, 90)], 8); m.tube('iron', (0, 0, 33), (0, 0, 116), 1.6, 1.6, 4); [m.box('wood', -7, -7, 16, 7, 7, 19, 32, bottom=True, turn=a, at=(34 * math.cos(a), 34 * math.sin(a), 0)) or m.tube('iron', (34 * math.cos(a), 34 * math.sin(a), 0), (34 * math.cos(a), 34 * math.sin(a), 16), 2, 2, 4) for a in (.5, 2.6, 4.7)]; return m, [(-20, -20, 0, 20, 20, 33)]
def archer():
    """Our own golden archer, drawn from nothing but bars and balls, on a tall pillar."""
    m = Mesh(); H = 600; m.box('granite', -60, -60, -40, 60, 60, 24, 96); m.box('granite', -40, -40, 24, 40, 40, 44, 96); m.lathe('white', [(22, 44), (17, H - 14), (26, H - 6), (26, H)], 12, 4, v=lambda z: z / 128); g = 'gold'; z = H
    ball = lambda c, r, n=8: m.lathe(g, [(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], n, at=c); limb = lambda *p: [(m.tube(g, a, b, ra, rb, 7), ball(b, rb, 6)) for (a, ra), (b, rb) in zip(p, p[1:])]
    m.lathe(g, [(24, z), (20, z + 6), (0, z + 8)], 10); hip = (0, 0, z + 64); chest = (3, 0, z + 100)
    limb(((20, 6, z + 8), 4), ((14, 6, z + 36), 6), ((2, 5, z + 64), 9)); limb(((-22, -6, z + 8), 4), ((-10, -6, z + 36), 6), ((0, -5, z + 64), 9)); m.tube(g, hip, chest, 11, 14, 8); ball(chest, 14); ball((5, 0, z + 126), 10); m.tube(g, chest, (5, 0, z + 120), 7, 5, 6)
    limb(((6, 12, z + 106), 5), ((32, 8, z + 112), 4), ((58, 2, z + 120), 3.4)); limb(((4, -12, z + 106), 5), ((-14, -18, z + 116), 4), ((6, -6, z + 120), 3.4))
    bow = [(60 + 14 * math.cos(t) - 14, 2, z + 120 + 46 * math.sin(t)) for t in [-1.35 + i * .3375 for i in range(9)]]; [m.tube(g, a, b, 2, 2, 5) for a, b in zip(bow, bow[1:])]; m.tube(g, bow[0], (6, -4, z + 120), .7, .7, 3); m.tube(g, (6, -4, z + 120), bow[-1], .7, .7, 3); m.tube(g, (0, -4, z + 120), (76, 3, z + 121), 1.2, 1.2, 4)
    return m, [(-60, -60, -40, 60, 60, 24), (-40, -40, 24, 40, 40, 44), (-18, -18, 44, 18, 18, H)]
def turret():
    """A churchyard gate's round turret with its red cap."""
    m = Mesh(); m.lathe('white', [(34, -40), (34, 126), (40, 132), (40, 142)], 10, 2, v=lambda z: z / 128); m.lathe('roof_red', [(44, 140), (5, 204), (0, 212)], 10, 2); return m, [(-30, -30, -40, 30, 30, 150)]
def all():
    P = dict(lime1=tree(1, 'leaf_lime', 430, 150, 30), lime2=tree(2, 'leaf_lime', 380, 132, 26), oak1=tree(3, 'leaf_oak', 470, 170, 34, 14), oak2=tree(4, 'leaf_oak', 400, 146, 28, 12), maple=tree(6, 'leaf_red', 330, 118, 24, 9), fir=fir(), young=young(), juniper=juniper(), lamp=lamp(1), lamp2=lamp(2), parklamp=parklamp(), bench=bench(), seat=bench(False), bin=bin_(), car_red=car('car_red'), car_blue=car('car_blue', True), car_grey=car('car_grey'), car_white=car('car_white', True), car_dark=car('car_dark'), bus=bus(), kiosk=kiosk(), stop=stop(), discs=discs(), fountain=fountain(), post=post(), flagpole=flagpole(), board=board(), table=table(), archer=archer(), turret=turret())
    return P
