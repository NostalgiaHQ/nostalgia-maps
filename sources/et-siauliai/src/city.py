# The city over the collision blocks: exact ground, house fronts, roofs, cathedral, and everything that stands in the streets.
# Used by gen.py, which hands over its own helpers. Everything here is seen; what stops people are plain blocks made alongside.
import math, random
from mesh import Mesh
import props as P_, war, rooms
import real
M = 32; G = 256
TURN = math.radians(-18.5); E1 = (math.cos(TURN), math.sin(TURN)); F1 = (-E1[1], E1[0])   # how the squares lie to the map's axes
MAINS = ('trunk', 'primary', 'secondary')

def cut(p, nx, ny, d):
    """The two parts of a convex outline: where nx*x + ny*y <= d, and the rest."""
    a, b = [], []; n = len(p)
    for i in range(n):
        s, t = p[i - 1], p[i]; ds, dt = nx * s[0] + ny * s[1] - d, nx * t[0] + ny * t[1] - d
        if (ds < 0) != (dt < 0) and abs(ds - dt) > 1e-9: k = ds / (ds - dt); q = (s[0] + k * (t[0] - s[0]), s[1] + k * (t[1] - s[1])); a.append(q); b.append(q)
        (a if dt < 0 else b).append(t)
    size = lambda q: abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))) / 2
    return (a if len(a) > 2 and size(a) > 1 else None), (b if len(b) > 2 and size(b) > 1 else None)
def split(piece, shape):
    out, rest = [], piece
    for i in range(len(shape)):
        a, b = shape[i - 1], shape[i]; nx, ny = b[1] - a[1], a[0] - b[0]; inn, off = cut(rest, nx, ny, nx * a[0] + ny * a[1])
        if off: out.append(off)
        if not inn: return None, [piece]
        rest = inn
    return rest, out
def strip(a, b, w):
    l = math.dist(a, b) or 1; n = (-(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w); return [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])]
def ring(c, r, n=8): return [(c[0] + r * math.cos((i + .5) * 2 * math.pi / n), c[1] + r * math.sin((i + .5) * 2 * math.pi / n)) for i in range(n)]
box_of = lambda p: (min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p))

def bends(l):
    """The corners of a line where its strips would leave a gap."""
    out = []
    for a, b, c in zip(l, l[1:], l[2:]):
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1]); k = math.hypot(*u) * math.hypot(*v)
        if k and (u[0] * v[0] + u[1] * v[1]) / k < .985: out.append(b)
    return out
class Outside:
    """A model of the game's own: only its size is known here."""
    def __init__(self, tris): self.tris = tris
class City:
    def __init__(self, g):
        self.g = g; self.R = random.Random(11); self.ground, self.walls, self.trim = Mesh(), Mesh(), Mesh(); self.placed = []; self.count = {}; self.models = {**P_.all(), **war.all(), **real.all()}; self.models.update({n: (Outside(t), b) for n, (f, t, b) in war.OUTSIDE.items()}); self.fires, self.fallen, self.soots = [], [], []; self.keep = []; self.used = []
        X, Y = g['X'], g['Y']; self.W = lambda p: (g['Xf'](p[0]), p[1] * M)
        self.roads, self.paths, self.lawns = [], [], []
        for e in g['E']:
            t = e.get('tags', {})
            if 'geometry' not in e or 'building' in t: continue
            line = [g['uv'](*g['xy'](p)) for p in e['geometry']]
            if t.get('landuse') == 'grass': self.lawns.append([self.W(p) for p in line[:-1]]); continue
            if 'highway' not in t: continue
            fine = []
            for a, b in zip(line, line[1:]):   # bend long pieces where the walk is shortened
                cuts = sorted([0, 1] + [k for s in (345, 540) if abs(b[0] - a[0]) > 1 for k in [(s - a[0]) / (b[0] - a[0])] if 0 < k < 1]); fine += [(a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])) for k in cuts[:-1]]
            line = [self.W(p) for p in fine + line[-1:]]; h = t['highway']
            if h in ('footway', 'path', 'pedestrian', 'steps'): self.paths.append((line, (4 if h == 'pedestrian' else 1.5) * M, h))
            elif h != 'elevator': self.roads.append((line, float(t.get('lanes', 1.1 if h == 'service' else 2)) * 1.65 * M, h))
    # ------------------------------------------------ what lies where
    def near(self, p, line):
        best = (9e9, None)
        for a, b in zip(line, line[1:]):
            d = (b[0] - a[0], b[1] - a[1]); l = d[0] ** 2 + d[1] ** 2
            if not l: continue
            t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / l)); q = math.dist(p, (a[0] + t * d[0], a[1] + t * d[1]))
            if q < best[0]: best = (q, d)
        return best
    def on(self, p, lines, more=0):
        return any(b[0] - w - more < p[0] < b[2] + w + more and b[1] - w - more < p[1] < b[3] + w + more and self.near(p, l)[0] < w + more for l, w, h, b in lines)
    def free(self, p, r, road=True, path=True, house=40):
        """Is a place empty: no house, street, way, start or other thing within r units."""
        g = self.g; x, y = p
        if not (g['ex0'] + 60 < x < g['ex1'] - 60 and abs(y) < g['ey'] - 60): return False
        if any(math.dist(p, q) < r + k for q, k in self.used) or any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in self.keep): return False
        for q, i, b in self.houses:
            if b[0] - r - house < x < b[2] + r + house and b[1] - r - house < y < b[3] + r + house and (g['inside'](p, q) or self.near(p, q + q[:1])[0] < r + house): return False
        return not (road and self.on(p, self.roads, r)) and not (path and self.on(p, self.paths, r * .6))
    # ------------------------------------------------ ground
    def lay(self):
        g = self.g; inside = g['inside']; floor = g['floor']
        here = lambda l: (lambda b: b[2] > g['ex0'] - 1200 and b[0] < g['ex1'] + 1200 and b[3] > -g['ey'] - 1200 and b[1] < g['ey'] + 1200)(box_of(l)); self.roads = [r for r in self.roads if here(r[0])]; self.paths = [r for r in self.paths if here(r[0])]; self.lawns = [q for q in self.lawns if here(q)]
        self.roads = [(l, w, h, box_of(l)) for l, w, h in self.roads]; self.paths = [(l, w, h, box_of(l)) for l, w, h in self.paths]; self.houses = [(q, i, box_of(q)) for q, i in g['solid']]
        zone = lambda *q: [self.W(p) for p in q]; yard = zone((146, 33), (161, 14), (190, 24), (223, 38), (224, 60), (200, 80), (178, 73), (153, 60)); red = [zone((30, -115), (140, -115), (172, -30), (62, -5)), zone((70, -5), (166, -32), (150, 22), (128, 30), (84, 42))]; grey = [yard, zone((-110, -140), (26, -140), (108, 140), (-110, 140)), zone((80, 40), (128, 30), (135, 140), (106, 140))]; self.paved = red + grey
        through = [(i, nx, ny, d * M, w * M) for i, L in g['WAYS'].items() for nx, ny, d, w in L]; passage = lambda i, q: any(i == k and min(nx * x + ny * y for x, y in q) < d + w and max(nx * x + ny * y for x, y in q) > d - w for k, nx, ny, d, w in through)
        shapes = []; S = self.W((107, -62)); B = self.W((577.5, 1)); self.round = B; self.star = S
        for c, r, m in ((S, 11, 'pav_dark'), (B, 9.5, 'pav_dark')): shapes.append((m, ring(c, r * M, 16)))
        for l, w, h, b in self.roads: shapes += [('asphalt', strip(a, c, w)) for a, c in zip(l, l[1:]) if math.dist(a, c) > 1] + [('asphalt', ring(c, w, 8 if w > 90 else 6)) for c in bends(l)]
        for l, w, h, b in self.paths: shapes += [('way', strip(a, c, w)) for a, c in zip(l, l[1:]) if math.dist(a, c) > 1] + [('way', ring(c, w, 6)) for c in bends(l)]
        for i, nx, ny, d, w in through:
            for q, k, b in self.houses:
                if k == i: t = [-ny * x + nx * y for x, y in q]; shapes.append(('pav_grey', strip(*[(nx * d - ny * v, ny * d + nx * v) for v in (min(t) - 100, max(t) + 100)], w)))
        for q in self.lawns: shapes += [('grass', [tuple(map(float, p)) for p in c]) for c in g['convex'](g['tidy']([(round(x), round(y)) for x, y in q]))]
        shapes.append(('pav_grey', ring(B, 24 * M, 24)))
        for l, w, h, b in self.roads:
            if h != 'service': shapes += [('pav_grey', strip(a, c, w + 2.6 * M)) for a, c in zip(l, l[1:]) if math.dist(a, c) > 1]
        shapes += [('pav_red', q) for q in red] + [('pav_grey', q) for q in grey]   # what is paved without a name; the rest is grass
        cells = {}
        for k, (m, s) in enumerate(shapes):
            a, b, c, d = box_of(s)
            for i in range(math.floor(a / G), math.floor(c / G) + 1):
                for j in range(math.floor(b / G), math.floor(d / G) + 1): cells.setdefault((i, j), []).append(k)
        SIZE = dict(grass=300, asphalt=400, pav_red=170, pav_grey=230, pav_dark=150); kinds = {}
        for i, j, tri, z, dug in g['cells']:
            x0, y0 = tri[0]; (ax, ay), (bx, by), (cx, cy) = tri; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); zx = ((z[1] - z[0]) * (cy - ay) - (z[2] - z[0]) * (by - ay)) / det; zy = ((z[2] - z[0]) * (bx - ax) - (z[1] - z[0]) * (cx - ax)) / det; up = lambda p: z[0] + (p[0] - ax) * zx + (p[1] - ay) * zy + .25
            left = [[tuple(map(float, p)) for p in tri]]; done = []
            if dug:
                left = [q for q, k, m in dug if k is None]
                for q, k, m in dug:
                    if k and m != 'level': self.ground.poly('g_' + {'soil': 'mud'}.get(m, m), [(*p, up(p) - k[0] * p[0] - k[1] * p[1] - k[2]) for p in q], (lambda s_: [(p[0] / 180, p[1] / 180) for p in q] if s_ < .9 else [((-k[1] * p[0] + k[0] * p[1]) / s_ / 180, (up(p) - k[0] * p[0] - k[1] * p[1] - k[2]) / 180) for p in q])(math.hypot(k[0], k[1])))
            for k in cells.get((i, j), ()):
                m, s = shapes[k]; new = []
                for q in left:
                    a, b = split(q, s); new += b
                    if a: done.append((m, a))
                left = new
                if not left: break
            for m, q in done + [(None, q) for q in left]:
                c = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)); m = m or 'grass'; u = c[0] / M + g['MID']
                if m == 'way': m = 'pav_red' if any(inside(c, q) for q in red) else 'pav_grey'
                if not (g['ex0'] - 300 < c[0] < g['ex1'] + 300 and abs(c[1]) < g['ey'] + 300): continue   # nobody sees past the hedge
                if any(b[0] < c[0] < b[2] and b[1] < c[1] < b[3] and all(inside(p, h) for p in q + [c] + [((s[0] + e[0]) / 2, (s[1] + e[1]) / 2) for s, e in zip(q, q[1:] + q[:1])]) and not passage(k, q) for h, k, b in self.houses): continue
                s = SIZE[m]; r = m.startswith('pav') and u < 138; ca, sa = (E1 if r else (1, 0)); kinds[m] = kinds.get(m, 0) + 1
                N = [g['slope'](*p) for p in q]
                self.ground.poly('g_' + m, [(*p, up(p)) for p in q], [((p[0] * ca + p[1] * sa) / s, (-p[0] * sa + p[1] * ca) / s) for p in q], N)
        print('ground', self.ground.tris, kinds)
    def edge(self, line, off, mat='granite', wide=6, high=5, skip=lambda p: False):
        """A kerb: a low stone edge along a line, moved sideways by off."""
        f = self.g['floor']
        for a, b in zip(line, line[1:]):
            l = math.dist(a, b); n = max(1, round(l / 128))
            if l < 12: continue
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); s = (-d[1], d[0])
            for i in range(n):
                p, q = [(a[0] + d[0] * l * k / n + s[0] * off, a[1] + d[1] * l * k / n + s[1] * off) for k in (i, i + 1)]
                if skip(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)) or any(self.in_hole(x) for x in (p, q, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))): continue
                P = lambda c, o, h: (c[0] + s[0] * o, c[1] + s[1] * o, f(c[0] + s[0] * o, c[1] + s[1] * o) + h); w = wide / 2; L = l / n / 64
                self.trim.quad(mat, P(p, -w, high), P(q, -w, high), P(q, w, high), P(p, w, high), L, .1); self.trim.quad(mat, P(p, -w, -3), P(q, -w, -3), P(q, -w, high), P(p, -w, high), L, .1); self.trim.quad(mat, P(q, w, -3), P(p, w, -3), P(p, w, high), P(q, w, high), L, .1)
    def streets(self):
        f = self.g['floor']; up = lambda p: (*p, f(*p) + 1.2); g = self.g; crossings = []
        for l, w, h, b in self.roads:   # where ways for walkers cross a big street: a zebra
            if h == 'service': continue
            for a, c in zip(l, l[1:]):
                for m, v, k, _ in self.paths:
                    for p, q in zip(m, m[1:]):
                        r, s = (c[0] - a[0], c[1] - a[1]), (q[0] - p[0], q[1] - p[1]); det = r[0] * s[1] - r[1] * s[0]
                        if not det or abs(det) < .35 * math.hypot(*r) * math.hypot(*s): continue
                        t, o = ((p[0] - a[0]) * s[1] - (p[1] - a[1]) * s[0]) / det, ((p[0] - a[0]) * r[1] - (p[1] - a[1]) * r[0]) / det
                        if 0 <= t <= 1 and 0 <= o <= 1:
                            x = (a[0] + r[0] * t, a[1] + r[1] * t)
                            if all(math.dist(x, y[0]) > 260 for y in crossings): z = math.hypot(*r); crossings.append((x, (r[0] / z, r[1] / z), w))
        self.zebras = crossings
        for x, d, w in crossings:
            n = int(w * 2 / 34)
            for i in range(n):
                o = -w + 17 + i * 34; c = (x[0] - d[1] * o, x[1] + d[0] * o); q = strip((c[0] - d[0] * 56, c[1] - d[1] * 56), (c[0] + d[0] * 56, c[1] + d[1] * 56), 8); self.flat('paint', q, [(0, 0), (1, 0), (1, 1), (0, 1)], 1.2)
        by_zebra = lambda p, r=110: any(math.dist(p, x) < w + r for x, d, w in crossings)
        for k, (l, w, h, b) in enumerate(self.roads):
            others = self.roads[:k] + self.roads[k + 1:]
            if h in MAINS or h == 'residential':
                for a, c in zip(l, l[1:]):
                    z = math.dist(a, c); d = ((c[0] - a[0]) / (z or 1), (c[1] - a[1]) / (z or 1))
                    for lane in ([0] if w < 4 * M else [-w / 2, 0, w / 2]):
                        t = 60
                        while t < z - 60:
                            p = (a[0] + d[0] * t - d[1] * lane, a[1] + d[1] * t + d[0] * lane); q = (p[0] + d[0] * 70, p[1] + d[1] * 70); t += 200
                            if not by_zebra(p) and not self.on(p, [o for o in others if o[2] != 'service' and math.dist(o[0][0], l[-1]) > 9 and math.dist(o[0][-1], l[0]) > 9], 20): self.flat('paint', strip(p, q, 2.6), [(0, 0), (1, 0), (1, 1), (0, 1)], 1.2)
            for s in (-1, 1): self.edge(l, s * (w + 3), skip=lambda p: self.on(p, others, 2) or by_zebra(p, 40) or not (g['ex0'] < p[0] < g['ex1'] and abs(p[1]) < g['ey']))
        for q in self.lawns: self.edge(q + q[:1], 0, wide=5, high=5, skip=lambda p: self.on(p, self.paths, -6) or self.on(p, self.roads, 2) or not (g['ex0'] < p[0] < g['ex1'] and abs(p[1]) < g['ey']))
    # ------------------------------------------------ houses
    def seen(self, a, b):
        """Does a wall look out on ground people can reach."""
        g = self.g; l = math.dist(a, b) or 1; n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); k = 0
        for t in (.15, .5, .85):
            p = (a[0] + (b[0] - a[0]) * t + n[0] * 80, a[1] + (b[1] - a[1]) * t + n[1] * 80); k += g['ex0'] < p[0] < g['ex1'] and abs(p[1]) < g['ey'] and not any(o[0] < p[0] < o[2] and o[1] < p[1] < o[3] and g['inside'](p, q) for q, i, o in self.houses)
        return k > 1
    def house(self, poly, lo, base, floors, style, shop=None, roof='roof_red', slope=True, storey=112, hit=0, burnt=False, room=None, deck=False, gaps=()):
        """deck: a flat roof people can stand on, with a wall round it to hide behind; gaps: where a stair comes up through that wall, or through the roof."""
        """hit: how likely a long wall has been blown open. burnt: only the bones of the roof are left."""
        m, t_, R = self.walls, self.trim, self.R; f0 = 128 if shop else 0; fl = max(1, round(floors - (1 if shop else 0))); top = base + f0 + fl * storey + 20; n = len(poly); sheet = 'b_' + style[2:] if style in ('f_panel', 'f_brick', 'f_cream', 'f_ochre', 'f_rose', 'f_grey') else None; flats = style == 'f_panel' or (style == 'f_brick' and fl > 3); cuts = []
        plan = R.choice(('WBWWBW', 'BBWWBB', 'WBBWWB', 'BWWWWB')); panels = [R.choice(('bal_grey', 'bal_ochre', 'bal_brown', 'concrete')) for _ in range(3)]; deep = []
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]; l = math.dist(a, b)
            if l < 2: continue
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); N = (d[1], -d[0]); at = lambda s, o=0: (a[0] + d[0] * s + N[0] * o, a[1] + d[1] * s + N[1] * o)
            def Q(mat, s0, s1, z0, z1, u=1, v=1, o=0, by=m): by.quad(mat, (*at(s0, o), z0), (*at(s1, o), z0), (*at(s1, o), z1), (*at(s0, o), z1), u, v)
            if lo < base: Q('granite', 0, l, lo, base, l / 128, (base - lo) / 128)
            z = base
            if l < 90: Q('plaster', 0, l, z, top, l / 128, (top - z) / 128); continue
            nb = max(1, round(l / 104)); w = l / nb; seen = self.seen(a, b)
            mine = {(x, y): c for (e, x, y), c in room['cells'].items() if e == i} if room else {}; seen = seen or bool(mine); up = 1 if shop else 0   # up: the picture's storeys start over the shops
            if shop and mine:
                for x in range(nb):
                    if mine.get((x, 0), '.') != '.': rooms.facade(self, at, x * w, (x + 1) * w, z, z + 128, mine[x, 0], None, 0)
                    else: m.poly(shop, [(*at(s), y) for s, y in ((x * w, z), ((x + 1) * w, z), ((x + 1) * w, z + 128), (x * w, z + 128))], [(a_ / 4, b_) for a_, b_ in ((x, 0), (x + 1, 0), (x + 1, 1), (x, 1))])
                z += 128
            elif shop: Q(shop, 0, l, z, z + 128, nb / 4, 1); z += 128
            if not sheet or not seen: Q(style, 0, l, z, top - 20, nb / 4, max(1, round((top - 20 - z) / storey))); Q('white', 0, l, top - 20, top, l / 128, .15); continue
            hole = {}
            if nb > 5 and fl > 1 and R.random() < hit:
                for _ in range(1 + (nb > 12 and R.random() < .6)):
                    ci, ck, ri, rk = R.uniform(2, nb - 2), R.choice((fl - .6, fl - 1.2, fl / 2 + .3)), R.uniform(1.1, 2.3), R.uniform(.9, 1.7)
                    hole.update({(x, y): R.uniform(4, 44) for x in range(nb) for y in range(0 if shop else 1, fl) if ((x + .5 - ci) / ri) ** 2 + ((y + .5 - ck) / rk) ** 2 < 1})
                for x, y in [(x, y) for x, y in hole if any((x + e, y + up + h) in mine for e in (-1, 0, 1) for h in (-1, 0))]: del hole[x, y]
            top_open = sorted(x for x, y in hole if y == fl - 1)
            for k in range(fl):
                z0, z1 = z + k * storey, z + (k + 1) * storey
                for x in range(nb):
                    s0, s1 = x * w, (x + 1) * w
                    if (x, k) in hole: self.room(at, s0, s1, z0, z1, hole, x, k, fl, style[2:]); continue
                    by = any((x + e, k + h) in hole for e, h in ((1, 0), (-1, 0), (0, -1), (1, -1), (-1, -1))); bal = flats and l > 300 and k > 0 and plan[x % 6] == 'B'
                    c_ = 6 if by and R.random() < .6 else 4 if by else 3 if bal else R.choices((0, 1, 2, 4, 5, 7), (26, 26, 26, 12, 7, 5))[0]
                    if mine.get((x, k + up), '.') != '.': rooms.facade(self, at, s0, s1, z0, z1, mine[x, k + up], 'b_' + style[2:], 0); continue
                    self.bay('b_' + style[2:], at, s0, s1, z0, z1, c_, k < 3 and c_ != 7, k)
                    if bal and not (by and R.random() < .5): self.balcony(at, s0, s1, z0, z1, panels[(x // 2 + k * (plan == 'BWWWWB')) % 3], R.random())
            # edges of the wound: torn wall, soot above, rubble below
            for (x, k), deep_ in hole.items():
                s0, s1, z0, z1 = x * w, (x + 1) * w, z + k * storey, z + (k + 1) * storey
                for (e, h), (p, q), (u, v) in (((-1, 0), (s0, z0), (s0, z1)), ((1, 0), (s1, z1), (s1, z0)), ((0, 1), (s0, z1), (s1, z1)), ((0, -1), (s1, z0), (s0, z0))):
                    if (x + e, k + h) in hole or (h == 1 and k == fl - 1): continue
                    for y in range(4):
                        t0, t1, tm = y / 4, (y + 1) / 4, (y + R.uniform(.2, .8)) / 4; A, B = (p + (u - p) * t0, q + (v - q) * t0), (p + (u - p) * t1, q + (v - q) * t1); C = (p + (u - p) * tm - e * R.uniform(8, 36), q + (v - q) * tm - h * R.uniform(8, 30)); m.poly('torn', [(*at(J[0], -2), J[1]) for J in (A, B, C)], [(J[0] / 100, J[1] / 100) for J in (A, B, C)])
                if (x, k + 1) not in hole and R.random() < .8: o = R.uniform(10, 40); Q('soot', s0 - o, s1 + o, z1 - 30, z1 + R.uniform(90, 200), 1, 1, 1.5 if k + 1 < fl else 1.5, t_)
                if (x, k - 1) not in hole and R.random() < .6:
                    for y in range(3): s = R.uniform(s0 + 10, s1 - 10); m.tube('rust', (*at(s, -deep_), z0 - 4), (*at(s + R.uniform(-14, 14), R.uniform(6, 30)), z0 - R.uniform(8, 50)), 1.1, .8, 3)
            if hole:
                xs = [x for x, y in hole]; mid = (min(xs) + max(xs) + 1) / 2 * w; self.fallen.append((at(mid, 84), math.degrees(math.atan2(d[1], d[0])), (max(xs) - min(xs) + 1) * w)); deep.append(1); cell = min(hole, key=lambda q: q[1]); self.fires.append((*at((cell[0] + .5) * w, -46), z + cell[1] * storey + 2))
            if top_open: s0, s1 = top_open[0] * w, (top_open[-1] + 1) * w; cuts.append([at(s0, 30), at(s0, -104), at(s1, -104), at(s1, 30)][::1])
            for s0, s1 in ([(0, top_open[0] * w), ((top_open[-1] + 1) * w, l)] if top_open else [(0, l)]):
                if s1 - s0 > 1: Q('white', s0, s1, top - 20, top, (s1 - s0) / 128, .15)
            if flats or fl > 2: [Q('concrete', 0, l, z + k * storey - 3, z + k * storey + 5, l / 128, .1, 2) for k in range(1, fl) if not hole]
            if l > 420: [m.tube('iron', (*at(s, 5), base), (*at(s, 5), top - 10), 3, 3, 4) for s in (10, l - 10)]
            if flats and l > 500 and not shop:   # doors to the stairs
                for s in range(3, nb, 6):
                    if (s, 0) in mine: continue
                    s0 = (s + .5) * w; p = at(s0, 0); tn = math.atan2(d[1], d[0]); m.box('concrete', -52, -46, base + 92, 52, 2, base + 100, 96, bottom=True, turn=tn, at=(*p, 0)); m.box('concrete', -44, -42, base - 30, 44, 2, base + 8, 96, turn=tn, at=(*p, 0)); Q('planks', s0 - 24, s0 + 24, base + 8, base + 88, 1, 1, 1.5)
        over = self.inset(poly, -14); flat = self.g['convex']; self.damaged = bool(deep)
        for a, b, c, d in zip(poly, poly[1:] + poly[:1], over[1:] + over[:1], over): m.quad('white', (*d, top), (*a, top), (*b, top), (*c, top), 1, .1)   # under the eaves
        deep = next((k for k in (190, 130, 80) if self.sound(poly, self.inset(poly, k))), 0) if slope else 0
        ints = lambda P: self.g['tidy']([(round(x), round(y)) for x, y in P])
        if burnt and deep:
            h = deep * .62; inn = self.inset(poly, deep)
            for c in flat(ints(poly)): m.flat('charred', [(*p, top - 4) for p in c], 128)
            for i in range(n):
                a, b, c, d = over[i], over[(i + 1) % n], inn[(i + 1) % n], inn[i]; m.tube('charred', (*d, top + h), (*c, top + h), 4, 4, 4); k = max(1, round(math.dist(a, b) / 80)); m.quad('charred', (*a, top), (*b, top), (*b, top + 9), (*a, top + 9), 3, .1)
                for j in range(k):
                    t = j / k; u, v = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in ((a, b), (d, c))]; f = 1 if R.random() < .7 else R.uniform(.3, .8); m.tube('charred', (*u, top), (u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f, top + h * f), 4.5, 3.5, 4)
            c = (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n); self.fires.append((*c, top)); return top
        if deep:
            h = deep * .62; inn = self.inset(poly, deep)
            for i in range(n): a, b, c, d = over[i], over[(i + 1) % n], inn[(i + 1) % n], inn[i]; l = math.dist(a, b); m.quad(roof, (*a, top), (*b, top), (*c, top + h), (*d, top + h), l / 128, deep / 110)
            for c in flat(ints(inn)): m.flat(roof, [(*p, top + h) for p in c], 128)
            if fl > 1:
                for _ in range(max(1, int(abs(sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n))) / 2e6))): i = R.randrange(n); a, b = inn[i], over[i]; m.box('brickred', -14, -20, top + h * .3, 14, 20, top + h + 44, 64, turn=.5, at=((a[0] * 2 + b[0]) / 3, (a[1] * 2 + b[1]) / 3, 0))
        else:
            for i in range(n):
                a, b = over[i], over[(i + 1) % n]; l = math.dist(a, b); pc = [(0, 1)]
                for q in cuts:   # the edge of the roof is gone over a hole
                    d = ((b[0] - a[0]) / (l or 1), (b[1] - a[1]) / (l or 1)); s = sorted(((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (l or 1) for p in (q[0], q[3]))
                    if abs((q[0][0] - a[0]) * d[1] - (q[0][1] - a[1]) * d[0]) < 40 and s[1] > 0 and s[0] < 1: pc = [x for u, v in pc for x in ((u, min(v, s[0])), (max(u, s[1]), v)) if x[1] - x[0] > .01]
                if deck:
                    if not self.seen(*[poly[j % n] for j in (i, i + 1)]): continue
                    inn = self.inset(poly, 6); c, e = inn[i], inn[(i + 1) % n]; X = lambda u, t, w: tuple(u[k] + (w[k] - u[k]) * t for k in (0, 1)); pc = [(0, 1)]
                    for g_ in gaps:
                        if g_[0] == i: pc = [x for u, v in pc for x in ((u, min(v, g_[1] / l)), (max(u, g_[2] / l), v)) if x[1] - x[0] > .01]
                    for u, v in pc:
                        A, B, C_, D_ = X(a, u, b), X(a, v, b), X(c, v, e), X(c, u, e); w = l * (v - u) / 128; z_ = top + 42; m.quad('white', (*A, top), (*B, top), (*B, z_), (*A, z_), w, .35); m.quad('white', (*C_, top), (*D_, top), (*D_, z_), (*C_, z_), w, .35); m.quad('granite', (*A, z_), (*B, z_), (*C_, z_), (*D_, z_), w, .2)
                        for p, q in ((D_, A), (B, C_)): m.quad('white', (*p, top), (*q, top), (*q, z_), (*p, z_), .2, .35)
                        r_ = [(round(x), round(y)) for x, y in (A, B, C_, D_)]; self.g['area'](r_) > 60 and self.g['world'].append(self.g['prism'](r_, round(top) - 8, round(z_), self.g['HARD']))
                    continue
                for u, v in pc: p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (u, v)]; m.quad('white', (*p, top), (*q, top), (*q, top + 16), (*p, top + 16), l * (v - u) / 128, .12); m.quad('white', (*q, top), (*p, top), (*p, top + 16), (*q, top + 16), l * (v - u) / 128, .12)
            for c in flat(ints(over)):
                P = [[tuple(map(float, p)) for p in c]]
                for q in cuts + [g_[1] for g_ in gaps if g_[0] == 'hole']: q = q if self.g['area'](q) > 0 else q[::-1]; P = [y for x in P for y in split(x, q)[1]]
                for c in P: m.flat('roof_flat', [(*p, top + 2) for p in c], 200)
            if flats:
                for k in range(3): c = (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n); a = poly[k % n]; t = .55; m.box('concrete', -40, -30, top, 40, 30, top + 52, 96, turn=.3, at=(c[0] + (a[0] - c[0]) * t, c[1] + (a[1] - c[1]) * t, 0))
        return top
    def bay(self, mat, at, s0, s1, z0, z1, k, deep, row=0):
        """One window's piece of wall; deep: its window really lies back in the wall."""
        m = self.walls; w, h = s1 - s0, z1 - z0; U, V = (k % 4) / 4 + .002, 1 - (k // 4 + 1) / 2 + .003; u = lambda x: U + x * .246; v = lambda y: V + y * .494
        q = lambda x0, y0, x1, y1, o0=0, o1=0: m.poly(mat, [(*at(s0 + x0 * w, o0), z0 + y0 * h), (*at(s0 + x1 * w, o0), z0 + y0 * h), (*at(s0 + x1 * w, o1), z0 + y1 * h), (*at(s0 + x0 * w, o1), z0 + y1 * h)], [(u(x0), v(y0)), (u(x1), v(y0)), (u(x1), v(y1)), (u(x0), v(y1))])
        if not deep: return q(0, 0, 1, 1)
        x0, x1, y0, y1 = .272, .728, .272 if k != 3 else .042, .758; q(0, 0, x0, 1); q(x1, 0, 1, 1); q(x0, 0, x1, y0); q(x0, y1, x1, 1); D = -11; A, B, Z0, Z1 = s0 + x0 * w, s0 + x1 * w, z0 + y0 * h, z0 + y1 * h
        m.poly(mat, [(*at(A, D), Z0), (*at(B, D), Z0), (*at(B, D), Z1), (*at(A, D), Z1)], [(u(x0), v(y0)), (u(x1), v(y0)), (u(x1), v(y1)), (u(x0), v(y1))])
        for p in (((A, D, Z1), (B, D, Z1), (B, 0, Z1), (A, 0, Z1)), ((A, 0, Z0), (A, D, Z0), (A, D, Z1), (A, 0, Z1)), ((B, D, Z0), (B, 0, Z0), (B, 0, Z1), (B, D, Z1))) + ((((A, 0, Z0), (B, 0, Z0), (B, D, Z0), (A, D, Z0)),) if row == 0 else ()): m.quad('plaster', *[(*at(s, o), z) for s, o, z in p], .2, .8)
        if k != 3: m.quad('granite', (*at(A - 5, 5), Z0 - 5), (*at(B + 5, 5), Z0 - 5), (*at(B + 5, 5), Z0), (*at(A - 5, 5), Z0), 1, .1); row == 0 and m.quad('granite', (*at(A - 5, 5), Z0), (*at(B + 5, 5), Z0), (*at(B + 5, 0), Z0 + 1), (*at(A - 5, 0), Z0 + 1), 1, .1)
    def balcony(self, at, s0, s1, z0, z1, panel, luck):
        """A slab that stands out from the wall, with its front, and glass for those who closed it in."""
        m = self.walls; A, B, O = s0 + 3, s1 - 3, 42; P = lambda s, o, z: (*at(s, o), z); w = (B - A) / 100
        m.quad('concrete', P(A, O, z0 - 4), P(B, O, z0 - 4), P(B, O, z0 + 4), P(A, O, z0 + 4), w, .1); m.quad('concrete', P(A, 0, z0 - 4), P(B, 0, z0 - 4), P(B, O, z0 - 4), P(A, O, z0 - 4), w, .5); m.quad('concrete', P(A, O, z0 + 4), P(B, O, z0 + 4), P(B, 0, z0 + 4), P(A, 0, z0 + 4), w, .5); m.quad('concrete', P(A, 0, z0 - 4), P(A, O, z0 - 4), P(A, O, z0 + 4), P(A, 0, z0 + 4), .5, .1); m.quad('concrete', P(B, O, z0 - 4), P(B, 0, z0 - 4), P(B, 0, z0 + 4), P(B, O, z0 + 4), .5, .1)
        H = z0 + 42; mat = 'rail' if luck < .25 else panel
        for (s, o), (t, q), u in (((A, O), (B, O), w * 1.3), ((A, 0), (A, O), .5), ((B, O), (B, 0), .5)):
            if luck > .93 and s == A and t == B: continue   # the front has been shot away
            m.quad(mat, P(s, o, z0 + 4), P(t, q, z0 + 4), P(t, q, H), P(s, o, H), u, .5 if mat != 'rail' else 1)
            if mat != 'rail': m.quad(mat, P(t, q, z0 + 4), P(s, o, z0 + 4), P(s, o, H), P(t, q, H), u, .5)
            if .5 < luck < .8: m.quad('pane', P(s, o, H), P(t, q, H), P(t, q, z1 - 5), P(s, o, z1 - 5), max(1, round(u * 2)), 1)
    def room(self, at, s0, s1, z0, z1, hole, x, k, fl, style):
        """What a shell laid open: back wall, floors with their broken edges, walls to the neighbours that still stand."""
        m = self.walls; D = -100; P = lambda s, o, z: (*at(s, o), z); wall = 'room' if (x + k) % 2 else 'room2'; lip = -hole[(x, k)]; roofless = k == fl - 1
        m.quad(wall, P(s0, D, z0), P(s1, D, z0), P(s1, D, z1), P(s0, D, z1)); m.quad('concrete', P(s0, lip, z0 + 1), P(s1, lip, z0 + 1), P(s1, D, z0 + 1), P(s0, D, z0 + 1)); m.quad('rubble', P(s0, lip, z0 - 11), P(s1, lip, z0 - 11), P(s1, lip, z0 + 1), P(s0, lip, z0 + 1), 1, .1)
        if (x, k - 1) in hole: m.quad('concrete', P(s0, D, z0 - 11), P(s1, D, z0 - 11), P(s1, lip, z0 - 11), P(s0, lip, z0 - 11))
        if not roofless and (x, k + 1) not in hole: m.quad('concrete', P(s0, D, z1), P(s1, D, z1), P(s1, 0, z1), P(s0, 0, z1))
        if (x - 1, k) not in hole: m.quad(wall, P(s0, 0, z0), P(s0, D, z0), P(s0, D, z1), P(s0, 0, z1))
        if (x + 1, k) not in hole: m.quad(wall, P(s1, D, z0), P(s1, 0, z0), P(s1, 0, z1), P(s1, D, z1))
        if self.R.random() < .5: self.walls.box('charred', -16, -10, 0, 16, 10, 22, 32, turn=self.R.uniform(0, 3), at=P((s0 + s1) / 2, -66, z0 + 1))
    def inset(self, p, d):
        out = []; n = len(p)
        for i in range(n):
            a, b, c = p[i - 1], p[i], p[(i + 1) % n]; u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1]); lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1; n1, n2 = (-u[1] / lu, u[0] / lu), (-v[1] / lv, v[0] / lv); k = 1 + n1[0] * n2[0] + n1[1] * n2[1]; k = d / max(.3, k); out.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
        return out
    def sound(self, p, q):
        """Did moving the edges inwards keep every edge's direction."""
        n = len(p); return all((p[(i + 1) % n][0] - p[i][0]) * (q[(i + 1) % n][0] - q[i][0]) + (p[(i + 1) % n][1] - p[i][1]) * (q[(i + 1) % n][1] - q[i][1]) > 0 for i in range(n))
    def cathedral(self, poly, lo, base, tower):
        m = self.walls; top = base + 17 * M; n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]; l = math.dist(a, b); k = max(1, round(l / 190)) if l > 150 else 1; m.quad('granite', (*a, lo), (*b, lo), (*b, base + 20), (*a, base + 20), l / 128, 1)
            for j in range(k): p, q = [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in (j, j + 1)]; m.quad('cw_win' if l > 150 else 'cw_wall', (*p, base + 20), (*q, base + 20), (*q, top), (*p, top), 1 if l > 150 else l / 190, 1)
        long = max(range(n), key=lambda i: math.dist(poly[i], poly[(i + 1) % n])); a, b = poly[long], poly[(long + 1) % n]; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); tx, ty, tz = tower
        c = (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)
        if (c[0] - tx) * d[0] + (c[1] - ty) * d[1] < 0: d = (-d[0], -d[1])
        if abs((c[0] - tx) * d[0] + (c[1] - ty) * d[1]) < abs((c[0] - tx) * -d[1] + (c[1] - ty) * d[0]): d = (-d[1], d[0])
        s = (-d[1], d[0]); S = [((p[0] - c[0]) * d[0] + (p[1] - c[1]) * d[1], (p[0] - c[0]) * s[0] + (p[1] - c[1]) * s[1]) for p in poly]; s0, s1, t0, t1 = min(p[0] for p in S), max(p[0] for p in S), min(p[1] for p in S), max(p[1] for p in S); print('cathedral lies', [round(v / M, 1) for v in (s0, s1, t0, t1)], 'm, turned', round(math.degrees(math.atan2(d[1], d[0]))))
        W3 = lambda p, q, z: (c[0] + d[0] * p + s[0] * q, c[1] + d[1] * p + s[1] * q, z); mid = (t0 + t1) / 2; hw = min((t1 - t0) / 2 * .74, 12.5 * M); rid = top + hw * 1.15; e0, e1 = s0 + 20, s1 - hw * .9; o = hw + 18
        for g_ in (-1, 1): q = [W3(e0, mid + g_ * o, top - 14), W3(e1, mid + g_ * o, top - 14), W3(e1, mid, rid), W3(e0, mid, rid)]; m.quad('roof_two', *(q if g_ < 0 else [q[1], q[0], q[3], q[2]]), (e1 - e0) / 128, hw * 1.5 / 128)
        m.poly('white', [W3(e0, mid + hw, top - 4), W3(e0, mid - hw, top - 4), W3(e0, mid, rid - 8)], [(0, 0), (4, 0), (2, 3)])
        arc = [(e1 + o * math.sin(k * math.pi / 6) * .95, mid - o * math.cos(k * math.pi / 6)) for k in range(7)]
        for p, q in zip(arc, arc[1:]): m.poly('roof_two', [W3(*p, top - 14), W3(*q, top - 14), W3(e1, mid, rid)], [(0, 0), (1, 0), (.5, 3)])
        mx = (s0 + s1) / 2 + 2 * M; tw = 8.5 * M; tr = top + tw * 1.15   # the cross roof with its white gables
        for g_, end in ((-1, t0 - 4), (1, t1 + 4)):
            for h_ in (-1, 1): q = [W3(mx + h_ * (tw + 14), mid, top - 14), W3(mx + h_ * (tw + 14), end, top - 14), W3(mx, end, tr), W3(mx, mid, tr)]; m.quad('roof_two', *(q if g_ * h_ > 0 else [q[1], q[0], q[3], q[2]]), 3, 2.6)
            q = [W3(mx - tw, end - g_ * 3, top - 6), W3(mx + tw, end - g_ * 3, top - 6), W3(mx, end - g_ * 3, tr - 6)]; m.poly('white', q if g_ < 0 else [q[1], q[0], q[2]], [(0, 0), (4, 0), (2, 3)])
        for p in self.g['convex'](poly): m.flat('roof_red', [(*q, top) for q in p], 128)
        # The round tower: a square foot, two rings of windows, a slender dark spire.
        z1, z2, z3, z4 = tz + 15 * M, tz + 26 * M, tz + 36 * M, tz + 55 * M; w = 126; m.box('white', tx - w, ty - w, tz - 60, tx + w, ty + w, z1, 128); m.box('white', tx - w - 8, ty - w - 8, z1, tx + w + 8, ty + w + 8, z1 + 14, 128, bottom=True)
        m.lathe('cw_win', [(122, z1), (120, z2)], 8, 8, at=(tx, ty, 0)); m.lathe('white', [(120, z2), (132, z2 + 8), (132, z2 + 16), (112, z2 + 24)], 8, 8, at=(tx, ty, 0)); m.lathe('cw_win', [(112, z2 + 20), (110, z3)], 8, 8, at=(tx, ty, 0)); m.lathe('white', [(110, z3), (128, z3 + 8), (128, z3 + 18)], 8, 8, at=(tx, ty, 0)); m.lathe('roof_spire', [(134, z3 + 16), (84, z3 + 90), (40, z3 + 330), (0, z4)], 8, 5, at=(tx, ty, 0), v=lambda z: z / 128); m.box('gold', tx - 2, ty - 2, z4 - 20, tx + 2, ty + 2, z4 + 60); m.box('gold', tx - 2, ty - 16, z4 + 30, tx + 2, ty + 16, z4 + 34)
    def clocktower(self, c, turn, base):
        """The municipality's white tower with its clock, out of the long front."""
        m = self.walls; w = 118; z = base + 5 * 112 + 60; at = (c[0], c[1], 0); m.box('f_white', -w, -w, base - 60, w, w, z, 236, turn=turn, at=at); m.box('white', -w - 10, -w - 10, z, w + 10, w + 10, z + 12, 128, bottom=True, turn=turn, at=at); w = 92; k = Mesh(); [k.quad('clock', (-w, -w, 0), (w, -w, 0), (w, -w, 2 * w), (-w, -w, 2 * w)) for _ in (0,)]
        for i in range(4): m.put(k, (c[0], c[1], z + 12), turn + i * math.pi / 2)
        t = z + 12 + 2 * w; m.box('white', -w - 9, -w - 9, t, w + 9, w + 9, t + 10, 128, bottom=True, turn=turn, at=at); q = [(c[0] + (i * math.cos(turn) - j * math.sin(turn)) * (w + 6), c[1] + (i * math.sin(turn) + j * math.cos(turn)) * (w + 6)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for a, b in zip(q, q[1:] + q[:1]): m.poly('roof_dark', [(*a, t + 10), (*b, t + 10), (*c, t + 230)], [(0, 0), (1.4, 0), (.7, 2)])
        g = self.g; h = [(round(c[0] + (i * math.cos(turn) - j * math.sin(turn)) * 116), round(c[1] + (i * math.sin(turn) + j * math.cos(turn)) * 116)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g['world'].append(g['prism'](h, round(base - 60), round(z), g['HARD'])); h = [(round(c[0] + (x - c[0]) * .7), round(c[1] + (y - c[1]) * .7)) for x, y in h]; g['world'].append(g['prism'](h, round(z), round(t), g['HARD']))
    # ------------------------------------------------ things
    def put(self, name, p, turn=0, scale=1, r=None, solid=True, lift=0):
        """Stands a model on the ground (turn in degrees) with its blocks."""
        g = self.g; mesh, boxes = self.models[name]; x, y = round(p[0]), round(p[1]); z = math.floor(g['floor'](x, y)) + lift; turn = round(turn) % 360; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.placed.append((name, x, y, z, turn, round(scale, 2))); self.count[name] = self.count.get(name, 0) + 1
        for a, b, zl, d, e, zh in boxes if solid else ():
            q = [(round(x + scale * (i * c - j * s)), round(y + scale * (i * s + j * c))) for i, j in ((a, b), (d, b), (d, e), (a, e))]; g['world'].append(g['prism'](q, round(z + zl * scale), round(z + zh * scale), g['SOFT'] if name in TREES or name in ('bench', 'seat', 'stop', 'table', 'dead', 'dead2', 'crates') else g['HARD']))
        if r is None: bx = [abs(v) for b in boxes for v in (b[0], b[1], b[3], b[4])]; r = (max(bx) if bx else 8) * scale
        self.used.append(((x, y), r)); return z
    def trough(self, p, l, w, h=44, plant='hedge', turn=0, high=16):
        n = 'trough_%d_%d_%d_%s_%d' % (l, w, h, plant, high)
        if n not in self.models: self.models[n] = P_.planter(l, w, h, plant, high)
        f = self.g['floor']; a = math.radians(turn); c, s = math.cos(a), math.sin(a); hi = max(f(p[0] + i * l / 2 * c - j * w / 2 * s, p[1] + i * l / 2 * s + j * w / 2 * c) for i in (-1, 1) for j in (-1, 1)); self.put(n, p, turn, lift=round(hi - f(*p)), r=min(l, w) / 2 + 30)
        for i in (-1, 1): self.used.append(((p[0] + i * l / 3 * c, p[1] + i * l / 3 * s), w / 2 + 16))
    def wall(self, a, b, h=54, w=18, mat='white'):
        """A low stone wall that follows the ground in steps, with a red tiled cap."""
        g = self.g; l = math.dist(a, b); n = max(1, round(l / 128)); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        for i in range(n):
            p, q = [(a[0] + d[0] * l * k / n, a[1] + d[1] * l * k / n) for k in (i, i + 1)]; z = max(g['floor'](*p), g['floor'](*q)); lo = min(g['floor'](*p), g['floor'](*q)) - 20; s = strip(p, q, w / 2); g['world'].append(g['prism']([(round(x), round(y)) for x, y in s], round(lo), round(z + h), g['HARD'])); t = self.walls; L = l / n
            for x, y in zip(s, s[1:] + s[:1]): t.quad(mat, (*x, lo), (*y, lo), (*y, z + h), (*x, z + h), math.dist(x, y) / 128, (z + h - lo) / 128)
            o = strip(p, q, w / 2 + 6); A, B, C, D = o; r0, r1 = (*p, z + h + 10), (*q, z + h + 10); t.quad('roof_red', (*A, z + h), (*B, z + h), r1, r0, L / 128, .15); t.quad('roof_red', (*C, z + h), (*D, z + h), r0, r1, L / 128, .15); t.poly('white', [(*D, z + h), (*A, z + h), r0], [(0, 0), (1, 0), (.5, .5)]); t.poly('white', [(*B, z + h), (*C, z + h), r1], [(0, 0), (1, 0), (.5, .5)])
            self.used.append((((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 70))
    def holes(self):
        """Outlines of everything dug out of the ground: shell holes with their rims, trenches with their ramps."""
        if not hasattr(self, 'dug'):
            D = self.g['DIG']; turn = lambda q: q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; L = [[(c[0] + r * 1.36 * math.cos(i * math.pi / 5), c[1] + r * 1.36 * math.sin(i * math.pi / 5)) for i in range(10)] for c, r in D.craters] + [turn(list(q)) for q, _, m in D.shapes if m == 'mud'] + [turn(list(q)) for q in D.saps]; self.dug = [(q, box_of(q)) for q in L]
        return self.dug
    def in_hole(self, p): return any(b[0] < p[0] < b[2] and b[1] < p[1] < b[3] and self.g['inside'](p, q) for q, b in self.holes())
    def flat(self, mat, q, uv, lift):
        """Lays a piece on the ground and leaves out what would hang over a hole."""
        f = self.g['floor']; B = box_of(q); left = [q]
        for s, b in self.holes():
            if b[0] < B[2] and b[2] > B[0] and b[1] < B[3] and b[3] > B[1]: left = [o for l in left for o in split(l, s)[1]]
        (ax, ay), (bx, by), (cx, cy) = q[:3]; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        for l in left:
            T = []
            for x, y in l: k = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / det; m = ((y - ay) * (bx - ax) - (x - ax) * (by - ay)) / det; T.append(tuple(uv[0][i] + k * (uv[1][i] - uv[0][i]) + m * (uv[2][i] - uv[0][i]) for i in (0, 1)))
            self.trim.poly(mat, [(*x, f(*x) + lift) for x in l], T)
    def patch(self, p, r, mat, turn=0, n=4, lift=.9):
        """A picture laid over the ground, following it."""
        f = self.g['floor']; c, s = math.cos(turn), math.sin(turn); P = lambda i, j: (lambda x, y: (p[0] + x * c - y * s, p[1] + x * s + y * c))((i / n * 2 - 1) * r, (j / n * 2 - 1) * r)
        for i in range(n):
            for j in range(n): q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; self.flat(mat, q, [(a / n, b / n) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], lift)
    def sandbags(self, pts, rows=3):
        for a, b in zip(pts, pts[1:]):
            l = math.dist(a, b); n = max(1, round(l / 122)); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for i in range(n): t = (i + .5) / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); self.put('bags%d' % rows, p, ang, max(.8, l / n / 128), r=50)
    def fire(self, p, kind='flame', z=None, smoke='smoke', light=300):
        z = self.g['floor'](*p) if z is None else z; self.placed.append((kind, round(p[0]), round(p[1]), round(z), 0, 1)); self.count[kind] = self.count.get(kind, 0) + 1
        if smoke: self.placed.append((smoke, round(p[0]), round(p[1]), round(z + 20), 0, 1)); self.count[smoke] = self.count.get(smoke, 0) + 1
        self.g['entity'](classname='light', origin=(round(p[0]), round(p[1]), round(z + 50)), light=light, _color='1 .52 .2')
        self.burning.append((round(p[0]), round(p[1]), round(z + 30)))
    def firestair(self, a, b, s0, top, back=False):
        """Steel steps along the wall a to b, from s0 on up to the roof. Returns which part of the edge the landing takes."""
        g = self.g; m = self.walls; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); k = -1 if back else 1; at = lambda s, o: (a[0] + d[0] * s + d[1] * o, a[1] + d[1] * s - d[0] * o); z0 = max(g['floor'](*at(s0, o)) for o in (16, 64)); n = math.ceil((top - z0) / 16); rise = (top - z0) / n; run = 22; I, O, L = 15, 72, 98; iron = lambda q, lo, hi: g['world'].append(g['prism']([(round(x), round(y)) for x, y in (q if g['area'](q) > 0 else q[::-1])], round(lo), round(hi), g['HARD']))
        box = lambda mat, s, e, o, p, lo, hi: (lambda u, v: m.box(mat, u, -p, lo, v, -o, hi, 48, bottom=True, turn=math.atan2(d[1], d[0]), at=(*a, 0)))(min(s, e), max(s, e))
        for i in range(n - 1):
            s, e, z = s0 + k * i * run, s0 + k * (i + 1) * run, z0 + (i + 1) * rise; iron([at(s, I), at(e, I), at(e, O), at(s, O)], z - 14, z); box('iron', s, e + k * 3, I + 2, O - 2, z - 2.5, z); i % 2 == 0 and m.tube('iron', (*at((s + e) / 2, O - 1), z), (*at((s + e) / 2, O - 1), z + 36), 1, 1, 4)
        e = s0 + k * (n - 1) * run; f = e + k * 92; iron([at(e, 0), at(f, 0), at(f, L), at(e, L)], top - 8, top); iron([at(f, 4), at(f + k * 5, 4), at(f + k * 5, L), at(f, L)], top - 8, top + 36); iron([at(e, L), at(f, L), at(f, L + 4), at(e, L + 4)], top - 8, top + 36); box('iron', e, f, -14, L, top - 3, top + .5); za, zb = z0 + rise, top
        for o in (I, O):   # the beams that carry it, and the rail
            for w in (-1.6, 1.6): q = [(*at(s0, o + w), za - 13), (*at(e, o + w), zb - 13), (*at(e, o + w), zb - 1), (*at(s0, o + w), za - 1)]; q = q if (w > 0) == (k > 0) else q[::-1]; m.quad('rust', *q, 6, .2)
            q = [(*at(s0, o - 1.6), za - 1), (*at(s0, o + 1.6), za - 1), (*at(e, o + 1.6), zb - 1), (*at(e, o - 1.6), zb - 1)]; m.quad('rust', *(q if k < 0 else q[::-1]), .1, 6)
        m.tube('iron', (*at(s0, O - 1), za + 35), (*at(e, O - 1), zb + 36), 1.5, 1.5, 6); m.tube('iron', (*at(e, O - 1), zb + 36), (*at(e, L), zb + 36), 1.5, 1.5, 6); m.tube('iron', (*at(e, L), zb + 36), (*at(f, L), zb + 36), 1.5, 1.5, 6); m.tube('iron', (*at(f, L), zb + 36), (*at(f, 2), zb + 36), 1.5, 1.5, 6); [m.tube('iron', (*at(s, o), zb), (*at(s, o), zb + 36), 1.1, 1.1, 5) for s, o in ((e, O), (e, L), ((e + f) / 2, L), (f, L), (f, L / 2), (f, 4))]
        for s in [s0 + k * i * run for i in range(5, n - 1, 5)] + [f]: z = za + (zb - za) * min(1, abs(s - s0) / abs(e - s0)) - 12; [m.tube('rust', (*at(s, o), g['floor'](*at(s, o)) - 10), (*at(s, o), z), 2.4, 2.4, 6) for o in (I + 2, O - 2)]; s == f and iron([at(s - 3, O - 5), at(s + 3, O - 5), at(s + 3, O + 1), at(s - 3, O + 1)], g['floor'](*at(s, O)) - 10, z)
        self.used += [(at(s0 + (f - s0) * t, 42), 60) for t in (-.12, 0, .2, .4, .6, .8, 1)]; return sorted((e + k * 2, f))
    def stands(self, r0=24.3, rows=4, deep=46, rise=15, step=6):
        """Rows of stone steps to sit on round the sundial, left open where ways cross, and the hours let into the paving."""
        g = self.g; f = g['floor']; m = self.walls; c = self.round; pt = lambda a, r: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))); r0 *= M; out = r0 + rows * deep + 22; open_ = lambda a: any(self.on(pt(a, r), self.paths, 30) or self.on(pt(a, r), self.roads, 60) for r in (r0 - 20, r0 + deep * 2, out)) or abs((a + 180) % 360 - 180) < 47 or abs(a % 360 - 180) < 27 or not (g['ex0'] + 80 < pt(a, out)[0] < g['ex1'] - 80)
        use = [not open_(k * step) and not open_((k + 1) * step) and not open_((k + .5) * step) for k in range(360 // step)]; n = len(use); use = [u and (use[k - 1] or use[(k + 1) % n]) for k, u in enumerate(use)]; self.rows = sum(use)
        for k in range(n):
            if not use[k]: continue
            a, b = k * step, (k + 1) * step; lows = [f(*pt(x, r)) for x in (a, b) for r in (r0, out)]; run = k
            while use[run - 1] and run > k - n: run -= 1   # one height for a whole arc, so that its rows are level
            end = k
            while use[(end + 1) % n] and end < k + n: end += 1
            base = math.ceil(max(f(*pt(j * step, r)) for j in range(run, end + 2) for r in (r0, r0 + deep))); lo = math.floor(min(lows)) - 24
            for i in range(rows + 1):   # the last is a wall to lean on, and to hide behind
                p, q = r0 + i * deep, r0 + (i + 1) * deep if i < rows else out; z = base + (i + 1) * rise if i < rows else base + rows * rise + 36; z0 = base + i * rise if i else lo; A, B, C, D = pt(a, p), pt(b, p), pt(b, q), pt(a, q); mat = 'granite' if i == rows else 'concrete'
                s = [(round(x), round(y)) for x, y in (A, D, C, B)]; g['world'].append(g['prism'](s, lo, round(z), g['HARD']))
                m.quad(mat, (*B, z0), (*A, z0), (*A, z), (*B, z), .8, .2); m.quad('planks' if i < rows else mat, (*A, z), (*D, z), (*C, z), (*B, z), .5, 1)
                if i == rows: m.quad(mat, (*D, lo), (*C, lo), (*C, z), (*D, z), .8, 1)
                if not use[k - 1]: m.quad(mat, (*A, lo), (*D, lo), (*D, z), (*A, z), .5, .6)
                if not use[(k + 1) % n]: m.quad(mat, (*C, lo), (*B, lo), (*B, z), (*C, z), .5, .6)
            self.used += [(pt((a + b) / 2, r), 60) for r in (r0 + 20, r0 + deep * 2, out - 20)]
        for h in range(12):
            a = h * 30; p, q = pt(a, 18.5 * M), pt(a, (22.5 if h % 3 == 0 else 20.5) * M); self.flat('paint', strip(p, q, 9 if h % 3 == 0 else 5), [(0, 0), (1, 0), (1, 1), (0, 1)], 1.1)
        print('stands:', self.rows, 'pieces')
    def battle(self, dig):
        """The war's own things, set down before the city's, which then keep clear of them."""
        R, W, g = self.R, self.W, self.g; f = g['floor']; self.burning = []; S = self.star; rx, ry = g['RADIO']
        for a, b, da, db in dig.walls: za, zb = f(*a), f(*b); self.walls.quad('planks', (*b, zb - db - 3), (*a, za - da - 3), (*a, za + 1), (*b, zb + 1), math.dist(a, b) / 64, max(.05, (da + db) / 2 / 48))
        for a, b, side in dig.ledges: a, b = (b, a) if side > 0 else (a, b); za, zb = f(*a), f(*b); self.walls.quad('planks', (*a, za - war.DEEP - 2), (*b, zb - war.DEEP - 2), (*b, zb - war.DEEP / 2 + .5), (*a, za - war.DEEP / 2 + .5), math.dist(a, b) / 64, .4)
        for L in dig.lines: [self.used.append(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), 110)) for a, b in zip([L[0], *L], [*L, L[-1]]) for t in (0, .33, .66, 1)]; [self.used.append(((b[0] + (b[0] - a[0]) / math.dist(a, b) * 80, b[1] + (b[1] - a[1]) / math.dist(a, b) * 80), 80)) for a, b in ((L[1], L[0]), (L[-2], L[-1]))]
        for p, ang, l in dig.bags: self.put('bags2', p, ang, 1, r=40)
        for i, (p, d, k, side, o) in enumerate(dig.beds):   # the deep trenches: bags on the thrown-up earth, bits of houses and boards on the floor
            self.used += [((p[0] - d[1] * side * e, p[1] + d[0] * side * e), 92) for e in (-60, 60, 120)]; t = math.degrees(math.atan2(d[1], d[0]))
            if k < war.SAP * .8: continue
            if i % 5 not in (1, 4): self.put('bags2', (p[0] + d[1] * side * o, p[1] - d[0] * side * o), t + R.uniform(-6, 6), R.uniform(.92, 1.05), lift=13, r=30)
            i % 3 == 0 and self.put('debris%d' % (i % 2 * 2 + 1), (p[0] - d[1] * side * 12, p[1] + d[0] * side * 12), R.randrange(360), .55, r=5, lift=-round(k) - 1)
            if i % 4 == 2: self.put('hedgehog', (p[0] - d[1] * side * 150, p[1] + d[0] * side * 150), R.randrange(360), .8, r=10)
            if i % 2: z0 = f(*p) - k; m = Mesh(); [m.box('planks', -46, -13 + j * 9, 0, 46, -6 + j * 9, 2.2, 64, turn=R.uniform(-.06, .06)) for j in range(3)]; self.walls.put(m, (p[0], p[1], z0 + .6), math.radians(t))
        for i, (c, r) in enumerate(dig.craters):
            n = 14
            for k in range(n):   # scorched ground round the hole
                a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n; q = [(c[0] + r * s * math.cos(t), c[1] + r * s * math.sin(t)) for s, t in ((1.3, a), (2.5, a), (2.5, b), (1.3, b))]; self.trim.poly('scorch', [(*p, f(*p) + .8) for p in q], [(.5 + .5 * s * math.cos(t), .5 + .5 * s * math.sin(t)) for s, t in ((.45, a), (1, a), (1, b), (.45, b))])
            self.used.append((c, r * 1.5)); a = R.uniform(0, 6.3); self.put('debris%d' % (i % 3 + 1), (c[0] + r * 1.5 * math.cos(a), c[1] + r * 1.5 * math.sin(a)), R.randrange(360), r=10)
        # wrecks: a tank before the cathedral, one at the radio, a lorry burnt out on the crossing and one near the Axis start
        self.put('churchill', W((133, -27)), 158, r=170); self.put('churchtower', W((142, -24.5)), 40, 1, lift=-4); self.fire(W((134, -27)), 'flame', f(*W((134, -27))) + 52, 'bigsmoke', 340)
        self.put('jagd', W((-4, -36)), 24, r=190)
        for u, v, t in ((75, -12, 64), (-34, 20, -20), (345, -30, 80)):
            p = W((u, v)); c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); self.put('blitz', p, t, r=60); [self.put(n, (p[0] + x * c, p[1] + x * s), t, lift=21, r=70) for n, x in (('blitzback', 62), ('blitzfront', 226))]; self.used.append(((p[0] + 140 * c, p[1] + 140 * s), 110))
        p = W((75, -12)); self.fire((p[0] + 60, p[1] + 110), 'flame', f(*p) + 50, 'smoke')
        # sandbag positions: round the radio, before the flag, at both guns, over the big street
        for k in range(4): a = math.radians(-18.5 + 45 + 90 * k); c = (rx + 290 * math.cos(a), ry + 290 * math.sin(a)); d = (-math.sin(a), math.cos(a)); self.sandbags([(c[0] - d[0] * 120 - math.cos(a) * 50, c[1] - d[1] * 120 - math.sin(a) * 50), (c[0] - d[0] * 62, c[1] - d[1] * 62), (c[0] + d[0] * 62, c[1] + d[1] * 62), (c[0] + d[0] * 120 - math.cos(a) * 50, c[1] + d[1] * 120 - math.sin(a) * 50)])
        for L in (((198, 1), (200, 4), (200, 8)), ((184, 13), (188, 15), (193, 15)), ((154, 9.5), (158, 9.5), (161, 7)), ((66, 1), (68, -2), (68, -6)), ((93, -5), (97, -6.5), (101, -7.8)), ((54, -24), (57, -27), (57, -31)), ((38, -2), (42, -3.4), (46, -4.8)), ((-30, 2), (-26, .6), (-22, -.8)), ((226, 9), (229, 11), (229, 14)), ((110, -46), (114, -46), (117, -48)), ((92, -66), (90, -62), (92, -58)), ((262, 9), (262, 13)), ((340, 6), (344, 7), (348, 6)), ((410, 3), (412, 6), (412, 10)), ((470, -6), (470, -2), (474, 1)), ((530, 4), (532, 8), (532, 12)), ((530, -4), (532, -8), (532, -12))): self.sandbags([W(p) for p in L])
        for u, v, t in ((70, 7, 70), (74, 9, 250), (104, -14, 72), (108, -15.5, 72), (60, -22, -18), (160, 2, 80), (214, -3, 90), (236, 8, 100), (248, 6, 80), (-12, 4, -18), (30, -4, -18), (338, 12, 90), (378, -4, 90), (430, 2, 90), (505, 6, 90), (100, -50, 30), (128, -56, 120), (22, -46, 70), (-30, -44, 10)): self.free(W((u, v)), 50, False, False) and self.put('wire', W((u, v)), t, r=80)
        for u, v in ((58, 2), (61, -1.5), (64, -5), (152, -28), (155, -31.5), (158, -34), (50, -40), (47, -46), (82, 24), (86, 26), (214, 4), (336, 2), (336, -4), (366, 4), (420, 0), (424, -3), (480, 3), (520, -1), (30, 8), (-48, 14), (244, -3)): self.free(W((u, v)), 34, False, False) and self.put('hedgehog', W((u, v)), R.randrange(360), r=40)
        for u, v, t in ((64, 9, 20), (67, 13, 110), (40, -52, 80), (45, -54, 80), (170, -34, 60), (172, -29, 60)): self.free(W((u, v)), 40, False, False) and self.put('teeth', W((u, v)), t, r=50)
        for u, v in ((195, 12), (156, -2), (8, -18), (-3, -30), (100, -36), (240, 20), (590, -14), (590, 15), (-58, 24), (66, 4), (364, -12)): self.free(W((u, v)), 40, False, False) and self.put('crates', W((u, v)), R.randrange(360), r=45)
        for p, ang, l in self.fallen:
            for k in range(max(1, round(l / 260))): q = (p[0] + (k - (round(l / 260) - 1) / 2) * 190 * math.cos(math.radians(ang)), p[1] + (k - (round(l / 260) - 1) / 2) * 190 * math.sin(math.radians(ang))); self.free(q, 60, False, False, -200) and self.put(R.choice(('heap1', 'heap2')), q, ang + R.uniform(-15, 15), R.uniform(.9, 1.25), r=110)
        for i, p in enumerate(self.fires):
            self.fire(p[:2], 'flame' if i % 4 else 'bigflame', p[2], 'bigsmoke' if i % 4 in (0, 1) else 'smoke', 330)
        for u, v, k, s in war.FIRES: self.free(W((u, v)), 30, False, False) and (self.fire(W((u, v)), k, smoke=s, light=300), self.patch(W((u, v)), 130, 'scorch'), self.put('debris%d' % (int(u) % 3 + 1), W((u, v)), int(u * 7) % 360, .8, r=60))
        for u, v, h in war.COLUMNS: p = W((u, v)); self.placed.append(('column', round(p[0]), round(p[1]), round(f(*p) + h), 0, 1)); self.count['column'] = self.count.get('column', 0) + 1
        for u, v in ((84, -58), (121, -66), (-30, -48), (168, 15), (232, -10), (110, 24), (376, 16), (455, -14), (252, 12), (20, 40), (560, 24), (540, -22)): self.free(W((u, v)), 40) and self.put(R.choice(('dead', 'dead2')), W((u, v)), R.randrange(360), R.uniform(.85, 1.15))
        k = 0
        while k < 120:   # dirt, cracks and bits of houses all over
            p = (R.uniform(g['ex0'] + 200, g['ex1'] - 200), R.uniform(-g['ey'] + 200, g['ey'] - 200)); k += 1
            if p[0] / M + g['MID'] < 150 or k % 3 == 0:
                if self.free(p, 60, False, False, 0): self.patch(p, R.uniform(90, 230), 'grime', R.uniform(0, 6)); k % 2 and not any(math.dist(p, c) < 300 for c, r in dig.craters) and self.on_stone(p) and self.patch((p[0] + 60, p[1]), R.uniform(60, 130), 'cracks', R.uniform(0, 6), 3, 1); k % 4 == 0 and self.put('debris%d' % (k % 3 + 1), p, R.randrange(360), R.uniform(.7, 1.2), r=5)
        for k in range(150):   # lawns trodden and driven to mud
            p = (R.uniform(g['ex0'] + 200, g['ex1'] - 200), R.uniform(-g['ey'] + 200, g['ey'] - 200))
            if any(g['inside'](p, q) for q in self.lawns) and not self.on_stone(p) and self.free(p, 40, False, False, 0): self.patch(p, R.uniform(110, 300), 'mire', R.uniform(0, 6), 4)
    def on_stone(self, p): return self.on(p, self.roads) or self.on(p, self.paths) or (any(self.g['inside'](p, q) for q in self.paved) and not any(self.g['inside'](p, q) for q in self.lawns))
    def furnish(self):
        R = self.R; W = self.W; g = self.g; rx, ry = g['RADIO']; inside = g['inside']; MID = g['MID']; O = W((0, 1)); L = lambda e, f: (O[0] + (e * E1[0] + f * F1[0]) * M, O[1] + (e * E1[1] + f * F1[1]) * M); deg = math.degrees(TURN); S = self.star
        # --- the churchyard: a low white wall with turrets at its two gates
        YARD = [W(p) for p in ((145, 37), (147.5, 29), (161, 12.5), (188, 21.5), (224.5, 36), (227, 58), (219, 71), (198, 80.5), (178, 76.5), (151, 58))]
        for a, b in zip(YARD, YARD[1:] + YARD[:1]):
            l = math.dist(a, b); n = max(1, round(l / 40)); pt = lambda i: (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); ok = [not self.on(pt(i + .5), self.paths, 34) for i in range(n)]; i = 0
            while i < n:
                j = i
                while j < n and ok[j]: j += 1
                if j > i:
                    self.wall(pt(i), pt(j), 62)
                    for e, q in ((i, i), (j, j)):
                        if 0 < e < n: self.put('turret', pt(q), 0, .8)
                i = j + 1 if j == i else j
        # --- Resurrection Square: fountain where it really is, troughs and trees in rows round the transmitter
        self.put('fountain', O, r=230)
        for e, f, l, t, k in ((-22, -12, 200, 0, 'hedge'), (26, -11, 200, 0, 'flower'), (-8, -17, 60, 0, 'flower'), (-31, -27, 200, 90, 'hedge'), (30, -24, 200, 90, 'hedge'), (14, -40, 220, 0, 'hedge'), (-14, -40, 200, 0, 'flower'), (-40, -46, 200, 0, 'hedge'), (40, -44, 200, 90, 'flower'), (44, -12, 180, 90, 'hedge'), (-46, -8, 200, 90, 'flower'), (0, -54, 200, 0, 'hedge'), (28, -54, 200, 0, 'hedge')): self.free(L(e, f), 60) and self.trough(L(e, f), l, 60, 44, k, deg + t)
        for f in (-20, -33, -48): [self.put('young', L(e, f), R.randrange(360), R.uniform(.95, 1.15)) for e in range(-44, 50, 9) if self.free(L(e, f), 40)]
        for f in (-15, -37, -57): [self.put('lamp2', L(e, f), deg + 90) for e in range(-40, 50, 20) if self.free(L(e, f), 20)]
        for e, f, t in [(e, -23, 180) for e in (-20, 20, 38)] + [(e, -36, 0) for e in (-36, -24, 24, 36)] + [(e, 8, 0) for e in (-14, 12)] + [(e, -51, 0) for e in (-30, -12, 14)]:
            if self.free(L(e, f), 34): self.put('bench', L(e, f), deg + t); self.free(L(e + 2, f), 12) and self.put('bin', L(e + 2, f))
        for e, n_ in ((-13.5, 'flag1'), (-9, 'flag2'), (-4.5, 'flag3')): self.put(n_, L(e, -8), deg + 12, r=40)
        for e, f in ((-36, -18), (-38, -22), (-33, -20)): self.free(L(e, f), 50) and self.put('table', L(e, f), R.randrange(360))
        self.put('kiosk', L(-42, -30), deg + 90); self.put('kioskgreen', L(47, -30), deg + 90)
        # --- the park of the sun discs: benches in a ring, old trees on the lawns
        self.put('discs', S, 15, 1.15)
        for i in range(8):
            a = i * .7854 + .2; p = (S[0] + 410 * math.cos(a), S[1] + 410 * math.sin(a))
            if self.free(p, 26, path=False) and not self.on(p, self.paths, 18): self.put('bench', p, math.degrees(a) - 90)
        # --- before the cathedral: troughs, a newsstand, the town's map
        for u, v, l, t, k in ((207, 9, 200, 0, 'flower'), (206, -6, 200, 90, 'hedge'), (176, 1, 200, 90, 'hedge'), (166, -6, 200, 0, 'hedge'), (134, 14, 200, 90, 'hedge'), (122, -17, 200, deg, 'flower'), (148, -20, 180, deg, 'hedge'), (222, -7, 160, 0, 'hedge'), (252, 9, 200, 90, 'hedge'), (254, -9, 160, 90, 'hedge'), (74, 8, 180, 70, 'flower'), (92, -22, 200, deg, 'hedge')): self.free(W((u, v)), 50, path=False) and self.trough(W((u, v)), l, 56, 44, k, t)
        self.put('board', W((171, -14.5)), deg); self.put('kioskrust', W((164.5, -17.2)), deg); self.put('juniper', W((172, 24)), 0, 1.3); self.put('juniper', W((180, 27)), 90, 1.2); self.put('juniper', W((206, 35)), 40, 1.4); self.put('juniper', W((214, 40)), 200, 1.1)
        # --- the bus at its stop, in Aušros alėja
        main = min((r for r in self.roads if r[2] in MAINS or r[2] == 'residential'), key=lambda r: self.near(W((112, -20)), r[0])[0]); p = W((112, -20)); d = self.near(p, main[0])[1]; l = math.hypot(*d); d = (d[0] / l, d[1] / l); n = (-d[1], d[0]); i = min(range(len(main[0]) - 1), key=lambda i: self.near(p, main[0][i:i + 2])[0]); a = main[0][i]; t = (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]; c = (a[0] + d[0] * t, a[1] + d[1] * t); k = 1 if n[1] > 0 else -1; ang = math.degrees(math.atan2(d[1], d[0]))
        self.put('bus', (c[0] + n[0] * k * (main[1] - 62), c[1] + n[1] * k * (main[1] - 62)), ang); self.put('stop', (c[0] + n[0] * k * (main[1] + 64), c[1] + n[1] * k * (main[1] + 64)), ang if k > 0 else ang + 180)
        self.put('archer', self.round, 180)
        for k in range(8):
            a = (k + .5) * math.pi / 4; self.trough((self.round[0] + 15.5 * M * math.cos(a), self.round[1] + 15.5 * M * math.sin(a)), 130, 46, 34, 'flower' if k % 2 else 'hedge', math.degrees(a) + 90, 8)
        # --- cover along the walk and the side streets
        for i, c in enumerate(g['COVER']): u, v, l, w = c[:4]; h = c[4] if len(c) > 4 else 44; long = l >= w; p = W((u, v)); self.free(p, 50, False, False) and self.trough(p, max(l, w), min(l, w), h, 'hedge' if h > 50 or i % 2 else 'flower', 0 if long else 90, 14)
        # --- parked cars in the quiet streets, a few left in the big ones
        paints = ['c_vaz2101', 'c_zaz', 'c_volga', 'c_moskvich', 'c_vaz2199', 'c_euro80', 'c_uaz', 'c_raf', 'c_vaz2199', 'c_euro80'] + ['b_vaz2101', 'b_vaz2199'] * 4 + ['b_zaz', 'b_raf']
        for l, w, h, b in self.roads:
            if w < 1.6 * M: continue
            for a, c in zip(l, l[1:]):
                z = math.dist(a, c)
                if z < 300: continue
                d = ((c[0] - a[0]) / z, (c[1] - a[1]) / z); ang = math.degrees(math.atan2(d[1], d[0]))
                for s in (-1, 1):
                    t = 160 + R.uniform(0, 160)
                    while t < z - 150:
                        p = (a[0] + d[0] * t - d[1] * s * (w - 44), a[1] + d[1] * t + d[0] * s * (w - 44)); t += R.uniform(215, 330)
                        if R.random() < (.5 if h in ('residential', 'service') else .2) and self.free(p, 70, road=False, path=True, house=10) and not any(math.dist(p, x) < v + 120 for x, _, v in self.zebras) and not self.on(p, [o for o in self.roads if o[0] is not l], 10): (lambda n: (self.put(n, p, ang + (180 if s > 0 else 0) + (R.uniform(-2, 2) if n[0] == 'c' else R.uniform(-16, 16)), r=100), n[0] == 'b' and self.patch(p, 150, 'scorch', 0), n[0] == 'b' and R.random() < .34 and self.fire(p, 'lowflame', g['floor'](*p) + 34, 'smoke', 260)))(R.choice(paints))
        # --- lamps along the streets
        for l, w, h, b in self.roads:
            if h == 'service': continue
            go = 200
            for a, c in zip(l, l[1:]):
                z = math.dist(a, c)
                if z < 10: continue
                d = ((c[0] - a[0]) / z, (c[1] - a[1]) / z); t = go
                while t < z:
                    s = 1 if int(t / 700 + len(self.placed)) % 2 else -1; p = (a[0] + d[0] * t - d[1] * s * (w + 26), a[1] + d[1] * t + d[0] * s * (w + 26))
                    if self.free(p, 14): self.put('lamp', p, math.degrees(math.atan2(-d[0] * s, d[1] * s)), 1.3); t += 700
                    else: t += 90
                go = max(0, t - z)
        # --- along the ways in the parks: a lamp, a bench, a lamp, on alternate sides
        k = 0
        for l, w, h, b in self.paths:
            for a, c in zip(l, l[1:]):
                z = math.dist(a, c); u = (a[0] + c[0]) / 2 / M + MID
                if z < 230: continue
                d = ((c[0] - a[0]) / z, (c[1] - a[1]) / z); t = 110
                while t < z - 90:
                    k += 1; s = 1 if k // 2 % 2 else -1; q = lambda o, t=t, s=s: (a[0] + d[0] * t - d[1] * s * o, a[1] + d[1] * t + d[0] * s * o); ang = math.degrees(math.atan2(d[1], d[0])) + (0 if s > 0 else 180)
                    if k % 2: self.free(q(w + 16), 10) and self.put('parklamp', q(w + 16))
                    elif self.free(q(w + 24), 24): self.put('bench', q(w + 24), ang); e = (q(w + 24)[0] + d[0] * 62, q(w + 24)[1] + d[1] * 62); k % 4 == 0 and self.free(e, 9) and self.put('bin', e)
                    t += 330
        # --- hedges round two lawns on the college's side
        for e in g['E']:
            if e.get('tags', {}).get('barrier') == 'hedge' and 'geometry' in e:
                q = [W(g['uv'](*g['xy'](p))) for p in e['geometry']]
                for a, c in zip(q, q[1:]):
                    z = math.dist(a, c); n = max(1, round(z / 190)); ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
                    for i in range(n):
                        t = (i + .5) / n; p = (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t); name = 'hedge_%d' % round(z / n + 6)
                        if name not in self.models: self.models[name] = P_.hedge(round(z / n + 6))
                        if g['ex0'] + 90 < p[0] < g['ex1'] - 90 and abs(p[1]) < g['ey'] - 90 and not self.on(p, self.paths, 30) and not self.on(p, self.roads, 20) and self.free(p, 20, False, False, 0): self.put(name, p, ang, r=30)
        # --- trees: thick by the cathedral and in the park, thinner in the yards
        def sow(shape, gap, kinds, big):
            a, b, c, d = box_of(shape) if shape else (g['ex0'], -g['ey'], g['ex1'], g['ey']); y = b + gap * .4
            while y < d:
                x = a + gap * (.3 + .5 * R.random())
                while x < c:
                    p = (x + R.uniform(-.28, .28) * gap, y + R.uniform(-.28, .28) * gap); x += gap
                    if (not shape or (inside(p, shape) and self.near(p, shape + shape[:1])[0] > 40)) and (shape or not any(inside(p, q) for q in self.paved)) and self.free(p, 46, house=150): self.put(R.choice(kinds), p, R.randrange(360), R.uniform(*big), r=gap * .3)
                y += gap
        for q in self.lawns:
            u = sum(p[0] for p in q) / len(q) / M + MID; area = abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))) / 2 / M / M
            if u > 340: continue
            church = 138 < u < 262; sow(q, (265 if church else 300) if area > 200 else 240, ['lime1', 'oak1', 'oak2', 'maple', 'lime1'] if church else ['lime1', 'lime2', 'oak2', 'oak1', 'lime2', 'maple'], (.95, 1.2) if church else (.85, 1.1))
        sow(None, 620, ['lime2', 'oak2', 'lime1', 'fir', 'lime2'], (.8, 1.05))
        self.models = {n: v for n, v in self.models.items() if n in self.count}
        W_ = {k: sum(len(p[0]) - 2 for p in L) for k, L in self.walls.by.items()}; print('walls', self.walls.tris, sorted(W_.items(), key=lambda t: -t[1])[:16]); print('trim', self.trim.tris); N_ = {n: self.models[n][0].tris * k for n, k in self.count.items() if n in self.models}; print('heaviest', sorted(N_.items(), key=lambda t: -t[1])[:14])
        print('things', sum(self.count.values()), 'triangles', sum(self.models[n][0].tris * k for n, k in self.count.items()), {n: k for n, k in self.count.items() if not n.startswith('trough')}, 'troughs', sum(k for n, k in self.count.items() if n.startswith('trough')))
TREES = ('lime1', 'lime2', 'oak1', 'oak2', 'maple', 'fir', 'young')
