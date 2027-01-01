"""People: lofted body parts on one skeleton, and the cycles they move in. Shared by traveller.py and visitors.py."""
from common import *
from mathutils import Quaternion

sc = reset(); sc.render.fps = 30
MAT = material('person', rough=.82)
FAR = False     # coarse version: half the sides, no small parts
M, W, TINT = None, [], []       # the mesh being built, W[i] = {bone: weight}, TINT[i] = 1 takes the visitor's own colour, 2 the colour of the lower half
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))


def start(seed=2):
    global M
    M = Mesh(seed); W.clear(); TINT.clear()
    return M


def tint(k, f, *a, **kw):
    """Runs f and marks everything it adds as dyed: 1 upper, 2 lower garment."""
    n = len(M.v); TINT.extend([None] * (n - len(TINT))); r = f(*a, **kw)
    TINT.extend([None] * (len(M.v) - len(TINT)))
    TINT[n:] = [k if t is None else t for t in TINT[n:]]       # a nested call has already marked its own part
    return r


def loft(rings, sides, weights, col, ex=2.0, close=True):
    """rings = (centre, rx, rz[, colour]) from bottom to top; ex > 2 squares the section off."""
    ids = []; sides = max(6, sides // 2) if FAR else sides
    for r in rings:
        (x, y, z), rx, rz = r[:3]; c = hexc(r[3] if len(r) > 3 else col); row = []
        for i in range(sides):
            a = i / sides * math.tau; ca, sa = math.cos(a), math.sin(a)
            p = (x + math.copysign(abs(ca) ** (2 / ex), ca) * rx, y, z + math.copysign(abs(sa) ** (2 / ex), sa) * rz); row.append(M.vert(p, c)); W.append(weights(p))
        ids.append(row)
    f = lambda q: M.face(MAT, tuple(q), ((0, 0),) * len(q), True)
    for a, b in zip(ids, ids[1:]):
        for i in range(sides): j = (i + 1) % sides; f((a[i], b[i], b[j], a[j]))
    if close: f(ids[0]); f(ids[-1][::-1])


def ball(c, rx, ry, rz, w, col, n=14, m=9, lo=0, hi=1, ex=2.0):
    if FAR:
        if max(rx, ry, rz) < .03: return
        m = max(3, m // 2)
    loft([((c[0], c[1] - math.cos((lo + (hi - lo) * i / m) * math.pi) * ry, c[2]), max(.002, math.sin((lo + (hi - lo) * i / m) * math.pi) * rx), max(.002, math.sin((lo + (hi - lo) * i / m) * math.pi) * rz)) for i in range(m + 1)], n, w, col, ex)


def strap(pts, w, h, col):
    """Flat webbing along pts, lying on the chest."""
    n = len(M.v); M.sweep(MAT, pts, rect(w * 2, h * 2, h * .8), up=(0, .25, 1), smooth=True, col=hexc(col)); W.extend({'chest': 1} for _ in range(len(M.v) - n))


one = lambda b: (lambda p: {b: 1})


def finish(name, smooth=True, head=1.14):
    """Scales the head a little about the neck, subdivides, binds the weights."""
    TINT.extend([None] * (len(M.v) - len(TINT))); TINT[:] = [t or 0 for t in TINT]
    for i, w in enumerate(W):
        k = w.get('head', 0) * (head - 1) + 1; x, y, z = M.v[i]; M.v[i] = (x * k, 1.5 + (y - 1.5) * k, z * k)
    M.uv = [tuple((TINT[i] / 2, 0) for i in f) for f in M.f]
    body = M.build(name)
    for i, w in enumerate(W):
        for b, k in w.items():
            if k > 0: (body.vertex_groups.get(b) or body.vertex_groups.new(name=b)).add([i], k, 'REPLACE')
    if smooth:
        body.modifiers.new('s', 'SUBSURF').levels = 1; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.modifier_apply(modifier='s')
    return body


def shade(obs):
    bpy.ops.mesh.primitive_plane_add(size=6); pl = bpy.context.object
    for o in bpy.data.objects: o.hide_render = o not in obs and o is not pl
    for o in obs:
        for q in obs: q.hide_render = q is not o
        bake_ao([o], .5, 128, .45)
    bpy.data.objects.remove(pl)


# ---------------- skeleton
B_ = lambda x, y, z: V((x, -z, y))
arm = bpy.data.armatures.new('rig'); rig = bpy.data.objects.new('rig', arm); bpy.context.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')


def bone(n, a, b, par=None):
    e = arm.edit_bones.new(n); e.head = B_(*a); e.tail = B_(*b)
    if par: e.parent = arm.edit_bones[par]


bone('hips', (0, .9, 0), (0, 1.04, 0)); bone('chest', (0, 1.06, 0), (0, 1.44, 0), 'hips'); bone('head', (0, 1.5, 0), (0, 1.75, 0), 'chest')
for s, S in ((-1, 'R'), (1, 'L')):
    bone('thigh.' + S, (s * .085, .88, 0), (s * .095, .5, .003), 'hips'); bone('shin.' + S, (s * .095, .5, .003), (s * .1, .09, -.01), 'thigh.' + S); bone('foot.' + S, (s * .1, .09, -.01), (s * .1, .02, .11), 'shin.' + S)
    bone('arm.' + S, (s * .208, 1.395, 0), (s * .24, 1.12, 0), 'chest'); bone('fore.' + S, (s * .24, 1.12, 0), (s * .268, .84, .014), 'arm.' + S)
bpy.ops.object.mode_set(mode='OBJECT')


def bind(body): body.parent = rig; body.modifiers.new('a', 'ARMATURE').object = rig


AX = {'x': V((1, 0, 0)), 'y': V((0, 0, 1)), 'z': V((0, -1, 0))}                                    # site axes in Blender space
rig.animation_data_create()


def clip(name, frames, pose):
    act = bpy.data.actions.new(name); rig.animation_data.action = act
    for f in range(frames + 1):
        p = pose(f / frames)
        for b in rig.pose.bones:
            q = Quaternion()
            for ax, a in p.get(b.name, {}).items():
                if ax != 'up': q = Quaternion(AX[ax], a) @ q
            r = b.bone.matrix_local.to_quaternion(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = r.inverted() @ q @ r
            b.keyframe_insert('rotation_quaternion', frame=f)
            if b.name == 'hips': b.location = r.inverted() @ V((0, 0, p.get('hips', {}).get('up', 0))); b.keyframe_insert('location', frame=f)
    rig.animation_data.action = None
    t = rig.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 0, act); t.mute = True


def gait(stride, knee0, knee1, lean, armA, elbow, bob):
    def pose(t):
        a = t * math.tau; p = {'hips': {'up': bob(a), 'y': .1 * math.sin(a) * stride, 'x': lean * .4}, 'chest': {'x': lean, 'y': -.2 * math.sin(a) * stride}, 'head': {'x': -lean * 1.2, 'y': .1 * math.sin(a) * stride}}
        for S, o in (('L', 0), ('R', math.pi)):
            s, c = math.sin(a + o), math.cos(a + o)
            th = -stride * s - .08 - lean * .5; kn = knee0 + knee1 * max(0, c) ** 1.4
            p['thigh.' + S] = {'x': th}; p['shin.' + S] = {'x': kn}; p['foot.' + S] = {'x': -.55 * (th + kn) - .18 * max(0, s) + .35 * max(0, -s) * max(0, c + .3)}
            p['arm.' + S] = {'x': armA * s + .05, 'z': (1 if S == 'L' else -1) * .06}; p['fore.' + S] = {'x': -elbow - .25 * armA * max(0, -s)}
        return p
    return pose


def idle(t):
    b = math.sin(t * math.tau); p = {'hips': {'up': -.006 + .003 * b}, 'chest': {'x': .012 * b}, 'head': {'y': .16 * math.sin(t * math.tau + 1), 'x': -.03}}
    for S, s in (('L', 1), ('R', -1)): p['arm.' + S] = {'x': .03 + .015 * b, 'z': s * .05}; p['fore.' + S] = {'x': -.2}; p['thigh.' + S] = {'x': -.04, 'z': s * .03}; p['shin.' + S] = {'x': .08}; p['foot.' + S] = {'x': -.04}
    return p


def jump(t):
    k = math.sin(t * math.pi); p = {'hips': {'x': .05}, 'chest': {'x': .12}, 'head': {'x': -.12}}
    for S, th, kn in (('L', -.95, 1.25), ('R', -.25, .8)): p['thigh.' + S] = {'x': th * (.6 + .4 * k)}; p['shin.' + S] = {'x': kn * (.6 + .4 * k)}; p['foot.' + S] = {'x': .35}; p['arm.' + S] = {'x': -.7 * k - .2, 'z': (1 if S == 'L' else -1) * (.25 + .25 * k)}; p['fore.' + S] = {'x': -.7}
    return p


