# The finished map from above, straight from the models and the map file: to check where things stand without starting the game.
#   python3 src/above.py out.png [u0 u1]
import os, re, sys
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(here, '../game/etmain'); MID = float(os.environ.get('MID', 206.5)); M = 32
u0, u1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (-90, 503); S = 5 if u1 - u0 > 400 else 9; V = 115; P = lambda x, y: ((x / M + MID - u0) * S, (V - y / M) * S)
im = Image.new('RGB', (int((u1 - u0) * S), 2 * V * S), (90, 90, 90)); d = ImageDraw.Draw(im); col = {}
def colour(m):
    if m not in col:
        b = re.sub('^[vg]_', '', m); f = next((os.path.join(G, 'textures/siauliai', b + e) for e in ('.jpg', '.tga') if os.path.exists(os.path.join(G, 'textures/siauliai', b + e))), None); col[m] = Image.open(f).convert('RGB').resize((1, 1), Image.BOX).getpixel((0, 0)) if f else (255, 0, 255)
    return col[m]
def draw(name):
    v, m, todo = [], '', []
    for l in open(os.path.join(G, 'models/mapobjects/siauliai', name + '.obj')):
        if l.startswith('v '): v.append([float(k) for k in l.split()[1:]])
        elif l.startswith('usemtl'): m = l.split('/')[-1].strip()
        elif l.startswith('f '): q = [v[int(k.split('/')[0]) - 1] for k in l.split()[1:]]; todo.append((max(p[1] for p in q), m, q))
    for h, m, q in sorted(todo, key=lambda t: t[0]): d.polygon([P(p[0], -p[2]) for p in q], fill=colour(m))
draw('ground'); draw('walls'); C = dict(lime=(60, 130, 40), oak=(40, 100, 30), maple=(150, 40, 40), fir=(20, 80, 50), young=(110, 180, 60), lamp=(255, 255, 0), park=(255, 220, 90), bench=(120, 60, 10), bin=(0, 0, 0), car=(0, 60, 255), trough=(255, 0, 200), hedge=(0, 80, 0))
for e in open(os.path.join(G, 'maps/siauliai.map')).read().split('"classname" "')[1:]:
    o = re.search(r'"origin" "(-?\d+) (-?\d+)', e); m = re.search(r'siauliai/(\w+)\.obj', e); n = m.group(1) if m else e.split('"')[0]
    if not o or n in ('ground', 'walls') or n.startswith('trim'): continue
    x, y = P(int(o.group(1)), int(o.group(2))); k = next((c for c in C if n.startswith(c)), None); r = S * (2.6 if k in ('lime', 'oak', 'maple', 'fir') else .9)
    if m: d.ellipse([x - r, y - r, x + r, y + r], outline=C.get(k, (255, 0, 0)), width=2)
    elif 'spawn' in n: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 0, 0) if 'red' in n else (0, 0, 255))
    else: d.rectangle([x - 4, y - 4, x + 4, y + 4], outline=(255, 255, 255), width=2)
im.save(sys.argv[1])
