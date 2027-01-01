"""Two Japanese maples, each near / far, and one fallen leaf -> models/momiji.glb.
The spray of leaves on the cards is modelled leaf by leaf and rendered here with Cycles; it stays grey so that the page can tint it by season.
blender -b --python momiji.py"""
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


# ---------------- leaf spray, rendered from above
def emis(c):
    m = bpy.data.materials.new('e'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (c, c, c, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m


shades = [emis(c) for c in (.22, .36, .52, .7, .9)]; vein = emis(.95); twig = emis(.12); tmp = []


def flat(pts, z, m):
    me = bpy.data.meshes.new('l'); me.from_pydata([(x, y, z) for x, y in pts], [], [tuple(range(len(pts)))]); me.materials.append(m)
    o = bpy.data.objects.new('l', me); bpy.context.collection.objects.link(o); tmp.append(o)


def line(a, b, w, z, m):
    d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d) or 1; n = (-d[1] / l * w, d[0] / l * w)
    flat([(a[0] - n[0], a[1] - n[1]), (b[0] - n[0] * .3, b[1] - n[1] * .3), (b[0] + n[0] * .3, b[1] + n[1] * .3), (a[0] + n[0], a[1] + n[1])], z, m)


def put_leaf(x, y, a, r, z):
    c, s = math.cos(a), math.sin(a); R = lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c)
    flat([R(p) for p in leaf_outline(r)], z, shades[min(4, int(z * 18 + rnd.random() * 2.2))])
    for t, l in ((-84, .6), (-42, .78), (0, .9), (42, .78), (84, .6)): t = math.radians(t); line(R((0, 0)), R((math.sin(t) * l * r, math.cos(t) * l * r)), .0035, z + .001, vein)


twigs = [((0, -.98), (0, .55))] + [((0, -.75 + i * .2), (s * (.72 - abs(i - 2.5) * .1), -.42 + i * .22)) for i in range(6) for s in (-1, 1)]
for a, b in twigs: line(a, b, .012, 0, twig)
n = 0
for a, b in twigs:
    for k in range(6):
        t = .2 + .8 * k / 5; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if max(abs(x), abs(y)) > .8: continue
        s = 1 if k % 2 else -1; n += 1; put_leaf(x + s * .03, y, math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2 + s * rnd.uniform(.3, 1.4), rnd.uniform(.12, .19), .01 + n * .0027)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2; cam.location = (0, 0, 5); bpy.context.collection.objects.link(cam)
sc.camera = cam; r = sc.render; r.resolution_x = r.resolution_y = 1024; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; r.filepath = os.path.join(tempfile.gettempdir(), 'spray.png')
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(r.filepath); px = np.empty(1024 * 1024 * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(1024, 1024, 4); os.remove(r.filepath)
al = px[..., 3]; rgb = px[..., :3]; rgb[al < .5] = rgb[al > .9].mean(0)                          # no dark fringe round the leaves
spray = image('spray', rgb, a=np.maximum(al, 1 / 255))
for o in tmp: bpy.data.objects.remove(o)

f1, f2 = noise(31, 26, 3.5), noise(32, 9, 9)
bark = image('bark', ramp(f1 * .7 + f2 * .3, '#4d453d', '#7b7166', '#a39a8d')); bark_n = image('bark_n', normal_map(f1, 3.5), True)
BARK = material('bark', bark, bark_n, rough=1)
LEAF = material('leaves', spray, rough=.75, alpha=True, two=True)
FALL = material('leaf', tint=(.75, .75, .75), rough=.8, two=True)


# ---------------- trees
def maple(seed, h):
    rn = random.Random(seed); segs = []; tips = []

    def grow(p, d, ln, r, lv):
        pts = [p]; n = 5 if lv < 2 else 3
        for i in range(n):                                                                       # branches wander, then level out: the flat tiers of a maple
            d = (d + V((rn.uniform(-.3, .3), rn.uniform(-.12, .16), rn.uniform(-.3, .3))) * (.9 if lv else .5)).normalized()
            if lv: d.y = d.y * .82 + .03; d.normalize()
            pts.append(pts[-1] + d * ln / n)
        segs.append((pts, r, lv))
        if lv >= 2: tips.extend((q, d, lv) for q in pts[1:])
        if lv == 3: return
        k = (5, 6, 4)[lv]
        for i in range(k):
            t = (i + 1) / k if lv else .55 + .45 * i / (k - 1); q = pts[min(n, max(1, round(t * n)))]; a = i * 2.4 + rn.uniform(-.5, .5)
            if lv == 0: e = V((math.cos(a), rn.uniform(.5, .95), math.sin(a)))
            else: side = V((-d.z, 0, d.x)) * (1 if i % 2 else -1); e = d * .75 + side * rn.uniform(.6, 1.1) + V((0, rn.uniform(-.05, .3), 0))
            grow(q, e.normalized(), ln * (1.25, .62, .6)[lv] * rn.uniform(.85, 1.15), r * (.56, .5, .5)[lv], lv + 1)
    grow(V((0, -.3, 0)), V((rn.uniform(-.2, .2), 1, rn.uniform(-.2, .2))).normalized(), h * .34, h * .036, 0)
    ctr = sum((t[0] for t in tips), V()) / len(tips); rad = max((t[0] - ctr).length for t in tips)
    out = []
    for far in (False, True):
        m = Mesh(seed)
        for pts, r, lv in segs:
            if far and lv > 2: continue
            k = len(pts) - 1; sc_ = [1 - .5 * i / k for i in range(k + 1)]
            if lv == 0: sc_[0] = 1.9; sc_[1] = 1.05
            m.sweep(BARK, pts, circle(max(r, .008), (12, 8, 5, 3)[lv] if not far else (7, 4, 3)[lv]), smooth=True, scale=sc_, caps=False, uvs=(1, 1.5), col=(1, 1, 1))
        for i, (q, d, lv) in enumerate(tips):
            for c in range(1 if far else 3 if lv == 2 else 5):
                s = (rn.uniform(.56, .84) if far else rn.uniform(.34, .54)) * h / 7
                yaw = math.atan2(d.x, d.z) + rn.uniform(-1.4, 1.4); tilt = rn.uniform(-.35, .9); roll = rn.uniform(-.7, .7)
                fw = V((math.sin(yaw) * math.cos(tilt), -math.sin(tilt) * .8, math.cos(yaw) * math.cos(tilt))).normalized(); sd = V((math.cos(yaw), math.sin(roll), -math.sin(yaw))).normalized()
                nr = fw.cross(sd).normalized(); nr = nr if nr.y > 0 else -nr
                o = q + V((rn.uniform(-.3, .3), rn.uniform(-.2, .24), rn.uniform(-.3, .3)))
                dp = (o - ctr).length / rad; ao = min(1, max(.2, .3 + .6 * dp + .75 * (o.y - ctr.y) / rad)) * rn.uniform(.68, 1.1); nn = ((o - ctr) / rad + V((0, .45, 0))).normalized()
                # a spray is folded along its twig and droops at the tip, so that it never reads as a flat plate
                k = (-1, 1) if far else (-1, 0, 1); fold, droop = rn.uniform(.2, .55), rn.uniform(.1, .45); W = len(k)
                ids = [m.vert(o + sd * (a * s) + fw * (b * s + s * .7) - nr * (s * (fold * abs(a) + droop * ((b + 1) / 2) ** 2)), (ao,) * 3, tuple((nn + sd * (a * .7) + fw * (b * .35)).normalized())) for b in k for a in k]
                for y in range(W - 1):
                    for x in range(W - 1):
                        g = ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)); m.face(LEAF, tuple(ids[j * W + i_] for i_, j in g), tuple((i_ / (W - 1), j / (W - 1)) for i_, j in g), True)
        for i, x in enumerate(m.n):
            if x is None: m.n[i] = (0, 0, 0)                                                      # zero = keep the computed normal
        out.append(m.build(f'momiji{seed}_{"far" if far else "near"}'))
    return out


obs = maple(1, 7.0) + maple(2, 5.6)
L = Mesh(1); c = L.vert((0, .006, 0)); o = [L.vert((x, 0, -y)) for x, y in leaf_outline(.075)]
for i in range(len(o)): L.face(FALL, (c, o[(i + 1) % len(o)], o[i]), ((0, 0),) * 3)
obs.append(L.build('leaf'))
export('momiji', obs, export_animations=False)
