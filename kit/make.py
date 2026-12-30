"""Turns scenes/<name>/scene.py into pictures and a video. Only Blender is needed:
blender -b --factory-startup --disable-autoexec -P kit/make.py -- scenes/<name> check     quick small pictures of the whole story, on one sheet
blender -b --factory-startup --disable-autoexec -P kit/make.py -- scenes/<name> film      the finished video, scenes/<name>/film.mp4
blender -b --factory-startup --disable-autoexec -P kit/make.py -- scenes/<name> words     only the words, sounds and music again, after a film
blender -b --factory-startup --disable-autoexec -P kit/make.py -- any cast                three new people, drawn from a hat"""
import bpy, sys, os, json, glob, subprocess, time, math
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT); sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index('--') + 1:]; HOME = os.path.abspath(A[0]); MODE = A[1] if len(A) > 1 else 'check'; WORK = os.path.join(HOME, 'work')
def load():
    import film; g = {k: v for k, v in vars(film).items() if not k.startswith('__')}; p = os.path.join(HOME, 'scene.py'); g['HERE'] = HOME
    with open(p, encoding='utf-8') as f: exec(compile(f.read(), p, 'exec'), g)
    return film.FILM[0].finish(), g['WARN']
def picks(F): # the moments worth looking at
    T = set()
    for i, s in enumerate(F.shots): e = F.shots[i + 1]['t'] if i + 1 < len(F.shots) else F.end; T |= {s['t'] + .15, e - .1}
    for w in F.words: T.add((w['t0'] + w['t1']) / 2)
    T = sorted(T); out = []
    for t in T:
        if not out or t - out[-1] > .3: out.append(t)
    for a, b in zip(out[:], out[1:]):
        if b - a > 1.3: out += [a + (b - a) * k / math.ceil((b - a) / 1.1) for k in range(1, math.ceil((b - a) / 1.1))]
    return sorted(round(t, 2) for t in out)
def draw_words(F, folder): # every bubble and title is one see-through picture
    from draw import lin, tube
    S = bpy.data.scenes.new('words'); S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.eevee.taa_render_samples = 32; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.cameras.new('wc'); c.type = 'ORTHO'; c.ortho_scale = 1920; c.clip_end = 1000; o = bpy.data.objects.new('wc', c); o.location = (0, 0, 100); S.collection.objects.link(o); S.camera = o; bpy.context.window.scene = S if bpy.context.window else S
    def mat(n, h): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); q = t.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = lin(h); t.links.new(e.outputs[0], q.inputs[0]); return m
    INK, PAPER, YEL = mat('wi', '#1b1220'), mat('wp', '#fffaf0'), mat('wy', '#ffc83d'); own = []
    def poly(P, z, m): me = bpy.data.meshes.new('p'); me.from_pydata([(x, y, z) for x, y in P], [], [tuple(range(len(P)))]); me.materials.append(m); o = bpy.data.objects.new('p', me); S.collection.objects.link(o); own.append(o)
    def oval(x, y, a, b, z, m, k=2.3): P = []; [P.append((x + a * math.copysign(abs(math.cos(t)) ** (2 / k), math.cos(t)), y + b * math.copysign(abs(math.sin(t)) ** (2 / k), math.sin(t)))) for t in [2 * math.pi * i / 96 for i in range(96)]]; poly(P, z, m)
    def text(s, x, y, size, z, m, fat=0): d = bpy.data.curves.new('t', 'FONT'); d.font = F.font; d.size = size; d.body = s; d.offset = fat; d.materials.append(m); o = bpy.data.objects.new('t', d); o.location = (x, y, z); S.collection.objects.link(o); own.append(o)
    L = []
    for n, w in enumerate(F.words):
        x, y = w['x'] - 960, 540 - w['y']; k = w['size']; bubble = w['kind'] in ('say', 'think')
        if bubble:
            a, b = w['w'] / 2, w['h'] / 2; dx, dy = w['to'][0] - 960 - x, 540 - w['to'][1] - y; d = math.hypot(dx, dy) or 1; ux, uy = dx / d, dy / d; r = 1 / math.sqrt((ux / a) ** 2 + (uy / b) ** 2); gap = max(24, d - r - w['to'][2]); oval(x, y, a + 6, b + 6, 1, INK); oval(x, y, a, b, 3, PAPER)
            if w['kind'] == 'say':
                e = r + min(gap * .62, 78); px, py = -uy, ux
                for f, z, m, ex in ((26, .9, INK, 9), (18, 4, PAPER, -5)): poly([(x + ux * (r - 26) + px * f, y + uy * (r - 26) + py * f), (x + ux * (r - 26) - px * f, y + uy * (r - 26) - py * f), (x + ux * (e + ex), y + uy * (e + ex))], z, m)
            else:
                for q, s in ((.32, 17), (.74, 10)): g = r + 6 + min(gap, 100) * q; oval(x + ux * g, y + uy * g, s + 5, s + 5, 1, INK, 2); oval(x + ux * g, y + uy * g, s, s, 3, PAPER, 2)
        H = k * 1.16; top = y + (len(w['lines']) - 1) * H / 2 - k * .36
        for i, l in enumerate(w['lines']):
            X = x - F.wide(l, F.font, k) / 2; on = False; parts = l.split('*')
            for j, s in enumerate(parts):
                if s:
                    if bubble: text(s, X, top - i * H, k, 6, INK)
                    else: text(s, X, top - i * H, k, 6, YEL if on else PAPER); text(s, X, top - i * H, k, 5, INK, .11 if False else k * .0); [text(s, X + math.cos(t) * k * .085, top - i * H + math.sin(t) * k * .085 - (k * .03), k, 4, INK) for t in [2 * math.pi * q / 16 for q in range(16)]]
                    X += F.wide(s + '.', F.font, k) - F.wide('.', F.font, k)
                on = not on
        p = os.path.join(folder, f'word_{n:02d}.png'); S.render.filepath = p; bpy.ops.render.render(write_still=True, scene=S.name); L.append(dict(p=p, t0=w['t0'], t1=w['t1'], x=w['x'] / 1920, y=1 - w['y'] / 1080)); [bpy.data.objects.remove(o) for o in own]; own.clear()
    snd = [(t, s if os.path.isabs(s) else next((q for q in (os.path.join(HOME, s), os.path.join(KIT, 'sounds', s + '.wav')) if os.path.exists(q)), None), v, s) for t, s, v in F.sounds]
    for _, q, _, s in snd:
        if q is None: print('KIT: missing sound', s)
    json.dump(dict(words=L, sounds=[x[:3] for x in snd if x[1]], music=[os.path.join(HOME, F.tune[0]), F.tune[1]] if F.tune else None, last=F.last, end=F.end), open(os.path.join(folder, 'plan.json'), 'w'))
def ram_gb():
    """the computer's memory in GB (Mac, Linux, Windows); 8 if it can't be read"""
    try: return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30
    except (ValueError, OSError, AttributeError):
        try:
            import ctypes
            class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('m', ctypes.c_ulong)] + [(f'x{i}', ctypes.c_ulonglong) for i in range(7)]
            m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.x0 / 2 ** 30
        except Exception: return 8.0
def copy(*a): return subprocess.Popen([os.environ.get('KIT_BLENDER') or bpy.app.binary_path, '-b', '--factory-startup', '--disable-autoexec', '-P', os.path.abspath(__file__), '--', HOME, *map(str, a)], stdout=open(os.path.join(WORK, f'log-{a[0]}-{a[1]}.txt'), 'w'), stderr=subprocess.STDOUT)
def wait(P):
    [p.wait() for p in P]; bad = [f for f in glob.glob(os.path.join(WORK, 'log-*.txt')) if 'Traceback' in open(f, encoding='utf-8', errors='replace').read()]
    if bad: print(open(bad[0], encoding='utf-8', errors='replace').read()[-2500:]); print('KIT: something in scene.py needs fixing, see above'); sys.exit(1)
DIGITS = dict(zip('0123456789.s', ('01110 10001 10011 10101 11001 10001 01110', '00100 01100 00100 00100 00100 00100 01110', '01110 10001 00001 00010 00100 01000 11111', '11110 00001 00001 01110 00001 00001 11110', '00010 00110 01010 10010 11111 00010 00010', '11111 10000 11110 00001 00001 10001 01110', '00110 01000 10000 11110 10001 10001 01110', '11111 00001 00010 00100 01000 01000 01000', '01110 10001 10001 01110 10001 10001 01110', '01110 10001 10001 01111 00001 00010 01100', '00000 00000 00000 00000 00000 01100 01100', '00000 00000 01111 10000 01110 00001 11110')))
def stamp_time(a, t): # the second it happens at, in the bottom left corner of its picture
    import numpy as np; s = f'{t:.1f} s'.replace(' ', ''); g = np.zeros((9, 6 * len(s) + 1), 'f')
    for i, q in enumerate(s): g[1:8, 1 + 6 * i:6 + 6 * i] = [[float(b) for b in r] for r in DIGITS[q].split()]
    g = np.kron(g, np.ones((5, 5), 'f'))[::-1, :, None]; h, w = g.shape[:2]; a[10:10 + h, 10:10 + w, :3] = g * np.array([1, .82, .25], 'f') + (1 - g) * .1
def sheet(T): # one picture of the whole story, times underneath by reading order
    import numpy as np; plan = json.load(open(os.path.join(WORK, 'plan.json'))); W, H = 960, 540; cols = 3; rows = math.ceil(len(T) / cols); out = np.ones((rows * H, cols * W, 4), 'f'); cache = {}
    def px(p):
        if p not in cache: i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; a = np.empty(i.size[0] * i.size[1] * 4, 'f'); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4); cache[p] = a if a.shape[1] == W else a.reshape(H, 2, W, 2, 4).mean((1, 3))
        return cache[p]
    for n, t in enumerate(T):
        a = px(os.path.join(WORK, f'c_{round(t * 100):05d}.png')).copy()
        for w in plan['words']:
            if w['t0'] <= t < w['t1']: q = px(w['p']); a = a * (1 - q[..., 3:]) + q
        stamp_time(a, t)
        r, c = rows - 1 - n // cols, n % cols; a[:4] = a[-4:] = 0; a[:, :4] = a[:, -4:] = 0; a[..., 3] = 1; out[r * H:(r + 1) * H, c * W:(c + 1) * W] = a
    i = bpy.data.images.new('sheet', cols * W, rows * H); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(out.ravel()); i.filepath_raw = os.path.join(HOME, 'check.png'); i.file_format = 'PNG'; i.save()
def join(): # pictures, words, a soft dark edge, sounds, music
    import numpy as np; plan = json.load(open(os.path.join(WORK, 'plan.json'))); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.fps = 24; S.frame_start, S.frame_end = 1, plan['last']; S.view_settings.view_transform = 'Standard'
    y, x = np.mgrid[0:1080, 0:1920].astype('f'); d = np.hypot((x - 960) / 1100, (y - 540) / 620); v = np.zeros((1080, 1920, 4), 'f'); v[..., 0], v[..., 2] = .03, .06; v[..., 3] = np.clip((d - .72) * .62, 0, .42); i = bpy.data.images.new('v', 1920, 1080, alpha=True); i.pixels.foreach_set(v.ravel()); i.filepath_raw = os.path.join(WORK, 'edge.png'); i.file_format = 'PNG'; i.save()
    E = S.sequence_editor_create(); st = E.strips; f = st.new_image('film', os.path.join(WORK, 'f_0001.png'), 1, 1); [f.elements.append(f'f_{k:04d}.png') for k in range(2, plan['last'] + 1)]
    def still(p, a, b, ch): s = st.new_image(os.path.basename(p), p, ch, a); s.right_handle = b; s.blend_type = 'ALPHA_OVER'; return s
    f.right_handle = plan['last'] + 1; still(os.path.join(WORK, 'edge.png'), 1, plan['last'] + 1, 2); T = lambda t: round(t * 24) + 1
    for n, w in enumerate(plan['words']):
        s = still(w['p'], T(w['t0']), min(T(w['t1']), plan['last'] + 1), 3 + n % 6); s.transform.origin = (w['x'], w['y'])
        for q, k in ((0, .55), (2, 1.07), (4, .985), (5, 1)): s.transform.scale_x = s.transform.scale_y = k; [s.transform.keyframe_insert(c, frame=T(w['t0']) + q) for c in ('scale_x', 'scale_y')]
    HIT = {'pop.wav': .031, 'click.wav': .026, 'swipe.wav': .094, 'stamp.wav': .039}
    for n, (t, p, v) in enumerate(plan['sounds']): s = st.new_sound('s', p, 10 + n % 12, max(1, T(t - HIT.get(os.path.basename(p), 0)))); s.volume = v
    if plan['music']:
        s = st.new_sound('m', plan['music'][0], 24, 1); s.right_handle = min(s.right_handle, plan['last'] + 1)
        for q, k in ((1, 1), (s.right_handle - 24, 1), (s.right_handle, 0)): s.volume = plan['music'][1] * k; s.keyframe_insert('volume', frame=q)
    r = S.render; r.use_sequencer = True; r.image_settings.media_type = 'VIDEO'; r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'; r.ffmpeg.gopsize = 12; r.ffmpeg.audio_codec = 'AAC'; r.ffmpeg.audio_bitrate = 192; r.ffmpeg.audio_channels = 'STEREO'; r.ffmpeg.audio_mixrate = 48000
    out = os.path.join(HOME, 'film.mp4'); k = 2
    while os.path.exists(out): out = os.path.join(HOME, f'film-{k}.mp4'); k += 1
    r.filepath = out; r.use_file_extension = False; bpy.ops.render.render(animation=True); print('KIT: your film is', out)
def draw(F, small): F.S.render.image_settings.file_format = 'PNG'; F.S.render.image_settings.compression = 15; F.S.eevee.taa_render_samples = 10 if small else 24; F.S.render.resolution_percentage = 50 if small else 100
def cast(): # nobody's cartoon should star the same person as everybody else's
    import random, colorsys; R = random.Random(); H = lambda h, s, v: '#%02x%02x%02x' % tuple(int(255 * c) for c in colorsys.hsv_to_rgb(h % 1, s, v)); hair = ['curly', 'short', 'long', 'bun', 'none']; skin = ['#f3c9a5', '#eeb48f', '#dba077', '#c98a5e', '#a9683f', '#8a5232', '#6b3d26']; R.shuffle(hair); R.shuffle(skin); h = R.random()
    for i in range(3):
        a = h + i / 3 + R.uniform(-.06, .06); print(f"KIT: hair=('{hair[i]}', '{R.choice(['#2a1e1c', '#4a2c1e', '#7a4526', '#a8482c', '#d9a24a', '#8d8791', H(a + .4, .5, .55)])}'), skin='{skin[i]}', top=('{R.choice(['tee', 'sweater'])}', '{H(a, R.uniform(.45, .7), R.uniform(.65, .9))}'), bottom='{H(a + .45, .35, .45)}', trim='{H(a + .15, .55, .95)}', size={R.choice([.88, .95, 1.0, 1.0, 1.06])}")
if MODE == 'cast': cast()
elif MODE == 'part': F, W = load(); draw(F, False); F.S.frame_start, F.S.frame_end = int(A[2]), int(A[3]); F.S.render.filepath = os.path.join(WORK, 'f_'); bpy.ops.render.render(animation=True)
elif MODE == 'stills':
    F, W = load(); draw(F, True)
    for t in picks(F)[int(A[2])::int(A[3])]: k = max(1, min(F.last, round(t * 24) + 1)); F.S.frame_set(k); F.S.camera = F.cams[F.shot_at((k - 1) / 24)]; F.S.render.filepath = os.path.join(WORK, f'c_{round(t * 100):05d}.png'); bpy.ops.render.render(write_still=True)
else:
    t0 = time.time(); os.makedirs(WORK, exist_ok=True); [os.remove(f) for f in glob.glob(os.path.join(WORK, 'log-*.txt'))]; N = min(int(A[2]) if len(A) > 2 else min(4, (os.cpu_count() or 4) // 3), int(ram_gb() // 3), 8); N = max(1, N)  # about 3 GB a Blender, never more than 8
    assert MODE in ('check', 'film', 'words'), 'say check, film or words'
    if MODE == 'check': [os.remove(f) for f in glob.glob(os.path.join(WORK, 'c_*.png')) + glob.glob(os.path.join(HOME, 'check.png'))]; P = [copy('stills', i, N) for i in range(N)]
    F, W = load(); T = picks(F); last = F.last
    if MODE == 'film': [os.remove(f) for f in glob.glob(os.path.join(WORK, 'f_*.png'))]; c = [1 + last * i // N for i in range(N + 1)]; print(f'KIT: drawing {last} pictures, {N} at a time', flush=True); P = [copy('part', c[i], c[i + 1] - 1) for i in range(N)]
    draw_words(F, WORK); [print('KIT: look at this:', w) for w in W]
    if MODE == 'check': wait(P); sheet(T); print('KIT: pictures in reading order, seconds:', ', '.join(f'{t:.1f}' for t in T)); print('KIT: the sheet is', os.path.join(HOME, 'check.png'))
    else:
        if MODE == 'film': wait(P)
        n = len(glob.glob(os.path.join(WORK, 'f_*.png'))); assert n == last, f'{n} of {last} pictures are there: run film first'; join()
    print(f'KIT: took {time.time() - t0:.0f} seconds')
