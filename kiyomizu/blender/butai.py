"""本堂 and 舞台 with the ground below them -> models/butai.glb, models/butai.json (colliders).
The ground is built only as an occluder for the baked shading and to stand the posts on; the page draws its own.
blender -b --python butai.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *

ORG = (183, 0, 40)
G, Hraw = load_ground()
H = lambda x, z: Hraw('h', x, z)

B = Builder(3)
col, dark, rail, patch, hip, irimoya, bracket = B.col, B.dark, B.rail, B.patch, B.hip, B.irimoya, B.bracket
Y = 13.0
# ---------------- 懸造: posts, through-beams with little rain caps, joists
xs = [163.5, 167.25, 171, 175.8, 180.6, 185.4, 190.2, 195, 198.75, 202.5]; zs = [26, 30.5, 35, 39, 43, 47]
has = lambda x, z: z <= 43.1 or 171 <= x <= 195
top = Y - .95
B.kake(xs, zs, top, has, H)
for z in zs:                                                                                    # girders and joists under the floor
    a, b = (163.5, 202.5) if z <= 43.1 else (171, 195)
    B.beam(WOOD, (a - .8, top + .38, z), (b + .8, top + .38, z), .36, .36)
x = 163.2
while x < 203:
    B.beam(WOOD, (x, top + .62, 24.5), (x, top + .62, 47.6 if 170.5 < x < 195.5 else 43.6), .13, .15, seg=1.6); x += .62

# ---------------- floors
def floor(x0, x1, z0, z1, y=Y + .12, m=PLANK):
    B.box(WOOD, x0, x1, y - .28, y - .07, z0, z1)
    nu, nv = max(1, round(x1 - x0)), max(1, round(z1 - z0))
    B.grid(m, lambda u, v: (x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * v), nu, nv, lambda u, v: ((x1 - x0) * u / 2, (z1 - z0) * v / 2), flip=True, smooth=False)
    for a, b in (((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))): B.beam(WOOD, (a[0], y - .1, a[1]), (b[0], y - .1, b[1]), .14, .2)


floor(171, 195, 35, 47.4); floor(163.1, 171, 35, 43.4); floor(195, 202.9, 35, 43.4); floor(163.1, 202.9, 3.6, 35, Y + .2)
B.box(GRAN, 160.5, 205.5, Y - .6, Y - .2, 2.5, 24.5)


for r in ((171, 47.2, 183, 47.2), (183, 47.2, 195, 47.2), (171, 43.2, 171, 47.2), (195, 43.2, 195, 47.2), (163.3, 43.2, 171, 43.2), (195, 43.2, 202.7, 43.2),
          (163.3, 35.5, 163.3, 43.2), (202.7, 35.5, 202.7, 43.2)): rail(*r, Y + .12)

hip(183, 20, Y + 7.3, 21.8, 18.6, Y + 18, 9.5, sag=1.5, lift=1.1, th=.62, nu=40, nv=20, raft=.46, rv=.3)
for s in (-1, 1):
    xe, xi = 183 + s * 23.3, 183 + s * 18.2
    patch((xe, Y + 4.9, 2), (xe, Y + 4.9, 33), (xi, Y + 7, 33), (xi, Y + 7, 2), sag=.2, lift=.5, th=.45, raft=.5, rv=.7)
    irimoya(183 + s * 15.75, 37.6, Y + 5.4, 12.4, 10.6, 3.4, 2.6, sag=.35, lift=.65, th=.45, nu=18, nv=8, raft=.42, rv=.8)
patch((172, Y + 5, 38.2), (194, Y + 5, 38.2), (194, Y + 7.1, 33.2), (172, Y + 7.1, 33.2), sag=.2, lift=.1, th=.45, raft=.46, rv=.8)

# ---------------- hall: columns with 斗拱, doors, hanging lanterns
f = Y + .2; cy = f + 5.55
for i in range(10):
    x = 165 + i * 4
    for z in (5, 22, 28.5, 35):
        B.post(WOOD, x, z, f, cy, .31 if z < 35 else .35, col=dark(), taper=.95); col(x - .35, x + .35, z - .35, z + .35, f - .2, cy)
        B.box(GRAN, x - .48, x + .48, f - .02, f + .07, z - .48, z + .48)
    bracket(x, cy, 35, 0, 1)
for x, s in ((165, -1), (201, 1)):
    for z in (9.25, 13.5, 17.75): B.post(WOOD, x, z, f, cy, .31, col=dark())
    for z in (5, 9.25, 13.5, 17.75, 22, 28.5): bracket(x, cy, z, s, 0)
for z in (22, 28.5, 35):
    for h, w, t in ((4.75, .24, .36), (5.42, .26, .3)): B.beam(WOOD, (164.3, f + h, z), (201.7, f + h, z), w, t, col=dark())
for x in (165, 201):
    for h in (4.75, 5.42): B.beam(WOOD, (x, f + h, 4.5), (x, f + h, 35.6), .24, .32, col=dark())
for z0, z1 in ((34.75, 35.25), (4.75, 5.25)): B.box(WHITE, 164.9, 201.1, cy + .5, cy + 1.3, z0, z1)
for x in (165, 201): B.box(WHITE, x - .2, x + .2, cy + .5, cy + 1.3, 5, 35)
B.box(WOOD, 164, 202, cy + .78, cy + 1.0, 35.85, 36.15, col=dark())                              # 丸桁
B.box(SOFF, 166, 200, f, cy + .8, 6, 21.6, seg=2); col(165, 201, 5, 22, f - .2, cy)
B.box(SOFF, 165, 201, cy - .05, cy + .05, 21.8, 35, seg=2)
for i in range(9):                                                                               # 内陣 front: lattice doors
    x0, x1 = 165.4 + i * 4, 168.6 + i * 4; z = 22
    for h in (.12, 1.5, 3.0, 4.5): B.beam(WOOD, (x0, f + h, z), (x1, f + h, z), .12, .14, col=dark())
    for k in range(13): xx = x0 + (x1 - x0) * k / 12; B.beam(WOOD, (xx, f, z), (xx, f + 4.5, z), .06 if k % 6 else .14, .08, up=(0, 0, 1), col=dark(), seg=1.5)
    for k in range(8): B.beam(WOOD, (x0, f + 1.68 + k * .18, z - .02), (x1, f + 1.68 + k * .18, z - .02), .05, .04, col=dark())
for i in range(9):                                                                               # 釣灯籠 under the front eave and in the 外陣
    for z in (25.2, 36.6):
        x = 167 + i * 4; y = f + 3.75
        B.beam(IRON, (x, y + .5, z), (x, cy + .3, z), .025, .025)
        B.sweep(LAMP, [(x, y, z), (x, y + .36, z)], circle(.17, 6), up=(0, 0, 1))
        B.sweep(IRON, [(x, y - .08, z), (x, y, z)], circle(.22, 6), up=(0, 0, 1)); B.sweep(IRON, [(x, y + .36, z), (x, y + .42, z), (x, y + .56, z)], circle(.3, 6), scale=[1, .9, .12], up=(0, 0, 1))
for s in (-1, 1):                                                                                # side aisles and wing posts
    for k in range(7):
        x, z = 183 + s * 21.3, 5 + k * 4.8; B.post(WOOD, x, z, Y - .2, Y + 4.7, .22, col=dark()); col(x - .22, x + .22, z - .22, z + .22, Y - .5, Y + 4.7)
    a, b = sorted((183 + s * 18, 183 + s * 22)); B.box(WOOD, a, b, Y - .1, Y + .15, 3, 35)
    for z in (37.5, 43):
        for x in (183 + s * 12, 183 + s * 19.5):
            B.post(WOOD, x, z, Y + .12, Y + 4.75, .24, col=dark()); col(x - .24, x + .24, z - .24, z + .24, Y - .2, Y + 4.7)
            bracket(x, Y + 4.7, z, 0, 1)
        B.beam(WOOD, (183 + s * 11.4, Y + 4.3, z), (183 + s * 20.1, Y + 4.3, z), .2, .32, col=dark())
    for x in (183 + s * 12, 183 + s * 19.5): B.beam(WOOD, (x, Y + 4.3, 36), (x, Y + 4.3, 43.8), .2, .32, col=dark())

rnd = random.Random(4)
# a few boulders along the foot of the walls
for i in range(46):
    x, z = rnd.uniform(150, 222), rnd.uniform(36, 84); r = rnd.uniform(.25, .8)
    if Hraw('d', x, z) < 1.2 or abs(H(x + 1, z) - H(x - 1, z)) + abs(H(x, z + 1) - H(x, z - 1)) > 2.4 or any(abs(x - a) < 1.3 and abs(z - b) < 1.3 for a in xs for b in zs): continue
    y = H(x, z); a = rnd.random() * 6.3; off = [(rnd.uniform(.75, 1.15)) for _ in range(63)]
    col(x - r * .95, x + r * .95, z - r * .85, z + r * .85, y - .5, y + r * .72)

    def rock(u, v, x=x, y=y, z=z, r=r, a=a, off=off):
        t, q = u * math.tau, v * math.pi * .62; k = r * off[(round(u * 8) % 8) + 9 * round(v * 6)] if 0 < v else r
        return (x + math.cos(t + a) * math.sin(q) * k * 1.3, y + (math.cos(q) * .75) * k, z + math.sin(t + a) * math.sin(q) * k)
    B.grid(GRAN, rock, 8, 6, lambda u, v: (u * r * 3, v * r * 2), flip=False, col=lambda u, v: (.72, .73, .66))
ground = ground_mesh(G, ORG); bld = B.build('butai', ORG)

if '--fast' in sys.argv: print('skip AO')
else: bake_ao([bld], 3.5)
export('butai', [bld], export_animations=False)
with open(os.path.join(OUT, 'butai.json'), 'w') as f: json.dump({'origin': ORG, 'colliders': COL}, f, separators=(',', ':'))
