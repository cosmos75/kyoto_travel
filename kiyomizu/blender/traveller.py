"""The traveller: one skinned mesh with idle / walk / run / jump -> models/traveller.glb.
blender -b --python traveller.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils import Quaternion, Matrix

sc = reset(); sc.render.fps = 30
MAT = material('traveller', rough=.82)
M = Mesh(2); W = []      # W[i] = {bone: weight}
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))


def loft(rings, sides, weights, col, ex=2.0, close=True):
    """rings = (centre, rx, rz[, colour]) from bottom to top; ex > 2 squares the section off."""
    ids = []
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
    loft([((c[0], c[1] - math.cos((lo + (hi - lo) * i / m) * math.pi) * ry, c[2]), max(.002, math.sin((lo + (hi - lo) * i / m) * math.pi) * rx), max(.002, math.sin((lo + (hi - lo) * i / m) * math.pi) * rz)) for i in range(m + 1)], n, w, col, ex)


def strap(pts, w, h, col):
    """Flat webbing along pts, lying on the chest."""
    n = len(M.v); M.sweep(MAT, pts, rect(w * 2, h * 2, h * .8), up=(0, .25, 1), smooth=True, col=hexc(col)); W.extend({'chest': 1} for _ in range(len(M.v) - n))


one = lambda b: (lambda p: {b: 1})
JK, JK2, TR, SKIN, HAIR, STRAW, PACK = '#b5452f', '#8f3323', '#39455e', '#e3b794', '#231a15', '#d9c391', '#56614a'


def torso(p): k = sm(.98, 1.16, p[1]); return {'hips': 1 - k, 'chest': k}


loft([((0, y, 0), rx, rz) for y, rx, rz in ((.80, .10, .085), (.84, .158, .108), (.92, .168, .112), (1.0, .155, .105))], 20, one('hips'), TR, 2.3)
# jacket, flaring a little over the hips, with a darker hem and a collar
loft([((0, y, z), rx, rz, c) for y, rx, rz, z, c in ((.875, .172, .118, 0, JK2), (.872, .19, .135, 0, JK2), (.915, .19, .135, 0, JK2), (.92, .188, .133, 0, JK), (1.0, .176, .124, 0, JK), (1.08, .17, .12, 0, JK), (1.18, .182, .126, .004, JK),
      (1.28, .19, .13, .006, JK), (1.35, .186, .122, .002, JK), (1.405, .16, .104, -.004, JK), (1.445, .105, .082, -.01, JK), (1.455, .072, .068, -.008, JK2), (1.50, .068, .066, -.004, JK2), (1.505, .056, .055, -.004, JK2))], 24, torso, JK, 2.35)
for y in range(8): ball((0, .93 + y * .065, .1365 if y < 3 else .131), .008, .012, .006, torso, '#e8d9b8', 6, 3)   # buttons
for s, S in ((-1, 'R'), (1, 'L')):
    def leg(p, S=S): k = sm(.56, .44, p[1]); h = sm(.80, .92, p[1]); return {'hips': h * .6, 'thigh.' + S: (1 - k) * (1 - h * .6), 'shin.' + S: k}
    loft([((s * x, y, z), r, r * 1.06, c) for y, x, r, z, c in ((.085, .1, .05, -.012, TR), (.08, .1, .063, -.01, '#2c364b'), (.115, .1, .063, -.01, '#2c364b'), (.12, .1, .061, -.01, TR), (.3, .098, .063, -.012, TR), (.42, .096, .064, -.004, TR), (.5, .095, .069, .004, TR),
          (.58, .094, .073, .004, TR), (.7, .09, .082, .002, TR), (.82, .084, .09, 0, TR), (.9, .078, .088, 0, TR))], 14, leg, TR)
    loft([((s * .102, y, z), rx, rz, c) for y, rx, rz, z, c in ((0, .046, .128, .036, '#efe8da'), (.022, .052, .136, .036, '#efe8da'), (.024, .049, .131, .036, '#7a5236'), (.055, .047, .118, .028, '#7a5236'), (.085, .044, .078, -.004, '#7a5236'), (.12, .045, .058, -.014, '#6a452c'))], 16, one('foot.' + S), '#7a5236', 2.5)

    def arm(p, S=S):
        k = sm(1.17, 1.07, p[1]); h = sm(1.34, 1.43, p[1]); return {'chest': h * .55, 'arm.' + S: (1 - k) * (1 - h * .55), 'fore.' + S: k}
    A = lambda y: s * (.196 + (1.4 - y) * .115)
    loft([((A(y) - s * o, y, z), r, r * 1.08, c) for y, r, z, o, c in ((.875, .03, .012, 0, JK2), (.87, .04, .012, 0, JK2), (.91, .04, .011, 0, JK2), (.914, .039, .01, 0, JK), (1.0, .042, .004, 0, JK), (1.1, .046, 0, 0, JK), (1.2, .05, 0, 0, JK), (1.3, .054, 0, .004, JK), (1.36, .056, 0, .012, JK), (1.4, .052, 0, .026, JK), (1.425, .036, 0, .046, JK), (1.436, .012, 0, .06, JK))], 14, arm, JK)
    ball((A(.83), .835, .016), .026, .055, .038, one('fore.' + S), SKIN, 10, 7); ball((A(.85) - s * .012, .845, .05), .013, .034, .014, one('fore.' + S), SKIN, 7, 5)
    # pack straps
    strap([(s * x, y, z) for x, y, z in ((.118, 1.06, -.15), (.15, 1.07, .0), (.14, 1.1, .1), (.122, 1.18, .134), (.112, 1.28, .143), (.106, 1.36, .13), (.104, 1.42, .075), (.104, 1.445, .0), (.108, 1.41, -.1), (.11, 1.36, -.15))], .021, .009, '#3d4636')
    ball((s * .033, 1.632, .092), .0085, .013, .006, one('head'), '#1c1512', 8, 5); ball((s * .034, 1.66, .0905), .016, .0035, .006, one('head'), HAIR, 8, 3); ball((s * .09, 1.62, -.002), .012, .026, .018, one('head'), SKIN, 8, 5)
    ball((s * .043, 1.597, .081), .014, .008, .006, one('head'), '#e6a088', 8, 4)
loft([((0, 1.46, -.006), .045, .046), ((0, 1.53, .0), .043, .045), ((0, 1.56, .006), .045, .05)], 12, lambda p: (lambda k: {'chest': 1 - k, 'head': k})(sm(1.46, 1.53, p[1])), SKIN)
loft([((0, y, z), rx, rz) for y, rx, rz, z in ((1.512, .018, .02, .045), (1.522, .038, .045, .034), (1.545, .058, .068, .022), (1.58, .076, .086, .01), (1.625, .085, .097, .002), (1.675, .087, .098, 0), (1.72, .076, .086, -.002), (1.75, .045, .05, -.002))], 20, one('head'), SKIN)
ball((0, 1.612, .1), .0095, .017, .0135, one('head'), '#dba985', 8, 5); ball((0, 1.573, .09), .016, .0035, .005, one('head'), '#b0604e', 8, 3)
loft([((0, y, z), rx, rz) for y, rx, rz, z in ((1.535, .05, .03, -.058), (1.55, .078, .055, -.048), (1.6, .092, .078, -.036), (1.66, .096, .094, -.022), (1.71, .09, .1, -.01), (1.75, .06, .066, -.006), (1.765, .02, .02, -.006))], 20, one('head'), HAIR)
for s in (-1, 1): ball((s * .05, 1.695, .07), .045, .022, .03, one('head'), HAIR, 10, 5)            # fringe
# straw hat
loft([((0, y, z), rx, rz, c) for y, rx, rz, z, c in ((1.703, .1, .11, -.002, STRAW), (1.694, .2, .205, 0, STRAW), (1.7, .208, .213, 0, '#c2aa76'), (1.712, .2, .205, 0, STRAW), (1.722, .108, .118, -.002, STRAW), (1.724, .106, .116, -.002, '#7c2f24'), (1.752, .103, .113, -.002, '#7c2f24'), (1.754, .102, .112, -.002, STRAW), (1.79, .094, .104, -.002, STRAW), (1.808, .07, .08, -.002, STRAW), (1.812, .02, .02, -.002, STRAW))], 26, one('head'), STRAW)
# backpack with pocket, bedroll and flap
loft([((0, y, -.195), rx, rz) for y, rx, rz in ((1.0, .1, .05), (1.015, .128, .07), (1.1, .136, .08), (1.28, .132, .076), (1.37, .118, .066), (1.4, .08, .045))], 20, one('chest'), PACK, 4)
loft([((0, y, -.27), rx, rz) for y, rx, rz in ((1.04, .07, .02), (1.05, .092, .032), (1.16, .092, .032), (1.175, .07, .02))], 16, one('chest'), '#6b7659', 4)
loft([((0, y, -.2), rx, rz) for y, rx, rz in ((1.285, .139, .084), (1.3, .142, .088), (1.37, .13, .078), (1.41, .09, .052), (1.415, .02, .02))], 20, one('chest'), '#454f3b', 4)
n0 = len(M.v); ball((0, 0, 0), .05, .17, .05, one('chest'), '#a8906a', 14, 8, ex=2)
for i in range(n0, len(M.v)): x, y, z = M.v[i]; M.v[i] = (max(-.15, min(.15, y)), .985 + x, -.19 + z)

for i, w in enumerate(W):
    k = w.get('head', 0) * .14 + 1; x, y, z = M.v[i]; M.v[i] = (x * k, 1.5 + (y - 1.5) * k, z * k)
body = M.build('traveller')
sub = body.modifiers.new('s', 'SUBSURF'); sub.levels = 1
for i, w in enumerate(W):
    for b, k in w.items():
        if k > 0: (body.vertex_groups.get(b) or body.vertex_groups.new(name=b)).add([i], k, 'REPLACE')
bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.modifier_apply(modifier='s')
bpy.ops.mesh.primitive_plane_add(size=6); pl = bpy.context.object
bake_ao([body], .5, 128, .45); bpy.data.objects.remove(pl)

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
body.parent = rig; body.modifiers.new('a', 'ARMATURE').object = rig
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


clip('idle', 120, idle); clip('walk', 30, gait(.5, .1, .85, .05, .5, .22, lambda a: -.012 - .022 * math.sin(a) ** 2))
clip('run', 20, gait(.85, .28, 1.35, .2, .85, 1.25, lambda a: -.05 + .045 * math.cos(2 * a - .6))); clip('jump', 20, jump)
export('traveller', [rig, body], export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True)
