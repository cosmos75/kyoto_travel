"""Shop houses (町家) of the slopes -> models/town.glb: five types, each near and far; the far ones also fill the town behind.
A house stands on x 0..6 along the street, its front at z = 0 and its back at z = 9; the page stretches it to the plot.
blender -b --python town.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *

W, D = 6.0, 9.0
OCHRE, CREAM, BROWN = (.84, .66, .42), (.98, .95, .88), (.42, .32, .25)
# two storeys?, height of each, wall colour, ground floor, upper window
TYPES = [(1, 2.75, 2.3, OCHRE, 'shop', 'lattice'), (1, 2.75, 1.9, CREAM, 'shop', 'mushiko'), (1, 2.8, 2.4, BROWN, 'tea', 'lattice'), (0, 2.9, 0, OCHRE, 'shop', ''), (1, 2.7, 2.1, CREAM, 'lattice', 'rail')]
OBS = []


def house(i, far):
    two, h1, h2, wall, ground, upper = TYPES[i]; b = Builder(70 + i); b.lite = True; b.wood, b.roof = WOOD, TILE; HT = h1 + h2; r = b.rnd
    dk = lambda: tuple(a * 1.15 for a in b.dark()); up = (0, 0, 1); bar = lambda p, q, w, h, c=None, **k: b.bar(WOOD, p, q, w, h, col=c or dk(), **k)
    if far:
        b.sweep(WHITE, [(W / 2, -3, (D + .9) / 2), (W / 2, HT, (D + .9) / 2)], SQ(W - .14, D - .9), up=up, col=wall)
        b.sweep(WOOD, [(W / 2, .0, .85), (W / 2, h1 - .25, .85)], SQ(W - .3, .24), up=up, col=(.33, .27, .23))
        if two: b.sweep(WOOD, [(W / 2, h1 + .45, .9), (W / 2, HT - .35, .9)], SQ(W * .62, .1), up=up, col=(.35, .28, .24))
    else:
        b.box(GRAN, -.02, W + .02, -4.5, .16, .5, D, col=(.75,) * 3); b.box(GRAN, .1, W - .1, -.5, .1, .1, .6)
        for x in (.1, W - .1):                                                                    # side walls: boards below, plaster above
            b.sweep(WOOD, [(x, h1 * .38, .6), (x, h1 * .38, D)], SQ(.1, h1 * .76), col=(.5, .42, .36)); b.sweep(WHITE, [(x, (h1 * .76 + HT) / 2, .6), (x, (h1 * .76 + HT) / 2, D)], SQ(.09, HT - h1 * .76), col=wall)
        b.sweep(WHITE, [(.1, HT / 2, D - .05), (W - .1, HT / 2, D - .05)], SQ(.1, HT), col=wall)
        for x in (.12, W / 2 if ground == 'lattice' else None, W - .12):
            if x: bar((x, .1, .68), (x, HT, .68), .19, .19, up=up)
        bar((0, h1 - .12, .68), (W, h1 - .12, .68), .2, .26)
        if ground in ('shop', 'tea'):                                                             # open front: lit room with shelves and goods
            b.sweep(SHOP, [(W / 2, .18, 2.9), (W / 2, h1 - .1, 2.9)], SQ(W - .3, .1), up=up, col=(1, 1, 1)); b.box(PLANK, .2, W - .2, .12, .42, .95, 2.9, seg=3); b.box(SHOP, .2, W - .2, h1 - .2, h1 - .1, .8, 2.9, col=(.7,) * 3)
            for x in (.2, W - .2): b.sweep(SHOP, [(x, h1 / 2, .8), (x, h1 / 2, 2.9)], SQ(.05, h1 - .3), col=(.8,) * 3)
            goods = [(.75, .2, .15), (.9, .85, .75), (.25, .35, .5), (.85, .6, .2), (.45, .55, .35), (.8, .45, .5)]
            if ground == 'shop':
                for y in (.95, 1.4, 1.85):
                    bar((.35, y, 2.65), (W - .35, y, 2.65), .4, .04); x = .5
                    while x < W - .6: w = r.uniform(.14, .34); h = r.uniform(.12, .3); b.box(WHITE, x, x + w, y + .02, y + h, 2.5, 2.75, col=r.choice(goods)); x += w + r.uniform(.03, .14)
                for x0, x1 in ((.45, W * .42), (W * .6, W - .45)):                                # stands on the street side
                    bar((x0, .62, .35), (x1, .62, .35), .62, .05)
                    for x in (x0 + .06, x1 - .06):
                        for z in (.1, .6): bar((x, 0, z), (x, .6, z), .06, .06, up=up)
                    x = x0 + .08
                    while x < x1 - .25: w = r.uniform(.16, .3); b.box(WHITE, x, x + w, .65, .65 + r.uniform(.08, .24), .12, .58, col=r.choice(goods)); x += w + .05
            else:
                b.box(WOOD, .6, W - .6, .36, .42, -.15, .55, col=(.8, .7, .6)); b.sweep(WHITE, [(.7, .435, .2), (W - .7, .435, .2)], SQ(.66, .03), col=(.72, .12, .1))   # bench with a red cloth
                for x in (.8, W - .8): bar((x, 0, .2), (x, .38, .2), .5, .08, up=up)
                for k in range(3): x = 1.4 + k * 1.6; b.box(SHOP, x - .45, x + .45, .42, .75, 1.7, 2.2, col=(1, .9, .8)); b.sweep(WHITE, [(x, .78, 1.95), (x, .88, 1.95)], circle(.06, 7), up=up, col=(.35, .5, .4))
            b.sweep(LAMP, [(W / 2, h1 - .75, 1.5), (W / 2, h1 - .45, 1.5)], circle(.16, 8), up=up)
        else:                                                                                     # 格子 front with a sliding door
            b.sweep(SHOP, [(W / 2, .15, .8), (W / 2, h1 - .2, .8)], SQ(W - .3, .05), up=up, col=(1, 1, 1))
            for x0, x1 in ((.25, W / 2 - .12), (W / 2 + .12, W - .25)):
                for h in (.2, .8, 1.9, h1 - .28): bar((x0, h, .6), (x1, h, .6), .09, .09)
                n = round((x1 - x0) / .11)
                for k in range(n + 1): x = x0 + (x1 - x0) * k / n; bar((x, .2, .58), (x, h1 - .28, .58), .045, .05, up=up)
            for k in range(13): x = .35 + k * .2; b.sweep(PLANK, [(x, .05, .02), (x, .4, .2), (x, .72, .5)], SQ(.16, .03), col=(1, .92, .7))                             # 犬矢来
        if two:
            b.sweep(WHITE, [(.1, h1 + h2 / 2, .98), (W - .1, h1 + h2 / 2, .98)], SQ(.1, h2), col=wall); a, c = h1 + .5, HT - .35
            if upper == 'mushiko':                                                                # 虫籠窓: slits in the plaster
                b.sweep(SHOP, [(W / 2, a + .15, .935), (W / 2, c, .935)], SQ(W * .66, .03), up=up, col=(.6,) * 3)
                for k in range(19): x = W * .17 + W * .66 * k / 18; b.sweep(WHITE, [(x, a + .12, .9), (x, c + .03, .9)], SQ(.12, .07), up=up, col=wall)
                for h in (a + .12, c + .03): b.sweep(WHITE, [(W * .16, h, .9), (W * .84, h, .9)], SQ(.1, .1), col=wall)
            else:
                b.sweep(SHOP, [(W / 2, a, .93), (W / 2, c, .93)], SQ(W * .7, .03), up=up, col=(.8,) * 3)
                for h in (a, (a + c) / 2, c): bar((W * .14, h, .88), (W * .86, h, .88), .07, .08)
                n = 30 if upper == 'lattice' else 8
                for k in range(n + 1): x = W * .15 + W * .7 * k / n; bar((x, a, .87), (x, c, .87), .04, .05, up=up)
                if upper == 'rail':
                    for h in (a - .1, a + .25, a + .5): bar((W * .1, h, .55), (W * .9, h, .55), .06, .06)
                    for k in range(9): x = W * .1 + W * .8 * k / 8; bar((x, a - .15, .55), (x, a + .5, .55), .05, .05, up=up)
                    bar((W * .08, a - .16, .75), (W * .92, a - .16, .75), .5, .07)
            bar((0, HT - .1, .9), (W, HT - .1, .9), .16, .2)
    k = dict(sag=.06, lift=.0, th=.14, nu=2 if far else 8, nv=1 if far else 5, raft=0 if far else .5, rv=.5, fine=False)
    if two: b.patch((-.08, h1 - .2, -.55), (W + .08, h1 - .2, -.55), (W + .08, h1 + .42, 1.05), (-.08, h1 + .42, 1.05), **{**k, 'nv': 1 if far else 3})      # lower eave
    z0, zr, z1, rise = -.05 if two else -.6, D * .5, D + .6, 1.95; e = (-.1, W + .1); f = lambda z, y: ((e[0], y, z), (e[1], y, z))
    y0 = HT - .12; a, c = f(z0, y0); p, q = f(zr, y0 + rise); b.patch(a, c, q, p, **k); a, c = f(z1, y0); b.patch(c, a, p, q, **k)
    for x in (.02, W - .02):                                                                      # gables
        t = [(x, y0, z0 + .7), (x, y0, z1 - .5), (x, y0 + rise - .25, zr)]
        for g in (t, t[::-1]): b.face(WHITE, tuple(b.vert(v, wall) for v in g), ((0, 0), (1, 0), (.5, 1)))
    b.beam(TILE, (-.14, y0 + rise + .1, zr), (W + .14, y0 + rise + .1, zr), .3, .32, col=(.8,) * 3)
    if not far:
        b.beam(TILE, (-.14, y0 + rise + .3, zr), (W + .14, y0 + rise + .3, zr), .2, .1, col=(.7,) * 3)
        for x in (-.16, W + .16): b.beam(TILE, (x - .03, y0 + rise + .12, zr), (x + .03, y0 + rise + .12, zr), .42, .52, col=(.6,) * 3)
        for x in e:                                                                               # barge boards and edge tiles
            for za, zb in ((z0, zr), (z1, zr)): b.sweep(WOOD, [(x, y0 - .2, za), (x, y0 + rise - .22, zb)], SQ(.05, .2), col=dk()); b.sweep(TILE, [(x, y0 + .06, za), (x, y0 + rise + .05, zb)], circle(.08, 6), col=(.8,) * 3)
        if i in (0, 3): b.sweep(WOOD, [(W - .35, 1.7, .3), (W - .35, h1 - .25, .3)], SQ(.06, .42), up=up, col=(.9, .75, .55))                                       # hanging sign
    o = b.build(f'machiya{i + 1}_{"far" if far else "near"}'); o.location = (i * 14, 30 if far else 0, 0); OBS.append(o)


for i in range(5): house(i, False); house(i, True)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
if '--fast' not in sys.argv: bake_ao([o for o in OBS if o.name.endswith('near')], 2.0, 64, .5)
for o in OBS: o.location = (0, 0, 0)
for m in bpy.data.materials:                                                                      # all textures come from butai.glb and precinct.glb at run time
    for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']: m.node_tree.nodes.remove(n)
export('town', OBS, pos=12, uv=12, export_animations=False)
