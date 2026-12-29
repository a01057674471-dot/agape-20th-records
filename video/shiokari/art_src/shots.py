"""「塩狩峠」 paintings -- the railwayman is only ever a far silhouette seen from behind; no accident shown,
no lettering or numbers. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
x3 = _load('x3_shots', '../../xmas3/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k5 = x3.k5; k4, k1 = k5.k4, k5.k1
n2, n4 = k1.n2, k1.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD = n2.HAIRD, n2.CROWD, n2.WOOD
SNOW = x3.SNOW
snowfield, flakes, snowcap, xtree = x3.snowfield, x3.flakes, x3.snowcap, x3.xtree
COAT = ('slate', 'indigo', 'umber', 'sepia')
CAR = ('sienna', 'brown', 'umber', 'brick')


def rbox(p, cx, cy, w, h, ang):
    """a rectangle centred at (cx, cy), w x h, rotated by ang degrees (positive = clockwise on screen)"""
    a = np.radians(ang); c, s = np.cos(a), np.sin(a)
    pts = [(cx + dx * c - dy * s, cy + dx * s + dy * c) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    return p.poly(pts)


def at(cx, cy, dx, dy, ang):
    a = np.radians(ang); c, s = np.cos(a), np.sin(a)
    return cx + dx * c - dy * s, cy + dx * s + dy * c


def car(S, cx, cy, w, h, ang, lit=0.6):
    """a little wooden passenger carriage on the slope: body, roof, lit windows, wheels"""
    p = S.p
    bd = rbox(p, cx, cy, w, h, ang); erase(S, bd); p.form(bd, CAR, 90 + ang, LIGHT, density=1.5, seed=S.sd()); p.edge(bd, 'sepia', density=0.9, alpha=0.85)
    rx, ry = at(cx, cy, 0, -h / 2 - h * 0.08, ang)
    rf = rbox(p, rx, ry, w * 1.04, h * 0.18, ang); erase(S, rf); p.form(rf, ('slate', 'stone', 'indigo'), ang, LIGHT, density=1.5, seed=S.sd())
    snowcap(S, [at(cx, cy, -w * 0.5, -h * 0.68, ang), at(cx, cy, w * 0.5, -h * 0.68, ang)], th=max(6, h * 0.06))
    n = max(3, int(w / (h * 0.55)))
    for k in range(n):
        wx, wy = at(cx, cy, -w / 2 + w * (k + 0.5) / n, -h * 0.08, ang)
        wm = rbox(p, wx, wy, w / n * 0.55, h * 0.36, ang); erase(S, wm)
        p.form(wm, ('butter', 'sun', 'glow', 'apricot') if lit > 0 else ('slate', 'powder', 'stone'), 0, LIGHT, density=1.4, seed=S.sd())
    for dx in (-w * 0.32, w * 0.32):
        wx, wy = at(cx, cy, dx, h / 2 + h * 0.08, ang)
        wh = p.ellipse(wx, wy, h * 0.14, h * 0.14); erase(S, wh); p.form(wh, ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    if lit > 0:
        p.glow(cx, cy, w * 0.6, colours=('glow', 'sun', 'butter'), strength=0.5 * lit, density=0.9)


def loco(S, cx, cy, s, ang):
    """a small steam engine: boiler, cab, chimney, smoke"""
    p = S.p
    bo = rbox(p, *at(cx, cy, -20 * s, 0, ang), 180 * s, 70 * s, ang); erase(S, bo); p.form(bo, ('sepia', 'slate', 'indigo', 'umber'), ang, LIGHT, density=1.6, seed=S.sd())
    cb = rbox(p, *at(cx, cy, 90 * s, -25 * s, ang), 70 * s, 120 * s, ang); erase(S, cb); p.form(cb, ('sepia', 'umber', 'slate', 'indigo'), 90 + ang, LIGHT, density=1.6, seed=S.sd())
    ch = rbox(p, *at(cx, cy, -80 * s, -55 * s, ang), 24 * s, 50 * s, ang); erase(S, ch); p.form(ch, ('sepia', 'umber', 'slate'), 90, LIGHT, density=1.6, seed=S.sd())
    lx, ly = at(cx, cy, -112 * s, -5 * s, ang); p.glow(lx, ly, 40 * s, colours=('white', 'glow', 'sun'), strength=1.2, density=1.0)
    for k in range(3):
        wx, wy = at(cx, cy, -70 * s + k * 60 * s, 45 * s, ang)
        wh = p.ellipse(wx, wy, 22 * s, 22 * s); erase(S, wh); p.form(wh, ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    sx, sy = at(cx, cy, -80 * s, -85 * s, ang)
    for k in range(7):
        pf = p.blob(sx + 60 * s * k, sy - 40 * s * k - 10 * k * k * s, 40 * s + 14 * k * s, 30 * s + 10 * k * s, 0.15, seed=k)
        p.form(pf, ('white', 'pebble', 'powder', 'stone'), 0, LIGHT, density=1.0 - 0.08 * k, seed=S.sd())


def slope_scene(S, ang, y0):
    """grey-lavender winter sky, snowy hills, a straight track climbing at ang degrees through y0 at x=0"""
    p = S.p
    dusk(S, 1200, cols=('lavender', 'periwinkle', 'stone'), low=('powder', 'pebble', 'butter'))
    ridge(S, np.linspace(0, 1080, 6), [820, 760, 800, 740, 780, 820], ('powder', 'lavender', 'stone', 'periwinkle'), mist=0.6)
    snowfield(S, 900)
    t = np.tan(np.radians(ang))
    bank = p.poly([(0, y0 + 30), (1080, y0 + 30 + 1080 * t), (1080, 1920), (0, 1920)]); erase(S, bank)
    p.form(bank, SNOW, p.flow(ang, 3), LIGHT, length=(80, 180), density=1.1, seed=S.sd())
    rl = p.poly([(0, y0 - 6), (1080, y0 - 6 + 1080 * t), (1080, y0 + 14 + 1080 * t), (0, y0 + 14)]); erase(S, rl)
    p.form(rl, ('sepia', 'umber', 'slate'), ang, LIGHT, density=1.6, seed=S.sd())
    for x in range(-40, 1100, 120):
        xtree(S, x, y0 + x * t - 40 - (x % 240) * 0.3, 260 + (x % 360) * 0.4, lights=False, star=False, seed=x % 7)
    return t


def steam_snow():
    """a little steam train climbing a snowy mountain pass at dusk, smoke trailing, carriages lit"""
    S = Shot(8901); p = S.p
    t = slope_scene(S, -16, 1300)
    ang = -16; y = lambda x: 1300 + x * t
    loco(S, 880, y(880) - 95, 1.35, ang)
    for k, x in enumerate((610, 350, 90)):
        car(S, x, y(x) - 80, 250, 130, ang, lit=0.8)
    for k in range(3):
        xtree(S, 60 + k * 420, 1920 - 40 * k, 520 + 60 * k, lights=False, star=False, seed=k + 3)
    flakes(S, n=260, seed=4)
    S.save('steam_snow')


def car_runaway():
    """the same slope: far up the pass the engine goes on, while one lone carriage slides back down toward us"""
    S = Shot(8902); p = S.p
    t = slope_scene(S, -16, 1300)
    ang = -16; y = lambda x: 1300 + x * t
    loco(S, 980, y(980) - 60, 0.85, ang)
    car(S, 810, y(810) - 50, 160, 84, ang, lit=0.6)
    car(S, 300, y(300) - 80, 250, 130, ang, lit=0.7)
    for k in range(6):
        x0 = 450 + k * 26; p.line([(x0, y(x0) - 150 + k * 22), (x0 + 130, y(x0 + 130) - 150 + k * 22)], 'white', 6, 0.7, alpha=0.6)
    flakes(S, n=260, seed=5)
    S.save('car_runaway')


def rear_deck():
    """on the rear platform of a carriage, a railwayman in a dark coat seen from behind, at the railing, looking down the snowy track"""
    S = Shot(8903); p = S.p
    dusk(S, 1100, cols=('lavender', 'periwinkle', 'stone'), low=('powder', 'pebble', 'butter'))
    ridge(S, np.linspace(0, 1080, 6), [900, 860, 880, 850, 870, 900], ('powder', 'lavender', 'stone', 'periwinkle'), mist=0.6)
    snowfield(S, 950)
    for x in (80, 260, 820, 990):
        xtree(S, x, 1180, 340, lights=False, star=False, seed=x % 5)
    for (a_, b_) in ((470, 100), (610, 980)):
        p.line([(a_, 960), (b_, 1500)], 'sepia', 12, 0.7, alpha=0.9)
    for k in range(10):
        yy = 970 + k * k * 6.5; hw = 80 + (yy - 960) * 0.75
        p.line([(540 - hw, yy), (540 + hw, yy)], 'umber', 4 + k * 0.8, 0.7, alpha=0.7)
    dk = p.rect(0, 1500, 1080, 1920); erase(S, dk); p.form(dk, WOOD, 0, LIGHT, length=(60, 160), density=1.5, seed=S.sd())
    snowcap(S, [(0, 1505), (1080, 1505)], th=16)
    figure(S, 540, 1860, 640, coat=COAT, hair=HAIRD, back=True, up=0.1, legs=('sepia', 'slate', 'umber'))
    cap = p.ellipse(540, 1240, 74, 30); erase(S, cap); p.form(cap, ('indigo', 'slate', 'sepia'), 0, LIGHT, density=1.6, seed=S.sd())
    for x in (60, 1020): p.line([(x, 1560), (x, 1920)], 'sepia', 16, 0.7, alpha=0.95)
    p.line([(60, 1570), (1020, 1570)], 'sepia', 14, 0.7, alpha=0.95)
    flakes(S, n=240, seed=6)
    S.save('rear_deck')


def car_stopped():
    """a quiet snowy evening: a single carriage standing still on the track, its windows glowing, passengers gathered beside it with lanterns"""
    S = Shot(8904); p = S.p
    x3.night(S, 1100, seed=7, n=90)
    ridge(S, np.linspace(0, 1080, 6), [1000, 960, 980, 950, 970, 1000], ('slate', 'indigo', 'periwinkle', 'lavender'), mist=0.5)
    snowfield(S, 1050)
    p.line([(0, 1200), (1080, 1140)], 'sepia', 12, 0.7, alpha=0.9)
    car(S, 540, 1050, 520, 230, -3, lit=1.0)
    for (x, y, hh, c) in ((180, 1560, 230, 0), (280, 1600, 250, 3), (760, 1580, 240, 4), (880, 1560, 220, 1), (650, 1640, 260, 5)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True)
    for (x, y) in ((330, 1470), (720, 1480)):
        n4.lamp(S, x, y, 0.7)
    for x in (60, 1000):
        xtree(S, x, 1300, 420, lights=False, star=False, seed=x % 5)
    flakes(S, n=200, seed=8)
    S.save('car_stopped')


def letter_lamp():
    """a plain wooden desk at night: an oil lamp, a folded letter and a small dark book with a ribbon -- no writing visible"""
    S = Shot(8905); p = S.p
    wall = (p.YY >= 0).astype(np.float32); p.form(wall, ('umber', 'sepia', 'brown', 'sienna'), 90, LIGHT, density=1.3, seed=S.sd())
    p.glow(380, 900, 650, colours=('glow', 'sun', 'butter', 'apricot'), strength=1.6, density=1.1)
    dk = p.poly([(0, 1150), (1080, 1150), (1080, 1920), (0, 1920)]); erase(S, dk)
    p.form(dk, WOOD, 0, LIGHT, length=(80, 200), density=1.4, seed=S.sd())
    p.glow(380, 1150, 420, colours=('glow', 'sun', 'butter'), strength=0.9, density=1.0)
    lb = p.ellipse(330, 1170, 90, 30); erase(S, lb); p.form(lb, ('gold', 'ochre', 'amber'), 0, LIGHT, density=1.5, seed=S.sd())
    gl = p.ellipse(330, 1020, 70, 120); erase(S, gl); p.form(gl, ('white', 'glow', 'sun', 'butter'), 0, LIGHT, density=1.1, seed=S.sd())
    fl = p.ellipse(330, 1040, 16, 36); erase(S, fl); p.form(fl, ('sun', 'apricot', 'butter'), 0, LIGHT, density=1.2, seed=S.sd())
    pa = p.poly([(500, 1230), (900, 1200), (930, 1420), (530, 1450)]); erase(S, pa)
    p.form(pa, ('ivory', 'cream', 'white', 'butter'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(pa, 'umber', density=0.8, alpha=0.7)
    p.line([(515, 1340), (915, 1310)], 'tan', 4, 0.7, alpha=0.7)
    bk = p.poly([(160, 1380), (440, 1350), (470, 1560), (190, 1590)]); erase(S, bk)
    p.form(bk, ('sepia', 'umber', 'slate', 'indigo'), 0, LIGHT, density=1.6, seed=S.sd()); p.edge(bk, 'sepia', density=0.9, alpha=0.9)
    p.line([(330, 1365), (345, 1640)], 'brick', 7, 0.7, alpha=0.95)
    S.save('letter_lamp')


def novel_window():
    """a desk by a window in winter: snow falling outside, a closed book with a plain cover and a cup of tea"""
    S = Shot(8906); p = S.p
    wall = (p.YY >= 0).astype(np.float32); p.form(wall, ('cream', 'ivory', 'sand', 'peach'), 90, LIGHT, density=1.3, seed=S.sd())
    win = p.rect(170, 220, 910, 1080); erase(S, win)
    p.form(win, ('powder', 'lavender', 'stone', 'white'), 0, LIGHT, density=1.2, seed=S.sd())
    for x in (260, 420, 700, 850): xtree(S, x, 1080, 300 + (x % 200), lights=False, star=False, seed=x % 5)
    rr = np.random.default_rng(3)
    for _ in range(120):
        x, y = rr.uniform(180, 900), rr.uniform(230, 1070); r = rr.uniform(3, 7)
        p.lift(p.ellipse(x, y, r, r), 'white', 0.85, tooth=0)
    for (x0, y0, x1, y1) in ((150, 200, 930, 230), (150, 1070, 930, 1110), (150, 200, 180, 1110), (900, 200, 930, 1110), (525, 200, 555, 1080)):
        fr = p.rect(x0, y0, x1, y1); erase(S, fr); p.form(fr, ('ivory', 'white', 'pebble'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(fr, 'umber', density=0.7, alpha=0.7)
    dk = (p.YY >= 1110).astype(np.float32); p.form(dk, WOOD, 0, LIGHT, length=(80, 200), density=1.4, seed=S.sd())
    bk = p.poly([(300, 1160), (720, 1150), (760, 1240), (280, 1255)]); erase(S, bk)
    p.form(bk, ('brick', 'terracotta', 'sienna', 'coral'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bk, 'sepia', density=0.9, alpha=0.9)
    pg = p.poly([(280, 1255), (760, 1240), (760, 1265), (280, 1282)]); erase(S, pg); p.form(pg, ('ivory', 'cream', 'white'), 0, LIGHT, density=1.3, seed=S.sd())
    cp = p.rect(820, 1150, 900, 1230); erase(S, cp); p.form(cp, ('white', 'ivory', 'powder'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(cp, 'umber', density=0.8, alpha=0.8)
    p.glow(540, 1200, 360, colours=('glow', 'butter'), strength=0.6, density=0.9)
    S.save('novel_window')


def sprout_snow():
    """close to the ground in early spring: snow melting back, dark soil, a single green wheat sprout rising, warm light on it"""
    S = Shot(8907); p = S.p
    dusk(S, 900, cols=('powder', 'lavender', 'periwinkle'), low=('butter', 'apricot', 'peach'))
    ridge(S, np.linspace(0, 1080, 6), [880, 850, 870, 840, 860, 880], ('powder', 'lavender', 'stone', 'periwinkle'), mist=0.6)
    so = (p.YY >= 900).astype(np.float32); p.form(so, ('umber', 'sepia', 'brown', 'sienna'), p.flow(-88, 4), LIGHT, density=1.3, seed=S.sd())
    for (x, y, rx, ry) in ((150, 1100, 260, 80), (900, 1060, 280, 70), (180, 1700, 300, 140), (920, 1650, 260, 120), (540, 1000, 200, 40)):
        sn = p.blob(x, y, rx, ry, 0.2, seed=int(x)); erase(S, sn); p.form(sn, SNOW, 0, LIGHT, density=1.1, seed=S.sd())
    p.glow(540, 1150, 380, colours=('glow', 'sun', 'butter'), strength=1.2, density=1.0)
    gr = p.ellipse(540, 1230, 26, 18); erase(S, gr); p.form(gr, ('ochre', 'gold', 'tan'), 0, LIGHT, density=1.5, seed=S.sd())
    p.line([(540, 1225), (535, 1080), (545, 960)], 'grass', 12, 0.7, alpha=0.95)
    p.line([(538, 1110), (470, 1010)], 'yellowgreen', 10, 0.7, alpha=0.95)
    p.line([(542, 1060), (610, 980)], 'grass', 10, 0.7, alpha=0.95)
    for k in range(6):
        p.line([(540 + 30 * np.cos(k), 1230 + 10 * np.sin(k)), (540 + 80 * np.cos(k * 1.1), 1270 + 20 * np.sin(k))], 'tan', 3, 0.7, alpha=0.7)
    S.save('sprout_snow')


def wheat_field():
    """a golden wheat field on a summer afternoon, rolling hills, a few soft clouds"""
    S = Shot(8908); p = S.p
    sky(S, 950, (760, 400, 300))
    ridge(S, np.linspace(0, 1080, 6), [930, 900, 920, 890, 910, 930], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    fl = (p.YY >= 950).astype(np.float32); p.form(fl, ('gold', 'ochre', 'butter', 'amber'), p.flow(-80, 6), LIGHT, length=(30, 80), density=1.4, seed=S.sd())
    rr = np.random.default_rng(5)
    for _ in range(420):
        y = rr.uniform(960, 1920); x = rr.uniform(0, 1080); s = 0.3 + (y - 950) / 970 * 1.4
        p.line([(x, y), (x + 4 * s, y - 60 * s)], 'ochre', 2.5 * s, 0.7, alpha=0.7)
        hd = p.blob(x + 5 * s, y - 70 * s, 6 * s, 16 * s, 0.1, seed=int(x * 7) % 999); p.form(hd, ('gold', 'amber', 'ochre'), 90, LIGHT, density=1.4, seed=S.sd())
    p.glow(820, 420, 360, colours=('white', 'glow', 'sun'), strength=1.4, density=1.0)
    p.tree(140, 1000, 320, 130, colours=('sage', 'moss', 'olive', 'forest'), seed=4)
    S.save('wheat_field')


def pass_sunset():
    """a snowy mountain pass at sunset: the track curving through snowy firs, a small plain stone marker beside it, warm light"""
    S = Shot(8909); p = S.p
    dusk(S, 1050, cols=('lavender', 'periwinkle', 'mauve'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 980, 560, colours=('glow', 'sun', 'apricot', 'butter'), strength=1.6, density=1.1)
    ridge(S, np.linspace(0, 1080, 6), [1030, 990, 1010, 980, 1000, 1030], ('lavender', 'mauve', 'periwinkle', 'stone'), mist=0.6)
    snowfield(S, 1050, warm=True)
    for (a_, b_) in ((520, 300), (560, 800)):
        p.line([(a_, 1060), (a_ + (b_ - a_) * 0.3, 1400), (b_, 1920)], 'sepia', 10, 0.7, alpha=0.85)
    for k in range(12):
        yy = 1070 + k * k * 6; hw = 22 + (yy - 1060) * 0.42; xc = 540 + (yy - 1060) * 0.02
        p.line([(xc - hw, yy), (xc + hw, yy)], 'umber', 3 + k * 0.6, 0.7, alpha=0.6)
    for (x, b, h) in ((90, 1350, 520), (240, 1180, 330), (850, 1200, 360), (1000, 1380, 560), (700, 1120, 240)):
        xtree(S, x, b, h, lights=False, star=False, seed=x % 7)
    mk = p.poly([(800, 1560), (880, 1560), (890, 1360), (860, 1330), (820, 1330), (790, 1360)]); erase(S, mk)
    p.form(mk, ('stone', 'warmgrey', 'pebble', 'slate'), 90, LIGHT, density=1.5, seed=S.sd()); p.edge(mk, 'sepia', density=0.8, alpha=0.8)
    snowcap(S, [(792, 1352), (840, 1328), (888, 1352)], th=12)
    flakes(S, n=120, seed=9)
    S.save('pass_sunset')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
