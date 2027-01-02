# Pictures of the compiled map without the game: python3 src/see.py out.jpg [names of views.json's numbers, such as 0,3]
#   VIEW="u,v,up,tu,tv,tup;…" takes other places, in metres (up in units over the ground).
import io, json, math, os, re, struct, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(here, '..'); G = os.path.join(E, os.environ.get('WHERE', 'game'), 'etmain'); exe = E + '/bin/see'; tmp = os.environ.get('TMPDIR', '/tmp') + '/see-siauliai'; os.makedirs(tmp, exist_ok=True)
if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(here + '/see.c'): subprocess.run(['cc', '-O3', '-ffast-math', '-o', exe, here + '/see.c'], check=True)
bsp = open(G + '/maps/siauliai.bsp', 'rb').read(); o, n = struct.unpack_from('<ii', bsp, 16); names = [bsp[o + i * 72:o + i * 72 + 64].split(b'\0')[0].decode() for i in range(n // 72)]
z = zipfile.ZipFile(E + '/game/etmain/pak0.pk3'); files = {x.lower(): x for x in z.namelist()}; text = open(G + '/scripts/siauliai.shader').read() + '\n'.join(z.read(x).decode('latin1') for x in z.namelist() if x.endswith('.shader')); text = re.sub(r'//.*', '', text); blocks = {}
for m in re.finditer(r'(?m)^\s*([\w/\-\.]+)\s*\n\s*\{((?:[^{}]|\{[^{}]*\})*)\}', text): blocks.setdefault(m.group(1).lower(), m.group(2))
def picture(p):
    p = re.sub(r'\.\w+$', '', p)
    for e in ('.tga', '.jpg'):
        if os.path.exists(G + '/' + p + e): return Image.open(G + '/' + p + e)
        if (p + e).lower() in files: return Image.open(io.BytesIO(z.read(files[(p + e).lower()])))
out = open(tmp + '/tex.bin', 'wb')
def add(name, im, mode): im = im.convert('RGBA'); s = [max(2, min(512, 2 ** round(math.log2(v)))) for v in im.size]; im = im.resize(s); out.write(struct.pack('<64s3i', name.encode(), mode, *s) + im.tobytes())
for k in names:
    b = blocks.get(k.lower(), ''); low = b.lower()
    if 'nodraw' in low or k.startswith('noshader') or 'common/' in k: continue
    if 'surfaceparm sky' in low: continue
    maps = [x for x in re.findall(r'(?:animmap\s+[\d.]+|clampmap|implicitm\w+|map)\s+(\S+)', low) if x[0] not in '$*']; im = None
    for m in maps + [k]:
        im = picture(k if m == '-' else m)
        if im: break
    if not im: print('no picture for', k); continue
    add(k, im, 1 if 'alphafunc' in low or 'implicitmask' in low else 2 if re.search(r'blendfunc\s+(add|gl_one\s+gl_one)', low.split('lightmap')[0]) and '$lightmap' not in low and 'exactvertex' not in low else 5 if re.search(r'blendfunc\s+(blend|gl_src_alpha\s)', low) else 0)
for s in ('rt', 'lf', 'bk', 'ft', 'up', 'dn'): add('sky_' + s, picture('textures/siauliai/sky_' + s), 3)
out.close(); W, H = (int(v) for v in os.environ.get('SIZE', '800x500').split('x')); V = json.load(open(os.environ.get('VFILE', E + '/tools/views.json')))['siauliai']
if os.environ.get('VIEW'):
    os.chdir(here); sys.path.insert(0, here); sys.argv[1] = os.path.abspath(sys.argv[1])
    P = json.load(open(here + '/places.json')); from look import H as height, back; M = 32; MID = P['mid']; warp = lambda u: u if u < 345 else 345 + (u - 345) * .4 if u < 540 else u - 117; g = lambda u, v: (height(*back(u, v)) - 120) * M; V = []
    for q in os.environ['VIEW'].split(';'): u, v, up, tu, tv, tup = (float(x) for x in q.split(',')); a, b = ((warp(u) - MID) * M, v * M, g(u, v) + up), ((warp(tu) - MID) * M, tv * M, g(tu, tv) + tup); d = [j - i for i, j in zip(a, b)]; V.append([*a, -math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0]))])
elif len(sys.argv) > 2: V = [V[int(i)] for i in sys.argv[2].split(',')]
def shot(i): r = subprocess.run([exe, G + '/maps/siauliai.bsp', tmp + '/tex.bin', '%s/%d.ppm' % (tmp, i), str(W), str(H), *map(str, V[i])], capture_output=True, text=True); return r.stdout.strip() + r.stderr
with ThreadPoolExecutor(4) as x: print(list(x.map(shot, range(len(V)))))
cols = int(os.environ.get('COLS', 2)) if len(V) > 1 else 1; im = Image.new('RGB', (cols * W, (len(V) + cols - 1) // cols * H)); [im.paste(Image.open('%s/%d.ppm' % (tmp, i)), (i % cols * W, i // cols * H)) for i in range(len(V))]; im.save(sys.argv[1], quality=88)
