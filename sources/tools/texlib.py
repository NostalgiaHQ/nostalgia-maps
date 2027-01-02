"""Draws tileable textures with numpy and PIL and writes them as a WAD3 file for GoldSrc."""
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
FONT_NARROW = '/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
FONT_SERIF = '/System/Library/Fonts/Supplemental/Georgia Bold.ttf'
FONT_SCRIPT = '/System/Library/Fonts/Supplemental/Brush Script.ttf'


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.asarray(c, float)


def hexc(c):
    return tuple(int(round(max(0, min(1, v)) * 255)) for v in rgb(c))


def noise(h, w, beta=1.5, seed=0, lo=0, aniso=(1, 1)):
    """Tileable noise, mean 0 and deviation 1. A larger beta is softer."""
    r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[0]
    fx = np.fft.rfftfreq(w)[None, :] * w * aniso[1]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1
    amp = f ** -beta
    amp[f < lo] = 0
    amp[0, 0] = 0
    n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * amp, s=(h, w))
    return (n - n.mean()) / (n.std() + 1e-9)


def flat(h, w, c):
    return np.ones((h, w, 3)) * rgb(c)


def tint(img, n, k):
    return img * (1 + k * n[..., None])


def mix(a, b, m):
    m = np.clip(m, 0, 1)
    if m.ndim == 2:
        m = m[..., None]
    return a * (1 - m) + b * m


def plaster(h, w, c, seed=1, dirt=.05, grain=.03):
    img = flat(h, w, c)
    img = tint(img, noise(h, w, 1.6, seed), dirt)
    img = tint(img, noise(h, w, .3, seed + 1), grain)
    streak = noise(h, w, 1.2, seed + 2, aniso=(.12, 1))
    return tint(img, np.minimum(streak, 0), dirt * .6)


def bricks(h, w, bh, bw, c, mortar, seed=3, gap=1, shift=.5, vary=.12, hue=None, bevel=.18, rough=.06, blocks=None):
    """Courses of bricks, blocks or pavers. All sizes must divide the texture."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    row = yy // bh
    off = ((row % 2) * int(bw * shift)) if shift else 0
    col = ((xx + off) % w) // bw
    ly, lx = yy % bh, (xx + off) % bw
    rows, cols = h // bh, w // bw
    tone = r.standard_normal((rows, cols))[row, col]
    img = flat(h, w, c) * (1 + vary * tone[..., None])
    if hue is not None:
        pick = (r.random((rows, cols))[row, col])[..., None]
        img = img * (1 - pick * .6) + rgb(hue) * (1 + vary * tone[..., None]) * pick * .6
    img = tint(img, noise(h, w, .8, seed + 5), rough)
    top, left = ly == gap, lx == gap
    bot, right = ly == bh - 1, lx == bw - 1
    img[top | left] *= 1 + bevel
    img[bot | right] *= 1 - bevel
    joint = (ly < gap) | (lx < gap)
    img[joint] = (rgb(mortar) * (1 + .08 * noise(h, w, .3, seed + 7)[..., None]))[joint]
    return img


def herring(h, w, s, c, mortar, seed=5, vary=.12, hue=None):
    """Red clinker in a herringbone, s the short side of a brick."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    gy, gx = yy // s, xx // s
    k = (gx - gy) % 4
    horiz = k < 2
    idx = np.where(horiz, (gx - k) * 131 + gy * 17, gx * 71 + (gy - (3 - k)) * 29 + 7777) % 4093
    tone = r.standard_normal(4093)[idx]
    img = flat(h, w, c) * (1 + vary * tone[..., None])
    if hue is not None:
        p = r.random(4093)[idx][..., None]
        img = img * (1 - .5 * p) + rgb(hue) * .5 * p
    img = tint(img, noise(h, w, .8, seed + 1), .05)
    ly, lx = yy % s, xx % s
    edge = np.where(horiz, (ly == 0) | ((lx == 0) & (k == 0)), (lx == 0) | ((ly == 0) & (k == 3)))
    img[edge] = rgb(mortar)
    return img


class Canvas:
    """Draws on a picture four times as large, so edges come out smooth."""

    def __init__(self, img, s=4):
        self.s, self.h, self.w = s, img.shape[0], img.shape[1]
        a = Image.fromarray((np.clip(img, 0, 1) * 255).astype('uint8'))
        self.im = a.resize((self.w * s, self.h * s), Image.BICUBIC)
        self.d = ImageDraw.Draw(self.im, 'RGBA')

    def _c(self, c, a=1):
        return hexc(c) + (int(255 * a),)

    def rect(self, x0, y0, x1, y1, c, a=1):
        s = self.s
        self.d.rectangle([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], fill=self._c(c, a))

    def poly(self, pts, c, a=1):
        self.d.polygon([(x * self.s, y * self.s) for x, y in pts], fill=self._c(c, a))

    def line(self, pts, c, w=1, a=1):
        self.d.line([(x * self.s, y * self.s) for x, y in pts], fill=self._c(c, a), width=max(1, int(w * self.s)))

    def oval(self, x0, y0, x1, y1, c, a=1):
        s = self.s
        self.d.ellipse([x0 * s, y0 * s, x1 * s, y1 * s], fill=self._c(c, a))

    def text(self, x, y, t, c, size, font=FONT_BOLD, anchor='mm', a=1):
        self.d.text((x * self.s, y * self.s), t, fill=self._c(c, a), font=ImageFont.truetype(font, int(size * self.s)), anchor=anchor)

    def fit(self, x, y, w, t, c, size, font=FONT_BOLD):
        f = ImageFont.truetype(font, int(size * self.s))
        have = self.d.textlength(t, font=f) / self.s
        self.text(x, y, t, c, size * min(1, w / have), font)

    def blur(self, r):
        self.im = self.im.filter(ImageFilter.GaussianBlur(r * self.s))
        self.d = ImageDraw.Draw(self.im, 'RGBA')

    def done(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.BOX)).astype(float) / 255


def glass(cv, x0, y0, x1, y1, seed=0, top='#8fa9bd', bot='#2c3a47', lit=None, curtain=None):
    """A pane that mirrors the sky above and darkens downwards."""
    n = max(2, int(y1 - y0))
    for i in range(n):
        t = i / n
        c = rgb(top) * (1 - t) ** 1.3 + rgb(bot) * (1 - (1 - t) ** 1.3)
        cv.rect(x0, y0 + (y1 - y0) * i / n, x1, y0 + (y1 - y0) * (i + 1) / n, c)
    r = np.random.default_rng(seed)
    if lit:
        cv.rect(x0, y0, x1, y1, lit, .62)
    if curtain:
        k = (x1 - x0) * r.uniform(.18, .34)
        cv.rect(x0, y0, x0 + k, y1, curtain, .55)
        cv.rect(x1 - k, y0, x1, y1, curtain, .55)
    w = x1 - x0
    for _ in range(2):
        a = x0 + r.uniform(0, .7) * w
        b = min(x1, a + w * r.uniform(.1, .25))
        k = min(w * .25, a - x0)
        cv.poly([(a, y0), (b, y0), (b - k, y1), (a - k, y1)], '#ffffff', .1)


def quant(img, mask=None):
    """To 256 colours with four mip levels. mask marks the pixels that are see-through."""
    h, w = img.shape[:2]
    img = np.clip(img, 0, 1)
    full = Image.fromarray((img * 255 + .5).astype('uint8'))
    n = 255 if mask is not None else 256
    pal_im = full.quantize(n, method=Image.MEDIANCUT, dither=Image.NONE)
    pal = np.zeros((256, 3), 'uint8')
    got = np.array(pal_im.getpalette()[:n * 3], 'uint8').reshape(-1, 3)
    pal[:len(got)] = got
    mips = []
    for m in range(4):
        k = 1 << m
        if m and mask is not None:
            keep = (~mask).astype(float)
            weight = keep.reshape(h // k, k, w // k, k).mean((1, 3))
            a = (img * keep[..., None]).reshape(h // k, k, w // k, k, 3).mean((1, 3)) / np.maximum(weight, 1e-6)[..., None]
            hole = weight < .42
        elif m:
            a = img.reshape(h // k, k, w // k, k, 3).mean((1, 3))
            hole = None
        else:
            a, hole = img, mask
        small = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8'))
        idx = np.array(small.quantize(palette=pal_im, dither=Image.FLOYDSTEINBERG if m == 0 and mask is None else Image.NONE))
        if hole is not None:
            idx = np.where(hole, 255, np.minimum(idx, 254))
        mips.append(idx.astype('uint8'))
    if mask is not None:
        pal[255] = (0, 0, 255)
    return mips, pal


def miptex(name, img, mask=None):
    h, w = img.shape[:2]
    assert len(name) <= 15 and h % 16 == 0 and w % 16 == 0, (name, w, h)
    mips, pal = quant(img, mask)
    off, data, pos = [], b'', 40
    for m in mips:
        off.append(pos + len(data))
        data += m.tobytes()
    return name.encode().ljust(16, b'\0') + struct.pack('<6I', w, h, *off) + data + struct.pack('<H', 256) + pal.tobytes() + b'\0\0'


def write_wad(path, textures):
    lumps = [(n, miptex(n, *t) if isinstance(t, tuple) else miptex(n, t)) for n, t in textures.items()]
    with open(path, 'wb') as f:
        f.write(b'WAD3' + struct.pack('<II', len(lumps), 0))
        table = b''
        for n, d in lumps:
            table += struct.pack('<IIIBBH', f.tell(), len(d), len(d), 0x43, 0, 0) + n.encode().ljust(16, b'\0')
            f.write(d)
        at = f.tell()
        f.write(table)
        f.seek(8)
        f.write(struct.pack('<I', at))


def sky(path_prefix, size, colour):
    """Six TGA pictures. colour takes unit directions (n, 3) with z up and gives colours."""
    t = (np.arange(size) + .5) / size * 2 - 1
    s, v = np.meshgrid(t, -t)
    one = np.ones_like(s)
    # Seen from inside: right, up and ahead of every face. rt looks to +x, bk to +y as in Quake.
    faces = {'rt': (one, -s, v), 'lf': (-one, s, v), 'bk': (s, one, v), 'ft': (-s, -one, v), 'up': (-v, -s, one), 'dn': (v, -s, -one)}
    for name, (x, y, z) in faces.items():
        d = np.stack([x, y, z], -1).reshape(-1, 3)
        d = d / np.linalg.norm(d, axis=1, keepdims=True)
        im = (np.clip(colour(d), 0, 1) * 255 + np.random.default_rng(1).random((len(d), 3))).clip(0, 255).astype('uint8').reshape(size, size, 3)
        head = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, size, size, 24, 0)
        with open(f'{path_prefix}{name}.tga', 'wb') as f:
            f.write(head + im[::-1, :, ::-1].tobytes())
