"""Builds GoldSrc .map files (Valve 220) from code: brushes, buildings, arches, trees, cars and the entities of a bomb map."""
import math
import struct
import numpy as np
from scipy.spatial import ConvexHull

Z = np.array([0., 0, 1])


def wad_sizes(path):
    b = open(path, 'rb').read(); n, at = struct.unpack_from('<II', b, 4); out = {}
    for i in range(n):
        pos, name = struct.unpack_from('<I', b, at + 32 * i)[0], b[at + 32 * i + 16:at + 32 * i + 32].split(b'\0')[0].decode()
        out[name] = struct.unpack_from('<II', b, pos + 16)
    return out


class Tx:
    """How a texture lies on a face. s: units a pixel. fit: whole repeats across and down, or None to choose them near the scale s.
    By default the picture is laid on the grid of the world, so neighbours go on without a seam."""

    def __init__(self, name, s=1., fit=None, wall=False, across=None, dx=0, dy=0, turn=False):
        self.name, self.s, self.fit, self.wall, self.across, self.dx, self.dy, self.turn = name, s, fit, wall, across, dx, dy, turn


def F(name, s=2 / 3):  # a storey of a facade: whole bays, standing on the lower edge
    return Tx(name, s, wall=True)


def one(name):  # one picture over the whole face
    return Tx(name, fit=(1, 1))


class Map:
    def __init__(self, sizes):
        self.sizes, self.world, self.ents, self.group = sizes, [], [], None
        self.count, self.coarse = 0, False

    # ---- brushes
    def hull(self, pts, tex):
        """A convex solid around the points. tex: a texture, or a dict with top, bot, n, s, e, w, side and * for the rest."""
        pts = np.unique(np.round(np.asarray(pts, float), 6), axis=0); h = ConvexHull(pts); planes = []
        for eq in h.equations:
            if not any(np.dot(eq[:3], q[:3]) > .9998 and abs(eq[3] - q[3]) < .5 for q in planes): planes.append(eq)
        lines = ['{']
        for eq in planes:
            n = eq[:3]; on = pts[np.abs(pts @ n + eq[3]) < .05]; c = on.mean(0); a = on[np.argmax(((on - c) ** 2).sum(1))]
            b = max(on, key=lambda p: np.linalg.norm(np.cross(p - a, c - a))); best = max(on, key=lambda p: np.linalg.norm(np.cross(b - a, p - a))); tri = [a, b, best]
            if np.dot(np.cross(tri[0] - tri[1], tri[2] - tri[1]), n) < 0: tri = tri[::-1]
            lines.append(self._face(tri, n, on, self._pick(tex, n)))
        lines.append('}'); text = '\n'.join(lines); self.count += 1
        (self.world if self.group is None else self.group).append(text)

    @staticmethod
    def _pick(tex, n):
        if not isinstance(tex, dict): return tex
        if n[2] > .6: k = ('top',)
        elif n[2] < -.6: k = ('bot',)
        else: k = (('e' if n[0] > 0 else 'w') if abs(n[0]) > abs(n[1]) else ('n' if n[1] > 0 else 's'), 'side')
        for q in k + ('*',):
            if q in tex: return tex[q]
        return 'null'

    def _face(self, tri, n, on, t):
        if isinstance(t, str): t = Tx(t)
        w, h = self.sizes[t.name]
        if abs(n[2]) > .99: u, v = np.array([1., 0, 0]), np.array([0., -1, 0])
        else:
            u = np.cross(-n, Z); u /= np.linalg.norm(u); v = np.cross(-n, u); v /= np.linalg.norm(v)
            if v[2] > 0: v = -v
        if t.turn: u, v = v, -u
        pu, pv = on @ u, on @ v; lu, lv = pu.max() - pu.min(), pv.max() - pv.min(); sx = sy = t.s
        if t.fit: sx, sy = lu / (t.fit[0] * w), lv / (t.fit[1] * h); ou, ov = -pu.min() / sx, -pv.min() / sy
        elif t.wall:
            k = t.across or max(1, round(lu / (w * t.s))); sx = lu / (k * w); ou = -pu.min() / sx; ov = h - pv.max() / sy
        else: ou, ov = t.dx, t.dy
        p = ' '.join('( %s )' % ' '.join('%.6f' % c for c in q) for q in tri)
        return f'{p} {t.name} [ {u[0]:.6f} {u[1]:.6f} {u[2]:.6f} {ou % w:.4f} ] [ {v[0]:.6f} {v[1]:.6f} {v[2]:.6f} {ov % h:.4f} ] 0 {sx:.6f} {sy:.6f}'

    def box(self, x0, y0, z0, x1, y1, z1, tex):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        assert x1 - x0 > .4 and y1 - y0 > .4 and z1 - z0 > .4, (x0, y0, z0, x1, y1, z1)
        self.hull([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], tex)

    def prism(self, poly, z0, z1, tex):
        self.hull([(x, y, z) for x, y in poly for z in (z0, z1)], tex)

    def tube(self, x, y, z0, z1, r, n, tex, r1=None, turn=0):
        r1 = r if r1 is None else r1; a = [(i + .5) / n * 2 * math.pi + turn for i in range(n)]
        pts = [(x + math.cos(t) * r, y + math.sin(t) * r, z0) for t in a]
        pts += [(x, y, z1)] if r1 == 0 else [(x + math.cos(t) * r1, y + math.sin(t) * r1, z1) for t in a]
        self.hull(pts, tex)

    # ---- entities
    class _Ent:
        def __init__(self, m, kv): self.m, self.kv = m, kv
        def __enter__(self): self.old, self.m.group = self.m.group, []; return self
        def __exit__(self, *a): b, self.m.group = self.m.group, self.old; b and self.m.ents.append((self.kv, b))

    def ent(self, cls, **kv): return Map._Ent(self, dict(classname=cls, **{k: str(v) for k, v in kv.items()}))

    def thing(self): return self.ent('func_wall', zhlt_lightflags=0, zhlt_noclip=1)

    def deco(self): return self.ent('func_detail', zhlt_detaillevel=1, zhlt_chopdown=0, zhlt_noclip=1)

    def post(self, x, y, z0, z1, r):
        old, self.group = self.group, None; self.box(x - r, y - r, z0, x + r, y + r, z1, 'clip'); self.group = old

    def detail(self, level=1): return self.ent('func_detail', zhlt_detaillevel=level, zhlt_chopdown=0)

    def point(self, cls, x, y, z, **kv): self.ents.append((dict(classname=cls, origin=f'{x:g} {y:g} {z:g}', **{k: str(v) for k, v in kv.items()}), []))

    def save(self, path, title, skyname, wad):
        w = dict(classname='worldspawn', mapversion='220', wad=wad, message=title, skyname=skyname, MaxRange='8192', light='0', sounds='0')
        with open(path, 'w') as f:
            for kv, brushes in [(w, self.world)] + self.ents:
                f.write('{\n' + ''.join(f'"{k}" "{v}"\n' for k, v in kv.items()) + ''.join(b + '\n' for b in brushes) + '}\n')

    # ---- the ground: areas painted over each other on one plan, later ones win
    def ground(self, paint, z_bottom=-64):
        """paint: (x0, y0, x1, y1, z, texture[, side texture]); z None cuts a hole."""
        xs = sorted({v for p in paint for v in (p[0], p[2])}); ys = sorted({v for p in paint for v in (p[1], p[3])}); g = np.full((len(ys) - 1, len(xs) - 1), -1)
        for i, p in enumerate(paint): g[ys.index(p[1]):ys.index(p[3]), xs.index(p[0]):xs.index(p[2])] = i
        done = np.zeros_like(g, bool)
        for j in range(len(ys) - 1):
            for i in range(len(xs) - 1):
                k = g[j, i]
                if done[j, i] or k < 0: continue
                a = i
                while a + 1 < len(xs) - 1 and g[j, a + 1] == k and not done[j, a + 1]: a += 1
                b = j
                while b + 1 < len(ys) - 1 and (g[b + 1, i:a + 1] == k).all() and not done[b + 1, i:a + 1].any(): b += 1
                done[j:b + 1, i:a + 1] = True; p = paint[k]
                if p[4] is not None: self.box(xs[i], ys[j], z_bottom, xs[a + 1], ys[b + 1], p[4], {'top': p[5], 'side': p[6] if len(p) > 6 else 'cb_kerb', '*': 'null'})

    # ---- architecture
    def building(self, x0, y0, x1, y1, floors=3, wall='fc_cream', base='gf_cream', z=0, roof='hip', rooftex='rf_red', trim='tr_trimw', base_h=144, floor_h=128, sides='nsew', shops=None, plain=None, balconies='', rise=None, over=14, attic=True):
        """A town house. sides: which walls have windows, the others get plain. shops: {side: [textures]} for the ground floor."""
        plain = plain or 'pl_' + wall.split('_')[1].replace('lit', '').rstrip('2'); plain = plain if plain in self.sizes else 'pl_cream'; top = z + base_h + floors * floor_h
        lit = wall + 'lit' if wall + 'lit' in self.sizes else wall
        name, plain = plain, Tx(plain, 3); g = {s: F(base, .75) if s in sides else plain for s in 'nsew'}; split = []
        for s, names in (shops or {}).items():
            if len(names) == 1: g[s] = F(names[0], .75)
            else: split.append((s, names))
        if not split: self.box(x0, y0, z, x1, y1, z + base_h, {**g, '*': 'null'})
        else:  # slices, so that every shop has its own front
            s, names = split[0]; n = len(names); ends = dict(split)
            for i in range(n):
                if s in 'ns':
                    a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; t = {q: F(ends[q][i % len(ends[q])], .75) if q in ends else g[q] for q in 'ns'}
                    self.box(a, y0, z, b, y1, z + base_h, {**t, 'w': g['w'], 'e': g['e'], '*': 'null'})
                else:
                    a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; t = {q: F(ends[q][i % len(ends[q])], .75) if q in ends else g[q] for q in 'ew'}
                    self.box(x0, a, z, x1, b, z + base_h, {**t, 'n': g['n'], 's': g['s'], '*': 'null'})
        for f in range(floors):
            w = lit if (f * 7 + int(x0) // 64) % 3 == 1 else wall; fs = F(w)
            if self.coarse and f and 'fl' + w[2:] in self.sizes: fs = F('fl' + w[2:], 8 / 9)
            self.box(x0, y0, z + base_h + f * floor_h, x1, y1, z + base_h + (f + 1) * floor_h, {**{s: fs if s in sides else plain for s in 'nsew'}, '*': 'null'})
        with self.deco():
            self.ring(x0, y0, x1, y1, z + base_h - 4, z + base_h + 8, 5, trim)
            self.ring(x0, y0, x1, y1, top - 20, top, 9, trim)
        for s in balconies: self.balconies(x0, y0, x1, y1, s, z + base_h, floors, floor_h)
        self.roof(x0, y0, x1, y1, top, roof, rooftex, trim, rise, over, name)
        return top

    def ring(self, x0, y0, x1, y1, z0, z1, d, tex):  # a moulding around a house
        t = {'*': Tx(tex, .5, wall=True) if z1 - z0 > 14 else Tx(tex, max(.3, (z1 - z0) / 32), wall=True)}
        self.box(x0 - d, y0 - d, z0, x1 + d, y0, z1, t); self.box(x0 - d, y1, z0, x1 + d, y1 + d, z1, t); self.box(x0 - d, y0, z0, x0, y1, z1, t); self.box(x1, y0, z0, x1 + d, y1, z1, t)

    def roof(self, x0, y0, x1, y1, z, kind, tex, trim='tr_trimw', rise=None, over=14, gable='pl_cream'):
        if kind == 'none': return
        if kind == 'flat':
            self.box(x0, y0, z, x1, y1, z + 4, {'top': Tx('rf_tar', 3), '*': 'null'})
            with self.deco():
                for b in ((x0 - 4, y0 - 4, x1 + 4, y0 + 10), (x0 - 4, y1 - 10, x1 + 4, y1 + 4), (x0 - 4, y0 + 10, x0 + 10, y1 - 10), (x1 - 10, y0 + 10, x1 + 4, y1 - 10)): self.box(b[0], b[1], z, b[2], b[3], z + 22, {'top': Tx('rf_metal', 2), '*': Tx(gable, 2)})
            return
        a, b, c, d = x0 - over, y0 - over, x1 + over, y1 + over; w, l = c - a, d - b; r = rise or min(w, l) * .33; m = min(w, l) / 2; t = {'top': Tx(tex, 1.5), 'side': Tx(tex, 1.5), 'bot': Tx(trim, 2)}
        self.box(a, b, z, c, d, z + 6, {'*': Tx(trim, .4)})
        if kind == 'hip': ridge = [(a + m, (b + d) / 2), (c - m, (b + d) / 2)] if w > l else [((a + c) / 2, b + m), ((a + c) / 2, d - m)]
        else:
            ridge = [(a, (b + d) / 2), (c, (b + d) / 2)] if kind == 'gablex' else [((a + c) / 2, b), ((a + c) / 2, d)]; t = {**t, **({'e': gable, 'w': gable} if kind == 'gablex' else {'n': gable, 's': gable})}
        pts = [(x, y, z + 6) for x in (a, c) for y in (b, d)] + [(x, y, z + 6 + r) for x, y in ridge]; self.hull(pts, t)
        with self.deco():
            cx, cy = (ridge[0][0] * .7 + ridge[1][0] * .3), (ridge[0][1] * .7 + ridge[1][1] * .3)
            self.box(cx + 24, cy - 14, z + r * .55, cx + 52, cy + 14, z + r + 40, 'bk_red'); self.box(cx + 21, cy - 17, z + r + 40, cx + 55, cy + 17, z + r + 46, 'tr_trimg')

    def balconies(self, x0, y0, x1, y1, side, z, floors, floor_h):
        L = (x1 - x0) if side in 'ns' else (y1 - y0); bays = max(1, round(L / (256 * 2 / 3))) * 2; bay = L / bays; at = []
        P = {'s': lambda u, v: (x0 + u, y0 - v), 'n': lambda u, v: (x0 + u, y1 + v), 'w': lambda u, v: (x0 - v, y0 + u), 'e': lambda u, v: (x1 + v, y0 + u)}[side]
        for f in range(floors):
            for i in range(bays):
                if (i * 3 + f * 2) % 4 == 0: at.append(((i + .5) * bay, z + f * floor_h + 22))
        with self.ent('func_illusionary', zhlt_lightflags=0):
            for c, zz in at: a, b = P(c - 34, 0), P(c + 34, 30); self.box(a[0], a[1], zz - 6, b[0], b[1], zz, Tx('tr_trimw', 1))
        with self.ent('func_illusionary', rendermode=4, renderamt=255):
            for c, zz in at:
                for p, q in (((c - 34, 29), (c + 34, 29)), ((c - 33, 0), (c - 33, 29)), ((c + 33, 0), (c + 33, 29))): self._rail(P(*p), P(*q), zz, zz + 34)

    def _rail(self, p, q, z0, z1, tex='{rl_bars'):
        p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0], 0]); k = max(1, round(np.linalg.norm(q - p) / 34))
        self._sheet([(a[0] + e * n[0], a[1] + e * n[1], h) for a in (p, q) for e in (-.5, .5) for h in (z0, z1)], n, Tx(tex, fit=(k, 1)))

    def wall(self, axis, at, a, b, z0, z1, thick, tex, holes=()):
        """A wall along x ('x', at = y) or y, with holes (from, to, bottom, top)."""
        t0, t1 = at - thick / 2, at + thick / 2
        def piece(u0, u1, v0, v1):
            if u1 - u0 > .5 and v1 - v0 > .5: self.box(*((u0, t0, v0, u1, t1, v1) if axis == 'x' else (t0, u0, v0, t1, u1, v1)), tex)
        u = a
        for h0, h1, hz0, hz1 in sorted(holes): piece(u, h0, z0, z1); piece(h0, h1, z0, hz0); piece(h0, h1, hz1, z1); u = h1
        piece(u, b, z0, z1)

    def arch(self, axis, at, c, width, spring, top, thick, tex, soffit=None, n=10, rise=None):
        """The round head of an opening: fills the corners between the curve and the flat top."""
        r = width / 2; rise = rise or r; t0, t1 = at - thick / 2, at + thick / 2; pts = [(c - r * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]; tx = tex if isinstance(tex, dict) else {'*': tex}; tx = {**tx, 'bot': soffit or tx.get('*')}
        for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
            q = [(u0, v0), (u1, v1), (u1, top), (u0, top)]; self.hull([(u, t, v) if axis == 'x' else (t, u, v) for u, v in q for t in (t0, t1)], tx)

    def stairs(self, x0, y0, x1, y1, z0, z1, to, n=None, tex='cb_step', side='st_plinth'):
        """Steps that climb towards n, s, e or w. A clip ramp lies over them, so nobody stutters."""
        n = n or max(1, round(abs(z1 - z0) / 12)); d = (x1 - x0) / n if to in 'ew' else (y1 - y0) / n; t = {'top': Tx('pv_slab', .5), 'side': Tx(tex, .5), **{k: side for k in ('ns' if to in 'ew' else 'ew')}, '*': 'null'}
        for i in range(n):
            h = z0 + (z1 - z0) * (i + 1) / n; k = i if to in 'en' else n - 1 - i
            self.box(*((x0 + k * d, y0, z0 - 8, x0 + (k + 1) * d, y1, h) if to in 'ew' else (x0, y0 + k * d, z0 - 8, x1, y0 + (k + 1) * d, h)), t)
        h = (z1 - z0) / n; lo, hi = {'e': (x0 - d, x1 - d), 'w': (x1 + d, x0 + d), 'n': (y0 - d, y1 - d), 's': (y1 + d, y0 + d)}[to]
        pts = [(lo, z0), (hi, z1), (hi, z0)]; self.hull([(u, v, w) for u, w in pts for v in (y0, y1)] if to in 'ew' else [(v, u, w) for u, w in pts for v in (x0, x1)], 'clip')

    def ramp(self, x0, y0, x1, y1, z0, z1, to, tex, side='st_plinth'):
        lo, hi = {'e': (x0, x1), 'w': (x1, x0), 'n': (y0, y1), 's': (y1, y0)}[to]; p = [(lo, z0), (hi, z1), (hi, z0)]
        self.hull([(u, v, w) for u, w in p for v in (y0, y1)] if to in 'ew' else [(v, u, w) for u, w in p for v in (x0, x1)], {'top': tex, 'side': side, '*': 'null'})

    # ---- things
    def crate(self, x, y, z, s=64, tex='bx_crate', turn=0):
        with self.detail():
            a = math.radians(turn); c, d = math.cos(a) * s / 2, math.sin(a) * s / 2
            self.hull([(x + p * c - q * d, y + p * d + q * c, h) for p in (-1, 1) for q in (-1, 1) for h in (z, z + s)], {'*': one(tex)})

    def barrel(self, x, y, z=0, tex='br_green', h=52, r=17):
        self.post(x, y, z, z + h, r * .9)
        with self.deco(): self.tube(x, y, z, z + h, r, 12, {'side': Tx(tex, .42, wall=True, across=1), 'top': Tx('mt_dark', .5), '*': 'null'})

    def planter(self, x, y, z=0, r=26, bush=True):
        self.post(x, y, z, z + 26, r * .85)
        with self.deco(): self.tube(x, y, z, z + 26, r * .8, 10, {'side': 'mt_dark', 'top': 'gr_dirt', '*': 'null'}, r1=r)
        if bush: self.leaves(x, y, z + 20, 62, 46, '{tr_green', stem=.28)

    def leaves(self, x, y, z, w, h, tex, n=2, stem=0, turn=.4, shadow=False):
        """Crossed pictures of a crown. stem: the part of the picture below the leaves, sunk into the ground."""
        kv = dict(rendermode=4, renderamt=255, zhlt_detaillevel=0); kv.update(zhlt_lightflags=2) if shadow else None
        with self.ent('func_illusionary', skin=-1, **kv):
            for i in range(n):
                a = turn + math.pi * i / n; c, d = math.cos(a), math.sin(a); zz = z - h * stem
                f = one(tex); nx, ny = -d * .5, c * .5; p = [(x + c * s * w / 2, y + d * s * w / 2) for s in (-1, 1)]
                pts = [(px + k * nx, py + k * ny, q) for px, py in p for k in (-1, 1) for q in (zz, zz + h)]; self._sheet(pts, np.array([-d, c, 0]), f)

    def _sheet(self, pts, n, t):
        """A thin sheet that shows its picture on both wide sides only."""
        old, self._pick = self._pick, lambda tex, m: t if abs(np.dot(m, n)) > .95 else 'null'
        try: self.hull(pts, t)
        finally: self._pick = old

    def sheet(self, p, q, z0, z1, tex, solid=False, across=None, s=1., **kv):
        """A see-through sheet (railing, fence, ivy, lights) from p to q."""
        p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0], 0]); t = Tx(tex, s, wall=True, across=across) if across != 0 else one(tex)
        with self.ent('func_wall' if solid else 'func_illusionary', rendermode=4, renderamt=255, **kv): self._sheet([(a[0] + k * n[0], a[1] + k * n[1], h) for a in (p, q) for k in (-.5, .5) for h in (z0, z1)], n, t)

    def tree(self, x, y, z=0, h=250, tex='{tr_green', cage=True, trunk=5, shadow=True):
        self.post(x, y, z, z + 120, trunk)
        with self.deco(): self.tube(x, y, z, z + h * .5, trunk, 6, 'wd_dark', r1=trunk * .6)
        self.leaves(x, y, z + h * .28, h * .78, h * .78, tex, n=3, shadow=shadow)
        if cage:
            with self.ent('func_illusionary'):
                for i in range(4): a = i * math.pi / 2 + .78; self.box(x + 12 * math.cos(a) - 1, y + 12 * math.sin(a) - 1, z, x + 12 * math.cos(a) + 1, y + 12 * math.sin(a) + 1, z + 60, 'mt_black')
                for k in (4, 30, 58): self.ring(x - 9, y - 9, x + 9, y + 9, z + k, z + k + 2, 1.5, 'mt_black')

    def fir(self, x, y, z=0, h=420):
        self.post(x, y, z, z + 120, 8)
        with self.deco(): self.tube(x, y, z, z + h * .4, 9, 7, 'wd_dark', r1=5)
        self.leaves(x, y, z, h * .5, h, '{tr_fir', n=3, shadow=True)

    def lamp(self, x, y, z=0, to='e', h=230, lit=False, light=None):
        dx, dy = {'e': (1, 0), 'w': (-1, 0), 'n': (0, 1), 's': (0, -1)}[to]; self.post(x, y, z, z + 130, 4)
        with self.thing():
            self.tube(x, y, z, z + 14, 7, 8, 'mt_black'); self.tube(x, y, z + 14, z + h, 3.4, 6, 'mt_black', r1=2.2); cx, cy = x + dx * 34, y + dy * 34
            self.box(min(x - 1.5, x + dx * 62), min(y - 1.5, y + dy * 62), z + h - 3, max(x + 1.5, x + dx * 62), max(y + 1.5, y + dy * 62), z + h, 'mt_black')
            self.box(x + dx * 50 - 14 * abs(dx) - 5 * abs(dy), y + dy * 50 - 14 * abs(dy) - 5 * abs(dx), z + h - 8, x + dx * 50 + 14 * abs(dx) + 5 * abs(dy), y + dy * 50 + 14 * abs(dy) + 5 * abs(dx), z + h - 3, {'bot': Tx('lt_warm' if lit else 'mt_grey', .5), '*': 'mt_black'})
        if light: self.point('light', x + dx * 50, y + dy * 50, z + h - 20, _light=light)

    def bench(self, x, y, z=0, along='x', l=84):
        b = lambda u0, v0, z0, u1, v1, z1, t: self.box(*((x + u0, y + v0, z + z0, x + u1, y + v1, z + z1) if along == 'x' else (x + v0, y + u0, z + z0, x + v1, y + u1, z + z1)), t)
        b(-l / 2, -12, 0, l / 2, 12, 19, 'clip')
        with self.thing():
            for s in (-l / 2 + 8, l / 2 - 12): b(s, -12, 0, s + 5, 12, 16, 'mt_black')
            for v in (-13, -4, 5): b(-l / 2, v, 16, l / 2, v + 7.5, 19, Tx('wd_plank', .5))

    def car(self, x, y, z=0, heading=0, colour='red', van=False):
        """A plain car of 176 x 72 units, 54 high, or a van, 88 high."""
        a = math.radians(heading); c, s = math.cos(a), math.sin(a); R = lambda p: [(x + u * c - v * s, y + u * s + v * c, z + w) for u, v, w in p]; body = 'cr_' + colour
        k = lambda u0, v0, z0, u1, v1, z1, i=0: [(u, v * (1 - (i if w == z1 else 0)), w) for u in (u0, u1) for v in (v0, v1) for w in (z0, z1)]
        faces = {'e': 1, 'n': 1}
        def solid(pts, sides, ends=None):  # sides: along the car, ends: front and back
            ax = np.array([c, s, 0]); old = self._pick; self._pick = lambda tex, n: 'null' if n[2] < -.7 else (sides[1] if n[2] > .75 else (ends or sides)[0] if abs(np.dot(n, ax)) > .6 else sides[0])
            try: self.hull(R(pts), body)
            finally: self._pick = old
        top = 92 if van else 54; u0, u1, v = (-96, 92, 38) if van else (-88, 88, 35); self.hull(R([(u, w, q) for u in (u0, u1) for w in (-v, v) for q in (0, top if van else 34)]), 'clip')
        if not van: self.hull(R([(u, w, 34) for u in (-66, 42) for w in (-33, 33)] + [(u, w, 54) for u in (-46, 14) for w in (-27, 27)]), 'clip')
        with self.thing():
            if van:
                solid(k(-96, -38, 14, 62, 38, 92), (body, body)); solid([(62, v, w) for v in (-38, 38) for w in (14, 92)] + [(96, v, w) for v in (-38, 38) for w in (14, 46)] + [(74, v, 92) for v in (-36, 36)], (body, body), (one('cr_glass'), body)); solid(k(95, -34, 16, 99, 34, 42), (one('cr_front'), body))
                solid(k(-60, -38.6, 52, 40, 38.6, 80), (one('cr_glass'), body))
            else:
                solid([(u, v, w) for u, w in ((-88, 14), (88, 14), (88, 30), (82, 34), (-82, 36), (-88, 32)) for v in (-35, 35)], (body, body), (one('cr_front'), body)); solid([(u, v, 34) for u in (-66, 42) for v in (-33, 33)] + [(u, v, 54) for u in (-46, 14) for v in (-27, 27)], (one('cr_glass'), body))
            for u in (-56, 56):
                for v in (-34, 34): self.hull(R([(u + 14 * math.cos(t), v + q, 14 + 14 * math.sin(t)) for t in [i * math.pi / 5 for i in range(10)] for q in (-3.5, 3.5)]), {'*': one('cr_wheel')})

    def umbrella(self, x, y, z=0, tex='aw_orng', r=62):
        self.post(x, y, z, z + 30, 15)
        with self.deco():
            self.tube(x, y, z, z + 104, 2, 6, 'wd_dark'); self.tube(x, y, z + 98, z + 126, r, 8, {'side': Tx(tex, .8), 'top': Tx(tex, .8), 'bot': Tx(tex, .8)}, r1=5)
            self.tube(x, y, z + 26, z + 30, 22, 10, 'wd_plank')
        for a in (0, 2.1, 4.2):
            with self.deco(): cx, cy = x + 40 * math.cos(a), y + 40 * math.sin(a); self.box(cx - 8, cy - 8, z, cx + 8, cy + 8, z + 18, 'wd_dark')

    def awning(self, x0, y0, x1, y1, z, side, tex='aw_red', depth=46, drop=26):
        t = {'*': Tx(tex, .5)}
        with self.deco():
            if side in 'ns': y, d = (y1, depth) if side == 'n' else (y0, -depth); self.hull([(x, a, b) for x in (x0, x1) for a, b in ((y, z), (y, z - 2), (y + d, z - drop), (y + d, z - drop - 7))], t)
            else: xx, d = (x1, depth) if side == 'e' else (x0, -depth); self.hull([(a, y, b) for y in (y0, y1) for a, b in ((xx, z), (xx, z - 2), (xx + d, z - drop), (xx + d, z - drop - 7))], t)

    def sign(self, x, y, z, side, tex, w, h, d=3):
        """A plate on a wall that faces the side."""
        dx, dy = {'n': (0, 1), 's': (0, -1), 'e': (1, 0), 'w': (-1, 0)}[side]; q = {side: one(tex), '*': 'mt_dark'}
        with self.deco(): self.box(*((x - w / 2, min(y, y + dy * d), z, x + w / 2, max(y, y + dy * d), z + h) if dy else (min(x, x + dx * d), y - w / 2, z, max(x, x + dx * d), y + w / 2, z + h)), q)

    # ---- the rules
    def zone(self, cls, x0, y0, z0, x1, y1, z1, **kv):
        with self.ent(cls, **kv): self.box(x0, y0, z0, x1, y1, z1, 'aaatrigger')

    def spawns(self, team, x0, y0, x1, y1, cols, rows, z, angle):
        cls = 'info_player_start' if team == 'CT' else 'info_player_deathmatch'
        for j in range(rows):
            for i in range(cols): self.point(cls, x0 + (x1 - x0) * (i + .5) / cols, y0 + (y1 - y0) * (j + .5) / rows, z + 37, angles=f'0 {angle} 0')

    def shell(self, x0, y0, x1, y1, z0, z1, t=32):
        """The sky box around everything: nothing can leak."""
        for b in ((x0 - t, y0 - t, z1, x1 + t, y1 + t, z1 + t), (x0 - t, y0 - t, z0, x0, y1 + t, z1), (x1, y0 - t, z0, x1 + t, y1 + t, z1), (x0, y0 - t, z0, x1, y0, z1), (x0, y1, z0, x1, y1 + t, z1)): self.box(*b, 'sky')
        self.box(x0 - t, y0 - t, z0 - t, x1 + t, y1 + t, z0, Tx('rd_asphalt', 4))

    def block(self, x0, y0, x1, y1, z0, z1):
        """Keeps players out of somewhere they can see."""
        self.box(x0, y0, z0, x1, y1, z1, 'clip')

