# Can a player really get up there, and out again? Floods from a place in small steps with the player's true size (36 wide, 72 high, steps of 18).
#   python3 src/climb.py [map.bsp]      every place of PLACES in its own process
import sys, os, math, time, json, heapq, subprocess
here = os.path.dirname(os.path.abspath(__file__))
# name: from (metres, units over the ground), to (metres), the height to reach over the ground there, how far to look (units)
PLACES = {'roof at Resurrection Square (steel stair)': ((-62, -28), (-54, -15), 240, 700), 'roof of the garages': ((254, 86), (250, 79), 110, 600), 'roof beside the cathedral': ((238, 42), (231, 50), 220, 600),
    'roof over the flag': ((191, -17), (192, -32), 330, 800), 'roof over the radio': ((9, -72), (-2, -81), 330, 900), 'third floor, head of the steps': ((240, -12.3), (238, -21), 200, 700), 'third floor, flats before the barricade': ((352, 29), (354, 38), 200, 700),
    'long trench, in from the steps and out at the flag': ((264, -4), (197, -3), -20, 2600), 'long trench, out over its side': ((231, -6), (231, -11.5), -20, 500), 'second trench, from the flag to the street': ((184, -9), (95, 0), -20, 3200), 'second trench, out over its side': ((141, -16.5), (141, -11), -20, 500)}
if len(sys.argv) < 3:
    b = sys.argv[1] if len(sys.argv) > 1 else here + '/../game/etmain/maps/siauliai.bsp'; P = [subprocess.Popen([sys.executable, __file__, b, n], stdout=subprocess.PIPE, text=True) for n in PLACES]; R = [p.communicate()[0].strip() for p in P]; print('\n'.join(R)); sys.exit(any('NO' in r for r in R))
exec(open(here + '/starts.py').read().split('bad=0;tot=0')[0].replace("print(len(B)", "0 and print(len(B)")); os.chdir(here); sys.path.insert(0, here); from look import H, back
mid = json.load(open('places.json'))['mid']; warp = lambda u: u if u < 345 else 345 + (u - 345) * .4 if u < 540 else u - 117; X = lambda p: ((warp(p[0]) - mid) * 32, p[1] * 32); gr = lambda p: (H(*back(*p)) - 120) * 32
a, c, up, far = PLACES[sys.argv[2]]; G = 12; t0 = time.time(); s, e = X(a), X(c); z = gr(a) + 60
while z < gr(a) + 200 and hit((*s, z)): z += 8
while not hit((*s, z - 2)) and z > gr(a) - 200: z -= 2
st = (0, 0, round(z)); seen = {(0, 0, round(z / 24)): z}; goal = gr(c) + up; cost = lambda x, y, h: math.dist((x, y), e) * .6 + max(0, goal + 30 - h) * (3 if up > 0 else 0); Q = [(0, 0, 0, z)]; top, where = z, s; best = (-1e9, 0); done = False
while Q and time.time() - t0 < 50 and not done:
    _, i, j, z = heapq.heappop(Q)
    x, y = s[0] + i * G, s[1] + j * G
    if z > top: top, where = z, (x, y)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        u, v = x + dx * G, y + dy * G
        if abs(u - s[0]) > far or abs(v - s[1]) > far: continue
        for k in (0, 6, 12, 18):
            if not hit((x, y, z + k)) and not hit((u, v, z + k)): break
        else: continue
        h = z + k
        while h > z - 200 and not hit((u, v, h - 2)): h -= 2
        key = (i + dx, j + dy, round(h / 24))
        if key in seen: continue
        seen[key] = h; heapq.heappush(Q, (cost(u, v, h), i + dx, j + dy, h)); d = math.dist((u, v), e)
        if d < 70 and h - 24 > goal: done = True; best = (h - 24 - gr(c), d)
        elif d < 70 and h > best[0] + gr(c) + 24: best = (h - 24 - gr(c), d)
print(('yes  ' if done else 'NO   ') + sys.argv[2], '| %d units over the ground there, highest spot %d, %d looked at, %.0f s' % (best[0], top - 24 - gr(c), len(seen), time.time() - t0) + ('' if done else ', highest at (%d, %d, %d)' % (*where, top)))
