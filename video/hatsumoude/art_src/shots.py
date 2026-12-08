"""「初詣、だれに祈りますか?」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
h = _load('h_shots', '../../handle/art_src/shots.py')
hj = _load('hj_shots', '../../hajimemashite/art_src/shots.py')
z = _load('z_shots', '../../zenaku1/art_src/shots.py')
k = h.k
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
erase, figure, sky, ground, ridge, RIDGES, SKIN4 = k.erase, k.figure, k.sky, k.ground, k.ridge, k.RIDGES, h.SKIN4
COAT, HAIR = hj.SANGHEE, hj.HAIR
HAIRD = ('hair', 'umber', 'sepia')
SNOW = ('white', 'cream', 'powder', 'sky_pale')
WOOD = ('sienna', 'brown', 'umber', 'sepia')
WINTER = [('slate', 'indigo', 'umber', 'sepia'), ('terracotta', 'brick', 'sienna', 'umber'), ('cornflower', 'denim', 'indigo', 'slate'),
          ('stone', 'warmgrey', 'slate', 'umber'), ('rose', 'coral', 'brick', 'sienna'), ('sand', 'tan', 'sienna', 'brown')]
gassho = None


def _gassho():
    global gassho
    if gassho is None: gassho = _load('a_shots', '../../arigatou/art_src/shots.py').gassho
    return gassho


def snowfield(S, y0, flowers=False):
    p = S.p
    g = (p.YY > y0).astype(np.float32)
    p.form(g, SNOW, p.flow(-4, 10), LIGHT, length=(40, 90), density=1.1, warm='butter', cool='lavender', seed=S.sd())
    p.hatch(g * p.value(0.0, 1.0, y0, 1920), p.flow(-4, 8), ['lavender', 'powder'], (40, 100), (1.6, 2.2), 0.6, 0.5, alpha=0.4, seed=S.sd())


def snow_sunrise():
    """新しい年: the first sunrise of the new year over a quiet Japanese town, rooftops dusted with snow"""
    S = Shot(4301); p = S.p
    sky(S, 1150, (540, 1000, 480))
    p.glow(540, 1000, 520, strength=1.6, density=1.3)
    p.lift(p.ellipse(540, 1010, 110, 110), 'sun', 0.8)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [1000, 960, 1010, 950, 990, 1010, 970], RIDGES[0], mist=0.6)
    rr = np.random.default_rng(3)
    rows = [(1130, 80, 0.8), (1250, 110, 1.0), (1400, 140, 1.2)]
    for (yb, wbase, sc) in rows:
        x = -40 + rr.uniform(0, 60)
        while x < 1080:
            w_ = wbase * rr.uniform(0.9, 1.3); hh = w_ * 0.6
            wall = [('cream', 'ivory', 'sand', 'tan'), ('sand', 'tan', 'sienna', 'brown'), ('ivory', 'cream', 'apricot', 'tan')][int(rr.integers(3))]
            roof = [('slate', 'indigo', 'umber', 'sepia'), ('stone', 'warmgrey', 'slate', 'umber'), ('brick', 'sienna', 'umber', 'sepia')][int(rr.integers(3))]
            p.cottage(x, yb, w_, hh, wall, roof, light=LIGHT, glow=0.5, chimney=None, seed=S.sd())
            rw = w_ * 1.15; rt = yb - hh - w_ * 0.75 * 0.5
            p.lift(blur(p.poly([(x - w_ * 0.08, yb - hh), (x + w_ / 2, yb - hh - w_ * 0.42), (x + w_ * 1.08, yb - hh), (x + w_ / 2, yb - hh - w_ * 0.25)]), 3), 'white', 0.75, tooth=0)
            x += w_ + rr.uniform(20, 60)
    snowfield(S, 1480)
    for (x, y) in ((360, 640), (400, 670), (720, 600)):
        p.line(curve([(x - 20, y), (x - 8, y - 10), (x, y - 2), (x + 8, y - 10), (x + 20, y)], 12), 'sepia', 2.6, 0.8, alpha=0.8)
    S.save('snow_sunrise')


def path_walk():
    """たくさんの人が: many people in winter coats walking together along a stone path toward a distant hill at dawn, from behind"""
    S = Shot(4302); p = S.p
    sky(S, 1000, (600, 760, 420))
    p.glow(600, 780, 420, strength=1.4, density=1.2)
    hill = p.below([0, 300, 600, 900, 1080], [1000, 900, 840, 900, 980])
    hill = hill * (p.YY < 1000)
    p.form(hill, ('sage', 'moss', 'pine', 'forest'), p.flow(-6, 10), LIGHT, length=(30, 70), density=1.3, warm='butter', seed=S.sd())
    for x in (380, 470, 760, 850):
        p.tree(x, 900 + abs(x - 600) * 0.15, 120, 50, colours=('pine', 'forest', 'moss', 'sage'), clumps=5, seed=S.sd())
    snowfield(S, 1000)
    path = p.poly([(570, 860), (630, 860), (900, 1920), (200, 1920)])
    p.form(path * (p.YY > 860), ('cream', 'sand', 'pebble', 'stone'), 0, LIGHT, length=(30, 60), density=1.3, seed=S.sd())
    for yy in np.arange(900, 1920, 70):
        f_ = (yy - 860) / 1060; xl, xr = 570 - 370 * f_, 630 + 270 * f_
        p.line([(xl, yy), (xr, yy)], 'warmgrey', 2.0 + 2 * f_, 0.6, alpha=0.5)
    rr = np.random.default_rng(6)
    people = []
    for j in range(11):
        f_ = 0.08 + j * 0.06 + rr.uniform(-0.02, 0.02)
        y = 900 + 1060 * f_ ** 1.1 * 0.62; xc = 600 + (rr.uniform(-1, 1)) * (40 + 240 * f_)
        hgt = 70 + 380 * f_
        people.append((y, xc, hgt, j))
    for (y, xc, hgt, j) in sorted(people):
        figure(S, xc, y, hgt, coat=WINTER[j % 6], hair=HAIRD if j % 3 else ('hair_light', 'hair', 'umber'), back=True, walk=0.4, legs=('slate', 'umber', 'sepia'))
    S.save('path_walk')


def steam_train():
    """明治、鉄道の開通: an old steam train crossing a stone bridge over a winter river, soft smoke, nostalgic"""
    S = Shot(4303); p = S.p
    sky(S, 1100, (820, 380, 360))
    p.glow(820, 380, 360, strength=1.0, density=0.9)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [960, 900, 940, 880, 930, 960, 910], RIDGES[0], mist=0.6)
    snowfield(S, 1000)
    riv = p.rect(0, 1080, 1080, 1260)
    p.form(riv, ('powder', 'sky_pale', 'cornflower', 'slate'), 0, LIGHT, length=(60, 140), density=1.2, seed=S.sd())
    br = p.rect(0, 960, 1080, 1010)
    for x in (180, 540, 900):
        br = np.clip(br + p.rect(x - 50, 1000, x + 50, 1200), 0, 1)
    erase(S, br); p.form(br, ('stone', 'warmgrey', 'sand', 'pebble'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(br, 'sepia', density=0.7, alpha=0.7)
    for x in (360, 720):
        p.line(curve([(x - 130, 1010), (x, 1080), (x + 130, 1010)], 30), 'warmgrey', 4, 0.7, alpha=0.7)
    yb = 960
    loco = np.clip(p.rect(560, yb - 150, 800, yb - 30) + p.rect(760, yb - 230, 880, yb - 30) + p.rect(600, yb - 215, 640, yb - 150) + p.ellipse(800, yb - 90, 40, 60) * 0, 0, 1)
    cab_roof = p.rect(745, yb - 250, 895, yb - 225)
    cars = [p.rect(150, yb - 180, 360, yb - 30), p.rect(370, yb - 180, 545, yb - 30)]
    mm = np.clip(loco + cab_roof + cars[0] + cars[1], 0, 1)
    erase(S, mm)
    p.form(loco, ('umber', 'sepia', 'slate', 'indigo'), 0, LIGHT, density=1.6, seed=S.sd())
    p.form(cab_roof, ('brick', 'sienna', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
    p.form(p.rect(560, yb - 60, 800, yb - 45), ('brick', 'vermilion', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    for c in cars:
        p.form(c, ('sienna', 'brick', 'brown', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
    for (x0, x1) in ((150, 360), (370, 545)):
        for xw in np.arange(x0 + 20, x1 - 40, 46):
            p.lift(p.rect(xw, yb - 160, xw + 30, yb - 120), 'butter', 0.85, tooth=0)
    p.lift(p.rect(780, yb - 210, 860, yb - 160), 'butter', 0.8, tooth=0)
    for x in (200, 310, 420, 500, 600, 680, 760, 840):
        wh = p.ellipse(x, yb - 22, 26, 26); erase(S, wh); p.form(wh, ('slate', 'umber', 'sepia'), 0, LIGHT, density=1.6, seed=S.sd())
    p.edge(mm, 'sepia', density=0.8, alpha=0.75)
    rr = np.random.default_rng(9)
    for j in range(9):                                                    # smoke
        x, y, r = 620 - j * 60 + rr.uniform(-10, 10), yb - 260 - j * 22, 40 + j * 9
        p.lift(blur(p.blob(x, y, r, r * 0.7, 0.2, seed=j), 6), 'white', 0.75 - j * 0.05, tooth=0)
    S.save('steam_train')


def plaques():
    """家族が元気で: small blank wooden wish plaques hanging on strings, swaying in the winter breeze, warm light"""
    S = Shot(4304); p = S.p
    bg = np.ones((H, W), np.float32)
    p.hatch(bg, p.flow(-10, 10), ['cream', 'apricot', 'sand', 'butter'], (60, 140), (1.8, 2.5), 1.5, 0.6, seed=S.sd())
    p.glow(820, 300, 520, strength=1.3, density=1.1)
    rr = np.random.default_rng(4)
    for row, y0 in enumerate((560, 820, 1080)):
        p.line(curve([(0, y0 - 20), (540, y0 + 10), (1080, y0 - 20)], 40), 'brick', 3.5, 0.8, alpha=0.85)
        for j in range(6):
            x = 90 + j * 180 + rr.uniform(-15, 15) + (row % 2) * 60
            if x > 1040: continue
            ang = rr.uniform(-10, 10); w_, hh = 130, 100
            yt = y0 + 40
            pts = [(x - w_ / 2, yt + 20), (x, yt - 10), (x + w_ / 2, yt + 20), (x + w_ / 2, yt + hh), (x - w_ / 2, yt + hh)]
            c, s_ = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            pts = [(x + (px - x) * c - (py - y0) * s_, y0 + (px - x) * s_ + (py - y0) * c) for px, py in pts]
            pl = p.poly(pts); erase(S, pl)
            p.form(pl, ('sand', 'tan', 'ochre', 'sienna'), 90, LIGHT, length=(20, 40), density=1.5, warm='butter', seed=S.sd())
            p.edge(pl, 'sienna', density=0.8, alpha=0.75)
            p.line([(x, y0 + 4), (pts[1][0], pts[1][1] + 14)], 'brick', 2.4, 0.8, alpha=0.85)
    S.save('plaques')


def family_pray():
    """手を合わせる、その気持ち: a young family standing with hands gently pressed together, eyes closed, soft winter morning light"""
    S = Shot(4305); p = S.p
    sky(S, 1150, (540, 300, 460))
    p.glow(540, 320, 420, strength=1.1, density=1.0)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [1080, 1030, 1060, 1010, 1050, 1070, 1030], RIDGES[0], mist=0.6)
    snowfield(S, 1150)
    for x in (90, 1000):
        p.tree(x, 1180, 420, 150, colours=('pine', 'forest', 'moss', 'sage'), clumps=6, seed=S.sd())
    specs = [(290, 640, 125, ('slate', 'indigo', 'umber', 'sepia'), 'short', HAIRD), (790, 660, 120, ('rose', 'coral', 'brick', 'sienna'), 'long', HAIR),
             (540, 900, 95, ('butter', 'sun', 'amber', 'ochre'), 'bob', ('hair_light', 'hair', 'umber'))]
    for (x, y, R, coat, hs, hair) in specs:
        m = person(S, x, y, R, coat=coat, hair_style=hs, plan=True); erase(S, m['mask'])
        person(S, x, y, R, coat=coat, hair_style=hs, hair=hair, eyes_closed=True, smile=True)
        if R > 100:
            p.form(np.clip(p.ellipse(x, y + R * 1.8, R * 0.7, R * 0.16) * 0 + p.rect(x - R * 0.9, y + R * 1.45, x + R * 0.9, y + R * 1.75), 0, 1),
                   ('cream', 'ivory', 'stone') if x < 540 else ('white', 'cream', 'powder'), 0, LIGHT, density=1.4, seed=S.sd())   # scarves
        _gassho()(S, x, y + R * 2.2, R / 140)
    S.save('family_pray')


def pray_window():
    """いつでも、どこからでも: a young woman praying quietly by the window of her small room, steam rising from a mug, morning light"""
    S = Shot(4306); p = S.p
    ARMS = [[(400, 1010), (390, 1100), (480, 1130)], [(620, 1010), (630, 1100), (540, 1130)]]
    w = person(S, 510, 760, 150, coat=('powder', 'cornflower', 'slate', 'indigo'), hair_style='long', plan=True, arms=ARMS)
    tbl = p.rect(0, 1180, 1080, 1920)
    hj.room(S, np.clip(w['mask'] + tbl, 0, 1), win_box=(620, 140, 1010, 640))
    p.form(tbl, ('sand', 'tan', 'sienna', 'brown'), 0, LIGHT, length=(60, 140), density=1.4, warm='butter', seed=S.sd())
    p.line([(0, 1180), (1080, 1180)], 'sienna', 4, 0.8, alpha=0.8)
    erase(S, w['mask'])
    person(S, 510, 760, 150, coat=('powder', 'cornflower', 'slate', 'indigo'), hair_style='long', hair=HAIR, arms=ARMS, hands=False, eyes_closed=True, smile=True)
    _gassho()(S, 510, 1080, 1.0)
    mug = p.poly(curve([(780, 1020), (900, 1020), (895, 1170), (785, 1170)], 20))
    hdl = p.tube(curve([(900, 1050), (950, 1070), (945, 1120), (898, 1140)], 16), 12, 12) * (1 - mug)
    erase(S, np.clip(mug + hdl, 0, 1))
    p.form(np.clip(mug + hdl, 0, 1), ('coral', 'terracotta', 'brick', 'sienna'), 90, LIGHT, density=1.5, warm='butter', seed=S.sd())
    p.form(p.ellipse(840, 1022, 60, 12), ('sienna', 'brown', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
    p.edge(np.clip(mug + hdl, 0, 1), 'sepia', density=0.8, alpha=0.7)
    paths = [curve([(x, 1000), (x - 16, 940), (x + 14, 880), (x - 6, 820)], 30) for x in (820, 850, 878)]
    p.strokes(paths, 'white', width=7.0, pressure=0.55, opacity=0.8, alpha=0.55)
    p.glow(430, 600, 300, strength=0.5, density=0.6)
    S.save('pray_window')


def footprints():
    """だれと一緒に歩くか: two pairs of footprints in fresh snow walking side by side along a path toward the sunrise"""
    S = Shot(4307); p = S.p
    sky(S, 900, (540, 860, 460))
    p.glow(540, 860, 520, strength=1.5, density=1.2)
    p.lift(p.ellipse(540, 880, 90, 90), 'sun', 0.8)
    xs = np.linspace(0, 1080, 7)
    ridge(S, xs, [880, 850, 870, 830, 860, 880, 850], RIDGES[0], mist=0.6)
    snowfield(S, 900)
    p.lift(blur(p.poly([(520, 900), (560, 900), (900, 1920), (180, 1920)]), 30), 'butter', 0.35, tooth=0)   # the sunlit track
    for x in (130, 960):
        p.tree(x, 1000, 300, 110, colours=('pine', 'forest', 'moss', 'sage'), clumps=6, seed=S.sd())
    rr = np.random.default_rng(2)
    for (side, sc) in ((-1, 1.0), (1, 0.8)):
        y = 1900; k_ = 0
        while y > 930:
            f_ = (y - 900) / 1020
            xc = 540 + side * (30 + 150 * f_) + (k_ % 2 * 2 - 1) * (10 + 40 * f_) * sc
            rx, ry = (6 + 26 * f_) * sc, (5 + 46 * f_) * sc
            fp = p.ellipse(xc, y, rx, ry)
            p.form(fp, ('lavender', 'powder', 'periwinkle'), 0, LIGHT, density=1.2, seed=S.sd())
            p.form(p.ellipse(xc, y + ry * 1.25, rx * 0.7, ry * 0.4), ('lavender', 'powder', 'periwinkle'), 0, LIGHT, density=1.2, seed=S.sd())
            y -= (14 + 120 * f_) * (0.95 if side < 0 else 1.0); k_ += 1
    S.save('footprints')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
