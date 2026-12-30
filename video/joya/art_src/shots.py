"""大晦日・お正月 特別編 paintings -- generic storybook people seen from behind, no lettering or numbers. python3 shots.py NAME"""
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
_jhouse, _shoji = k5._jhouse, k5._shoji
BRONZE = ('olive', 'sepia', 'umber', 'moss')


def temple_bell():
    """a snowy New Year's Eve night at a mountain temple: an open bell tower with a great bronze bell and a hanging log striker, people waiting in line with lanterns"""
    S = Shot(9001); p = S.p
    x3.night(S, 1150, seed=4, n=110)
    ridge(S, np.linspace(0, 1080, 6), [1000, 950, 980, 940, 970, 1000], ('slate', 'indigo', 'periwinkle', 'lavender'), mist=0.5)
    snowfield(S, 1150)
    base = p.rect(250, 1080, 830, 1170); erase(S, base); p.form(base, ('stone', 'warmgrey', 'pebble', 'slate'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(base, 'sepia', density=0.8, alpha=0.8)
    snowcap(S, [(250, 1080), (830, 1080)], th=14)
    for x in (310, 770):
        pl = p.rect(x - 22, 640, x + 22, 1085); erase(S, pl); p.form(pl, ('brick', 'terracotta', 'sienna', 'brown'), 90, LIGHT, density=1.6, seed=S.sd()); p.edge(pl, 'sepia', density=0.8, alpha=0.8)
    rf = p.poly([(140, 680), (220, 600), (540, 470), (860, 600), (940, 680), (860, 650), (540, 560), (220, 650)]); erase(S, rf)
    p.form(rf, ('slate', 'indigo', 'sepia', 'stone'), 15, LIGHT, density=1.6, seed=S.sd()); p.edge(rf, 'sepia', density=0.9, alpha=0.9)
    snowcap(S, [(150, 676), (225, 598), (540, 468), (855, 598), (930, 676)], th=20)
    p.line([(540, 560), (540, 640)], 'sepia', 10, 0.7, alpha=0.95)
    bl = p.poly([(470, 650), (610, 650), (640, 900), (440, 900)]); bl = np.clip(bl + p.ellipse(540, 655, 72, 36), 0, 1); erase(S, bl)
    p.form(bl, BRONZE, 90, LIGHT, density=1.6, seed=S.sd()); p.edge(bl, 'sepia', density=0.9, alpha=0.9)
    for y in (700, 760, 860): p.line([(455 + (y - 650) * 0.06 * -1, y), (625 + (y - 650) * 0.06, y)], 'sepia', 4, 0.7, alpha=0.6)
    lg = p.tube([(345, 790), (445, 790)], 22, 22); erase(S, lg); p.form(lg, WOOD, 0, LIGHT, density=1.6, seed=S.sd())
    for x in (360, 430): p.line([(x, 600), (x, 780)], 'tan', 4, 0.7, alpha=0.8)
    p.glow(540, 880, 380, colours=('glow', 'sun', 'butter'), strength=0.7, density=0.9)
    for (x, y, hh, c) in ((180, 1450, 230, 0), (300, 1500, 250, 3), (420, 1470, 230, 1), (640, 1500, 250, 4), (770, 1460, 240, 5), (900, 1500, 250, 2)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True)
    for x in (240, 560, 840): n4.lamp(S, x, 1300, 0.7)
    for x in (40, 1040): xtree(S, x, 1250, 520, lights=False, star=False, seed=x % 5)
    flakes(S, n=200, seed=5)
    S.save('temple_bell')


def osouji():
    """year-end cleaning in a Japanese home: a person from behind wiping a big glass window, fresh white shoji screens, a bucket and a broom"""
    S = Shot(9002); p = S.p
    wall = (p.YY >= 0).astype(np.float32); p.form(wall, ('cream', 'sand', 'ivory', 'tan'), 90, LIGHT, density=1.3, seed=S.sd())
    win = p.rect(150, 250, 650, 1100); erase(S, win); p.form(win, ('powder', 'cornflower', 'lavender', 'white'), 0, LIGHT, density=1.2, seed=S.sd())
    ridge(S, np.linspace(150, 650, 4), [980, 950, 970, 980], ('powder', 'lavender', 'stone', 'periwinkle'), mist=0.6)
    for (x0, y0, x1, y1) in ((130, 230, 670, 260), (130, 1090, 670, 1120), (130, 230, 160, 1120), (640, 230, 670, 1120), (385, 230, 415, 1100)):
        fr = p.rect(x0, y0, x1, y1); erase(S, fr); p.form(fr, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    for (x, y) in ((260, 420), (520, 640), (300, 860), (560, 380)):
        p.lift(p.ellipse(x, y, 40, 40), 'white', 0.8, tooth=0); p.lift(p.ellipse(x, y, 10, 60), 'white', 0.9, tooth=0); p.lift(p.ellipse(x, y, 60, 10), 'white', 0.9, tooth=0)
    _shoji(S, 720, 250, 1060, 1120, glow=0.4)
    fl = (p.YY >= 1300).astype(np.float32); p.form(fl, ('sand', 'butter', 'ochre', 'yellowgreen'), 0, LIGHT, length=(60, 160), density=1.3, seed=S.sd())
    figure(S, 430, 1750, 620, coat=CROWD[4], hair=HAIRD, back=True, up=0.3)
    p.line([(470, 1300), (540, 1000)], 'peach', 26, 0.7, alpha=0.95)
    cl = p.ellipse(545, 985, 36, 30); erase(S, cl); p.form(cl, ('white', 'ivory', 'powder'), 0, LIGHT, density=1.3, seed=S.sd())
    bk = p.poly([(760, 1520), (900, 1520), (880, 1680), (780, 1680)]); erase(S, bk); p.form(bk, ('cornflower', 'slate', 'powder'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bk, 'sepia', density=0.8, alpha=0.8)
    p.line([(960, 1000), (1000, 1700)], 'tan', 10, 0.7, alpha=0.95)
    br = p.poly([(970, 1680), (1050, 1680), (1070, 1820), (950, 1820)]); erase(S, br); p.form(br, ('ochre', 'gold', 'tan'), 90, LIGHT, density=1.5, seed=S.sd())
    S.save('osouji')


def _desk(S, dusty):
    p = S.p
    wall = (p.YY >= 0).astype(np.float32)
    p.form(wall, ('cream', 'ivory', 'sand', 'peach') if not dusty else ('stone', 'warmgrey', 'pebble', 'tan'), 90, LIGHT, density=1.3, seed=S.sd())
    win = p.rect(250, 250, 830, 860); erase(S, win)
    p.form(win, ('butter', 'powder', 'glow', 'white') if not dusty else ('stone', 'slate', 'powder', 'warmgrey'), 0, LIGHT, density=1.2, seed=S.sd())
    if not dusty: p.glow(540, 520, 360, colours=('white', 'glow', 'sun', 'butter'), strength=1.4, density=1.0)
    for (x0, y0, x1, y1) in ((230, 230, 850, 260), (230, 850, 850, 880), (230, 230, 260, 880), (820, 230, 850, 880), (525, 230, 555, 860)):
        fr = p.rect(x0, y0, x1, y1); erase(S, fr); p.form(fr, ('ivory', 'white', 'pebble'), 0, LIGHT, density=1.4, seed=S.sd())
    dk = (p.YY >= 1000).astype(np.float32); p.form(dk, WOOD, 0, LIGHT, length=(80, 200), density=1.4, seed=S.sd())
    if not dusty:
        nb = p.poly([(300, 1060), (780, 1050), (800, 1220), (280, 1235)]); erase(S, nb)
        p.form(nb, ('white', 'ivory', 'cream'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(nb, 'umber', density=0.8, alpha=0.8)
        p.line([(540, 1055), (540, 1228)], 'tan', 4, 0.7, alpha=0.8)
        for k in range(4):
            y = 1090 + k * 34; p.line([(320 + k, y), (520, y - 3)], 'pebble', 3, 0.7, alpha=0.5); p.line([(560, y - 3), (770 - k * 2, y - 6)], 'pebble', 3, 0.7, alpha=0.5)
        pn = p.tube([(820, 1120), (930, 1060)], 9, 7); erase(S, pn); p.form(pn, ('brick', 'terracotta', 'coral'), 0, LIGHT, density=1.5, seed=S.sd())
        for (x, c) in ((150, ('forest', 'moss', 'olive')), (950, ('forest', 'moss', 'olive'))):
            pt = p.rect(x - 40, 900, x + 40, 1000); erase(S, pt); p.form(pt, ('tan', 'ochre', 'sand'), 90, LIGHT, density=1.5, seed=S.sd())
            for dy in (0, 40, 80): p.line([(x - 50, 900 - dy), (x, 860 - dy), (x + 50, 900 - dy)], c[0], 10, 0.7, alpha=0.9)
    else:
        nb = p.poly([(330, 1080), (750, 1070), (770, 1190), (310, 1200)]); erase(S, nb)
        p.form(nb, ('warmgrey', 'stone', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(nb, 'umber', density=0.8, alpha=0.8)
        rr = np.random.default_rng(2)
        for _ in range(200):
            x, y = rr.uniform(320, 760), rr.uniform(1075, 1195); p.lift(p.ellipse(x, y, 3, 2), 'pebble', 0.5, tooth=0)
        for k in range(3):
            pp = p.rect(380 + k * 40, 980 - k * 30, 700 + k * 20, 1000 - k * 30 + 28); erase(S, pp); p.form(pp, ('ivory', 'stone', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(pp, 'umber', density=0.7, alpha=0.7)


def goal_note():
    """New Year's morning: a bright desk by a sunny window, a fresh open notebook and a pen, small pine decorations"""
    S = Shot(9003); _desk(S, False); S.save('goal_note')


def goal_dusty():
    """weeks later: the same desk on a grey day, the notebook closed and dusty under a pile of papers"""
    S = Shot(9004); _desk(S, True); S.save('goal_dusty')


def snow_dawn():
    """the moment before sunrise over a wide, untouched snowfield: the sky warming at the horizon, a few bare trees"""
    S = Shot(9005); p = S.p
    dusk(S, 1150, cols=('periwinkle', 'lavender', 'mauve'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 1150, 560, colours=('glow', 'sun', 'apricot', 'butter'), strength=1.5, density=1.1)
    ridge(S, np.linspace(0, 1080, 6), [1140, 1110, 1130, 1100, 1120, 1140], ('lavender', 'mauve', 'periwinkle', 'stone'), mist=0.6)
    snowfield(S, 1150, warm=True)
    p.lift(blur(p.poly([(470, 1150), (610, 1150), (860, 1920), (220, 1920)]), 60), 'butter', 0.35, tooth=0)
    for (x, b, h) in ((140, 1250, 380), (930, 1230, 340)):
        for k in range(5):
            a = -0.9 + k * 0.45
            p.line([(x, b - h * 0.45), (x + np.sin(a) * h * 0.4, b - h * 0.45 - np.cos(a) * h * 0.5)], 'sepia', 6, 0.7, alpha=0.85)
        p.line([(x, b), (x, b - h * 0.6)], 'sepia', 14, 0.7, alpha=0.95)
    S.save('snow_dawn')


def ozoni_kitchen():
    """a warm New Year's morning kitchen: a lacquered bowl of soup steaming on a tray with chopsticks, morning sun through the window"""
    S = Shot(9006); p = S.p
    wall = (p.YY >= 0).astype(np.float32); p.form(wall, ('cream', 'ivory', 'sand', 'peach'), 90, LIGHT, density=1.3, seed=S.sd())
    win = p.rect(560, 230, 960, 760); erase(S, win); p.form(win, ('butter', 'powder', 'glow', 'white'), 0, LIGHT, density=1.2, seed=S.sd())
    p.glow(760, 480, 420, colours=('white', 'glow', 'sun', 'butter'), strength=1.4, density=1.0)
    for (x0, y0, x1, y1) in ((540, 210, 980, 240), (540, 750, 980, 780), (540, 210, 570, 780), (950, 210, 980, 780), (745, 210, 775, 760)):
        fr = p.rect(x0, y0, x1, y1); erase(S, fr); p.form(fr, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    p.lift(blur(p.poly([(570, 780), (950, 780), (1080, 1300), (300, 1300)]), 60), 'butter', 0.3, tooth=0)
    tb = (p.YY >= 1000).astype(np.float32); p.form(tb, WOOD, 0, LIGHT, length=(80, 200), density=1.4, seed=S.sd())
    tr = p.poly([(220, 1060), (860, 1060), (900, 1260), (180, 1260)]); erase(S, tr); p.form(tr, ('brick', 'sienna', 'sepia', 'terracotta'), 0, LIGHT, density=1.6, seed=S.sd()); p.edge(tr, 'sepia', density=0.9, alpha=0.9)
    bw = np.clip(p.ellipse(540, 1100, 170, 50) + p.poly([(370, 1100), (710, 1100), (640, 1220), (440, 1220)]), 0, 1); erase(S, bw)
    p.form(bw, ('brick', 'vermilion', 'terracotta', 'sienna'), 0, LIGHT, density=1.6, seed=S.sd()); p.edge(bw, 'sepia', density=0.9, alpha=0.9)
    sp_ = p.ellipse(540, 1098, 150, 38); erase(S, sp_); p.form(sp_, ('ivory', 'cream', 'butter', 'sand'), 0, LIGHT, density=1.3, seed=S.sd())
    mc = p.rect(500, 1080, 580, 1110); erase(S, mc); p.form(mc, ('white', 'ivory', 'cream'), 0, LIGHT, density=1.3, seed=S.sd())
    p.lift(p.ellipse(470, 1095, 22, 12), 'grass', 0.9, tooth=0); p.lift(p.ellipse(615, 1092, 24, 12), 'coral', 0.9, tooth=0)
    for x0 in (470, 540, 610):
        p.line([(x0, 1050), (x0 - 20, 980), (x0 + 15, 900), (x0 - 10, 820)], 'white', 10, 0.7, alpha=0.5)
    for dx in (0, 22): p.line([(760 + dx, 1220), (880 + dx, 1100)], 'tan', 7, 0.7, alpha=0.95)
    S.save('ozoni_kitchen')


def _genkan(S, open_):
    p = S.p
    dusk(S, 1000, cols=('periwinkle', 'lavender', 'mauve'), low=('apricot', 'peach', 'butter'))
    snowfield(S, 1350)
    wall = p.rect(80, 600, 1000, 1360); erase(S, wall); p.form(wall, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.7, alpha=0.7)
    rf = p.poly([(20, 640), (160, 470), (920, 470), (1060, 640)]); erase(S, rf); p.form(rf, ('slate', 'indigo', 'stone'), 10, LIGHT, density=1.6, seed=S.sd()); p.edge(rf, 'sepia', density=0.9, alpha=0.9)
    snowcap(S, [(30, 636), (165, 466), (915, 466), (1050, 636)], th=24)
    _shoji(S, 130, 760, 330, 1150, glow=0.5); _shoji(S, 750, 760, 950, 1150, glow=0.5)
    fr = p.rect(380, 700, 700, 1360); erase(S, fr); p.form(fr, ('sepia', 'umber', 'brown'), 90, LIGHT, density=1.6, seed=S.sd())
    if open_:
        op = p.rect(400, 720, 680, 1360); erase(S, op); p.form(op, ('white', 'glow', 'sun', 'butter'), 0, LIGHT, density=1.1, seed=S.sd())
        dr = p.rect(640, 720, 690, 1360); erase(S, dr); p.form(dr, ('sienna', 'brown', 'umber'), 90, LIGHT, density=1.6, seed=S.sd())
        p.glow(540, 1050, 560, colours=('glow', 'sun', 'butter'), strength=1.6, density=1.1)
        p.lift(blur(p.poly([(400, 1360), (680, 1360), (900, 1920), (180, 1920)]), 50), 'sun', 0.45, tooth=0)
    else:
        for x0 in (400, 545):
            d_ = p.rect(x0, 720, x0 + 135, 1360); erase(S, d_); p.form(d_, ('sienna', 'brown', 'umber', 'tan'), 90, LIGHT, density=1.6, seed=S.sd()); p.edge(d_, 'sepia', density=0.8, alpha=0.8)
            for y in range(760, 1340, 60): p.line([(x0 + 10, y), (x0 + 125, y)], 'sepia', 3, 0.7, alpha=0.6)
        p.glow(540, 1180, 300, colours=('glow', 'sun', 'butter'), strength=0.8, density=1.0)
    st = p.rect(360, 1360, 720, 1410); erase(S, st); p.form(st, ('stone', 'warmgrey', 'pebble'), 0, LIGHT, density=1.5, seed=S.sd())
    for x in (300, 780):
        kp = p.rect(x - 28, 1180, x + 28, 1370); erase(S, kp); p.form(kp, ('yellowgreen', 'grass', 'moss'), 90, LIGHT, density=1.5, seed=S.sd())
        for dy in (0, 40): p.line([(x - 60, 1200 - dy), (x, 1150 - dy), (x + 60, 1200 - dy)], 'forest', 10, 0.7, alpha=0.9)
    flakes(S, n=140, seed=7)


def genkan_closed():
    """a snowy Japanese house at New Year's dawn, its wooden entrance doors closed, soft light at the threshold"""
    S = Shot(9007); _genkan(S, False); S.save('genkan_closed')


def genkan_open():
    """the same entrance with the door slid open, warm light pouring out over the snow"""
    S = Shot(9008); _genkan(S, True); S.save('genkan_open')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
