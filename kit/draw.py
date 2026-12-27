"""Drawing tools: solid shapes with ink outlines and two-tone shadows. Everything in a scene is made from these."""
import bpy, math, glob, random
from mathutils import Vector, Matrix, noise
HR = Vector((.248, .236, .282)) # half the width, depth and height of a head
# One light colours the whole picture. tint: the main light; warm: lamps you switch on; edge: the thin bright line round people; haze: what far things fade into
MOODS = dict(
    day=dict(tint=(1.02, 1.0, .96), warm=(1.25, 1.05, .75), edge='#fffbe8', haze='#cfe4f5', fog=.30, sun=(48, -40)),
    rainy=dict(tint=(.74, .83, .95), warm=(1.35, 1.02, .66), edge='#dcecff', haze='#8fa6bd', fog=.46, sun=(30, -30)),
    morning=dict(tint=(1.08, .95, .80), warm=(1.35, 1.05, .70), edge='#fff0c0', haze='#ffd9a0', fog=.26, sun=(54, -38)),
    evening=dict(tint=(1.10, .74, .62), warm=(1.40, 1.02, .62), edge='#ffc98a', haze='#8a4f86', fog=.34, sun=(56, 38)),
    night=dict(tint=(.47, .48, .80), warm=(1.35, 1.02, .62), edge='#a9c4ff', haze='#3a4c96', fog=.30, sun=(52, -42)))
MOOD = dict(MOODS['day']); FOG = [.6, 2.4] # from here back to there
MATS = {}
def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
PAINT = [False]
def toon(name, col, shade=None, stripe=None, flat=False, cloth=0, soft=False): # soft: a lighter shadow, for skin and fur
    if name in MATS: return MATS[name]
    paint = PAINT[0]
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True; n = m.node_tree; n.nodes.clear(); L = n.links.new
    out = n.nodes.new('ShaderNodeOutputMaterial'); em = n.nodes.new('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); c = lin(col)
    if flat: em.inputs[0].default_value = c; return m
    s = lin(shade) if shade else (c[0] * .60, c[1] * .52, c[2] * .66, 1); s = (c[0] * .60, c[1] * .47, c[2] * .56, 1) if soft else (s[0] * .72, s[1] * .64, s[2] * .86, 1)
    d = n.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1)
    if cloth or paint: # folds in cloth, or a brushed edge on painted things: both only bend where the shadow falls
        tc = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); L(tc.outputs['Generated' if cloth else 'Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (2.2, 2.2, 5.5) if cloth else (1.6, 1.6, 7)
        ns = n.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.6 if cloth else 2.2; ns.inputs['Detail'].default_value = 1.5 if cloth else 5; L(mp.outputs[0], ns.inputs[0])
        bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = cloth or .25; bp.inputs['Distance'].default_value = .12 if cloth else .05; L(ns.outputs[0], bp.inputs['Height']); L(bp.outputs[0], d.inputs['Normal'])
    r = n.nodes.new('ShaderNodeShaderToRGB'); L(d.outputs[0], r.inputs[0]); w = n.nodes.new('ShaderNodeSeparateColor'); L(r.outputs[0], w.inputs[0]) # red = the main light, green = lamps, blue = the edge light
    st = n.nodes.new('ShaderNodeMapRange'); st.inputs[1].default_value = .34; st.inputs[2].default_value = .355; L(w.outputs[0], st.inputs[0])
    mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(st.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = s; mx.inputs[7].default_value = c; res = mx.outputs[2]
    if stripe:
        tc = n.nodes.new('ShaderNodeTexCoord'); sp = n.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0])
        a = n.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = stripe[1]; L(sp.outputs[stripe[2]], a.inputs[0])
        f = n.nodes.new('ShaderNodeMath'); f.operation = 'FRACT'; L(a.outputs[0], f.inputs[0]); g = n.nodes.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = stripe[3]; L(f.outputs[0], g.inputs[0])
        k = n.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; L(g.outputs[0], k.inputs[0]); L(res, k.inputs[6]); k.inputs[7].default_value = lin(stripe[0]); res = k.outputs[2]
    if paint: # uneven brushed colour
        g = n.nodes.new('ShaderNodeMapRange'); g.inputs[1].default_value = .30; g.inputs[2].default_value = .72; g.inputs[3].default_value = .74; g.inputs[4].default_value = 1.12; L(ns.outputs[0], g.inputs[0])
        k = n.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; L(res, k.inputs[0]); L(g.outputs[0], k.inputs['Scale']); res = k.outputs[0]
    L(light(n, L, res, w, c, g.outputs[0] if paint else None), em.inputs[0]); return m
def light(n, L, res, w, c, brush):
    def tint(src, t): k = n.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; L(src, k.inputs[0]); k.inputs[1].default_value = t; return k.outputs[0]
    def ramp(src, a, b, v=1): k = n.nodes.new('ShaderNodeMapRange'); k.inputs[1].default_value = a; k.inputs[2].default_value = b; k.inputs[4].default_value = v; L(src, k.inputs[0]); return k.outputs[0]
    def mix(f, a, b):
        k = n.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; L(f, k.inputs[0]); L(a, k.inputs[6])
        if hasattr(b, 'links'): L(b, k.inputs[7])
        else: k.inputs[7].default_value = b
        return k.outputs[2]
    if brush: k = n.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs[0].default_value = c[:3]; L(brush, k.inputs['Scale']); base = k.outputs[0]
    else: k = n.nodes.new('ShaderNodeRGB'); k.outputs[0].default_value = c; base = k.outputs[0]
    out = tint(res, MOOD['tint'])
    if brush: cd = n.nodes.new('ShaderNodeNewGeometry'); xy = n.nodes.new('ShaderNodeSeparateXYZ'); L(cd.outputs['Position'], xy.inputs[0]); out = mix(ramp(xy.outputs[1], FOG[0], FOG[1], MOOD['fog']), out, lin(MOOD['haze']))
    out = mix(ramp(w.outputs[1], .16, .24), out, tint(base, tuple(x * .66 for x in MOOD['warm']))); out = mix(ramp(w.outputs[1], .46, .54), out, tint(base, MOOD['warm']))
    if not brush:
        lw = n.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = n.nodes.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; L(ramp(lw.outputs['Facing'], .62, .66), f.inputs[0]); L(ramp(w.outputs[2], .30, .34), f.inputs[1]); out = mix(f.outputs[0], out, lin(MOOD['edge']))
    return out
def ink():
    if 'ink' in MATS: return MATS['ink']
    m = toon('ink', '#1f1226', flat=True); m.use_backface_culling = True; m.use_backface_culling_shadow = True; return m
def vary(o, s, seed=0): # a brush line: thick here, thin there
    g = o.vertex_groups.new(name='inkw'); k = 7 if len(o.data.vertices) > 60 else 2
    for v in o.data.vertices: g.add([v.index], max(0, min(1, .55 + 1.1 * noise.noise(v.co * k + Vector((seed, 3.1, 7.7))))), 'REPLACE')
    s.vertex_group = 'inkw'; s.thickness_vertex_group = .22
def outline(o, t=.007):
    t *= .95 if PAINT[0] else 2.0 # thin lines on the room, thick ones on the cast
    o.data.materials.append(ink()); s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = t; s.offset = 1; s.use_flip_normals = True; s.material_offset = len(o.data.materials) - 1; s.use_rim = False; vary(o, s)
def obj(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.materials.append(mat); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def ell(c, r, seg=28, rings=18, rot=None):
    V, F = [], []; R = rot or Matrix.Identity(3)
    for i in range(rings + 1):
        a = math.pi * i / rings
        for j in range(seg):
            b = 2 * math.pi * j / seg; V.append(Vector(c) + R @ Vector((r[0] * math.sin(a) * math.cos(b), r[1] * math.sin(a) * math.sin(b), r[2] * math.cos(a))))
    for i in range(rings):
        for j in range(seg): F.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg))
    return V, F
def cap(a, b, ra, rb, n=12):
    a, b = Vector(a), Vector(b); V, F = [], []
    for i in range(n + 1): v, f = ell(a.lerp(b, i / n), [ra + (rb - ra) * i / n] * 3, 18, 12); F += [tuple(x + len(V) for x in q) for q in f]; V += v
    return V, F
def rod(a, b, ra, rb=None, seg=32): # a smooth stick with round ends, thicker at one end if you like
    a, b = Vector(a), Vector(b); rb = ra if rb is None else rb; t = (b - a).normalized(); u = t.cross(Vector((0, 1, 0)) if abs(t.y) < .8 else Vector((0, 0, 1))).normalized(); w = t.cross(u); V, F = [], []; H = [i / 8 * math.pi / 2 for i in range(9)]
    R = [(a - t * ra * math.cos(h), max(.0004, ra * math.sin(h))) for h in H] + [(a.lerp(b, i / 10), ra + (rb - ra) * i / 10) for i in range(1, 10)] + [(b + t * rb * math.cos(h), max(.0004, rb * math.sin(h))) for h in H[::-1]]
    for c, r in R: V += [c + (u * math.cos(2 * math.pi * j / seg) + w * math.sin(2 * math.pi * j / seg)) * r for j in range(seg)]
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(R) - 1) for j in range(seg)]; return V, F
def tube(pts, r, n=10, closed=False):
    pts = [Vector(p) for p in pts]; V, F = [], []; N = len(pts)
    for i, p in enumerate(pts):
        a = pts[(i - 1) % N if closed else max(0, i - 1)]; b = pts[(i + 1) % N if closed else min(N - 1, i + 1)]; t = (b - a).normalized(); u = t.cross(Vector((0, 1, 0)) if abs(t.y) < .8 else Vector((0, 0, 1))).normalized(); w = t.cross(u)
        V += [p + (u * math.cos(2 * math.pi * j / n) + w * math.sin(2 * math.pi * j / n)) * r for j in range(n)]
    for i in range(N if closed else N - 1):
        for j in range(n): k = (i + 1) % N; F.append((i * n + j, i * n + (j + 1) % n, k * n + (j + 1) % n, k * n + j))
    if not closed: F += [tuple(range(n))[::-1], tuple((N - 1) * n + j for j in range(n))]
    return V, F
def fuse(name, parts, mat, voxel=.012, smooth=8, extra=None):
    """melt simple shapes into one smooth skin"""
    V, F = [], []
    for v, f in parts: F += [tuple(x + len(V) for x in q) for q in f]; V += v
    o = obj(name, V, F, mat); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True; bpy.ops.object.modifier_apply(modifier='r')
    if smooth: m = o.modifiers.new('s', 'SMOOTH'); m.iterations = smooth; m.factor = .5; bpy.ops.object.modifier_apply(modifier='s')
    return o
def segd(p, a, b):
    ab = b - a; t = max(0, min(1, (p - a).dot(ab) / max(ab.length_squared, 1e-9))); return (p - a - ab * t).length
def bind(o, arm, bones, soft=.035):
    B = [(b, arm.data.bones[b].head_local.copy(), arm.data.bones[b].tail_local.copy()) for b in bones]; G = {b: o.vertex_groups.new(name=b) for b in bones}
    for v in o.data.vertices:
        d = [(segd(v.co, h, t), b) for b, h, t in B]; m = min(d)[0]; w = [(math.exp(-(x - m) / soft), b) for x, b in d]; w = sorted(w)[-4:]; s = sum(x for x, _ in w)
        for x, b in w:
            if x / s > .01: G[b].add([v.index], x / s, 'REPLACE')
    m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm; o.parent = arm
def surf(x, z, off): # a point on the front of the face, in head space
    k = max(0, 1 - (x / HR.x) ** 2 - (z / HR.z) ** 2); return Vector((x, -HR.y * math.sqrt(k) - off, z))
def decal(pts, off, rings=6):
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts); n = len(pts); V = [surf(cx, cz, off)]; F = []
    for k in range(1, rings + 1): V += [surf(cx + (x - cx) * k / rings, cz + (z - cz) * k / rings, off) for x, z in pts]
    for j in range(n): F.append((0, 1 + j, 1 + (j + 1) % n))
    for k in range(rings - 1):
        for j in range(n): a = 1 + k * n; F.append((a + j, a + n + j, a + n + (j + 1) % n, a + (j + 1) % n))
    return V, F
def ribbon(pts, w, off):
    V, F = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1; ww = w * (.45 + .55 * math.sin(math.pi * min(1, max(0, (i + .6) / len(pts)))) ** .5)
        V += [surf(p[0] - dz / l * ww, p[1] + dx / l * ww, off), surf(p[0] + dz / l * ww, p[1] - dx / l * ww, off)]
        if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    return V, F
def multi(name, parts, parent):
    V, F, I, M = [], [], [], []
    for (v, f), m in parts:
        if m not in M: M.append(m)
        F += [tuple(x + len(V) for x in q) for q in f]; I += [M.index(m)] * len(f); V += v
    o = obj(name, V, F, M[0]); [o.data.materials.append(m) for m in M[1:]]; o.data.polygons.foreach_set('material_index', I); o.parent = parent; return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .05; bpy.context.scene.collection.objects.link(e); e.location = loc; e.parent = parent; return e
def arc(w, h0, h1, z, n=24): return [(-w + 2 * w * i / n, z + h0 + (h1 - h0) * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
def blob(w, top, bot, z, n=40, cx=0):
    P = []
    for i in range(n):
        a = 2 * math.pi * i / n; s = math.sin(a); P.append((cx + w * math.cos(a), z + (top if s > 0 else bot) * s))
    return P
def eye(name, parent, x, z, y, r, iris, skin, lidc, lash=None):
    g = empty(name, (x, y, z), parent); g.scale = r
    w = obj(name + '-white', *ell((0, 0, 0), (1, 1, 1)), toon('white', '#fffdf6', flat=True)); w.parent = g
    pv = empty(name + '-look', (0, 0, 0), g)
    p = obj(name + '-pupil', *ell((0, -.62, 0), (.60, .46, .60)), toon('pupil' + iris, iris, flat=True)); p.parent = pv
    h = obj(name + '-glint', *ell((-.22, -1.0, .24), (.17, .05, .17), 14, 8), toon('glint', '#ffffff', flat=True)); h.parent = pv
    V, F = ell((0, 0, 0), (1.12, 1.20, 1.12), 28, 20); keep = {i for i, v in enumerate(V) if v.z > -.02}
    lids = []
    for k, s in (('up', 1), ('lo', -1)):
        ids = [i for i, v in enumerate(V) if v.z * s > -.03]; mp = {a: b for b, a in enumerate(ids)}
        l = obj(f'{name}-{k}', [V[i] for i in ids], [tuple(mp[i] for i in f) for f in F if all(i in mp for i in f)], lidc); l.parent = g; lids.append(l)
        e = [Vector((1.12 * math.cos(a), -1.20 * math.sin(a), 0)) for a in [math.pi * q / 24 for q in range(25)]]
        if k == 'up':
            vv, ff = tube(e, .085)
            t = obj(name + '-lash', vv, ff, lash or ink_flat()); t.parent = l
    return dict(g=g, look=pv, up=lids[0], lo=lids[1])
def ink_flat(): return toon('inkf', '#3a2038', flat=True)

def rim(o, t=.006): # a pale line, for dark skin
    m = MATS.get('rim') or toon('rim', MOOD['edge'], flat=True); m.use_backface_culling = True; m.use_backface_culling_shadow = True
    o.data.materials.append(m); s = o.modifiers.new('rim', 'SOLIDIFY'); s.thickness = t * 1.35; s.offset = 1; s.use_flip_normals = True; s.material_offset = len(o.data.materials) - 1; s.use_rim = False; vary(o, s, 5)
def glow(name, c, r, col, a, sq=(1, 1)): # a soft pool of light on a card that faces the camera
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'; n = m.node_tree; n.nodes.clear(); K = n.links.new; tc = n.nodes.new('ShaderNodeTexCoord'); g = n.nodes.new('ShaderNodeVectorMath'); g.operation = 'LENGTH'; K(tc.outputs['Object'], g.inputs[0])
    mr = n.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 1; mr.inputs[3].default_value = a; mr.inputs[4].default_value = 0; K(g.outputs['Value'], mr.inputs[0])
    e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = lin(col); t = n.nodes.new('ShaderNodeBsdfTransparent'); x = n.nodes.new('ShaderNodeAddShader'); K(mr.outputs[0], e.inputs[1]); K(t.outputs[0], x.inputs[0]); K(e.outputs[0], x.inputs[1]); o = n.nodes.new('ShaderNodeOutputMaterial'); K(x.outputs[0], o.inputs[0])
    b = obj(name, [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], m, False); b.location = c; b.scale = (r * sq[0], 1, r * sq[1]); b.visible_shadow = False; return b
def box(name, c, s, mat, bev=.03, ol=.007, rot=0):
    x, y, z = [q / 2 for q in s]; o = obj(name, [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, False); o.location = c; o.rotation_euler = (0, 0, rot) if not isinstance(rot, tuple) else rot
    if bev: m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = 5; m.limit_method = 'NONE'; o.data.shade_smooth()
    if ol: outline(o, ol)
    return o
def aim(cam, pos, at, lens): cam.location = pos; cam.data.lens = lens; cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
class painted: # with painted(): things made here belong to the room (thin lines, brushed colour, haze)
    def __enter__(self): self.was = PAINT[0]; PAINT[0] = True
    def __exit__(self, *a): PAINT[0] = self.was
