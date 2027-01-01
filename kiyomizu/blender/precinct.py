"""Every building of the precinct except the 本堂, and the 八坂の塔 -> models/precinct.glb, models/precinct.json (colliders, floors).
Positions and sizes follow the site plan of kiyomizu.html. Timber, bark and stone textures come from butai.glb at run time, so only tile is stored here.
blender -b --python precinct.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *

G, at = load_ground(-60, -125, 323, 316)
H = lambda x, z: at('h', x, z)
OBS = []
RED = (1, 1, 1)


def new(seed, wood=VERM, roof=TILE):
    b = Builder(seed); b.lite = True; b.wood, b.roof = wood, roof
    return b


def done(b, name, x, y, z): OBS.append(b.build(name, (x, y, z)))


def stone_base(b, x0, x1, z0, z1, y0, y1):
    """Kerb of dressed blocks round a paved floor."""
    b.box(GRAN, x0 + .1, x1 - .1, y0 - .4, y1 - .02, z0 + .1, z1 - .1, col=(.8,) * 3); b.deck(x0, x1, z0, z1, y1)
    for (ax, az), (bx, bz) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        L = math.hypot(bx - ax, bz - az); n = max(1, round(L / 1.5)); q = lambda t, h: (ax + (bx - ax) * t, h, az + (bz - az) * t)
        for i in range(n): b.beam(GRAN, q((i + .006) / n, (y0 + y1) / 2 - .25), q((i + .994) / n, (y0 + y1) / 2 - .25), .24, y1 - y0 + .2, seg=3)
        b.beam(GRAN, q(-.2 / L, y1 - .07), q(1 + .2 / L, y1 - .07), .44, .16, seg=2)


def steps(b, c, out, w, y0, y1, run=.34):
    """Flight of stone steps down from c (x, z at the top edge) in direction out."""
    n = max(1, math.ceil((y1 - y0) / .22)); sx, sz = abs(out[1]), abs(out[0])
    for i in range(1, n):
        y = y1 - (y1 - y0) * i / n; cx, cz = c[0] + out[0] * (i - .5) * run, c[1] + out[1] * (i - .5) * run
        hx, hz = sx * w / 2 + sz * run * .55, sz * w / 2 + sx * run * .55; b.box(GRAN, cx - hx, cx + hx, y0 - .3, y, cz - hz, cz + hz); b.deck(cx - hx, cx + hx, cz - hz, cz + hz, y)


def bay(b, p, q, n, y0, y1, kind, panel=WHITE):
    """One bay of a wall from p to q (x, z), n = outward normal; door, window, lattice or plain."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); dx, dz = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    P = lambda u, h, o=0: (p[0] + dx * u + n[0] * o, y0 + h, p[1] + dz * u + n[1] * o); h1 = y1 - y0; wood = b.wood is not VERM
    panel_ = lambda m, u0, u1, a, c, o, t=.08, col=None: b.sweep(m, [P(u0, (a + c) / 2, o), P(u1, (a + c) / 2, o)], SQ(t, c - a), col=col)
    if kind == 'plain':
        panel_(panel, 0, L, 0, h1, 0, .12, col=b.dark() if panel is WOOD else None); b.bar(b.wood, P(0, h1 * .3, .07), P(L, h1 * .3, .07), .1, .14)
    elif kind == 'window':                                                                        # 連子窓
        panel_(panel, 0, L, 0, h1, 0, .1, col=b.dark() if panel is WOOD else None); a, c = h1 * .36, h1 * .82; u0, u1 = L * .16, L * .84
        panel_(SOFF, u0, u1, a, c, .06, .04, (.5, .5, .48))
        for h in (a, c): b.bar(b.wood, P(u0 - .1, h, .1), P(u1 + .1, h, .1), .12, .12)
        for u in (u0, u1): b.bar(b.wood, P(u, a, .1), P(u, c, .1), .12, .1, up=(0, 0, 1))
        k = round((u1 - u0) / .13)
        for i in range(1, k): u = u0 + (u1 - u0) * i / k; b.sweep(b.wood if wood else GREEN, [P(u, a, .1), P(u, c, .1)], SQ(.06, .06), up=(0, 0, 1), col=b.dark())
        b.bar(b.wood, P(0, h1 * .3, .07), P(L, h1 * .3, .07), .1, .12)
    elif kind == 'lattice':                                                                       # 蔀戸
        panel_(SOFF, 0, L, 0, h1, 0, .06, (.55, .5, .45)); k = max(4, round(L / .2)); r = round(h1 / .2)
        for i in range(k + 1): b.bar(b.wood, P(L * i / k, 0, .06), P(L * i / k, h1, .06), .035 if 0 < i < k else .12, .05, up=(0, 0, 1))
        for i in range(r + 1): b.bar(b.wood, P(0, h1 * i / r, .07), P(L, h1 * i / r, .07), .05, .035 if i % (r // 2 or 1) else .11)
    else:                                                                                         # 桟唐戸: two leaves with panels and gilt fittings
        for s0 in (0, 1):
            u0, u1 = L / 2 * s0 + .03, L / 2 * (s0 + 1) - .03; panel_(b.wood, u0, u1, .1, h1 - .05, 0, .06, tuple(a * .62 for a in b.dark()))
            for u in (u0 + .06, (u0 + u1) / 2, u1 - .06): b.bar(b.wood, P(u, .1, .05), P(u, h1 - .05, .05), .1, .06, up=(0, 0, 1))
            for h in (.16, h1 * .36, h1 * .48, h1 * .78, h1 - .12): b.bar(b.wood, P(u0, h, .055), P(u1, h, .055), .06, .1)
            for h in (.2, h1 * .42, h1 - .16): b.sweep(GOLD, [P(u1 - .2 if s0 == 0 else u0, h, .09), P(u1 if s0 == 0 else u0 + .2, h, .09)], SQ(.02, .07))
        b.bar(b.wood, P(0, .05, .06), P(L, .05, .06), .22, .12)


GREEN = material('green', tint=hexc('#3f6b52'), rough=.8)


def walls(b, x, z, hx, hz, y, h, nx, nz, pr, kinds, panel=WHITE, brackets=True, band=True):
    """Columns with beams and brackets round a rectangle, and the bays between. kinds[k](i, n) -> kind; k: 0 south, 1 east, 2 north, 3 west."""
    sides = (((-hx, hz), (hx, hz), (0, 1), nx), ((hx, hz), (hx, -hz), (1, 0), nz), ((hx, -hz), (-hx, -hz), (0, -1), nx), ((-hx, -hz), (-hx, hz), (-1, 0), nz))
    for k, (a, c, n, m) in enumerate(sides):
        q = lambda t: (x + a[0] + (c[0] - a[0]) * t, z + a[1] + (c[1] - a[1]) * t)
        for i in range(m):
            px, pz = q(i / m); b.post(b.wood, px, pz, y, y + h, pr, sides=12, seg=1.3, col=b.dark(), taper=.95); b.box(GRAN, px - pr * 1.5, px + pr * 1.5, y - .02, y + .07, pz - pr * 1.5, pz + pr * 1.5)
            if brackets: b.bracket(px, y + h, pz, *n)
            L = math.hypot(c[0] - a[0], c[1] - a[1]) / m; e = pr * .9 / L / m; kd = kinds[k](i, m)
            if kd: bay(b, q(i / m + e), q((i + 1) / m - e), n, y + .08, y + h - .55, kd, panel)
        A, C = q(0), q(1); P = lambda p, hh, o: (p[0] + n[0] * o, y + hh, p[1] + n[1] * o)
        for hh, w, t in ((h - .44, .2, .24), (h - .08, .24, .2)): b.beam(b.wood, P(A, hh, .03), P(C, hh, .03), w, t, seg=1.6, col=b.dark())
        if brackets:
            if band: b.beam(WHITE, P(A, h + .5, 0), P(C, h + .5, 0), .1, .95, seg=1.6)
            b.beam(b.wood, P(A, h + .84, .95), P(C, h + .84, .95), .17, .2, seg=2, col=b.dark())


def hall(name, x, z, y, w, d, h=4, wood=VERM, panel=WHITE, door='door', roof=TILE, fs=1, az=False, base=.7, eave=1.9, rh=None, typ='irimoya', kohai=0, veranda=False, inset=None, small=False, into=None):
    """A temple hall. w along the ridge (north-south when az), fs = which long side is the front (+1 south / east)."""
    b = into or new(len(OBS) + 20, wood, roof); b.wood, b.roof = wood, roof; hx, hz = (d / 2, w / 2) if az else (w / 2, d / 2); f = y + base; rh = rh or h * .95
    stone_base(b, x - hx - 1.2, x + hx + 1.2, z - hz - 1.2, z + hz + 1.2, y, f)
    out = (fs, 0) if az else (0, fs); v = (hx if az else hz); steps(b, (x + out[0] * (v + 1.2), z + out[1] * (v + 1.2)), out, 3.4, y, f)
    front = 1 if az and fs > 0 else 3 if az else 0 if fs > 0 else 2; nu, nv = max(3, round(w / 3)), max(2, round(d / 3.2)); nx, nz = (nv, nu) if az else (nu, nv)
    mid = lambda i, n: abs(i - (n - 1) / 2) < (1 if n > 3 else .6)
    kinds = [(lambda i, n: door if n > 3 and 0 < i < n - 1 or mid(i, n) else 'window') if k == front else (lambda i, n: 'plain') if k == (front + 2) % 4 else (lambda i, n: 'door' if i == n - 1 and n > 2 and door == 'door' else 'window' if i % 2 == 0 else 'plain') for k in range(4)]
    walls(b, x, z, hx, hz, f, h, nx, nz, min(.24, .12 + h * .025), kinds, panel, brackets=not small); b.col(x - hx, x + hx, z - hz, z + hz, y, f + h + 2)
    if veranda:
        for a, c in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1))):
            o = .55; p = [(x + e[0] * (hx + o), z + e[1] * (hz + o)) for e in (a, c)]; b.beam(WOOD, (p[0][0], f + .2, p[0][1]), (p[1][0], f + .2, p[1][1]), 1.1, .12, seg=1.5)
    k = .55 if small else 1.0; ry = f + h + (.15 if small else .75); th = .42 if roof is ROOF else .2
    rk = dict(sag=.45, lift=.55, th=th, nu=16, nv=9, raft=.42, rv=min(.9, (eave + .6) / max(2, (d / 2 + eave))), fine=False)
    if small: rk['lift'] = .25
    if typ == 'hip':
        r = w * .25; ex, ez = hx + eave, hz + eave; b.hip(x, z, ry, ex, ez, ry + rh, 0 if az else r, r if az else 0, **{**rk, 'fine': True})
    else: b.irimoya(x, z, ry, w + eave * 2, d + eave * 2, rh, inset or (d / 2 + eave) * .42, az=az, **{**rk, 'fine': True})
    if kohai:                                                                                    # 向拝: the porch over the steps
        D = v + eave; P = lambda u, hh, o: (x + out[0] * o + abs(out[1]) * u, f + hh, z + out[1] * o + abs(out[0]) * u)
        for s in (-1, 1):
            px, _, pz = P(s * kohai / 2, 0, D + 1.9); b.beam(b.wood, (px, y, pz), (px, f + h - .55, pz), .3, .3, up=(0, 0, 1), col=b.dark()); b.box(GRAN, px - .36, px + .36, y - .2, y + .22, pz - .36, pz + .36)
            b.col(px - .2, px + .2, pz - .2, pz + .2, y - .5, f + h); b.beam(b.wood, P(s * kohai / 2, h - .8, D + 1.9), P(s * kohai / 2, h - .25, v), .2, .3, col=b.dark())
        b.sweep(b.wood, [P(u * kohai / 2, h - .78 + .16 * (1 - u * u), D + 1.9) for u in (-1.25, -.6, 0, .6, 1.25)], rect(.24, .36), col=b.dark())
        for s in (-1, 1): b.sweep(GOLD, [P(s * kohai * .625, h - .84, D + 1.9), P(s * (kohai * .625 + .03), h - .84, D + 1.9)], SQ(.2, .3))
        e = P(-kohai / 2 - .8, h - .38, D + 2.5), P(kohai / 2 + .8, h - .38, D + 2.5), P(kohai / 2 + .8, h + .75, D - 1.2), P(-kohai / 2 - .8, h + .75, D - 1.2)
        b.patch(*e, sag=.12, lift=.28, th=th, nu=10, nv=5, raft=.42, rv=.8, fine=True)
    if not into: done(b, name, x, y, z)
    return b


def pagoda(name, x, z, y, n=3, s=1.0, w0=8.4, wood=VERM, panel=WHITE, roof=TILE, taper=.86, plain=False):
    b = new(len(OBS) + 20, wood, roof); w, yy = w0 * s, y + .9 * s; hw = w / 2; stone_base(b, x - hw - 1.4 * s, x + hw + 1.4 * s, z - hw - 1.4 * s, z + hw + 1.4 * s, y, yy)
    steps(b, (x, z + hw + 1.4 * s), (0, 1), 2.6 * s, y, yy, .3); b.col(x - hw, x + hw, z - hw, z + hw, y, y + 20)
    for i in range(n):
        hw = w / 2; hh = (4.3 if i == 0 else 2.9) * s; small = s < .7; k = lambda j, m: 'door' if j == 1 else 'window'
        walls(b, x, z, hw, hw, yy, hh, 3, 3, .2 * s, [k] * 4, panel, brackets=not (small or plain))
        if small: b.box(WHITE, x - hw, x + hw, yy + hh, yy + hh + .35, z - hw, z + hw)
        if i:
            e = hw + .85 * s
            for a, c, p, q in ((-e, e, e, e), (e, e, e, -e), (e, -e, -e, -e), (-e, -e, -e, e)):
                for h, t in ((.72 * s, .09), (.42 * s, .06), (.06, .14)): b.bar(b.wood, (x + a, yy + h, z + c), (x + p, yy + h, z + q), t * max(.7, s), t * max(.7, s))
                for j in range(6): t = j / 5; b.bar(b.wood, (x + a + (p - a) * t, yy, z + c + (q - c) * t), (x + a + (p - a) * t, yy + .78 * s, z + c + (q - c) * t), .08, .08, up=(0, 0, 1))
            b.box(b.wood, x - e, x + e, yy - .16 * s, yy, z - e, z + e, col=b.dark())
        last = i == n - 1; ey = yy + hh + (.8 if not small else .3) * (s if small else 1); ex = hw + 3.3 * s * (1 - .05 * i); w2 = w * taper; top = 0 if last else w2 / 2 + .25; rise = (3.2 if last else 1.75) * s
        b.hip(x, z, ey, ex, ex, ey + rise, top, top, sag=.35 * s, lift=.8 * s, th=(.4 if roof is ROOF else .22) * max(.7, s), nu=14, nv=7, raft=.9 if plain else .42, rv=.72, fine=not (small or plain))
        for sx in (-1, 1):                                                                       # wind bells under the corners
            for sz in (-1, 1): b.sweep(BRONZE, [(x + sx * (ex - .25), ey + .5 * s, z + sz * (ex - .25)), (x + sx * (ex - .25), ey + .12 * s, z + sz * (ex - .25))], circle(.1 * s, 6), scale=[.7, 1.2], up=(0, 0, 1))
        yy = ey + (3.2 if last else 1.3) * s; w = w2
    # 相輪: base, nine rings, flames and the jewel
    ring = lambda r, h, t: b.sweep(BRONZE, [(x + math.cos(a / 14 * math.tau) * r, yy + h, z + math.sin(a / 14 * math.tau) * r) for a in range(15)], SQ(t, t * 1.4), caps=False, col=(1, 1, 1))
    b.box(BRONZE, x - .62 * s, x + .62 * s, yy - .15, yy + .45 * s, z - .62 * s, z + .62 * s, col=(1, 1, 1)); b.sweep(BRONZE, [(x, yy + .45 * s + .55 * s * t, z) for t in (0, .3, .6, .85, 1)], circle(.5 * s, 12), scale=[1, .95, .75, .45, .12], up=(0, 0, 1), smooth=True, col=(1, 1, 1))
    b.sweep(BRONZE, [(x, yy, z), (x, yy + 8.6 * s, z)], circle(.085 * s, 8), up=(0, 0, 1), smooth=True, col=(1, 1, 1))
    for j in range(9):
        r = (.66 - .032 * j) * s; h = (1.55 + j * .6) * s; ring(r, h, .09 * s)
        for a in range(4): t = a * math.pi / 2; b.bar(BRONZE, (x, yy + h, z), (x + math.cos(t) * r, yy + h, z + math.sin(t) * r), .04 * s, .05 * s, col=(1, 1, 1))
    for a in range(4):
        t = a * math.pi / 2; c, e = math.cos(t), math.sin(t)
        for u, v0, v1 in ((.5, 7.1, 7.7), (.38, 7.5, 8.2), (.22, 7.9, 8.5)): b.bar(BRONZE, (x, yy + v0 * s, z), (x + c * u * s, yy + v1 * s, z + e * u * s), .03 * s, .12 * s, col=(1, 1, 1))
    b.sweep(GOLD, [(x, yy + (8.5 + .5 * t) * s, z) for t in (0, .25, .5, .8, 1)], circle(.17 * s, 10), scale=[.3, .95, 1, .5, .04], up=(0, 0, 1), smooth=True)
    done(b, name, x, y, z)


BRONZE = material('bronze', tint=hexc('#5f6a58'), rough=.5, metal=.6)


def gate(b, x, z, y, base, us, vs, h, pr, hole, bars=True):
    """Ground floor of a gate that is walked through from west to east: columns at z + us, x + vs, closed bays outside |z| < hole."""
    f = y + base; w, d = us[-1], vs[-1]; stone_base(b, x - d - .9, x + d + .9, z - w - 1, z + w + 1, y, f)
    for u in us:
        for v in vs:
            b.post(b.wood, x + v, z + u, f, f + h, pr, col=b.dark(), sides=14); b.box(GRAN, x + v - pr * 1.6, x + v + pr * 1.6, f - .02, f + .09, z + u - pr * 1.6, z + u + pr * 1.6)
            b.col(x + v - pr, x + v + pr, z + u - pr, z + u + pr, y, f + h)
        b.bracket(x - d, f + h, z + u, -1, 0); b.bracket(x + d, f + h, z + u, 1, 0)
    for v in vs:
        for s in (-1, 1): b.bracket(x + v, f + h, z + s * w, 0, s)
    for s in (-1, 1):
        bay(b, (x - d, z + s * w), (x + d, z + s * w), (0, s), f + .08, f + h - .5, 'plain'); bay(b, (x, z + s * hole), (x, z + s * w), (-1, 0), f + .08, f + h - .5, 'plain')
        b.col(x - d, x + d, z + min(s * hole, s * w), z + max(s * hole, s * w), y, f + h)
        if bars:                                                                                  # railings in front of the guardians
            n = round((w - hole) / .2)
            for i in range(1, n): zz = z + s * (hole + (w - hole) * i / n); b.bar(b.wood, (x - d, f + .1, zz), (x - d, f + h * .74, zz), .07, .07, up=(0, 0, 1))
            for hh in (.15, h * .3, h * .76): b.bar(b.wood, (x - d, f + hh, z + s * hole), (x - d, f + hh, z + s * w), .12, .14)
    for hh, t in ((h - .44, .26), (h - .08, .22)):
        for v in vs: b.beam(b.wood, (x + v, f + hh, z - w - .3), (x + v, f + hh, z + w + .3), .2, t, col=b.dark())
        for u in us: b.beam(b.wood, (x - d - .3, f + hh, z + u), (x + d + .3, f + hh, z + u), .2, t, col=b.dark())
    for s in (-1, 1):
        b.beam(WHITE, (x + s * d, f + h + .5, z - w), (x + s * d, f + h + .5, z + w), .1, .95, seg=1.6); b.beam(WHITE, (x - d, f + h + .5, z + s * w), (x + d, f + h + .5, z + s * w), .1, .95, seg=1.6)
        b.beam(b.wood, (x + s * (d + .95), f + h + .84, z - w - 1), (x + s * (d + .95), f + h + .84, z + w + 1), .17, .2, seg=2, col=b.dark()); b.beam(b.wood, (x - d - 1, f + h + .84, z + s * (w + .95)), (x + d + 1, f + h + .84, z + s * (w + .95)), .17, .2, seg=2, col=b.dark())
    return f + h


def plaque(b, x, y, z, w, h):
    b.beam(WOOD, (x, y, z - w / 2), (x, y, z + w / 2), .12, h, col=(.3, .26, .24)); b.beam(GOLD, (x - .07, y, z - w / 2 + .1), (x - .07, y, z + w / 2 - .1), .03, h - .2)


# ================================ 仁王門
b = new(1, roof=ROOF); x, z, y = 5.5, 0, 4.2
t = gate(b, x, z, y, .4, [-5, -1.75, 1.75, 5], [-2.5, 0, 2.5], 5.1, .3, 1.75)
fl = t + 1.05; b.box(b.wood, x - 3.6, x + 3.6, fl - .2, fl, z - 6.1, z + 6.1, col=b.dark())
for a in ((x - 3.5, z - 6, x - 3.5, z + 6), (x + 3.5, z + 6, x + 3.5, z - 6), (x - 3.5, z + 6, x + 3.5, z + 6), (x + 3.5, z - 6, x - 3.5, z - 6)): b.rail(*a, fl, .78)
walls(b, x, z, 2.2, 4.7, fl, 3.0, 2, 3, .22, [lambda i, n: 'window'] * 1 + [lambda i, n: 'door' if i == 1 else 'window'] + [lambda i, n: 'window'] + [lambda i, n: 'door' if i == 1 else 'window'])
plaque(b, x - 3.0, fl + 2.55, z, 1.7, 1.1)
b.irimoya(x, z, fl + 3.75, 15.4, 10.8, 3.6, 2.2, sag=.5, lift=.75, th=.45, nu=22, nv=10, raft=.42, rv=.62); done(b, 'niomon', x, y, z)

# ================================ 西門, 鐘楼
b = new(2, roof=ROOF); x, z, y = 26, 24, 10.5
t = gate(b, x, z, y, .5, [-4.2, -1.5, 1.5, 4.2], [-2.1, 0, 2.1], 3.9, .24, 1.5); b.irimoya(x, z, t + .75, 13, 9, 3.1, 1.6, sag=.4, lift=.65, th=.42, nu=18, nv=9, raft=.42, rv=.6)
for s in (-1, 1): px, pz = x - 5.6, z + s * 2.1; b.beam(b.wood, (px, y - .8, pz), (px, y + 3.9, pz), .3, .3, up=(0, 0, 1), col=b.dark()); b.col(px - .2, px + .2, pz - .2, pz + .2, y - 1, y + 4); b.beam(b.wood, (px, y + 3.6, pz), (x - 2.1, y + 4.0, pz), .18, .28, col=b.dark())
b.sweep(b.wood, [(x - 5.6, y + 3.62 + .16 * (1 - u * u), z + u * 2.1) for u in (-1.3, -.6, 0, .6, 1.3)], rect(.24, .34), col=b.dark())
b.patch((x - 6.7, y + 4.1, z + 3.1), (x - 6.7, y + 4.1, z - 3.1), (x - 3, y + 5.5, z - 3.1), (x - 3, y + 5.5, z + 3.1), sag=.12, lift=.32, th=.4, nu=10, nv=5, raft=.42, rv=.8); done(b, 'saimon', x, y, z)

b = new(3); x, z, y = 31, -17, 8; f = y + 1.1; stone_base(b, x - 3, x + 3, z - 2.6, z + 2.6, y, f); steps(b, (x - 3, z), (-1, 0), 1.6, y, f)
for u in (-2.2, 0, 2.2):
    for v in (-1.8, 1.8): b.sweep(b.wood, [(x + u * 1.04, f, z + v * 1.06), (x + u, f + 3.8, z + v)], circle(.2, 12), smooth=True, up=(0, 0, 1), col=b.dark()); b.bracket(x + u, f + 3.8, z + v, 0, 1 if v > 0 else -1); b.col(x + u - .2, x + u + .2, z + v - .2, z + v + .2, y, f + 4)
for h in (.5, 2.9, 3.6):
    for v in (-1.8, 1.8): b.beam(b.wood, (x - 2.7, f + h, z + v), (x + 2.7, f + h, z + v), .16, .24, col=b.dark())
    for u in (-2.2, 2.2): b.beam(b.wood, (x + u, f + h, z - 2.2), (x + u, f + h, z + 2.2), .16, .24, col=b.dark())
b.beam(b.wood, (x, f + 3.55, z - 2), (x, f + 3.55, z + 2), .24, .3, col=b.dark())
b.sweep(BRONZE, [(x, f + h, z) for h in (1.15, 1.2, 1.35, 2.1, 2.6, 2.85, 2.98)], circle(.74, 20), scale=[1, 1.02, .97, .92, .84, .6, .2], up=(0, 0, 1), smooth=True, col=(1, 1, 1)); b.sweep(BRONZE, [(x, f + 2.95, z), (x, f + 3.4, z)], circle(.07, 8), up=(0, 0, 1)); b.col(x - .7, x + .7, z - .7, z + .7, y, f + 3)
b.sweep(WOOD, [(x + .95, f + 1.6, z), (x + 3.0, f + 1.75, z)], circle(.12, 10), smooth=True)
for u in (1.3, 2.6): b.bar(IRON, (x + u, f + 1.7, z), (x + u, f + 3.4, z), .025, .025, up=(0, 0, 1))
b.irimoya(x, z, f + 4.55, 8.4, 7, 2.5, 1.2, az=False, sag=.3, lift=.5, th=.2, nu=14, nv=8, raft=.42, rv=.66); done(b, 'shoro', x, y, z)

# ================================ halls and pagodas
pagoda('sanju', 52, 24, 10.5, s=1.08)
hall('zuigu', 74, -13, 11, 13, 11, 4.2, wood=WOOD, panel=WOOD, door='lattice', fs=1, kohai=5, veranda=True)
hall('kyodo', 80, 26, 11.2, 16, 11.5, 4.4, fs=-1)
hall('kaisan', 104, 26.5, 11.2, 10, 9.5, 4, roof=ROOF, fs=-1)
hall('asakura', 143, 9, 12, 12, 9, 3.8, wood=WOOD, door='lattice', fs=1)
hall('uketsuke', 117, -2, 11.6, 6, 3.4, 2.6, wood=WOOD, door='lattice', base=.3, eave=1, rh=1.5, small=True)

# ================================ 轟門, 轟橋 and the corridor to the 本堂
b = new(5); x, z, y = 130, 28, 12
t = gate(b, x, z, y, .4, [-4.6, -1.7, 1.7, 4.6], [-2.3, 0, 2.3], 4.2, .26, 1.7); b.irimoya(x, z, t + .75, 14, 9.8, 3.2, 1.6, sag=.4, lift=.65, th=.22, nu=18, nv=9, raft=.42, rv=.6); plaque(b, x - 3.3, t + .35, z, 2, 1)
b.box(GRAN, x - 8.4, x - 3.2, y - .5, y + .14, z - 2.2, z + 2.2); b.deck(x - 8.4, x - 3.2, z - 2.2, z + 2.2, y + .14)
for s in (-1, 1):
    for xx in (x - 8.3, x - 6.6, x - 4.9, x - 3.4): b.box(GRAN, xx - .15, xx + .15, y, y + 1.05, z + s * 2.2 - .15, z + s * 2.2 + .15); b.sweep(GRAN, [(xx, y + 1.05 + h, z + s * 2.2) for h in (0, .08, .18, .26)], circle(.13, 8), scale=[.7, 1, .8, .1], up=(0, 0, 1), smooth=True)
    for h in (.35, .8): b.beam(GRAN, (x - 8.3, y + h, z + s * 2.2), (x - 3.4, y + h, z + s * 2.2), .14, .14)
    b.col(x - 8.4, x - 3.3, z + s * 2.2 - .15, z + s * 2.2 + .15, y - .5, y + 1.3)
    n = 9                                                                                         # 回廊
    for i in range(n + 1): xx = x + 4.4 + i * 3.15; yy = y + .2 if xx < 148 else y + .6; b.beam(b.wood, (xx, y - .2, z + s * 2.1), (xx, y + 4.0, z + s * 2.1), .26, .26, up=(0, 0, 1), col=b.dark())
    for h in (3.4, 4.0): b.beam(b.wood, (x + 3.6, y + h, z + s * 2.1), (x + 33.2, y + h, z + s * 2.1), .18, .24, seg=2, col=b.dark())
    b.rail(x + 4.4, z + s * 2.1, x + 17.8, z + s * 2.1, y + .42, .75); b.rail(x + 18.2, z + s * 2.1, x + 32.7, z + s * 2.1, y + .9, .75)
for i in range(10): xx = x + 4.4 + i * 3.15; b.sweep(b.wood, [(xx, y + 3.9 + .2 * (1 - u * u), z + u * 2.1) for u in (-1, -.5, 0, .5, 1)], rect(.2, .26), col=b.dark())
for x0, x1, h in ((x + 3.2, x + 18, .42), (x + 18, x + 33, .9)):
    b.box(WOOD, x0, x1, y - .1, y + h - .06, z - 2.4, z + 2.4); b.grid(PLANK, lambda u, v: (x0 + (x1 - x0) * u, y + h, z - 2.45 + 4.9 * v), 14, 4, lambda u, v: (v * 2.4, u * 7), flip=True, smooth=False)
b.irimoya(x + 18.6, z, y + 4.15, 30.4, 6.6, 1.7, 1.0, az=False, sag=.15, lift=.25, th=.2, nu=30, nv=6, raft=.45, rv=.66); done(b, 'todoroki', x + 12, y, z)

# ================================ 地主神社 with its torii
b = hall('', 206, -26, 18, 7, 6, 3.4, roof=ROOF, fs=1, kohai=3.4, rh=3, into=new(6)); hall('', 214.5, -17, 18, 5, 4, 2.8, wood=WOOD, panel=WOOD, door='lattice', roof=ROOF, base=.4, eave=1.5, rh=2.4, small=True, into=b); b.wood = VERM
x, z, y = 202.2, -9.6, 18
for s in (-1, 1): b.sweep(b.wood, [(x + s * 2.0, y - .3, z), (x + s * 1.85, y + 4.1, z)], circle(.2, 14), smooth=True, up=(0, 0, 1), scale=[1.08, .94], col=b.dark()); b.sweep(SOFF, [(x + s * 2.0, y - .3, z), (x + s * 1.99, y + .35, z)], circle(.25, 14), up=(0, 0, 1), col=(.35,) * 3); b.col(x + s * 1.95 - .2, x + s * 1.95 + .2, z - .2, z + .2, y - 1, y + 4)
b.sweep(b.wood, [(x + u * 2.95, y + 4.18 + .16 * u * u, z) for u in (-1, -.6, 0, .6, 1)], rect(.3, .28), col=b.dark()); b.sweep(SOFF, [(x + u * 3.15, y + 4.42 + .19 * u * u, z) for u in (-1, -.6, 0, .6, 1)], rect(.42, .17), col=(.32,) * 3)
b.beam(b.wood, (x - 2.5, y + 3.4, z), (x + 2.5, y + 3.4, z), .18, .26, col=b.dark()); b.beam(b.wood, (x, y + 3.5, z), (x, y + 4.1, z), .3, .14, up=(1, 0, 0), col=b.dark()); done(b, 'jishu', 206, y, -18)

# ================================ 釈迦堂, 阿弥陀堂, 奥の院
hall('shaka', 243, 11, 13, 9.5, 8.5, 3.8, az=True, typ='hip', roof=ROOF, fs=-1)
hall('amida', 244.5, 33, 13, 12, 10, 4, az=True, roof=ROOF, fs=-1, kohai=4)
b = hall('', 245, 61, 13, 12, 9.5, 4, az=True, typ='hip', roof=ROOF, wood=WOOD, door='lattice', fs=-1, rh=4.4, eave=2.2, into=new(8)); b.wood = WOOD; y = 13
b.kake([219.3, 223, 227, 231, 235, 239, 243, 247], [49.3, 53.3, 57.6, 62, 66.3, 70.6, 74.7], y - .95, lambda x, z: x <= 239.6 or z >= 67.4, H, .28)
for x0, x1, z0, z1 in ((218.9, 239.5, 48.9, 75.1), (239.5, 250, 67.5, 75.1)):
    b.box(WOOD, x0, x1, y - .3, y + .04, z0, z1); b.grid(PLANK, lambda u, v: (x0 + (x1 - x0) * u, y + .12, z0 + (z1 - z0) * v), round(x1 - x0), round(z1 - z0), lambda u, v: ((z1 - z0) * v / 2, (x1 - x0) * u / 2), flip=True, smooth=False)
xx = 219.2
while xx < 250: b.bar(WOOD, (xx, y - .42, 49 if xx < 239.6 else 67.5), (xx, y - .42, 75), .14, .2); xx += .7
for zz in (49.3, 53.3, 57.6, 62, 66.3, 70.6, 74.7): b.beam(WOOD, (218.6, y - .68, zz), (239.6 if zz < 67 else 250, y - .68, zz), .32, .32)
for r in ((219, 49, 219, 62), (219, 62, 219, 75), (219, 75, 234, 75), (234, 75, 250, 75), (219, 49, 226, 49)): b.rail(*r, y + .12)
done(b, 'okunoin', 236, y, 62)

# ================================ 音羽の瀧: wall, gutters, basin, roof and the little hall above
b = new(9, WOOD); x, z, y = 212, 82, 2.2; hh = .46
for c in range(9):
    yy = y - .6 + c * hh; xx = x - 7 - (c % 2) * .5
    while xx < x + 7: w = b.rnd.uniform(.8, 1.5); a, e = max(x - 7, xx), min(x + 7, xx + w - .02); xx += w; (e - a > .1) and b.box(GRAN, a, e, yy, yy + hh - .02, z - 1.2, z - .4 + b.rnd.uniform(-.04, .03), col=tuple(.62 + .3 * b.rnd.random() for _ in range(1)) * 3, seg=3)
b.box(GRAN, x - 7.2, x + 7.2, y + 3.25, y + 3.5, z - 6.2, z - .2); b.box(GRAN, x - 7, x + 7, y - 1, y + 3.25, z - 6, z - 1.2); b.col(x - 7, x + 7, z - 6, z - .4, y - 1, y + 3.5); b.deck(x - 7.2, x + 7.2, z - 6.2, z - .2, y + 3.5)
for s in (-1, 0, 1): sx = x + s * 1.9; b.box(GRAN, sx - .17, sx + .17, y + 3.95, y + 4.08, z - .6, z + 1.9); [b.box(GRAN, sx + e * .15 - .04, sx + e * .15 + .04, y + 4.02, y + 4.24, z - .6, z + 1.9) for e in (-1, 1)]; b.box(GRAN, sx - .22, sx + .22, y + 3.2, y + 3.98, z - .55, z - .2)
for x0, x1, z0, z1 in ((x - 5.3, x + 5.3, z + 3.9, z + 4.3), (x - 5.3, x - 4.9, z + .4, z + 4), (x + 4.9, x + 5.3, z + .4, z + 4)): b.box(GRAN, x0, x1, y - .5, y + .58, z0, z1); b.col(x0, x1, z0, z1, y - .5, y + .6)
b.box(GRAN, x - 5, x + 5, y - .5, y + .2, z + .4, z + 4); b.box(GRAN, x - 5.2, x + 5.2, y - .4, y + .6, z - .4, z + .5); b.deck(x - 5.2, x + 5.2, z - .4, z + .5, y + .6)
b.box(WOOD, x - 3.6, x + 3.6, y + 1.5, y + 1.58, z - .38, z - .05)
for i in range(7): xx = x - 3 + i; b.bar(WOOD, (xx, y + 1.66, z - .3), (xx, y + 1.72, z + .55), .03, .03); b.sweep(IRON, [(xx, y + 1.62, z - .34), (xx, y + 1.74, z - .34)], circle(.07, 8), up=(0, 0, 1))
for s in (-1, 1): px = x + s * 5.4; b.beam(WOOD, (px, y - .3, z + .9), (px, y + 4.7, z + .9), .24, .24, up=(0, 0, 1)); b.beam(WOOD, (px, y + 4.6, z + 1.4), (px, y + 5.05, z - .9), .16, .22); b.col(px - .15, px + .15, z + .75, z + 1.05, y - 1, y + 5)
b.beam(WOOD, (x - 6, y + 4.62, z + .9), (x + 6, y + 4.62, z + .9), .2, .28)
b.patch((x - 6.3, y + 4.75, z + 1.6), (x + 6.3, y + 4.75, z + 1.6), (x + 6.3, y + 5.45, z - 1), (x - 6.3, y + 5.45, z - 1), sag=.05, lift=.12, th=.16, nu=16, nv=4, raft=.45, rv=.9)
hall('', x, z - 3.4, y + 3.5, 6, 3, 2.3, wood=WOOD, panel=WOOD, door='lattice', base=.2, eave=1.1, rh=1.7, small=True, into=b); done(b, 'otowa', x, y, z)

# ================================ 子安塔, 八坂の塔, the plaza and the outlying halls
pagoda('koyasu', 160, 172, 8.6, s=.5, roof=ROOF)
pagoda('yasaka', -318, -116, -27.9, n=5, s=1.22, wood=WOOD, panel=WOOD, taper=.9, plain=True)     # only ever seen from a distance
b = new(11, WOOD); x, z, y = -32, -23, 0                                                          # 馬駐
for i in range(6):
    for v in (-2.4, 2.4): px = x - 5.2 + i * 2.08; b.beam(WOOD, (px, y, z + v), (px, y + 3.2, z + v), .26, .26, up=(0, 0, 1)); b.box(GRAN, px - .25, px + .25, y - .2, y + .14, z + v - .25, z + v + .25); b.col(px - .15, px + .15, z + v - .15, z + v + .15, -1, 4)
    if i < 5: px = x - 5.2 + i * 2.08; bay(b, (px + 2.0, z - 2.4), (px + .1, z - 2.4), (0, -1), y + .1, y + 3, 'plain', WOOD); b.bar(WOOD, (px + .1, y + 1.0, z + .6), (px + 2, y + 1.0, z + .6), .1, .14)
for s in (-1, 1): bay(b, (x + s * 5.2, z - 2.4), (x + s * 5.2, z + 2.4), (s, 0), y + .1, y + 3, 'plain', WOOD); b.col(x + s * 5.2 - .1, x + s * 5.2 + .1, z - 2.4, z + 2.4, -1, 3)
b.col(x - 5.2, x + 5.2, z - 2.5, z - 2.3, -1, 3)
for v in (-2.4, 0, 2.4): b.beam(WOOD, (x - 5.6, y + 3.2, z + v), (x + 5.6, y + 3.2, z + v), .2, .28)
b.irimoya(x, z, y + 3.35, 13.4, 7.8, 2.3, 1.1, az=False, sag=.25, lift=.4, th=.2, nu=18, nv=7, raft=.45, rv=.6); done(b, 'umatodome', x, y, z)
hall('zenko', -18, -23.5, 0, 6, 5.5, 3.2, wood=WOOD, panel=WOOD, door='lattice', base=.5, rh=2.6, eave=1.5)
hall('joju', 147, -92, 7, 18, 10, 3.6, wood=WOOD, door='lattice', fs=1, veranda=True)
hall('daiko', 6, -58, 1.5, 30, 15, 6, wood=WOOD, door='lattice', fs=1, rh=6)

# ================================ stone lantern, placed by the page
b = Builder(12); c6 = lambda r: circle(r, 6); up = (0, 0, 1)
b.sweep(GRAN, [(0, h, 0) for h in (-.2, .12, .2)], c6(.38), scale=[1, 1, .7], up=up); b.sweep(GRAN, [(0, h, 0) for h in (.2, .3, .7, 1.1, 1.25)], circle(.14, 12), scale=[1.2, 1, .92, 1, 1.25], up=up, smooth=True)
b.sweep(GRAN, [(0, h, 0) for h in (1.25, 1.36, 1.43)], c6(.33), scale=[.55, 1, 1], up=up); b.sweep(LAMP, [(0, 1.44, 0), (0, 1.74, 0)], c6(.14), up=up)
for i in range(6): a = i / 6 * math.tau; b.bar(GRAN, (math.cos(a) * .2, 1.43, math.sin(a) * .2), (math.cos(a) * .2, 1.76, math.sin(a) * .2), .07, .07, up=up, col=(.9,) * 3)
b.sweep(GRAN, [(0, h, 0) for h in (1.74, 1.8, 1.86, 1.98, 2.02)], c6(.46), scale=[.8, 1, 1, .32, .2], up=up); b.sweep(GRAN, [(0, h, 0) for h in (2.02, 2.1, 2.2, 2.28)], circle(.11, 8), scale=[.5, 1, .8, .05], up=up, smooth=True); done(b, 'toro', 0, 0, 0); OBS[-1].location = (0, 0, 60)

# AO in world position, so every building sees its own ground and its neighbours
org = {}
ground_mesh(G); bpy.ops.mesh.primitive_plane_add(size=60, location=(-318, 116, -27.9))
POS = {'niomon': (5.5, 4.2, 0), 'saimon': (26, 10.5, 24), 'shoro': (31, 8, -17), 'sanju': (52, 10.5, 24), 'zuigu': (74, 11, -13), 'kyodo': (80, 11.2, 26), 'kaisan': (104, 11.2, 26.5), 'asakura': (143, 12, 9), 'uketsuke': (117, 11.6, -2), 'todoroki': (142, 12, 28),
       'jishu': (206, 18, -18), 'shaka': (243, 13, 11), 'amida': (244.5, 13, 33), 'okunoin': (236, 13, 62), 'otowa': (212, 2.2, 82), 'koyasu': (160, 8.6, 172), 'yasaka': (-318, -27.9, -116), 'umatodome': (-32, 0, -23), 'zenko': (-18, 0, -23.5), 'joju': (147, 7, -92), 'daiko': (6, 1.5, -58)}
for o in OBS:
    if o.name in POS: x, y, z = POS[o.name]; o.location = (x, -z, y)
if '--fast' not in sys.argv: bake_ao(OBS, 2.6, 48)
OBS[-1].location = (0, 0, 0)
own = {'tile', 'verm', 'green', 'bronze'}                                                          # the page takes the other materials from butai.glb
for m in bpy.data.materials:
    if m.name not in own:
        for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']: m.node_tree.nodes.remove(n)
export('precinct', OBS, pos=13, uv=12, export_animations=False)
with open(os.path.join(OUT, 'precinct.json'), 'w') as f: json.dump({'colliders': COL, 'decks': DECK}, f, separators=(',', ':'))
