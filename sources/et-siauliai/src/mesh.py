# A bag of polygons written as an OBJ model the map compiler reads. Points go round anticlockwise as seen from the front.
import math
T = 'textures/siauliai/'
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b, k=1): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a): l = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1; return (a[0] / l, a[1] / l, a[2] / l)
class Mesh:
    def __init__(self): self.by = {}; self.tris = 0
    def poly(self, mat, pts, uv, normals=None):
        if normals is None:
            n = (0, 0, 0)
            for i in range(1, len(pts) - 1): n = add(n, cross(sub(pts[i], pts[0]), sub(pts[i + 1], pts[0])))
            normals = [unit(n)] * len(pts)
        self.by.setdefault(mat, []).append((pts, uv, normals)); self.tris += len(pts) - 2
    def quad(self, mat, a, b, c, d, u=1, v=1): self.poly(mat, [a, b, c, d], [(0, 0), (u, 0), (u, v), (0, v)])
    def flat(self, mat, pts, size, up=True):
        """A level or sloping piece whose picture lies on the map's own grid."""
        self.poly(mat, pts, [(p[0] / size, p[1] / size) for p in pts], None)
    def box(self, mat, x0, y0, z0, x1, y1, z1, size=64, top=None, bottom=False, turn=0, at=(0, 0, 0)):
        c, s = math.cos(turn), math.sin(turn); P = lambda x, y, z: (at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z); w, l, h = (x1 - x0) / size, (y1 - y0) / size, (z1 - z0) / size
        for (ax, ay), (bx, by), k in (((x0, y0), (x1, y0), w), ((x1, y0), (x1, y1), l), ((x1, y1), (x0, y1), w), ((x0, y1), (x0, y0), l)): self.quad(mat, P(ax, ay, z0), P(bx, by, z0), P(bx, by, z1), P(ax, ay, z1), k, h)
        if top is not False: self.quad(top or mat, P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1), w, l)
        if bottom: self.quad(mat, P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0), w, l)
    def tube(self, mat, a, b, ra, rb, n=6, u=1, v=1, cap=False):
        """A round bar between two points."""
        d = unit(sub(b, a)); e = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); f = cross(d, e)
        ring = [(math.cos(i * 2 * math.pi / n), math.sin(i * 2 * math.pi / n)) for i in range(n + 1)]; N = [unit(add(tuple(x * c for x in e), f, s)) for c, s in ring]
        for i in range(n):
            p, q = N[i], N[i + 1]; self.poly(mat, [add(a, p, ra), add(a, q, ra), add(b, q, rb), add(b, p, rb)][:3 if rb == 0 else 4], [(i * u / n, 0), ((i + 1) * u / n, 0), ((i + 1) * u / n, v), (i * u / n, v)][:3 if rb == 0 else 4], [p, q, q, p][:3 if rb == 0 else 4])
        if cap: self.poly(mat, [add(b, N[i], rb) for i in range(n)], [(.5 + .5 * ring[i][0], .5 + .5 * ring[i][1]) for i in range(n)])
    def lathe(self, mat, prof, n=8, u=1, at=(0, 0, 0), v=None):
        """Turned round a standing axis: profile of (radius, height) from below."""
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            s = unit((zb - za, 0, ra - rb)); va, vb = (v(za), v(zb)) if v else (0, 1)
            for i in range(n):
                a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n; ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); na, nb = (s[0] * ca, s[0] * sa, s[2]), (s[0] * cb, s[0] * sb, s[2])
                P = lambda r, c, q, z: (at[0] + r * c, at[1] + r * q, at[2] + z); k = [(P(ra, ca, sa, za), (i * u / n, va), na), (P(ra, cb, sb, za), ((i + 1) * u / n, va), nb), (P(rb, cb, sb, zb), ((i + 1) * u / n, vb), nb), (P(rb, ca, sa, zb), (i * u / n, vb), na)]
                if ra == 0: k.pop(0)
                elif rb == 0: k.pop(3)
                self.poly(mat, *[list(x) for x in zip(*k)])
    def card(self, mat, c, right, up, normal):
        """A picture of leaves that stands free, lit as part of a round crown."""
        q = [add(add(c, right, a), up, b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; self.poly(mat, q, [(0, 0), (1, 0), (1, 1), (0, 1)], [unit(add(normal(p), (0, 0, .25))) for p in q])
    def put(self, other, at, turn=0, scale=1):
        """Copies another bag into this one."""
        c, s = math.cos(turn) , math.sin(turn); r = lambda p, k: (k * (p[0] * c - p[1] * s), k * (p[0] * s + p[1] * c), k * p[2])
        for m, L in other.by.items(): self.by.setdefault(m, []).extend(([add(r(p, scale), at) for p in P], uv, [r(n, 1) for n in N]) for P, uv, N in L)
        self.tris += other.tris
    def save(self, path):
        vs, out, n = {}, [], 1; lines = ['mtllib all.mtl']; V, VT, VN = [], [], []
        idx = lambda store, key, seen: seen.setdefault(key, len(seen) + 1)
        a, b, c = {}, {}, {}
        for m, L in self.by.items():
            out += ['o ' + m, 'usemtl ' + T + m]
            for P, uv, N in L: out.append('f ' + ' '.join('%d/%d/%d' % (idx(V, '%.3f %.3f %.3f' % (p[0], p[2], -p[1]), a), idx(VT, '%.4f %.4f' % t, b), idx(VN, '%.3f %.3f %.3f' % (k[0], k[2], -k[1]), c)) for p, t, k in zip(P, uv, N)))
        open(path, 'w').write('\n'.join(lines + ['v ' + k for k in a] + ['vt ' + k for k in b] + ['vn ' + k for k in c] + out) + '\n')
