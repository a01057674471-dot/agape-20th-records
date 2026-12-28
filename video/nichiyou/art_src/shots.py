"""「日曜日が休みなのは、なぜ？」 paintings -- generic storybook people, no lettering or numbers. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
k5 = _load('k5_shots', '../../kyokai5/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k4, k1 = k5.k4, k5.k1
n2, n4 = k1.n2, k1.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD = n2.HAIRD, n2.CROWD, n2.WOOD
_arch, _jhouse, _steeple = k4._arch, k5._jhouse, k4._steeple


def _bench(S, x0, x1, seat, back_top):
    """a wooden park bench seen from behind: backrest slats in front, seat edge"""
    p = S.p
    for y in np.linspace(back_top, seat - 30, 3):
        sl = p.rect(x0, y, x1, y + 34); erase(S, sl); p.form(sl, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(sl, 'sepia', density=0.8, alpha=0.8)
    for x in (x0 + 30, x1 - 30):
        lg = p.rect(x - 14, back_top - 10, x + 14, seat + 150); erase(S, lg); p.form(lg, ('sepia', 'umber', 'slate'), 90, LIGHT, density=1.6, seed=S.sd())
    st = p.rect(x0 - 20, seat, x1 + 20, seat + 40); erase(S, st); p.form(st, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(st, 'sepia', density=0.8, alpha=0.8)


def sunday_window():
    """a quiet Sunday morning room: a big window full of soft sky and sun, a person standing at it from behind, a cup and a plant on the sill"""
    S = Shot(8801); p = S.p
    wall = (p.YY >= 0).astype(np.float32)
    p.form(wall, ('cream', 'ivory', 'sand', 'peach'), 90, LIGHT, density=1.3, seed=S.sd())
    win = p.rect(170, 260, 910, 1180); erase(S, win)
    p.form(win, ('powder', 'cornflower', 'lavender', 'white'), 0, LIGHT, density=1.2, seed=S.sd())
    p.glow(700, 560, 420, colours=('white', 'glow', 'sun', 'butter'), strength=1.6, density=1.1)
    ridge(S, np.linspace(170, 910, 5), [1060, 1030, 1050, 1020, 1050], ('sage', 'lavender', 'mauve', 'slate'), mist=0.6)
    for (x0, y0, x1, y1) in ((150, 240, 930, 270), (150, 1170, 930, 1210), (150, 240, 180, 1210), (900, 240, 930, 1210), (525, 240, 555, 1180), (170, 700, 910, 725)):
        fr = p.rect(x0, y0, x1, y1); erase(S, fr); p.form(fr, ('ivory', 'white', 'pebble'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(fr, 'umber', density=0.7, alpha=0.7)
    p.lift(blur(p.poly([(180, 1210), (900, 1210), (1080, 1920), (0, 1920)]), 60), 'butter', 0.35, tooth=0)
    fl = (p.YY >= 1500).astype(np.float32); p.form(fl, WOOD, 0, LIGHT, length=(60, 160), density=1.3, seed=S.sd())
    pot = p.poly([(760, 1100), (840, 1100), (825, 1170), (775, 1170)]); erase(S, pot); p.form(pot, ('terracotta', 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    for k, (dx, dy) in enumerate(((-40, -60), (0, -90), (40, -55), (-15, -40), (20, -40))):
        lf = p.blob(800 + dx, 1090 + dy, 26, 40, 0.1, seed=k, rot=dx * 0.02); erase(S, lf); p.form(lf, ('sage', 'moss', 'olive', 'forest'), 0, LIGHT, density=1.5, seed=S.sd())
    cup = p.rect(260, 1120, 320, 1170); erase(S, cup); p.form(cup, ('white', 'ivory', 'powder'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(cup, 'umber', density=0.8, alpha=0.8)
    figure(S, 470, 1800, 620, coat=CROWD[2], hair=HAIRD, back=True, up=0.6)
    S.save('sunday_window')


def edo_street():
    """a busy old Japanese town street: wooden shops with plain cloth curtains all open, people carrying baskets and loads"""
    S = Shot(8802); p = S.p
    sky(S, 900, (800, 400, 300))
    ridge(S, np.linspace(0, 1080, 6), [900, 870, 890, 860, 880, 900], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    _jhouse(S, -60, 360, 1250, 300, 190)
    _jhouse(S, 360, 740, 1250, 320, 200)
    _jhouse(S, 740, 1140, 1250, 300, 190)
    for (x0, x1, col) in ((20, 300, ('indigo', 'slate', 'ultramarine')), (420, 680, ('umber', 'sienna', 'brown')), (800, 1060, ('indigo', 'slate', 'cornflower'))):
        nr = p.rect(x0, 1000, x1, 1090); erase(S, nr); p.form(nr, col, 90, LIGHT, density=1.5, seed=S.sd())
        for x in np.linspace(x0, x1, 5)[1:-1]: p.line([(x, 1010), (x, 1090)], 'cream', 4, 0.7, alpha=0.6)
    st = (p.YY >= 1250).astype(np.float32); p.form(st, ('sand', 'pebble', 'ochre', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    for (x, y, hh, c, b) in ((160, 1500, 300, 0, 1), (380, 1620, 330, 3, 0), (620, 1480, 290, 1, 1), (860, 1640, 340, 4, 0), (720, 1800, 360, 5, 1), (260, 1820, 370, 2, 0)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=bool(b), walk=0.6)
        if c in (0, 4, 2):
            bk = p.blob(x + hh * 0.17, y - hh * 0.5, hh * 0.11, hh * 0.09, 0.1, seed=c); erase(S, bk); p.form(bk, ('tan', 'ochre', 'sand'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bk, 'sepia', density=0.8, alpha=0.8)
    S.save('edo_street')


def seventh_day():
    """the seventh day: a still, finished garden at golden evening -- trees, a quiet stream, flowers, birds resting"""
    S = Shot(8803); p = S.p
    dusk(S, 1050, cols=('lavender', 'periwinkle', 'mauve'), low=('butter', 'apricot', 'peach'))
    p.glow(540, 1000, 600, colours=('glow', 'sun', 'butter', 'apricot'), strength=1.6, density=1.1)
    ridge(S, np.linspace(0, 1080, 6), [1050, 1010, 1030, 1000, 1020, 1050], ('sage', 'lavender', 'mauve', 'slate'), mist=0.6)
    ground(S, 1050, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=120)
    YY = p.YY; XX = np.broadcast_to(np.arange(YY.shape[1])[None, :], YY.shape)
    cx = 540 + 110 * np.sin((YY - 1050) / 260.0); hw = 14 + (YY - 1050) * 0.22
    rv = ((np.abs(XX - cx) < hw) & (YY > 1050)).astype(np.float32); rv = blur(rv, 3); erase(S, rv)
    p.form(rv, ('cornflower', 'powder', 'lavender', 'white'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(rv, 'slate', density=0.6, alpha=0.5)
    p.lift(blur(rv, 10), 'glow', 0.25, tooth=0)
    p.tree(150, 1300, 520, 200, colours=('sage', 'moss', 'olive', 'forest'), seed=3)
    p.tree(930, 1250, 460, 180, colours=('yellowgreen', 'sage', 'moss', 'olive'), seed=8)
    for (x, y) in ((700, 800), (760, 830), (640, 850)):
        p.line([(x - 18, y), (x, y + 8), (x + 18, y)], 'sepia', 4, 0.7, alpha=0.7)
    S.save('seventh_day')


def sabbath_village():
    """an ancient village at rest under a big tree: a family, a servant and a traveller sitting together, an ox and a donkey lying in the shade"""
    S = Shot(8804); p = S.p
    sky(S, 950, (820, 420, 300))
    ridge(S, np.linspace(0, 1080, 6), [950, 920, 940, 910, 930, 950], ('sand', 'ochre', 'tan', 'sienna'), mist=0.5)
    for (x0, x1, top) in ((-20, 300, 700), (720, 1100, 740)):
        h_ = p.rect(x0, top, x1, 1050); erase(S, h_); p.form(h_, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(h_, 'umber', density=0.7, alpha=0.7)
        p.form(_arch(p, (x0 + x1) / 2 - 50, (x0 + x1) / 2 + 50, top + 160, 1050), ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    ground(S, 1050, cols=('sand', 'ochre', 'tan', 'pebble'), flowers=0)
    p.tree(540, 1250, 620, 300, colours=('sage', 'olive', 'moss', 'forest'), seed=11)
    p.lift(blur(p.ellipse(540, 1450, 520, 170), 40), 'umber', 0.25, tooth=0)
    for (x, y, hh, c) in ((330, 1560, 330, 0), (450, 1600, 260, 3), (620, 1570, 320, 4), (760, 1590, 340, 1)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=False, up=0.2)
    def beast(x, y, s, col, ears):
        bd = p.blob(x, y, 150 * s, 70 * s, 0.06, seed=int(x)); erase(S, bd); p.form(bd, col, 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bd, 'sepia', density=0.8, alpha=0.7)
        hd = p.blob(x + 165 * s, y - 25 * s, 55 * s, 42 * s, 0.06, seed=int(x) + 1); erase(S, hd); p.form(hd, col, 0, LIGHT, density=1.5, seed=S.sd()); p.edge(hd, 'sepia', density=0.8, alpha=0.7)
        for dx in (-14, 14):
            if ears: p.line([(x + 160 * s + dx * s, y - 55 * s), (x + 150 * s + dx * 2.2 * s, y - 120 * s)], col[1], 14 * s, 0.7, alpha=0.95)
            else: p.line([(x + 150 * s + dx * s, y - 60 * s), (x + 130 * s + dx * 3 * s, y - 85 * s)], 'cream', 9 * s, 0.7, alpha=0.95)
        p.lift(p.ellipse(x + 185 * s, y - 32 * s, 6 * s, 4 * s), 'sepia', 1.0, tooth=0)
    beast(250, 1780, 1.0, ('tan', 'sienna', 'brown', 'umber'), False)
    beast(640, 1800, 0.85, ('stone', 'warmgrey', 'pebble', 'slate'), True)
    S.save('sabbath_village')


def sunday_chapel():
    """a present-day Japanese town on a Sunday morning: tiled houses, a small white chapel with a steeple, people walking toward it"""
    S = Shot(8805); p = S.p
    sky(S, 1150, (820, 380, 300))
    ridge(S, np.linspace(0, 1080, 6), [1120, 1090, 1100, 1080, 1100, 1120], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 1150, cols=('pebble', 'stone', 'sand', 'warmgrey'), flowers=0)
    _steeple(S, 540, 1250, 0.75)
    p.tree(140, 1250, 380, 150, colours=('sage', 'moss', 'olive', 'forest'), seed=4)
    p.tree(950, 1250, 360, 140, colours=('yellowgreen', 'sage', 'moss', 'olive'), seed=6)
    _jhouse(S, -60, 260, 1560, 170, 140)
    _jhouse(S, 820, 1140, 1560, 170, 140)
    st = p.poly([(380, 1920), (700, 1920), (600, 1250), (480, 1250)]); erase(S, st)
    p.form(st, ('sand', 'butter', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    for (x, y, hh, c) in ((520, 1400, 150, 4), (570, 1420, 140, 2), (500, 1560, 200, 1), (600, 1640, 220, 5), (450, 1780, 260, 3), (560, 1820, 180, 0)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, walk=0.4)
    S.save('sunday_chapel')


def bench_rest():
    """a tired person sitting on a park bench, seen from behind, warm light breaking through the trees onto them"""
    S = Shot(8806); p = S.p
    dusk(S, 1150, cols=('lavender', 'periwinkle', 'mauve'), low=('butter', 'apricot', 'peach'))
    ridge(S, np.linspace(0, 1080, 6), [1150, 1120, 1140, 1110, 1130, 1150], ('sage', 'lavender', 'mauve', 'slate'), mist=0.6)
    ground(S, 1150, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=40)
    p.glow(560, 900, 520, colours=('white', 'glow', 'sun', 'butter'), strength=1.6, density=1.1)
    p.tree(110, 1350, 700, 260, colours=('sage', 'moss', 'olive', 'forest'), seed=2)
    p.tree(990, 1330, 640, 240, colours=('yellowgreen', 'sage', 'moss', 'olive'), seed=9)
    p.lift(blur(p.poly([(470, 600), (650, 600), (900, 1800), (240, 1800)]), 60), 'sun', 0.35, tooth=0)
    pth = p.poly([(500, 1150), (620, 1150), (900, 1920), (180, 1920)]); erase(S, pth)
    p.form(pth, ('sand', 'butter', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    figure(S, 560, 1560, 420, coat=('slate', 'stone', 'warmgrey', 'indigo'), hair=HAIRD, back=True, up=0.3)
    _bench(S, 330, 790, 1520, 1400)
    S.save('bench_rest')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
