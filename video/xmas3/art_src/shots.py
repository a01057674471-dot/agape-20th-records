"""クリスマス「12月25日は、イエスの誕生日じゃない？」 paintings -- snowy, warm, Christmas-lit; generic storybook people,
no lettering or numbers in any picture. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
k5 = _load('k5_shots', '../../kyokai5/art_src/shots.py')
x1 = _load('x1_shots', '../../xmas1/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k4, k1 = k5.k4, k5.k1
n2, n4 = k1.n2, k1.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD = n2.HAIRD, n2.CROWD, n2.WOOD
_jhouse, _shoji, _basilica = k5._jhouse, k5._shoji, k4._basilica
SNOW = ('white', 'ivory', 'powder', 'sky_pale')
COAT_R = ('vermilion', 'red', 'brick', 'coral')
COAT_G = ('forest', 'pine', 'moss', 'olive')


def night(S, horizon, seed=1, n=140):
    x1.night_sky(S, (p_ := S.p).YY < horizon)
    x1.stars(S, p_.YY < horizon - 40, n=n, seed=seed)


def snowfield(S, y, warm=False):
    p = S.p
    m = (p.YY >= y).astype(np.float32)
    p.form(m, SNOW if not warm else ('white', 'ivory', 'butter', 'powder'), p.flow(-88, 3), LIGHT, length=(80, 180), density=1.1, seed=S.sd())


def flakes(S, n=220, seed=3, y1=1920):
    p = S.p; rr = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rr.uniform(0, 1080), rr.uniform(0, y1); r = rr.uniform(3, 8)
        p.lift(p.ellipse(x, y, r, r), 'white', rr.uniform(0.5, 0.9), tooth=0)


def snowcap(S, pts, th=22):
    """a soft line of snow along a roof edge"""
    p = S.p
    sn = p.tube(pts, th, th); erase(S, sn); p.form(sn, SNOW, 0, LIGHT, density=1.1, seed=S.sd())


def xtree(S, x, base, h, lights=True, star=True, seed=2):
    """a decorated Christmas tree"""
    p = S.p
    w = h * 0.42
    for k in range(3):
        top = base - h + k * h * 0.27; bot = base - h * 0.42 + k * h * 0.2; ww = w * (0.55 + 0.25 * k)
        tr = p.poly([(x, top), (x + ww, bot), (x - ww, bot)]); erase(S, tr)
        p.form(tr, ('forest', 'pine', 'moss', 'grass'), 70, LIGHT, density=1.6, seed=S.sd()); p.edge(tr, 'pine', density=0.7, alpha=0.6)
    tk = p.rect(x - w * 0.1, base - h * 0.05, x + w * 0.1, base + h * 0.06); erase(S, tk); p.form(tk, WOOD, 90, LIGHT, density=1.6, seed=S.sd())
    rr = np.random.default_rng(seed)
    if lights:
        for _ in range(int(h / 9)):
            fy = rr.uniform(0.12, 0.92); yy = base - h + fy * h * 0.95
            half = w * (0.2 + 0.75 * fy) * 0.85; xx = x + rr.uniform(-half, half)
            c = rr.choice(['lantern', 'red', 'sun', 'white', 'gold'])
            p.lift(p.ellipse(xx, yy, h * 0.012 + 3, h * 0.012 + 3), c, 0.95, tooth=0)
        p.glow(x, base - h * 0.5, h * 0.55, colours=('lantern', 'glow', 'apricot'), strength=0.6, density=0.9)
    if star: x1.star(S, x, base - h - h * 0.02, h * 0.03)


def bible_candle():
    """a winter evening: an open Bible beside a lit candle and a sprig of holly, snow falling past the window"""
    S = Shot(8601); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sienna', 'sepia', 'indigo'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    win = p.rect(260, 180, 820, 760); erase(S, win)
    p.form(win, ('indigo', 'ultramarine', 'slate', 'periwinkle'), 0, LIGHT, density=1.4, seed=S.sd())
    rr = np.random.default_rng(4)
    for _ in range(60):
        x, y = rr.uniform(270, 810), rr.uniform(190, 750); p.lift(p.ellipse(x, y, 5, 5), 'white', 0.8, tooth=0)
    p.edge(win, 'umber', density=1.0, alpha=0.9); p.line([(540, 180), (540, 760)], 'umber', 7, 0.7, alpha=0.9); p.line([(260, 470), (820, 470)], 'umber', 7, 0.7, alpha=0.9)
    desk = p.rect(0, 900, 1080, 1920); erase(S, desk); p.form(desk, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    bk = p.poly([(220, 1140), (540, 1110), (860, 1140), (830, 970), (540, 950), (250, 970)]); erase(S, bk)
    p.form(bk, ('cream', 'ivory', 'white'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(bk, 'umber', density=0.9, alpha=0.85)
    p.line([(540, 950), (540, 1110)], 'umber', 3, 0.7, alpha=0.8)
    for k in range(8):
        y = 985 + k * 15
        p.line([(270, y + 5), (515, y - 6)], 'warmgrey', 1.8, 0.6, alpha=0.4); p.line([(565, y - 6), (810, y + 5)], 'warmgrey', 1.8, 0.6, alpha=0.4)
    p.line([(560, 1110), (575, 1220)], 'red', 6, 0.7, alpha=0.9)
    cd = p.rect(880, 800, 930, 1010); erase(S, cd); p.form(cd, ('cream', 'ivory', 'sand'), 90, LIGHT, density=1.3, seed=S.sd())
    p.lift(p.blob(905, 770, 12, 28, 0.05, seed=5), 'butter', 1.0, tooth=0)
    p.glow(905, 760, 420, colours=('lantern', 'glow', 'apricot'), strength=1.5, density=1.1)
    for (x, y, a) in ((150, 1080, -0.5), (200, 1050, 0.3), (120, 1030, 1.1)):
        lf = p.blob(x, y, 48, 20, 0.15, seed=int(x), rot=a); erase(S, lf); p.form(lf, ('forest', 'pine', 'moss'), 30, LIGHT, density=1.6, seed=S.sd())
    for (x, y) in ((165, 1060), (185, 1075), (150, 1078)):
        p.lift(p.ellipse(x, y, 11, 11), 'red', 1.0, tooth=0)
    S.save('bible_candle')


def rome_snow():
    """a winter night in old Rome: a great basilica on a snowy square, warm light in its doors, a few people walking to it"""
    S = Shot(8602); p = S.p
    night(S, 1150, seed=2)
    _basilica(S, 540, 1150, 0.95)
    p.glow(540, 1080, 380, colours=('lantern', 'glow', 'apricot'), strength=1.0, density=1.0)
    snowcap(S, [(540 - 0.95 * 330, 1150 - 0.95 * 520), (540, 1150 - 0.95 * 660), (540 + 0.95 * 330, 1150 - 0.95 * 520)], 16)
    snowfield(S, 1150)
    for (x, y, hh, c) in ((380, 1500, 260, 0), (520, 1580, 290, 4), (690, 1520, 270, 2)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, walk=True)
    flakes(S, 180, seed=7)
    S.save('rome_snow')


def winter_sun():
    """a low winter sun on the horizon over a snowy plain, long blue shadows, bare trees"""
    S = Shot(8603); p = S.p
    dusk(S, 1080, cols=('periwinkle', 'lavender', 'peach'), low=('butter', 'apricot', 'sun'))
    p.glow(700, 1060, 380, colours=('glow', 'sun', 'butter'), strength=1.6, density=1.1)
    sun = p.ellipse(700, 1070, 80, 80) * (p.YY < 1080); erase(S, sun); p.form(sun, ('sun', 'butter', 'lemon'), 0, LIGHT, density=1.2, seed=S.sd())
    snowfield(S, 1080, warm=True)
    for (x, y, h_) in ((200, 1300, 380), (330, 1240, 260), (930, 1320, 420)):
        p.line([(x, y), (x, y - h_)], 'sepia', 9, 0.7, alpha=0.9)
        rr = np.random.default_rng(int(x))
        for k in range(7):
            yy = y - h_ * (0.35 + 0.09 * k); s_ = rr.choice([-1, 1]); ln = h_ * (0.3 - 0.03 * k)
            p.line([(x, yy), (x + s_ * ln, yy - ln * 0.6)], 'sepia', 4, 0.7, alpha=0.85)
        p.lift(blur(p.poly([(x - 10, y), (x + 10, y), (x - 300, y + 90), (x - 330, y + 70)]), 10), 'periwinkle', 0.4, tooth=0)
    S.save('winter_sun')


def yamaguchi_snow():
    """a winter night in 16th-century Japan: thatched houses under snow, one house glowing with candlelight, people gathering at its door"""
    S = Shot(8604); p = S.p
    night(S, 1080, seed=5)
    ridge(S, np.linspace(0, 1080, 6), [1060, 1020, 1040, 1010, 1030, 1060], ('slate', 'indigo', 'periwinkle', 'lavender'), mist=0.4)
    snowfield(S, 1080)
    _jhouse(S, -60, 260, 1240, 150, 170, thatch=True)
    _jhouse(S, 840, 1140, 1240, 150, 170, thatch=True)
    _jhouse(S, 300, 780, 1330, 220, 240, thatch=True, lit=1.2)
    for pts in ([(-80, 1090), (100, 1065), (280, 1090)], [(820, 1090), (990, 1065), (1160, 1090)], [(240, 1120), (540, 1090), (840, 1120)]):
        snowcap(S, pts, 20)
    p.glow(540, 1230, 360, colours=('lantern', 'glow', 'apricot'), strength=1.2, density=1.0)
    for (x, y, hh, c) in ((300, 1560, 280, 1), (450, 1610, 300, 3), (640, 1600, 290, 5), (800, 1550, 270, 0)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True)
    flakes(S, 200, seed=11)
    S.save('yamaguchi_snow')


def showa_street():
    """a snowy town street in the early Showa era: two-storey wooden shops with tiled roofs, paper lanterns lit, people in coats and hats"""
    S = Shot(8605); p = S.p
    night(S, 900, seed=8, n=80)
    for (x0, x1, base, wh) in ((-40, 330, 1300, 420), (750, 1120, 1300, 420)):
        _jhouse(S, x0, x1, base, wh, 150, lit=0.9)
        snowcap(S, [(x0 - 30, base - wh - 60), ((x0 + x1) / 2, base - wh - 150), (x1 + 30, base - wh - 60)], 18)
    _jhouse(S, 360, 720, 1150, 300, 130, lit=0.8)
    snowcap(S, [(330, 790), (540, 715), (750, 790)], 16)
    for (x, y) in ((340, 1000), (740, 1000), (330, 620), (750, 620)):
        p.line([(x, y - 60), (x, y - 30)], 'sepia', 3, 0.7, alpha=0.9)
        lt = p.ellipse(x, y, 30, 42); erase(S, lt); p.form(lt, ('vermilion', 'red', 'coral'), 90, LIGHT, density=1.4, seed=S.sd())
        p.glow(x, y, 120, colours=('lantern', 'glow', 'apricot'), strength=1.0, density=0.9)
    snowfield(S, 1300)
    rd = p.poly([(360, 1300), (720, 1300), (1000, 1920), (80, 1920)]); p.lift(rd, 'pebble', 0.25, tooth=0)
    for (x, y, hh, c) in ((420, 1480, 260, ('umber', 'sepia', 'brown', 'tan')), (640, 1560, 300, ('slate', 'indigo', 'stone', 'umber')), (520, 1720, 360, COAT_R)):
        figure(S, x, y, hh, coat=c, hair=('sepia', 'umber', 'slate'), back=True, walk=True)
    flakes(S, 200, seed=13)
    S.save('showa_street')


def tree_room():
    """a cosy room on Christmas Eve: a tall decorated tree with a star, presents beneath it, a window with falling snow, warm lamplight"""
    S = Shot(8606); p = S.p
    wall = (p.YY < 1350).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['brick', 'sienna', 'terracotta', 'umber'], (60, 140), (1.8, 2.5), 1.7, 0.74, seed=S.sd())
    win = p.rect(640, 300, 960, 760); erase(S, win)
    p.form(win, ('indigo', 'ultramarine', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
    rr = np.random.default_rng(6)
    for _ in range(40):
        x, y = rr.uniform(650, 950), rr.uniform(310, 750); p.lift(p.ellipse(x, y, 5, 5), 'white', 0.8, tooth=0)
    p.edge(win, 'ivory', density=1.0, alpha=0.9); p.line([(800, 300), (800, 760)], 'ivory', 8, 0.7, alpha=0.9); p.line([(640, 530), (960, 530)], 'ivory', 8, 0.7, alpha=0.9)
    p.form((p.YY >= 1350).astype(np.float32), WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    p.glow(380, 900, 520, colours=('lantern', 'glow', 'apricot'), strength=1.2, density=1.0)
    xtree(S, 360, 1400, 1050, seed=4)
    for (x0, y0, w, h, c, rb) in ((140, 1380, 150, 110, ('red', 'vermilion', 'coral'), 'gold'), (330, 1400, 130, 90, ('cornflower', 'sky', 'powder'), 'red'),
                                  (500, 1370, 160, 130, ('forest', 'pine', 'moss'), 'gold'), (650, 1410, 110, 80, ('gold', 'ochre', 'butter'), 'red')):
        bx = p.rect(x0, y0, x0 + w, y0 + h); erase(S, bx); p.form(bx, c, 0, LIGHT, density=1.4, seed=S.sd()); p.edge(bx, 'sepia', density=0.7, alpha=0.6)
        p.line([(x0 + w / 2, y0), (x0 + w / 2, y0 + h)], rb, 7, 0.7, alpha=0.95); p.line([(x0, y0 + h / 2), (x0 + w, y0 + h / 2)], rb, 7, 0.7, alpha=0.95)
    for k in range(9):
        x = 600 + k * 50; y = 230 + 25 * np.sin(k * 0.9)
        p.lift(p.ellipse(x, y, 7, 7), ['red', 'lantern', 'sun', 'white'][k % 4], 0.95, tooth=0)
    S.save('tree_room')


def manger_close():
    """inside the stable on the holy night: the baby in a wooden manger of straw, a mother and father kneeling (from behind), an ox and a donkey, lamplight"""
    S = Shot(8607); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sepia', 'sienna', 'indigo'], (60, 140), (1.8, 2.5), 1.9, 0.82, seed=S.sd())
    for x in (130, 950):
        pl = p.rect(x - 24, 0, x + 24, 1400); erase(S, pl); p.form(pl, WOOD, 90, LIGHT, density=1.5, seed=S.sd())
    bm = p.rect(0, 300, 1080, 350); erase(S, bm); p.form(bm, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    op = p.rect(620, 380, 900, 640); erase(S, op); p.form(op, ('indigo', 'ultramarine', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
    x1.star(S, 760, 450, 22)
    fl = (p.YY >= 1350).astype(np.float32); p.form(fl, ('ochre', 'tan', 'sand', 'butter'), p.flow(-80, 4), LIGHT, density=1.4, seed=S.sd())
    for (x, y, rx, ry, c) in ((240, 1180, 160, 110, ('umber', 'sienna', 'brown')), (860, 1200, 120, 95, ('warmgrey', 'stone', 'pebble'))):
        bd = p.blob(x, y, rx, ry, 0.1, seed=int(x)); erase(S, bd); p.form(bd, c, 0, LIGHT, density=1.5, seed=S.sd())
        hd = p.blob(x + (rx * 0.9 if x < 540 else -rx * 0.9), y - ry * 0.6, rx * 0.38, ry * 0.42, 0.1, seed=int(x) + 1); erase(S, hd); p.form(hd, c, 0, LIGHT, density=1.5, seed=S.sd())
    mg = p.poly([(400, 1230), (680, 1230), (650, 1330), (430, 1330)]); erase(S, mg); p.form(mg, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(mg, 'sepia', density=0.9, alpha=0.9)
    for x in (440, 640): p.line([(x, 1330), (x - 20, 1420)], 'sepia', 8, 0.7, alpha=0.9); p.line([(x, 1330), (x + 20, 1420)], 'sepia', 8, 0.7, alpha=0.9)
    st = p.blob(540, 1225, 150, 28, 0.25, seed=3); erase(S, st); p.form(st, ('butter', 'ochre', 'sand'), 60, LIGHT, density=1.5, seed=S.sd())
    bb = p.blob(540, 1200, 80, 34, 0.08, seed=4); erase(S, bb); p.form(bb, ('ivory', 'cream', 'white'), 0, LIGHT, density=1.2, seed=S.sd())
    fc = p.ellipse(600, 1192, 26, 24); erase(S, fc); p.form(fc, ('skin', 'peach', 'cheek'), 0, LIGHT, density=1.3, seed=S.sd())
    p.glow(540, 1190, 300, colours=('glow', 'sun', 'butter'), strength=0.8, density=1.0)
    figure(S, 200, 1760, 470, coat=('cornflower', 'sky', 'powder', 'periwinkle'), hair=HAIRD, back=True, up=-0.4)
    figure(S, 890, 1750, 500, coat=('sienna', 'brown', 'tan', 'umber'), hair=HAIRD, back=True, up=-0.3)
    S.save('manger_close')


def shepherd_lamb():
    """a starry winter night on a snowy hillside: a shepherd holding up a lantern has found a lost lamb among the rocks and kneels to it"""
    S = Shot(8608); p = S.p
    night(S, 1050, seed=9)
    ridge(S, np.linspace(0, 1080, 6), [1030, 990, 1010, 980, 1000, 1030], ('slate', 'indigo', 'periwinkle', 'lavender'), mist=0.4)
    snowfield(S, 1050)
    for (x, y, rx, ry, sd) in ((180, 1500, 160, 90, 3), (900, 1420, 190, 100, 5), (760, 1640, 130, 70, 8)):
        rk = p.blob(x, y, rx, ry, 0.18, seed=sd); erase(S, rk); p.form(rk, ('slate', 'stone', 'warmgrey', 'umber'), 30, LIGHT, density=1.6, seed=S.sd())
        snowcap(S, [(x - rx * 0.7, y - ry * 0.7), (x, y - ry * 0.95), (x + rx * 0.7, y - ry * 0.7)], 14)
    figure(S, 450, 1640, 440, coat=('tan', 'sand', 'ochre', 'sienna'), hair=HAIRD, back=True, up=0.7)
    p.line([(330, 1640), (300, 1250)], 'sepia', 7, 0.7, alpha=0.9)
    p.line([(300, 1250), (280, 1215), (300, 1190), (325, 1210)], 'sepia', 7, 0.7, alpha=0.9)
    n4.lamp(S, 600, 1330, 1.0)
    p.glow(600, 1320, 260, colours=('lantern', 'glow', 'apricot'), strength=0.9, density=1.0)
    lb = p.blob(640, 1580, 75, 50, 0.2, seed=6); erase(S, lb); p.form(lb, ('white', 'ivory', 'cream', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd())
    hd = p.blob(700, 1545, 30, 26, 0.1, seed=7); erase(S, hd); p.form(hd, ('ivory', 'cream', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd())
    for x in (605, 660): p.line([(x, 1620), (x, 1660)], 'umber', 6, 0.7, alpha=0.9)
    flakes(S, 120, seed=17)
    S.save('shepherd_lamb')


def street_walker():
    """an illuminated winter street at night, one person walking alone; behind them a warm light coming down the street toward them"""
    S = Shot(8609); p = S.p
    night(S, 800, seed=10, n=80)
    for (x0, x1, top, c) in ((-20, 300, 420, 'brick'), (780, 1100, 380, 'slate'), (300, 420, 700, 'sienna'), (660, 780, 680, 'terracotta')):
        b = p.rect(x0, top, x1, 1350); erase(S, b); p.form(b, (c, 'umber', 'sepia', 'sienna'), 90, LIGHT, density=1.5, seed=S.sd())
        for x in range(int(x0) + 40, int(x1) - 40, 90):
            for y in range(int(top) + 60, 1250, 140): p.lift(p.rect(x, y, x + 45, y + 70), 'lantern', 0.7, tooth=0)
    for k in range(2):
        y0 = 360 + k * 220
        pts = [(x, y0 + 60 * np.sin(np.pi * x / 1080)) for x in np.linspace(0, 1080, 40)]
        p.line(pts, 'sepia', 2, 0.7, alpha=0.6)
        for (x, y) in pts[1:-1:2]: p.lift(p.ellipse(x, y + 8, 7, 7), ['lantern', 'red', 'sun', 'white'][int(x) % 4], 0.95, tooth=0)
    xtree(S, 540, 1180, 420, seed=8)
    snowfield(S, 1350)
    p.glow(540, 1280, 520, colours=('glow', 'sun', 'butter'), strength=1.6, density=1.1)
    p.lift(blur(p.poly([(470, 1280), (610, 1280), (900, 1920), (180, 1920)]), 40), 'sun', 0.35, tooth=0)
    figure(S, 540, 1820, 420, coat=COAT_G, hair=HAIRD, back=True, up=-0.4)
    flakes(S, 200, seed=19)
    S.save('street_walker')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
