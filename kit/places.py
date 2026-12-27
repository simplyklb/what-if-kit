"""Rooms and streets. Each one returns named spots. The camera looks from the front; people stand around y = 0, the back wall is at y = 2."""
from people import *
def pot(x, y, z, r, h, m, lid=None, ol=.006):
    o = obj('pot', *tube([(x, y, z), (x, y, z + h)], r, 24), m); outline(o, ol)
    if lid: o = obj('lid', *ell((x, y, z + h), (r * 1.06, r * 1.06, .035), 24, 10), m); outline(o, ol); o = obj('lk', *ell((x, y, z + h + .045), (.022, .022, .022), 12, 8), lid); outline(o, .004)
def plant(x, y, z, r, h, mpot, leaf, n=9, big=1.0):
    pot(x, y, z, r, h, mpot)
    for i in range(n): a = i * 2.4; t = .25 + .55 * ((i * 5) % n) / n; o = obj('leaf', *ell((0, 0, .12 * big), (.026 * big, .008 * big, .11 * big), 12, 10), leaf); o.location = (x, y, z + h); o.rotation_euler = (t, 0, a); outline(o, .004)
def ground(cols, R, x0=-14, x1=14, y0=-6, y1=2.2, w=.44):
    y = y0
    while y < y1:
        x = x0 + R.random()
        while x < x1: l = R.uniform(1.3, 2.6); k = R.randrange(len(cols)); box('board', (x + l / 2, y, -.03), (l - .012, w - .012, .06), toon(f'board{k}', cols[k]), .006, .004); x += l
        y += w
def window(wx, z=1.80, w=1.3, h=1.35, sky=None, curtain=None, trim='#e2c79f'): # what is outside follows the mood
    night = FILM[0].mood == 'night'; sky = sky or dict(rainy='#93a9bd', day='#9fd4f0', morning='#ffd59a', evening='#f08a5f', night='#2c3d7c')[FILM[0].mood]; R = random.Random(9); tr = toon('w-trim', trim); dk = toon('w-roof', dict(rainy='#6f8295', day='#7f9ab8', morning='#c98d6a', evening='#7a3f63', night='#3b3350')[FILM[0].mood], flat=True); yl = toon('w-lit', '#ffdf8a', flat=True)
    box('w-sky', (wx, 1.94, z), (w, .02, h), toon('w-sky', sky, flat=True), 0, 0); obj('w-orb', *ell((wx + w * .23, 1.92, z + h * .24), (.15, .004, .15), 40, 12), toon('w-orb', '#fff3cf', flat=True))
    if night:
        for q in range(26): obj('star', *ell((wx + R.uniform(-.46, .46) * w, 1.921, z + R.uniform(-.25, .46) * h), (R.choice((.006, .009, .014)),) * 3, 8, 6), toon('star', '#dfe6ff', flat=True))
    for i in range(9):
        x = wx - w * .47 + i * w * .118; q = R.uniform(.16, .42); box('roof', (x, 1.925, z - h * .5 + q / 2), (w * .115, .006, q), dk, 0, 0)
        if night: box('lit', (x, 1.918, z - h * .5 + q * .62), (.030, .004, .040), yl, 0, 0)
    for q in (-1, 0, 1): box('w-v', (wx + q * w * .515, 1.90, z), (.085 if q else .04, .07, h * 1.06), tr, .012, .006)
    for q, t in ((-.51, .11), (0, .04), (.505, .08)): box('w-h', (wx, 1.89, z + q * h), (w * 1.1 if t < .1 else w * 1.26, .08 if t < .1 else .22, t), tr, .012, .006)
    if curtain:
        cu = toon('curtain', curtain); wd = toon('w-rod', '#7d4a34'); gd = toon('w-tie', '#e9b94a')
        for s in (-1, 1):
            for i in range(5): box('curtain', (wx + s * (w * .69 - i * .075), 1.80 - .035 * (i % 2), z - .06 + .01 * i), (.088, .08, h * 1.29), cu, .035, .006)
            box('tie', (wx + s * w * .575, 1.74, z - .35), (.40, .10, .05), gd, .02, .005)
        o = obj('rod', *tube([(wx - w * .86, 1.80, z + h * .637), (wx + w * .86, 1.80, z + h * .637)], .022), wd); outline(o)
    glow('w-glow', (wx, 1.70, z), w * .85, dict(rainy='#b9d0e6', day='#cfe8ff', morning='#ffc46a', evening='#ff8a50', night='#7f9cff')[FILM[0].mood], dict(rainy=.08, day=.10, morning=.26, evening=.22, night=.16)[FILM[0].mood])
def bedroom(wall='#7f8fb8', floor='#a8745a', blanket='#4fa3a0', curtain='#e07a5f', rug='#d9a441'):
    """bed along the left wall, nightstand right of it, window, shelf, wardrobe on the right"""
    FILM[0].blocks = [('bed', -2.45, .25, -.04, 1.32), ('nightstand', .12, .58, .72, 1.14), ('wardrobe', 1.85, 1.24, 3.05, 1.97)]; FILM[0].place = 'bedroom'; R = random.Random(5); f = lin(floor)
    with painted():
        wl, tr, wd, wd2, cr, dk, lf = toon('wall', wall), toon('trim', '#f0dcc0'), toon('wood', '#b0703f'), toon('wood2', '#7d4a34'), toon('cream', '#f6e6cb'), toon('dark', '#3b3350'), toon('leafm', '#5f9a58'); rd, bl, gd = toon('red', '#d3523f'), toon('blue', '#6f94cf'), toon('gold', '#e9b94a')
        box('wall', (0, 2.05, 4), (40, .1, 9), wl, 0, 0); box('skirt', (0, 1.98, .08), (40, .05, .16), tr, .01, .006); k = [int(floor[i:i + 2], 16) for i in (1, 3, 5)]; ground(['#%02x%02x%02x' % tuple(min(255, int(c * m)) for c in k) for m in (1, .94, 1.06, .89)], R)
        for i in range(-22, 23): box('stripe', (i * .42, 1.995, 2.6), (.030, .012, 4.9), toon('stripe', '#%02x%02x%02x' % tuple(min(255, int(int(wall[j:j + 2], 16) * 1.10 + 6)) for j in (1, 3, 5))), 0, 0)
        window(.45, 1.92, 1.25, 1.25, curtain=curtain)
        # bed
        box('bedbase', (-1.25, .78, .22), (2.30, 1.04, .22), wd, .03); [box('leg', (x, y, .06), (.09, .09, .14), wd2, .01) for x in (-2.30, -.2) for y in (.34, 1.22)]; box('headb', (-2.42, .78, .62), (.10, 1.16, .92), wd, .05); box('headin', (-2.365, .78, .66), (.02, .90, .60), wd2, .03, .004); box('footb', (-.09, .78, .36), (.08, 1.12, .44), wd, .04)
        box('mattress', (-1.25, .78, .385), (2.20, .98, .13), cr, .05); o = fuse('pillow', [ell((-2.08, .78 + q * .09, .50), (.20, .20, .085)) for q in (-3, -1, 1, 3)], toon('pillow', '#fffaf0'), .016, 6); outline(o)
        box('throw', (-.62, .78, .40), (.90, 1.04, .135), toon('blanketm', blanket), .05); [box('throwline', (-.98 + q * .30, .775, .402), (.06, 1.05, .137), cr, .03, 0) for q in range(3)]
        # nightstand
        box('stand', (.42, .86, .28), (.52, .48, .50), wd, .03); box('standtop', (.42, .86, .55), (.60, .56, .05), wd2, .02); [box('drawer', (.42, .612, z), (.42, .02, .17), wd2, .02, .005) for z in (.18, .40)]; [outline(o, .004) for o in [obj('knob', *ell((.42, .592, z), (.022, .022, .022), 14, 10), gd) for z in (.18, .40)]]
        o = obj('lampfoot', *cap((.60, .98, .59), (.60, .98, .64), .085, .05, 5), bl); outline(o); o = obj('lamppole', *tube([(.60, .98, .60), (.60, .98, .90)], .016), gd); outline(o, .004); o = obj('lampshade', *cap((.60, .98, 1.04), (.60, .98, .92), .09, .15, 8), toon('shade', '#ffe2a6')); outline(o)
        # shelf with books, picture, wardrobe, chair with clothes, rug, slippers
        box('shelf', (-1.55, 1.86, 1.72), (1.25, .24, .05), wd2, .01); x = -2.12
        for i in range(12): w, h = R.uniform(.045, .085), R.uniform(.20, .32); box('book', (x + w / 2, 1.85, 1.745 + h / 2), (w - .006, .17, h), (rd, bl, gd, cr, lf, dk)[R.randrange(6)], .008, .004, (0, .16 if i == 7 else 0, 0)); x += w + (.03 if i == 7 else 0)
        plant(-1.10, 1.84, 1.745, .065, .10, rd, lf); box('frame', (-1.50, 1.98, 2.50), (.80, .05, .56), wd2, .015); box('pic', (-1.50, 1.95, 2.50), (.66, .02, .42), bl, 0, .004); [obj('hill', *ell((x, 1.938, 2.33), (.24, .006, h), 24, 10), m) for x, h, m in ((-1.62, .16, lf), (-1.34, .11, gd))]
        box('robe', (2.45, 1.62, 1.18), (1.20, .70, 2.30), wd, .03); [box('robedoor', (2.45 + s * .29, 1.262, 1.22), (.54, .03, 2.06), wd2, .02, .006) for s in (-1, 1)]; [box('robeh', (2.45 + s * .06, 1.235, 1.18), (.03, .03, .26), gd, .01, .004) for s in (-1, 1)]; box('robebox', (2.30, 1.6, 2.45), (.60, .44, .24), bl, .03); o = obj('ball', *ell((2.78, 1.5, 2.46), (.13, .13, .13), 26, 18), rd); outline(o)
        for x, z, w, h, m, a in ((1.55, 1.92, .30, .40, rd, .05), (1.55, 1.44, .26, .32, gd, -.06)): box('poster', (x, 1.985, z), (w, .01, h), m, 0, .005, (0, a, 0)); box('posterin', (x, 1.978, z), (w * .7, .006, h * .5), cr, 0, .003, (0, a, 0))
        for nm, rr, m in (('rug', (1.15, .62, .014), cr), ('rug1', (1.04, .54, .018), toon('rugm', rug)), ('rug2', (.66, .32, .021), cr), ('rug3', (.58, .27, .024), rd)): o = obj(nm, *ell((0, 0, 0), rr, 72, 8), m); o.location = (.9, -.35, .004)
        for s in (0, 1): o = fuse('slipper', [ell((1.55 + s * .19, -.55 + s * .05, .04), (.065, .13, .045))], bl, .012, 3); outline(o, .005)
        o = fuse('laundry', [ell((3.0 + .16 * math.cos(i * 2.4), .75 + .14 * math.sin(i * 2.4), .09 + .035 * i), (.17, .14, .07)) for i in range(6)], gd, .016, 5); outline(o); box('sock', (2.62, .35, .025), (.24, .09, .035), cr, .017, .004, .5)
        cv = [fuse('cover', [ell((-1.52 + i * .10, .78 + q * .23, .475 + (.16 + (.10 if i > 9 else 0) if q == 0 else .10 if abs(q) == 1 else 0)), (.13, .22, .17 if abs(q) < 2 else .10), 16, 10) for i in range(14) for q in (-2, -1, 0, 1, 2)], toon('blanketm', blanket), .02, 10), fuse('coverfold', [ell((-1.60, .78 + q * .11, .53 + .15 * math.cos(q * .38)), (.085, .10, .085), 14, 8) for q in range(-4, 5)], cr, .016, 6)]
        for o in cv: outline(o); o.hide_render = True
    def tuck(t0, t1, who): # the blanket over somebody who is lying down
        showing([o for o in who.solid if o.name.split('.')[0] in ('trousers', 'shoe', 'sole', 'lace')], ([(0, True)] if t0 > 0 else []) + [(max(0, t0 - .001), False), (t1, True)])
        showing(cv, ([(0, False)] if t0 > 0 else []) + [(max(0, t0 - .001), True), (t1, False)]) 
    return dict(tuck=tuck, bed_seat=(-.40, .46), bed_feet=(-.78, .78), bed_height=.45, nightstand=(.30, .74, .575), lamp=(.60, .80, .98), floor=(1.0, -.1), window=(.45, 1.8, 1.9))
def kitchen(wall='#8d7fb0', cupboards='#3f9490', curtain='#c94f45'):
    """window and chair space on the left, counter in the middle, a fridge that opens on the right"""
    FILM[0].blocks = [('counter', -.25, 1.23, 2.65, 1.97), ('fridge', 2.79, 1.18, 3.71, 1.97)]; FILM[0].place = 'kitchen'; R = random.Random(3)
    with painted():
        wl, trim, wood, wood2, knob, red, blue, cream, leaf, steel, dark = toon('wall', wall), toon('trim', '#e2c79f'), toon('wood', '#a8643c'), toon('wood2', '#7d4a34'), toon('knob', '#e9b94a'), toon('red', '#d3523f'), toon('blue', '#7d9cc9'), toon('cream', '#f0dcb8'), toon('leafm', '#5f9a58'), toon('steel', '#a9b2c8'), toon('dark', '#3b3350')
        cab = toon('cab', cupboards); cab2 = toon('cab2', '#%02x%02x%02x' % tuple(min(255, int(int(cupboards[j:j + 2], 16) * 1.12 + 8)) for j in (1, 3, 5))); orange = toon('orange', '#e79a3c')
        box('wall', (0, 2.0, 4), (40, .1, 9), wl, 0, 0); box('skirt', (0, 1.93, .08), (40, .05, .16), trim, .01, .006); ground(['#a8674a', '#9c5d43', '#b37152', '#94563e'], R)
        for j in range(5):
            for i in range(12): k = R.randrange(4); box('tile', (.0 + i * .232, 1.935, 1.06 + j * .185), (.222, .03 + .006 * R.random(), .175), toon(f'tile{k}', ('#c9c3e0', '#d2cce8', '#bdb6d8', '#dcd2e6')[k]), .012, .003)
        box('c-base', (1.2, 1.62, .46), (2.72, .62, .80), cab, .02); box('c-kick', (1.2, 1.40, .06), (2.6, .4, .12), dark, 0, 0); box('c-top', (1.2, 1.60, .92), (2.90, .74, .075), wood, .02); box('c-up', (1.2, 1.78, 2.42), (2.72, .34, .78), cab, .02); box('c-crown', (1.2, 1.74, 2.85), (2.86, .44, .09), wood, .02)
        for i in range(4):
            x = .21 + i * .66
            for z, y in ((2.42, 1.60), (.45, 1.30)): box('door', (x, y, z), (.60, .035, .68), cab2, .012, .006); box('panel', (x, y - .020, z), (.42, .02, .50), cab, .012, .005); k = 1 if i % 2 == 0 else -1; o = obj('k', *ell((x + k * .25, y - .05, z - .22 if z > 1 else z + .24), (.024, .024, .024), 14, 10), knob); outline(o, .004)
        pot(.12, 1.52, .96, .12, .15, red, knob); pot(.40, 1.62, .96, .07, .24, cream, knob); pot(.57, 1.62, .96, .07, .19, blue, knob); pot(.73, 1.62, .96, .07, .14, cream, knob); pot(1.02, 1.55, .96, .065, .15, steel)
        for dx, l, a in ((-.03, .30, -.25), (.01, .34, .05), (.03, .29, .30)): P = Vector((1.02 + dx, 1.55, 1.08)); e = P + Vector((math.sin(a) * l, 0, math.cos(a) * l)); o = obj('spoon', *tube([P, e], .010), wood2); outline(o, .004); o = obj('sp', *ell(e, (.032, .012, .045), 14, 8), wood2); outline(o, .004)
        box('board2', (1.33, 1.80, 1.20), (.34, .04, .46), wood2, .04, .006, (-.12, .06, 0)); box('toast', (1.80, 1.52, 1.07), (.34, .22, .22), blue, .06); box('slot', (1.80, 1.52, 1.185), (.22, .04, .012), dark, 0, 0); box('tl', (1.985, 1.50, 1.08), (.03, .05, .03), knob, .008, .004)
        for x, y, z, m in ((2.22, 1.50, 1.04, red), (2.34, 1.56, 1.04, red), (2.28, 1.46, 1.10, orange), (2.42, 1.48, 1.03, leaf)): o = obj('fruit', *ell((x, y, z), (.062, .062, .060), 18, 12), m); outline(o, .005)
        o = obj('bowl', *ell((2.31, 1.51, .985), (.20, .14, .055), 26, 12), cream); outline(o); o = obj('rail', *tube([(.05, 1.86, 1.90), (2.4, 1.86, 1.90)], .012), dark); outline(o, .004)
        for x, r in ((1.55, .105), (1.82, .085), (2.05, .070)): o = obj('ph', *tube([(x, 1.84, 1.90), (x, 1.84, 1.74)], .012), dark); outline(o, .004); o = obj('pan', *ell((x, 1.84, 1.74 - r), (r, .030, r), 26, 12), steel); outline(o, .006)
        box('towel', (1.20, 1.255, .60), (.24, .02, .36), cream, .01, .005); [box('ts', (1.20, 1.240, z), (.24, .012, h), red, 0, 0) for z, h in ((.50, .03), (.46, .015))]; o = obj('bar', *tube([(1.03, 1.23, .77), (1.37, 1.23, .77)], .010), steel); outline(o, .004)
        # fridge: the lower door opens
        fg = toon('fridge', '#dfe2ec'); box('fr1', (3.25, 1.60, .72), (.92, .72, 1.36), fg, .04); box('fr2', (3.25, 1.55, 1.78), (.92, .72, .70), fg, .06); box('fh', (2.90, 1.15, 1.72), (.04, .05, .34), steel, .015, .005); box('in', (3.25, 1.236, .72), (.80, .01, 1.24), toon('inn', '#fff3c4', flat=True), 0, .006); S_ = lambda k, c: toon('in-' + k, c, flat=True)
        [box('fshelf', (3.25, 1.225, z), (.80, .022, .022), S_('sh', '#d6cfb4'), 0, .003) for z in (.42, .74, 1.06)]
        for x, z, w, h, m in ((3.02, .55, .09, .24, S_('c', '#f3dfae')), (3.16, .53, .09, .20, S_('b', '#a9b4b8')), (3.42, .51, .24, .16, S_('r', '#e2603c')), (3.02, .83, .20, .15, S_('l', '#7fae4c')), (3.32, .86, .10, .21, S_('r', '#e2603c')), (3.50, .84, .13, .17, S_('k', '#f0bd45')), (3.42, 1.17, .10, .20, S_('c', '#f3dfae')), (3.55, 1.15, .09, .16, S_('b', '#a9b4b8')), (3.12, .22, .30, .22, S_('l', '#7fae4c')), (3.45, .22, .26, .22, S_('o', '#ec9d3a'))): box('food', (x, 1.222, z), (w, .020, h), m, .008, .004)
        for x, z, w, h, m, a in ((3.12, 1.86, .17, .22, cream, .06), (3.36, 1.80, .20, .15, toon('note', '#f3d66a'), -.08)): box('paper', (x, 1.175, z), (w, .008, h), m, 0, .004, (0, a, 0)); o = obj('mag', *ell((x, 1.165, z + h * .42), (.022, .012, .022), 12, 8), red); outline(o, .003)
        box('cereal', (3.05, 1.55, 2.30), (.20, .12, .32), red, .008); box('cer2', (3.05, 1.485, 2.32), (.14, .01, .12), cream, 0, .003); box('basket', (3.40, 1.55, 2.24), (.36, .30, .20), wood, .03)
        door = empty('fridge-door', (3.70, 1.20, .72)); D = [box('door1', (-.45, -.035, 0), (.90, .07, 1.34), fg, .03), box('dh', (-.81, -.095, .33), (.04, .05, .44), steel, .015, .005), box('paper', (-.44, -.075, .40), (.24, .008, .30), cream, 0, .004, (0, -.04, 0))]
        for o in D: o.parent = door
        window(-1.35, curtain=curtain); plant(-1.05, 1.78, 1.17, .065, .09, toon('terra', '#c9744a'), leaf)
        o = obj('clock', *ell((-.32, 1.92, 2.45), (.17, .035, .17), 36, 14), cream); outline(o, .009); [obj('chand', *tube([(-.32, 1.875, 2.45), p], .007), dark) for p in ((-.32, 1.875, 2.57), (-.24, 1.875, 2.41))]
        box('pf', (-2.75, 1.93, 2.0), (.62, .05, .78), wood2, .015); box('pp', (-2.75, 1.90, 2.0), (.48, .02, .62), cream, 0, .004); [obj('fruitpic', *ell((-2.75 + dx, 1.885, 1.94 + dz), (.10, .008, .10), 24, 10), m) for dx, dz, m in ((-.07, 0, red), (.08, .01, orange), (.0, .13, leaf))]
        for nm, rr, m in (('rug', (1.60, .80, .014), cream), ('rug1', (1.46, .70, .017), toon('krug2', '#48759a')), ('rug2', (1.12, .52, .020), cream), ('rug3', (1.04, .47, .023), toon('krug3', '#5b8cab'))): o = obj(nm, *ell((0, 0, 0), rr, 72, 8), m); o.location = (.2, -.02, .004)
    def fridge(t0, t1): # opens, lights the room, closes
        for t, a in ((t0, 0), (t0 + .15, 6), (t0 + .30, 20), (t0 + .45, 38), (t0 + .65, 62), (t0 + .9, 78), (t0 + 1.15, 74), (t1, 74), (t1 + .4, 30), (t1 + .6, 0)): key(door, 'rotation_euler', t, rad(a), 2)
        FILM[0].lamp((3.25, 1.206, .85), 110, t0 + .07, t1 + .5, panel=True, halo=(3.05, 1.0, .85), size=1.7)
    return dict(chair=(-1.1, .35), floor=(.4, 0), counter=(1.55, 1.30, .96), fridge=fridge, fridge_front=(2.45, .75), fridge_handle=(2.86, 1.02, 1.05), fridge_shelf=(3.10, 1.14, 1.10), window=(-1.35, 1.8, 1.8))
def chair(at, face=0, col='#a8643c', seat='#d3523f'):
    with painted():
        c = empty('chair', (*at, 0)); c.rotation_euler = (0, 0, rad(face)); w, w2 = toon('wood', col), toon('wood2', '#7d4a34'); P = [box('seat', (0, 0, .39), (.50, .48, .05), w, .02), box('cush', (0, -.01, .425), (.44, .42, .05), toon('seatm', seat), .02), box('rail1', (0, .225, .92), (.46, .04, .12), w, .02), box('rail2', (0, .225, .70), (.46, .035, .07), w, .015)]
        for x in (-.21, .21): P += [box('leg', (x, -.20, .19), (.05, .05, .38), w2, .01), box('leg', (x, .225, .49), (.05, .05, .98), w2, .01)]
        for o in P: o.parent = c
    return tuple(at)
def street(shops=('#d98e5f', '#6fa3a8', '#c9657a', '#d9b45f', '#7f8fc0'), road='#5a5a70'):
    """a pavement in front of a row of small shops and houses, with a tree, a lamp post, a bench and a hydrant"""
    FILM[0].blocks = [('bench', -2.30, 1.03, -.80, 1.56), ('hydrant', 3.0, .82, 3.3, 1.08)]; FILM[0].place = 'street'; FOG[:] = [1.5, 9]; R = random.Random(8); m = FILM[0].mood; night = m == 'night'
    with painted():
        sky = toon('sky', dict(rainy='#9fb0bf', day='#8fcdf0', morning='#ffd9a0', evening='#f0906a', night='#26336b')[m], flat=True); box('sky', (0, 14, 6), (70, .1, 30), sky, 0, 0); cl = toon('cloud', dict(rainy='#9fb0bf', day='#ffffff', morning='#fff0d4', evening='#ffc09a', night='#3f4f8f')[m], flat=True)
        for x, z, s in ((-6, 7.2, 1.0), (1.5, 8.4, 1.4), (8.5, 7.0, .9)): [obj('cloud', *ell((x + dx * s, 13.5, z + dz * s), (r * s, .1, r * .62 * s), 26, 14), cl) for dx, dz, r in ((-.9, 0, .8), (0, .25, 1.1), (1.0, .05, .85), (1.8, -.1, .5))]
        gr, st, wd, dk, cr, gl, lf, rd, gd = toon('pave', '#c9bfb8'), toon('kerb', '#a69fa8'), toon('wood', '#a8643c'), toon('dark', '#3b3350'), toon('cream', '#f6e6cb'), toon('glass', '#ffdf8a' if night else '#9fd0dc', flat=night), toon('leafm', '#5f9a58'), toon('red', '#d3523f'), toon('gold', '#e9b94a')
        y = -.62
        while y < 2.4:
            x = -13
            while x < 13: w = .78; k = R.randrange(3); box('slab', (x + w / 2, y + .3, -.03), (w - .02, .58, .06), toon(f'slab{k}', ('#cbbfb6', '#c1b5ae', '#d3c8bd')[k]), .008, .003); x += w
            y += .6
        box('kerb', (0, -.72, -.05), (30, .20, .12), st, .02); box('road', (0, -4.2, -.12), (40, 6.8, .06), toon('road', road), 0, 0); [box('dash', (i * 1.9, -3.0, -.085), (1.0, .13, .02), cr, 0, 0) for i in range(-6, 7)]
        x = -10.4
        for i in range(8):
            w = R.uniform(2.3, 3.0); h = R.uniform(3.6, 5.0); c = toon(f'shop{i % len(shops)}', shops[i % len(shops)]); cx = x + w / 2; box('house', (cx, 3.6, h / 2), (w, 2.0, h), c, .02, .010); box('cornice', (cx, 2.58, h - .08), (w + .10, .14, .16), cr, .02); box('base', (cx, 2.59, .12), (w, .06, .24), st, 0, .004)
            box('doorway', (cx - w * .30, 2.585, .98), (.66, .05, 1.90), cr, .01); box('fdoor', (cx - w * .30, 2.555, .95), (.54, .05, 1.78), (wd, rd, dk)[i % 3], .02, .005); box('dwin', (cx - w * .30, 2.525, 1.45), (.34, .02, .50), gl, .01, .004); o = obj('dk', *ell((cx - w * .30 + .19, 2.51, .95), (.028, .028, .028), 12, 8), gd); outline(o, .003)
            box('shopw', (cx + w * .17, 2.575, 1.12), (w * .50, .05, 1.06), cr, .01); box('shopg', (cx + w * .17, 2.545, 1.12), (w * .46, .03, .94), gl, 0, .004); n = 6; aw = w * .56
            for q in range(n): box('awning', (cx + w * .17 - aw / 2 + (q + .5) * aw / n, 2.36, 1.86), (aw / n, .50, .05), (c, cr)[q % 2] if i % 2 else (rd, cr)[q % 2], .01, .004, (.42, 0, 0))
            for q in range(3):
                for k in range(1 if h < 4.1 else 2): X = cx + (q - 1) * w * .30; Z = 2.62 + k * 1.05; box('hw', (X, 2.585, Z), (.52, .05, .74), cr, .01, .005); box('hg', (X, 2.555, Z), (.42, .03, .62), gl if not night or R.random() < .6 else dk, 0, .003); box('hbar', (X, 2.535, Z), (.03, .02, .62), cr, 0, 0); box('sill', (X, 2.52, Z - .39), (.62, .12, .06), cr, .01, .004)
            x += w + .04
        for X in (-3.4, 4.4): # trees
            o = fuse('trunk', [cap((X, 1.5, 0), (X + .05, 1.5, 1.5), .13, .09), cap((X + .05, 1.5, 1.2), (X + .4, 1.45, 1.9), .07, .05)], wd, .02, 4); outline(o, .009); o = fuse('crown', [ell((X + dx, 1.5 + dy, 2.3 + dz), (r, r * .9, r * .85), 20, 14) for dx, dy, dz, r in ((0, 0, 0, .72), (-.55, .1, -.12, .52), (.58, 0, -.08, .55), (.15, -.1, .50, .55), (-.30, 0, .42, .48))], lf, .045, 3); outline(o, .012)
        o = obj('post', *tube([(1.95, 1.25, 0), (1.95, 1.25, 2.9)], .045), dk); outline(o); o = obj('post2', *cap((1.95, 1.25, 0), (1.95, 1.25, .30), .10, .05, 6), dk); outline(o); o = obj('globe', *ell((1.95, 1.25, 3.05), (.19, .19, .21), 26, 18), toon('globe', '#fff0c0', flat=True)); outline(o, .009)
        for z, d in ((.45, 0), (.45, .15), (.45, .30), (.70, .38), (.86, .40)): box('bench', (-1.55, 1.10 + d, z), (1.50, .13 if z < .5 else .04, .045 if z < .5 else .12), wd, .012)
        [box('bleg', (-1.55 + s * .62, 1.26, .22), (.06, .42, .44), dk, .01) for s in (-1, 1)]
        o = fuse('hydrant', [cap((3.15, .95, 0), (3.15, .95, .48), .12, .11), ell((3.15, .95, .50), (.14, .14, .11)), ell((3.15, .95, .62), (.05, .05, .05)), cap((2.98, .95, .34), (3.32, .95, .34), .055, .055)], rd, .012, 3); outline(o)
    if night: FILM[0].lamp((1.95, 1.05, 2.7), 260, 0, 999, halo=(1.95, 1.1, 2.9), size=1.1)
    return dict(pavement=(0, .3), bench=(-1.55, 1.20), lamp=(1.95, 1.0, 3.0), hydrant=(3.15, .8, .7))
def plain(col='#ffc857', floor=None):
    """one flat colour, for a quick idea or a cutaway"""
    FILM[0].place = 'plain'
    with painted(): box('wall', (0, 2.6, 4), (40, .1, 12), toon('wall', col), 0, 0); box('floor', (0, -2, -.05), (40, 9.2, .1), toon('floorm', floor or '#%02x%02x%02x' % tuple(int(int(col[i:i + 2], 16) * .86) for i in (1, 3, 5))), 0, 0)
    return dict(floor=(0, 0))
