"""本堂 and 舞台 with the ground below them -> models/butai.glb, models/butai.json (colliders).
The ground is built only as an occluder for the baked shading and to stand the posts on; the page draws its own.
blender -b --python butai.py"""
import sys, os, json, math, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

sc = reset()
ORG = (183, 0, 40)
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, 'g.json')
    subprocess.run(['node', os.path.join(HERE, 'export_ground.mjs'), p], check=True)
    G = json.load(open(p))


def Hraw(key, x, z):
    fx = min(max(x - G['x0'], 0), G['nx'] - 1.001); fz = min(max(z - G['z0'], 0), G['nz'] - 1.001)
    i, j = int(fx), int(fz); u, v = fx - i, fz - j; k = j * G['nx'] + i; g = G[key]; W = G['nx']
    return (g[k] * (1 - u) + g[k + 1] * u) * (1 - v) + (g[k + W] * (1 - u) + g[k + W + 1] * u) * v


H = lambda x, z: Hraw('h', x, z)

# ---------------- textures
g = noise(1, 90, 2.5, 1.0); lo = noise(2, 4, 2); cr = noise(3, 160, 3, 1.1)
crack = np.clip((cr - .74) * 6, 0, 1)
wood_h = g * .6 - crack * .9
wc = ramp(np.clip(g * .65 + lo * .35, 0, 1), '#5d5044', '#85735f', '#a8957c') * (1 - .55 * crack[..., None])
wood = image('wood', wc); wood_n = image('wood_n', normal_map(wood_h, 3.2), True)

nb = 6; u = np.arange(N) / N * nb; bi = u.astype(int); fu = u - bi; rng = np.random.default_rng(5)
pg = np.empty((N, N)); tone = rng.uniform(.82, 1.06, nb)
for b in range(nb): pg[:, bi == b] = np.roll(g, (rng.integers(N), rng.integers(N)), (0, 1))[:, bi == b]
gap = np.clip((np.minimum(fu, 1 - fu) * N / nb - 2) / 4, 0, 1)[None, :]
pc = ramp(pg * .7 + lo * .3, '#786650', '#9c886c', '#b8a586') * tone[bi][None, :, None] * (.25 + .75 * gap[..., None])
planks = image('planks', np.clip(pc, 0, 1)); planks_n = image('planks_n', normal_map(pg * .5 + gap * 2.2, 2.2), True)

nc = 22; v = np.arange(N) / N * nc; wob = (noise(7, 30, 8) - .5) * .5
saw = (v[:, None] + wob) % 1; fib = noise(8, 200, 14, 1.0); mo = noise(9, 4, 4)
moss = np.clip((mo - .66) * 3, 0, .6)[..., None]
rc = ramp(np.clip(fib * .55 + lo * .25 + (1 - saw) * .25, 0, 1), '#3f342b', '#65564a', '#8d7c6b')
rc = rc * (1 - moss) + ramp(fib, '#4a5230', '#76804c') * moss
hiwada = image('hiwada', rc); hiwada_n = image('hiwada_n', normal_map((1 - saw) * 1.2 + fib * .8, 2.6), True)

sn = noise(12, 40, 40, 1.2)
gr = ramp(sn, '#8b877e', '#a9a59b', '#c0bbb0'); gran = image('granite', gr)

WOOD = material('wood', wood, wood_n)                       # weathered zelkova of the 懸造
DARK = material('wood_dark', wood, wood_n)
PLANK = material('planks', planks, planks_n, rough=.8)
ROOF = material('hiwada', hiwada, hiwada_n, rough=.95, two=True)
GRAN = material('granite', gran, rough=.9)
WHITE = material('plaster', tint=hexc('#e4dccb'), rough=.95)
SOFF = material('soffit', tint=hexc('#5b4b3e'), rough=.9, two=True)
GOLD = material('gold', tint=hexc('#c9a14a'), rough=.4, metal=.85)
IRON = material('iron', tint=hexc('#2a2c2e'), rough=.5, metal=.6)
LAMP = material('lamp', tint=hexc('#f2e4c4'), rough=.7)
GROUND = material('ground', rough=1)

B = Mesh(3)     # the building
COL = []        # colliders [x0,x1,z0,z1,y0,y1]
col = lambda *a: COL.append([round(x, 2) for x in a])
Y = 13.0
dk = (.55, .46, .40)
dark = lambda: tuple(a * b for a, b in zip(dk, B.tone()))   # same timber, darker: no second texture needed

# ---------------- 懸造: posts, through-beams with little rain caps, joists
xs = [163.5, 167.25, 171, 175.8, 180.6, 185.4, 190.2, 195, 198.75, 202.5]; zs = [26, 30.5, 35, 39, 43, 47]
has = lambda x, z: z <= 43.1 or 171 <= x <= 195
top = Y - .95
for x in xs:
    for z in zs:
        y0 = H(x, z)
        if not has(x, z) or y0 > top - .6: continue
        B.post(WOOD, x, z, y0 + .22, top, .36, sides=16, seg=.8, taper=.93)
        B.sweep(GRAN, [(x, y0 - .5, z), (x, y0 + .12, z), (x, y0 + .26, z)], circle(.66, 9), scale=[1.1, 1, .8], up=(0, 0, 1))
        B.box(WOOD, x - .42, x + .42, top - .02, top + .2, z - .42, z + .42)
        col(x - .36, x + .36, z - .36, z + .36, y0 - 1, top)


def runs(vals, ok):
    r = []
    for i, a in enumerate(vals):
        if ok(a):
            if r and r[-1][1] == i - 1: r[-1][1] = i
            else: r.append([i, i])
    return [(vals[a], vals[b]) for a, b in r if b > a]


for lv in range(6):
    yy = top - .85 - lv * 2.1          # the lowest level leaves the front bays high enough to walk under
    for along_x in (True, False):
        y = yy if along_x else yy + .42
        for c in (zs if along_x else xs):
            P = (lambda t, h=0: (t, y + h, c)) if along_x else (lambda t, h=0: (c, y + h, t))
            for a, b in runs(xs if along_x else zs, lambda t: has(*((t, c) if along_x else (c, t))) and H(*((t, c) if along_x else (c, t))) < y - 1.2):
                B.beam(WOOD, P(a - .85), P(b + .85), .22, .40, seg=.8)
                p, q = P(a - .85), P(b + .85); col(p[0] - (not along_x) * .11, q[0] + (not along_x) * .11, p[2] - along_x * .11, q[2] + along_x * .11, y - .2, y + .2)
                for e, s in ((a, -1), (b, 1)):
                    B.beam(WOOD, P(e + s * .42, .225), P(e + s * .95, .225), .36, .05)          # rain cap
                    B.beam(WOOD, P(e + s * .34, .0), P(e + s * .40, .0), .30, .16)              # wedge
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


def rail(ax, az, bx, bz, y=Y + .12):
    L = math.hypot(bx - ax, bz - az); n = max(1, round(L / 1.9)); q = lambda t, h: (ax + (bx - ax) * t, y + h, az + (bz - az) * t)
    for i in range(n + 1):
        e = i in (0, n); r = .085 if e else .05; x, _, z = q(i / n, 0)
        B.post(WOOD, x, z, y, y + (1.18 if e else .95), r, sides=10 if e else 6, seg=.6)
        if e:                                                                                    # 擬宝珠
            pr = [(0, .8), (.05, 1.25), (.09, .75), (.15, 1.15), (.22, .95), (.29, .35), (.33, .04)]
            B.sweep(IRON, [(x, y + 1.18 + h, z) for h, _ in pr], circle(.085, 10), scale=[k for _, k in pr], smooth=True, up=(0, 0, 1))
    for h, w, t in ((1.0, .11, .1), (.62, .07, .08), (.1, .11, .12)): B.beam(WOOD, q(0, h), q(1, h), w, t)
    col(min(ax, bx) - .12, max(ax, bx) + .12, min(az, bz) - .12, max(az, bz) + .12, y - .2, y + 2.4)   # higher than it looks: nobody jumps off the stage


for r in ((171, 47.2, 183, 47.2), (183, 47.2, 195, 47.2), (171, 43.2, 171, 47.2), (195, 43.2, 195, 47.2), (163.3, 43.2, 171, 43.2), (195, 43.2, 202.7, 43.2),
          (163.3, 35.5, 163.3, 43.2), (202.7, 35.5, 202.7, 43.2)): rail(*r)

# ---------------- roofs (same curves as kiyomizu.html, finer and with a layered eave)
def patch(A, Bb, C, D, sag=.3, lift=.3, th=.3, nu=24, nv=12, raft=0, rv=.3):
    A, Bb, C, D = map(V, (A, Bb, C, D)); Le, Lt = (Bb - A).length, (C - D).length; Ls = ((A + Bb) / 2 - (C + D) / 2).length

    def P(u, v, dy=0):
        p = A.lerp(Bb, u).lerp(D.lerp(C, u), v)
        p.y += dy - sag * math.sin(math.pi * v) * (1 - .35 * v) + lift * abs(2 * u - 1) ** 5 * (1 - v) ** 2
        return p
    f = (Bb - A).cross(D - A).y < 0; uv = lambda u, v: ((u - .5) * (Le + (Lt - Le) * v) / 2, v * Ls / 2)
    B.grid(ROOF, P, nu, nv, uv, flip=f, col=lambda u, v: (.94, .93, .92))
    out = ((A + Bb) / 2 - (C + D) / 2); out.y = 0; out.normalize(); n = 4
    for k in range(n):                                                                           # the thick cut edge of the bark, stepping inwards
        y0, y1 = -th * k / n, -th * (k + 1) / n; i0, i1 = -.07 * k, -.07 * k - .02
        B.grid(ROOF, lambda u, v: P(u, 0, y0 + (y1 - y0) * v) + out * (i0 + (i1 - i0) * v), nu, 1, lambda u, v: (u * Le / 2, (k + v) * .11), flip=not f, col=lambda u, v, k=k: (.8 - .12 * k,) * 3)
    B.grid(SOFF, lambda u, v: P(u, .012 + v * .98, -th), nu, nv, uv, flip=not f)
    if raft:                                                                                     # two tiers of rafters
        m = round(Le / raft)
        for i in range(m):
            u = (i + .5) / m
            for v0, v1, dy in ((.02, rv * .55, .1), (.1, rv, .24)):
                B.sweep(WOOD, [P(u, v0 + (v1 - v0) * t, -th - dy) for t in (0, .5, 1)], rect(.09, .12), col=dark())
        for v0, dy in ((.018, .03), (.1, .16)): B.sweep(WOOD, [P(i / nu, v0, -th - dy) for i in range(nu + 1)], rect(.1, .1), col=dark())
    return P


def cap(P, u, v0, v1, w=.34, h=.3, n=8): B.sweep(ROOF, [P(u, v0 + (v1 - v0) * i / n, .1) for i in range(n + 1)], rect(w, h, .09), col=(.7, .68, .66))


def ridge(a, b, w=.6, h=.8):
    a, b = V(a), V(b); up = V((0, h / 2, 0))
    B.beam(ROOF, a + up, b + up, w, h, col=(.72, .7, .68)); B.beam(ROOF, a + up * 2, b + up * 2, w * 1.5, h * .22, col=(.6, .58, .56))
    d = (b - a).normalized()
    for e, s in ((a, -1), (b, 1)):                                                               # 鬼板
        p = e + d * s * .12; B.beam(DARK, p + d * s * -.1, p + d * s * .1, w * 1.9, h * 1.5, col=(.45, .42, .4)); B.beam(DARK, p + up * 2.4 + d * s * -.06, p + up * 2.4 + d * s * .1, w * .9, h * .7, col=(.45, .42, .4))


def hip(cx, cz, y0, ex, ez, y1, ix, **k):
    E = [(cx - ex, y0, cz + ez), (cx + ex, y0, cz + ez), (cx + ex, y0, cz - ez), (cx - ex, y0, cz - ez)]; I = [(cx - ix, y1, cz), (cx + ix, y1, cz), (cx + ix, y1, cz), (cx - ix, y1, cz)]
    for i in range(4): cap(patch(E[i], E[(i + 1) % 4], I[(i + 1) % 4], I[i], **k), 0, 0, 1)
    ridge((cx - ix - .5, y1 - .1, cz), (cx + ix + .5, y1 - .1, cz))


def irimoya(cx, cz, y, w, d, h, a, **k):
    """Hip-and-gable roof whose ridge runs north-south."""
    hw, hd = w / 2, d / 2; h1 = h * a / hd; ov = .4; p = lambda px, py, pz: (cx + pz, y + py, cz + px)
    for q in ((p(-hw, 0, hd), p(hw, 0, hd), p(hw - a, h1, hd - a), p(-hw + a, h1, hd - a)), (p(hw, 0, -hd), p(-hw, 0, -hd), p(-hw + a, h1, -hd + a), p(hw - a, h1, -hd + a)),
              (p(hw, 0, hd), p(hw, 0, -hd), p(hw - a, h1, -hd + a), p(hw - a, h1, hd - a)), (p(-hw, 0, -hd), p(-hw, 0, hd), p(-hw + a, h1, hd - a), p(-hw + a, h1, -hd + a))): cap(patch(*q, **k), 0, 0, 1, .3, .26)
    k2 = {**k, 'sag': k['sag'] * .5, 'lift': .06, 'raft': 0}
    patch(p(-hw + a - ov, h1, hd - a), p(hw - a + ov, h1, hd - a), p(hw - a + ov, h, 0), p(-hw + a - ov, h, 0), **k2)
    patch(p(hw - a + ov, h1, -hd + a), p(-hw + a - ov, h1, -hd + a), p(-hw + a - ov, h, 0), p(hw - a + ov, h, 0), **k2)
    for s in (-1, 1):                                                                            # gable: dark boards, barge boards and 懸魚
        e = s * (hw - a); t = [p(e, h1 - .1, -(hd - a)), p(e, h1 - .1, hd - a), p(e, h - .1, 0)]
        for q in (t, t[::-1]): B.face(SOFF, tuple(B.vert(c, (.55, .5, .46)) for c in q), ((0, 0), (1, 0), (.5, 1)))
        for i in range(-4, 5):
            zz = i / 5 * (hd - a); B.beam(WOOD, p(e + s * .06, h1, zz), p(e + s * .06, h1 + (h - h1) * (1 - abs(i) / 5) - .2, zz), .07, .05, up=(1, 0, 0), col=dark())
        for z2 in (-1, 1): B.beam(WOOD, p(e + s * (ov - .05), h1 - .3, z2 * (hd - a)), p(e + s * (ov - .05), h - .32, 0), .1, .36, col=dark())
        B.beam(WOOD, p(e + s * ov, h - .25, 0), p(e + s * ov, h - 1.15, 0), .34, .1, up=(1, 0, 0), col=dark()); B.beam(GOLD, p(e + s * (ov + .06), h - .6, 0), p(e + s * (ov + .1), h - .6, 0), .14, .14)
    ridge(p(-hw + a - ov, h - .05, 0), p(hw - a + ov, h - .05, 0), .42, .5)


hip(183, 20, Y + 7.3, 21.8, 18.6, Y + 18, 9.5, sag=1.5, lift=1.1, th=.62, nu=40, nv=20, raft=.46, rv=.3)
for s in (-1, 1):
    xe, xi = 183 + s * 23.3, 183 + s * 18.2
    patch((xe, Y + 4.9, 2), (xe, Y + 4.9, 33), (xi, Y + 7, 33), (xi, Y + 7, 2), sag=.2, lift=.5, th=.45, raft=.5, rv=.7)
    irimoya(183 + s * 15.75, 37.6, Y + 5.4, 12.4, 10.6, 3.4, 2.6, sag=.35, lift=.65, th=.45, nu=18, nv=8, raft=.42, rv=.8)
patch((172, Y + 5, 38.2), (194, Y + 5, 38.2), (194, Y + 7.1, 33.2), (172, Y + 7.1, 33.2), sag=.2, lift=.1, th=.45, raft=.46, rv=.8)

# ---------------- hall: columns with 斗拱, doors, hanging lanterns
def bracket(x, y, z, dx, dz):
    """大斗, 肘木 and 巻斗 on top of a column; (dx, dz) points out from the wall."""
    d = dark(); sx, sz = abs(dz), abs(dx)
    B.sweep(WOOD, [(x, y, z), (x, y + .13, z), (x, y + .3, z)], rect(.56, .56), up=(0, 0, 1), scale=[.72, 1, 1], col=d)
    for a, b, h in (((-.75 * sx, -.75 * sz), (.75 * sx, .75 * sz), .4), ((-.2 * dx, -.2 * dz), (1.05 * dx, 1.05 * dz), .4)): B.beam(WOOD, (x + a[0], y + h, z + a[1]), (x + b[0], y + h, z + b[1]), .2, .24, col=d)
    for t, o in ((-.66, 0), (0, 0), (.66, 0), (0, .95)):
        px, pz = x + sx * t + dx * o, z + sz * t + dz * o
        B.sweep(WOOD, [(px, y + .52, pz), (px, y + .6, pz), (px, y + .74, pz)], rect(.32, .32), up=(0, 0, 1), scale=[.72, 1, 1], col=d)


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

# ---------------- ground
T = Mesh(4); nx, nz = G['nx'], G['nz']; P = lambda u, v: (G['x0'] + u * (nx - 1), G['h'][round(v * (nz - 1)) * nx + round(u * (nx - 1))], G['z0'] + v * (nz - 1))
T.grid(GROUND, P, nx - 1, nz - 1, lambda u, v: (u * (nx - 1) / 5, v * (nz - 1) / 5), flip=True)
# a few boulders along the foot of the walls
for i in range(46):
    x, z = T.rnd.uniform(150, 222), T.rnd.uniform(36, 84); r = T.rnd.uniform(.25, .8)
    if Hraw('d', x, z) < 1.2 or abs(H(x + 1, z) - H(x - 1, z)) + abs(H(x, z + 1) - H(x, z - 1)) > 2.4 or any(abs(x - a) < 1.3 and abs(z - b) < 1.3 for a in xs for b in zs): continue
    y = H(x, z); a = T.rnd.random() * 6.3; off = [(T.rnd.uniform(.75, 1.15)) for _ in range(63)]
    col(x - r * .95, x + r * .95, z - r * .85, z + r * .85, y - .5, y + r * .72)

    def rock(u, v, x=x, y=y, z=z, r=r, a=a, off=off):
        t, q = u * math.tau, v * math.pi * .62; k = r * off[(round(u * 8) % 8) + 9 * round(v * 6)] if 0 < v else r
        return (x + math.cos(t + a) * math.sin(q) * k * 1.3, y + (math.cos(q) * .75) * k, z + math.sin(t + a) * math.sin(q) * k)
    B.grid(GRAN, rock, 8, 6, lambda u, v: (u * r * 3, v * r * 2), flip=False, col=lambda u, v: (.72, .73, .66))
ground = T.build('ground', ORG); bld = B.build('butai', ORG)

if '--fast' in sys.argv: print('skip AO')
else: bake_ao([bld, ground], 3.5)
export('butai', [bld], export_animations=False)
with open(os.path.join(OUT, 'butai.json'), 'w') as f: json.dump({'origin': ORG, 'colliders': COL}, f, separators=(',', ':'))
