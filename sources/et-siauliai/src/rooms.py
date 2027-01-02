# Houses people can enter: a corner or an end of a block, up to three storeys with stairs, real doors and windows; roof: the stairs go on to the roof.
# ROOMS: which house and front (metres), how many windows of the front (None: all), how many of the front before and after it, and what is open
# in each: D door, W window, . closed. First the street level, then the storey above; sides in the order the outline runs (anticlockwise).
import math
M = 32; THICK = 12
ROOMS = {
    183428081: dict(front=(354, 33), bays=None, before=3, after=3, open=(('.D.', 'W.W', '.W.'), ('W..D', 'WW.W', 'W.WW'), ('...', 'W.W', '.W.'))),      # flats before the barricade
    173159327: dict(front=(232.5, -21), bays=None, before=3, after=3, open=(('.D.', 'W.W', 'WWW'), ('W.W', 'W.W', 'WW.'), ('...', 'W.W', 'W..'))),     # flats at the head of the steps, over the long trench
    181841717: dict(front=(193, -24), bays=None, before=3, after=3, roof=True, open=(('.D.', '.W.', 'W.W'), ('WD.W', 'W.WW', 'W.WW'), ('...', 'W..', 'W.W'))),     # the corner across from the cathedral's flag
    61281969: dict(front=(7, -77), bays=5, before=3, after=0, roof=True, open=(('.D.', 'W.W', 'W.W'), ('W.D.W', 'WW.WW', 'W.W.W'), None)),                   # shops on the south side of Resurrection Square
}
DECKS = {181841717, 61281969, 771872063, 183428054, 321241945}   # houses with a flat roof to stand on
STAIRS = {771872063: ((-56, -14.5), .9, True), 183428054: ((249.5, 81.5), .12, False), 321241945: ((235, 50), .03, False)}   # a steel stair outside: middle of its wall, where it starts along it, and whether it runs back
WX, WY = (.272, .728), (.272, .758); DX, DY = (.21, .79), (0, .9)   # openings as parts of one window's piece of wall
def find(i, q, base, shop, mid):
    """The room in a house's outline q, or None: its four corners, and the front and first window of each side."""
    r = ROOMS.get(i)
    if not r: return None
    n = len(q); L = [math.dist(q[k], q[(k + 1) % n]) for k in range(n)]; D = lambda k: ((q[(k + 1) % n][0] - q[k][0]) / L[k], (q[(k + 1) % n][1] - q[k][1]) / L[k])
    at = lambda k: ((q[k][0] + q[(k + 1) % n][0]) / 2 / M + mid, (q[k][1] + q[(k + 1) % n][1]) / 2 / M); e = min((k for k in range(n) if L[k] > 250), key=lambda k: math.dist(at(k), r['front']))
    if math.dist(at(e), r['front']) > 3: return None
    nb = lambda k: max(1, round(L[k] / 104)); w = lambda k: L[k] / nb(k); p, x = (e - 1) % n, (e + 1) % n; deep = r['before'] * w(p); a, b = q[e], q[x]; dp, de, dx = D(p), D(e), D(x)
    if r['bays']: b = (a[0] + de[0] * r['bays'] * w(e), a[1] + de[1] * r['bays'] * w(e)); dx = (-dp[0], -dp[1])
    P = [(a[0] - dp[0] * deep, a[1] - dp[1] * deep), a, b, (b[0] + dx[0] * deep, b[1] + dx[1] * deep)]
    sides = [(p, nb(p) - r['before']), (e, 0), (x, 0) if r['after'] else None, None]; h = 128 if shop else 112; z0, z1 = base + 6, base + h
    cells = {}
    for s, o in zip(sides, r['open'] + (None,)):
        if s:
            for k, row in enumerate(o):
                for j, c in enumerate(row): cells[s[0], s[1] + j, k] = c
    K = max(len(s) for o in r['open'] if o for s in [o]); Z = [z0] + [z1 + 112 * k for k in range(K - 1)]   # the floors
    return dict(P=P, sides=sides, cells=cells, z0=z0, z1=z1, Z=Z, top=Z[-1] + 108, w=w, L=L, base=base, h=h, roof=bool(r.get('roof')))
def grown(P, k):
    c = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4); return [(p[0] + (k if p[0] > c[0] else -k), p[1] + (k if p[1] > c[1] else -k)) for p in P]
def frame(mesh, mat, at, s0, s1, z0, z1, kind, o, uv, inward=False):
    """A piece of wall round an opening, seen from outside or from the room."""
    X, Y = (DX, DY) if kind == 'D' else (WX, WY); w, h = s1 - s0, z1 - z0
    for a, b, c, d in ((0, 0, X[0], 1), (X[1], 0, 1, 1), (X[0], 0, X[1], Y[0]), (X[0], Y[1], X[1], 1)):
        if c - a < .001 or d - b < .001: continue
        q = [(a, b), (c, b), (c, d), (a, d)]; q = q[::-1] if inward else q; mesh.poly(mat, [(*at(s0 + i * w, o), z0 + j * h) for i, j in q], [uv(i, j) for i, j in q])
def facade(city, at, s0, s1, z0, z1, kind, sheet, k):
    """The outside of an open window or door with its reveal."""
    m = city.walls; U, V = (k % 4) / 4 + .002, 1 - (k // 4 + 1) / 2 + .003; frame(m, sheet or 'plaster', at, s0, s1, z0, z1, kind, 0, (lambda i, j: (U + i * .246, V + j * .494)) if sheet else lambda i, j: (i, j))
    X, Y = (DX, DY) if kind == 'D' else (WX, WY); A, B = s0 + X[0] * (s1 - s0), s0 + X[1] * (s1 - s0); C, D = z0 + Y[0] * (z1 - z0) + (6 if kind == 'D' else 0), z0 + Y[1] * (z1 - z0); T = -THICK - 1
    for p in (((A, T, D), (B, T, D), (B, 0, D), (A, 0, D)), ((A, 0, C), (A, T, C), (A, T, D), (A, 0, D)), ((B, T, C), (B, 0, C), (B, 0, D), (B, T, D)), ((A, 0, C), (B, 0, C), (B, T, C), (A, T, C))): m.quad('plaster' if kind == 'W' else 'concrete', *[(*at(s, o), z) for s, o, z in p], .3, .8)
    for s in (A - 4, B): m.quad('planks', (*at(s, 1), C), (*at(s + 4, 1), C), (*at(s + 4, 1), D), (*at(s, 1), D), .1, 1)
    m.quad('planks', (*at(A - 4, 1), D), (*at(B + 4, 1), D), (*at(B + 4, 1), D + 4), (*at(A - 4, 1), D + 4), 1, .1)
T0, W = 84, 80   # where the first flight starts along the fourth side, and how wide it is
def flight(r, k):
    """Flight k: how many steps, and its own ways along and across. Every other one runs back beside the first, or people would hit their heads."""
    Z = r['Z'] + [r['top']]; n = math.ceil((Z[k + 1] - Z[k]) / 16); end = T0 + (math.ceil((Z[1] - Z[0]) / 16) - 1) * 24; a, b = r['P'][3], r['P'][0]; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); at = lambda s, o: (a[0] + d[0] * s + d[1] * o, a[1] + d[1] * s - d[0] * o)
    return n, (lambda s, o: at(end + T0 - s, o - W - 4)) if k % 2 else at
def stairwell(r, k):
    """The opening in the floor over flight k: it starts before the first step, so that nobody has to duck."""
    n, at = flight(r, k); e = T0 + (n - 1) * 24; q = [at(s, o) for s, o in ((T0 - 28, -W - 2), (e, -W - 2), (e, 2), (T0 - 28, 2))]; return q if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
def build(city, r):
    """Blocks and everything seen inside. The house's own solid was left out here (gen.house)."""
    g, m = city.g, city.walls; P, z0, z1, top, Z = r['P'], r['z0'], r['z1'], r['top'], r['Z']; I = lambda q: [(round(x), round(y)) for x, y in q]; solid = lambda q, lo, hi, tex=None: g['world'].append(g['prism'](I(q if g['area'](q) > 0 else q[::-1]), round(lo), round(hi), tex or g['HARD']))
    def side(j):
        a, b = P[j], P[(j + 1) % 4]; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); return l, lambda s, o=0: (a[0] + d[0] * s + d[1] * o, a[1] + d[1] * s - d[0] * o)
    slab = lambda at, a, b, o0, o1: [at(a, o0), at(b, o0), at(b, o1), at(a, o1)]
    solid(P, min(g['floor'](*p) for p in P) - 40, z0); m.flat('planks', [(*p, z0 + .5) for p in P], 64)
    for j in range(4):
        l, at = side(j); s_ = r['sides'][j]
        for k, lo in enumerate(Z):
            hi = Z[k + 1] if k + 1 < len(Z) else top; paper = ('room', 'room2')[k % 2]; base = r['base'] if k == 0 else lo; h = r['h'] if k == 0 else 112 if k + 1 < len(Z) or not r['roof'] else hi - lo; W_ = 112 if k else h   # W_: a window's piece of wall; the last one under a roof is higher
            if not s_: m.quad(paper, (*at(l, -1), lo), (*at(0, -1), lo), (*at(0, -1), hi), (*at(l, -1), hi), l / 128, 1); continue
            e, x0 = s_; w = r['w'](e); n = round(l / w + .3)
            if l - n * w > .5: solid(slab(at, n * w, l, -THICK, 0), base - 4, base + h); m.quad(paper, (*at(l, -THICK), lo), (*at(n * w, -THICK), lo), (*at(n * w, -THICK), hi), (*at(l, -THICK), hi), (l - n * w) / 128, 1)   # what the windows leave over
            for i in range(n):
                a, b = i * w, min(l, (i + 1) * w); c = r['cells'].get((e, x0 + i, k), '.')
                if b - a < 2: continue
                if c == '.': solid(slab(at, a, b, -THICK, 0), base - 4, base + h); m.quad(paper, (*at(b, -THICK), lo), (*at(a, -THICK), lo), (*at(a, -THICK), hi), (*at(b, -THICK), hi), (b - a) / 128, 1); continue
                X, Y = (DX, DY) if c == 'D' else (WX, WY); A, B, C, D = a + X[0] * w, a + X[1] * w, base + Y[0] * W_, base + Y[1] * W_
                for q, u, v in (((a, A), base - 4, base + h), ((B, b), base - 4, base + h), ((A, B), D, base + h)) + ((((A, B), base - 4, C),) if c == 'W' else ()): solid(slab(at, *q, -THICK, 0), u, v)
                if h > W_: m.quad(paper, (*at(b, -THICK), base + W_), (*at(a, -THICK), base + W_), (*at(a, -THICK), base + h), (*at(b, -THICK), base + h), (b - a) / 128, .15)
                frame(m, paper, at, a, b, base, base + W_, c, -THICK, lambda i, j: (i * .8, j), True)
                if c == 'D':
                    m.quad('granite', (*at(A, .5), base - 20), (*at(B, .5), base - 20), (*at(B, .5), z0 + .5), (*at(A, .5), z0 + .5), 1, .2)
                    p = at(a + w / 2, 40); drop = z0 - g['floor'](*p); steps = max(0, math.ceil(drop / 16) - 1); city.used.append((at(a + w / 2, 90 + steps * 26), 80))
                    for t in range(steps):   # steps down to the street
                        u, v = A - 22, B + 22; z = z0 - (t + 1) * drop / (steps + 1); q = slab(at, u, v, t * 26, (t + 1) * 26); q = [q[1], q[0], q[3], q[2]] if g['area'](q) < 0 else q; solid(q, z - 90, z)
                        zl = z - 90; c0, c1, c2, c3 = at(u, t * 26), at(v, t * 26), at(v, (t + 1) * 26), at(u, (t + 1) * 26); m.quad('granite', (*c3, z), (*c2, z), (*c1, z), (*c0, z), 1, .3); m.quad('granite', (*c3, zl), (*c2, zl), (*c2, z), (*c3, z), 1, .7); m.quad('granite', (*c0, zl), (*c3, zl), (*c3, z), (*c0, z), .3, .7); m.quad('granite', (*c2, zl), (*c1, zl), (*c1, z), (*c2, z), .3, .7)
    # stairs along the fourth side, one flight over the other, and each floor above with its opening
    for k, lo in enumerate(Z if r['roof'] else Z[:-1]):
        hi = Z[k + 1] if k + 1 < len(Z) else top; n, at = flight(r, k); t0 = T0; rise = (hi - lo) / n; roof = k + 1 == len(Z); hole = stairwell(r, k); back = k % 2; quad = lambda mat, a, b, c, d, u=1, v=1: m.quad(mat, *((b, a, d, c) if back else (a, b, c, d)), u, v)
        for i in range(n - 1):
            a, b, z = t0 + i * 24, t0 + (i + 1) * 24, lo + (i + 1) * rise; u = lo if k == 0 else max(lo, z - 20); q = slab(at, a, b, -W, 0); solid(q, u - 4 * (k == 0), z, g['SOFT'])
            quad('planks', (*at(a, -W), z + .3), (*at(b, -W), z + .3), (*at(b, 0), z + .3), (*at(a, 0), z + .3), .3, .8); quad('concrete', (*at(a, 0), z - rise), (*at(a, -W), z - rise), (*at(a, -W), z), (*at(a, 0), z), .6, .15); quad('plaster', (*at(b, -W), u), (*at(a, -W), u), (*at(a, -W), z), (*at(b, -W), z), .2, (z - u) / 128)
            if k: quad('plaster', (*at(a, 0), u), (*at(b, 0), u), (*at(b, 0), z), (*at(a, 0), z), .2, (z - u) / 128)
            if u > lo: quad('plaster', (*at(a, -W), u), (*at(a, 0), u), (*at(b, 0), u), (*at(b, -W), u), .2, .5)
        for i in range(n - 2) if k else ():   # the steps from behind
            b, z = t0 + (i + 1) * 24, lo + (i + 1) * rise; quad('plaster', (*at(b, -W), max(lo, z - 20)), (*at(b, 0), max(lo, z - 20)), (*at(b, 0), max(lo, z + rise - 20)), (*at(b, -W), max(lo, z + rise - 20)), .6, .12)
        b = t0 + (n - 1) * 24; u = lo if k == 0 else hi - rise - 20; quad('plaster', (*at(b, -W), u), (*at(b, 0), u), (*at(b, 0), hi - 8), (*at(b, -W), hi - 8), .5, (hi - 8 - u) / 128)
        for q in g['city_'].split([tuple(map(float, p)) for p in P], hole)[1]:
            if abs(g['area'](q)) < 60: continue
            solid(q, hi - 8, hi, g['HARD' if roof else 'SOFT']); q = q if g['area'](q) > 0 else q[::-1]; m.flat('plaster', [(*p, hi - 8) for p in q[::-1]], 128)
            if not roof: m.flat('planks', [(*p, hi + .3) for p in q], 64)
        for a, b in zip(hole, hole[1:] + hole[:1]): m.quad('concrete', (*b, hi - 8), (*a, hi - 8), (*a, hi), (*b, hi), 1, .1)
        if roof:   # a low wall round the opening, left open where one steps out
            e0, e1 = t0 - 28, t0 + (n - 1) * 24
            for s, e, o, p in ((e0 - 8, e1, -W - 10, -W - 2), (e0 - 8, e0, -W - 2, 2)): q = slab(at, s, e, o, p); q = q if g['area'](q) > 0 else q[::-1]; solid(q, hi - 4, hi + 34); m.poly('granite', [(*c, hi + 34) for c in q], [(c[0] / 96, c[1] / 96) for c in q]); [m.quad('white', (*a, hi), (*b, hi), (*b, hi + 34), (*a, hi + 34), math.dist(a, b) / 128, .3) for a, b in zip(q, q[1:] + q[:1])]
    if not r['roof']: m.flat('plaster', [(*p, top - .5) for p in P[::-1]], 128)
    # what was left behind, and a light on each floor
    c = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4); l1, a1 = side(1); stand = lambda name, p, z, t: city.put(name, p, t, lift=round(z - math.floor(g['floor'](round(p[0]), round(p[1])))), r=10)
    stand('crates', a1(l1 * .3, -THICK - 44), z1, 0); stand('desk', a1(l1 * .5, -THICK - 60), z0, 30); stand('debris3', a1(l1 * .3, -130), z0, 70); stand('debris1', a1(l1 * .65, -THICK - 84), z1, 10)
    if len(Z) > 2: stand('crates', a1(l1 * .7, -THICK - 50), Z[2], 180); stand('debris1', a1(l1 * .35, -THICK - 70), Z[2], 120)
    for z in Z[1:] + [top]: m.box('lampglass', -9, -9, z - 5, 9, 9, z - 1, 16, bottom=True, at=(*c, 0)); g['entity'](classname='light', origin=(round(c[0]), round(c[1]), round(z - 22)), light=230, _color='1 .82 .58')
