# Paints every texture of the map. All of it is our own drawing; photographs were only looked at for colours and shapes.
#   paint.all(folder)
import math, os, random, site, sys
sys.path.append(site.getusersitepackages())
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
def noise(n, spread=40, blur=0, seed_size=None):
    """Grey noise round 128 that repeats at its edges."""
    s = seed_size or n; im = Image.effect_noise((s, s), spread)
    if s != n:
        big = Image.new('L', (s * 3, s * 3)); [big.paste(im, (i * s, j * s)) for i in range(3) for j in range(3)]
        k = n // s; im = big.resize((n * 3, n * 3), Image.BICUBIC).crop((n, n, 2 * n, 2 * n))
    if blur:
        big = Image.new('L', (n * 3, n * 3)); [big.paste(im, (i * n, j * n)) for i in range(3) for j in range(3)]
        im = big.filter(ImageFilter.GaussianBlur(blur)).crop((n, n, 2 * n, 2 * n))
    return im
def grain(im, *layers):
    """Adds grey noise to a picture: (spread, blur, seed size)."""
    for spread, blur, size in layers:
        k = noise(max(im.size), spread, blur, size).crop((0, 0, *im.size)); k = Image.merge('RGB', (k, k, k)); im = ImageChops.add(im, k, 1, -128)
    return im
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
R = random.Random(7)
def blocks(size, w, h, col, joint, spread=.1, bond=True, edge=1, tints=()):
    """Rows of paving or bricks; repeats when size divides by w and two rows."""
    im = Image.new('RGB', (size, size), joint); d = ImageDraw.Draw(im)
    for j, y in enumerate(range(0, size, h)):
        off = (w // 2) * (j % 2) if bond else 0
        for i in range(0, size // w):
            x = i * w + off; c = shade(R.choice(tints) if tints and R.random() < .3 else col, 1 + R.uniform(-spread, spread))
            for xx in (x, x - size): d.rectangle([xx + edge, y + edge, xx + w - 1 - edge, y + h - 1 - edge], fill=c); d.line([(xx + edge, y + edge), (xx + w - 1 - edge, y + edge)], fill=shade(c, 1.12)); d.line([(xx + edge, y + h - 1 - edge), (xx + w - 1 - edge, y + h - 1 - edge)], fill=shade(c, .85))
    return im
def grass():
    im = Image.new('RGB', (512, 512), (86, 98, 50)); d = ImageDraw.Draw(im)
    for i in range(15000):
        x, y = R.randrange(512), R.randrange(512); l = R.uniform(4, 12); a = R.uniform(-.7, .7); c = R.choice([(70, 86, 38), (94, 108, 54), (122, 122, 70), (62, 76, 34), (142, 132, 84), (104, 90, 58)])
        for ox in (0, 512, -512):
            for oy in (0, 512): d.line([(x + ox, y + oy), (x + ox + l * math.sin(a), y + oy - l * math.cos(a))], fill=shade(c, R.uniform(.85, 1.1)))
    return grain(im, (60, 30, 32), (14, 0, None))
def asphalt():
    im = grain(Image.new('RGB', (512, 512), (92, 93, 97)), (40, 0, None), (36, 24, 32)); d = ImageDraw.Draw(im)
    for i in range(7):
        x, y, a = R.randrange(60, 450), R.randrange(60, 450), R.uniform(0, 6.3)
        for k in range(26):
            a += R.uniform(-.5, .5); q = (x + 7 * math.cos(a), y + 7 * math.sin(a)); d.line([(x, y), q], fill=(66, 67, 71)); x, y = q
            if not (8 < x < 504 and 8 < y < 504): break
    return im.filter(ImageFilter.GaussianBlur(.6))
def glass(d, im, x0, y0, x1, y1, lit=0):
    top, low = ((96, 118, 138), (44, 56, 68)) if not lit else ((150, 150, 140), (96, 92, 84))
    for y in range(y0, y1): k = (y - y0) / max(1, y1 - y0); d.line([(x0, y), (x1, y)], fill=tuple(int(a * (1 - k) + b * k) for a, b in zip(top, low)))
    s = (x1 - x0) // 3; d.polygon([(x0 + s, y0), (x0 + 2 * s, y0), (x0 + s, y1), (x0, y1)], fill=shade(top, 1.12))
def front(wall, trim=None, kind='plain', frame=(236, 236, 232), brick=None):
    """One storey, four windows wide: 512 x 256."""
    im = blocks(512, 32, 16, wall, shade(wall, .82), .05).crop((0, 0, 512, 256)) if brick else Image.new('RGB', (512, 256), wall); im = grain(im, (22, 8, 64), (9, 0, None)); d = ImageDraw.Draw(im)
    if kind == 'panel':
        for x in range(0, 512, 128): d.line([(x, 0), (x, 255)], fill=shade(wall, .7), width=3)
        d.rectangle([0, 0, 511, 3], fill=shade(wall, .72))
    else: d.rectangle([0, 0, 511, 3], fill=shade(wall, .93))
    for i in range(4):
        x = i * 128 + 64; balcony = kind == 'panel' and i in (1, 2); w = 30 if not balcony else 42; y0, y1 = 62, 190
        if trim: d.rectangle([x - w - 9, y0 - 10, x + w + 9, y1 + 10], fill=trim); d.rectangle([x - w - 14, y1 + 8, x + w + 14, y1 + 16], fill=shade(trim, .9)); d.line([(x - w - 14, y1 + 17), (x + w + 14, y1 + 17)], fill=shade(wall, .7), width=2)
        d.rectangle([x - w - 3, y0 - 4, x + w + 3, y1 + 3], fill=shade(wall, .6)); d.rectangle([x - w, y0, x + w, y1], fill=frame)
        for a, b in ((x - w + 5, x - 3), (x + 3, x + w - 5)):
            glass(d, im, a, y0 + 5, b, y0 + 38, R.random() < .2); glass(d, im, a, y0 + 44, b, y1 - 5, R.random() < .25)
            if R.random() < .5: d.rectangle([a, y0 + 44, b, y0 + 44 + R.randrange(14, 60)], fill=R.choice([(206, 200, 188), (190, 178, 160), (214, 214, 214)]))
        if balcony:
            d.rectangle([x - 60, 142, x + 60, 226], fill=R.choice([(196, 190, 176), (214, 176, 70), (150, 96, 60)])); d.rectangle([x - 60, 136, x + 60, 142], fill=(120, 120, 122)); d.rectangle([x - 62, 226, x + 62, 234], fill=(110, 110, 110))
            for k in range(x - 58, x + 60, 10): d.line([(k, 143), (k, 225)], fill=(150, 146, 138))
    return im
WIN = (69, 61, 187, 187)     # where the window lies in each picture of a bay, 256 x 256
def stain(im, d, n=9, c=(60, 54, 46)):
    """Runs of dirt and small shell marks."""
    s = Image.new('L', im.size, 0); e = ImageDraw.Draw(s)
    for i in range(n): x, y, w, h = R.randrange(im.size[0]), R.randrange(-40, im.size[1]), R.randrange(3, 16), R.randrange(40, 150); e.rectangle([x, y, x + w, y + h], fill=R.randrange(20, 70))
    s = s.filter(ImageFilter.GaussianBlur(5)); im.paste(Image.new('RGB', im.size, c), (0, 0), s); d = ImageDraw.Draw(im)
    for i in range(n // 2): x, y, k = R.randrange(im.size[0]), R.randrange(im.size[1]), R.uniform(2, 6); d.ellipse([x - k - 1, y - k - 1, x + k + 2, y + k + 2], fill=(150, 142, 130)); d.ellipse([x - k, y - k, x + k, y + k], fill=(72, 64, 58))
    return im
def bays(wall, trim=None, panel=False, brick=False, frame=(228, 226, 218)):
    """Eight bays, one window each: 1024 x 512. 0 to 2 whole, 3 a balcony door, 4 broken, 5 boarded up, 6 burnt out, 7 a blank piece with its plaster gone."""
    sheet = Image.new('RGB', (1024, 512)); x0, y0, x1, y1 = WIN
    for k in range(8):
        im = blocks(256, 32, 16, wall, shade(wall, .78), .07) if brick else Image.new('RGB', (256, 256), wall); im = grain(im, (26, 9, 64), (11, 0, None)); d = ImageDraw.Draw(im)
        if panel: d.rectangle([0, 0, 255, 255], outline=shade(wall, .62), width=3)
        im = stain(im, d, 7); d = ImageDraw.Draw(im)
        if k == 7:
            q = [(R.uniform(50, 110) * math.cos(a * .45) + 128, R.uniform(40, 90) * math.sin(a * .45) + 130) for a in range(14)]; m = Image.new('L', (256, 256), 0); ImageDraw.Draw(m).polygon(q, fill=255); im.paste(grain(blocks(256, 32, 16, (146, 84, 62), (110, 100, 90), .14), (16, 4, None)), (0, 0), m); ImageDraw.Draw(im).line(q + q[:1], fill=shade(wall, .6), width=3)
        else:
            if trim and not panel: d.rectangle([x0 - 10, y0 - 11, x1 + 10, y1 + 10], fill=trim); d.rectangle([x0 - 16, y1 + 8, x1 + 16, y1 + 17], fill=shade(trim, .88))
            if k == 3: y1_ = 246
            else: y1_ = y1
            d.rectangle([x0, y0, x1, y1_], fill=frame if k not in (4, 6) else shade(frame, .5)); mid = (x0 + x1) // 2
            for a, b in ((x0 + 6, mid - 3), (mid + 3, x1 - 6)):
                bot = y1_ - 6 if k != 3 or a < mid else y1 - 20
                if k == 5: d.rectangle([a, y0 + 6, b, bot], fill=(30, 30, 32)); continue
                if k == 6: d.rectangle([a, y0 + 4, b, bot + 3], fill=(14, 13, 13)); continue
                glass(d, im, a, y0 + 6, b, y0 + 40, R.random() < .2); glass(d, im, a, y0 + 46, b, bot, R.random() < .2)
                if k < 3 and R.random() < .7: c = R.choice([(190, 184, 170), (160, 146, 126), (186, 186, 184)]); d.rectangle([a, y0 + 46, b, y0 + 46 + R.randrange(20, 76)], fill=c)
                if k == 4:
                    for w in range(3): cx, cy = R.uniform(a, b), R.uniform(y0 + 20, bot - 10); q = [(cx + R.uniform(10, 34) * math.cos(t * .9), cy + R.uniform(10, 34) * math.sin(t * .9)) for t in range(7)]; d.polygon([(max(a, min(b, x)), max(y0 + 6, min(bot, y))) for x, y in q], fill=(16, 17, 20))
            if k == 5:
                for i in range(5): y = y0 + 8 + i * 25; o = R.randrange(-8, 9); d.polygon([(x0 - 8, y + o), (x1 + 8, y - o), (x1 + 8, y - o + 19), (x0 - 8, y + o + 19)], fill=shade((134, 104, 70), R.uniform(.7, 1.1))); d.line([(x0 - 8, y + o + 19), (x1 + 8, y - o + 19)], fill=(40, 30, 22), width=2)
            if k == 6:
                m = Image.new('L', (256, 256), 0); e = ImageDraw.Draw(m); e.polygon([(x0 - 4, y0 + 30), (x1 + 4, y0 + 30), (x1 + 14, -10), (x0 - 14, -10)], fill=235); e.rectangle([x0 - 8, y0, x1 + 8, y1 + 4], fill=90); im.paste(Image.new('RGB', (256, 256), (20, 18, 17)), (0, 0), m.filter(ImageFilter.GaussianBlur(9)))
        sheet.paste(im, (k % 4 * 256, k // 4 * 256))
    return sheet
def blot(size, col, dens=255, spots=0, hole=0):
    """A soft dark patch with a ragged edge, for soot, dirt and scorched ground."""
    a = Image.new('L', (size, size), 0); d = ImageDraw.Draw(a); c = size / 2
    for i in range(70): r = size * .34 * math.sqrt(R.random()); t = R.uniform(0, 6.3); k = R.uniform(.05, .14) * size; d.ellipse([c + r * math.cos(t) - k, c + r * math.sin(t) - k, c + r * math.cos(t) + k, c + r * math.sin(t) + k], fill=R.randrange(int(dens * .6), dens))
    a = a.filter(ImageFilter.GaussianBlur(size * .045)); n = noise(size, 90, 2, size // 8).resize((size, size)); a = ImageChops.multiply(a, n.point(lambda v: max(0, min(255, int(v * 1.5))))); e = ImageDraw.Draw(a)
    for i in range(spots): t = R.uniform(0, 6.3); r = R.uniform(.2, .46) * size; k = R.uniform(1, 4); e.ellipse([c + r * math.cos(t) - k, c + r * math.sin(t) - k, c + r * math.cos(t) + k, c + r * math.sin(t) + k], fill=dens)
    rim = Image.new('L', (size, size), 0); ImageDraw.Draw(rim).ellipse([4, 4, size - 5, size - 5], fill=255); a = ImageChops.multiply(a, rim.filter(ImageFilter.GaussianBlur(4))); im = Image.new('RGBA', (size, size), (*col, 0)); im.putalpha(a); return im
def cracks():
    a = Image.new('L', (256, 256), 0); d = ImageDraw.Draw(a)
    for i in range(9):
        x, y, t = 128, 128, i * .7 + R.uniform(-.2, .2)
        for k in range(18):
            t += R.uniform(-.5, .5); q = (x + 7 * math.cos(t), y + 7 * math.sin(t)); d.line([(x, y), q], fill=230 - k * 9, width=3 if k < 7 else 2); x, y = q
            if R.random() < .16: b = t + R.choice((-1, 1)); d.line([q, (x + 22 * math.cos(b), y + 22 * math.sin(b))], fill=150 - k * 5, width=1)
    im = Image.new('RGBA', (256, 256), (26, 24, 23, 0)); im.putalpha(a.filter(ImageFilter.GaussianBlur(.6))); return im
def stones(base, tones, n=900, size=512, big=26):
    im = grain(Image.new('RGB', (size, size), base), (40, 8, 32), (20, 0, None)); d = ImageDraw.Draw(im)
    for i in range(n):
        x, y, k = R.randrange(size), R.randrange(size), R.uniform(2, big) * (1 - i / n * .7); c = shade(R.choice(tones), R.uniform(.7, 1.15)); q = [(k * R.uniform(.6, 1) * math.cos(t * 1.05), k * R.uniform(.5, .9) * math.sin(t * 1.05)) for t in range(6)]
        for ox in (0, size, -size):
            for oy in (0, size, -size):
                if -40 < x + ox < size + 40 and -40 < y + oy < size + 40: d.polygon([(x + ox + a + 2, y + oy + b + 2) for a, b in q], fill=shade(base, .45)); d.polygon([(x + ox + a, y + oy + b) for a, b in q], fill=c); d.line([(x + ox + q[3][0], y + oy + q[3][1]), (x + ox + q[4][0], y + oy + q[4][1])], fill=shade(c, 1.2), width=2)
    return im
def wire():
    im = Image.new('RGBA', (256, 64), (70, 58, 50, 0)); d = ImageDraw.Draw(im)
    for i in range(9): x = i * 32 - 16; d.ellipse([x - 24, 4, x + 24, 60], outline=(74, 62, 54, 255), width=2)
    for y in (14, 50): d.line([(0, y), (256, y)], fill=(80, 66, 58, 255), width=2)
    for i in range(44): x, y = R.randrange(256), R.choice((6, 14, 50, 58, 32)) + R.randrange(-3, 4); d.line([(x - 4, y - 4), (x + 4, y + 4)], fill=(96, 82, 72, 255), width=2); d.line([(x - 4, y + 4), (x + 4, y - 4)], fill=(96, 82, 72, 255), width=2)
    return im
def bag():
    """One sandbag along the width: dark where it meets the next."""
    im = grain(blocks(128, 4, 4, (176, 158, 120), (146, 128, 94), .12, edge=0), (34, 8, 32)); s = Image.new('L', (128, 128)); d = ImageDraw.Draw(s)
    for x in range(128): k = min(x, 127 - x) / 64; [d.line([(x, 0), (x, 127)], fill=int(255 * min(1, .25 + 1.5 * k)))]
    for y in range(128): e = abs(y - 32) / 32 if y < 64 else abs(y - 96) / 32; d.line([(0, y), (127, y)], fill=None) if 0 else None
    return ImageChops.multiply(im, Image.merge('RGB', (s, s, s)))
def panes():
    im = Image.new('RGB', (128, 128), (150, 146, 136)); d = ImageDraw.Draw(im)
    for i in range(2): glass(d, im, i * 64 + 4, 6, i * 64 + 59, 34, i); glass(d, im, i * 64 + 4, 40, i * 64 + 59, 122); d.rectangle([i * 64 + 4, 84, i * 64 + 30 + i * 20, 122], fill=(150, 142, 128))
    return im
def warwall():
    """Old plaster that was shot at: bare brick where it fell off, and rows of bullet holes."""
    im = grain(Image.new('RGB', (512, 512), (178, 166, 142)), (26, 8, 64), (12, 0, None)); br = blocks(512, 32, 16, (136, 76, 58), (70, 52, 44), .16)
    m = noise(512, 128, 6, 128).filter(ImageFilter.GaussianBlur(4)); lo, hi = m.getextrema(); cut = hi - (hi - lo) * .24; hole = m.point(lambda v: 255 if v > cut else 0).filter(ImageFilter.GaussianBlur(1)); rim = m.point(lambda v: 150 if v > cut - 6 else 0)
    im.paste(Image.new('RGB', im.size, (96, 86, 72)), (0, 0), rim); im.paste(br.resize(im.size), (0, 0), hole); d = ImageDraw.Draw(im)
    for _ in range(9):
        x, y, a = R.randrange(512), R.randrange(60, 460), R.uniform(-.4, .4)
        for k in range(R.randrange(4, 9)): px, py, r = (x + k * R.uniform(18, 26)) % 512, y + k * 22 * a + R.uniform(-8, 8), R.uniform(3, 6); d.ellipse([px - r - 2, py - r - 2, px + r + 2, py + r + 2], fill=(204, 196, 178)); d.ellipse([px - r, py - r, px + r, py + r], fill=(62, 54, 46))
    return im
def rail():
    im = Image.new('RGBA', (128, 64), (50, 50, 54, 0)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 127, 6], fill=(64, 64, 68, 255)); d.rectangle([0, 55, 127, 60], fill=(64, 64, 68, 255)); [d.rectangle([x, 0, x + 3, 60], fill=(58, 58, 62, 255)) for x in range(2, 128, 14)]; return im
def worn(im, desat=.72, light=.9, dirt=.34, size=32):
    """Takes the newness off a picture: paler, darker, with patches of dust and soot."""
    im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(desat)).enhance(light); n = max(im.size)
    if n < 64: return im
    k = ImageChops.add(noise(n, 120, 5, size), noise(n, 110, 2, size * 4 if size * 4 <= n else n), 2).crop((0, 0, *im.size)).point(lambda v: max(0, min(110, int((v - 112) * 3.2 * dirt)))); im.paste(Image.new('RGB', im.size, (74, 66, 56)), (0, 0), k); return im
def columns():
    """The college: windows between tall white half columns that run on from storey to storey."""
    w = (226, 222, 212); im = grain(Image.new('RGB', (512, 256), (196, 190, 178)), (18, 8, 64), (8, 0, None)); d = ImageDraw.Draw(im)
    for i in range(4):
        x = i * 128; d.rectangle([x + 38, 50, x + 90, 206], fill=(236, 236, 232)); [glass(d, im, a, b, a + 21, b + e, R.random() < .2) for a in (x + 42, x + 66) for b, e in ((55, 40), (101, 100))]; d.rectangle([x + 32, 216, x + 96, 246], fill=shade(w, .93))
        for k in range(-18, 19): c = shade(w, 1.05 - .34 * abs(k + 5) / 23); [d.line([(y, 0), (y, 255)], fill=c) for y in ((x + k) % 512,)]
    return im
def redbase():
    c = (134, 70, 58); im = grain(blocks(512, 128, 32, c, shade(c, .7), .05).crop((0, 0, 512, 256)), (16, 6, 64), (8, 0, None)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 511, 14], fill=(206, 200, 188))
    for i in range(4): x = i * 128 + 64; d.rectangle([x - 30, 70, x + 30, 190], fill=(226, 224, 218)); glass(d, im, x - 25, 75, x - 3, 185); glass(d, im, x + 3, 75, x + 25, 185)
    return im
def clock():
    im = grain(Image.new('RGB', (128, 128), (232, 230, 224)), (12, 6, 32)); d = ImageDraw.Draw(im); d.ellipse([24, 24, 104, 104], fill=(40, 44, 50)); d.ellipse([29, 29, 99, 99], fill=(240, 238, 230))
    for i in range(12): a = i * .5236; d.line([(64 + 28 * math.sin(a), 64 + 28 * math.cos(a)), (64 + 33 * math.sin(a), 64 + 33 * math.cos(a))], fill=(40, 40, 40), width=3)
    d.line([(64, 64), (64, 38)], fill=(30, 30, 30), width=3); d.line([(64, 64), (82, 72)], fill=(30, 30, 30), width=4); return im
def shops(wall, sign):
    im = grain(Image.new('RGB', (512, 256), wall), (20, 8, 64), (8, 0, None)); d = ImageDraw.Draw(im)
    d.rectangle([0, 236, 511, 255], fill=shade(wall, .6)); d.rectangle([0, 26, 511, 58], fill=sign); d.line([(0, 59), (511, 59)], fill=shade(sign, .6), width=3)
    for i in range(4):
        x0, x1 = i * 128 + 8, i * 128 + 120
        d.rectangle([x0, 66, x1, 236], fill=(58, 60, 64))
        for a, b in ((x0 + 5, (x0 + x1) // 2 - 2), ((x0 + x1) // 2 + 2, x1 - 5)): glass(d, im, a, 71, b, 231 if i != 2 else 250, i == 1)
        if i == 2: d.rectangle([(x0 + x1) // 2 - 8, 160, (x0 + x1) // 2 - 5, 190], fill=(200, 200, 200)); d.rectangle([(x0 + x1) // 2 + 5, 160, (x0 + x1) // 2 + 8, 190], fill=(200, 200, 200))
    return im
def church(kind):
    im = grain(Image.new('RGB', (256, 512), (232, 230, 222)), (16, 10, 64), (8, 0, None)); d = ImageDraw.Draw(im); w = (232, 230, 222)
    if kind == 'win':
        d.rectangle([86, 196, 170, 420], fill=shade(w, .84)); d.pieslice([86, 152, 170, 240], 180, 360, fill=shade(w, .84))
        d.rectangle([98, 200, 158, 410], fill=(50, 58, 68)); d.pieslice([98, 168, 158, 232], 180, 360, fill=(50, 58, 68))
        for x in (118, 138): d.line([(x, 172), (x, 410)], fill=(180, 180, 176), width=2)
        for y in range(210, 410, 26): d.line([(98, y), (158, y)], fill=(180, 180, 176), width=2)
        d.rectangle([80, 412, 176, 424], fill=shade(w, .92)); d.line([(80, 425), (176, 425)], fill=shade(w, .66), width=2)
    for i in range(4):   # the little arches under the eaves
        x = i * 64; d.rectangle([x + 14, 62, x + 50, 92], fill=shade(w, .84)); d.pieslice([x + 14, 42, x + 50, 82], 180, 360, fill=shade(w, .84))
    d.rectangle([0, 0, 255, 16], fill=shade(w, 1.04)); d.line([(0, 17), (255, 17)], fill=shade(w, .68), width=3); d.rectangle([0, 104, 255, 110], fill=shade(w, 1.03)); d.line([(0, 111), (255, 111)], fill=shade(w, .74), width=2)
    return im
def tiles(col):
    im = Image.new('RGB', (256, 256), shade(col, .6)); d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(-1, 16):
            x = i * 16 + 8 * (j % 2); c = shade(col, R.uniform(.82, 1.12)); d.rectangle([x + 1, j * 16, x + 15, j * 16 + 12], fill=c); d.pieslice([x + 1, j * 16 + 6, x + 15, j * 16 + 17], 0, 180, fill=shade(c, .93))
    return grain(im, (18, 12, 32), (8, 0, None))
def leaves(cols, n=900, size=256, leaf=(7, 12), fill=.46):
    """A tuft of leaves with clear gaps at its rim."""
    im = Image.new('RGBA', (size, size), (*shade(cols[0], .7), 0)); d = ImageDraw.Draw(im); c = size / 2
    for i in range(9): a = i * .7; d.line([(c, size * .92), (c + math.sin(a) * size * .3, c + math.cos(a) * size * .3)], fill=(70, 58, 44, 255), width=3)
    for i in range(n):
        r = size * fill * math.sqrt(R.random()); a = R.uniform(0, 6.283); r *= 1 + .1 * math.sin(a * 5); x, y = c + r * math.cos(a), c + r * math.sin(a); l = R.uniform(*leaf); b = R.uniform(0, 3.14); k = .62 + .5 * i / n + R.uniform(-.08, .08) - .16 * (y - c) / c
        u, v = (math.cos(b) * l, math.sin(b) * l), (-math.sin(b) * l * .55, math.cos(b) * l * .55); col = (*shade(R.choice(cols), k), 255)
        d.polygon([(x - u[0], y - u[1]), (x + v[0], y + v[1]), (x + u[0], y + u[1]), (x - v[0], y - v[1])], fill=col); d.line([(x - u[0], y - u[1]), (x + u[0], y + u[1])], fill=(*shade(col[:3], .8), 255))
    return im
def flowers():
    im = leaves([(70, 110, 44), (86, 130, 54)], 420, 256, (6, 10)); d = ImageDraw.Draw(im)
    for i in range(110):
        r = 108 * math.sqrt(R.random()); a = R.uniform(0, 6.283); x, y = 128 + r * math.cos(a), 128 + r * math.sin(a); c = R.choice([(214, 52, 60), (236, 190, 60), (232, 120, 160), (240, 236, 230)])
        for k in range(5): q = k * 1.257; d.ellipse([x + 5 * math.cos(q) - 4, y + 5 * math.sin(q) - 4, x + 5 * math.cos(q) + 4, y + 5 * math.sin(q) + 4], fill=(*c, 255))
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(250, 220, 90, 255))
    return ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(.5)).enhance(.72)
def bark():
    im = Image.new('RGB', (128, 256), (104, 92, 78)); d = ImageDraw.Draw(im)
    for i in range(420): x, y, l = R.randrange(128), R.randrange(256), R.randrange(12, 50); c = shade((104, 92, 78), R.uniform(.55, 1.25)); [d.line([(x, y + o), (x + R.randrange(-3, 4), y + l + o)], fill=c, width=R.choice([1, 2, 3])) for o in (0, -256)]
    return im.filter(ImageFilter.GaussianBlur(.6))
def disc():
    im = Image.new('RGB', (512, 512), (150, 150, 148)); d = ImageDraw.Draw(im); c = 256
    for r in range(250, 20, -6): d.ellipse([c - r, c - r, c + r, c + r], outline=shade((160, 158, 152), R.uniform(.9, 1.1)), width=6)
    for r in (244, 190, 96): d.ellipse([c - r, c - r, c + r, c + r], outline=(96, 96, 96), width=3)
    for i in range(16): a = i * math.pi / 8; d.line([(c + 96 * math.cos(a), c + 96 * math.sin(a)), (c + 190 * math.cos(a), c + 190 * math.sin(a))], fill=(108, 108, 108), width=2)
    for i in range(48): a = i * math.pi / 24; x, y = c + 234 * math.cos(a), c + 234 * math.sin(a); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(90, 90, 90))
    return grain(im, (14, 2, None), (30, 30, 32))
def jet():
    im = Image.new('RGB', (64, 128)); d = ImageDraw.Draw(im)
    for i in range(90): x, y = 32 + R.gauss(0, 9), R.randrange(128); k = R.randrange(40, 170); [d.line([(x, y + o), (x, y + o + R.randrange(8, 24))], fill=(k, k, k)) for o in (0, -128)]
    return im.filter(ImageFilter.GaussianBlur(1))
def water():
    im = Image.new('RGB', (256, 256), (70, 116, 134)); return grain(im, (90, 7, None), (70, 16, None))
def sky(folder):
    """Six sides of a box: blue with fair-weather clouds."""
    N = 256; base = [noise(512, 128, b, s).load() for b, s in ((0, 16), (0, 32), (0, 64), (0, 128))]
    def cloud(u, v):
        t = 0
        for k, p in enumerate(base): x, y = u * 512 % 512, v * 512 % 512; t += (p[int(x), int(y)] - 128) * .55 ** k
        return t
    dirs = dict(rt=lambda a, b: (1, -a, b), lf=lambda a, b: (-1, a, b), bk=lambda a, b: (a, 1, b), ft=lambda a, b: (-a, -1, b), up=lambda a, b: (-b, -a, 1))
    for name, f in dirs.items():
        im = Image.new('RGB', (N, N)); p = im.load()
        for j in range(N):
            for i in range(N):
                x, y, z = f((i + .5) / N * 2 - 1, 1 - (j + .5) / N * 2); l = math.sqrt(x * x + y * y + z * z); h = z / l
                k = max(0, h) ** .55; c = [194 + (96 - 194) * k, 188 + (116 - 188) * k, 178 + (142 - 178) * k]
                if h > .015:
                    s = .16 / (h + .09); t = cloud(x / l * s + .3, y / l * s + .1); m = max(0, min(1, (t + 40) / 70)) * min(1, h * 7); g = 196 - max(0, t) * .55; c = [v * (1 - m) + max(112, g - 9 * n) * m for v, n in zip(c, (0, .5, 1.1))]
                p[i, j] = tuple(int(max(0, min(255, v))) for v in c)
        im.filter(ImageFilter.GaussianBlur(.8)).resize((512, 512), Image.BICUBIC).save(os.path.join(folder, 'sky_%s.jpg' % name), quality=90)
    Image.new('RGB', (16, 16), (120, 130, 120)).save(os.path.join(folder, 'sky_dn.jpg'))
def flag(torn):
    """The Lithuanian flag as sewn cloth: weave, seams, a white hem at the pole; torn: shot through, its end in tatters."""
    W, H = 512, 256; im = Image.new('RGB', (W, H), (196, 48, 48)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 85], fill=(250, 184, 30)); d.rectangle([0, 86, W, 170], fill=(16, 110, 70)); im = grain(im, (22, 14, 64), (12, 0, None))
    d = ImageDraw.Draw(im); [d.line([(0, y), (W, y)], fill=shade(im.getpixel((300, y)), .8), width=1) for y in (4, 84, 87, 169, 172, 251)]; [d.line([(x, 0), (x, H)], fill=(120, 110, 100), width=1) for x in (W - 6,)]; d.rectangle([0, 0, 9, H], fill=(222, 216, 204)); a = Image.new('L', (W, H), 255); e = ImageDraw.Draw(a)
    if torn:
        k = blot(256, (30, 24, 20), 190, 40).resize((300, 220)); im.paste(k.convert('RGB'), (240, 40), k.getchannel('A')); y = 0
        while y < H: h = R.randrange(7, 22); l = R.randrange(4, 90) * (2 if R.random() < .2 else 1); e.polygon([(W, y), (W - l, y + h // 2), (W, y + h)], fill=0); y += h
        for x, y, r in ((330, 70, 15), (372, 150, 22), (210, 190, 9), (270, 120, 6), (420, 60, 8), (150, 60, 5), (300, 200, 5)): q = [(x + r * R.uniform(.6, 1.2) * math.cos(t * .7), y + r * R.uniform(.5, 1) * math.sin(t * .7)) for t in range(9)]; ImageDraw.Draw(im).polygon([(x + (u - x) * 1.35, y + (v - y) * 1.35) for u, v in q], fill=(46, 36, 30)); e.polygon(q, fill=0)
    im.putalpha(a); return im
def panel():
    """The face of a radio cabinet: dials, switches, sockets and air slots."""
    im = grain(Image.new('RGB', (128, 256), (70, 76, 62)), (12, 4, None)); d = ImageDraw.Draw(im); d.rectangle([3, 3, 124, 252], outline=(40, 44, 36), width=3)
    for y0, y1 in ((10, 78), (84, 150), (156, 196), (202, 246)): d.rectangle([9, y0, 118, y1], fill=(58, 62, 54), outline=(96, 102, 86), width=2); [d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(150, 150, 140)) for x in (14, 113) for y in (y0 + 5, y1 - 5)]
    for x in (40, 88): d.ellipse([x - 21, 20, x + 21, 62], fill=(214, 206, 172), outline=(24, 24, 22), width=3); [d.line([(x + 14 * math.cos(t), 46 - 14 * math.sin(t)), (x + 18 * math.cos(t), 46 - 18 * math.sin(t))], fill=(30, 30, 30), width=1) for t in (.4, .9, 1.4, 1.9, 2.4, 2.8)]; d.line([(x, 48), (x + (9 if x < 60 else -6), 31)], fill=(150, 30, 24), width=2)
    for i in range(4): x = 27 + i * 25; d.ellipse([x - 8, 94, x + 8, 110], fill=(26, 26, 26), outline=(110, 110, 100)); d.line([(x, 102), (x + 5 * math.cos(i), 102 - 5 * math.sin(i + .6))], fill=(220, 216, 200), width=2); d.rectangle([x - 3, 122, x + 3, 138], fill=(160, 156, 146)); d.ellipse([x - 3, 141, x + 3, 147], fill=((200, 60, 40), (80, 190, 90), (210, 170, 60), (80, 190, 90))[i])
    for i in range(6): x = 22 + i * 17; d.ellipse([x - 6, 170, x + 6, 182], fill=(20, 20, 20), outline=(140, 130, 90), width=2)
    [d.rectangle([22, y, 105, y + 3], fill=(22, 24, 20)) for y in range(210, 242, 7)]; return worn(im, .95, 1.05, .2)
def all(folder):
    R.seed(7); random.seed(7); os.makedirs(folder, exist_ok=True)
    J = dict(grass=grass(), asphalt=asphalt(),
        pav_red=grain(blocks(512, 64, 32, (186, 128, 98), (120, 92, 78), .09, tints=[(200, 146, 116), (168, 108, 84)]), (26, 24, 32), (12, 0, None)),
        pav_grey=grain(blocks(512, 128, 64, (176, 174, 168), (122, 120, 116), .06, tints=[(160, 158, 154), (190, 186, 178)]), (26, 24, 32), (12, 0, None)),
        pav_dark=grain(blocks(512, 32, 32, (92, 92, 96), (50, 50, 52), .18, edge=2), (16, 0, None)),
        granite=grain(Image.new('RGB', (256, 256), (158, 154, 150)), (54, 0, None), (20, 16, 32)), plaster=grain(Image.new('RGB', (256, 256), (206, 202, 194)), (18, 10, 32), (8, 0, None)),
        white=grain(Image.new('RGB', (256, 256), (234, 232, 226)), (16, 10, 32), (8, 0, None)), iron=grain(Image.new('RGB', (64, 64), (44, 46, 50)), (14, 0, None)), steel=disc(), paint=grain(Image.new('RGB', (64, 64), (226, 226, 222)), (30, 2, None)),
        gold=grain(Image.new('RGB', (64, 64), (226, 176, 62)), (30, 6, None)), glass=grain(Image.new('RGB', (64, 64), (60, 76, 90)), (16, 8, None)), lampglass=Image.new('RGB', (16, 16), (250, 244, 224)), rubber=Image.new('RGB', (16, 16), (34, 34, 36)),
        wood=grain(blocks(256, 256, 32, (150, 104, 62), (70, 46, 28), .1, False), (26, 3, None)), crate=grain(blocks(256, 256, 64, (196, 124, 52), (60, 40, 26), .12, False, 2), (26, 3, None)), radio=grain(Image.new('RGB', (128, 128), (168, 52, 44)), (16, 6, None)),
        sand=grain(blocks(256, 64, 32, (168, 150, 112), (84, 72, 52), .1, edge=2), (20, 2, None)), car_red=Image.new('RGB', (16, 16), (150, 34, 32)), car_blue=Image.new('RGB', (16, 16), (44, 78, 124)), car_grey=Image.new('RGB', (16, 16), (150, 154, 158)), car_white=Image.new('RGB', (16, 16), (224, 224, 222)), car_dark=Image.new('RGB', (16, 16), (48, 52, 58)),
        roof_red=tiles((186, 88, 58)), roof_dark=tiles((120, 84, 70)), roof_spire=tiles((150, 70, 50)), roof_flat=grain(Image.new('RGB', (256, 256), (112, 110, 108)), (30, 12, 32), (16, 0, None)), bark=bark(), water=water(), cw_win=church('win'), cw_wall=church('wall'),
        f_grey=front((158, 156, 164), (228, 226, 222)), f_cream=front((214, 196, 156), (236, 230, 214)), f_ochre=front((196, 150, 92), (232, 220, 196)), f_rose=front((190, 140, 122), (234, 224, 212)), f_panel=front((196, 192, 184), None, 'panel'), f_brick=front((206, 200, 188), None, 'plain', brick=True), f_college=columns(), redbase=redbase(), f_white=front((222, 220, 214), (238, 236, 230)), clock=clock(),
        jet=jet(), flaggreen=Image.new('RGB', (16, 16), (30, 120, 64)), shop_a=shops((176, 168, 156), (64, 84, 104)), shop_b=shops((196, 176, 140), (116, 48, 44)), hedge=None)
    h = leaves([(56, 92, 38), (70, 108, 46), (48, 80, 34)], 2600, 256, (6, 10), .75); J['hedge'] = Image.alpha_composite(Image.new('RGBA', h.size, (34, 52, 24, 255)), h).convert('RGB')
    clean = {'water', 'lampglass', 'jet', 'gold', 'clock', 'steel'}
    for n in list(J): J[n] = J[n] if n in clean or J[n] is None else worn(J[n], .8, .95, .22) if n.startswith(('f_', 'shop', 'redbase', 'cw_', 'white', 'roof_red')) else worn(J[n], .8, .95, .42, 64) if n == 'grass' else worn(J[n], .85, .98, .2) if n == 'hedge' else worn(J[n])
    J.update(b_panel=bays((176, 172, 162), None, True), b_brick=bays((190, 182, 166), None, False, True), b_cream=bays((196, 178, 138), (216, 208, 190)), b_ochre=bays((180, 136, 84), (208, 196, 174)), b_rose=bays((168, 122, 106), (206, 196, 184)), b_grey=bays((142, 140, 146), (204, 202, 196)),
        dirt=stones((74, 60, 46), [(96, 82, 66), (64, 54, 44), (110, 100, 88)], 500, 512, 12), mud=worn(stones((88, 72, 54), [(104, 88, 68), (76, 62, 48)], 260, 512, 8), .9, 1, .2), rubble=stones((112, 104, 94), [(150, 144, 134), (128, 122, 114), (150, 92, 70), (96, 90, 84)], 1100), concrete=grain(Image.new('RGB', (256, 256), (142, 138, 130)), (34, 10, 32), (20, 0, None)), brickred=worn(blocks(256, 32, 16, (150, 86, 64), (118, 108, 98), .14), .9, 1, .2),
        planks=worn(blocks(256, 256, 32, (124, 96, 66), (40, 30, 20), .16, False, 2), .9, .95, .2), burlap=grain(blocks(128, 4, 4, (164, 146, 108), (128, 112, 80), .1, edge=0), (30, 8, 32)), rust=grain(Image.new('RGB', (256, 256), (98, 62, 44)), (60, 8, 32), (34, 0, None)), charred=grain(Image.new('RGB', (128, 128), (30, 27, 25)), (30, 3, 32), (16, 0, None)), bag=bag(), warwall=warwall(), panes=panes(), ammo=worn(blocks(128, 128, 32, (92, 98, 66), (40, 44, 30), .08, False), .9, 1, .2),
        room=worn(blocks(256, 32, 256, (150, 158, 128), (138, 146, 116), .05, False, 0), .8, .8, .5), room2=worn(blocks(256, 32, 256, (172, 134, 110), (160, 122, 98), .05, False, 0), .8, .8, .5), bal_ochre=worn(blocks(128, 16, 128, (196, 156, 62), (150, 116, 44), .06, False, 1)), bal_grey=worn(blocks(128, 16, 128, (150, 156, 158), (110, 114, 116), .05, False, 1)), bal_brown=worn(blocks(128, 128, 16, (124, 82, 54), (70, 46, 30), .08, False, 1)))
    for n, im in J.items(): im.save(os.path.join(folder, n + '.jpg'), quality=88)
    for n, im in dict(leaf_lime=leaves([(134, 158, 74), (150, 170, 86), (118, 140, 62)]), leaf_oak=leaves([(108, 132, 64), (126, 146, 72), (94, 116, 54)]), leaf_red=leaves([(156, 84, 50), (176, 110, 56), (136, 64, 46)]), leaf_fir=leaves([(74, 104, 70), (86, 118, 78), (62, 90, 60)], 1100, 256, (8, 14)), flower=flowers()).items(): im.save(os.path.join(folder, n + '.tga'))
    for n, im in dict(soot=blot(128, (16, 14, 13), 235), scorch=blot(256, (24, 20, 17), 225, 60), grime=blot(256, (62, 54, 44), 150, 90), mire=blot(256, (70, 54, 38), 225, 90), cracks=cracks(), wire=wire(), rail=rail()).items(): im.save(os.path.join(folder, n + '.tga'))
    for n, im in dict(plate=grain(Image.new('RGB', (64, 64), (186, 190, 188)), (14, 6, None)), olive=worn(grain(Image.new('RGB', (256, 256), (104, 110, 78)), (18, 10, 32), (10, 0, None)), .9, 1, .3), panel=panel()).items(): im.save(os.path.join(folder, n + '.jpg'), quality=88)
    for n, torn in (('flag_lt', False), ('flag_torn', True)): flag(torn).save(os.path.join(folder, n + '.tga'))
    sky(folder)
if __name__ == '__main__':
    import time; t = time.time(); f = sys.argv[1]; all(f); print(round(time.time() - t, 1), 's')
    n = sorted(x for x in os.listdir(f) if x.endswith(('.jpg', '.tga'))); S = 180; W = 9; im = Image.new('RGB', (W * S, (len(n) + W - 1) // W * S), (120, 60, 160)); d = ImageDraw.Draw(im)
    for i, x in enumerate(n): a = Image.open(os.path.join(f, x)).convert('RGBA'); a.thumbnail((S - 4, S - 16)); im.paste(a, (i % W * S, i // W * S), a); d.text((i % W * S, i // W * S + S - 14), x, fill=(255, 255, 255))
    im.save(sys.argv[2], quality=88)
