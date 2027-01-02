# What the war did to the city: trenches and shell holes dug into the ground, sandbags, wire, wrecks, fire and smoke.
import math, random
from mesh import Mesh, add, unit
import props as P_
M = 32
def strip(a, b, w):
    l = math.dist(a, b) or 1; n = (-(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w); return [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])]
def plane(p, q, r):
    """Depth as a*x + b*y + c through three (x, y, depth)."""
    (x0, y0, d0), (x1, y1, d1), (x2, y2, d2) = p, q, r; det = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); a = ((d1 - d0) * (y2 - y0) - (d2 - d0) * (y1 - y0)) / det; b = ((d2 - d0) * (x1 - x0) - (d1 - d0) * (x2 - x0)) / det; return (a, b, d0 - a * x0 - b * y0)
# Shell holes: where (metres), how wide (units). Trenches: a line (metres), which side has the parapet (1 left, -1 right of the way it runs).
CRATERS = [(-22, -34, 88), (20, -9, 80), (34, -38, 92), (-40, -14, 70), (-6, -49, 78), (12, 13, 74), (62, -14, 70), (86, -52, 84), (124, -78, 80), (100, -86, 74), (97, -18.5, 72), (128, -12, 76), (88, 14, 84), (112, 27, 78), (177, -12, 84), (200, -16, 90), (216, -9, 72), (247, -12, 80), (172, 11, 70), (243, 14, 76), (352, -7, 84), (372, 9, 90), (398, -12, 80), (440, 10, 88), (500, -14, 92), (556, -20, 84), (552, 16, 78), (150, -36, 74)]
TRENCHES = [([(203, 9), (209, 12), (214, 9), (219, 12)], -1), ([(90, -26), (99, -31), (107, -30), (116, -36), (126, -36)], 1), ([(14, -41), (20, -33), (18, -24), (23, -16)], -1), ([(-16, -14), (-20, -22), (-17, -28)], 1), ([(362, -16), (366, -8), (362, -2.5)], -1), ([(392, 6), (396, 14), (392, 22)], -1)]
# Deep ones over the cathedral's square, torn open by shells: a standing man is hidden in them (the owner's wish on e5). The line runs the way the Allies go;
# the side is the one that slopes gently (1 left, -1 right), the other is steep and has the thrown-up earth, towards where the Axis shoot from.
SAPS = [([(257, -7), (248, -6.4), (240, -8), (231, -5.8), (222, -7.2), (213, -5.4), (203, -6)], 1), ([(177, -9), (168, -7.8), (160, -11.8), (151, -17), (141, -16.6), (131, -11), (121, -9), (111, -4.6), (101, -1.5)], -1)]
SAP = 78                     # how deep
DEEP, WIDE, RAMP, STEP = 36, 112, 190, 30   # the owner got caught in d5's (40, 84, 130): now a ledge half as deep, STEP wide, runs along the open side, so one walks out anywhere
# More of both, the owner's word on d5: what burns on the ground (metres, flame, smoke), and far columns over the roofs (metres, units up).
FIRES = [(-38, -28, 'flame', 'bigsmoke'), (18, -50, 'lowflame', 'smoke'), (46, 22, 'flame', 'bigsmoke'), (98, -74, 'flame', 'smoke'), (116, 34, 'flame', 'bigsmoke'), (136, -44, 'lowflame', 'smoke'), (214, -22, 'flame', 'bigsmoke'), (232, 50, 'lowflame', 'smoke'), (284, 30, 'flame', 'bigsmoke'), (286, -70, 'lowflame', 'smoke'), (350, 50, 'flame', 'bigsmoke'), (362, -70, 'flame', 'smoke'), (424, 30, 'flame', 'bigsmoke'), (448, -32, 'lowflame', 'smoke'), (520, 30, 'flame', 'bigsmoke'), (532, -36, 'flame', 'smoke'), (600, 44, 'flame', 'bigsmoke')]
COLUMNS = [(-84, 70, 420), (-60, -108, 420), (90, 110, 420), (190, -110, 420), (330, 110, 480), (470, -110, 420), (612, 60, 300)]
class Dig:
    def __init__(self, W, blocked):
        self.shapes, self.walls, self.bags, self.craters, self.lines, self.ledges = [], [], [], [], [], []   # outline, depth plane, picture
        self.saps, self.beds = [], []   # outlines of the deep ones, and points along their floors: place, direction, depth, side
        R = random.Random(21)
        for pts, side in SAPS:
            L = [W(p) for p in pts]; S = []   # stations about 110 apart, with a ramp of two at each end
            for a, b in zip(L, L[1:]): n = max(1, round(math.dist(a, b) / 110)); S += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
            S.append(L[-1]); out = lambda p, q, k: (p[0] + (p[0] - q[0]) / math.dist(p, q) * k, p[1] + (p[1] - q[1]) / math.dist(p, q) * k); S = [out(S[0], S[1], 210), out(S[0], S[1], 105)] + S + [out(S[-1], S[-2], 105), out(S[-1], S[-2], 210)]; n = len(S); ribs = []
            for i, p in enumerate(S):
                a, b = S[max(0, i - 1)], S[min(n - 1, i + 1)]; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); f = (0, .52)[i] if i < 2 else (0, .52)[n - 1 - i] if i > n - 3 else 1; h = R.uniform(30, 38); s = R.uniform(108, 124); k = SAP * R.uniform(.94, 1.06) * f; e = R.uniform(22, 30)
                ribs.append([(p[0] - d[1] * side * o, p[1] + d[0] * side * o, z) for o, z in ((-h - e - 48, 0), (-h - e - 20, -16 * f), (-h - e, -11 * f), (-h, k), (h, k), (h + s, -2 * f), (h + s + 24, 0))]); self.beds.append((p, d, k, side, h + e + 20))
            for A, B in zip(ribs, ribs[1:]):
                for j, m in enumerate(('dirt', 'dirt', 'mud', 'mud', 'dirt', 'rubble')):
                    for t in ((A[j], B[j], B[j + 1]), (A[j], B[j + 1], A[j + 1])): self.shapes.append(([q[:2] for q in t], plane(*t), m if m != 'mud' else 'soil'))
                self.saps.append([A[0][:2], B[0][:2], B[-1][:2], A[-1][:2]])
        for pts, side in TRENCHES:
            L = [W(p) for p in pts]; own = []; flat = (0, 0, DEEP)
            for a, b in ((L[1], L[0]), (L[-2], L[-1])):   # ramps at both ends
                l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); e = (b[0] + d[0] * RAMP, b[1] + d[1] * RAMP); q = strip(b, e, WIDE / 2); own.append((q, plane((*q[0], DEEP), (*q[1], 0), (*q[3], DEEP)), 'mud', True))
            for a, b in zip(L, L[1:]):   # the ledge comes first: what is dug first stays
                l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = lambda p, k: (p[0] + d[1] * side * k, p[1] - d[0] * side * k); k = WIDE / 2 - STEP / 2; q = strip(o(a, k), o(b, k), STEP / 2); own.append((q, (0, 0, DEEP / 2), 'mud', 'ledge')); i, j = o(a, WIDE / 2 - STEP), o(b, WIDE / 2 - STEP); self.ledges += [(i, j, side), (o(a, WIDE / 2), i, side), (j, o(b, WIDE / 2), side)]
            for a, b in zip(L, L[1:]): own.append((strip(a, b, WIDE / 2), flat, 'mud', False))
            for c in L: own.append(([(c[0] + WIDE / 2 * 1.082 * math.cos((i + .5) * math.pi / 4), c[1] + WIDE / 2 * 1.082 * math.sin((i + .5) * math.pi / 4)) for i in range(8)], flat, 'mud', None))
            self.shapes += [(q, p, m) for q, p, m, _ in own]; self.lines.append(L)
            for q, (a, b, c), _, ramp in own:
                n = len(q)
                for i in range(n if ramp != 'ledge' else 0):
                    if ramp is not None and i % 2: continue   # the ends of a strip are open
                    s, t = q[i], q[(i + 1) % n]; l = math.dist(s, t); k = max(1, round(l / 14)); d = ((t[0] - s[0]) / l, (t[1] - s[1]) / l)
                    for j in range(k):
                        p, r = [(s[0] + d[0] * l * x / k, s[1] + d[1] * l * x / k) for x in (j, j + 1)]; m = ((p[0] + r[0]) / 2 + d[1] * 2, (p[1] + r[1]) / 2 - d[0] * 2)
                        if not any(inside(m, o[0]) for o in own): self.walls.append((p, r, a * p[0] + b * p[1] + c, a * r[0] + b * r[1] + c))
            for a, b in zip(L, L[1:]):
                l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); k = max(1, round(l / 124))
                for j in range(k): t = l * (j + .5) / k; self.bags.append(((a[0] + d[0] * t - d[1] * side * (WIDE / 2 + 15), a[1] + d[1] * t + d[0] * side * (WIDE / 2 + 15)), math.degrees(math.atan2(d[1], d[0])), l / k))
        R = random.Random(3)
        for u, v, r in CRATERS:
            c = W((u, v))
            if blocked(c, r * 1.4) or any(near(c, L) < r * 1.35 + WIDE / 2 + 20 for L in self.lines) or any(near(c, [W(p) for p in pts]) < r * 1.4 + 180 for pts, _ in SAPS): print('no room for a shell hole at', u, v); continue
            self.craters.append((c, r)); n = 10; deep = r * .3; J = [R.uniform(.95, 1.05) for _ in range(n)]
            ring = lambda k, d, jit=0: [(c[0] + r * k * (J[i] if jit else 1) * math.cos(i * 2 * math.pi / n), c[1] + r * k * (J[i] if jit else 1) * math.sin(i * 2 * math.pi / n), d * (J[(i * 3) % n] if jit else 1)) for i in range(n)]; A, B, C = ring(.45, deep * .8, 1), ring(1, -3, 1), ring(1.36, 0)   # walls of about 25 degrees: d5's had 40 and caught people
            for i in range(n):
                j = (i + 1) % n
                for t, m in (((*c, deep), A[i], A[j]), 'dirt'), ((A[i], B[i], B[j]), 'dirt'), ((A[i], B[j], A[j]), 'dirt'), ((B[i], C[i], C[j]), 'rubble'), ((B[i], C[j], B[j]), 'rubble'): self.shapes.append(([p[:2] for p in t], plane(*t), m))
def inside(p, q):
    c = False
    for i in range(len(q)):
        a, b = q[i - 1], q[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def near(p, line):
    best = 9e9
    for a, b in zip(line, line[1:]):
        d = (b[0] - a[0], b[1] - a[1]); l = d[0] ** 2 + d[1] ** 2; t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / l)) if l else 0; best = min(best, math.dist(p, (a[0] + t * d[0], a[1] + t * d[1])))
    return best
# ---------------------------------------------------------------- models
def bags(rows, l=128, seed=1):
    R = random.Random(seed); m = Mesh(); n = round(l / 42); w = l / n
    for k in range(rows):
        o = (k % 2) * w / 2
        for i in range(n + k % 2):
            x0, x1 = max(-l / 2 - 4, -l / 2 + i * w - o), min(l / 2 + 4, -l / 2 + (i + 1) * w - o); y = R.uniform(-1.5, 1.5); z = k * 11.5 + 6; prof = [(13 * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), 6.3 * math.copysign(abs(math.sin(a)) ** .7, math.sin(a))) for a in (math.pi + j * math.pi / 4 + .001 for j in range(8))]; t = R.uniform(-.8, .8)
            xm = (x0 + x1) / 2; A = lambda x, e, p: (x, y + p[0] * e, z + p[1] * (.55 + .45 * e) + (t if x > xm else -t))
            for p, q in zip(prof[1:] + prof[:1], prof[2:] + prof[:2]):   # two halves, each bulging towards the middle
                for (xa, ea, ua), (xb, eb, ub) in (((x1 - .5, .78, 0), (xm, 1.06, .5)), ((xm, 1.06, .5), (x0 + .5, .78, 1))): m.poly('bag', [A(xa, ea, p), A(xb, eb, p), A(xb, eb, q), A(xa, ea, q)], [(ua, 0), (ub, 0), (ub, .5), (ua, .5)], [unit((0, n_[0], n_[1])) for n_ in (p, p, q, q)])
            for x, e in ((x0 + .5, 1), (x1 - .5, -1)):
                if k % 2 == 0 and abs(x) > l / 2 - 6 or k % 2 and abs(x) > l / 2 - 2: 
                    rings = [[A(x, .78, p) for p in prof]] + [[(x - e * out, y + p[0] * k_, A(x, .78, (0, 0))[2] + p[1] * k_) for p in prof] for out, k_ in ((4, .6), (6, .25))]   # an open end closes round, like a tied sack
                    for j, (near, far) in enumerate(zip(rings, rings[1:])):
                        for i_ in range(8):
                            g, h = i_, (i_ + 1) % 8; F = [near[g], far[g], far[h], near[h]] if e > 0 else [far[g], near[g], near[h], far[h]]; slope = lambda c, v: unit((-e * v, prof[c][0] / 13, prof[c][1] / 6.3)); va, vb = (.3, .9) if j == 0 else (.9, 2.5); N_ = [slope(g, va), slope(g, vb), slope(h, vb), slope(h, va)] if e > 0 else [slope(g, vb), slope(g, va), slope(h, va), slope(h, vb)]
                            m.poly('bag', F, [(.1, i_ / 16), (.2, i_ / 16), (.2, (i_ + 1) / 16), (.1, (i_ + 1) / 16)], N_)
                    m.poly('bag', rings[-1][::-1] if e > 0 else rings[-1], [(.15 + .03 * math.cos(c * .785), .15 + .03 * math.sin(c * .785)) for c in range(8)])
    return m, [(-l / 2, -13, -6, l / 2, 13, rows * 11.5 + 1)]
def hedgehog():
    m = Mesh()
    for k in range(3):
        a = k * 2.094; d = (math.cos(a) * .78, math.sin(a) * .78, .62); c = (0, 0, 32); A, B = add(c, d, -52), add(c, d, 52); m.tube('rust', A, B, 5.5, 5.5, 4, 1, 3, cap=True)
    return m, [(-16, -16, 0, 16, 16, 56)]
def wire(l=150):
    m = Mesh()
    for s in (-1, 1): m.tube('rust', (s * l / 2, -14, 0), (s * l / 2, 14, 46), 1.6, 1.6, 4); m.tube('rust', (s * l / 2, 14, 0), (s * l / 2, -14, 46), 1.6, 1.6, 4)
    for y0, y1 in ((-14, 14), (14, -14)): m.card('wire', (0, 0, 23), (l / 2, 0, 0), (0, y1, 23), lambda p: (0, 0, 1))
    m.card('wire', (0, 0, 40), (l / 2, 0, 0), (0, 13, 3), lambda p: (0, 0, 1)); return m, [(-l / 2, -8, 0, l / 2, 8, 34)]
def debris(seed, n=16, r=70, mats=('rubble', 'concrete', 'brickred')):
    R = random.Random(seed); m = Mesh()
    for i in range(n): a = R.uniform(0, 6.3); d = r * math.sqrt(R.random()); s = R.uniform(4, 13) * (1.3 - d / r * .6); m.box(R.choice(mats), -s, -s * R.uniform(.5, 1), -5, s, s * R.uniform(.5, 1), s * R.uniform(.5, 1), 48, turn=R.uniform(0, 3), at=(d * math.cos(a), d * math.sin(a), 0))
    return m, []
def heap(seed):
    """Masonry that fell off a house: a mound with slabs and bars in it."""
    R = random.Random(seed); m = Mesh(); n = 10; rings = [(0, 46)] + [(r, h) for r, h in ((40, 34), (82, 14), (122, -8))]; P = [[(r * R.uniform(.85, 1.15) * math.cos(i * 2 * math.pi / n), r * R.uniform(.7, 1) * math.sin(i * 2 * math.pi / n), h + R.uniform(-5, 7) * (r > 0)) for i in range(n)] for r, h in rings]
    for i in range(n):
        j = (i + 1) % n; m.poly('rubble', [P[0][0], P[1][i], P[1][j]], [(0, 0), (1, 0), (.5, 1)])
        for a, b in zip(P[1:], P[2:]): m.quad('rubble', a[i], b[i], b[j], a[j], .9, .9)
    for i in range(9): a = R.uniform(0, 6.3); d = R.uniform(10, 84); s = R.uniform(12, 26); m.box(R.choice(('concrete', 'concrete', 'brickred')), -s, -s * .6, -6, s, s * .6, R.uniform(3, 9), 64, turn=a, at=(d * math.cos(a), d * math.sin(a) * .8, 42 - d * .42))
    for i in range(5): a = R.uniform(0, 6.3); m.tube('rust', (R.uniform(-50, 50), R.uniform(-40, 40), 10), (R.uniform(-60, 60), R.uniform(-50, 50), R.uniform(50, 74)), 1, 1, 3)
    return m, [(-78, -58, -12, 78, 58, 15), (-42, -34, 15, 42, 34, 32)]
def dead(seed=9, height=330):
    R = random.Random(seed); m = Mesh(); m.tube('charred', (0, 0, -24), (6, 4, height * .5), 13, 8, 7, 2, 2); m.tube('charred', (6, 4, height * .5), (-4, 10, height), 8, 1, 5, 1, 2)
    for i in range(9): a = i * 2.4; z = height * (.34 + .06 * i); l = (1 - i / 12) * 120; e = (math.cos(a) * l, math.sin(a) * l, z + l * .7); m.tube('charred', (4, 4, z), e, 5 - i * .3, 1.4, 4, 1, 2); f = add((0, 0, 0), e, .6); f = (f[0], f[1], z + l * .42); m.tube('charred', f, (f[0] + R.uniform(-50, 50), f[1] + R.uniform(-50, 50), f[2] + R.uniform(20, 60)), 2, .8, 3, 1, 1)
    return m, [(-11, -11, -24, 11, 11, 150)]
def burnt(estate=False):
    m, b = P_.car('car_grey', estate); new = {}
    for k, L in m.by.items(): new.setdefault({'glass': 'charred', 'lampglass': 'charred', 'car_red': 'charred', 'rubber': 'charred'}.get(k, 'rust'), []).extend(L)
    for L in new.values(): L[:] = [([(x, y, z - 5) for x, y, z in P], [(x / 50 + z / 90, y / 50 + z / 60) for x, y, z in P], N) for P, uv, N in L]
    m.by = new; return m, b
def burntbus():
    m, b = P_.bus(); new = {}
    for k, L in m.by.items(): new.setdefault('charred' if k in ('glass', 'lampglass', 'rubber') else 'rust', []).extend([(P, [(x / 60 + z / 90, y / 60 + z / 60) for x, y, z in P], N) for P, uv, N in L])
    m.by = new; return m, b
def desk():
    """A kitchen table thrown over for cover, and its stool."""
    m = Mesh(); m.box('planks', -44, -3, 0, 44, 1, 44, 48); [m.box('planks', x - 2, 1, z - 2, x + 2, 30, z + 2, 32, bottom=True) for x in (-38, 38) for z in (5, 39)]; m.box('planks', 60, 20, 14, 78, 38, 17, 32, bottom=True); [m.box('planks', x - 1.5, y - 1.5, 0, x + 1.5, y + 1.5, 14, 32, top=False) for x in (62, 76) for y in (22, 36)]; return m, [(-44, -3, 0, 44, 4, 44)]
def crates(): m = Mesh(); [m.box('ammo', -20, -14, z, 20, 14, z + 17, 40, turn=t, at=(x, y, 0)) for x, y, z, t in ((0, 0, 0, .1), (44, 6, 0, -.2), (20, 4, 17, .3), (-6, 36, 0, 1.4))]; return m, [(-22, -18, 0, 66, 20, 18), (-4, -14, 18, 42, 20, 35)]
def flame(w=46, h=120, n=3):
    m = Mesh(); R = random.Random(n)
    for i in range(n): a = i * 2.4; r = 0 if i == 0 else w * .55; k = R.uniform(.7, 1); x, y = r * math.cos(a), r * math.sin(a); [m.card('flame', (x, y, h * k / 2 - 6), (w * k * math.cos(a + t), w * k * math.sin(a + t), 0), (0, 0, h * k / 2), lambda p: (0, 0, 1)) for t in (.4, .4 + math.pi / 2)]   # two crossed: turning to the viewer laid them on their side
    return m, []
def smoke(s=70, n=6, kind='smoke'): m = Mesh(); [m.card('%s%d' % (kind, i), (0, 0, 60), (s, 0, 0), (0, 0, s), lambda p: (0, 0, 1)) for i in range(n)]; return m, []
E_ = 'models/mapobjects/'
OUTSIDE = dict(   # the game's own models, which the map only points at: file, triangles, blocks
    churchill=(E_ + 'tanks_sd/churchhill_broken.md3', 693, [(-150, -70, -20, 156, 70, 50)]), churchtower=(E_ + 'tanks_sd/churchhill_turret.md3', 217, [(-40, -36, 0, 40, 38, 34)]), jagd=(E_ + 'tanks_sd/jagdpanther_damaged_body.md3', 1570, [(-170, -78, -1, 165, 78, 70), (-120, -60, 70, 90, 60, 118)]),
    blitz=(E_ + 'blitz_sd/blitzbody2.md3', 788, [(0, -56, 17, 280, 58, 62), (0, -52, 62, 190, 54, 106)]), blitzback=(E_ + 'blitz_sd/blitzwheelsb.md3', 200, []), blitzfront=(E_ + 'blitz_sd/blitzwheelsf.md3', 200, []), teeth=(E_ + 'miltary_trim/dragon_teeth_wils.md3', 36, [(-36, -20, -11, 36, 50, 46)]))
def all():
    return dict(bags2=bags(2), bags3=bags(3), bags4=bags(4, seed=2), hedgehog=hedgehog(), wire=wire(), debris1=debris(1), debris2=debris(2, 12, 110), debris3=debris(4, 18, 50), heap1=heap(1), heap2=heap(5), dead=dead(), dead2=dead(4, 260), burnt1=burnt(), burntbus=burntbus(), burnt2=burnt(True), crates=crates(), desk=desk(), flame=flame(), bigflame=flame(80, 210, 5), lowflame=flame(30, 64, 2), smoke=smoke(80), bigsmoke=smoke(170), column=smoke(330, 6, 'column'))
