"""「教会の2000年」第3回「教会は、なぜ東と西に分かれたのか」 paintings. python3 shots.py NAME"""
import sys, importlib.util
from tcommon import *

def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), rel))
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(sp.origin)); sp.loader.exec_module(m); return m
k2 = _load('k2_shots', '../../kyokai2/art_src/shots.py')
import pcommon
pcommon.ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
k1, n2, n4 = k2.k1, k2.n2, k2.n4
erase, figure, sky, ground, ridge, dusk = k1.erase, k1.figure, k1.sky, k1.ground, k1.ridge, k1.dusk
HAIRD, CROWD, WOOD, ROBE_J, STONEC = n2.HAIRD, n2.CROWD, n2.WOOD, n2.ROBE_J, k2.STONEC
_arch, _basilica = k2._arch, k2._basilica
GREEN = ('sage', 'aqua', 'teal', 'moss')


def _domed(S, x, base, s, dome=GREEN, cross=True):
    """a domed church (generic, not any real building): a square body, a drum, a big dome, a small cupola"""
    p = S.p
    X = lambda v: x + v * s; Y = lambda v: base + v * s
    body = p.rect(X(-300), Y(-380), X(300), Y(0)); erase(S, body)
    p.form(body, ('ivory', 'sand', 'cream', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(body, 'umber', density=0.7, alpha=0.7)
    drum = p.rect(X(-170), Y(-500), X(170), Y(-380)); erase(S, drum)
    p.form(drum, ('ivory', 'sand', 'pebble'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(drum, 'umber', density=0.7, alpha=0.7)
    dm = p.ellipse(X(0), Y(-500), 200 * s, 190 * s) * (p.YY <= Y(-500)); erase(S, dm)
    p.form(dm, dome, p.radial(X(0), Y(-700), 90), LIGHT, density=1.5, seed=S.sd()); p.edge(dm, 'pine', density=0.8, alpha=0.8)
    cu = np.clip(p.rect(X(-30), Y(-740), X(30), Y(-680)) + p.ellipse(X(0), Y(-740), 30 * s, 34 * s) * (p.YY <= Y(-740)), 0, 1); erase(S, cu)
    p.form(cu, dome, 0, LIGHT, density=1.5, seed=S.sd())
    if cross:
        cr = np.clip(p.rect(X(-4), Y(-850), X(4), Y(-770)) + p.rect(X(-22), Y(-830), X(22), Y(-822)), 0, 1)
        p.form(cr, ('gold', 'ochre', 'amber'), 90, LIGHT, density=1.6, seed=S.sd())
    for q in range(-2, 3):
        p.form(_arch(p, X(q * 60 - 16), X(q * 60 + 16), Y(-460), Y(-400)), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    for q in (-200, 200):
        p.form(_arch(p, X(q - 40), X(q + 40), Y(-280), Y(-120)), ('sepia', 'umber', 'slate'), 0, LIGHT, density=1.5, seed=S.sd())
    p.form(_arch(p, X(-60), X(60), Y(-170), Y(0)), ('sienna', 'brown', 'umber'), 90, LIGHT, density=1.6, seed=S.sd())


def green_dome():
    """a green-domed church in a modern city morning (a generic church, not a portrait of a real one)"""
    S = Shot(8301); p = S.p
    sky(S, 1300, (820, 480, 320))
    for (x0, x1, top) in ((-10, 170, 820), (130, 260, 980), (830, 960, 900), (940, 1090, 760)):
        b = p.rect(x0, top, x1, 1320); erase(S, b)
        p.form(b, ('powder', 'pebble', 'stone', 'sky_pale'), 90, LIGHT, density=1.3, seed=S.sd()); p.edge(b, 'slate', density=0.6, alpha=0.6)
        for yy in range(top + 40, 1300, 70):
            for xx in range(x0 + 25, x1 - 20, 50):
                p.form(p.rect(xx, yy, xx + 22, yy + 30), ('slate', 'powder', 'cornflower'), 0, LIGHT, density=1.3, seed=S.sd())
    _domed(S, 540, 1320, 0.95)
    for (x, h_, r) in ((160, 330, 130), (930, 320, 130), (330, 260, 100), (760, 250, 100)):
        p.tree(x, 1400, h_, r, colours=('leaf', 'grass', 'moss', 'forest'), seed=x)
    st = (p.YY >= 1320).astype(np.float32)
    p.form(st, ('pebble', 'stone', 'sand', 'warmgrey'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    for (x, y, hh, c) in ((300, 1600, 250, 0), (700, 1650, 270, 3), (820, 1560, 220, 5)):
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, walk=0.3)
    S.save('green_dome')


def split_churches():
    """left: a western basilica under a warm evening sky; right: an eastern domed church under a dawn sky; a pale seam between"""
    S = Shot(8302); p = S.p
    L_ = (p.XX < 540).astype(np.float32); R_ = 1 - L_
    sk = (p.YY < 1250).astype(np.float32)
    p.hatch(sk * L_, p.flow(-3, 4), ['apricot', 'peach', 'butter', 'mauve'], (60, 150), (1.8, 2.5), 1.5, 0.7, seed=S.sd())
    p.hatch(sk * R_, p.flow(-3, 4), ['lavender', 'periwinkle', 'powder', 'sun'], (60, 150), (1.8, 2.5), 1.5, 0.7, seed=S.sd())
    _basilica(S, 270, 1250, 0.6)
    _domed(S, 810, 1250, 0.68, dome=('gold', 'ochre', 'amber', 'sienna'))
    g = (p.YY >= 1250).astype(np.float32)
    p.form(g * L_, ('sand', 'ochre', 'tan', 'sienna'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    p.form(g * R_, ('pebble', 'sand', 'stone', 'lavender'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    seam = p.rect(532, 0, 548, 1920); erase(S, seam); p.lift(seam, 'cream', 0.9, tooth=0)
    S.save('split_churches')


def dome_interior():
    """inside a great domed church: a ring of windows letting in light, an altar draped in cloth with a rolled document lying on it"""
    S = Shot(8303); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['ochre', 'gold', 'sienna', 'umber'], (60, 140), (1.8, 2.5), 1.8, 0.75, seed=S.sd())
    dm = p.ellipse(540, 620, 620, 520) * (p.YY <= 620)
    p.hatch(dm, p.radial(540, 100, 90), ['gold', 'butter', 'ochre', 'amber'], (40, 100), (1.8, 2.4), 1.4, 0.7, seed=S.sd())
    for k in range(9):
        a = np.pi * (0.1 + 0.8 * k / 8); x = 540 - 560 * np.cos(a); y = 620 - 120 * np.sin(a)
        w_ = _arch(p, x - 26, x + 26, y - 30, y + 40); erase(S, w_); p.form(w_, ('sun', 'glow', 'sky_pale'), 0, LIGHT, density=1.2, seed=S.sd())
        ray = p.poly([(x - 20, y + 40), (x + 20, y + 40), (540 + (x - 540) * 0.3 + 60, 1400), (540 + (x - 540) * 0.3 - 60, 1400)])
        p.lift(blur(ray, 24), 'sun', 0.18, tooth=0)
    for x in (120, 960):
        col = p.rect(x - 60, 620, x + 60, 1500); erase(S, col)
        p.form(col, ('sand', 'ivory', 'pebble', 'tan'), 90, LIGHT, density=1.4, seed=S.sd()); p.edge(col, 'umber', density=0.7, alpha=0.7)
    for x in (330, 750):
        ar = _arch(p, x - 130, x + 130, 900, 1300); p.form(ar, ('umber', 'sepia', 'sienna'), 0, LIGHT, density=1.5, seed=S.sd())
    fl = (p.YY >= 1300).astype(np.float32)
    p.form(fl, ('sienna', 'tan', 'umber', 'ochre'), 0, LIGHT, length=(60, 140), density=1.4, seed=S.sd())
    for y in range(1340, 1920, 80): p.line([(0, y), (1080, y)], 'sepia', 1.4, 0.6, alpha=0.25)
    p.glow(540, 1150, 380, strength=1.2, density=1.0)
    alt = p.rect(320, 1150, 760, 1380); erase(S, alt)
    p.form(alt, ('ivory', 'cream', 'white', 'sand'), 90, LIGHT, density=1.3, seed=S.sd()); p.edge(alt, 'umber', density=0.8, alpha=0.8)
    band = p.rect(320, 1150, 760, 1200); p.form(band, ('vermilion', 'red', 'brick'), 0, LIGHT, density=1.5, seed=S.sd())
    sc = p.tube([(470, 1135), (620, 1125)], 20, 20); erase(S, sc)
    p.form(sc, ('cream', 'ivory', 'sand', 'tan'), 0, LIGHT, density=1.4, seed=S.sd()); p.edge(sc, 'umber', density=0.8, alpha=0.8)
    for (x, y) in ((470, 1135), (620, 1125)):
        p.form(p.ellipse(x, y, 14, 22), ('tan', 'sienna', 'umber'), 0, LIGHT, density=1.5, seed=S.sd())
    p.form(p.ellipse(545, 1145, 18, 14), ('vermilion', 'red', 'brick'), 0, LIGHT, density=1.6, seed=S.sd())
    for x in (380, 700):
        cd = p.rect(x - 8, 1060, x + 8, 1150); erase(S, cd); p.form(cd, ('cream', 'ivory', 'sand'), 90, LIGHT, density=1.3, seed=S.sd())
        p.lift(p.blob(x, 1045, 7, 16, 0.05, seed=x), 'butter', 1.0, tooth=0); p.glow(x, 1040, 70, strength=0.8, density=0.9)
    S.save('dome_interior')


def forked_road():
    """dusk: a road splitting in two, two travellers walking away from each other down the two forks"""
    S = Shot(8304); p = S.p
    dusk(S, 980, cols=('mauve', 'lavender', 'slate'), low=('apricot', 'peach', 'butter'))
    ridge(S, np.linspace(0, 1080, 6), [960, 920, 940, 910, 930, 960], ('lavender', 'mauve', 'slate', 'violet'), mist=0.4)
    ground(S, 1000, cols=('olive', 'moss', 'sage', 'umber'), flowers=10)
    road = np.clip(p.poly([(470, 1920), (610, 1920), (580, 1420), (500, 1420)]) +
                   p.poly([(500, 1430), (580, 1430), (230, 1000), (180, 1000)]) +
                   p.poly([(500, 1430), (580, 1430), (900, 1000), (850, 1000)]), 0, 1)
    erase(S, road); p.form(road, ('sand', 'tan', 'pebble'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    figure(S, 330, 1200, 220, coat=('vermilion', 'red', 'brick', 'sienna'), hair=HAIRD, back=True, walk=0.4)
    figure(S, 760, 1200, 220, coat=('teal', 'aqua', 'slate', 'indigo'), hair=HAIRD, back=True, walk=0.4)
    S.save('forked_road')


def hands_joined():
    """close up: two hands from two different sleeves clasping each other in warm light"""
    S = Shot(8305); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(-3, 4), ['peach', 'apricot', 'butter', 'mauve'], (60, 150), (1.8, 2.5), 1.5, 0.66, seed=S.sd())
    p.glow(540, 900, 520, colours=('glow', 'sun', 'butter'), strength=1.4, density=1.1)
    SK = ('skin', 'skin_shade', 'peach', 'cheek')
    la = p.tube([(-60, 1260), (330, 990)], 120, 110); ra = p.tube([(1140, 1260), (750, 990)], 120, 110)
    erase(S, np.clip(la + ra, 0, 1))
    p.form(la, ('vermilion', 'red', 'brick', 'sienna'), 35, LIGHT, density=1.5, seed=S.sd()); p.edge(la, 'sepia', density=0.8, alpha=0.8)
    p.form(ra, ('teal', 'aqua', 'slate', 'indigo'), -35, LIGHT, density=1.5, seed=S.sd()); p.edge(ra, 'sepia', density=0.8, alpha=0.8)
    for (cx, cy) in ((330, 990), (750, 990)):
        cuff = p.ellipse(cx, cy, 70, 110); p.form(cuff, ('gold', 'ochre', 'amber'), 0, LIGHT, density=1.5, seed=S.sd())
    lw = p.tube([(330, 990), (470, 930)], 70, 64); rw = p.tube([(750, 990), (610, 930)], 70, 64)
    lh = p.blob(500, 920, 110, 82, 0.06, seed=1); rh = p.blob(590, 935, 110, 82, 0.06, seed=2)
    hm = np.clip(lw + rw + lh + rh, 0, 1) * (1 - np.clip(p.ellipse(330, 990, 70, 110) + p.ellipse(750, 990, 70, 110), 0, 1))
    erase(S, hm)
    p.form(hm, SK, 0, LIGHT, length=(8, 18), density=1.4, warm='peach', seed=S.sd())
    p.edge(lh, 'sienna', density=0.9, alpha=0.8); p.edge(rh, 'sienna', density=0.9, alpha=0.8)
    for k in range(4):
        y = 885 + k * 22
        p.line([(560 - k * 4, y), (620 - k * 2, y + 6)], 'sienna', 2.4, 0.7, alpha=0.75)
        p.line([(540 + k * 3, y + 12), (480 + k * 2, y + 18)], 'sienna', 2.2, 0.7, alpha=0.6)
    p.form(p.blob(470, 880, 46, 22, 0.05, seed=3), SK, 20, LIGHT, density=1.4, seed=S.sd())
    p.edge(p.blob(470, 880, 46, 22, 0.05, seed=3), 'sienna', density=0.9, alpha=0.8)
    S.save('hands_joined')


def lantern_gather():
    """evening: people carrying lanterns of many shapes walking in from several paths that join into one road toward a warm light"""
    S = Shot(8306); p = S.p
    dusk(S, 900, cols=('indigo', 'violet', 'periwinkle'), low=('apricot', 'peach', 'butter'))
    p.glow(540, 860, 300, strength=1.3, density=1.0)
    ridge(S, np.linspace(0, 1080, 6), [880, 860, 870, 850, 860, 880], ('slate', 'violet', 'indigo', 'mauve'), mist=0.3)
    ground(S, 900, cols=('olive', 'moss', 'slate', 'umber'), flowers=0)
    road = np.clip(p.poly([(510, 900), (570, 900), (760, 1920), (320, 1920)]) +
                   p.poly([(0, 1350), (0, 1450), (480, 1150), (500, 1100)]) +
                   p.poly([(1080, 1300), (1080, 1400), (600, 1150), (580, 1100)]), 0, 1)
    erase(S, road); p.form(road, ('sand', 'tan', 'pebble', 'ochre'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    p.lift(blur(road, 10) * p.value(1.0, 0.0, 900, 1920), 'butter', 0.3, tooth=0)
    people = [(530, 1000, 120, 0), (580, 1060, 140, 1), (260, 1300, 200, 2), (820, 1270, 200, 3), (430, 1500, 280, 4),
              (680, 1560, 300, 5), (120, 1420, 230, 1), (980, 1380, 230, 2)]
    for (x, y, hh, c) in people:
        figure(S, x, y, hh, coat=CROWD[c], hair=HAIRD, back=True, walk=0.3)
        lx, ly = x + hh * 0.22, y - hh * 0.5
        lan = p.ellipse(lx, ly, hh * 0.06, hh * 0.08); erase(S, lan)
        p.form(lan, ('lantern', 'butter', 'glow'), 0, LIGHT, density=1.3, seed=S.sd())
        p.glow(lx, ly, hh * 0.45, colours=('lantern', 'glow', 'apricot'), strength=1.1, density=1.0)
    S.save('lantern_gather')


def door_open():
    """night: the same old wooden door, now swung wide open, warm light pouring out, a welcoming figure in white inside"""
    S = Shot(8209); p = S.p
    m = np.ones((H, W), np.float32)
    p.hatch(m, p.flow(2, 4, 500), ['indigo', 'slate', 'violet', 'umber'], (60, 140), (1.8, 2.5), 1.8, 0.8, seed=S.sd())
    wall = (p.YY < 1380).astype(np.float32)
    p.hatch(wall, p.flow(0, 4), ['stone', 'warmgrey', 'slate'], (40, 100), (1.8, 2.4), 1.0, 0.6, alpha=0.6, seed=S.sd())
    for y in range(500, 1380, 70):
        off = 0 if (y // 70) % 2 else 50
        p.line([(0, y), (1080, y)], 'sepia', 1.6, 0.6, alpha=0.35)
        for x in range(off, 1080, 110): p.line([(x, y), (x, y + 70)], 'sepia', 1.4, 0.6, alpha=0.3)
    p.glow(540, 1100, 620, colours=('glow', 'sun', 'lantern'), strength=1.6, density=1.2)
    fr = _arch(p, 300, 700, 820, 1380); erase(S, fr)
    p.form(fr, ('stone', 'pebble', 'sand'), 0, LIGHT, density=1.4, seed=S.sd())
    d = _arch(p, 330, 670, 840, 1380); erase(S, d)
    p.form(d, ('sun', 'glow', 'butter', 'cream'), 0, LIGHT, density=1.2, seed=S.sd())
    leaf = p.poly([(330, 840), (220, 900), (220, 1440), (330, 1380)]); erase(S, leaf)
    p.form(leaf, ('sienna', 'brown', 'umber', 'tan'), 90, LIGHT, density=1.6, warm='lantern', seed=S.sd())
    for x in (250, 290): p.line([(x, 880), (x, 1410)], 'sepia', 2.0, 0.7, alpha=0.65)
    p.edge(leaf, 'sepia', density=0.9, alpha=0.85)
    figure(S, 500, 1360, 360, coat=ROBE_J, hair=HAIRD, back=False)
    p.lift(blur(p.rect(330, 840, 670, 1380), 20) * d, 'sun', 0.25, tooth=0)
    stp = p.rect(260, 1380, 740, 1460); erase(S, stp); p.form(stp, STONEC, 0, LIGHT, density=1.4, seed=S.sd()); p.edge(stp, 'umber', density=0.7, alpha=0.7)
    gr = (p.YY >= 1460).astype(np.float32)
    p.form(gr, ('slate', 'stone', 'umber', 'olive'), p.flow(-85, 4), LIGHT, density=1.3, seed=S.sd())
    sp_ = p.poly([(330, 1460), (670, 1460), (900, 1920), (120, 1920)])
    p.lift(blur(sp_, 30), 'butter', 0.55, tooth=0)
    S.save('door_open')


def road_meet():
    """dawn: the same two roads join again; the two travellers meet at the joining point, standing side by side in warm light"""
    S = Shot(8307); p = S.p
    dusk(S, 980, cols=('powder', 'sky_pale', 'lavender'), low=('butter', 'sun', 'apricot'))
    p.glow(540, 940, 420, colours=('glow', 'sun', 'butter'), strength=1.4, density=1.1)
    ridge(S, np.linspace(0, 1080, 6), [960, 920, 940, 910, 930, 960], ('sage', 'lavender', 'mauve', 'slate'), mist=0.5)
    ground(S, 1000, cols=('meadow', 'yellowgreen', 'grass', 'moss'), flowers=50)
    road = np.clip(p.poly([(500, 1000), (580, 1000), (590, 1300), (490, 1300)]) +
                   p.poly([(490, 1290), (590, 1290), (220, 1920), (20, 1920)]) +
                   p.poly([(490, 1290), (590, 1290), (1060, 1920), (860, 1920)]), 0, 1)
    erase(S, road); p.form(road, ('sand', 'tan', 'pebble', 'butter'), p.flow(-85, 4), LIGHT, density=1.2, seed=S.sd())
    p.lift(blur(road, 10) * p.value(1.0, 0.0, 1000, 1920), 'sun', 0.35, tooth=0)
    figure(S, 505, 1320, 280, coat=('vermilion', 'red', 'brick', 'sienna'), hair=HAIRD, back=True)
    figure(S, 585, 1320, 280, coat=('teal', 'aqua', 'slate', 'indigo'), hair=HAIRD, back=True)
    S.save('road_meet')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
