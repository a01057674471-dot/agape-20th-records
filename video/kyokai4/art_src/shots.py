"""「教会の2000年」第4回「プロテスタントは、なぜ生まれたのか」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
k3 = _load('k3_shots', '../../kyokai3/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k2, k1 = k3.k2, k3.k1
n2, n4 = k1.n2, k1.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD, STONEC = n2.HAIRD, n2.CROWD, n2.WOOD, k2.STONEC
_arch, _basilica, _domed = k2._arch, k2._basilica, k3._domed
HABIT = ('brown', 'umber', 'sepia', 'tan')


def _steeple(S, x, base, s):
    """a plain white chapel with a tall pointed steeple"""
    p = S.p
    X = lambda v: x + v * s; Y = lambda v: base + v * s
    body = p.rect(X(-200), Y(-300), X(200), Y(0)); erase(S, body)
    p.form(body, ('white', 'ivory', 'cream', 'pebble'), 90, LIGHT, density=1.3, seed=S.sd()); p.edge(body, 'umber', density=0.7, alpha=0.7)
    rf = p.poly([(X(-230), Y(-300)), (X(0), Y(-430)), (X(230), Y(-300))]); erase(S, rf)
    p.form(rf, ('slate', 'indigo', 'stone'), 20, LIGHT, density=1.5, seed=S.sd()); p.edge(rf, 'sepia', density=0.8, alpha=0.8)
    tw = p.rect(X(-60), Y(-560), X(60), Y(-300)); erase(S, tw)
    p.form(tw, ('white', 'ivory', 'cream'), 90, LIGHT, density=1.3, seed=S.sd()); p.edge(tw, 'umber', density=0.7, alpha=0.7)
    sp_ = p.poly([(X(-70), Y(-560)), (X(0), Y(-820)), (X(70), Y(-560))]); erase(S, sp_)
    p.form(sp_, ('slate', 'indigo', 'stone'), 90, LIGHT, density=1.5, seed=S.sd()); p.edge(sp_, 'sepia', density=0.8, alpha=0.8)
    cr = np.clip(p.rect(X(-4), Y(-900), X(4), Y(-815)) + p.rect(X(-22), Y(-880), X(22), Y(-872)), 0, 1)
    p.form(cr, ('gold', 'ochre', 'amber'), 90, LIGHT, density=1.6, seed=S.sd())
    p.form(_arch(p, X(-30), X(30), Y(-480), Y(-420)), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    for q in (-130, 130):
        p.form(_arch(p, X(q - 30), X(q + 30), Y(-220), Y(-110)), ('sky_pale', 'powder', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
    p.form(_arch(p, X(-50), X(50), Y(-140), Y(0)), ('sienna', 'brown', 'umber'), 90, LIGHT, density=1.6, seed=S.sd())


def three_churches():
    """three roads from one starting point, each leading to a different church on the horizon: a basilica, a domed church, a steepled chapel"""
    S = Shot(8401); p = S.p
    sky(S, 1050, (540, 600, 340))
    ridge(S, np.linspace(0, 1080, 6), [1020, 990, 1000, 980, 1000, 1020], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 1050, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=40)
    road = np.clip(p.poly([(470, 1920), (610, 1920), (590, 1500), (490, 1500)]) +
                   p.poly([(490, 1510), (590, 1510), (230, 1080), (160, 1080)]) +
                   p.poly([(500, 1510), (580, 1510), (570, 1080), (510, 1080)]) +
                   p.poly([(490, 1510), (590, 1510), (920, 1080), (850, 1080)]), 0, 1)
    erase(S, road); p.form(road, ('sand', 'tan', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    _basilica(S, 190, 1080, 0.3)
    _domed(S, 540, 1080, 0.36)
    _steeple(S, 890, 1080, 0.42)
    figure(S, 540, 1760, 380, coat=CROWD[4], hair=HAIRD, back=True)
    S.save('three_churches')


def latin_book():
    """inside an old church: a huge open book chained to a tall lectern, a few people standing before it, puzzled"""
    S = Shot(8402); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['stone', 'warmgrey', 'tan', 'sepia'], (60, 140), (1.8, 2.5), 1.7, 0.74, seed=S.sd())
    w_ = _arch(p, 420, 660, 420, 820); erase(S, w_)
    p.form(w_, ('sun', 'butter', 'sky_pale'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(w_, 'umber', density=0.8, alpha=0.8)
    p.line([(540, 300), (540, 820)], 'umber', 5, 0.7, alpha=0.8); p.line([(420, 600), (660, 600)], 'umber', 5, 0.7, alpha=0.8)
    p.glow(540, 700, 400, strength=1.1, density=1.0)
    fl = (p.YY >= 1350).astype(np.float32)
    p.form(fl, ('stone', 'pebble', 'warmgrey', 'umber'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    post = p.rect(515, 1000, 565, 1350); erase(S, post); p.form(post, WOOD, 90, LIGHT, density=1.5, seed=S.sd())
    base = p.rect(440, 1320, 640, 1360); erase(S, base); p.form(base, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    desk = p.poly([(330, 1010), (750, 1010), (700, 940), (380, 940)]); erase(S, desk); p.form(desk, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    book = p.poly([(350, 950), (540, 930), (730, 950), (720, 830), (540, 810), (360, 830)]); erase(S, book)
    p.form(book, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(book, 'umber', density=0.9, alpha=0.85)
    p.line([(540, 810), (540, 930)], 'umber', 3, 0.7, alpha=0.8)
    for k in range(7):
        y = 845 + k * 13
        p.line([(380, y + 4), (525, y - 6)], 'warmgrey', 1.8, 0.6, alpha=0.45)
        p.line([(555, y - 6), (700, y + 4)], 'warmgrey', 1.8, 0.6, alpha=0.45)
    for q in range(9):
        cx = 720 + q * 14; cy = 980 + q * 26
        p.line([(cx - 6, cy), (cx + 6, cy + 12)], 'slate', 4, 0.7, alpha=0.85)
    for (x, y, hh, c) in ((300, 1640, 420, 0), (560, 1700, 450, 2), (800, 1630, 410, 5)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, up=0.3)
    S.save('latin_book')


def monk_cell():
    """night in a bare monastery cell: one candle on a small table, a monk in a brown habit standing with head bowed, from behind"""
    S = Shot(8403); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['umber', 'sepia', 'slate', 'indigo'], (60, 140), (1.8, 2.5), 1.9, 0.82, seed=S.sd())
    w_ = _arch(p, 700, 820, 500, 720); erase(S, w_)
    p.form(w_, ('indigo', 'violet', 'slate'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(w_, 'sepia', density=0.8, alpha=0.8)
    p.lift(p.ellipse(780, 560, 14, 14), 'sun', 0.8, tooth=0)
    p.form((p.YY >= 1350).astype(np.float32), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    tb = p.rect(200, 1080, 460, 1110); erase(S, tb); p.form(tb, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    for x in (220, 440):
        lg = p.rect(x - 8, 1110, x + 8, 1360); erase(S, lg); p.form(lg, WOOD, 90, LIGHT, density=1.5, seed=S.sd())
    cd = p.rect(320, 990, 344, 1080); erase(S, cd); p.form(cd, ('cream', 'ivory', 'sand'), 90, LIGHT, density=1.3, seed=S.sd())
    p.lift(p.blob(332, 970, 9, 20, 0.05, seed=5), 'butter', 1.0, tooth=0)
    p.glow(332, 960, 360, colours=('lantern', 'glow', 'apricot'), strength=1.4, density=1.1)
    figure(S, 600, 1600, 560, coat=HABIT, hair=('stone', 'pebble', 'warmgrey'), back=True, up=-0.8)
    S.save('monk_cell')


def open_book_dawn():
    """a desk by a window at dawn, an open book lit by the first light, a quill and an unlit candle beside it"""
    S = Shot(8404); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.7, 0.74, seed=S.sd())
    w_ = _arch(p, 300, 780, 520, 1000); erase(S, w_)
    p.form(w_, ('sun', 'butter', 'apricot', 'sky_pale'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(w_, 'umber', density=0.9, alpha=0.85)
    p.line([(540, 300), (540, 1000)], 'umber', 6, 0.7, alpha=0.8); p.line([(300, 760), (780, 760)], 'umber', 6, 0.7, alpha=0.8)
    p.glow(540, 760, 520, colours=('glow', 'sun', 'butter'), strength=1.5, density=1.1)
    desk = p.rect(0, 1100, 1080, 1920); erase(S, desk); p.form(desk, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd())
    ray = p.poly([(300, 1000), (780, 1000), (980, 1500), (100, 1500)]); p.lift(blur(ray, 30), 'sun', 0.35, tooth=0)
    book = p.poly([(250, 1330), (540, 1300), (830, 1330), (800, 1170), (540, 1150), (280, 1170)]); erase(S, book)
    p.form(book, ('cream', 'ivory', 'white'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(book, 'umber', density=0.9, alpha=0.85)
    p.line([(540, 1150), (540, 1300)], 'umber', 3, 0.7, alpha=0.8)
    for k in range(8):
        y = 1185 + k * 14
        p.line([(290, y + 5), (520, y - 6)], 'warmgrey', 1.8, 0.6, alpha=0.45)
        p.line([(560, y - 6), (790, y + 5)], 'warmgrey', 1.8, 0.6, alpha=0.45)
    p.lift(blur(p.ellipse(540, 1240, 260, 70), 20), 'sun', 0.35, tooth=0)
    p.line([(880, 1350), (980, 1150)], 'sepia', 3, 0.7, alpha=0.85)
    qu = p.blob(960, 1180, 18, 50, 0.1, seed=3, rot=0.45); erase(S, qu); p.form(qu, ('white', 'cream', 'pebble'), 60, LIGHT, density=1.3, seed=S.sd())
    cd = p.rect(140, 1180, 170, 1300); erase(S, cd); p.form(cd, ('cream', 'ivory', 'sand'), 90, LIGHT, density=1.3, seed=S.sd())
    S.save('open_book_dawn')


def indulgence_square():
    """a busy town square seen from a distance: a cloth-covered table with a chest on it, an official behind it, a line of people waiting"""
    S = Shot(8405); p = S.p
    sky(S, 760, (820, 480, 300))
    for (x0, x1, top, roof) in ((-10, 300, 600, 'brick'), (780, 1090, 620, 'terracotta'), (300, 780, 680, 'sienna')):
        wall = p.rect(x0, top, x1, 1150); erase(S, wall)
        p.form(wall, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.7, alpha=0.7)
        rf = p.poly([(x0 - 20, top), ((x0 + x1) / 2, top - 120), (x1 + 20, top)]); erase(S, rf)
        p.form(rf, (roof, 'sienna', 'brick'), 20, LIGHT, density=1.5, seed=S.sd()); p.edge(rf, 'sepia', density=0.8, alpha=0.8)
        for x in range(int(x0) + 60, int(x1) - 30, 110):
            for y in (top + 80, top + 260):
                p.form(_arch(p, x - 22, x + 22, y, y + 70), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    sq = (p.YY >= 1150).astype(np.float32)
    p.form(sq, ('sand', 'pebble', 'ochre', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    figure(S, 700, 1260, 230, coat=('vermilion', 'red', 'brick', 'sienna'), hair=HAIRD, back=False)
    tb = p.rect(560, 1220, 860, 1330); erase(S, tb)
    p.form(tb, ('vermilion', 'red', 'brick', 'coral'), 90, LIGHT, density=1.5, seed=S.sd()); p.edge(tb, 'sepia', density=0.8, alpha=0.8)
    ch = p.rect(650, 1170, 750, 1225); erase(S, ch); p.form(ch, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(ch, 'sepia', density=0.8, alpha=0.8)
    p.line([(650, 1190), (750, 1190)], 'gold', 4, 0.7, alpha=0.9)
    for j, (x, y, hh) in enumerate(((470, 1400, 250), (380, 1470, 280), (290, 1550, 310), (200, 1640, 340), (110, 1740, 370))):
        figure(S, x, y, hh, coat=CROWD[j % 6], hair=HAIRD, back=True)
    S.save('indulgence_square')


def printing_press():
    """a wooden printing press in a workshop, freshly printed sheets fluttering up into the air (no lettering)"""
    S = Shot(8406); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'ochre'], (60, 140), (1.8, 2.5), 1.7, 0.72, seed=S.sd())
    p.glow(540, 600, 520, strength=1.1, density=1.0)
    p.form((p.YY >= 1450).astype(np.float32), ('sienna', 'umber', 'tan', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    fr = np.clip(p.rect(300, 700, 360, 1460) + p.rect(720, 700, 780, 1460) + p.rect(270, 660, 810, 740) + p.rect(300, 1000, 780, 1050), 0, 1)
    erase(S, fr); p.form(fr, WOOD, 90, LIGHT, density=1.6, seed=S.sd()); p.edge(fr, 'sepia', density=0.9, alpha=0.85)
    sc = p.rect(525, 740, 555, 900); erase(S, sc); p.form(sc, ('stone', 'warmgrey', 'slate'), 90, LIGHT, density=1.5, seed=S.sd())
    for y in range(750, 900, 18): p.line([(525, y), (555, y + 8)], 'sepia', 2, 0.7, alpha=0.7)
    hb = p.tube([(540, 820), (700, 780)], 14, 12); erase(S, hb); p.form(hb, WOOD, 0, LIGHT, density=1.5, seed=S.sd())
    pl = p.rect(400, 900, 680, 960); erase(S, pl); p.form(pl, WOOD, 0, LIGHT, density=1.6, seed=S.sd()); p.edge(pl, 'sepia', density=0.8, alpha=0.8)
    bed = p.rect(360, 1180, 720, 1220); erase(S, bed); p.form(bed, ('stone', 'warmgrey', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    pg = p.rect(410, 1150, 670, 1185); erase(S, pg); p.form(pg, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.2, seed=S.sd())
    rr = np.random.default_rng(6)
    for q in range(16):
        x, y = rr.uniform(120, 960), rr.uniform(200, 1000); a = rr.uniform(-0.6, 0.6); w, h = rr.uniform(70, 120), rr.uniform(90, 150)
        c, s_ = np.cos(a), np.sin(a)
        pts = [(x + c * dx - s_ * dy, y + s_ * dx + c * dy) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
        sh = p.poly(pts); erase(S, sh); p.form(sh, ('white', 'cream', 'ivory'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(sh, 'umber', density=0.7, alpha=0.6)
        for k in range(4):
            yy = -h / 2 + h * (k + 1.2) / 5.5
            p.line([(x + c * (-w * 0.35) - s_ * yy, y + s_ * (-w * 0.35) + c * yy), (x + c * (w * 0.35) - s_ * yy, y + s_ * (w * 0.35) + c * yy)], 'warmgrey', 1.6, 0.6, alpha=0.4)
    figure(S, 900, 1680, 460, coat=('olive', 'moss', 'sage', 'pine'), hair=HAIRD, back=True, up=0.6)
    S.save('printing_press')


def family_bible():
    """evening at home: a family gathered close at a table, an open book under the lamp, seen from behind"""
    S = Shot(8407); p = S.p
    wall = (p.YY < 1150).astype(np.float32)
    p.hatch(wall, p.flow(2, 4, 500), ['tan', 'sienna', 'umber', 'sepia'], (60, 140), (1.8, 2.5), 1.8, 0.76, seed=S.sd())
    w_ = p.rect(700, 360, 900, 620); erase(S, w_)
    p.form(w_, ('indigo', 'violet', 'periwinkle'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(w_, 'umber', density=0.9, alpha=0.8)
    p.form((p.YY >= 1150).astype(np.float32), ('sienna', 'brown', 'umber', 'sepia'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    p.glow(540, 1000, 560, strength=1.4, density=1.1)
    tb = p.poly([(160, 1180), (920, 1180), (860, 1060), (220, 1060)]); erase(S, tb)
    p.form(tb, WOOD, 0, LIGHT, length=(80, 160), density=1.5, warm='butter', seed=S.sd()); p.edge(tb, 'sepia', density=0.8, alpha=0.8)
    book = p.poly([(400, 1130), (540, 1115), (680, 1130), (665, 1075), (540, 1060), (415, 1075)]); erase(S, book)
    p.form(book, ('cream', 'ivory', 'white'), 0, LIGHT, density=1.2, seed=S.sd()); p.edge(book, 'umber', density=0.9, alpha=0.85)
    p.line([(540, 1060), (540, 1115)], 'umber', 3, 0.7, alpha=0.8)
    n4.lamp(S, 760, 1090, 1.1)
    for (x, y, hh, c) in ((240, 1560, 470, 1), (440, 1600, 380, 4), (640, 1610, 330, 3), (850, 1560, 480, 2)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD if c != 3 else ('hair_light', 'hair', 'umber'), back=True, up=-0.2)
    S.save('family_bible')


def rest_traveller():
    """a traveller resting in the shade of a big tree on a sunny hill path, a heavy bundle set down on the ground beside him"""
    S = Shot(8408); p = S.p
    sky(S, 900, (760, 520, 320))
    ridge(S, np.linspace(0, 1080, 6), [880, 850, 870, 840, 860, 880], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 900, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=60)
    path = p.poly([(620, 900), (680, 900), (900, 1920), (420, 1920)]); erase(S, path)
    p.form(path, ('sand', 'tan', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    p.tree(260, 1360, 760, 300, colours=('leaf', 'grass', 'moss', 'forest'), seed=11)
    p.lift(blur(p.ellipse(280, 1400, 300, 70), 20), 'slate', 0.25, tooth=0)
    bd = p.blob(470, 1420, 95, 70, 0.12, seed=7); erase(S, bd)
    p.form(bd, ('tan', 'sand', 'ochre', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bd, 'sepia', density=0.9, alpha=0.85)
    p.line([(390, 1400), (550, 1440)], 'sepia', 4, 0.7, alpha=0.8); p.line([(470, 1350), (470, 1490)], 'sepia', 4, 0.7, alpha=0.8)
    figure(S, 330, 1480, 330, coat=CROWD[0], hair=HAIRD, back=True, up=0.6)
    p.glow(700, 700, 300, strength=0.8, density=0.9)
    S.save('rest_traveller')


def ship_dawn():
    """a small sailing ship far out on a calm sea at dawn, heading toward the rising sun"""
    S = Shot(8409); p = S.p
    dusk(S, 1050, cols=('lavender', 'periwinkle', 'mauve'), low=('butter', 'apricot', 'peach'))
    p.glow(760, 1030, 380, colours=('glow', 'sun', 'butter'), strength=1.5, density=1.1)
    sea = (p.YY >= 1050).astype(np.float32)
    p.form(sea, ('sky_pale', 'powder', 'cornflower', 'lavender'), 0, LIGHT, length=(80, 180), density=1.3, seed=S.sd())
    for y in range(1080, 1920, 46): p.line([(80 + (y * 7) % 300, y), (360 + (y * 7) % 300, y)], 'sun', 2.4, 0.7, alpha=0.55)
    p.lift(blur(p.poly([(700, 1050), (820, 1050), (980, 1920), (540, 1920)]), 30), 'sun', 0.4, tooth=0)
    hull = p.poly([(300, 1160), (560, 1160), (530, 1210), (330, 1210)]); erase(S, hull)
    p.form(hull, ('umber', 'sepia', 'brown'), 0, LIGHT, density=1.6, seed=S.sd())
    for (x, top, w_) in ((400, 930, 90), (480, 970, 70)):
        p.line([(x, 1160), (x, top)], 'sepia', 4, 0.75, alpha=0.9)
        sl = p.poly([(x - w_ / 2, top + 30), (x + w_ / 2, top + 30), (x + w_ / 2 + 8, top + 170), (x - w_ / 2 - 8, top + 170)])
        erase(S, sl); p.form(sl, ('cream', 'ivory', 'sand'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(sl, 'umber', density=0.8, alpha=0.8)
    S.save('ship_dawn')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
