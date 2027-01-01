"""All trees and the clipped azaleas -> models/trees.glb. Each comes in up to three versions: near (sprays of single leaves), far, and hill (a dozen clumps).
The foliage on the cards is modelled leaf by leaf and rendered here with Cycles; it stays grey so that the page can tint it by season.
blender -b --python trees.py"""
import sys, os, math, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

sc = reset()
rnd = random.Random(7)


def leaf_outline(r):
    """Seven-pointed maple leaf; the stalk end is at the origin, the long lobe points along +y."""
    p = []
    lobes = [(-128, .5), (-84, .78), (-42, .95), (0, 1.08), (42, .95), (84, .78), (128, .5)]
    for i, (a, l) in enumerate(lobes):
        for da, k in ((-9, .55), (0, 1), (9, .55)): t = math.radians(a + da); p.append((math.sin(t) * l * k * r, math.cos(t) * l * k * r))
        if i < 6: t = math.radians(a + 21); p.append((math.sin(t) * .27 * r, math.cos(t) * .27 * r))
    p.append((0, -.12 * r))
    return p


# ---------------- foliage cards, rendered from above
def emis(c):
    m = bpy.data.materials.new('e'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (c, c, c, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m


LEVELS = (.12, .22, .36, .52, .7, .9, .95)
SHADE = [emis(c) for c in LEVELS]; TWIG, VEIN = 0, 6
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2; cam.location = (0, 0, 50); cam.data.clip_end = 200; bpy.context.collection.objects.link(cam)
sc.camera = cam; r = sc.render; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
buf = {}        # shade -> flat polygons waiting to be rendered


def flat(pts, z, k): buf.setdefault(k, []).append([(x, y, z) for x, y in pts])


def line(a, b, w, z, k):
    d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d) or 1; n = (-d[1] / l * w, d[0] / l * w)
    flat([(a[0] - n[0], a[1] - n[1]), (b[0] - n[0] * .3, b[1] - n[1] * .3), (b[0] + n[0] * .3, b[1] + n[1] * .3), (a[0] + n[0], a[1] + n[1])], z, k)


def turned(pts, x, y, a): c, s = math.cos(a), math.sin(a); return [(x + p * c - q * s, y + p * s + q * c) for p, q in pts]


def shoot(name, size=1024):
    """Renders what is in buf to a card texture and clears it."""
    obs = []
    for k, ps in buf.items():
        me = bpy.data.meshes.new('l'); v, f = [], []
        for p in ps: f.append(tuple(range(len(v), len(v) + len(p)))); v += p
        me.from_pydata(v, [], f); me.materials.append(SHADE[k]); o = bpy.data.objects.new('l', me); bpy.context.collection.objects.link(o); obs.append(o)
    buf.clear(); r.resolution_x = r.resolution_y = size; r.filepath = os.path.join(tempfile.gettempdir(), name + '.png'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(r.filepath); px = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(size, size, 4); os.remove(r.filepath)
    al = px[..., 3]; rgb = px[..., :3]; rgb[al < .5] = rgb[al > .9].mean(0)                      # no dark fringe round the leaves
    for o in obs: bpy.data.objects.remove(o)
    return image(name, rgb, a=np.maximum(al, 1 / 255))


def maple_leaf(x, y, a, r, z, k):
    flat(turned(leaf_outline(r), x, y, a), z, k)
    for t, l in ((-84, .6), (-42, .78), (0, .9), (42, .78), (84, .6)): t = math.radians(t); line((x, y), turned([(math.sin(t) * l * r, math.cos(t) * l * r)], x, y, a)[0], .0035, z + .0003, min(k + 1, VEIN))


OVAL = [(0, 0), (.16, .18), (.235, .45), (.2, .72), (.09, .93), (0, 1.04), (-.09, .93), (-.2, .72), (-.235, .45), (-.16, .18)]
def oval_leaf(x, y, a, r, z, k): flat(turned([(p * r, q * r) for p, q in OVAL], x, y, a), z, k); line((x, y), turned([(0, r * .9)], x, y, a)[0], .003, z + .0003, min(k + 1, VEIN))


def blossom(x, y, a, r, z, k):
    for i in range(5): flat(turned([(0, 0), (.3 * r, .35 * r), (.33 * r, .7 * r), (.12 * r, .95 * r), (0, .84 * r), (-.12 * r, .95 * r), (-.33 * r, .7 * r), (-.3 * r, .35 * r)], x, y, a + i * math.tau / 5), z + i * .0002, k)
    flat(turned([(math.cos(t) * r * .17, math.sin(t) * r * .17) for t in (0, 1.05, 2.1, 3.14, 4.2, 5.24)], x, y, a), z + .002, max(1, k - 2))


def frond(x, y, a, r, z, k):
    """Short spray of cedar needles."""
    for i in range(9):
        t = i / 8; q = turned([(math.sin(i * 2.1) * .03 * r, t * r)], x, y, a)[0]
        for s in (-1, 1): line(q, turned([(s * .34 * r * (1 - t * .6), .3 * r)], q[0], q[1], a)[0], .012, z + i * .0002, k)


def spray(name, leaf, size, step, twigs=6):
    """Twig with side twigs and single leaves."""
    tw = [((0, -.98), (0, .55))] + [((0, -.75 + i * 1.2 / twigs), (s * (.72 - abs(i - twigs / 2 + .5) * .6 / twigs), -.42 + i * 1.32 / twigs)) for i in range(twigs) for s in (-1, 1)]; n = 0
    for a, b in tw: line(a, b, .012, 0, TWIG)
    for a, b in tw:
        for k in range(step):
            t = .2 + .8 * k / (step - 1); x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if max(abs(x), abs(y)) > .8: continue
            s = 1 if k % 2 else -1; n += 1; z = .01 + n * .0027; leaf(x + s * .03, y, math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2 + s * rnd.uniform(.3, 1.4), rnd.uniform(*size), z, 1 + min(4, int(z * 18 * 90 / (len(tw) * step) + rnd.random() * 2.2)))
    return shoot(name)


def clump(name, leaf, size, count):
    """Mass of foliage seen from outside: ragged edge, darker towards its depth."""
    lobes = [(rnd.uniform(.05, .16), rnd.randint(3, 9), rnd.random() * 6) for _ in range(4)]
    for n in range(count):
        a = rnd.random() * math.tau; e = .7 + sum(p * math.sin(a * q + f) for p, q, f in lobes) * .7; d = math.sqrt(rnd.random()) * min(.84, e); z = n / count
        leaf(math.cos(a) * d, math.sin(a) * d, a - math.pi / 2 + rnd.uniform(-1.1, 1.1), rnd.uniform(*size), z, 1 + min(4, int(z * 3.6 + rnd.random() * 1.5)))
    return shoot(name, 512)


CARD = lambda n, im, rough=.75: material(n, im, rough=rough, alpha=True, two=True)
LEAF = dict(momiji=CARD('leaves_momiji', spray('momiji_s', maple_leaf, (.12, .19), 6)), sakura=CARD('leaves_sakura', spray('sakura_s', blossom, (.075, .11), 9, 7)),
            kusu=CARD('leaves_kusu', spray('kusu_s', oval_leaf, (.17, .25), 7)), sugi=CARD('leaves_sugi', spray('sugi_s', frond, (.2, .3), 5, 7)))
LEAF['shii'] = LEAF['tsutsuji'] = LEAF['kusu']
MASS = dict(momiji=CARD('leaves_momiji_c', clump('momiji_c', maple_leaf, (.13, .2), 190)), sakura=CARD('leaves_sakura_c', clump('sakura_c', blossom, (.07, .11), 420)),
            kusu=CARD('leaves_kusu_c', clump('kusu_c', oval_leaf, (.13, .2), 380)), sugi=CARD('leaves_sugi_c', clump('sugi_c', frond, (.2, .3), 170)))
MASS['shii'] = MASS['tsutsuji'] = MASS['kusu']

f1, f2 = noise(31, 26, 3.5), noise(32, 9, 9)
bark = image('bark', ramp(f1 * .7 + f2 * .3, '#4d453d', '#7b7166', '#a39a8d')); bark_n = image('bark_n', normal_map(f1, 3.5), True)
BARK = material('bark', bark, bark_n, rough=1)
FALL = material('leaf', tint=(.75, .75, .75), rough=.8, two=True)


# ---------------- trees
# trunk and limbs: up = how steeply limbs leave the trunk, level = how far branches flatten out, lift = their upward pull, len / kids = per order of branch
FORM = dict(momiji=dict(trunk=.34, girth=.036, up=(.5, .95), level=.82, lift=.03, len=(1.25, .62, .6), kids=(5, 6, 4), bark=(1, 1, 1)),
            sakura=dict(trunk=.27, girth=.045, up=(.45, .9), level=.9, lift=.05, len=(1.7, .6, .55), kids=(5, 6, 4), bark=(.62, .52, .5)),
            kusu=dict(trunk=.3, girth=.05, up=(.5, 1.5), level=.97, lift=.05, len=(1.2, .62, .6), kids=(7, 6, 4), bark=(.9, .76, .62)),
            shii=dict(trunk=.34, girth=.03, up=(.8, 2.2), level=1.0, lift=.1, len=(1.15, .52, .6), kids=(7, 6, 3), bark=(.7, .7, .66)))


def branches(kind, rn, h):
    F = FORM[kind]; segs, tips = [], []

    def grow(p, d, ln, r, lv):
        pts = [p]; n = 5 if lv < 2 else 3
        for i in range(n):                                                                       # branches wander; a maple's then level out into flat tiers
            d = (d + V((rn.uniform(-.3, .3), rn.uniform(-.12, .16), rn.uniform(-.3, .3))) * (.9 if lv else .5)).normalized()
            if lv: d.y = d.y * F['level'] + F['lift']; d.normalize()
            pts.append(pts[-1] + d * ln / n)
        segs.append((pts, r, lv))
        if lv >= 2: tips.extend((q, d, lv) for q in pts[1:])
        if lv == 3: return
        k = F['kids'][lv]
        for i in range(k):
            t = (i + 1) / k if lv else .55 + .45 * i / (k - 1); q = pts[min(n, max(1, round(t * n)))]; a = i * 2.4 + rn.uniform(-.5, .5)
            if lv == 0: e = V((math.cos(a), rn.uniform(*F['up']), math.sin(a)))
            else: side = V((-d.z, 0, d.x)) * (1 if i % 2 else -1); e = d * .75 + side * rn.uniform(.6, 1.1) + V((0, rn.uniform(-.05, .3), 0))
            grow(q, e.normalized(), ln * F['len'][lv] * rn.uniform(.85, 1.15), r * (.56, .5, .5)[lv], lv + 1)
    grow(V((0, -.3, 0)), V((rn.uniform(-.2, .2), 1, rn.uniform(-.2, .2))).normalized(), h * F['trunk'], h * F['girth'], 0)
    return segs, tips


def cedar(rn, h):
    """Straight mast with whorls of drooping branches, longest a third of the way up."""
    segs = [([V((math.sin(i * .7) * .03, h * i / 8 - .3, 0)) for i in range(9)], h * .021, 0)]; tips = []; y = h * .2; a = 0
    while y < h * .985:
        t = (y / h - .2) / .8; L = h * .15 * (min(1, t * 4 + .45)) * (1 - t) ** .75 + .25
        for i in range(4):
            a += 1.65 + rn.uniform(-.3, .3); d = V((math.cos(a), .1, math.sin(a))); l = L * rn.uniform(.75, 1.15); p = V((0, y + rn.uniform(-.2, .2), 0))
            pts = [p + V((d.x * l * u, l * (.25 * u - .5 * u * u), d.z * l * u)) for u in (0, .35, .7, 1)]; segs.append((pts, .018 + L * .016, 2)); tips += [(q, (pts[-1] - pts[-2]).normalized(), 2) for q in pts[1:]]
        y += h * .021 + .12
    return segs, tips + [(V((0, h * .97, 0)), V((0, 1, 0)), 2)] * 3


def card(m, mat, o, fw, sd, s, ao, nn, rn, n=2, bulge=.5):
    """Leaf card from o along fw; folded along its twig and drooping at the tip, so that it never reads as a flat plate."""
    nr = fw.cross(sd).normalized(); nr = nr if nr.y > 0 else -nr; k = (-1, 1) if n == 2 else (-1, 0, 1); fold, droop = rn.uniform(.2, .55), rn.uniform(.1, .45)
    ids = [m.vert(o + sd * (a * s) + fw * (b * s + s * .7) - nr * (s * (fold * abs(a) + droop * ((b + 1) / 2) ** 2)), (ao,) * 3, tuple((nn + sd * (a * bulge * 1.4) + fw * (b * bulge * .7)).normalized())) for b in k for a in k]
    for y in range(n - 1):
        for x in range(n - 1): g = ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)); m.face(mat, tuple(ids[j * n + i] for i, j in g), tuple((i / (n - 1), j / (n - 1)) for i, j in g), True)


def spread(pts, n):
    """n of the points, as far apart as they will go."""
    out = [max(pts, key=lambda p: p.y)]
    while len(out) < n: out.append(max(pts, key=lambda p: min((p - q).length for q in out)))
    return out


# cards per twig near (on thick / thin twigs) and their size; far: one card on every n-th twig, its size, clump or spray; hill: clumps, their size relative to the crown
CARDS = dict(momiji=((3, 5), (.34, .54), 1, (.56, .84), 0, 13, .5), sakura=((3, 5), (.36, .56), 1, (.6, .9), 0, 13, .5),
             kusu=((2, 3), (.42, .66), 3, (1.0, 1.5), 1, 15, .5), shii=((2, 4), (.36, .56), 3, (.75, 1.1), 1, 12, .55), sugi=((3, 3), (.42, .7), 2, (.8, 1.15), 1, 13, .3))


def tree(kind, seed, h, name):
    rn = random.Random(seed); segs, tips = cedar(rn, h) if kind == 'sugi' else branches(kind, rn, h); ever = kind in ('kusu', 'shii', 'sugi')
    ctr = sum((t[0] for t in tips), V()) / len(tips); rad = max((t[0] - ctr).length for t in tips); k0 = h / 7 if not ever else 1; out = []
    (c2, c3), near, skip, far, mass, hills, hs = CARDS[kind]; bc = (.95, .68, .52) if kind == 'sugi' else FORM[kind]['bark']

    def light(o):
        """(how much sky a card gets, direction it faces)"""
        if kind == 'sugi': q = math.hypot(o.x, o.z) / (h * .15); return min(1, .3 + .6 * q + .2 * o.y / h), (V((o.x, h * .05, o.z)) if q > .05 else V((1, .2, .4))).normalized()      # the topmost clump stands upright
        return min(1, max(.2, .3 + .6 * (o - ctr).length / rad + .75 * (o.y - ctr.y) / rad)), ((o - ctr) / rad + V((0, .45, 0))).normalized()
    for lod in ('near', 'far', 'hill'):
        m = Mesh(seed)
        for pts, r, lv in segs:
            if lod == 'far' and (lv > 2 or ever and lv > 1) or lod == 'hill' and lv: continue
            k = len(pts) - 1; w = [1 - (.85 if kind == 'sugi' and not lv else .5) * i / k for i in range(k + 1)]
            if lv == 0: w[0] = 1.9 if kind != 'sugi' else 1.5; w[1] = 1.05 if kind != 'sugi' else w[1]
            if lod == 'hill': pts, w = [pts[0], pts[0].lerp(pts[-1], .8)], [1, .4]
            m.sweep(BARK, pts, circle(max(r, .008), (12, 8, 5, 3)[lv] if lod == 'near' else (7, 4, 3)[lv] if lod == 'far' else 4), smooth=True, scale=w, caps=False, uvs=(1, 1.5), col=bc)
        if lod == 'hill' or ever and lod == 'near':                                              # big clumps: the whole crown from afar, its dark inside from close by
            inner = lod == 'near'
            mast = kind == 'sugi' and not inner      # a cedar is stacked evenly, so that no gap opens under its tip
            for q in ([V((math.cos(i * 2.4) * h * .1 * (1 - i / hills), h * (.2 + .72 * i / (hills - 1)), math.sin(i * 2.4) * h * .1 * (1 - i / hills))) for i in range(hills)] if mast else spread([t[0] for t in tips], hills if not inner else 22)):
                o = ctr.lerp(q, .8 if not inner else .62) if kind != 'sugi' else V((q.x * .55, q.y, q.z * .55)); ao, nn = light(o.lerp(q, .5)); a = rn.random() * 6.3; s = rad * hs * rn.uniform(.95, 1.3) * (.8 if inner else 1)
                if kind == 'sugi': s = h * .15 * (1.3 - o.y / h) * (1.35 if mast else .8)
                sd = nn.cross(V((math.cos(a), math.sin(a), .3))).normalized(); fw = sd.cross(nn).normalized(); card(m, MASS[kind], o - fw * s * .7, fw, sd, s, ao * (.35 if inner else rn.uniform(.8, 1.05)), nn, rn, 2, .7)
            if lod == 'hill': out.append(m.build(f'{name}_{lod}')); continue
        for i, (q, d, lv) in enumerate(tips):
            if lod == 'far' and i % skip: continue
            for c in range(1 if lod == 'far' else c2 if lv == 2 else c3):
                s = rn.uniform(*(far if lod == 'far' else near)) * k0; yaw = math.atan2(d.x, d.z) + rn.uniform(-1.4, 1.4); tilt = rn.uniform(-.35, .9) if kind != 'sugi' else rn.uniform(.1, 1.1); roll = rn.uniform(-.7, .7)
                fw = V((math.sin(yaw) * math.cos(tilt), -math.sin(tilt) * .8, math.cos(yaw) * math.cos(tilt))).normalized(); sd = V((math.cos(yaw), math.sin(roll), -math.sin(yaw))).normalized()
                o = q + V((rn.uniform(-.3, .3), rn.uniform(-.2, .24), rn.uniform(-.3, .3)))
                if lod == 'far' and mass: o -= fw * s * .5
                ao, nn = light(o); card(m, MASS[kind] if lod == 'far' and mass else LEAF[kind], o, fw, sd, s, ao * rn.uniform(.68, 1.1), nn, rn, 3 if lod == 'near' and not ever else 2)
        out.append(m.build(f'{name}_{lod}'))
    return out


def azalea(seed, name):
    """Clipped bush, 1 m across and 1 m high: a dark core under a skin of small leaves."""
    rn = random.Random(seed); out = []; P = lambda a, e, k=1: V((math.cos(a) * math.cos(e) * k, math.sin(e) * k, math.sin(a) * math.cos(e) * k)) * (1 + .07 * math.sin(a * 3 + seed) + .05 * math.sin(a * 5 + e * 4))
    for lod, n, s in (('near', 190, (.17, .25)), ('far', 20, (.42, .55))):
        m = Mesh(seed); m.grid(CORE, lambda u, v: P(-u * math.tau, v * 1.5 - .15, .86), 10 if lod == 'near' else 7, 5 if lod == 'near' else 3, lambda u, v: (u, v), flip=False, col=lambda u, v: (.25 + .3 * v,) * 3)
        for i in range(n):
            e = math.asin(min(1, (i + .5) / n)) if i else 1.5; a = i * 2.39996; q = P(a, e, rn.uniform(.86, .98)); nn = (q + V((0, .25, 0))).normalized(); t = rn.random() * 6.3; z = rn.uniform(*s)
            sd = nn.cross(V((math.cos(t), math.sin(t), .3))).normalized(); fw = (sd.cross(nn) + nn * rn.uniform(.0, .5)).normalized(); card(m, LEAF['tsutsuji'] if lod == 'near' else MASS['tsutsuji'], q - fw * z * .7, fw, sd, z, (.5 + .5 * max(0, q.y)) * rn.uniform(.75, 1.05), nn, rn)
        out.append(m.build(f'{name}_{lod}'))
    return out


CORE = material('leaves_core', tint=(.5, .5, .5), rough=1)
obs = []
for kind, hs_ in (('momiji', (7.0, 5.6)), ('sakura', (6.4, 5.4)), ('kusu', (10.5, 9.0)), ('shii', (7.6, 6.4)), ('sugi', (15.0, 13.0))):
    for i, h in enumerate(hs_): obs += tree(kind, i + 1, h, f'{kind}{i + 1}')
for i in (1, 2): obs += azalea(i, f'tsutsuji{i}')
L = Mesh(1); c = L.vert((0, .006, 0)); o = [L.vert((x, 0, -y)) for x, y in leaf_outline(.075)]
for i in range(len(o)): L.face(FALL, (c, o[(i + 1) % len(o)], o[i]), ((0, 0),) * 3)
obs.append(L.build('leaf'))
export('trees', obs, pos=14, uv=11, export_animations=False)
