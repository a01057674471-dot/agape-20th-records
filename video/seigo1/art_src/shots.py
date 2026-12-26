"""「実は聖書から生まれた日本語」 paintings -- generic storybook people, no lettering or numbers. python3 shots.py NAME"""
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
_arch, _jhouse = k4._arch, k5._jhouse


def road_light():
    """a dusty road in open country at noon: a blinding light pours down from the sky onto a traveller fallen on the road, his companions shrinking back"""
    S = Shot(8701); p = S.p
    sky(S, 1000, (540, 250, 300))
    p.glow(540, 300, 700, colours=('white', 'glow', 'sun', 'butter'), strength=2.0, density=1.2)
    ridge(S, np.linspace(0, 1080, 6), [980, 950, 970, 940, 960, 980], ('sand', 'ochre', 'tan', 'sienna'), mist=0.5)
    ground(S, 1000, cols=('sand', 'ochre', 'tan', 'pebble'), flowers=0)
    rd = p.poly([(480, 1000), (600, 1000), (900, 1920), (180, 1920)]); erase(S, rd)
    p.form(rd, ('sand', 'butter', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    beam = p.poly([(400, 0), (680, 0), (760, 1500), (320, 1500)]); p.lift(blur(beam, 50), 'white', 0.55, tooth=0)
    p.lift(blur(beam, 20), 'butter', 0.3, tooth=0)
    body = p.blob(540, 1440, 150, 50, 0.1, seed=3); erase(S, body)
    p.form(body, ('sienna', 'brown', 'umber', 'tan'), 0, LIGHT, density=1.5, seed=S.sd())
    hd = p.ellipse(380, 1415, 42, 40); erase(S, hd); p.form(hd, HAIRD, 0, LIGHT, density=1.5, seed=S.sd())
    p.line([(450, 1420), (330, 1350)], 'sienna', 18, 0.7, alpha=0.95)
    for (x, y, hh, c) in ((200, 1650, 300, 0), (870, 1620, 290, 4)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=False, up=0.8)
    S.save('road_light')


def pigs_pearl():
    """a muddy farmyard: three round pigs sniffing curiously at a single shining pearl lying on the ground"""
    S = Shot(8702); p = S.p
    sky(S, 900, (800, 400, 300))
    ridge(S, np.linspace(0, 1080, 6), [880, 850, 870, 840, 860, 880], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 900, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=30)
    mud = p.blob(540, 1450, 500, 230, 0.15, seed=4); erase(S, mud)
    p.form(mud, ('umber', 'sienna', 'brown', 'tan'), 0, LIGHT, density=1.4, seed=S.sd())
    for x in range(60, 1080, 120):
        p.line([(x, 1000), (x, 1150)], 'sepia', 8, 0.7, alpha=0.85)
    p.line([(0, 1030), (1080, 1030)], 'sepia', 6, 0.7, alpha=0.8); p.line([(0, 1100), (1080, 1100)], 'sepia', 6, 0.7, alpha=0.8)
    PIG = ('pink', 'peach', 'rose', 'cheek')
    for (x, y, s, face) in ((280, 1380, 1.0, 1), (780, 1360, 1.05, -1), (540, 1260, 0.85, 0)):
        bd = p.blob(x, y, 150 * s, 100 * s, 0.06, seed=int(x)); erase(S, bd); p.form(bd, PIG, 0, LIGHT, density=1.4, seed=S.sd()); p.edge(bd, 'rose', density=0.7, alpha=0.6)
        hx = x + face * 150 * s; hy = y + (10 if face else 60) * s
        hd = p.ellipse(hx, hy, 70 * s, 62 * s); erase(S, hd); p.form(hd, PIG, 0, LIGHT, density=1.4, seed=S.sd()); p.edge(hd, 'rose', density=0.7, alpha=0.6)
        sn = p.ellipse(hx + face * 40 * s, hy + 15 * s, 30 * s, 22 * s); erase(S, sn); p.form(sn, ('rose', 'pink', 'coral'), 0, LIGHT, density=1.4, seed=S.sd())
        for dx in (-9, 9): p.lift(p.ellipse(hx + face * 40 * s + dx * s, hy + 15 * s, 5 * s, 6 * s), 'brick', 0.9, tooth=0)
        for dx in (-30, 25): p.lift(p.ellipse(hx + dx * s - face * 10 * s, hy - 15 * s, 7 * s, 7 * s), 'sepia', 1.0, tooth=0)
        for dx in (-30, 30):
            ear = p.poly([(hx + dx * s - 20 * s, hy - 45 * s), (hx + dx * s + 20 * s, hy - 45 * s), (hx + dx * s, hy - 85 * s)]); erase(S, ear); p.form(ear, PIG, 0, LIGHT, density=1.4, seed=S.sd())
        for dx in (-90, -40, 40, 90): p.line([(x + dx * s, y + 80 * s), (x + dx * s, y + 130 * s)], 'rose', 16 * s, 0.7, alpha=0.95)
    pr = p.ellipse(540, 1500, 26, 24); erase(S, pr); p.form(pr, ('white', 'ivory', 'powder', 'lavender'), 0, LIGHT, density=1.2, seed=S.sd())
    p.lift(p.ellipse(532, 1492, 8, 7), 'white', 1.0, tooth=0)
    p.glow(540, 1500, 140, colours=('white', 'glow', 'butter'), strength=1.2, density=1.0)
    S.save('pigs_pearl')


def flute_kids():
    """a sunny market square in an old town: a child playing a little flute, the other children with their backs turned, not dancing"""
    S = Shot(8703); p = S.p
    sky(S, 760, (820, 420, 300))
    for (x0, x1, top, roof) in ((-20, 330, 560, 'terracotta'), (330, 750, 620, 'sienna'), (750, 1100, 560, 'brick')):
        wall = p.rect(x0, top, x1, 1120); erase(S, wall)
        p.form(wall, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(wall, 'umber', density=0.7, alpha=0.7)
        rf = p.rect(x0 - 10, top - 40, x1 + 10, top); erase(S, rf); p.form(rf, (roof, 'sienna', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
        for x in range(int(x0) + 70, int(x1) - 40, 120):
            p.form(_arch(p, x - 28, x + 28, top + 120, top + 220), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    aw = p.poly([(380, 900), (700, 900), (740, 980), (340, 980)]); erase(S, aw); p.form(aw, ('vermilion', 'coral', 'cream'), 0, LIGHT, density=1.5, seed=S.sd())
    sq = (p.YY >= 1120).astype(np.float32)
    p.form(sq, ('sand', 'pebble', 'ochre', 'tan'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    figure(S, 300, 1560, 330, coat=CROWD[1], hair=HAIRD, back=False, up=0.4)
    p.line([(330, 1310), (420, 1270)], 'sienna', 9, 0.7, alpha=0.95)
    for (x, y, hh, c) in ((620, 1560, 290, 2), (760, 1600, 300, 3), (890, 1540, 280, 5), (700, 1720, 320, 0)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True)
    S.save('flute_kids')


def talents():
    """a master in a fine robe handing out money bags to three servants in a courtyard: a big bag, a middle one, a small one"""
    S = Shot(8704); p = S.p
    sky(S, 800, (300, 420, 300))
    wall = p.rect(0, 700, 1080, 1150); erase(S, wall)
    p.form(wall, ('sand', 'ivory', 'tan', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd())
    for x in (200, 540, 880): p.form(_arch(p, x - 90, x + 90, 780, 1150), ('umber', 'sepia', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    fl = (p.YY >= 1150).astype(np.float32); p.form(fl, ('stone', 'pebble', 'sand', 'warmgrey'), 0, LIGHT, length=(60, 140), density=1.3, seed=S.sd())
    figure(S, 280, 1560, 470, coat=('violet', 'mauve', 'lavender', 'indigo'), hair=('stone', 'pebble', 'warmgrey'), back=False, up=0.5)
    for (x, y, hh, c, bag) in ((560, 1560, 360, 0, 70), (740, 1580, 350, 4, 52), (910, 1600, 340, 2, 36)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=False, up=0.3)
        bg = p.blob(x - 50, y - hh * 0.45, bag, bag * 0.85, 0.1, seed=int(x)); erase(S, bg)
        p.form(bg, ('tan', 'ochre', 'sand', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(bg, 'sepia', density=0.9, alpha=0.85)
        p.line([(x - 50 - bag * 0.4, y - hh * 0.45 - bag * 0.7), (x - 50 + bag * 0.4, y - hh * 0.45 - bag * 0.7)], 'sepia', 5, 0.7, alpha=0.9)
    S.save('talents')


def exam_gate():
    """a modern Japanese school on a winter morning: a narrow gate in a wall, a crowd of students in coats and scarves squeezing toward it"""
    S = Shot(8705); p = S.p
    sky(S, 900, (800, 380, 300))
    bl = p.rect(160, 520, 920, 1000); erase(S, bl)
    p.form(bl, ('ivory', 'cream', 'pebble', 'stone'), 90, LIGHT, density=1.3, seed=S.sd()); p.edge(bl, 'umber', density=0.8, alpha=0.8)
    for y in (580, 720, 860):
        for x in range(200, 900, 90):
            w_ = p.rect(x, y, x + 60, y + 90); erase(S, w_); p.form(w_, ('sky_pale', 'powder', 'slate'), 0, LIGHT, density=1.4, seed=S.sd())
    ck = p.ellipse(540, 470, 50, 50); erase(S, ck); p.form(ck, ('white', 'ivory', 'pebble'), 0, LIGHT, density=1.3, seed=S.sd()); p.edge(ck, 'umber', density=0.8, alpha=0.8)
    p.line([(540, 470), (540, 440)], 'sepia', 4, 0.7, alpha=0.9); p.line([(540, 470), (565, 470)], 'sepia', 4, 0.7, alpha=0.9)
    p.tree(90, 1150, 420, 160, colours=('sage', 'moss', 'olive', 'forest'), seed=5)
    wl = np.clip(p.rect(0, 1050, 470, 1250) + p.rect(610, 1050, 1080, 1250), 0, 1); erase(S, wl)
    p.form(wl, ('stone', 'warmgrey', 'pebble', 'slate'), 0, LIGHT, density=1.5, seed=S.sd()); p.edge(wl, 'umber', density=0.8, alpha=0.8)
    for x in (455, 625):
        pl = p.rect(x - 18, 980, x + 18, 1260); erase(S, pl); p.form(pl, ('stone', 'slate', 'warmgrey'), 90, LIGHT, density=1.5, seed=S.sd())
    ground(S, 1250, cols=('pebble', 'stone', 'sand', 'warmgrey'), flowers=0)
    COATS = [('indigo', 'slate', 'ultramarine', 'umber'), ('umber', 'sepia', 'brown', 'tan'), CROWD[1], ('slate', 'stone', 'warmgrey', 'indigo'), CROWD[4]]
    rr = np.random.default_rng(3)
    pos = [(x, y) for y in (1420, 1560, 1700, 1840) for x in np.linspace(140, 940, 6)]
    for j, (x, y) in enumerate(pos):
        x += rr.uniform(-30, 30) + (540 - x) * (1700 - y) / 2000
        figure(S, x, y, 180 + (y - 1300) * 0.55, coat=COATS[j % 5], hair=HAIRD, back=True)
    S.save('exam_gate')


def door_field():
    """dawn over a wide quiet meadow: in the middle stands a single small wooden door, slightly open, warm light pouring out of it"""
    S = Shot(8706); p = S.p
    dusk(S, 1100, cols=('lavender', 'periwinkle', 'mauve'), low=('butter', 'apricot', 'peach'))
    ridge(S, np.linspace(0, 1080, 6), [1080, 1050, 1070, 1040, 1060, 1080], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 1100, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=60)
    fr = p.rect(410, 760, 670, 1300); erase(S, fr); p.form(fr, ('umber', 'sepia', 'brown'), 90, LIGHT, density=1.6, seed=S.sd()); p.edge(fr, 'sepia', density=0.9, alpha=0.9)
    op = p.rect(440, 790, 640, 1300); erase(S, op); p.form(op, ('white', 'glow', 'sun', 'butter'), 0, LIGHT, density=1.1, seed=S.sd())
    dr = p.poly([(440, 790), (360, 760), (360, 1330), (440, 1300)]); erase(S, dr); p.form(dr, ('sienna', 'brown', 'umber'), 90, LIGHT, density=1.6, seed=S.sd())
    p.glow(540, 1050, 380, colours=('glow', 'sun', 'butter'), strength=1.0, density=1.0)
    p.lift(blur(p.poly([(440, 1300), (640, 1300), (860, 1920), (220, 1920)]), 40), 'sun', 0.45, tooth=0)
    S.save('door_field')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
