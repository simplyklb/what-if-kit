"""Film: shots, words, sounds, light. scene.py makes one Film, fills it, and make.py turns it into a video."""
import os, json, zlib; import people; from places import *
from bpy_extras.object_utils import world_to_camera_view
class Film:
    def __init__(self, seconds, mood='day', title=None):
        assert mood in MOODS, 'moods of light: ' + ', '.join(MOODS); bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); people.LIB.clear(); WARN.clear(); FOG[:] = [.6, 2.4]
        MOOD.clear(); MOOD.update(MOODS[mood]); FILM[0] = self; self.mood, self.end = mood, seconds; self.last = round(seconds * FPS); self.cast, self.shots, self.words, self.sounds, self.tune, self.lamps = [], [], [], [], None, []; self.place = None
        s = self.S = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1920, 1080; s.render.fps = FPS; s.view_settings.view_transform = 'Standard'; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
        def sun(n, col, e, rot): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = col; l.angle = .004; o = bpy.data.objects.new(n, l); o.rotation_euler = rot; s.collection.objects.link(o); return o
        a, b = MOOD['sun']; sun('key', (1, 0, 0), 3.6, (rad(a), 0, rad(b))); sun('edge', (0, 0, 1), 3.2, (rad(-62), 0, rad(-38 if b > 0 else 38))).data.use_shadow = False
        if title: self.title(0, min(2.6, seconds), title)
    # --- the camera stays still, or creeps in very slowly (drift); to go somewhere else, cut to another shot
    def shot(self, t, see=None, size='medium', room=None, side=0, up=0, camera=None, at=None, lens=40, soft=0, drift=0):
        """shot(0, see=[mia, clock], size='wide'). size: close, medium, wide. room='left' or 'right' keeps that side free for words. side: degrees round the subject. soft: 1 to 3 blurs the room.
        drift=1: the camera creeps in very slowly, in a straight line, for a shot where little else moves.
        Or place it yourself: shot(0, camera=(0, -4.6, 1.2), at=(0, 0, 1.1))"""
        self.shots.append(dict(t=t, see=see if isinstance(see, (list, tuple)) or see is None else [see], size=size, room=room, side=side, up=up, camera=camera, at=at, lens=lens, soft=soft, drift=drift))
    def frame(self, i):
        s = self.shots[i]
        if s['camera']: return Vector(s['camera']), Vector(s['at'])
        end = self.shots[i + 1]['t'] if i + 1 < len(self.shots) else self.end; lo, hi = [], []
        for w in s['see']:
            for q in (s['t'] + .05, (s['t'] + end) / 2, end - .1):
                p = w.top(q) if hasattr(w, 'top') else Vector(w); per = isinstance(w, Person); lie = per and p.z - w.at(q).z < .5; r = .34 * w.size if per else .24 * getattr(w, 'size', 1)
                drop = {'close': .42, 'medium': .95, 'wide': 9}[s['size']] * (1 if per else .45 if s['size'] != 'wide' else 1); z0 = p.z - .4 if lie else max(w.at(q).z if hasattr(w, 'at') else p.z - .3, p.z - r - drop); z0 = 0 if s['size'] == 'wide' and per and not lie else z0; lo.append(Vector((p.x - r, p.y, z0))); hi.append(Vector((p.x + r, p.y, p.z + r * (1.25 if per else 1))))
        x0, x1 = min(p.x for p in lo), max(p.x for p in hi); z0, z1 = min(p.z for p in lo), max(p.z for p in hi); y = sum(p.y for p in lo) / len(lo); h = (z1 - z0) * {'close': 1.12, 'medium': 1.16, 'wide': 1.22}[s['size']]; w = (x1 - x0) * 1.12 * (1.75 if s['room'] else 1.15); f = s['lens']; d = max(h * f / 20.25, w * f / 36, .9); W = d * 36 / f
        cx = (x0 + x1) / 2 + {'left': -1, 'right': 1}.get(s['room'], 0) * max(0, W / 2 - (x1 - x0) / 2 - W * .06) * .72; v = d * 20.25 / f; c = Vector((cx, y, max((z0 + z1) / 2 + h * .02, z0 + v * .36 if s['size'] == 'wide' else -9))); a = rad(s['side']); return c + Vector((math.sin(a) * d, -math.cos(a) * d, max(.12, .08 * d) + s['up'])), c
    def camera_at(self, t): return self.known(self.shot_at(t))[0]
    def known(self, i):
        s = self.shots[i]; s.setdefault('fixed', self.frame(i)); return s['fixed']
    # --- words
    def title(self, t0, t1, text, at=None): self.words.append(dict(kind='title', t0=t0, t1=t1, text=text, who=None, at=at)) # *stars* make words yellow
    def think(self, t0, t1, who, text, at=None): self.words.append(dict(kind='think', t0=t0, t1=t1, text=text, who=who, at=at))
    def say(self, t0, t1, who, text, at=None): self.words.append(dict(kind='say', t0=t0, t1=t1, text=text, who=who, at=at))
    def label(self, t0, t1, text, at=(.5, .1)): self.words.append(dict(kind='label', t0=t0, t1=t1, text=text, who=None, at=at))
    # --- sound: pop, click, swipe, stamp, or a file you put in the scene's folder
    def sound(self, t, name='pop', volume=.6): self.sounds.append((t, name, volume))
    def music(self, name, volume=.16): self.tune = (name, volume)
    # --- light and air
    def lamp(self, at, power=90, t0=0, t1=999, panel=False, halo=None, size=1.0, halo_col='#ffc266'): # a warm light that can switch on and off
        l = bpy.data.lights.new('lamp', 'AREA' if panel else 'POINT'); l.color = (0, 1, 0); o = bpy.data.objects.new('lamp', l); o.location = at; o.rotation_euler = (rad(-90), 0, 0) if panel else (0, 0, 0); self.S.collection.objects.link(o)
        if panel: l.shape = 'RECTANGLE'; l.size, l.size_y = .5, .7
        else: l.shadow_soft_size = .02
        g = glow('halo', halo or at, size, halo_col, .34); v = next(x for x in g.data.materials[0].node_tree.nodes if x.bl_idname == 'ShaderNodeMapRange').inputs[3]
        for t, k in ((0, 0 if t0 > 0 else 1), (max(0, t0 - .02), 0 if t0 > 0 else 1), (t0 + .12, 1), (t1, 1), (t1 + .1, 0)):
            if t <= self.end + 1: l.energy = power * k; l.keyframe_insert('energy', frame=fr(t)); v.default_value = .34 * k; v.keyframe_insert('default_value', frame=fr(t))
    def air(self, kind='dust', n=60, t0=0, t1=None): # dust, rain, snow, petals
        t1 = t1 or self.end; R = random.Random(4); col = dict(dust=('#fff0c4', .003), rain=('#cfe0ff', .004), snow=('#ffffff', .013), petals=('#ffb3c4', .018))[kind]; m = toon('air-' + kind, col[0], flat=True); n = n * (4 if kind == 'rain' else 2 if kind != 'dust' else 1); X = 7 if self.place == 'street' else 3
        for i in range(n):
            r = col[1] * R.uniform(.7, 1.4); o = obj('air', *ell((0, 0, 0), (r * .7, r * .7, r * 34) if kind == 'rain' else (r, r * (.4 if kind == 'petals' else 1), r), 8, 6), m); o.visible_shadow = False; p = Vector((R.uniform(-X, X), R.uniform(-2.4, 1.6), R.uniform(0, 3.2)))
            fall = dict(dust=.05, rain=7, snow=.6, petals=.5)[kind] * R.uniform(.8, 1.2); drift = dict(dust=.08, rain=-.5, snow=.12, petals=.35)[kind] * R.uniform(.4, 1.4); H = 3.4; t = t0; z = p.z; x = p.x
            while t < t1: d = min(z / fall, t1 - t); key(o, 'location', t, (x, p.y, z)); key(o, 'location', t + max(0, d - .02), (x + drift * d, p.y, z - fall * d)); t += max(d, .05); z = H; x = p.x
            linear(o)
            if t0 > 0 or t1 < self.end: showing([o], [(0, t0 <= 0), (t0, True), (t1, False)] if t0 > 0 else [(0, True), (t1, False)])
    # --- the end of scene.py: turn it all into movement, and look for trouble
    def finish(self):
        S = self.S; self.shots.sort(key=lambda s: s['t']); assert self.shots and self.shots[0]['t'] == 0, 'the first shot must start at 0'
        for c in self.cast: c.finish(self.end)
        self.cams = []
        for i, s in enumerate(self.shots):
            c = bpy.data.objects.new(f'cam{i}', bpy.data.cameras.new(f'cam{i}')); S.collection.objects.link(c); p, a = self.known(i); aim(c, p, a, s['lens']); c.data.clip_start = .05; self.cams.append(c)
            if s['drift']: z = self.shots[i + 1]['t'] if i + 1 < len(self.shots) else self.end; key(c, 'location', s['t'], p); key(c, 'location', z, p + (a - p) * .012 * s['drift'] * (z - s['t'])); linear(c)
            S.timeline_markers.new(f'c{i}', frame=fr(s['t'])).camera = c
            if s['soft']: c.data.dof.use_dof = True; c.data.dof.focus_distance = (a - p).length; c.data.dof.aperture_fstop = 2.4 / s['soft']
        S.camera = self.cams[0]; S.frame_start, S.frame_end = 1, self.last; self.lay_out(); return self
    def shot_at(self, t): return max([k for k, s in enumerate(self.shots) if s['t'] <= t + .001] or [0])
    def lay_out(self): # find a free spot for every bubble
        S = self.S; F = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'ArchivoBlack-Regular.woff2')); self.font = F; done = []; bodies = {}
        def heads(t):
            i = self.shot_at(t); S.frame_set(fr(t)); c = self.cams[i]; H = {}; bodies.clear()
            for w in self.cast:
                if w.away and not [v for q, v in sorted(w.away) if q <= t][-1:] == [True]: continue
                p = w.top(t)
                if w.nod and isinstance(w, Person): p = w.nod.matrix_world.translation
                v = world_to_camera_view(S, c, p); k = self.shots[i]['lens'] / 36 / max(.1, v.z); r = (.36 if isinstance(w, Person) else .20 if isinstance(w, Pet) else .20) * w.size * k
                if v.z > 0:
                    H[w] = (v.x * 1920, (1 - v.y) * 1080, r * 1920)
                    if isinstance(w, Person) and w.top(t).z - w.at(t).z > .9: bodies[w] = (H[w][0], H[w][1] + H[w][2] * 2.05, .24 * w.size * k * 1920, H[w][2] * 1.25) # shoulders to hips: middle, half width, half height
            return H
        for w in sorted(self.words, key=lambda w: (w['kind'] != 'title', w['t0'])):
            n = len(w['text'].replace('*', '')); need = .5 + n / 17
            if w['t1'] - w['t0'] < need - .1: warn(f'"{w["text"]}" is on screen {w["t1"] - w["t0"]:.1f} s, too short to read: give it about {need:.1f} s')
            for s in self.shots:
                if w['kind'] != 'label' and w['t0'] + .1 < s['t'] < w['t1'] - .1: warn(f'"{w["text"]}" stays up across the cut at {s["t"]:.1f} s')
            size = dict(title=86, think=60, say=60, label=44)[w['kind']]; lim = 1180 if w['kind'] == 'title' else 1500 if w['kind'] == 'label' else 520
            def fit(lim):
                while True:
                    lines = self.wrap(w['text'], F, size, lim); W = max(self.wide(l, F, size) for l in lines); H = len(lines) * size * 1.16
                    if len(lines) <= 4: return lines, W, H
                    lim *= 1.15
            lines, W, H = fit(lim)
            bw, bh = (W, H) if w['kind'] in ('title', 'label') else (W * 1.16 + 90, H * 1.35 + 70); w.update(lines=lines, size=size, w=bw, h=bh); hs = heads((w['t0'] + w['t1']) / 2); h0 = heads(w['t0'] + .1); others = [b for q, b in bodies.items() if q is not w['who']]; me = hs.get(w['who'])
            if w['who'] is not None and (me is None or not (-20 < me[0] < 1940 and 0 < me[1] < 1100)): warn(f'{w["who"].name} is not in the picture while "{w["text"]}" is up'); me = me or (960, 700, 100); me = (max(60, min(1860, me[0])), max(60, min(1020, me[1])), me[2])
            if w['at']: w['x'], w['y'] = w['at'][0] * 1920, w['at'][1] * 1080
            else:
                best = None; tries = [(0, lines, W, H)]
                if w['kind'] in ('say', 'think') and len(lines) < 3: tries += [(180, *fit(330)), (260, *fit(240))] # a narrower bubble, if that finds a better place
                for extra, lines, W, H in tries:
                    if w['kind'] in ('say', 'think'): bw, bh = W * 1.16 + 90, H * 1.35 + 70
                    for x in range(int(bw / 2 + 60), int(1920 - bw / 2 - 59), 40):
                        for y in range(int(bh / 2 + 40), int(1080 - bh / 2 - 89), 36):
                            c = extra
                            for q in list(hs.values()) + list(h0.values()): dx, dy = max(0, abs(q[0] - x) - bw / 2), max(0, abs(q[1] - y) - bh / 2); g = q[2] + 14 - math.hypot(dx, dy); c += max(0, g) * 30
                            for X, Y, hw, hh in others: # not over somebody else's body, and no pointing across it
                                ox, oy = bw / 2 + hw + 10 - abs(x - X), bh / 2 + hh - abs(y - Y); c += min(ox, oy) * 9 if ox > 0 and oy > 0 else 0
                                if me and w['kind'] != 'title': c += 1400 * any(abs(x + (me[0] - x) * j / 8 - X) < hw and abs(y + (me[1] - y) * j / 8 - Y) < hh for j in range(1, 8))
                            for q in done:
                                if q['t0'] < w['t1'] and w['t0'] < q['t1']: ox, oy = (bw + q['w']) / 2 + 30 - abs(x - q['x']), (bh + q['h']) / 2 + 20 - abs(y - q['y']); c += min(ox, oy) * 60 if ox > 0 and oy > 0 else 0
                            if me: d = math.hypot(max(0, abs(me[0] - x) - bw / 2), max(0, abs(me[1] - y) - bh / 2)) - me[2]; c += abs(d - 60) * 1.0 + max(0, y - me[1]) * 1.6 + abs(abs(x - me[0]) - bw * .62) * .25
                            else: c += y * 3.0 + abs(x - 960) * .25
                            if best is None or c < best[0]: best = (c, x, y, bw, bh, lines)
                if best is None: warn(f'"{w["text"]}" is too long for the picture'); best = (0, 960, 200, bw, bh, lines)
                if best[0] > 2600: warn(f'no free spot for "{w["text"]}" at {w["t0"]:.1f} s: use room="left" or "right" on that shot, or a shorter line')
                _, w['x'], w['y'], w['w'], w['h'], w['lines'] = best
            w['to'] = (me[0], me[1], me[2]) if me else None; done.append(w)
        for w in self.words:
            if w['kind'] != 'label': self.sounds.append((w['t0'], 'pop', .95))
    def wide(self, text, F, size):
        c = bpy.data.curves.new('m', 'FONT'); c.font = F; c.size = size; c.body = text.replace('*', ''); o = bpy.data.objects.new('m', c); self.S.collection.objects.link(o); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
    def wrap(self, text, F, size, lim): # even lines, no single word left over
        W = text.upper().split(); full = self.wide(' '.join(W), F, size); n = max(1, math.ceil(full / lim)); best = None
        def cuts(k, i):
            if k == 1: yield [W[i:]]; return
            for j in range(i + 1, len(W) - k + 2):
                for r in cuts(k - 1, j): yield [W[i:j]] + r
        if n > len(W): n = len(W)
        for c in cuts(min(n, 5), 0) if len(W) < 16 else [[W[i * len(W) // n:(i + 1) * len(W) // n] for i in range(n)]]:
            m = max(sum(len(x) for x in l) + len(l) for l in c)
            if best is None or m < best[0]: best = (m, c)
        out, on = [], False
        for l in best[1]: # keep *yellow* going over a line break
            s = ' '.join(l); a = ('*' if on else '') + s; on = (a.count('*') % 2) == 1; out.append(a + ('*' if on else ''))
        return out
