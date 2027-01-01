"""Textures, materials and building parts shared by butai.py, precinct.py and town.py. Importing it starts a fresh scene."""
import json, subprocess, sys, tempfile
from common import *

sc = reset()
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
# 本瓦葺: rows of round cover tiles with flat ones between, 2 m a tile of texture
TILE_W = 2 / 7
tu = np.arange(N) / N * 7 % 1; tv = np.arange(N) / N * 7; roll = np.sqrt(np.clip(1 - ((tu - .5) / .24) ** 2, 0, 1)); lap = tv % 1
th_ = roll[None, :] * 9 + (1 - lap[:, None]) * (1.2 + 1.6 * (roll[None, :] == 0)) + noise(41, 60, 60) * .5
tt_ = np.random.default_rng(43).uniform(.8, 1.08, (7, 14)); tcell = tt_[tv.astype(int)[:, None], ((np.arange(N) / N * 14).astype(int))[None, :]]
tc = ramp(np.clip(roll[None, :] * .45 + lo * .4 + .15 * sn, 0, 1), '#34373c', '#50545a', '#74787d') * tcell[..., None] * (1 - .5 * np.exp(-(lap[:, None] / .07) ** 2))[..., None] * (1 - .45 * np.exp(-((np.abs(tu - .5) - .26) / .05) ** 2))[None, :, None]
TILE = material('tile', image('tile', np.clip(tc, 0, 1)), image('tile_n', normal_map(th_, .5), True), rough=.6, two=True)
VERM = material('verm', tint=hexc('#c64e30'), rough=.65)
SHOP = material('shop', tint=hexc('#8a6a4c'), rough=.9)     # lit from inside at night


def SQ(w, h): return [(w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)]


def load_ground(*region):
    """Heights of kiyomizu.html (x0, z0, nx, nz; default: round the stage) -> dict with h, d and a lookup."""
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 'g.json'); subprocess.run(['node', os.path.join(HERE, 'export_ground.mjs'), p, *map(str, region)], check=True)
        with open(p) as f: G = json.load(f)

    def at(key, x, z):
        fx = min(max(x - G['x0'], 0), G['nx'] - 1.001); fz = min(max(z - G['z0'], 0), G['nz'] - 1.001)
        i, j = int(fx), int(fz); u, v = fx - i, fz - j; W = G['nx']; k = j * W + i; g = G[key]
        return (g[k] * (1 - u) + g[k + 1] * u) * (1 - v) + (g[k + W] * (1 - u) + g[k + W + 1] * u) * v
    return G, at


def ground_mesh(G, origin=(0, 0, 0)):
    """Only an occluder for the baked shading; the page draws its own ground."""
    T = Mesh(4); nx, nz = G['nx'], G['nz']
    T.grid(GROUND, lambda u, v: (G['x0'] + u * (nx - 1), G['h'][round(v * (nz - 1)) * nx + round(u * (nx - 1))], G['z0'] + v * (nz - 1)), nx - 1, nz - 1, lambda u, v: (u, v), flip=True)
    return T.build('ground', origin)


def runs(vals, ok):
    r = []
    for i, a in enumerate(vals):
        if ok(a):
            if r and r[-1][1] == i - 1: r[-1][1] = i
            else: r.append([i, i])
    return [(vals[a], vals[b]) for a, b in r if b > a]


COL = []        # colliders [x0,x1,z0,z1,y0,y1]
DECK = []       # raised floors to walk on [x0,x1,z0,z1,y]


class Builder(Mesh):
    wood, roof = WOOD, ROOF         # what posts, brackets and rafters / the roof are made of

    lite = False                    # square-cut timber without chamfers, for everything but the 本堂

    def sq(s, w, h): return SQ(w, h) if s.lite else rect(w, h)

    def beam(s, m, a, b, w, h, seg=1.0, **k):
        if not s.lite: return super().beam(m, a, b, w, h, seg, **k)
        a, b = V(a), V(b); n = max(1, round((b - a).length / (seg * 1.8))); s.sweep(m, [a.lerp(b, i / n) for i in range(n + 1)], SQ(w, h), **k)

    def col(s, *a): COL.append([round(x, 2) for x in a])

    def deck(s, *a): DECK.append([round(x, 2) for x in a])

    def dark(s):
        """Tone for the structure: the weathered timber goes darker, the vermilion keeps its colour."""
        return s.tone(.1) if s.wood is VERM else tuple(a * b for a, b in zip((.55, .46, .40), s.tone()))

    def bar(s, m, a, b, w, h, col=None, **k):
        """Plain four-sided bar for lattices and other small work."""
        s.sweep(m, [a, b], SQ(w, h), col=col or s.dark(), **k)

    def rail(s, ax, az, bx, bz, y, h=1.0):
        L = math.hypot(bx - ax, bz - az); n = max(1, round(L / 1.9)); q = lambda t, h: (ax + (bx - ax) * t, y + h, az + (bz - az) * t)
        for i in range(n + 1):
            e = i in (0, n); r = .085 if e else .05; x, _, z = q(i / n, 0)
            s.post(s.wood, x, z, y, y + (h + .18 if e else h - .05), r, sides=10 if e else 6, seg=.6, col=s.dark() if s.wood is VERM else None)
            if e:                                                                                    # 擬宝珠
                pr = [(0, .8), (.05, 1.25), (.09, .75), (.15, 1.15), (.22, .95), (.29, .35), (.33, .04)]
                s.sweep(IRON, [(x, y + h + .18 + k, z) for k, _ in pr], circle(.085, 10), scale=[k for _, k in pr], smooth=True, up=(0, 0, 1))
        for k, w, t in ((h, .11, .1), (.62 * h, .07, .08), (.1, .11, .12)): s.beam(s.wood, q(0, k), q(1, k), w, t, col=s.dark() if s.wood is VERM else None)
        s.col(min(ax, bx) - .12, max(ax, bx) + .12, min(az, bz) - .12, max(az, bz) + .12, y - .2, y + 2.4)   # higher than it looks: nobody jumps off the stage

    # ---------------- roofs (same curves as kiyomizu.html, finer and with a layered eave)
    def patch(s, A, Bb, C, D, sag=.3, lift=.3, th=.3, nu=24, nv=12, raft=0, rv=.3, fine=True):
        A, Bb, C, D = map(V, (A, Bb, C, D)); Le, Lt = (Bb - A).length, (C - D).length; Ls = ((A + Bb) / 2 - (C + D) / 2).length

        def P(u, v, dy=0):
            p = A.lerp(Bb, u).lerp(D.lerp(C, u), v)
            p.y += dy - sag * math.sin(math.pi * v) * (1 - .35 * v) + lift * abs(2 * u - 1) ** 5 * (1 - v) ** 2
            return p
        f = (Bb - A).cross(D - A).y < 0; uv = lambda u, v: ((u - .5) * (Le + (Lt - Le) * v) / 2, v * Ls / 2)
        s.grid(s.roof, P, nu, nv, uv, flip=f, col=lambda u, v: (.94, .93, .92))
        out = ((A + Bb) / 2 - (C + D) / 2); out.y = 0; out.normalize(); n = 4
        for k in range(n):                                                                           # the thick cut edge of the bark, stepping inwards
            y0, y1 = -th * k / n, -th * (k + 1) / n; i0, i1 = -.07 * k, -.07 * k - .02
            s.grid(s.roof, lambda u, v: P(u, 0, y0 + (y1 - y0) * v) + out * (i0 + (i1 - i0) * v), nu, 1, lambda u, v: (u * Le / 2, (k + v) * .11), flip=not f, col=lambda u, v, k=k: (.8 - .12 * k,) * 3)
        s.grid(SOFF, lambda u, v: P(u, .012 + v * .98, -th), nu, nv, uv, flip=not f)
        if raft:                                                                                     # two tiers of rafters
            m = round(Le / raft)
            for i in range(m):
                u = (i + .5) / m
                for v0, v1, dy in ((.02, rv * .55, .1), (.1, rv, .24)):
                    s.sweep(s.wood, [P(u, v0 + (v1 - v0) * t, -th - dy) for t in ((0, 1) if s.lite else (0, .5, 1))], s.sq(.09, .12), col=s.dark())
            for v0, dy in ((.018, .03), (.1, .16)): s.sweep(s.wood, [P(i / nu, v0, -th - dy) for i in range(nu + 1)], s.sq(.1, .1), col=s.dark())
        if s.roof is TILE and fine:                                                                  # 軒丸瓦: the round ends of the cover tiles
            for i in range(round(Le / TILE_W)):
                u = ((i + .5) * TILE_W + (Le % TILE_W) / 2) / Le; p = P(min(1, u), 0, .02); s.sweep(TILE, [p - out * .08, p + out * .035], circle(.075, 6), col=(.75,) * 3)
        return P


    def cap(s, P, u, v0, v1, w=.34, h=.3, n=8): s.sweep(s.roof, [P(u, v0 + (v1 - v0) * i / n, .1) for i in range(n + 1)], rect(w, h, .09), col=(.7, .68, .66))


    def ridge(s, a, b, w=.6, h=.8):
        a, b = V(a), V(b); up = V((0, h / 2, 0))
        s.beam(s.roof, a + up, b + up, w, h, col=(.72, .7, .68)); s.beam(s.roof, a + up * 2, b + up * 2, w * 1.5, h * .22, col=(.6, .58, .56))
        d = (b - a).normalized()
        for e, sg in ((a, -1), (b, 1)):                                                               # 鬼板
            p = e + d * sg * .12; s.beam(s.wood, p + d * sg * -.1, p + d * sg * .1, w * 1.9, h * 1.5, col=(.45, .42, .4)); s.beam(s.wood, p + up * 2.4 + d * sg * -.06, p + up * 2.4 + d * sg * .1, w * .9, h * .7, col=(.45, .42, .4))


    def hip(s, cx, cz, y0, ex, ez, y1, ix, iz=0, **k):
        E, I = ([(cx + a * p, y, cz + b * q) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for p, q, y in ((ex, ez, y0), (ix, iz, y1)))
        for i in range(4): s.cap(s.patch(E[i], E[(i + 1) % 4], I[(i + 1) % 4], I[i], **k), 0, 0, 1, *((.34, .3) if ex > 12 else (.24, .22)))
        if ix > 0 and iz == 0: s.ridge((cx - ix - .5, y1 - .1, cz), (cx + ix + .5, y1 - .1, cz), *((.6, .8) if ex > 12 else (.4, .5)))
        if iz > 0 and ix == 0: s.ridge((cx, y1 - .1, cz - iz - .5), (cx, y1 - .1, cz + iz + .5), .4, .5)


    def irimoya(s, cx, cz, y, w, d, h, a, az=True, **k):
        """Hip-and-gable roof; w along the ridge, which runs north-south when az."""
        hw, hd = w / 2, d / 2; h1 = h * a / hd; ov = .4; p = lambda px, py, pz: (cx + pz, y + py, cz + px) if az else (cx + px, y + py, cz + pz)
        for q in ((p(-hw, 0, hd), p(hw, 0, hd), p(hw - a, h1, hd - a), p(-hw + a, h1, hd - a)), (p(hw, 0, -hd), p(-hw, 0, -hd), p(-hw + a, h1, -hd + a), p(hw - a, h1, -hd + a)),
                  (p(hw, 0, hd), p(hw, 0, -hd), p(hw - a, h1, -hd + a), p(hw - a, h1, hd - a)), (p(-hw, 0, -hd), p(-hw, 0, hd), p(-hw + a, h1, hd - a), p(-hw + a, h1, -hd + a))): s.cap(s.patch(*q, **k), 0, 0, 1, .3, .26)
        k2 = {**k, 'sag': k['sag'] * .5, 'lift': .06, 'raft': 0}
        s.patch(p(-hw + a - ov, h1, hd - a), p(hw - a + ov, h1, hd - a), p(hw - a + ov, h, 0), p(-hw + a - ov, h, 0), **k2)
        s.patch(p(hw - a + ov, h1, -hd + a), p(-hw + a - ov, h1, -hd + a), p(-hw + a - ov, h, 0), p(hw - a + ov, h, 0), **k2)
        for sg in (-1, 1):                                                                            # gable: dark boards, barge boards and 懸魚
            e = sg * (hw - a); t = [p(e, h1 - .1, -(hd - a)), p(e, h1 - .1, hd - a), p(e, h - .1, 0)]
            for q in (t, t[::-1]): s.face(SOFF, tuple(s.vert(c, (.55, .5, .46)) for c in q), ((0, 0), (1, 0), (.5, 1)))
            for i in range(-4, 5):
                zz = i / 5 * (hd - a); s.beam(s.wood, p(e + sg * .06, h1, zz), p(e + sg * .06, h1 + (h - h1) * (1 - abs(i) / 5) - .2, zz), .07, .05, up=(1, 0, 0) if az else (0, 0, 1), col=s.dark())
            for z2 in (-1, 1): s.beam(s.wood, p(e + sg * (ov - .05), h1 - .3, z2 * (hd - a)), p(e + sg * (ov - .05), h - .32, 0), .1, .36, col=s.dark())
            s.beam(s.wood, p(e + sg * ov, h - .25, 0), p(e + sg * ov, h - 1.15, 0), .34, .1, up=(1, 0, 0) if az else (0, 0, 1), col=s.dark()); s.beam(GOLD, p(e + sg * (ov + .06), h - .6, 0), p(e + sg * (ov + .1), h - .6, 0), .14, .14)
        s.ridge(p(-hw + a - ov, h - .05, 0), p(hw - a + ov, h - .05, 0), .42, .5)

    def bracket(s, x, y, z, dx, dz):
        """大斗, 肘木 and 巻斗 on top of a column; (dx, dz) points out from the wall."""
        d = s.dark(); sx, sz = abs(dz), abs(dx)
        s.sweep(s.wood, [(x, y, z), (x, y + .13, z), (x, y + .3, z)], s.sq(.56, .56), up=(0, 0, 1), scale=[.72, 1, 1], col=d)
        for a, b, h in (((-.75 * sx, -.75 * sz), (.75 * sx, .75 * sz), .4), ((-.2 * dx, -.2 * dz), (1.05 * dx, 1.05 * dz), .4)): s.beam(s.wood, (x + a[0], y + h, z + a[1]), (x + b[0], y + h, z + b[1]), .2, .24, col=d)
        for t, o in ((-.66, 0), (0, 0), (.66, 0), (0, .95)):
            px, pz = x + sx * t + dx * o, z + sz * t + dz * o
            s.sweep(s.wood, [(px, y + .52, pz), (px, y + .6, pz), (px, y + .74, pz)], s.sq(.32, .32), up=(0, 0, 1), scale=[.72, 1, 1], col=d)

    def kake(s, xs, zs, top, has, H, rad=.36):
        """懸造: posts on stones, through-beams with rain caps at their ends; has(x, z) = is there a post."""
        for x in xs:
            for z in zs:
                y0 = H(x, z)
                if not has(x, z) or y0 > top - .6: continue
                s.post(WOOD, x, z, y0 + .22, top, rad, sides=16, seg=.8, taper=.93)
                s.sweep(GRAN, [(x, y0 - .5, z), (x, y0 + .12, z), (x, y0 + .26, z)], circle(rad + .3, 9), scale=[1.1, 1, .8], up=(0, 0, 1))
                s.box(WOOD, x - .42, x + .42, top - .02, top + .2, z - .42, z + .42)
                s.col(x - .36, x + .36, z - .36, z + .36, y0 - 1, top)
        for lv in range(6):
            yy = top - .85 - lv * 2.1          # the lowest level leaves the front bays high enough to walk under
            for along_x in (True, False):
                y = yy if along_x else yy + .42
                for c in (zs if along_x else xs):
                    P = (lambda t, h=0: (t, y + h, c)) if along_x else (lambda t, h=0: (c, y + h, t))
                    for a, b in runs(xs if along_x else zs, lambda t: has(*((t, c) if along_x else (c, t))) and H(*((t, c) if along_x else (c, t))) < y - 1.2):
                        s.beam(WOOD, P(a - .85), P(b + .85), .22, .40, seg=.8)
                        p, q = P(a - .85), P(b + .85); s.col(p[0] - (not along_x) * .11, q[0] + (not along_x) * .11, p[2] - along_x * .11, q[2] + along_x * .11, y - .2, y + .2)
                        for e, sg in ((a, -1), (b, 1)):
                            s.beam(WOOD, P(e + sg * .42, .225), P(e + sg * .95, .225), .36, .05)          # rain cap
                            s.beam(WOOD, P(e + sg * .34, .0), P(e + sg * .40, .0), .30, .16)              # wedge
