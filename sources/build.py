"""Builds the maps: python sources/build.py [map…] [--fast] [--view]. Results go to cstrike, pictures to .cache/view."""
import importlib, os, re, struct, subprocess, sys, time
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); cache = root + '/.cache'
sys.path[:0] = [here + '/tools', here + '/src']
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import mapkit, skies, textures

bin_ = cache + '/dl/SDHLT/tools/sdHL'
NAMES = ['aim_siauliai', 'de_siauliai', 'de_nostalgia']


def run(cmd, log):
    r = subprocess.run(cmd, capture_output=True, text=True); open(log, 'a').write(r.stdout + r.stderr); return r.returncode, r.stdout + r.stderr


def compile_map(name, fast, view):
    t0 = time.time(); work = f'{cache}/build/{name}'; dist = root + '/cstrike'; os.makedirs(work, exist_ok=True); os.makedirs(dist + '/maps', exist_ok=True); os.makedirs(dist + '/gfx/env', exist_ok=True); wad = cache + '/maps.wad'
    mod = importlib.import_module(name); m = mapkit.Map(mapkit.wad_sizes(wad)); mod.build(m); m.save(f'{work}/{name}.map', mod.TITLE, mod.SKY, wad); log = f'{work}/log.txt'; open(log, 'w').close(); base = f'{work}/{name}'; opt = ['-nolog', '-noestimate', '-threads', '3', '-low', '-texdata', '16000']
    print(f'{name}: {m.count} brushes, {len(m.ents)} entities', flush=True)
    for tool, extra in (('CSG', ['-nowadtextures', '-wadautodetect'][:1] + ['-cliptype', 'simple']), ('BSP', ['-chart']), ('VIS', ['-fast'] if fast else []), ('RAD', (['-fast', '-bounce', '2'] if fast else ['-extra', '-bounce', '5', '-chop', '96', '-texchop', '96']) + ['-vismatrix', 'sparse', '-chart', '-smooth', '40', '-softsky', '1'] + getattr(mod, 'RAD', []))):
        code, out = run([bin_ + tool, *opt, *extra, base], log); bad = [l for l in out.splitlines() if l.startswith(('Error', 'Warning', 'Exceeded')) or 'LEAK' in l or 'Leak' in l]
        if bad: print(f'  {tool}:', *sorted(set(bad))[:8], sep='\n    ')
        if code or not os.path.exists(base + '.bsp') or (tool == 'BSP' and not os.path.exists(base + '.prt')): print(f'  {name}: {tool} failed, see {log}'); print(out[-900:]); return False
    strip(base + '.bsp', f'{dist}/maps/{name}.bsp'); skies.write(mod.SKY, dist + '/gfx/env')
    open(f'{dist}/maps/{name}.res', 'w').write(''.join(f'gfx/env/{mod.SKY}{s}.tga\n' for s in ('bk', 'dn', 'ft', 'lf', 'rt', 'up')) + (f'overviews/{name}.bmp\noverviews/{name}.txt\n'))
    print(f'  {name}: {os.path.getsize(base + ".bsp") // 1024} KB in {time.time() - t0:.0f} s'); print('  ' + '\n'.join(look(c, name) for c in ('nav', 'sight', 'holes')).replace('\n', '\n  '))
    open(f'{dist}/maps/{name}.txt', 'w').write(mod.BRIEF); os.makedirs(cache + '/view', exist_ok=True); overview(name, mod)
    if view: pictures(name, mod)
    return True


def look(what, name):
    return subprocess.run([cache + '/bsptool', what, f'{root}/cstrike/maps/{name}.bsp', f'{cache}/build/{name}/nav.bin'], capture_output=True, text=True).stdout.strip()


def strip(src, out):
    """Takes out the entities only the compiler needs, which the game would complain about."""
    b = bytearray(open(src, 'rb').read()); at, n = struct.unpack_from('<ii', b, 4); t = bytes(b[at:at + n]); k = b''.join(e for e in re.findall(rb'\{[^{}]*\}\n?', t) if b'"info_texlights"' not in e)
    b[at:at + n] = k.ljust(n, b'\0'); struct.pack_into('<i', b, 8, len(k) + 1); open(out, 'wb').write(b)


def overview(name, mod):
    """The map from above with the roofs cut off, for spectators and the radar."""
    d = f'{root}/cstrike/overviews'; os.makedirs(d, exist_ok=True); x0, y0, x1, y1 = mod.SPAN; span = max(x1 - x0, (y1 - y0) * 4 / 3); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; cam = f'{cache}/build/{name}/over'
    open(cam + '.txt', 'w').write(f'{cam}.ppm 1024 768 {cx} {cy} {mod.CUT} {span} 0 0\n'); subprocess.run([cache + '/bsptool', 'render', f'{root}/cstrike/maps/{name}.bsp', '-', cam + '.txt'], check=True, capture_output=True)
    a = np.asarray(Image.open(cam + '.ppm').convert('RGB')).astype(float); hole = a.sum(2) < 3
    r = np.fromfile(f'{cache}/build/{name}/nav.bin', 'float32').reshape(-1, 5); near = Image.new('L', (1024, 768)); dn = ImageDraw.Draw(near); k = 1024 / span
    for x, y in r[:, :2]: u, v = 512 + (x - cx) * k, 384 - (y - cy) * k; dn.rectangle([u - 52 * k, v - 52 * k, u + 52 * k, v + 52 * k], fill=255)
    hole |= np.asarray(near) == 0; a = (a / 255) ** .8 * 255
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); dr = ImageDraw.Draw(im); f = ImageFont.truetype(textures.FONT_BOLD, 40)
    for t, (x, y) in getattr(mod, 'SITES', {}).items(): p = (512 + (x - cx) * 1024 / span, 384 - (y - cy) * 1024 / span); dr.text(p, t, fill='#ff4030', font=f, anchor='mm', stroke_width=3, stroke_fill='#201008'); hole[int(p[1]) - 24:int(p[1]) + 24, int(p[0]) - 20:int(p[0]) + 20] = False
    q = im.quantize(255, dither=Image.NONE); px = np.array(q); pal = (q.getpalette() + [0] * 768)[:765] + [0, 255, 0]; px[hole] = 255; o = Image.fromarray(px.astype('uint8'), 'P'); o.putpalette(pal); o.save(f'{d}/{name}.bmp'); o.convert('RGB').save(f'{cache}/view/{name}-overview.png')
    open(f'{d}/{name}.txt', 'w').write(f'global\n{{\n\tZOOM\t{8192 / span:.3f}\n\tORIGIN\t{cx:g}\t{cy:g}\t{mod.CUT}\n\tROTATED\t1\n}}\n\nlayer\n{{\n\tIMAGE\t"overviews/{name}.bmp"\n\tHEIGHT\t{mod.CUT}\n}}\n')


def sky_raw(sky):
    p = f'{cache}/build/{sky}.raw'; out = b''
    for s in ('rt', 'bk', 'lf', 'ft', 'up', 'dn'): im = Image.open(f'{root}/cstrike/gfx/env/{sky}{s}.tga').convert('RGB'); out += im.tobytes()
    open(p, 'wb').write(struct.pack('<i', im.width) + out); return p


def pictures(name, mod, w=960, h=540):
    d = cache + '/view'; os.makedirs(d, exist_ok=True); cams = [f'{d}/{name}-{k}.ppm {w} {h} ' + ' '.join(map(str, v)) for k, v in mod.CAMS.items()]; x0, y0, x1, y1 = mod.SPAN; span = max(x1 - x0, (y1 - y0) * 4 / 3); cams.append(f'{d}/{name}-top.ppm 1024 768 {(x0 + x1) / 2} {(y0 + y1) / 2} 3000 {span} 0 0'); open(d + f'/{name}.cams', 'w').write('\n'.join(cams) + '\n')
    print(subprocess.run([cache + '/bsptool', 'render', f'{root}/cstrike/maps/{name}.bsp', sky_raw(mod.SKY), d + f'/{name}.cams'], capture_output=True, text=True).stdout[:400]); ims = []
    for k in list(mod.CAMS) + ['top']: p = f'{d}/{name}-{k}.ppm'; im = Image.open(p); im.save(p[:-3] + 'png'); os.remove(p); ims.append(im)
    sheet = Image.new('RGB', (w * 2, h * ((len(ims) + 1) // 2)))
    for i, im in enumerate(ims): im = im if im.width == w else im.resize((h * 4 // 3, h)); sheet.paste(im, (i % 2 * w, i // 2 * h))
    sheet.save(f'{d}/{name}.jpg', quality=88)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')] or NAMES
    if not os.path.exists(cache + '/maps.wad') or '--tex' in sys.argv: textures.main(cache + '/maps.wad')
    ok = [compile_map(n, '--fast' in sys.argv, '--view' in sys.argv) for n in args]; sys.exit(0 if all(ok) else 1)
