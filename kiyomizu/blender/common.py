"""Mesh, texture and export helpers for the Kiyomizu models.
Everything is written in the site coordinates of kiyomizu.html (x east, y up, z south, metres)
and moved to Blender axes only in Mesh.build(); the glTF exporter turns it back."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'models')
N = 1024


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type = 'METAL'
        p.get_devices()
        for d in p.devices: d.use = True
        s.cycles.device = 'GPU'
    except TypeError:
        pass  # no Metal: Cycles falls back to the CPU
    s.world = bpy.data.worlds.new('w')
    return s


# ---------------------------------------------------------------- textures (all tile)
def noise(seed, ax, ay, pw=1.3):
    """Tiling noise in 0..1; ax / ay = how many cycles per tile stay strong across and along."""
    f = np.fft.fftfreq(N) * N
    amp = (1 + (f[None, :] / ax) ** 2 + (f[:, None] / ay) ** 2) ** -pw
    amp[0, 0] = 0
    r = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(N, N))) * amp).real
    lo, hi = np.percentile(r, [1, 99])
    return np.clip((r - lo) / (hi - lo), 0, 1)


def ramp(t, *cols):
    c = np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in cols])
    x = np.linspace(0, 1, len(c))
    return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], -1)


def normal_map(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def image(name, rgb, data=False, a=None):
    """rgb rows run bottom to top, like v."""
    im = bpy.data.images.new(name, rgb.shape[1], rgb.shape[0], alpha=a is not None)
    if data: im.colorspace_settings.name = 'Non-Color'
    px = np.ones((*rgb.shape[:2], 4), np.float32)
    px[..., :3] = rgb
    if a is not None: px[..., 3] = a
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def material(name, color=None, nrm=None, tint=(1, 1, 1), rough=.85, metal=0, alpha=False, two=False, nk=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = not two
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Base Color'].default_value = (*tint, 1)
    if color:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = color
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if nrm:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = nrm
        q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nk
        nt.links.new(t.outputs['Color'], q.inputs['Color']); nt.links.new(q.outputs['Normal'], b.inputs['Normal'])
    return m


def hexc(h):
    """sRGB hex -> linear."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


# ---------------------------------------------------------------- geometry
def circle(r, n, r2=None):
    return [(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * (r2 or r)) for i in range(n)]


def rect(w, h, c=.018):
    """Cross-section of a squared timber with a small chamfer that catches the light."""
    a, b = w / 2, h / 2
    c = min(c, a * .4, b * .4)
    return [(a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b)]


class Mesh:
    def __init__(s, seed=1):
        s.v, s.c, s.f, s.uv, s.fm, s.sm, s.mats, s.n = [], [], [], [], [], [], [], []
        s.rnd = random.Random(seed)

    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)

    def vert(s, p, c=(1, 1, 1), n=None):
        s.v.append(tuple(p)); s.c.append(c); s.n.append(n)
        return len(s.v) - 1

    def face(s, m, idx, uv, smooth=False):
        s.f.append(idx); s.uv.append(uv); s.fm.append(s.mat(m)); s.sm.append(smooth)

    def tone(s, k=.13):
        t = 1 - s.rnd.random() * k
        return (t, t * (1 - s.rnd.random() * .03), t * (1 - s.rnd.random() * .05))

    def sweep(s, m, pts, prof, up=(0, 1, 0), smooth=False, scale=None, caps=True, col=None, uvs=(1, 2)):
        """Profile (sideways, up) swept along pts."""
        pts = [V(p) for p in pts]; up = V(up); k = len(prof); col = col or s.tone()
        o = (s.rnd.random() * 8, s.rnd.random() * 8)
        per = [0]
        for i in range(k): per.append(per[-1] + math.dist(prof[i], prof[(i + 1) % k]))
        L = 0; rings = []; frames = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = up - d * up.dot(d)
            if u.length < 1e-3: u = V((0, 0, 1)) - d * d.z
            if u.length < 1e-3: u = V((1, 0, 0))
            u.normalize(); r = u.cross(d)
            if i: L += (p - pts[i - 1]).length
            q = scale[i] if scale else 1
            rings.append(([s.vert(p + r * (a * q) + u * (b * q), col) for a, b in prof], L)); frames.append((p, r, u, q))
        for i in range(len(pts) - 1):
            (A, la), (B, lb) = rings[i], rings[i + 1]
            for j in range(k):
                j2 = (j + 1) % k
                u0, u1 = per[j] / uvs[0] + o[0], per[j + 1] / uvs[0] + o[0]
                s.face(m, (A[j], A[j2], B[j2], B[j]), ((u0, la / uvs[1] + o[1]), (u1, la / uvs[1] + o[1]), (u1, lb / uvs[1] + o[1]), (u0, lb / uvs[1] + o[1])), smooth)
        if caps:
            for (p, r, u, q), rev in ((frames[0], True), (frames[-1], False)):
                ids = [s.vert(p + r * (a * q) + u * (b * q), col) for a, b in prof]
                uv = [(a / uvs[0] + o[0], b / uvs[0] * .2 + o[1]) for a, b in prof]
                s.face(m, tuple(ids[::-1] if rev else ids), tuple(uv[::-1] if rev else uv))

    def beam(s, m, a, b, w, h, seg=1.0, **k):
        a, b = V(a), V(b); n = max(1, round((b - a).length / seg))
        s.sweep(m, [a.lerp(b, i / n) for i in range(n + 1)], rect(w, h), **k)

    def post(s, m, x, z, y0, y1, r, sides=14, seg=.9, taper=1.0, **k):
        n = max(1, round((y1 - y0) / seg))
        s.sweep(m, [(x, y0 + (y1 - y0) * i / n, z) for i in range(n + 1)], circle(r, sides), smooth=True, up=(0, 0, 1),
                scale=[1 + (taper - 1) * i / n for i in range(n + 1)], **k)

    def box(s, m, x0, x1, y0, y1, z0, z1, **k):
        """Axis-aligned piece; the grain runs along its longest side."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0; cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        if dx >= dy and dx >= dz: s.beam(m, (x0, cy, cz), (x1, cy, cz), dz, dy, **k)
        elif dz >= dy: s.beam(m, (cx, cy, z0), (cx, cy, z1), dx, dy, **k)
        else: s.beam(m, (cx, y0, cz), (cx, y1, cz), dx, dz, up=(0, 0, 1), **k)

    def grid(s, m, P, nu, nv, uv, flip=False, smooth=True, col=None):
        """Surface P(u, v) -> point; uv(u, v) -> texture position."""
        W = nu + 1; b = len(s.v)
        for j in range(nv + 1):
            for i in range(nu + 1): s.vert(P(i / nu, j / nv), col(i / nu, j / nv) if col else (1, 1, 1))
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if flip: q.reverse()
                s.face(m, tuple(b + y * W + x for x, y in q), tuple(uv(x / nu, y / nv) for x, y in q), smooth)

    def build(s, name, origin=(0, 0, 0)):
        me = bpy.data.meshes.new(name); ox, oy, oz = origin
        me.from_pydata([(x - ox, -(z - oz), y - oy) for x, y, z in s.v], [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.fm); me.polygons.foreach_set('use_smooth', s.sm)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for f in s.uv for p in f for c in p])
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', [x for c in s.c for x in (*c, 1)])
        me.color_attributes.active_color = ca
        me.validate(); me.update()
        if any(s.n): me.normals_split_custom_set_from_vertices([(n[0], -n[2], n[1]) if n else (0, 0, 0) for n in s.n])      # zero = keep the computed normal
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
        return ob


# ---------------------------------------------------------------- baking and export
def bake_ao(obs, dist, samples=64, floor=.3):
    """Cycles ambient occlusion into the vertex colours, multiplied with the tone already there."""
    sc = bpy.context.scene; sc.cycles.samples = samples
    sc.world.light_settings.distance = dist; sc.render.bake.target = 'VERTEX_COLORS'
    for ob in obs:
        me = ob.data; ao = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ao
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type='AO')
        n = len(me.vertices); a = np.empty(n * 4, np.float32); c = np.empty(n * 4, np.float32)
        me.color_attributes['AO'].data.foreach_get('color', a); me.color_attributes['Col'].data.foreach_get('color', c)
        a, c = a.reshape(-1, 4), c.reshape(-1, 4)
        print(f'AO {ob.name}: {n} verts, mean {a[:, 0].mean():.2f}')
        c[:, :3] *= floor + (1 - floor) * np.clip(a[:, :1], 0, 1)
        me.color_attributes['Col'].data.foreach_set('color', c.ravel())
        me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.active_color = me.color_attributes['Col']


def export(name, obs, pos=15, uv=14, **k):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    path = os.path.join(OUT, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=82,
                              export_vertex_color='ACTIVE', export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                              export_draco_position_quantization=pos, export_draco_texcoord_quantization=uv, export_draco_normal_quantization=8, export_draco_color_quantization=8, export_yup=True, **k)
    tri = sum(len(p.vertices) - 2 for o in obs if o.type == 'MESH' for p in o.data.polygons)
    print(f'EXPORT {name}: {os.path.getsize(path) / 1e6:.2f} MB, {tri} triangles')
