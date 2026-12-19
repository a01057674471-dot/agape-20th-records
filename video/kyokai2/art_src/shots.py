"""「教会の2000年」第2回「ローマの国教になった日」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
k1 = _load('k1_shots', '../../kyokai1/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
n2, n4, n6 = k1.n2, k1.n4, k1.n6
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD, ROBE_J = n2.HAIRD, n2.CROWD, n2.WOOD, n2.ROBE_J
STONEC = ('sand', 'pebble', 'stone', 'tan')


def _arch(p, x0, x1, y_spring, y_base):
    """an arched opening: a rectangle with a half-round top"""
    r = (x1 - x0) / 2
    return np.clip(p.rect(x0, y_spring, x1, y_base) + p.ellipse((x0 + x1) / 2, y_spring, r, r) * (p.YY <= y_spring), 0, 1)


def _chapel(S, lit):
    p = S.p
    if lit:
        dusk(S, 1180, cols=('powder', 'sky_pale', 'lavender'), low=('butter', 'sun', 'apricot'))
    else:
        m = (p.YY < 1180).astype(np.float32)
        p.hatch(m, p.flow(-3, 4), ['warmgrey', 'stone', 'lavender', 'slate'], (60, 150), (1.8, 2.5), 1.6, 0.72, seed=S.sd())
        p.hatch(m * p.value(0.0, 1.0, 0, 1100), p.flow(-2, 4), ['pebble', 'cream'], (60, 140), (1.8, 2.4), 1.1, 0.6, alpha=0.6, seed=S.sd())
    ground(S, 1180, cols=('pebble', 'stone', 'olive', 'warmgrey') if not lit else ('sand', 'ochre', 'olive', 'meadow'), flowers=0 if not lit else 30)
    # a small plain chapel; the right half of its roof has fallen in, its wall broken down to a jagged edge
    wall = p.poly([(250, 1240), (250, 780), (560, 780), (620, 840), (660, 800), (720, 900), (780, 860), (830, 940), (830, 1240)])
    erase(S, wall)
    p.form(wall, STONEC, 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.8, alpha=0.75)
    for y in range(820, 1240, 60):
        off = 0 if (y // 60) % 2 else 40
        p.line([(250, y), (830, y)], 'warmgrey', 1.6, 0.6, alpha=0.35)
        for x in range(250 + off, 830, 90): p.line([(x, y), (x, y + 60)], 'warmgrey', 1.4, 0.6, alpha=0.3)
    roof = p.poly([(210, 800), (420, 590), (560, 700), (520, 760), (460, 720), (290, 800)])
    erase(S, roof); p.form(roof, ('terracotta', 'brick', 'sienna'), 30, LIGHT, density=1.6, seed=S.sd()); p.edge(roof, 'sepia', density=0.8, alpha=0.8)
    door = _arch(p, 440, 600, 1060, 1240); p.form(door, ('sepia', 'umber', 'slate', 'indigo'), 0, LIGHT, density=1.8, seed=S.sd())
    win = _arch(p, 320, 380, 900, 980); p.form(win, ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    # fallen stones and a few scrolls lying in the dust
    for (cx, cy, rx, ry) in ((880, 1260, 60, 34), (960, 1300, 44, 26), (700, 1290, 50, 28), (180, 1270, 46, 26), (820, 1340, 34, 20)):
        p.stone(cx, cy, rx, ry)
    for (x, y, ang) in ((380, 1390, 8), (600, 1430, -12), (480, 1500, 20)):
        a = np.radians(ang); dx, dy = 70 * np.cos(a), 70 * np.sin(a)
        sc = p.tube([(x - dx, y - dy), (x + dx, y + dy)], 20, 20); erase(S, sc)
        p.form(sc, ('cream', 'ivory', 'sand', 'tan'), ang, LIGHT, density=1.4, seed=S.sd()); p.edge(sc, 'umber', density=0.8, alpha=0.7)
        for e in (-1, 1):
            p.form(p.ellipse(x + e * dx, y + e * dy, 16, 24), ('tan', 'sienna', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
    if lit:
        p.glow(900, 560, 520, colours=('glow', 'sun', 'butter'), strength=1.4, density=1.1)
        for (x0, x1) in ((380, 520), (600, 720), (760, 860)):
            ray = p.poly([(900, 560), (x0, 1600), (x1, 1600)])
            p.lift(blur(ray, 30), 'sun', 0.35, tooth=0)
        p.flowers((p.YY > 1550) * (p.XX < 400), n=20, size=(5, 8))
        p.grass(p.rect(700, 1230, 900, 1260), height=(20, 40))
    else:
        rr = np.random.default_rng(3)
        for _ in range(40):
            x, y = rr.uniform(100, 980), rr.uniform(300, 1100)
            p.lift(p.blob(x, y, rr.uniform(3, 7), rr.uniform(2, 5), 0.2, seed=int(x)), 'warmgrey', 0.6, tooth=0)


def chapel_ruin():
    """303: a small stone chapel with its roof fallen in, scrolls lying in the dust, grey ash drifting in a pale sky"""
    S = Shot(8201); _chapel(S, False); S.save('chapel_ruin')


def chapel_light():
    """311: the same broken chapel, now with warm morning light pouring in, new grass and flowers"""
    S = Shot(8201); _chapel(S, True); S.save('chapel_light')


def bridge_dawn():
    """312: an old stone arch bridge over a wide river at dawn, far-off banner silhouettes on the far bank; no battle"""
    S = Shot(8202); p = S.p
    dusk(S, 940, cols=('lavender', 'periwinkle', 'mauve'), low=('apricot', 'peach', 'butter'))
    p.glow(760, 900, 360, strength=1.0, density=0.9)
    ridge(S, np.linspace(0, 1080, 6), [920, 880, 900, 870, 890, 920], ('lavender', 'mauve', 'slate', 'violet'), mist=0.5)
    # far bank with small banners on poles (soldiers' camp, only shapes)
    bank = p.below([0, 1080], [950, 950]) * (p.YY < 1000)
    p.form(bank, ('olive', 'moss', 'slate'), 0, LIGHT, density=1.3, seed=S.sd())
    for x in (110, 170, 240, 830, 900, 960):
        pole = p.rect(x - 3, 860, x + 3, 960); fl = p.poly([(x + 3, 862), (x + 40, 876), (x + 3, 890)])
        p.form(np.clip(pole + fl, 0, 1), ('slate', 'indigo', 'violet'), 0, LIGHT, density=1.6, seed=S.sd())
    river = p.rect(0, 1000, 1080, 1420)
    p.form(river, ('sky_pale', 'powder', 'lavender', 'cornflower'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    for y in range(1030, 1420, 38): p.line([(60 + (y * 7) % 300, y), (300 + (y * 7) % 300, y)], 'sun', 2.4, 0.7, alpha=0.6)
    p.lift(blur(p.rect(560, 1000, 960, 1420), 40), 'apricot', 0.25, tooth=0)
    br = p.rect(-10, 940, 1090, 1060)
    for x in (180, 540, 900):
        br = np.clip(br + p.rect(x - 150, 1060, x + 150, 1200), 0, 1)
        br = br * (1 - p.ellipse(x, 1200, 120, 120))
    br = br * (p.YY < 1200)
    erase(S, br); p.form(br, STONEC, 0, LIGHT, density=1.5, seed=S.sd()); p.edge(br, 'umber', density=0.8, alpha=0.8)
    p.line([(-10, 940), (1090, 940)], 'umber', 3, 0.7, alpha=0.7)
    for x in range(20, 1080, 70): p.line([(x, 940), (x, 1060)], 'warmgrey', 1.3, 0.6, alpha=0.3)
    for x in (180, 540, 900):
        p.lift(blur(p.rect(x - 110, 1200, x + 110, 1260), 10), 'slate', 0.2, tooth=0)
    near = p.below([0, 400, 1080], [1440, 1420, 1460])
    p.form(near, ('olive', 'moss', 'grass', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    p.grass(near * (p.YY < 1600), height=(30, 70))
    S.save('bridge_dawn')


def square_open():
    """313: a sunny town square; doors thrown open, people stepping out freely into the morning light"""
    S = Shot(8203); p = S.p
    sky(S, 760, (540, 520, 320))
    for (x0, x1, top, roof) in ((0, 330, 620, 'terracotta'), (750, 1080, 600, 'brick'), (360, 720, 760, 'sienna')):
        wall = p.rect(x0, top, x1, 1180); erase(S, wall)
        p.form(wall, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.7, alpha=0.7)
        rf = p.poly([(x0 - 20, top), ((x0 + x1) / 2, top - 120), (x1 + 20, top)]); erase(S, rf)
        p.form(rf, (roof, 'sienna', 'brick'), 20, LIGHT, density=1.5, seed=S.sd()); p.edge(rf, 'sepia', density=0.8, alpha=0.8)
    for (x, top) in ((165, 900), (915, 880), (540, 960)):
        d = _arch(p, x - 70, x + 70, top + 70, 1180)
        p.lift(d, 'butter', 0.9, tooth=0); p.glow(x, 1080, 140, strength=0.8, density=0.9)
        leaf = p.poly([(x - 70, top + 40), (x - 130, top + 70), (x - 130, 1200), (x - 70, 1180)])
        erase(S, leaf); p.form(leaf, WOOD, 90, LIGHT, density=1.6, seed=S.sd()); p.edge(leaf, 'sepia', density=0.8, alpha=0.8)
    for (x, y) in ((80, 760), (250, 760), (830, 740), (1000, 740), (450, 860), (630, 860)):
        w_ = _arch(p, x - 28, x + 28, y, y + 80); p.form(w_, ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    sq = (p.YY >= 1180).astype(np.float32)
    p.form(sq, ('sand', 'pebble', 'ochre', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    for y in range(1220, 1920, 70): p.line([(0, y), (1080, y)], 'warmgrey', 1.4, 0.6, alpha=0.25)
    p.glow(540, 1300, 520, strength=0.9, density=0.9)
    people = [(160, 1300, 230, 0, False, 0.3), (900, 1290, 230, 1, False, 0.3), (540, 1330, 240, 2, False, 0.2),
              (330, 1500, 320, 3, False, 0.4), (740, 1520, 330, 4, False, 0.4), (520, 1720, 400, 5, True, 0.5)]
    for (x, y, hh, c, b, w_) in people:
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=b, walk=w_)
    S.save('square_open')


def council():
    """325: a great round hall with arched windows, many people seated in curved rows, seen from behind; an open book on a stand at the centre"""
    S = Shot(8204); p = S.p
    wall = (p.YY < 1000).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['sand', 'tan', 'ochre', 'sienna'], (60, 140), (1.8, 2.5), 1.7, 0.72, seed=S.sd())
    dome = p.ellipse(540, 420, 700, 300) * (p.YY < 420)
    p.lift(blur(dome, 20), 'cream', 0.3, tooth=0)
    for x in (130, 330, 540, 750, 950):
        w_ = _arch(p, x - 55, x + 55, 560, 820); erase(S, w_)
        p.form(w_, ('sky_pale', 'powder', 'sun'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(w_, 'umber', density=0.8, alpha=0.8)
        p.glow(x, 700, 150, strength=0.6, density=0.8)
    for x in (230, 440, 640, 850):
        col = p.rect(x - 22, 480, x + 22, 1000); erase(S, col)
        p.form(col, ('cream', 'ivory', 'sand', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'umber', density=0.7, alpha=0.7)
    fl = (p.YY >= 1000).astype(np.float32)
    p.form(fl, ('sienna', 'tan', 'umber', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.glow(540, 1080, 380, strength=1.2, density=1.0)
    st = p.rect(520, 1020, 560, 1140); erase(S, st); p.form(st, WOOD, 90, LIGHT, density=1.5, seed=S.sd())
    bk = p.poly([(450, 1000), (540, 1020), (630, 1000), (630, 1030), (540, 1050), (450, 1030)]); erase(S, bk)
    p.form(bk, ('cream', 'ivory', 'white'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(bk, 'umber', density=0.8, alpha=0.8)
    rows = [(1180, 300, 330, 150), (1380, 430, 440, 230), (1620, 560, 560, 320)]
    j = 0
    for (yb, rx, ry_, hh) in rows:
        n = int(rx / (hh * 0.33)) * 2 + 1
        for q in range(n):
            a = np.pi * (0.08 + 0.84 * q / (n - 1))
            x = 540 - rx * 1.25 * np.cos(a); y = yb - 0.18 * ry_ * np.sin(a)
            figure(S, x, y, hh, coat=CROWD[j % 6] if j % 4 else ('cream', 'ivory', 'sand', 'tan'), hair=HAIRD if j % 3 else ('stone', 'pebble', 'warmgrey'), back=True)
            j += 1
    S.save('council')


def _basilica(S, x, base, s):
    """a big plain-fronted basilica, columns across its porch, steps"""
    p = S.p
    X = lambda v: x + v * s; Y = lambda v: base + v * s
    body = p.rect(X(-360), Y(-560), X(360), Y(0)); erase(S, body)
    p.form(body, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(body, 'umber', density=0.7, alpha=0.7)
    ped = p.poly([(X(-400), Y(-560)), (X(0), Y(-760)), (X(400), Y(-560))]); erase(S, ped)
    p.form(ped, ('terracotta', 'brick', 'sienna'), 20, LIGHT, density=1.5, seed=S.sd()); p.edge(ped, 'sepia', density=0.8, alpha=0.8)
    tri = p.poly([(X(-330), Y(-580)), (X(0), Y(-720)), (X(330), Y(-580))]); p.form(tri, ('cream', 'sand', 'ivory'), 0, LIGHT, density=1.2, seed=S.sd())
    p.form(p.ellipse(X(0), Y(-640), 36 * s, 36 * s), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    shade = p.rect(X(-330), Y(-460), X(330), Y(-60)); p.form(shade, ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
    p.form(_arch(p, X(-80), X(80), Y(-260), Y(-60)), ('butter', 'glow', 'apricot'), 0, LIGHT, density=1.3, seed=S.sd())
    for q in range(8):
        cx = X(-315 + q * 90)
        col = p.rect(cx - 20 * s, Y(-480), cx + 20 * s, Y(-60)); erase(S, col)
        p.form(col, ('cream', 'ivory', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'umber', density=0.7, alpha=0.7)
    beam = p.rect(X(-360), Y(-520), X(360), Y(-470)); erase(S, beam); p.form(beam, ('ivory', 'sand', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd())
    for k in range(3):
        stp = p.rect(X(-380 - k * 20), Y(-60 + k * 20), X(380 + k * 20), Y(-40 + k * 20)); erase(S, stp)
        p.form(stp, ('pebble', 'stone', 'sand'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(stp, 'warmgrey', density=0.6, alpha=0.6)


def basilica():
    """380: a grand basilica in bright morning light, a wide paved plaza before it, small people on the steps"""
    S = Shot(8205); p = S.p
    sky(S, 1240, (860, 420, 360))
    ridge(S, np.linspace(0, 1080, 6), [1180, 1150, 1170, 1140, 1160, 1180], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    _basilica(S, 540, 1300, 1.18)
    pl = (p.YY >= 1300).astype(np.float32) * (1 - p.rect(0, 1300, 1080, 1370) * 0)
    pl = pl * (p.YY >= 1370)
    p.form(pl, ('sand', 'pebble', 'ochre', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    for (x, y, hh, c) in ((300, 1500, 220, 0), (420, 1460, 200, 1), (700, 1480, 210, 2), (820, 1530, 230, 3), (560, 1620, 260, 4)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, walk=0.3)
    S.save('basilica')


def procession():
    """a showy procession in bright sun heading to a far basilica, bright banners; the near street in deep shade"""
    S = Shot(8206); p = S.p
    sky(S, 900, (540, 400, 300))
    ridge(S, np.linspace(0, 1080, 6), [880, 850, 870, 840, 860, 880], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    _basilica(S, 540, 960, 0.5)
    st = (p.YY >= 960).astype(np.float32)
    p.form(st, ('sand', 'pebble', 'ochre', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    rich = [('vermilion', 'red', 'brick', 'sienna'), ('gold', 'amber', 'ochre', 'sienna'), ('violet', 'indigo', 'slate', 'ultramarine'),
            ('teal', 'aqua', 'slate', 'indigo'), ('coral', 'rose', 'brick', 'terracotta')]
    for j, (x, y, hh) in enumerate(((440, 1020, 120), (600, 1030, 120), (380, 1100, 160), (680, 1110, 160), (300, 1210, 210),
                                     (540, 1200, 210), (780, 1220, 210))):
        figure(S, x, y, hh, coat=rich[j % 5], hair=HAIRD, back=True, walk=0.3)
        if j in (2, 3, 5):
            top = y - hh * 1.6
            pole = p.rect(x + hh * 0.2, top, x + hh * 0.2 + 5, y - hh * 0.5)
            fl = p.poly([(x + hh * 0.2 + 5, top), (x + hh * 0.2 + 5 + hh * 0.45, top + hh * 0.15), (x + hh * 0.2 + 5, top + hh * 0.3)])
            erase(S, np.clip(pole + fl, 0, 1)); p.form(pole, ('umber', 'sepia', 'brown'), 90, LIGHT, density=1.5, seed=S.sd())
            p.form(fl, rich[(j + 1) % 5], 0, LIGHT, density=1.6, seed=S.sd())
    # the near street in shadow, a plain person standing aside
    sh = p.poly([(0, 1300), (1080, 1380), (1080, 1920), (0, 1920)])
    p.hatch(sh, p.flow(-4, 6), ['slate', 'indigo', 'umber', 'violet'], (60, 140), (1.8, 2.5), 1.6, 0.72, alpha=0.85, seed=S.sd())
    wl = p.rect(0, 900, 130, 1920); erase(S, wl); p.form(wl, ('stone', 'warmgrey', 'slate', 'umber'), 90, LIGHT, density=1.5, seed=S.sd())
    p.edge(wl, 'sepia', density=0.8, alpha=0.8)
    figure(S, 230, 1700, 420, coat=('stone', 'warmgrey', 'slate', 'umber'), hair=HAIRD, back=True)
    S.save('procession')


def colonnade():
    """a stone colonnade in a governor's courtyard; light from the far opening; the man in white stands alone in the light, seen from behind"""
    S = Shot(8207); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['tan', 'sand', 'ochre', 'stone'], (60, 140), (1.8, 2.5), 1.6, 0.7, seed=S.sd())
    op = _arch(p, 400, 680, 760, 1120); erase(S, op)
    p.form(op, ('sun', 'butter', 'sky_pale'), 0, LIGHT, density=1.2, seed=S.sd())
    p.glow(540, 960, 420, colours=('glow', 'sun', 'butter'), strength=1.3, density=1.1)
    fl = p.poly([(400, 1120), (680, 1120), (1080, 1920), (0, 1920)])
    erase(S, fl); p.form(fl, ('pebble', 'sand', 'stone', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    for k in range(6):
        u = k / 5.0
        for side in (-1, 1):
            xb = 540 + side * (170 + 560 * u ** 1.4); w_ = 22 + 70 * u ** 1.4
            top = 700 - 640 * u ** 1.4; bot = 1140 + 760 * u ** 1.4
            col = p.rect(xb - w_, top, xb + w_, bot); erase(S, col)
            p.form(col, ('ivory', 'cream', 'pebble', 'stone'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'umber', density=0.7, alpha=0.75)
            p.lift(blur(p.rect(xb + (-w_ if side > 0 else w_ * 0.3), top, xb + (-w_ * 0.3 if side > 0 else w_), bot), 4), 'stone', 0.25, tooth=0)
    p.lift(blur(p.ellipse(540, 1180, 200, 50), 20), 'sun', 0.5, tooth=0)
    # a raised seat far off, a small seated official in a red cloak (generic, no likeness)
    seat = p.rect(570, 1000, 650, 1100); erase(S, seat); p.form(seat, STONEC, 0, LIGHT, density=1.4, seed=S.sd())
    figure(S, 610, 1060, 120, coat=('vermilion', 'red', 'brick', 'sienna'), hair=HAIRD, back=False)
    figure(S, 480, 1320, 300, coat=ROBE_J, hair=HAIRD, back=True)
    S.save('colonnade')


def crown_dawn():
    """a crown of thorns resting on a flat stone, dawn light rising behind three far empty crosses"""
    S = Shot(8208); p = S.p
    dusk(S, 1000, cols=('lavender', 'periwinkle', 'mauve'), low=('butter', 'apricot', 'peach'))
    p.glow(540, 980, 460, colours=('glow', 'sun', 'butter'), strength=1.4, density=1.1)
    hill = p.below([0, 300, 540, 780, 1080], [1060, 1000, 980, 1000, 1060])
    p.form(hill, ('olive', 'moss', 'umber', 'sepia'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, seed=S.sd())
    for (cx, top, hh, w) in ((540, 860, 120, 50), (470, 900, 85, 36), (610, 900, 85, 36)):
        cr = np.clip(p.rect(cx - 4, top, cx + 4, top + hh) + p.rect(cx - w / 2, top + hh * 0.22, cx + w / 2, top + hh * 0.22 + 7), 0, 1)
        p.form(cr, ('umber', 'sepia', 'brown'), 90, LIGHT, density=1.6, seed=S.sd())
    ground(S, 1060, cols=('olive', 'moss', 'sage', 'sepia'), flowers=20)
    st = p.blob(540, 1340, 340, 70, 0.12, seed=4); erase(S, st)
    p.form(st, ('stone', 'pebble', 'warmgrey', 'slate'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(st, 'umber', density=0.8, alpha=0.8)
    rr = np.random.default_rng(9)
    t = np.linspace(0, 2 * np.pi, 120)
    for q in range(9):
        ph = q * 0.9; amp = 12 + 4 * (q % 3)
        pts = [(540 + (185 + 10 * np.sin(2 * s + ph)) * np.cos(s), 1245 + (58 + 6 * np.cos(2 * s + ph)) * np.sin(s) + amp * np.sin(4 * s + ph)) for s in t]
        p.line(pts, ('sepia', 'umber', 'brown')[q % 3], 6.5 - 0.4 * q, 0.8, alpha=0.9)
    for q in range(160):
        a = rr.uniform(0, 2 * np.pi); rx_, ry_ = 185 + rr.uniform(-18, 18), 58 + rr.uniform(-14, 14)
        x, y = 540 + rx_ * np.cos(a), 1245 + ry_ * np.sin(a)
        b = rr.uniform(0, 2 * np.pi); L_ = rr.uniform(16, 34)
        p.line([(x, y), (x + L_ * np.cos(b), y + L_ * np.sin(b) * 0.8)], 'sepia', 2.6, 0.75, alpha=0.9)
    p.lift(blur(p.ellipse(540, 1200, 260, 60), 25), 'sun', 0.25, tooth=0)
    S.save('crown_dawn')


def door_lamp():
    """night: an old wooden door in a stone wall, a lamp lit beside it, warm light on the step -- someone is knocking, waiting"""
    S = Shot(8209); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['indigo', 'slate', 'violet', 'umber'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    wall = (p.YY < 1380).astype(np.float32)
    p.hatch(wall, p.flow(0, 4), ['stone', 'warmgrey', 'slate'], (40, 100), (1.8, 2.4), 1.0, 0.6, alpha=0.6, seed=S.sd())
    for y in range(500, 1380, 70):
        off = 0 if (y // 70) % 2 else 50
        p.line([(0, y), (1080, y)], 'sepia', 1.6, 0.6, alpha=0.35)
        for x in range(off, 1080, 110): p.line([(x, y), (x, y + 70)], 'sepia', 1.4, 0.6, alpha=0.3)
    p.glow(780, 860, 520, colours=('lantern', 'glow', 'apricot'), strength=1.5, density=1.2)
    fr = _arch(p, 300, 700, 820, 1380); erase(S, fr)
    p.form(fr, ('stone', 'pebble', 'sand'), 0, LIGHT, density=1.4, seed=S.sd())
    d = _arch(p, 330, 670, 840, 1380); erase(S, d)
    p.form(d, ('sienna', 'brown', 'umber', 'tan'), 90, LIGHT, length=(80, 160), density=1.6, warm='lantern', seed=S.sd())
    for x in range(390, 670, 60): p.line([(x, 700), (x, 1380)], 'sepia', 2.0, 0.7, alpha=0.65)
    for y in (980, 1240): p.line([(340, y), (660, y)], 'sepia', 6, 0.75, alpha=0.8)
    p.form(p.ellipse(620, 1110, 16, 16), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    p.edge(d, 'sepia', density=0.9, alpha=0.85)
    # wall lamp on a bracket
    p.line([(720, 860), (800, 860)], 'sepia', 6, 0.75, alpha=0.85)
    n4.lamp(S, 810, 880, 1.2)
    stp = p.rect(260, 1380, 740, 1460); erase(S, stp); p.form(stp, STONEC, 0, LIGHT, density=1.4, seed=S.sd()); p.edge(stp, 'umber', density=0.7, alpha=0.7)
    gr = (p.YY >= 1460).astype(np.float32)
    p.form(gr, ('slate', 'stone', 'umber', 'olive'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    p.lift(blur(p.ellipse(560, 1430, 360, 80), 30), 'butter', 0.45, tooth=0)
    S.save('door_lamp')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
