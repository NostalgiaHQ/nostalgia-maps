# Makes the Enemy Territory map "siauliai": siauliai.map, its script, texts, plain textures and command map.
#   python3 -I src/gen.py          writes everything into game/etmain
# Street plan and outlines: OpenStreetMap (ODbL). Ground heights: open terrain tiles. Everything else is our own.
# Axes: x runs from Resurrection Square (west) down to Sundial Square (east), y to the cathedral's side. 32 units are a metre.
import json, math, os, site, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
sys.path.append(site.getusersitepackages())
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
from look import H, back, uv, xy, E
from mesh import Mesh, T as TEX
import city as city_, paint, war, rooms
OUT = os.path.join(here, '..', 'game', 'etmain')
M = 32                      # units to a metre
WEST, EAST, SIDE = -85, 615, 112  # the playable part, in metres
SHRINK = (345, 540, .4)     # the flat walk to the sundial is shortened: from, to, how much of it is left

def warp(u):
    a, b, k = SHRINK
    return u if u < a else a + (u - a) * k if u < b else u - (b - a) * (1 - k)
MID = (warp(WEST) + warp(EAST)) / 2
X = lambda u: round((warp(u) - MID) * M)
Xf = lambda u: (warp(u) - MID) * M
Y = lambda v: round(v * M)
def unwarp(w):
    a, b, k = SHRINK
    return w if w < a else a + (w - a) / k if w < a + (b - a) * k else w + (b - a) * (1 - k)
def ground(x, y): return (H(*back(unwarp(x / M + MID), y / M)) - 120) * M
G = 256
def floor(x, y):
    """The ground as it is built: flat triangles between the corners of a grid."""
    i, j = math.floor(x / G), math.floor(y / G); a, b = x / G - i, y / G - j
    z = lambda p, q: round(ground(p * G, q * G) / 4) * 4
    if a + b <= 1: return z(i, j) + a * (z(i + 1, j) - z(i, j)) + b * (z(i, j + 1) - z(i, j))
    return z(i + 1, j + 1) + (1 - a) * (z(i, j + 1) - z(i + 1, j + 1)) + (1 - b) * (z(i + 1, j) - z(i + 1, j + 1))
at = lambda u, v, up=0: (X(u), Y(v), math.ceil(floor(X(u), Y(v))) + up)

# ---------------------------------------------------------------- brushes
world, ents = [], []
DETAIL = 134217728
def face(p, q, r, tex, detail): return '( %d %d %d ) ( %d %d %d ) ( %d %d %d ) %s 0 0 0 0.5 0.5 %d 0 0' % (*p, *q, *r, tex, DETAIL if detail else 0)
def prism(poly, lo, hi, side, top=None, detail=True):
    """An upright block over a convex outline, anticlockwise from above. hi: a height, or one for each of three corners."""
    his = hi if isinstance(hi, (list, tuple)) else [hi] * 3
    a, b, c = poly[:3]
    f = [face((*a, his[0]), (*c, his[2]), (*b, his[1]), top or side, detail), face((*a, lo), (*b, lo), (*c, lo), side, detail)]
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]; f.append(face((*p, lo), (*p, lo + 64), (*q, lo), side, detail))
    return '{\n' + '\n'.join(f) + '\n}'
def box(x0, y0, z0, x1, y1, z1, side, top=None, detail=True):
    x0, x1 = sorted((round(x0), round(x1))); y0, y1 = sorted((round(y0), round(y1))); z0, z1 = sorted((round(z0), round(z1)))
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, side, top, detail)
def entity(brushes=(), **keys):
    keys = {k.rstrip('_') if k != '_color' else k: v for k, v in keys.items()}
    ents.append('{\n' + ''.join('"%s" "%s"\n' % (k, ' '.join(map(str, v)) if isinstance(v, (tuple, list)) else v) for k, v in keys.items()) + '\n'.join(brushes) + ('\n' if brushes else '') + '}')
def origin(x, y, z): return box(x - 4, y - 4, z - 4, x + 4, y + 4, z + 4, 'common/origin')

# ---------------------------------------------------------------- outlines cut into convex parts
area = lambda p: sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2
turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
def tidy(p):
    p = [q for i, q in enumerate(p) if q != p[i - 1]]
    go = True
    while go and len(p) > 3:
        go = False
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            if abs(turn(a, b, c)) < 6 * math.dist(a, c) or math.dist(a, b) < 12: p.pop(i); go = True; break
    return p if area(p) > 0 else p[::-1]
def convex(p):
    p = list(p); tris = []
    while len(p) > 3:
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            if turn(a, b, c) > 0 and not any(q not in (a, b, c) and turn(a, b, q) >= 0 and turn(b, c, q) >= 0 and turn(c, a, q) >= 0 for q in p): tris.append([a, b, c]); p.pop(i); break
        else: break
    tris.append(p); go = True
    while go:  # join parts that stay convex together
        go = False
        for i in range(len(tris)):
            for j in range(i + 1, len(tris)):
                s, t = tris[i], tris[j]
                for k in range(len(s)):
                    a, b = s[k], s[(k + 1) % len(s)]
                    if b in t and t[(t.index(b) + 1) % len(t)] == a:
                        n = t.index(a); joined = s[:k + 1] + [t[(n + 1 + m) % len(t)] for m in range(len(t) - 2)] + s[k + 1:]
                        if all(turn(joined[m - 2], joined[m - 1], joined[m]) > 0 for m in range(len(joined))): tris[i] = joined; tris.pop(j); go = True
                        break
                if go: break
            if go: break
    return tris
def clip(p, nx, ny, d):
    """The part of a convex outline where nx*x + ny*y <= d."""
    out = []
    for i in range(len(p)):
        a, b = p[i - 1], p[i]; da, db = nx * a[0] + ny * a[1] - d, nx * b[0] + ny * b[1] - d
        if (da <= 0) != (db <= 0): t = da / (da - db); out.append((round(a[0] + t * (b[0] - a[0])), round(a[1] + t * (b[1] - a[1]))))
        if db <= 0: out.append(b)
    out = [q for i, q in enumerate(out) if q != out[i - 1]]
    return out if len(out) > 2 and area(out) > 64 else None

# ---------------------------------------------------------------- ground, hull
T = 'siauliai/'
roads, areas = [], []
for e in E:
    t = e.get('tags', {})
    if 'geometry' not in e or 'building' in t: continue
    line = [uv(*xy(p)) for p in e['geometry']]
    if 'highway' in t:
        w = {'pedestrian': 5, 'footway': 2, 'path': 2, 'steps': 3, 'service': 3}.get(t['highway'], 5)
        roads.append((line, w, 'paving' if t['highway'] in ('pedestrian', 'footway', 'path', 'steps') else 'road'))
    elif t.get('place') == 'square': areas.append((line, 'paving'))
def inside(p, q):
    c = False
    for i in range(len(q)):
        a, b = q[i - 1], q[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def near(p, a, b):
    d = (b[0] - a[0], b[1] - a[1]); l = d[0] ** 2 + d[1] ** 2; t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / l)) if l else 0
    return math.dist(p, (a[0] + t * d[0], a[1] + t * d[1]))
pieces = [(min(a[0], b[0]) - w - 2, max(a[0], b[0]) + w + 2, min(a[1], b[1]) - w - 2, max(a[1], b[1]) + w + 2, a, b, w, kind) for line, w, kind in roads for a, b in zip(line, line[1:])]
def cover(x, y):
    p = (unwarp(x / M + MID), y / M); best = ('grass', 9e9)
    for u0, u1, v0, v1, a, b, w, kind in pieces:
        if u0 < p[0] < u1 and v0 < p[1] < v1:
            d = near(p, a, b)
            if d < w + 1.5 and d - w < best[1]: best = (kind, d - w)
    if best[0] == 'grass' and any(inside(p, q) for q, _ in areas): return 'paving'
    return best[0]
x0, x1 = math.floor((X(WEST) - 900) / G), math.ceil((X(EAST) + 900) / G); y1 = math.ceil((Y(SIDE) + 1100) / G); y0 = -y1
LOW, HIGH = -640, 2944
HARD, SOFT, TURF = T + 'hard', T + 'soft', T + 'turf'   # blocks nobody sees: stone, wood and grass to the feet and to bullets
cells, tris = [], []
for i in range(x0, x1):
    for j in range(y0, y1):
        c = [(i * G, j * G), ((i + 1) * G, j * G), ((i + 1) * G, (j + 1) * G), (i * G, (j + 1) * G)]
        z = lambda p: round(ground(*p) / 4) * 4
        for tri in ([c[0], c[1], c[3]], [c[1], c[2], c[3]]):
            m = (sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3)
            tris.append((i, j, tri, [z(p) for p in tri], TURF if cover(*m) == 'grass' else HARD))
def slope(x, y, d=128):
    a, b = ground(x + d, y) - ground(x - d, y), ground(x, y + d) - ground(x, y - d); l = math.hypot(a, b, 2 * d); return (-a / l, -b / l, 2 * d / l)
bx0, bx1, by0, by1 = x0 * G, x1 * G, y0 * G, y1 * G
for b in ((bx0 - 64, by0 - 64, LOW - 64, bx1 + 64, by1 + 64, LOW), (bx0 - 64, by0 - 64, HIGH, bx1 + 64, by1 + 64, HIGH + 64), (bx0 - 64, by0 - 64, LOW, bx0, by1 + 64, HIGH), (bx1, by0 - 64, LOW, bx1 + 64, by1 + 64, HIGH), (bx0, by0 - 64, LOW, bx1, by0, HIGH), (bx0, by1, LOW, bx1, by1 + 64, HIGH)):
    world.append(box(*b, 'common/caulk' if b[5] == LOW else T + 'sky', detail=False))

# ---------------------------------------------------------------- buildings
CATHEDRAL, TOWER = 61281971, 885147135
LEVELS = {'apartments': 5, 'residential': 2, 'garages': 1, 'kiosk': 1, 'college': 4, 'fire_station': 2, 'presbytery': 3, 'roof': 1}
# Ways through a block, cut at street level: outline of the strip as (nx, ny, d) in metres across, and its half width.
WAYS = {181841717: [(0, 1, -70, 3.5)]}
solid = []   # for the command map and the tests
looks = []   # what city.py dresses: outline, lowest, street level, storeys, id
HALLS = {}   # the rooms people can enter: house and outline to what rooms.find says
def shop_of(q, look): return abs(area(q)) / M / M > 260 and look[1] > 2 and sum(p[0] for p in q) / len(q) / M + MID < 215
def roof_of(q, look):
    """How high the flat roof of a house lies that people can stand on: where City.house draws it."""
    s = shop_of(q, look); return round(look[0]) + (128 if s else 0) + max(1, round(look[1] - (1 if s else 0))) * 112 + 22
def hall(q, look, ways):
    """The room of this outline, if it has one."""
    if not look: return None
    r = rooms.find(look[2], q, look[0], shop_of(q, look), MID)
    if r:
        HALLS[look[2], tuple(q)] = r
        if r['roof']: r['top'] = roof_of(q, look)
    return r
def less(q, lo, hi, r, put, k=1):
    """A block without the room in it."""
    inn, out = city_.split([tuple(map(float, p)) for p in q], rooms.grown(r['P'], k)); whole = lambda p: slim([(round(x), round(y)) for x, y in p])
    def slim(p):   # only what rounding made double or straight goes; tidy() would take too much and leave gaps
        p = [v for v, w in zip(p, p[-1:] + p[:-1]) if v != w]; go = len(p) > 3
        while go:
            go = False
            for i in range(len(p)):
                if len(p) > 3 and turn(p[i - 1], p[i], p[(i + 1) % len(p)]) <= 0: p.pop(i); go = True; break
        return p
    if not inn: return put(q, lo, hi)
    for p, a in [(p, lo) for p in out] + [(inn, round(r['top']))]:
        p = whole(p)
        if len(p) > 2 and area(p) > 30 and hi - a > 4: put(p, a, hi)
def house(poly, lo, hi, tex, top, ways=(), look=None):
    room = None if ways else hall(tidy(poly), look, ways)
    for part in convex(tidy(poly)):
        parts = [(part, lo)]
        for nx, ny, d, half in ways:
            d *= M; half *= M; new = []
            for q, base in parts:
                a, b = clip(q, nx, ny, d - half), clip(q, -nx, -ny, -(d + half)); c = clip(q, nx, ny, d + half); c = c and clip(c, -nx, -ny, -(d - half))
                new += [(a, base)] if a else []; new += [(b, base)] if b else []; new += [(c, None)] if c else []
            parts = new
        for q, base in parts:
            if base is None: base = max(floor(*p) for p in q) + 144
            r = hall(q, look, ways) if ways else room
            if look and look[2] in rooms.DECKS: hi = roof_of(q if ways else tidy(poly), look)
            if r: less(q, round(base), round(hi), r, lambda p, a, b: world.append(prism(p, a, b, tex, top)))
            else: world.append(prism(q, round(base), round(hi), tex, top))
            if look and ways: looks.append((q, round(base), max(round(base), look[0]), *look[1:]))
for e in E:
    t = e.get('tags', {})
    if 'building' not in t or 'geometry' not in e: continue
    q = [uv(*xy(p)) for p in e['geometry'][:-1]]; mu, mv = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
    if not (WEST - 20 < mu < EAST + 20 and abs(mv) < SIDE + 24) or e['id'] == TOWER: continue
    # A block in the shortened part keeps its shape and only moves along.
    dx = warp(mu) - mu; poly = [(round((p[0] + dx - MID) * M), round(p[1] * M)) for p in q]
    poly = [(max(bx0 + 8, min(bx1 - 8, p[0])), max(by0 + 8, min(by1 - 8, p[1]))) for p in poly]
    zs = [floor(*p) for p in poly]; floors = float(t.get('building:levels') or LEVELS.get(t['building'], 3 if abs(area(poly)) / M / M > 250 else 2))
    if e['id'] == CATHEDRAL: house(poly, min(zs) - 32, max(zs) + 17 * M, HARD, HARD)
    else:
        look = (math.ceil(max(zs)), floors, e['id'], t); house(poly, min(zs) - 32, max(zs) + floors * 112 + 20, HARD, HARD, WAYS.get(e['id'], ()), look)
        if e['id'] not in WAYS: looks.append((tidy(poly), round(min(zs) - 32), *look))
    solid.append((tidy(poly), e['id']))
# The cathedral's tower, 55 m with its spire, over the west door.
tx, ty = X(162), Y(38); tz = max(floor(tx + a, ty + b) for a in (-130, 130) for b in (-130, 130))
world.append(box(tx - 125, ty - 125, tz - 64, tx + 125, ty + 125, tz + 15 * M, HARD)); world.append(box(tx - 74, ty - 74, tz + 15 * M, tx + 74, ty + 74, tz + 36 * M, HARD))
solid.append(([(tx - 130, ty - 130), (tx + 130, ty - 130), (tx + 130, ty + 130), (tx - 130, ty + 130)], CATHEDRAL))

# The edge: a fence to see, and a wall to the sky nobody gets through.
ex0, ex1, ey = X(WEST), X(EAST), Y(SIDE)
for (ax, ay), (cx, cy) in (((ex0, -ey), (ex1, -ey)), ((ex0, ey), (ex1, ey)), ((ex0, -ey), (ex0, ey)), ((ex1, -ey), (ex1, ey))):
    n = round(math.dist((ax, ay), (cx, cy)) / 256)
    for i in range(n):
        p, r = (ax + (cx - ax) * i / n, ay + (cy - ay) * i / n), (ax + (cx - ax) * (i + 1) / n, ay + (cy - ay) * (i + 1) / n)
        lo, hi = min(floor(*p), floor(*r)), max(floor(*p), floor(*r))
        world.append(box(min(p[0], r[0]) - 8 * (ax == cx), min(p[1], r[1]) - 8 * (ay == cy), lo - 32, max(p[0], r[0]) + 8 * (ax == cx), max(p[1], r[1]) + 8 * (ay == cy), hi + 72, T + 'hedge'))
    world.append(box(min(ax, cx) - 12, min(ay, cy) - 12, LOW, max(ax, cx) + 12, max(ay, cy) + 12, HIGH, 'common/clip'))

# ---------------------------------------------------------------- trenches and shell holes are cut out of the ground
def blocked(p, r): return any(min(a[0] for a in q) - r < p[0] < max(a[0] for a in q) + r and min(a[1] for a in q) - r < p[1] < max(a[1] for a in q) + r and (inside(p, q) or min(near(p, a, b) for a, b in zip(q, q[1:] + q[:1])) < r) for q, _ in solid) or any(abs(p[0] - X(u)) < r + a and abs(p[1] - Y(v)) < r + a for u, v, a in ((1.9, -25, 110), (192, 6, 110), (205, 82, 120), (258, 2, 90), (62, 6, 90), (606, -24, 100), (-78, 8, 100), (232, 4, 100)))
DIG = war.Dig(lambda p: (Xf(p[0]), p[1] * M), blocked); near_ = {}
for k, (q, _, _) in enumerate(DIG.shapes):
    for i in range(math.floor(min(p[0] for p in q) / G), math.floor(max(p[0] for p in q) / G) + 1):
        for j in range(math.floor(min(p[1] for p in q) / G), math.floor(max(p[1] for p in q) / G) + 1): near_.setdefault((i, j), []).append(k)
LEVEL = [(rooms.grown(r['P'], -2), r['z0'] - 6) for r in HALLS.values()]   # the ground inside a room is cut level, or it would come up through the floor
for k, (q, _) in enumerate(LEVEL):
    for i in range(math.floor(min(p[0] for p in q) / G), math.floor(max(p[0] for p in q) / G) + 1):
        for j in range(math.floor(min(p[1] for p in q) / G), math.floor(max(p[1] for p in q) / G) + 1): near_.setdefault((i, j), []).append(len(DIG.shapes) + k)
def slab(poly, top3, top):
    """A block of ground under a piece of any shape, its top through three given points."""
    f = lambda p: '( %.3f %.3f %.3f )' % p; l = ['%s %s %s %s 0 0 0 0.5 0.5 %d 0 0' % (f(top3[0]), f(top3[2]), f(top3[1]), top, DETAIL), '%s %s %s common/caulk 0 0 0 0.5 0.5 %d 0 0' % (f((0, 0, LOW)), f((64, 0, LOW)), f((0, 64, LOW)), DETAIL)]
    for a, b in zip(poly, poly[1:] + poly[:1]): l.append('%s %s %s common/caulk 0 0 0 0.5 0.5 %d 0 0' % (f((*a, LOW)), f((*a, LOW + 64)), f((*b, LOW)), DETAIL))
    return '{\n' + '\n'.join(l) + '\n}'
for i, j, tri, z, top in tris:
    left, dug = [[tuple(map(float, p)) for p in tri]], []
    for k in near_.get((i, j), ()):
        q, d, m = DIG.shapes[k] if k < len(DIG.shapes) else (LEVEL[k - len(DIG.shapes)][0], LEVEL[k - len(DIG.shapes)][1], 'level'); new = []
        for p in left:
            a, b = city_.split(p, q if area(q) > 0 else q[::-1]); new += b
            if a: dug.append((a, d, m))
        left = new
    if not dug: world.append(prism(tri, LOW, z, 'common/caulk', top)); cells.append((i, j, tri, z, None)); continue
    dug += [(p, None, None) for p in left]; cells.append((i, j, tri, z, dug)); (ax, ay), (bx, by), (cx, cy) = tri; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); zx = ((z[1] - z[0]) * (cy - ay) - (z[2] - z[0]) * (by - ay)) / det; zy = ((z[2] - z[0]) * (bx - ax) - (z[1] - z[0]) * (cx - ax)) / det
    for p, d, m in dug:
        p = [v for v, w in zip(p, p[-1:] + p[:-1]) if math.dist(v, w) > .6]
        if len(p) < 3 or abs(area(p)) < 12: continue
        if m == 'level': (x, y) = p[0]; world.append(slab(p, [(x, y, d), (x + 256, y, d), (x, y + 256, d)], HARD)); continue
        d = d or (0, 0, 0); h = lambda x, y: z[0] + (x - ax) * zx + (y - ay) * zy - d[0] * x - d[1] * y - d[2]; x, y = p[0]; world.append(slab(p, [(x, y, h(x, y)), (x + 256, y, h(x + 256, y)), (x, y + 256, h(x, y + 256))], top if not m else HARD if m == 'rubble' else TURF))

# ---------------------------------------------------------------- the steps of Aušros takas, seven flights as in the street plan
S0, S1, SV = 266, 334, 7     # from, to, half the width, in metres
ztop, zfoot = math.ceil(max(floor(X(S0), Y(v)) for v in (-SV, 0, SV))), math.ceil(max(floor(X(S1), Y(v)) for v in (-SV, 0, SV)))
n = max(1, round((ztop - zfoot) / 11)); flights = 7
xs, z, x = [], ztop + 6, X(S0); land = (X(S1) - X(S0) - n * 24) / flights
for f in range(flights):
    k = n // flights + (f < n % flights); xs.append((x, x + land, z)); x += land
    for s in range(k): z -= (ztop - zfoot) / n; xs.append((x, x + 24, z)); x += 24
steps = []
for a, b, z in xs:
    under = max(floor(p, Y(v)) for p in (a, b) for v in (-SV, -SV / 2, 0, SV / 2, SV))
    steps.append((a, b, max(z, under + 2)))
for i in range(len(steps) - 2, -1, -1):  # never a riser higher than a player can step up
    a, b, z = steps[i]; steps[i] = (a, b, max(z, steps[i + 1][2]))
for i in range(1, len(steps)):
    a, b, z = steps[i]; steps[i] = (a, b, max(z, steps[i - 1][2] - 16))
for a, b, z in steps: world.append(box(a, Y(-SV), z - 200, b, Y(SV), z, T + 'pav_grey'))
for v in (-SV, SV):
    for f in range(0, len(steps)):
        a, b, z = steps[f]
        if b - a > 30: world.append(box(a, Y(v) - 12, z - 200, b, Y(v) + 12, z + 36, T + 'granite'))

# ---------------------------------------------------------------- cover
COVER = [  # u, v, length along x, width along y, height
    (565, 22, 48, 320), (565, -22, 48, 320), (530, 10, 200, 56), (500, -18, 56, 260), (470, 18, 56, 260), (430, -8, 200, 56, 60), (400, 24, 56, 240), (372, -22, 56, 260), (352, 12, 56, 200, 60),  # the walk
    (300, 18, 48, 160), (290, -12, 160, 48), (255, 14, 48, 220, 56), (256, -10, 48, 160, 56),                                                                     # the head of the steps
    (345, 92, 48, 200, 56), (300, 92, 48, 200, 56), (262, 92, 160, 48), (225, 92, 48, 200),                             # the north street
    (345, -104, 48, 160, 56), (300, -40, 48, 160), (236, -104, 160, 48),                                               # the south street
]

# ---------------------------------------------------------------- 1: the barricade between the blocks at the foot of the steps
BU = 322                     # where it stands
gy0, gy1 = Y(-25), Y(26); gate = 160
bx = X(BU); bz0 = min(floor(bx, y) for y in range(gy0, gy1, 64)); bz = max(floor(bx, y) for y in (-gate, 0, gate)) + 12
stepz = next(z for a, b, z in steps if a <= bx <= b + 1)
bz = max(bz, stepz)
n = 6
for lo_, hi_ in ((gy0 - 64, -gate), (gate, gy1 + 64)):
    for i in range(n):
        a, b = lo_ + (hi_ - lo_) * i / n, lo_ + (hi_ - lo_) * (i + 1) / n
        world.append(box(bx - 20, a, bz0 - 40, bx + 20, b, max(floor(bx, a), floor(bx, b)) + 176, T + 'warwall'))
for s_ in (-1, 1):   # a post on each side; nothing over the gate, as it would hang in the air once the gate is blown up
    y0, y1 = sorted((s_ * gate, s_ * (gate + 44))); world.append(box(bx - 30, y0, bz0 - 40, bx + 30, y1, bz + 196, T + 'warwall')); world.append(box(bx - 36, y0 - 6 * (s_ < 0), bz + 196, bx + 36, y1 + 6 * (s_ > 0), bz + 208, T + 'granite'))
entity([box(bx - 16, -gate, bz - 40, bx + 16, gate, bz + 168, SOFT), box(bx - 46, -gate, bz - 40, bx + 46, gate, bz + 30, SOFT), origin(bx, 0, bz + 64)], classname='func_explosive', targetname='barricade', scriptname='barricade', spawnflags=4, health=0, type='wood', mass=400, dmg=10)
entity([box(bx - 112, -gate + 8, bz - 40, bx + 112, gate - 8, bz + 128, 'common/trigger'), origin(bx, 0, bz + 64)], classname='trigger_objective_info', targetname='barricade_toi', scriptname='barricade_toi', target='barricade', track='the Barricade', shortname='Barricade', score=10, objflags=1, spawnflags=17, infoAllied='Destroy the Barricade', infoAxis='Defend the Barricade', customalliedimage='gfx/limbo/cm_dynamite', customaxisimage='gfx/limbo/cm_dynamite')

# ---------------------------------------------------------------- 2: the flag before the cathedral
fu, fv = 192, 6
entity(classname='team_WOLF_checkpoint', origin=at(fu, fv, 1), angle=180, spawnflags=1, objflags=4, targetname='cathedral_flag', scriptname='cathedral_flag')

# ---------------------------------------------------------------- 3: the radio in the middle of the square
rx, ry = X(1.9), Y(-25); rz = math.ceil(max(floor(rx + a, ry + b) for a in (-96, 96) for b in (-96, 96)))
world.append(box(rx - 96, ry - 96, rz - 80, rx + 96, ry + 96, rz + 8, T + 'pav_grey')); rz += 8
entity([box(rx + a, ry + b, rz, rx + c, ry + d, rz + e, HARD) for a, b, c, d, e in ((-26, -26, 26, 26, 300), (42, -86, 74, -6, 74), (-96, 22, -24, 66, 50), (-76, -54, -30, -16, 33))] + [origin(rx, ry, rz + 48)], classname='func_explosive', targetname='radio', scriptname='radio', spawnflags=4, health=0, type='metal', mass=400, dmg=10)
entity([box(rx - 128, ry - 128, rz - 16, rx + 128, ry + 128, rz + 128, 'common/trigger'), origin(rx, ry, rz + 48)], classname='trigger_objective_info', targetname='radio_toi', scriptname='radio_toi', target='radio', track='the Radio Transmitter', shortname='Radio Transmitter', score=10, objflags=1, spawnflags=17, infoAllied='Destroy the Radio Transmitter', infoAxis='Defend the Radio Transmitter', customalliedimage='gfx/limbo/cm_dynamite', customaxisimage='gfx/limbo/cm_radarbox')

# ---------------------------------------------------------------- command post behind the cathedral
cx, cy = X(205), Y(84); cz = math.ceil(max(floor(cx + a, cy + b) for a in (-96, 96) for b in (-96, 96)))
world.append(box(cx - 96, cy - 96, cz - 80, cx + 96, cy + 96, cz + 4, T + 'pav_grey')); cz += 4
RUIN = (cx, cy + 64, cz); world.append(box(cx - 96, cy + 56, cz, cx + 30, cy + 72, cz + 84, HARD)); world.append(box(cx + 30, cy + 56, cz, cx + 96, cy + 72, cz + 46, HARD))
R = 'models/mapobjects/radios_sd/compost'
for side, flag, in (('allied', 8), ('axis', 4)):
    k = 0 if side == 'allied' else 0
    entity([box(cx - 40, cy + 8 if side == 'allied' else cy + 28, cz, cx + 40, cy + 28 if side == 'allied' else cy + 48, cz + 64, 'common/clip'), origin(cx, cy + 28, cz + 24)], classname='func_constructible', targetname='neutral_compost_built', scriptname=side + '_compost_built', spawnflags=flag)
    entity(classname='misc_gamemodel', origin=(cx, cy + 28, cz), angle=270, modelscale='1.5', model=R + side + 'opened.md3', skin=R + side + 'opened.skin', targetname=side + '_compost_built_model', scriptname=side + '_compost_built_model')
entity(classname='misc_gamemodel', origin=(cx, cy + 28, cz), angle=270, modelscale='1.5', model=R + 'neutralclosed.md3', skin=R + 'neutralclosed.skin', targetname='neutral_compost_closed_model', scriptname='neutral_compost_closed_model')
entity([box(cx - 40, cy + 8, cz, cx + 40, cy + 48, cz + 40, 'common/clip'), origin(cx, cy + 28, cz + 24)], classname='script_mover', spawnflags=2, targetname='neutral_compost_closed_clip', scriptname='neutral_compost_closed_clip')
entity([box(cx - 88, cy - 88, cz - 16, cx + 88, cy + 54, cz + 96, 'common/trigger'), origin(cx, cy + 28, cz + 24)], classname='trigger_objective_info', targetname='neutral_compost_toi', scriptname='neutral_compost_toi', target='neutral_compost_built', track='the Command Post', shortname='Command Post', score=5, objflags=48, spawnflags=64, infoAllied='Construct Command Post for faster charge bars.', infoAxis='Construct Command Post for faster charge bars.')

# ---------------------------------------------------------------- machine guns on sandbags
NEST = []   # sandbags to draw round the guns
def gun(name, u, v, angle):
    x, y = X(u), Y(v); c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle)); z = math.ceil(max(floor(x + a, y + b) for a in (-40, 40) for b in (-64, 64)))
    along = abs(c) > abs(s); l, w = (28, 120) if along else (120, 28); gx, gy = round(x + c * 30), round(y + s * 30)
    world.append(box(gx - l / 2, gy - w / 2, z - 60, gx + l / 2, gy + w / 2, z + 40, HARD)); NEST.append((gx, gy, z, angle + 90))
    for k in (-1, 1): world.append(box(*((x - 40, y + k * 60 - 12, z - 60, gx + l / 2, y + k * 60 + 12, z + 40) if along else (x + k * 60 - 12, y - 40, z - 60, x + k * 60 + 12, gy + w / 2, z + 40)), HARD)); NEST.append((round(x + 2 * c - k * 60 * s), round(y + 2 * s + k * 60 * c), z, angle))
    entity(classname='misc_mg42', origin=(gx, gy, z + 56), angle=angle, harc=50, varc=45, spawnflags=2, targetname=name, scriptname=name)
gun('mg_steps', 258, 2, 0); gun('mg_square', 62, 6, 0)

# ---------------------------------------------------------------- starts
CLEAR = {(586, 15): 18, (590, 9): 12}   # these two would stand in the flower troughs round the archer
def starts(kind, name, us, vs, angle, flags):
    for u in us:
        for v in vs: entity(classname='team_CTF_%sspawn' % kind, origin=at(u, CLEAR.get((u, v), v), 32), angle=angle, spawnflags=flags, targetname=name, scriptname=name)
def wobj(name, text, u, v, side): entity(classname='team_WOLF_objective', origin=at(u, v, 48), description=text, spawnflags=side, targetname=name, scriptname=name)
starts('blue', 'sundial_spawns', (586, 590, 594, 598, 602, 606), (-15, -9, -3, 3, 9, 15), 180, 3); wobj('sundial_wobj', 'Sundial Square', 596, 0, 2)
starts('red', 'square_spawns', (-62, -58, -54, -50, -46, -42), (22, 27, 32, 37, 42, 47), 0, 3); wobj('square_wobj', 'Resurrection Square', -52, 34, 1)
starts('red', 'cathedral_spawns', (142, 146, 150, 154), (-8, -4, 0, 4, 8), 0, 3); starts('blue', 'cathedral_spawns', (226, 230, 234, 238, 242, 246), (18, 23, 28, 33), 180, 1); wobj('cathedral_wobj', 'Cathedral', 192, 14, 1)

# ---------------------------------------------------------------- health and ammunition
def cabinets(name, u, v, angle):
    for kind, trig, off, extra in (('health', 'trigger_heal', -48, dict(healtotal=400)), ('supply', 'trigger_ammo', 48, dict(ammototal=20, ammorate=1))):
        x, y = X(u), Y(v) + off; z = math.ceil(max(floor(x + a, y + b) for a in (-32, 32) for b in (-32, 32)))
        world.append(box(x - 28, y - 28, z - 48, x + 28, y + 28, z + 2, T + 'pav_grey'))
        entity(classname='misc_cabinet_' + kind, origin=(x, y, z + 2), angle=angle, targetname=name + '_' + kind)
        world.append(box(x - 14, y - 14, z, x + 14, y + 14, z + 56, 'common/clip'))
        entity([box(x - 52, y - 46, z - 16, x + 52, y + 46, z + 72, 'common/trigger')], classname=trig, target=name + '_' + kind, **extra)
cabinets('sundial_cab', 606, -24, 180); cabinets('square_cab', -78, 8, 0); cabinets('cathedral_cab', 232, 4, 180)

entity(classname='script_multiplayer', scriptname='game_manager', origin=at(192, 20, 96))
entity(classname='info_player_start', origin=at(596, 0, 32), angle=180)
def watch(u, v, up, tu, tv, tup, name):
    a, b = at(u, v, up), at(tu, tv, tup); d = [q - p for p, q in zip(a, b)]
    for c in ('info_player_intermission', 'info_limbo_camera'): entity(classname=c, origin=a, angles='%d %d 0' % (-math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0]))), **({'targetname': name, 'spawnflags': 1} if c == 'info_limbo_camera' else {}))
watch(300, -14, 420, 170, 20, 200, 'cam')

# ---------------------------------------------------------------- the city itself
places = [(590, 0, 20, 19), (-52, 34, 14, 17), (148, 0, 9, 12), (236, 25, 13, 10), (fu, fv, 5, 5), (1.9, -25, 8, 8), (205, 82, 6, 7), (258, 2, 5, 5), (62, 6, 5, 5), (606, -24, 4, 4), (-78, 8, 4, 4), (232, 4, 4, 4), (BU, 0, 5, 26), (BU, 98, 7, 16), (300, 0, 46, 8.5)]
RADIO = (rx, ry); C = city_.City(globals())
C.keep = [(Xf(u) - a * M, (v - b) * M, Xf(u) + a * M, (v + b) * M) for u, v, a, b in places]
C.lay(); C.streets()
HIT = set()
def wall_of(q, p):
    """The wall of an outline whose middle lies nearest to p (metres)."""
    return min(range(len(q)), key=lambda k: math.dist(p, ((q[k][0] + q[(k + 1) % len(q)][0]) / 2 / M + MID, (q[k][1] + q[(k + 1) % len(q)][1]) / 2 / M)))
PLAIN = ('f_cream', 'f_ochre', 'f_rose', 'f_brick', 'f_grey')
for q, lo, base, floors, i, t in looks:
    u, mean = sum(p[0] for p in q) / len(q) / M + MID, sum(p[1] for p in q) / len(q) / M; b = t['building']; big = abs(area(q)) / M / M > 260
    style = 'f_college' if i == 61281974 or b == 'college' else 'f_panel' if b == 'apartments' else 'f_grey' if 150 < u < 212 and mean < -25 and big else PLAIN[i % len(PLAIN)]
    deck, gaps, room_ = i in rooms.DECKS, [], HALLS.get((i, tuple(q)))
    if deck and room_ and room_['roof']: gaps.append(('hole', rooms.stairwell(room_, len(room_['Z']) - 1)))
    if i in rooms.STAIRS: p_, t_0, back_ = rooms.STAIRS[i]; k_ = wall_of(q, p_); a_, b_ = q[k_], q[(k_ + 1) % len(q)]; gaps.append((k_, *C.firestair(a_, b_, math.dist(a_, b_) * t_0, roof_of(q, (base, floors)), back_)))
    C.house(q, lo, base, floors, style, 'redbase' if style == 'f_college' else ('shop_a', 'shop_b')[i % 2] if big and floors > 2 and u < 215 else None, 'roof_red' if i % 4 else 'roof_dark', style != 'f_panel' and b not in ('garages', 'kiosk', 'roof') and not deck, hit=.75 if style == 'f_panel' else .4 if floors > 2 else 0, burnt=i % 5 == 1 and floors < 4 and not big and not deck, room=room_, deck=deck, gaps=gaps)
    if C.damaged: HIT.add(i)
    if i in WAYS and lo > max(floor(*p) for p in q) + 100:   # the ceiling of a way through: without it one looks up into the house
        C.walls.poly('plaster', [(*p, lo - .5) for p in (q[::-1] if area(q) > 0 else q)], [(p[0] / 128, p[1] / 128) for p in q[::(-1 if area(q) > 0 else 1)]])
# A solid core in every larger house, a little inside its walls and down to the bottom of the world: what the engine can't see past.
for q, lo, base, floors, i, t in looks:
    core = C.inset(q, 14)
    if abs(area(q)) / M / M < 140 or i in WAYS or i in HIT or not C.sound(q, core): continue
    core = [(max(bx0 + 8, min(bx1 - 8, round(x))), max(by0 + 8, min(by1 - 8, round(y)))) for x, y in core]
    r = HALLS.get((i, tuple(q))); solid_ = lambda p, a, b: world.append(prism(p, a, b, 'common/caulk', detail=False))
    for part in convex(tidy(core)): less(part, LOW, round(base + floors * 112), r, solid_, 8) if r else solid_(part, LOW, round(base + floors * 112))
CP, _ = next((q, i) for q, i in solid if i == CATHEDRAL); cz_ = max(floor(*p) for p in CP); C.cathedral(CP, round(min(floor(*p) for p in CP) - 32), math.ceil(cz_), (tx, ty, math.ceil(tz)))
C.clocktower((Xf(178), -38 * M), math.radians(-20), math.ceil(floor(X(176), Y(-38))))
for r_ in HALLS.values(): rooms.build(C, r_)
print('rooms', [(k[0], round(r['z0']), round(r['z1'])) for k, r in HALLS.items()])
C.stands()
C.battle(DIG)
NY = 3200                    # the way round by the north street is shut until the barricade falls: a wall from the block of flats to the map's edge, a burnt bus in its gap
for lo_, hi_, n_ in ((2590, NY - 236, 3), (NY + 236, round(ey) + 8, 1)):
    for i in range(n_): a, b = lo_ + (hi_ - lo_) * i / n_, lo_ + (hi_ - lo_) * (i + 1) / n_; world.append(box(bx - 20, a, min(floor(bx, a), floor(bx, b)) - 40, bx + 20, b, max(floor(bx, a), floor(bx, b)) + 176, T + 'warwall'))
nz = math.floor(min(floor(bx + a, NY + b) for a in (-50, 50) for b in (-230, 0, 230))); nt = math.ceil(max(floor(bx + a, NY + b) for a in (-50, 50) for b in (-230, 0, 230)))
entity([box(bx - 50, NY - 232, nz - 40, bx + 50, NY + 232, nt + 124, HARD)] + [box(bx + s_ * 50, NY + o_ - 70, nz - 40, bx + s_ * 104, NY + o_ + 70, nt + 22, HARD) for s_, o_ in ((1, -120), (-1, 90))] + [origin(bx, NY, nt + 60)], classname='func_explosive', targetname='northblock', spawnflags=4, health=0, type='metal', mass=600)
for n_, x, y, z, t_ in (('burntbus', bx, NY, nt - 6, 90), ('heap1', bx + 84, NY - 120, nz, 80), ('heap2', bx - 84, NY + 90, nz, 100), ('hedgehog', bx + 120, NY + 60, nz, 20), ('hedgehog', bx - 120, NY - 110, nz, 50), ('flame', bx, NY - 60, nt + 112, 0), ('lowflame', bx, NY + 110, nt + 112, 0), ('bigsmoke', bx, NY - 30, nt + 120, 0)):
    C.count[n_] = C.count.get(n_, 0) + 1; entity(classname='misc_model', origin=(round(x), round(y), round(z)), angle=t_, target='northblock', model='models/mapobjects/siauliai/%s.obj' % n_)
C.used += [((bx, NY + o_), 190) for o_ in (-400, -200, 0, 200)]
C.count.update({n_: C.count.get(n_, 0) for n_ in ('bags4', 'station', 'blockade', 'ruin')}); C.furnish()
for x, y, z, t_ in NEST: C.placed.append(('bags4', x, y, z - 4, round(t_), .9)); C.count['bags4'] = C.count.get('bags4', 0) + 1
for n_, x, y, z, t_, o_ in (('station', rx, ry, rz, 0, 'radio'), ('blockade', bx, 0, bz, 0, 'barricade'), ('ruin', *RUIN, 0, None)): C.count[n_] = 1; entity(classname='misc_model', origin=(round(x), round(y), round(z)), angle=t_, model='models/mapobjects/siauliai/%s.obj' % n_, **({'target': o_} if o_ else {}))
DIR = os.path.join(OUT, 'models/mapobjects/siauliai'); os.makedirs(DIR, exist_ok=True); [os.remove(os.path.join(DIR, f)) for f in os.listdir(DIR)]
for name, mesh in [('ground', C.ground), ('walls', C.walls)]: mesh.save(os.path.join(DIR, name + '.obj')); entity(classname='misc_model', origin=(0, 0, 0), model='models/mapobjects/siauliai/%s.obj' % name, spawnflags=4)
def vertex(mesh): mesh.by = {('v_' + m): L for m, L in mesh.by.items()}; return mesh
chunks = {}                  # kerbs and road paint in pieces, so that the far ones are left out of the picture
for m, L in C.trim.by.items():
    for f in L: k = (round(f[0][0][0] / 2048), round(f[0][0][1] / 2048)); chunks.setdefault(k, Mesh()).by.setdefault(m, []).append(f)
for (i, j), mesh in chunks.items(): vertex(mesh).save(os.path.join(DIR, 'trim_%d_%d.obj' % (i, j))); entity(classname='misc_model', origin=(0, 0, 0), model='models/mapobjects/siauliai/trim_%d_%d.obj' % (i, j))
for name, (mesh, _) in C.models.items():
    if name not in war.OUTSIDE and name in C.count: vertex(mesh).save(os.path.join(DIR, name + '.obj'))
for name, x, y, z, turn_, scale in C.placed: entity(classname='misc_model', origin=(x, y, z), angle=turn_, modelscale=scale, model=war.OUTSIDE[name][0] if name in war.OUTSIDE else 'models/mapobjects/siauliai/%s.obj' % name, **({'_receiveshadows': 0} if name in city_.TREES or name == 'juniper' else {}))
import zipfile
with zipfile.ZipFile('../game/etmain/pak0.pk3') as z_:   # the compiler has to read the game's models; they stay out of our file
    for f, _, _ in war.OUTSIDE.values(): os.makedirs(os.path.dirname(os.path.join(OUT, f)), exist_ok=True); open(os.path.join(OUT, f), 'wb').write(z_.read(f))
for p in C.burning[:14]: entity(classname='target_speaker', origin=p, noise='sound/world/fire_01.wav', spawnflags=1, volume=180)
entity(classname='target_speaker', origin=at(100, 0, 600), noise='sound/world/war.wav', spawnflags=5, volume=110)
# The game draws its own models lit as moving things, which scenery is not: each of their pictures gets a shader of ours instead.
import re, struct
REMAP, THEIRS = {}, {}
with zipfile.ZipFile('../game/etmain/pak0.pk3') as z_:
    text_ = re.sub(r'//.*', '', '\n'.join(z_.read(x).decode('latin1') for x in z_.namelist() if x.endswith('.shader'))).replace('\r', ''); known = {x.lower() for x in z_.namelist()}
for name, (f, _, _) in war.OUTSIDE.items():
    d = open(os.path.join(OUT, f), 'rb').read(); p = struct.unpack_from('<i', d, 100)[0]; rows = []
    for _ in range(struct.unpack_from('<i', d, 84)[0]):
        o_, end = struct.unpack_from('<i', d, p + 92)[0], struct.unpack_from('<i', d, p + 104)[0]; sh = re.sub(r'\.\w+$', '', d[p + o_:p + o_ + 64].split(b'\0')[0].decode().replace('\\', '/')); p += end; m = re.search(r'(?mi)^' + re.escape(sh) + r'\s*\n\s*\{((?:[^{}]|\{[^{}]*\})*)\}', text_); b = m.group(1) if m else ''; pics = [x for x in re.findall(r'(?i)(?:clampmap|implicitm\w+|map)\s+(\S+)', b) if 'models/' in x.lower()] or [sh]; pic = re.sub(r'\.\w+$', '', pics[-1])
        if 'churchill_flat' in pic: pic = 'models/mapobjects/tanks_sd/churchill_flat_oasis'
        pic = next((pic + e for e in ('.tga', '.jpg') if (pic + e).lower() in known), pic + '.tga'); mine = 'w_' + sh.split('/')[-1]; THEIRS[mine] = (pic, 'alphafunc' in b.lower() or 'implicitmask' in b.lower()); rows.append((sh, mine))
    REMAP[name] = {'_remap%d' % k: '%s;textures/siauliai/%s' % r for k, r in enumerate(sorted(set(rows)))}
for k, e_ in enumerate(ents):
    for name, (f, _, _) in war.OUTSIDE.items():
        if '"%s"' % f in e_: ents[k] = e_.replace('"classname"', ''.join('"%s" "%s"\n' % v for v in REMAP[name].items()) + '"classname"', 1)
used = {m for mesh in [C.ground, C.walls] + list(chunks.values()) + [v[0] for n, v in C.models.items() if n not in war.OUTSIDE] for m in mesh.by}
open(os.path.join(DIR, 'all.mtl'), 'w').write(''.join('newmtl %s%s\nKd 1 1 1\n' % (TEX, m) for m in sorted(used)))

half = max(abs(X(WEST)), abs(X(EAST)), ey) + 256
ents.insert(0, '{\n"classname" "worldspawn"\n"mapcoordsmins" "%d %d"\n"mapcoordsmaxs" "%d %d"\n"gridsize" "256 256 256"\n"_blocksize" "2048 2048 0"\n"_minlight" "24"\n"_minvertexlight" "24"\n"_mingridlight" "48"\n"message" "Siauliai"\n' % (-half, half, half, -half) + '\n'.join(world) + '\n}')
for d in ('maps', 'scripts', 'levelshots', 'textures/siauliai'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
put = lambda name, text: open(os.path.join(OUT, name), 'w').write(text)
put('maps/siauliai.map', '\n'.join(ents) + '\n')
print('brushes', len(world), 'entities', len(ents), 'size', X(EAST) - X(WEST), 'x', 2 * ey, 'steps', len(steps), 'highest riser', round(max(a[2] - b[2] for a, b in zip(steps, steps[1:])), 1), 'foot', round(steps[-1][2] - zfoot, 1))

# ---------------------------------------------------------------- textures and how they are drawn
TX = os.path.join(OUT, 'textures/siauliai'); stamp = os.path.join(here, '../build/paint.stamp')
if not os.path.exists(stamp) or os.path.getmtime(stamp) < os.path.getmtime('paint.py') or not os.path.exists(os.path.join(TX, 'grass.jpg')):
    for f in os.listdir(TX): os.remove(os.path.join(TX, f))
    paint.all(TX); open(stamp, 'w').close()
import shutil, real
for f in os.listdir(real.DIR):
    if f[:2] == 'x_': shutil.copyfile(os.path.join(real.DIR, f), os.path.join(TX, f))
shutil.copyfile(os.path.join(real.DIR, 'credits.txt'), os.path.join(OUT, 'siauliai-credits.txt'))
file_ = lambda m: 'textures/siauliai/' + m + ('.tga' if os.path.exists(os.path.join(TX, m + '.tga')) else '.jpg')
def shader(m):
    base = m[2:] if m[:2] in ('v_', 'g_') else m; f = file_({'seeglass': 'glass'}.get(base, base)); sky_ = 'textures/siauliai/sky_rt.jpg'; shine = {'glass': .3, 'steel': .35, 'gold': .35, 'car_red': .1, 'car_blue': .1, 'car_grey': .1, 'car_white': .06, 'car_dark': .14}.get(base)
    gloss = '\t{\n\t\tmap %s\n\t\tblendFunc add\n\t\trgbGen const ( %s %s %s )\n\t\ttcGen environment\n\t}\n' % (sky_, shine, shine, shine) if shine else ''
    if m[:2] == 'v_':
        if base == 'flame': return 'textures/siauliai/v_flame\n{\n\tcull disable\n\tsurfaceparm nomarks\n\tsurfaceparm trans\n\tsurfaceparm pointlight\n\tsurfaceparm nonsolid\n\t{\n\t\tanimMap 11 %s\n\t\tblendFunc GL_SRC_ALPHA GL_ONE\n\t\trgbGen identity\n\t}\n}\n' % ' '.join('textures/sfx/flame%d.tga' % k for k in range(1, 9))
        if base[:5] == 'smoke' or base[:6] == 'column': k = int(base[-1]) / 6; far = base[0] == 'c'; move, ink, pace = ('220 110 1700', '.17 .165 .16', .04) if far else ('90 40 620', '.24 .23 .22', .11); return 'textures/siauliai/%s\n{\n\tcull disable\n\tsurfaceparm nomarks\n\tsurfaceparm trans\n\tsurfaceparm pointlight\n\tsurfaceparm nonsolid\n\tsort additive\n\tdeformVertexes autosprite\n\tdeformVertexes move %s sawtooth 0 1 %.3f %s\n\t{\n\t\tclampmap gfx/misc/smokepuff.tga\n\t\tblendFunc blend\n\t\trgbGen const ( %s )\n\t\talphaGen wave inversesawtooth 0 .8 %.3f %s\n\t}\n}\n' % (m, move, k, pace, ink, k, pace)
        if base in ('soot', 'scorch', 'grime', 'mire', 'cracks'): return 'textures/siauliai/%s\n{\n\tqer_editorimage %s\n\tpolygonOffset\n\tsurfaceparm nomarks\n\tsurfaceparm trans\n\tsurfaceparm pointlight\n\tsurfaceparm nonsolid\n\t{\n\t\tclampmap %s\n\t\tblendFunc blend\n\t\trgbGen exactVertex\n\t}\n}\n' % (m, f, f)
        if base == 'seeglass': return 'textures/siauliai/v_seeglass\n{\n\tcull disable\n\tsurfaceparm nomarks\n\tsurfaceparm trans\n\tsurfaceparm pointlight\n\t{\n\t\tmap %s\n\t\tblendFunc blend\n\t\trgbGen exactVertex\n\t\talphaGen const .34\n\t}\n\t{\n\t\tmap %s\n\t\tblendFunc add\n\t\trgbGen const ( .16 .16 .16 )\n\t\ttcGen environment\n\t}\n}\n' % (f, sky_)
        wave = '\tdeformVertexes wave 90 sin 0 2.6 0 .55\n' if base[:5] == 'flag_' else ''
        if base == 'jet': return 'textures/siauliai/v_jet\n{\n\tcull disable\n\tsurfaceparm nomarks\n\tsurfaceparm trans\n\tsurfaceparm pointlight\n\tsurfaceparm nonsolid\n\tq3map_noVertexShadows\n\t{\n\t\tmap %s\n\t\tblendFunc add\n\t\trgbGen const ( .5 .55 .6 )\n\t\ttcMod scroll 0 .9\n\t}\n}\n' % f
        if f.endswith('.tga'): return 'textures/siauliai/%s\n{\n\tqer_editorimage %s\n\tcull disable\n\tnopicmip\n\tsurfaceparm alphashadow\n\tsurfaceparm trans\n\tsurfaceparm nomarks\n\tsurfaceparm pointlight\n%s\t{\n\t\tmap %s\n\t\talphaFunc GE128\n\t\tdepthWrite\n\t\trgbGen exactVertex\n\t}\n}\n' % (m, f, wave, f)
        if base == 'lampglass': return 'textures/siauliai/%s\n{\n\tsurfaceparm nomarks\n\tsurfaceparm pointlight\n\t{\n\t\tmap %s\n\t\trgbGen identity\n\t}\n}\n' % (m, f)
        if base == 'paint': return 'textures/siauliai/%s\n{\n\tqer_editorimage %s\n\tpolygonOffset\n\tsurfaceparm nomarks\n\tsurfaceparm pointlight\n\t{\n\t\tmap %s\n\t\trgbGen exactVertex\n\t}\n}\n' % (m, f, f)
        return 'textures/siauliai/%s\n{\n\tqer_editorimage %s\n\tsurfaceparm nomarks\n\tsurfaceparm pointlight\n\t{\n\t\tmap %s\n\t\trgbGen exactVertex\n%s\t}\n%s}\n' % (m, f, f, '\t\ttcMod turb 0 .02 0 .2\n' if base == 'water' else '', gloss)
    if m in ('torn', 'rail', 'pane', 'roof_two'): k = {'torn': 'brickred', 'roof_two': 'roof_red', 'pane': 'panes'}.get(m, m); f = file_(k); return 'textures/siauliai/%s\n{\n\tqer_editorimage %s\n\tcull disable\n%s\t{\n\t\tmap %s\n%s\t\trgbGen identity\n\t}\n\t{\n\t\tmap $lightmap\n\t\tblendFunc GL_DST_COLOR GL_ZERO\n\t\trgbGen identity\n%s\t}\n}\n' % (m, f, '\tsurfaceparm alphashadow\n\tsurfaceparm trans\n\tnopicmip\n' if m == 'rail' else '', f, '\t\talphaFunc GE128\n\t\tdepthWrite\n' if m == 'rail' else '', '\t\tdepthFunc equal\n' if m == 'rail' else '')
    extra = '\tq3map_nonplanar\n\tq3map_lightmapAxis z\n\tq3map_lightmapMergable\n\tq3map_lightmapSampleSize 16\n' if m[:2] == 'g_' else '\tq3map_lightmapSampleSize 16\n'
    return 'textures/siauliai/%s\n{\n\tqer_editorimage %s\n%s\t{\n\t\tmap $lightmap\n\t\trgbGen identity\n\t}\n\t{\n\t\tmap %s\n\t\tblendFunc GL_DST_COLOR GL_ZERO\n\t\trgbGen identity\n\t}\n}\n' % (m, f, extra, f)
plain = {'hedge', 'pav_grey', 'granite', 'plaster', 'warwall', 'crate', 'radio', 'sand'}
put('scripts/siauliai.shader', '\n'.join(shader(m) for m in sorted(used | plain)) + ''.join('textures/siauliai/%s\n{\n\tqer_editorimage %s\n%s\tsurfaceparm nomarks\n\tsurfaceparm pointlight\n\t{\n\t\tmap %s\n%s\t\trgbGen exactVertex\n\t}\n}\n' % (n_, f_, '\tcull disable\n\tsurfaceparm alphashadow\n\tsurfaceparm trans\n' if a_ else '', f_, '\t\talphaFunc GE128\n\t\tdepthWrite\n' if a_ else '') for n_, (f_, a_) in sorted(THEIRS.items())) + ''.join('''
textures/siauliai/%s
{
	surfaceparm nodraw
	surfaceparm nomarks
%s}
''' % (n_, k) for n_, k in (('hard', ''), ('soft', '\tsurfaceparm woodsteps\n\tsurfaceparm trans\n'), ('turf', '\tsurfaceparm grasssteps\n'))) + '''
textures/siauliai/sky
{
	qer_editorimage textures/siauliai/sky_up.jpg
	q3map_lightimage textures/siauliai/sky_up.jpg
	q3map_sunExt 1 0.87 0.7 125 215 36 2 8
	q3map_skylight 150 3
	surfaceparm sky
	surfaceparm noimpact
	surfaceparm nomarks
	surfaceparm nolightmap
	skyparms textures/siauliai/sky - -
	nopicmip
}
''' + ''.join('''levelshots/siauliai_cc_%s
{
	nopicmip
	nocompress
	nomipmaps
	{
		clampmap levelshots/siauliai_cc.tga
		%s
	}
}
''' % p for p in (('automap', 'depthFunc equal\n\t\trgbGen identity'), ('trans', 'blendfunc blend\n\t\trgbGen identity\n\t\talphaGen vertex'))))
put('scripts/shaderlist.txt', 'siauliai\ncommon\n')

# ---------------------------------------------------------------- command map: the area from above
im = Image.new('RGB', (1024, 1024), (70, 78, 66)); d = ImageDraw.Draw(im); P = lambda x, y: ((x + half) / (2 * half) * 1024, (half - y) / (2 * half) * 1024)
d.rectangle([*P(ex0, ey), *P(ex1, -ey)], fill=(126, 138, 112))
for q, _ in areas: d.polygon([P(X(a), Y(b)) for a, b in q], fill=(186, 176, 156))
for line, w, kind in sorted(roads, key=lambda r: -r[1]): d.line([P(X(a), Y(b)) for a, b in line], fill=(196, 186, 166) if kind == 'paving' else (146, 148, 150), width=max(2, round(w * 2 * M / (2 * half) * 1024)))
for q, i in solid: d.polygon([P(*p) for p in q], fill=(92, 104, 150) if i == CATHEDRAL else (84, 84, 92), outline=(40, 40, 46))
for y in range(1024):
    if not P(0, ey)[1] <= y <= P(0, -ey)[1]: d.line([(0, y), (1023, y)], fill=(54, 60, 52))
d.rectangle([*P(ex0, ey), *P(ex1, -ey)], outline=(30, 30, 30), width=2)
im.convert('RGBA').save(os.path.join(OUT, 'levelshots/siauliai_cc.tga')); im.crop((128, 128, 896, 896)).resize((256, 256)).save(os.path.join(OUT, 'levelshots/siauliai.tga')); im.save('../out/map-above.png')
poster = Image.new('RGB', (256, 256), (222, 214, 192)); poster.paste(im.crop((60, 312, 964, 712)).resize((236, 190)), (10, 50)); d_ = ImageDraw.Draw(poster); f_ = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 30); d_.text((128, 27), 'ŠIAULIAI', font=f_, fill=(70, 40, 34), anchor='mm'); d_.rectangle([10, 50, 245, 239], outline=(70, 60, 50), width=2); paint.worn(poster, .8, .95, .25).save(os.path.join(TX, 'townmap.jpg'), quality=88)
json.dump(dict(mid=MID, solid=solid, flag=at(fu, fv), radio=(rx, ry, rz), gate=(bx, 0, round(bz)), allies=at(596, 0), axis=at(-52, 34), cathedral_allies=at(236, 25), cathedral_axis=at(148, 0), post=(cx, cy - 40, cz)), open('places.json', 'w'))

# Where the sky is open and how high the ground lies, for mortars, air strikes and shells (256 x 256, read by bg_tracemap.c).
lo_, hi_ = -700, 1000; rows = []; sky_ = HIGH
tall = [(q, max(floor(*p) for p in q) + (17 * M if i == CATHEDRAL else 300)) for q, i in solid]; tall = [(min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q), q, h) for q, h in tall]
gh = lambda h: max(1, min(255, round(1 + (h - lo_) / (hi_ - lo_) * 254)))
for j in range(256):
    row = bytearray(); y = -half + (j + .5) * 2 * half / 256   # the picture's first row is the south
    for i in range(256):
        x = -half + (i + .5) * 2 * half / 256
        if not (ex0 < x < ex1 and -ey < y < ey): row += bytes((0, 0, 0, 0)); continue
        h = floor(x, y)
        for a, b, c, d_, q, t_ in tall:
            if a < x < b and c < y < d_ and inside((x, y), q): h = max(h, t_)
        row += bytes((255, gh(h), gh(h), 255))
    rows.append(row)
import struct
head = b''.join(struct.pack('<i', v) for v in (lo_, hi_, lo_, hi_, sky_, sky_)); rows[0][:24] = head
open(os.path.join(OUT, 'maps/siauliai_tracemap.tga'), 'wb').write(bytes((0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 32, 0)) + b''.join(rows))

# ---------------------------------------------------------------- where pictures are taken from
def view(u, v, up, tu, tv, tup): a, b = at(u, v, up), at(tu, tv, tup); d = [q - p for p, q in zip(a, b)]; return [*a, round(-math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 1), round(math.degrees(math.atan2(d[1], d[0])), 1)]
json.dump({'siauliai': [view(*v_) for v_ in ((14, -31, 60, 1.9, -25, 260), (313, -3, 66, 322, 2, 70), (262, -7, 60, 235, -7, -20), (128, -5, 90, 148, -17, -40), (106, -27, 60, 112, -13, 50), (193, -35, 480, 192, 6, 40), (-75, -5, 80, -54, -15, 200), (5, -85, 520, 2, -25, 60))]}, open('../tools/views.json', 'w'))

# ---------------------------------------------------------------- texts
put('maps/siauliai.objdata', '''wm_mapdescription allied "Fight your way up from Sundial Square, take the cathedral and destroy the Axis radio transmitter on Resurrection Square."
wm_mapdescription axis "Hold the city: keep the Allies from the steps and the cathedral, and protect the radio transmitter on Resurrection Square."
wm_mapdescription neutral "Siauliai: the Allies climb from Sundial Square to the cathedral, and on to the Axis radio transmitter on Resurrection Square."
''' + ''.join('wm_objective_%s_desc %d "%s Objective:**%s"\n' % (s, n_, 'Primary' if n_ == 1 else 'Secondary', t_) for s, L in (
    ('axis', ('Protect the Radio Transmitter on Resurrection Square.', 'Keep the Allies from blowing up the Barricade at the steps.', 'Hold the flag by the cathedral.', 'Keep the Allies from setting up a Command Post behind the cathedral.', 'Set up a Command Post behind the cathedral.')),
    ('allied', ('Destroy the Radio Transmitter on Resurrection Square.', 'Blow up the Barricade to open the steps.', 'Take the flag by the cathedral.', 'Set up a Command Post behind the cathedral.', 'Keep the Axis from setting up a Command Post behind the cathedral.'))) for n_, t_ in enumerate(L, 1)))
put('scripts/siauliai.arena', '''{
	map "siauliai"
	longname "Siauliai"
	type "wolfmp wolfsw"
	timelimit 20
	axisRespawnTime 20
	alliedRespawnTime 20
	briefing "The Allies climb from Sundial Square to the cathedral, and on to the Axis radio transmitter on Resurrection Square."
	axiswintext "The transmitter still stands. The Axis hold the city."
	alliedwintext "The transmitter is silent. The Allies have taken the city."
	mapposition_x 600
	mapposition_y 300
}
''')
CLASSES = ('soldier', 'lieutenant', 'medic', 'engineer', 'covertops')
charge = lambda team, f: ''.join('\t\tsetchargetimefactor %d %s %s\n' % (team, c, f) for c in CLASSES)
def post(side, team, obj, Name):
    other = 1 - team; m = side + '_compost_built_model'
    return f'''
{side}_compost_built
{{
	spawn
	{{
		wait 400
{charge(team, 1)}		sethqstatus {team} 0
		constructible_class 2
	}}
	buildstart final
	{{
		setstate {m} underconstruction
		setstate neutral_compost_closed_clip invisible
		setstate neutral_compost_closed_model invisible
	}}
	built final
	{{
		setstate {m} default
{charge(team, 0.75)}		sethqstatus {team} 1
		wm_announce "{Name} Command Post constructed. Charge speed increased!"
		wm_objective_status {obj} {team} 1
		wm_objective_status {obj} {other} 2
	}}
	decayed final
	{{
		setstate {m} invisible
		setstate neutral_compost_closed_clip default
		setstate neutral_compost_closed_model default
	}}
	death
	{{
		setstate {m} invisible
		setstate neutral_compost_closed_clip default
		setstate neutral_compost_closed_model default
{charge(team, 1)}		sethqstatus {team} 0
		wm_announce "The {Name} Command Post has been destroyed!"
		wm_objective_status {obj} {team} 0
		wm_objective_status {obj} {other} 0
	}}
}}

{m}
{{
	spawn
	{{
		wait 400
		setstate {m} invisible
	}}
}}
'''
put('maps/siauliai.script', '''// Siauliai: the Allies come up from Sundial Square.
game_manager
{
	spawn
	{
		wm_axis_respawntime 20
		wm_allied_respawntime 20
		wm_number_of_objectives 5
		wm_set_round_timelimit 20
''' + ''.join('\t\twm_objective_status %d %d 0\n' % (o, t_) for o in range(1, 6) for t_ in (0, 1)) + '''		wm_set_main_objective 1 0
		wm_set_main_objective 1 1
		wm_set_defending_team 0
		wm_setwinner 0
		wait 50
		setautospawn "Sundial Square" 1
		setautospawn "Cathedral" 0
	}
	trigger barricade_down
	{
		wm_announce "Allies have blown up the Barricade. The steps and the north street are open!"
		alertentity northblock
		wm_objective_status 2 1 1
		wm_objective_status 2 0 2
	}
	trigger flag_allies
	{
		wm_announce "Allies have taken the Cathedral!"
		wm_objective_status 3 1 1
		wm_objective_status 3 0 2
	}
	trigger flag_axis
	{
		wm_announce "Axis have taken back the Cathedral!"
		wm_objective_status 3 1 2
		wm_objective_status 3 0 1
	}
	trigger radio_down
	{
		wm_announce "Allies have destroyed the Radio Transmitter!"
		wm_objective_status 1 1 1
		wm_objective_status 1 0 2
		wm_setwinner 1
		wait 1500
		wm_endround
	}
}

barricade
{
	spawn
	{
		wait 50
		constructible_class 3
	}
	death
	{
		trigger game_manager barricade_down
	}
}

radio
{
	spawn
	{
		wait 50
		constructible_class 3
	}
	death
	{
		trigger game_manager radio_down
	}
}

cathedral_flag
{
	spawn
	{
		accum 0 set 0 // whose it is: 0 Axis, 1 Allies
	}
	trigger allied_capture
	{
		accum 0 abort_if_equal 1
		accum 0 set 1
		trigger game_manager flag_allies
		alertentity cathedral_wobj
		alertentity cathedral_spawns
		setautospawn "Cathedral" 1
		setautospawn "Resurrection Square" 0
	}
	trigger axis_capture
	{
		accum 0 abort_if_equal 0
		accum 0 set 0
		trigger game_manager flag_axis
		alertentity cathedral_wobj
		alertentity cathedral_spawns
		setautospawn "Cathedral" 0
		setautospawn "Sundial Square" 1
	}
}
''' + post('allied', 1, 4, 'Allied') + post('axis', 0, 5, 'Axis'))
