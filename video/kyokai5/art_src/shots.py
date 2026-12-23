"""「教会の2000年」第5回（最終回）「福音は、日本にも来ていた」 paintings -- generic storybook people only (the doctor is a
generic 19th-century Western doctor seen from behind, not a likeness); no lettering anywhere. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
k4 = _load('k4_shots', '../../kyokai4/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k3, k2, k1 = k4.k3, k4.k2, k4.k1
n2, n4 = k1.n2, k1.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD = n2.HAIRD, n2.CROWD, n2.WOOD
_arch, _steeple = k2._arch, k4._steeple
SUIT = ('indigo', 'slate', 'ultramarine', 'umber')
TATAMI = ('sand', 'butter', 'ochre', 'yellowgreen')


def _jhouse(S, x0, x1, base, wall_h, roof_h, thatch=False, lit=0.0):
    """a Japanese house: plaster/wood wall, a deep tiled (or thatched) roof, sliding doors"""
    p = S.p
    wall = p.rect(x0, base - wall_h, x1, base); erase(S, wall)
    p.form(wall, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.7, alpha=0.7)
    for x in np.linspace(x0, x1, max(3, int((x1 - x0) / 90)) + 1):
        p.line([(x, base - wall_h), (x, base)], 'sepia', 4, 0.7, alpha=0.75)
    if lit > 0:
        w_ = p.rect(x0 + (x1 - x0) * 0.3, base - wall_h * 0.75, x0 + (x1 - x0) * 0.7, base - wall_h * 0.2)
        p.lift(w_, 'lantern', lit, tooth=0); p.glow((x0 + x1) / 2, base - wall_h * 0.5, (x1 - x0) * 0.5, colours=('lantern', 'glow', 'apricot'), strength=lit, density=0.9)
    ov = (x1 - x0) * 0.12
    top = base - wall_h
    if thatch:
        rf = p.poly([(x0 - ov, top + 10), (x0 + (x1 - x0) * 0.25, top - roof_h), (x1 - (x1 - x0) * 0.25, top - roof_h), (x1 + ov, top + 10)])
        erase(S, rf); p.form(rf, ('ochre', 'tan', 'sienna', 'umber'), 70, LIGHT, density=1.6, seed=S.sd()); p.edge(rf, 'sepia', density=0.8, alpha=0.8)
    else:
        rf = p.poly([(x0 - ov, top + 14), (x0 - ov * 0.4, top - roof_h * 0.35), ((x0 + x1) / 2, top - roof_h), (x1 + ov * 0.4, top - roof_h * 0.35), (x1 + ov, top + 14)])
        erase(S, rf); p.form(rf, ('slate', 'indigo', 'stone', 'warmgrey'), 0, LIGHT, density=1.6, seed=S.sd()); p.edge(rf, 'sepia', density=0.8, alpha=0.8)
        for k in range(1, 4):
            y = top + 14 - roof_h * 0.3 * k
            p.line([(x0 - ov * (1 - 0.25 * k), y), (x1 + ov * (1 - 0.25 * k), y)], 'indigo', 2.4, 0.7, alpha=0.5)


def _shoji(S, x0, y0, x1, y1, glow=0.6):
    p = S.p
    sh = p.rect(x0, y0, x1, y1); erase(S, sh)
    p.form(sh, ('ivory', 'cream', 'butter', 'white'), 0, LIGHT, density=1.1, seed=S.sd())
    if glow: p.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.7, colours=('glow', 'sun', 'butter'), strength=glow, density=1.0)
    for x in np.linspace(x0, x1, 5): p.line([(x, y0), (x, y1)], 'sienna', 4, 0.7, alpha=0.8)
    for y in np.linspace(y0, y1, 7): p.line([(x0, y), (x1, y)], 'sienna', 3, 0.7, alpha=0.75)


def beach_landing():
    """dawn on a quiet southern shore: two small boats pulled up on the sand, a few travellers walking up the beach, a big ship far out"""
    S = Shot(8501); p = S.p
    dusk(S, 900, cols=('lavender', 'periwinkle', 'mauve'), low=('butter', 'apricot', 'peach'))
    p.glow(820, 880, 300, colours=('glow', 'sun', 'butter'), strength=1.3, density=1.0)
    ridge(S, np.linspace(0, 1080, 6), [880, 840, 860, 900, 910, 900], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    sea = np.clip((p.YY >= 900).astype(np.float32) - (p.YY >= 1250).astype(np.float32), 0, 1)
    p.form(sea, ('sky_pale', 'powder', 'cornflower', 'lavender'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    for y in range(930, 1240, 40): p.line([(100 + (y * 13) % 500, y), (330 + (y * 13) % 500, y)], 'sun', 2.2, 0.7, alpha=0.5)
    hull = p.poly([(640, 960), (800, 960), (785, 990), (655, 990)]); erase(S, hull); p.form(hull, ('umber', 'sepia', 'brown'), 0, LIGHT, density=1.6, seed=S.sd())
    for (x, tp, w_) in ((700, 840, 50), (745, 860, 40)):
        p.line([(x, 960), (x, tp)], 'sepia', 3, 0.75, alpha=0.9)
        sl = p.rect(x - w_ / 2, tp + 15, x + w_ / 2, tp + 95); erase(S, sl); p.form(sl, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.3, seed=S.sd())
    sand = (p.YY >= 1250).astype(np.float32)
    wave = p.poly([(0, 1235), (1080, 1215), (1080, 1270), (0, 1290)]); p.lift(blur(wave, 10), 'white', 0.5, tooth=0)
    p.form(sand, ('sand', 'butter', 'tan', 'ochre'), p.flow(-80, 4), LIGHT, density=1.3, seed=S.sd())
    for (x0, y0) in ((180, 1330), (360, 1380)):
        bt = p.poly([(x0, y0), (x0 + 190, y0 - 10), (x0 + 165, y0 + 45), (x0 + 25, y0 + 50)]); erase(S, bt)
        p.form(bt, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(bt, 'sepia', density=0.9, alpha=0.85)
    for j, (x, y, hh) in enumerate(((610, 1520, 300), (700, 1560, 320), (790, 1520, 290))):
        figure(S, x, y, hh, coat=(SUIT, ('sepia', 'umber', 'sienna'), CROWD[1])[j], hair=HAIRD, back=True, walk=True)
    S.save('beach_landing')


def hidden_prayer():
    """night in a small farmhouse: a family kneeling close together around a single small lamp, praying quietly, seen from behind"""
    S = Shot(8502); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sepia', 'indigo', 'slate'], (60, 140), (1.8, 2.5), 1.9, 0.84, seed=S.sd())
    for x in (140, 940):
        pl = p.rect(x - 20, 0, x + 20, 1300); erase(S, pl); p.form(pl, WOOD, 90, LIGHT, density=1.5, seed=S.sd())
    bm = p.rect(0, 380, 1080, 430); erase(S, bm); p.form(bm, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    fl = (p.YY >= 1300).astype(np.float32)
    p.form(fl, ('ochre', 'tan', 'umber', 'sepia'), 0, LIGHT, length=(80, 160), density=1.5, seed=S.sd())
    n4.lamp(S, 540, 1250, 1.1)
    p.glow(540, 1180, 420, colours=('lantern', 'glow', 'apricot'), strength=1.5, density=1.1)
    for (x, y, hh, c) in ((300, 1700, 470, 0), (470, 1730, 360, 4), (640, 1740, 330, 3), (820, 1690, 480, 2)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, up=-0.6)
    S.save('hidden_prayer')


def harbor():
    """an open harbour in the 1850s: a steamship with a smoking funnel and two sailing ships at anchor, tiled roofs along the shore"""
    S = Shot(8503); p = S.p
    sky(S, 960, (820, 420, 300))
    sea = (p.YY >= 960).astype(np.float32)
    p.form(sea, ('sky', 'cornflower', 'powder', 'sky_pale'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    for y in range(990, 1500, 44): p.line([(80 + (y * 11) % 600, y), (300 + (y * 11) % 600, y)], 'white', 2.2, 0.7, alpha=0.45)
    # steamship
    hull = p.poly([(330, 1100), (800, 1100), (760, 1180), (370, 1180)]); erase(S, hull)
    p.form(hull, ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.7, seed=S.sd()); p.edge(hull, 'sepia', density=0.9, alpha=0.9)
    p.line([(345, 1120), (790, 1120)], 'white', 4, 0.7, alpha=0.8)
    fn = p.rect(530, 960, 580, 1100); erase(S, fn); p.form(fn, ('slate', 'indigo', 'umber'), 90, LIGHT, density=1.6, seed=S.sd())
    for j in range(6):
        sm = p.blob(560 - j * 40, 900 - j * 50, 40 + j * 12, 30 + j * 8, 0.2, seed=20 + j)
        p.lift(blur(sm, 8), 'warmgrey', 0.35 - j * 0.04, tooth=0)
    for x in (420, 700): p.line([(x, 1100), (x, 880)], 'sepia', 4, 0.75, alpha=0.9)
    wh = p.ellipse(470, 1140, 45, 45); erase(S, wh); p.form(wh, ('brown', 'umber', 'sepia'), 0, LIGHT, density=1.5, seed=S.sd())
    # two sailing ships
    for (x, s) in ((150, 0.6), (930, 0.7)):
        hl = p.poly([(x - 110 * s, 1040), (x + 110 * s, 1040), (x + 90 * s, 1075), (x - 90 * s, 1075)]); erase(S, hl)
        p.form(hl, ('umber', 'sepia', 'brown'), 0, LIGHT, density=1.6, seed=S.sd())
        p.line([(x, 1040), (x, 1040 - 220 * s)], 'sepia', 3, 0.75, alpha=0.9)
        sl = p.rect(x - 55 * s, 1040 - 200 * s, x + 55 * s, 1040 - 60 * s); erase(S, sl); p.form(sl, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.3, seed=S.sd())
    # shore with houses
    sh = (p.YY >= 1500).astype(np.float32)
    p.form(sh, ('sand', 'tan', 'pebble', 'ochre'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    _jhouse(S, -30, 300, 1560, 120, 110)
    _jhouse(S, 380, 700, 1570, 130, 115)
    _jhouse(S, 780, 1110, 1560, 120, 110)
    figure(S, 540, 1820, 300, coat=CROWD[4], hair=HAIRD, back=True)
    S.save('harbor')


def clinic_temple():
    """a small temple building used as a clinic: a Western doctor in a dark suit (from behind) bending to a patient on the veranda, people waiting in line"""
    S = Shot(8504); p = S.p
    sky(S, 900, (800, 450, 300))
    ground(S, 900, cols=('sand', 'pebble', 'tan', 'ochre'), flowers=0)
    p.tree(940, 1000, 520, 220, colours=('leaf', 'grass', 'moss', 'forest'), seed=4)
    _jhouse(S, 150, 930, 1180, 360, 300)
    ver = p.rect(120, 1180, 960, 1230); erase(S, ver); p.form(ver, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(ver, 'sepia', density=0.8, alpha=0.8)
    inner = p.rect(300, 880, 780, 1180); erase(S, inner); p.form(inner, ('umber', 'sepia', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    p.glow(540, 1050, 300, strength=0.9, density=1.0)
    figure(S, 470, 1180, 230, coat=CROWD[2], hair=HAIRD, back=False)
    figure(S, 610, 1210, 300, coat=SUIT, hair=('sepia', 'umber', 'brown'), back=True, up=0.5)
    for j, (x, y, hh) in enumerate(((800, 1400, 260), (700, 1490, 290), (590, 1580, 320), (470, 1680, 350), (340, 1790, 380))):
        figure(S, x, y, hh, coat=CROWD[(j + 3) % 6], hair=HAIRD if j != 2 else ('stone', 'pebble', 'warmgrey'), back=True)
    S.save('clinic_temple')


def dict_desk():
    """late at night: a low desk with a lamp, tall stacks of handwritten slips and paper, an ink stone and brush, an open notebook (no readable writing)"""
    S = Shot(8505); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sepia', 'sienna', 'indigo'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    _shoji(S, 120, 200, 960, 780, glow=0)
    p.lift(p.rect(120, 200, 960, 780), 'indigo', 0.35, tooth=0)
    desk = p.rect(0, 920, 1080, 1920); erase(S, desk)
    p.form(desk, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    n4.lamp(S, 830, 960, 1.4)
    p.glow(820, 850, 560, colours=('lantern', 'glow', 'apricot'), strength=1.5, density=1.1)
    for (x, n) in ((170, 9), (300, 6)):
        for k in range(n):
            sl = p.rect(x - 70, 910 - k * 22, x + 70, 930 - k * 22); erase(S, sl)
            p.form(sl, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(sl, 'umber', density=0.6, alpha=0.5)
    nb = p.poly([(380, 1220), (700, 1200), (720, 1060), (400, 1070)]); erase(S, nb)
    p.form(nb, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(nb, 'umber', density=0.8, alpha=0.8)
    for k in range(6):
        x = 450 + k * 45
        p.line([(x, 1080), (x + 5, 1200)], 'warmgrey', 1.8, 0.6, alpha=0.4)
    st = p.rect(760, 1170, 900, 1240); erase(S, st); p.form(st, ('slate', 'indigo', 'stone'), 0, LIGHT, density=1.6, seed=S.sd())
    p.line([(740, 1270), (930, 1130)], 'sepia', 5, 0.7, alpha=0.9)
    p.lift(p.ellipse(930, 1130, 8, 14), 'indigo', 0.9, tooth=0)
    S.save('dict_desk')


def small_worship():
    """morning in a plain Japanese room: a handful of people sitting close on tatami, one man standing in front holding an open book, light through shoji"""
    S = Shot(8506); p = S.p
    wall = (p.YY < 1100).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sand', 'sienna', 'umber'], (60, 140), (1.8, 2.5), 1.7, 0.74, seed=S.sd())
    _shoji(S, 140, 300, 940, 1060, glow=1.2)
    p.form((p.YY >= 1100).astype(np.float32), TATAMI, 0, LIGHT, length=(80, 160), density=1.3, seed=S.sd())
    for y in (1300, 1600): p.line([(0, y), (1080, y)], 'olive', 4, 0.7, alpha=0.6)
    figure(S, 540, 1120, 300, coat=SUIT, hair=HAIRD, back=False)
    bk = p.rect(500, 960, 580, 1010); erase(S, bk); p.form(bk, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.2, seed=S.sd())
    rows = ((250, 1500, 300, 0), (430, 1480, 290, 4), (650, 1480, 290, 1), (830, 1500, 300, 5),
            (170, 1760, 380, 2), (400, 1780, 360, 3), (660, 1780, 370, 0), (900, 1760, 380, 4))
    for (x, y, hh, c) in rows:
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, up=-0.2)
    S.save('small_worship')


def meiji_town():
    """a Japanese town in the 1870s: tiled roofs along a street, a white steepled chapel and a two-storey Western-style school, children walking to it"""
    S = Shot(8507); p = S.p
    sky(S, 1150, (300, 420, 300))
    ridge(S, np.linspace(0, 1080, 6), [1120, 1090, 1100, 1080, 1100, 1120], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 1150, cols=('sand', 'pebble', 'tan', 'ochre'), flowers=0)
    _steeple(S, 250, 1250, 0.6)
    sc = p.rect(560, 900, 1000, 1250); erase(S, sc)
    p.form(sc, ('white', 'ivory', 'powder', 'pebble'), 90, LIGHT, density=1.3, seed=S.sd()); p.edge(sc, 'umber', density=0.8, alpha=0.8)
    rf = p.poly([(540, 900), (780, 800), (1020, 900)]); erase(S, rf); p.form(rf, ('slate', 'indigo', 'stone'), 20, LIGHT, density=1.5, seed=S.sd())
    for x in range(600, 980, 70):
        for y in (950, 1080):
            w_ = p.rect(x, y, x + 40, y + 80); erase(S, w_); p.form(w_, ('sky_pale', 'powder', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
            p.edge(w_, 'umber', density=0.7, alpha=0.7)
    dr = p.rect(755, 1170, 805, 1250); erase(S, dr); p.form(dr, WOOD, 90, LIGHT, density=1.6, seed=S.sd())
    _jhouse(S, -40, 280, 1560, 160, 140)
    _jhouse(S, 800, 1120, 1560, 160, 140)
    st = p.poly([(380, 1920), (700, 1920), (620, 1250), (470, 1250)]); erase(S, st)
    p.form(st, ('sand', 'butter', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    for (x, y, hh, c) in ((560, 1430, 170, 1), (500, 1560, 200, 5), (600, 1640, 210, 3), (470, 1760, 240, 0)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, walk=True)
    S.save('meiji_town')


def wa_bible():
    """a thick thread-bound Japanese book lying open on a low table on tatami, soft morning light through shoji (no readable text)"""
    S = Shot(8508); p = S.p
    wall = (p.YY < 900).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sand', 'sienna', 'umber'], (60, 140), (1.8, 2.5), 1.7, 0.74, seed=S.sd())
    _shoji(S, 100, 150, 980, 880, glow=1.4)
    p.form((p.YY >= 900).astype(np.float32), TATAMI, 0, LIGHT, length=(80, 160), density=1.3, seed=S.sd())
    tb = p.poly([(80, 1170), (1000, 1170), (900, 870), (180, 870)]); erase(S, tb)
    p.form(tb, ('sienna', 'brown', 'umber', 'amber'), 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd()); p.edge(tb, 'sepia', density=0.8, alpha=0.8)
    for x in (140, 940):
        lg = p.rect(x - 18, 1170, x + 18, 1310); erase(S, lg); p.form(lg, WOOD, 90, LIGHT, density=1.6, seed=S.sd())
    st = p.poly([(300, 1110), (780, 1110), (760, 1070), (320, 1070)]); erase(S, st)
    p.form(st, ('indigo', 'ultramarine', 'slate'), 0, LIGHT, density=1.6, seed=S.sd())
    bk = p.poly([(280, 1075), (540, 1055), (800, 1075), (770, 940), (540, 925), (310, 940)]); erase(S, bk)
    p.form(bk, ('cream', 'ivory', 'white'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(bk, 'umber', density=0.9, alpha=0.85)
    p.line([(540, 925), (540, 1055)], 'umber', 3, 0.7, alpha=0.8)
    for k in range(9):
        x = 340 + k * 22; p.line([(x, 950), (x + 6, 1060)], 'warmgrey', 1.6, 0.6, alpha=0.4)
        x = 570 + k * 22; p.line([(x, 942), (x + 6, 1055)], 'warmgrey', 1.6, 0.6, alpha=0.4)
    ray = p.poly([(100, 980), (980, 980), (1000, 1170), (80, 1170)]); p.lift(blur(ray, 40), 'sun', 0.25, tooth=0)
    p.lift(blur(p.ellipse(540, 1000, 280, 80), 20), 'sun', 0.35, tooth=0)
    S.save('wa_bible')


def sunrise_sea():
    """the sun rising out of a calm sea, a long golden path of light on the water, rocks on the shore"""
    S = Shot(8509); p = S.p
    dusk(S, 1000, cols=('periwinkle', 'lavender', 'peach'), low=('butter', 'apricot', 'sun'))
    p.glow(540, 990, 460, colours=('glow', 'sun', 'butter'), strength=1.8, density=1.1)
    sun = p.ellipse(540, 1000, 110, 110) * (p.YY < 1000); erase(S, sun); p.form(sun, ('sun', 'butter', 'lemon'), 0, LIGHT, density=1.2, seed=S.sd())
    sea = (p.YY >= 1000).astype(np.float32)
    p.form(sea, ('sky_pale', 'powder', 'lavender', 'periwinkle'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    p.lift(blur(p.poly([(470, 1000), (610, 1000), (820, 1920), (260, 1920)]), 40), 'sun', 0.55, tooth=0)
    for y in range(1020, 1920, 38):
        w_ = 60 + (y - 1000) * 0.3
        p.line([(540 - w_, y), (540 + w_, y)], 'lemon', 2.6, 0.7, alpha=0.6)
    for (x, y, rx, ry, sd) in ((120, 1820, 200, 120, 3), (950, 1850, 220, 110, 5)):
        rk = p.blob(x, y, rx, ry, 0.15, seed=sd); erase(S, rk); p.form(rk, ('slate', 'umber', 'sepia', 'warmgrey'), 30, LIGHT, density=1.6, seed=S.sd())
    S.save('sunrise_sea')


def phone_reader():
    """today: a young person sitting by a big window in the morning, reading on a phone held in both hands, seen from behind, a city outside"""
    S = Shot(8510); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['sand', 'tan', 'pebble', 'warmgrey'], (60, 140), (1.8, 2.5), 1.6, 0.7, seed=S.sd())
    win = p.rect(120, 220, 960, 1250); erase(S, win)
    sky_m = win * (p.YY < 900)
    p.form(sky_m, ('sky_pale', 'butter', 'powder', 'peach'), 0, LIGHT, density=1.1, seed=S.sd())
    p.glow(700, 700, 420, colours=('glow', 'sun', 'butter'), strength=1.4, density=1.0)
    for (x0, x1, top, c) in ((120, 260, 760, 'periwinkle'), (260, 420, 640, 'lavender'), (420, 560, 820, 'powder'), (560, 700, 700, 'mauve'), (700, 860, 780, 'periwinkle'), (860, 960, 680, 'lavender')):
        b = p.rect(x0, top, x1, 1250) * win; p.form(b, (c, 'slate', 'stone'), 90, LIGHT, density=1.3, seed=S.sd())
        for x in range(int(x0) + 20, int(x1) - 20, 34):
            for y in range(int(top) + 30, 1220, 60): p.lift(p.rect(x, y, x + 14, y + 24) * win, 'butter', 0.5, tooth=0)
    fr = np.clip(p.rect(110, 210, 970, 240) + p.rect(110, 1240, 970, 1270) + p.rect(110, 210, 140, 1270) + p.rect(940, 210, 970, 1270) + p.rect(525, 210, 555, 1270), 0, 1)
    erase(S, fr); p.form(fr, ('white', 'ivory', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd())
    sill = p.rect(60, 1270, 1020, 1330); erase(S, sill); p.form(sill, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    fl = (p.YY >= 1330).astype(np.float32); p.form(fl, ('tan', 'sand', 'sienna', 'umber'), 0, LIGHT, length=(80, 160), density=1.3, seed=S.sd())
    p.glow(560, 1350, 120, colours=('sky_pale', 'white', 'powder'), strength=0.9, density=1.0)
    figure(S, 540, 2010, 560, coat=('coral', 'peach', 'rose', 'terracotta'), hair=('hair', 'umber', 'sepia'), back=True, up=-0.3)
    plant = p.blob(900, 1500, 90, 140, 0.25, seed=9); erase(S, plant); p.form(plant, ('leaf', 'grass', 'moss', 'forest'), 80, LIGHT, density=1.5, seed=S.sd())
    pot = p.rect(850, 1600, 950, 1720); erase(S, pot); p.form(pot, ('terracotta', 'brick', 'sienna'), 90, LIGHT, density=1.5, seed=S.sd())
    S.save('phone_reader')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
