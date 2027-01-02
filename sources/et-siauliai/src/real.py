# The rounder things: models by others (models/SOURCES.md, brought in by import/) and our own flags, radio station, barricade and ruin.
#   real.all() gives name: (Mesh, boxes), as props.all() does. c_ stands for a parked car, b_ for a burnt one.
import json, math, os, random
from mesh import Mesh, add, unit
import war
here = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(here, 'models')
def load(name, lift=0):
    m = Mesh()
    for mat, L in json.load(open(os.path.join(DIR, name + '.json'))).items():
        for p in L:
            P, U, N = [(x, y, z + lift) for x, y, z in p['pos']], p['uv'], [tuple(n) for n in p['nor']]
            for i in p['idx']: m.poly(mat, [P[k] for k in i], [tuple(U[k]) for k in i], [N[k] for k in i])
    return m
def size(m): V = [v for L in m.by.values() for P, _, _ in L for v in P]; return [max(v[k] for v in V) for k in range(3)]
def car(name, lift=0):
    m = load(name, lift); l, w, h = size(m); w = min(w, 36); return m, [(-l, -w, 0, l, w, h * .62), (-l * .66, -w * .84, h * .62, l * .4, w * .84, h)]
def van(name, lift=0): m = load(name, lift); l, w, h = size(m); w = min(w, 42); return m, [(-l, -w, 0, l, w, h)]
def block(name, shrink=0, low=0): m = load(name); l, w, h = size(m); return m, [(-l + shrink, -w + shrink, low, l - shrink, w - shrink, h)]
# ---------------------------------------------------------------- flags
def flag(seed=0, tatters=False):
    """A tall pole on a stone foot, with the three colours in the wind."""
    m = Mesh(); R = random.Random(seed); m.lathe('granite', [(34, -20), (34, 5), (31, 8), (24, 8), (24, 15), (21, 18), (0, 18)], 12, 5); m.lathe('steel', [(8, 18), (8, 24), (5, 28), (4.6, 200), (3, 470), (0, 471)], 12, 1); m.lathe('gold', [(0, 469), (4.4, 471.5), (6, 476), (4.4, 480.5), (0, 482)], 10, 1)
    m.tube('iron', (6.5, 0, 42), (5, 0, 462), .5, .5, 3); m.box('iron', 4, -2, 40, 8, 2, 50, 16, bottom=True)
    L, H, top, nx, nz = 168, 101, 462, 14, 5; ph = R.uniform(0, 6)
    def P(i, j):
        s, t = i / nx, j / nz; x = 5 + L * s * (1 - .05 * s); a = s ** .8; return (x, a * (13 * math.sin(s * 7.5 + ph + t * .9) + 5 * math.sin(s * 15 + ph * 2 - t * 1.6)), top - H * (1 - t) - 20 * s ** 1.6 + 3 * a * math.sin(s * 9 + ph))
    G = [[P(i, j) for j in range(nz + 1)] for i in range(nx + 1)]
    def N(i, j):
        a, b = G[max(0, i - 1)][j], G[min(nx, i + 1)][j]; c, d = G[i][max(0, j - 1)], G[i][min(nz, j + 1)]; u, v = [b[k] - a[k] for k in range(3)], [d[k] - c[k] for k in range(3)]; n = unit((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])); return unit((n[0] * .8, n[1] * .8, .55))   # cloth lets the light of the sky through: never quite dark
    for i in range(nx):
        for j in range(nz): c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; m.poly('flag_torn' if tatters else 'flag_lt', [G[a][b] for a, b in c], [(a / nx, b / nz) for a, b in c], [N(a, b) for a, b in c])
    return m, [(-22, -22, 0, 22, 22, 18), (-5, -5, 18, 5, 5, 300)]
# ---------------------------------------------------------------- the radio station, what the Allies blow up at the end
def round_box(m, mat, x0, y0, z0, x1, y1, z1, r=4, size=64, at=(0, 0, 0), turn=0):
    """A box with its upright edges and its top edge taken off."""
    c, s = math.cos(turn), math.sin(turn); W = lambda x, y, z: (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z)
    ring = lambda k: [(x1 - r - k, y0 + k), (x1 - k, y0 + r + k), (x1 - k, y1 - r - k), (x1 - r - k, y1 - k), (x0 + r + k, y1 - k), (x0 + k, y1 - r - k), (x0 + k, y0 + r + k), (x0 + r + k, y0 + k)]; A, B = ring(0), ring(r * .7); z2 = z1 - r * .7
    for i in range(8):
        a, b, p, q = A[i], A[(i + 1) % 8], B[i], B[(i + 1) % 8]; l = math.dist(a, b) / size
        m.quad(mat, W(*a, z0), W(*b, z0), W(*b, z2), W(*a, z2), l, (z2 - z0) / size); m.quad(mat, W(*a, z2), W(*b, z2), W(*q, z1), W(*p, z1), l, .1)
    m.poly(mat, [W(*p, z1) for p in B], [(p[0] / size, p[1] / size) for p in B])
def dish(m, c, turn, tilt, r=34):
    """A bowl that listens to the sky, on its bracket."""
    f = (math.cos(turn) * math.cos(tilt), math.sin(turn) * math.cos(tilt), math.sin(tilt)); u = (-math.sin(turn), math.cos(turn), 0); v = (-math.cos(turn) * math.sin(tilt), -math.sin(turn) * math.sin(tilt), math.cos(tilt)); n = 14; rings = [(0, 0), (.45, .07), (.78, .2), (1, .36)]
    P = lambda k, i, back=0: add(add(add(c, f, rings[k][1] * r - back), u, rings[k][0] * r * math.cos(i * 2 * math.pi / n)), v, rings[k][0] * r * math.sin(i * 2 * math.pi / n)); nm = lambda k, i, s: unit(add(add(tuple(x * s for x in f), u, -s * rings[k][0] * .6 * math.cos(i * 2 * math.pi / n)), v, -s * rings[k][0] * .6 * math.sin(i * 2 * math.pi / n)))
    for k in range(3):
        for i in range(n):
            a, b = [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)], [(k, i + 1), (k + 1, i + 1), (k + 1, i), (k, i)]
            for q, s, back in ((a, 1, 0), (b, -1, 2)): q = q if k else [x for x in q if x != (0, i + 1)]; m.poly('plate', [P(*x, back) for x in q], [(x[1] / n * 2, x[0] / 3) for x in q], [nm(*x, s) for x in q])
    tip = add(c, f, r * .95); m.tube('iron', tip, add(tip, f, -7), 3.4, 2.4, 6, cap=True); [m.tube('iron', P(3, i), tip, .8, .8, 3) for i in (1, 6, 11)]
def station():
    """A lattice mast with its dishes and wires, radio cabinets, a generator and its cables. The mast stands in the middle."""
    m = Mesh(); k = .84; m.put(load('mast'), (0, 0, 0), .2, k)
    for z, a, t in ((330, .6, .12), (392, 2.5, .3), (450, 4.4, .1)): d = (math.cos(a), math.sin(a), 0); dish(m, (d[0] * 46, d[1] * 46, z), a, t, 30 if z != 392 else 24); m.tube('iron', (d[0] * 22, d[1] * 22, z), (d[0] * 46, d[1] * 46, z), 2.6, 2.6, 6)
    for i in range(3):
        a = i * 2.094 + .5; e = (88 * math.cos(a), 88 * math.sin(a)); m.lathe('concrete', [(11, -4), (10, 9), (0, 10)], 8, 1, at=(*e, 0))
        for z in (250, 430): m.tube('iron', (18 * math.cos(a), 18 * math.sin(a), z), (*e, 9), .7, .7, 3)
    for y, h, t in ((-62, 74, .06), (-30, 66, -.03)):   # two cabinets with their faces to the north
        round_box(m, 'olive', -22, -14, 4, 22, 14, h, 3, 64, (58, y, 0), math.pi / 2 + t); m.box('iron', -19, -11, 0, 19, 11, 4, 32, at=(58, y, 0), turn=math.pi / 2 + t)
        c, s = math.cos(math.pi / 2 + t), math.sin(math.pi / 2 + t); Q = lambda x, o, z: (58 + x * c - o * s, y + x * s + o * c, z); m.quad('panel', Q(18, 14.4, 12), Q(-18, 14.4, 12), Q(-18, 14.4, h - 6), Q(18, 14.4, h - 6)); m.quad('panel', Q(-18, -14.4, 12), Q(18, -14.4, 12), Q(18, -14.4, h - 6), Q(-18, -14.4, h - 6))
    g = (-60, 44, 0); round_box(m, 'olive', -32, -17, 14, 32, 17, 48, 6, 64, g, .3); c, s = math.cos(.3), math.sin(.3); G = lambda x, y, z: (g[0] + x * c - y * s, g[1] + x * s + y * c, z)   # generator on two wheels
    for y in (-20, 20): m.tube('rubber', G(4, y - 3, 13), G(4, y + 3, 13), 13, 13, 12, cap=True); m.tube('rubber', G(4, y + 3, 13), G(4, y - 3, 13), 13, 13, 12, cap=True); m.tube('steel', G(4, y - 3.6, 13), G(4, y + 3.6, 13), 6, 6, 8, cap=True)
    m.tube('iron', G(32, 0, 18), G(62, 0, 5), 2, 2, 6); m.tube('rust', G(-18, 8, 48), G(-18, 8, 64), 2.6, 2.6, 7); m.tube('rust', G(-18, 8, 64), G(-25, 8, 69), 2.6, 2.6, 7, cap=True); m.quad('panel', G(-20, -17.4, 20), G(20, -17.4, 20), G(20, -17.4, 42), G(-20, -17.4, 42)); m.lathe('rust', [(11, 0), (11.6, 1), (11.6, 2), (11, 3), (11, 15), (11.6, 16), (11, 17), (11, 31), (11.6, 32), (10, 33), (0, 32)], 12, 2, at=(-64, -28, 0)); m.lathe('olive', [(11, 0), (11.6, 1), (11.6, 2), (11, 3), (11, 15), (11.6, 16), (11, 17), (11, 31), (11.6, 32), (10, 33), (0, 32)], 12, 2, at=(-42, -42, 0))
    for p in ([(-28, 40, 2), (-10, 52, 1.4), (22, 30, 1.4), (46, -16, 1.4), (58, -24, 5)], [(20, 6, 3), (34, -10, 1.3), (44, -46, 1.3), (50, -58, 5)], [(-30, 34, 2), (-26, 12, 1.4), (-16, 4, 3)]): [m.tube('rubber', a, b, 1.5, 1.5, 5) for a, b in zip(p, p[1:])]
    return m, []
# ---------------------------------------------------------------- the barricade at the foot of the steps
def blockade(w=160, h=158):
    """Logs, boards and sheets of iron nailed together over a row of sandbags: y from -w to w."""
    m = Mesh(); R = random.Random(12)
    for i in range(9):   # logs rammed into the ground
        y = -w + 10 + i * (2 * w - 20) / 8 + R.uniform(-5, 5); r = R.uniform(6, 8); z = h * R.uniform(.86, 1.06); l = R.uniform(-5, 5); m.tube('bark', (0, y, -40), (l, y + R.uniform(-5, 5), z), r * 1.08, r, 9, 1, 3); m.lathe('wood', [(r, 0), (0, 4)], 9, 1, at=(l, y, z - .5))
    for s in (-1, 1):
        z = 24
        while z < h - 14:   # boards of all lengths, none quite level
            y = -w
            while y < w - 24:
                l = min(w - y, R.uniform(90, 190)); b = R.uniform(15, 23); t = R.uniform(-.045, .045); x = s * (8.5 + R.uniform(0, 2.5)); mat = R.choice(('planks', 'planks', 'planks', 'wood', 'charred'))
                if R.random() < .97:
                    p = lambda u, v, o: (x + s * o, y + u + 2 - v * t, z + v + (u - l / 2) * t); q = [(0, 0), (l - 4, 0), (l - 4, b), (0, b)]; q = q if s > 0 else q[::-1]; m.poly(mat, [p(u, v, 2.6) for u, v in q], [(u / 128, v / 48 + z / 90) for u, v in q]); e = [p(0, b, 2.6), p(l - 4, b, 2.6), p(l - 4, b, 0), p(0, b, 0)]; e = e if s > 0 else e[::-1]; m.poly(mat, e, [(0, 0), (l / 128, 0), (l / 128, .05), (0, .05)]); f = [p(0, 0, 0), p(l - 4, 0, 0), p(l - 4, 0, 2.6), p(0, 0, 2.6)]; f = f if s > 0 else f[::-1]; m.poly(mat, f, [(0, 0), (l / 128, 0), (l / 128, .05), (0, .05)])
                y += l
            z += b + R.uniform(0, 3)
        for y, z, l, b, t in ((-92, 46, 74, 92, .1), (38, 30, 88, 74, -.07), (112, 74, 60, 70, .05)):   # sheets of corrugated iron
            y *= s; n = 8; P = lambda u, v: (s * (18.5 + 2.2 * math.sin(u * n * math.pi)), y + (u - .5) * l - (v - .5) * b * t, z + v * b + (u - .5) * l * t)
            for i in range(n * 2): q = [(i / n / 2, 0), ((i + 1) / n / 2, 0), ((i + 1) / n / 2, 1), (i / n / 2, 1)]; q = q if s > 0 else q[::-1]; m.poly('rust', [P(*c) for c in q], [(c[0] * l / 64, c[1] * b / 64) for c in q])
        for y0, y1 in ((-120, -58), (64, 8), (118, 84)): m.tube('bark', (s * 64, y0, -6), (s * 9, y1, h * .72), 5.5, 4.5, 8, 1, 2)   # props
        for k, y in enumerate((-106, 0, 106)): b, _ = war.bags(3 if k != 1 else 4, 112, 3 + k); m.put(b, (s * 31, y, 0), math.pi / 2)
    for y in (-84, 76): b, _ = war.wire(150); m.put(b, (0, y, h - 6), math.pi / 2)
    return m, []
def ruin(l=192):
    """What is left of a wall: plaster over brick, its top broken off in a ragged line."""
    m = Mesh(); R = random.Random(4); n = 22; X = [-l / 2 + l * (i + (R.uniform(-.3, .3) if 0 < i < n else 0)) / n for i in range(n + 1)]; B = ((-96, 62), (-70, 108), (-44, 120), (-18, 92), (4, 101), (30, 60), (62, 44), (80, 52), (96, 30)); t = 8
    def top(x): a, b = next((p, q) for p, q in zip(B, B[1:]) if x <= q[0] + .01); return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    for s in (-1, 1):   # each face breaks off a little differently, the bricks between them show
        H = [top(x) + R.uniform(-6, 6) for x in X]
        for i in range(n): p = [(X[i], s * t, -20), (X[i + 1], s * t, -20), (X[i + 1], s * t, H[i + 1]), (X[i], s * t, H[i])]; p = p if s < 0 else p[::-1]; m.poly('warwall', p, [(q[0] / 220, q[2] / 220 + .2) for q in p])
        if s < 0: F = H
    for i in range(n):
        m.quad('brickred', (X[i], -t, F[i]), (X[i + 1], -t, F[i + 1]), (X[i + 1], t, H[i + 1]), (X[i], t, H[i]), .15, .25)
        if i % 2: h = R.uniform(3, 8); m.box('brickred', X[i], -t + 1, min(F[i], F[i + 1], H[i], H[i + 1]) - 3, X[i] + R.uniform(7, 11), t - R.uniform(1, 8), max(F[i], H[i]) + h, 64)
    for x, e, f, h in ((X[0], -1, F[0], H[0]), (X[-1], 1, F[-1], H[-1])): q = [(x, -t, -20), (x, t, -20), (x, t, h), (x, -t, f)]; m.quad('brickred', *(q if e > 0 else q[::-1]), .2, 1)
    d, _ = war.debris(6, 26, 84, ('brickred', 'rubble', 'brickred')); m.put(d, (20, 0, 0)); return m, []
def all():
    P = dict(c_vaz2101=car('vaz2101'), c_zaz=car('zaz'), c_volga=car('volga'), c_moskvich=car('moskvich'), c_vaz2199=car('vaz2199'), c_euro80=car('euro80'), c_uaz=van('uaz'), c_raf=van('raf'), b_vaz2101=car('burnt_vaz2101', -5), b_zaz=car('burnt_zaz', -5), b_vaz2199=car('burnt_vaz2199', -4), b_raf=van('burnt_raf', -5), bus=van('paz'), burntbus=block('wreckbus', 4), kiosk=block('kiosk90', 8, -12), kioskrust=block('kioskrust', 6, -12), kioskgreen=block('kioskgreen', 12, -12),
        flag1=flag(1), flag2=flag(2, True), flag3=flag(5), station=station(), blockade=blockade(), ruin=ruin())
    m = load('shelter'); l, w, h = size(m); P['stop'] = m, [(-l, -w, -8, l, w, 2), (-70, 46, 2, 70, 50, 88), (-70, 0, 2, -66, 46, 88), (66, 0, 2, 70, 46, 88), (-l, -w, 88, l, w, 92)]
    return P
if __name__ == '__main__':
    for n, (m, b) in all().items(): print(n, m.tris, 'triangles', [round(v) for v in size(m)], len(b), 'blocks')
