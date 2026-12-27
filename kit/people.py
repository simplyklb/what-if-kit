"""People, pets and things that act. You say what happens and when; finish() turns it into movement."""
import zlib, os; from draw import *
FPS = 24; fr = lambda t: round(t * FPS) + 1; rad = math.radians
way = lambda a: Vector((math.sin(rad(a)), -math.cos(rad(a)), 0)) # 0 faces the camera, 90 the right of the picture, -90 the left, 180 away
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0, min(1, u)))
FILM = [None]; WARN = []; HEAD = (.248, .236, .282) # half the width, depth and height of a head
def warn(s):
    if s not in WARN: WARN.append(s)
def key(o, path, t, v, idx=None):
    if idx is None: setattr(o, path, v); o.keyframe_insert(path, frame=fr(t))
    else: getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=fr(t))
def hold(o, path, ks, idx=None, move=.17): # stay, then move quickly
    last = None
    for t, v in sorted(ks, key=lambda k: k[0]):
        if last is not None and t > 0 and any(abs(s['t'] - t) < .03 for s in FILM[0].shots): key(o, path, t - 1 / FPS, last[1], idx) # on a cut: no travel
        elif last is not None and t > 0 and v != last[1]: key(o, path, max(t, last[0] + .02), last[1], idx); t += move
        key(o, path, t, v, idx); last = (t, v)
def linear(o):
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def showing(objs, on): # on = [(time, True or False)]
    for o in objs:
        for t, v in on: key(o, 'hide_render', t, not v)
# name: mouth, upper lid (0 open, 1 shut), lower lid, eyebrow height, eyebrow tilt (+ worried, - angry)
FEEL = dict(calm=('flat', .12, .05, 0, 0), happy=('smile', .08, .25, .018, .05), grin=('grin', .05, .42, .026, .05), sad=('sad', .34, .05, .012, .40), worried=('wavy', 0, .05, .024, .38), surprised=('oh', 0, 0, .036, .10), shout=('open', 0, 0, .030, -.10),
            angry=('sad', .36, .30, -.010, -.42), annoyed=('flat', .46, .20, -.004, -.20), bored=('flat', .52, .10, .002, 0), sleepy=('flat', .72, .10, .008, .12), asleep=('flat', 1, .95, 0, .10), proud=('smile', .55, .40, .022, .04), chew=('chew', .30, .35, .010, .05), talk=('talk', .10, .08, .012, .04))
class Face:
    def build(self, h, dark, skin, lid, ey, br, mz, iris, k=1): # h: what the face sits on
        self.h = h; pale = toon('pale', '#fffaf0', flat=True) if dark else ink_flat(); q = self.name
        self.E = [eye(f'{q}-eye{s}', h, s * ey[0], ey[1], ey[2], ey[3], iris, None, lid, pale) for s in (-1, 1)]; self.BR = []
        for s in (-1, 1):
            p = empty(q + '-brow', surf(s * br[0], br[1], .014), h); o = obj('brow', *tube([Vector((-.045 + .09 * i / 12, .010 * (i / 6 - 1) ** 2, .012 * (1 - (i / 6 - 1) ** 2))) for i in range(13)], .0085), pale); o.parent = p; self.BR.append(p)
        dk, tg, tt = toon('mouthin', '#7d2036', flat=True), toon('tongue', '#f0757c', flat=True), toon('teeth', '#fffdf6', flat=True); z = mz
        line = lambda pts, w=.0062: [(ribbon(pts, w, .003), pale)]
        op = lambda w, t, b: [(decal(blob(w + .010, t + .010, b + .010, z), .003), pale), (decal(blob(w, t, b, z), .0042), dk), (decal(blob(w * .62, b * .34, b * .30, z - b * .62), .0054), tg)]
        M = dict(flat=line(arc(.038, 0, 0, z)), smile=line(arc(.056, .014, -.014, z)), sad=line(arc(.040, -.014, .008, z)), wavy=line([(x * .001, z + .008 * math.sin(x * .125)) for x in range(-50, 51, 3)]), oh=op(.020, .022, .026), open=op(.050, .030, .045), t1=op(.034, .012, .020), t2=op(.024, .018, .024),
                 grin=[(decal(blob(.066, .014, .046, z), .003), pale), (decal(blob(.058, .008, .038, z), .0042), dk), (decal(blob(.050, .006, .012, z - .002), .0054), tt)],
                 c1=line([(x * .001, z + .006 * math.sin((x + 34) * .046)) for x in range(-34, 35, 4)]), c2=line([(x * .001 + .010, z - .006 - .006 * math.sin((x + 30) * .052)) for x in range(-30, 31, 4)]))
        self.M = {k: multi(f'{q}-m-{k}', v, h) for k, v in M.items()}
    def start(self, name): self.name = name; self.feel = [(0, 'calm')]; self.looks = []; self.R = random.Random(zlib.crc32(name.encode())); self.away = []; FILM[0].cast.append(self)
    def mood(self, t, how): assert how in FEEL, f'{how}: moods are ' + ', '.join(FEEL); self.feel.append((t, how))
    def look(self, t, at): self.looks.append((t, at)) # a person, pet, thing, point, 'camera', or 'left' 'right' 'up' 'down' 'ahead'
    def hide(self, t):
        if t > 0 and not self.away: self.away.append((0, True))
        self.away.append((t, False))
    def show(self, t):
        if not self.away: self.away = [(0, False)]
        self.away.append((t, True))
    def aimed(self, t, at): # how far to turn (radians): sideways, down
        W = dict(left=(-.7, 0), right=(.7, 0), up=(0, -.5), down=(0, .5), ahead=(0, 0))
        if isinstance(at, str) and at in W: return W[at]
        if any(k == 'lie' and a <= t < b for a, b, k in getattr(self, 'low', [])): return (1.05 if self.facing(t) > 0 else -1.05), 0 # lying down: the face turns to us
        p = FILM[0].camera_at(t) if isinstance(at, str) else at.top(t) if hasattr(at, 'top') else Vector(at); d = p - self.top(t); a = math.atan2(d.x, -d.y) - rad(self.facing(t)); a = (a + math.pi) % (2 * math.pi) - math.pi; return a, -math.atan2(d.z, math.hypot(d.x, d.y))
    def act(self, end, turn=.85): # eyes, lids, brows, mouth, head
        F = sorted(self.feel, key=lambda x: x[0]); at = lambda t: [k for k in F if k[0] <= t + .001][-1][1]; prev = None
        for f in range(1, fr(end) + 1):
            t = (f - 1) / FPS + .021; m = FEEL[at(t)][0]; m = ('c1', 'c2')[int(t / .17) % 2] if m == 'chew' else ('t1', 't2', 'flat', 't2')[int(t / .11) % 4] if m == 'talk' else m
            if m != prev and self.M:
                for n, o in self.M.items(): o.hide_render = n != m; o.keyframe_insert('hide_render', frame=f)
                prev = m
        B = []; t = self.R.uniform(.7, 2)
        while t < end - .3:
            if not any(-.25 < t - s['t'] < .7 for s in FILM[0].shots) and FEEL[at(t)][1] < .9 and FEEL[at(t + .3)] == FEEL[at(t - .2)]: B.append(t)
            t += self.R.uniform(1.5, 3.4)
        for e in self.E:
            hold(e['up'], 'rotation_euler', [(t, -1.05 + 1.30 * FEEL[m][1]) for t, m in F], 0, .12); hold(e['lo'], 'rotation_euler', [(t, 1.05 - .85 * FEEL[m][2]) for t, m in F], 0, .12); kids = [c for c in e['look'].children]
            for t, m in F: [key(c, 'hide_render', t + (.08 if m == 'asleep' else 0), m == 'asleep') for c in kids]
            for t in B:
                _, u, l, _, _ = FEEL[at(t)]; t = round(t * FPS) / FPS; N = 1 / FPS # the pupils are hidden only while the eye is fully shut
                for c in kids: [key(c, 'hide_render', t + q, v) for q, v in ((-N, False), (0, True), (2 * N, False))]
                for q, uu, ll in ((-N, u, l), (0, 1, .95), (N, 1, .95), (4 * N, u, l)): key(e['up'], 'rotation_euler', t + q, -1.05 + 1.30 * uu, 0); key(e['lo'], 'rotation_euler', t + q, 1.05 - .85 * ll, 0)
        for p, s in zip(self.BR, (-1, 1)): z0 = p.location.z; hold(p, 'location', [(t, z0 + FEEL[m][3]) for t, m in F], 2, .10); hold(p, 'rotation_euler', [(t, s * FEEL[m][4]) for t, m in F], 1, .10)
        L = sorted(self.looks, key=lambda x: x[0]); L = L if L and L[0][0] <= 0 else [(0, 'ahead')] + L; K, Y = [], []
        cuts = [s['t'] for s in FILM[0].shots if s['t'] > 0]; T = sorted({t for t, _ in L} | set(cuts) | {round(.9 * i, 2) for i in range(1, int(end / .9) + 1)}); T = [t for i, t in enumerate(T) if t in dict(L) or t in cuts or all(abs(t - q) > .35 for q in list(dict(L)) + cuts)]
        for t in [0] + T:
            a = [k for k in L if k[0] <= t + .001][-1][1]; y, p = self.aimed(t, a); lying = isinstance(self, Person) and self.top(t).z - self.at(t).z < .5; hy = max(-1.1, min(1.1, y)) if lying else max(-turn, min(turn, y * .72)); fa = (self.facing(t) + 180) % 360 - 180
            if isinstance(self, (Person, Pet)) and abs(fa) < 125 and not lying: hy = max(-1.05, min(1.05, max(rad(-56 - fa), min(rad(56 - fa), hy)))) # keep the face where we can see it; the eyes do the rest
            hp = max(-.35, min(.20, p * .5)); K.append((t, (hp + self.R.uniform(-.03, .03), self.R.uniform(-.07, .07), hy + self.R.uniform(-.03, .03)))); Y.append((t, (max(-.36, min(.36, (y - hy) * .9)), 0, max(-.24, min(.24, -(p - hp) * .8)))))
        if self.nod: hold(self.nod, 'rotation_euler', K, move=.24)
        for e in self.E: hold(e['look'], 'location', Y, move=.09)
    nod = None
class Mover: # anything that has a place
    def place(self, at, face): self.P = [(0, Vector((*at, 0)) if len(at) == 2 else Vector(at))]; self.A = [(0, face)]
    def at(self, t): # where it is
        P = self.P
        for (a, p), (b, q) in zip(P, P[1:]):
            if a <= t < b: return p.lerp(q, (t - a) / (b - a)) if b > a else q
        return P[-1][1] if t >= P[-1][0] else P[0][1]
    def facing(self, t):
        A = self.A
        for (a, p), (b, q) in zip(A, A[1:]):
            if a <= t < b: return p + (q - p) * ease((t - a) / (b - a)) if b > a else q
        return A[-1][1] if t >= A[-1][0] else A[0][1]
    def put(self, t, at, face=None): # be somewhere else, on a cut
        at = Vector((*at, 0)) if len(at) == 2 else Vector(at); self.P += [(t - 1 / FPS, self.at(t - 1 / FPS)), (t, at)] if t > 0 else []; a = self.facing(t - .05); face = a if face is None else face
        if t <= 0: self.P, self.A = [(0, at)], [(0, face)]
        else: self.A += [(t - 1 / FPS, a), (t, face)]
    def turn(self, t, face, secs=.5):
        a = self.facing(t); d = (face - a + 180) % 360 - 180; self.A += [(t, a), (t + secs, a + d)]
    def travel(self, e, end):
        if self.away: # gone means shrunk to nothing, on a cut
            k0 = self.size if not isinstance(self, Person) else 1; last = None
            for t, v in sorted(self.away):
                if last is not None and t > 0: key(e, 'scale', t - 1 / FPS, (last,) * 3)
                last = k0 if v else .0001; key(e, 'scale', t, (last,) * 3)
        for t, p in self.P: key(e, 'location', t, p)
        linear(e) if len(self.P) > 1 else None; T = [a[0] for a in self.A]
        for (a, _), (b, _) in zip(self.A, self.A[1:]): n = max(1, round((b - a) * 8)) if self.A else 1; T += [a + (b - a) * i / n for i in range(1, n)] if self.facing(a) != self.facing(b - .001) else []
        for t in sorted(set(T)): key(e, 'rotation_euler', t, rad(self.facing(t)), 2)
LIB = {}
def library():
    if LIB: a = LIB['arm'].copy(); a.data = LIB['arm'].data.copy(); a.animation_data_clear(); bpy.context.scene.collection.objects.link(a); return a
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(os.path.join(os.path.dirname(__file__), 'motions', '*.glb'))[0]); new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE'); [bpy.data.objects.remove(o) for o in new if o.type == 'MESH']; arm.animation_data_clear(); [setattr(b, 'custom_shape', None) for b in arm.pose.bones]; LIB['arm'] = arm
    def quats(a):
        o = {}
        for fc in a.layers[0].strips[0].channelbags[0].fcurves:
            if fc.data_path.endswith('rotation_quaternion'): o.setdefault(fc.data_path, {})[fc.array_index] = fc
        return o
    ref = {k: [v[i].evaluate(0) for i in range(4)] for k, v in quats(bpy.data.actions['Idle_Loop']).items()}
    for a in list(bpy.data.actions): # some clips store the same turn with the opposite sign, which would spin a limb when two clips blend
        if not a.layers: continue
        for k, v in quats(a).items():
            if k in ref and len(v) == 4 and sum(v[i].evaluate(0) * ref[k][i] for i in range(4)) < 0:
                for fc in v.values():
                    for kp in fc.keyframe_points: kp.co.y *= -1; kp.handle_left.y *= -1; kp.handle_right.y *= -1
    return arm
class Person(Face, Mover):
    """Person('Mia', at=(0, 0), face=0, hair=('long', '#8a4b2a'), skin='#f0b48a', top=('tee', '#4fa3d8'), bottom='#4f6cc0', shoes='#fff6e6')
    hair: curly, short, long, bun, none. top: sweater, tee. size: .85 to 1.1."""
    def __init__(self, name, at=(0, 0), face=0, hair=('curly', '#2f2430'), skin='#c98a5e', top=('sweater', '#2f8f83'), bottom='#5a4a6e', shoes='#f3e9dc', trim='#ff8f5a', size=1.0):
        assert hair[0] in ('curly', 'short', 'long', 'bun', 'none'), 'hair: curly, short, long, bun, none'
        self.start(name); self.place(at, face); self.clips = []; self.low = []; self.hands = {'l': [], 'r': []}; self.size = size; n0 = set(bpy.data.objects); HR[:] = HEAD
        lum = sum(a * b for a, b in zip(lin(skin), (.21, .72, .07))); dark = lum < .075; line = rim if lum < .035 else outline; T_ = lambda k, c, **q: toon(f'{name}-{k}', c, **q); sk = T_('skin', skin, soft=True); tp = T_('top', top[1], cloth=.55); lite = [min(255, int(int(top[1][i:i + 2], 16) * 1.0 + 26)) for i in (1, 3, 5)]; tp2 = T_('top2', '#%02x%02x%02x' % tuple(lite)); jn = T_('bottom', bottom, cloth=.5); sh = T_('shoe', shoes); so = T_('sole', trim); hr = T_('hair', hair[1])
        arm = self.arm = library(); arm.name = name; D = arm.data.bones; H = lambda b: D[b].head_local; T = lambda b: D[b].tail_local
        def skinned(o, bones, soft=.03, ol=.007, f=outline, shadow=True):
            if ol: f(o, ol)
            bind(o, arm, bones, soft)
            if ol: o.modifiers.move(len(o.modifiers) - 1, 0)
            o.visible_shadow = shadow; return o
        P = [ell((0, .005, .985), (.19, .155, .14)), ell((0, .005, 1.17), (.175, .14, .17)), ell((0, .01, 1.34), (.175, .13, .15)), ell((0, .02, 1.45), (.14, .10, .08))]; knit = top[0] == 'sweater'
        for s in 'lr':
            k = 1 if s == 'l' else -1; a, b, c = Vector((H('upperarm_' + s).x * .75, .04, 1.42)), T('upperarm_' + s), T('lowerarm_' + s)
            if knit: P += [cap(a, b, .072, .060), cap(b, c, .060, .066), cap(c - Vector((.03 * k, 0, 0)), c + Vector((.01 * k, 0, 0)), .070, .070, 3)]
            else: P += [cap(a, a.lerp(b, .72), .072, .074)]; skinned(fuse('arm', [cap(a.lerp(b, .45), b, .046, .042), cap(b, c + Vector((.03 * k, 0, 0)), .042, .036)], sk, .009, 4), ['upperarm_' + s, 'lowerarm_' + s], ol=.005, f=line, shadow=False)
        o = fuse('top', P, tp, .012, 9)
        for v in o.data.vertices:
            if v.co.z < .90: v.co.z = .90 - (.90 - v.co.z) * .06
        skinned(o, ['pelvis', 'spine_01', 'spine_02', 'spine_03'] + [b + s for s in ('_l', '_r') for b in ('clavicle', 'upperarm', 'lowerarm')], shadow=False)
        if knit: # ribbed hem and cuffs, a stripe across the chest
            skinned(fuse('hem', [ell((.180 * math.cos(a), .005 + .147 * math.sin(a), .925), (.020, .020, .040), 12, 8) for a in [2 * math.pi * i / 46 for i in range(46)]], tp2, .009, 4), ['pelvis', 'spine_01'], ol=.005, shadow=False)
            skinned(fuse('band', [ell((.172 * math.cos(a), .008 + .137 * math.sin(a), 1.225), (.010, .010, .034), 12, 8) for a in [2 * math.pi * i / 60 for i in range(60)]], T_('band', trim), .008, 2), ['spine_01', 'spine_02', 'spine_03'], ol=0, shadow=False)
            for s in 'lr': w = T('lowerarm_' + s); k = 1 if s == 'l' else -1; skinned(fuse('cuff', [ell((w.x - k * .01, w.y + .068 * math.cos(a), w.z + .068 * math.sin(a)), (.034, .015, .015), 12, 8) for a in [2 * math.pi * i / 26 for i in range(26)]], tp2, .008, 3), ['lowerarm_' + s], ol=.005, shadow=False)
        skinned(fuse('collar', [ell((.082 * math.cos(a), .012 + .070 * math.sin(a), 1.515 + .018 * math.sin(a)), (.020, .020, .016), 12, 8) for a in [2 * math.pi * i / 30 for i in range(30)]], tp2, .007, 3), ['spine_03'], ol=.004, shadow=False)
        P = [ell((0, .01, .95), (.155, .13, .12))]
        for s in 'lr': P += [cap(H('thigh_' + s) - Vector((0, 0, .02)), T('thigh_' + s), .086, .068), cap(T('thigh_' + s), T('calf_' + s) + Vector((0, 0, .05)), .068, .066)]
        skinned(fuse('trousers', P, jn, .012, 5), ['pelvis'] + [b + s for s in ('_l', '_r') for b in ('thigh', 'calf')])
        for s in 'lr':
            x = H('foot_' + s).x; ft = ['foot_' + s, 'ball_' + s]; skinned(fuse('shoe', [ell((x, .0, .085), (.066, .095, .07)), ell((x, -.13, .070), (.074, .11, .055))], sh, .010, 5), ft)
            for q in range(3): skinned(obj('lace', *tube([(x - .035, -.085 - q * .030, .128 - q * .008), (x, -.088 - q * .030, .139 - q * .009), (x + .035, -.085 - q * .030, .128 - q * .008)], .007), so), ft, ol=0)
            skinned(fuse('sole', [ell((x, .0, .028), (.074, .105, .026)), ell((x, -.13, .028), (.082, .122, .026))], so, .009, 3), ft, ol=.005)
            sg = 1 if s == 'l' else -1; P = [ell((sg * .80, .06, 1.440), (.062, .052, .034))]
            for f, dy in (('index', -.004), ('middle', .006), ('pinky', -.008)): off = Vector((0, dy, 0)); P += [cap(Vector((sg * .81, H(f'{f}_01_{s}').y, 1.44)) + off, H(f'{f}_03_{s}') + off, .023, .021), cap(H(f'{f}_03_{s}') + off, T(f'{f}_03_{s}') + off, .021, .019, 5)]
            skinned(fuse('hand', P + [cap(H('thumb_01_' + s), T('thumb_03_' + s), .024, .020)], sk, .0065, 4), ['hand_' + s] + [f'{f}_0{i}_{s}' for f in ('index', 'middle', 'pinky', 'thumb') for i in (1, 2, 3)], .008, .005, line)
        b = empty(name + '-head'); b.parent = arm; b.parent_type = 'BONE'; b.parent_bone = 'Head'; bpy.context.view_layer.update(); b.matrix_world = Matrix.Translation((0, -.03, 1.83)); h = self.nod = empty(name + '-turn', (0, 0, 0), b)
        def on(o, f=None, t=.006): o.parent = h; f and f(o, t); return o
        nk = on(obj('neck', *cap((0, .02, -.36), (0, .02, -.20), .042, .042), sk), line, .005); nk.parent = b; on(obj('head', *ell((0, 0, 0), HR, 56, 36), sk), line, .007)
        for s in (-1, 1): on(fuse('ear', [ell((s * HR.x * .99, .015, -.020), (.030, .040, .056))], sk, .008, 3), line, .005)
        on(fuse('nose', [ell((0, -HR.y - .002, -.050), (.024, .026, .024))], sk, .006, 2), None)
        if hair[0] != 'none': on(self.locks(hair[0], hr), outline, .006).visible_shadow = False
        if not dark: # a light touch of colour in the cheeks
            for s in (-1, 1): on(obj('cheek', *decal(blob(.034, .018, .018, -.075, cx=s * .150), .002), T_('cheek', '#%02x%02x%02x' % tuple(int(int(skin[i:i + 2], 16) * k) for i, k in ((1, 1.0), (3, .80), (5, .78))), flat=True)))
        self.build(h, dark, sk, T_('lid', skin, soft=True), (.098, -.002, -.206, (.062, .040, .076)), (.10, .105), -.125, '#1b1724')
        self.drop = on(fuse('sweat', [ell((0, 0, 0), (.020, .012, .022)), cap((0, 0, .01), (0, 0, .042), .014, .003)], toon('sweat', '#8fdcff', '#5cb4e6'), .004, 2), outline, .004); self.drops = [(0, False)]
        self.solid = [o for o in bpy.data.objects if o not in n0 and o.type == 'MESH' and o not in self.M.values() and o is not self.drop]; self.root = empty(name + '-mover'); arm.parent = self.root; arm.scale = (size,) * 3
    def locks(self, kind, mat):
        R = random.Random(11); P = []; short = kind in ('short', 'bun'); X, Y, Z = HR
        if kind == 'curly': # round curls, piled higher on top
            for i in range(150):
                z = 1 - 2 * (i + .5) / 150; a = i * 2.39996; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(a), r * math.sin(a), z))
                if d.z > (.52 if d.y < -.1 else .52 - .85 * (d.y + .1)): q = R.uniform(.050, .072); P.append(ell((d.x * X * 1.03, d.y * Y * 1.03, d.z * Z * 1.06 + .03 * d.z), (q, q, q), 14, 10))
            return fuse('hair', P, mat, .0085, 2)
        for i in range(120):
            z = 1 - 2 * (i + .5) / 120; a = i * 2.39996; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(a), r * math.sin(a), z)); edge = (.50 + .16 * d.x if d.y < .1 else .50 - .95 * d.y) + (.06 if short and d.y < .1 else 0)
            if d.z < edge: continue
            p = Vector((d.x * X, d.y * Y, d.z * Z)) * .99; flow = Vector((.75, -.25 if d.y < 0 else .35, -.55 - .5 * (1 - d.z))); t = (flow - d * flow.dot(d)).normalized(); ln = R.uniform(.05, .09) if short else R.uniform(.11, .17); w = .050 if short else .062
            P += [cap(p, p + t * ln * .55 + d * .022, w, .044, 6), cap(p + t * ln * .55 + d * .022, p + t * ln + d * .026, .044, .007 if not short else .02, 8)]
        if kind in ('long',): # a fringe, swept to one side
            for a, b, c in (((-.17, -.15, .165), (-.10, -.225, .150), (-.02, -.250, .115)), ((-.05, -.19, .185), (.05, -.238, .165), (.13, -.238, .125)), ((.07, -.16, .195), (.17, -.190, .165), (.225, -.165, .110)), ((-.19, -.10, .15), (-.235, -.14, .08), (-.262, -.14, .0))): P += [cap(a, b, .052, .036, 8), cap(b, c, .036, .006, 10)]
        if kind == 'long': # falls behind the shoulders, with a lock at each side
            for i in range(13): a = rad(14 + i * 152 / 12); x, y = X * 1.0 * math.cos(a), Y * 1.0 * math.sin(a); ln = -.40 - .10 * math.sin(a) + .03 * (i % 2); P += [cap((x, y, .08), (x * 1.06, y * 1.10, -.18), .070, .062, 8), cap((x * 1.06, y * 1.10, -.18), (x * .98, y * 1.12 + .01, ln), .062, .012, 12)]
        if kind == 'bun': P += [ell((0, .06, .33), (.105, .10, .095)), cap((0, .05, .22), (0, .06, .30), .07, .06)]
        return fuse('hair', P, mat, .0085, 2)
    # what a person can do
    def top(self, t): # the middle of the head
        k = self.size; f = self.facing(t); z, back = 1.83, .03
        for a, b, kind in self.low:
            if a <= t < b: u = 1 if kind == 'lie' else ease((t - a) / .7) * ease((b - t) / .7 if b < 900 else 1); z, back = (z + (1.44 - z) * u, .16 * u) if kind == 'sit' else (z + (1.10 - z) * u, 0) if kind == 'crouch' else (.27, 1.42)
        return self.at(t) + Vector((0, 0, z * k)) - way(f) * back * k
    def walk(self, t, to, face=None, speed=1.0): # returns when they get there
        a, b = self.at(t), Vector((*to[:2], self.at(t).z)); d = b - a; secs = d.length / (.98 * speed * self.size); g = math.degrees(math.atan2(d.x, -d.y)); self.turn(t, g, .35); self.P += [(t, a), (t + secs, b)]; self.clips.append(('Walk_Loop', t, t + secs + .2, .2, .35, speed))
        if speed > 2.2: warn(f'{self.name} walks very fast at {t:.1f} s')
        if face is not None: self.turn(t + secs - .1, face, .5)
        return t + secs
    def settle(self, t): # end whatever pose is still going on
        self.low = [(a, min(b, t), k) for a, b, k in self.low]; self.clips = [(n, p, min(q, t + (0 if n == 'LIE' else .15)), i, o, s) if q == 999 else (n, p, q, i, o, s) for n, p, q, i, o, s in self.clips]
        for L in self.hands.values(): L[:] = [(a, min(b, t) if b == 999 else b, m) for a, b, m in L]
    def sit(self, t, on=None, face=None): # on = the seat, .45 high. Already seated at t = 0 if t is 0
        self.settle(t); f = self.facing(t) if face is None else face; cut = False
        if on is not None:
            p = Vector((*on[:2], 0)) + way(f) * .37 * self.size
            cut = t > 0 and abs(self.P[-1][0] - t) < .02 and len(self.P) > 1
            if t > 0 and not cut and (self.at(t) - p).length > .12: warn(f'{self.name} is {(self.at(t) - p).length:.1f} away from the seat at {t:.1f} s: walk to seat_front(...) first, or put() on a cut')
            if t <= 0: self.put(0, p, f)
            elif cut: self.P[-1] = (t, p); self.A[-1] = (t, f)
            else: self.P += [(t, self.at(t)), (t + .3, p)]; self.turn(t - .01, f, .3)
        if t > 0 and not cut and not any(abs(s['t'] - t) < .02 for s in FILM[0].shots): self.clips.append(('Sitting_Enter', t, t + 1.0, .1, 0, 1.29)); self.clips.append(('Sitting_Idle_Loop', t + .86, 999, .1, 0, 1))
        else: self.clips.append(('Sitting_Idle_Loop', t, 999, 0, 0, 1))
        self.low.append((t, 999, 'sit'))
    def seat_front(self, on, face): return tuple(Vector((*on[:2], 0)) + way(face) * .37 * self.size)[:2]
    def up(self, t, cut=False): # stand up again; on a cut it is instant
        a, _, kind = self.low[-1]; self.low[-1] = (a, t + (0 if cut else .6), kind); self.clips = [(n, p, min(q, t + (0 if cut else .18)), i, o, s) if q == 999 else (n, p, q, i, o, s) for n, p, q, i, o, s in self.clips]
        if kind == 'sit' and not cut: self.clips.append(('Sitting_Exit', t, t + 1.0, .1, .1, 1.04))
    def lie(self, t, at, z=.45, face=90): # on the back; at = the feet, the head is 1.4 further back. Start it on a cut
        self.settle(t); self.put(t, (*at[:2], z), face); c = Vector((*at[:2], z)) - way(face) * .52; [self.hands[s].append((t, 999, [(t, c + way(face + 90) * k * .12 + Vector((0, 0, .08)))])) for s, k in (('l', 1), ('r', -1))]; self.clips.append(('LIE', t, 999, 0, 0, 1)); self.low.append((t, 999, 'lie'))
    def crouch(self, t): self.settle(t); self.clips.append(('Crouch_Idle_Loop', t, 999, .35, .35, 1)); self.low.append((t, 999, 'crouch'))
    def do(self, t, clip, secs=None, speed=1.0, blend=.2): self.clips.append((clip, t, t + (secs or bpy.data.actions[clip].frame_range[1] / FPS / speed), blend, blend, speed)) # any clip in the library: see SKILL.md
    def hand(self, which, t0, t1, *moves): # lead a hand: 'mouth' 'chin' 'head' 'up' 'front' 'low' 'hip' 'out', a thing, or a point; or several as (time, where)
        self.hands[which].append((t0, t1, [m if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], (int, float)) else (t0 + .3, m) for m in moves]))
    def holds(self, t0, t1, thing, which='r'): thing.held.append((t0, t1, self.arm, which))
    def sweat(self, t0, t1): self.drops += [(t0, True), (t1, False)]
    def spot(self, t, w, s): # a named place for a hand
        if not isinstance(w, str): # the wrist stops short, so the fingers land on it
            p = w.at(t) + w.grip if hasattr(w, 'grip') else Vector(w); sh = self.top(t) + (Vector((0, 0, -.41)) + way(self.facing(t) + 90) * .17 * (1 if s == 'l' else -1)) * self.size; d = p - sh; return p if self.top(t).z - self.at(t).z < .5 else p - d.normalized() * min(.09, d.length * .3)
        k = 1 if s == 'l' else -1; f = self.facing(t); side = way(f + 90); c = self.top(t); g = way(f); z = self.size
        a, b, h = dict(mouth=(.06, .30, -.20), chin=(.08, .22, -.30), head=(.26, .05, .10), up=(.52, .16, .10), front=(.14, .48, -.52), low=(.20, .32, -.78), hip=(.34, .02, -.82), out=(.62, .18, -.42))[w]; return c + (side * k * a + g * b + Vector((0, 0, h))) * z
    def standing_in(self, end): # somebody inside a counter or a bed looks cut off
        seen = set()
        for q in range(int(end * 4)):
            t = q / 4; p = self.at(t)
            if any(a <= t < b for a, b, _ in self.low) or p.z > .1: continue
            for n, x0, y0, x1, y1 in getattr(FILM[0], 'blocks', []):
                if n not in seen and x0 - .2 < p.x < x1 + .2 and y0 - .34 < p.y < y1 + .2: seen.add(n); warn(f'{self.name} is standing in the {n} at {t:.1f} s, so an arm or a leg disappears into it: stay at y = {y0 - .36:.2f} or less there')
    def finish(self, end):
        self.standing_in(end); self.travel(self.root, end); ad = self.arm.animation_data_create(); ad.action = None; [ad.nla_tracks.remove(q) for q in list(ad.nla_tracks)]
        for n, a, b, i, o, sp in [('Idle_Loop', 0, end + 1, 0, 0, 1)] + self.clips:
            b = min(b, end + 1)
            if b <= a or a > end: continue
            A = bpy.data.actions['Death01' if n == 'LIE' else n]; tr = ad.nla_tracks.new(); st = tr.strips.new(n, fr(a), A); st.action_slot = A.slots[0]; st.extrapolation = 'NOTHING'; N = A.frame_range[1]
            if n == 'LIE': st.action_frame_start, st.action_frame_end = N - 1, N; st.scale = max(1, fr(b) - fr(a))
            else: st.action_frame_start, st.action_frame_end = 0, N; st.scale = 1 / sp; st.repeat = max(.1, (fr(b) - fr(a)) * sp / N)
            st.use_auto_blend = False; st.blend_in = i * FPS; st.blend_out = min(o * FPS, max(0, fr(b) - fr(a) - i * FPS))
        for s, L in self.hands.items():
            if not L: continue
            e = empty(f'{self.name}-hand-{s}'); c = self.arm.pose.bones['lowerarm_' + s].constraints.new('IK'); c.target = e; c.chain_count = 2; c.influence = 0; k = 1 if s == 'l' else -1
            if L[0][0] > 0: c.keyframe_insert('influence', frame=1)
            p = None; crossed = False
            for a, b, M in sorted(L, key=lambda x: x[0]):
                if p is not None: key(e, 'location', a - 1 / FPS, p)
                far = []
                M = sorted(M, key=lambda m: m[0])
                for q in range(int((b - a) * 12) + 2):
                    t = min(b - .06, a + q / 12); i = max([j for j, m in enumerate(M) if m[0] <= t] or [0]); p = self.spot(t, M[i][1], s)
                    if i + 1 < len(M): p = p.lerp(self.spot(t, M[i + 1][1], s), ease((t - (M[i + 1][0] - .28)) / .28))
                    out = (p - self.top(t)).dot(way(self.facing(t) + 90)) * k
                    if out < -.16 * self.size and not crossed and t >= M[0][0] and self.top(t).z - self.at(t).z > .5: crossed = True; warn(f"{self.name}'s {'left' if s == 'l' else 'right'} arm goes across the body at {t:.1f} s and through the chest: use hand '{'r' if s == 'l' else 'l'}' (and holds(..., which='{'r' if s == 'l' else 'l'}')), or turn them to face it")
                    key(e, 'location', t, p); sh = self.top(t) + (Vector((0, 0, -.41)) + way(self.facing(t) + 90) * .17 * k) * self.size
                    if (p - sh).length > .66 * self.size and M[0][0] <= t and self.top(t).z - self.at(t).z > .5: far.append((round((p - sh).length, 2), t))
                if far and max(far)[0] > .72 * self.size: warn(f'{self.name} cannot reach that far at {max(far)[1]:.1f} s ({max(far)[0]} away, the arm is about .6): bring them or it closer')
                cuts = [z['t'] for z in FILM[0].shots]; ca = any(abs(z - a) < .05 for z in cuts); cb = b > end - .1 or any(abs(z - b) < .05 for z in cuts); f0, f1 = fr(a), fr(b) # on a cut the hand is already there
                K = [(f0, 1)] if ca else [(f0, 0), (fr(a + .28), 1)]
                if ca and a > 0 and not any(abs(o[1] - a) < .05 for o in L): K.insert(0, (f0 - 1, 0))
                K += ([(f1 - 1, 1)] + ([] if b > end - .1 else [(f1, 0)])) if cb else [(fr(max(a + .3, b - .28)), 1), (f1, 0)]
                for q, v in K: c.influence = v; c.keyframe_insert('influence', frame=max(1, q))
        self.act(end)
        for t, v in self.drops: key(self.drop, 'hide_render', t - (1 / FPS if t else 0), self.drop.hide_render if t else True); key(self.drop, 'hide_render', t, not v)
        for (a, v), (b, _) in zip(self.drops[1:], self.drops[2:] + [(end, 0)]):
            if v: key(self.drop, 'location', a, surf(-.205, .10, .012)); key(self.drop, 'location', b, surf(-.205, -.06, .012))
class Pet(Face, Mover):
    """Pet('Biscuit', kind='dog' or 'cat', at=(1, 0), face=-30, fur='#9a93a6', belly='#fffaf0', ears='#4a4358', collar='#ffb03a'). Sits; hops when it moves."""
    def __init__(self, name, kind='dog', at=(0, 0), face=0, fur='#9a93a6', belly='#fffaf0', ears='#4a4358', collar='#ffb03a', size=1.35, iris='#2c1a22'):
        self.start(name); self.place(at, face); self.size = size; self.kind = kind; self.wags, self.hops, self.licks = [], [], [(0, False)]; n0 = set(bpy.data.objects); T_ = lambda k, c: toon(f'{name}-{k}', c, soft=True); fu, cr, br = T_('fur', fur), T_('belly', belly), T_('ears', ears); R = self.root = empty(name)
        def put(o, p, ol=.006): o.parent = p; ol and outline(o, ol); return o
        body = self.body = empty(name + '-body', (0, 0, 0), R); put(fuse('p-body', [ell((0, .10, .15), (.145, .16, .145)), ell((0, .0, .25), (.112, .11, .15)), ell((0, -.03, .33), (.085, .085, .09)), ell((-.12, .06, .085), (.062, .115, .085)), ell((.12, .06, .085), (.062, .115, .085))], fu, .011, 8), body); put(fuse('p-chest', [ell((0, -.085, .235), (.068, .042, .115))], cr, .009, 3), body, 0)
        for s in (-1, 1): put(fuse('p-leg', [cap((s * .055, -.07, .22), (s * .06, -.115, .045), .042, .034), ell((s * .06, -.135, .032), (.043, .058, .033))], cr, .008, 4), body); put(fuse('p-foot', [ell((s * .135, -.06, .035), (.043, .07, .035))], cr, .008, 3), body)
        tail = self.tail = empty(name + '-tail', (0, .22, .12), body)
        if kind == 'dog': put(fuse('p-tail', [cap((0, 0, 0), (0, .09, .06), .034, .034), cap((0, .09, .06), (0, .125, .17), .034, .026)], fu, .008, 4), tail); put(fuse('p-tip', [cap((0, .125, .16), (0, .115, .215), .031, .018)], cr, .007, 3), tail)
        else: put(fuse('p-tail', [tube([(0, 0, 0), (0, .10, .02), (.02, .16, .12), (.03, .15, .24), (.01, .10, .33), (-.03, .09, .38)], .026)] + [ell((-.03, .09, .38), (.028, .028, .03))], fu, .008, 5), tail)
        hd = self.nod = empty(name + '-head', (0, -.05, .40), body); put(obj('p-head', *ell((0, -.02, .07), (.150, .135, .128), 40, 26), fu), hd); dog = kind == 'dog'
        put(fuse('p-muzzle', [ell((0, -.140, .035), (.066, .062, .046)), ell((0, -.115, .10), (.026, .042, .078))] if dog else [ell((-.026, -.132, .034), (.036, .032, .028)), ell((.026, -.132, .034), (.036, .032, .028))], cr, .008, 5 if dog else 3), hd, 0); put(obj('p-nose', *ell((0, -.202 if dog else -.166, .058 if dog else .052), (.025, .017, .018) if dog else (.014, .010, .010)), ink_flat() if dog else toon('catnose', '#e8808c', flat=True)), hd, 0)
        self.tongue = put(obj('p-tongue', *ell((0, -.187 if dog else -.150, -.008), (.022, .012, .032)), toon('tongue', '#f0757c', flat=True)), hd, 0); self.ears = []
        for s in (-1, 1):
            if dog: e = empty(name + '-ear', (s * .122, .0, .145), hd); put(fuse('p-ear', [ell((s * .028, -.012, -.02), (.034, .045, .045)), ell((s * .040, -.004, .035), (.030, .040, .060)), ell((s * .070, -.030, .060), (.040, .036, .030))], br, .008, 5), e)
            else:
                e = empty(name + '-ear', (s * .085, -.01, .165), hd); put(fuse('p-ear', [cap((s * .004, 0, -.01), (s * .034, 0, .085), .046, .008, 10)], br, .006, 3), e)
                for q in (-1, 0, 1): put(obj('p-whisk', *tube([(s * .05, -.15, .035 + q * .006), (s * .16, -.16, .04 + q * .022)], .0025), toon('whisk', '#fffaf0', flat=True)), hd, 0)
            self.ears.append(e)
        put(fuse('p-tufts', ([cap(a, b, .032, .018, 6) for s in (-1, 1) for a, b in (((.120 * s, -.05, .045), (.148 * s, -.055, .015)), ((.105 * s, -.06, .015), (.128 * s, -.070, -.015)))] + [cap(a, b, .018, .004, 8) for s in (-1, 1) for a, b in (((.148 * s, -.055, .015), (.182 * s, -.050, 0)), ((.128 * s, -.070, -.015), (.152 * s, -.070, -.040)))]), fu, .007, 2), hd)
        put(fuse('p-ruff', [cap((x, -.105, z), (x * 1.1, -.135, z - l), .030, .005, 10) for x, z, l in ((-.045, .25, .05), (0, .22, .065), (.045, .25, .05), (-.02, .30, .05), (.025, .30, .05))], cr, .007, 2), body, .004)
        self.E = [eye(f'{name}-eye{s}', hd, s * .066, .088, -.118, (.030, .022, .035) if dog else (.034, .022, .036), iris, None, fu) for s in (-1, 1)]; self.BR, self.M = [], {}
        if collar: put(fuse('p-collar', [ell((.098 * math.cos(a), -.035 + .095 * math.sin(a), .335 + .02 * math.sin(a)), (.017, .017, .017), 12, 8) for a in [2 * math.pi * i / 36 for i in range(36)]], T_('collar', collar), .007, 2), body, .004); put(obj('p-tag', *ell((0, -.143, .295), (.022, .008, .022)), toon('tag', '#ffc83d', '#dd9630')), body, .004)
        R.scale = (size,) * 3; self.solid = [o for o in bpy.data.objects if o not in n0 and o.type == 'MESH' and o is not self.tongue]
    def top(self, t): return self.at(t) + (Vector((0, 0, .47)) + way(self.facing(t)) * .07) * self.size
    def wag(self, t0, t1): self.wags.append((t0, t1))
    def hop(self, t, h=.07): self.hops.append((t, h))
    def tongue_out(self, t0, t1): self.licks += [(t0, True), (t1, False)]
    def go(self, t, to, face=None, speed=1.1): # little hops; returns when it gets there
        a = self.at(t); b = Vector((*to, a.z)) if len(to) == 2 else Vector(to); d = b - a; secs = d.length / speed; self.turn(t, math.degrees(math.atan2(d.x, -d.y)), .2); self.P += [(t, a), (t + secs, b)]; n = max(1, round(secs / .34)); self.hops += [(t + i * secs / n, .05) for i in range(n)]
        if face is not None: self.turn(t + secs, face, .3)
        return t + secs
    def finish(self, end):
        self.travel(self.root, end); self.act(end, .95); t = 0; base = (.36, .16) if self.kind == 'dog' else (1.1, .14)
        while t < end: g, a = (.17, .55) if any(p <= t < q for p, q in self.wags) else base; key(self.tail, 'rotation_euler', t, a, 2); key(self.tail, 'rotation_euler', t + g / 2 + .02, -a, 2); t += g + .04
        for e, s in zip(self.ears, (-1, 1)):
            key(e, 'rotation_euler', 0, 0, 1)
            for t, _ in self.looks:
                if t > .15: [key(e, 'rotation_euler', t + q, v, 1) for q, v in ((-.08, 0), (.07, -s * .28), (.24, s * .12), (.38, 0))]
        for t, h in sorted(self.hops): [(key(self.body, 'location', t + q, z, 2), key(self.body, 'scale', t + q, (2 - k if k < 1 else 1, 2 - k if k < 1 else 1, k))) for q, z, k in ((0, 0, 1), (.05, 0, .92), (.16, h, 1.05), (.27, 0, .94), (.32, 0, 1))]
        for i, (t, v) in enumerate(self.licks):
            if i: key(self.tongue, 'hide_render', t - 1 / FPS, self.licks[i - 1][1] is False)
            key(self.tongue, 'hide_render', t, not v)
class Thing(Face, Mover):
    """with Thing('clock', at=(1, .7, .6)) as clock:   make its parts here with the drawing tools, around (0, 0, 0)
    clock.face(...) gives it eyes and a mouth, so it can think, talk and look."""
    def __init__(self, name, at=(0, 0, 0), face=0, grip=(0, 0, 0), size=1.0): self.start(name); self.place(at, face); self.grip = Vector(grip); self.held, self.jolts = [], []; self.size = size; self.E, self.BR, self.M = [], [], {}; self.eyes_at = Vector((0, 0, .1)); self.solid = []; self.tips = []
    def __enter__(self): self.was = set(bpy.data.objects); self.p0, PAINT[0] = PAINT[0], False; return self
    def __exit__(self, *a):
        PAINT[0] = self.p0; new = [o for o in bpy.data.objects if o not in self.was]; self.root = empty(self.name); self.inner = empty(self.name + '-in', (0, 0, 0), self.root); self.root.scale = (self.size,) * 3; self.solid = [o for o in new if o.type == 'MESH' and '-m-' not in o.name]
        for o in new:
            if o.parent is None: o.parent = self.inner
    def face(self, at=(0, -.05, .1), size=.5, dark=False, lids=None, iris='#1b1724'): # eyelids take the colour of the surface. at = the middle of the face, just in front of the surface; size 1 = as big as a person's face
        near = [((v.co - Vector(at)).length, o.name) for o in bpy.data.objects if o not in self.was and o.type == 'MESH' and not o.name.startswith('ol') for v in o.data.vertices]; lid = toon(self.name + '-lid', lids) if lids or not near else bpy.data.objects[min(near)[1]].data.materials[0]
        g = empty(self.name + '-face', at); g.scale = (size,) * 3; self.eyes_at = Vector(at); keep = tuple(HR); HR[:] = (10, 0, 10); self.build(g, dark, None, lid, (.085, .02, -.012, (.062, .040, .076)), (.09, .125), -.11, iris); HR[:] = keep; Q = [g]
        while Q: o = Q.pop(); Q += list(o.children); o.visible_shadow = False
    def top(self, t): return self.at(t) + self.eyes_at * self.size
    def jolt(self, t, power=1.0): self.jolts.append((t, power)) # jump and wobble: hit, ringing, startled
    def ring(self, t0, t1):
        while t0 < t1: self.jolts.append((t0, .45)); t0 += .21
    def move(self, t, to, secs=.4): self.P += [(t, self.at(t)), (t + secs, Vector(to))]
    def tip(self, t, x=0, y=0, z=0, secs=.3): self.tips.append((t, (rad(x), rad(y), rad(z)), secs)) # lean or fall over, in degrees
    def finish(self, end):
        self.travel(self.root, end)
        if self.E: self.act(end)
        last = (0, 0, 0)
        for t, r, s in sorted(self.tips): key(self.inner, 'rotation_euler', t, last); key(self.inner, 'rotation_euler', t + s, r); last = r
        for t, p in sorted(self.jolts):
            for q, z, a, k in ((0, 0, 0, 1), (.04, 0, .10, .88), (.10, .05, -.12, 1.08), (.16, 0, .07, .95), (.21, 0, 0, 1)): key(self.inner, 'location', t + q, z * p, 2); key(self.inner, 'scale', t + q, 1 + (k - 1) * p, 2); (key(self.inner, 'rotation_euler', t + q, a * p, 1) if not self.tips else None)
        for a, b, arm, s in self.held:
            c = self.root.constraints.new('COPY_LOCATION'); c.target = arm; c.subtarget = 'middle_01_' + s
            for t, v in ((0, 0), (a - 1 / FPS, 0), (a, 1), (b, 1), (b + 1 / FPS, 0)):
                if t >= 0: c.influence = v; c.keyframe_insert('influence', frame=fr(t))
